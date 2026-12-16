# Sibling Docs: mcp-brain-viewer/README.md | Decisions: mcp-brain-viewer/DECISIONS.md
"""Loopback FastMCP brain-viewer singleton plus bare live SSE web viewer.

Trust boundary: ``/mcp`` sits behind a pure-ASGI guard that only accepts
direct loopback peers without any proxy-forwarding header, so the public
tunnel route can serve the viewer shell and ``/api/*`` but never MCP tools.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import secrets
from collections.abc import Mapping
from contextlib import asynccontextmanager
from contextvars import ContextVar
from pathlib import Path
from urllib.parse import parse_qs

try:  # Package import (tests and the registered package alias).
    from .auth import (
        DEFAULT_USERS_PATH,
        LoginRateLimiter,
        UserStore,
        hash_session_token,
        verify_csrf,
    )
    from .clock import Clock, SystemClock
    from .hub import ViewerHub
    from .store import (
        DEFAULT_PROJECT,
        ProjectMismatchError,
        ViewerStore,
        normalize_project,
    )
except ImportError:  # Script mode: `python mcp-brain-viewer/server.py`.
    import sys
    import types

    _pkg = types.ModuleType("mcp_brain_viewer")
    _pkg.__path__ = [str(Path(__file__).resolve().parent)]
    _pkg.__package__ = "mcp_brain_viewer"
    sys.modules.setdefault("mcp_brain_viewer", _pkg)
    from mcp_brain_viewer.auth import (  # noqa: E402
        DEFAULT_USERS_PATH,
        LoginRateLimiter,
        UserStore,
        hash_session_token,
        verify_csrf,
    )
    from mcp_brain_viewer.clock import Clock, SystemClock  # noqa: E402
    from mcp_brain_viewer.hub import ViewerHub  # noqa: E402
    from mcp_brain_viewer.store import (  # noqa: E402
        DEFAULT_PROJECT,
        ProjectMismatchError,
        ViewerStore,
        normalize_project,
    )

from mcp.server.fastmcp import Context, FastMCP
from starlette.applications import Starlette
from starlette.responses import FileResponse, JSONResponse, StreamingResponse
from starlette.routing import Mount, Route

SESSION_COOKIE = "bv_session"
SESSION_TTL_SECONDS = 12 * 3600
_STATIC_ALLOWLIST = {"viewer.js", "viewer.css", "safe-markdown.js", "segmenter.js"}
_COMPOSER_ALLOWLIST = {"theme.css", "openui-preview.js", "vendor/bootstrap.min.css"}
_PROXY_HEADERS = {
    b"x-forwarded-for",
    b"cf-connecting-ip",
    b"x-forwarded-proto",
    b"x-forwarded-host",
    b"x-real-ip",
    b"forwarded",
    b"cf-ray",
}
_LOOPBACK_PEERS = {"127.0.0.1", "::1"}
_MCP_HTTP: ContextVar[dict | None] = ContextVar("mcp_brain_viewer_http", default=None)
_CSP = (
    "default-src 'none'; script-src 'self'; style-src 'self'; "
    "img-src 'self' data:; font-src 'self' data:; connect-src 'self'; "
    "base-uri 'none'; form-action 'self'; frame-ancestors 'none'"
)


def _is_effective_https(scope: dict) -> bool:
    """Return True when the direct ASGI scheme or leftmost forwarded hop is HTTPS."""
    # Direct TLS termination populates ASGI scope["scheme"] == "https".
    if str(scope.get("scheme") or "").strip().lower() == "https":
        return True
    # Behind chained proxies, the leftmost non-empty X-Forwarded-Proto hop
    # identifies the client-facing scheme; interior hops never downgrade it.
    for raw_key, raw_value in scope.get("headers") or []:
        if raw_key.lower() == b"x-forwarded-proto":
            first_hop = raw_value.split(b",", 1)[0].strip().lower()
            if first_hop:
                return first_hop == b"https"
    return False


class _SecurityHeadersMiddleware:
    """Pure-ASGI security headers so SSE chunks stream with zero buffering."""

    def __init__(self, app) -> None:
        """Wrap one ASGI app."""
        self.app = app

    async def __call__(self, scope, receive, send) -> None:
        """Pass the request through, stamping baseline security headers."""
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return
        path = str(scope.get("path") or "")

        async def send_with_headers(message) -> None:
            """Append security headers to the response start message."""
            if message.get("type") == "http.response.start":
                kept = [
                    (key, value)
                    for key, value in message.get("headers", [])
                    if key.lower()
                    not in {
                        b"x-content-type-options",
                        b"x-frame-options",
                        b"referrer-policy",
                        b"content-security-policy",
                        b"strict-transport-security",
                    }
                ]
                kept.append((b"x-content-type-options", b"nosniff"))
                kept.append((b"x-frame-options", b"DENY"))
                kept.append((b"referrer-policy", b"no-referrer"))
                kept.append((b"content-security-policy", _CSP.encode("ascii")))
                if _is_effective_https(scope):
                    kept.append(
                        (
                            b"strict-transport-security",
                            b"max-age=31536000; includeSubDomains",
                        )
                    )
                if path == "/" or path == "/events" or path.startswith("/api/"):
                    kept = [(k, v) for k, v in kept if k.lower() != b"cache-control"]
                    kept.append((b"cache-control", b"no-store"))
                message = dict(message)
                message["headers"] = kept
            await send(message)

        await self.app(scope, receive, send_with_headers)


def _guarded_mcp_app(mcp_app, allow_testclient: bool = False):
    """Wrap the MCP transport app at its loopback trust boundary.

    Any non-loopback peer, or any request carrying a proxy-forwarding
    header, fails closed with 403 even when the TCP peer is loopback:
    tunnel traffic always arrives with forwarding headers present.
    """

    async def guarded(scope, receive, send) -> None:
        """Reject forwarded or non-loopback MCP requests before the transport.

        Stray WebSocket upgrades close with 1008. Lifespan and other non-HTTP
        scopes pass through. HTTP traffic still fails closed on the trust boundary.
        """
        scope_type = scope.get("type")
        if scope_type == "websocket":
            await send({"type": "websocket.close", "code": 1008})
            return
        if scope_type != "http":
            await mcp_app(scope, receive, send)
            return
        header_names = {
            bytes(key).lower() for key, _value in (scope.get("headers") or [])
        }
        client = scope.get("client") or ()
        peer = str(client[0]) if client else ""
        loopback = peer in _LOOPBACK_PEERS or (
            allow_testclient and peer == "testclient"
        )
        if not loopback or (header_names & _PROXY_HEADERS):
            response = JSONResponse({"error": "forbidden"}, status_code=403)
            await response(scope, receive, send)
            return
        # Tool handlers read this for X-Brain-Project and ?project= on /mcp.
        token = _MCP_HTTP.set(_decode_mcp_scope(scope))
        try:
            await mcp_app(scope, receive, send)
        finally:
            _MCP_HTTP.reset(token)

    return guarded


def _decode_mcp_scope(scope: dict) -> dict:
    """Copy /mcp headers and the query string into plain strings for tool handlers."""
    headers: dict[str, str] = {}
    for key, value in scope.get("headers") or []:
        headers[bytes(key).decode("latin1")] = bytes(value).decode("latin1")
    parsed = parse_qs(scope.get("query_string") or b"", keep_blank_values=True)
    query = {key: values[-1] for key, values in parsed.items()}
    return {"headers": headers, "query": query}


def _header_value(headers: Mapping[str, str], name: str) -> str | None:
    """Return one header value with a case-insensitive name match."""
    wanted = name.lower()
    for key, value in headers.items():
        if key.lower() == wanted:
            return value
    return None


def resolve_mcp_project(
    explicit_project: str | None,
    headers: Mapping[str, str],
    query_params: Mapping[str, str],
    *,
    is_append: bool = False,
) -> str | None:
    """Resolve the project slug for one /mcp tool call.

    Precedence is the tool argument, then X-Brain-Project, then ?project=,
    then 'default'. An append with no hint returns None so the store keeps
    the message's existing project.
    """
    if explicit_project is not None:
        return normalize_project(explicit_project, default=None)
    header_value = _header_value(headers, "x-brain-project")
    if header_value is not None:
        return normalize_project(header_value, default=None)
    if "project" in query_params:
        return normalize_project(query_params.get("project"), default=None)
    return None if is_append else DEFAULT_PROJECT


def _mcp_transport() -> tuple[Mapping[str, str], Mapping[str, str]]:
    """Return headers and query captured for the active /mcp request."""
    current = _MCP_HTTP.get()
    if not current:
        return {}, {}
    return current.get("headers") or {}, current.get("query") or {}


def _transport_from_tool(ctx: Context | None) -> tuple[Mapping[str, str], Mapping[str, str]]:
    """Read the Starlette request FastMCP attaches to the tool context.

    The session task that runs the tool is not the ASGI task that entered
    /mcp, so a ContextVar set on the guard is empty here. The request object
    on the tool context is the one that carried the header and query string.
    """
    request = None
    if ctx is not None:
        try:
            request = ctx.request_context.request
        except (LookupError, AttributeError, ValueError):
            request = None
    if request is not None:
        headers = {str(key): str(value) for key, value in request.headers.items()}
        query = {str(key): str(value) for key, value in request.query_params.items()}
        return headers, query
    return _mcp_transport()


def _project_meta(summary: dict) -> dict:
    """Copy a project summary with metadata keys only."""
    return {
        "project": summary["project"],
        "latest_event_seq": summary["latest_event_seq"],
        "message_count": summary["message_count"],
        "latest_title": summary["latest_title"],
        "latest_updated_at": summary["latest_updated_at"],
    }


def create_app(
    store: ViewerStore,
    user_store: UserStore,
    clock: Clock,
    *,
    static_dir: Path,
    composer_dir: Path,
    secure_cookies: bool = False,
    heartbeat_seconds: float = 15.0,
    allow_testclient: bool = False,
) -> Starlette:
    """Build the combined viewer app: FastMCP tools at /mcp plus HTTP/SSE routes."""
    static_dir = Path(static_dir)
    composer_dir = Path(composer_dir)
    hub = ViewerHub()
    limiter = LoginRateLimiter(clock)
    mcp = FastMCP("brain-viewer", host="127.0.0.1", port=8110)

    @mcp.tool()
    async def render_output(
        content: str,
        title: str = "",
        source: str = "",
        message_id: str = "",
        mode: str = "replace",
        final: bool = True,
        project: str | None = None,
        ctx: Context | None = None,
    ) -> dict:
        """Render one Brain output message into one project's live feed.

        Call this for every substantive response. Use final=False for the
        first chunk of a long response, then mode="append" with the returned
        message_id for following chunks, finishing with final=True.

        project wins over the X-Brain-Project header and the /mcp?project=
        query. An append with no project hint stays on the message's project.
        """
        headers, query = _transport_from_tool(ctx)
        try:
            resolved = resolve_mcp_project(
                project,
                headers,
                query,
                is_append=(mode == "append"),
            )
            record = store.push_message(
                content,
                title=title,
                source=source,
                message_id=message_id,
                mode=mode,
                final=final,
                project=resolved,
            )
        except (ValueError, KeyError, ProjectMismatchError) as exc:
            return {"ok": False, "error": str(exc)}
        hub.publish("message", record)
        summary = next(
            (
                item
                for item in store.list_projects()
                if item["project"] == record["project"]
            ),
            None,
        )
        if summary is not None:
            # Metadata only. Other projects must not see this card's content.
            hub.publish("projects", _project_meta(summary))
        return {
            "ok": True,
            "message_id": record["message_id"],
            "seq": record["event_seq"],
            "status": record["status"],
            "chars": len(record["content"]),
            "viewers": hub.subscriber_count(),
            "project": record["project"],
        }

    @mcp.tool()
    async def viewer_status(project: str | None = None, ctx: Context | None = None) -> dict:
        """Report viewers, the latest sequence, formats, and project summaries.

        An omitted project returns every project. An explicit project, header,
        or query filters the summary list. It does not fall back to default.
        """
        headers, query = _transport_from_tool(ctx)
        try:
            if (
                project is not None
                or _header_value(headers, "x-brain-project") is not None
                or "project" in query
            ):
                selected = resolve_mcp_project(project, headers, query, is_append=False)
            else:
                selected = None
        except ValueError as exc:
            return {"ok": False, "error": str(exc)}
        projects = store.list_projects()
        if selected is not None:
            projects = [item for item in projects if item["project"] == selected]
        return {
            "ok": True,
            "connected_viewers": hub.subscriber_count(),
            "latest_seq": store.latest_seq(),
            "formats": ["markdown", "openui", "mermaid", "xml"],
            "projects": projects,
            "project": selected,
        }

    mcp_app = mcp.streamable_http_app()

    def _session_row(request) -> dict | None:
        """Return the stored session row for the cookie, or None when absent/expired."""
        token = request.cookies.get(SESSION_COOKIE) or ""
        if not token:
            return None
        return store.get_auth_session(hash_session_token(token))

    def _active_session(request) -> dict | None:
        """Return the session row only while the user stays enabled in the users file."""
        row = _session_row(request)
        if row is None:
            return None
        if not user_store.is_user_active(row["username"]):
            # Revoke immediately: a disabled user loses the live cookie now.
            store.delete_auth_session(row["token_hash"])
            return None
        return row

    def _unauthenticated() -> JSONResponse:
        """Build the shared 401 body for authenticated routes."""
        return JSONResponse({"error": "unauthenticated"}, status_code=401)

    def _client_ip(request) -> str:
        """Return the peer host for rate-limit keys."""
        client = getattr(request, "client", None)
        return str(getattr(client, "host", "") or "unknown")

    async def index(_request):
        """Serve the bare viewer shell."""
        return FileResponse(static_dir / "index.html")

    async def health(_request):
        """Unauthenticated liveness probe."""
        return JSONResponse({"ok": True})

    async def api_login(request):
        """Rate-limited PBKDF2 login; sets the HttpOnly session cookie."""
        try:
            body = await request.json()
        except Exception:  # noqa: BLE001 - malformed JSON is just a failed login
            body = {}
        if not isinstance(body, dict):
            body = {}
        username = str(body.get("username") or "")
        password = str(body.get("password") or "")
        client_ip = _client_ip(request)
        allowed, retry_after = limiter.check(client_ip, username)
        if not allowed:
            return JSONResponse(
                {"error": "too many attempts"},
                status_code=429,
                headers={"Retry-After": str(retry_after)},
            )
        user = user_store.authenticate(username, password)
        if user is None:
            limiter.record_failure(client_ip, username)
            return JSONResponse({"error": "invalid credentials"}, status_code=401)
        limiter.clear(client_ip, username)
        raw_token = secrets.token_urlsafe(32)
        csrf_token = secrets.token_urlsafe(24)
        role = str(user.get("role") or "user")
        store.create_auth_session(
            hash_session_token(raw_token),
            username,
            role,
            csrf_token,
            ttl_seconds=SESSION_TTL_SECONDS,
        )
        response = JSONResponse(
            {"username": username, "role": role, "csrf_token": csrf_token}
        )
        response.set_cookie(
            SESSION_COOKIE,
            raw_token,
            max_age=SESSION_TTL_SECONDS,
            path="/",
            httponly=True,
            samesite="lax",
            secure=bool(secure_cookies or _is_effective_https(request.scope)),
        )
        return response

    async def api_logout(request):
        """CSRF-verified logout; deletes the session and expires the cookie."""
        row = _session_row(request)
        if row is None:
            return _unauthenticated()
        if not verify_csrf(row["csrf_token"], request.headers.get("x-csrf-token")):
            return JSONResponse({"error": "forbidden"}, status_code=403)
        store.delete_auth_session(row["token_hash"])
        response = JSONResponse({"ok": True})
        response.delete_cookie(SESSION_COOKIE, path="/")
        return response

    async def api_me(request):
        """Return the signed-in identity, revoking disabled users immediately."""
        row = _active_session(request)
        if row is None:
            return _unauthenticated()
        return JSONResponse(
            {
                "username": row["username"],
                "role": row["role"],
                "csrf_token": row["csrf_token"],
            }
        )

    def _feed_project(request):
        """Resolve ?project= for browser routes. Omitted means the default feed."""
        raw_project = request.query_params.get("project")
        try:
            if raw_project is None:
                return DEFAULT_PROJECT, None
            return normalize_project(raw_project, default=None), None
        except ValueError as exc:
            return None, JSONResponse({"error": str(exc)}, status_code=400)

    def _feed_cursor(request):
        """Parse since_seq / after_seq and merge Last-Event-ID. Negative is 400."""
        raw_values = []
        for key in ("since_seq", "after_seq"):
            if key in request.query_params:
                raw_values.append(request.query_params.get(key))
        if not raw_values:
            raw_values = ["0"]
        cursor = 0
        for raw_since in raw_values:
            try:
                parsed = int(raw_since)
            except (TypeError, ValueError):
                return None, JSONResponse(
                    {"error": "invalid since_seq"}, status_code=400
                )
            if parsed < 0:
                return None, JSONResponse(
                    {"error": "invalid since_seq"}, status_code=400
                )
            cursor = max(cursor, parsed)
        last_event_id = request.headers.get("last-event-id")
        if last_event_id:
            try:
                cursor = max(cursor, int(last_event_id))
            except (TypeError, ValueError):
                pass
        return cursor, None

    def _authorized_sse_frame(request, event_name: str, data_json: str, event_id: int | None = None):
        """Build one SSE frame, or return None when the session was revoked.

        The check runs immediately before the frame is returned so a disabled
        user never receives the next message, project summary, or ping.
        """
        if _active_session(request) is None:
            return None
        lines = []
        if event_id is not None:
            lines.append(f"id: {event_id}")
        lines.append(f"event: {event_name}")
        lines.append(f"data: {data_json}")
        return "\n".join(lines) + "\n\n"

    async def api_projects(request):
        """List project summaries for the signed-in viewer."""
        if _active_session(request) is None:
            return _unauthenticated()
        return JSONResponse(
            {"projects": store.list_projects(), "default_project": DEFAULT_PROJECT}
        )

    async def api_messages(request):
        """Return one project's messages created or updated after the cursor."""
        if _active_session(request) is None:
            return _unauthenticated()
        project, project_error = _feed_project(request)
        if project_error is not None:
            return project_error
        since_seq, cursor_error = _feed_cursor(request)
        if cursor_error is not None:
            return cursor_error
        rows, latest = store.list_since(since_seq, project=project)
        return JSONResponse(
            {
                "messages": rows,
                "latest_seq": latest,
                "latest_event_seq": latest,
                "project": project,
            }
        )

    async def api_events(request):
        """SSE stream for one project: replay, live pushes, project summaries, ping."""
        if _active_session(request) is None:
            return _unauthenticated()
        project, project_error = _feed_project(request)
        if project_error is not None:
            return project_error
        since_seq, cursor_error = _feed_cursor(request)
        if cursor_error is not None:
            return cursor_error
        # Subscribe BEFORE the replay read so no push can fall in the gap.
        queue = hub.subscribe(project)

        async def generate():
            """Yield authorized frames only. Stop before the next frame when revoked."""
            try:
                ping = _authorized_sse_frame(request, "ping", "{}")
                if ping is None:
                    return
                yield ping
                rows, _latest = store.list_since(since_seq, project=project)
                sent_seq = since_seq
                for row in rows:
                    frame = _authorized_sse_frame(
                        request,
                        "message",
                        json.dumps(row),
                        int(row["event_seq"]),
                    )
                    if frame is None:
                        return
                    yield frame
                    sent_seq = max(sent_seq, int(row["event_seq"]))
                while True:
                    try:
                        event_name, payload = await asyncio.wait_for(
                            queue.get(), timeout=heartbeat_seconds
                        )
                    except TimeoutError:
                        frame = _authorized_sse_frame(request, "ping", "{}")
                        if frame is None:
                            return
                        yield frame
                        continue
                    if event_name == "projects":
                        # Summaries have no content key. They update every open switcher.
                        frame = _authorized_sse_frame(
                            request, "projects", json.dumps(payload)
                        )
                        if frame is None:
                            return
                        yield frame
                        continue
                    if event_name == "message":
                        if not isinstance(payload, dict) or payload.get("project") != project:
                            continue
                    seq = (
                        payload.get("event_seq") if isinstance(payload, dict) else None
                    )
                    if isinstance(seq, int) and seq > sent_seq:
                        frame = _authorized_sse_frame(
                            request, event_name, json.dumps(payload), seq
                        )
                        if frame is None:
                            return
                        yield frame
                        sent_seq = seq
            finally:
                hub.unsubscribe(queue)

        return StreamingResponse(
            generate(),
            media_type="text/event-stream; charset=utf-8",
            headers={
                "Cache-Control": "no-cache, no-store",
                "X-Accel-Buffering": "no",
            },
        )

    async def static_file(request):
        """Serve one allowlisted viewer static file."""
        name = request.path_params["name"]
        if name not in _STATIC_ALLOWLIST:
            return JSONResponse({"error": "not found"}, status_code=404)
        path = static_dir / name
        if not path.is_file():
            return JSONResponse({"error": "not found"}, status_code=404)
        return FileResponse(path)

    async def composer_file(request):
        """Serve one allowlisted prompt-composer asset (preview script/theme)."""
        name = request.path_params["name"]
        if name not in _COMPOSER_ALLOWLIST:
            return JSONResponse({"error": "not found"}, status_code=404)
        path = composer_dir / name
        if not path.is_file():
            return JSONResponse({"error": "not found"}, status_code=404)
        return FileResponse(path)

    @asynccontextmanager
    async def lifespan(_app):
        """Enter the MCP transport lifespan so its session manager is ready."""
        async with mcp_app.router.lifespan_context(mcp_app):
            yield

    routes = [
        Route("/", index),
        Route("/api/health", health),
        Route("/api/auth/login", api_login, methods=["POST"]),
        Route("/api/auth/logout", api_logout, methods=["POST"]),
        Route("/api/auth/me", api_me),
        Route("/api/projects", api_projects),
        Route("/api/messages", api_messages),
        Route("/api/events", api_events),
        Route("/events", api_events),
        Route("/static/{name}", static_file),
        Route("/composer/{name:path}", composer_file),
    ]
    # FastMCP's streamable app owns the /mcp route itself, so mount it at the
    # root last (planner pattern) instead of stripping the prefix.
    routes.append(Mount("/", app=_guarded_mcp_app(mcp_app, allow_testclient)))
    app = Starlette(routes=routes, lifespan=lifespan)
    app.add_middleware(_SecurityHeadersMiddleware)
    app.state.store = store
    app.state.hub = hub
    return app


def main(argv: list[str] | None = None) -> None:
    """Run the loopback viewer daemon. Refuses non-loopback binds by default."""
    try:  # Shared .env loading when mcp_common sits on sys.path; never fatal.
        from mcp_common import env as _mcp_env

        _loader = getattr(_mcp_env, "load_env", None) or getattr(
            _mcp_env, "load_dotenv", None
        )
        if callable(_loader):
            _loader()
    except Exception:  # noqa: BLE001 - env loading is optional decoration
        pass

    parser = argparse.ArgumentParser(description="MCP Brain Viewer (loopback)")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8110)
    parser.add_argument("--users-config", default=str(DEFAULT_USERS_PATH))
    parser.add_argument(
        "--db-path",
        default=str(
            Path.home() / ".local" / "state" / "mcp-brain-viewer" / "viewer.sqlite"
        ),
    )
    parser.add_argument("--secure-cookies", action="store_true")
    parser.add_argument("--allow-non-loopback", action="store_true")
    args = parser.parse_args(argv)

    if args.host not in _LOOPBACK_PEERS | {"localhost"} and not args.allow_non_loopback:
        parser.error("--host must be loopback unless --allow-non-loopback is given")

    here = Path(__file__).resolve().parent
    clock: Clock = SystemClock()
    store = ViewerStore(Path(args.db_path).expanduser(), clock)
    app = create_app(
        store,
        UserStore(Path(args.users_config).expanduser()),
        clock,
        static_dir=here / "static",
        composer_dir=here.parent / "tools" / "prompt-composer",
        secure_cookies=args.secure_cookies,
    )
    import uvicorn

    uvicorn.run(app, host=args.host, port=args.port, log_level="info")


if __name__ == "__main__":
    main()

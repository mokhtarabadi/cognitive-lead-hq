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
from contextlib import asynccontextmanager
from pathlib import Path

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
    from .store import ViewerStore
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
    from mcp_brain_viewer.store import ViewerStore  # noqa: E402

from mcp.server.fastmcp import FastMCP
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
                if path == "/" or path.startswith("/api/"):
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
        await mcp_app(scope, receive, send)

    return guarded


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
    ) -> dict:
        """Render one Brain output message into the live viewer.

        Call this for every substantive response. Use final=False for the
        first chunk of a long response, then mode="append" with the returned
        message_id for following chunks, finishing with final=True.
        """
        try:
            record = store.push_message(
                content,
                title=title,
                source=source,
                message_id=message_id,
                mode=mode,
                final=final,
            )
        except (ValueError, KeyError) as exc:
            return {"ok": False, "error": str(exc)}
        hub.publish("message", record)
        return {
            "ok": True,
            "message_id": record["message_id"],
            "seq": record["event_seq"],
            "status": record["status"],
            "chars": len(record["content"]),
            "viewers": hub.subscriber_count(),
        }

    @mcp.tool()
    async def viewer_status() -> dict:
        """Report connected viewers, the latest event sequence, and supported formats."""
        return {
            "ok": True,
            "connected_viewers": hub.subscriber_count(),
            "latest_seq": store.latest_seq(),
            "formats": ["markdown", "openui", "mermaid", "xml"],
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

    async def api_messages(request):
        """Return messages created or updated after ?since_seq= (default 0)."""
        if _active_session(request) is None:
            return _unauthenticated()
        raw_since = request.query_params.get("since_seq", "0")
        try:
            since_seq = int(raw_since)
        except (TypeError, ValueError):
            return JSONResponse({"error": "invalid since_seq"}, status_code=400)
        if since_seq < 0:
            return JSONResponse({"error": "invalid since_seq"}, status_code=400)
        rows, latest = store.list_since(since_seq)
        return JSONResponse({"messages": rows, "latest_seq": latest})

    async def api_events(request):
        """SSE stream: replay missed records, then fan live pushes with ping keepalive."""
        if _active_session(request) is None:
            return _unauthenticated()
        raw_since = request.query_params.get("since_seq", "0")
        try:
            since_seq = int(raw_since)
        except (TypeError, ValueError):
            return JSONResponse({"error": "invalid since_seq"}, status_code=400)
        if since_seq < 0:
            return JSONResponse({"error": "invalid since_seq"}, status_code=400)
        last_event_id = request.headers.get("last-event-id")
        if last_event_id:
            try:
                since_seq = max(since_seq, int(last_event_id))
            except (TypeError, ValueError):
                pass
        # Subscribe BEFORE the replay read so no push can fall in the gap.
        queue = hub.subscribe()

        async def generate():
            """Yield named ping frames, replay, then live SSE. Stop when revoked."""
            try:
                if _active_session(request) is None:
                    return
                yield "event: ping\ndata: {}\n\n"
                rows, _latest = store.list_since(since_seq)
                sent_seq = since_seq
                for row in rows:
                    if _active_session(request) is None:
                        return
                    yield (
                        f"id: {row['event_seq']}\n"
                        f"event: message\n"
                        f"data: {json.dumps(row)}\n\n"
                    )
                    sent_seq = max(sent_seq, int(row["event_seq"]))
                while True:
                    try:
                        event_name, payload = await asyncio.wait_for(
                            queue.get(), timeout=heartbeat_seconds
                        )
                    except TimeoutError:
                        if _active_session(request) is None:
                            return
                        yield "event: ping\ndata: {}\n\n"
                        continue
                    if _active_session(request) is None:
                        return
                    seq = (
                        payload.get("event_seq") if isinstance(payload, dict) else None
                    )
                    if isinstance(seq, int) and seq > sent_seq:
                        yield (
                            f"id: {seq}\n"
                            f"event: {event_name}\n"
                            f"data: {json.dumps(payload)}\n\n"
                        )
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
        Route("/api/messages", api_messages),
        Route("/api/events", api_events),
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

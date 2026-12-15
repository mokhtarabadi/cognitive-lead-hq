# Sibling Docs: tools/brain-workbench/README.md | Decisions: tools/brain-workbench/DECISIONS.md
"""Loopback Starlette app for the Brain Review Workbench."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import secrets
import sys
from pathlib import Path

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse, Response, StreamingResponse
from starlette.routing import Route

HERE = Path(__file__).resolve().parent


def _namespace():
    """Load the hyphenated directory without occupying top-level module names."""
    key = "brain_workbench.ns"
    loaded = sys.modules.get(key)
    if loaded is not None:
        return loaded
    import importlib.util

    spec = importlib.util.spec_from_file_location(key, HERE / "ns.py")
    if spec is None or spec.loader is None:
        raise ImportError(key)
    module = importlib.util.module_from_spec(spec)
    sys.modules[key] = module
    spec.loader.exec_module(module)
    return module


_ns = _namespace()
ProjectAllowlist = _ns.load("allowlist").ProjectAllowlist
_auth = _ns.load("auth")
DEFAULT_USERS_PATH = _auth.DEFAULT_USERS_PATH
LoginRateLimiter = _auth.LoginRateLimiter
UserStore = _auth.UserStore
hash_session_token = _auth.hash_session_token
verify_csrf = _auth.verify_csrf
_clock = _ns.load("clock")
Clock = _clock.Clock
SystemClock = _clock.SystemClock
_parser = _ns.load("parser")
format_review_batch = _parser.format_review_batch
segment_brain_output = _parser.segment_brain_output
RunnerContext = _ns.load("runners.base").RunnerContext
GrokBrainRunner = _ns.load("runners.grok_runner").GrokBrainRunner
OpenCodeBrainRunner = _ns.load("runners.opencode_runner").OpenCodeBrainRunner
WorkbenchStore = _ns.load("storage").WorkbenchStore

REPO = HERE.parents[1]
CSP = (
    "default-src 'self'; script-src 'self'; style-src 'self'; "
    "img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; "
    "base-uri 'none'; form-action 'self'; object-src 'none'"
)
COMPOSER_FILES = {
    "openui-preview.js": "openui-preview.js",
    "theme.css": "theme.css",
    "vendor/bootstrap.min.css": "vendor/bootstrap.min.css",
    "vendor/bootstrap.bundle.min.js": "vendor/bootstrap.bundle.min.js",
}
TARGET_TYPES = {"text_quote", "openui_block", "mermaid_block", "xml_block"}
LOOPBACK_HOSTS = {"127.0.0.1", "::1", "localhost"}


class WorkbenchState:
    """Process-wide dependencies for one workbench server."""

    def __init__(
        self,
        store: WorkbenchStore,
        user_store: UserStore,
        allowlist: ProjectAllowlist,
        runners: dict,
        clock: Clock,
        secure_cookies: bool,
        max_concurrency: int,
        composer_dir: Path,
        static_dir: Path,
    ) -> None:
        self.store = store
        self.user_store = user_store
        self.allowlist = allowlist
        self.runners = runners
        self.clock = clock
        self.secure_cookies = secure_cookies
        self.semaphore = asyncio.Semaphore(max_concurrency)
        self.limiter = LoginRateLimiter(clock)
        self.composer_dir = composer_dir
        self.static_dir = static_dir
        self.active: set[str] = set()


def assert_loopback_host(host: str, allow_non_loopback: bool) -> None:
    """Refuse a public bind unless the operator passed the explicit flag."""
    if allow_non_loopback:
        return
    if host not in LOOPBACK_HOSTS:
        raise SystemExit(
            f"refusing non-loopback host {host}; pass --allow-non-loopback to override"
        )


class _SseResponse(StreamingResponse):
    """SSE body whose disconnect check does not share a blocked receive call.

    Starlette streams below ASGI spec 2.4 also wait on ``receive()`` for
    ``http.disconnect``. httpx only emits that message after the body finishes,
    so a second waiter inside the body never lets the body finish. This response
    takes the spec 2.4 path and leaves disconnect polling to the turn watcher.
    """

    async def __call__(self, scope, receive, send) -> None:
        patched = dict(scope)
        asgi = dict(patched.get("asgi") or {})
        asgi["spec_version"] = "2.4"
        patched["asgi"] = asgi
        await super().__call__(patched, receive, send)


def _security(response: Response, path: str) -> Response:
    """Attach the strict CSP and, on API routes, no-store."""
    response.headers["Content-Security-Policy"] = CSP
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    if path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


def _json(payload: dict, status: int = 200, path: str = "/api/") -> JSONResponse:
    return _security(JSONResponse(payload, status_code=status), path)


def _client_ip(request: Request) -> str:
    if request.client is None:
        return "unknown"
    return request.client.host or "unknown"


def _auth_row(request: Request, state: WorkbenchState) -> dict | None:
    raw = request.cookies.get("wb_session")
    if not raw:
        return None
    return state.store.get_auth_session(hash_session_token(raw))


def _profile(state: WorkbenchState, row: dict) -> dict | None:
    """Merge the cookie session with the live user record. Disabled users return None."""
    data = state.user_store.load()
    if not data.get("auth_enabled"):
        return None
    match = None
    for user in data.get("users") or []:
        if isinstance(user, dict) and user.get("username") == row["username"]:
            match = user
            break
    if match is None or match.get("enabled") is False:
        return None
    projects = match.get("allowed_projects") or []
    allowed = [str(item) for item in projects] if isinstance(projects, list) else []
    return {
        "username": row["username"],
        "role": row["role"],
        "csrf_token": row["csrf_token"],
        "allowed_projects": allowed,
    }


async def _body(request: Request) -> dict:
    try:
        payload = await request.json()
    except json.JSONDecodeError:
        return {}
    return payload if isinstance(payload, dict) else {}


def _require(request: Request, state: WorkbenchState, mutate: bool) -> tuple[dict | None, JSONResponse | None]:
    """Return the profile, or a 401/403 response."""
    row = _auth_row(request, state)
    if row is None:
        return None, _json({"error": "unauthenticated"}, 401)
    profile = _profile(state, row)
    if profile is None:
        state.store.delete_auth_session(row["token_hash"])
        return None, _json({"error": "unauthenticated"}, 401)
    if mutate and not verify_csrf(row["csrf_token"], request.headers.get("x-csrf-token")):
        return None, _json({"error": "csrf"}, 403)
    return profile, None


async def health(_: Request) -> JSONResponse:
    """Unauthenticated liveness probe. It returns no host details."""
    return _json({"status": "ok"}, path="/api/health")


def _page(state: WorkbenchState) -> Response:
    index = state.static_dir / "index.html"
    if not index.is_file():
        return _security(Response("workbench static missing", status_code=404), "/")
    return _security(FileResponse(index), "/")


def _static_file(state: WorkbenchState, relative: str) -> Response:
    """Serve one file from static/ after rejecting traversal."""
    root = state.static_dir.resolve()
    candidate = (root / relative).resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        return _security(Response(status_code=404), "/static/")
    if not candidate.is_file():
        return _security(Response(status_code=404), "/static/")
    return _security(FileResponse(candidate), "/static/")


def _composer_file(state: WorkbenchState, relative: str) -> Response:
    """Serve one allowlisted Prompt Composer asset. Other names are 404."""
    mapped = COMPOSER_FILES.get(relative)
    if mapped is None:
        return _security(Response(status_code=404), "/composer/")
    candidate = (state.composer_dir / mapped).resolve()
    root = state.composer_dir.resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        return _security(Response(status_code=404), "/composer/")
    if not candidate.is_file():
        return _security(Response(status_code=404), "/composer/")
    return _security(FileResponse(candidate), "/composer/")


def create_app(
    store: WorkbenchStore,
    user_store: UserStore,
    allowlist: ProjectAllowlist,
    runners: dict,
    clock: Clock,
    secure_cookies: bool = False,
    max_concurrency: int = 2,
    composer_dir: Path | None = None,
    static_dir: Path | None = None,
) -> Starlette:
    """Build the ASGI app. Tests pass fakes for store, clock, and runners."""
    state = WorkbenchState(
        store,
        user_store,
        allowlist,
        runners,
        clock,
        secure_cookies,
        max_concurrency,
        composer_dir or (REPO / "tools" / "prompt-composer"),
        static_dir or (HERE / "static"),
    )

    async def index(_: Request) -> Response:
        return _page(state)

    async def static_route(request: Request) -> Response:
        return _static_file(state, request.path_params["path"])

    async def composer_route(request: Request) -> Response:
        return _composer_file(state, request.path_params["path"])

    async def login(request: Request) -> JSONResponse:
        body = await _body(request)
        username = str(body.get("username") or "")
        password = str(body.get("password") or "")
        ip = _client_ip(request)
        allowed, retry_after = state.limiter.check(ip, username)
        if not allowed:
            response = _json({"error": "rate_limited"}, 429)
            response.headers["Retry-After"] = str(retry_after)
            return response
        user = state.user_store.authenticate(username, password)
        if user is None:
            state.limiter.record_failure(ip, username)
            return _json({"error": "invalid_login"}, 401)
        state.limiter.clear(ip, username)
        raw = secrets.token_urlsafe(32)
        csrf = secrets.token_urlsafe(24)
        state.store.create_auth_session(
            hash_session_token(raw),
            username,
            str(user.get("role") or "viewer"),
            csrf,
        )
        response = _json(
            {"username": username, "role": user.get("role") or "viewer", "csrf_token": csrf}
        )
        secure = state.secure_cookies or request.headers.get("x-forwarded-proto") == "https"
        response.set_cookie(
            "wb_session",
            raw,
            httponly=True,
            samesite="lax",
            path="/",
            secure=secure,
        )
        return response

    async def logout(request: Request) -> JSONResponse:
        profile, error = _require(request, state, mutate=True)
        if error is not None:
            return error
        raw = request.cookies.get("wb_session") or ""
        state.store.delete_auth_session(hash_session_token(raw))
        response = _json({"ok": True})
        response.delete_cookie("wb_session", path="/")
        return response

    async def me(request: Request) -> JSONResponse:
        profile, error = _require(request, state, mutate=False)
        if error is not None or profile is None:
            return error or _json({"error": "unauthenticated"}, 401)
        return _json(
            {
                "username": profile["username"],
                "role": profile["role"],
                "csrf_token": profile["csrf_token"],
                "runners": list(state.runners.keys()),
            }
        )

    async def projects(request: Request) -> JSONResponse:
        profile, error = _require(request, state, mutate=False)
        if error is not None or profile is None:
            return error or _json({"error": "unauthenticated"}, 401)
        visible = state.allowlist.projects_for_user(profile["allowed_projects"])
        return _json(
            {"projects": [{"project_id": item.project_id, "name": item.name} for item in visible]}
        )

    async def sessions_collection(request: Request) -> JSONResponse:
        if request.method == "POST":
            return await create_session(request)
        return await list_sessions(request)

    async def list_sessions(request: Request) -> JSONResponse:
        profile, error = _require(request, state, mutate=False)
        if error is not None or profile is None:
            return error or _json({"error": "unauthenticated"}, 401)
        project_id = request.query_params.get("project_id") or ""
        if state.allowlist.resolve_project_id(project_id, profile["allowed_projects"]) is None:
            return _json({"error": "forbidden_project"}, 403)
        rows = state.store.list_sessions(profile["username"], project_id)
        return _json({"sessions": rows})

    async def create_session(request: Request) -> JSONResponse:
        profile, error = _require(request, state, mutate=True)
        if error is not None or profile is None:
            return error or _json({"error": "unauthenticated"}, 401)
        body = await _body(request)
        project_id = str(body.get("project_id") or "")
        runner = str(body.get("runner") or "")
        if state.allowlist.resolve_project_id(project_id, profile["allowed_projects"]) is None:
            return _json({"error": "forbidden_project"}, 403)
        if runner not in state.runners:
            return _json({"error": "unknown_runner"}, 400)
        title = str(body.get("title") or "New session")
        created = state.store.create_session(profile["username"], project_id, runner, title)
        return _json({"session": created}, 201)

    def _owned(profile: dict, session_id: str) -> tuple[dict | None, JSONResponse | None]:
        row = state.store.get_session(session_id, profile["username"])
        if row is None:
            return None, _json({"error": "not_found"}, 404)
        if state.allowlist.resolve_project_id(row["project_id"], profile["allowed_projects"]) is None:
            return None, _json({"error": "forbidden_project"}, 403)
        return row, None

    async def get_session(request: Request) -> JSONResponse:
        profile, error = _require(request, state, mutate=False)
        if error is not None or profile is None:
            return error or _json({"error": "unauthenticated"}, 401)
        session, owned_error = _owned(profile, request.path_params["session_id"])
        if owned_error is not None or session is None:
            return owned_error or _json({"error": "not_found"}, 404)
        turns = []
        for turn in state.store.list_turns(session["id"]):
            item = dict(turn)
            if turn["role"] == "assistant":
                item["segments"] = segment_brain_output(turn["raw_text"] or "")
            turns.append(item)
        return _json(
            {
                "session": session,
                "turns": turns,
                "comments": state.store.list_comments(session["id"]),
            }
        )

    async def post_turn(request: Request) -> Response:
        profile, error = _require(request, state, mutate=True)
        if error is not None or profile is None:
            return error or _json({"error": "unauthenticated"}, 401)
        session, owned_error = _owned(profile, request.path_params["session_id"])
        if owned_error is not None or session is None:
            return owned_error or _json({"error": "not_found"}, 404)
        body = await _body(request)
        runner_name = str(body.get("runner") or session["runner"])
        if runner_name not in state.runners:
            return _json({"error": "unknown_runner"}, 400)
        project = state.allowlist.resolve_project_id(session["project_id"], profile["allowed_projects"])
        if project is None:
            return _json({"error": "forbidden_project"}, 403)
        comment_ids = body.get("comment_ids") or []
        if not isinstance(comment_ids, list):
            return _json({"error": "bad_comment_ids"}, 400)
        prompt = str(body.get("prompt") or "")
        if comment_ids and not prompt.strip():
            pending = [
                item
                for item in state.store.list_comments(session["id"], status="pending")
                if item["id"] in comment_ids
            ]
            if not pending:
                return _json({"error": "no_pending_comments"}, 400)
            intro = str(body.get("intro_note") or "")
            prompt = format_review_batch(pending, intro)
        if not prompt.strip():
            return _json({"error": "empty_prompt"}, 400)
        if session["id"] in state.active:
            return _json({"error": "already_streaming"}, 409)
        prior_history = state.store.list_turns(session["id"])
        if runner_name != session["runner"]:
            effective_cli_session_id = None
            state.store.update_session_runner(session["id"], runner_name, None)
        else:
            effective_cli_session_id = session.get("cli_session_id")
        state.active.add(session["id"])
        user_turn = state.store.add_turn(session["id"], "user", prompt, "done")
        if comment_ids:
            state.store.mark_comments_sent(session["id"], [str(item) for item in comment_ids], user_turn["id"])
        assistant = state.store.add_turn(session["id"], "assistant", "", "streaming")

        async def events():
            cancel_event = asyncio.Event()
            chunks: list[str] = []
            exit_code = 0
            status = "done"
            error_message = None

            async def _watch_disconnect() -> None:
                while not cancel_event.is_set():
                    if await request.is_disconnected():
                        cancel_event.set()
                        break
                    await asyncio.sleep(0.2)

            watch_task = asyncio.create_task(_watch_disconnect())
            try:
                async with state.semaphore:
                    yield _sse("meta", {"session_id": session["id"], "turn_id": assistant["id"]})
                    context = RunnerContext(
                        session_id=session["id"],
                        project_name=project.name,
                        project_root=project.root,
                        cli_session_id=effective_cli_session_id,
                        history=prior_history,
                    )
                    async for event in state.runners[runner_name].stream_turn(prompt, context, cancel_event):
                        if cancel_event.is_set():
                            status = "cancelled"
                            break
                        if event.kind == "session" and event.cli_session_id:
                            state.store.update_cli_session_id(session["id"], event.cli_session_id)
                        elif event.kind == "chunk":
                            chunks.append(event.text)
                            yield _sse("chunk", {"text": event.text})
                        elif event.kind == "error":
                            status = "cancelled" if event.exit_code == 130 else "error"
                            exit_code = event.exit_code or 1
                            error_message = event.text
                            yield _sse("error", {"message": event.text, "exit_code": exit_code})
                            break
                        elif event.kind == "done":
                            exit_code = event.exit_code if event.exit_code is not None else 0
                            if exit_code not in (0, None):
                                status = "error"
                                error_message = event.text or f"runner exited with code {exit_code}"
                                yield _sse(
                                    "error",
                                    {"message": error_message, "exit_code": exit_code},
                                )
                    if status == "error" and comment_ids:
                        state.store.restore_comments_pending(
                            session["id"], [str(item) for item in comment_ids]
                        )
                    state.store.update_turn_result(
                        assistant["id"], "".join(chunks), status, exit_code, error_message
                    )
                    if status == "done":
                        yield _sse("done", {"turn_id": assistant["id"], "exit_code": exit_code})
            finally:
                cancel_event.set()
                watch_task.cancel()
                # Waiting on the task object re-raises its cancellation into this
                # generator and skips the terminal SSE chunk. wait() only joins.
                await asyncio.wait([watch_task], timeout=1.0)
                state.active.discard(session["id"])

        response = _SseResponse(events(), media_type="text/event-stream")
        return _security(response, "/api/sessions")

    async def add_comment(request: Request) -> JSONResponse:
        profile, error = _require(request, state, mutate=True)
        if error is not None or profile is None:
            return error or _json({"error": "unauthenticated"}, 401)
        session, owned_error = _owned(profile, request.path_params["session_id"])
        if owned_error is not None or session is None:
            return owned_error or _json({"error": "not_found"}, 404)
        body = await _body(request)
        target = str(body.get("target_type") or "")
        text = str(body.get("comment_text") or "").strip()
        if target not in TARGET_TYPES or not text:
            return _json({"error": "invalid_comment"}, 400)
        try:
            block_index = int(body.get("block_index"))
        except (ValueError, TypeError):
            return _json({"error": "invalid_comment"}, 400)
        turn_id = str(body.get("turn_id") or "").strip()
        if not state.store.turn_belongs_to_session(session["id"], turn_id):
            return _json({"error": "invalid_turn"}, 400)
        created = state.store.add_comment(
            session["id"],
            turn_id,
            target,
            block_index,
            str(body.get("quote_text") or ""),
            text,
        )
        return _json({"comment": created}, 201)

    async def patch_comment(request: Request) -> JSONResponse:
        profile, error = _require(request, state, mutate=True)
        if error is not None or profile is None:
            return error or _json({"error": "unauthenticated"}, 401)
        session, owned_error = _owned(profile, request.path_params["session_id"])
        if owned_error is not None or session is None:
            return owned_error or _json({"error": "not_found"}, 404)
        body = await _body(request)
        text = str(body.get("comment_text") or "").strip()
        if not text:
            return _json({"error": "invalid_comment"}, 400)
        updated = state.store.update_comment_text(
            session["id"], request.path_params["comment_id"], text
        )
        if updated is None:
            return _json({"error": "not_found"}, 404)
        return _json({"comment": updated})

    async def comment_item(request: Request) -> JSONResponse:
        if request.method == "DELETE":
            return await delete_comment(request)
        return await patch_comment(request)

    async def delete_comment(request: Request) -> JSONResponse:
        profile, error = _require(request, state, mutate=True)
        if error is not None or profile is None:
            return error or _json({"error": "unauthenticated"}, 401)
        session, owned_error = _owned(profile, request.path_params["session_id"])
        if owned_error is not None or session is None:
            return owned_error or _json({"error": "not_found"}, 404)
        removed = state.store.delete_comment(session["id"], request.path_params["comment_id"])
        if not removed:
            return _json({"error": "not_found"}, 404)
        return _json({"ok": True})

    async def restore_comments(request: Request) -> JSONResponse:
        profile, error = _require(request, state, mutate=True)
        if error is not None or profile is None:
            return error or _json({"error": "unauthenticated"}, 401)
        session, owned_error = _owned(profile, request.path_params["session_id"])
        if owned_error is not None or session is None:
            return owned_error or _json({"error": "not_found"}, 404)
        body = await _body(request)
        ids = body.get("comment_ids") or []
        if not isinstance(ids, list):
            return _json({"error": "bad_comment_ids"}, 400)
        state.store.restore_comments_pending(session["id"], [str(item) for item in ids])
        return _json({"ok": True})

    routes = [
        Route("/", index),
        Route("/static/{path:path}", static_route),
        Route("/composer/{path:path}", composer_route),
        Route("/api/health", health),
        Route("/api/auth/login", login, methods=["POST"]),
        Route("/api/auth/logout", logout, methods=["POST"]),
        Route("/api/auth/me", me),
        Route("/api/projects", projects),
        Route("/api/sessions", sessions_collection, methods=["GET", "POST"]),
        Route("/api/sessions/{session_id}", get_session),
        Route("/api/sessions/{session_id}/turns", post_turn, methods=["POST"]),
        Route("/api/sessions/{session_id}/comments", add_comment, methods=["POST"]),
        Route(
            "/api/sessions/{session_id}/comments/{comment_id}",
            comment_item,
            methods=["PATCH", "DELETE"],
        ),
        Route("/api/sessions/{session_id}/comments/restore", restore_comments, methods=["POST"]),
    ]
    return Starlette(routes=routes)


def _sse(event: str, payload: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(payload)}\n\n"


def main(argv: list[str] | None = None) -> int:
    """Bind uvicorn on loopback unless --allow-non-loopback is set."""
    parser = argparse.ArgumentParser(description="Brain Review Workbench")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8110)
    parser.add_argument("--allow-non-loopback", action="store_true")
    parser.add_argument("--users-config", default=str(DEFAULT_USERS_PATH))
    parser.add_argument("--db-path", default="")
    parser.add_argument("--projects", action="append", default=[])
    parser.add_argument("--secure-cookies", action="store_true")
    args = parser.parse_args(argv)
    assert_loopback_host(args.host, args.allow_non_loopback)
    import uvicorn

    user_store = UserStore(Path(args.users_config))
    db_path = Path(args.db_path) if args.db_path else Path.home() / ".local" / "state" / "brain-workbench" / "workbench.sqlite"
    store = WorkbenchStore(db_path, SystemClock())
    env_value = os.pathsep.join(args.projects) if args.projects else os.environ.get("WORKBENCH_PROJECTS")
    roots: list[str] = []
    for user in user_store.load().get("users") or []:
        if isinstance(user, dict):
            roots.extend(str(item) for item in (user.get("allowed_projects") or []))
    allowlist = ProjectAllowlist.from_config(env_value, roots)
    runners = {
        "oc-brain": OpenCodeBrainRunner(repo_root=REPO),
        "grok-brain": GrokBrainRunner(repo_root=REPO),
    }
    app = create_app(
        store,
        user_store,
        allowlist,
        runners,
        SystemClock(),
        secure_cookies=args.secure_cookies,
    )
    uvicorn.run(app, host=args.host, port=args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

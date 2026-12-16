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
from starlette.routing import Route, WebSocketRoute
from starlette.websockets import WebSocket, WebSocketDisconnect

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
_agy = _ns.load("runners.agy_runner")
AgyBrainRunner = _agy.AgyBrainRunner
list_saved_agy_conversations = _agy.list_saved_agy_conversations
is_conversation_active = _agy.is_conversation_active
validate_conversation_id = _agy.validate_conversation_id
derive_session_title = _ns.load("storage").derive_session_title
WorkbenchStore = _ns.load("storage").WorkbenchStore
_history = _ns.load("cli_history")
_hub_mod = _ns.load("turn_hub")
TurnHub = _hub_mod.TurnHub
_log = _ns.load("logutil")
_MODEL_RE = __import__("re").compile(r"^[A-Za-z0-9._/:+-]{1,80}$")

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
        agy_lister,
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
        self.agy_lister = agy_lister
        self.active: set[str] = set()
        self.turn_hub = TurnHub()
        self.history_loader = None
        self.account_cache: tuple[float, dict] | None = None
        self.usage_notes: dict[tuple[str, str], tuple[str, dict]] = {}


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


def _is_effective_https(scope: dict) -> bool:
    """Return True when the direct ASGI scheme or leftmost X-Forwarded-Proto hop is HTTPS."""
    # Direct TLS termination populates ASGI scope["scheme"] == "https".
    if str(scope.get("scheme") or "").strip().lower() == "https":
        return True
    # Behind chained proxies (Cloudflare -> Caddy -> uvicorn), the leftmost
    # non-empty X-Forwarded-Proto value identifies the client-facing hop.
    for raw_key, raw_value in scope.get("headers") or []:
        if raw_key.lower() == b"x-forwarded-proto":
            first_hop = raw_value.split(b",", 1)[0].strip().lower()
            if first_hop:
                return first_hop == b"https"
    return False


class _HstsMiddleware:
    """Add HSTS only when the effective scheme is HTTPS, direct or forwarded."""

    def __init__(self, app) -> None:
        """Wrap one ASGI app."""
        self.app = app

    async def __call__(self, scope, receive, send) -> None:
        """Pass the request through, adding HSTS to HTTPS responses."""
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return
        if not _is_effective_https(scope):
            await self.app(scope, receive, send)
            return

        async def send_with_hsts(message) -> None:
            """Append HSTS to the response start message."""
            if message.get("type") == "http.response.start":
                kept = [
                    (key, value)
                    for key, value in message.get("headers", [])
                    if key.lower() != b"strict-transport-security"
                ]
                kept.append(
                    (
                        b"strict-transport-security",
                        b"max-age=31536000; includeSubDomains",
                    )
                )
                message = dict(message)
                message["headers"] = kept
            await send(message)

        await self.app(scope, receive, send_with_hsts)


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


def _require(
    request: Request, state: WorkbenchState, mutate: bool
) -> tuple[dict | None, JSONResponse | None]:
    """Return the profile, or a 401/403 response."""
    row = _auth_row(request, state)
    if row is None:
        return None, _json({"error": "unauthenticated"}, 401)
    profile = _profile(state, row)
    if profile is None:
        state.store.delete_auth_session(row["token_hash"])
        return None, _json({"error": "unauthenticated"}, 401)
    if mutate and not verify_csrf(
        row["csrf_token"], request.headers.get("x-csrf-token")
    ):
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
    response = _security(FileResponse(candidate), "/static/")
    response.headers["Cache-Control"] = "no-store"
    return response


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


def load_saved_history(runner: str, cli_session_id: str) -> dict:
    """Load a saved transcript from disk or from `opencode session export`."""
    empty = {
        "turns": [],
        "model": "",
        "variant": "",
        "usage": {},
        "context_window": None,
        "note": "unknown runner",
    }
    if not _history.safe_cli_id(cli_session_id):
        empty["note"] = "invalid conversation id"
        return empty
    home = Path.home()
    if runner == "agy-brain":
        return _history.read_agy_transcript(
            home
            / ".gemini"
            / "antigravity-cli"
            / "conversations"
            / f"{cli_session_id}.db"
        )
    if runner == "grok-brain":
        found = _history.find_grok_session_dir(
            home / ".grok" / "sessions", cli_session_id
        )
        if found is None:
            empty["note"] = "conversation file is missing"
            return empty
        return _history.read_grok_transcript(found)
    if runner == "oc-brain":
        import subprocess

        try:
            proc = subprocess.run(
                ["opencode", "session", "export", cli_session_id],
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            empty["note"] = f"opencode export failed: {exc}"
            return empty
        if proc.returncode != 0 or not proc.stdout.strip():
            empty["note"] = "opencode export returned no transcript"
            return empty
        try:
            payload = json.loads(proc.stdout)
        except json.JSONDecodeError:
            empty["note"] = "opencode export was not JSON"
            return empty
        if not isinstance(payload, dict):
            empty["note"] = "opencode export was not JSON"
            return empty
        return _history.parse_opencode_export(payload)
    return empty


def _list_cli_rows(runner: str) -> list[dict]:
    """List grok or OpenCode sessions. Failures raise for the route to map to 503."""
    import subprocess

    if runner == "grok-brain":
        proc = subprocess.run(
            ["grok", "sessions", "list", "--all", "-n", "40"],
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr.strip() or "grok sessions list failed")
        return _history.parse_grok_session_table(proc.stdout)
    if runner == "oc-brain":
        proc = subprocess.run(
            ["opencode", "session", "list", "--format", "json", "-n", "40"],
            capture_output=True,
            text=True,
            timeout=25,
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr.strip() or "opencode session list failed")
        try:
            payload = json.loads(proc.stdout or "[]")
        except json.JSONDecodeError as exc:
            raise RuntimeError("opencode session list was not JSON") from exc
        return _history.parse_opencode_session_list(payload)
    return []


def _probe_account() -> dict:
    """Best-effort model lists and agy quota. A missing CLI becomes a note, not a crash."""
    import subprocess

    def run(argv: list[str], timeout: int) -> str:
        try:
            proc = subprocess.run(
                argv, capture_output=True, text=True, timeout=timeout, check=False
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            return f"error: {exc}"
        if proc.returncode != 0:
            return "error: " + (proc.stderr or proc.stdout or "failed").strip()[:300]
        return proc.stdout

    agy_models = [
        line.split("\t", 1)[0].strip()
        for line in run(["agy", "models"], 30).splitlines()
        if "\t" in line and not line.lower().startswith("fetch")
    ]
    grok_models = [
        line.strip(" *-")
        for line in run(["grok", "models"], 20).splitlines()
        if line.strip().startswith(("*", "-")) and "grok-" in line
    ]
    oc_text = run(["opencode", "models"], 25)
    oc_models = [
        line.strip()
        for line in oc_text.splitlines()
        if "/" in line and " " not in line.strip()
    ]
    quota: list[dict] = []
    quota_note = ""
    usage_text = run(["agy", "usage", "--json"], 20)
    if usage_text.startswith("error:"):
        quota_note = usage_text
    else:
        try:
            quota = _history.parse_agy_usage(json.loads(usage_text))
        except json.JSONDecodeError:
            quota_note = "agy usage was not JSON"
    window_note = "The CLIs did not report a context-window size. Token totals are shown on the open chat."
    return {
        "quota": quota,
        "quota_note": quota_note,
        "context_note": window_note,
        "runners": {
            "agy-brain": {
                "models": agy_models,
                "variants": ["", "low", "medium", "high", "xhigh", "max"],
            },
            "grok-brain": {
                "models": grok_models,
                "variants": ["", "low", "medium", "high"],
            },
            "oc-brain": {
                "models": oc_models,
                "variants": ["", "low", "medium", "high", "max"],
            },
        },
    }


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
    agy_lister=None,
    history_loader=None,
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
        agy_lister or list_saved_agy_conversations,
    )
    state.history_loader = history_loader or load_saved_history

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
            _log.log("login_limited", username=username, ip=ip)
            response = _json({"error": "rate_limited"}, 429)
            response.headers["Retry-After"] = str(retry_after)
            return response
        user = state.user_store.authenticate(username, password)
        if user is None:
            _log.log("login_failed", username=username, ip=ip)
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
            {
                "username": username,
                "role": user.get("role") or "viewer",
                "csrf_token": csrf,
            }
        )
        secure = (
            state.secure_cookies or request.headers.get("x-forwarded-proto") == "https"
        )
        response.set_cookie(
            "wb_session",
            raw,
            httponly=True,
            samesite="lax",
            path="/",
            secure=secure,
        )
        _log.log("login_ok", username=username, secure_cookie=secure)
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
            {
                "projects": [
                    {"project_id": item.project_id, "name": item.name}
                    for item in visible
                ]
            }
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
        if (
            state.allowlist.resolve_project_id(project_id, profile["allowed_projects"])
            is None
        ):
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
        if (
            state.allowlist.resolve_project_id(project_id, profile["allowed_projects"])
            is None
        ):
            return _json({"error": "forbidden_project"}, 403)
        if runner not in state.runners:
            return _json({"error": "unknown_runner"}, 400)
        title = str(body.get("title") or "New session")
        created = state.store.create_session(
            profile["username"], project_id, runner, title
        )
        pref = state.store.get_runner_pref(profile["username"], runner)
        if pref["model"] or pref["variant"]:
            updated = state.store.set_session_model(
                created["id"], profile["username"], pref["model"], pref["variant"]
            )
            if updated is not None:
                created = updated
        _log.log(
            "session_created",
            username=profile["username"],
            session_id=created["id"],
            runner=runner,
            project_id=project_id,
        )
        return _json({"session": created}, 201)

    def _owned(
        profile: dict, session_id: str
    ) -> tuple[dict | None, JSONResponse | None]:
        row = state.store.get_session(session_id, profile["username"])
        if row is None:
            return None, _json({"error": "not_found"}, 404)
        if (
            state.allowlist.resolve_project_id(
                row["project_id"], profile["allowed_projects"]
            )
            is None
        ):
            return None, _json({"error": "forbidden_project"}, 403)
        return row, None

    async def session_item(request: Request) -> JSONResponse:
        if request.method == "PATCH":
            return await rename_session(request)
        return await get_session(request)

    async def rename_session(request: Request) -> JSONResponse:
        """Set a custom title. Empty and over-long titles are rejected."""
        profile, error = _require(request, state, mutate=True)
        if error is not None or profile is None:
            return error or _json({"error": "unauthenticated"}, 401)
        session, owned_error = _owned(profile, request.path_params["session_id"])
        if owned_error is not None or session is None:
            return owned_error or _json({"error": "not_found"}, 404)
        body = await _body(request)
        title = str(body.get("title") or "").strip()
        if not title or len(title) > 120:
            return _json({"error": "invalid_title"}, 400)
        updated = state.store.rename_session(
            session["id"], profile["username"], title, custom=True
        )
        if updated is None:
            return _json({"error": "not_found"}, 404)
        return _json({"session": updated})

    async def agy_conversations(request: Request) -> JSONResponse:
        """List saved agy chats. q filters title and id. The lister is injectable."""
        profile, error = _require(request, state, mutate=False)
        if error is not None or profile is None:
            return error or _json({"error": "unauthenticated"}, 401)
        runner = state.runners.get("agy-brain")
        executable = getattr(runner, "executable", "agy")
        try:
            rows = await state.agy_lister(executable)
        except Exception:
            _log.log("agy_list_failed", username=profile["username"])
            return _json({"error": "agy_unavailable"}, 503)
        query = (request.query_params.get("q") or "").strip().lower()
        if query:
            rows = [
                item
                for item in rows
                if query in str(item.get("title") or "").lower()
                or query in str(item.get("conversation_id") or "").lower()
            ]
        return _json({"conversations": rows})

    async def import_agy(request: Request) -> JSONResponse:
        """Attach an idle saved agy conversation. Active ids return 409."""
        profile, error = _require(request, state, mutate=True)
        if error is not None or profile is None:
            return error or _json({"error": "unauthenticated"}, 401)
        body = await _body(request)
        project_id = str(body.get("project_id") or "")
        conversation_id = str(body.get("conversation_id") or "").strip()
        if (
            state.allowlist.resolve_project_id(project_id, profile["allowed_projects"])
            is None
        ):
            return _json({"error": "forbidden_project"}, 403)
        if not validate_conversation_id(conversation_id):
            return _json({"error": "invalid_conversation"}, 400)
        if is_conversation_active(conversation_id):
            return _json({"error": "conversation_active"}, 409)
        runner = state.runners.get("agy-brain")
        executable = getattr(runner, "executable", "agy")
        try:
            rows = await state.agy_lister(executable)
        except Exception:
            return _json({"error": "agy_unavailable"}, 503)
        match = next(
            (item for item in rows if item.get("conversation_id") == conversation_id),
            None,
        )
        if match is None:
            return _json({"error": "conversation_not_found"}, 404)
        if match.get("active"):
            return _json({"error": "conversation_active"}, 409)
        existing = state.store.find_session_by_cli_id(
            profile["username"], project_id, "agy-brain", conversation_id
        )
        if existing is not None:
            return _json({"session": existing})
        title = (
            str(body.get("title") or match.get("title") or "New session").strip()
            or "New session"
        )
        if len(title) > 120:
            title = title[:117].rstrip() + "..."
        created = state.store.create_session(
            profile["username"],
            project_id,
            "agy-brain",
            title,
            cli_session_id=conversation_id,
            cli_agent="cognitive-brain",
            title_custom=True,
        )
        _log.log(
            "agy_imported",
            username=profile["username"],
            session_id=created["id"],
            conversation_id=conversation_id,
        )
        return _json({"session": created}, 201)

    async def get_session(request: Request) -> JSONResponse:
        profile, error = _require(request, state, mutate=False)
        if error is not None or profile is None:
            return error or _json({"error": "unauthenticated"}, 401)
        session, owned_error = _owned(profile, request.path_params["session_id"])
        if owned_error is not None or session is None:
            return owned_error or _json({"error": "not_found"}, 404)
        history_note = ""
        cli_usage: dict = {}
        if not state.store.list_turns(session["id"]) and session.get("cli_session_id"):
            try:
                loaded = await asyncio.to_thread(
                    state.history_loader,
                    session["runner"],
                    str(session["cli_session_id"]),
                )
            except Exception as exc:
                loaded = {
                    "turns": [],
                    "note": f"history load failed: {type(exc).__name__}",
                }
            if not isinstance(loaded, dict):
                loaded = {"turns": [], "note": "history load failed"}
            history_note = str(loaded.get("note") or "")
            cli_usage = (
                loaded.get("usage") if isinstance(loaded.get("usage"), dict) else {}
            )
            for item in loaded.get("turns") or []:
                role = str(item.get("role") or "")
                text = str(item.get("text") or "")
                if role in {"user", "assistant"} and text:
                    state.store.add_turn(session["id"], role, text, "done")
            if cli_usage or history_note:
                state.usage_notes[
                    (session["runner"], str(session["cli_session_id"]))
                ] = (
                    history_note,
                    cli_usage,
                )
            if loaded.get("model") and not str(session.get("model") or ""):
                refreshed = state.store.set_session_model(
                    session["id"],
                    profile["username"],
                    str(loaded.get("model") or ""),
                    str(loaded.get("variant") or ""),
                )
                if refreshed is not None:
                    session = refreshed
        remembered = state.usage_notes.get(
            (session["runner"], str(session.get("cli_session_id") or ""))
        )
        if remembered and not cli_usage:
            history_note, cli_usage = remembered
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
                "history_note": history_note,
                "cli_usage": cli_usage,
                "context_window": None,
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
        project = state.allowlist.resolve_project_id(
            session["project_id"], profile["allowed_projects"]
        )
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
            _log.log("turn_rejected", session_id=session["id"], error="empty_prompt")
            return _json({"error": "empty_prompt"}, 400)
        if session["id"] in state.active:
            _log.log(
                "turn_rejected", session_id=session["id"], error="already_streaming"
            )
            return _json({"error": "already_streaming"}, 409)
        prior_history = state.store.list_turns(session["id"])
        if runner_name != session["runner"]:
            effective_cli_session_id = None
            effective_cli_agent = None
            state.store.update_session_runner(session["id"], runner_name, None, None)
        else:
            effective_cli_session_id = session.get("cli_session_id")
            effective_cli_agent = session.get("cli_agent")
        if (
            runner_name == "agy-brain"
            and effective_cli_session_id
            and is_conversation_active(str(effective_cli_session_id))
        ):
            _log.log(
                "turn_rejected", session_id=session["id"], error="conversation_active"
            )
            return _json({"error": "conversation_active"}, 409)
        current_title = str(session.get("title") or "")
        if (
            len(prior_history) == 0
            and not session.get("title_custom")
            and current_title.strip() in {"", "New session"}
        ):
            auto_title = derive_session_title(prompt)
            renamed = state.store.rename_session(
                session["id"], profile["username"], auto_title, custom=False
            )
            if renamed is not None:
                current_title = str(renamed.get("title") or auto_title)
        state.active.add(session["id"])
        user_turn = state.store.add_turn(session["id"], "user", prompt, "done")
        if comment_ids:
            state.store.mark_comments_sent(
                session["id"], [str(item) for item in comment_ids], user_turn["id"]
            )
        assistant = state.store.add_turn(session["id"], "assistant", "", "streaming")

        queue = state.turn_hub.subscribe(session["id"])
        cancel_event = state.turn_hub.cancel_event(session["id"])

        async def drive() -> None:
            """Run the CLI even if the browser socket drops. Stop sets cancel_event."""
            chunks: list[str] = []
            exit_code = 0
            status = "done"
            error_message = None
            try:
                async with state.semaphore:
                    state.turn_hub.publish(
                        session["id"],
                        {
                            "type": "meta",
                            "turn_id": assistant["id"],
                            "title": current_title,
                        },
                    )
                    pref = state.store.get_runner_pref(profile["username"], runner_name)
                    model = str(session.get("model") or "") or pref["model"]
                    variant = str(session.get("variant") or "") or pref["variant"]
                    context = RunnerContext(
                        session_id=session["id"],
                        project_name=project.name,
                        project_root=project.root,
                        cli_session_id=effective_cli_session_id,
                        history=prior_history,
                        cli_agent=effective_cli_agent,
                        model=model or None,
                        variant=variant or None,
                    )
                    _log.log(
                        "turn_start",
                        session_id=session["id"],
                        runner=runner_name,
                        prompt_chars=len(prompt),
                        history=len(prior_history),
                    )
                    try:
                        async for event in state.runners[runner_name].stream_turn(
                            prompt, context, cancel_event
                        ):
                            if cancel_event.is_set():
                                status = "cancelled"
                                break
                            if event.kind == "session" and event.cli_session_id:
                                state.store.update_cli_session_id(
                                    session["id"], event.cli_session_id
                                )
                            elif event.kind == "chunk":
                                chunks.append(event.text)
                                if len(chunks) % 12 == 0:
                                    state.store.update_turn_result(
                                        assistant["id"],
                                        "".join(chunks),
                                        "streaming",
                                        None,
                                        None,
                                    )
                                state.turn_hub.publish(
                                    session["id"], {"type": "chunk", "text": event.text}
                                )
                            elif event.kind == "error":
                                status = (
                                    "cancelled" if event.exit_code == 130 else "error"
                                )
                                exit_code = event.exit_code or 1
                                error_message = event.text
                                _log.log(
                                    "turn_error",
                                    session_id=session["id"],
                                    exit_code=exit_code,
                                    message=event.text,
                                )
                                state.turn_hub.publish(
                                    session["id"],
                                    {
                                        "type": "error",
                                        "message": event.text,
                                        "exit_code": exit_code,
                                    },
                                )
                                break
                            elif event.kind == "done":
                                exit_code = (
                                    event.exit_code
                                    if event.exit_code is not None
                                    else 0
                                )
                                if exit_code not in (0, None):
                                    status = "error"
                                    error_message = (
                                        event.text
                                        or f"runner exited with code {exit_code}"
                                    )
                                    state.turn_hub.publish(
                                        session["id"],
                                        {
                                            "type": "error",
                                            "message": error_message,
                                            "exit_code": exit_code,
                                        },
                                    )
                    except Exception as exc:
                        status = "error"
                        exit_code = 1
                        error_message = f"{type(exc).__name__}: {exc}"
                        _log.log(
                            "turn_exception",
                            session_id=session["id"],
                            message=error_message,
                        )
                        state.turn_hub.publish(
                            session["id"],
                            {"type": "error", "message": error_message, "exit_code": 1},
                        )
                    _log.log(
                        "turn_finish",
                        session_id=session["id"],
                        status=status,
                        exit_code=exit_code,
                        chars=sum(len(chunk) for chunk in chunks),
                        chunks=len(chunks),
                    )
                    if status == "error" and comment_ids:
                        state.store.restore_comments_pending(
                            session["id"], [str(item) for item in comment_ids]
                        )
                    state.store.update_turn_result(
                        assistant["id"],
                        "".join(chunks),
                        status,
                        exit_code,
                        error_message,
                    )
                    if status == "done":
                        state.turn_hub.publish(
                            session["id"],
                            {
                                "type": "done",
                                "turn_id": assistant["id"],
                                "exit_code": exit_code,
                            },
                        )
                    elif status == "cancelled":
                        state.turn_hub.publish(
                            session["id"],
                            {"type": "cancelled", "turn_id": assistant["id"]},
                        )
            finally:
                state.active.discard(session["id"])
                state.turn_hub.clear_turn(session["id"])
                state.turn_hub.publish(session["id"], {"type": "closed"})

        asyncio.create_task(drive())

        async def events():
            try:
                while True:
                    item = await queue.get()
                    if item.get("type") == "closed":
                        break
                    data = {
                        key: value
                        for key, value in item.items()
                        if key not in {"type", "seq", "session_id"}
                    }
                    yield _sse(str(item.get("type") or "message"), data)
            finally:
                state.turn_hub.unsubscribe(session["id"], queue)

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
        removed = state.store.delete_comment(
            session["id"], request.path_params["comment_id"]
        )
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

    async def client_log(request: Request) -> JSONResponse:
        """Store a short browser log line next to the server log."""
        profile, error = _require(request, state, mutate=True)
        if error is not None or profile is None:
            return error or _json({"error": "unauthenticated"}, 401)
        body = await _body(request)
        lines = body.get("lines") or []
        if not isinstance(lines, list):
            return _json({"error": "bad_log"}, 400)
        for item in lines[:20]:
            if not isinstance(item, dict):
                continue
            _log.log(
                "client",
                username=profile["username"],
                level=str(item.get("level") or "info")[:16],
                message=str(item.get("message") or "")[:500],
                detail=str(item.get("detail") or "")[:500],
            )
        return _json({"ok": True})

    async def debug_log(request: Request) -> JSONResponse:
        """Return the tail of the server log for the signed-in user."""
        profile, error = _require(request, state, mutate=False)
        if error is not None or profile is None:
            return error or _json({"error": "unauthenticated"}, 401)
        path = _log.log_path()
        return _json({"path": str(path) if path else "", "text": _log.tail(200)})

    async def cancel_turn(request: Request) -> JSONResponse:
        """Stop a running turn. Closing the page does not call this."""
        profile, error = _require(request, state, mutate=True)
        if error is not None or profile is None:
            return error or _json({"error": "unauthenticated"}, 401)
        session, owned_error = _owned(profile, request.path_params["session_id"])
        if owned_error is not None or session is None:
            return owned_error or _json({"error": "not_found"}, 404)
        state.turn_hub.request_cancel(session["id"])
        return _json({"ok": True})

    async def import_cli(request: Request) -> JSONResponse:
        """Attach a saved oc, grok, or agy conversation. Agy still refuses a live TUI."""
        profile, error = _require(request, state, mutate=True)
        if error is not None or profile is None:
            return error or _json({"error": "unauthenticated"}, 401)
        body = await _body(request)
        project_id = str(body.get("project_id") or "")
        runner = str(body.get("runner") or "")
        conversation_id = str(body.get("conversation_id") or "").strip()
        if (
            state.allowlist.resolve_project_id(project_id, profile["allowed_projects"])
            is None
        ):
            return _json({"error": "forbidden_project"}, 403)
        if runner not in state.runners:
            return _json({"error": "unknown_runner"}, 400)
        if not _history.safe_cli_id(conversation_id):
            return _json({"error": "invalid_conversation"}, 400)
        if runner == "agy-brain" and is_conversation_active(conversation_id):
            return _json({"error": "conversation_active"}, 409)
        existing = state.store.find_session_by_cli_id(
            profile["username"], project_id, runner, conversation_id
        )
        if existing is not None:
            return _json({"session": existing})
        title = str(body.get("title") or "Saved chat").strip() or "Saved chat"
        if len(title) > 120:
            title = title[:117].rstrip() + "..."
        created = state.store.create_session(
            profile["username"],
            project_id,
            runner,
            title,
            cli_session_id=conversation_id,
            cli_agent="cognitive-brain" if runner == "agy-brain" else None,
            title_custom=True,
        )
        _log.log(
            "cli_imported",
            username=profile["username"],
            session_id=created["id"],
            runner=runner,
            conversation_id=conversation_id,
        )
        return _json({"session": created}, 201)

    async def cli_conversations(request: Request) -> JSONResponse:
        """List saved chats for one runner. agy uses the injected lister."""
        profile, error = _require(request, state, mutate=False)
        if error is not None or profile is None:
            return error or _json({"error": "unauthenticated"}, 401)
        runner = request.query_params.get("runner") or ""
        if runner not in state.runners:
            return _json({"error": "unknown_runner"}, 400)
        query = (request.query_params.get("q") or "").strip().lower()
        try:
            if runner == "agy-brain":
                rows = await state.agy_lister(
                    getattr(state.runners.get("agy-brain"), "executable", "agy")
                )
            else:
                rows = await asyncio.to_thread(_list_cli_rows, runner)
        except Exception:
            return _json({"error": "cli_unavailable"}, 503)
        if query:
            rows = [
                item
                for item in rows
                if query in str(item.get("title") or "").lower()
                or query in str(item.get("conversation_id") or "").lower()
            ]
        return _json({"conversations": rows})

    async def account(request: Request) -> JSONResponse:
        """Quota, model list, and the signed-in user's saved model choice."""
        profile, error = _require(request, state, mutate=False)
        if error is not None or profile is None:
            return error or _json({"error": "unauthenticated"}, 401)
        now = asyncio.get_running_loop().time()
        cached = state.account_cache
        if cached is not None and now - cached[0] < 300:
            payload = dict(cached[1])
        else:
            payload = await asyncio.to_thread(_probe_account)
            state.account_cache = (now, payload)
            payload = dict(payload)
        prefs = {
            name: state.store.get_runner_pref(profile["username"], name)
            for name in state.runners
        }
        payload["preferences"] = prefs
        return _json(payload)

    async def apply_model(request: Request) -> JSONResponse:
        """Set the model and variant on one chat, or on every chat for that runner."""
        profile, error = _require(request, state, mutate=True)
        if error is not None or profile is None:
            return error or _json({"error": "unauthenticated"}, 401)
        body = await _body(request)
        runner = str(body.get("runner") or "")
        model = str(body.get("model") or "").strip()
        variant = str(body.get("variant") or "").strip()
        if runner not in state.runners:
            return _json({"error": "unknown_runner"}, 400)
        if model and _MODEL_RE.match(model) is None:
            return _json({"error": "invalid_model"}, 400)
        if not _history.allowed_variant(runner, variant):
            return _json({"error": "invalid_variant"}, 400)
        if body.get("apply_all"):
            state.store.set_runner_pref(profile["username"], runner, model, variant)
            count = state.store.apply_model_to_runner(
                profile["username"], runner, model, variant
            )
            return _json({"ok": True, "updated": count})
        session, owned_error = _owned(profile, str(body.get("session_id") or ""))
        if owned_error is not None or session is None:
            return owned_error or _json({"error": "not_found"}, 404)
        updated = state.store.set_session_model(
            session["id"], profile["username"], model, variant
        )
        return _json({"session": updated})

    async def live_socket(websocket: WebSocket) -> None:
        """Resume a turn after the network drops. Closing the socket does not stop the CLI."""
        raw = websocket.cookies.get("wb_session") or ""
        row = state.store.get_auth_session(hash_session_token(raw)) if raw else None
        profile = _profile(state, row) if row else None
        if profile is None:
            await websocket.close(code=4401)
            return
        await websocket.accept()
        queues: list[tuple[str, asyncio.Queue]] = []
        closed = asyncio.Event()
        send_lock = asyncio.Lock()

        async def send(payload: dict) -> None:
            async with send_lock:
                await websocket.send_json(payload)

        async def pump() -> None:
            """Drain live chunks immediately. A ping every 15 seconds keeps a quiet socket up."""
            last_ping = asyncio.get_running_loop().time()
            while not closed.is_set():
                sent = False
                for _session_id, queue in list(queues):
                    while not queue.empty():
                        item = queue.get_nowait()
                        sent = True
                        if item.get("type") == "closed":
                            continue
                        await send(item)
                now = asyncio.get_running_loop().time()
                if now - last_ping >= 15:
                    await send({"type": "ping"})
                    last_ping = now
                if not sent:
                    await asyncio.sleep(0.05)

        pump_task = asyncio.create_task(pump())
        try:
            while True:
                message = await websocket.receive_json()
                if not isinstance(message, dict):
                    continue
                kind = str(message.get("type") or "")
                session_id = str(message.get("session_id") or "")
                if kind == "resume" and session_id:
                    session, _owned_error = _owned(profile, session_id)
                    if session is None:
                        await send(
                            {
                                "type": "error",
                                "message": "not_found",
                                "session_id": session_id,
                            }
                        )
                        continue
                    # One socket holds one queue. A later resume drops the previous chat.
                    # Closing the socket still only unsubscribes. It does not cancel the CLI.
                    for old_id, old_queue in queues:
                        state.turn_hub.unsubscribe(old_id, old_queue)
                    queues.clear()
                    snap = state.turn_hub.snapshot(session_id)
                    queue = state.turn_hub.subscribe(session_id)
                    queues.append((session_id, queue))
                    await send(snap)
                elif kind == "cancel" and session_id:
                    if not verify_csrf(
                        profile["csrf_token"], str(message.get("csrf") or "")
                    ):
                        await send({"type": "error", "message": "bad_csrf"})
                        continue
                    session, _owned_error = _owned(profile, session_id)
                    if session is None:
                        continue
                    state.turn_hub.request_cancel(session_id)
                    await send({"type": "cancel_ack", "session_id": session_id})
        except (WebSocketDisconnect, RuntimeError):
            pass
        finally:
            closed.set()
            pump_task.cancel()
            await asyncio.wait([pump_task], timeout=1.0)
            for session_id, queue in queues:
                state.turn_hub.unsubscribe(session_id, queue)

    routes = [
        Route("/", index),
        Route("/static/{path:path}", static_route),
        Route("/composer/{path:path}", composer_route),
        Route("/api/health", health),
        Route("/api/debug/log", debug_log),
        Route("/api/debug/client", client_log, methods=["POST"]),
        Route("/api/auth/login", login, methods=["POST"]),
        Route("/api/auth/logout", logout, methods=["POST"]),
        Route("/api/auth/me", me),
        Route("/api/projects", projects),
        Route("/api/sessions", sessions_collection, methods=["GET", "POST"]),
        Route("/api/sessions/import-agy", import_agy, methods=["POST"]),
        Route("/api/sessions/import-cli", import_cli, methods=["POST"]),
        Route("/api/runners/agy/conversations", agy_conversations),
        Route("/api/runners/conversations", cli_conversations),
        Route("/api/account", account),
        Route("/api/account/model", apply_model, methods=["POST"]),
        Route("/api/sessions/{session_id}", session_item, methods=["GET", "PATCH"]),
        Route("/api/sessions/{session_id}/turns", post_turn, methods=["POST"]),
        Route("/api/sessions/{session_id}/cancel", cancel_turn, methods=["POST"]),
        WebSocketRoute("/api/ws", live_socket),
        Route("/api/sessions/{session_id}/comments", add_comment, methods=["POST"]),
        Route(
            "/api/sessions/{session_id}/comments/{comment_id}",
            comment_item,
            methods=["PATCH", "DELETE"],
        ),
        Route(
            "/api/sessions/{session_id}/comments/restore",
            restore_comments,
            methods=["POST"],
        ),
    ]
    app = Starlette(routes=routes)
    app.add_middleware(_HstsMiddleware)
    app.state.turn_hub = state.turn_hub
    return app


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
    db_path = (
        Path(args.db_path)
        if args.db_path
        else Path.home() / ".local" / "state" / "brain-workbench" / "workbench.sqlite"
    )
    store = WorkbenchStore(db_path, SystemClock())
    env_value = (
        os.pathsep.join(args.projects)
        if args.projects
        else os.environ.get("WORKBENCH_PROJECTS")
    )
    roots: list[str] = []
    for user in user_store.load().get("users") or []:
        if isinstance(user, dict):
            roots.extend(str(item) for item in (user.get("allowed_projects") or []))
    allowlist = ProjectAllowlist.from_config(env_value, roots)
    runners = {
        "oc-brain": OpenCodeBrainRunner(repo_root=REPO),
        "grok-brain": GrokBrainRunner(repo_root=REPO),
        "agy-brain": AgyBrainRunner(repo_root=REPO),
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

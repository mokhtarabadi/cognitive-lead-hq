# Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
"""Loopback ACP Brain chat bridge + authenticated web chat UI.

Replaces the removed Brain Viewer MCP server. Speaks ACP JSON-RPC to zero-tool
cognitive-brain CLI children over stdio and serves the multi-tab chat page.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import binascii
import hashlib
import json
import logging
import os
import secrets
import sqlite3
import sys
import uuid
from contextlib import asynccontextmanager, suppress
from pathlib import Path
from typing import Any

_DIR = Path(__file__).resolve().parent
_REPO_ROOT = _DIR.parent
if str(_DIR) not in sys.path:
    sys.path.insert(0, str(_DIR))

import uvicorn
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse, Response, StreamingResponse
from starlette.routing import Route

from acp_bridge import AcpBridgeManager, _extract_selected_config
from audio import AudioTranscodeError, AudioTranscoder, normalize_media_mime
from auth import (
    LoginRateLimiter,
    UserStore,
    check_same_origin_request,
    hash_session_token,
)
from clock import Clock, SystemClock
from hub import ViewerHub
from pwa_icons import (
    build_brain_manifest_bytes,
    build_brain_png_icon,
    build_brain_svg_icon,
)
from store import ViewerStore

logger = logging.getLogger("brain_viewer")

SESSION_COOKIE = "bv_session"
SESSION_TTL_SECONDS = 12 * 3600
PASTE_THRESHOLD_BYTES = 4096
MAX_ATTACHMENTS = 4
MAX_ATTACHMENT_B64_CHARS = 14_000_000
SSE_COALESCE_WINDOW_S = 0.05
SSE_COALESCE_MAX_CHARS = 4096
DEFAULT_MESSAGE_PAGE_SIZE = 20
MAX_MESSAGE_PAGE_SIZE = 200
MAX_SQLITE_INT = (1 << 63) - 1
_STATIC_ALLOWLIST = {"viewer.js", "viewer.css", "safe-markdown.js", "segmenter.js"}
_COMPOSER_ALLOWLIST = {"theme.css", "openui-preview.js"}
_CSP = (
    "default-src 'none'; "
    "script-src 'self' https://cdn.jsdelivr.net; "
    "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com; "
    "img-src 'self' data:; "
    "media-src 'self' blob:; "
    "font-src 'self' data: https://fonts.gstatic.com https://cdn.jsdelivr.net; "
    "connect-src 'self'; "
    "worker-src 'self'; "
    "manifest-src 'self'; "
    "base-uri 'none'; "
    "form-action 'self'; "
    "frame-ancestors 'none'"
)


def _is_effective_https(scope: dict) -> bool:
    """Return True when the direct ASGI scheme or leftmost forwarded hop is HTTPS."""
    if str(scope.get("scheme") or "").strip().lower() == "https":
        return True
    for raw_key, raw_value in scope.get("headers") or []:
        if raw_key.lower() == b"x-forwarded-proto":
            first_hop = raw_value.split(b",", 1)[0].strip().lower()
            if first_hop:
                return first_hop == b"https"
    return False


async def _read_json_object(
    request: Request, *, allow_empty: bool = False
) -> dict | None:
    """Parse a JSON request body and require a JSON object (dict)."""
    raw = await request.body()
    if allow_empty and not raw.strip():
        return {}
    try:
        parsed = json.loads(raw.decode("utf-8"))
    except Exception:
        return None
    return parsed if isinstance(parsed, dict) else None


def _validate_pastes(raw_pastes: object) -> list[dict] | None:
    """Validate optional paste list and compute authoritative UTF-8 byte lengths."""
    if raw_pastes is None:
        return []
    if not isinstance(raw_pastes, list):
        return None
    out: list[dict] = []
    for item in raw_pastes:
        if not isinstance(item, dict):
            return None
        body = item.get("text")
        if not isinstance(body, str):
            return None
        pid = (
            str(item.get("id") or f"paste-{uuid.uuid4().hex[:6]}").strip()
            or f"paste-{uuid.uuid4().hex[:6]}"
        )
        name = str(item.get("name") or "Pasted file").strip() or "Pasted file"
        out.append(
            {
                "id": pid,
                "name": name,
                "text": body,
                "bytes": len(body.encode("utf-8")),
            }
        )
    return out


def _parse_int_query(
    raw: str | None,
    *,
    name: str,
    min_val: int,
    max_val: int | None = None,
) -> tuple[int | None, str | None]:
    """Parse an optional strictly-integer query parameter and enforce bounds."""
    if raw is None or raw == "":
        return None, None
    if any(ch == "_" or ch.isspace() for ch in raw):
        return None, f"invalid {name}"
    try:
        val = int(raw)
    except ValueError:
        return None, f"invalid {name}"
    if val < min_val or (max_val is not None and val > max_val):
        return None, f"invalid {name}"
    return val, None


def _validate_attachments(raw_attachments: object) -> list[dict[str, Any]] | None:
    """Validate optional image/audio attachments, MIME prefixes, base64 integrity, and compute server-side bytes."""
    if raw_attachments is None:
        return []
    if not isinstance(raw_attachments, list) or len(raw_attachments) > MAX_ATTACHMENTS:
        return None
    out: list[dict[str, Any]] = []
    for item in raw_attachments:
        if not isinstance(item, dict):
            return None
        raw_kind = item.get("kind")
        raw_mime = item.get("mime_type")
        raw_b64 = item.get("data_b64")
        if (
            not isinstance(raw_kind, str)
            or not isinstance(raw_mime, str)
            or not isinstance(raw_b64, str)
        ):
            return None
        kind = raw_kind.strip().lower()
        mime_type = normalize_media_mime(kind, raw_mime)
        data_b64 = raw_b64.strip()
        if kind not in ("image", "audio"):
            return None
        if mime_type is None:
            return None
        raw_transcode = item.get("transcode", False)
        if not isinstance(raw_transcode, bool):
            return None
        if not data_b64 or len(data_b64) > MAX_ATTACHMENT_B64_CHARS:
            return None
        if "bytes" in item and item["bytes"] is not None:
            if (
                isinstance(item["bytes"], bool)
                or not isinstance(item["bytes"], int)
                or item["bytes"] < 0
            ):
                return None
        try:
            decoded = base64.b64decode(data_b64, validate=True)
        except (binascii.Error, ValueError):
            return None
        if not decoded:
            return None
        out.append(
            {
                "id": str(item.get("id") or f"{kind}-{uuid.uuid4().hex[:6]}").strip()
                or f"{kind}-{uuid.uuid4().hex[:6]}",
                "kind": kind,
                "name": str(item.get("name") or kind).strip() or kind,
                "mime_type": mime_type,
                "data_b64": data_b64,
                "bytes": len(decoded),
                "transcode": raw_transcode,
            }
        )
    return out


class _SecurityHeadersMiddleware:
    """Pure-ASGI security headers so SSE chunks stream with zero buffering."""

    def __init__(self, app) -> None:
        self.app = app

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        is_https = _is_effective_https(scope)

        async def send_wrapper(message) -> None:
            if message["type"] == "http.response.start":
                headers = list(message.get("headers", []))
                headers.extend(
                    [
                        (b"content-security-policy", _CSP.encode("ascii")),
                        (b"x-content-type-options", b"nosniff"),
                        (b"x-frame-options", b"DENY"),
                        (b"referrer-policy", b"no-referrer"),
                    ]
                )
                if is_https:
                    headers.append(
                        (
                            b"strict-transport-security",
                            b"max-age=31536000; includeSubDomains",
                        )
                    )
                message = {**message, "headers": headers}
            await send(message)

        await self.app(scope, receive, send_wrapper)


def _default_db_path() -> Path:
    """Resolve SQLite state DB: explicit env -> canonical brain-viewer -> legacy mcp-brain-viewer fallback.

    Preserves existing uncheckpointed WAL chat history under ~/.local/state/mcp-brain-viewer/
    until the Manager performs the offline systemd + state-directory cutover.
    """
    override = (
        os.environ.get("BRAIN_VIEWER_DB_PATH", "").strip()
        or os.environ.get("BRAIN_VIEWER_DB", "").strip()
    )
    if override:
        return Path(override).expanduser()
    xdg_state = os.environ.get("XDG_STATE_HOME", "").strip()
    state_root = (
        Path(xdg_state).expanduser()
        if xdg_state
        else (Path.home() / ".local" / "state")
    )
    canonical = state_root / "brain-viewer" / "acp-chat.sqlite"
    if canonical.exists():
        return canonical
    legacy = state_root / "mcp-brain-viewer" / "acp-chat.sqlite"
    if legacy.exists():
        sys.stderr.write(
            f"[brain-viewer] Notice: using legacy state DB at {legacy}; "
            f"stop the unit and move {legacy.parent} -> {canonical.parent} to complete cutover.\n"
        )
        return legacy
    return canonical


def _default_users_path() -> Path:
    return Path(
        os.environ.get("PLANNER_USERS_FILE")
        or (Path.home() / ".config" / "opencode" / "planner-users.json")
    )


def create_app(
    *,
    db_path: Path | None = None,
    users_path: Path | None = None,
    clock: Clock | None = None,
    secure_cookies: bool = False,
    workspace_root: Path | None = None,
    bridge: AcpBridgeManager | None = None,
    audio_transcoder: AudioTranscoder | None = None,
) -> Starlette:
    """Build the Starlette ACP Brain chat application."""
    live_clock = clock or SystemClock()
    store = ViewerStore(db_path or _default_db_path(), clock=live_clock)
    user_store = UserStore(users_path or _default_users_path())
    rate_limiter = LoginRateLimiter(clock=live_clock)
    hub = ViewerHub()
    repo_root = (workspace_root or _REPO_ROOT).resolve()
    acp_bridge = bridge or AcpBridgeManager(
        workspace_root=repo_root, publish_fn=hub.publish
    )
    transcoder = audio_transcoder or AudioTranscoder()
    active_turns: dict[str, asyncio.Task] = {}
    # Lifespan sets this event so open SSE streams exit before Uvicorn's stop timeout.
    shutdown_event = asyncio.Event()

    def _cookie_username(request: Request) -> str | None:
        """Validate the bv_session cookie and return the active username."""
        token = request.cookies.get(SESSION_COOKIE)
        if not token:
            return None
        sess = store.get_session(hash_session_token(token))
        if sess is None:
            return None
        username = str(sess.get("username") or "")
        if not user_store.is_user_active(username):
            store.delete_session(hash_session_token(token))
            return None
        return username

    def _authenticate(request: Request) -> tuple[dict[str, Any] | None, JSONResponse | None]:
        """Validate the bv_session cookie."""
        username = _cookie_username(request)
        if not username:
            return None, JSONResponse({"error": "unauthorized"}, status_code=401)
        return {
            "kind": "cookie",
            "username": username,
            "scopes": {"read", "chat", "admin"},
            "token_id": None,
        }, None

    def _require_auth(
        request: Request,
        *,
        scope: str | None = None,
        check_csrf: bool = False,
    ) -> tuple[dict[str, Any] | None, JSONResponse | None]:
        """Enforce cookie auth, scope, and same-origin CSRF gates."""
        principal, err = _authenticate(request)
        if err is not None:
            return None, err
        assert principal is not None
        if scope and scope not in principal["scopes"]:
            return None, JSONResponse({"error": "insufficient scope"}, status_code=403)
        mutating = request.method in {"POST", "PATCH", "DELETE"}
        if check_csrf or mutating:
            ok, csrf_err = check_same_origin_request(request.headers)
            if not ok:
                return None, JSONResponse({"error": csrf_err}, status_code=403)
        return principal, None

    def _current_user(request: Request) -> str | None:
        """Return the authenticated username for cookie callers."""
        principal, err = _authenticate(request)
        if err is not None or principal is None:
            return None
        return str(principal["username"])

    async def index(_request: Request) -> FileResponse:
        return FileResponse(
            _DIR / "static" / "index.html",
            media_type="text/html",
            headers={"Cache-Control": "no-store"},
        )

    async def sw_asset(_request: Request) -> FileResponse:
        """Serve the zero-cache notification worker at the origin root.

        ``Service-Worker-Allowed: /`` lets the worker control the chat scope.
        The response is never stored, and the worker itself registers no fetch
        handler, so chat replies are not cached offline.
        """
        return FileResponse(
            _DIR / "static" / "sw.js",
            media_type="application/javascript",
            headers={
                "Cache-Control": "no-cache",
                "Service-Worker-Allowed": "/",
            },
        )

    async def manifest_asset(_request: Request) -> Response:
        """Serve the Brain ACP Chat Web App Manifest for standalone installation."""
        return Response(
            content=build_brain_manifest_bytes(),
            media_type="application/manifest+json; charset=utf-8",
            headers={"Cache-Control": "no-cache"},
        )

    async def icon_svg_asset(_request: Request) -> Response:
        """Serve the scalable Graphite Desk Brain ACP Chat SVG icon."""
        return Response(
            content=build_brain_svg_icon(),
            media_type="image/svg+xml; charset=utf-8",
            headers={"Cache-Control": "public, max-age=3600"},
        )

    async def icon_180_asset(_request: Request) -> Response:
        """Serve the 180x180 Apple touch PNG icon."""
        return Response(
            content=build_brain_png_icon(180),
            media_type="image/png",
            headers={"Cache-Control": "public, max-age=3600"},
        )

    async def icon_192_asset(_request: Request) -> Response:
        """Serve the 192x192 PWA PNG icon."""
        return Response(
            content=build_brain_png_icon(192),
            media_type="image/png",
            headers={"Cache-Control": "public, max-age=3600"},
        )

    async def icon_512_asset(_request: Request) -> Response:
        """Serve the 512x512 PWA PNG icon."""
        return Response(
            content=build_brain_png_icon(512),
            media_type="image/png",
            headers={"Cache-Control": "public, max-age=3600"},
        )

    async def icon_maskable_512_asset(_request: Request) -> Response:
        """Serve the 512x512 maskable PWA PNG icon (20% safe-zone inset)."""
        return Response(
            content=build_brain_png_icon(512, maskable=True),
            media_type="image/png",
            headers={"Cache-Control": "public, max-age=3600"},
        )

    async def static_asset(request: Request) -> FileResponse | JSONResponse:
        name = str(request.path_params.get("name") or "")
        if name not in _STATIC_ALLOWLIST:
            return JSONResponse({"error": "not found"}, status_code=404)
        path = _DIR / "static" / name
        if not path.is_file():
            return JSONResponse({"error": "not found"}, status_code=404)
        media = "text/css" if name.endswith(".css") else "application/javascript"
        return FileResponse(
            path, media_type=media, headers={"Cache-Control": "no-store"}
        )

    async def composer_asset(request: Request) -> FileResponse | JSONResponse:
        name = str(request.path_params.get("name") or "")
        if name not in _COMPOSER_ALLOWLIST:
            return JSONResponse({"error": "not found"}, status_code=404)
        path = _REPO_ROOT / "tools" / "prompt-composer" / name
        if not path.is_file():
            return JSONResponse({"error": "not found"}, status_code=404)
        media = "text/css" if name.endswith(".css") else "application/javascript"
        return FileResponse(
            path, media_type=media, headers={"Cache-Control": "no-store"}
        )

    async def health(_request: Request) -> JSONResponse:
        return JSONResponse({"ok": True, "mode": "acp-chat"})

    async def session_info(request: Request) -> JSONResponse:
        principal, auth_err = _authenticate(request)
        if auth_err is not None:
            return JSONResponse({"authenticated": False}, status_code=401)
        assert principal is not None
        return JSONResponse({"authenticated": True, "username": principal["username"]})

    async def login(request: Request) -> JSONResponse:
        ok, csrf_err = check_same_origin_request(request.headers)
        if not ok:
            return JSONResponse({"error": csrf_err}, status_code=403)
        body = await _read_json_object(request)
        if body is None:
            return JSONResponse({"error": "invalid json"}, status_code=400)
        username = str(body.get("username") or "").strip()
        password = str(body.get("password") or "")
        client_ip = request.client.host if request.client else "127.0.0.1"
        allowed, retry_after = rate_limiter.check(client_ip, username)
        if not allowed:
            return JSONResponse(
                {"error": "too many login attempts"},
                status_code=429,
                headers={"Retry-After": str(retry_after)},
            )
        if not user_store.authenticate(username, password):
            rate_limiter.record_failure(client_ip, username)
            return JSONResponse({"error": "invalid credentials"}, status_code=401)
        rate_limiter.clear(client_ip, username)
        token = secrets.token_urlsafe(32)
        store.create_session(hash_session_token(token), username, SESSION_TTL_SECONDS)
        resp = JSONResponse({"ok": True, "username": username})
        resp.set_cookie(
            SESSION_COOKIE,
            token,
            max_age=SESSION_TTL_SECONDS,
            httponly=True,
            samesite="lax",
            secure=bool(secure_cookies or _is_effective_https(request.scope)),
            path="/",
        )
        return resp

    async def logout(request: Request) -> JSONResponse:
        ok, csrf_err = check_same_origin_request(request.headers)
        if not ok:
            return JSONResponse({"error": csrf_err}, status_code=403)
        token = request.cookies.get(SESSION_COOKIE)
        if token:
            # Clear any stored hash even when the cookie session is already expired.
            store.delete_session(hash_session_token(token))
        resp = JSONResponse({"ok": True})
        resp.delete_cookie(SESSION_COOKIE, path="/")
        return resp

    async def list_harnesses(request: Request) -> JSONResponse:
        _principal, auth_err = _require_auth(request, scope="read")
        if auth_err is not None:
            return auth_err
        return JSONResponse({"harnesses": acp_bridge.list_harnesses()})

    async def list_sessions(request: Request) -> JSONResponse:
        _principal, auth_err = _require_auth(request, scope="read")
        if auth_err is not None:
            return auth_err
        return JSONResponse({"sessions": store.list_chat_sessions()})

    async def create_session(request: Request) -> JSONResponse:
        _principal, auth_err = _require_auth(request, scope="chat", check_csrf=True)
        if auth_err is not None:
            return auth_err
        body = await _read_json_object(request, allow_empty=True)
        if body is None:
            return JSONResponse({"error": "invalid json"}, status_code=400)
        harness = str(body.get("harness") or "agy").strip().lower()
        title = str(body.get("title") or "").strip()
        raw_cfg = body.get("config")
        saved_config: dict[str, str] = {}
        if isinstance(raw_cfg, dict):
            for k, v in raw_cfg.items():
                if (
                    isinstance(k, str)
                    and isinstance(v, str)
                    and k.strip()
                    and v.strip()
                ):
                    saved_config[k.strip()] = v.strip()
        local_id = f"chat_{uuid.uuid4().hex[:12]}"
        try:
            acp_sid, config_options = await acp_bridge.open_session(
                local_id, harness, saved_config=saved_config or None
            )
        except ValueError as exc:
            return JSONResponse({"error": str(exc)}, status_code=400)
        except Exception as exc:
            return JSONResponse(
                {"error": f"Failed to start ACP session: {exc}"}, status_code=502
            )
        merged_selected = {**_extract_selected_config(config_options), **saved_config}
        sess_meta = acp_bridge.get_session_meta(local_id)
        commands = acp_bridge.get_available_commands(local_id)
        if commands:
            sess_meta["commands"] = commands
        sess = store.create_chat_session(
            harness=harness,
            title=title or f"{harness} chat",
            acp_session_id=acp_sid,
            config_options=config_options,
            selected_config=merged_selected,
            meta=sess_meta,
            session_id=local_id,
        )
        return JSONResponse({"session": sess, "commands": commands}, status_code=201)

    async def get_session(request: Request) -> JSONResponse:
        _principal, auth_err = _require_auth(request, scope="read")
        if auth_err is not None:
            return auth_err
        sid = str(request.path_params.get("session_id") or "")
        sess = store.get_chat_session(sid)
        if sess is None:
            return JSONResponse({"error": "not found"}, status_code=404)
        limit, err = _parse_int_query(
            request.query_params.get("limit"),
            name="limit",
            min_val=1,
            max_val=MAX_MESSAGE_PAGE_SIZE,
        )
        if err:
            return JSONResponse({"error": err}, status_code=400)
        before_seq, err = _parse_int_query(
            request.query_params.get("before_seq"),
            name="before_seq",
            min_val=1,
            max_val=MAX_SQLITE_INT,
        )
        if err:
            return JSONResponse({"error": err}, status_code=400)
        after_seq, err = _parse_int_query(
            request.query_params.get("after_seq"),
            name="after_seq",
            min_val=0,
            max_val=MAX_SQLITE_INT,
        )
        if err:
            return JSONResponse({"error": err}, status_code=400)
        if before_seq is not None and after_seq is not None:
            return JSONResponse(
                {"error": "before_seq and after_seq cannot be combined"},
                status_code=400,
            )
        page = store.list_messages_page(
            sid,
            limit=limit if limit is not None else DEFAULT_MESSAGE_PAGE_SIZE,
            before_seq=before_seq,
            after_seq=after_seq,
        )
        live_meta = acp_bridge.get_session_meta(sid)
        live_cmds = acp_bridge.get_available_commands(sid)
        if live_meta or live_cmds:
            merged_meta = {**(sess.get("meta") or {}), **live_meta}
            if live_cmds:
                merged_meta["commands"] = live_cmds
            sess = {**sess, "meta": merged_meta}
        commands = live_cmds or (sess.get("meta") or {}).get("commands") or []
        in_flight = sid in active_turns and not active_turns[sid].done()
        pending = acp_bridge.get_in_flight_snapshot(sid) if in_flight else None
        return JSONResponse(
            {
                "session": sess,
                "messages": page["messages"],
                "has_more": page["has_more"],
                "oldest_seq": page["oldest_seq"],
                "total_messages": page["total_messages"],
                "commands": commands,
                "in_flight": in_flight,
                "pending": pending,
            }
        )

    async def list_session_messages(request: Request) -> JSONResponse:
        """Serve paginated historical or delta messages for one authenticated session."""
        _principal, auth_err = _require_auth(request, scope="read")
        if auth_err is not None:
            return auth_err
        sid = str(request.path_params.get("session_id") or "")
        if store.get_chat_session(sid) is None:
            return JSONResponse({"error": "not found"}, status_code=404)
        limit, err = _parse_int_query(
            request.query_params.get("limit"),
            name="limit",
            min_val=1,
            max_val=MAX_MESSAGE_PAGE_SIZE,
        )
        if err:
            return JSONResponse({"error": err}, status_code=400)
        before_seq, err = _parse_int_query(
            request.query_params.get("before_seq"),
            name="before_seq",
            min_val=1,
            max_val=MAX_SQLITE_INT,
        )
        if err:
            return JSONResponse({"error": err}, status_code=400)
        after_seq, err = _parse_int_query(
            request.query_params.get("after_seq"),
            name="after_seq",
            min_val=0,
            max_val=MAX_SQLITE_INT,
        )
        if err:
            return JSONResponse({"error": err}, status_code=400)
        if before_seq is not None and after_seq is not None:
            return JSONResponse(
                {"error": "before_seq and after_seq cannot be combined"},
                status_code=400,
            )
        page = store.list_messages_page(
            sid,
            limit=limit if limit is not None else DEFAULT_MESSAGE_PAGE_SIZE,
            before_seq=before_seq,
            after_seq=after_seq,
        )
        return JSONResponse(page)

    async def patch_session(request: Request) -> JSONResponse:
        """Update session title, pinned flag, or archived flag."""
        _principal, auth_err = _require_auth(request, scope="chat", check_csrf=True)
        if auth_err is not None:
            return auth_err
        sid = str(request.path_params.get("session_id") or "")
        body = await _read_json_object(request)
        if body is None:
            return JSONResponse({"error": "invalid json"}, status_code=400)

        new_title: str | None = None
        new_pinned: bool | None = None
        new_archived: bool | None = None

        if "title" in body:
            raw_title = body["title"]
            if not isinstance(raw_title, str):
                return JSONResponse(
                    {"error": "title must be a string"}, status_code=400
                )
            cleaned = " ".join(raw_title.strip().split())
            if not cleaned or len(cleaned) > 120:
                return JSONResponse(
                    {"error": "title must be 1 to 120 characters"}, status_code=400
                )
            new_title = cleaned

        if "pinned" in body:
            if not isinstance(body["pinned"], bool):
                return JSONResponse(
                    {"error": "pinned must be a boolean"}, status_code=400
                )
            new_pinned = body["pinned"]

        if "archived" in body:
            if not isinstance(body["archived"], bool):
                return JSONResponse(
                    {"error": "archived must be a boolean"}, status_code=400
                )
            new_archived = body["archived"]

        if new_title is None and new_pinned is None and new_archived is None:
            return JSONResponse({"error": "no valid fields to update"}, status_code=400)

        updated = store.update_chat_session(
            sid,
            title=new_title,
            pinned=new_pinned,
            archived=new_archived,
            touch_updated=False,
        )
        if updated is None:
            return JSONResponse({"error": "not found"}, status_code=404)
        return JSONResponse({"ok": True, "session": updated})

    async def delete_session(request: Request) -> JSONResponse:
        _principal, auth_err = _require_auth(request, scope="chat", check_csrf=True)
        if auth_err is not None:
            return auth_err
        sid = str(request.path_params.get("session_id") or "")
        task = active_turns.pop(sid, None)
        if task is not None and not task.done():
            task.cancel()
            with suppress(asyncio.CancelledError):
                await task
        await acp_bridge.close_session(sid)
        deleted = store.delete_chat_session(sid)
        if not deleted:
            return JSONResponse({"error": "not found"}, status_code=404)
        return JSONResponse({"ok": True})

    async def send_prompt(request: Request) -> JSONResponse:
        principal, auth_err = _require_auth(request, scope="chat", check_csrf=True)
        if auth_err is not None:
            return auth_err
        assert principal is not None
        sid = str(request.path_params.get("session_id") or "")
        sess = store.get_chat_session(sid)
        if sess is None:
            return JSONResponse({"error": "not found"}, status_code=404)
        if sid in active_turns and not active_turns[sid].done():
            return JSONResponse({"error": "turn already in progress"}, status_code=409)

        body = await _read_json_object(request)
        if body is None:
            return JSONResponse({"error": "invalid json"}, status_code=400)

        raw_text = body.get("text")
        if raw_text is not None and not isinstance(raw_text, str):
            return JSONResponse({"error": "invalid text"}, status_code=400)
        raw_text_str = raw_text or ""

        pastes = _validate_pastes(body.get("pastes"))
        if pastes is None:
            return JSONResponse({"error": "invalid pastes"}, status_code=400)

        attachments = _validate_attachments(body.get("attachments"))
        if attachments is None:
            return JSONResponse({"error": "invalid attachments"}, status_code=400)

        if not pastes and len(raw_text_str.encode("utf-8")) >= PASTE_THRESHOLD_BYTES:
            pid = f"paste-{uuid.uuid4().hex[:6]}"
            pastes = [
                {
                    "id": pid,
                    "name": "Pasted file",
                    "text": raw_text_str,
                    "bytes": len(raw_text_str.encode("utf-8")),
                }
            ]
            user_text = f"See attached pasted file ({pid})."
        else:
            user_text = raw_text_str

        if not user_text.strip() and not pastes and not attachments:
            return JSONResponse({"error": "empty prompt"}, status_code=400)

        # Fast-fail before transcoding or DB persistence when session capabilities explicitly forbid media.
        live_meta = acp_bridge.get_session_meta(sid)
        merged_meta = {**(sess.get("meta") or {}), **live_meta}
        known_caps = merged_meta.get("prompt_capabilities")
        if isinstance(known_caps, dict):
            if (
                any(a["kind"] == "audio" for a in attachments)
                and known_caps.get("audio") is False
            ):
                return JSONResponse(
                    {"error": "Active ACP harness does not support audio attachments."},
                    status_code=400,
                )
            if (
                any(a["kind"] == "image" for a in attachments)
                and known_caps.get("image") is False
            ):
                return JSONResponse(
                    {"error": "Active ACP harness does not support image attachments."},
                    status_code=400,
                )

        # Normalize browser recordings and non-canonical audio containers via FFmpeg before persisting.
        normalized_attachments: list[dict[str, Any]] = []
        for att in attachments:
            if att["kind"] == "audio" and transcoder.needs_transcode(att):
                try:
                    normalized_attachments.append(
                        await transcoder.transcode_attachment(att)
                    )
                except AudioTranscodeError as exc:
                    return JSONResponse(
                        {"error": exc.message}, status_code=exc.status_code
                    )
            else:
                normalized_attachments.append(
                    {k: v for k, v in att.items() if k != "transcode"}
                )
        attachments = normalized_attachments

        stored_chips = list(pastes) + [
            {
                "id": a["id"],
                "name": f"[{a['kind']}] {a['name']}",
                "bytes": a["bytes"],
                "preview": a["mime_type"],
            }
            for a in attachments
        ]
        user_msg = store.append_message(sid, "user", user_text, pastes=stored_chips)
        if (
            sess["title"].endswith(" chat")
            and user_text.strip()
            and not user_text.lstrip().startswith("/")
        ):
            short_title = " ".join(user_text.strip().split())[:42]
            sess = store.update_chat_session(sid, title=short_title) or sess

        acp_sid_hint = sess["acp_session_id"] or None
        harness_id = sess["harness"]
        saved_cfg = dict(sess.get("selected_config") or {})

        async def _run_turn() -> None:
            try:
                try:
                    result = await acp_bridge.send_prompt(
                        sid,
                        harness_id,
                        acp_sid_hint,
                        user_text,
                        pastes=pastes,
                        saved_config=saved_cfg or None,
                        attachments=attachments or None,
                    )
                except asyncio.CancelledError:
                    raise
                except Exception as exc:
                    hub.publish(
                        "turn_error",
                        {"session_id": sid, "error": str(exc)},
                    )
                    return

                if store.get_chat_session(sid) is None:
                    return
                try:
                    assistant_msg = store.append_message(
                        sid,
                        "assistant",
                        result["reply"],
                        thoughts=result["thoughts"],
                    )
                except sqlite3.IntegrityError:
                    return

                synced_cfg = {
                    **saved_cfg,
                    **_extract_selected_config(result["config_options"]),
                }
                turn_meta = result.get("meta") or {}
                updated_sess = store.update_chat_session(
                    sid,
                    acp_session_id=result["acp_session_id"],
                    config_options=result["config_options"],
                    selected_config=synced_cfg,
                    meta=turn_meta,
                )
                hub.publish(
                    "done",
                    {
                        "session_id": sid,
                        "session": updated_sess or sess,
                        "message": assistant_msg,
                        "config_options": result["config_options"],
                        "meta": (updated_sess or {}).get("meta", turn_meta),
                        "stop_reason": result["stop_reason"],
                    },
                )
            finally:
                if active_turns.get(sid) is asyncio.current_task():
                    active_turns.pop(sid, None)

        active_turns[sid] = asyncio.create_task(_run_turn())
        return JSONResponse(
            {
                "ok": True,
                "accepted": True,
                "session": sess,
                "user_message": user_msg,
            },
            status_code=202,
        )

    async def set_config(request: Request) -> JSONResponse:
        _principal, auth_err = _require_auth(request, scope="chat", check_csrf=True)
        if auth_err is not None:
            return auth_err
        sid = str(request.path_params.get("session_id") or "")
        sess = store.get_chat_session(sid)
        if sess is None:
            return JSONResponse({"error": "not found"}, status_code=404)
        body = await _read_json_object(request)
        if body is None:
            return JSONResponse({"error": "invalid json"}, status_code=400)
        config_id = str(body.get("config_id") or "").strip()
        value = str(body.get("value") or "").strip()
        if not config_id or not value:
            return JSONResponse(
                {"error": "config_id and value required"}, status_code=400
            )
        saved_cfg = dict(sess.get("selected_config") or {})
        try:
            options = await acp_bridge.set_config_option(
                sid,
                sess["harness"],
                sess["acp_session_id"] or None,
                config_id,
                value,
                saved_config=saved_cfg or None,
            )
        except Exception as exc:
            return JSONResponse(
                {"error": f"Failed to set config: {exc}"}, status_code=502
            )
        next_selected = {
            **saved_cfg,
            **_extract_selected_config(options),
            config_id: value,
        }
        updated = store.update_chat_session(
            sid,
            config_options=options,
            selected_config=next_selected,
        )
        return JSONResponse({"ok": True, "session": updated, "config_options": options})

    async def cancel_turn(request: Request) -> JSONResponse:
        _principal, auth_err = _require_auth(request, scope="chat", check_csrf=True)
        if auth_err is not None:
            return auth_err
        sid = str(request.path_params.get("session_id") or "")
        if store.get_chat_session(sid) is None:
            return JSONResponse({"error": "not found"}, status_code=404)
        cancelled = await acp_bridge.cancel_turn(sid)
        return JSONResponse({"ok": True, "cancelled": cancelled})

    async def sse_events(request: Request) -> StreamingResponse | JSONResponse:
        """Stream authenticated SSE events until logout, revoke, or process shutdown."""
        _principal, auth_err = _require_auth(request, scope="read")
        if auth_err is not None:
            payload = {"error": "unauthorized"}
            try:
                payload = json.loads(auth_err.body.decode("utf-8"))
            except Exception:
                payload = {"error": "unauthorized"}
            return JSONResponse(
                payload,
                status_code=auth_err.status_code,
                headers={"Cache-Control": "no-store"},
            )
        session_filter = request.query_params.get("session_id") or None
        queue = hub.subscribe(session_filter)

        async def stream():
            """Yield SSE frames and return as soon as shutdown_event is set."""
            pending_item: tuple[str, dict] | None = None
            try:
                yield "retry: 2000\n\n"
                yield "event: ping\ndata: {}\n\n"
                # Replay cached ACP slash commands immediately on SSE connect so
                # clients never miss an AvailableCommandsUpdate emitted between
                # POST /api/sessions and EventSource open.
                if session_filter:
                    initial_cmds = acp_bridge.get_available_commands(session_filter)
                    if initial_cmds:
                        yield (
                            "event: commands\n"
                            f"data: {json.dumps({'session_id': session_filter, 'commands': initial_cmds})}\n\n"
                        )
                loop = asyncio.get_running_loop()
                while not shutdown_event.is_set():
                    if pending_item is not None:
                        event_name, payload = pending_item
                        pending_item = None
                    else:
                        # Race the hub queue against process shutdown so an idle
                        # stream does not sit on the 10s ping timeout during stop.
                        queue_task = asyncio.create_task(queue.get())
                        shutdown_task = asyncio.create_task(shutdown_event.wait())
                        done: set[asyncio.Task] = set()
                        try:
                            done, _pending = await asyncio.wait(
                                {queue_task, shutdown_task},
                                timeout=10.0,
                                return_when=asyncio.FIRST_COMPLETED,
                            )
                        finally:
                            for task in (queue_task, shutdown_task):
                                if not task.done():
                                    task.cancel()
                            await asyncio.gather(
                                queue_task, shutdown_task, return_exceptions=True
                            )
                        if shutdown_event.is_set():
                            break
                        if queue_task not in done:
                            live, live_err = _require_auth(request, scope="read")
                            if live_err is not None or live is None:
                                break
                            yield "event: ping\ndata: {}\n\n"
                            continue
                        event_name, payload = queue_task.result()

                    # Coalesce rapid same-session chunk/thought bursts within 50ms so high-rate
                    # token streams do not flood the event loop or browser main thread.
                    if event_name in ("chunk", "thought") and isinstance(payload, dict):
                        merged_parts = [str(payload.get("text") or "")]
                        merged_len = len(merged_parts[0])
                        target_sid = payload.get("session_id")
                        deadline = loop.time() + SSE_COALESCE_WINDOW_S
                        while (
                            merged_len < SSE_COALESCE_MAX_CHARS
                            and not shutdown_event.is_set()
                        ):
                            remaining = deadline - loop.time()
                            if remaining <= 0:
                                break
                            try:
                                next_ev, next_payload = await asyncio.wait_for(
                                    queue.get(), timeout=remaining
                                )
                            except asyncio.TimeoutError:
                                break
                            if (
                                next_ev == event_name
                                and isinstance(next_payload, dict)
                                and next_payload.get("session_id") == target_sid
                            ):
                                piece = str(next_payload.get("text") or "")
                                merged_parts.append(piece)
                                merged_len += len(piece)
                            else:
                                # Preserve strict order by holding the non-matching event for next iteration.
                                pending_item = (next_ev, next_payload)
                                break
                        if len(merged_parts) > 1:
                            payload = {**payload, "text": "".join(merged_parts)}

                    live, live_err = _require_auth(request, scope="read")
                    if live_err is not None or live is None:
                        break
                    yield f"event: {event_name}\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"
            finally:
                hub.unsubscribe(queue)

        return StreamingResponse(
            stream(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
        )

    @asynccontextmanager
    async def lifespan(_app: Starlette):
        """Start a clean shutdown event and wake SSE streams before teardown."""
        shutdown_event.clear()
        try:
            yield
        finally:
            # Wake every open /api/events stream before cancelling turns or closing the store.
            shutdown_event.set()
            tasks = list(active_turns.values())
            for task in tasks:
                task.cancel()
            if tasks:
                await asyncio.gather(*tasks, return_exceptions=True)
            active_turns.clear()
            await acp_bridge.shutdown()
            store.close()

    app = Starlette(
        lifespan=lifespan,
        routes=[
            Route("/", index, methods=["GET"]),
            Route("/sw.js", sw_asset, methods=["GET"]),
            Route("/manifest.webmanifest", manifest_asset, methods=["GET"]),
            Route("/icon.svg", icon_svg_asset, methods=["GET"]),
            Route("/apple-touch-icon.png", icon_180_asset, methods=["GET"]),
            Route("/icon-192.png", icon_192_asset, methods=["GET"]),
            Route("/icon-512.png", icon_512_asset, methods=["GET"]),
            Route("/icon-maskable-512.png", icon_maskable_512_asset, methods=["GET"]),
            Route("/static/{name:path}", static_asset, methods=["GET"]),
            Route("/composer/{name:path}", composer_asset, methods=["GET"]),
            Route("/api/health", health, methods=["GET"]),
            Route("/api/session", session_info, methods=["GET"]),
            Route("/api/login", login, methods=["POST"]),
            Route("/api/logout", logout, methods=["POST"]),
            Route("/api/harnesses", list_harnesses, methods=["GET"]),
            Route("/api/sessions", list_sessions, methods=["GET"]),
            Route("/api/sessions", create_session, methods=["POST"]),
            Route("/api/sessions/{session_id}", get_session, methods=["GET"]),
            Route(
                "/api/sessions/{session_id}/messages",
                list_session_messages,
                methods=["GET"],
            ),
            Route("/api/sessions/{session_id}", patch_session, methods=["PATCH"]),
            Route("/api/sessions/{session_id}", delete_session, methods=["DELETE"]),
            Route("/api/sessions/{session_id}/prompt", send_prompt, methods=["POST"]),
            Route("/api/sessions/{session_id}/config", set_config, methods=["POST"]),
            Route("/api/sessions/{session_id}/cancel", cancel_turn, methods=["POST"]),
            Route("/api/events", sse_events, methods=["GET"]),
            Route("/events", sse_events, methods=["GET"]),
        ],
    )
    app.state.store = store
    app.state.hub = hub
    app.state.shutdown_event = shutdown_event
    app.state.acp_bridge = acp_bridge
    app.state.user_store = user_store
    app.state.active_turns = active_turns
    app.state.audio_transcoder = transcoder
    app.add_middleware(_SecurityHeadersMiddleware)
    return app


def main() -> None:
    parser = argparse.ArgumentParser(description="Loopback ACP Brain chat server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8110)
    parser.add_argument("--db-path", type=Path, default=None)
    parser.add_argument("--users-path", type=Path, default=None)
    parser.add_argument("--secure-cookies", action="store_true")
    args = parser.parse_args()
    if args.host not in {"127.0.0.1", "::1", "localhost"}:
        raise SystemExit("Refusing non-loopback bind; tunnel handles external TLS.")
    app = create_app(
        db_path=args.db_path,
        users_path=args.users_path,
        secure_cookies=args.secure_cookies,
    )
    uvicorn.run(
        app,
        host=args.host,
        port=args.port,
        log_level="info",
        timeout_graceful_shutdown=5,
    )


if __name__ == "__main__":
    main()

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
    extract_bearer_token,
    hash_session_token,
    is_loopback_direct_request,
    mint_api_token,
)
from clock import Clock, SystemClock
from gate_classifier import classify_assistant_message
from hub import ViewerHub
from pwa_icons import (
    build_brain_manifest_bytes,
    build_brain_png_icon,
    build_brain_svg_icon,
)
from relay import (
    VALID_RELAY_MODES,
    HandsDeliveryPort,
    derive_project_slug,
    validate_hands_target,
    validate_project_root,
    validate_project_slug,
    verify_export_provenance,
)
from store import ProjectBindingConflictError, ViewerStore
from telegram_notifier import BotApiTelegramNotifier, TelegramNotifierPort
from tmux_delivery import SafeTmuxPointerDelivery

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
    delivery_port: HandsDeliveryPort | None = None,
    telegram_notifier: TelegramNotifierPort | None = None,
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
    # Default delivery writes the inbox first, then pastes a verified tmux pointer.
    delivery = delivery_port or SafeTmuxPointerDelivery()
    notifier = telegram_notifier or BotApiTelegramNotifier(clock=live_clock)
    active_turns: dict[str, asyncio.Task] = {}
    bg_tasks: set[asyncio.Task] = set()
    # Lifespan sets this event so open SSE streams exit before Uvicorn's stop timeout.
    shutdown_event = asyncio.Event()

    def _publish_relay_state(sess: dict[str, Any] | None) -> None:
        """Publish the current pause and loop fields for one session."""
        if not sess:
            return
        hub.publish(
            "relay_state",
            {
                "session_id": sess.get("session_id"),
                "session": sess,
                "relay_paused": bool(sess.get("relay_paused")),
                "relay_pause_reason": str(sess.get("relay_pause_reason") or ""),
                "auto_hotfix_rounds": int(sess.get("auto_hotfix_rounds") or 0),
                "last_diff_hashes": list(sess.get("last_diff_hashes") or []),
            },
        )

    def _schedule_telegram_ping(
        sess: dict[str, Any] | None, gate_kind: str, gate_label: str
    ) -> None:
        """Fire one opt-in Telegram gate ping without blocking the turn."""
        if not sess:
            return
        target = sess.get("hands_target") or {}
        if not bool(target.get("telegram_ping")):
            return

        async def _ping() -> None:
            await notifier.notify_gate(
                session_id=str(sess.get("session_id") or ""),
                project_slug=str(sess.get("project_slug") or ""),
                gate_kind=str(gate_kind or "HUMAN_GATE"),
                gate_label=str(gate_label or "Action required"),
            )

        task = asyncio.create_task(_ping())
        bg_tasks.add(task)
        task.add_done_callback(bg_tasks.discard)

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
        """Accept a loopback Bearer token or fall back to the session cookie."""
        raw_tok = extract_bearer_token(request.headers.get("authorization"))
        if request.headers.get("authorization") and raw_tok is None:
            return None, JSONResponse({"error": "unauthorized"}, status_code=401)
        if raw_tok is not None:
            client_host = request.client.host if request.client else None
            if not is_loopback_direct_request(client_host, request.headers):
                return None, JSONResponse(
                    {"error": "bearer auth requires direct loopback"}, status_code=403
                )
            tok = store.verify_api_token(hash_session_token(raw_tok))
            if tok is None or not user_store.is_user_active(str(tok.get("created_by") or "")):
                return None, JSONResponse({"error": "unauthorized"}, status_code=401)
            return {
                "kind": "bearer",
                "username": tok["created_by"],
                "scopes": set(tok.get("scopes") or []),
                "token_id": tok["token_id"],
            }, None
        username = _cookie_username(request)
        if not username:
            return None, JSONResponse({"error": "unauthorized"}, status_code=401)
        return {
            "kind": "cookie",
            "username": username,
            "scopes": {"read", "chat", "relay", "admin"},
            "token_id": None,
        }, None

    def _require_auth(
        request: Request,
        *,
        scope: str | None = None,
        cookie_only: bool = False,
        check_csrf: bool = False,
        require_explicit_header: bool = False,
    ) -> tuple[dict[str, Any] | None, JSONResponse | None]:
        """Enforce cookie-only, scope, and same-origin CSRF gates."""
        principal, err = _authenticate(request)
        if err is not None:
            return None, err
        assert principal is not None
        if cookie_only and principal["kind"] != "cookie":
            return None, JSONResponse({"error": "cookie auth required"}, status_code=403)
        if scope and scope not in principal["scopes"]:
            return None, JSONResponse({"error": "insufficient scope"}, status_code=403)
        mutating = request.method in {"POST", "PATCH", "DELETE"}
        if principal["kind"] == "cookie" and (check_csrf or mutating or require_explicit_header):
            ok, csrf_err = check_same_origin_request(
                request.headers, require_explicit_header=require_explicit_header
            )
            if not ok:
                return None, JSONResponse({"error": csrf_err}, status_code=403)
        return principal, None

    def _current_user(request: Request) -> str | None:
        """Return the authenticated username for cookie or Bearer callers."""
        principal, err = _authenticate(request)
        if err is not None or principal is None:
            return None
        return str(principal["username"])

    def _classification_summary(classification: dict[str, Any]) -> dict[str, Any]:
        """Drop bulky XML bodies from SSE while keeping gate metadata."""
        return {
            "kind": classification.get("kind"),
            "handoff_kind": classification.get("handoff_kind"),
            "gate_required": classification.get("gate_required"),
            "gate_label": classification.get("gate_label"),
            "verdict": classification.get("verdict"),
            "xml_count": classification.get("xml_count"),
            "xml_types": classification.get("xml_types"),
        }

    def _active_gate_for_session(session_id: str) -> dict[str, Any] | None:
        """Return the latest assistant gate classification, if a gate is open."""
        messages = store.list_messages(session_id)
        for msg in reversed(messages):
            if msg.get("role") != "assistant":
                continue
            classification = classify_assistant_message(str(msg.get("content") or ""))
            if classification.get("gate_required"):
                return _classification_summary(classification)
            return None
        return None

    def _parse_binding_payload(
        body: dict[str, Any], *, creating: bool
    ) -> tuple[dict[str, Any] | None, JSONResponse | None]:
        """Validate optional project binding fields from create/patch bodies."""
        parsed: dict[str, Any] = {}
        if "project_root" in body:
            raw_root = body.get("project_root")
            if raw_root is None:
                raw_root = ""
            if not isinstance(raw_root, str):
                return None, JSONResponse({"error": "project_root must be a string"}, status_code=400)
            if raw_root == "":
                parsed["project_root"] = ""
                parsed["project_slug"] = ""
                if "relay_mode" not in body:
                    parsed["relay_mode"] = "manual"
            else:
                resolved, root_err = validate_project_root(raw_root)
                if resolved is None:
                    return None, JSONResponse({"error": root_err}, status_code=400)
                parsed["project_root"] = str(resolved)
                explicit_slug = body.get("project_slug") if "project_slug" in body else ""
                if explicit_slug is None:
                    explicit_slug = ""
                if not isinstance(explicit_slug, str):
                    return None, JSONResponse({"error": "project_slug must be a string"}, status_code=400)
                try:
                    parsed["project_slug"] = derive_project_slug(resolved, explicit_slug)
                except ValueError as exc:
                    return None, JSONResponse({"error": str(exc)}, status_code=400)
        elif "project_slug" in body and not creating:
            slug = body.get("project_slug")
            if not isinstance(slug, str):
                return None, JSONResponse({"error": "project_slug must be a string"}, status_code=400)
            if slug == "":
                parsed["project_slug"] = ""
            else:
                try:
                    parsed["project_slug"] = validate_project_slug(slug)
                except ValueError as exc:
                    return None, JSONResponse({"error": str(exc)}, status_code=400)
        if "relay_mode" in body:
            mode = body.get("relay_mode")
            if mode not in VALID_RELAY_MODES:
                return None, JSONResponse({"error": "invalid relay_mode"}, status_code=400)
            parsed["relay_mode"] = mode
        if "hands_target" in body:
            target, target_err = validate_hands_target(body.get("hands_target"))
            if target is None:
                return None, JSONResponse({"error": target_err}, status_code=400)
            parsed["hands_target"] = target
        if "force_rebind" in body:
            if not isinstance(body.get("force_rebind"), bool):
                return None, JSONResponse({"error": "force_rebind must be a boolean"}, status_code=400)
            parsed["force_rebind"] = body["force_rebind"]
        return parsed, None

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
            # Forwarded Bearer tokens fail closed with 403 instead of a generic 401.
            if auth_err.status_code == 403:
                return auth_err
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
        binding, bind_err = _parse_binding_payload(body, creating=True)
        if bind_err is not None:
            return bind_err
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
        try:
            sess = store.create_chat_session(
                harness=harness,
                title=title or f"{harness} chat",
                acp_session_id=acp_sid,
                config_options=config_options,
                selected_config=merged_selected,
                meta=sess_meta,
                session_id=local_id,
                project_root=str((binding or {}).get("project_root") or ""),
                project_slug=str((binding or {}).get("project_slug") or ""),
                relay_mode=str((binding or {}).get("relay_mode") or "manual"),
                hands_target=(binding or {}).get("hands_target") or {},
                force_rebind=bool((binding or {}).get("force_rebind")),
            )
        except ProjectBindingConflictError as exc:
            await acp_bridge.close_session(local_id)
            return JSONResponse(
                {
                    "error": "project_root already bound",
                    "existing_session_id": exc.existing_session_id,
                },
                status_code=409,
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
                "active_gate": _active_gate_for_session(sid),
                "active_handoff": store.get_active_relay_handoff(sid),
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
        """Update session title, pinned flag, archived flag, or project binding."""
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

        binding, bind_err = _parse_binding_payload(body, creating=False)
        if bind_err is not None:
            return bind_err

        if (
            new_title is None
            and new_pinned is None
            and new_archived is None
            and not binding
        ):
            return JSONResponse({"error": "no valid fields to update"}, status_code=400)

        try:
            updated = store.update_chat_session(
                sid,
                title=new_title,
                pinned=new_pinned,
                archived=new_archived,
                touch_updated=False,
                project_root=None if "project_root" not in (binding or {}) else binding.get("project_root"),
                project_slug=None if "project_slug" not in (binding or {}) else binding.get("project_slug"),
                relay_mode=None if "relay_mode" not in (binding or {}) else binding.get("relay_mode"),
                hands_target=None if "hands_target" not in (binding or {}) else binding.get("hands_target"),
                force_rebind=bool((binding or {}).get("force_rebind")),
            )
        except ProjectBindingConflictError as exc:
            return JSONResponse(
                {
                    "error": "project_root already bound",
                    "existing_session_id": exc.existing_session_id,
                },
                status_code=409,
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

        requested_sender = body.get("sender")
        if principal["kind"] == "bearer":
            if requested_sender == "manager":
                return JSONResponse(
                    {"error": "bearer tokens cannot send as manager"}, status_code=403
                )
            sender = "relay" if requested_sender == "relay" else "hands"
        else:
            sender = "manager"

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
        user_msg = store.append_message(
            sid, "user", user_text, pastes=stored_chips, sender=sender
        )
        turn = store.create_relay_turn(
            session_id=sid,
            user_message_id=user_msg["message_id"],
            sender=sender,
            status="running",
        )
        turn_id = str(turn.get("turn_id") or "")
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
                        relay_mode=str(sess.get("relay_mode") or "manual"),
                    )
                except asyncio.CancelledError:
                    store.update_relay_turn(turn_id, status="cancelled", finished=True)
                    raise
                except Exception as exc:
                    store.update_relay_turn(
                        turn_id, status="error", error=str(exc), finished=True
                    )
                    hub.publish(
                        "turn_error",
                        {"session_id": sid, "turn_id": turn_id, "error": str(exc)},
                    )
                    return

                if store.get_chat_session(sid) is None:
                    return
                classification = classify_assistant_message(str(result.get("reply") or ""))
                try:
                    assistant_msg = store.append_message(
                        sid,
                        "assistant",
                        result["reply"],
                        thoughts=result["thoughts"],
                        sender="system",
                        gate_state=str(classification.get("kind") or ""),
                        xml_count=int(classification.get("xml_count") or 0),
                    )
                except sqlite3.IntegrityError:
                    return
                turn_status = (
                    "cancelled" if result.get("stop_reason") == "cancelled" else "done"
                )
                store.update_relay_turn(
                    turn_id,
                    assistant_message_id=assistant_msg["message_id"],
                    status=turn_status,
                    gate_state=str(classification.get("kind") or ""),
                    finished=True,
                )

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
                summary = _classification_summary(classification)
                hub.publish(
                    "done",
                    {
                        "session_id": sid,
                        "session": updated_sess or sess,
                        "message": assistant_msg,
                        "config_options": result["config_options"],
                        "meta": (updated_sess or {}).get("meta", turn_meta),
                        "stop_reason": result["stop_reason"],
                        "turn_id": turn_id,
                        "classification": summary,
                    },
                )
                if turn_status == "done":
                    kind = str(classification.get("kind") or "")
                    provenance_ok = False
                    approved_by = None
                    prov_reason: str | None = None
                    # Approved implementation/closure XML is a resolved gate, not a human ping.
                    if kind in ("HANDS_IMPLEMENTATION", "HANDS_CLOSURE") and classification.get(
                        "xml_blocks"
                    ):
                        provenance_ok, prov_reason, approved_by = verify_export_provenance(
                            classification,
                            store.list_messages(sid),
                            str(assistant_msg["message_id"]),
                        )
                    # Reset only after a passed review, PO gate, or approved Hands XML.
                    if (
                        classification.get("verdict") == "QA_PASSED"
                        or kind == "HUMAN_GATE_PO_REVIEW"
                        or (
                            kind in ("HANDS_IMPLEMENTATION", "HANDS_CLOSURE")
                            and provenance_ok
                        )
                    ):
                        reset_sess = store.reset_relay_loop(sid)
                        if reset_sess is not None:
                            updated_sess = reset_sess
                    unresolved_gate = bool(classification.get("gate_required")) and not (
                        kind in ("HANDS_IMPLEMENTATION", "HANDS_CLOSURE") and provenance_ok
                    )
                    if unresolved_gate and result.get("stop_reason") != "cancelled":
                        hub.publish(
                            "relay_gate",
                            {
                                "session_id": sid,
                                "turn_id": turn_id,
                                "project_slug": (updated_sess or sess).get("project_slug") or "",
                                "gate_label": classification.get("gate_label") or "",
                                "reason": str(prov_reason or ""),
                                "classification": summary,
                            },
                        )
                        _schedule_telegram_ping(
                            updated_sess or sess,
                            str(classification.get("kind") or "HUMAN_GATE"),
                            str(classification.get("gate_label") or "Action required"),
                        )
                    # Only a Manager turn may auto-deliver. Hands turns stay silent so
                    # brain_turn v2 export does not double-poke the same XML.
                    if sender == "manager" and result.get("stop_reason") != "cancelled":
                        live_sess = store.get_chat_session(sid) or updated_sess or sess
                        mode = str(live_sess.get("relay_mode") or "manual")
                        eligible = {"HANDS_DISCOVERY", "HANDS_IMPLEMENTATION", "HANDS_CLOSURE"}
                        if mode == "auto":
                            eligible.add("HANDS_HOTFIX")
                        if (
                            bool((live_sess.get("project_root") or "").strip())
                            and not live_sess.get("relay_paused")
                            and mode in ("assisted", "auto")
                            and bool(classification.get("xml_blocks"))
                            and kind in eligible
                        ):
                            # Reuse the upfront provenance result for implementation/closure.
                            if kind in ("HANDS_IMPLEMENTATION", "HANDS_CLOSURE"):
                                ok = provenance_ok
                                skip_reason = prov_reason
                            else:
                                ok, skip_reason, approved_by = verify_export_provenance(
                                    classification,
                                    store.list_messages(sid),
                                    str(assistant_msg["message_id"]),
                                )
                            # A blocked auto-delivery must be observable without logging XML or secrets.
                            if not ok:
                                logger.warning(
                                    "relay auto-delivery blocked session=%s message=%s kind=%s reason=%s",
                                    sid,
                                    assistant_msg["message_id"],
                                    kind,
                                    skip_reason or "provenance denied",
                                )
                            if ok:
                                xml_text = "\n\n".join(
                                    block["xml"] for block in classification["xml_blocks"]
                                )
                                halted = False
                                if kind == "HANDS_HOTFIX" and mode == "auto":
                                    fingerprint = hashlib.sha256(
                                        xml_text.encode("utf-8")
                                    ).hexdigest()[:16]
                                    loop_res = store.record_hotfix_round(sid, fingerprint)
                                    if loop_res and loop_res.get("halted"):
                                        halted = True
                                        _publish_relay_state(loop_res)
                                        hub.publish(
                                            "relay_gate",
                                            {
                                                "session_id": sid,
                                                "turn_id": turn_id,
                                                "project_slug": live_sess.get("project_slug") or "",
                                                "gate_label": loop_res.get("reason") or "",
                                                "classification": summary,
                                            },
                                        )
                                        _schedule_telegram_ping(
                                            loop_res,
                                            "AUTO_LOOP_HALTED",
                                            str(loop_res.get("reason") or "Auto loop halted"),
                                        )
                                if not halted:
                                    handoff_id = f"hoff_{uuid.uuid4().hex[:12]}"
                                    try:
                                        delivered = await asyncio.to_thread(
                                            delivery.deliver,
                                            project_root=Path(str(live_sess["project_root"])),
                                            handoff_id=handoff_id,
                                            xml_text=xml_text,
                                            metadata={
                                                "session_id": sid,
                                                "message_id": assistant_msg["message_id"],
                                                "kind": kind,
                                                "hands_target": live_sess.get("hands_target") or {},
                                                "project_slug": live_sess.get("project_slug") or "",
                                            },
                                        )
                                    except (PermissionError, ValueError, OSError) as exc:
                                        delivered = None
                                        delivery_error = str(exc) or exc.__class__.__name__
                                        logger.warning(
                                            "relay auto-delivery failed session=%s message=%s kind=%s error=%s",
                                            sid,
                                            assistant_msg["message_id"],
                                            kind,
                                            delivery_error,
                                        )
                                        hub.publish(
                                            "relay_gate",
                                            {
                                                "session_id": sid,
                                                "turn_id": turn_id,
                                                "project_slug": live_sess.get("project_slug") or "",
                                                "gate_label": f"Relay delivery failed: {delivery_error}",
                                                "reason": delivery_error,
                                                "classification": summary,
                                            },
                                        )
                                    if delivered is not None:
                                        handoff = store.create_relay_handoff(
                                            session_id=sid,
                                            message_id=str(assistant_msg["message_id"]),
                                            project_root=str(live_sess["project_root"]),
                                            kind=kind,
                                            status=(
                                                "delivered"
                                                if delivered.get("tmux_delivered")
                                                else "exported"
                                            ),
                                            inbox_path=str(delivered.get("inbox_path") or ""),
                                            approved_by_message_id=str(approved_by or ""),
                                            error=str(delivered.get("tmux_warning") or ""),
                                            handoff_id=handoff_id,
                                        )
                                        hub.publish(
                                            "relay_handoff",
                                            {
                                                "session_id": sid,
                                                "turn_id": turn_id,
                                                "handoff": handoff,
                                                "inbox_relpath": delivered.get("inbox_relpath"),
                                                "trigger_text": delivered.get("trigger_text"),
                                                "delivery_mode": delivered.get("delivery_mode"),
                                                "tmux_delivered": bool(
                                                    delivered.get("tmux_delivered")
                                                ),
                                                "tmux_target": delivered.get("tmux_target") or "",
                                                "tmux_warning": delivered.get("tmux_warning") or "",
                                                "spawned": bool(delivered.get("spawned")),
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
                "turn_id": turn_id,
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

    async def list_tokens(request: Request) -> JSONResponse:
        _principal, auth_err = _require_auth(
            request, cookie_only=True, require_explicit_header=True
        )
        if auth_err is not None:
            return auth_err
        return JSONResponse({"tokens": store.list_api_tokens()})

    async def create_token(request: Request) -> JSONResponse:
        principal, auth_err = _require_auth(
            request, cookie_only=True, check_csrf=True, require_explicit_header=True
        )
        if auth_err is not None:
            return auth_err
        assert principal is not None
        body = await _read_json_object(request)
        if body is None:
            return JSONResponse({"error": "invalid json"}, status_code=400)
        label = str(body.get("label") or "").strip()
        if not label or len(label) > 80:
            return JSONResponse({"error": "label must be 1 to 80 characters"}, status_code=400)
        raw_scopes = body.get("scopes", ["read", "chat", "relay"])
        if not isinstance(raw_scopes, list) or not raw_scopes:
            return JSONResponse({"error": "scopes must be a non-empty list"}, status_code=400)
        scopes: list[str] = []
        for item in raw_scopes:
            if item not in {"read", "chat", "relay"}:
                return JSONResponse({"error": "invalid token scope"}, status_code=400)
            if item not in scopes:
                scopes.append(str(item))
        raw, token_hash = mint_api_token()
        record = store.create_api_token(
            token_hash=token_hash,
            label=label,
            scopes=scopes,
            created_by=str(principal["username"]),
        )
        return JSONResponse({"ok": True, "token": raw, "record": record}, status_code=201)

    async def delete_token(request: Request) -> JSONResponse:
        _principal, auth_err = _require_auth(
            request, cookie_only=True, check_csrf=True, require_explicit_header=True
        )
        if auth_err is not None:
            return auth_err
        token_id = str(request.path_params.get("token_id") or "")
        if not store.revoke_api_token(token_id):
            return JSONResponse({"error": "not found"}, status_code=404)
        return JSONResponse({"ok": True})

    async def list_projects(request: Request) -> JSONResponse:
        _principal, auth_err = _require_auth(request, scope="read")
        if auth_err is not None:
            return auth_err
        return JSONResponse({"projects": store.list_bound_projects()})

    async def resolve_project(request: Request) -> JSONResponse:
        _principal, auth_err = _require_auth(request, scope="read")
        if auth_err is not None:
            return auth_err
        raw_root = request.query_params.get("project_root")
        resolved, root_err = validate_project_root(raw_root)
        if resolved is None:
            return JSONResponse({"error": root_err}, status_code=400)
        sess = store.resolve_project_session(str(resolved))
        if sess is None:
            return JSONResponse({"error": "project_root is unbound"}, status_code=404)
        sid = sess["session_id"]
        in_flight = sid in active_turns and not active_turns[sid].done()
        return JSONResponse(
            {
                "session": sess,
                "relay_status": {
                    "relay_mode": sess.get("relay_mode"),
                    "in_flight": in_flight,
                    "project_slug": sess.get("project_slug"),
                },
                "active_gate": _active_gate_for_session(sid),
            }
        )

    async def get_turn(request: Request) -> JSONResponse:
        _principal, auth_err = _require_auth(request, scope="read")
        if auth_err is not None:
            return auth_err
        sid = str(request.path_params.get("session_id") or "")
        turn_id = str(request.path_params.get("turn_id") or "")
        if store.get_chat_session(sid) is None:
            return JSONResponse({"error": "not found"}, status_code=404)
        turn = store.get_relay_turn(turn_id)
        if turn is None or turn.get("session_id") != sid:
            return JSONResponse({"error": "not found"}, status_code=404)
        assistant = None
        classification = None
        xml_blocks: list[dict[str, str]] = []
        amid = str(turn.get("assistant_message_id") or "")
        if amid:
            assistant = store.get_message(amid)
            if assistant is not None:
                classification = classify_assistant_message(str(assistant.get("content") or ""))
                xml_blocks = list(classification.get("xml_blocks") or [])
        return JSONResponse(
            {
                "turn": turn,
                "assistant_message": assistant,
                "classification": classification,
                "xml_blocks": xml_blocks,
            }
        )

    async def get_message(request: Request) -> JSONResponse:
        _principal, auth_err = _require_auth(request, scope="read")
        if auth_err is not None:
            return auth_err
        sid = str(request.path_params.get("session_id") or "")
        mid = str(request.path_params.get("message_id") or "")
        if store.get_chat_session(sid) is None:
            return JSONResponse({"error": "not found"}, status_code=404)
        msg = store.get_message(mid)
        if msg is None or msg.get("session_id") != sid:
            return JSONResponse({"error": "not found"}, status_code=404)
        classification = None
        xml_blocks: list[dict[str, str]] = []
        if msg.get("role") == "assistant":
            classification = classify_assistant_message(str(msg.get("content") or ""))
            xml_blocks = list(classification.get("xml_blocks") or [])
        return JSONResponse(
            {"message": msg, "classification": classification, "xml_blocks": xml_blocks}
        )

    async def get_relay(request: Request) -> JSONResponse:
        _principal, auth_err = _require_auth(request, scope="read")
        if auth_err is not None:
            return auth_err
        sid = str(request.path_params.get("session_id") or "")
        sess = store.get_chat_session(sid)
        if sess is None:
            return JSONResponse({"error": "not found"}, status_code=404)
        return JSONResponse(
            {
                "session_id": sid,
                "project_root": sess.get("project_root") or "",
                "project_slug": sess.get("project_slug") or "",
                "relay_mode": sess.get("relay_mode") or "manual",
                "hands_target": sess.get("hands_target") or {},
                "relay_paused": bool(sess.get("relay_paused")),
                "relay_pause_reason": str(sess.get("relay_pause_reason") or ""),
                "auto_hotfix_rounds": int(sess.get("auto_hotfix_rounds") or 0),
                "last_diff_hashes": list(sess.get("last_diff_hashes") or []),
                "active_gate": _active_gate_for_session(sid),
                "handoffs": store.list_relay_handoffs(sid),
                "active_handoff": store.get_active_relay_handoff(sid),
            }
        )

    async def pause_relay(request: Request) -> JSONResponse:
        """Pause relay delivery for one bound or unbound session."""
        _principal, auth_err = _require_auth(
            request, scope="relay", check_csrf=True, require_explicit_header=True
        )
        if auth_err is not None:
            return auth_err
        sid = str(request.path_params.get("session_id") or "")
        if store.get_chat_session(sid) is None:
            return JSONResponse({"error": "not found"}, status_code=404)
        body = await _read_json_object(request, allow_empty=True)
        if body is None:
            return JSONResponse({"error": "invalid json"}, status_code=400)
        reason = str(body.get("reason") or "")
        updated = store.set_relay_paused(sid, True, reason)
        if updated is None:
            return JSONResponse({"error": "not found"}, status_code=404)
        _publish_relay_state(updated)
        return JSONResponse({"ok": True, "session": updated})

    async def resume_relay(request: Request) -> JSONResponse:
        """Resume relay delivery and optionally reset the auto-loop counters."""
        _principal, auth_err = _require_auth(
            request, scope="relay", check_csrf=True, require_explicit_header=True
        )
        if auth_err is not None:
            return auth_err
        sid = str(request.path_params.get("session_id") or "")
        if store.get_chat_session(sid) is None:
            return JSONResponse({"error": "not found"}, status_code=404)
        body = await _read_json_object(request, allow_empty=True)
        if body is None:
            return JSONResponse({"error": "invalid json"}, status_code=400)
        reset_loop = False
        if "reset_loop" in body:
            if not isinstance(body.get("reset_loop"), bool):
                return JSONResponse({"error": "reset_loop must be a boolean"}, status_code=400)
            reset_loop = bool(body.get("reset_loop"))
        updated = store.set_relay_paused(sid, False, "", reset_loop=reset_loop)
        if updated is None:
            return JSONResponse({"error": "not found"}, status_code=404)
        _publish_relay_state(updated)
        return JSONResponse({"ok": True, "session": updated})

    async def export_relay(request: Request) -> JSONResponse:
        principal, auth_err = _require_auth(
            request, scope="relay", check_csrf=True, require_explicit_header=True
        )
        if auth_err is not None:
            return auth_err
        assert principal is not None
        sid = str(request.path_params.get("session_id") or "")
        sess = store.get_chat_session(sid)
        if sess is None:
            return JSONResponse({"error": "not found"}, status_code=404)
        if sess.get("relay_paused") and principal.get("kind") == "bearer":
            reason = str(sess.get("relay_pause_reason") or "operator paused")
            return JSONResponse({"error": f"relay is paused: {reason}"}, status_code=409)
        if not (sess.get("project_root") or "").strip():
            return JSONResponse({"error": "session is unbound"}, status_code=400)
        body = await _read_json_object(request, allow_empty=True)
        if body is None:
            return JSONResponse({"error": "invalid json"}, status_code=400)
        raw_deliver_tmux = body.get("deliver_tmux")
        if raw_deliver_tmux is None:
            # Bearer callers already receive the handoff in the HTTP response.
            # Default those exports to inbox-only so brain_turn does not paste
            # a second Hands pointer while it is still waiting.
            principal_kind = (
                principal.get("kind", "") if isinstance(principal, dict) else ""
            )
            deliver_tmux = principal_kind != "bearer"
        elif isinstance(raw_deliver_tmux, bool):
            deliver_tmux = raw_deliver_tmux
        else:
            return JSONResponse(
                {"error": "deliver_tmux must be a boolean"},
                status_code=400,
            )
        messages = store.list_messages(sid)
        message_id = str(body.get("message_id") or "").strip()
        target = None
        if message_id:
            target = store.get_message(message_id)
            if target is None or target.get("session_id") != sid:
                return JSONResponse({"error": "message not found"}, status_code=404)
        else:
            for msg in reversed(messages):
                if msg.get("role") == "assistant":
                    target = msg
                    break
        if target is None or target.get("role") != "assistant":
            return JSONResponse({"error": "no assistant message to export"}, status_code=400)
        classification = classify_assistant_message(str(target.get("content") or ""))
        if not classification.get("xml_blocks"):
            return JSONResponse({"error": "assistant message has no Hands XML"}, status_code=409)
        ok, reason, approved_by = verify_export_provenance(
            classification, messages, str(target.get("message_id") or "")
        )
        if not ok:
            return JSONResponse({"error": reason}, status_code=409)
        xml_text = "\n\n".join(block["xml"] for block in classification["xml_blocks"])
        # Provenance stays ahead of reuse so a blocked message cannot be replayed
        # just because an earlier handoff row still exists.
        existing = store.find_relay_handoff_for_message(sid, str(target["message_id"]))
        existing_inbox_path: Path | None = None
        if existing and existing.get("inbox_path"):
            try:
                candidate = Path(str(existing["inbox_path"])).resolve()
                inbox_root = (
                    Path(str(sess["project_root"])).resolve() / "tasks" / ".relay" / "inbox"
                ).resolve()
                candidate.relative_to(inbox_root)
                if candidate.is_file():
                    existing_inbox_path = candidate
            except (OSError, ValueError):
                existing_inbox_path = None
        if existing is not None and existing_inbox_path is not None:
            project_root = Path(str(sess["project_root"])).resolve()
            inbox_relpath = existing_inbox_path.relative_to(project_root).as_posix()
            trigger_text = f"Execute relay handoff {inbox_relpath}"
            if not deliver_tmux:
                return JSONResponse(
                    {
                        "ok": True,
                        "handoff": existing,
                        "inbox_relpath": inbox_relpath,
                        "trigger_text": trigger_text,
                        "delivery_mode": "inbox",
                        "tmux_delivered": False,
                        "tmux_target": "",
                        "tmux_warning": "",
                        "spawned": False,
                        "reused": True,
                    }
                )
            # Re-deliver the same handoff id. InboxFileDelivery replaces the
            # existing 0600 file and does not mint a second hoff_*.xml.
            try:
                delivered = await asyncio.to_thread(
                    delivery.deliver,
                    project_root=project_root,
                    handoff_id=str(existing["handoff_id"]),
                    xml_text=xml_text,
                    metadata={
                        "session_id": sid,
                        "message_id": target["message_id"],
                        "kind": classification.get("kind"),
                        "hands_target": sess.get("hands_target") or {},
                        "project_slug": sess.get("project_slug") or "",
                    },
                )
            except PermissionError as exc:
                return JSONResponse({"error": str(exc)}, status_code=403)
            except ValueError as exc:
                return JSONResponse({"error": str(exc)}, status_code=400)
            return JSONResponse(
                {
                    "ok": True,
                    "handoff": existing,
                    "inbox_relpath": delivered.get("inbox_relpath") or inbox_relpath,
                    "trigger_text": delivered.get("trigger_text") or trigger_text,
                    "delivery_mode": delivered.get("delivery_mode") or "inbox",
                    "tmux_delivered": bool(delivered.get("tmux_delivered")),
                    "tmux_target": delivered.get("tmux_target") or "",
                    "tmux_warning": delivered.get("tmux_warning") or "",
                    "spawned": bool(delivered.get("spawned")),
                    "reused": True,
                }
            )
        if classification.get("kind") == "HANDS_HOTFIX" and sess.get("relay_mode") == "auto":
            fingerprint = hashlib.sha256(xml_text.encode("utf-8")).hexdigest()[:16]
            loop_res = store.record_hotfix_round(sid, fingerprint)
            if loop_res and loop_res.get("halted"):
                _publish_relay_state(loop_res)
                hub.publish(
                    "relay_gate",
                    {
                        "session_id": sid,
                        "gate_label": loop_res.get("reason") or "",
                        "project_slug": sess.get("project_slug") or "",
                    },
                )
                _schedule_telegram_ping(
                    loop_res,
                    "AUTO_LOOP_HALTED",
                    str(loop_res.get("reason") or "Auto loop halted"),
                )
                return JSONResponse(
                    {
                        "error": loop_res.get("reason"),
                        "relay_paused": True,
                        "auto_hotfix_rounds": loop_res.get("rounds"),
                    },
                    status_code=409,
                )
        handoff_id = f"hoff_{uuid.uuid4().hex[:12]}"
        # Inbox-only exports override the session Hands target so SafeTmuxPointerDelivery
        # writes the 0600 file and skips tmux. Injected test ports still see the call.
        delivery_target = (
            {"driver": "inbox"} if not deliver_tmux else (sess.get("hands_target") or {})
        )
        try:
            delivered = await asyncio.to_thread(
                delivery.deliver,
                project_root=Path(str(sess["project_root"])),
                handoff_id=handoff_id,
                xml_text=xml_text,
                metadata={
                    "session_id": sid,
                    "message_id": target["message_id"],
                    "kind": classification.get("kind"),
                    "hands_target": delivery_target,
                    "project_slug": sess.get("project_slug") or "",
                },
            )
        except PermissionError as exc:
            return JSONResponse({"error": str(exc)}, status_code=403)
        except ValueError as exc:
            return JSONResponse({"error": str(exc)}, status_code=400)
        handoff = store.create_relay_handoff(
            session_id=sid,
            message_id=str(target["message_id"]),
            project_root=str(sess["project_root"]),
            kind=str(classification.get("kind") or ""),
            status="delivered" if delivered.get("tmux_delivered") else "exported",
            inbox_path=str(delivered.get("inbox_path") or ""),
            approved_by_message_id=str(approved_by or ""),
            error=str(delivered.get("tmux_warning") or ""),
            handoff_id=handoff_id,
        )
        return JSONResponse(
            {
                "ok": True,
                "handoff": handoff,
                "inbox_relpath": delivered.get("inbox_relpath"),
                "trigger_text": delivered.get("trigger_text"),
                "delivery_mode": delivered.get("delivery_mode") or "inbox",
                "tmux_delivered": bool(delivered.get("tmux_delivered")),
                "tmux_target": delivered.get("tmux_target") or "",
                "tmux_warning": delivered.get("tmux_warning") or "",
                "spawned": bool(delivered.get("spawned")),
                "reused": False,
            }
        )

    async def ack_relay(request: Request) -> JSONResponse:
        _principal, auth_err = _require_auth(
            request, scope="relay", check_csrf=True, require_explicit_header=True
        )
        if auth_err is not None:
            return auth_err
        sid = str(request.path_params.get("session_id") or "")
        if store.get_chat_session(sid) is None:
            return JSONResponse({"error": "not found"}, status_code=404)
        body = await _read_json_object(request)
        if body is None:
            return JSONResponse({"error": "invalid json"}, status_code=400)
        handoff_id = str(body.get("handoff_id") or "").strip()
        status = str(body.get("status") or "").strip()
        error = str(body.get("error") or "")
        if status not in {"acked", "failed"}:
            return JSONResponse({"error": "invalid status"}, status_code=400)
        existing = store.get_relay_handoff(handoff_id)
        if existing is None or existing.get("session_id") != sid:
            return JSONResponse({"error": "not found"}, status_code=404)
        updated = store.ack_relay_handoff(handoff_id, status=status, error=error)
        sess = store.get_chat_session(sid) or {}
        spin_detected = False
        spin_reason = ""
        if "diff_hash" in body and body.get("diff_hash") is not None:
            diff_hash = body.get("diff_hash")
            if not isinstance(diff_hash, str) or not diff_hash.strip() or len(diff_hash) > 128:
                return JSONResponse({"error": "invalid diff_hash"}, status_code=400)
            spin_res = store.record_diff_hash(sid, diff_hash)
            if spin_res is None:
                return JSONResponse({"error": "not found"}, status_code=404)
            spin_detected = bool(spin_res.get("spin_detected"))
            spin_reason = str(spin_res.get("reason") or "")
            sess = spin_res
            if spin_detected:
                _publish_relay_state(spin_res)
                hub.publish(
                    "relay_gate",
                    {
                        "session_id": sid,
                        "gate_label": spin_reason,
                        "project_slug": spin_res.get("project_slug") or "",
                    },
                )
                _schedule_telegram_ping(spin_res, "LOOP_SPIN_DETECTED", spin_reason)
        # Broadcast completion only after the handoff row exists and the ack persisted.
        if updated is not None:
            hub.publish(
                "relay_handoff_acked",
                {
                    "session_id": sid,
                    "handoff_id": handoff_id,
                    "status": status,
                    "error": error,
                    "spin_detected": spin_detected,
                    "handoff": updated,
                },
            )
        payload: dict[str, Any] = {
            "ok": True,
            "handoff": updated,
            "spin_detected": spin_detected,
            "relay_paused": bool(sess.get("relay_paused")),
        }
        if spin_detected:
            payload["reason"] = spin_reason
        return JSONResponse(payload)

    @asynccontextmanager
    async def lifespan(_app: Starlette):
        """Start a clean shutdown event and wake SSE streams before teardown."""
        shutdown_event.clear()
        try:
            yield
        finally:
            # Wake every open /api/events stream before cancelling turns or closing the store.
            shutdown_event.set()
            tasks = list(active_turns.values()) + list(bg_tasks)
            for task in tasks:
                task.cancel()
            if tasks:
                await asyncio.gather(*tasks, return_exceptions=True)
            active_turns.clear()
            bg_tasks.clear()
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
            Route("/api/tokens", list_tokens, methods=["GET"]),
            Route("/api/tokens", create_token, methods=["POST"]),
            Route("/api/tokens/{token_id}", delete_token, methods=["DELETE"]),
            Route("/api/projects", list_projects, methods=["GET"]),
            Route("/api/projects/resolve", resolve_project, methods=["GET"]),
            Route(
                "/api/sessions/{session_id}/turns/{turn_id}",
                get_turn,
                methods=["GET"],
            ),
            Route(
                "/api/sessions/{session_id}/messages/{message_id}",
                get_message,
                methods=["GET"],
            ),
            Route("/api/sessions/{session_id}/relay", get_relay, methods=["GET"]),
            Route(
                "/api/sessions/{session_id}/relay/export",
                export_relay,
                methods=["POST"],
            ),
            Route("/api/sessions/{session_id}/relay/ack", ack_relay, methods=["POST"]),
            Route("/api/sessions/{session_id}/relay/pause", pause_relay, methods=["POST"]),
            Route("/api/sessions/{session_id}/relay/resume", resume_relay, methods=["POST"]),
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
    app.state.delivery_port = delivery
    app.state.telegram_notifier = notifier
    app.state.bg_tasks = bg_tasks
    app.add_middleware(_SecurityHeadersMiddleware)
    return app


def _active_usernames(users_path: Path) -> list[str]:
    """Return enabled usernames from planner-users.json, or an empty list."""
    data = UserStore(users_path).load()
    if not data.get("auth_enabled"):
        return []
    names: list[str] = []
    for user in data.get("users") or []:
        if isinstance(user, dict) and user.get("enabled") is not False:
            name = str(user.get("username") or "").strip()
            if name:
                names.append(name)
    return names


def _write_secret_file(path: Path, raw_token: str) -> None:
    """Atomically write a 0600 token file and refuse symlink targets."""
    if path.exists() and path.is_symlink():
        raise SystemExit("Refusing to write token to a symlink")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    fd = os.open(str(tmp), flags, 0o600)
    try:
        os.write(fd, (raw_token + "\n").encode("utf-8"))
        os.fsync(fd)
    finally:
        os.close(fd)
    os.replace(str(tmp), str(path))
    os.chmod(path, 0o600)


def _create_token_cli(
    *,
    label: str,
    scopes_raw: str,
    token_user: str | None,
    out_file: Path | None,
    db_path: Path | None,
    users_path: Path | None,
) -> None:
    """Mint one API token and exit without starting Uvicorn."""
    resolved_users = users_path or _default_users_path()
    active = _active_usernames(resolved_users)
    if token_user:
        if token_user not in active:
            raise SystemExit("token user is missing, disabled, or auth is off")
        created_by = token_user
    elif len(active) == 1:
        created_by = active[0]
    else:
        raise SystemExit("token user is ambiguous; pass --token-user")
    scopes = [part.strip() for part in scopes_raw.split(",") if part.strip()]
    if not scopes or any(scope not in {"read", "chat", "relay"} for scope in scopes):
        raise SystemExit("invalid --token-scopes")
    store = ViewerStore(db_path or _default_db_path())
    try:
        raw, token_hash = mint_api_token()
        record = store.create_api_token(
            token_hash=token_hash,
            label=label,
            scopes=scopes,
            created_by=created_by,
        )
    finally:
        store.close()
    if out_file is not None:
        _write_secret_file(out_file, raw)
        print(
            f"token_id={record['token_id']} label={record['label']} "
            f"user={created_by} scopes={','.join(scopes)} out_file={out_file}"
        )
        return
    print(raw)


def main() -> None:
    parser = argparse.ArgumentParser(description="Loopback ACP Brain chat server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8110)
    parser.add_argument("--db-path", type=Path, default=None)
    parser.add_argument("--users-path", type=Path, default=None)
    parser.add_argument("--secure-cookies", action="store_true")
    parser.add_argument("--create-token", default=None, metavar="LABEL")
    parser.add_argument("--token-scopes", default="read,chat,relay")
    parser.add_argument("--token-user", default=None)
    parser.add_argument("--out-file", type=Path, default=None)
    args = parser.parse_args()
    if args.create_token:
        _create_token_cli(
            label=str(args.create_token),
            scopes_raw=str(args.token_scopes),
            token_user=args.token_user,
            out_file=args.out_file,
            db_path=args.db_path,
            users_path=args.users_path,
        )
        raise SystemExit(0)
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

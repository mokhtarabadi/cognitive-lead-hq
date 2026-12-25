#!/usr/bin/env python3
# Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
"""Stdlib-only asyncio loopback proxy and tmux control plane for web-shell.

Fronts an internal ``ttyd`` listener on ``127.0.0.1`` and adds authenticated,
CSRF-hardened ``/api/tmux/*`` endpoints so the browser sidebar can render and
switch a ``Ctrl+b s`` hierarchy (sessions -> windows -> panes) in-place with
zero page reloads and zero WebSocket disconnects.

Security invariants:
- Zero third-party imports (stdlib Python 3 only).
- Basic auth enforced on every route using ``hmac.compare_digest``.
- Strict ``Origin``/``Host`` validation on ``/ws`` (when ``--check-origin 1``)
  and on all ``POST /api/tmux/*`` mutations (with ``Sec-Fetch-Site: same-origin``
  fallback only when ``Origin`` is absent, plus required ``application/json``).
- Hard header (16 KiB -> 431) and JSON body (8 KiB -> 413) bounds.
- Every tmux command executes via ``asyncio.create_subprocess_exec`` list argv
  against exact targets (``=<session>``, ``@<id>``, ``%<id>``) — never a shell.
- ``SIGTERM``/``SIGINT`` stops the listener, terminates only the supervised
  child process, and never touches the tmux server.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import errno
import functools
import hmac
import json
import os
import pathlib
import re
import signal
import socket
import struct
import zlib
import stat
import sys
import urllib.parse
from typing import Any

# Hard wire bounds to bound memory per connection on the loopback proxy.
MAX_HEADER_BYTES = 16384
MAX_BODY_BYTES = 8192
HTTP_READ_TIMEOUT_SEC = 10.0
SINGLETON_HEADERS = frozenset(
    {
        "host",
        "origin",
        "authorization",
        "content-length",
        "transfer-encoding",
        "content-type",
    }
)
HEADER_NAME_RE = re.compile(r"^[!#$%&'*+\-.^_`|~0-9A-Za-z]+$")

# Tree payload caps aligned with scripts/web-shell-sidebar.js.
MAX_SESSIONS = 32
MAX_WINDOWS_PER_SESSION = 64
MAX_PANES_PER_WINDOW = 32

# Strict allowlist patterns for tmux identifiers and browser client tags.
SESSION_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$")
WINDOW_ID_RE = re.compile(r"^@[0-9]{1,8}$")
PANE_ID_RE = re.compile(r"^%[0-9]{1,8}$")
WINDOW_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,31}$")
CLIENT_ID_RE = re.compile(r"^cl_[0-9a-f]{16,32}$")
CMD_CLEAN_RE = re.compile(r"[^A-Za-z0-9._+-]")

# Zero-cache service worker: install/activate only, plus notification click focus.
# No fetch listener, so the worker never caches offline responses.
WEB_SHELL_SW_JS = b"""\
"use strict";
self.addEventListener("install", function () {
  self.skipWaiting();
});
self.addEventListener("activate", function (event) {
  event.waitUntil(self.clients.claim());
});
self.addEventListener("notificationclick", function (event) {
  var data = (event.notification && event.notification.data) || {};
  if (event.notification && typeof event.notification.close === "function") {
    event.notification.close();
  }
  event.waitUntil(
    self.clients.matchAll({ type: "window", includeUncontrolled: true }).then(function (list) {
      for (var i = 0; i < list.length; i++) {
        var client = list[i];
        if (typeof client.focus === "function") {
          client.focus();
        }
        if (data.session && typeof client.postMessage === "function") {
          client.postMessage({
            type: "clws-focus-target",
            session: String(data.session),
            window: data.window ? String(data.window) : "",
          });
        }
        return;
      }
      if (self.clients.openWindow) {
        return self.clients.openWindow("/");
      }
    })
  );
});
"""

# File-read API bounds and secret denylist. The 1 MiB cap matches the OSC 52 clipboard cap.
MAX_FILE_READ_BYTES = 1024 * 1024
MAX_FILE_PATH_CHARS = 4096
SENSITIVE_DIR_NAMES = frozenset(
    {".git", ".ssh", ".gnupg", ".aws", ".kube", ".config", ".docker"}
)
SENSITIVE_EXACT_NAMES = frozenset(
    {
        ".env",
        "credentials.json",
        "secrets.json",
        "planner-users.json",
        ".netrc",
        ".npmrc",
        ".pypirc",
        "passwd",
        "shadow",
        "id_rsa",
        "id_ed25519",
        "id_ecdsa",
        "id_dsa",
    }
)
ALLOWED_ENV_TEMPLATES = frozenset({".env.example", ".env.sample", ".env.template"})
SENSITIVE_SUFFIXES = (".pem", ".key", ".p12", ".pfx", ".jks", ".kdbx")
SYSTEM_FORBIDDEN_ROOTS = frozenset(
    {
        "/",
        "/root",
        "/etc",
        "/proc",
        "/sys",
        "/dev",
        "/var",
        "/usr",
        "/bin",
        "/sbin",
        "/lib",
        "/lib64",
        "/boot",
        "/run",
    }
)

INTERNAL_PORT_SENTINEL = "__PROXY_INTERNAL_PORT__"
HTTP_REASON_PHRASES = {
    200: "OK",
    400: "Bad Request",
    401: "Unauthorized",
    403: "Forbidden",
    404: "Not Found",
    405: "Method Not Allowed",
    409: "Conflict",
    413: "Payload Too Large",
    415: "Unsupported Media Type",
    431: "Request Header Fields Too Large",
    500: "Internal Server Error",
    502: "Bad Gateway",
}


def _pick_free_loopback_port() -> int:
    """Reserve and release an ephemeral TCP port on ``127.0.0.1``."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _validate_credential(credential: str) -> str:
    """Validate ``user:password`` format and return the expected Basic header."""
    if not credential or ":" not in credential:
        raise SystemExit("error: WEB_SHELL_CREDENTIAL must be 'user:password'")
    user, password = credential.split(":", 1)
    if (
        not user
        or any(ch.isspace() for ch in user)
        or len(password) < 8
        or not password.strip()
    ):
        raise SystemExit(
            "error: WEB_SHELL_CREDENTIAL must be 'user:password' "
            "(non-empty user without spaces, min 8 non-whitespace chars password)"
        )
    token = base64.b64encode(credential.encode("utf-8")).decode("ascii")
    return f"Basic {token}"


def _host_and_port(raw_host: str, default_port: int) -> tuple[str, int] | None:
    """Parse an HTTP ``Host`` header value into ``(lowercase_hostname, port)``."""
    if not raw_host or any(ch.isspace() for ch in raw_host) or "@" in raw_host:
        return None
    if "/" in raw_host or "?" in raw_host or "#" in raw_host:
        return None
    parsed = urllib.parse.urlsplit(f"http://{raw_host}")
    if (
        not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
    ):
        return None
    try:
        port = parsed.port if parsed.port is not None else default_port
    except ValueError:
        return None
    return parsed.hostname.lower(), port


def _origin_matches_host(origin: str, host: str) -> bool:
    """Strictly verify that an ``Origin`` header matches the request ``Host``."""
    if not origin or not host:
        return False
    parsed = urllib.parse.urlsplit(origin)
    if parsed.scheme not in ("http", "https"):
        return False
    # Reject userinfo, paths, queries, or fragments embedded inside Origin.
    if (
        parsed.username is not None
        or parsed.password is not None
        or parsed.path not in ("", "/")
        or parsed.query
        or parsed.fragment
        or not parsed.hostname
    ):
        return False
    if parsed.path == "/":
        return False
    default_port = 443 if parsed.scheme == "https" else 80
    try:
        origin_port = parsed.port if parsed.port is not None else default_port
    except ValueError:
        return False
    host_pair = _host_and_port(host, default_port)
    if host_pair is None:
        return False
    return parsed.hostname.lower() == host_pair[0] and origin_port == host_pair[1]


async def _tmux_exec(*args: str) -> tuple[int, str, str]:
    """Execute one ``tmux`` command using list argv (never a shell)."""
    proc = await asyncio.create_subprocess_exec(
        "tmux",
        *args,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout_b, stderr_b = await proc.communicate()
    return (
        int(proc.returncode or 0),
        stdout_b.decode("utf-8", errors="replace"),
        stderr_b.decode("utf-8", errors="replace"),
    )


async def _list_live_clients() -> list[dict[str, str]]:
    """Return attached tmux clients with their current session, window, and pane."""
    rc, out, _err = await _tmux_exec(
        "list-clients",
        "-F",
        "#{client_tty}\t#{session_name}\t#{window_id}\t#{pane_id}",
    )
    if rc != 0:
        return []
    clients: list[dict[str, str]] = []
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) < 4:
            continue
        tty, sess, win_id, pane_id = parts[0], parts[1], parts[2], parts[3]
        if tty:
            clients.append(
                {"tty": tty, "session": sess, "window": win_id, "pane": pane_id}
            )
    return clients


async def _resolve_client_tty(
    client_id: str | None,
    live_clients: list[dict[str, str]],
) -> str | None:
    """Resolve a browser tab's ``client_id`` to a live tmux client TTY safely.

    When an explicit ``client_id`` is provided, ONLY its live registered
    ``@clws_tty_<client_id>`` TTY is accepted; unregistered, malformed, or stale
    tags return ``None`` so another browser tab or local terminal is never hijacked.
    When ``client_id`` is ``None``, falls back to the sole live client only when
    exactly one client is attached.
    """
    live_by_tty = {item["tty"]: item for item in live_clients}
    if client_id is not None:
        if not CLIENT_ID_RE.match(client_id):
            return None
        rc, out, _err = await _tmux_exec(
            "show-option", "-gqv", f"@clws_tty_{client_id}"
        )
        tty = out.strip() if rc == 0 else ""
        if tty and tty in live_by_tty:
            return tty
        return None
    if len(live_clients) == 1:
        return live_clients[0]["tty"]
    return None


async def _ensure_session_ergonomics(session: str) -> None:
    """Keep mouse and OSC 52 passthrough enabled on newly created/switched sessions."""
    await _tmux_exec("set-option", "-t", f"={session}:", "mouse", "on")
    await _tmux_exec("set-option", "-t", f"={session}:", "allow-passthrough", "on")


async def _build_tree(client_id: str | None) -> dict[str, Any]:
    """Query tmux and return the normalized ``sessions -> windows -> panes`` tree.

    Each session carries ``has_bell`` and each window carries ``bell``. Missing
    trailing tmux columns stay backwards-compatible and default both flags false.
    """
    live_clients = await _list_live_clients()
    resolved_tty = await _resolve_client_tty(client_id, live_clients)
    active_session = ""
    active_window = ""
    active_pane = ""
    if resolved_tty:
        match = next((c for c in live_clients if c["tty"] == resolved_tty), None)
        if match:
            active_session = match["session"]
            active_window = match["window"]
            active_pane = match["pane"]

    rc_s, out_s, _ = await _tmux_exec(
        "list-sessions",
        "-F",
        "#{session_id}\t#{session_name}\t#{session_attached}\t#{session_alerts}",
    )
    sessions_map: dict[str, dict[str, Any]] = {}
    if rc_s == 0:
        for line in out_s.splitlines():
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            sid, sname, attached = parts[0], parts[1], parts[2]
            # Older tmux mocks omit session_alerts; treat a missing column as no bell.
            alerts = parts[3] if len(parts) >= 4 else ""
            if not SESSION_RE.match(sname):
                continue
            if len(sessions_map) >= MAX_SESSIONS:
                break
            sessions_map[sname] = {
                "id": sid,
                "name": sname,
                "attached": attached not in ("0", ""),
                "has_bell": "#" in alerts,
                "windows": [],
            }

    windows_map: dict[tuple[str, str], dict[str, Any]] = {}
    rc_w, out_w, _ = await _tmux_exec(
        "list-windows",
        "-a",
        "-F",
        "#{session_name}\t#{window_id}\t#{window_index}\t#{window_name}\t#{window_active}\t#{window_bell_flag}",
    )
    if rc_w == 0:
        for line in out_w.splitlines():
            parts = line.split("\t")
            if len(parts) < 5:
                continue
            sname, wid, widx_s, wname, wactive = parts[:5]
            # Older tmux mocks omit window_bell_flag; default the flag to clear.
            wbell = parts[5] if len(parts) >= 6 else "0"
            sess_obj = sessions_map.get(sname)
            if sess_obj is None or not WINDOW_ID_RE.match(wid):
                continue
            if len(sess_obj["windows"]) >= MAX_WINDOWS_PER_SESSION:
                continue
            try:
                widx = int(widx_s)
            except ValueError:
                widx = 0
            bell = wbell == "1"
            win_obj: dict[str, Any] = {
                "id": wid,
                "index": widx,
                "name": wname[:64],
                "active": wactive == "1",
                "bell": bell,
                "panes": [],
            }
            # A ringing window also marks its parent session, even if alerts were empty.
            if bell:
                sess_obj["has_bell"] = True
            sess_obj["windows"].append(win_obj)
            windows_map[(sname, wid)] = win_obj

    rc_p, out_p, _ = await _tmux_exec(
        "list-panes",
        "-a",
        "-F",
        "#{session_name}\t#{window_id}\t#{pane_id}\t#{pane_index}\t#{pane_current_command}\t#{pane_active}\t#{pane_in_mode}",
    )
    if rc_p == 0:
        for line in out_p.splitlines():
            parts = line.split("\t")
            if len(parts) < 7:
                continue
            sname, wid, pid, pidx_s, cmd, pactive, pmode = parts[:7]
            win_obj = windows_map.get((sname, wid))
            if win_obj is None or not PANE_ID_RE.match(pid):
                continue
            if len(win_obj["panes"]) >= MAX_PANES_PER_WINDOW:
                continue
            try:
                pidx = int(pidx_s)
            except ValueError:
                pidx = 0
            clean_cmd = CMD_CLEAN_RE.sub("", cmd)[:24]
            win_obj["panes"].append(
                {
                    "id": pid,
                    "index": pidx,
                    "cmd": clean_cmd,
                    "active": pactive == "1",
                    "mode": pmode == "1",
                }
            )

    sessions = sorted(sessions_map.values(), key=lambda item: item["name"])
    for sess in sessions:
        sess["windows"].sort(key=lambda item: item["index"])
        for win in sess["windows"]:
            win["panes"].sort(key=lambda item: item["index"])

    return {
        "active_session": active_session,
        "active_window": active_window,
        "active_pane": active_pane,
        "sessions": sessions,
    }


def _http_response_bytes(
    status: int,
    body: bytes,
    content_type: str = "application/json; charset=utf-8",
    extra_headers: list[tuple[str, str]] | None = None,
    cache_control: str = "no-store",
) -> bytes:
    """Serialize one complete HTTP/1.1 response with ``Connection: close``.

    ``cache_control`` defaults to ``no-store`` for API/auth responses.
    Baseline security headers are always included.
    """
    reason = HTTP_REASON_PHRASES.get(status, "Error")
    headers = [
        ("Content-Type", content_type),
        ("Content-Length", str(len(body))),
        ("Cache-Control", cache_control),
        ("X-Content-Type-Options", "nosniff"),
        ("X-Frame-Options", "DENY"),
        ("Referrer-Policy", "no-referrer"),
        ("Connection", "close"),
    ]
    if extra_headers:
        headers.extend(extra_headers)
    head_lines = [f"HTTP/1.1 {status} {reason}"] + [f"{k}: {v}" for k, v in headers]
    return ("\r\n".join(head_lines) + "\r\n\r\n").encode("iso-8859-1") + body


WEB_SHELL_MANIFEST_DICT: dict[str, Any] = {
    "id": "/?app=cognitive-web-shell",
    "name": "Cognitive Lead Web Shell",
    "short_name": "Web Shell",
    "description": "Cognitive Lead tmux terminal web shell",
    "start_url": "/",
    "scope": "/",
    "display": "standalone",
    "background_color": "#0b0e14",
    "theme_color": "#0b0e14",
    "icons": [
        {
            "src": "/icon-192.png",
            "sizes": "192x192",
            "type": "image/png",
            "purpose": "any",
        },
        {
            "src": "/icon-512.png",
            "sizes": "512x512",
            "type": "image/png",
            "purpose": "any",
        },
        {
            "src": "/icon-maskable-512.png",
            "sizes": "512x512",
            "type": "image/png",
            "purpose": "maskable",
        },
        {
            "src": "/icon.svg",
            "sizes": "any",
            "type": "image/svg+xml",
            "purpose": "any",
        },
    ],
}


def build_web_shell_manifest_bytes() -> bytes:
    """Return the canonical UTF-8 Web App Manifest JSON for Web Shell."""
    return json.dumps(WEB_SHELL_MANIFEST_DICT, separators=(",", ":")).encode("utf-8")


def build_web_shell_svg_icon() -> bytes:
    """Return the scalable Graphite Desk terminal SVG icon (no scripts)."""
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        '<rect x="2" y="2" width="60" height="60" rx="12" fill="#0b0e14" stroke="#263141" stroke-width="4"/>'
        '<polyline points="16,20 30,32 16,44" fill="none" stroke="#5eead4" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
        '<rect x="34" y="40" width="16" height="5" rx="2" fill="#e6ebf2"/>'
        "</svg>"
    )
    return svg.encode("utf-8")


def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    """Pack one PNG chunk with length prefix and IEEE CRC32."""
    crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)


@functools.lru_cache(maxsize=8)
def build_web_shell_png_icon(size: int, *, maskable: bool = False) -> bytes:
    """Render a deterministic RGBA PNG terminal icon (>_) using pure stdlib."""
    bg = (0x0B, 0x0E, 0x14, 0xFF)
    border = (0x26, 0x31, 0x41, 0xFF)
    accent = (0x5E, 0xEA, 0xD4, 0xFF)
    fg = (0xE6, 0xEB, 0xF2, 0xFF)
    transparent = (0, 0, 0, 0)

    if size >= 256 and size % 4 == 0:
        scale = 4
    elif size >= 180 and size % 2 == 0:
        scale = 2
    else:
        scale = 1
    base = size // scale

    raw_rows = bytearray()
    for by in range(base):
        v = ((by + 0.5) / base) * 64.0
        row_pixels = bytearray(base * scale * 4)
        offset = 0
        for bx in range(base):
            u = ((bx + 0.5) / base) * 64.0
            if maskable:
                su = (u - 32.0) / 0.6 + 32.0
                sv = (v - 32.0) / 0.6 + 32.0
                if not (0.0 <= su <= 64.0 and 0.0 <= sv <= 64.0):
                    px = bg
                else:
                    uu, vv = su, sv
                    px = bg
                    dx = uu - 16.0
                    if 0.0 <= dx <= 14.0 and (abs((vv - 20.0) - dx) <= 2.6 or abs((44.0 - vv) - dx) <= 2.6):
                        px = accent
                    elif 34.0 <= uu <= 50.0 and 39.5 <= vv <= 45.0:
                        px = fg
            else:
                # Rounded square border frame.
                dx_r = max(0.0, max(12.0 - u, u - 52.0))
                dy_r = max(0.0, max(12.0 - v, v - 52.0))
                if dx_r * dx_r + dy_r * dy_r > 100.0:
                    px = transparent
                else:
                    px = bg
                    if dx_r * dx_r + dy_r * dy_r > 64.0:
                        px = border
                    elif (
                        0.0 <= (u - 16.0) <= 14.0
                        and (abs((v - 20.0) - (u - 16.0)) <= 2.6 or abs((44.0 - v) - (u - 16.0)) <= 2.6)
                    ):
                        px = accent
                    elif 34.0 <= u <= 50.0 and 39.5 <= v <= 45.0:
                        px = fg
            chunk = bytes(px) * scale
            row_pixels[offset : offset + len(chunk)] = chunk
            offset += len(chunk)
        for _ in range(scale):
            raw_rows.append(0)
            raw_rows.extend(row_pixels)

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw_rows), level=6)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", idat)
        + _png_chunk(b"IEND", b"")
    )


_PUBLIC_PWA_ROUTES: dict[str, tuple[str, str, Any]] = {
    "/manifest.webmanifest": ("application/manifest+json; charset=utf-8", "no-cache", build_web_shell_manifest_bytes),
    "/icon.svg": ("image/svg+xml; charset=utf-8", "public, max-age=3600", build_web_shell_svg_icon),
    "/apple-touch-icon.png": ("image/png", "public, max-age=3600", lambda: build_web_shell_png_icon(180)),
    "/icon-192.png": ("image/png", "public, max-age=3600", lambda: build_web_shell_png_icon(192)),
    "/icon-512.png": ("image/png", "public, max-age=3600", lambda: build_web_shell_png_icon(512)),
    "/icon-maskable-512.png": ("image/png", "public, max-age=3600", lambda: build_web_shell_png_icon(512, maskable=True)),
}


def _json_response(
    status: int,
    payload: dict[str, Any],
    extra_headers: list[tuple[str, str]] | None = None,
) -> bytes:
    """Encode a JSON response body with ``no-store`` caching headers."""
    body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    return _http_response_bytes(status, body, extra_headers=extra_headers)


def _parse_requested_file_path(raw_path: object) -> tuple[str | None, int, str | None]:
    """Validate and normalize a requested file path or local ``file://`` URI.

    Returns ``(normalized_path, http_status, error_message)``. Rejects non-strings,
    empty strings, NUL bytes, oversized paths, unsupported schemes, and foreign
    ``file://`` hosts. Other-user ``~user`` expansion is forbidden.
    """
    if not isinstance(raw_path, str):
        return None, 400, "path must be a string"
    cleaned = raw_path.strip()
    if not cleaned:
        return None, 400, "path is required"
    if len(cleaned) > MAX_FILE_PATH_CHARS or "\x00" in cleaned:
        return None, 400, "invalid path"
    # Reject ``~other`` before any filesystem call; only ``~`` and ``~/`` are local.
    if cleaned.startswith("~") and not (cleaned == "~" or cleaned.startswith("~/")):
        return None, 403, "other-user home expansion is forbidden"
    if "://" in cleaned:
        parsed = urllib.parse.urlparse(cleaned)
        if parsed.scheme.lower() != "file":
            return None, 403, "unsupported URI scheme"
        allowed_hosts = {"", "localhost", socket.gethostname().lower()}
        if (parsed.hostname or "").lower() not in allowed_hosts:
            return None, 403, "foreign file:// host is forbidden"
        unquoted = urllib.parse.unquote(parsed.path or "")
        if not unquoted or "\x00" in unquoted:
            return None, 400, "invalid file:// path"
        return unquoted, 200, None
    return cleaned, 200, None


def _is_sensitive_path(path_str: str) -> bool:
    """Return True if any directory component or basename matches the secret denylist."""
    parts = pathlib.Path(path_str).parts
    if not parts:
        return True
    for parent_part in parts[:-1]:
        if parent_part.lower() in SENSITIVE_DIR_NAMES:
            return True
    name = parts[-1].lower()
    if name in SENSITIVE_DIR_NAMES or name in SENSITIVE_EXACT_NAMES:
        return True
    # Template env files stay readable; every other ``.env.*`` name is blocked.
    if name.startswith(".env.") and name not in ALLOWED_ENV_TEMPLATES:
        return True
    if name.endswith(SENSITIVE_SUFFIXES):
        return True
    if name.startswith(("id_rsa", "id_ed25519", "id_ecdsa", "id_dsa")):
        return True
    return False


def _is_unsafe_root(real_dir: str) -> bool:
    """Return True if ``real_dir`` is ``/``, ``$HOME``, a sensitive dir, or inside a forbidden system root.

    Nested paths such as ``/etc/ssh`` or ``$HOME/.ssh`` are rejected even when the
    requested basename is not itself on the secret denylist. ``/tmp`` and other
    non-system directories remain eligible workspace roots.
    """
    home_real = os.path.realpath(os.path.expanduser("~"))
    # Exact broad roots stay forbidden, including the process home directory.
    if real_dir == "/" or real_dir == home_real:
        return True
    for forbidden in SYSTEM_FORBIDDEN_ROOTS:
        if forbidden == "/":
            continue
        # Prefix match covers every descendant of a forbidden system root.
        if real_dir == forbidden or real_dir.startswith(forbidden + os.sep):
            return True
    # Sensitive directory components such as .ssh or .config also disqualify a root.
    if _is_sensitive_path(real_dir):
        return True
    return False


def _find_git_root(start_dir: str) -> str | None:
    """Walk upward from ``start_dir`` to locate the enclosing ``.git`` repository root."""
    cur = os.path.realpath(start_dir)
    while cur:
        # Stop before treating a forbidden or sensitive directory as a repository root.
        if _is_unsafe_root(cur):
            return None
        if os.path.exists(os.path.join(cur, ".git")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    return None


def _compute_allowed_roots(pane_cwd: str | None) -> list[str]:
    """Compute canonical allowed workspace roots from the active pane CWD and ``WEB_SHELL_FILE_ROOTS``."""
    roots: list[str] = []
    # Explicit administrator allowlist (colon-separated), still banning broad system roots.
    raw_extra = os.environ.get("WEB_SHELL_FILE_ROOTS", "")
    for entry in raw_extra.split(os.pathsep):
        trimmed = entry.strip()
        if not trimmed:
            continue
        real_entry = os.path.realpath(os.path.expanduser(trimmed))
        if os.path.isdir(real_entry) and not _is_unsafe_root(real_entry):
            if real_entry not in roots:
                roots.append(real_entry)
    # Active pane repository root (or pane_cwd if nested below $HOME and not a broad root).
    if pane_cwd:
        real_cwd = os.path.realpath(pane_cwd)
        if os.path.isdir(real_cwd) and not _is_unsafe_root(real_cwd):
            git_root = _find_git_root(real_cwd)
            candidate = git_root or real_cwd
            if not _is_unsafe_root(candidate) and candidate not in roots:
                roots.append(candidate)
    return roots


def _validate_and_read_workspace_file(
    raw_path: object,
    pane_cwd: str | None,
) -> tuple[int, dict[str, object]]:
    """Validate path containment, secret denylist, regular-file type, size, and UTF-8 encoding.

    The open uses ``O_NOFOLLOW`` and ``O_NONBLOCK`` so a replaced symlink or a FIFO
    cannot block the proxy. Reads stop at ``MAX_FILE_READ_BYTES + 1``.
    """
    norm_path, status, err = _parse_requested_file_path(raw_path)
    if err is not None or norm_path is None:
        return status, {"error": err or "invalid path"}

    expanded = os.path.expanduser(norm_path) if norm_path.startswith("~/") else norm_path
    if not os.path.isabs(expanded):
        if not pane_cwd:
            return 400, {"error": "unable to resolve active pane working directory"}
        candidate = os.path.join(pane_cwd, expanded)
    else:
        candidate = expanded

    allowed_roots = _compute_allowed_roots(pane_cwd)
    if not allowed_roots:
        return 403, {"error": "active pane directory is outside allowed workspace roots"}

    # Canonicalize symlinks BEFORE verifying containment so symlink escapes always fail closed.
    real_target = os.path.realpath(candidate)
    matched_root: str | None = None
    for root in allowed_roots:
        try:
            if os.path.commonpath([real_target, root]) == root:
                matched_root = root
                break
        except ValueError:
            continue
    if matched_root is None:
        return 403, {"error": "path is outside allowed workspace root"}

    # Check both the lexical candidate and resolved realpath against the secret denylist.
    if _is_sensitive_path(candidate) or _is_sensitive_path(real_target):
        return 403, {"error": "access to sensitive files is blocked"}

    open_flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    try:
        fd = os.open(real_target, open_flags)
    except FileNotFoundError:
        return 404, {"error": "file not found"}
    except IsADirectoryError:
        return 400, {"error": "path is a directory"}
    except OSError as exc:
        if exc.errno in (errno.ELOOP, errno.EACCES, errno.EPERM):
            return 403, {"error": "file access denied"}
        if exc.errno == errno.EISDIR:
            return 400, {"error": "path is a directory"}
        if exc.errno in (errno.ENOENT, errno.ENOTDIR):
            return 404, {"error": "file not found"}
        return 500, {"error": "unable to open file"}

    try:
        st = os.fstat(fd)
        if stat.S_ISDIR(st.st_mode):
            return 400, {"error": "path is a directory"}
        if not stat.S_ISREG(st.st_mode):
            return 403, {"error": "only regular files can be read"}

        # Bounded read loop (never trust st_size alone for virtual files).
        buf = bytearray()
        while len(buf) <= MAX_FILE_READ_BYTES:
            chunk = os.read(fd, min(65536, MAX_FILE_READ_BYTES + 1 - len(buf)))
            if not chunk:
                break
            buf.extend(chunk)
        if len(buf) > MAX_FILE_READ_BYTES:
            return 413, {
                "error": "file exceeds 1 MiB limit",
                "max_bytes": MAX_FILE_READ_BYTES,
            }
    finally:
        os.close(fd)

    if b"\x00" in buf:
        return 415, {"error": "binary files cannot be copied"}
    try:
        text = buf.decode("utf-8")
    except UnicodeDecodeError:
        return 415, {"error": "non-UTF-8 files cannot be copied"}

    rel_path = os.path.relpath(real_target, matched_root)
    line_count = 0 if not text else text.count("\n") + (0 if text.endswith("\n") else 1)
    return 200, {
        "path": rel_path,
        "abs_path": real_target,
        "size_bytes": len(buf),
        "line_count": line_count,
        "content": text,
    }


async def _resolve_active_pane_cwd(
    client_id: str | None, pane_id: str | None
) -> str | None:
    """Resolve the live pane working directory for a browser client or pane id.

    Prefer the registered ``@clws_tty_<client_id>`` client, then an explicit pane,
    then the first attached active pane. Returns ``None`` when tmux has no pane.
    """
    if isinstance(client_id, str) and CLIENT_ID_RE.match(client_id):
        rc, out, _err = await _tmux_exec(
            "show-option", "-gqv", f"@clws_tty_{client_id}"
        )
        tty = out.strip() if rc == 0 else ""
        if tty:
            rc_c, out_c, _ = await _tmux_exec(
                "list-clients",
                "-F",
                "#{client_tty}\t#{pane_current_path}",
            )
            if rc_c == 0:
                for line in out_c.splitlines():
                    parts = line.split("\t", 1)
                    if len(parts) == 2 and parts[0] == tty and parts[1]:
                        return parts[1]
    if isinstance(pane_id, str) and PANE_ID_RE.match(pane_id):
        rc_p, out_p, _ = await _tmux_exec(
            "display-message",
            "-p",
            "-t",
            pane_id,
            "#{pane_current_path}",
        )
        cwd = out_p.strip() if rc_p == 0 else ""
        if cwd:
            return cwd
    rc_l, out_l, _ = await _tmux_exec(
        "list-panes",
        "-a",
        "-F",
        "#{session_attached}\t#{window_active}\t#{pane_active}\t#{pane_current_path}",
    )
    if rc_l != 0:
        return None
    fallback: str | None = None
    for line in out_l.splitlines():
        parts = line.split("\t")
        if len(parts) != 4 or not parts[3]:
            continue
        attached, window_active, pane_active, cwd = parts
        if attached == "1" and window_active == "1" and pane_active == "1":
            return cwd
        if fallback is None and pane_active == "1":
            fallback = cwd
    return fallback


class WebShellProxy:
    """Loopback HTTP/WebSocket reverse proxy with tmux control endpoints."""

    def __init__(
        self,
        *,
        host: str,
        port: int,
        upstream_port: int | None,
        check_origin: bool,
        expected_auth: str,
    ) -> None:
        self.host = host
        self.port = port
        self.upstream_port = upstream_port
        self.check_origin = check_origin
        self.expected_auth = expected_auth
        self._active_writers: set[asyncio.StreamWriter] = set()
        self._active_client_ids: dict[str, int] = {}
        self._tmux_mutation_lock = asyncio.Lock()
        self.server: asyncio.AbstractServer | None = None

    async def start(self) -> None:
        """Bind the loopback TCP listener."""
        self.server = await asyncio.start_server(
            self._handle_client,
            self.host,
            self.port,
        )

    async def close(self) -> None:
        """Close the listener and abort active proxy sockets within 2 seconds."""
        if self.server is not None:
            self.server.close()
        for writer in list(self._active_writers):
            try:
                writer.close()
            except OSError:
                pass
        if self.server is not None:
            try:
                await asyncio.wait_for(self.server.wait_closed(), timeout=2.0)
            except asyncio.TimeoutError:
                pass

    def _is_authorized(self, headers: dict[str, str]) -> bool:
        """Constant-time HTTP Basic authentication check."""
        auth = headers.get("authorization", "")
        return hmac.compare_digest(auth, self.expected_auth)

    async def _send_and_close(self, writer: asyncio.StreamWriter, raw: bytes) -> None:
        """Write one complete HTTP response and flush."""
        writer.write(raw)
        await writer.drain()

    async def _read_http_head(
        self, reader: asyncio.StreamReader
    ) -> (
        tuple[str, str, str, list[tuple[str, str]], dict[str, str], bytes] | str | None
    ):
        """Read HTTP request line and headers with strict 16 KiB, timeout, and smuggling guards.

        Returns ``None`` on EOF/timeout, ``"too_large"`` on >16 KiB headers,
        ``"bad_request"`` on lone CR/LF or duplicate singleton headers, or a tuple
        of ``(method, target, version, raw_headers, lower_headers, remainder)``.
        """
        buf = bytearray()
        while b"\r\n\r\n" not in buf:
            try:
                chunk = await asyncio.wait_for(
                    reader.read(4096), timeout=HTTP_READ_TIMEOUT_SEC
                )
            except asyncio.TimeoutError:
                return None
            if not chunk:
                return None
            buf.extend(chunk)
            if len(buf) > MAX_HEADER_BYTES and b"\r\n\r\n" not in buf:
                return "too_large"
        split_at = buf.index(b"\r\n\r\n")
        head_bytes = bytes(buf[:split_at])
        if len(head_bytes) > MAX_HEADER_BYTES:
            return "too_large"
        rest = bytes(buf[split_at + 4 :])
        lines = head_bytes.decode("iso-8859-1").split("\r\n")
        if not lines:
            return None
        # Reject any lone CR or LF inside request line or headers (smuggling guard).
        for line in lines:
            if "\r" in line or "\n" in line:
                return "bad_request"
        parts = lines[0].split(" ")
        if len(parts) != 3:
            return "bad_request"
        method, target, version = parts
        if (
            not method
            or not target.startswith("/")
            or not version.startswith("HTTP/1.")
        ):
            return "bad_request"
        raw_headers: list[tuple[str, str]] = []
        lower_headers: dict[str, str] = {}
        for line in lines[1:]:
            if ":" not in line:
                return "bad_request"
            k, v = line.split(":", 1)
            key = k.strip()
            val = v.strip()
            if not HEADER_NAME_RE.match(key):
                return "bad_request"
            lower_k = key.lower()
            if lower_k in SINGLETON_HEADERS and lower_k in lower_headers:
                return "bad_request"
            raw_headers.append((key, val))
            lower_headers[lower_k] = val
        return method, target, version, raw_headers, lower_headers, rest

    async def _read_json_body(
        self,
        reader: asyncio.StreamReader,
        headers: dict[str, str],
        initial: bytes,
    ) -> tuple[int, dict[str, Any] | None]:
        """Validate ``Content-Type`` and ``Content-Length`` and parse a complete JSON object."""
        ctype = headers.get("content-type", "").split(";", 1)[0].strip().lower()
        if ctype != "application/json":
            return 415, None
        raw_len = headers.get("content-length")
        if raw_len is None:
            return 400, None
        try:
            content_length = int(raw_len)
        except ValueError:
            return 400, None
        if content_length < 0:
            return 400, None
        if content_length > MAX_BODY_BYTES:
            return 413, None
        data = bytearray(initial)
        while len(data) < content_length:
            try:
                chunk = await asyncio.wait_for(
                    reader.read(min(4096, content_length - len(data))),
                    timeout=HTTP_READ_TIMEOUT_SEC,
                )
            except asyncio.TimeoutError:
                return 400, None
            if not chunk:
                break
            data.extend(chunk)
        if len(data) > MAX_BODY_BYTES:
            return 413, None
        if len(data) < content_length:
            return 400, None
        try:
            parsed = json.loads(bytes(data[:content_length]).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return 400, None
        if not isinstance(parsed, dict):
            return 400, None
        return 200, parsed

    def _check_csrf(self, headers: dict[str, str]) -> bool:
        """Enforce same-origin on state-changing ``POST /api/tmux/*`` requests."""
        origin = headers.get("origin", "")
        host = headers.get("host", "")
        if origin:
            return _origin_matches_host(origin, host)
        # Fallback allowed only when the browser explicitly attests same-origin.
        return headers.get("sec-fetch-site", "").lower() == "same-origin"

    async def _handle_api(
        self,
        method: str,
        parsed_url: urllib.parse.SplitResult,
        headers: dict[str, str],
        reader: asyncio.StreamReader,
        rest: bytes,
        writer: asyncio.StreamWriter,
    ) -> None:
        """Dispatch ``/api/tmux/*`` control-plane requests."""
        path = parsed_url.path
        qs = urllib.parse.parse_qs(parsed_url.query)
        if path == "/api/tmux/tree":
            if method != "GET":
                await self._send_and_close(
                    writer, _json_response(405, {"error": "method not allowed"})
                )
                return
            raw_cid = qs.get("client_id", [None])[0]
            tree = await _build_tree(raw_cid)
            await self._send_and_close(writer, _json_response(200, tree))
            return

        if path == "/api/tmux/file":
            await self._handle_file_read(method, headers, reader, rest, writer)
            return

        if path not in (
            "/api/tmux/switch",
            "/api/tmux/new-session",
            "/api/tmux/new-window",
            "/api/tmux/kill-session",
        ):
            await self._send_and_close(
                writer, _json_response(404, {"error": "not found"})
            )
            return

        if method != "POST":
            await self._send_and_close(
                writer, _json_response(405, {"error": "method not allowed"})
            )
            return

        if not self._check_csrf(headers):
            await self._send_and_close(
                writer, _json_response(403, {"error": "cross-origin request rejected"})
            )
            return

        body_status, payload = await self._read_json_body(reader, headers, rest)
        if body_status != 200 or payload is None:
            await self._send_and_close(
                writer,
                _json_response(
                    body_status, {"error": HTTP_REASON_PHRASES[body_status]}
                ),
            )
            return

        raw_cid = payload.get("client_id")
        if raw_cid is not None:
            if not isinstance(raw_cid, str) or not CLIENT_ID_RE.match(raw_cid):
                await self._send_and_close(
                    writer, _json_response(400, {"error": "invalid client_id"})
                )
                return
            cid: str | None = raw_cid
        else:
            cid = None

        if path == "/api/tmux/switch":
            await self._handle_switch(payload, cid, writer)
        elif path == "/api/tmux/new-session":
            await self._handle_new_session(payload, cid, writer)
        elif path == "/api/tmux/new-window":
            await self._handle_new_window(payload, cid, writer)
        elif path == "/api/tmux/kill-session":
            await self._handle_kill_session(payload, cid, writer)

    async def _handle_file_read(
        self,
        method: str,
        headers: dict[str, str],
        reader: asyncio.StreamReader,
        rest: bytes,
        writer: asyncio.StreamWriter,
    ) -> None:
        """Serve one authenticated, CSRF-checked UTF-8 workspace file read."""
        if method != "POST":
            await self._send_and_close(
                writer, _json_response(405, {"error": "method not allowed"})
            )
            return
        if not self._check_csrf(headers):
            await self._send_and_close(
                writer, _json_response(403, {"error": "cross-origin request rejected"})
            )
            return
        body_status, payload = await self._read_json_body(reader, headers, rest)
        if body_status != 200 or payload is None:
            await self._send_and_close(
                writer,
                _json_response(
                    body_status, {"error": HTTP_REASON_PHRASES[body_status]}
                ),
            )
            return

        raw_cid = payload.get("client_id")
        if raw_cid is not None and (
            not isinstance(raw_cid, str) or not CLIENT_ID_RE.match(raw_cid)
        ):
            await self._send_and_close(
                writer, _json_response(400, {"error": "invalid client_id"})
            )
            return
        raw_pane = payload.get("pane_id")
        if raw_pane is not None and (
            not isinstance(raw_pane, str) or not PANE_ID_RE.match(raw_pane)
        ):
            await self._send_and_close(
                writer, _json_response(400, {"error": "invalid pane_id"})
            )
            return

        pane_cwd = await _resolve_active_pane_cwd(
            raw_cid if isinstance(raw_cid, str) else None,
            raw_pane if isinstance(raw_pane, str) else None,
        )
        # File IO is blocking; keep the event loop free for concurrent tree reads.
        status, file_payload = await asyncio.to_thread(
            _validate_and_read_workspace_file, payload.get("path"), pane_cwd
        )
        await self._send_and_close(writer, _json_response(status, file_payload))

    async def _handle_switch(
        self,
        payload: dict[str, Any],
        client_id: str | None,
        writer: asyncio.StreamWriter,
    ) -> None:
        """Switch the resolved tmux client in-place to ``session[:window[.pane]]``."""
        session = payload.get("session")
        window_id = payload.get("window_id")
        pane_id = payload.get("pane_id")
        if not isinstance(session, str) or not SESSION_RE.match(session):
            await self._send_and_close(
                writer, _json_response(400, {"error": "invalid session name"})
            )
            return
        if window_id is not None and (
            not isinstance(window_id, str) or not WINDOW_ID_RE.match(window_id)
        ):
            await self._send_and_close(
                writer, _json_response(400, {"error": "invalid window_id"})
            )
            return
        if pane_id is not None and (
            not isinstance(pane_id, str) or not PANE_ID_RE.match(pane_id)
        ):
            await self._send_and_close(
                writer, _json_response(400, {"error": "invalid pane_id"})
            )
            return

        rc, _out, _err = await _tmux_exec("has-session", "-t", f"={session}")
        if rc != 0:
            await self._send_and_close(
                writer, _json_response(404, {"error": "session not found"})
            )
            return

        if window_id is not None:
            rc_w, out_w, _ = await _tmux_exec(
                "display-message", "-p", "-t", window_id, "#{session_name}"
            )
            if rc_w != 0 or out_w.strip() != session:
                await self._send_and_close(
                    writer,
                    _json_response(404, {"error": "window not found in session"}),
                )
                return

        target_window: str | None = window_id
        if pane_id is not None:
            rc_p, out_p, _ = await _tmux_exec(
                "display-message",
                "-p",
                "-t",
                pane_id,
                "#{session_name}\t#{window_id}",
            )
            parts = out_p.strip().split("\t") if rc_p == 0 else []
            if (
                len(parts) != 2
                or parts[0] != session
                or (window_id is not None and parts[1] != window_id)
                or not WINDOW_ID_RE.match(parts[1])
            ):
                await self._send_and_close(
                    writer, _json_response(404, {"error": "pane not found in target"})
                )
                return
            if target_window is None:
                target_window = parts[1]

        live_clients = await _list_live_clients()
        tty = await _resolve_client_tty(client_id, live_clients)
        if not tty:
            await self._send_and_close(
                writer,
                _json_response(409, {"error": "no unambiguous attached tmux client"}),
            )
            return

        await _ensure_session_ergonomics(session)
        if target_window is not None:
            rc_sel_w, _ow, err_sel_w = await _tmux_exec(
                "select-window", "-t", target_window
            )
            if rc_sel_w != 0:
                await self._send_and_close(
                    writer,
                    _json_response(
                        500, {"error": f"select-window failed: {err_sel_w.strip()}"}
                    ),
                )
                return
        if pane_id is not None:
            rc_sel_p, _op, err_sel_p = await _tmux_exec("select-pane", "-t", pane_id)
            if rc_sel_p != 0:
                await self._send_and_close(
                    writer,
                    _json_response(
                        500, {"error": f"select-pane failed: {err_sel_p.strip()}"}
                    ),
                )
                return
        rc_sw, _out, err_sw = await _tmux_exec(
            "switch-client", "-c", tty, "-t", f"={session}"
        )
        if rc_sw != 0:
            await self._send_and_close(
                writer,
                _json_response(500, {"error": f"switch failed: {err_sw.strip()}"}),
            )
            return

        tree = await _build_tree(client_id)
        await self._send_and_close(writer, _json_response(200, tree))

    async def _handle_new_session(
        self,
        payload: dict[str, Any],
        client_id: str | None,
        writer: asyncio.StreamWriter,
    ) -> None:
        """Create a detached tmux session (idempotent) and switch this client into it."""
        name = payload.get("name")
        if not isinstance(name, str) or not SESSION_RE.match(name):
            await self._send_and_close(
                writer, _json_response(400, {"error": "invalid session name"})
            )
            return

        rc_new, _out, err_new = await _tmux_exec("new-session", "-d", "-s", name)
        if rc_new != 0:
            rc_has, _o2, _e2 = await _tmux_exec("has-session", "-t", f"={name}")
            if rc_has != 0:
                await self._send_and_close(
                    writer,
                    _json_response(
                        500, {"error": f"cannot create session: {err_new.strip()}"}
                    ),
                )
                return

        await _ensure_session_ergonomics(name)
        live_clients = await _list_live_clients()
        tty = await _resolve_client_tty(client_id, live_clients)
        if tty:
            await _tmux_exec("switch-client", "-c", tty, "-t", f"={name}")
        tree = await _build_tree(client_id)
        await self._send_and_close(writer, _json_response(200, tree))

    async def _handle_new_window(
        self,
        payload: dict[str, Any],
        client_id: str | None,
        writer: asyncio.StreamWriter,
    ) -> None:
        """Create a new window in ``session`` and switch this client into it."""
        session = payload.get("session")
        name = payload.get("name")
        if not isinstance(session, str) or not SESSION_RE.match(session):
            await self._send_and_close(
                writer, _json_response(400, {"error": "invalid session name"})
            )
            return
        if name is not None and name != "":
            if not isinstance(name, str) or not WINDOW_NAME_RE.match(name):
                await self._send_and_close(
                    writer, _json_response(400, {"error": "invalid window name"})
                )
                return

        rc_has, _o, _e = await _tmux_exec("has-session", "-t", f"={session}")
        if rc_has != 0:
            await self._send_and_close(
                writer, _json_response(404, {"error": "session not found"})
            )
            return

        cmd = ["new-window", "-P", "-F", "#{window_id}", "-t", f"={session}:"]
        if isinstance(name, str) and name:
            cmd.extend(["-n", name])
        rc_nw, _out_nw, err_nw = await _tmux_exec(*cmd)
        if rc_nw != 0:
            await self._send_and_close(
                writer,
                _json_response(
                    500, {"error": f"cannot create window: {err_nw.strip()}"}
                ),
            )
            return

        await _ensure_session_ergonomics(session)
        live_clients = await _list_live_clients()
        tty = await _resolve_client_tty(client_id, live_clients)
        if tty:
            await _tmux_exec("switch-client", "-c", tty, "-t", f"={session}")
        tree = await _build_tree(client_id)
        await self._send_and_close(writer, _json_response(200, tree))

    async def _handle_kill_session(
        self,
        payload: dict[str, Any],
        client_id: str | None,
        writer: asyncio.StreamWriter,
    ) -> None:
        """Close an existing tmux session safely after migrating attached clients.

        Serialized through ``self._tmux_mutation_lock`` so concurrent kills
        across browser tabs cannot destroy the last remaining tmux session.
        Every live client attached to ``session`` is switched to a deterministic
        surviving session before ``kill-session -t =<session>`` runs so tmux's
        ``detach-on-destroy`` never disconnects sibling tabs.
        """
        session = payload.get("session")
        if not isinstance(session, str) or not SESSION_RE.match(session):
            await self._send_and_close(
                writer, _json_response(400, {"error": "invalid session name"})
            )
            return

        async with self._tmux_mutation_lock:
            rc_ls, out_ls, _err_ls = await _tmux_exec(
                "list-sessions", "-F", "#{session_name}"
            )
            # Keep raw line names (no .strip()) so whitespace-padded invalid names cannot alias valid ones.
            all_sessions = (
                [line for line in out_ls.splitlines() if line] if rc_ls == 0 else []
            )
            if session not in all_sessions:
                await self._send_and_close(
                    writer, _json_response(404, {"error": "session not found"})
                )
                return

            remaining = sorted(
                s for s in all_sessions if s != session and SESSION_RE.match(s)
            )
            if not remaining:
                await self._send_and_close(
                    writer,
                    _json_response(
                        409, {"error": "cannot close the last remaining session"}
                    ),
                )
                return

            # Deterministic fallback: prefer default 'web' session when present, else first sorted.
            fallback = "web" if "web" in remaining else remaining[0]

            # Migrate every live client currently attached to the target session before killing it.
            live_clients = await _list_live_clients()
            attached_clients = [c for c in live_clients if c["session"] == session]
            if attached_clients:
                await _ensure_session_ergonomics(fallback)
                for client in attached_clients:
                    rc_sw, _out_sw, err_sw = await _tmux_exec(
                        "switch-client", "-c", client["tty"], "-t", f"={fallback}"
                    )
                    if rc_sw != 0:
                        # Tolerate a client that disconnected mid-flight; abort if still live.
                        current_ttys = {c["tty"] for c in await _list_live_clients()}
                        if client["tty"] in current_ttys:
                            await self._send_and_close(
                                writer,
                                _json_response(
                                    500,
                                    {
                                        "error": f"switch-client failed: {err_sw.strip()}"
                                    },
                                ),
                            )
                            return

            rc_kill, _out_k, err_kill = await _tmux_exec(
                "kill-session", "-t", f"={session}"
            )
            if rc_kill != 0:
                rc_has, _o_h, _e_h = await _tmux_exec(
                    "has-session", "-t", f"={session}"
                )
                if rc_has != 0:
                    await self._send_and_close(
                        writer, _json_response(404, {"error": "session not found"})
                    )
                    return
                await self._send_and_close(
                    writer,
                    _json_response(
                        500, {"error": f"cannot close session: {err_kill.strip()}"}
                    ),
                )
                return

            tree = await _build_tree(client_id)
        await self._send_and_close(writer, _json_response(200, tree))

    async def _pipe_stream(
        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        """Forward raw bytes from ``reader`` to ``writer`` until EOF or error."""
        try:
            while True:
                chunk = await reader.read(65536)
                if not chunk:
                    break
                writer.write(chunk)
                await writer.drain()
        except (ConnectionError, OSError, asyncio.CancelledError):
            pass
        finally:
            try:
                if writer.can_write_eof():
                    writer.write_eof()
            except (OSError, RuntimeError):
                pass

    async def _proxy_ws(
        self,
        parsed_url: urllib.parse.SplitResult,
        raw_headers: list[tuple[str, str]],
        lower_headers: dict[str, str],
        reader: asyncio.StreamReader,
        rest: bytes,
        writer: asyncio.StreamWriter,
    ) -> None:
        """Tunnel a validated ``/ws`` upgrade bidirectionally to internal ``ttyd``."""
        if self.check_origin:
            origin = lower_headers.get("origin", "")
            host = lower_headers.get("host", "")
            if not _origin_matches_host(origin, host):
                await self._send_and_close(
                    writer, _json_response(403, {"error": "origin mismatch"})
                )
                return

        if self.upstream_port is None:
            await self._send_and_close(
                writer, _json_response(502, {"error": "upstream unavailable"})
            )
            return

        # Strip untrusted ?arg= and forward only a validated clws_client tag as ?arg=.
        qs = urllib.parse.parse_qs(parsed_url.query)
        raw_cid = qs.get("clws_client", [None])[0]
        validated_cid = raw_cid if (raw_cid and CLIENT_ID_RE.match(raw_cid)) else None
        if validated_cid:
            upstream_target = f"/ws?arg={urllib.parse.quote(validated_cid, safe='')}"
        else:
            upstream_target = "/ws"

        try:
            up_reader, up_writer = await asyncio.open_connection(
                "127.0.0.1", self.upstream_port
            )
        except OSError:
            await self._send_and_close(
                writer, _json_response(502, {"error": "upstream unavailable"})
            )
            return

        self._active_writers.add(up_writer)
        if validated_cid:
            self._active_client_ids[validated_cid] = (
                self._active_client_ids.get(validated_cid, 0) + 1
            )
        try:
            req_lines = [f"GET {upstream_target} HTTP/1.1"]
            for key, val in raw_headers:
                req_lines.append(f"{key}: {val}")
            up_writer.write(
                ("\r\n".join(req_lines) + "\r\n\r\n").encode("iso-8859-1") + rest
            )
            await up_writer.drain()

            t1 = asyncio.create_task(self._pipe_stream(reader, up_writer))
            t2 = asyncio.create_task(self._pipe_stream(up_reader, writer))
            done, pending = await asyncio.wait(
                {t1, t2}, return_when=asyncio.FIRST_COMPLETED
            )
            for task in pending:
                task.cancel()
            await asyncio.gather(*pending, *done, return_exceptions=True)
        finally:
            self._active_writers.discard(up_writer)
            try:
                up_writer.close()
                await up_writer.wait_closed()
            except OSError:
                pass
            if validated_cid:
                remaining = self._active_client_ids.get(validated_cid, 1) - 1
                if remaining <= 0:
                    self._active_client_ids.pop(validated_cid, None)
                    await _tmux_exec("set-option", "-gu", f"@clws_tty_{validated_cid}")
                else:
                    self._active_client_ids[validated_cid] = remaining

    async def _proxy_http(
        self,
        method: str,
        target: str,
        raw_headers: list[tuple[str, str]],
        rest: bytes,
        writer: asyncio.StreamWriter,
    ) -> None:
        """Forward a standard HTTP/1.1 request to internal ``ttyd`` with ``Connection: close``.

        Security headers are injected into the proxied response head (never /ws).
        """
        if self.upstream_port is None:
            await self._send_and_close(
                writer, _json_response(502, {"error": "upstream unavailable"})
            )
            return

        try:
            up_reader, up_writer = await asyncio.open_connection(
                "127.0.0.1", self.upstream_port
            )
        except OSError:
            await self._send_and_close(
                writer, _json_response(502, {"error": "upstream unavailable"})
            )
            return

        self._active_writers.add(up_writer)
        try:
            lines = [f"{method} {target} HTTP/1.1"]
            for key, val in raw_headers:
                if key.lower() == "connection":
                    continue
                lines.append(f"{key}: {val}")
            lines.append("Connection: close")
            up_writer.write(
                ("\r\n".join(lines) + "\r\n\r\n").encode("iso-8859-1") + rest
            )
            await up_writer.drain()

            # Read upstream response head so we can inject baseline security headers.
            buf = bytearray()
            head_bytes = b""
            while b"\r\n\r\n" not in buf:
                try:
                    chunk = await asyncio.wait_for(
                        up_reader.read(4096), timeout=HTTP_READ_TIMEOUT_SEC
                    )
                except asyncio.TimeoutError:
                    return
                if not chunk:
                    if buf:
                        writer.write(bytes(buf))
                        await writer.drain()
                    return
                buf.extend(chunk)
                if len(buf) > MAX_HEADER_BYTES and b"\r\n\r\n" not in buf:
                    # Fallback: stream as-is if head is unexpectedly large.
                    writer.write(bytes(buf))
                    await writer.drain()
                    await self._pipe_stream(up_reader, writer)
                    return
            split_at = buf.index(b"\r\n\r\n")
            head_bytes = bytes(buf[:split_at])
            remainder = bytes(buf[split_at + 4 :])
            head_text = head_bytes.decode("iso-8859-1")
            head_lines = head_text.split("\r\n")
            lower = {
                line.split(":", 1)[0].strip().lower()
                for line in head_lines[1:]
                if ":" in line
            }
            for hk, hv in (
                ("X-Content-Type-Options", "nosniff"),
                ("X-Frame-Options", "DENY"),
                ("Referrer-Policy", "no-referrer"),
            ):
                if hk.lower() not in lower:
                    head_lines.append(f"{hk}: {hv}")
            writer.write(
                ("\r\n".join(head_lines) + "\r\n\r\n").encode("iso-8859-1") + remainder
            )
            await writer.drain()
            await self._pipe_stream(up_reader, writer)
        finally:
            self._active_writers.discard(up_writer)
            try:
                up_writer.close()
                await up_writer.wait_closed()
            except OSError:
                pass

    async def _handle_client(
        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        """Main per-connection handler enforcing auth before dispatching."""
        self._active_writers.add(writer)
        try:
            head = await self._read_http_head(reader)
            if head is None:
                return
            if head == "too_large":
                await self._send_and_close(
                    writer, _json_response(431, {"error": "headers too large"})
                )
                return
            if head == "bad_request":
                await self._send_and_close(
                    writer, _json_response(400, {"error": "malformed request"})
                )
                return
            method, target, _version, raw_headers, lower_headers, rest = head
            parsed_url = urllib.parse.urlsplit(target)

            # Public GET-only static PWA manifest & icons so Chrome/Android WebAPK fetchers succeed without 401.
            pwa_entry = _PUBLIC_PWA_ROUTES.get(parsed_url.path)
            if pwa_entry is not None:
                if method != "GET":
                    await self._send_and_close(
                        writer, _json_response(405, {"error": "method not allowed"})
                    )
                    return
                content_type, cache_control, builder = pwa_entry
                await self._send_and_close(
                    writer,
                    _http_response_bytes(
                        200,
                        builder(),
                        content_type=content_type,
                        cache_control=cache_control,
                    ),
                )
                return

            if not self._is_authorized(lower_headers):
                await self._send_and_close(
                    writer,
                    _json_response(
                        401,
                        {"error": "authentication required"},
                        extra_headers=[("WWW-Authenticate", 'Basic realm="ttyd"')],
                    ),
                )
                return

            if parsed_url.path == "/sw.js":
                # Service worker is same-origin only and must not be cached by the browser.
                if method != "GET":
                    await self._send_and_close(
                        writer, _json_response(405, {"error": "method not allowed"})
                    )
                    return
                await self._send_and_close(
                    writer,
                    _http_response_bytes(
                        200,
                        WEB_SHELL_SW_JS,
                        content_type="application/javascript; charset=utf-8",
                        extra_headers=[("Service-Worker-Allowed", "/")],
                        cache_control="no-cache",
                    ),
                )
                return

            if parsed_url.path.startswith("/api/tmux/"):
                await self._handle_api(
                    method, parsed_url, lower_headers, reader, rest, writer
                )
                return

            is_ws = (
                parsed_url.path == "/ws"
                and lower_headers.get("upgrade", "").lower() == "websocket"
            )
            if is_ws:
                await self._proxy_ws(
                    parsed_url, raw_headers, lower_headers, reader, rest, writer
                )
                return

            await self._proxy_http(method, target, raw_headers, rest, writer)
        except (ConnectionError, OSError):
            pass
        finally:
            self._active_writers.discard(writer)
            try:
                writer.close()
                await writer.wait_closed()
            except OSError:
                pass


async def _wait_for_upstream(
    port: int, child: asyncio.subprocess.Process, timeout: float = 5.0
) -> int | None:
    """Wait until the internal child accepts TCP connections or exits early."""
    loop = asyncio.get_running_loop()
    deadline = loop.time() + timeout
    while loop.time() < deadline:
        if child.returncode is not None:
            return int(child.returncode)
        try:
            reader, writer = await asyncio.open_connection("127.0.0.1", port)
            writer.close()
            await writer.wait_closed()
            return None
        except OSError:
            await asyncio.sleep(0.05)
    raise RuntimeError(f"internal upstream did not listen on 127.0.0.1:{port}")


async def _terminate_child(child: asyncio.subprocess.Process) -> None:
    """Gracefully terminate and reap the supervised child process."""
    if child.returncode is not None:
        return
    try:
        child.terminate()
    except ProcessLookupError:
        return
    try:
        await asyncio.wait_for(child.wait(), timeout=3.0)
    except asyncio.TimeoutError:
        try:
            child.kill()
        except ProcessLookupError:
            return
        await asyncio.wait_for(child.wait(), timeout=3.0)


async def _run(args: argparse.Namespace) -> int:
    """Supervise optional child ``ttyd`` and run the proxy until shutdown."""
    expected_auth = _validate_credential(os.environ.get("WEB_SHELL_CREDENTIAL", ""))
    check_origin = args.check_origin == "1"
    child: asyncio.subprocess.Process | None = None
    proxy: WebShellProxy | None = None
    upstream_port: int | None = args.upstream_port

    child_argv = list(args.child)
    if child_argv and child_argv[0] == "--":
        child_argv = child_argv[1:]

    try:
        if not args.no_child:
            if not child_argv:
                raise SystemExit(
                    "error: missing child command after '--' (or pass --no-child)"
                )
            internal_port = _pick_free_loopback_port()
            resolved_argv = [
                str(internal_port) if tok == INTERNAL_PORT_SENTINEL else tok
                for tok in child_argv
            ]
            child = await asyncio.create_subprocess_exec(*resolved_argv)
            upstream_port = internal_port
            early_rc = await _wait_for_upstream(internal_port, child)
            if early_rc is not None:
                return early_rc

        proxy = WebShellProxy(
            host=args.host,
            port=args.port,
            upstream_port=upstream_port,
            check_origin=check_origin,
            expected_auth=expected_auth,
        )
        await proxy.start()

        stop_event = asyncio.Event()
        loop = asyncio.get_running_loop()

        def _request_stop() -> None:
            stop_event.set()

        for sig in (signal.SIGTERM, signal.SIGINT):
            try:
                loop.add_signal_handler(sig, _request_stop)
            except NotImplementedError:
                pass

        child_wait: asyncio.Task[int] | None = (
            asyncio.create_task(child.wait()) if child is not None else None
        )
        stop_wait = asyncio.create_task(stop_event.wait())
        tasks = {stop_wait}
        if child_wait is not None:
            tasks.add(child_wait)
        done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        for task in pending:
            task.cancel()
        await asyncio.gather(*pending, return_exceptions=True)

        if stop_wait in done:
            return 0
        if child_wait in done:
            return int(child_wait.result())
        return 0
    finally:
        if proxy is not None:
            await proxy.close()
        if child is not None:
            await _terminate_child(child)


def _parse_args(argv: list[str]) -> argparse.Namespace:
    """Parse CLI arguments."""
    parser = argparse.ArgumentParser(
        description="Stdlib loopback proxy and tmux control plane for web-shell."
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--check-origin", choices=("0", "1"), default="1")
    parser.add_argument("--no-child", action="store_true")
    parser.add_argument("--upstream-port", type=int, default=None)
    parser.add_argument("child", nargs=argparse.REMAINDER)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Entry point."""
    args = _parse_args(sys.argv[1:] if argv is None else argv)
    return asyncio.run(_run(args))


if __name__ == "__main__":
    raise SystemExit(main())

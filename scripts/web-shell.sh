#!/usr/bin/env bash
# Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
# Web shell: serve a shared tmux session in the browser via ttyd with OSC 52
# clipboard support for fullscreen TUIs (OpenCode, Claude Code, Neovim), a
# coarse-pointer mobile layer (auto font, touch keys, wake lock), PWA standalone
# metadata for phones, hardened client defaults, binary-gated Zmodem/trzsz/Sixel,
# race-free tmux attach with mouse mode, and opt-in size-rotated session logging.
#
# Usage:
#   WEB_SHELL_CREDENTIAL='user:strong-password' bash scripts/web-shell.sh
#
# Service mode (preferred):
#   Installed as ~/.config/systemd/user/web-shell.service with credentials in
#   ~/.config/web-shell/env (mode 0600, never committed). See docs/web-shell.md.
#
# Internal subcommands (invoked by ttyd / tmux):
#   bash scripts/web-shell.sh --tmux-attach <session>
#   bash scripts/web-shell.sh --log-sink <log_dir> <session> <max_bytes> <keep>
set -euo pipefail

# Ensure userland binary installs (~/.local/bin/ttyd) are reachable from non-login shells and systemd.
if [[ -n "${HOME:-}" && -d "${HOME}/.local/bin" && ":${PATH:-}:" != *":${HOME}/.local/bin:"* ]]; then
	export PATH="${HOME}/.local/bin:${PATH:-}"
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCRIPT_PATH="${SCRIPT_DIR}/$(basename "${BASH_SOURCE[0]}")"

# Validate a tmux session identifier (max 48 chars) so delimiters ('.' or ':') and leading '-' flags are rejected.
validate_session_name() {
	local name="$1"
	if [[ ! "$name" =~ ^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$ ]]; then
		echo "error: WEB_SHELL_SESSION must match ^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$ (got '${name}')" >&2
		exit 2
	fi
}

# Validate a canonical positive integer within [min_val, max_val], rejecting leading zeros and overflow.
validate_int_range() {
	local var_name="$1"
	local val="$2"
	local min_val="$3"
	local max_val="$4"
	if [[ ! "$val" =~ ^[1-9][0-9]*$ ]] || ((${#val} > 10)) || ((10#$val < min_val || 10#$val > max_val)); then
		echo "error: ${var_name} must be an integer between ${min_val} and ${max_val} (got '${val}')" >&2
		exit 2
	fi
}

# Validate a strict 0|1 boolean switch.
validate_bool_flag() {
	local var_name="$1"
	local val="$2"
	if [[ "$val" != "0" && "$val" != "1" ]]; then
		echo "error: ${var_name} must be '0' or '1' (got '${val}')" >&2
		exit 2
	fi
}

# Validate ttyd xterm renderer allowlist to prevent silently ignored typos.
validate_renderer() {
	local val="$1"
	case "$val" in
	webgl | canvas | dom) ;;
	*)
		echo "error: WEB_SHELL_RENDERER must be one of webgl, canvas, dom (got '${val}')" >&2
		exit 2
		;;
	esac
}

# Validate opt-in session log directory: absolute safe path, no '..', never '/', never overlapping ~/.config/web-shell.
validate_log_dir() {
	local raw_dir="$1"
	if [[ ! "$raw_dir" =~ ^/[A-Za-z0-9._/@+-]+$ ]]; then
		echo "error: WEB_SHELL_LOG_DIR must be an absolute path matching ^/[A-Za-z0-9._/@+-]+$ (got '${raw_dir}')" >&2
		exit 2
	fi
	if [[ "/${raw_dir}/" == *"/../"* ]]; then
		echo "error: WEB_SHELL_LOG_DIR must not contain '..' path segments (got '${raw_dir}')" >&2
		exit 2
	fi
	command -v python3 >/dev/null || {
		echo "error: python3 not found (required to validate WEB_SHELL_LOG_DIR)" >&2
		exit 2
	}
	local resolved
	resolved="$(python3 -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' "$raw_dir")"
	if [[ "$resolved" == "/" ]]; then
		echo "error: WEB_SHELL_LOG_DIR must not be '/'" >&2
		exit 2
	fi
	if [[ -e "$resolved" && ! -d "$resolved" ]]; then
		echo "error: WEB_SHELL_LOG_DIR must be a directory, not an existing file (got '${raw_dir}')" >&2
		exit 2
	fi
	if [[ -n "${HOME:-}" ]]; then
		local secret_dir
		secret_dir="$(python3 -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' "${HOME}/.config/web-shell")"
		if [[ "$resolved" == "$secret_dir" || "$resolved" == "${secret_dir}/"* || "$secret_dir" == "${resolved}/"* ]]; then
			echo "error: WEB_SHELL_LOG_DIR must not overlap credential directory '${secret_dir}'" >&2
			exit 2
		fi
	fi
}

# Internal rotating log sink invoked by `tmux pipe-pane` when WEB_SHELL_LOG_DIR is enabled.
# Enforces 0700 directory permissions, 0600 UTC-timestamped log files, strict byte rotation, and file-count pruning.
#
# NOTE: the Python program is captured into PY_SRC and passed via `-c` on purpose.
# `python3 - <<'PY'` would consume stdin for the program text, leaving the sink with
# an exhausted stdin instead of the pane output stream it is meant to record.
if [[ "${1:-}" == "--log-sink" ]]; then
	LOG_DIR="${2:-}"
	SESSION="${3:-}"
	LOG_MAX_BYTES="${4:-10485760}"
	LOG_KEEP="${5:-5}"
	validate_log_dir "$LOG_DIR"
	validate_session_name "$SESSION"
	validate_int_range "WEB_SHELL_LOG_MAX_BYTES" "$LOG_MAX_BYTES" 1024 1073741824
	validate_int_range "WEB_SHELL_LOG_KEEP" "$LOG_KEEP" 1 100
	command -v python3 >/dev/null || {
		echo "error: python3 not found (required for --log-sink rotation)" >&2
		exit 2
	}
	PY_SRC="$(
		cat <<'PY'
import datetime
import os
import pathlib
import re
import sys


def _utc_now() -> datetime.datetime:
    """Return current UTC datetime via a single clock helper (UTC at rest)."""
    return datetime.datetime.now(datetime.timezone.utc)


def _prune_old_logs(log_dir: pathlib.Path, session: str, keep: int) -> None:
    """Retain at most `keep` newest log files belonging strictly to `session`."""
    pattern = re.compile(rf"^{re.escape(session)}-(\d{{8}}T\d{{6}}Z)-(\d+)\.log$")
    matched: list[tuple[str, int, pathlib.Path]] = []
    for entry in log_dir.iterdir():
        if not entry.is_file():
            continue
        m = pattern.match(entry.name)
        if m:
            matched.append((m.group(1), int(m.group(2)), entry))
    matched.sort(key=lambda item: (item[0], item[1]))
    excess = len(matched) - keep
    for _stamp, _seq, old_file in matched[: max(0, excess)]:
        try:
            old_file.unlink()
        except FileNotFoundError:
            pass


def _open_next_log(log_dir: pathlib.Path, session: str, seq: int) -> tuple[pathlib.Path, int, int]:
    """Create a 0600 UTC-timestamped log file atomically without overwriting existing files."""
    stamp = _utc_now().strftime("%Y%m%dT%H%M%SZ")
    while True:
        candidate = log_dir / f"{session}-{stamp}-{seq:04d}.log"
        try:
            fd = os.open(
                str(candidate),
                os.O_WRONLY | os.O_CREAT | os.O_EXCL,
                0o600,
            )
            os.fchmod(fd, 0o600)
            return candidate, fd, seq
        except FileExistsError:
            seq += 1


def main() -> int:
    log_dir = pathlib.Path(sys.argv[1])
    session = sys.argv[2]
    max_bytes = int(sys.argv[3])
    keep = int(sys.argv[4])

    os.umask(0o077)
    log_dir.mkdir(parents=True, exist_ok=True)
    os.chmod(log_dir, 0o700)

    seq = 0
    _path, fd, seq = _open_next_log(log_dir, session, seq)
    written = 0
    _prune_old_logs(log_dir, session, keep)

    stdin_fd = sys.stdin.fileno()
    try:
        while True:
            chunk = os.read(stdin_fd, 4096)
            if not chunk:
                break
            offset = 0
            while offset < len(chunk):
                remaining = max_bytes - written
                if remaining <= 0:
                    os.close(fd)
                    seq += 1
                    _path, fd, seq = _open_next_log(log_dir, session, seq)
                    written = 0
                    _prune_old_logs(log_dir, session, keep)
                    remaining = max_bytes
                piece = chunk[offset : offset + remaining]
                view = memoryview(piece)
                sent = 0
                while sent < len(view):
                    sent += os.write(fd, view[sent:])
                written += len(piece)
                offset += len(piece)
    finally:
        try:
            os.close(fd)
        except OSError:
            pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
PY
	)"
	exec python3 -c "$PY_SRC" "$LOG_DIR" "$SESSION" "$LOG_MAX_BYTES" "$LOG_KEEP"
fi

# Child entry point executed by ttyd on each WebSocket connection.
# Arguments: --tmux-attach [default_session] [url-arg target session OR cl_<hex> client tag].
# Step 1 creates the target session detached if absent, tolerating a simultaneous-create
# race only when exact session `=${SESSION}` exists (so `web` never matches `web-mobile`).
# Step 2 configures TUI ergonomics (extended keys, history, mouse), unsets stale bare
# global `refresh-client -S` hooks that caused `(null):0: no current client`, registers
# optional `@clws_tty_<client_tag>` for multi-tab in-place switching, and opens the
# opt-in pipe-pane sink atomically inside tmux's single-threaded event loop (`if-shell -F`).
# Step 3 attaches with `new-session -A`, which never detaches sibling clients.
if [[ "${1:-}" == "--tmux-attach" ]]; then
	if (($# > 3)); then
		echo "error: --tmux-attach accepts at most <default_session> <target_session|client_tag> (got $# arguments)" >&2
		exit 2
	fi
	# Ensure UTF-8 locale before the first tmux invocation so even a cold tmux server boots in UTF-8.
	if [[ ! "${LANG:-}" =~ [Uu][Tt][Ff]-?8 ]]; then
		export LANG="C.UTF-8"
	fi
	DEFAULT_SESSION="${2:-web}"
	ARG3="${3:-}"
	CLIENT_TAG=""
	if [[ "$ARG3" =~ ^cl_[0-9a-f]{16,32}$ ]]; then
		CLIENT_TAG="$ARG3"
		SESSION="$DEFAULT_SESSION"
	elif [[ -n "$ARG3" ]]; then
		SESSION="$ARG3"
	else
		SESSION="$DEFAULT_SESSION"
	fi
	validate_session_name "$DEFAULT_SESSION"
	validate_session_name "$SESSION"
	command -v tmux >/dev/null || {
		echo "error: tmux not found" >&2
		exit 2
	}

	LOG_DIR="${WEB_SHELL_LOG_DIR:-}"
	LOG_MAX_BYTES="${WEB_SHELL_LOG_MAX_BYTES:-10485760}"
	LOG_KEEP="${WEB_SHELL_LOG_KEEP:-5}"
	if [[ -n "$LOG_DIR" ]]; then
		validate_log_dir "$LOG_DIR"
		validate_int_range "WEB_SHELL_LOG_MAX_BYTES" "$LOG_MAX_BYTES" 1024 1073741824
		validate_int_range "WEB_SHELL_LOG_KEEP" "$LOG_KEEP" 1 100
	fi

	if ! CREATE_ERR="$(tmux -u new-session -d -s "$SESSION" 2>&1)"; then
		# A simultaneous client may have created exact session `=${SESSION}` first;
		# exact matching keeps `web` from being satisfied by `web-mobile`.
		if ! tmux has-session -t "=${SESSION}"; then
			echo "error: cannot create tmux session '${SESSION}': ${CREATE_ERR}" >&2
			exit 1
		fi
	fi
	# Propagate UTF-8 locale to the server so newly opened windows/panes inherit it.
	tmux set-environment -g LANG "$LANG"
	tmux set-option -g allow-passthrough on
	tmux set-option -t "=${SESSION}:" allow-passthrough on
	tmux set-option -g set-clipboard on
	tmux set-option -g focus-events on
	tmux set-option -g history-limit 50000
	tmux set-option -s extended-keys on
	tmux set-option -s extended-keys-format csi-u
	tmux set-option -t "=${SESSION}:" mouse on
	# Idempotent terminal-features normalization: dedupe in place and ensure the
	# clipboard and extkeys entries exist once each (substring guards match tmux's
	# default composite entries), so concurrent attaches cannot append duplicates.
	FEATURES="$(tmux show-options -s -v terminal-features || true)"
	if [[ "$FEATURES" != *"xterm*:clipboard"* ]]; then
		FEATURES="${FEATURES:+${FEATURES},}xterm*:clipboard"
	fi
	if [[ "$FEATURES" != *"xterm*:extkeys"* ]]; then
		FEATURES="${FEATURES:+${FEATURES},}xterm*:extkeys"
	fi
	if [[ "$FEATURES" != *"xterm*:hyperlinks"* ]]; then
		FEATURES="${FEATURES:+${FEATURES},}xterm*:hyperlinks"
	fi
	FEATURES="$(tr ',' '\n' <<<"$FEATURES" | awk 'NF && !seen[$0]++' | paste -sd, -)"
	tmux set-option -s terminal-features "$FEATURES"
	# Self-heal any already-running tmux server by removing stale bare refresh-client -S
	# global hooks (which trigger `(null):0: no current client` view mode on detached creates).
	for hook in client-attached client-session-changed session-created session-closed session-renamed window-linked window-unlinked; do
		tmux set-hook -gu "$hook"
	done
	# Record this browser tab's PTY so the loopback control plane switches only this client.
	if [[ -n "$CLIENT_TAG" ]]; then
		CLIENT_TTY="$(tty 2>&1 || true)"
		if [[ "$CLIENT_TTY" =~ ^/dev/pts/[0-9]+$ ]]; then
			tmux set-option -g "@clws_tty_${CLIENT_TAG}" "$CLIENT_TTY"
		fi
		# Note: stale @clws_tty_* cleanup is safe to leave to live-client matching in
		# web-shell-proxy.py (which always verifies TTY presence in `tmux list-clients`)
		# so concurrent tab attaches never prune each other before `exec tmux` completes.
	fi
	if [[ -n "$LOG_DIR" ]]; then
		# Evaluate `#{pane_pipe} == 0` synchronously inside tmux's event loop
		# (`if-shell -F`) so simultaneous connects cannot both open a sink.
		ESCAPED_SCRIPT="${SCRIPT_PATH//\'/\'\\\'\'}"
		SINK_CMD="bash '${ESCAPED_SCRIPT}' --log-sink '${LOG_DIR}' '${SESSION}' '${LOG_MAX_BYTES}' '${LOG_KEEP}'"
		tmux if-shell -F -t "=${SESSION}:" '#{==:#{pane_pipe},0}' "pipe-pane -t \"=${SESSION}:\" \"${SINK_CMD}\""
	fi
	exec tmux -u new-session -A -s "$SESSION"
fi

PORT="${WEB_SHELL_PORT:-7681}"
CREDENTIAL="${WEB_SHELL_CREDENTIAL:-}"
SESSION="${WEB_SHELL_SESSION:-web}"
FONT_SIZE="${WEB_SHELL_FONT_SIZE:-16}"
MAX_CLIENTS="${WEB_SHELL_MAX_CLIENTS:-4}"
CHECK_ORIGIN="${WEB_SHELL_CHECK_ORIGIN:-1}"
SCROLLBACK="${WEB_SHELL_SCROLLBACK:-10000}"
RENDERER="${WEB_SHELL_RENDERER:-dom}"
SIDEBAR="${WEB_SHELL_SIDEBAR:-1}"
LOG_DIR="${WEB_SHELL_LOG_DIR:-}"
LOG_MAX_BYTES="${WEB_SHELL_LOG_MAX_BYTES:-10485760}"
LOG_KEEP="${WEB_SHELL_LOG_KEEP:-5}"
OSC52_JS="${SCRIPT_DIR}/web-shell-osc52.js"
MOBILE_JS="${SCRIPT_DIR}/web-shell-mobile.js"
FILELINKS_JS="${SCRIPT_DIR}/web-shell-filelinks.js"
NOTIFY_JS="${SCRIPT_DIR}/web-shell-notify.js"
RECONNECT_JS="${SCRIPT_DIR}/web-shell-reconnect.js"
RTL_JS="${SCRIPT_DIR}/web-shell-rtl.js"
SIDEBAR_JS="${SCRIPT_DIR}/web-shell-sidebar.js"
PROXY_PY="${SCRIPT_DIR}/web-shell-proxy.py"

# Validate WEB_SHELL_CREDENTIAL format: non-empty user (no spaces), colon, >=8 non-whitespace password chars.
if [[ -z "$CREDENTIAL" ]]; then
	echo "error: set WEB_SHELL_CREDENTIAL='user:password' first (min 8 chars after the colon, never commit it)" >&2
	exit 2
fi
CRED_USER="${CREDENTIAL%%:*}"
CRED_PASS="${CREDENTIAL#*:}"
if [[ "$CREDENTIAL" != *:* || -z "$CRED_USER" || "$CRED_USER" == *[[:space:]]* || "${#CRED_PASS}" -lt 8 || -z "${CRED_PASS//[[:space:]]/}" ]]; then
	echo "error: WEB_SHELL_CREDENTIAL must be 'user:password' (non-empty user without spaces, min 8 non-whitespace chars password)" >&2
	exit 2
fi

# Validate WEB_SHELL_PORT is a canonical TCP port integer (1..65535), preventing octal/overflow/regex injection.
if [[ ! "$PORT" =~ ^[1-9][0-9]{0,4}$ ]] || ((PORT > 65535)); then
	echo "error: WEB_SHELL_PORT must be an integer between 1 and 65535 (got '${PORT}')" >&2
	exit 2
fi

# Validate WEB_SHELL_SESSION and all hardened launcher options before spawning ttyd.
validate_session_name "$SESSION"
validate_int_range "WEB_SHELL_FONT_SIZE" "$FONT_SIZE" 8 48
validate_int_range "WEB_SHELL_MAX_CLIENTS" "$MAX_CLIENTS" 1 64
validate_bool_flag "WEB_SHELL_CHECK_ORIGIN" "$CHECK_ORIGIN"
validate_int_range "WEB_SHELL_SCROLLBACK" "$SCROLLBACK" 100 100000
validate_renderer "$RENDERER"
validate_bool_flag "WEB_SHELL_SIDEBAR" "$SIDEBAR"
if [[ -n "$LOG_DIR" ]]; then
	validate_log_dir "$LOG_DIR"
fi
# Validate sink bounds even while logging is off so a malformed switch fails fast, not at first use.
validate_int_range "WEB_SHELL_LOG_MAX_BYTES" "$LOG_MAX_BYTES" 1024 1073741824
validate_int_range "WEB_SHELL_LOG_KEEP" "$LOG_KEEP" 1 100

# Verify required runtime binaries and assets exist before binding or launching.
command -v ttyd >/dev/null || {
	echo "error: ttyd not found (expected ~/.local/bin/ttyd)" >&2
	exit 2
}
command -v tmux >/dev/null || {
	echo "error: tmux not found" >&2
	exit 2
}
command -v python3 >/dev/null || {
	echo "error: python3 not found (required to assemble cached OSC 52 index.html)" >&2
	exit 2
}
if [[ ! -r "$OSC52_JS" ]]; then
	echo "error: OSC 52 bridge script not readable at '${OSC52_JS}'" >&2
	exit 2
fi
if [[ ! -r "$MOBILE_JS" ]]; then
	echo "error: mobile layer script not readable at '${MOBILE_JS}'" >&2
	exit 2
fi
if [[ ! -r "$FILELINKS_JS" ]]; then
	echo "error: file-link script not readable at '${FILELINKS_JS}'" >&2
	exit 2
fi
if [[ "$SIDEBAR" == "1" && ! -r "$SIDEBAR_JS" ]]; then
	echo "error: sessions sidebar script not readable at '${SIDEBAR_JS}'" >&2
	exit 2
fi
if [[ "$SIDEBAR" == "1" && ! -r "$PROXY_PY" ]]; then
	echo "error: web-shell loopback proxy not readable at '${PROXY_PY}'" >&2
	exit 2
fi

# Capture listening TCP sockets without piping into grep -q (avoids SIGPIPE exit 141 under pipefail)
# and match exact port boundaries across localhost and wildcard binds (avoids 7681 matching 76810).
if command -v ss >/dev/null; then
	SS_LISTEN="$(ss -ltnH)"
	if grep -Eq "(127\.0\.0\.1|0\.0\.0\.0|\*|\[::\]|\[::1\]):${PORT}([[:space:]]|$)" <<<"$SS_LISTEN"; then
		echo "error: port ${PORT} already in use (set WEB_SHELL_PORT to change it)" >&2
		exit 1
	fi
fi

# Build or reuse a version-and-assets-hashed custom index.html injecting PWA metadata (data-URI manifest + PNG/SVG icons),
# scripts/web-shell-osc52.js, and scripts/web-shell-mobile.js.
# Extraction uses a short-lived authenticated read-only temporary loopback ttyd running /bin/true and cleans up in finally.
CACHE_DIR="${XDG_CACHE_HOME:-${HOME:-/tmp}/.cache}/web-shell"
INDEX_FILE="$(
	python3 - "$OSC52_JS" "$MOBILE_JS" "$CACHE_DIR" "$SIDEBAR_JS" "$SIDEBAR" "$FILELINKS_JS" "$NOTIFY_JS" "$RECONNECT_JS" "$RTL_JS" <<'PY'
import base64
import gzip
import hashlib
import json
import os
import pathlib
import re
import secrets
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zlib


def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    """Pack one PNG chunk with length prefix and IEEE CRC32."""
    crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)


def _build_terminal_png_icon(size: int = 180, *, maskable: bool = False) -> bytes:
    """Generate a deterministic RGB PNG icon (Graphite Desk dark surface + >_ prompt) with stdlib only."""
    bg = (0x0B, 0x0E, 0x14)
    border = (0x26, 0x31, 0x41)
    accent = (0x5E, 0xEA, 0xD4)
    fg = (0xE6, 0xEB, 0xF2)

    scale = 4 if (size >= 256 and size % 4 == 0) else (2 if (size >= 180 and size % 2 == 0) else 1)
    base = size // scale
    rows = bytearray()
    for by in range(base):
        v = ((by + 0.5) / base) * 64.0
        row_pixels = bytearray(base * scale * 3)
        offset = 0
        for bx in range(base):
            u = ((bx + 0.5) / base) * 64.0
            color = bg
            if maskable:
                su = (u - 32.0) / 0.6 + 32.0
                sv = (v - 32.0) / 0.6 + 32.0
                if 0.0 <= su <= 64.0 and 0.0 <= sv <= 64.0:
                    dx = su - 16.0
                    if 0.0 <= dx <= 14.0 and (abs((sv - 20.0) - dx) <= 2.6 or abs((44.0 - sv) - dx) <= 2.6):
                        color = accent
                    elif 34.0 <= su <= 50.0 and 39.5 <= sv <= 45.0:
                        color = fg
            else:
                if 4.0 <= u < 60.0 and 4.0 <= v < 60.0:
                    if u < 6.0 or u >= 58.0 or v < 6.0 or v >= 58.0:
                        color = border
                dx = u - 16.0
                if 0.0 <= dx <= 14.0 and (abs((v - 20.0) - dx) <= 2.6 or abs((44.0 - v) - dx) <= 2.6):
                    color = accent
                if 34.0 <= u <= 50.0 and 39.5 <= v <= 45.0:
                    color = fg
            chunk = bytes(color) * scale
            row_pixels[offset : offset + len(chunk)] = chunk
            offset += len(chunk)
        for _ in range(scale):
            rows.append(0)
            rows.extend(row_pixels)

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(rows), level=6)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", idat)
        + _png_chunk(b"IEND", b"")
    )


def _build_pwa_head(sidebar_enabled: str) -> str:
    """Build PWA <head> tags: HTTP manifest/icons when proxied (SIDEBAR=1), upgraded data: URIs otherwise."""
    meta_tags = (
        '<meta name="theme-color" content="#0b0e14">',
        '<meta name="mobile-web-app-capable" content="yes">',
        '<meta name="apple-mobile-web-app-capable" content="yes">',
        '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">',
        '<meta name="apple-mobile-web-app-title" content="Web Shell">',
    )
    if sidebar_enabled == "1":
        return "\n".join(
            meta_tags
            + (
                '<link rel="icon" type="image/svg+xml" href="/icon.svg">',
                '<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">',
                '<link rel="manifest" href="/manifest.webmanifest" crossorigin="use-credentials">',
            )
        )

    svg_icon = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        '<rect x="2" y="2" width="60" height="60" rx="12" fill="#0b0e14" stroke="#263141" stroke-width="4"/>'
        '<polyline points="16,20 30,32 16,44" fill="none" stroke="#5eead4" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
        '<rect x="34" y="40" width="16" height="5" rx="2" fill="#e6ebf2"/>'
        "</svg>"
    )
    svg_b64 = base64.b64encode(svg_icon.encode("utf-8")).decode("ascii")
    png_180_b64 = base64.b64encode(_build_terminal_png_icon(180)).decode("ascii")
    png_192_b64 = base64.b64encode(_build_terminal_png_icon(192)).decode("ascii")
    png_512_b64 = base64.b64encode(_build_terminal_png_icon(512)).decode("ascii")
    png_mask_512_b64 = base64.b64encode(_build_terminal_png_icon(512, maskable=True)).decode("ascii")

    manifest = {
        "id": "/?app=cognitive-web-shell",
        "name": "Cognitive Lead Web Shell",
        "short_name": "Web Shell",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "background_color": "#0b0e14",
        "theme_color": "#0b0e14",
        "icons": [
            {
                "src": f"data:image/png;base64,{png_192_b64}",
                "sizes": "192x192",
                "type": "image/png",
                "purpose": "any",
            },
            {
                "src": f"data:image/png;base64,{png_512_b64}",
                "sizes": "512x512",
                "type": "image/png",
                "purpose": "any",
            },
            {
                "src": f"data:image/png;base64,{png_mask_512_b64}",
                "sizes": "512x512",
                "type": "image/png",
                "purpose": "maskable",
            },
            {
                "src": f"data:image/svg+xml;base64,{svg_b64}",
                "sizes": "any",
                "type": "image/svg+xml",
            },
        ],
    }
    manifest_b64 = base64.b64encode(
        json.dumps(manifest, separators=(",", ":")).encode("utf-8")
    ).decode("ascii")

    return "\n".join(
        meta_tags
        + (
            f'<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,{svg_b64}">',
            f'<link rel="apple-touch-icon" sizes="180x180" href="data:image/png;base64,{png_180_b64}">',
            f'<link rel="manifest" href="data:application/manifest+json;base64,{manifest_b64}">',
        )
    )


osc52_path = pathlib.Path(sys.argv[1])
mobile_path = pathlib.Path(sys.argv[2])
cache_dir = pathlib.Path(sys.argv[3])
sidebar_path = pathlib.Path(sys.argv[4])
sidebar_enabled = sys.argv[5]
filelinks_path = pathlib.Path(sys.argv[6])
notify_path = pathlib.Path(sys.argv[7])
reconnect_path = pathlib.Path(sys.argv[8])
rtl_path = pathlib.Path(sys.argv[9])

ttyd_version = subprocess.check_output(["ttyd", "--version"], text=True).strip()
osc52_src = osc52_path.read_text(encoding="utf-8")
mobile_src = mobile_path.read_text(encoding="utf-8")
filelinks_src = filelinks_path.read_text(encoding="utf-8")
notify_src = notify_path.read_text(encoding="utf-8")
if not reconnect_path.is_file():
    raise SystemExit(f"error: missing reconnect script: {reconnect_path}")
reconnect_src = reconnect_path.read_text(encoding="utf-8")
if not rtl_path.is_file():
    raise SystemExit(f"error: missing rtl script: {rtl_path}")
rtl_src = rtl_path.read_text(encoding="utf-8")
sidebar_src = sidebar_path.read_text(encoding="utf-8") if sidebar_enabled == "1" else ""
pwa_head = _build_pwa_head(sidebar_enabled)
# Google Fonts v2 CDN (display=swap) + pinned Bootstrap Icons 1.11.3 CDN SRI for both sidebar modes.
fonts_head = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    '<link id="web-shell-fonts" rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&family=Vazirmatn:wght@400;500;600;700&display=swap">\n'
    '<link id="web-shell-icons" rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css" integrity="sha384-XGjxtQfXaH2tnPFa9x+ruJTuLE3Aa6LhHSWRr1XeTyhezb4abCG4ccI5AkVDxqC+" crossorigin="anonymous">'
)

injected_scripts = [
    ("web-shell-osc52.js", osc52_src),
    ("web-shell-rtl.js", rtl_src),
    ("web-shell-mobile.js", mobile_src),
    ("web-shell-filelinks.js", filelinks_src),
    ("web-shell-notify.js", notify_src),
    ("web-shell-reconnect.js", reconnect_src),
]
if sidebar_enabled == "1":
    injected_scripts.append(("web-shell-sidebar.js", sidebar_src))
for injected_name, injected_src in injected_scripts:
    if re.search(r"</script", injected_src, re.IGNORECASE):
        raise SystemExit(f"error: {injected_name} must not contain a literal closing script tag")
if re.search(r"</?script", pwa_head, re.IGNORECASE):
    raise SystemExit("error: generated PWA head must not contain script tags")
if fonts_head and re.search(r"</?script", fonts_head, re.IGNORECASE):
    raise SystemExit("error: generated fonts head must not contain script tags")

if re.search(r"</?script", reconnect_src, re.IGNORECASE):
    raise SystemExit("error: web-shell-reconnect.js must not contain script tags")
if re.search(r"</?script", rtl_src, re.IGNORECASE):
    raise SystemExit("error: web-shell-rtl.js must not contain script tags")
cache_key = hashlib.sha256(
    f"{ttyd_version}\n{pwa_head}\n{fonts_head}\n{osc52_src}\n{sidebar_enabled}\n{sidebar_src}\n{mobile_src}\n{filelinks_src}\n{notify_src}\n{reconnect_src}\n{rtl_src}".encode("utf-8")
).hexdigest()[:16]
cache_dir.mkdir(parents=True, exist_ok=True)
index_path = cache_dir / f"index-{cache_key}.html"

if index_path.is_file() and index_path.stat().st_size > 0:
    print(str(index_path))
    sys.exit(0)

# Pick a guaranteed free loopback port for one-shot HTML extraction.
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.bind(("127.0.0.1", 0))
tmp_port = sock.getsockname()[1]
sock.close()

tmp_secret = secrets.token_hex(16)
auth_header = "Basic " + base64.b64encode(f"extract:{tmp_secret}".encode("utf-8")).decode("ascii")

proc = subprocess.Popen(
    [
        "ttyd",
        "-i",
        "127.0.0.1",
        "-p",
        str(tmp_port),
        "-c",
        f"extract:{tmp_secret}",
        "/bin/true",
    ],
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
)

raw_html = None
try:
    url = f"http://127.0.0.1:{tmp_port}/"
    deadline = time.monotonic() + 5.0
    last_err = None
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(f"temporary ttyd exited early with code {proc.returncode}")
        try:
            req = urllib.request.Request(
                url,
                headers={
                    "Authorization": auth_header,
                    "Accept-Encoding": "gzip, identity",
                },
            )
            with urllib.request.urlopen(req, timeout=1.0) as resp:
                body = resp.read()
                if resp.headers.get("Content-Encoding", "").lower() == "gzip":
                    body = gzip.decompress(body)
                raw_html = body.decode("utf-8")
                break
        except (urllib.error.URLError, ConnectionError, TimeoutError, OSError) as exc:
            last_err = exc
            time.sleep(0.05)
    if raw_html is None:
        raise RuntimeError(f"failed to extract base index.html from ttyd: {last_err}")
finally:
    proc.terminate()
    try:
        proc.wait(timeout=3.0)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=3.0)

inject_block = (
    f"{pwa_head}\n"
    + (f"{fonts_head}\n" if fonts_head else "")
    + f'<script id="web-shell-osc52">\n{osc52_src}\n</script>\n'
    + f'<script id="web-shell-rtl">\n{rtl_src}\n</script>\n'
    + (
        f'<script id="web-shell-sidebar">\n{sidebar_src}\n</script>\n'
        if sidebar_enabled == "1"
        else ""
    )
    + f'<script id="web-shell-mobile">\n{mobile_src}\n</script>\n'
    + f'<script id="web-shell-filelinks">\n{filelinks_src}\n</script>\n'
    + f'<script id="web-shell-notify">\n{notify_src}\n</script>\n'
    + f'<script id="web-shell-reconnect">\n{reconnect_src}\n</script>\n'
)
patched_html, count = re.subn(r"</head>", lambda _: inject_block + "</head>", raw_html, count=1, flags=re.IGNORECASE)
if count != 1:
    raise RuntimeError("could not locate </head> tag in extracted ttyd index.html")

fd, tmp_name = tempfile.mkstemp(prefix=".index-", suffix=".html", dir=str(cache_dir))
try:
    os.chmod(tmp_name, 0o644)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(patched_html)
    os.replace(tmp_name, index_path)
except Exception:
    if os.path.exists(tmp_name):
        os.unlink(tmp_name)
    raise

print(str(index_path))
PY
)"

# Graphite Desk dark terminal palette aligned with DESIGN.md and scripts/web-shell-mobile.js.
THEME_JSON='{"background":"#0b0e14","foreground":"#e6ebf2","cursor":"#5eead4","cursorAccent":"#04211d","selectionBackground":"#263141","black":"#141a23","red":"#f87171","green":"#34d399","yellow":"#fbbf24","blue":"#7dd3fc","magenta":"#c084fc","cyan":"#5eead4","white":"#e6ebf2","brightBlack":"#8c99ab","brightRed":"#fca5a5","brightGreen":"#86efac","brightYellow":"#fde047","brightBlue":"#93c5fd","brightMagenta":"#d8b4fe","brightCyan":"#7dd3fc","brightWhite":"#ffffff"}'

# Assemble ttyd argv cleanly as a Bash array so JSON quoting is preserved without word-splitting.
TTYD_PORT="$PORT"
if [[ "$SIDEBAR" == "1" ]]; then
	# Let scripts/web-shell-proxy.py own the public loopback port and replace the sentinel with a free port.
	TTYD_PORT="__PROXY_INTERNAL_PORT__"
fi
TTYD_ARGS=(
	-i 127.0.0.1
	-p "$TTYD_PORT"
	-c "$CREDENTIAL"
	-W
	-a
	-m "$MAX_CLIENTS"
)

if [[ "$CHECK_ORIGIN" == "1" ]]; then
	TTYD_ARGS+=(-O)
fi

TTYD_ARGS+=(
	-t "fontSize=${FONT_SIZE}"
	-t "scrollback=${SCROLLBACK}"
	-t "disableLeaveAlert=true"
	-t "rightClickSelectsWord=false"
	-t "rendererType=${RENDERER}"
	-t "cursorBlink=false"
	-t "theme=${THEME_JSON}"
	-t "fontFamily=\"JetBrains Mono\", \"Vazirmatn\", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
)

# Binary-gated A2/A3 options: never advertise a ttyd transfer/image handler that the host lacks.
if command -v sz >/dev/null && command -v rz >/dev/null; then
	TTYD_ARGS+=(-t "enableZmodem=true")
else
	echo "skip: Zmodem disabled (missing sz/rz; install package 'lrzsz' to enable)" >&2
fi

if command -v trzsz >/dev/null || (command -v trz >/dev/null && command -v tsz >/dev/null); then
	TTYD_ARGS+=(-t "enableTrzsz=true")
else
	echo "skip: trzsz disabled (missing trzsz/trz/tsz; install trzsz to enable)" >&2
fi

if command -v img2sixel >/dev/null; then
	TTYD_ARGS+=(-t "enableSixel=true")
else
	echo "skip: Sixel disabled (missing img2sixel; install package 'libsixel-bin' to enable)" >&2
fi

TTYD_ARGS+=(
	-I "$INDEX_FILE"
	bash "$SCRIPT_PATH" --tmux-attach "$SESSION"
)

echo "serving tmux session '${SESSION}' at http://127.0.0.1:${PORT} (localhost only, max_clients=${MAX_CLIENTS}, check_origin=${CHECK_ORIGIN}, sidebar=${SIDEBAR}, OSC 52 + mobile + PWA enabled)"
echo "front it with: cloudflared tunnel --url http://127.0.0.1:${PORT}"
if [[ "$SIDEBAR" == "1" ]]; then
	exec python3 "$PROXY_PY" --host 127.0.0.1 --port "$PORT" --check-origin "$CHECK_ORIGIN" -- ttyd "${TTYD_ARGS[@]}"
fi
exec ttyd "${TTYD_ARGS[@]}"

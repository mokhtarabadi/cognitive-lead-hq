#!/usr/bin/env bash
# Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
# Web shell: serve a shared tmux session in the browser via ttyd with OSC 52
# clipboard support for fullscreen TUIs (OpenCode, Claude Code, Neovim), plus a
# coarse-pointer mobile layer (auto font, touch keys, wake lock) for phones.
#
# Usage:
#   WEB_SHELL_CREDENTIAL='user:strong-password' bash scripts/web-shell.sh
#
# Service mode (preferred):
#   Installed as ~/.config/systemd/user/web-shell.service with credentials in
#   ~/.config/web-shell/env (mode 0600, never committed). See docs/web-shell.md.
#
# Internal child mode (invoked by ttyd per WebSocket client):
#   bash scripts/web-shell.sh --tmux-attach <session>
set -euo pipefail

# Ensure userland binary installs (~/.local/bin/ttyd) are reachable from non-login shells and systemd.
if [[ -n "${HOME:-}" && -d "${HOME}/.local/bin" && ":${PATH:-}:" != *":${HOME}/.local/bin:"* ]]; then
	export PATH="${HOME}/.local/bin:${PATH:-}"
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCRIPT_PATH="${SCRIPT_DIR}/$(basename "${BASH_SOURCE[0]}")"

# Validate a tmux session identifier so delimiters ('.' or ':') and leading '-' flags are rejected.
validate_session_name() {
	local name="$1"
	if [[ ! "$name" =~ ^[A-Za-z0-9][A-Za-z0-9_-]*$ ]]; then
		echo "error: WEB_SHELL_SESSION must match ^[A-Za-z0-9][A-Za-z0-9_-]*$ (got '${name}')" >&2
		exit 2
	fi
}

# Child entry point executed by ttyd on each WebSocket connection.
# Configures OSC 52 passthrough and clipboard options even when attaching to an already-running tmux server.
if [[ "${1:-}" == "--tmux-attach" ]]; then
	SESSION="${2:-web}"
	validate_session_name "$SESSION"
	command -v tmux >/dev/null || {
		echo "error: tmux not found" >&2
		exit 2
	}

	# Create detached session only if exact session name does not already exist.
	EXISTING_SESSIONS="$(tmux list-sessions -F '#{session_name}' || true)"
	if ! grep -Fxq "$SESSION" <<<"$EXISTING_SESSIONS"; then
		tmux new-session -d -s "$SESSION"
	fi

	# Enable OSC 52 DCS passthrough (Claude Code / Neovim) and tmux clipboard sync (OpenCode / copy-mode).
	tmux set-option -g allow-passthrough on
	tmux set-option -t "$SESSION" allow-passthrough on
	tmux set-option -g set-clipboard on
	tmux set-option -g focus-events on

	# Append xterm*:clipboard to server terminal-features once (idempotent across reconnects).
	CURRENT_FEATURES="$(tmux show-options -s terminal-features || true)"
	if ! grep -Fq "xterm*:clipboard" <<<"$CURRENT_FEATURES"; then
		tmux set-option -as terminal-features ',xterm*:clipboard'
	fi

	exec tmux attach-session -t "$SESSION"
fi

PORT="${WEB_SHELL_PORT:-7681}"
CREDENTIAL="${WEB_SHELL_CREDENTIAL:-}"
SESSION="${WEB_SHELL_SESSION:-web}"
FONT_SIZE="${WEB_SHELL_FONT_SIZE:-16}"
OSC52_JS="${SCRIPT_DIR}/web-shell-osc52.js"
MOBILE_JS="${SCRIPT_DIR}/web-shell-mobile.js"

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

# Validate WEB_SHELL_SESSION before spawning ttyd.
validate_session_name "$SESSION"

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

# Capture listening TCP sockets without piping into grep -q (avoids SIGPIPE exit 141 under pipefail)
# and match exact port boundaries across localhost and wildcard binds (avoids 7681 matching 76810).
if command -v ss >/dev/null; then
	SS_LISTEN="$(ss -ltnH)"
	if grep -Eq "(127\.0\.0\.1|0\.0\.0\.0|\*|\[::\]|\[::1\]):${PORT}([[:space:]]|$)" <<<"$SS_LISTEN"; then
		echo "error: port ${PORT} already in use (set WEB_SHELL_PORT to change it)" >&2
		exit 1
	fi
fi

# Build or reuse a version-and-scripts-hashed custom index.html injecting scripts/web-shell-osc52.js then scripts/web-shell-mobile.js.
# Extraction uses a short-lived authenticated read-only temporary loopback ttyd running /bin/true and cleans up in finally.
CACHE_DIR="${XDG_CACHE_HOME:-${HOME:-/tmp}/.cache}/web-shell"
INDEX_FILE="$(
	python3 - "$OSC52_JS" "$MOBILE_JS" "$CACHE_DIR" <<'PY'
import base64
import gzip
import hashlib
import os
import pathlib
import re
import secrets
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

osc52_path = pathlib.Path(sys.argv[1])
mobile_path = pathlib.Path(sys.argv[2])
cache_dir = pathlib.Path(sys.argv[3])

ttyd_version = subprocess.check_output(["ttyd", "--version"], text=True).strip()
osc52_src = osc52_path.read_text(encoding="utf-8")
mobile_src = mobile_path.read_text(encoding="utf-8")
for injected_name, injected_src in (
    ("web-shell-osc52.js", osc52_src),
    ("web-shell-mobile.js", mobile_src),
):
    if re.search(r"</script", injected_src, re.IGNORECASE):
        raise SystemExit(f"error: {injected_name} must not contain a literal closing script tag")

cache_key = hashlib.sha256(f"{ttyd_version}\n{osc52_src}\n{mobile_src}".encode("utf-8")).hexdigest()[:16]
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

inject_block = f'<script id="web-shell-osc52">\n{osc52_src}\n</script>\n<script id="web-shell-mobile">\n{mobile_src}\n</script>\n'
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

echo "serving tmux session '${SESSION}' at http://127.0.0.1:${PORT} (localhost only, OSC 52 + mobile layer enabled)"
echo "front it with: cloudflared tunnel --url http://127.0.0.1:${PORT}"
exec ttyd \
	-i 127.0.0.1 \
	-p "$PORT" \
	-c "$CREDENTIAL" \
	-W \
	-t fontSize="$FONT_SIZE" \
	-I "$INDEX_FILE" \
	bash "$SCRIPT_PATH" --tmux-attach "$SESSION"

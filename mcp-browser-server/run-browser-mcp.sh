#!/usr/bin/env bash
# Sibling Docs: mcp-browser-server/README.md | Decisions: mcp-browser-server/DECISIONS.md
#
# Hardened Defensive-Shell-Protocol launcher for the pinned Microsoft
# @playwright/mcp@0.0.88 loopback Streamable HTTP MCP singleton.
#
# Environment variables (all optional):
#   MCP_BROWSER_HOST             Loopback bind IP only: "127.0.0.1" (default) or "::1"
#   MCP_BROWSER_PORT             TCP port 1024..65535 without leading zero (default: 8109)
#   MCP_BROWSER_BIN              Explicit override path to playwright-mcp executable
#   MCP_BROWSER_ALLOWED_HOSTS    Optional comma-separated Host allowlist (--allowed-hosts)
#   MCP_BROWSER_ALLOWED_ORIGINS  Optional semicolon-separated trusted origins (--allowed-origins)
#   MCP_BROWSER_VIEWPORT         Optional viewport WxH (e.g. 1280x800 -> --viewport-size)
#   MCP_BROWSER_NO_SANDBOX       Optional "0" (default) or "1" (--no-sandbox for headless Linux/AppArmor)
#   MCP_BROWSER_EXECUTABLE_PATH  Optional clean absolute path to executable browser (--executable-path)
#   MCP_BROWSER_NODE_DIR         Optional clean absolute directory containing executable node binary
#
# CLI options:
#   --dry-run                    Print resolved argv (one line per token) and exit 0
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

DRY_RUN=0
for arg in "$@"; do
  case "${arg}" in
    --dry-run)
      DRY_RUN=1
      ;;
    *)
      printf 'ERROR: unsupported argument: %s\n' "${arg}" >&2
      exit 2
      ;;
  esac
done

# Fail closed on any non-loopback bind address so the browser control plane
# cannot accidentally be exposed to LAN or WAN interfaces.
HOST="${MCP_BROWSER_HOST:-127.0.0.1}"
if [[ "${HOST}" != "127.0.0.1" && "${HOST}" != "::1" ]]; then
  printf 'ERROR: MCP_BROWSER_HOST must be 127.0.0.1 or ::1 (got: %s)\n' "${HOST}" >&2
  exit 2
fi

# Accept strictly unprivileged numeric TCP ports without leading zeros or
# trailing shell metacharacters.
PORT="${MCP_BROWSER_PORT:-8109}"
if [[ ! "${PORT}" =~ ^[1-9][0-9]{3,4}$ ]] || (( PORT < 1024 || PORT > 65535 )); then
  printf 'ERROR: MCP_BROWSER_PORT must be an integer in 1024..65535 (got: %s)\n' "${PORT}" >&2
  exit 2
fi

# Strict safe absolute path pattern (rejects spaces, colons, control chars, shell metacharacters, and leading '-').
SAFE_ABS_PATH_RE='^/[A-Za-z0-9._/@+-]+$'

# 1. Validate format of all portability env vars first so malformed config always fails fast with exit 2.
NO_SANDBOX="${MCP_BROWSER_NO_SANDBOX:-0}"
if [[ ! "${NO_SANDBOX}" =~ ^(0|1)$ ]]; then
  echo "ERROR: MCP_BROWSER_NO_SANDBOX must be 0 or 1 (got: ${NO_SANDBOX})" >&2
  exit 2
fi

EXEC_PATH="${MCP_BROWSER_EXECUTABLE_PATH:-}"
if [[ -n "${EXEC_PATH}" ]]; then
  if [[ ! "${EXEC_PATH}" =~ ${SAFE_ABS_PATH_RE} ]] || [[ "${EXEC_PATH}" =~ (^|/)\.\.(/|$) ]]; then
    echo "ERROR: MCP_BROWSER_EXECUTABLE_PATH must be a clean absolute path without traversal: ${EXEC_PATH}" >&2
    exit 2
  fi
fi

NODE_DIR="${MCP_BROWSER_NODE_DIR:-}"
if [[ -n "${NODE_DIR}" ]]; then
  if [[ ! "${NODE_DIR}" =~ ${SAFE_ABS_PATH_RE} ]] || [[ "${NODE_DIR}" =~ (^|/)\.\.(/|$) ]]; then
    echo "ERROR: MCP_BROWSER_NODE_DIR must be a clean absolute path without traversal: ${NODE_DIR}" >&2
    exit 2
  fi
fi

# 2. Enforce runtime file/dir existence checks (exit 1 on missing dependency).
if [[ -n "${EXEC_PATH}" ]]; then
  if [[ ! -f "${EXEC_PATH}" || ! -x "${EXEC_PATH}" ]]; then
    echo "ERROR: MCP_BROWSER_EXECUTABLE_PATH is missing or not executable: ${EXEC_PATH}" >&2
    exit 1
  fi
fi

if [[ -n "${NODE_DIR}" ]]; then
  if [[ ! -d "${NODE_DIR}" || ! -f "${NODE_DIR}/node" || ! -x "${NODE_DIR}/node" ]]; then
    echo "ERROR: MCP_BROWSER_NODE_DIR does not contain an executable node binary: ${NODE_DIR}" >&2
    exit 1
  fi
  export PATH="${NODE_DIR}:${PATH:-/usr/local/bin:/usr/bin:/bin}"
elif ! command -v node >/dev/null; then
  # Non-interactive systemd fallback: locate highest executable nvm Node bin without sourcing nvm.sh.
  if [[ -n "${HOME:-}" && -d "${HOME}/.nvm/versions/node" ]]; then
    NVM_BIN=""
    mapfile -t _nvm_candidates < <(
      shopt -s nullglob
      bins=("${HOME}/.nvm/versions/node"/*/bin)
      if (( ${#bins[@]} > 0 )); then
        printf '%s\n' "${bins[@]}" | sort -V
      fi
    )
    for candidate in "${_nvm_candidates[@]}"; do
      if [[ -f "${candidate}/node" && -x "${candidate}/node" ]]; then
        NVM_BIN="${candidate}"
      fi
    done
    if [[ -n "${NVM_BIN}" ]]; then
      export PATH="${NVM_BIN}:${PATH:-/usr/local/bin:/usr/bin:/bin}"
    fi
  fi
fi

BIN="${MCP_BROWSER_BIN:-${SCRIPT_DIR}/node_modules/.bin/playwright-mcp}"

# Build argv strictly from CLI flags verified against @playwright/mcp@0.0.88 --help.
# We omit --allowed-hosts by default because @playwright/mcp@0.0.88 matches the Host
# header including port when overridden, whereas its built-in default safely permits
# localhost, loopback IPs, and the bound --host.
CMD=(
  "${BIN}"
  "--host" "${HOST}"
  "--port" "${PORT}"
  "--headless"
  "--isolated"
)

if [[ "${NO_SANDBOX}" == "1" ]]; then
  CMD+=("--no-sandbox")
fi

if [[ -n "${EXEC_PATH}" ]]; then
  CMD+=("--executable-path" "${EXEC_PATH}")
fi

if [[ -n "${MCP_BROWSER_ALLOWED_HOSTS:-}" ]]; then
  ALLOWED_HOSTS="${MCP_BROWSER_ALLOWED_HOSTS}"
  # Require explicit comma-separated host[:port] entries starting with an alphanumeric
  # or '[' (IPv6); reject leading '-' (flag injection), empty items, and wildcard '*'.
  HOST_ITEM='[A-Za-z0-9[][]A-Za-z0-9._:[-]*'
  HOSTS_RE="^${HOST_ITEM}(,${HOST_ITEM})*$"
  if [[ ! "${ALLOWED_HOSTS}" =~ ${HOSTS_RE} ]]; then
    printf 'ERROR: invalid MCP_BROWSER_ALLOWED_HOSTS value\n' >&2
    exit 2
  fi
  CMD+=("--allowed-hosts" "${ALLOWED_HOSTS}")
fi

if [[ -n "${MCP_BROWSER_ALLOWED_ORIGINS:-}" ]]; then
  ALLOWED_ORIGINS="${MCP_BROWSER_ALLOWED_ORIGINS}"
  # Require explicit semicolon-separated http:// or https:// origins; reject leading '-',
  # non-HTTP schemes (e.g. file://), empty segments, whitespace, and shell metacharacters.
  ORIGIN_ITEM='https?://[A-Za-z0-9[][]A-Za-z0-9._:[-]*'
  ORIGIN_RE="^${ORIGIN_ITEM}(;${ORIGIN_ITEM})*$"
  if [[ ! "${ALLOWED_ORIGINS}" =~ ${ORIGIN_RE} ]]; then
    printf 'ERROR: invalid MCP_BROWSER_ALLOWED_ORIGINS value\n' >&2
    exit 2
  fi
  CMD+=("--allowed-origins" "${ALLOWED_ORIGINS}")
fi

if [[ -n "${MCP_BROWSER_VIEWPORT:-}" ]]; then
  VIEWPORT="${MCP_BROWSER_VIEWPORT}"
  if [[ ! "${VIEWPORT}" =~ ^[1-9][0-9]{2,3}x[1-9][0-9]{2,3}$ ]]; then
    printf 'ERROR: MCP_BROWSER_VIEWPORT must match WxH (e.g. 1280x800, got: %s)\n' "${VIEWPORT}" >&2
    exit 2
  fi
  CMD+=("--viewport-size" "${VIEWPORT}")
fi

if (( DRY_RUN == 1 )); then
  printf '%s\n' "${CMD[@]}"
  exit 0
fi

if [[ ! -x "${BIN}" ]]; then
  printf 'ERROR: playwright-mcp binary not executable at %s\n' "${BIN}" >&2
  exit 1
fi

exec "${CMD[@]}"

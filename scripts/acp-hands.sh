#!/usr/bin/env bash
# Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
# Cognitive Lead AI HQ — PATH-safe ACP launcher for Zed agent_servers and systemd daemons.
#
# Usage:
#   scripts/acp-hands.sh <opencode|agy|grok|cursor|gemini|claude|codex|muse>
#       Attach stdio to the running ACP daemon socket.
#   scripts/acp-hands.sh serve <opencode|agy|grok|cursor|gemini|claude|codex|muse>
#       Run the persistent ACP daemon (used by systemd).
#   scripts/acp-hands.sh status [name] [--json]
#       Inspect daemon status without evicting clients.
#   scripts/acp-hands.sh stop <opencode|agy|grok|cursor|gemini|claude|codex|muse>
#       Stop one persistent ACP daemon gracefully.
#
# Set CL_DRY_RUN=1 to print the resolved command without executing it.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DAEMON_PY="$SCRIPT_DIR/acp_daemon.py"

# Augment PATH for non-login SSH and systemd sessions without printing anything to stdout.
_cl_setup_path() {
	local extra=""
	for dir in "$HOME/.opencode/bin" "$HOME/.local/bin" "$HOME/.grok/bin"; do
		if [[ -d "$dir" ]]; then
			extra="${extra:+$extra:}$dir"
		fi
	done
	if [[ -d "$HOME/.nvm/versions/node" ]]; then
		local latest_nvm=""
		latest_nvm="$(find "$HOME/.nvm/versions/node" -maxdepth 2 -type d -name bin | sort -V | tail -n 1 || true)"
		if [[ -n "$latest_nvm" ]]; then
			extra="${extra:+$extra:}$latest_nvm"
		fi
	fi
	if [[ -n "$extra" ]]; then
		export PATH="$extra:$PATH"
	fi
}

_cl_exec() {
	if [[ "${CL_DRY_RUN:-0}" == "1" ]]; then
		printf '%s\n' "$*"
		return 0
	fi
	exec "$@"
}

_cl_require_binary() {
	local bin_name="$1"
	local install_hint="$2"
	if [[ "${CL_DRY_RUN:-0}" == "1" ]]; then
		return 0
	fi
	if ! command -v "$bin_name" >/dev/null 2>&1; then
		printf 'ERROR: %s is not installed in PATH (%s)\n' "$bin_name" "$install_hint" >&2
		return 2
	fi
}

_cl_serve_target() {
	local target="${1:-}"
	local -a child_cmd=()
	case "$target" in
	opencode)
		child_cmd=(opencode acp)
		;;
	agy)
		# Omit --dangerously-skip-permissions by default so ~/.gemini/antigravity-cli/settings.json
		# ZAC deny rules (git add/checkout/commit/push) remain enforced in ACP sessions.
		child_cmd=(agy acp --agent cognitive-executor)
		if [[ "${ACP_AGY_SKIP_PERMISSIONS:-0}" == "1" ]]; then
			child_cmd+=(--dangerously-skip-permissions)
		fi
		;;
	grok)
		# --no-auto-update is a global grok flag and must precede the agent subcommand;
		# agent-level --always-approve must precede stdio. Keeps stdout JSON-RPC pure.
		# --agent is a global flag and must precede the agent subcommand.
		# [agent] name in ~/.grok/config.toml is the same default.
		child_cmd=(grok --no-auto-update --agent cognitive-executor agent --always-approve stdio)
		;;
	cursor)
		# Require standalone cursor-agent binary because ~/.local/bin/agent is symlinked to grok on unified hosts.
		_cl_require_binary "cursor-agent" "install Cursor CLI (cursor-agent) in PATH"
		child_cmd=(cursor-agent acp)
		;;
	gemini)
		# Gemini CLI 0.73.0+ uses native --acp and Tier 1 auto_edit approval mode while
		# extension policies/zac.toml (priority 999) + BeforeTool hook enforce ZAC denies.
		export GEMINI_FORCE_FILE_STORAGE="${GEMINI_FORCE_FILE_STORAGE:-true}"
		child_cmd=(gemini --acp --approval-mode "${ACP_GEMINI_APPROVAL_MODE:-auto_edit}")
		;;
	claude)
		_cl_require_binary "claude-agent-acp" "npm install -g @agentclientprotocol/claude-agent-acp"
		child_cmd=(claude-agent-acp)
		;;
	codex)
		_cl_require_binary "codex-acp" "npm install -g @agentclientprotocol/codex-acp"
		child_cmd=(codex-acp)
		;;
	muse)
		_cl_require_binary "muse-code-acp" "install muse-code-acp adapter in PATH"
		child_cmd=(muse-code-acp)
		;;
	*)
		printf 'ERROR: unsupported ACP target: %s (expected opencode, agy, grok, cursor, gemini, claude, codex, or muse)\n' "$target" >&2
		return 2
		;;
	esac
	_cl_exec python3 "$DAEMON_PY" serve "$target" -- "${child_cmd[@]}"
}

_cl_setup_path

case "${1:-}" in
opencode | agy | grok | cursor | gemini | claude | codex | muse)
	_cl_exec python3 "$DAEMON_PY" attach "$1"
	;;
serve)
	shift
	_cl_serve_target "${1:-}"
	;;
status)
	shift
	_cl_exec python3 "$DAEMON_PY" status "$@"
	;;
stop)
	shift
	case "${1:-}" in
	opencode | agy | grok | cursor | gemini | claude | codex | muse)
		_cl_exec python3 "$DAEMON_PY" stop "$1"
		;;
	*)
		printf 'ERROR: unsupported ACP stop target: %s\n' "${1:-}" >&2
		exit 2
		;;
	esac
	;;
*)
	printf 'Usage: %s <opencode|agy|grok|cursor|gemini|claude|codex|muse|serve <target>|status [target]|stop <target>>\n' "$0" >&2
	exit 2
	;;
esac

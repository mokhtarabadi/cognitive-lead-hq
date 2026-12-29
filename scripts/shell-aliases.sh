# Cognitive Lead AI HQ — Bash wrapper functions and aliases for all 5 Hands CLIs.
# Source from ~/.bashrc or ~/.bash_aliases:
#   source /path/to/cognitive-lead-hq/scripts/shell-aliases.sh
#
# Each default command injects the Hands defaults (default agent where supported
# plus auto-approve permissions — ZAC hooks and deny rules still block direct
# `git add/checkout/commit/push`). `agy` keeps ~/.gemini/antigravity-cli/settings.json
# allow/ask/deny rules enforced by default; set AGY_SKIP_PERMISSIONS=1 only for
# explicit interactive bypass. Subcommands (`plugin`, `mcp`, `extensions`,
# `login`, `logout`, `usage`, `update`, `--help`, `--version`, etc.) pass through untouched.
# Set CL_DRY_RUN=1 to print the resolved command instead of executing it.

_cl_run() {
	if [[ "${CL_DRY_RUN:-0}" == "1" ]]; then
		printf '%s\n' "$*"
		return 0
	fi
	command "$@"
}

_cl_has_flag() {
	local needle="$1"
	shift
	local arg
	for arg in "$@"; do
		if [[ "$arg" == "$needle" || "$arg" == "$needle="* ]]; then
			return 0
		fi
	done
	return 1
}

_CL_REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# Launch Antigravity CLI with the Cognitive Lead executor agent by default while
# keeping ~/.gemini/antigravity-cli/settings.json ZAC deny/ask rules enforced.
# Set AGY_SKIP_PERMISSIONS=1 only when an explicit bypass is required for a session.
agy() {
	case "${1:-}" in
	acp)
		shift
		if ! _cl_has_flag "--agent" "$@"; then
			_cl_run agy acp --agent cognitive-executor "$@"
		else
			_cl_run agy acp "$@"
		fi
		return $?
		;;
	plugin | mcp | agent | agents | changelog | conversations | help | install | login | logout | mic-serve | usage | -h | --help | -v | --version)
		_cl_run agy "$@"
		return $?
		;;
	esac
	local -a extra=()
	if ! _cl_has_flag "--agent" "$@"; then
		extra+=(--agent cognitive-executor)
	fi
	# Mirror scripts/acp-hands.sh: omit --dangerously-skip-permissions unless explicitly opted in.
	if [[ "${AGY_SKIP_PERMISSIONS:-0}" == "1" ]] && ! _cl_has_flag "--dangerously-skip-permissions" "$@"; then
		extra+=(--dangerously-skip-permissions)
	fi
	if ((${#extra[@]})); then
		_cl_run agy "${extra[@]}" "$@"
	else
		_cl_run agy "$@"
	fi
}

agent() {
	case "${1:-}" in
	persist | install-shell-integration | uninstall-shell-integration | login | logout | mcp | plugin | worker | status | whoami | models | team | bedrock | about | update | create-chat | generate-rule | rule | agent | ls | resume | help | -h | --help | -v | --version | --list-models)
		_cl_run agent "$@"
		return $?
		;;
	esac
	_cl_run agent --force --approve-mcps --trust "$@"
}

cursor-agent() {
	case "${1:-}" in
	persist | install-shell-integration | uninstall-shell-integration | login | logout | mcp | plugin | worker | status | whoami | models | team | bedrock | about | update | create-chat | generate-rule | rule | agent | ls | resume | help | -h | --help | -v | --version | --list-models)
		_cl_run cursor-agent "$@"
		return $?
		;;
	esac
	_cl_run cursor-agent --force --approve-mcps --trust "$@"
}

# Launch Grok Build TUI without injecting --agent (grok 2.0.31 background service
# rejects --agent; default agent selection lives in ~/.grok/config.toml [agent] name).
grok() {
	case "${1:-}" in
	mcp | login | logout | update | inspect | agent-host | leader | help | -h | --help | -v | --version)
		_cl_run grok "$@"
		return $?
		;;
	esac
	local has_agent_subcmd=0
	local skip_next=0
	local arg
	for arg in "$@"; do
		if ((skip_next)); then
			skip_next=0
			continue
		fi
		case "$arg" in
		--agent | --model | --permission-mode | --agent-profile | -p | --prompt)
			skip_next=1
			;;
		-*) ;;
		agent)
			has_agent_subcmd=1
			break
			;;
		*)
			break
			;;
		esac
	done
	if ((has_agent_subcmd)); then
		# Do not inject --agent or --always-approve on `grok agent ...` subcommands.
		_cl_run grok "$@"
		return $?
	fi
	local -a extra=()
	if ! _cl_has_flag "--always-approve" "$@"; then
		extra+=(--always-approve)
	fi
	if ((${#extra[@]})); then
		_cl_run grok "${extra[@]}" "$@"
	else
		_cl_run grok "$@"
	fi
}

gemini() {
	case "${1:-}" in
	extensions | mcp | skills | update | help | -h | --help | -v | --version | --list-extensions | --list-sessions | --delete-session)
		_cl_run gemini "$@"
		return $?
		;;
	esac
	local -a extra=(--skip-trust)
	if ! _cl_has_flag "--approval-mode" "$@" && ! _cl_has_flag "--yolo" "$@" && ! _cl_has_flag "-y" "$@"; then
		extra=(--approval-mode=yolo "${extra[@]}")
	fi
	# This host has no libsecret/Secret Service, so @github/keytar cannot load its
	# native addon and prints a Node loader stack. Forcing the encrypted file
	# backend (AES-256-GCM in ~/.gemini/gemini-credentials.json) keeps startup quiet.
	GEMINI_FORCE_FILE_STORAGE=true _cl_run gemini "${extra[@]}" "$@"
}

alias agy-hands='agy'
alias cursor-hands='agent'
alias grok-hands='grok'
alias gemini-hands='gemini'
# OpenCode rejects --agent. The default is default_agent in opencode.json.
# Clear any legacy `alias oc-hands='opencode'` in active interactive shells before
# defining the function, otherwise Bash expands `oc-hands() {` into `opencode() {`.
if alias oc-hands >/dev/null 2>&1; then
	unalias oc-hands
fi
# Keep oc-hands as a function using _cl_run so CL_DRY_RUN=1 matches every other *-hands launcher.
oc-hands() {
	_cl_run opencode "$@"
}

acp-status() {
	local script_dir=""
	script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
	_cl_run "$script_dir/acp-hands.sh" status "$@"
}

# Prompt-only Brain launchers: manual system prompt with zero tools. These
# bypass the Hands wrappers above, so no auto-approve flag can leak onto a
# Brain call; isolation comes from each harness agent definition or launcher.

agy-brain() {
	_cl_run agy --agent cognitive-brain "$@"
}

grok-brain() {
	local profile="" config="" tools_file="" tools=""
	# Match oc-brain and claude-brain: prefer the installed global profile
	# before falling back to the repo bundle copy.
	if [[ -d "$HOME/.config/grok-brain" ]]; then
		profile="$HOME/.config/grok-brain"
	else
		profile="$_CL_REPO_ROOT/harnesses/cognitive-lead-grok/brain-profile"
	fi
	config="$profile/.grok/config.toml"
	tools_file="$profile/disallowed-tools.txt"
	# Fail closed without exiting the caller's interactive shell.
	if [[ ! -f "$config" || ! -r "$config" || ! -s "$config" || ! -f "$tools_file" || ! -r "$tools_file" || ! -s "$tools_file" ]]; then
		printf 'grok-brain: missing or empty %s or %s; refusing to launch with user MCP servers.\n' "$config" "$tools_file" >&2
		return 1
	fi
	if [[ -z "$(tr -d '[:space:]' <"$config")" ]]; then
		printf 'grok-brain: missing or empty %s or %s; refusing to launch with user MCP servers.\n' "$config" "$tools_file" >&2
		return 1
	fi
	tools="$(tr -d '[:space:]' <"$tools_file")"
	if [[ -z "$tools" || "$tools" == ,* || "$tools" == *, || "$tools" == *,,* ]]; then
		printf 'grok-brain: disallowed tool list in %s is empty or malformed; refusing to launch.\n' "$tools_file" >&2
		return 1
	fi
	# --cwd selects the brain profile so its .grok/config.toml disables the
	# eight Hands MCP servers; GROK_CURSOR_*_ENABLED=0 disables Cursor compat
	# scanners (plural MCPS per Grok docs). tools: [] alone does not clear them.
	GROK_CURSOR_MCPS_ENABLED=0 GROK_CURSOR_RULES_ENABLED=0 GROK_CURSOR_SKILLS_ENABLED=0 GROK_CURSOR_AGENTS_ENABLED=0 \
		_cl_run grok --cwd "$profile" --agent cognitive-brain --no-subagents --disable-web-search --disallowed-tools "$tools" "$@"
}

gemini-brain() {
	local gemini_dir=""
	if [[ -d "$HOME/.gemini/extensions/cognitive-lead-gemini" && -f "$HOME/.gemini/extensions/cognitive-lead-gemini/prompts/brain.md" ]]; then
		gemini_dir="$HOME/.gemini/extensions/cognitive-lead-gemini"
	else
		gemini_dir="$_CL_REPO_ROOT/harnesses/cognitive-lead-gemini"
	fi
	GEMINI_SYSTEM_MD="$gemini_dir/prompts/brain.md" GEMINI_FORCE_FILE_STORAGE=true GEMINI_CLI_SYSTEM_SETTINGS_PATH="$gemini_dir/settings.brain.json" _cl_run gemini -e none "$@"
}

oc-brain() {
	local profile_dir=""
	if [[ -d "$HOME/.config/opencode-brain" ]]; then
		profile_dir="$HOME/.config/opencode-brain"
	else
		profile_dir="$_CL_REPO_ROOT/harnesses/cognitive-lead-opencode/brain-profile"
	fi
	(cd "$profile_dir" && OPENCODE_DISABLE_PROJECT_CONFIG=1 OPENCODE_CONFIG_DIR="$profile_dir" _cl_run opencode "$@")
}

claude-brain() {
	local launcher=""
	if [[ -x "$HOME/.config/claude-brain/scripts/launch-brain.sh" ]]; then
		launcher="$HOME/.config/claude-brain/scripts/launch-brain.sh"
	else
		launcher="$_CL_REPO_ROOT/harnesses/cognitive-lead-claude/scripts/launch-brain.sh"
	fi
	_cl_run bash "$launcher" "$@"
}

# Cognitive Lead AI HQ — Bash wrapper functions and aliases for all 5 Hands CLIs.
# Source from ~/.bashrc or ~/.bash_aliases:
#   source /path/to/cognitive-lead-hq/scripts/shell-aliases.sh
#
# Each default command injects the Hands defaults (default agent where supported
# plus auto-approve permissions — ZAC hooks and deny rules still block direct
# `git add/checkout/commit/push`), while passing subcommands (`plugin`, `mcp`,
# `extensions`, `update`, `--help`, `--version`, etc.) through untouched.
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
	plugin | mcp | agent | agents | changelog | conversations | help | install | mic-serve | -h | --help | -v | --version)
		_cl_run agy "$@"
		return $?
		;;
	esac
	local -a extra=(--dangerously-skip-permissions)
	if ! _cl_has_flag "--agent" "$@"; then
		extra=(--agent cognitive-executor "${extra[@]}")
	fi
	_cl_run agy "${extra[@]}" "$@"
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

grok() {
	case "${1:-}" in
	mcp | login | logout | update | inspect | help | -h | --help | -v | --version)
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
		-*)
			;;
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
		if ! _cl_has_flag "--agent" "$@"; then
			_cl_run grok --agent cognitive-executor "$@"
		else
			_cl_run grok "$@"
		fi
		return $?
	fi
	local -a extra=(--always-approve)
	if ! _cl_has_flag "--agent" "$@"; then
		extra=(--agent cognitive-executor "${extra[@]}")
	fi
	_cl_run grok "${extra[@]}" "$@"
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
# OpenCode 2.4.5 rejects --agent. The default is default_agent in opencode.json.
alias oc-hands='opencode'

acp-status() {
	local script_dir=""
	script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
	_cl_run "$script_dir/acp-hands.sh" status "$@"
}

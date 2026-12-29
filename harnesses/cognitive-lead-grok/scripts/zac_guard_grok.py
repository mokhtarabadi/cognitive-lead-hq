#!/usr/bin/env python3
"""Zero-Autonomous-Commit guard for Grok Build Terminal UI (`PreToolUse`).

Reuses `check_git_command` from sibling `zac_guard.py` (or the Antigravity
plugin scripts dir when running in-repo) so the Git parsing logic stays
single-sourced.

Contract (`grok` PreToolUse hook):
- Input JSON on stdin: {"tool_name": "Bash"|..., "tool_input": {"command": "..."}} (or {"command": "..."})
- Output JSON on stdout with decision (`allow` | `deny` | `ask`) and exit 2 on deny.
"""

import importlib.util
import json
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_CANDIDATES = [
    _HERE / "zac_guard.py",
    _HERE.parents[1] / "cognitive-lead" / "scripts" / "zac_guard.py",
]


def _load_checker():
    for candidate in _CANDIDATES:
        if candidate.is_file():
            spec = importlib.util.spec_from_file_location("zac_guard", candidate)
            if spec and spec.loader:
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                return mod.check_git_command
    return None


_check_git_command = _load_checker()
_SHELL_TOOLS = {
    "bash",
    "shell",
    "run_command",
    "run_shell_command",
    "run_terminal_command",
    "run_terminal_cmd",
}


def decide(payload: object) -> dict:
    if _check_git_command is None:
        return {
            "decision": "ask",
            "reason": "ZAC guard core helper (zac_guard.py) not found.",
        }
    if not isinstance(payload, dict):
        return {
            "decision": "ask",
            "reason": "ZAC guard could not parse the Grok hook payload.",
        }
    tool_name = str(payload.get("tool_name") or payload.get("tool") or "").strip()
    if tool_name and tool_name.lower() not in _SHELL_TOOLS:
        return {"decision": "allow"}
    tool_input = payload.get("tool_input")
    if isinstance(tool_input, dict):
        command = tool_input.get("command")
    else:
        command = payload.get("command")
    if not isinstance(command, str):
        return {
            "decision": "ask",
            "reason": "ZAC guard received a non-string shell command.",
        }
    sub = _check_git_command(command)
    if sub is not None:
        reason = (
            f"Zero-Autonomous-Commit: `git {sub}` is forbidden. "
            "Stage through the custom_context staging tools; commits only "
            "after the Manager says 'Approved for closure'."
        )
        return {
            "decision": "deny",
            "reason": reason,
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": reason,
            },
        }
    return {"decision": "allow"}


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, OSError):
        print(
            json.dumps(
                {
                    "decision": "ask",
                    "reason": "ZAC guard could not parse JSON from stdin.",
                }
            )
        )
        return 0
    decision = decide(payload)
    print(json.dumps(decision))
    return 2 if decision.get("decision") == "deny" else 0


if __name__ == "__main__":
    sys.exit(main())

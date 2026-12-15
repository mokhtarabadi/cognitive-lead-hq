#!/usr/bin/env python3
"""Zero-Autonomous-Commit PreToolUse guard for Claude Code (`cognitive-lead-claude`).

Claude Code PreToolUse hooks receive JSON on stdin:
  {"tool_name": "Bash", "tool_input": {"command": "..."}}

Exit code 2 blocks the tool call and feeds stderr back to Claude; JSON stdout
with `hookSpecificOutput.permissionDecision = "deny"` (and top-level `decision = "deny"`)
provides structured denial. Unparseable or malformed payloads fail closed (exit 2).
"""

from __future__ import annotations

import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zac_guard import check_git_command  # noqa: E402


def decide_claude(payload: object) -> tuple[int, dict[str, object], str]:
    """Evaluate a Claude Code PreToolUse hook payload and return `(exit_code, json_out, stderr_msg)`."""
    if not isinstance(payload, dict):
        reason = "ZAC guard could not parse the Claude Code PreToolUse payload."
        return (
            2,
            {
                "decision": "deny",
                "reason": reason,
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": reason,
                },
            },
            reason,
        )

    tool_name = payload.get("tool_name")
    if tool_name not in ("Bash", "bash", "run_command"):
        return (0, {"decision": "allow"}, "")

    tool_input = payload.get("tool_input")
    if not isinstance(tool_input, dict):
        reason = "ZAC guard requires a dict tool_input for Bash tool calls."
        return (
            2,
            {
                "decision": "deny",
                "reason": reason,
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": reason,
                },
            },
            reason,
        )

    command = tool_input.get("command")
    if not isinstance(command, str):
        reason = "ZAC guard requires a string tool_input.command for Bash tool calls."
        return (
            2,
            {
                "decision": "deny",
                "reason": reason,
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": reason,
                },
            },
            reason,
        )

    sub = check_git_command(command)
    if sub is not None:
        reason = (
            f"Zero-Autonomous-Commit: `git {sub}` is forbidden. "
            "Stage through the custom_context staging tools; commits only "
            "after the Manager says 'Approved for closure'."
        )
        return (
            2,
            {
                "decision": "deny",
                "reason": reason,
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": reason,
                },
            },
            reason,
        )

    return (0, {"decision": "allow"}, "")


def main() -> int:
    """Read Claude Code PreToolUse JSON from stdin and enforce ZAC."""
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, OSError):
        reason = "ZAC guard could not parse JSON from stdin."
        print(
            json.dumps(
                {
                    "decision": "deny",
                    "reason": reason,
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": reason,
                    },
                }
            )
        )
        print(reason, file=sys.stderr)
        return 2

    code, out, err = decide_claude(payload)
    print(json.dumps(out))
    if err:
        print(err, file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())

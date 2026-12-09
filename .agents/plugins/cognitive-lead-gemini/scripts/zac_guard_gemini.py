#!/usr/bin/env python3
"""Zero-Autonomous-Commit guard for Gemini CLI (`BeforeTool`).

Reuses `check_git_command` from sibling `zac_guard.py` (or the Antigravity
plugin scripts dir when running in-repo) so the Git parsing logic stays
single-sourced.

Contract (`gemini` BeforeTool hook):
- Input JSON on stdin: {"tool_name": "run_shell_command", "tool_input": {"command": "..."}}
- Output JSON on stdout: {"decision": "allow"|"deny", "reason"?: "..."} with exit 0
  (Gemini CLI Hooks Reference: exit 0 is preferred for all logic, including deny).
- Keep stdout strictly JSON-only (debug logs go to stderr only).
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


def decide(payload: object) -> dict[str, str]:
    if _check_git_command is None:
        return {
            "decision": "deny",
            "reason": "ZAC guard core helper (zac_guard.py) not found.",
        }
    if not isinstance(payload, dict):
        return {
            "decision": "deny",
            "reason": "ZAC guard could not parse the Gemini CLI hook payload.",
        }
    tool_name = str(payload.get("tool_name") or "").strip()
    if tool_name and tool_name != "run_shell_command":
        return {"decision": "allow"}
    tool_input = payload.get("tool_input")
    if not isinstance(tool_input, dict):
        return {
            "decision": "deny",
            "reason": "ZAC guard received missing or non-dict tool_input.",
        }
    command = tool_input.get("command")
    if not isinstance(command, str):
        return {
            "decision": "deny",
            "reason": "ZAC guard received a non-string shell command.",
        }
    sub = _check_git_command(command)
    if sub is not None:
        return {
            "decision": "deny",
            "reason": (
                f"Zero-Autonomous-Commit: `git {sub}` is forbidden. "
                "Stage through the custom_context staging tools; commits only "
                "after the Manager says 'Approved for closure'."
            ),
        }
    return {"decision": "allow"}


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, OSError):
        print(
            json.dumps(
                {
                    "decision": "deny",
                    "reason": "ZAC guard could not parse JSON from stdin.",
                }
            )
        )
        return 0
    print(json.dumps(decide(payload)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Zero-Autonomous-Commit guard for Cursor's beforeShellExecution hook.

Reuses `check_git_command` from the sibling `zac_guard.py` (or the Antigravity
plugin scripts dir when running in-repo) so the Git parsing logic stays single-sourced.

Contract (Cursor hooks docs):
- Input JSON on stdin: {"command": "...", ...}
- Output JSON on stdout: {"permission": "allow"|"deny"|"ask", "user_message"?: ..., "agent_message"?: ...}
- Exit code 2 blocks the action (same as permission "deny"); 0 accepts stdout JSON.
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
            "permission": "ask",
            "user_message": "ZAC guard core helper (zac_guard.py) not found.",
            "agent_message": "ZAC guard core helper (zac_guard.py) not found; manual confirmation required.",
        }
    if not isinstance(payload, dict):
        return {
            "permission": "ask",
            "user_message": "ZAC guard could not parse the Cursor hook payload.",
            "agent_message": "Malformed beforeShellExecution payload; manual approval required.",
        }
    command = payload.get("command")
    if not isinstance(command, str):
        return {
            "permission": "ask",
            "user_message": "ZAC guard received a non-string shell command.",
            "agent_message": "Non-string command field in beforeShellExecution; manual approval required.",
        }
    sub = _check_git_command(command)
    if sub is not None:
        reason = (
            f"Zero-Autonomous-Commit: `git {sub}` is forbidden. "
            "Stage through the custom_context staging tools; commits only "
            "after the Manager says 'Approved for closure'."
        )
        return {
            "permission": "deny",
            "user_message": reason,
            "agent_message": reason,
        }
    return {"permission": "allow"}


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, OSError):
        print(
            json.dumps(
                {
                    "permission": "ask",
                    "user_message": "ZAC guard could not parse JSON from stdin.",
                    "agent_message": "Unparsable beforeShellExecution JSON; manual approval required.",
                }
            )
        )
        return 0
    decision = decide(payload)
    print(json.dumps(decision))
    return 2 if decision.get("permission") == "deny" else 0


if __name__ == "__main__":
    sys.exit(main())

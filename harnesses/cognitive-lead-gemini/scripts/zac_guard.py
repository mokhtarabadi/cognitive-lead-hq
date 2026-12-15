#!/usr/bin/env python3
"""Zero-Autonomous-Commit guard for the Antigravity PreToolUse hook.

OpenCode enforces ZAC in its permission layer (`agents/cognitive-executor.md`,
`opencode.json`). Antigravity does not read that layer, so this hook denies the
same four Git write operations: add, checkout, commit, push. `git mv` stays
allowed because it is the only autonomous Kanban transition.

Contract: JSON on stdin, JSON decision on stdout (Antigravity hooks docs).
Unparsable or uninspectable payloads answer `ask` instead of `allow`.
"""

import json
import re
import shlex
import sys

DENIED = ("add", "checkout", "commit", "push")
_GIT_BIN_RE = re.compile(r'(?:^|[;&|()\s])(?:[\w./\-]*\/)?git(?:\.exe)?\s+')
_VALUE_FLAGS = (
    "-c",
    "-C",
    "--config",
    "--git-dir",
    "--work-tree",
    "--namespace",
    "--super-prefix",
)


def _first_subcommand(rest: str) -> str | None:
    try:
        tokens = shlex.split(rest, posix=True)
    except ValueError:
        tokens = rest.split()
    i = 0
    n = len(tokens)
    while i < n:
        tok = tokens[i]
        if tok == "":
            i += 1
            continue
        if tok.startswith("-"):
            if "=" in tok:
                i += 1
                continue
            if tok in _VALUE_FLAGS:
                i += 2
                continue
            i += 1
            continue
        return tok
    return None


def check_git_command(command: str) -> str | None:
    """Return the denied git subcommand (`add`/`checkout`/`commit`/`push`) or None."""
    for match in _GIT_BIN_RE.finditer(command):
        sub = _first_subcommand(command[match.end() :])
        if sub in DENIED:
            return sub
    return None


def decide(payload: object) -> dict[str, str]:
    if not isinstance(payload, dict):
        return {"decision": "ask", "reason": "ZAC guard could not parse the hook payload."}
    tool_call = payload.get("toolCall")
    if not isinstance(tool_call, dict):
        return {"decision": "allow"}
    if tool_call.get("name") != "run_command":
        return {"decision": "allow"}
    args = tool_call.get("args")
    if args is None:
        return {"decision": "allow"}
    if not isinstance(args, dict):
        return {"decision": "ask", "reason": "ZAC guard could not parse the hook payload."}
    command = args.get("CommandLine", "")
    if isinstance(command, str) != True:
        return {"decision": "ask", "reason": "ZAC guard could not parse the hook payload."}
    sub = check_git_command(command)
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
        print(json.dumps({"decision": "ask", "reason": "ZAC guard could not parse the hook payload."}))
        return 0
    print(json.dumps(decide(payload)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

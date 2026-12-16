# Sibling Docs: tools/brain-workbench/README.md | Decisions: tools/brain-workbench/DECISIONS.md
"""One-line workbench logs for stderr and an optional file.

Set WORKBENCH_LOG to a path to keep a copy the operator can share.
Passwords, cookies, and CSRF tokens are never written.
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

_REDACT = {"password", "cookie", "csrf", "csrf_token", "authorization", "token", "wb_session"}


def log_path() -> Path | None:
    """Return the configured log file, if WORKBENCH_LOG is set."""
    raw = os.environ.get("WORKBENCH_LOG", "").strip()
    if not raw:
        return None
    return Path(raw).expanduser()


def log(event: str, **fields: object) -> None:
    """Write one JSON line. File errors stay on stderr and do not raise."""
    safe = {}
    for key, value in fields.items():
        if key.lower() in _REDACT:
            safe[key] = "[redacted]"
        else:
            safe[key] = value
    line = json.dumps(
        {
            "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "event": event,
            **safe,
        },
        ensure_ascii=False,
        default=str,
    )
    print(line, file=sys.stderr, flush=True)
    path = log_path()
    if path is None:
        return
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            path.touch(mode=0o600)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")
    except OSError as exc:
        print(json.dumps({"event": "log_write_failed", "error": str(exc)}), file=sys.stderr, flush=True)


def tail(limit: int = 200) -> str:
    """Return the last log lines, or a note when no file is configured."""
    path = log_path()
    if path is None or not path.is_file():
        return ""
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    return "\n".join(lines[-max(1, limit):])

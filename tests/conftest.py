# Sibling Docs: tests/README.md | Decisions: tests/DECISIONS.md
"""Shared pytest collection bootstrap for multi-venv HQ test parity.

The canonical full-suite runner executes under ``mcp-context-server`` where
``pathspec`` is installed natively. When a developer runs targeted tests under
a sibling service venv such as ``mcp-planner-server/.venv`` (which intentionally
does not declare ``pathspec``), this hook appends only an ABI-matching
``mcp-context-server/.venv/lib/pythonX.Y/site-packages`` directory to the tail
of ``sys.path`` so collection succeeds without mutating any virtualenv or
shadowing the active interpreter's own packages.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def _ensure_pathspec_available(repo_root: Path | None = None) -> Path | None:
    """Append an ABI-matched mcp-context-server site-packages dir when pathspec is missing.

    Returns the appended ``Path`` when a fallback directory was added, or
    ``None`` when ``pathspec`` is already importable or no matching venv exists.
    """
    if importlib.util.find_spec("pathspec") is not None:
        return None
    root = repo_root or REPO_ROOT
    abi = f"python{sys.version_info.major}.{sys.version_info.minor}"
    site_pkg = root / "mcp-context-server" / ".venv" / "lib" / abi / "site-packages"
    if not site_pkg.is_dir():
        return None
    site_str = str(site_pkg)
    if site_str not in sys.path:
        # Append (never insert at 0) so the active venv's own packages always win.
        sys.path.append(site_str)
        return site_pkg
    return None


_ensure_pathspec_available()

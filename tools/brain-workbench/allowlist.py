# Sibling Docs: tools/brain-workbench/README.md | Decisions: tools/brain-workbench/DECISIONS.md
"""Registered project roots. A Brain process may start only inside one of these directories."""

from __future__ import annotations

import hashlib
import os
import re
from dataclasses import dataclass
from pathlib import Path


def _slug(name: str, root: Path) -> str:
    """Stable URL-safe id from the directory name and the canonical path digest."""
    safe = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "project"
    digest = hashlib.sha256(str(root).encode("utf-8")).hexdigest()[:8]
    return f"{safe}-{digest}"


@dataclass(frozen=True)
class ProjectEntry:
    """One registered directory the workbench is allowed to open."""

    project_id: str
    name: str
    root: Path


class ProjectAllowlist:
    """Explicit directory list. Wildcards and symlink roots never widen it."""

    def __init__(self, roots: list[Path | str]) -> None:
        """Resolve each existing real directory. Skip missing paths and symlinks."""
        projects: list[ProjectEntry] = []
        seen: set[Path] = set()
        for raw in roots:
            path = Path(raw).expanduser()
            # A symlink can point outside the directory the operator named.
            if path.is_symlink():
                continue
            try:
                resolved = path.resolve(strict=True)
            except (OSError, RuntimeError):
                continue
            if not resolved.is_dir() or resolved in seen:
                continue
            seen.add(resolved)
            projects.append(
                ProjectEntry(
                    project_id=_slug(resolved.name, resolved),
                    name=resolved.name,
                    root=resolved,
                )
            )
        self._projects = projects

    @classmethod
    def from_config(cls, env_value: str | None, user_roots: list[str]) -> "ProjectAllowlist":
        """Prefer WORKBENCH_PROJECTS. Otherwise keep non-wildcard paths from the user file."""
        if env_value:
            parts = [part for part in env_value.split(os.pathsep) if part.strip()]
            return cls(parts)
        return cls([item for item in user_roots if item and item != "*"])

    def projects_for_user(self, allowed_projects: list[str]) -> list[ProjectEntry]:
        """Star returns every registered project. Anything else must match a canonical root."""
        if "*" in allowed_projects:
            return list(self._projects)
        allowed: set[Path] = set()
        for raw in allowed_projects:
            if not raw or raw == "*":
                continue
            path = Path(raw).expanduser()
            if path.is_symlink():
                continue
            try:
                allowed.add(path.resolve(strict=True))
            except (OSError, RuntimeError):
                continue
        return [entry for entry in self._projects if entry.root in allowed]

    def resolve_project_id(self, project_id: str, allowed_projects: list[str]) -> ProjectEntry | None:
        """Look up project_id inside the user's visible set. Path tricks return None."""
        if not project_id or "/" in project_id or "\\" in project_id or ".." in project_id:
            return None
        for entry in self.projects_for_user(allowed_projects):
            if entry.project_id == project_id:
                return entry
        return None

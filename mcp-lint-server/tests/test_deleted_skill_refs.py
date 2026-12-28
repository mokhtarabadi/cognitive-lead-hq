"""Regression coverage for deleted-skill references and META detection scope."""

import importlib.util
import sys
from pathlib import Path

_LINT_SERVER_PATH = Path(__file__).resolve().parents[1] / "server.py"


def _load_lint_server():
    """Load the lint server under a private module name.

    Repo-root pytest also collects suites that ``import server`` for other
    services. Caching this file as ``sys.modules["server"]`` would shadow
    those modules, so the loader registers only
    ``mcp_lint_server_under_test`` and never inserts the lint directory
    onto ``sys.path``.
    """
    module_name = "mcp_lint_server_under_test"
    existing = sys.modules.get(module_name)
    if existing is not None:
        return existing
    spec = importlib.util.spec_from_file_location(module_name, _LINT_SERVER_PATH)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load lint server from {_LINT_SERVER_PATH}")
    module = importlib.util.module_from_spec(spec)
    # Register before exec so intra-module imports resolve to this object.
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


_lint_server = _load_lint_server()
_check_bundle_meta_structure = _lint_server._check_bundle_meta_structure
_check_deleted_skill_refs = _lint_server._check_deleted_skill_refs
lint_markdown = _lint_server.lint_markdown


def test_deleted_skill_reference_is_reported_on_line_mentioning_readme() -> None:
    """A history-file mention must not hide a deleted skill in live text."""
    issues = _check_deleted_skill_refs(
        "Read README.md before using task-generator.",
        "agents/cognitive-executor.md",
    )

    assert any("task-generator" in issue for issue in issues)


def test_deleted_skill_reference_is_reported_on_skill_attribution_line() -> None:
    """Attribution wording must not exempt a deleted skill reference."""
    issues = _check_deleted_skill_refs(
        "Use task-generator skill from `task-generator` skill.",
        "agents/cognitive-executor.md",
    )

    assert any("task-generator" in issue for issue in issues)


def test_archive_path_excluded_for_deleted_skill(tmp_path) -> None:
    """Archived prompts are outside live scan scope (via lint_markdown filter)."""
    text = "Load the task-generator skill here."
    live_dir = tmp_path / "agents"
    live_dir.mkdir(parents=True)
    live = live_dir / "live.md"
    live.write_text(text, encoding="utf-8")

    archive_dir = tmp_path / "prompts" / "archive"
    archive_dir.mkdir(parents=True)
    archived = archive_dir / "old.md"
    archived.write_text(text, encoding="utf-8")

    live_result = lint_markdown(str(live), project_root=str(tmp_path))
    assert "Deleted skill reference" in live_result

    archive_result = lint_markdown(str(archived), project_root=str(tmp_path))
    assert "Deleted skill reference" not in archive_result


def test_meta_markers_inside_injected_diff_do_not_make_a_task_meta() -> None:
    """A diff quoting the bundle skill must not turn an ordinary task into META."""
    content = (
        "# Task 391: Split oversized skills\n\n"
        "**File:** `tasks/qa/391-x.md`\n\n"
        "## Goal\n\nNothing to bundle.\n\n"
        "## Factual Git Diff\n\n"
        "<!-- BEGIN_GIT_DIFF -->\n"
        "+**Meta:** true\n"
        "+## Bundled Checklist\n"
        "+## Supersedes\n"
    )

    assert _check_bundle_meta_structure(content, "tasks/qa/391-x.md") == []


def test_real_meta_missing_sections_is_still_reported() -> None:
    """A genuine META outside the diff region still fails the structure check."""
    content = (
        "# Task 392: Bundle three tasks\n\n**Meta:** true\n\n## Goal\n\nBundle work.\n"
    )

    issues = _check_bundle_meta_structure(content, "tasks/qa/392-x.md")
    assert any("## Supersedes" in i for i in issues)
    assert any("## Bundled Checklist" in i for i in issues)

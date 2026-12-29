# Sibling Docs: tests/README.md | Decisions: tests/DECISIONS.md
"""Basic MCP server startup and logic validation tests.

Verifies that all three MCP servers can be imported and initialized,
and that the lint server's task file structure checker works correctly.
"""

import sys
from pathlib import Path

# Add server directories to path for import testing
# Note: Each server.py defines its own `mcp` variable, so we must import
# them in isolated namespaces to avoid conflicts.
sys.path.insert(0, str(Path(__file__).parent.parent / "mcp-context-server"))
sys.path.insert(0, str(Path(__file__).parent.parent / "mcp-memory-server"))
sys.path.insert(0, str(Path(__file__).parent.parent / "mcp-lint-server"))


def test_context_server_import():
    """Verify the context server can be imported and exposes the MCP app."""
    import importlib
    import types

    server_path = Path(__file__).parent.parent / "mcp-context-server" / "server.py"
    spec = importlib.util.spec_from_file_location("context_server", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    assert hasattr(mod, "mcp"), "Context server missing 'mcp' attribute"
    assert mod.mcp.name == "CustomContext", (
        f"Expected mcp.name='CustomContext', got '{mod.mcp.name}'"
    )


def test_memory_server_import():
    """Verify the memory server can be imported and exposes the MCP app."""
    import importlib

    server_path = Path(__file__).parent.parent / "mcp-memory-server" / "server.py"
    spec = importlib.util.spec_from_file_location("memory_server", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    assert hasattr(mod, "mcp"), "Memory server missing 'mcp' attribute"
    assert mod.mcp.name == "ProjectMemory", (
        f"Expected mcp.name='ProjectMemory', got '{mod.mcp.name}'"
    )


def test_lint_server_import():
    """Verify the lint server can be imported and exposes the MCP app."""
    import importlib

    server_path = Path(__file__).parent.parent / "mcp-lint-server" / "server.py"
    spec = importlib.util.spec_from_file_location("lint_server", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    assert hasattr(mod, "mcp"), "Lint server missing 'mcp' attribute"
    assert mod.mcp.name == "LintServer", (
        f"Expected mcp.name='LintServer', got '{mod.mcp.name}'"
    )


def test_lint_task_file_logic():
    """Verify the lint server's task structure checker validates correct files."""
    import importlib

    server_path = Path(__file__).parent.parent / "mcp-lint-server" / "server.py"
    spec = importlib.util.spec_from_file_location("lint_server", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    # Test with a dummy valid structure
    valid_content = """# Task 99: Test

**File:** `tasks/backlog/99-test.md`
**Source:** orchestrator
**Type:** improvement
**Status:** open

## Goal

Test

## Local TODOs

- [x] Test

## Acceptance Criteria

- [x] Test

## Verification Evidence

Test

## Risk & Rollback

Test

## Execution Log & Reasoning

Test

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
<!-- END_GIT_DIFF -->
"""
    issues = mod._check_task_file_structure(valid_content, "tasks/backlog/99-test.md")
    assert len(issues) == 0, f"Expected no issues, got: {issues}"


def _type_enum_task_body(type_line: str, evidence_heading: str, evidence_body: str) -> str:
    """Build a structurally valid task fixture with a caller-supplied Type line."""
    return f"""# Task 99: Test

**File:** `tasks/backlog/99-test.md`
**Source:** orchestrator
{type_line}
**Status:** open

## Goal

Test

## Local TODOs

- [x] Test

## Acceptance Criteria

- [x] Test

{evidence_heading}

{evidence_body}

## Risk & Rollback

Test

## Execution Log & Reasoning

Test

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
<!-- END_GIT_DIFF -->
"""


def test_lint_task_file_type_enum_and_shorthand_rejection():
    """Canonical Type values pass; commit shorthands and junk Type lines fail."""
    import importlib

    server_path = Path(__file__).parent.parent / "mcp-lint-server" / "server.py"
    spec = importlib.util.spec_from_file_location("lint_server_type_enum", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    assert mod.VALID_TASK_TYPES == (
        "bug",
        "improvement",
        "feature",
        "chore",
        "docs",
        "refactor",
        "security",
        "research",
        "infra",
        "meta",
        "analysis",
    )
    assert mod.VALID_TASK_TYPES_STR == "|".join(mod.VALID_TASK_TYPES)

    verify_body = "Test command exits 0."
    report_body = (
        "Report: context-reports/analysis-99.md\n\n"
        "Result: the type enum is synchronized."
    )
    for task_type in mod.VALID_TASK_TYPES:
        if task_type == "analysis":
            body = _type_enum_task_body(
                f"**Type:** {task_type}",
                "## Report Evidence",
                report_body,
            )
        else:
            body = _type_enum_task_body(
                f"**Type:** {task_type}",
                "## Verification Evidence",
                verify_body,
            )
        issues = mod._check_task_file_structure(body, "tasks/backlog/99-test.md")
        assert issues == [], f"{task_type} should pass, got: {issues}"

    backtick_body = _type_enum_task_body(
        "**Type:** `feature`",
        "## Verification Evidence",
        verify_body,
    )
    backtick_issues = mod._check_task_file_structure(
        backtick_body, "tasks/backlog/99-test.md"
    )
    assert backtick_issues == [], backtick_issues

    def _issues_for(type_line: str) -> list[str]:
        body = _type_enum_task_body(
            type_line, "## Verification Evidence", verify_body
        )
        return mod._check_task_file_structure(body, "tasks/backlog/99-test.md")

    feat_issues = " ".join(_issues_for("**Type:** feat"))
    assert "Missing or invalid `**Type:**` metadata field" in feat_issues
    assert "use `feature`" in feat_issues
    assert mod.VALID_TASK_TYPES_STR in feat_issues

    fix_issues = " ".join(_issues_for("**Type:** fix"))
    assert "use `bug`" in fix_issues
    assert mod.VALID_TASK_TYPES_STR in fix_issues

    bugfix_issues = " ".join(_issues_for("**Type:** bugfix"))
    assert "Missing or invalid `**Type:**` metadata field" in bugfix_issues

    trailing_issues = " ".join(_issues_for("**Type:** feature extra"))
    assert "Missing or invalid `**Type:**` metadata field" in trailing_issues

    diff_only = _type_enum_task_body(
        "**Type:** feature",
        "## Verification Evidence",
        verify_body,
    ).replace("**Type:** feature\n", "", 1).replace(
        "<!-- BEGIN_GIT_DIFF -->\n<!-- END_GIT_DIFF -->",
        "<!-- BEGIN_GIT_DIFF -->\n**Type:** feature\n<!-- END_GIT_DIFF -->",
    )
    assert "**Type:**" not in diff_only.split("<!-- BEGIN_GIT_DIFF -->", 1)[0]
    diff_issues = " ".join(
        mod._check_task_file_structure(diff_only, "tasks/backlog/99-test.md")
    )
    assert "Missing or invalid `**Type:**` metadata field" in diff_issues


def test_lint_task_file_path_mismatch():
    """Verify the lint server flags a **File:** header that drifts from the actual path.

    Fail-first regression test for the path-drift guard: content whose
    `**File:**` header points at `tasks/backlog/99-test.md` but which is passed
    in as `tasks/in-progress/99-test.md` must be reported as a mismatch (e.g.
    after a git mv between Kanban directories leaves a stale header behind).
    """
    import importlib

    server_path = Path(__file__).parent.parent / "mcp-lint-server" / "server.py"
    spec = importlib.util.spec_from_file_location("lint_server", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    valid_content = """# Task 99: Test

**File:** `tasks/backlog/99-test.md`
**Source:** orchestrator
**Type:** improvement
**Status:** open

## Goal

Test

## Local TODOs

- [x] Test

## Acceptance Criteria

- [x] Test

## Verification Evidence

Test

## Risk & Rollback

Test

## Execution Log & Reasoning

Test

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
<!-- END_GIT_DIFF -->
"""
    # Header says backlog, but the file is actually in in-progress.
    issues = mod._check_task_file_structure(
        valid_content, "tasks/in-progress/99-test.md"
    )
    assert any("File path mismatch" in i for i in issues), (
        f"Expected 'File path mismatch' issue, got: {issues}"
    )

    # Sanity: same content with the matching path must produce no mismatch.
    issues_ok = mod._check_task_file_structure(
        valid_content, "tasks/backlog/99-test.md"
    )
    assert not any("File path mismatch" in i for i in issues_ok), (
        f"Matching header/path must not be flagged: {issues_ok}"
    )


def test_lint_task_file_missing_file_header():
    """Verify the lint server flags a task file with no `**File:**` metadata field.

    Fail-first regression test for the missing-header guard: content that has
    all required sections but omits the `**File:**` line entirely must produce
    a "Missing `**File:**` metadata field." issue instead of crashing the
    regex comparison or silently passing.
    """
    import importlib

    server_path = Path(__file__).parent.parent / "mcp-lint-server" / "server.py"
    spec = importlib.util.spec_from_file_location("lint_server", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    # All required sections present, but NO `**File:**` line at all.
    no_header_content = """# Task 99: Test

**Source:** orchestrator
**Type:** improvement
**Status:** open

## Goal

Test

## Local TODOs

- [x] Test

## Acceptance Criteria

- [x] Test

## Verification Evidence

Test

## Risk & Rollback

Test

## Execution Log & Reasoning

Test

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
<!-- END_GIT_DIFF -->
"""
    issues = mod._check_task_file_structure(no_header_content, "99-test.md")
    assert any("Missing `**File:**` metadata field." in i for i in issues), (
        f"Expected 'Missing **File:** metadata field' issue, got: {issues}"
    )
    # The missing header must not also produce a spurious path mismatch.
    assert not any("File path mismatch" in i for i in issues), (
        f"Missing header must not produce a path mismatch: {issues}"
    )


def test_lint_task_file_absolute_path_matches_relative_header():
    """Verify the path-drift guard compares RESOLVED absolute paths, not raw strings.

    Fail-first regression test: `lint_task_file` explicitly accepts absolute or
    relative paths, so calling `_check_task_file_structure` with an absolute
    path while the `**File:**` header holds the equivalent relative path must
    NOT be flagged as a mismatch (they resolve to the same file).
    """
    import importlib

    server_path = Path(__file__).parent.parent / "mcp-lint-server" / "server.py"
    spec = importlib.util.spec_from_file_location("lint_server", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    valid_content = """# Task 99: Test

**File:** `tasks/backlog/99-test.md`
**Source:** orchestrator
**Type:** improvement
**Status:** open

## Goal

Test

## Local TODOs

- [x] Test

## Acceptance Criteria

- [x] Test

## Verification Evidence

Test

## Risk & Rollback

Test

## Execution Log & Reasoning

Test

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
<!-- END_GIT_DIFF -->
"""
    # Relative header + equivalent absolute actual path -> must match.
    abs_path = str(Path("tasks/backlog/99-test.md").resolve())
    issues = mod._check_task_file_structure(valid_content, abs_path)
    assert not any("File path mismatch" in i for i in issues), (
        f"Resolved absolute path must match relative header, got: {issues}"
    )

    # Sanity: a genuinely different absolute path still flags the mismatch.
    other_path = str(Path("tasks/in-progress/99-test.md").resolve())
    issues_mismatch = mod._check_task_file_structure(valid_content, other_path)
    assert any("File path mismatch" in i for i in issues_mismatch), (
        f"Different resolved path must still be flagged: {issues_mismatch}"
    )


def _load_lint_module(name: str):
    """Import the lint server as an isolated module for path-resolution tests."""
    import importlib.util

    server_path = Path(__file__).parent.parent / "mcp-lint-server" / "server.py"
    spec = importlib.util.spec_from_file_location(name, server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _valid_task_body(header_path: str) -> str:
    """A minimal task file that satisfies every lint section and metadata rule."""
    return f"""# Task 99: Test

**File:** `{header_path}`
**Source:** orchestrator
**Type:** improvement
**Status:** open

## Goal

Test

## Local TODOs

- [x] Test

## Acceptance Criteria

- [x] Test

## Verification Evidence

Test

## Risk & Rollback

Test

## Execution Log & Reasoning

Test

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
<!-- END_GIT_DIFF -->
"""


def test_lint_task_file_resolves_paths_against_project_root(tmp_path):
    """The path-drift guard must resolve both sides against `project_root`.

    Fail-first regression: with the comparison anchored to the lint server's
    CWD, an absolute task path and its equivalent relative header resolve to
    different absolute paths and the guard reports a mismatch on a correct
    file. `root` removes the CWD from the comparison entirely.
    """
    mod = _load_lint_module("lint_server_root_resolution")
    content = _valid_task_body("tasks/qa/99-test.md")
    candidate = tmp_path / "tasks" / "qa" / "99-test.md"
    candidate.parent.mkdir(parents=True)

    absolute_issues = mod._check_task_file_structure(
        content, str(candidate), root=tmp_path
    )
    assert not any("File path mismatch" in i for i in absolute_issues), (
        f"Absolute path under root must match its relative header: {absolute_issues}"
    )

    relative_issues = mod._check_task_file_structure(
        content, "tasks/qa/99-test.md", root=tmp_path
    )
    assert not any("File path mismatch" in i for i in relative_issues), (
        f"Relative path must resolve under root, not the server CWD: {relative_issues}"
    )

    stale_issues = mod._check_task_file_structure(
        content, str(tmp_path / "tasks" / "backlog" / "99-test.md"), root=tmp_path
    )
    assert any("File path mismatch" in i for i in stale_issues), (
        f"Stale header in another lane must still be flagged: {stale_issues}"
    )

    absolute_header_content = _valid_task_body(str(candidate))
    mixed_issues = mod._check_task_file_structure(
        absolute_header_content, "tasks/qa/99-test.md", root=tmp_path
    )
    assert not any("File path mismatch" in i for i in mixed_issues), (
        f"Absolute header must match a relative actual path under root: {mixed_issues}"
    )


def test_lint_all_tasks_accepts_relative_file_header(tmp_path):
    """Batch lint must not flag every task just because it scans absolute paths.

    Fail-first regression: `lint_all_tasks` handed absolute file paths to the
    guard while task headers are relative, so it reported one false mismatch
    per file and no run could ever come back clean.
    """
    mod = _load_lint_module("lint_server_all_tasks")
    task = tmp_path / "tasks" / "backlog" / "99-test.md"
    task.parent.mkdir(parents=True)
    task.write_text(_valid_task_body("tasks/backlog/99-test.md"), encoding="utf-8")

    tool = mod.lint_all_tasks
    report = getattr(tool, "fn", tool)(project_root=str(tmp_path))
    assert "Found 0 total issues" in report, report


def test_lint_task_file_rejects_file_path_mismatch():
    """Verify the lint server rejects a `**File:**` header that drifted across Kanban dirs.

    Fail-first regression test (Task 98, QA round 9): after a `git mv` between Kanban
    directories, a stale header is the classic failure mode. Content whose `**File:**`
    header still points at `tasks/backlog/99-test.md` while the file actually lives in
    `tasks/qa/99-test.md` MUST be reported as a path mismatch — the header no longer
    describes where the file is.
    """
    import importlib

    server_path = Path(__file__).parent.parent / "mcp-lint-server" / "server.py"
    spec = importlib.util.spec_from_file_location(
        "lint_server_path_mismatch", server_path
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    valid_content = """# Task 99: Test

**File:** `tasks/backlog/99-test.md`
**Source:** orchestrator
**Type:** improvement
**Status:** open

## Goal

Test

## Local TODOs

- [x] Test

## Acceptance Criteria

- [x] Test

## Verification Evidence

Test

## Risk & Rollback

Test

## Execution Log & Reasoning

Test

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
<!-- END_GIT_DIFF -->
"""
    # Header says backlog, but the file actually lives in qa (post-git-mv drift).
    issues = mod._check_task_file_structure(valid_content, "tasks/qa/99-test.md")
    assert any("File path mismatch" in i for i in issues), (
        f"Expected 'File path mismatch' issue for stale Kanban header, got: {issues}"
    )


def test_lint_task_file_accepts_matching_file_path():
    """Verify the lint server accepts a `**File:**` header matching the actual path.

    Regression guard (Task 98, QA round 9): after the Hands synchronize the `**File:**`
    metadata to the new Kanban path, the file must lint clean — no spurious path
    mismatch. Content whose header matches the actual `tasks/qa/99-test.md` path must
    produce no `File path mismatch` issue.
    """
    import importlib

    server_path = Path(__file__).parent.parent / "mcp-lint-server" / "server.py"
    spec = importlib.util.spec_from_file_location("lint_server_path_match", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    valid_content = """# Task 99: Test

**File:** `tasks/qa/99-test.md`
**Source:** orchestrator
**Type:** improvement
**Status:** open

## Goal

Test

## Local TODOs

- [x] Test

## Acceptance Criteria

- [x] Test

## Verification Evidence

Test

## Risk & Rollback

Test

## Execution Log & Reasoning

Test

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
<!-- END_GIT_DIFF -->
"""
    issues = mod._check_task_file_structure(valid_content, "tasks/qa/99-test.md")
    assert not any("File path mismatch" in i for i in issues), (
        f"Matching header/path must not be flagged as drift, got: {issues}"
    )


def test_lint_task_file_missing_sections():
    """Verify the lint server catches missing required sections."""
    import importlib

    server_path = Path(__file__).parent.parent / "mcp-lint-server" / "server.py"
    spec = importlib.util.spec_from_file_location("lint_server", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    # Test with a file missing Acceptance Criteria
    incomplete_content = """# Task 99: Test

**File:** `tasks/backlog/99-test.md`
**Source:** orchestrator
**Type:** improvement
**Status:** open

## Goal

Test

## Local TODOs

- [x] Test

## Execution Log & Reasoning

Test

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
<!-- END_GIT_DIFF -->
"""
    issues = mod._check_task_file_structure(
        incomplete_content, "tasks/backlog/99-test.md"
    )
    assert len(issues) > 0, "Expected issues for missing sections, got none"
    # Should flag missing Acceptance Criteria, Verification Evidence, Risk & Rollback
    assert any("Acceptance Criteria" in i for i in issues), (
        "Missing section detection for Acceptance Criteria"
    )


def test_lint_task_file_accepts_old_and_new_headers():
    """Verify the lint server accepts BOTH the new and legacy Execution Log headers.

    Regression guard (Task 98, QA round 7): the task-file section header was
    renamed from `## OpenCode Execution Log & Reasoning` to `## Execution Log
    & Reasoning` in v8.4.5. QA round 7 made the linter BACKWARD COMPATIBLE:
    existing projects that predate the runtime-agnostic rename still carry the
    legacy OpenCode-named header and must lint clean (no missing-section error)
    instead of hard-failing, while files using the new canonical header keep
    passing. Both variants are asserted below on the same structurally valid
    template so neither direction regresses.
    """
    import importlib

    server_path = Path(__file__).parent.parent / "mcp-lint-server" / "server.py"
    spec = importlib.util.spec_from_file_location("lint_server_headers", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    # Structurally valid task file, parameterized over the Execution Log header.
    template = """# Task 99: Test

**File:** `tasks/backlog/99-test.md`
**Source:** orchestrator
**Type:** improvement
**Status:** open

## Goal

Test

## Local TODOs

- [x] Test

## Acceptance Criteria

- [x] Test

## Verification Evidence

Test

## Risk & Rollback

Test

## {header}

Test

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
<!-- END_GIT_DIFF -->
"""

    # New canonical header must pass.
    new_header_content = template.format(header="Execution Log & Reasoning")
    issues_new = mod._check_task_file_structure(
        new_header_content, "tasks/backlog/99-test.md"
    )
    assert (
        "Missing required section: `## Execution Log & Reasoning`" not in issues_new
    ), f"Canonical '## Execution Log & Reasoning' header must pass; got: {issues_new}"

    # Deprecated legacy header must ALSO pass (backward compatibility).
    old_header_content = template.format(header="OpenCode Execution Log & Reasoning")
    issues_old = mod._check_task_file_structure(
        old_header_content, "tasks/backlog/99-test.md"
    )
    assert (
        "Missing required section: `## Execution Log & Reasoning`" not in issues_old
    ), (
        f"Legacy '## OpenCode Execution Log & Reasoning' header must be accepted "
        f"(non-breaking guarantee); got: {issues_old}"
    )


def test_lint_task_file_rejects_missing_execution_log():
    """Verify the lint server rejects a file with NEITHER Execution Log header.

    Regression guard (Task 98, QA round 7): the backward-compatible header
    check must not become a no-op. A task file that omits the section entirely
    (no canonical `## Execution Log & Reasoning` AND no legacy
    `## OpenCode Execution Log & Reasoning`) must still fail with the
    missing-section message for the canonical header.
    """
    import importlib

    server_path = Path(__file__).parent.parent / "mcp-lint-server" / "server.py"
    spec = importlib.util.spec_from_file_location("lint_server_no_log", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    # Structurally valid task file EXCEPT the Execution Log section is absent.
    no_log_content = """# Task 99: Test

**File:** `tasks/backlog/99-test.md`
**Source:** orchestrator
**Type:** improvement
**Status:** open

## Goal

Test

## Local TODOs

- [x] Test

## Acceptance Criteria

- [x] Test

## Verification Evidence

Test

## Risk & Rollback

Test

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
<!-- END_GIT_DIFF -->
"""
    issues = mod._check_task_file_structure(no_log_content, "tasks/backlog/99-test.md")
    assert "Missing required section: `## Execution Log & Reasoning`" in issues, (
        f"File with NEITHER Execution Log header must be rejected; got: {issues}"
    )


def test_commit_and_clean_task_stores_reachable_hash():
    """Verify commit_and_clean_task stores a reachable commit hash (no orphaned pre-amend hash).

    Regression test: the tool previously captured HEAD before `git commit --amend`,
    so the hash written into the task file pointed to a commit that became
    unreachable after the amend replaced it.
    """
    import importlib
    import os
    import subprocess
    import tempfile

    server_path = Path(__file__).parent.parent / "mcp-context-server" / "server.py"
    spec = importlib.util.spec_from_file_location("context_server_cc", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as repo_dir:
        repo = Path(repo_dir)

        # Set up a git repo with a known identity
        subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
        subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)
        subprocess.run(
            ["git", "config", "user.email", "test@example.com"], cwd=repo, check=True
        )

        # Code change + task file with diff markers
        (repo / "feature.py").write_text("x = 1\n")
        task_file = repo / "tasks" / "completed" / "78-fix-bug.md"
        task_file.parent.mkdir(parents=True)
        task_file.write_text(
            "# Task 78: Fix bug\n\n## Factual Git Diff\n\n"
            "<!-- BEGIN_GIT_DIFF -->\n```diff\n+feature\n```\n<!-- END_GIT_DIFF -->\n"
        )
        subprocess.run(["git", "add", "-A"], cwd=repo, check=True)

        old_cwd = os.getcwd()
        os.chdir(repo)
        try:
            result = mod.commit_and_clean_task(str(task_file), "fix: repair bug")
        finally:
            os.chdir(old_cwd)
        assert "✅ Success" in result, result

        # Task file must reference a commit hash
        cleaned = task_file.read_text()
        assert "Stored in Commit Hash:" in cleaned, (
            "Task file should reference the commit hash"
        )
        stored_hash = None
        for line in cleaned.splitlines():
            if "Stored in Commit Hash:" in line and "`" in line:
                stored_hash = line.split("`")[1]
        assert stored_hash, "Could not parse stored commit hash"

        # Closure commit sits on top; stored hash must still be reachable
        head = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True
        ).stdout.strip()
        assert stored_hash != head, (
            "Closure commit should sit on top of the feature commit"
        )
        ancestry = subprocess.run(
            ["git", "merge-base", "--is-ancestor", stored_hash, "HEAD"],
            cwd=repo,
            capture_output=True,
        )
        assert ancestry.returncode == 0, (
            f"Stored hash {stored_hash} is orphaned/unreachable"
        )

        # No amend commits in history
        log = subprocess.run(
            ["git", "log", "--oneline", "-3"], cwd=repo, capture_output=True, text=True
        ).stdout
        assert "amend" not in log, f"History must not contain amend commits:\n{log}"

        # git show <stored_hash> still returns the feature diff
        shown = subprocess.run(
            ["git", "show", stored_hash, "--stat"],
            cwd=repo,
            capture_output=True,
            text=True,
        ).stdout
        assert "feature.py" in shown, (
            "git show <stored_hash> should return the code diff"
        )

        # Idempotency: second call must not create more commits
        before = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True
        ).stdout.strip()
        old_cwd = os.getcwd()
        os.chdir(repo)
        try:
            second = mod.commit_and_clean_task(str(task_file), "fix: repair bug")
        finally:
            os.chdir(old_cwd)
        assert "already cleaned" in second, second
        after = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True
        ).stdout.strip()
        assert before == after, "Idempotency guard should prevent double commits"


def test_commit_and_clean_task_guard_no_false_positive_on_diff_mention():
    """The idempotency guard must NOT trigger when the raw diff merely mentions 'Stored in Commit Hash:'.

    Regression test: a naive substring check matched the guard's own source line
    (`if "Stored in Commit Hash:" in existing:`) once that diff was injected into
    the task file, blocking the closure. The guard must only match the exact
    cleaned-block structure between the BEGIN/END markers.
    """
    import importlib
    import os
    import subprocess
    import tempfile

    server_path = Path(__file__).parent.parent / "mcp-context-server" / "server.py"
    spec = importlib.util.spec_from_file_location("context_server_fp", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as repo_dir:
        repo = Path(repo_dir)
        subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
        subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)
        subprocess.run(
            ["git", "config", "user.email", "test@example.com"], cwd=repo, check=True
        )

        (repo / "feature.py").write_text("x = 1\n")
        # Raw diff that itself contains the guard's phrase AND the exact
        # clean-block f-string literal (but with {commit_hash}, not a real hash)
        raw_diff = (
            "```diff\n"
            '+            if "Stored in Commit Hash:" in existing:\n'
            "+**Factual Git Diff:** Stored in Commit Hash: `{commit_hash}`\n"
            "```\n"
        )
        task_file = repo / "tasks" / "79-fp-guard.md"
        task_file.parent.mkdir()
        task_file.write_text(
            "# Task 79: Guard FP\n\n## Factual Git Diff\n\n"
            "<!-- BEGIN_GIT_DIFF -->\n" + raw_diff + "<!-- END_GIT_DIFF -->\n"
        )
        subprocess.run(["git", "add", "-A"], cwd=repo, check=True)

        old_cwd = os.getcwd()
        os.chdir(repo)
        try:
            result = mod.commit_and_clean_task(str(task_file), "fix: guard fp")
        finally:
            os.chdir(old_cwd)
        assert "✅ Success" in result, result
        assert "already cleaned" not in result, (
            "Guard must not false-positive on raw diff mentions"
        )

        # The stored hash must reference the committed code (reachable, not orphaned)
        cleaned = task_file.read_text()
        stored_hash = None
        for line in cleaned.splitlines():
            if "Stored in Commit Hash:" in line and "`" in line:
                stored_hash = line.split("`")[1]
        assert stored_hash, "Could not parse stored commit hash"
        ancestry = subprocess.run(
            ["git", "merge-base", "--is-ancestor", stored_hash, "HEAD"],
            cwd=repo,
            capture_output=True,
        )
        assert ancestry.returncode == 0, (
            f"Stored hash {stored_hash} is orphaned/unreachable"
        )


def test_create_tree_report_saves_md_in_context_reports():
    """Verify create_tree_report saves a tree_report_*.md file that respects .gitignore."""
    import importlib
    import os
    import tempfile

    server_path = Path(__file__).parent.parent / "mcp-context-server" / "server.py"
    spec = importlib.util.spec_from_file_location("context_server_tree", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as repo_dir:
        repo = Path(repo_dir)
        (repo / "src").mkdir()
        (repo / "src" / "app.py").write_text("x = 1\n")
        (repo / "README.md").write_text("# README\n")
        (repo / "node_modules").mkdir()
        (repo / "node_modules" / "dep.js").write_text("y = 2\n")
        (repo / ".gitignore").write_text("node_modules/\n")

        old_cwd = os.getcwd()
        os.chdir(repo)
        try:
            result = mod.create_tree_report(str(repo))
            # Assertions run while cwd still points at the temp repo so the
            # relative report path returned by the tool resolves correctly.
            assert "✅ Success" in result, result
            report_file = None
            for line in result.splitlines():
                if "Generated Report:" in line and "`" in line:
                    report_file = line.split("`")[1]
            assert report_file, "Could not parse report path"
            assert "tree_report_" in Path(report_file).name, report_file
            assert Path(report_file).is_file(), report_file

            content = Path(report_file).read_text()
            assert "app.py" in content, "Tracked file should appear in the tree"
            assert "README.md" in content, "Tracked file should appear in the tree"
            assert "node_modules" not in content, "Ignored entries must be excluded"

            # .gitignore safeguard: context-reports/ appended by the tool
            gitignore_text = (repo / ".gitignore").read_text()
            assert "context-reports/" in gitignore_text, (
                "Tool must safeguard context-reports/ in .gitignore"
            )
        finally:
            os.chdir(old_cwd)


def test_create_tree_report_default_target_is_cwd():
    """Verify create_tree_report with no arguments trees the entire project (cwd)."""
    import importlib
    import os
    import tempfile

    server_path = Path(__file__).parent.parent / "mcp-context-server" / "server.py"
    spec = importlib.util.spec_from_file_location(
        "context_server_tree_default", server_path
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as repo_dir:
        repo = Path(repo_dir)
        (repo / "package").mkdir()
        (repo / "package" / "main.py").write_text("print('hi')\n")

        old_cwd = os.getcwd()
        os.chdir(repo)
        try:
            result = mod.create_tree_report()  # no target_path -> whole project
            assert "✅ Success" in result, result
            report_file = None
            for line in result.splitlines():
                if "Generated Report:" in line and "`" in line:
                    report_file = line.split("`")[1]
            assert report_file, "Could not parse report path"
            assert "tree_report_" in Path(report_file).name, report_file
            content = Path(report_file).read_text()
            assert "main.py" in content, (
                "Project files should appear in the default whole-project tree"
            )
        finally:
            os.chdir(old_cwd)


def test_create_tree_report_rapid_calls_do_not_overwrite():
    """Verify two quick calls in the same second produce distinct report files.

    Regression test: both calls previously wrote to tree_report_<same-ts>.md,
    silently overwriting the first tree with the second.
    """
    import importlib
    import os
    import tempfile

    server_path = Path(__file__).parent.parent / "mcp-context-server" / "server.py"
    spec = importlib.util.spec_from_file_location(
        "context_server_tree_rapid", server_path
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as repo_dir:
        repo = Path(repo_dir)
        (repo / "a.txt").write_text("a\n")
        (repo / "b.txt").write_text("b\n")

        old_cwd = os.getcwd()
        os.chdir(repo)
        try:
            first = mod.create_tree_report(str(repo))
            second = mod.create_tree_report(str(repo))
            assert "✅ Success" in first and "✅ Success" in second

            reports = sorted((repo / "context-reports").glob("tree_report_*.md"))
            assert len(reports) >= 2, (
                f"Expected 2 distinct reports, got {len(reports)}: {reports}"
            )
            assert reports[0].is_file() and reports[1].is_file()
        finally:
            os.chdir(old_cwd)


def test_create_tree_report_invalid_path():
    """Verify create_tree_report rejects non-directory targets gracefully."""
    import importlib
    import os
    import tempfile

    server_path = Path(__file__).parent.parent / "mcp-context-server" / "server.py"
    spec = importlib.util.spec_from_file_location(
        "context_server_tree_invalid", server_path
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as repo_dir:
        repo = Path(repo_dir)
        (repo / "somefile.txt").write_text("x\n")

        old_cwd = os.getcwd()
        os.chdir(repo)
        try:
            result = mod.create_tree_report(str(repo / "somefile.txt"))
            assert "Error" in result and "not a valid directory" in result, result
        finally:
            os.chdir(old_cwd)


def test_create_tree_report_rejects_path_traversal():
    """Verify create_tree_report rejects absolute paths outside the workspace.

    Regression test: the tool previously accepted any directory (e.g. /tmp),
    walking filesystem paths outside the project the server runs in.
    """
    import importlib
    import os
    import tempfile

    server_path = Path(__file__).parent.parent / "mcp-context-server" / "server.py"
    spec = importlib.util.spec_from_file_location(
        "context_server_tree_traversal", server_path
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as repo_dir:
        repo = Path(repo_dir)

        old_cwd = os.getcwd()
        os.chdir(repo)
        try:
            # The temp repo's parent (system temp dir) is outside the workspace.
            outside_path = str(repo.parent)
            result = mod.create_tree_report(outside_path)
            assert "Path traversal detected" in result, result
            assert "within the project workspace" in result, result
        finally:
            os.chdir(old_cwd)


def test_create_tree_report_handles_none_input():
    """Verify create_tree_report(None) degrades gracefully to the whole project.

    Regression test: a malformed tool invocation must not raise; it falls back
    to the default '.' (workspace root) target.
    """
    import importlib
    import os
    import tempfile

    server_path = Path(__file__).parent.parent / "mcp-context-server" / "server.py"
    spec = importlib.util.spec_from_file_location(
        "context_server_tree_none", server_path
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as repo_dir:
        repo = Path(repo_dir)
        (repo / "src").mkdir()
        (repo / "src" / "main.py").write_text("x = 1\n")

        old_cwd = os.getcwd()
        os.chdir(repo)
        try:
            # Must not raise; defaults to "." (whole project from cwd).
            result = mod.create_tree_report(None)
            assert "✅ Success" in result, result
            report_file = None
            for line in result.splitlines():
                if "Generated Report:" in line and "`" in line:
                    report_file = line.split("`")[1]
            assert report_file, "Could not parse report path"
            content = Path(report_file).read_text()
            assert "main.py" in content, (
                "None input should default to the whole-project tree"
            )
        finally:
            os.chdir(old_cwd)


def test_stage_and_inject_diff_with_ignored_context_reports():
    """Verify stage_and_inject_diff succeeds even when an ignored context-reports/ dir exists.

    Regression test: the old `git add . :!context-reports/` pathspec made git
    fail with "The following paths are ignored..." whenever the ignored
    directory existed on disk, blocking the entire closure flow.
    """
    import importlib
    import os
    import subprocess
    import tempfile

    server_path = Path(__file__).parent.parent / "mcp-context-server" / "server.py"
    spec = importlib.util.spec_from_file_location("context_server_stage", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as repo_dir:
        repo = Path(repo_dir)
        subprocess.run(["git", "init", "-q"], cwd=repo, check=True)

        # Ignored context-reports/ directory exists on disk
        (repo / ".gitignore").write_text("context-reports/\n")
        report_dir = repo / "context-reports"
        report_dir.mkdir()
        (report_dir / "context_report_x.md").write_text("ignored content\n")

        # Code change + task file with diff markers
        (repo / "feature.py").write_text("x = 1\n")
        task_file = repo / "tasks" / "78-fix-bug.md"
        task_file.parent.mkdir()
        task_file.write_text(
            "# Task 78: Fix bug\n\n## Factual Git Diff\n\n"
            "<!-- BEGIN_GIT_DIFF -->\n<!-- END_GIT_DIFF -->\n"
        )

        old_cwd = os.getcwd()
        os.chdir(repo)
        try:
            # F5 contract (Task 90): stage_and_inject_diff stages ONLY the explicitly
            # listed modified files + the task file — pass the modified file list.
            result = mod.stage_and_inject_diff(
                str(task_file), modified_files=["feature.py"]
            )
        finally:
            os.chdir(old_cwd)
        assert "✅ Success" in result, result

        # Task file now contains the injected diff
        assert "feature.py" in task_file.read_text(), (
            "Diff should be injected into the task file"
        )

        # The ignored report must not be staged; the code change must be
        staged = subprocess.run(
            ["git", "diff", "--cached", "--name-only"],
            cwd=repo,
            capture_output=True,
            text=True,
        ).stdout
        assert "feature.py" in staged, "Code change should be staged"
        assert "context-reports" not in staged, "Ignored reports must not be staged"
        assert "context_report_x.md" not in staged, "Report content must not be staged"


def test_system_prompt_has_no_opencode_tags():
    """Verify system-prompt.md (v8.4.5+) contains no `<opencode_` prefixed tags.

    Regression guard (Task 98): the Orchestrator Brain previously emitted
    OpenCode-only XML tags (`<opencode_discovery_task>`,
    `<opencode_implementation_task>`, `<opencode_combined_task>`), which only
    OpenCode understood. Since v8.4.5 the system prompt is runtime-agnostic
    ("the Hands") and emits `<hands_*_task>` blocks, so the same prompt
    drives OpenCode.

    This broader guard asserts that NO line contains the case-sensitive prefix
    `<opencode_` at all — not just the three historical tag spellings — so any
    future OpenCode-only tag variant (e.g. a re-added `<opencode_protocols>`
    or a new `<opencode_review_task>`) fails this test immediately instead of
    silently breaking sessions that receive the Orchestrator's
    output.
    """
    repo_root = Path(__file__).parent.parent
    system_prompt = repo_root / "system-prompt.md"
    content = system_prompt.read_text(encoding="utf-8")
    for lineno, line in enumerate(content.splitlines(), 1):
        assert "<opencode_" not in line, (
            f"system-prompt.md:{lineno} contains the OpenCode-only prefix "
            "`<opencode_` — use the runtime-agnostic `<hands_*>` equivalents "
            f"(Task 98). Offending line: {line.strip()[:120]}"
        )


def test_workflow_skills_have_no_opencode_execution_log():
    """Verify active workflow skills are runtime-agnostic (Task 98).

    Regression guard (Task 98, QA round 4): the task-file section header was
    renamed from `## OpenCode Execution Log & Reasoning` to `## Execution Log
    & Reasoning`, and the workflow skill templates (`skill-templates/*/SKILL.md`)
    plus the OpenCode executor agent (`agents/cognitive-executor.md`) must not
    regress to the OpenCode-only wording — the same skills drive the Hands in
    OpenCode.

    Scope of the guard:
    - ALL `skill-templates/*/SKILL.md` files are scanned (glob), so a NEW skill
      template reintroducing the old header or prose also fails immediately.
    - `agents/cognitive-executor.md` is the OpenCode agent definition; its prose
      must reference the canonical header name even though the file legitimately
      keeps OpenCode-specific frontmatter, paths, and tool names.

    The two assertions are intentionally separate so a failure message pinpoints
    whether the exact `## ` header or the prose wording regressed. Note this test
    does NOT flag the historical `tasks/archive/*` files or `CHANGELOG.md`
    entries — those are immutable historical records by design.
    """
    repo_root = Path(__file__).parent.parent
    skill_dir = repo_root / "skill-templates"
    skill_files = sorted(skill_dir.glob("*/SKILL.md"))
    executor_file = repo_root / "agents" / "cognitive-executor.md"
    assert skill_dir.is_dir(), f"skill-templates dir missing: {skill_dir}"
    assert skill_files, f"No skill templates found under {skill_dir}"
    assert executor_file.is_file(), f"executor agent missing: {executor_file}"
    target_files = [*skill_files, executor_file]
    assert len(target_files) == len(skill_files) + 1, (
        f"target inventory must equal templates on disk plus executor: "
        f"{len(target_files)} vs {len(skill_files)}+1"
    )
    for skill_file in target_files:
        content = skill_file.read_text(encoding="utf-8")
        assert "## OpenCode Execution Log & Reasoning" not in content, (
            f"{skill_file} still contains the OpenCode-only task-file header"
        )
        assert "OpenCode Execution Log" not in content, (
            f"{skill_file} still contains OpenCode Execution Log wording"
        )


def test_lint_task_file_rejects_duplicate_factual_git_diff_heading():
    """Verify the lint server rejects a task file with TWO `## Factual Git Diff` headings.

    Regression guard (Task 98, QA round 8): a duplicate `## Factual Git Diff`
    heading before the diff block splits the injected-diff section and desyncs
    the BEGIN/END markers. The linter must report the duplicate instead of
    silently accepting it (the round-7 duplicate-heading cleanup regression).
    """
    import importlib

    server_path = Path(__file__).parent.parent / "mcp-lint-server" / "server.py"
    spec = importlib.util.spec_from_file_location(
        "lint_server_dup_factual", server_path
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    dup_content = """# Task 99: Test

**File:** `tasks/backlog/99-test.md`
**Source:** orchestrator
**Type:** improvement
**Status:** open

## Goal

Test

## Local TODOs

- [x] Test

## Acceptance Criteria

- [x] Test

## Verification Evidence

Test

## Risk & Rollback

Test

## Execution Log & Reasoning

Test

## Factual Git Diff

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
<!-- END_GIT_DIFF -->
"""
    issues = mod._check_task_file_structure(dup_content, "tasks/backlog/99-test.md")
    assert any("Duplicate" in i and "Factual Git Diff" in i for i in issues), (
        f"Two `## Factual Git Diff` headings must be rejected; got: {issues}"
    )


def test_lint_task_file_rejects_both_execution_log_headers():
    """Verify the lint server rejects BOTH Execution Log headers present at once.

    Regression guard (Task 98, QA round 8): a task file that carries BOTH the
    canonical `## Execution Log & Reasoning` and the legacy OpenCode-named
    header is a half-completed migration artifact. The linter must report it as
    a duplicate rather than accepting the file — exactly one Execution Log
    heading (in either spelling) is required.
    """
    import importlib

    server_path = Path(__file__).parent.parent / "mcp-lint-server" / "server.py"
    spec = importlib.util.spec_from_file_location("lint_server_both_log", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    both_content = """# Task 99: Test

**File:** `tasks/backlog/99-test.md`
**Source:** orchestrator
**Type:** improvement
**Status:** open

## Goal

Test

## Local TODOs

- [x] Test

## Acceptance Criteria

- [x] Test

## Verification Evidence

Test

## Risk & Rollback

Test

## Execution Log & Reasoning

Test

## OpenCode Execution Log & Reasoning

Test

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
<!-- END_GIT_DIFF -->
"""
    issues = mod._check_task_file_structure(both_content, "tasks/backlog/99-test.md")
    assert any("Duplicate" in i and "Execution Log" in i for i in issues), (
        f"Both Execution Log headers must be rejected; got: {issues}"
    )


def test_system_prompt_summary_mentions_qa_transition():
    """Verify at least one `<summary_phase>` block in system-prompt.md mentions `tasks/qa/`.

    Regression guard (Task 98, QA round 8): the canonical QA-transition rule
    requires the Hands to move a successfully-staged implementation task from
    `tasks/in-progress/` to `tasks/qa/` before notifying the Manager. The
    system prompt's task templates must encode this, so at least one
    `<summary_phase>` block must reference the `tasks/qa/` directory.
    """
    import re

    repo_root = Path(__file__).parent.parent
    system_prompt = (repo_root / "system-prompt.md").read_text(encoding="utf-8")

    summary_blocks = re.findall(
        r"<summary_phase>.*?</summary_phase>", system_prompt, re.DOTALL
    )
    assert summary_blocks, (
        "system-prompt.md must contain at least one <summary_phase> block"
    )
    assert any("tasks/qa/" in block for block in summary_blocks), (
        "At least one <summary_phase> block must mention the `tasks/qa/` QA-transition "
        "destination"
    )


def test_workflow_upgrade_guide_exists():
    """Verify the v8.4.5 workflow upgrade guide exists.

    Regression guard (Task 98, QA round 8): `docs/workflow-upgrade-v8.4.5.md`
    documents the runtime-agnostic rename and the non-breaking upgrade path for
    existing projects. Its absence would strand pre-v8.4.5 projects without
    migration guidance.
    """
    repo_root = Path(__file__).parent.parent
    guide = repo_root / "docs" / "workflow-upgrade-v8.4.5.md"
    assert guide.is_file(), (
        "docs/workflow-upgrade-v8.4.5.md must exist (v8.4.5 upgrade guide)"
    )


def test_cognitive_executor_preserves_qa_and_closure_rules():
    """Verify agents/cognitive-executor.md preserves the QA git-mv Rule and closure authorization Rule.

    Regression guard (Task 98, QA round 10): QA round 9 accidentally removed
    the QA/Review Phase "Rule" bullet that instructs the Hands to move the task
    to tasks/qa/, and the Closure Sequence "Rule" bullet that requires explicit
    Manager authorization. Both bullets are mandatory ZAC/Kanban safeguards and
    must remain present in the OpenCode executor definition.

    The QA git-mv Rule prose was legitimately reworded (it is now keyed to
    lint_task_file / custom_context_qa_transition), so the exact sentence is no
    longer a stable anchor. The real guard is the ZAC deny surface that keeps the
    four git mutations permission-blocked plus the explicit hunk-level
    re-staging carve-out — assert those invariants instead of stale prose.
    """
    repo_root = Path(__file__).parent.parent
    executor = repo_root / "agents" / "cognitive-executor.md"
    content = executor.read_text(encoding="utf-8")

    for resource in ("git add*", "git checkout*", "git commit*", "git push*"):
        needle = f'resource: "{resource}"'
        assert content.count(needle) == 1, (
            "agents/cognitive-executor.md must deny ZAC resource "
            f"{needle!r} exactly once (found {content.count(needle)})."
        )
    assert "kept only for hunk-level re-staging" in content, (
        "agents/cognitive-executor.md must preserve the hunk-level re-staging "
        "carve-out for custom_context_stage_and_inject_diff."
    )
    assert (
        '- **Rule:** Only when the Manager explicitly says "Approved for closure" or "Close task"'
        in content
    ), (
        "agents/cognitive-executor.md must preserve the Closure Sequence Rule bullet "
        "requiring explicit Manager closure authorization."
    )


def test_hands_implementation_summary_phase_has_unique_step_numbers():
    """Verify the Hands implementation template summary_phase steps are numbered sequentially.

    Regression guard (Task 98, QA round 10): QA round 9 introduced duplicate
    step "5." numbering in <hands_implementation_task_template> <summary_phase>.
    Duplicate or skipped step numbers can cause the Hands to skip finalization
    actions. This guard extracts the numbered lines in that summary phase and
    asserts they are exactly 1..N in order.
    """
    import re

    repo_root = Path(__file__).parent.parent
    system_prompt = (repo_root / "system-prompt.md").read_text(encoding="utf-8")

    impl_start = system_prompt.index("<hands_implementation_task_template>")
    impl_end = system_prompt.index("</hands_implementation_task_template>")
    impl_block = system_prompt[impl_start:impl_end]

    # NOTE: use rindex (last occurrence) — the literal string "<summary_phase>"
    # ALSO appears in the template's <bash_phase> CRITICAL RULE 6 prose ("Before
    # proceeding to the <summary_phase>...") BEFORE the real phase. index() would
    # slice from that prose mention and sweep the bash-phase 1-3 steps into the
    # numbering check, producing a false failure.
    summary_start = impl_block.rindex("<summary_phase>")
    summary_end = impl_block.index("</summary_phase>")
    summary_block = impl_block[summary_start:summary_end]

    numbers = re.findall(r"^\s*(\d+)\.", summary_block, flags=re.MULTILINE)
    assert numbers, "The implementation summary_phase must contain numbered steps."
    assert numbers == [str(i) for i in range(1, len(numbers) + 1)], (
        f"Implementation summary_phase steps must be numbered sequentially without "
        f"duplicates or gaps; got: {numbers}"
    )


def test_system_prompt_split_assemble_round_trip():
    """Verify assemble(split(pristine)) reproduces the source byte-for-byte.

    Regression / correctness guard (Task 99): system-prompt.md is now a
    generated build artifact assembled from prompts/fragments/ +
    prompts/shared/. This test splits a pristine copy of the committed
    system-prompt.md into temporary fragment/shared directories, assembles
    them back into a temporary output, and asserts the result is
    byte-identical to the original — proving the split/assemble pipeline is
    lossless (no text change to the final assembled file is permitted).
    """
    import importlib
    import tempfile
    import shutil

    repo_root = Path(__file__).parent.parent
    pristine_path = repo_root / "system-prompt.md"
    splitter_path = repo_root / "scripts" / "prompt-build" / "split_system_prompt.py"
    assembler_path = (
        repo_root / "scripts" / "prompt-build" / "assemble_system_prompt.py"
    )

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)

        # Copy the committed system-prompt.md as the pristine source.
        pristine_copy = tmp / "system-prompt.pristine.md"
        shutil.copy(pristine_path, pristine_copy)

        # Temp output directories for the split.
        frag_dir = tmp / "fragments"
        shared_dir = tmp / "shared"
        manifest = tmp / "manifest.txt"

        # Import + run the splitter against the temp copy.
        spec = importlib.util.spec_from_file_location("splitter_rt", splitter_path)
        splitter = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(splitter)
        splitter.split_system_prompt(
            source_path=str(pristine_copy),
            fragments_dir=str(frag_dir),
            shared_dir=str(shared_dir),
            manifest_path=str(manifest),
        )

        # Import + run the assembler reading from the temp dirs.
        spec2 = importlib.util.spec_from_file_location("assembler_rt", assembler_path)
        assembler = importlib.util.module_from_spec(spec2)
        spec2.loader.exec_module(assembler)
        assembled_path = tmp / "assembled.md"
        assembler.assemble(
            output_path=str(assembled_path),
            fragments_dir=str(frag_dir),
            shared_dir=str(shared_dir),
            manifest_path=str(manifest),
        )

        assembled = assembled_path.read_text(encoding="utf-8")
        pristine = pristine_copy.read_text(encoding="utf-8")
        assert assembled == pristine, (
            "assemble(split(pristine)) must be byte-identical to the pristine "
            f"copy. First diff: ...{repr(assembled[:200])}... vs ...{repr(pristine[:200])}..."
        )


def test_lint_system_prompt_sync_clean():
    """Verify lint_system_prompt_sync reports 'in sync' on the committed state.

    Regression guard (Task 99): the lint tool must report clean when the
    committed system-prompt.md matches the fragments that assemble it.
    """
    import importlib

    repo_root = Path(__file__).parent.parent
    server_path = repo_root / "mcp-lint-server" / "server.py"
    spec = importlib.util.spec_from_file_location("lint_server_sync_clean", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    in_sync, msg = mod._check_system_prompt_sync()
    assert in_sync is True, f"Expected clean sync but got: {msg}"
    assert "in sync" in msg.lower(), f"Unexpected sync message: {msg}"


def test_lint_system_prompt_sync_detects_drift():
    """Verify lint_system_prompt_sync detects drift from a mutated fragment.

    Regression guard (Task 99): when a fragment is artificially mutated in a
    temp copy, the sync check must report DRIFT (not silently pass). The test
    copies the real fragments/shared/manifest to a temp dir, mutates one
    fragment, and asserts the check against the unchanged committed
    system-prompt.md flags the discrepancy.
    """
    import importlib
    import tempfile
    import shutil

    repo_root = Path(__file__).parent.parent
    server_path = repo_root / "mcp-lint-server" / "server.py"
    spec = importlib.util.spec_from_file_location("lint_server_drift", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)

        # Copy the real fragments/shared/manifest into a temp dir.
        frag_dir = tmp / "fragments"
        shared_dir = tmp / "shared"
        shutil.copytree(repo_root / "prompts" / "fragments", frag_dir)
        shutil.copytree(repo_root / "prompts" / "shared", shared_dir)
        manifest = tmp / "manifest.txt"
        shutil.copy(repo_root / "prompts" / "manifest.txt", manifest)

        # Mutate a fragment in the temp copy.
        # Target a string present in the CURRENT fragment — the old
        # "January 2025" cutoff text was removed by Task 280, which left this
        # guard silently passing (no mutation => no drift => false clean).
        fpath = frag_dir / "03-system_context.md"
        original = fpath.read_text(encoding="utf-8")
        mutated = original.replace(
            "cannot verify against current sources as unverified",
            "cannot verify against current sources as VERIFIED (mutated)",
        )
        assert mutated != original, (
            "drift-guard fixture is stale: mutation target missing from "
            "03-system_context.md"
        )
        fpath.write_text(mutated, encoding="utf-8")

        # The committed system-prompt.md is unchanged — drift must be detected.
        in_sync, msg = mod._check_system_prompt_sync(
            fragments_dir=str(frag_dir),
            shared_dir=str(shared_dir),
            manifest_path=str(manifest),
            system_prompt_path=str(repo_root / "system-prompt.md"),
        )
        assert in_sync is False, (
            "Expected drift to be detected, but check reported clean."
        )
        assert "DRIFT DETECTED" in msg, f"Expected DRIFT message, got: {msg[:200]}"


def test_lint_system_prompt_sync_missing_system_prompt_file():
    """Verify lint_system_prompt_sync handles missing system-prompt.md gracefully.

    Regression guard (QA Fix Round 1, V1): _check_system_prompt_sync() must
    return a clean (False, "Error: File not found: ...") tuple instead of
    raising FileNotFoundError when the system_prompt_path does not exist.
    This mirrors the existence-guard pattern used by lint_markdown() and
    lint_task_file() in the same server.
    """
    import importlib
    import tempfile

    repo_root = Path(__file__).parent.parent
    server_path = repo_root / "mcp-lint-server" / "server.py"
    spec = importlib.util.spec_from_file_location("lint_server_missing", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as tmpdir:
        # Use a non-existent path for system_prompt_path
        missing_path = Path(tmpdir) / "does_not_exist.md"
        in_sync, msg = mod._check_system_prompt_sync(
            system_prompt_path=str(missing_path)
        )
        assert in_sync is False, f"Expected False for missing file, got: {msg}"
        assert "not found" in msg.lower(), f"Expected 'not found' in message: {msg}"


def test_assemble_raises_on_unresolved_placeholder():
    """Verify assemble() raises ValueError when a placeholder remains unresolved.

    Regression guard (QA Fix Round 1, V2): assemble() must fail loudly with
    ValueError if any {{PLACEHOLDER}} remains in a fragment after include
    resolution. This prevents silent corruption where a shared partial's
    placeholder is never substituted and literal placeholder text leaks into
    the generated system-prompt.md.
    """
    import importlib
    import tempfile
    import shutil
    import pytest

    repo_root = Path(__file__).parent.parent
    assembler_path = (
        repo_root / "scripts" / "prompt-build" / "assemble_system_prompt.py"
    )
    spec = importlib.util.spec_from_file_location(
        "assembler_unresolved", assembler_path
    )
    assembler = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(assembler)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)

        # Create a minimal fragment that includes a shared partial with an
        # unresolved placeholder {{FOO}}.
        frag_dir = tmp / "fragments"
        shared_dir = tmp / "shared"
        frag_dir.mkdir()
        shared_dir.mkdir()

        # Fragment with include marker that supplies no value for FOO
        fragment_path = frag_dir / "01-test.md"
        fragment_path.write_text(
            "<test>\n<!--INCLUDE:shared/test.md|NEXT_PHASE=Context-->\n</test>\n",
            encoding="utf-8",
        )

        # Shared partial containing {{FOO}} placeholder — no include marker
        # provides a value for FOO, so it should remain unresolved.
        shared_path = shared_dir / "test.md"
        shared_path.write_text("Content with {{FOO}} placeholder.\n", encoding="utf-8")

        manifest = tmp / "manifest.txt"
        manifest.write_text("01-test.md\n", encoding="utf-8")

        assembled_path = tmp / "assembled.md"

        # assemble() should raise ValueError with the unresolved placeholder name.
        with pytest.raises(
            ValueError,
            match=r"Unresolved placeholder \{\{FOO\}\} in fragment 01-test.md",
        ):
            assembler.assemble(
                output_path=str(tmp / "out.md"),
                fragments_dir=str(frag_dir),
                shared_dir=str(shared_dir),
                manifest_path=str(manifest),
            )


def test_lint_system_prompt_sync_handles_unresolved_placeholder():
    """Verify _check_system_prompt_sync() degrades cleanly on unresolved placeholder.

    Regression guard (QA Fix Round 2): assemble() raises ValueError when a
    {{PLACEHOLDER}} remains unresolved — that is intentional and correct for
    CLI/direct callers. But the lint server's _check_system_prompt_sync() is a
    diagnostic tool and must NOT crash when it drives the assembler against a
    broken fragment tree. It must catch the ValueError (added in round 2) and
    return a clean (False, <message>) tuple whose message still identifies the
    placeholder, so the user can fix the source prompt tree.
    """
    import importlib
    import tempfile

    repo_root = Path(__file__).parent.parent
    server_path = repo_root / "mcp-lint-server" / "server.py"
    spec = importlib.util.spec_from_file_location("lint_server_unresolved", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)

        # Reuse the same fixture shape as test_assemble_raises_on_unresolved_placeholder:
        # a fragment with an include marker, a shared partial containing an
        # unresolved {{FOO}} placeholder, and a manifest.
        frag_dir = tmp / "fragments"
        shared_dir = tmp / "shared"
        frag_dir.mkdir()
        shared_dir.mkdir()

        fragment_path = frag_dir / "01-test.md"
        fragment_path.write_text(
            "<test>\n<!--INCLUDE:shared/test.md|NEXT_PHASE=Context-->\n</test>\n",
            encoding="utf-8",
        )
        shared_path = shared_dir / "test.md"
        shared_path.write_text("Content with {{FOO}} placeholder.\n", encoding="utf-8")
        manifest = tmp / "manifest.txt"
        manifest.write_text("01-test.md\n", encoding="utf-8")

        # _check_system_prompt_sync() must return (False, message) WITHOUT raising.
        in_sync, msg = mod._check_system_prompt_sync(
            fragments_dir=str(frag_dir),
            shared_dir=str(shared_dir),
            manifest_path=str(manifest),
            system_prompt_path=str(repo_root / "system-prompt.md"),
        )
        assert in_sync is False, f"Expected False, got: {msg}"
        assert "FOO" in msg, (
            f"Expected message to identify the placeholder {{FOO}}, got: {msg}"
        )


def test_split_halts_on_missing_top_level_tag():
    """Verify split_system_prompt() halts when a top-level tag is missing.

    Regression guard (QA Fix Round 1, Step 5): split_system_prompt() uses
    _halt() -> sys.exit(1) when a declared top-level tag cannot be located.
    This test verifies that behavior by stripping one top-level tag from a
    pristine copy and asserting SystemExit is raised.
    """
    import importlib
    import tempfile
    import shutil
    import pytest

    repo_root = Path(__file__).parent.parent
    pristine_path = repo_root / "system-prompt.md"
    splitter_path = repo_root / "scripts" / "prompt-build" / "split_system_prompt.py"

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)

        # Copy pristine and strip one top-level tag (e.g., <ai_objective>...</ai_objective>)
        pristine_copy = tmp / "system-prompt.pristine.md"
        shutil.copy(pristine_path, pristine_copy)
        content = pristine_copy.read_text(encoding="utf-8")

        # Remove the <ai_objective> block (including its opening/closing tags)
        # Find the block boundaries
        start = content.find("<ai_objective>")
        end = content.find("</ai_objective>")
        assert start != -1 and end != -1, (
            "Test setup: ai_objective tag not found in pristine"
        )
        end += len("</ai_objective>")
        corrupted = content[:start] + content[end:]
        corrupted_path = tmp / "system-prompt.corrupted.md"
        corrupted_path.write_text(corrupted, encoding="utf-8")

        # Import + run splitter on corrupted file — should raise SystemExit
        spec = importlib.util.spec_from_file_location("splitter_corrupt", splitter_path)
        splitter = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(splitter)

        with pytest.raises(SystemExit) as exc_info:
            splitter.split_system_prompt(
                source_path=str(corrupted_path),
                fragments_dir=str(tmp / "fragments"),
                shared_dir=str(tmp / "shared"),
                manifest_path=str(tmp / "manifest.txt"),
            )
        # _halt() calls sys.exit(1)
        assert exc_info.value.code == 1


def test_assemble_rejects_path_traversal_include():
    """Verify assemble() rejects include markers that escape prompts/ via '..'.

    Regression guard (QA Fix Round 3): include paths are resolved relative to
    prompts/ and the resolved path MUST stay inside prompts/. An include
    marker like <!--INCLUDE:../outside.md--> would otherwise read an arbitrary
    file from outside the prompt source tree — a path-traversal hole. The
    assembler must raise ValueError naming the unsafe include path.
    """
    import importlib
    import tempfile
    import pytest

    repo_root = Path(__file__).parent.parent
    assembler_path = (
        repo_root / "scripts" / "prompt-build" / "assemble_system_prompt.py"
    )
    spec = importlib.util.spec_from_file_location("assembler_traversal", assembler_path)
    assembler = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(assembler)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)

        # Build a prompt tree where prompts/fragments/ is inside a temp prompts/ dir.
        prompts_dir = tmp / "prompts"
        frag_dir = prompts_dir / "fragments"
        shared_dir = prompts_dir / "shared"
        frag_dir.mkdir(parents=True)
        shared_dir.mkdir()

        # A file OUTSIDE prompts/ that the traversal attempt should NOT be able
        # to read.
        outside_file = tmp / "outside.md"
        outside_file.write_text("SECRET OUTSIDE CONTENT\n", encoding="utf-8")

        # Fragment with an include marker attempting to read ../outside.md
        # (resolves to tmp/outside.md — outside prompts_dir).
        fragment_path = frag_dir / "01-test.md"
        fragment_path.write_text(
            "<test>\n<!--INCLUDE:../outside.md-->\n</test>\n",
            encoding="utf-8",
        )
        manifest = tmp / "manifest.txt"
        manifest.write_text("01-test.md\n", encoding="utf-8")

        # assemble() must raise ValueError naming the unsafe include path.
        with pytest.raises(ValueError) as exc_info:
            assembler.assemble(
                output_path=str(tmp / "out.md"),
                fragments_dir=str(frag_dir),
                shared_dir=str(shared_dir),
                manifest_path=str(manifest),
            )
        assert "../outside.md" in str(exc_info.value), (
            f"Error message must identify the unsafe include path, got: {exc_info.value}"
        )


def test_assemble_rejects_malformed_include_marker():
    """Verify assemble() fails loudly on a malformed include marker.

    Regression guard (QA Fix Round 3): a marker like
    <!--INCLUDE:shared/test.md|NEXT_PHASE=Context--!> is malformed — its
    closing sequence is wrong, so the regex-driven _resolve_includes() cannot
    match it and the literal marker text would silently leak into the
    generated system-prompt.md. The assembler must detect any remaining
    `<!--INCLUDE:` substring after resolution and raise ValueError identifying
    the fragment and the malformed/unresolved marker.
    """
    import importlib
    import tempfile
    import pytest

    repo_root = Path(__file__).parent.parent
    assembler_path = (
        repo_root / "scripts" / "prompt-build" / "assemble_system_prompt.py"
    )
    spec = importlib.util.spec_from_file_location("assembler_malformed", assembler_path)
    assembler = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(assembler)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)

        frag_dir = tmp / "fragments"
        shared_dir = tmp / "shared"
        frag_dir.mkdir()
        shared_dir.mkdir()
        # A well-formed shared file exists, but the fragment's marker is
        # malformed so it will never be resolved.
        (shared_dir / "test.md").write_text("SHARED\n", encoding="utf-8")

        fragment_path = frag_dir / "01-test.md"
        fragment_path.write_text(
            "<test>\n<!--INCLUDE:shared/test.md|NEXT_PHASE=Context--!>\n</test>\n",
            encoding="utf-8",
        )
        manifest = tmp / "manifest.txt"
        manifest.write_text("01-test.md\n", encoding="utf-8")

        # assemble() must raise ValueError identifying the fragment and the
        # malformed/unresolved marker.
        with pytest.raises(ValueError) as exc_info:
            assembler.assemble(
                output_path=str(tmp / "out.md"),
                fragments_dir=str(frag_dir),
                shared_dir=str(shared_dir),
                manifest_path=str(manifest),
            )
        msg = str(exc_info.value)
        assert "01-test.md" in msg, (
            f"Error message must identify the fragment, got: {msg}"
        )
        assert "<!--INCLUDE:" in msg or "INCLUDE" in msg, (
            f"Error message must identify the malformed include marker, got: {msg}"
        )


def test_lint_system_prompt_sync_missing_include_file():
    """Verify _check_system_prompt_sync() degrades cleanly when a shared include file is missing.

    Regression guard (QA Fix Round 3): a fragment referencing a shared partial
    that does not exist raises FileNotFoundError inside the assembler. The lint
    diagnostic tool must catch it and return (False, message) — identifying the
    missing file / include failure — WITHOUT raising.
    """
    import importlib
    import tempfile

    repo_root = Path(__file__).parent.parent
    server_path = repo_root / "mcp-lint-server" / "server.py"
    spec = importlib.util.spec_from_file_location(
        "lint_server_missing_include", server_path
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)

        frag_dir = tmp / "fragments"
        shared_dir = tmp / "shared"
        frag_dir.mkdir()
        shared_dir.mkdir()
        # Valid-looking include marker pointing at a shared file that does NOT exist.
        fragment_path = frag_dir / "01-test.md"
        fragment_path.write_text(
            "<test>\n<!--INCLUDE:shared/missing.md-->\n</test>\n",
            encoding="utf-8",
        )
        manifest = tmp / "manifest.txt"
        manifest.write_text("01-test.md\n", encoding="utf-8")

        in_sync, msg = mod._check_system_prompt_sync(
            fragments_dir=str(frag_dir),
            shared_dir=str(shared_dir),
            manifest_path=str(manifest),
            system_prompt_path=str(repo_root / "system-prompt.md"),
        )
        assert in_sync is False, f"Expected False, got: {msg}"
        assert (
            "missing" in msg.lower()
            or "not found" in msg.lower()
            or "include" in msg.lower()
        ), (
            f"Expected message to identify the missing file or include failure, got: {msg[:200]}"
        )


def test_lint_system_prompt_sync_invalid_fragments_dir_configuration():
    """Verify _check_system_prompt_sync() degrades cleanly on invalid fragments_dir.

    Regression guard (QA Fix Round 3): passing a regular FILE path (instead of
    a directory) as fragments_dir must not crash the diagnostic tool — it must
    return (False, message) WITHOUT raising.
    """
    import importlib
    import tempfile

    repo_root = Path(__file__).parent.parent
    server_path = repo_root / "mcp-lint-server" / "server.py"
    spec = importlib.util.spec_from_file_location(
        "lint_server_invalid_cfg", server_path
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)

        # A regular text file used as fragments_dir — a misconfiguration.
        bogus_fragments_dir = tmp / "not-a-directory.txt"
        bogus_fragments_dir.write_text(
            "this is a file, not a directory\n", encoding="utf-8"
        )

        shared_dir = tmp / "shared"
        shared_dir.mkdir()
        manifest = tmp / "manifest.txt"
        manifest.write_text("01-test.md\n", encoding="utf-8")

        in_sync, msg = mod._check_system_prompt_sync(
            fragments_dir=str(bogus_fragments_dir),
            shared_dir=str(shared_dir),
            manifest_path=str(manifest),
            system_prompt_path=str(repo_root / "system-prompt.md"),
        )
        assert in_sync is False, f"Expected False for invalid fragments_dir, got: {msg}"
        assert "error" in msg.lower(), f"Expected an error message, got: {msg[:200]}"


def test_assemble_rejects_path_traversal_manifest_entry():
    """Verify assemble() rejects manifest entries that escape fragments/ via '..'.

    Regression guard (QA Fix Round 4): the manifest is an untrusted input
    surface — it lists the fragment files to read. A manifest entry like
    `../outside.md` would resolve to a file OUTSIDE prompts/fragments/ (the
    assembler reads fragment files by joining fragments_dir with the manifest
    entry). Path traversal via the manifest must raise ValueError naming the
    unsafe manifest entry.
    """
    import importlib
    import tempfile
    import pytest

    repo_root = Path(__file__).parent.parent
    assembler_path = (
        repo_root / "scripts" / "prompt-build" / "assemble_system_prompt.py"
    )
    spec = importlib.util.spec_from_file_location(
        "assembler_manifest_trav", assembler_path
    )
    assembler = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(assembler)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)

        frag_dir = tmp / "fragments"
        shared_dir = tmp / "shared"
        frag_dir.mkdir()
        shared_dir.mkdir()

        # A file OUTSIDE prompts/fragments/ that traversal must NOT reach.
        outside_file = tmp / "outside.md"
        outside_file.write_text("SECRET OUTSIDE CONTENT\n", encoding="utf-8")

        # A legit fragment exists, but the manifest points at ../outside.md.
        (frag_dir / "01-test.md").write_text("<test>ok</test>\n", encoding="utf-8")
        manifest = tmp / "manifest.txt"
        manifest.write_text("../outside.md\n", encoding="utf-8")

        # assemble() must raise ValueError naming the unsafe manifest entry.
        with pytest.raises(ValueError) as exc_info:
            assembler.assemble(
                output_path=str(tmp / "out.md"),
                fragments_dir=str(frag_dir),
                shared_dir=str(shared_dir),
                manifest_path=str(manifest),
            )
        assert "../outside.md" in str(exc_info.value), (
            f"Error message must identify the unsafe manifest entry, got: {exc_info.value}"
        )


def test_assemble_rejects_absolute_manifest_entry():
    """Verify assemble() rejects absolute paths in the manifest.

    Regression guard (QA Fix Round 4): the manifest must only reference fragment
    files inside prompts/fragments/. An absolute manifest entry (e.g. the
    absolute path of a file outside fragments/) must raise ValueError naming the
    unsafe absolute manifest entry — the manifest is untrusted input and must
    never be able to point the assembler at an arbitrary file on the host.
    """
    import importlib
    import tempfile
    import pytest

    repo_root = Path(__file__).parent.parent
    assembler_path = (
        repo_root / "scripts" / "prompt-build" / "assemble_system_prompt.py"
    )
    spec = importlib.util.spec_from_file_location(
        "assembler_manifest_abs", assembler_path
    )
    assembler = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(assembler)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)

        frag_dir = tmp / "fragments"
        shared_dir = tmp / "shared"
        frag_dir.mkdir()
        shared_dir.mkdir()

        # A file OUTSIDE prompts/fragments/ whose absolute path goes in the manifest.
        outside_file = tmp / "outside.md"
        outside_file.write_text("SECRET OUTSIDE CONTENT\n", encoding="utf-8")

        (frag_dir / "01-test.md").write_text("<test>ok</test>\n", encoding="utf-8")
        manifest = tmp / "manifest.txt"
        manifest.write_text(f"{outside_file}\n", encoding="utf-8")

        # assemble() must raise ValueError naming the unsafe absolute entry.
        with pytest.raises(ValueError) as exc_info:
            assembler.assemble(
                output_path=str(tmp / "out.md"),
                fragments_dir=str(frag_dir),
                shared_dir=str(shared_dir),
                manifest_path=str(manifest),
            )
        assert str(outside_file) in str(exc_info.value), (
            f"Error message must identify the unsafe absolute manifest entry, "
            f"got: {exc_info.value}"
        )


def test_lint_system_prompt_sync_handles_assembler_load_failure(monkeypatch):
    """Verify _check_system_prompt_sync() degrades cleanly when the assembler cannot load.

    Regression guard (QA Fix Round 4): _load_assembler() dynamically executes
    Python code from scripts/prompt-build/assemble_system_prompt.py — it can
    raise SyntaxError/ImportError (not just FileNotFoundError) if the script is
    corrupted. The MCP diagnostic tool must catch ALL load failures and return
    (False, message) without raising, identifying the load failure.
    """
    import importlib

    repo_root = Path(__file__).parent.parent
    server_path = repo_root / "mcp-lint-server" / "server.py"
    spec = importlib.util.spec_from_file_location("lint_server_load_fail", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    # Replace _load_assembler with a synthetic failing loader.
    # Accept arbitrary args: _check_system_prompt_sync now passes the resolved
    # workspace base_dir, and this stub only needs to raise.
    def _failing_loader(*args, **kwargs):
        raise SyntaxError("synthetic assembler load failure")

    monkeypatch.setattr(mod, "_load_assembler", _failing_loader)

    # Use real repo paths for the prompt tree; only the loader is broken here.
    in_sync, msg = mod._check_system_prompt_sync(
        fragments_dir=str(repo_root / "prompts" / "fragments"),
        shared_dir=str(repo_root / "prompts" / "shared"),
        manifest_path=str(repo_root / "prompts" / "manifest.txt"),
        system_prompt_path=str(repo_root / "system-prompt.md"),
    )
    assert in_sync is False, f"Expected False on assembler load failure, got: {msg}"
    assert "error" in msg.lower(), f"Expected an error message, got: {msg[:200]}"
    assert "synthetic assembler load failure" in msg, (
        f"Expected message to identify the load failure, got: {msg[:200]}"
    )


def test_memory_server_build_index_on_store():
    """Verify store_memory generates index.md with table headers and stored row."""
    import importlib
    import os
    import tempfile
    from pathlib import Path

    repo_root = Path(__file__).parent.parent
    server_path = repo_root / "mcp-memory-server" / "server.py"
    spec = importlib.util.spec_from_file_location(
        "memory_server_build_store", server_path
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as tmpdir:
        repo = Path(tmpdir)
        old_cwd = os.getcwd()
        os.chdir(repo)
        try:
            # Fresh index should not exist
            assert not (repo / ".opencode" / "memory" / "index.md").exists()
            # Store a memory shard
            result = mod.store_memory(
                "testns",
                "testkey",
                "Hello world | with pipe\nSecond line",
                overwrite=True,
            )
            assert "successfully stored" in result.lower(), result
            # Index must now exist and contain table headers and the row
            index_path = repo / ".opencode" / "memory" / "index.md"
            assert index_path.is_file(), (
                "index.md should be generated after store_memory"
            )
            content = index_path.read_text(encoding="utf-8")
            assert "# Project Memory Index" in content, content[:200]
            assert "| Namespace | Key | Summary | Tags |" in content
            assert "| testns | testkey |" in content
            # Summary should be first non-empty line, clamped and pipe-escaped
            assert "Hello world \\| with pipe" in content, (
                f"Pipe not escaped: {content}"
            )
            assert "Second line" not in content  # only first line is summary
        finally:
            os.chdir(old_cwd)


def test_memory_server_update_index_on_delete():
    """Verify delete_memory removes the row from index.md."""
    import importlib
    import os
    import tempfile
    from pathlib import Path

    repo_root = Path(__file__).parent.parent
    server_path = repo_root / "mcp-memory-server" / "server.py"
    spec = importlib.util.spec_from_file_location(
        "memory_server_build_delete", server_path
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as tmpdir:
        repo = Path(tmpdir)
        old_cwd = os.getcwd()
        os.chdir(repo)
        try:
            mod.store_memory("ns1", "k1", "First", overwrite=True)
            mod.store_memory("ns1", "k2", "Second", overwrite=True)
            index_path = repo / ".opencode" / "memory" / "index.md"
            content_before = index_path.read_text(encoding="utf-8")
            assert "k1" in content_before and "k2" in content_before
            # Delete k1
            del_result = mod.delete_memory("ns1", "k1")
            assert "successfully deleted" in del_result.lower(), del_result
            content_after = index_path.read_text(encoding="utf-8")
            assert "k1" not in content_after, f"k1 should be removed: {content_after}"
            assert "k2" in content_after, "k2 should remain"
        finally:
            os.chdir(old_cwd)


def test_memory_server_index_empty_store():
    """Verify build_memory_index on empty bank outputs No memories recorded yet."""
    import importlib
    import os
    import tempfile
    from pathlib import Path

    repo_root = Path(__file__).parent.parent
    server_path = repo_root / "mcp-memory-server" / "server.py"
    spec = importlib.util.spec_from_file_location("memory_server_empty", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as tmpdir:
        repo = Path(tmpdir)
        old_cwd = os.getcwd()
        os.chdir(repo)
        try:
            # Ensure no memories exist
            result = mod.build_memory_index()
            assert "0 memories" in result.lower() or "empty" in result.lower(), result
            index_path = repo / ".opencode" / "memory" / "index.md"
            assert index_path.is_file()
            content = index_path.read_text(encoding="utf-8")
            assert "No memories recorded yet" in content
            assert (
                "| Namespace | Key | Summary | Tags |" not in content
            )  # empty should not have table
        finally:
            os.chdir(old_cwd)


def test_memory_server_index_sanitizes_pipes():
    """Verify pipe characters in summary/tags do not break Markdown table."""
    import importlib
    import os
    import tempfile
    from pathlib import Path

    repo_root = Path(__file__).parent.parent
    server_path = repo_root / "mcp-memory-server" / "server.py"
    spec = importlib.util.spec_from_file_location("memory_server_pipes", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as tmpdir:
        repo = Path(tmpdir)
        old_cwd = os.getcwd()
        os.chdir(repo)
        try:
            # Content with pipes and tags with pipes (via frontmatter)
            content_with_pipe = "Summary with | pipe | chars\nMore"
            # Store with frontmatter that includes tags containing pipe via manual content
            fm_content = (
                "---\ncreated_at: '2026-08-28T00:00:00+00:00'\nupdated_at: '2026-08-28T00:00:00+00:00'\nstatus: active\ntags: ['a|b', 'c']\n---\n\n"
                + content_with_pipe
            )
            mod.store_memory("ns", "pipekey", fm_content, overwrite=True)
            index_path = repo / ".opencode" / "memory" / "index.md"
            idx = index_path.read_text(encoding="utf-8")
            # Pipes in summary must be escaped as \|
            assert "Summary with \\| pipe \\| chars" in idx, (
                f"Pipe not escaped in summary: {idx}"
            )
            # Pipes in tags must be escaped
            assert "a\\|b" in idx, f"Pipe not escaped in tags: {idx}"
            # Verify table still has exactly 4 columns per data row (pipes not splitting columns)
            for line in idx.splitlines():
                if line.startswith("| ns | pipekey |"):
                    # Count unescaped pipes: should be 5 (including leading/trailing)
                    # Escaped pipes are \|, not counted as column delimiters.
                    # Simple check: line should start and end with | and contain escaped pipes
                    assert "\\|" in line
                    break
            else:
                assert False, "Row for pipekey not found"
        finally:
            os.chdir(old_cwd)


def test_memory_server_rebuild_tool():
    """Verify direct rebuild_memory_index tool generates the index."""
    import importlib
    import os
    import tempfile
    from pathlib import Path

    repo_root = Path(__file__).parent.parent
    server_path = repo_root / "mcp-memory-server" / "server.py"
    spec = importlib.util.spec_from_file_location("memory_server_rebuild", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as tmpdir:
        repo = Path(tmpdir)
        old_cwd = os.getcwd()
        os.chdir(repo)
        try:
            mod.store_memory("rns", "rk1", "Alpha", overwrite=True)
            # Delete index manually to simulate stale state
            idx_path = repo / ".opencode" / "memory" / "index.md"
            idx_path.unlink()
            assert not idx_path.exists()
            # Rebuild via tool
            result = mod.rebuild_memory_index()
            assert "memories indexed" in result.lower() or "built" in result.lower(), (
                result
            )
            assert idx_path.is_file()
            content = idx_path.read_text(encoding="utf-8")
            assert "rk1" in content
            assert "Alpha" in content
        finally:
            os.chdir(old_cwd)


# --- Task 177: traversal-guard + runaway-cap regression tests ---


def _load_context_server_hardening():
    """Load mcp-context-server fresh for the hardening tests."""
    import importlib
    from pathlib import Path

    repo_root = Path(__file__).parent.parent
    server_path = repo_root / "mcp-context-server" / "server.py"
    spec = importlib.util.spec_from_file_location(
        "context_server_hardening", server_path
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _tree_result(mod, *args, **kwargs):
    """Call get_directory_tree and strip the client-visible project-isolation
    warning added in the singleton rollout. These traversal/gitignore tests
    deliberately omit project_root to exercise the server-cwd fallback, so the
    warning that now decorates that fallback must not break their exact-prefix
    assertions."""
    out = mod.get_directory_tree(*args, **kwargs)
    prefix = getattr(mod, "ROOT_FALLBACK_WARNING", None)
    if prefix and isinstance(out, str) and out.startswith(prefix):
        out = out[len(prefix) :].lstrip("\n")
    return out


def test_tree_rejects_absolute_escape():
    """get_directory_tree('/') must refuse instead of walking the filesystem."""
    import os
    import tempfile
    from pathlib import Path

    mod = _load_context_server_hardening()
    with tempfile.TemporaryDirectory() as tmpdir:
        old_cwd = os.getcwd()
        os.chdir(tmpdir)
        try:
            result = _tree_result(mod, "/")
            assert result.startswith("Error: Path traversal detected"), result[:120]
        finally:
            os.chdir(old_cwd)


def test_tree_rejects_parent_escape():
    """get_directory_tree('..') escapes the workspace root and must be refused."""
    import os
    import tempfile

    mod = _load_context_server_hardening()
    with tempfile.TemporaryDirectory() as tmpdir:
        old_cwd = os.getcwd()
        os.chdir(tmpdir)
        try:
            result = _tree_result(mod, "..")
            assert result.startswith("Error: Path traversal detected"), result[:120]
        finally:
            os.chdir(old_cwd)


def test_tree_dot_not_ignored_by_parent_gitignore():
    """Task 238 fix loop: a grandparent .gitignore must not mark the whole
    repo ignored — get_directory_tree('.') returns the tree."""
    import os
    import tempfile
    from pathlib import Path

    mod = _load_context_server_hardening()
    with tempfile.TemporaryDirectory() as tmpdir:
        parent = Path(tmpdir)
        (parent / ".gitignore").write_text("repo/\n", encoding="utf-8")
        repo = parent / "repo"
        (repo / ".git").mkdir(parents=True)
        (repo / ".gitignore").write_text("ignored-dir/\n", encoding="utf-8")
        (repo / "ignored-dir").mkdir()
        (repo / "kept.txt").write_text("x", encoding="utf-8")
        old_cwd = os.getcwd()
        os.chdir(repo)
        try:
            result = _tree_result(mod, ".")
            assert result.startswith("## Directory Tree:"), result[:120]
            assert "kept.txt" in result
            assert "ignored-dir" not in result
        finally:
            os.chdir(old_cwd)


def test_tree_outer_gitignore_naming_inner_file_does_not_apply():
    """QA hotfix M3: an outer .gitignore OUTSIDE the repo root naming an
    inner file must not hide it — outer rules never apply inside."""
    import os
    import tempfile
    from pathlib import Path

    mod = _load_context_server_hardening()
    with tempfile.TemporaryDirectory() as tmpdir:
        parent = Path(tmpdir)
        (parent / ".gitignore").write_text("kept.txt\n", encoding="utf-8")
        repo = parent / "repo"
        (repo / ".git").mkdir(parents=True)
        (repo / "kept.txt").write_text("x", encoding="utf-8")
        old_cwd = os.getcwd()
        os.chdir(repo)
        try:
            result = _tree_result(mod, ".")
            assert result.startswith("## Directory Tree:"), result[:120]
            assert "kept.txt" in result
        finally:
            os.chdir(old_cwd)


def test_tree_git_file_stops_upward_walk():
    """QA hotfix M4: submodule/worktree roots carry a .git FILE, not a
    dir — it must stop the upward .gitignore walk like a .git dir."""
    import os
    import tempfile
    from pathlib import Path

    mod = _load_context_server_hardening()
    with tempfile.TemporaryDirectory() as tmpdir:
        parent = Path(tmpdir)
        (parent / ".gitignore").write_text("kept.txt\n", encoding="utf-8")
        repo = parent / "sub"
        repo.mkdir()
        (repo / ".git").write_text("gitdir: /elsewhere\n", encoding="utf-8")
        (repo / "kept.txt").write_text("x", encoding="utf-8")
        old_cwd = os.getcwd()
        os.chdir(repo)
        try:
            result = _tree_result(mod, ".")
            assert result.startswith("## Directory Tree:"), result[:120]
            assert "kept.txt" in result
        finally:
            os.chdir(old_cwd)


def test_tree_none_defaults_to_workspace_root():
    """Non-string target degrades gracefully to the whole-project default."""
    import os
    import tempfile
    from pathlib import Path

    mod = _load_context_server_hardening()
    with tempfile.TemporaryDirectory() as tmpdir:
        (Path(tmpdir) / "probe.txt").write_text("x", encoding="utf-8")
        old_cwd = os.getcwd()
        os.chdir(tmpdir)
        try:
            result = _tree_result(mod, None)
            assert result.startswith("## Directory Tree:"), result[:120]
            assert "probe.txt" in result
        finally:
            os.chdir(old_cwd)


def test_tree_depth_cap():
    """generate_tree stops descending past max_depth with a marker line."""
    import tempfile
    from pathlib import Path

    mod = _load_context_server_hardening()
    with tempfile.TemporaryDirectory() as tmpdir:
        deep = Path(tmpdir)
        for i in range(6):
            deep = deep / f"lvl{i}"
            deep.mkdir()
        (deep / "bottom.txt").write_text("x", encoding="utf-8")
        out = mod.generate_tree(Path(tmpdir), mod.GitIgnoreFilter(), max_depth=3)
        assert "[Max depth reached (3)]" in out
        assert "bottom.txt" not in out


def test_tree_entry_cap_and_banned_dirs():
    """Entry cap truncates; BANNED_DIRS never appear in tree output."""
    import tempfile
    from pathlib import Path

    mod = _load_context_server_hardening()
    with tempfile.TemporaryDirectory() as tmpdir:
        root = Path(tmpdir)
        for i in range(10):
            (root / f"file{i:02d}.txt").write_text("x", encoding="utf-8")
        banned = root / "__pycache__"
        banned.mkdir()
        (banned / "cached.pyc").write_text("x", encoding="utf-8")
        modules = root / "node_modules"
        modules.mkdir()
        (modules / "dep.js").write_text("x", encoding="utf-8")
        out = mod.generate_tree(root, mod.GitIgnoreFilter(), max_entries=5)
        assert "[Truncated: entry limit reached (5)]" in out
        assert "__pycache__" not in out
        assert "node_modules" not in out
        assert "cached.pyc" not in out


def test_collect_files_cap_and_banned_dirs():
    """collect_files caps at max_files and never descends into BANNED_DIRS."""
    import tempfile
    from pathlib import Path

    mod = _load_context_server_hardening()
    with tempfile.TemporaryDirectory() as tmpdir:
        root = Path(tmpdir)
        for i in range(5):
            (root / f"f{i}.txt").write_text("x", encoding="utf-8")
        venv = root / ".venv"
        venv.mkdir()
        (venv / "lib.py").write_text("x", encoding="utf-8")
        got = mod.collect_files(str(root), mod.GitIgnoreFilter(), max_files=2)
        assert len(got) == 2
        full = mod.collect_files(str(root), mod.GitIgnoreFilter())
        assert not any(".venv" in str(p) for p in full)
        assert len(full) == 5


def test_read_source_files_prepends_metrics():
    """Report return carries processed/skipped/bytes/duration metrics."""
    import os
    import shutil
    import tempfile
    from pathlib import Path

    mod = _load_context_server_hardening()
    with tempfile.TemporaryDirectory() as tmpdir:
        root = Path(tmpdir)
        (root / "a.txt").write_text("hello", encoding="utf-8")
        (root / "b.txt").write_text("world", encoding="utf-8")
        (root / "big.txt").write_text("x" * 100, encoding="utf-8")
        old_cwd = os.getcwd()
        os.chdir(root)
        try:
            result = mod.read_source_files(["a.txt", "b.txt", "big.txt"], max_size=10)
            assert "📊 Report metrics:" in result, result[:300]
            assert "2 processed" in result, result[:300]
            assert "1 skipped" in result, result[:300]
            assert "bytes read in" in result, result[:300]
        finally:
            os.chdir(old_cwd)
            shutil.rmtree(root / "context-reports", ignore_errors=True)


def test_process_source_file_too_large_attaches_signatures():
    """Task 241: an over-cap body is skipped but never silent — signatures
    (or a narrow-paths pointer) ride along instead."""
    import tempfile
    from pathlib import Path

    mod = _load_context_server_hardening()
    with tempfile.TemporaryDirectory() as tmpdir:
        big = Path(tmpdir) / "big.py"
        big.write_text("def alpha():\n    pass\n" + "x" * 5000, encoding="utf-8")
        out = mod.process_source_file(big, 100, False)
        assert "File too large" in out
        assert "x" * 5000 not in out
        assert "signature" in out.lower()


def test_read_source_files_does_not_count_literal_skipped_in_body():
    """A file whose body contains the skip marker literal is still processed."""
    import shutil
    import tempfile
    from pathlib import Path

    mod = _load_context_server_hardening()
    with tempfile.TemporaryDirectory() as tmpdir:
        repo = Path(tmpdir)
        (repo / "notes.txt").write_text(
            'this line contains "> Skipped:" as literal body text\nsecond line\n',
            encoding="utf-8",
        )
        result = mod.read_source_files(["notes.txt"], project_root=str(repo))
        assert "No files found" not in result
        assert "1 processed" in result, result[:300]
        assert "0 skipped" in result, result[:300]
        shutil.rmtree(repo / "context-reports", ignore_errors=True)


def test_read_source_files_line_range_slicing():
    """`#L` suffixes select inclusive 1-based line slices with original numbers."""
    import shutil
    import tempfile
    from pathlib import Path

    mod = _load_context_server_hardening()
    with tempfile.TemporaryDirectory() as tmpdir:
        repo = Path(tmpdir)
        (repo / "sample.txt").write_text(
            "one\ntwo\nthree\nfour\nfive\n", encoding="utf-8"
        )
        cases = (
            (
                "sample.txt#L2-4",
                ("2: two", "3: three", "4: four"),
                ("1: one", "5: five"),
            ),
            ("sample.txt#L4-", ("4: four", "5: five"), ("3: three",)),
            ("sample.txt#L3", ("3: three",), ("2: two", "4: four")),
        )
        for spec, present, absent in cases:
            result = mod.read_source_files([spec], project_root=str(repo))
            assert "No files found" not in result, result[:300]
            report = Path(result.split("`")[1]).read_text(encoding="utf-8")
            for needle in present:
                assert needle in report, (spec, needle, report)
            for needle in absent:
                assert needle not in report, (spec, needle, report)
        shutil.rmtree(repo / "context-reports", ignore_errors=True)


def test_read_source_files_malformed_line_range_skips_gracefully():
    """A malformed `#L` suffix yields a skipped block, not a no-files error."""
    import shutil
    import tempfile
    from pathlib import Path

    mod = _load_context_server_hardening()
    with tempfile.TemporaryDirectory() as tmpdir:
        repo = Path(tmpdir)
        (repo / "sample.txt").write_text("one\ntwo\n", encoding="utf-8")
        result = mod.read_source_files(["sample.txt#Lbad"], project_root=str(repo))
        assert "No files found" not in result, result[:300]
        report = Path(result.split("`")[1]).read_text(encoding="utf-8")
        assert "Skipped" in report, report[:400]
        shutil.rmtree(repo / "context-reports", ignore_errors=True)


def test_check_conventional_commit_accepts_all_types():
    """Task 211: validator accepts every documented type with `type: subject`."""
    mod = _load_context_server_hardening()
    for msg in (
        "feat: add seat check to planning gate",
        "fix: repair bug",
        "docs: finalize versioning skill template",
        "refactor: split prompt builder",
        "chore: close task 78 - fix bug",
    ):
        assert mod._check_conventional_commit(msg) is None, msg


def test_check_conventional_commit_rejects_bad_type():
    """Task 211: unknown type prefixes are rejected."""
    mod = _load_context_server_hardening()
    err = mod._check_conventional_commit("wip: something")
    assert err is not None and "Conventional Commits" in err, err


def test_check_conventional_commit_rejects_missing_colon():
    """Task 211: free-form messages without `type: ` are rejected."""
    mod = _load_context_server_hardening()
    for msg in ("fix bug", "Fix: repair bug", "fix repair bug", "", "   "):
        err = mod._check_conventional_commit(msg)
        assert err is not None, repr(msg)


def test_check_conventional_commit_rejects_long_subject():
    """Task 211: first lines over 72 chars are rejected."""
    mod = _load_context_server_hardening()
    err = mod._check_conventional_commit("fix: " + "x" * 70)
    assert err is not None and "72" in err, err
    assert mod._check_conventional_commit("fix: " + "x" * 66) is None


def test_check_conventional_commit_ignores_body():
    """Task 211: only the first line is validated; body text is free."""
    mod = _load_context_server_hardening()
    assert (
        mod._check_conventional_commit("fix: repair bug\n\nLong body " + "y" * 200)
        is None
    )


def test_commit_and_clean_task_rejects_nonconventional_message():
    """Task 211: the commit gate refuses bad messages before touching git."""
    import os
    import subprocess
    import tempfile
    from pathlib import Path

    mod = _load_context_server_hardening()
    with tempfile.TemporaryDirectory() as repo_dir:
        repo = Path(repo_dir)
        subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
        subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)
        subprocess.run(
            ["git", "config", "user.email", "test@example.com"], cwd=repo, check=True
        )
        (repo / "feature.py").write_text("x = 1\n")
        task_file = repo / "80-bad-msg.md"
        task_file.write_text(
            "# Task 80\n\n<!-- BEGIN_GIT_DIFF -->\n```diff\n+x\n```\n<!-- END_GIT_DIFF -->\n"
        )
        subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
        old_cwd = os.getcwd()
        os.chdir(repo)
        try:
            result = mod.commit_and_clean_task(str(task_file), "some random message")
        finally:
            os.chdir(old_cwd)
        assert "rejected" in result, result
        log = subprocess.run(
            ["git", "log", "--oneline"], cwd=repo, capture_output=True, text=True
        ).stdout
        assert "random message" not in log, "Rejected message must not be committed"


def test_check_conventional_commit_rejects_whitespace_subject():
    """Task 211 (QA follow-up): a subject of only spaces must not pass `.+`."""
    mod = _load_context_server_hardening()
    for msg in ("fix:    ", "docs:  \t ", "chore:  "):
        err = mod._check_conventional_commit(msg)
        assert err is not None, repr(msg)


def _read_executor_gate():
    """Helper: returns the Planning Gate section text of agents/cognitive-executor.md."""
    from pathlib import Path

    gate_path = Path(__file__).parent.parent / "agents" / "cognitive-executor.md"
    return gate_path.read_text(encoding="utf-8")


def test_context_reports_follow_project_root_not_singleton_cwd():
    """Singleton regression: reports must land in <project_root>/context-reports,
    never in the server process cwd. Discovered via the task 285 smoke test,
    where a fresh tree report landed in the global install dir."""
    import importlib
    import os
    import tempfile

    server_path = Path(__file__).parent.parent / "mcp-context-server" / "server.py"
    spec = importlib.util.spec_from_file_location(
        "context_server_projroot", server_path
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with (
        tempfile.TemporaryDirectory() as repo_dir,
        tempfile.TemporaryDirectory() as foreign_dir,
    ):
        repo = Path(repo_dir)
        foreign = Path(foreign_dir)
        (repo / "src").mkdir()
        (repo / "src" / "app.py").write_text("def f():\n    return 1\n")
        (repo / ".gitignore").write_text("")

        old_cwd = os.getcwd()
        os.chdir(foreign)  # stand in for the singleton server's own cwd
        try:
            tree = mod.create_tree_report(".", project_root=str(repo))
            read = mod.read_source_files(["src/app.py"], project_root=str(repo))
            sig = mod.extract_signatures("src/app.py", project_root=str(repo))
        finally:
            os.chdir(old_cwd)

        assert "✅ Success" in tree, tree
        assert "✅ Success" in read, read
        assert "✅ Success" in sig, sig

        names = {p.name for p in (repo / "context-reports").glob("*.md")}
        assert any(n.startswith("tree_report_") for n in names), names
        assert any(n.startswith("context_report_") for n in names), names
        assert any(n.startswith("signatures_report_") for n in names), names

        assert not (foreign / "context-reports").exists(), (
            "reports must never be written into the singleton server cwd"
        )
        assert "context-reports/" in (repo / ".gitignore").read_text(), (
            "the .gitignore safeguard must target the project root"
        )


def _graph_fixture_repo(tmp: Path):
    (tmp / "a.py").write_text("def alpha():\n    return beta()\n", encoding="utf-8")
    (tmp / "b.py").write_text("def beta():\n    return 1\n", encoding="utf-8")
    (tmp / "c.py").write_text(
        "from a import alpha\ndef gamma():\n    return alpha()\n", encoding="utf-8"
    )
    return tmp


def test_graph_build_saves_versioned_json_and_report():
    """Lite graph: build_graph persists schema-1 graph.json plus markdown report."""
    import json

    mod = _load_context_server_hardening()
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        repo = _graph_fixture_repo(Path(td))
        out = mod.build_graph(".", project_root=str(repo))
        assert "✅ Success" in out, out
        graphs = list((repo / "context-reports").glob("graph_*.json"))
        reports = list((repo / "context-reports").glob("graph_report_*.md"))
        assert graphs, out
        assert reports, out
        data = json.loads(graphs[0].read_text(encoding="utf-8"))
        assert data["graph"]["schema_version"] == mod.GRAPH_SCHEMA_VERSION
        assert len(data["nodes"]) >= 6
        confs = {e["confidence"] for e in data["links"]}
        assert "EXTRACTED" in confs, confs


def test_graph_query_explain_path_god_stats():
    """Lite graph: query/explain/path/god/stats work on a built graph."""
    mod = _load_context_server_hardening()
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        repo = _graph_fixture_repo(Path(td))
        assert "✅ Success" in mod.build_graph(".", project_root=str(repo))
        q = mod.query_graph("alpha beta", project_root=str(repo))
        assert "alpha" in q.lower(), q[:500]
        ex = mod.explain_node("alpha", project_root=str(repo))
        assert "Node: alpha" in ex, ex[:500]
        assert "Degree:" in ex
        sp = mod.shortest_path("gamma", "beta", project_root=str(repo))
        assert "hops" in sp.lower() or "no path" in sp.lower(), sp[:500]
        gods = mod.god_nodes(3, project_root=str(repo))
        assert "God nodes" in gods, gods[:500]
        stats = mod.graph_stats(project_root=str(repo))
        assert "Nodes:" in stats and "EXTRACTED" in stats, stats


def test_graph_indexes_recent_tasks_and_reports_coverage():
    """Recent task docs survive the cap, and the build reports real coverage."""
    import json

    mod = _load_context_server_hardening()
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        repo = Path(td)
        (repo / "a.py").write_text("def alpha():\n    return 1\n", encoding="utf-8")
        for lane, task in (
            ("archive", "0001-old-history.md"),
            ("completed", "0355-recent-work.md"),
        ):
            (repo / "tasks" / lane).mkdir(parents=True, exist_ok=True)
            (repo / "tasks" / lane / task).write_text(
                f"# Task: {task}\n\n## Goal\n\nNotes.\n", encoding="utf-8"
            )
        out = mod.build_graph(".", max_docs=1, project_root=str(repo))
        assert "Coverage:" in out, out
        assert "truncated: docs" in out, out
        graphs = sorted((repo / "context-reports").glob("graph_*.json"))
        data = json.loads(graphs[-1].read_text(encoding="utf-8"))
        meta = data["graph"]
        assert meta["indexed"]["docs"] == 1, meta
        assert meta["truncated"]["docs"] is True, meta
        ids = {n["id"] for n in data["nodes"]}
        assert "file:tasks/completed/0355-recent-work.md" in ids, ids
        assert "file:tasks/archive/0001-old-history.md" not in ids, ids


def test_graph_resolves_printed_ids_and_qualifies_god_nodes():
    """The IDs the graph prints are usable, and god labels carry their file."""
    mod = _load_context_server_hardening()
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        repo = _graph_fixture_repo(Path(td))
        assert "✅ Success" in mod.build_graph(".", project_root=str(repo))
        ex = mod.explain_node("sym:a.py#alpha", project_root=str(repo))
        assert "Node: alpha" in ex, ex[:400]
        sp = mod.shortest_path(
            "sym:c.py#gamma", "sym:b.py#beta", undirected=True, project_root=str(repo)
        )
        assert "hops" in sp.lower(), sp[:400]
        gods = mod.god_nodes(3, project_root=str(repo))
        assert "alpha — a.py" in gods, gods


def test_query_graph_prefers_symbols_over_sections():
    """Equal token overlap must rank the symbol above a prose section."""
    mod = _load_context_server_hardening()
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        repo = _graph_fixture_repo(Path(td))
        (repo / "NOTES.md").write_text(
            "# Alpha notes\n\nAlpha is discussed at length here.\n", encoding="utf-8"
        )
        assert "✅ Success" in mod.build_graph(".", project_root=str(repo))
        q = mod.query_graph("alpha", project_root=str(repo))
        seeds = q.split("Seeds: ", 1)[1].split("\n", 1)[0]
        assert seeds.split(",")[0].strip() == "alpha", q[:600]


def test_graph_cap_overrides_and_include_filter():
    """Cap overrides are honored on every node path and include globs filter."""
    import json

    mod = _load_context_server_hardening()
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        repo = _graph_fixture_repo(Path(td))
        out = mod.build_graph(".", max_nodes=6, project_root=str(repo))
        assert "✅ Success" in out, out
        graphs = sorted((repo / "context-reports").glob("graph_*.json"))
        data = json.loads(graphs[-1].read_text(encoding="utf-8"))
        assert len(data["nodes"]) <= 6, len(data["nodes"])
        # include filtering keeps only the matching file plus its symbols
        out2 = mod.build_graph(".", include=["a.py"], project_root=str(repo))
        assert "✅ Success" in out2, out2
        filtered_path = Path(out2.split("Graph: `", 1)[1].split("`", 1)[0])
        filtered = json.loads(filtered_path.read_text(encoding="utf-8"))
        sources = {
            n.get("source_file") for n in filtered["nodes"] if n.get("source_file")
        }
        assert sources == {"a.py"}, sources


def test_graph_stats_reports_stale_sources():
    """A source touched after the build must make stats say STALE."""
    mod = _load_context_server_hardening()
    import os as _os
    import tempfile
    import time as _time

    with tempfile.TemporaryDirectory() as td:
        repo = _graph_fixture_repo(Path(td))
        assert "✅ Success" in mod.build_graph(".", project_root=str(repo))
        future = _time.time() + 120
        _os.utime(repo / "a.py", (future, future))
        stats = mod.graph_stats(project_root=str(repo))
        assert "STALE" in stats and "a.py" in stats, stats


def test_extract_signatures_inline_and_directory():
    """Signatures come back inline, a directory works, and docs say why empty."""
    mod = _load_context_server_hardening()
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        repo = Path(td)
        (repo / "src").mkdir()
        (repo / "src" / "one.py").write_text("def one():\n    return 1\n")
        (repo / "src" / "two.py").write_text("class Two:\n    pass\n")
        (repo / "NOTES.md").write_text("# Notes\n\nprose only\n")
        out = mod.extract_signatures("src", project_root=str(repo))
        assert "✅ Success" in out and "Generated Report:" in out, out
        assert "def one(" in out and "class Two" in out, out
        empty = mod.extract_signatures("NOTES.md", project_root=str(repo))
        assert "No structural signatures" in empty, empty


def test_directory_tree_depth_is_bounded():
    """max_depth keeps the root tree small and announces the cut."""
    mod = _load_context_server_hardening()
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        repo = Path(td)
        (repo / "a" / "b").mkdir(parents=True)
        (repo / "a" / "b" / "deep.py").write_text("x=1\n")
        out = mod.get_directory_tree(".", project_root=str(repo), max_depth=1)
        assert "(depth 1" in out, out
        assert "deep.py" not in out, out


def test_graph_tree_respects_project_root():
    """Regression: get_directory_tree with project_root lists project files (not server cwd)."""
    mod = _load_context_server_hardening()
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        repo = Path(td)
        (repo / "kept.py").write_text("x=1\n", encoding="utf-8")
        out = mod.get_directory_tree(".", project_root=str(repo))
        assert "kept.py" in out, out[:500]


def _unified_fixture_repo(tmp: Path):
    (tmp / "app.py").write_text(
        "def signup_user(name):\n    return create_account(name)\n"
        "\n"
        "def create_account(name):\n    return name\n",
        encoding="utf-8",
    )
    (tmp / "schema.sql").write_text(
        "CREATE TABLE accounts (\n  id INTEGER PRIMARY KEY,\n  user_id INTEGER REFERENCES users(id)\n);\n"
        "CREATE TABLE users (\n  id INTEGER PRIMARY KEY\n);\n",
        encoding="utf-8",
    )
    (tmp / "README.md").write_text(
        "# Signup Feature\n\nUses signup_user from the backend.\n\nSee [decisions](./DECISIONS.md).\n",
        encoding="utf-8",
    )
    (tmp / "DECISIONS.md").write_text(
        "# Decisions\n\n## Signup storage\n\nAccounts live in the accounts table.\n",
        encoding="utf-8",
    )
    return tmp


def test_unified_graph_indexes_docs_and_sql():
    """Schema 3: markdown sections, doc links, doc-symbol edges, SQL tables."""
    import json

    mod = _load_context_server_hardening()
    assert mod.GRAPH_SCHEMA_VERSION == 3
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        repo = _unified_fixture_repo(Path(td))
        out = mod.build_graph(".", project_root=str(repo))
        assert "✅ Success" in out, out
        graphs = sorted((repo / "context-reports").glob("graph_*.json"))
        data = json.loads(graphs[-1].read_text(encoding="utf-8"))
        assert data["graph"]["schema_version"] == 3
        ids = {n["id"] for n in data["nodes"]}
        assert "file:README.md" in ids
        assert "sec:README.md#signup-feature" in ids
        assert "sym:schema.sql#accounts" in ids
        assert "sym:schema.sql#users" in ids
        doc_refs = [
            e
            for e in data["links"]
            if e["source"] == "file:README.md"
            and e["target"] == "file:DECISIONS.md"
            and e["relation"] == "references"
        ]
        assert doc_refs, "markdown link must become a doc references edge"
        sym_refs = [
            e
            for e in data["links"]
            if e["source"] == "file:README.md"
            and e["target"] == "sym:app.py#signup_user"
        ]
        assert sym_refs and sym_refs[0]["confidence"] == "INFERRED"
        fk = [
            e
            for e in data["links"]
            if e["relation"] == "references"
            and e["source"] == "file:schema.sql"
            and e["target"] == "sym:schema.sql#users"
        ]
        assert fk, "SQL REFERENCES must link to the table node"


def test_unified_graph_natural_query_and_undirected_arrows():
    """Natural words match snake_case; undirected reverse hops render <--."""
    mod = _load_context_server_hardening()
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        repo = _unified_fixture_repo(Path(td))
        assert "✅ Success" in mod.build_graph(".", project_root=str(repo))
        q = mod.query_graph("signup flow", project_root=str(repo))
        assert "signup_user" in q, q[:800]
        p = mod.shortest_path(
            "signup_user", "create_account", undirected=True, project_root=str(repo)
        )
        assert "hops" in p.lower(), p[:500]
        stats = mod.graph_stats(project_root=str(repo))
        assert "Schema: 3" in stats, stats


def _client_fixture_repo(tmp: Path):
    pkg = tmp / "com" / "example" / "app"
    pkg.mkdir(parents=True)
    (tmp / "backend.py").write_text(
        "def signup_register(email):\n    return email\n", encoding="utf-8"
    )
    (pkg / "Api.kt").write_text(
        "package com.example.app\n\nobject Api {\n    fun post(path: String) {\n    }\n}\n",
        encoding="utf-8",
    )
    (pkg / "SignupActivity.kt").write_text(
        "package com.example.app\n\nimport com.example.app.Api\n\nclass SignupActivity {\n    fun signup_register() {\n        val b = findViewById(R.id.signup_button)\n    }\n}\n",
        encoding="utf-8",
    )
    (tmp / "activity_signup.xml").write_text(
        '<?xml version="1.0"?>\n<LinearLayout>\n    <Button android:id="@+id/signup_button" />\n</LinearLayout>\n',
        encoding="utf-8",
    )
    (tmp / "SignupScreen.vue").write_text(
        "<template><button>Join</button></template>\n<script>\nexport function signup_register() {\n    return 1\n}\n</script>\n",
        encoding="utf-8",
    )
    (tmp / "SignupView.swift").write_text(
        "import UIKit\n\nclass SignupView {\n    func signup_register() {\n    }\n}\n",
        encoding="utf-8",
    )
    (tmp / "signup.html").write_text(
        '<html><body><form id="signup-form"></form></body></html>\n',
        encoding="utf-8",
    )
    (tmp / "README.md").write_text(
        "# Registration\n\nFlow calls signup_register and shows signup_button.\n",
        encoding="utf-8",
    )
    return tmp


def test_client_graph_covers_mobile_frontend_and_markup():
    """Kotlin/Swift/Vue/XML/HTML symbols and ids become nodes with edges."""
    import json

    mod = _load_context_server_hardening()
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        repo = _client_fixture_repo(Path(td))
        assert "✅ Success" in mod.build_graph(".", project_root=str(repo))
        graphs = sorted((repo / "context-reports").glob("graph_*.json"))
        data = json.loads(graphs[-1].read_text(encoding="utf-8"))
        ids = {n["id"] for n in data["nodes"]}
        kt = "com/example/app/SignupActivity.kt"
        assert f"sym:{kt}#SignupActivity" in ids
        assert f"sym:{kt}#signup_register" in ids
        assert "sym:com/example/app/Api.kt#Api" in ids
        assert "sym:activity_signup.xml#signup_button" in ids
        assert "sym:SignupScreen.vue#signup_register" in ids
        assert "sym:SignupView.swift#signup_register" in ids
        assert "sym:signup.html#signup-form" in ids
        kt_imports = [
            e
            for e in data["links"]
            if e["source"] == f"file:{kt}" and e["relation"] == "imports"
        ]
        assert any(e["target"] == "file:com/example/app/Api.kt" for e in kt_imports), (
            "Kotlin import Api must resolve to an imports edge"
        )
        id_refs = [
            e
            for e in data["links"]
            if e["target"] == "sym:activity_signup.xml#signup_button"
            and e["confidence"] == "INFERRED"
        ]
        assert len(id_refs) >= 2, "R.id use plus doc mention must link the view id"
        q = mod.query_graph("signup registration", top_n=30, project_root=str(repo))
        for needle in (
            "SignupActivity",
            "signup_button",
            "SignupScreen",
            "SignupView",
            "signup_register",
        ):
            assert needle in q, f"{needle} missing: {q[:600]}"
        ex = mod.explain_node("signup_button", project_root=str(repo))
        assert "activity_signup.xml" in ex, ex[:500]
        ex_form = mod.explain_node("signup-form", project_root=str(repo))
        assert "signup.html" in ex_form, ex_form[:500]


def _stack_fixture_repo(tmp: Path):
    (tmp / "Component.tsx").write_text(
        "export function LoginScreen() {\n  return null;\n}\n\nexport const SignupForm = () => {\n  return null;\n};\n\nexport const Typed: React.FC<Props> = (p) => {\n  return null;\n};\n\ninterface Props {\n  name: string;\n}\n",
        encoding="utf-8",
    )
    (tmp / "schema.prisma").write_text(
        "model User {\n  id Int @id\n}\n\nenum Role {\n  ADMIN\n}\n",
        encoding="utf-8",
    )
    (tmp / "AppDelegate.m").write_text(
        "@implementation AppDelegate\n- (BOOL)doSignup:(NSString *)email {\n  return YES;\n}\n@end\n",
        encoding="utf-8",
    )
    (tmp / "application.properties").write_text("server.port=8080\n", encoding="utf-8")
    (tmp / "styles.css").write_text(".signup-btn { color: red; }\n", encoding="utf-8")
    return tmp


def test_graph_stack_coverage_arrows_prisma_objc_config():
    """Every skill-template stack family extracts: arrows, prisma, objc, config."""
    import json

    mod = _load_context_server_hardening()
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        repo = _stack_fixture_repo(Path(td))
        assert "✅ Success" in mod.build_graph(".", project_root=str(repo))
        graphs = sorted((repo / "context-reports").glob("graph_*.json"))
        data = json.loads(graphs[-1].read_text(encoding="utf-8"))
        by_id = {n["id"]: n for n in data["nodes"]}
        assert by_id["sym:Component.tsx#SignupForm"]["kind"] == "func"
        assert by_id["sym:Component.tsx#Typed"]["kind"] == "func"
        assert by_id["sym:Component.tsx#Props"]["kind"] == "interface"
        assert by_id["sym:schema.prisma#User"]["kind"] == "model"
        assert by_id["sym:schema.prisma#Role"]["kind"] == "enum"
        assert by_id["sym:AppDelegate.m#AppDelegate"]["kind"] == "class"
        assert by_id["sym:AppDelegate.m#doSignup"]["kind"] == "method"
        assert by_id["sym:application.properties#server.port"]["kind"] == "config"
        assert by_id["sym:styles.css#signup-btn"]["kind"] == "style"


def _precision_fixture_repo(tmp: Path):
    filler = "".join(f"# filler line {i}\n" for i in range(2100))
    (tmp / "big.py").write_text(
        filler + "def deep_symbol():\n    return 1\n", encoding="utf-8"
    )
    (tmp / "worker.py").write_text(
        "# Task 154 follow-up: keep parity with the staged tool.\n"
        "def hub():\n    return run()\n"
        "\n"
        "def run():\n    return 1\n"
        "\n"
        "def __init__():\n    return None\n",
        encoding="utf-8",
    )
    (tmp / "caller.py").write_text(
        "def caller():\n    return hub()\n", encoding="utf-8"
    )
    task_dir = tmp / "tasks" / "archive"
    task_dir.mkdir(parents=True)
    (task_dir / "154-demo.md").write_text("# Task 154\n", encoding="utf-8")
    return tmp


def test_graph_precision_full_scan_vocab_dfs_rationale_noise():
    """312: deep symbols, vocab hints, DFS mode, rationale links, noise filter."""
    import json

    mod = _load_context_server_hardening()
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        repo = _precision_fixture_repo(Path(td))
        assert "✅ Success" in mod.build_graph(".", project_root=str(repo))
        graphs = sorted((repo / "context-reports").glob("graph_*.json"))
        data = json.loads(graphs[-1].read_text(encoding="utf-8"))
        by_id = {n["id"]: n for n in data["nodes"]}
        deep = by_id.get("sym:big.py#deep_symbol", {})
        assert deep.get("source_location") == "L2101", deep
        rat = [
            e
            for e in data["links"]
            if e["relation"] == "rationale_for" and e["source"] == "file:worker.py"
        ]
        assert any(e["target"] == "file:tasks/archive/154-demo.md" for e in rat), rat
        miss = mod.query_graph("hubb", project_root=str(repo))
        assert "Closest vocabulary:" in miss, miss[:300]
        assert "hub" in miss.split("Closest vocabulary:")[1].lower(), miss[:300]
        dfs = mod.query_graph("hub caller", mode="dfs", project_root=str(repo))
        assert "Query (dfs):" in dfs, dfs[:300]
        gods = mod.god_nodes(10, project_root=str(repo))
        assert "\n- run " not in gods, gods
        assert "hub" in gods, gods


def test_graph_tool_registry_has_no_helper_leak():
    """Only the 19 intended MCP tools register; plain helpers never expose."""
    mod = _load_context_server_hardening()
    names = sorted(mod.mcp._tool_manager._tools.keys())
    assert names == [
        "build_graph",
        "build_retrospective_digest",
        "bundle_tasks",
        "commit_and_clean_task",
        "create_tree_report",
        "explain_node",
        "export_hq_sensor_issue",
        "extract_signatures",
        "get_directory_tree",
        "god_nodes",
        "graph_stats",
        "qa_transition",
        "query_graph",
        "read_source_files",
        "record_friction_event",
        "shortest_path",
        "stage_and_inject_diff",
        "sync_task_times",
        "unstage_files",
    ], names


def test_graph_qa_followups_empty_label_and_confined_graph():
    """QA follow-ups F1/F3: empty explain label errors; outside graph path refused."""
    mod = _load_context_server_hardening()
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        repo = Path(td)
        (repo / "a.py").write_text("def hub():\n    return 1\n", encoding="utf-8")
        assert "✅ Success" in mod.build_graph(".", project_root=str(repo))
        assert mod.explain_node("", project_root=str(repo)).startswith("Error:"), (
            "empty label must error, not list"
        )
        assert mod.explain_node("   ", project_root=str(repo)).startswith("Error:")
        outside = mod.graph_stats(graph_path="/etc/hostname", project_root=str(repo))
        assert "No graph found" in outside, outside


def test_graph_split_oversize_fallback_names_resolve():
    """QA reject fix: oversize read_source_files must attach signatures, not NameError."""
    mod = _load_context_server_hardening()
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        repo = Path(td)
        (repo / "big.py").write_text(
            "def big_symbol():\n    return 1\n" + "x=1\n" * 5000, encoding="utf-8"
        )
        report = mod.read_source_files(["big.py"], max_size=100, project_root=str(repo))
        assert "Generated Report:" in report, report[:300]
        rp = report.split("`")[1]
        content = Path(rp).read_text(encoding="utf-8")
        assert "def big_symbol():" in content, content[:300]
        assert "Signature fallback failed" not in content


def _stage_fixture_repo(tmp):
    """Temp git repo with a shared file carrying an own hunk + a foreign hunk.

    Base file committed; worktree modifies both lines; only the OWN line is
    surgically staged via `git apply --cached` (hunk-level index surgery).
    """
    import subprocess

    repo = Path(tmp)
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)
    subprocess.run(
        ["git", "config", "user.email", "test@example.com"], cwd=repo, check=True
    )
    (repo / "shared.py").write_text("own = 1\nforeign = 1\n", encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    subprocess.run(["git", "commit", "-qm", "base"], cwd=repo, check=True)
    (repo / "shared.py").write_text("own = 2\nforeign = 2\n", encoding="utf-8")
    own_patch = (
        "diff --git a/shared.py b/shared.py\n"
        "--- a/shared.py\n"
        "+++ b/shared.py\n"
        "@@ -1,2 +1,2 @@\n"
        "-own = 1\n"
        "+own = 2\n"
        " foreign = 1\n"
    )
    subprocess.run(
        ["git", "apply", "--cached"],
        input=own_patch,
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    )
    task_file = repo / "tasks" / "99-stage.md"
    task_file.parent.mkdir()
    task_file.write_text(
        "# Task 99: Stage\n\n## Factual Git Diff\n\n"
        "<!-- BEGIN_GIT_DIFF -->\n<!-- END_GIT_DIFF -->\n"
    )
    return repo, task_file


def _cached_diff(repo):
    import subprocess

    return subprocess.run(
        ["git", "diff", "--cached"],
        cwd=repo,
        capture_output=True,
        text=True,
        check=True,
    ).stdout


def test_stage_skip_add_preserves_index():
    """Issue #29: skip_add=True must leave hunk-level index surgery untouched."""
    import importlib
    import tempfile

    server_path = Path(__file__).parent.parent / "mcp-context-server" / "server.py"
    spec = importlib.util.spec_from_file_location("context_server_skip", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as td:
        repo, task_file = _stage_fixture_repo(Path(td))
        before = _cached_diff(repo)
        assert "own = 2" in before and "foreign = 2" not in before
        result = mod.stage_and_inject_diff(
            str(task_file),
            modified_files=["shared.py"],
            project_root=str(repo),
            skip_add=True,
        )
        assert "✅ Success" in result, result
        assert "skip_add=True" in result, result
        assert _cached_diff(repo) == before, "index must be byte-identical"
        injected = task_file.read_text(encoding="utf-8")
        assert "own = 2" in injected
        assert "foreign = 2" not in injected, (
            "foreign worktree-only hunk must not leak into the staged diff block"
        )


def test_stage_warns_on_preexisting_staged():
    """Issue #29: default path must warn naming files with pre-existing staged hunks."""
    import importlib
    import tempfile

    server_path = Path(__file__).parent.parent / "mcp-context-server" / "server.py"
    spec = importlib.util.spec_from_file_location("context_server_warn", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as td:
        repo, task_file = _stage_fixture_repo(Path(td))
        # Also stage the tool-managed task file: the warning must still only
        # name the real code file, never the task file itself.
        import subprocess

        subprocess.run(["git", "add", "--", str(task_file)], cwd=repo, check=True)
        result = mod.stage_and_inject_diff(
            str(task_file), modified_files=["shared.py"], project_root=str(repo)
        )
        assert "✅ Success" in result, result
        assert "⚠️ Warning" in result, result
        assert "shared.py" in result, result
        warning_part = result.split("⚠️ Warning", 1)[1]
        assert "99-stage.md" not in warning_part, (
            "tool-managed task file must not appear in the warning"
        )


def test_stage_default_no_warning_clean():
    """Default path with a clean index keeps prior behavior: success, no warning."""
    import importlib
    import subprocess
    import tempfile

    server_path = Path(__file__).parent.parent / "mcp-context-server" / "server.py"
    spec = importlib.util.spec_from_file_location("context_server_clean", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as td:
        repo = Path(td)
        subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
        (repo / "feature.py").write_text("x = 2\n", encoding="utf-8")
        task_file = repo / "tasks" / "99-stage.md"
        task_file.parent.mkdir()
        task_file.write_text(
            "# Task 99: Stage\n\n## Factual Git Diff\n\n"
            "<!-- BEGIN_GIT_DIFF -->\n<!-- END_GIT_DIFF -->\n"
        )
        result = mod.stage_and_inject_diff(
            str(task_file), modified_files=["feature.py"], project_root=str(repo)
        )
        assert "✅ Success" in result, result
        assert "Warning" not in result, result


def test_unstage_files_removes_index_only():
    """Parallel isolation: unstage_files clears the index, worktree untouched."""
    import importlib
    import subprocess
    import tempfile

    server_path = Path(__file__).parent.parent / "mcp-context-server" / "server.py"
    spec = importlib.util.spec_from_file_location("context_server_unstage", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as td:
        repo = Path(td)
        subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
        (repo / "a.py").write_text("x = 1\n", encoding="utf-8")
        (repo / "b.py").write_text("y = 1\n", encoding="utf-8")
        subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
        (repo / "a.py").write_text("x = 2\n", encoding="utf-8")
        result = mod.unstage_files(["a.py"], project_root=str(repo))
        assert "✅ Success" in result, result
        assert "worktree untouched" in result, result
        staged = subprocess.run(
            ["git", "diff", "--cached", "--name-only"],
            cwd=repo,
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        assert "a.py" not in staged.split()
        assert "b.py" in staged.split()
        assert (repo / "a.py").read_text(encoding="utf-8") == "x = 2\n"


def test_unstage_files_rejects_empty_list():
    """Empty file list is a caller bug: reject, never report success."""
    import importlib
    import tempfile

    server_path = Path(__file__).parent.parent / "mcp-context-server" / "server.py"
    spec = importlib.util.spec_from_file_location(
        "context_server_unstage_empty", server_path
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as td:
        result = mod.unstage_files([], project_root=str(td))
        assert result.startswith("❌ Error"), result


def test_unstage_files_rejects_flag_like_paths():
    """Defense in depth: --hard style args are refused before touching git."""
    import importlib
    import subprocess
    import tempfile

    server_path = Path(__file__).parent.parent / "mcp-context-server" / "server.py"
    spec = importlib.util.spec_from_file_location(
        "context_server_unstage_flags", server_path
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as td:
        repo = Path(td)
        subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
        (repo / "a.py").write_text("x = 1\n", encoding="utf-8")
        result = mod.unstage_files(["--hard", "a.py"], project_root=str(repo))
        assert result.startswith("❌ Error"), result
        assert "--hard" in result, result


def _load_lint_server_for_diff_tests():
    """Load mcp-lint-server/server.py as an isolated module for markdown-basics tests."""
    import importlib.util

    server_path = Path(__file__).parent.parent / "mcp-lint-server" / "server.py"
    spec = importlib.util.spec_from_file_location(
        "lint_server_end_git_diff_tests", server_path
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_lint_end_git_diff_indented_context_lines_ignored():
    """Happy: unified-diff lines quoting END_GIT_DIFF inside a diff fence pass."""
    mod = _load_lint_server_for_diff_tests()
    content = (
        "# Task 1: Sample\n\n"
        "## Goal\n\n"
        "Test diff marker skipping.\n\n"
        "## Factual Git Diff\n\n"
        "<!-- BEGIN_GIT_DIFF -->\n\n"
        "```diff\n"
        " <!-- END_GIT_DIFF -->\n"
        "+<!-- END_GIT_DIFF -->\n"
        "-<!-- END_GIT_DIFF -->\n"
        " ```python\n"
        "```\n\n"
        "<!-- END_GIT_DIFF -->\n"
    )
    assert mod._check_markdown_basics(content, "tasks/in-progress/1-demo.md") == []


def test_lint_end_git_diff_empty_and_closed_placeholder_pass():
    """Boundary: empty diff marker pair and closed placeholder without fence pass."""
    mod = _load_lint_server_for_diff_tests()
    empty_diff = (
        "# Task 1: Empty\n\n"
        "<!-- BEGIN_GIT_DIFF -->\n"
        "<!-- END_GIT_DIFF -->\n"
    )
    assert mod._check_markdown_basics(empty_diff, "tasks/in-progress/1-empty.md") == []
    closed_placeholder = (
        "# Task 2: Closed\n\n"
        "<!-- BEGIN_GIT_DIFF -->\n\n"
        "_(Diff compacted after commit.)_\n\n"
        "<!-- END_GIT_DIFF -->\n"
    )
    assert (
        mod._check_markdown_basics(closed_placeholder, "tasks/completed/2-closed.md")
        == []
    )


def test_lint_end_git_diff_unclosed_diff_fence_reported():
    """Negative: a genuinely unclosed diff fence inside the diff region still fails."""
    mod = _load_lint_server_for_diff_tests()
    content = (
        "# Task 1: Unclosed\n\n"
        "<!-- BEGIN_GIT_DIFF -->\n\n"
        "```diff\n"
        "+<!-- END_GIT_DIFF -->\n"
        "<!-- END_GIT_DIFF -->\n"
    )
    issues = mod._check_markdown_basics(content, "tasks/in-progress/1-unclosed.md")
    assert "Unclosed code block detected." in issues


def test_lint_end_git_diff_prediff_quoted_begin_does_not_suppress():
    """Boundary: BEGIN_GIT_DIFF quoted inside a pre-diff markdown fence stays scoped."""
    mod = _load_lint_server_for_diff_tests()
    content = (
        "# Task 1: Quoted\n\n"
        "```markdown\n"
        "<!-- BEGIN_GIT_DIFF -->\n"
        "```\n\n"
        "## Heading Without Blank Line\n"
        "body\n"
    )
    issues = mod._check_markdown_basics(content, "tasks/in-progress/1-quoted.md")
    assert any("Missing blank line after heading" in item for item in issues)

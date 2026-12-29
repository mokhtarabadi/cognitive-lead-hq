# Sibling Docs: tests/README.md | Decisions: tests/DECISIONS.md
"""Tests for the brain_turn include_diff path (task file changed hunks).

Offline only: covers diff extraction from task text and the attach
builder (present / absent / unresolvable / over-cap). The live LLM path
(httpx POST) is never touched.
"""

import sys
from pathlib import Path

import pytest

BRIDGE_DIR = Path(__file__).parent.parent / "mcp-brain-bridge"
sys.path.insert(0, str(BRIDGE_DIR))

import server as bridge


def _task_text(diff_body: str) -> str:
    return (
        "# Task 99: Sample\n\nSome working content.\n\n"
        "<!-- BEGIN_GIT_DIFF -->\n" + diff_body + "\n<!-- END_GIT_DIFF -->\n"
    )


def _injected_task_text(diff_body: str) -> str:
    """The shape stage_and_inject_diff writes: a fenced diff body."""
    return (
        "# Task 99: Sample\n\nSome working content.\n\n"
        "<!-- BEGIN_GIT_DIFF -->\n\n```diff\n"
        + diff_body
        + "\n```\n<!-- END_GIT_DIFF -->\n"
    )


def test_extract_diff_survives_embedded_end_marker():
    # A change set that edits this very module carries the END marker as
    # source text inside its own hunk, so the FIRST marker is not the
    # block end. Extraction must keep the whole body (the seat was judging
    # a change set that stopped two lines into the file it was reviewing).
    embedded = '+_TASK_DIFF_END = "<!-- END_GIT_DIFF -->"\n+tail-sentinel'
    text = _injected_task_text(embedded)
    diff = bridge.extract_task_diff(text)
    assert "_TASK_DIFF_END" in diff
    assert "tail-sentinel" in diff


def test_strip_task_diff_survives_embedded_end_marker():
    embedded = '+_TASK_DIFF_END = "<!-- END_GIT_DIFF -->"\n+tail-sentinel'
    text = _injected_task_text(embedded)
    cleaned, omitted, truncated = bridge._strip_task_diff(text, "99-sample.md")
    assert "tail-sentinel" not in cleaned
    assert "_TASK_DIFF_END" not in cleaned
    assert "Some working content." in cleaned
    assert omitted > 0
    assert truncated is False


def test_extract_diff_present():
    text = _task_text("diff --git a/x b/x\n+new line")
    out = bridge.extract_task_diff(text)
    assert "diff --git a/x b/x" in out
    assert "+new line" in out


def test_extract_diff_absent_returns_empty():
    assert bridge.extract_task_diff("# Task 99: no diff here\n") == ""


def test_extract_diff_multiple_blocks_joined():
    text = (
        "<!-- BEGIN_GIT_DIFF -->\nhunk-one\n<!-- END_GIT_DIFF -->\n"
        "middle\n"
        "<!-- BEGIN_GIT_DIFF -->\nhunk-two\n<!-- END_GIT_DIFF -->\n"
    )
    out = bridge.extract_task_diff(text)
    assert "hunk-one" in out
    assert "hunk-two" in out


def test_extract_diff_unclosed_cuts_to_eof():
    text = "<!-- BEGIN_GIT_DIFF -->\npartial hunk, no end"
    out = bridge.extract_task_diff(text)
    assert "partial hunk" in out


def test_build_diff_attach_resolved_with_diff(monkeypatch, tmp_path):
    target = tmp_path / "99-sample.md"
    target.write_text(_task_text("+added"), encoding="utf-8")
    monkeypatch.setattr(
        bridge, "_resolve_task_file", lambda tid, project_root=None: target
    )
    monkeypatch.setattr(bridge, "_workspace_root", lambda: tmp_path)
    out = bridge.build_diff_attach("99")
    assert "+added" in out


def test_build_diff_attach_no_diff_returns_inline_empty_note(monkeypatch, tmp_path):
    # Re-QA repair: stderr is invisible to the model, so an empty diff
    # returns an inline EMPTY note (never silent "") with the remedy.
    target = tmp_path / "99-sample.md"
    target.write_text("# Task 99: no diff\n", encoding="utf-8")
    monkeypatch.setattr(
        bridge, "_resolve_task_file", lambda tid, project_root=None: target
    )
    out = bridge.build_diff_attach("99")
    assert "EMPTY" in out
    assert "stage_and_inject_diff" in out


def test_build_diff_attach_unresolvable_returns_inline_note(monkeypatch):
    # Re-QA repair: unresolvable file returns an inline UNAVAILABLE
    # note (never silent "") naming project_root as the remedy.
    monkeypatch.setattr(
        bridge, "_resolve_task_file", lambda tid, project_root=None: None
    )
    out = bridge.build_diff_attach("nope")
    assert "UNAVAILABLE" in out
    assert "project_root" in out


def test_build_diff_attach_over_cap_truncates(monkeypatch, tmp_path):
    target = tmp_path / "99-sample.md"
    target.write_text(_task_text("x" * 50000), encoding="utf-8")
    monkeypatch.setattr(
        bridge, "_resolve_task_file", lambda tid, project_root=None: target
    )
    monkeypatch.setattr(bridge, "_workspace_root", lambda: tmp_path)
    monkeypatch.setattr(bridge, "_TASK_DIFF_CAP", 100)
    out = bridge.build_diff_attach("99")
    assert "truncated" in out
    assert len(out) < 50000


def test_build_diff_attach_truncation_note_is_unverifiable(monkeypatch, tmp_path):
    # Issue 14: the Brain has zero tool calls, so the truncation note must
    # order UNVERIFIABLE-not-REJECTED and address the pull path to the
    # Hands — never instruct the Brain to pull via read_file itself.
    target = tmp_path / "99-sample.md"
    target.write_text(_task_text("x" * 50000), encoding="utf-8")
    monkeypatch.setattr(
        bridge, "_resolve_task_file", lambda tid, project_root=None: target
    )
    monkeypatch.setattr(bridge, "_workspace_root", lambda: tmp_path)
    monkeypatch.setattr(bridge, "_TASK_DIFF_CAP", 100)
    out = bridge.build_diff_attach("99")
    assert "UNVERIFIABLE" in out
    assert "NEVER emit REJECTED" in out
    assert "no file tools" in out
    assert "Hands will" in out and "read_file" in out


def test_extract_diff_empty_pair_yields_empty():
    text = "<!-- BEGIN_GIT_DIFF --><!-- END_GIT_DIFF -->\n"
    assert bridge.extract_task_diff(text) == ""


def test_build_diff_attach_breaks_embedded_fences(monkeypatch, tmp_path):
    target = tmp_path / "99-sample.md"
    target.write_text(_task_text("line\n```evil\nline"), encoding="utf-8")
    monkeypatch.setattr(
        bridge, "_resolve_task_file", lambda tid, project_root=None: target
    )
    monkeypatch.setattr(bridge, "_workspace_root", lambda: tmp_path)
    out = bridge.build_diff_attach("99")
    assert "```evil" not in out
    assert "evil" in out


def test_failsafe_qa_prompt_attaches_without_flag(monkeypatch, tmp_path):
    target = tmp_path / "99-sample.md"
    target.write_text(_task_text("+added"), encoding="utf-8")
    monkeypatch.setattr(
        bridge, "_resolve_task_file", lambda tid, project_root=None: target
    )
    monkeypatch.setattr(bridge, "_workspace_root", lambda: tmp_path)
    out = bridge._failsafe_qa_attach("QA engineer, adversarial review please", "99")
    assert "+added" in out


def test_failsafe_normal_prompt_stays_empty(monkeypatch, tmp_path):
    target = tmp_path / "99-sample.md"
    target.write_text(_task_text("+added"), encoding="utf-8")
    monkeypatch.setattr(
        bridge, "_resolve_task_file", lambda tid, project_root=None: target
    )
    assert bridge._failsafe_qa_attach("fix the login bug", "99") == ""


def _mk_project(tmp_path, name="proj"):
    proj = tmp_path / name
    lane = proj / "tasks" / "qa"
    lane.mkdir(parents=True)
    (lane / "999-sample.md").write_text(
        _task_text("+via-project-root"), encoding="utf-8"
    )
    return proj


def test_resolve_task_file_honors_project_root(monkeypatch, tmp_path):
    proj = _mk_project(tmp_path)
    empty = tmp_path / "empty"
    empty.mkdir()
    monkeypatch.setattr(bridge, "_workspace_root", lambda: empty)
    found = bridge._resolve_task_file("999", project_root=str(proj))
    assert found is not None and found.name == "999-sample.md"
    assert bridge._resolve_task_file("999") is None


def test_resolve_task_file_project_root_without_tasks_falls_back(monkeypatch, tmp_path):
    lane = tmp_path / "tasks" / "qa"
    lane.mkdir(parents=True)
    (lane / "999-sample.md").write_text(_task_text("+via-workspace"), encoding="utf-8")
    monkeypatch.setattr(bridge, "_workspace_root", lambda: tmp_path)
    bare = tmp_path / "bare"
    bare.mkdir()
    found = bridge._resolve_task_file("999", project_root=str(bare))
    assert found is not None and found.name == "999-sample.md"


def test_build_diff_attach_via_project_root(monkeypatch, tmp_path):
    proj = _mk_project(tmp_path)
    empty = tmp_path / "empty"
    empty.mkdir()
    monkeypatch.setattr(bridge, "_workspace_root", lambda: empty)
    out = bridge.build_diff_attach("999", project_root=str(proj))
    assert "+via-project-root" in out


def test_build_diff_attach_unresolvable_says_so(monkeypatch, capsys):
    monkeypatch.setenv("BRAIN_DEBUG", "1")
    monkeypatch.setattr(
        bridge, "_resolve_task_file", lambda tid, project_root=None: None
    )
    out = bridge.build_diff_attach("nope")
    assert "UNAVAILABLE" in out  # inline note for the model, not ""
    assert "unresolvable" in capsys.readouterr().err  # stderr kept too


def test_build_diff_attach_empty_diff_says_so(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("BRAIN_DEBUG", "1")
    target = tmp_path / "99-sample.md"
    target.write_text("# Task 99: no diff\n", encoding="utf-8")
    monkeypatch.setattr(
        bridge, "_resolve_task_file", lambda tid, project_root=None: target
    )
    out = bridge.build_diff_attach("99")
    assert "EMPTY" in out  # inline note for the model, not ""
    assert "no Factual Git Diff block" in capsys.readouterr().err


def _git_section(
    path: str,
    *,
    added_lines: list[str] | None = None,
    removed_lines: list[str] | None = None,
    new_file: bool = False,
    deleted_file: bool = False,
    binary: bool = False,
) -> str:
    """Build one synthetic unified git diff section for attach tests."""
    lines = [f"diff --git a/{path} b/{path}"]
    if new_file:
        lines.append("new file mode 100644")
    if deleted_file:
        lines.append("deleted file mode 100644")
    lines.append("index 1111111..2222222 100644")
    if binary:
        lines.append(f"Binary files /dev/null and b/{path} differ")
        return "\n".join(lines) + "\n"
    lines.append("--- /dev/null" if new_file else f"--- a/{path}")
    lines.append("+++ /dev/null" if deleted_file else f"+++ b/{path}")
    lines.append("@@ -1,1 +1,1 @@")
    for line in removed_lines or []:
        lines.append(f"-{line}")
    for line in added_lines or []:
        lines.append(f"+{line}")
    return "\n".join(lines) + "\n"


def _git_rename_section(
    old_path: str,
    new_path: str,
    *,
    similarity: int,
    added_lines: list[str] | None = None,
    removed_lines: list[str] | None = None,
) -> str:
    """Build one synthetic git rename section with explicit similarity index."""
    lines = [
        f"diff --git a/{old_path} b/{new_path}",
        f"similarity index {similarity}%",
        f"rename from {old_path}",
        f"rename to {new_path}",
    ]
    if added_lines or removed_lines:
        lines.extend(
            [
                "index 1111111..2222222 100644",
                f"--- a/{old_path}",
                f"+++ b/{new_path}",
                "@@ -1,1 +1,1 @@",
            ]
        )
        for line in removed_lines or []:
            lines.append(f"-{line}")
        for line in added_lines or []:
            lines.append(f"+{line}")
    return "\n".join(lines) + "\n"


def test_summarize_generated_diff_summarizes_lockfile_harness_and_archive_renames_keeping_code_verbatim(
    monkeypatch, tmp_path
):
    """Lockfiles, harnesses/ copies, and R098-R100 archive renames summarize while code/docs/tests stay verbatim."""
    raw_diff = (
        _git_section(
            "mcp-brain-bridge/uv.lock",
            added_lines=[f'package = "dep-{i}"' for i in range(40)],
            removed_lines=[f'package = "old-{i}"' for i in range(10)],
        )
        + _git_section(
            "harnesses/codex/skills/code-search/SKILL.md",
            added_lines=[f"generated harness line {i}" for i in range(30)],
            new_file=True,
        )
        + _git_rename_section(
            "tasks/completed/510-old.md",
            "tasks/archive/510-old.md",
            similarity=98,
            added_lines=["**File:** `tasks/archive/510-old.md`"],
            removed_lines=["**File:** `tasks/completed/510-old.md`"],
        )
        + _git_rename_section(
            "tasks/completed/511-exact.md",
            "tasks/archive/511-exact.md",
            similarity=100,
        )
        + _git_section(
            "mcp-brain-bridge/server.py",
            added_lines=["HAND_AUTHORED_CODE_SENTINEL = True"],
        )
        + _git_section(
            "docs/architecture.md",
            added_lines=["HAND_AUTHORED_DOC_SENTINEL"],
        )
        + _git_section(
            "tests/test_sample.py",
            added_lines=["assert HAND_AUTHORED_TEST_SENTINEL"],
        )
    )
    target = tmp_path / "525-sample.md"
    target.write_text(_injected_task_text(raw_diff), encoding="utf-8")
    monkeypatch.setattr(bridge, "_resolve_task_file", lambda tid, project_root=None: target)
    monkeypatch.setattr(bridge, "_workspace_root", lambda: tmp_path)

    attached = bridge.build_diff_attach("525")
    failsafe = bridge._failsafe_qa_attach("[QA Engineer], adversarial testing", "525")
    cand = bridge._diff_candidate("525")

    for surface in (attached, failsafe, cand["text"]):
        assert "[generated-diff-summary: 4 file(s) summarized" in surface
        assert "M\tmcp-brain-bridge/uv.lock | +40/-10 lines | sha256=" in surface
        assert "A\tharnesses/codex/skills/code-search/SKILL.md | +30/-0 lines | sha256=" in surface
        assert "R098\ttasks/completed/510-old.md -> tasks/archive/510-old.md | +1/-1 lines | sha256=" in surface
        assert "R100\ttasks/completed/511-exact.md -> tasks/archive/511-exact.md | +0/-0 lines | sha256=" in surface
        # Summarized bodies must not leak raw generated lines.
        assert 'package = "dep-39"' not in surface
        assert "generated harness line 29" not in surface
        # Hand-authored code, docs, and tests stay verbatim.
        assert "HAND_AUTHORED_CODE_SENTINEL = True" in surface
        assert "HAND_AUTHORED_DOC_SENTINEL" in surface
        assert "assert HAND_AUTHORED_TEST_SENTINEL" in surface


def test_large_generated_diff_stays_well_below_400k_cap_without_truncating_hand_code(
    monkeypatch, tmp_path
):
    """A >450k raw diff of lockfile, harnesses, and archive moves shrinks well below 400k."""
    big_lock = _git_section(
        "uv.lock",
        added_lines=[f'sha256 = "{"a" * 80}-{i}"' for i in range(2500)],
    )
    big_harness = _git_section(
        "harnesses/claude/AGENTS.md",
        added_lines=[f"generated prompt line {i:04d} " + ("x" * 90) for i in range(2200)],
    )
    big_archive = _git_rename_section(
        "tasks/completed/519-release.md",
        "tasks/archive/519-release.md",
        similarity=99,
        added_lines=["archive header line " + ("y" * 80) for _ in range(10)],
        removed_lines=["completed header line " + ("z" * 80) for _ in range(10)],
    )
    hand_code = _git_section(
        "mcp-brain-bridge/server.py",
        added_lines=["CRITICAL_HAND_EDIT_AFTER_GENERATED_FILES = 42"],
    )
    raw_diff = big_lock + big_harness + big_archive + hand_code
    assert len(raw_diff) > 450_000

    target = tmp_path / "525-large.md"
    target.write_text(_injected_task_text(raw_diff), encoding="utf-8")
    monkeypatch.setattr(bridge, "_resolve_task_file", lambda tid, project_root=None: target)
    monkeypatch.setattr(bridge, "_workspace_root", lambda: tmp_path)

    attached = bridge.build_diff_attach("525")
    cand = bridge._diff_candidate("525")
    assert len(attached) < 20_000
    assert len(cand["text"]) < 20_000
    assert "truncated" not in attached.lower()
    assert "CRITICAL_HAND_EDIT_AFTER_GENERATED_FILES = 42" in attached
    assert "CRITICAL_HAND_EDIT_AFTER_GENERATED_FILES = 42" in cand["text"]


def test_summarize_generated_diff_guards_non_rename_archive_embedded_diff_hash_sensitivity_and_opt_out(
    monkeypatch, tmp_path
):
    """Non-rename or <98% archive edits stay verbatim, embedded diff --git never splits, equal-delta hash changes, and env opt-out restores raw."""
    # Direct edit and low-similarity rename under tasks/archive/ MUST stay verbatim.
    archive_edit = _git_section(
        "tasks/archive/100-old.md",
        added_lines=["DIRECT_ARCHIVE_EDIT_SENTINEL"],
    )
    low_sim_rename = _git_rename_section(
        "tasks/completed/101-old.md",
        "tasks/archive/101-old.md",
        similarity=95,
        added_lines=["LOW_SIM_ARCHIVE_SENTINEL"],
    )
    # Move OUT of harnesses/ into hand-authored agents/ MUST stay verbatim.
    harness_escape = _git_rename_section(
        "harnesses/codex/prompt.md",
        "agents/prompt.md",
        similarity=99,
        added_lines=["HARNESS_ESCAPE_SENTINEL"],
    )
    # Embedded 'diff --git' text inside a code hunk must not confuse the splitter.
    embedded_hunk = _git_section(
        "mcp-brain-bridge/server.py",
        added_lines=[
            'SAMPLE = "diff --git a/uv.lock b/uv.lock"',
            "EMBEDDED_HUNK_TAIL_SENTINEL = True",
        ],
    )
    unmatched_raw = archive_edit + low_sim_rename + harness_escape + embedded_hunk
    assert bridge.summarize_generated_diff(unmatched_raw) == unmatched_raw

    # Two uv.lock patches with identical +1/-1 counts must yield distinct summary digests.
    lock_v1 = _git_section("uv.lock", added_lines=['version = "1.0.1"'], removed_lines=['version = "1.0.0"'])
    lock_v2 = _git_section("uv.lock", added_lines=['version = "1.0.2"'], removed_lines=['version = "1.0.0"'])
    sum_v1 = bridge.summarize_generated_diff(lock_v1)
    sum_v2 = bridge.summarize_generated_diff(lock_v2)
    assert sum_v1 != sum_v2
    assert "sha256=" in sum_v1 and "sha256=" in sum_v2

    # Env opt-out BRAIN_DIFF_SUMMARIZE_GENERATED=0 restores raw unsummarized diff.
    target = tmp_path / "525-optout.md"
    target.write_text(_injected_task_text(lock_v1), encoding="utf-8")
    monkeypatch.setattr(bridge, "_resolve_task_file", lambda tid, project_root=None: target)
    monkeypatch.setattr(bridge, "_workspace_root", lambda: tmp_path)
    monkeypatch.setenv("BRAIN_DIFF_SUMMARIZE_GENERATED", "0")
    raw_attached = bridge.build_diff_attach("525")
    assert "[generated-diff-summary:" not in raw_attached
    assert 'version = "1.0.1"' in raw_attached


def test_task_and_diff_candidates_resolve_rel_against_explicit_project_root(
    monkeypatch, tmp_path
):
    """Multi-project relay labels keep tasks/qa/... instead of collapsing to basename."""
    hq_root = tmp_path / "hq"
    hq_root.mkdir()
    ext_root = tmp_path / "external-project"
    qa_dir = ext_root / "tasks" / "qa"
    qa_dir.mkdir(parents=True)
    task_file = qa_dir / "901-external-task.md"
    diff_body = _git_section("src/app.py", added_lines=["VALUE = 1"])
    task_file.write_text(_injected_task_text(diff_body), encoding="utf-8")

    monkeypatch.setattr(bridge, "_workspace_root", lambda: hq_root)
    monkeypatch.setattr(
        bridge, "_resolve_task_file", lambda tid, project_root=None: task_file
    )

    task_cand = bridge._task_candidate("901", project_root=str(ext_root))
    diff_cand = bridge._diff_candidate("901", project_root=str(ext_root))
    assert task_cand is not None
    assert task_cand["path"] == "tasks/qa/901-external-task.md"
    assert diff_cand["path"] == "tasks/qa/901-external-task.md"
    assert "tasks/qa/901-external-task.md" in diff_cand["open_line"]

    # _build_task_attach and build_diff_attach honor explicit project_root too.
    assert "tasks/qa/901-external-task.md" in bridge._build_task_attach("901", project_root=str(ext_root))
    assert "tasks/qa/901-external-task.md" in bridge.build_diff_attach("901", project_root=str(ext_root))

    # Outside project_root falls back cleanly to bare basename.
    other_root = tmp_path / "other"
    other_root.mkdir()
    outside_task = bridge._task_candidate("901", project_root=str(other_root))
    outside_diff = bridge._diff_candidate("901", project_root=str(other_root))
    assert outside_task is not None and outside_task["path"] == "901-external-task.md"
    assert outside_diff["path"] == "901-external-task.md"

    # project_root=None falls back to _workspace_root().
    none_task = bridge._task_candidate("901", project_root=None)
    assert none_task is not None and none_task["path"] == "901-external-task.md"



"""Offline tests for the passive friction sensor, digest, and HQ exporter."""

from __future__ import annotations

import json
import os
import stat
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "mcp-context-server"))

import friction_sensor as fs  # noqa: E402


SECRETS = (
    "bv_tok_secret123456",
    "ghp_abcdefghijklmnopqrstuvwxyz123456",
    "Bearer supersecrettoken999",
)
FIXED_TS = datetime(2026, 12, 27, 10, 0, 0, tzinfo=timezone.utc)
APPROVAL_TS = "2026-12-27T10:00:00Z"


class _Clock:
    """Injectable UTC clock for deterministic sensor tests."""

    def __init__(self, when: datetime) -> None:
        self.when = when

    def __call__(self) -> datetime:
        return self.when

    def advance(self, **delta: float) -> None:
        self.when = self.when + timedelta(**delta)


class _GhRunner:
    """Offline GitHub CLI fake that records argv and inspects --body-file."""

    def __init__(
        self,
        *,
        list_payload: str = "[]",
        list_rc: int = 0,
        create_rc: int = 0,
        create_out: str = "https://github.com/owner/target/issues/7\n",
        create_err: str = "",
    ) -> None:
        self.calls: list[tuple[list[str], Path, float]] = []
        self.list_payload = list_payload
        self.list_rc = list_rc
        self.create_rc = create_rc
        self.create_out = create_out
        self.create_err = create_err
        self.body_text = ""
        self.body_mode = 0
        self.body_rel = ""

    def __call__(self, argv, cwd: Path, timeout: float) -> tuple[int, str, str]:
        args = list(argv)
        self.calls.append((args, Path(cwd), timeout))
        if args[:3] == ["gh", "issue", "list"]:
            return self.list_rc, self.list_payload, ""
        if args[:3] == ["gh", "issue", "create"]:
            rel = args[args.index("--body-file") + 1]
            body_path = Path(cwd) / rel
            self.body_rel = rel
            self.body_text = body_path.read_text(encoding="utf-8")
            self.body_mode = stat.S_IMODE(body_path.stat().st_mode)
            return self.create_rc, self.create_out, self.create_err
        raise AssertionError(f"unexpected gh argv: {args}")

    def create_calls(self) -> list[list[str]]:
        return [call[0] for call in self.calls if call[0][:3] == ["gh", "issue", "create"]]


def _export_kwargs(**overrides):
    payload = {
        "hq_repo": "owner/target",
        "downstream_project": "demo-app",
        "retrospective_id": "retro_1",
        "evidence_ref": "tasks/completed/1-demo.md:12",
        "short_finding": "QA rejection recurred during audit",
        "session_window": "Tasks 1 to 2",
        "downstream_version": "1.0.0",
        "refinement_sketch": "Before: silent bounce. After: record rework.",
        "expected_impact": "Fewer repeated QA bounces",
        "risk_level": "Med",
        "manager_approved": True,
        "approval_timestamp": APPROVAL_TS,
        "duplicate_check_confirmed": True,
        "dry_run": False,
        "env": {},
    }
    payload.update(overrides)
    return payload


def test_record_friction_event_happy_redaction_and_permissions(tmp_path: Path) -> None:
    clock = _Clock(FIXED_TS)
    long_summary = (
        "Relay paused with "
        + " ".join(SECRETS)
        + " "
        + ("x" * 400)
    )
    record = fs.record_friction_event_data(
        tmp_path,
        category="relay_pause",
        summary=long_summary,
        evidence_ref="tasks/completed/1-demo.md:4",
        task_id="1",
        severity="high",
        source="hands",
        details={"note": SECRETS[0]},
        clock=clock,
    )
    log_path = tmp_path / "tasks" / ".sessions" / "friction-sensors.jsonl"
    assert log_path.is_file()
    assert stat.S_IMODE(log_path.stat().st_mode) == 0o600
    assert record["ts"] == "2026-12-27T10:00:00Z"
    assert record["fingerprint"].startswith("fp_")
    assert len(record["fingerprint"]) == 15
    int(record["fingerprint"][3:], 16)
    assert len(record["summary"]) <= 280
    stored = log_path.read_text(encoding="utf-8")
    for secret in ("bv_tok_secret123456", "ghp_abcdefghijklmnopqrstuvwxyz123456", "supersecrettoken999"):
        assert secret not in stored
        assert secret not in record["summary"]
    assert "[REDACTED]" in stored


def test_record_friction_event_rejects_invalid_inputs_and_symlink_escape(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        fs.record_friction_event_data(tmp_path, category="not-a-category", summary="ok")
    with pytest.raises(ValueError):
        fs.record_friction_event_data(
            tmp_path, category="tool_error", summary="ok", severity="critical"
        )
    with pytest.raises(ValueError):
        fs.record_friction_event_data(tmp_path, category="tool_error", summary="   ")

    outside = tmp_path / "outside"
    outside.mkdir()
    sessions_link_root = tmp_path / "link-sessions"
    (sessions_link_root / "tasks").mkdir(parents=True)
    os.symlink(outside, sessions_link_root / "tasks" / ".sessions")
    with pytest.raises(PermissionError):
        fs.record_friction_event_data(
            sessions_link_root, category="tool_error", summary="should not write"
        )
    assert list(outside.iterdir()) == []

    file_link_root = tmp_path / "link-file"
    sessions = file_link_root / "tasks" / ".sessions"
    sessions.mkdir(parents=True)
    escaped = outside / "escaped.jsonl"
    os.symlink(escaped, sessions / "friction-sensors.jsonl")
    with pytest.raises(PermissionError):
        fs.record_friction_event_data(
            file_link_root, category="tool_error", summary="should not write"
        )
    assert not escaped.exists()


def test_build_retrospective_digest_aggregates_caps_7_and_skips_corrupt_lines(
    tmp_path: Path,
) -> None:
    sessions = tmp_path / "tasks" / ".sessions"
    sessions.mkdir(parents=True)
    lines = []
    categories = [
        "qa_rejection",
        "review_rejection",
        "rework_bounce",
        "rule_violation",
        "relay_pause",
        "relay_timeout",
        "ack_warning",
        "clarification_halt",
        "tool_error",
    ]
    for index, category in enumerate(categories, start=1):
        lines.append(
            json.dumps(
                {
                    "ts": f"2026-12-27T10:0{index}:00Z",
                    "category": category,
                    "severity": "high" if index < 4 else "med",
                    "source": "hands",
                    "task_id": str(index),
                    "evidence_ref": f"tasks/completed/{index}-demo.md:{index}",
                    "summary": f"Distinct friction group {index}",
                    "fingerprint": f"fp_{index:012x}"[-15:],
                }
            )
        )
    lines.insert(3, "{not-json")
    (sessions / "friction-sensors.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")

    completed = tmp_path / "tasks" / "completed"
    completed.mkdir(parents=True)
    (completed / "21-pre-diff.md").write_text(
        "# Task 21\n\nVERDICT: QA_REJECTED\n\n<!-- BEGIN_GIT_DIFF -->\nclean\n<!-- END_GIT_DIFF -->\n",
        encoding="utf-8",
    )
    (completed / "22-diff-only.md").write_text(
        "# Task 22\n\nNo rejection above the marker.\n\n<!-- BEGIN_GIT_DIFF -->\nVERDICT: QA_REJECTED\n<!-- END_GIT_DIFF -->\n",
        encoding="utf-8",
    )
    (tmp_path / "CHANGELOG.md").write_text(
        "# Changelog\n\n- fix: repaired a repeated workflow bounce\n",
        encoding="utf-8",
    )

    digest = fs.build_retrospective_digest_data(
        tmp_path, window_tasks=7, include_changelog=True, clock=_Clock(FIXED_TS)
    )
    assert digest["corrupt_lines_skipped"] == 1
    assert len(digest["findings"]) <= 7
    cited = [
        row
        for row in digest["findings"]
        if row["evidence_ref"] == "tasks/completed/21-pre-diff.md:3"
    ]
    assert cited, digest["findings"]
    assert all(
        row["evidence_ref"] != "tasks/completed/22-diff-only.md:7" for row in digest["findings"]
    )
    assert all("22-diff-only" not in row["evidence_ref"] for row in digest["findings"])
    hints = {row["scope_hint"] for row in digest["findings"]}
    assert "systemic_candidate" in hints
    assert "local" in hints
    cap = digest["export_cap_status"]
    assert cap["batches_in_last_7d"] == 0
    assert cap["remaining_batches_7d"] == 1
    assert cap["max_issues_per_retro"] == 2


def test_export_hq_sensor_issue_gates_dedup_caps_and_workspace_body_file(
    tmp_path: Path,
) -> None:
    clock = _Clock(FIXED_TS)
    source = (REPO_ROOT / "mcp-context-server" / "friction_sensor.py").read_text(encoding="utf-8")
    governed = "mokhtarabadi/" + "cognitive-lead-hq"
    assert governed not in source

    missing = fs.export_hq_sensor_issue_data(
        tmp_path, **_export_kwargs(hq_repo="", dry_run=False), clock=clock, gh_runner=_GhRunner()
    )
    assert missing["code"] == "HQ_REPO_REQUIRED"
    flag_runner = _GhRunner()
    flag_like = fs.export_hq_sensor_issue_data(
        tmp_path,
        **_export_kwargs(hq_repo="--help/repo", dry_run=False),
        clock=clock,
        gh_runner=flag_runner,
    )
    assert flag_like["status"] == "INVALID_PAYLOAD"
    assert flag_like["code"] == "HQ_REPO_REQUIRED"
    assert flag_runner.calls == []
    hidden_runner = _GhRunner()
    hidden = fs.export_hq_sensor_issue_data(
        tmp_path,
        **_export_kwargs(hq_repo=".hidden/repo", dry_run=False),
        clock=clock,
        gh_runner=hidden_runner,
    )
    assert hidden["status"] == "INVALID_PAYLOAD"
    assert hidden["code"] == "HQ_REPO_REQUIRED"
    assert hidden_runner.calls == []
    env_runner = _GhRunner()
    env_dry = fs.export_hq_sensor_issue_data(
        tmp_path,
        **_export_kwargs(
            hq_repo="",
            dry_run=True,
            manager_approved=False,
            duplicate_check_confirmed=False,
            env={"CL_HQ_REPO": "owner/env-target"},
        ),
        clock=clock,
        gh_runner=env_runner,
    )
    assert env_dry["hq_repo"] == "owner/env-target"
    assert env_dry["status"] == "DRY_RUN_READY"
    assert env_runner.create_calls() == []
    traversal_runner = _GhRunner()
    traversal = fs.export_hq_sensor_issue_data(
        tmp_path,
        **_export_kwargs(hq_repo="../bad/repo", dry_run=False),
        clock=clock,
        gh_runner=traversal_runner,
    )
    assert traversal["status"] == "INVALID_PAYLOAD"
    assert traversal_runner.calls == []

    bare_runner = _GhRunner()
    bare = fs.export_hq_sensor_issue_data(
        tmp_path,
        **_export_kwargs(evidence_ref="no-line-number"),
        clock=clock,
        gh_runner=bare_runner,
    )
    assert bare["code"] == "INVALID_PAYLOAD" or bare["status"] == "INVALID_PAYLOAD"
    empty_sketch = fs.export_hq_sensor_issue_data(
        tmp_path,
        **_export_kwargs(refinement_sketch=""),
        clock=clock,
        gh_runner=bare_runner,
    )
    assert empty_sketch["status"] == "INVALID_PAYLOAD"
    bad_risk = fs.export_hq_sensor_issue_data(
        tmp_path,
        **_export_kwargs(risk_level="Critical"),
        clock=clock,
        gh_runner=bare_runner,
    )
    assert bad_risk["status"] == "INVALID_PAYLOAD"
    assert bare_runner.calls == []

    unapproved_runner = _GhRunner()
    unapproved = fs.export_hq_sensor_issue_data(
        tmp_path,
        **_export_kwargs(manager_approved=False, approval_timestamp="", dry_run=False),
        clock=clock,
        gh_runner=unapproved_runner,
    )
    assert unapproved["code"] == "MANAGER_APPROVAL_REQUIRED"
    assert unapproved_runner.create_calls() == []

    dry_runner = _GhRunner()
    dry = fs.export_hq_sensor_issue_data(
        tmp_path,
        **_export_kwargs(dry_run=True, manager_approved=False, duplicate_check_confirmed=False),
        clock=clock,
        gh_runner=dry_runner,
    )
    assert dry["status"] == "DRY_RUN_READY"
    assert dry["title"].startswith("[sensor:demo-app] fp_")
    assert "github.com/owner/target/issues?q=" in dry["dedup_search_url"]
    for heading in (
        "## 1. Root-Cause Evidence",
        "## 2. Session Window & Downstream Version",
        "## 3. Proposed Refinement (Before -> After)",
        "## 4. Expected Impact & Risk Level",
        "## 5. Dedup Verification & Downstream Manager Approval",
    ):
        assert heading in dry["body_preview"]
    assert dry_runner.calls[0][0] == [
        "gh",
        "issue",
        "list",
        "--repo",
        "owner/target",
        "--state",
        "open",
        "--search",
        dry["fingerprint"],
        "--json",
        "number,title",
    ]
    assert dry_runner.create_calls() == []
    export_log = tmp_path / "tasks" / ".sessions" / "hq-sensor-exports.jsonl"
    assert not export_log.exists()

    fingerprint = dry["fingerprint"]
    dup_runner = _GhRunner(
        list_payload=json.dumps(
            [{"number": 42, "title": f"[sensor:demo-app] {fingerprint} finding"}]
        )
    )
    duplicate = fs.export_hq_sensor_issue_data(
        tmp_path, **_export_kwargs(dry_run=False), clock=clock, gh_runner=dup_runner
    )
    assert duplicate["status"] == "SKIPPED_DUPLICATE"
    assert dup_runner.create_calls() == []
    logged = json.loads(export_log.read_text(encoding="utf-8").splitlines()[-1])
    assert logged["action"] == "skipped_duplicate"
    assert logged["existing_issue_number"] == 42

    confirm_runner = _GhRunner()
    unconfirmed = fs.export_hq_sensor_issue_data(
        tmp_path,
        **_export_kwargs(duplicate_check_confirmed=False, dry_run=False),
        clock=clock,
        gh_runner=confirm_runner,
    )
    assert unconfirmed["code"] == "DUPLICATE_CONFIRMATION_REQUIRED"
    assert confirm_runner.create_calls() == []

    create_runner = _GhRunner()
    created = fs.export_hq_sensor_issue_data(
        tmp_path,
        **_export_kwargs(
            evidence_ref="tasks/completed/3-demo.md:8",
            short_finding="First approved sensor finding",
        ),
        clock=clock,
        gh_runner=create_runner,
    )
    assert created["status"] == "CREATED"
    create_argv = create_runner.create_calls()[0]
    assert "--body" not in create_argv
    assert "--body-file" in create_argv
    assert create_runner.body_rel.startswith("tasks/.sessions/")
    assert create_runner.body_mode == 0o600
    assert "## 1. Root-Cause Evidence" in create_runner.body_text
    assert "## 5. Dedup Verification & Downstream Manager Approval" in create_runner.body_text
    assert not (tmp_path / create_runner.body_rel).exists()
    created_log = json.loads(export_log.read_text(encoding="utf-8").splitlines()[-1])
    assert created_log["action"] == "created"
    assert created_log["issue_url"].startswith("https://github.com/")

    second_runner = _GhRunner(create_out="https://github.com/owner/target/issues/8\n")
    second = fs.export_hq_sensor_issue_data(
        tmp_path,
        **_export_kwargs(
            evidence_ref="tasks/completed/4-demo.md:9",
            short_finding="Second approved sensor finding",
        ),
        clock=clock,
        gh_runner=second_runner,
    )
    assert second["status"] == "CREATED"
    third_runner = _GhRunner()
    third = fs.export_hq_sensor_issue_data(
        tmp_path,
        **_export_kwargs(
            evidence_ref="tasks/completed/5-demo.md:10",
            short_finding="Third approved sensor finding",
        ),
        clock=clock,
        gh_runner=third_runner,
    )
    assert third["code"] == "RETRO_CAP_REACHED"
    assert third_runner.create_calls() == []
    cap_log = json.loads(export_log.read_text(encoding="utf-8").splitlines()[-1])
    assert cap_log["action"] == "skipped_rate_cap"

    clock.advance(days=6, hours=23, minutes=59)
    window_runner = _GhRunner()
    blocked = fs.export_hq_sensor_issue_data(
        tmp_path,
        **_export_kwargs(
            retrospective_id="retro_2",
            evidence_ref="tasks/completed/6-demo.md:11",
            short_finding="Next retrospective finding",
        ),
        clock=clock,
        gh_runner=window_runner,
    )
    assert blocked["code"] == "PROJECT_7DAY_CAP_REACHED"
    assert window_runner.create_calls() == []
    window_log = json.loads(export_log.read_text(encoding="utf-8").splitlines()[-1])
    assert window_log["action"] == "skipped_rate_cap"

    clock.advance(minutes=2)
    open_runner = _GhRunner(create_out="https://github.com/owner/target/issues/9\n")
    opened = fs.export_hq_sensor_issue_data(
        tmp_path,
        **_export_kwargs(
            retrospective_id="retro_2",
            evidence_ref="tasks/completed/6-demo.md:11",
            short_finding="Next retrospective finding",
        ),
        clock=clock,
        gh_runner=open_runner,
    )
    assert opened["status"] == "CREATED"

    fail_runner = _GhRunner(
        create_rc=1,
        create_out="",
        create_err="create failed ghp_abcdefghijklmnopqrstuvwxyz123456",
    )
    failed = fs.export_hq_sensor_issue_data(
        tmp_path,
        **_export_kwargs(
            retrospective_id="retro_2",
            evidence_ref="tasks/completed/7-demo.md:12",
            short_finding="Create failure finding",
        ),
        clock=clock,
        gh_runner=fail_runner,
    )
    assert failed["code"] == "GH_CREATE_FAILED"
    assert fail_runner.body_rel
    assert not (tmp_path / fail_runner.body_rel).exists()
    error_log = export_log.read_text(encoding="utf-8")
    assert "ghp_abcdefghijklmnopqrstuvwxyz123456" not in error_log
    assert '"action": "error"' in error_log or '"action":"error"' in error_log


def test_single_governed_copy_of_hq_slug_outside_fragment_21() -> None:
    governed = "mokhtarabadi/" + "cognitive-lead-hq"
    roots = [
        REPO_ROOT / "mcp-context-server",
        REPO_ROOT / "mcp-brain-bridge",
        REPO_ROOT / "agents",
        REPO_ROOT / "skill-templates",
    ]
    hits: list[str] = []
    for root in roots:
        for path in root.rglob("*"):
            if path.suffix not in {".py", ".md"} or not path.is_file():
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            if governed in text:
                hits.append(str(path.relative_to(REPO_ROOT)))
    assert hits == []
    fragment = (REPO_ROOT / "prompts" / "fragments" / "21-self_improvement_protocol.md").read_text(
        encoding="utf-8"
    )
    assert governed in fragment


def _git_repo(root: Path) -> None:
    import subprocess

    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=root, check=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=root, check=True)


def _load_context_server():
    """Load mcp-context-server/server.py cleanly even under sibling service venvs."""
    import importlib.util

    # Sibling venvs (e.g. mcp-brain-bridge/.venv) may lack mcp-context-server's pathspec dep.
    if importlib.util.find_spec("pathspec") is None:
        context_lib = REPO_ROOT / "mcp-context-server" / ".venv" / "lib"
        if context_lib.is_dir():
            for site_pkg in sorted(context_lib.glob("python*/site-packages")):
                site_str = str(site_pkg)
                if site_pkg.is_dir() and site_str not in sys.path:
                    sys.path.append(site_str)

    server_path = REPO_ROOT / "mcp-context-server" / "server.py"
    spec = importlib.util.spec_from_file_location("context_server_friction", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _task_body(task_id: str, extra: str = "", submitted: str = "") -> str:
    submitted_line = f"**Submitted:** {submitted}\n" if submitted else ""
    return (
        f"# Task {task_id}: Demo\n\n"
        f"**File:** `tasks/in-progress/{task_id}-demo.md`\n"
        f"**Status:** in-progress\n"
        f"{submitted_line}\n"
        f"{extra}\n"
        "## Factual Git Diff\n\n"
        "<!-- BEGIN_GIT_DIFF -->\npending\n<!-- END_GIT_DIFF -->\n"
    )


def test_qa_transition_records_rework_bounce_only_on_resubmission(tmp_path: Path) -> None:
    import subprocess

    mod = _load_context_server()
    _git_repo(tmp_path)
    (tmp_path / "feature.py").write_text("x = 1\n", encoding="utf-8")
    task = tmp_path / "tasks" / "in-progress" / "41-demo.md"
    task.parent.mkdir(parents=True)
    task.write_text(_task_body("41"), encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-qm", "chore: seed"], cwd=tmp_path, check=True)

    first = mod.qa_transition(
        "tasks/in-progress/41-demo.md",
        modified_files=["feature.py"],
        project_root=str(tmp_path),
    )
    assert "QA transition complete" in first, first
    log_path = tmp_path / "tasks" / ".sessions" / "friction-sensors.jsonl"
    if log_path.exists():
        assert "rework_bounce" not in log_path.read_text(encoding="utf-8")

    qa_file = tmp_path / "tasks" / "qa" / "41-demo.md"
    moved = tmp_path / "tasks" / "in-progress" / "41-demo.md"
    qa_file.replace(moved)
    text = moved.read_text(encoding="utf-8").replace(
        "**File:** `tasks/qa/41-demo.md`",
        "**File:** `tasks/in-progress/41-demo.md`",
    )
    moved.write_text(text, encoding="utf-8")
    (tmp_path / "feature.py").write_text("x = 2\n", encoding="utf-8")

    second = mod.qa_transition(
        "tasks/in-progress/41-demo.md",
        modified_files=["feature.py"],
        project_root=str(tmp_path),
    )
    assert "QA transition complete" in second, second
    stored = log_path.read_text(encoding="utf-8")
    assert "rework_bounce" in stored
    assert "re-entered QA after prior submission" in stored


def test_qa_transition_remaps_relative_pre_move_task_path_in_modified_files(
    tmp_path: Path,
) -> None:
    """Passing tasks/in-progress/<task>.md in modified_files succeeds atomically."""
    import subprocess

    mod = _load_context_server()
    _git_repo(tmp_path)
    (tmp_path / "feature.py").write_text("x = 1\n", encoding="utf-8")
    task = tmp_path / "tasks" / "in-progress" / "523-demo.md"
    task.parent.mkdir(parents=True)
    task.write_text(_task_body("523"), encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-qm", "chore: seed"], cwd=tmp_path, check=True)

    (tmp_path / "feature.py").write_text("x = 2\n", encoding="utf-8")
    result = mod.qa_transition(
        "tasks/in-progress/523-demo.md",
        modified_files=["feature.py", "tasks/in-progress/523-demo.md"],
        project_root=str(tmp_path),
    )
    assert "QA transition complete" in result, result
    assert "Remapped task path" in result, result

    qa_file = tmp_path / "tasks" / "qa" / "523-demo.md"
    assert qa_file.exists()
    assert not task.exists()
    qa_text = qa_file.read_text(encoding="utf-8")
    assert "**File:** `tasks/qa/523-demo.md`" in qa_text
    assert "+x = 2" in qa_text
    staged = subprocess.run(
        ["git", "diff", "--cached", "--name-only"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    assert "feature.py" in staged
    assert "tasks/qa/523-demo.md" in staged


def test_qa_transition_remaps_absolute_and_dot_prefixed_pre_move_task_paths(
    tmp_path: Path,
) -> None:
    """Absolute and ./-prefixed pre-move task paths inside modified_files remap cleanly."""
    import subprocess

    mod = _load_context_server()
    _git_repo(tmp_path)
    (tmp_path / "app.py").write_text("v = 1\n", encoding="utf-8")
    task = tmp_path / "tasks" / "in-progress" / "524-abs.md"
    task.parent.mkdir(parents=True)
    task.write_text(_task_body("524"), encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-qm", "chore: seed"], cwd=tmp_path, check=True)

    (tmp_path / "app.py").write_text("v = 2\n", encoding="utf-8")
    result = mod.qa_transition(
        str(task),
        modified_files=[
            "app.py",
            str(task),
            "./tasks/in-progress/524-abs.md",
        ],
        project_root=str(tmp_path),
    )
    assert "QA transition complete" in result, result
    qa_file = tmp_path / "tasks" / "qa" / "524-abs.md"
    assert qa_file.exists()
    assert not task.exists()
    assert "+v = 2" in qa_file.read_text(encoding="utf-8")


def test_qa_transition_aborts_before_move_on_missing_modified_file(
    tmp_path: Path,
) -> None:
    """A missing path in modified_files aborts BEFORE any git mv, leaving task untouched."""
    import subprocess

    mod = _load_context_server()
    _git_repo(tmp_path)
    (tmp_path / "feature.py").write_text("x = 1\n", encoding="utf-8")
    task = tmp_path / "tasks" / "in-progress" / "525-missing.md"
    task.parent.mkdir(parents=True)
    original_body = _task_body("525")
    task.write_text(original_body, encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-qm", "chore: seed"], cwd=tmp_path, check=True)

    (tmp_path / "feature.py").write_text("x = 2\n", encoding="utf-8")
    result = mod.qa_transition(
        "tasks/in-progress/525-missing.md",
        modified_files=["feature.py", "does_not_exist.py"],
        project_root=str(tmp_path),
    )
    assert "aborted before lane move" in result, result
    assert "does_not_exist.py" in result, result
    assert task.exists()
    assert task.read_text(encoding="utf-8") == original_body
    assert not (tmp_path / "tasks" / "qa" / "525-missing.md").exists()
    staged = subprocess.run(
        ["git", "diff", "--cached", "--name-only"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    assert staged == "", staged


def test_qa_transition_allows_deleted_tracked_file_in_modified_files(
    tmp_path: Path,
) -> None:
    """A tracked file deleted from the worktree passes pre-validation and stages deletion."""
    import subprocess

    mod = _load_context_server()
    _git_repo(tmp_path)
    obsolete = tmp_path / "obsolete.py"
    obsolete.write_text("legacy = True\n", encoding="utf-8")
    task = tmp_path / "tasks" / "in-progress" / "526-delete.md"
    task.parent.mkdir(parents=True)
    task.write_text(_task_body("526"), encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-qm", "chore: seed"], cwd=tmp_path, check=True)

    obsolete.unlink()
    result = mod.qa_transition(
        "tasks/in-progress/526-delete.md",
        modified_files=["obsolete.py"],
        project_root=str(tmp_path),
    )
    assert "QA transition complete" in result, result
    qa_file = tmp_path / "tasks" / "qa" / "526-delete.md"
    assert qa_file.exists()
    assert "-legacy = True" in qa_file.read_text(encoding="utf-8")


def test_qa_transition_aborts_before_move_on_workspace_escape_or_flag_path(
    tmp_path: Path,
) -> None:
    """Workspace-escaping and flag-like entries in modified_files abort BEFORE git mv."""
    import subprocess

    mod = _load_context_server()
    _git_repo(tmp_path)
    task = tmp_path / "tasks" / "in-progress" / "527-guard.md"
    task.parent.mkdir(parents=True)
    task.write_text(_task_body("527"), encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-qm", "chore: seed"], cwd=tmp_path, check=True)

    escaped = mod.qa_transition(
        "tasks/in-progress/527-guard.md",
        modified_files=["../outside.py"],
        project_root=str(tmp_path),
    )
    assert "aborted before lane move" in escaped, escaped
    assert "escapes workspace" in escaped, escaped
    assert task.exists()
    assert not (tmp_path / "tasks" / "qa" / "527-guard.md").exists()

    flagged = mod.qa_transition(
        "tasks/in-progress/527-guard.md",
        modified_files=["--all"],
        project_root=str(tmp_path),
    )
    assert "aborted before lane move" in flagged, flagged
    assert "flag-like" in flagged, flagged
    assert task.exists()
    assert not (tmp_path / "tasks" / "qa" / "527-guard.md").exists()


def test_qa_transition_never_remaps_unrelated_missing_task_path(
    tmp_path: Path,
) -> None:
    """Another missing task path in modified_files is never remapped and aborts before move."""
    import subprocess

    mod = _load_context_server()
    _git_repo(tmp_path)
    task = tmp_path / "tasks" / "in-progress" / "528-active.md"
    task.parent.mkdir(parents=True)
    task.write_text(_task_body("528"), encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-qm", "chore: seed"], cwd=tmp_path, check=True)

    result = mod.qa_transition(
        "tasks/in-progress/528-active.md",
        modified_files=["tasks/in-progress/999-other.md"],
        project_root=str(tmp_path),
    )
    assert "aborted before lane move" in result, result
    assert "999-other.md" in result, result
    assert task.exists()
    assert not (tmp_path / "tasks" / "qa" / "528-active.md").exists()


def test_qa_transition_allows_already_staged_deletion_without_git_add_crash(
    tmp_path: Path,
) -> None:
    """An already-staged deletion (git rm) passes pre-validation without crashing git add."""
    import subprocess

    mod = _load_context_server()
    _git_repo(tmp_path)
    (tmp_path / "feature.py").write_text("x = 1\n", encoding="utf-8")
    obsolete = tmp_path / "obsolete.py"
    obsolete.write_text("legacy = True\n", encoding="utf-8")
    task = tmp_path / "tasks" / "in-progress" / "529-staged-del.md"
    task.parent.mkdir(parents=True)
    task.write_text(_task_body("529"), encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-qm", "chore: seed"], cwd=tmp_path, check=True)

    # Remove from both worktree and index so the path exists only in HEAD vs index diff.
    subprocess.run(["git", "rm", "-q", "obsolete.py"], cwd=tmp_path, check=True)
    (tmp_path / "feature.py").write_text("x = 2\n", encoding="utf-8")

    result = mod.qa_transition(
        "tasks/in-progress/529-staged-del.md",
        modified_files=["feature.py", "obsolete.py"],
        project_root=str(tmp_path),
    )
    assert "QA transition complete" in result, result
    assert "obsolete.py" in result, result
    qa_file = tmp_path / "tasks" / "qa" / "529-staged-del.md"
    assert qa_file.exists()
    assert not task.exists()
    qa_text = qa_file.read_text(encoding="utf-8")
    assert "+x = 2" in qa_text
    assert "-legacy = True" in qa_text


def test_qa_transition_aborts_before_move_on_untracked_gitignored_file(
    tmp_path: Path,
) -> None:
    """An untracked gitignored file in modified_files aborts BEFORE git mv."""
    import subprocess

    mod = _load_context_server()
    _git_repo(tmp_path)
    (tmp_path / ".gitignore").write_text("ignored.log\n", encoding="utf-8")
    task = tmp_path / "tasks" / "in-progress" / "530-ignored.md"
    task.parent.mkdir(parents=True)
    original_body = _task_body("530")
    task.write_text(original_body, encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-qm", "chore: seed"], cwd=tmp_path, check=True)

    (tmp_path / "ignored.log").write_text("noise\n", encoding="utf-8")
    result = mod.qa_transition(
        "tasks/in-progress/530-ignored.md",
        modified_files=["ignored.log"],
        project_root=str(tmp_path),
    )
    assert "aborted before lane move" in result, result
    assert "ignored by .gitignore" in result, result
    assert task.exists()
    assert task.read_text(encoding="utf-8") == original_body
    assert not (tmp_path / "tasks" / "qa" / "530-ignored.md").exists()
    staged = subprocess.run(
        ["git", "diff", "--cached", "--name-only"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    assert staged == "", staged


def test_qa_transition_reports_invalid_task_file_before_move_on_missing_markers(
    tmp_path: Path,
) -> None:
    """Missing task markers abort before lane move with invalid task file wording."""
    import subprocess

    mod = _load_context_server()
    _git_repo(tmp_path)
    task = tmp_path / "tasks" / "in-progress" / "531-malformed.md"
    task.parent.mkdir(parents=True)
    bad_body = "# Task 531: Bad\n\nNo File header or diff markers.\n"
    task.write_text(bad_body, encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-qm", "chore: seed"], cwd=tmp_path, check=True)

    result = mod.qa_transition(
        "tasks/in-progress/531-malformed.md",
        modified_files=[],
        project_root=str(tmp_path),
    )
    assert "invalid task file (aborted before lane move)" in result, result
    assert "invalid modified_files" not in result, result
    assert task.exists()
    assert task.read_text(encoding="utf-8") == bad_body
    assert not (tmp_path / "tasks" / "qa" / "531-malformed.md").exists()


def test_commit_and_clean_task_scans_pre_diff_friction_and_fails_soft(
    tmp_path: Path,
) -> None:
    import subprocess

    mod = _load_context_server()
    _git_repo(tmp_path)
    (tmp_path / "feature.py").write_text("x = 1\n", encoding="utf-8")
    task = tmp_path / "tasks" / "completed" / "42-demo.md"
    task.parent.mkdir(parents=True)
    task.write_text(
        "# Task 42: Demo\n\nVERDICT: QA_REJECTED\n\n"
        "<!-- BEGIN_GIT_DIFF -->\nclean\n<!-- END_GIT_DIFF -->\n",
        encoding="utf-8",
    )
    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
    result = mod.commit_and_clean_task(
        str(task), "fix: record passive friction", project_root=str(tmp_path)
    )
    assert "Success" in result, result
    stored = (tmp_path / "tasks" / ".sessions" / "friction-sensors.jsonl").read_text(
        encoding="utf-8"
    )
    assert "qa_rejection" in stored
    assert "tasks/completed/42-demo.md:" in stored

    diff_root = tmp_path / "diff-only"
    diff_root.mkdir()
    _git_repo(diff_root)
    (diff_root / "feature.py").write_text("x = 1\n", encoding="utf-8")
    diff_task = diff_root / "tasks" / "completed" / "43-demo.md"
    diff_task.parent.mkdir(parents=True)
    diff_task.write_text(
        "# Task 43: Demo\n\nNo rejection above the marker.\n\n"
        "<!-- BEGIN_GIT_DIFF -->\nVERDICT: QA_REJECTED\n<!-- END_GIT_DIFF -->\n",
        encoding="utf-8",
    )
    subprocess.run(["git", "add", "-A"], cwd=diff_root, check=True)
    diff_result = mod.commit_and_clean_task(
        str(diff_task), "fix: ignore diff mention", project_root=str(diff_root)
    )
    assert "Success" in diff_result, diff_result
    diff_log = diff_root / "tasks" / ".sessions" / "friction-sensors.jsonl"
    if diff_log.exists():
        assert "qa_rejection" not in diff_log.read_text(encoding="utf-8")

    soft_root = tmp_path / "symlink-soft"
    soft_root.mkdir()
    _git_repo(soft_root)
    (soft_root / "feature.py").write_text("x = 1\n", encoding="utf-8")
    soft_task = soft_root / "tasks" / "completed" / "44-demo.md"
    soft_task.parent.mkdir(parents=True)
    soft_task.write_text(
        "# Task 44: Demo\n\nVERDICT: QA_REJECTED\n\n"
        "<!-- BEGIN_GIT_DIFF -->\nclean\n<!-- END_GIT_DIFF -->\n",
        encoding="utf-8",
    )
    outside = soft_root / "outside"
    outside.mkdir()
    os.symlink(outside, soft_root / "tasks" / ".sessions")
    subprocess.run(["git", "add", "-A"], cwd=soft_root, check=True)
    soft_result = mod.commit_and_clean_task(
        str(soft_task), "fix: fail soft sensor", project_root=str(soft_root)
    )
    assert "Success" in soft_result, soft_result
    assert list(outside.iterdir()) == []


def test_relay_passive_friction_logging_and_fail_soft(tmp_path: Path) -> None:
    import httpx

    bridge_dir = REPO_ROOT / "mcp-brain-bridge"
    if str(bridge_dir) not in sys.path:
        sys.path.insert(0, str(bridge_dir))
    import relay_v2

    token = "bv_tok_test_secret_value_512"

    def run_turn(root: Path, handler, user_prompt: str, timeout_s: float = 5.0):
        (root / "tasks").mkdir(parents=True, exist_ok=True)
        client = httpx.Client(
            transport=httpx.MockTransport(handler), base_url="http://127.0.0.1:8110"
        )
        try:
            return relay_v2.run_relay_turn(
                user_prompt=user_prompt,
                pre=type("Pre", (), {"project_root": root, "task_id": "45", "history_key": "relay"})(),
                requested_root=str(root),
                mode_source="test",
                include_bundle=False,
                include_diff=False,
                context_paths=None,
                stage=None,
                task_candidate_fn=lambda *a, **k: None,
                diff_candidate_fn=lambda *a, **k: None,
                path_candidates_fn=lambda *a, **k: [],
                qa_like_fn=lambda _prompt: False,
                persist_fn=lambda *a, **k: None,
                shape_fn=lambda _result: None,
                env={
                    "BRAIN_VIEWER_URL": "http://127.0.0.1:8110",
                    "BRAIN_VIEWER_TOKEN": token,
                    "BRAIN_RELAY_TIMEOUT_S": str(timeout_s),
                },
                http_client=client,
                monotonic_fn=lambda: 0.0,
                sleep_fn=lambda _seconds: None,
            )
        finally:
            client.close()

    def json_response(status: int, payload: dict):
        return httpx.Response(status, json=payload)

    def resolve_ok(request):
        if request.url.path == "/api/projects/resolve":
            return json_response(
                200,
                {
                    "session": {"session_id": "sess_1", "harness": "agy"},
                    "relay_status": {"in_flight": False},
                },
            )
        return None

    spin_root = tmp_path / "spin"
    spin_root.mkdir()

    def spin_handler(request):
        resolved = resolve_ok(request)
        if resolved is not None:
            return resolved
        if request.url.path.endswith("/relay/ack"):
            return json_response(
                200,
                {
                    "ok": True,
                    "spin_detected": True,
                    "relay_paused": True,
                    "reason": "3 identical diffs",
                },
            )
        return json_response(500, {"error": "unexpected"})

    spun = run_turn(spin_root, spin_handler, "Handoff-ID: hoff_spin\nQA follow-up")
    assert spun["diagnostics"]["code"] == "RELAY_PAUSED"
    spin_log = (spin_root / "tasks" / ".sessions" / "friction-sensors.jsonl").read_text(
        encoding="utf-8"
    )
    assert "relay_pause" in spin_log

    warn_root = tmp_path / "warn"
    warn_root.mkdir()

    def warn_handler(request):
        resolved = resolve_ok(request)
        if resolved is not None:
            return resolved
        if request.url.path.endswith("/relay/ack"):
            return json_response(404, {"error": f"unknown handoff Bearer {token}"})
        if request.url.path.endswith("/prompt"):
            return json_response(
                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
            )
        if "/turns/" in request.url.path:
            return json_response(
                200,
                {
                    "turn": {"status": "done", "turn_id": "turn_1"},
                    "assistant_message": {
                        "message_id": "msg_1",
                        "content": "fail soft after 404",
                        "role": "assistant",
                    },
                    "classification": {"kind": "CONVERSATION", "gate_required": False},
                    "xml_blocks": [],
                },
            )
        return json_response(500, {"error": "unexpected"})

    warned = run_turn(warn_root, warn_handler, "Handoff-ID: hoff_missing\nQA follow-up")
    assert warned["relay"]["ack_warning"]
    warn_log = (warn_root / "tasks" / ".sessions" / "friction-sensors.jsonl").read_text(
        encoding="utf-8"
    )
    assert "ack_warning" in warn_log
    assert token not in warn_log

    timeout_root = tmp_path / "timeout"
    timeout_root.mkdir()
    ticks = {"now": 0.0}

    def timeout_handler(request):
        resolved = resolve_ok(request)
        if resolved is not None:
            return resolved
        if request.url.path.endswith("/prompt"):
            return json_response(
                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
            )
        if "/turns/" in request.url.path:
            return json_response(200, {"turn": {"status": "running", "turn_id": "turn_1"}})
        if request.url.path == "/api/events":
            raise httpx.ReadError("still running")
        return json_response(500, {"error": "unexpected"})

    (timeout_root / "tasks").mkdir()
    client = httpx.Client(
        transport=httpx.MockTransport(timeout_handler), base_url="http://127.0.0.1:8110"
    )
    try:
        timed = relay_v2.run_relay_turn(
            user_prompt="relay discover",
            pre=type("Pre", (), {"project_root": timeout_root, "task_id": "45", "history_key": "relay"})(),
            requested_root=str(timeout_root),
            mode_source="test",
            include_bundle=False,
            include_diff=False,
            context_paths=None,
            stage=None,
            task_candidate_fn=lambda *a, **k: None,
            diff_candidate_fn=lambda *a, **k: None,
            path_candidates_fn=lambda *a, **k: [],
            qa_like_fn=lambda _prompt: False,
            persist_fn=lambda *a, **k: None,
            shape_fn=lambda _result: None,
            env={
                "BRAIN_VIEWER_URL": "http://127.0.0.1:8110",
                "BRAIN_VIEWER_TOKEN": token,
                "BRAIN_RELAY_TIMEOUT_S": "1.0",
            },
            http_client=client,
            monotonic_fn=lambda: ticks["now"],
            sleep_fn=lambda seconds: ticks.__setitem__("now", ticks["now"] + float(seconds) + 2.0),
        )
    finally:
        client.close()
    assert timed["diagnostics"]["code"] == "RELAY_TIMEOUT"
    timeout_log = (
        timeout_root / "tasks" / ".sessions" / "friction-sensors.jsonl"
    ).read_text(encoding="utf-8")
    assert "relay_timeout" in timeout_log

    pause_root = tmp_path / "export-pause"
    pause_root.mkdir()
    impl = (
        "<hands_implementation_task>\n"
        "<execution_phase>wire</execution_phase>\n"
        "</hands_implementation_task>"
    )

    def pause_handler(request):
        resolved = resolve_ok(request)
        if resolved is not None:
            return resolved
        if request.url.path.endswith("/prompt"):
            return json_response(
                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
            )
        if "/turns/" in request.url.path:
            return json_response(
                200,
                {
                    "turn": {"status": "done", "turn_id": "turn_1"},
                    "assistant_message": {
                        "message_id": "msg_1",
                        "content": impl,
                        "role": "assistant",
                    },
                    "classification": {
                        "kind": "HANDS_IMPLEMENTATION",
                        "gate_required": True,
                    },
                    "xml_blocks": [{"tag": "hands", "xml": impl}],
                },
            )
        if request.url.path.endswith("/relay/export"):
            return json_response(409, {"error": "relay is paused: operator hold"})
        return json_response(500, {"error": "unexpected"})

    paused = run_turn(pause_root, pause_handler, "implement")
    assert paused["diagnostics"]["code"] == "RELAY_PAUSED"
    pause_log = (
        pause_root / "tasks" / ".sessions" / "friction-sensors.jsonl"
    ).read_text(encoding="utf-8")
    assert "relay_pause" in pause_log

    soft_root = tmp_path / "relay-symlink"
    soft_root.mkdir()
    (soft_root / "tasks").mkdir()
    outside = soft_root / "outside"
    outside.mkdir()
    os.symlink(outside, soft_root / "tasks" / ".sessions")
    soft = run_turn(soft_root, spin_handler, "Handoff-ID: hoff_spin\nQA follow-up")
    assert soft["diagnostics"]["code"] == "RELAY_PAUSED"
    assert list(outside.iterdir()) == []


def test_context_server_friction_mcp_tool_wrappers_end_to_end(tmp_path: Path) -> None:
    """Invoke the three MCP wrappers and prove export fails closed without live gh."""
    mod = _load_context_server()
    recorded = mod.record_friction_event(
        category="workflow_friction",
        summary="Wrapper test Bearer supersecret999",
        evidence_ref="tasks/completed/1-demo.md:2",
        task_id="1",
        severity="med",
        source="hands",
        project_root=str(tmp_path),
    )
    assert "Recorded friction event" in recorded
    stored = (tmp_path / "tasks" / ".sessions" / "friction-sensors.jsonl").read_text(
        encoding="utf-8"
    )
    assert "supersecret999" not in stored

    digest = mod.build_retrospective_digest(
        window_tasks=7,
        include_changelog=False,
        project_root=str(tmp_path),
    )
    assert "### Retrospective Session Report:" in digest
    assert "Wrapper test" in digest

    exported = mod.export_hq_sensor_issue(
        hq_repo="",
        downstream_project="demo-app",
        retrospective_id="retro_wrap",
        evidence_ref="tasks/completed/1-demo.md:2",
        short_finding="Wrapper finding",
        session_window="Tasks 1 to 1",
        downstream_version="1.0.0",
        refinement_sketch="Before -> After",
        expected_impact="Safer wrapper",
        risk_level="Low",
        dry_run=True,
        project_root=str(tmp_path),
    )
    assert "[INVALID_PAYLOAD] (HQ_REPO_REQUIRED)" in exported


def test_build_retrospective_digest_fills_short_completed_window_from_archive_and_skips_symlinks(
    tmp_path: Path,
) -> None:
    """Short completed lanes top up from newest archive IDs, preferring completed on duplicate IDs and refusing symlinks."""
    completed = tmp_path / "tasks" / "completed"
    archive = tmp_path / "tasks" / "archive"
    completed.mkdir(parents=True)
    archive.mkdir(parents=True)

    # Only 1 task remains in completed after Archive-on-Release; 8 tasks live in archive.
    (completed / "520-release.md").write_text(
        "# Task 520\n\nClean release close.\n\n<!-- BEGIN_GIT_DIFF -->\nclean\n<!-- END_GIT_DIFF -->\n",
        encoding="utf-8",
    )
    # Duplicate ID 520 in archive must be skipped in favor of live completed/520.
    (archive / "520-release.md").write_text(
        "# Task 520 duplicate\n\nVERDICT: QA_REJECTED\n",
        encoding="utf-8",
    )
    for tid in range(512, 520):
        extra = "VERDICT: QA_REJECTED\n" if tid == 516 else "Clean archived close.\n"
        (archive / f"{tid}-archived.md").write_text(
            f"# Task {tid}\n\n{extra}\n<!-- BEGIN_GIT_DIFF -->\nclean\n<!-- END_GIT_DIFF -->\n",
            encoding="utf-8",
        )
    # Symlinked high-ID archive file must be ignored safely.
    outside = tmp_path / "outside-secret.md"
    outside.write_text("# Task 999\n\nVERDICT: QA_REJECTED\n", encoding="utf-8")
    (archive / "999-symlink.md").symlink_to(outside)

    digest = fs.build_retrospective_digest_data(
        tmp_path, window_tasks=8, include_changelog=False, clock=_Clock(FIXED_TS)
    )
    assert digest["session_window"] == "Tasks 513 to 520"
    assert digest["window_tasks_scanned"] == 8
    assert digest["completed_tasks_scanned"] == 1
    assert digest["archive_tasks_scanned"] == 7
    refs = [row["evidence_ref"] for row in digest["findings"]]
    assert "tasks/archive/516-archived.md:3" in refs
    assert all("999-symlink" not in r for r in refs)
    assert all("tasks/archive/520-release.md" not in r for r in refs)

    rendered = fs.format_retrospective_digest(digest)
    assert "Tasks 513 to 520" in rendered
    assert "8 tasks (1 completed, 7 archived)" in rendered

    # Empty completed lane (missing directory) still fills cleanly from archive alone.
    root_empty = tmp_path / "archive-only"
    arch_only = root_empty / "tasks" / "archive"
    arch_only.mkdir(parents=True)
    for tid in (501, 502, 503):
        (arch_only / f"{tid}-only.md").write_text(
            f"# Task {tid}\n\nClean.\n", encoding="utf-8"
        )
    digest_only = fs.build_retrospective_digest_data(
        root_empty, window_tasks=2, include_changelog=False, clock=_Clock(FIXED_TS)
    )
    assert digest_only["session_window"] == "Tasks 502 to 503"
    assert digest_only["window_tasks_scanned"] == 2
    assert digest_only["completed_tasks_scanned"] == 0
    assert digest_only["archive_tasks_scanned"] == 2


def test_build_retrospective_digest_resolves_moved_completed_evidence_ref_and_dedups_with_archive_scan(
    tmp_path: Path,
) -> None:
    """Stored tasks/completed/ refs resolve to live tasks/archive/ in memory without mutating JSONL or duplicating findings."""
    completed = tmp_path / "tasks" / "completed"
    archive = tmp_path / "tasks" / "archive"
    completed.mkdir(parents=True)
    archive.mkdir(parents=True)

    # Task 520 is still live in completed; Task 516 moved to archive.
    (completed / "520-live.md").write_text(
        "# Task 520\n\nVERDICT: QA_REJECTED\n", encoding="utf-8"
    )
    (archive / "516-moved.md").write_text(
        "# Task 516\n\nVERDICT: QA_REJECTED\n", encoding="utf-8"
    )

    # Record passive events using pre-archive paths (exact same summary & line as task scan).
    fs.record_friction_event_data(
        tmp_path,
        category="qa_rejection",
        summary="QA rejection recorded in task execution log",
        evidence_ref="tasks/completed/516-moved.md:3",
        task_id="516",
        severity="high",
        source="commit_and_clean_task",
        clock=_Clock(FIXED_TS),
    )
    fs.record_friction_event_data(
        tmp_path,
        category="qa_rejection",
        summary="QA rejection recorded in task execution log",
        evidence_ref="tasks/completed/520-live.md:3",
        task_id="520",
        severity="high",
        source="commit_and_clean_task",
        clock=_Clock(FIXED_TS),
    )
    # Stale ref with no live archive file must stay untouched (fail-closed).
    fs.record_friction_event_data(
        tmp_path,
        category="tool_error",
        summary="Missing file stayed unrewritten",
        evidence_ref="tasks/completed/499-gone.md:10",
        task_id="499",
        severity="med",
        source="hands",
        clock=_Clock(FIXED_TS),
    )

    log_path = tmp_path / "tasks" / ".sessions" / "friction-sensors.jsonl"
    raw_before = log_path.read_text(encoding="utf-8")

    digest = fs.build_retrospective_digest_data(
        tmp_path, window_tasks=5, include_changelog=False, clock=_Clock(FIXED_TS)
    )
    # Digest is strictly read-only: JSONL on disk must be byte-identical.
    assert log_path.read_text(encoding="utf-8") == raw_before

    refs = [row["evidence_ref"] for row in digest["findings"]]
    assert "tasks/archive/516-moved.md:3" in refs
    assert "tasks/completed/516-moved.md:3" not in refs
    # Must deduplicate passive event + archive scan into exactly one finding for 516.
    assert refs.count("tasks/archive/516-moved.md:3") == 1
    # Live completed ref stays on tasks/completed/.
    assert "tasks/completed/520-live.md:3" in refs
    # Non-existent file without archive match stays untouched.
    assert "tasks/completed/499-gone.md:10" in refs


def test_build_retrospective_digest_bounds_changelog_hits_to_active_session_window(
    tmp_path: Path,
) -> None:
    """Changelog scanning keeps in-window and Unreleased hits while excluding out-of-window tasks and older releases."""
    completed = tmp_path / "tasks" / "completed"
    archive = tmp_path / "tasks" / "archive"
    completed.mkdir(parents=True)
    archive.mkdir(parents=True)
    (completed / "520-release.md").write_text("# Task 520\n\nClean.\n", encoding="utf-8")
    for tid in range(514, 520):
        (archive / f"{tid}-item.md").write_text(f"# Task {tid}\n\nClean.\n", encoding="utf-8")

    (tmp_path / "CHANGELOG.md").write_text(
        "\n".join(
            [
                "# Changelog",
                "",
                "## [Unreleased]",
                "",
                "### Fixed",
                "- Fixed unnumbered live release blocker",
                "",
                "## [10.0.0] - 2026-12-27",
                "",
                "### Fixed",
                "- **Task 520 — Fixed final release regression**",
                "- **Tasks 515, 516, and 517 — Fixed relay hotfix loop**",
                "- **Task 493 — Fixed out-of-window historical parser bug**",
                "- **Task 530 — Fixed future post-window entry**",
                "",
                "## [9.58.0] - 2026-12-20",
                "",
                "### Fixed",
                "- Fixed ancient unnumbered bug inside older release",
                "- **Task 480 — Fixed ancient release regression**",
                "",
            ]
        ),
        encoding="utf-8",
    )

    digest = fs.build_retrospective_digest_data(
        tmp_path, window_tasks=7, include_changelog=True, clock=_Clock(FIXED_TS)
    )
    assert digest["session_window"] == "Tasks 514 to 520"
    summaries = [row["summary"] for row in digest["findings"]]
    assert any("unnumbered live release blocker" in s for s in summaries)
    assert any("Task 520" in s for s in summaries)
    assert any("Tasks 515, 516, and 517" in s for s in summaries)
    assert all("Task 493" not in s for s in summaries)
    assert all("Task 530" not in s for s in summaries)
    assert all("ancient unnumbered bug" not in s for s in summaries)
    assert all("Task 480" not in s for s in summaries)

    # Also verify through the MCP tool wrapper end-to-end.
    mod = _load_context_server()
    md = mod.build_retrospective_digest(
        window_tasks=7, include_changelog=True, project_root=str(tmp_path)
    )
    assert "Tasks 514 to 520" in md
    assert "7 tasks (1 completed, 6 archived)" in md
    assert "Task 493" not in md

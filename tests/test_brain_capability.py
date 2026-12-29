# Sibling Docs: tests/README.md | Decisions: tests/DECISIONS.md
"""Capability-preflight tests for mcp-brain-bridge (GitHub issue 16).

Covers the manifest producer (exactly three statuses, ``question`` tool
included), the gate (missing-required blocks approval-sensitive work),
the single approval rule, and stage-implied requirements.
"""

import sys
from pathlib import Path

import pytest

BRIDGE_DIR = Path(__file__).parent.parent / "mcp-brain-bridge"
sys.path.insert(0, str(BRIDGE_DIR))

import capability


@pytest.fixture(autouse=True)
def _no_ambient_session(monkeypatch):
    """Hermetic default: ambient ``OPENCODE_SESSION_ID`` from the
    developer's shell must never hijack task-keyed turns."""
    monkeypatch.delenv("OPENCODE_SESSION_ID", raising=False)


# --- manifest producer ---


def test_all_available_tools_report_available():
    manifest = capability.build_manifest(
        referenced=["lint_task_file", "brain_turn"], required=[]
    )
    assert manifest == {"lint_task_file": "AVAILABLE", "brain_turn": "AVAILABLE"}


def test_question_tool_is_available():
    manifest = capability.build_manifest(referenced=["question"], required=["question"])
    assert manifest == {"question": "AVAILABLE"}


def test_known_unavailable_registry_is_empty():
    assert capability.KNOWN_UNAVAILABLE == frozenset()


def test_unknown_required_tool_fails_closed():
    manifest = capability.build_manifest(
        referenced=["frobnicate"], required=["frobnicate"]
    )
    assert manifest == {"frobnicate": "UNAVAILABLE_REQUIRED"}


def test_unknown_optional_tool_is_unavailable_optional():
    manifest = capability.build_manifest(referenced=["frobnicate"], required=[])
    assert manifest == {"frobnicate": "UNAVAILABLE_OPTIONAL"}


def test_caller_available_override_wins():
    manifest = capability.build_manifest(
        referenced=["frobnicate"], required=["frobnicate"], available={"frobnicate"}
    )
    assert manifest == {"frobnicate": "AVAILABLE"}


def test_caller_unavailable_override_marks_required():
    manifest = capability.build_manifest(
        referenced=["lint_task_file"],
        required=["lint_task_file"],
        unavailable={"lint_task_file"},
    )
    assert manifest == {"lint_task_file": "UNAVAILABLE_REQUIRED"}


def test_unavailable_override_demotes_granted_question_tool():
    """An explicit unavailable override still demotes a granted tool.

    `question` is in `AVAILABLE_EXACT` now, so this pins the override path
    for a registry-available name rather than an unknown one.
    """
    manifest = capability.build_manifest(
        referenced=["question"], required=["question"], unavailable={"question"}
    )
    assert manifest == {"question": "UNAVAILABLE_REQUIRED"}


def test_only_three_statuses_exist():
    assert capability.STATUSES == (
        "AVAILABLE",
        "UNAVAILABLE_REQUIRED",
        "UNAVAILABLE_OPTIONAL",
    )
    manifest = capability.build_manifest(
        referenced=["brain_turn", "question", "frobnicate"], required=["frobnicate"]
    )
    assert set(manifest.values()) <= set(capability.STATUSES)


def test_internal_registry_name_never_emitted_as_status():
    manifest = capability.build_manifest(
        referenced=["brain_turn", "question", "frobnicate", "lint_task_file"],
        required=["brain_turn", "frobnicate", "lint_task_file"],
    )
    assert "KNOWN_UNAVAILABLE" not in manifest.values()
    assert manifest["frobnicate"] == "UNAVAILABLE_REQUIRED"
    assert manifest["question"] == "AVAILABLE"


def test_empty_referenced_gives_empty_manifest():
    assert capability.build_manifest(referenced=[], required=[]) == {}


# --- gate ---


def test_gate_passes_with_no_missing_required():
    manifest = capability.build_manifest(
        referenced=["lint_task_file", "frobnicate"], required=["lint_task_file"]
    )
    assert capability.gate(manifest, stage="qa") is None


def test_gate_raises_naming_missing_tools():
    manifest = capability.build_manifest(
        referenced=["frobnicate"], required=["frobnicate"]
    )
    with pytest.raises(capability.CapabilityBlockedError) as exc:
        capability.gate(manifest, stage="review")
    assert "frobnicate" in str(exc.value)
    assert "review" in str(exc.value)


def test_gate_error_carries_relay_block():
    manifest = capability.build_manifest(
        referenced=["frobnicate"], required=["frobnicate"]
    )
    with pytest.raises(capability.CapabilityBlockedError) as exc:
        capability.gate(manifest, stage="review")
    block = capability.format_relay_block(exc.value)
    assert "frobnicate" in block
    assert "review" in block


# --- single approval rule ---


def test_closure_approval_only_exact_phrases():
    assert capability.is_approval("Approved for closure", "closure") is True
    assert capability.is_approval("Close task", "closure") is True
    assert capability.is_approval("APPROVED FOR CLOSURE", "closure") is True
    assert capability.is_approval("approved", "closure") is False
    assert capability.is_approval("looks good", "closure") is False


def test_plan_approval_accepts_bare_approved():
    assert capability.is_approval("approved", "plan") is True
    assert capability.is_approval("Approved", "plan") is True
    assert capability.is_approval("Approved for closure", "plan") is True
    assert capability.is_approval("ok", "plan") is False
    assert capability.is_approval("yes", "plan") is False


def test_unknown_gate_never_approves():
    assert capability.is_approval("approved", "bogus") is False


# --- stage-implied requirements ---


def test_stage_implied_requirements_cover_key_gates():
    assert "lint_task_file" in capability.STAGE_REQUIRED_TOOLS["qa"]
    assert (
        "custom_context_commit_and_clean_task"
        in capability.STAGE_REQUIRED_TOOLS["closure"]
    )
    assert "brain_turn" in capability.STAGE_REQUIRED_TOOLS["plan"]


def test_stage_implied_missing_blocks_even_when_unlisted():
    manifest = capability.evaluate(
        referenced=[], required=[], stage="qa", unavailable={"lint_task_file"}
    )
    with pytest.raises(capability.CapabilityBlockedError):
        capability.gate(manifest, stage="qa")


def test_browser_family_planner_tools_and_extended_stages_supported():
    assert "browser_" in capability.AVAILABLE_FAMILIES
    planner_tools = {
        "plan_propose",
        "plan_materialize",
        "schedule_tasks",
        "claim_next",
        "plan_status",
        "sprint_stats",
        "qa_budget",
        "milestone_status",
        "sprint_lock",
        "sprint_daily_agenda",
        "sprint_check_daily_quota",
    }
    assert planner_tools.issubset(capability.AVAILABLE_EXACT)
    manifest = capability.evaluate(
        referenced=["browser_snapshot", *sorted(planner_tools)],
        required=["browser_snapshot", "plan_status"],
        stage="planner",
    )
    assert manifest["browser_snapshot"] == "AVAILABLE"
    assert manifest["plan_status"] == "AVAILABLE"
    assert capability.STAGE_REQUIRED_TOOLS["sprint"] == ("sprint_daily_agenda",)
    assert capability.STAGE_REQUIRED_TOOLS["planner"] == ("plan_status",)
    assert capability.STAGE_REQUIRED_TOOLS["brainstorm"] == ("brain_turn",)
    blocked = capability.evaluate(
        referenced=[], required=[], stage="sprint", unavailable={"sprint_daily_agenda"}
    )
    with pytest.raises(capability.CapabilityBlockedError):
        capability.gate(blocked, stage="sprint")

# Sibling Docs: tests/README.md | Decisions: tests/DECISIONS.md
"""Unified-prompt freshness and preflight stage-gate tests.

The bridge no longer loads stage artifacts. This file keeps the contracts
that the unified prompt still depends on:

* the preflight stage gate (``brainstorm``, ``sprint``, and ``planner``
  admitted, typos still loud);
* prompt-surface stage literals;
* assembler ``--check`` freshness for the single ``system-prompt.md``.
"""

import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
BRIDGE_DIR = REPO / "mcp-brain-bridge"
sys.path.insert(0, str(BRIDGE_DIR))
sys.path.insert(0, str(REPO / "scripts" / "prompt-build"))

import assemble_system_prompt
import preflight

#: Contract stage set admitted by preflight. Stage artifacts are retired.
CONTRACT_STAGES = (
    "plan",
    "implement",
    "qa",
    "review",
    "sprint",
    "planner",
    "closure",
    "brainstorm",
)

ASSEMBLER = REPO / "scripts" / "prompt-build" / "assemble_system_prompt.py"
SHIPPED = REPO / "system-prompt.md"

#: Plugin-lane literals that must never reach the shipped prompt.
PLUGIN_LITERALS = (
    "goal_set",
    "compact_context",
    "read_omitted_content",
    "smart-compact",
    "magic-compact",
    "keepTurns",
    ".opencode/STOP_GOAL",
    "<compaction_protocol>",
)

SEVEN_SEATS = (
    "Software Architect",
    "UI/UX Designer",
    "Senior Programmer",
    "Project Planner",
    "Sprint Strategist",
    "QA Engineer",
    "Code Reviewer",
)


def _run_assembler(args, cwd=REPO):
    """Invoke the real assembler as a subprocess from the repo root."""
    return subprocess.run(
        [sys.executable, str(ASSEMBLER), *args],
        capture_output=True,
        text=True,
        cwd=str(cwd),
    )


def test_preflight_stage_gate_admits_brainstorm_and_rejects_unknown(tmp_path):
    """``brainstorm`` joins the gate; an unknown stage string is still a
    loud rejection.
    """
    assert "brainstorm" in preflight.ALLOWED_STAGES
    assert set(preflight.ALLOWED_STAGES) == set(CONTRACT_STAGES)
    proj = tmp_path / "proj"
    (proj / "tasks").mkdir(parents=True)
    req = preflight.validate_request(
        task_id="1", project_root=str(proj), stage="brainstorm"
    )
    assert req.stage == "brainstorm"
    with pytest.raises(preflight.PreflightError, match="stage"):
        preflight.validate_request(task_id="1", project_root=str(proj), stage="bogus")


def test_preflight_stage_gate_admits_sprint_and_planner(tmp_path):
    """sprint and planner pass the request preflight like other real stages."""
    assert "sprint" in preflight.ALLOWED_STAGES
    assert "planner" in preflight.ALLOWED_STAGES
    for stage in ("sprint", "planner"):
        proj = tmp_path / "proj"
        (proj / "tasks").mkdir(parents=True, exist_ok=True)
        req = preflight.validate_request(
            task_id="1", project_root=str(proj), stage=stage
        )
        assert req.stage == stage
    with pytest.raises(preflight.PreflightError, match="stage"):
        preflight.validate_request(task_id="1", project_root=str(proj), stage="bogus")


def test_no_invalid_stage_literals_in_prompt_surfaces():
    """Every stage="..." literal in prompt-facing Markdown names an admitted stage."""
    offenders = []
    for root in ("prompts/fragments", "agents", "docs"):
        for path in (REPO / root).rglob("*.md"):
            text = path.read_text(encoding="utf-8", errors="replace")
            for literal in re.findall(r'stage="([^"]+)"', text):
                if literal not in preflight.ALLOWED_STAGES:
                    offenders.append(path.as_posix() + ' -> stage="' + literal + '"')
    assert not offenders, "invalid stage literals: " + ", ".join(offenders)


def test_retired_stage_artifacts_are_absent():
    """The stage manifest, stage directory, and manual twin stay absent."""
    assert not (REPO / "prompts" / "stage-manifest.json").exists()
    assert not (REPO / "build" / "stage-prompts").exists()
    assert not (REPO / "system-prompt.manual.md").exists()


def test_unified_prompt_ships_catalog_personas_and_stays_plugin_blind():
    """The single prompt keeps the roster, catalog, and plugin-blind body."""
    text = SHIPPED.read_text(encoding="utf-8")
    assert "<auto_load>" in text
    assert text.count("<auto_load>") == 1
    assert "<personas>" in text and "</personas>" in text
    assert "Layer 3 — roster adoption" in text
    for seat in SEVEN_SEATS:
        assert seat in text, f"unified prompt cannot name {seat}"
    for literal in PLUGIN_LITERALS:
        assert literal not in text, f"system-prompt.md leaks the plugin literal {literal!r}"


def test_assembler_check_passes_on_fresh_unified_prompt(tmp_path):
    """--check is the release gate: a fresh unified prompt exits 0."""
    full = tmp_path / "system-prompt.md"
    proc = _run_assembler(["--output", str(full)])
    assert proc.returncode == 0, proc.stderr[-2000:]
    before = full.read_bytes()

    proc = _run_assembler(["--check", "--output", str(full)])

    assert proc.returncode == 0, proc.stderr[-2000:]
    assert "check: system-prompt.md is current" in proc.stdout
    assert full.read_bytes() == before, "--check must not rewrite the prompt"


def test_assembler_check_reports_a_stale_full_prompt(tmp_path):
    """The unified prompt is gated, so an unpropagated fragment edit fails."""
    full = tmp_path / "system-prompt.md"
    proc = _run_assembler(["--output", str(full)])
    assert proc.returncode == 0, proc.stderr[-2000:]
    full.write_text(full.read_text(encoding="utf-8") + "\nDRIFT\n", encoding="utf-8")

    proc = _run_assembler(["--check", "--output", str(full)])

    assert proc.returncode == 1, (proc.returncode, proc.stderr[-2000:])
    assert "system-prompt" in (proc.stderr + proc.stdout)


def test_assembler_rejects_retired_stage_and_mode_flags(tmp_path):
    """Retired ``--stages`` and ``--mode`` flags exit non-zero."""
    full = tmp_path / "system-prompt.md"
    for args in (
        ["--stages", "--output", str(full)],
        ["--mode", "manual", "--output", str(full)],
    ):
        proc = _run_assembler(args)
        assert proc.returncode != 0, args


def test_assembler_rejects_leftover_mode_tag(tmp_path):
    """A leftover MODE tag in a copied fragment fails assembly."""
    import shutil

    prompts_copy = tmp_path / "prompts"
    shutil.copytree(REPO / "prompts", prompts_copy)
    stray = prompts_copy / "fragments" / "04-ai_objective.md"
    stray.write_text(
        stray.read_text(encoding="utf-8") + "\n<!--MODE:manual-->\nstray\n<!--/MODE:manual-->\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="Leftover mode tag"):
        assemble_system_prompt.assemble(
            output_path=str(tmp_path / "out.md"),
            fragments_dir=str(prompts_copy / "fragments"),
            shared_dir=str(prompts_copy / "shared"),
            manifest_path=str(prompts_copy / "manifest.txt"),
        )


def test_historical_release_script_is_not_the_live_freshness_gate():
    """The historical release script stays on disk and is not the live gate."""
    historical = REPO / "scripts" / "release-9.66.0.sh"
    assert historical.is_file()
    proc = _run_assembler(["--check"])
    assert proc.returncode == 0, proc.stderr[-2000:]
    assert "check: system-prompt.md is current" in proc.stdout

# Sibling Docs: tests/README.md | Decisions: tests/DECISIONS.md
"""Stage-prompt assembler freshness and preflight stage-gate tests.

The bridge no longer loads stage artifacts. This file keeps the prompt-lane
contracts that Task 519 still depends on:

* the preflight stage gate (``brainstorm`` admitted, typos still loud);
* the content contracts of the generated artifacts (manifest stage set,
  per-stage persona slices, plugin-blindness);
* assembler ``--check`` freshness for the full, stage, and manual prompts.

The stage manifest and the generated artifacts belong to the prompt lane.
Every test that needs them SKIPS cleanly while they are still missing.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
BRIDGE_DIR = REPO / "mcp-brain-bridge"
sys.path.insert(0, str(BRIDGE_DIR))

import preflight

#: The stage manifest the prompt lane writes (the shared routing table).
MANIFEST = REPO / "prompts" / "stage-manifest.json"

#: The real assembler exercised by the hermetic freshness-gate tests.
ASSEMBLER = REPO / "scripts" / "prompt-build" / "assemble_system_prompt.py"

#: Contract stage set (the task's stage-to-persona table).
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

#: Fixture manifest rosters. Production now ships all seven seats per stage
#: (2026-11-27); these narrower tuples exist only to keep the assembler and
#: loader fixtures varied, never as a contract the artifacts must match.
CONTRACT_PERSONAS = {
    "plan": (
        "software-architect",
        "ui-ux-designer",
        "senior-programmer",
        "project-planner",
        "sprint-strategist",
    ),
    "implement": ("senior-programmer",),
    "qa": ("qa-engineer",),
    "review": ("code-reviewer",),
    "sprint": ("sprint-strategist",),
    "planner": ("project-planner",),
    "closure": ("senior-programmer",),
    "brainstorm": (
        "software-architect",
        "ui-ux-designer",
        "senior-programmer",
        "project-planner",
        "sprint-strategist",
        "qa-engineer",
        "code-reviewer",
    ),
}

#: Every persona seat in the catalog.
ALL_PERSONAS = CONTRACT_PERSONAS["brainstorm"]

#: Display names the persona slices carry in their ``<persona name="...">``.
PERSONA_NAMES = {
    "software-architect": "Software Architect",
    "ui-ux-designer": "UI/UX Designer",
    "senior-programmer": "Senior Programmer",
    "project-planner": "Project Planner",
    "sprint-strategist": "Sprint Strategist",
    "qa-engineer": "QA Engineer",
    "code-reviewer": "Code Reviewer",
}

#: Plugin-lane literals that must never reach a generated prompt artifact.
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

#: Persona declaration inside an artifact's ``<personas>`` block.
_PERSONA_NAME_RE = re.compile(r'<persona name="([^"]+)"')


def _persona_slugs(entry):
    """Extract the persona slugs a manifest stage entry declares."""
    if isinstance(entry, list):
        return [str(item) for item in entry]
    if isinstance(entry, dict):
        for key in ("personas", "persona_slugs", "persona_slices", "slices"):
            value = entry.get(key)
            if isinstance(value, list):
                return [str(item) for item in value]
    raise AssertionError(f"stage entry declares no persona list: {entry!r}")


def _stage_artifact_files():
    """Every generated stage artifact on disk (empty list when none exist)."""
    artifact_dir = REPO / "build" / "stage-prompts"
    if MANIFEST.is_file():
        try:
            data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        except ValueError:
            data = {}
        artifacts = data.get("artifacts") if isinstance(data, dict) else None
        if isinstance(artifacts, dict):
            for key in ("dir", "artifact_dir", "output_dir", "directory", "path"):
                value = artifacts.get(key)
                if isinstance(value, str) and value.strip():
                    artifact_dir = REPO / value.strip()
                    break
    if not artifact_dir.is_dir():
        return []
    return sorted(artifact_dir.glob("system-prompt.*.md"))


# --- the preflight stage gate -----------------------------------------------


def test_preflight_stage_gate_admits_brainstorm_and_rejects_unknown(tmp_path):
    """``brainstorm`` joins the gate; an unknown stage string is still a
    loud rejection.

    A silently typo'd stage is worse than a refused turn, so the gate
    keeps raising ``PreflightError`` for anything outside the contract
    set (deviation D2).
    """
    assert "brainstorm" in preflight.ALLOWED_STAGES
    # The gate's set is exactly the contract stage set.
    assert set(preflight.ALLOWED_STAGES) == set(CONTRACT_STAGES)
    proj = tmp_path / "proj"
    (proj / "tasks").mkdir(parents=True)
    req = preflight.validate_request(
        task_id="1", project_root=str(proj), stage="brainstorm"
    )
    assert req.stage == "brainstorm"
    with pytest.raises(preflight.PreflightError, match="stage"):
        preflight.validate_request(task_id="1", project_root=str(proj), stage="bogus")


# --- the generated artifacts (prompt lane) ----------------------------------


def test_manifest_declares_the_contract_stage_set():
    """The manifest lists exactly the contract stages with their lead seats.

    A stage ships one lead persona block plus the full roster; the auto_load
    Layer 3 rule covers adoption of any other seat when a task needs it.
    """
    if not MANIFEST.is_file():
        pytest.skip("prompts/stage-manifest.json not generated yet (prompt lane)")
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    stages = data.get("stages") if isinstance(data, dict) else None
    assert isinstance(stages, dict), f"manifest declares no stage map: {sorted(data)}"
    assert set(stages) == set(CONTRACT_STAGES)
    for stage in CONTRACT_STAGES:
        assert set(_persona_slugs(stages[stage])) == set(CONTRACT_PERSONAS[stage]), (
            f"stage {stage!r} roster is {_persona_slugs(stages[stage])}, "
            f"expected {CONTRACT_PERSONAS[stage]}"
        )
    assert len(_persona_slugs(stages["brainstorm"])) == 7


def _artifact_persona_names(text):
    """Persona display names declared inside an artifact's ``<personas>`` block.

    Only the block counts: the prose around it names seats ("the seven
    seats") without declaring them, and a prose mention must not look
    like a shipped persona slice.
    """
    start = text.find("<personas>")
    end = text.find("</personas>")
    if start == -1 or end == -1 or end < start:
        return []
    block = text[start:end]
    return [match.split('"')[0] for match in _PERSONA_NAME_RE.findall(block)]


def test_stage_artifacts_carry_their_contract_personas():
    """Each artifact ships its declared lead persona block(s), never more.

    Seven full blocks in one prompt make duties argue; the roster plus the
    Layer 3 adoption rule is what lets any seat be used when needed.
    """
    artifacts = _stage_artifact_files()
    if not artifacts:
        pytest.skip("no stage artifacts generated yet (prompt lane)")
    by_stage = {}
    for path in artifacts:
        name = path.name
        if name.startswith("system-prompt.") and name.endswith(".md"):
            by_stage[name[len("system-prompt.") : -len(".md")]] = path
    assert set(by_stage) == set(CONTRACT_STAGES), (
        f"generated artifacts cover {sorted(by_stage)}, "
        f"expected {sorted(CONTRACT_STAGES)}"
    )
    for stage, slugs in CONTRACT_PERSONAS.items():
        names = _artifact_persona_names(by_stage[stage].read_text(encoding="utf-8"))
        expected = {PERSONA_NAMES[slug] for slug in slugs}
        assert set(names) == expected, (
            f"stage {stage!r} declares personas {sorted(names)}, "
            f"expected {sorted(expected)}"
        )


def test_generated_stage_artifacts_are_plugin_blind():
    """No stage artifact may name a plugin-lane tool.

    The Brain runs outside the plugin lane: a prompt that names
    ``goal_set`` or ``compact_context`` teaches the model to call tools
    it does not have.
    """
    artifacts = _stage_artifact_files()
    if not artifacts:
        pytest.skip("no stage artifacts generated yet (prompt lane)")
    for path in artifacts:
        text = path.read_text(encoding="utf-8")
        for literal in PLUGIN_LITERALS:
            assert literal not in text, (
                f"{path.name} leaks the plugin literal {literal!r}"
            )


def test_assembler_rejects_a_stage_with_an_empty_persona_roster(tmp_path, monkeypatch):
    """A stage that declares no persona must fail loudly, not ship a stub.

    An empty roster would produce an artifact whose ``<personas>`` block
    holds no seat at all — a prompt with no role definition. That is a
    manifest authoring error, so the assembler must refuse it.
    """
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "assemble_system_prompt",
        REPO / "scripts" / "prompt-build" / "assemble_system_prompt.py",
    )
    assembler = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(assembler)

    manifest = {
        "schema_version": 1,
        "common_fragments": [],
        "personas": {slug: f"personas/{slug}.md" for slug in ALL_PERSONAS},
        "stages": {"hollow": {"personas": []}},
    }
    manifest_path = tmp_path / "stage-manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    with pytest.raises(ValueError) as excinfo:
        assembler._stage_persona_filenames("hollow", manifest)
    assert "empty persona roster" in str(excinfo.value)


def test_every_stage_artifact_ships_the_catalog_and_the_common_core():
    """Each artifact must carry the catalog (``<auto_load>``) plus the core.

    A stage artifact is the COMMON core plus its own persona slice. If the
    catalog or a common fragment went missing during the split, the Brain
    would receive a prompt without the persona-loading rules or without its
    shared instructions — a silent capability loss that no size check
    would catch.
    """
    artifacts = _stage_artifact_files()
    if not artifacts:
        pytest.skip("stage artifacts not generated yet")

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    common = manifest.get("common_fragments") or []

    for artifact in artifacts:
        text = artifact.read_text(encoding="utf-8")
        # The catalog always ships: its <auto_load> rules are the
        # persona-loading contract and must survive every stage.
        assert "<auto_load>" in text, f"{artifact.name} lost the catalog block"
        assert text.count("<auto_load>") == 1, f"{artifact.name} duplicated the catalog"
        # Every declared common fragment contributes its content. The
        # fragments are checked by their distinctive content rather than by
        # filename, because the assembler renames nothing but resolves
        # fragments by path.
        assert "<personas>" in text and "</personas>" in text
        # A common fragment that carries a top-level XML tag must be
        # present in the artifact.
        for fragment in common:
            tag = _top_level_tag(fragment)
            if tag and f"<{tag}>" in _fragment_text(fragment):
                assert f"<{tag}>" in text, (
                    f"{artifact.name} lost common fragment {fragment}"
                )
        # The artifact is never empty and never catalog-only.
        assert len(text.strip()) > 0
        assert _PERSONA_NAME_RE.search(text), f"{artifact.name} carries no persona"


def _top_level_tag(fragment_name):
    """The top-level XML tag a fragment contributes, if it has one."""
    fragment = REPO / "prompts" / "fragments" / fragment_name
    if not fragment.is_file():
        return None
    for line in fragment.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("<") and not stripped.startswith("</"):
            name = stripped[1:].split()[0].rstrip(">")
            if name and name.isidentifier():
                return name
    return None


def _fragment_text(fragment_name):
    """The content of a fragment, or an empty string when it is absent."""
    fragment = REPO / "prompts" / "fragments" / fragment_name
    if not fragment.is_file():
        return ""
    return fragment.read_text(encoding="utf-8")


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


def test_sprint_and_planner_stages_route_their_seats():
    """Sprint and planner keep dedicated artifacts and their lead seat.

    Why: the Manager's stage audit named both seats and the approved fix made
    them first-class instead of aliases; a missing roster entry would silently
    fall back to the full prompt. Every stage also carries the full roster and
    the Layer 3 adoption rule, so the lead seat never narrows who can speak.
    """
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    stages = manifest["stages"]
    assert stages["sprint"]["personas"] == ["sprint-strategist"]
    assert stages["planner"]["personas"] == ["project-planner"]
    assert stages["sprint"]["artifact"] == "system-prompt.sprint.md"
    assert stages["planner"]["artifact"] == "system-prompt.planner.md"
    assert set(CONTRACT_STAGES) == set(preflight.ALLOWED_STAGES)


def test_stage_alias_map_lists_manager_terms():
    """The manifest documents the Manager's vocabulary aliases."""
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    description = manifest["description"]
    assert "code review" in description
    assert "planning" in description


def test_no_invalid_stage_literals_in_prompt_surfaces():
    """Every stage="..." literal in prompt-facing Markdown names an admitted stage.

    Why: a literal like stage="code review" teaches the Hands an enum
    the preflight rejects — exactly how one re-review turn lost its
    routing. The set is imported from preflight so a deleted bridge
    loader cannot drift the admitted stage names.
    """
    offenders = []
    for root in ("prompts/fragments", "agents", "docs"):
        for path in (REPO / root).rglob("*.md"):
            text = path.read_text(encoding="utf-8", errors="replace")
            for literal in re.findall(r'stage="([^"]+)"', text):
                if literal not in preflight.ALLOWED_STAGES:
                    offenders.append(path.as_posix() + ' -> stage="' + literal + '"')
    assert not offenders, "invalid stage literals: " + ", ".join(offenders)


def _run_assembler(args, cwd=REPO):
    """Invoke the real assembler as a subprocess from the repo root."""
    return subprocess.run(
        [sys.executable, str(ASSEMBLER), *args],
        capture_output=True,
        text=True,
        cwd=str(cwd),
    )


def _build_into(tmp_path):
    """Generate the full prompt and every stage artifact into one temp tree.

    Hermetic by design: the shipped `build/` tree is never required for the
    gate tests, so a missing build directory can never read as a green check.
    """
    full = tmp_path / "system-prompt.md"
    stages = tmp_path / "stages"
    proc = _run_assembler(["--output", str(full)])
    assert proc.returncode == 0, proc.stderr[-2000:]
    proc = _run_assembler(["--stages", "--stage-dir", str(stages)])
    assert proc.returncode == 0, proc.stderr[-2000:]
    return full, stages


def test_assembler_check_passes_on_freshly_generated_artifacts(tmp_path):
    """--check is the release gate: fresh bytes must exit 0 and write nothing."""
    full, stages = _build_into(tmp_path)
    before = sorted(p.name for p in stages.glob("system-prompt.*.md"))

    proc = _run_assembler(
        ["--check", "--output", str(full), "--stage-dir", str(stages)]
    )

    assert proc.returncode == 0, proc.stderr[-2000:]
    after = sorted(p.name for p in stages.glob("system-prompt.*.md"))
    assert before == after, "--check must not rewrite artifacts"


def test_assembler_check_reports_a_stale_stage_artifact(tmp_path):
    """One mutated stage artifact must fail the gate and name the stage."""
    full, stages = _build_into(tmp_path)
    victim = stages / "system-prompt.qa.md"
    victim.write_text(
        victim.read_text(encoding="utf-8") + "\nDRIFT\n", encoding="utf-8"
    )

    proc = _run_assembler(
        ["--check", "--output", str(full), "--stage-dir", str(stages)]
    )

    assert proc.returncode == 1, (proc.returncode, proc.stdout[-2000:])
    assert "qa" in (proc.stderr + proc.stdout)


def test_assembler_check_reports_a_stale_full_prompt(tmp_path):
    """The full prompt is gated too, so an unpropagated fragment edit fails."""
    full, stages = _build_into(tmp_path)
    full.write_text(full.read_text(encoding="utf-8") + "\nDRIFT\n", encoding="utf-8")

    proc = _run_assembler(
        ["--check", "--output", str(full), "--stage-dir", str(stages)]
    )

    assert proc.returncode == 1, (proc.returncode, proc.stderr[-2000:])
    assert "system-prompt" in (proc.stderr + proc.stdout)


def test_assembler_check_reports_a_stale_manual_prompt(tmp_path):
    """The manual artifact is gated too, so a drifted manual prompt fails."""
    full, stages = _build_into(tmp_path)
    manual = tmp_path / "system-prompt.manual.md"
    proc = _run_assembler(["--mode", "manual", "--output", str(manual)])
    assert proc.returncode == 0, proc.stderr[-2000:]
    manual.write_text(
        manual.read_text(encoding="utf-8") + "\nDRIFT\n", encoding="utf-8"
    )

    proc = _run_assembler(
        [
            "--check",
            "--output",
            str(full),
            "--stage-dir",
            str(stages),
            "--manual-output",
            str(manual),
        ]
    )

    assert proc.returncode == 1, (proc.returncode, proc.stderr[-2000:])
    assert "system-prompt.manual" in (proc.stderr + proc.stdout)


def test_assembler_check_reports_missing_manual_prompt(tmp_path):
    """A missing manual artifact must fail the gate and name it."""
    full, stages = _build_into(tmp_path)
    missing = tmp_path / "system-prompt.manual.md"

    proc = _run_assembler(
        [
            "--check",
            "--output",
            str(full),
            "--stage-dir",
            str(stages),
            "--manual-output",
            str(missing),
        ]
    )

    assert proc.returncode == 1, (proc.returncode, proc.stderr[-2000:])
    assert "system-prompt.manual" in (proc.stderr + proc.stdout)


def test_assembler_rejects_manual_with_stages(tmp_path):
    """--mode manual cannot combine with --stages."""
    full, _stages = _build_into(tmp_path)

    proc = _run_assembler(["--mode", "manual", "--stages", "--output", str(full)])

    assert proc.returncode == 2, (proc.returncode, proc.stderr[-2000:])


def test_assembler_check_rejects_unexpected_stage_artifact(tmp_path):
    """An orphan stage file must fail the exact filename-set gate."""
    full, stages = _build_into(tmp_path)
    (stages / "system-prompt.orphan.md").write_text(
        "<system_version>9.94.1</system_version>\nORPHAN\n", encoding="utf-8"
    )

    proc = _run_assembler(
        ["--check", "--output", str(full), "--stage-dir", str(stages)]
    )

    assert proc.returncode == 1, (proc.returncode, proc.stderr[-2000:])
    assert "orphan" in (proc.stderr + proc.stdout)


def test_release_script_generates_and_checks_stage_prompts_before_deploy():
    """The release workflow must regenerate and verify every stage artifact.

    Order is the whole point: a deploy before the check can ship stale stage
    prompts, which is the defect this task closes.
    """
    script = (REPO / "scripts" / "release-9.66.0.sh").read_text(encoding="utf-8")
    stages = script.index("--stages")
    check = script.index("--check")
    deploy = script.index("cp system-prompt.md")
    assert stages < check < deploy, (stages, check, deploy)


SEVEN_SEATS = {
    "software-architect": "Software Architect",
    "ui-ux-designer": "UI/UX Designer",
    "senior-programmer": "Senior Programmer",
    "project-planner": "Project Planner",
    "sprint-strategist": "Sprint Strategist",
    "qa-engineer": "QA Engineer",
    "code-reviewer": "Code Reviewer",
}


def test_every_stage_names_all_seven_seats():
    """Every stage prompt must be able to name and adopt all seven seats.

    Best practice is one primary persona per system message: seven full
    blocks argue with each other and burn context on every turn. So a stage
    ships one lead persona block plus the roster, and the auto_load Layer 3
    rule lets it adopt another seat when a task needs one. Presence of the
    names is the contract; the blocks stay scoped.
    """
    manifest = json.loads(
        (REPO / "prompts" / "stage-manifest.json").read_text(encoding="utf-8")
    )
    for stage, spec in manifest["stages"].items():
        artifact = (REPO / spec["artifact_dir"] / spec["artifact"]).read_text(
            encoding="utf-8"
        )
        for slug, seat in SEVEN_SEATS.items():
            assert seat in artifact, f"{stage} cannot name {seat}"
        assert "Layer 3 — roster adoption" in artifact, (
            f"{stage} ships no roster-adoption rule"
        )
        blocks = re.findall(r'<persona name="([^"]+)"', artifact)
        assert len(blocks) == len(spec["personas"]), (
            f"{stage} ships {len(blocks)} persona blocks for {len(spec['personas'])} "
            "declared seats"
        )


def test_stage_artifact_lead_persona_matches_its_roster():
    """The lead block in each artifact is one of that stage's declared seats."""
    manifest = json.loads(
        (REPO / "prompts" / "stage-manifest.json").read_text(encoding="utf-8")
    )
    for stage, spec in manifest["stages"].items():
        text = (REPO / spec["artifact_dir"] / spec["artifact"]).read_text(
            encoding="utf-8"
        )
        blocks = re.findall(r'<persona name="([^"]+)"', text)
        declared = {SEVEN_SEATS[slug] for slug in spec["personas"]}
        assert set(blocks) <= declared, f"{stage} ships an undeclared persona"

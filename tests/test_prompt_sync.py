# Sibling Docs: tests/README.md | Decisions: tests/DECISIONS.md
"""Shipped-prompt content gates (Task 241 Gap 4).

The rtk mandate must survive in the assembled system prompt, the shipped
version must match the fragment source, and the assembler output must
equal the committed file (same contract as lint_system_prompt_sync).
"""

import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts" / "prompt-build"))
import assemble_system_prompt
from assemble_system_prompt import _reject_mode_tags

SHIPPED = REPO / "system-prompt.md"
FRAGMENT_01 = REPO / "prompts" / "fragments" / "01-system_version.md"
ASSEMBLER = REPO / "scripts" / "prompt-build" / "assemble_system_prompt.py"
EXECUTOR = REPO / "agents" / "cognitive-executor.md"
DISCOVERY = REPO / "agents" / "cognitive-discovery.md"
FRAGMENT_09 = REPO / "prompts" / "fragments" / "09-hands_protocols.md"
ROOT_AGENTS = REPO / "AGENTS.md"
TASKGEN_SKILL = REPO / "skill-templates" / "kanban-lifecycle" / "SKILL.md"


def _read(path):
    return path.read_text(encoding="utf-8")


def test_rtk_mandate_in_executor():
    text = _read(EXECUTOR)
    assert "CRITICAL RULE 3b (Token trimming)" in text
    assert "rtk test" in text
    assert "never collapse failing output" in text


def test_shipped_version_matches_fragment():
    shipped = re.search(
        r"<system_version>(.*?)</system_version>", _read(SHIPPED)
    ).group(1)
    source = re.search(
        r"<system_version>(.*?)</system_version>", _read(FRAGMENT_01)
    ).group(1)
    assert shipped == source


def test_shipped_version_is_expected_minor_bump():
    shipped = re.search(
        r"<system_version>(.*?)</system_version>", _read(SHIPPED)
    ).group(1)
    assert shipped == "10.0.2"


def test_shipped_prompt_documents_context_path_line_ranges():
    """The shipped prompt must name the #L slice forms, not just narrowing.

    Regression (META 377 QA round): the parser accepted `path#Lstart-end`
    and `path#Lstart-` but the No-Hallucination contract only said "name a
    smaller path", so the Brain was never told the slice syntax exists.
    """
    shipped = _read(SHIPPED)
    assert "path#Lstart-end" in shipped
    assert "path#Lstart-" in shipped


def test_shipped_prompt_bans_rerequesting_unavailable_paths():
    """An [unavailable] label must end the loop, not restart it.

    Regression (1046-loop): `.env.example` is not injectable (unlisted
    suffix, pre-sniff). The bridge labeled it `[unavailable: ...
    unsupported extension]` twice and the model re-requested the same
    path twice — the contract only banned re-requesting *visible*
    content, never uninjectable paths.
    """
    shipped = _read(SHIPPED)
    assert "never re-request the same path" in shipped
    assert "[unavailable: ...]" in shipped


def test_parallel_mandate_covers_implementation_triggers():
    """The mandate must name implementation/R&D triggers, not discovery only.

    Regression: the mandate fired only on file scans and signature
    extraction, leaving R&D and implementation splits to guesswork.
    """
    text = _read(SHIPPED)
    assert "Implementation & R&D triggers" in text
    assert "Disjoint ownership" in text
    assert "Verify-and-merge" in text


def test_shipped_prompt_names_only_catalog_tools():
    """The shipped prompt must not name tools outside the session toolset.

    Regression (night sweep): fragments named `nodejs-express` (no such
    skill), `@explore`/`@general` (no such subagents), and `view_file` /
    `apply_patch` (no such native tools). The Hands cannot call what does
    not exist, so phantom names are a hard failure, not style.
    """
    text = _read(SHIPPED)
    for phantom in (
        "nodejs-express",
        "@explore",
        "@general",
        "view_file",
        "apply_patch",
    ):
        assert phantom not in text, f"phantom tool name in shipped prompt: {phantom}"
    assert "node-hexagonal-api" in text
    assert "cognitive-discovery" in text


def test_executor_carries_compaction_guidance():
    text = _read(EXECUTOR)
    assert "compaction" in text.lower()
    assert "smart-compact" in text


def test_executor_never_trims_brain_results():
    """A brain_turn result is evidence: the Hands returns it whole, always.

    Regression: the executor told the Hands to return
    ``{status, block_count, model}``, which dropped ``output`` and
    ``xml_blocks`` from the transcript and from the next turn.
    """
    text = _read(EXECUTOR)
    assert "return the whole" in text.lower()
    assert "payload" in text.lower()
    assert "field-shape" in text
    assert "exactly as received" in text
    assert "summarize `output` only after" not in text
    assert "range through the tool again" in text
    assert "block_count" in text
    assert re.search(r"return the whole\s+payload", text, re.IGNORECASE)


def test_executor_shows_plan_before_asking_for_approval():
    """A plan-approval ask is invalid without the plan visible to the Manager.

    Regression: the executor told the Hands that in autopilot the Manager
    sees only Relay questions, and to collect plan approval with one narrow
    question, so the approval card arrived with no plan body to approve.
    """
    text = _read(EXECUTOR)
    assert "Plan presentation contract" in text
    assert "before calling `question`" in text
    assert "The `question` body carries the same" in text
    assert "carries the full plan text" in text
    assert "is a plan, not a verdict" in text
    assert "sees the full plan at the approval" in text
    assert "bare ask is a protocol bug" in text
    assert "Revision rounds keep the contract" in text
    assert "sees only Relay questions" not in text


def test_executor_fed_context_requires_verbatim_or_paths():
    """A discovery-fed retry without bodies starves the Brain by contract.

    Regression: the executor told the Hands to feed discovery back as a
    prose `[fed-context]` block. Prose-about-code cannot satisfy the
    Brain's No-Hallucination + Strict Grounding rules, so the retry
    correctly returns a second `missing_context` and the loop stalls.
    """
    text = _read(EXECUTOR)
    normalized_text = " ".join(text.split())
    assert "prose-only `[fed-context]` is a protocol violation" in normalized_text
    assert (
        "The fed retry MUST carry verbatim code (capped ranges, pasted inline) "
        "and/or pass `context_paths=[paths]` on the `brain_turn` call"
    ) in normalized_text
    assert (
        "**Mirror of the Discovery-fed grounding rule:** paste the ranges verbatim "
        "(capped) and/or pass the same paths via `context_paths`"
    ) in normalized_text
    assert (
        "A retry that carries only summaries predicts its own second `missing_context`"
    ) in normalized_text


def test_shipped_prompt_is_plugin_blind():
    """The system prompt carries no plugin knowledge (separation).

    The Brain stays plugin-blind and only emits a plan and checklist; every
    plugin lane lives in the context executor. No tool name, plugin name,
    state path, or channel tag may leak into the assembled artifact.
    """
    text = _read(SHIPPED)
    for literal in (
        "goal_set",
        "goal_block",
        "goal_evidence",
        "goal_complete",
        "goal_resume",
        "todowrite",
        "todoread",
        "compact_context",
        "read_omitted_content",
        "keepTurns",
        "plugin_directives",
        "smart-compact",
        "magic-compact",
        "tool_channel",
        "goal-state.json",
        "goal-evidence.json",
        ".opencode/STOP_GOAL",
        "<compaction_protocol>",
        "src/loop.ts:458-492",
        "src/loop.ts:552-853",
    ):
        assert literal not in text, f"plugin leak in shipped prompt: {literal}"
    # The Brain-side vocabulary that remains: plan, checklist, micro-list.
    assert "micro-list" in text
    assert "MICRO-TASK CHECKLIST" in text


def test_no_manager_language_rule_in_shipped_prompt():
    text = _read(SHIPPED)
    assert "in the Manager's language" not in text
    assert "Manager's own language or English" not in text
    assert "per-message requested language" not in text
    assert "clarification request in simple English" in text


def test_approval_literals_match_english_only():
    text = _read(SHIPPED)
    assert "Never translate-then-compare" in text
    assert "Approval Literals Guard" in text


def _read_shipped_prompt_for_approval_contract() -> str:
    """Read the generated prompt that defines the runtime approval contract."""
    from pathlib import Path

    project_root = Path(__file__).resolve().parents[1]
    return (project_root / "system-prompt.md").read_text(encoding="utf-8")


def test_closure_question_tool_envelope_acceptance_is_pinned():
    prompt = _read_shipped_prompt_for_approval_contract()

    assert (
        "either exact phrase as the answer value in an unmodified question-tool result"
        in prompt
    )
    assert 'User has answered your questions: "<question>"="<answer>"' in prompt
    assert "immediately preceding relayed closure-approval question" in prompt
    assert "Compare only the answer value, not the quoted question/header" in prompt
    assert "do not require the approval phrase to be the entire Hands message" in prompt
    assert 'The existing bare "approved" exception remains limited' in prompt


def test_closure_approval_keeps_existing_negative_cases():
    """Prevent envelope support from broadening unrelated closure approvals.

    Deviation D1 from the QA-prescribed test: the QA hotfix listed the
    pre-0381 sentence 'A bare "approved" counts only when ... anywhere else
    never counts', but the approved plan replaced that sentence with the
    'remains limited' formulation (direct answer + question-tool answer
    value), already pinned above. Re-adding the removed sentence would be a
    prompt change, which the hotfix forbids — so this pins the negative
    cases exactly as shipped.
    """
    prompt = _read_shipped_prompt_for_approval_contract()

    preserved_contract = (
        'These never count: "good", "thanks", "ok", "okay", "yes", "done", '
        '"fine", "looks good", emoji-only replies, silence, or any autopilot self-decision.',
        "Blanket acknowledgements never count at any gate.",
        (
            'The existing bare "approved" exception remains limited to the '
            "Manager's direct answer to that immediately preceding "
            "closure-approval question, including the exact answer value "
            '"approved" in its question-tool result.'
        ),
    )

    for contract in preserved_contract:
        assert contract in prompt


def test_executor_capability_preflight_matches_closure_answer_contract():
    """Keep startup approval guidance aligned with the operational closure relay.

    Deviation D2 from the reviewer-prescribed test: it called
    `_read("agents/cognitive-executor.md")` with a str, but `_read` needs a
    Path — so this uses the existing EXECUTOR constant instead. Same
    assertions otherwise.
    """
    executor = _read(EXECUTOR)
    capability_preflight = executor.split("## Capability Preflight (session start)", 1)[
        1
    ].split("## Subagent Delegation for Context Discovery", 1)[0]

    assert (
        "either exact phrase as the answer value in an unmodified question-tool result"
        in capability_preflight
    )
    assert (
        "Compare only the answer value, not the quoted question/header"
        in capability_preflight
    )
    assert (
        'The existing bare "approved" exception remains limited to the Manager\'s direct answer'
        in capability_preflight
    )
    assert (
        'including the exact answer value "approved" in its question-tool result'
        in capability_preflight
    )
    assert 'a bare "approved" never counts' not in capability_preflight


def test_executor_review_relay_accepts_closure_answer_envelope():
    """Keep the operational review relay aligned with closure approval rules."""
    executor = _read(EXECUTOR)
    review_relay = executor.split("### Review-approval relay (automatic mode)", 1)[
        1
    ].split("### Review-approval & closure (manual courier mode)", 1)[0]

    assert (
        'Accept ONLY the exact standalone Manager answers "Approved for closure" or "Close task"'
        in review_relay
    )
    assert (
        "or either exact phrase as the answer value in an unmodified question-tool result"
        in review_relay
    )
    assert '`User has answered your questions: "<question>"="<answer>"`' in review_relay
    assert (
        "when that result answers the immediately preceding relayed closure-approval question"
        in review_relay
    )
    assert (
        "Compare only the answer value, not the quoted question/header" in review_relay
    )
    assert (
        "do not require the approval phrase to be the entire Hands message"
        in review_relay
    )
    assert (
        'The existing bare "approved" exception remains limited to the Manager\'s direct answer'
        in review_relay
    )


def test_executor_review_relay_is_split_by_cognitive_mode():
    """Manual courier closure must not reuse the automatic brain_turn relay."""
    executor = _read(EXECUTOR)
    assert "### Review-approval relay (manual mode)" not in executor
    assert "### Review-approval relay (automatic mode)" in executor
    assert "### Review-approval & closure (manual courier mode)" in executor


def test_executor_automatic_review_relay_keeps_brain_turn_closure():
    """Automatic mode keeps the question-tool relay and Senior Programmer closure XML."""
    executor = _read(EXECUTOR)
    automatic = executor.split("### Review-approval relay (automatic mode)", 1)[1].split(
        "### Review-approval & closure (manual courier mode)", 1
    )[0]
    assert "via the question tool" in automatic
    assert "call\n`brain_turn` once as Senior Programmer for the final closure XML" in automatic
    assert "the log still records `PO_REVIEW_PENDING`" in automatic


def test_executor_manual_courier_closure_allows_relayed_verdict_log():
    """Manual courier closure enforces resolved mode, outside-XML literal, gate run, and ZAC."""
    executor = _read(EXECUTOR)
    manual = executor.split(
        "### Review-approval & closure (manual courier mode)", 1
    )[1].split("### Autopilot mode", 1)[0]
    assert ".opencode/cognitive-mode.json` or `COGNITIVE_MODE` selects `manual`" not in manual
    assert "resolved cognitive mode is `manual`" in manual
    assert "`COGNITIVE_MODE` overrides `.opencode/cognitive-mode.json`" in manual
    assert "default is `manual`" in manual
    assert "Never call `brain_turn`" in manual
    assert "do not halt solely because that file does not already record `PO_REVIEW_PENDING`" in manual
    assert (
        'standalone Manager "Approved for closure" or "Close task" literal'
        in manual
    )
    assert "outside the fenced or XML closure block" in manual
    assert 'Bare "approved" and blanket acknowledgements never count' in manual
    assert "halt without modifying files or calling `custom_context_commit_and_clean_task`" in manual
    assert "Closure XML Step 1" in manual
    assert "`QA_PASSED`" in manual
    assert "`PO_REVIEW_PENDING`" in manual
    assert "approval timestamp" in manual
    assert "the log still records `PO_REVIEW_PENDING`" not in manual
    assert "AGENTS.md" in manual
    assert "docs/conventions.md" in manual
    assert "full-suite closure test gate" in manual
    assert "passes with exit code 0 before moving" in manual
    assert "custom_context_commit_and_clean_task" in manual
    assert "Zero-Autonomous-Commit still forbids `git commit`" in manual


def test_executor_preflight_and_manual_protocol_match_courier_closure():
    """Capability Preflight and Manual Mode Protocol must not contradict courier closure."""
    executor = _read(EXECUTOR)
    preflight = executor.split("## Capability Preflight (session start)", 1)[1].split(
        "## Subagent Delegation for Context Discovery", 1
    )[0]
    assert "manual mode relays it" not in preflight
    assert "interactive relay mode idles for Brain ACP Chat" in preflight
    courier_idx = preflight.index("In manual courier mode, closure approval")
    unavail_idx = preflight.index("If question is UNAVAILABLE_REQUIRED")
    assert courier_idx > unavail_idx

    manual_proto = executor.split("[Code Reviewer], please perform the final review.", 1)[1].split(
        "## Planning Gate", 1
    )[0]
    assert "Review-approval & closure (manual courier mode)" in manual_proto
    assert "full-suite closure test gate" in manual_proto
    assert "`**File:**`" in manual_proto


def test_manual_step8_requires_hands_literal_verdict_log_and_closure_suite():
    """Unified Step 8 keeps the Hands-chat literal, verdicts, suite gate, and Relay idle."""
    fragment = _read(REPO / "prompts" / "fragments" / "11-execution_workflow.md")
    shipped = _read(SHIPPED)
    for text in (fragment, shipped):
        step8 = text.split(
            "8. **Step 8: Final PO Acceptance & Atomic Commit (Manager + Hands)**", 1
        )[1].split("9. **Step 9:", 1)[0]
        assert "After that Hands-chat literal" not in step8
        assert "After explicit Manager approval" in step8
        assert "Approved for closure" in step8
        assert "Close task" in step8
        assert "Hands chat" in step8
        assert "outside the closure XML" in step8
        assert "Approval given only in the external Brain chat does not authorize the Hands to close" in step8
        assert "Brain ACP Chat" in step8
        assert "closure inbox pointer" in step8
        assert "`QA_PASSED`" in step8
        assert "`PO_REVIEW_PENDING`" in step8
        assert "AGENTS.md" in step8
        assert "docs/conventions.md" in step8
        assert "full-suite" in step8


def test_unified_step8_names_courier_and_relay_without_live_automatic_mode():
    """Unified Step 8 names Manual Courier and Relay, and does not revive LiteLLM automatic mode."""
    shipped = _read(SHIPPED)
    step8 = shipped.split(
        "8. **Step 8: Final PO Acceptance & Atomic Commit", 1
    )[1].split("9. **Step 9:", 1)[0]
    assert "Manual Courier Mode" in step8
    assert "Relay Mode" in step8
    assert "There is no LiteLLM automatic mode" in step8
    assert "MODE: AUTOMATIC" not in step8


def test_manual_code_reviewer_requires_hands_chat_paste():
    """Code Reviewer must remind the Manager to paste the literal in Hands chat."""
    fragment = _read(REPO / "prompts" / "fragments" / "personas" / "code-reviewer.md")
    shipped = _read(SHIPPED)
    for text in (fragment, shipped):
        assert "pasted in the Hands chat directly above the closure XML" in text


def test_executor_contains_full_dto_mandate():
    """The full No-Manual-DTO mandate lives in the executor, not the prompt."""
    executor = _read(EXECUTOR)
    assert "No-Manual-DTO Mandate (full rule text, owned by Hands)" in executor
    assert "Hand-written duplicates create silent type drift" in executor
    assert "If NO source-of-truth contract exists" in executor
    assert (
        "manual review MUST reject a diff that hand-copies a governed type" in executor
    )
    conventions = (REPO / "docs" / "conventions.md").read_text(encoding="utf-8")
    assert "agents/cognitive-executor.md" in conventions
    assert (
        "system-prompt.md"
        not in conventions.split("No-Manual-DTO", 1)[1].split("##", 1)[0]
    )
    executor = (REPO / "agents" / "cognitive-executor.md").read_text(encoding="utf-8")

    assert (
        "complete result envelope verbatim in a clearly labeled "
        "`Question-tool answer (verbatim)` block" in executor
    )
    assert (
        "Do not paraphrase, summarize, normalize, truncate, or strip the envelope"
        in executor
    )
    assert (
        "Keep the required mode line, full active task context, and the Brain "
        "instruction outside the unchanged block" in executor
    )


def test_shipped_prompt_version_is_10_0_0():
    prompt = _read_shipped_prompt_for_approval_contract()
    assert "10.0.2" in prompt
    assert "10.0.1" not in prompt
    assert "10.0.0" not in prompt
    assert "9.106.0" not in prompt


def test_openui_and_openchamber_render_purged_from_prompts_and_executor():
    """OpenUI and OpenChamber render contracts must be absent from active surfaces."""
    executor = _read(EXECUTOR)
    fragment = _read(FRAGMENT_09)
    shipped = _read(SHIPPED)
    assert "## Output Contract — Simple fluent English in Markdown" in executor
    for retired in (
        "openchamber_render",
        "openchamber_secret",
        "openchamber_notify",
        "openchamber_web",
        "openui-lang",
        "MANAGER-FACING RENDER CONTRACT",
    ):
        assert retired not in executor, f"retired token in executor: {retired}"
        assert retired not in fragment, f"retired token in fragment 09: {retired}"
        assert retired not in shipped, f"retired token in system-prompt.md: {retired}"


def test_assembler_output_matches_shipped(tmp_path):
    out = tmp_path / "check.md"
    proc = subprocess.run(
        [sys.executable, str(ASSEMBLER), "--output", str(out)],
        capture_output=True,
        text=True,
        cwd=str(REPO),
    )
    assert proc.returncode == 0, proc.stderr[-2000:]
    assert out.read_text(encoding="utf-8") == _read(SHIPPED)


def test_executor_manual_implementation_review_chain_is_explicit():
    """Manual implementation handoffs must explicitly chain QA/review."""
    executor = _read(EXECUTOR)
    manual = executor.split("## Manual Workflow (Active Default)", 1)[1].split(
        "## Code Mode Tool Calling Protocol", 1
    )[0]

    assert "Mandatory manual review chain" in manual
    assert "same `task_id` and `session_id`" in manual
    assert "`include_diff=True`" in manual
    assert "logic, backend, or state changes" in manual
    assert "`[QA Engineer]`" in manual
    assert "documentation, CSS, or trivial changes" in manual
    assert "`[Code Reviewer]`" in manual
    assert "After `QA_PASSED`" in manual
    assert "Do not claim QA/review was chained" in manual


def test_executor_owns_shell_precommit_docs_syntax_discipline():
    """Hands-only shell/pre-commit/docs/syntax rules live in the executor."""
    executor = _read(EXECUTOR)
    assert "Shell, Pre-commit, Documentation & Syntax Discipline" in executor
    assert "non-interactive only" in executor
    assert "registry authentication" in executor
    assert "token scope validation" in executor
    assert "network access" in executor
    assert "maximum docstrings" in executor
    assert "inline comments on non-obvious logic" in executor
    assert "Verify types and syntax with the language/type-check tooling" in executor
    assert "Terminal output over 2000 lines or 50KB is truncated" in executor
    assert "pipe through grep or tail" in executor
    assert "maximum of 3 repair attempts" in executor
    assert "detailing the exact errors for the Manager" in executor


def test_executor_rule_validation_and_git_restriction():
    """Rule validation covers skill files; other Git cmds need listing."""
    executor = _read(EXECUTOR)
    assert (
        "cross-check these instructions against AGENTS.md, DESIGN.md, and loaded SKILL files"
        in executor
    )
    assert "run no bash commands before validation passes" in executor
    assert (
        "You may ONLY run other Git commands if they are explicitly listed" in executor
    )
    assert "never run destructive Git operations" in executor


def test_executor_frontmatter_denies_checkout():
    """Permission layer denies git checkout*, matching the ZAC claim."""
    executor = _read(EXECUTOR)
    assert 'resource: "git checkout*"' in executor
    assert "effect: deny" in executor


def test_executor_verification_gate_and_documentation_rule():
    """CRITICAL GATE FUNCTION and full documentation rule live in executor."""
    executor = _read(EXECUTOR)
    assert "CRITICAL GATE FUNCTION" in executor
    assert "testing-verification" in executor
    assert "architectural notes" in executor
    assert "what you changed, and why" in executor
    assert "MUST be written in English" in executor
    assert "Check off any local TODOs" in executor
    assert "NEVER write task numbers into prompt-facing Markdown" in executor
    assert "Living Folder Docs Sync" in executor


def test_executor_names_rtk_default_runner():
    text = _read(EXECUTOR)
    assert "rtk test" in text
    assert "default" in text.lower()
    assert "first" in text.lower()


def test_executor_has_implementation_delegation_lane():
    """The executor must own an implementation-delegation lane beside discovery.

    Regression: delegation covered read-only discovery only, so parallel
    implementation splits had no ownership or verification contract.
    """
    text = _read(EXECUTOR)
    assert "Subagent Delegation for Implementation" in text
    assert "disjoint file list" in text
    assert "verify every lane" in text
    assert "`task` tool" not in text


def test_code_search_names_only_subagent_tool():
    """No stale `task`-tool reference may survive in the code-search skill."""
    text = (REPO / "skill-templates" / "code-search" / "SKILL.md").read_text(
        encoding="utf-8"
    )
    assert "`task`/subagent" not in text
    assert "`subagent` calls" in text


def test_executor_evidence_records_rtk_command():
    text = _read(EXECUTOR)
    assert "Verification Evidence" in text
    assert "rtk test" in text


def test_task_generator_template_prescribes_rtk():
    text = _read(TASKGEN_SKILL)
    tpl_dir = TASKGEN_SKILL.parent / "templates"
    if tpl_dir.is_dir():
        for f in sorted(tpl_dir.glob("*.md")):
            text += "\n" + f.read_text(encoding="utf-8")
    assert "rtk test [exact command]" in text


def test_handoff_contract_requires_complete_code_samples():
    text = _read(SHIPPED)
    assert "complete code sample or unified diff" in text
    assert "PLACEHOLDER BAN" in text


def test_handoff_contract_forbids_placeholder_only_instructions():
    text = _read(SHIPPED)
    assert "placeholder-only instructions" in text
    assert "omitted code are forbidden" in text


def test_code_block_ban_removed_from_shipped_prompt():
    text = _read(SHIPPED)
    assert "Do NOT paste full code blocks for the Hands to copy" not in text


def test_executor_owns_all_three_plugin_lanes():
    """The context executor must carry every plugin lane, not the prompt.

    Goal, todolist, and smart-compact are the Hands' only tool lanes. The
    goal lane needs its create trigger (goal_set) or it never fires, so the
    tool names are pinned here alongside the corrected idle-loop citations.
    """
    text = _read(EXECUTOR)
    for literal in (
        "goal_set",
        "goal_block",
        "goal_evidence",
        "goal_complete",
        "goal_resume",
        "goal_set(title)",
        "todowrite",
        "todoread",
        "100 todos",
        "compact_context",
        "read_omitted_content",
        "keepTurns",
        ".opencode/STOP_GOAL",
        "compact_stats",
    ):
        assert literal in text, f"missing plugin-lane literal: {literal}"


def test_executor_has_no_code_references():
    """The context executor is a prompt for the LLM, not an audit trail.

    File and line citations belong in task files, DECISIONS records, and the
    CHANGELOG — never in the instructions the agent reads every turn. The
    lane behavior (tools, triggers, error strings) stays; the pointers go.
    """
    text = _read(EXECUTOR)
    for literal in (
        "src/loop.ts",
        "src/index.ts",
        "src/goal.ts",
        "src/tools.ts",
        "src/state.ts",
        "src/verifier.ts",
        "src/evidence.ts",
        "server.py",
        "205-437",
        "no Brain mention is added",
    ):
        assert literal not in text, f"code reference in executor: {literal}"
    assert "goal_set" in text
    assert ".opencode/STOP_GOAL" in text


def test_discovery_defines_context_paths_manifest():
    """Discovery must emit one canonical machine-readable manifest.

    Regression: discovery returned prose summaries only, so the Hands fed
    prose `[fed-context]` and the Brain correctly re-emitted
    `missing_context`. The manifest binds discovery output to
    `brain_turn(context_paths=[...])`. A QA round found two competing
    formats (bullet entries vs a bracketed inline list); exactly one
    structure is canonical and the discovery summary must repeat it.
    """
    text = DISCOVERY.read_text(encoding="utf-8")
    heading = text.index("### Context Manifest")
    paths_line = text.index("Context-Paths:", heading)
    entry = text.index("- path/to/file", paths_line)
    assert heading < paths_line < entry
    assert "#Lstart-end" in text[heading : heading + 600]
    manifest_instructions = text[heading : heading + 600]
    assert (
        "Every `Context-Paths` entry MUST use a concrete `#Lstart-end` range."
        in manifest_instructions
    )
    assert "plain paths for small ones" not in text
    summary = _read(FRAGMENT_09)
    assert "Discovery report ready at" in summary
    assert "brain_turn(context_paths=[...])" in summary
    assert "### Context Manifest" not in summary
    assert "[path#Lstart-end, ...]" not in summary


def test_executor_documents_code_mode_tool_calling():
    """The executor must document Code Mode tool routing via execute."""
    text = _read(EXECUTOR)
    assert "Code Mode Tool Calling Protocol" in text
    assert "tools.<server>.<tool>" in text
    assert "tools.brain.brain_turn" in text
    assert "project_root" in text


def test_manual_handoff_assigns_brain_turn_to_hands():
    """Relay Mode chains brain_turn; Manual Courier keeps the fenced handoff.

    The unified prompt serves both paths. Relay forbids Manager ferrying of
    task text. Manual Courier still presents the tasks/qa path and the fenced
    QA or review prompt for the external Brain.
    """
    shipped = _read(SHIPPED)
    for forbidden in (
        "Please copy the entire contents of `tasks/qa/",
        "Manager ferries task files",
        "ferries task files and XML",
        "ferries task files by hand",
        "copy-paste relay instructions expected",
    ):
        assert forbidden not in shipped, f"relay ferrying instruction: {forbidden}"
    assert "The Manager never ferries task text" in shipped
    impl_line = (
        '"Task implemented, reasoning logged, Git diff injected, '
        'and QA/review chained via `brain_turn`."'
    )
    combined_line = (
        '"Combined task complete: discovery verified, implementation applied, '
        'Git diff injected, and QA/review chained via `brain_turn`."'
    )
    assert shipped.count(impl_line) == 1, "impl handoff line must appear exactly once"
    assert shipped.count(combined_line) == 1, "combined handoff line must differ"
    assert "QA/review prompt ready for the external Brain." in shipped
    agents = _read(ROOT_AGENTS)
    assert "please copy the contents of `tasks/qa/" not in agents
    assert "QA/review chained via `brain_turn`" in agents
    assert "do NOT emit copy-paste task ferrying instructions" in _read(EXECUTOR)
    assert "Revised-plan `brain_turn` chained with the discovery report." in shipped
    assert "A revised-plan `brain_turn` is chained" not in shipped
    assert "Relay Mode feeds that report through `brain_turn(context_paths=[...])`" in shipped
    assert "output the context report path for Orchestrator review" not in shipped
    hands_call = shipped.index("the Hands invokes that QA or review `brain_turn` itself")
    done_mark = shipped.index("you are DONE")
    assert hands_call < done_mark, "DONE must not precede the QA/review chain"
    assert "chain the next `brain_turn` yourself" not in shipped
    assert "chain the fix/review `brain_turn` calls yourself" not in shipped
    assert "XX-task-name.md" not in agents
    assert "Read the active task file's `**File:**` path" in agents
    changelog = (REPO / "CHANGELOG.md").read_text(encoding="utf-8")
    assert (
        "a literal `[path-injected:` marker typed in user text "
        "never counts as server-rendered path context"
    ) in changelog
    assert "a literal marker typed in user text never counts" not in changelog


def test_unified_brain_turn_topology():
    """The unified role names Manual Courier and Relay, and living sources carry no MODE tags."""
    role_text = (REPO / "prompts" / "fragments" / "02-role.md").read_text(
        encoding="utf-8"
    )
    assert "Manual Courier Mode" in role_text
    assert "Brain ACP Chat Relay Mode" in role_text
    assert "brain_turn" in role_text
    paths = [
        path
        for path in list((REPO / "prompts" / "fragments").glob("*.md"))
        + list((REPO / "prompts" / "fragments" / "personas").glob("*.md"))
        if path.name not in {"DECISIONS.md", "README.md"}
    ]
    for path in paths:
        content = path.read_text(encoding="utf-8")
        assert "<!--MODE:" not in content, path.name
        assert "<!--/MODE:" not in content, path.name


def test_manual_prompt_courier_and_fenced_xml():
    """The unified prompt is a fenced courier-plus-relay artifact with no MODE tags."""
    shipped = _read(SHIPPED)
    assert "<system_version>10.0.2</system_version>" in shipped
    assert "<!--MODE:" not in shipped
    assert "<!--/MODE:" not in shipped
    assert "Executive Technical Output Contract" in shipped
    assert "```xml" in shipped
    assert "Manual Courier Mode" in shipped
    assert "Relay Mode" in shipped
    assert "There is no LiteLLM automatic mode" in shipped
    for broken in (
        "\n Only produce",
        "\n Instruct the Hands",
        "\n **Machine-Readable",
        "\n Match approval",
    ):
        assert broken not in shipped, f"broken line in unified prompt: {broken!r}"


def test_assembler_rejects_retired_manual_mode_flag(tmp_path):
    """The retired `--mode manual` flag must exit non-zero and write no twin."""
    manual_out = tmp_path / "system-prompt.manual.md"
    proc = subprocess.run(
        [
            sys.executable,
            str(ASSEMBLER),
            "--mode",
            "manual",
            "--output",
            str(manual_out),
        ],
        capture_output=True,
        text=True,
        cwd=str(REPO),
    )
    assert proc.returncode != 0, proc.stderr[-2000:]
    assert not manual_out.exists()
    assert not (REPO / "system-prompt.manual.md").exists()


def test_capability_exact_grants_memory_tools():
    """Memory tools are in AVAILABLE_EXACT (capability.py)."""
    import re

    cap = (REPO / "mcp-brain-bridge" / "capability.py").read_text(encoding="utf-8")
    for tool in (
        "search_memory",
        "read_memory",
        "store_memory",
        "list_namespaces",
        "rebuild_memory_index",
        "delete_memory",
        "execute",
    ):
        assert f'"{tool}"' in cap, f"{tool} missing from AVAILABLE_EXACT"


def test_skill_templates_no_dsp_violations():
    """No 2>/dev/null on data/inspection commands in skill templates."""
    import re

    violations = []
    for path in (REPO / "skill-templates").rglob("*.md"):
        if "governance" in str(path):
            continue
        for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if "2>/dev/null" in line:
                violations.append(f"{path.relative_to(REPO)}:{i}")
    assert not violations, f"DSP violations found: {violations}"


def test_no_template_preservation_rule_in_prompts():
    """Template Preservation was deleted (W2); the Placeholder Ban covers it."""
    for path in (REPO / "prompts" / "fragments").glob("*.md"):
        content = path.read_text(encoding="utf-8")
        assert "Template Preservation" not in content, (
            f"Template Preservation remnant in {path.name}"
        )


def test_fragment_09_has_worked_examples():
    """09 carries two worked example blocks plus two templates (G1)."""
    text = _read(FRAGMENT_09)
    assert "<worked_examples>" in text
    lines = [
        line for line in text.splitlines() if "<hands_implementation_task>" in line
    ]
    assert len(lines) >= 4, f"expected 4+ template/example lines, got {len(lines)}"


def test_role_fragment_has_precedence_ladder():
    """02-role.md carries the conflict-resolving precedence ladder (G2)."""
    text = (REPO / "prompts" / "fragments" / "02-role.md").read_text(encoding="utf-8")
    assert "precedence" in text
    assert "ZAC and approval literals" in text


def test_no_mutable_year_in_system_context():
    """03-system_context.md carries no mutable year line (A3)."""
    text = (REPO / "prompts" / "fragments" / "03-system_context.md").read_text(
        encoding="utf-8"
    )
    assert "Remember it is 2026" not in text


def test_executor_carries_context_map_contract():
    """Executor owns the Context Map contract with per-site classes."""
    text = _read(EXECUTOR)
    assert "## Context Map Before Brain Calls" in text
    count = sum(1 for line in text.splitlines() if "Context-Map" in line)
    assert count >= 15, f"expected 15+ Context-Map lines, got {count}"


def test_fragment_09_carries_context_map_classes():
    """09 documents the Context-Map class of each template turn."""
    text = _read(FRAGMENT_09)
    count = sum(1 for line in text.splitlines() if "Context-Map" in line)
    assert count >= 5, f"expected 5+ Context-Map lines, got {count}"


def test_no_bare_context_paths_label():
    """A bare label in context_paths is rejected (forbidden shape)."""
    for base in (REPO / "agents", REPO / "prompts" / "fragments"):
        for path in base.rglob("*.md"):
            content = path.read_text(encoding="utf-8")
            assert 'context_paths=["' not in content, (
                f"bare context_paths label in {path.relative_to(REPO)}"
            )


def test_approval_never_count_canonical_in_constraints():
    """The negative-case list lives in the 13-constraints guard (P3)."""
    text = (REPO / "prompts" / "fragments" / "13-constraints.md").read_text(
        encoding="utf-8"
    )
    assert "These never count:" in text


def test_qa_persona_uses_verdict_format():
    """qa-engineer orders VERDICT form, never the bare Status form (W13)."""
    text = (REPO / "prompts" / "fragments" / "personas" / "qa-engineer.md").read_text(
        encoding="utf-8"
    )
    assert "Status (QA_PASSED" not in text
    assert "VERDICT: QA_PASSED" in text


def test_communication_examples_language_rule():
    """Example 4 is a translation example; the per-message clause is gone (W8)."""
    text = (REPO / "prompts" / "fragments" / "20-communication_examples.md").read_text(
        encoding="utf-8"
    )
    assert "follows the per-message request" not in text
    assert "Translation example" in text


def test_assembled_prompt_tags_balance():
    """Every XML tag opened in the shipped prompt is closed (V1)."""
    import re

    pairs = REPO / "tests" / "fixtures" / "prompt_tag_pairs.txt"
    shipped = _read(SHIPPED)
    code_free = re.sub(r"`[^`\n]*`", "", shipped)
    for line in pairs.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        open_tag, close_tag = line.split("|")
        assert code_free.count(open_tag) == code_free.count(close_tag), (
            f"tag imbalance: {open_tag} x{code_free.count(open_tag)} "
            f"vs {close_tag} x{code_free.count(close_tag)}"
        )
        assert code_free.count(open_tag) >= 1, f"tag absent: {open_tag}"


def test_approval_literal_single_home():
    """The full approval-literal block lives only in 13-constraints (V3)."""
    constraint = (REPO / "prompts" / "fragments" / "13-constraints.md").read_text(
        encoding="utf-8"
    )
    policy = (REPO / "prompts" / "fragments" / "24-language_policy.md").read_text(
        encoding="utf-8"
    )
    assert constraint.count("Approved for closure") >= 1
    assert "Approved for closure" not in policy
    assert "constraints fragment" in policy


def test_worked_examples_contain_literal_task_block():
    """The G1 examples are real blocks, not a description of blocks (V2).

    Unified prompt: two fenced examples, one ```xml and one ````xml.
    """
    text = _read(FRAGMENT_09)
    assert "<worked_examples>" in text
    section = text.split("<worked_examples>")[1].split("</worked_examples>")[0]
    assert section.count("<hands_implementation_task>") == 2
    assert section.count("</hands_implementation_task>") == 2
    assert "require_recipient" in section
    assert section.count("```xml") >= 1
    assert section.count("````xml") >= 1


def test_executor_has_no_hand_move_of_backlog_task():
    """Taking a task goes through claim_next, never git mv (V6)."""
    text = _read(EXECUTOR)
    assert "git mv tasks/backlog" not in text
    assert "call `claim_next(project_root, task_id)`" in text


def test_assembled_prompt_has_no_fragment_paths():
    """No fragment path or roster pointer reaches the shipped prompt (V14)."""
    shipped = _read(SHIPPED)
    assert "prompts/fragments/personas" not in shipped
    assert "Personas Roster" not in shipped


def test_qa_transition_absent_from_closure_step():
    """The closure step orders commit, never lint or qa_transition (V13)."""
    text = (REPO / "prompts" / "fragments" / "11-execution_workflow.md").read_text(
        encoding="utf-8"
    )
    step8 = text.split("Step 8:")[1].split("Step 9:")[0]
    assert step8.count("Closure sequence") == 1
    assert (
        "Do NOT call `lint_task_file` or `custom_context_qa_transition` again at this step."
        in step8
    )
    assert step8.count("custom_context_commit_and_clean_task") == 1


def test_validation_blocks_not_collapsed():
    """Validation blocks keep the expanded five-step list (V15)."""
    fragment = (REPO / "prompts" / "shared" / "validation-phase.md").read_text(
        encoding="utf-8"
    )
    shipped = _read(SHIPPED)
    assert "MANDATORY FIRST STEP): 1." not in fragment
    assert "MANDATORY FIRST STEP): 1." not in shipped
    assert "5. If no violations are found" in fragment
    assert "BUFFER ISOLATION (MANDATORY):" in fragment


def test_adr_test_counts_agree():
    """ADR-012 Decision and Rollback name the same assertion count (V17)."""
    import re

    text = (REPO / "prompts" / "fragments" / "DECISIONS.md").read_text(encoding="utf-8")
    adr = text.split("ADR-012")[1]
    counts = re.findall(r"(\d+) new regression assertions", adr)
    assert counts, "ADR-012 names no assertion count"
    assert len(set(counts)) == 1, f"ADR-012 counts disagree: {counts}"


def test_every_worked_example_has_validation_phase():
    """Every worked example carries one validation block (V24)."""
    text = _read(FRAGMENT_09)
    section = text.split("<worked_examples>")[1].split("</worked_examples>")[0]
    validation_blocks = section.count("<validation_phase>") + section.count(
        "<!--INCLUDE:shared/validation-phase.md"
    )
    assert validation_blocks == 2
    assert section.count("</validation_phase>") + section.count(
        "<!--INCLUDE:shared/validation-phase.md"
    ) == 2


def test_fragment_closing_tags_at_column_zero():
    """Each fragment's root closing tag starts at column zero (V25)."""
    import re

    for path in (REPO / "prompts" / "fragments").glob("*.md"):
        lines = path.read_text(encoding="utf-8").splitlines()
        root = None
        for line in lines:
            m = re.match(r"^<([a-z_]+)>$", line.strip())
            if m and not line.startswith((" ", "\t")):
                root = m.group(1)
                break
        if root is None:
            continue
        assert f"</{root}>" in lines, f"missing root close in {path.name}"
        idx = lines.index(f"</{root}>")
        assert not lines[idx][:1].isspace(), (
            f"indented root close in {path.name}:{idx + 1}"
        )


def test_approval_exclusion_list_single_home():
    """The exclusion list appears exactly once in the shipped prompt (V27)."""
    shipped = _read(SHIPPED)
    assert shipped.count("These never count:") == 1


def test_stage_tool_only_reruns_hunks():
    """stage_and_inject_diff appears only in its hunk-restaging role (V26)."""
    text = _read(EXECUTOR)
    assert "hunk-level re-staging" in text
    assert "Keep `custom_context_stage_and_inject_diff` only for hunk-level" in text


def test_format_guard_matches_prettierignore() -> None:
    """Every path class the prettier gate ignores must be skipped by the guard.

    Guard and gate share one exclusion source by design. If they drift, a
    fragment gets auto-formatted while the gate still checks it, or the
    reverse, and the assembler byte-identity gate breaks with no obvious cause.
    """
    root = Path(__file__).resolve().parent.parent
    ignored = [
        line.strip()
        for line in (root / ".prettierignore").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    guard = (root / "scripts" / "format-guard.sh").read_text(encoding="utf-8")
    missing = [entry for entry in ignored if entry not in guard]
    assert not missing, f"guard skips no arm for: {missing}"


def test_format_guard_extensions_match_config() -> None:
    """The guard's dispatch arms and opencode.json's extension list must be identical.

    The two lists are maintained by hand in different files. Parity here means a
    new extension lands in both or in neither.
    """
    root = Path(__file__).resolve().parent.parent
    config = json.loads((root / "opencode.json").read_text(encoding="utf-8"))
    configured = {
        ext.lstrip(".")
        for formatter in config["formatter"].values()
        for ext in formatter["extensions"]
    }
    guard = (root / "scripts" / "format-guard.sh").read_text(encoding="utf-8")
    dispatch = guard.split('case "${FILE##*.}" in', 1)[1].split("esac", 1)[0]
    armed = set()
    for line in dispatch.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or stripped.startswith("require"):
            continue
        armed.update(
            token.strip()
            for token in stripped.replace(")", "").split("|")
            if token.strip()
            and not token.strip().startswith("*")
            and " " not in token.strip()
            and token.strip() != ";;"
        )
    assert armed == configured, (
        f"drift: guard-only={armed - configured} config-only={configured - armed}"
    )


def test_script_sibling_decisions_exist() -> None:
    """Every `Decisions:` sibling path cited by a script must resolve on disk.

    A phantom sibling pointer sends a reader to a file that does not exist.
    """
    root = Path(__file__).resolve().parent.parent
    pattern = re.compile(r"Decisions:\s*(\S+?)\s*$")
    missing = []
    for script in sorted((root / "scripts").glob("*.sh")):
        for line in script.read_text(encoding="utf-8").splitlines()[:5]:
            match = pattern.search(line)
            if match and not (root / match.group(1)).exists():
                missing.append(f"{script.name}: {match.group(1)}")
    assert not missing, f"phantom sibling docs: {missing}"


def test_prettierignore_covers_guard_arms() -> None:
    """Every path class the guard skips must also be ignored by the prettier gate.

    The companion test proves the ignore file is covered by the guard. This one
    proves the reverse, so neither list can grow an entry the other lacks. The
    guard cannot read `.prettierignore` portably in Bash, so the two lists are
    duplicated by necessity and pinned here in both directions.
    """
    root = Path(__file__).resolve().parent.parent
    guard = (root / "scripts" / "format-guard.sh").read_text(encoding="utf-8")
    block = guard.split('case "$REL" in', 1)[1]
    arm_line = next(line for line in block.splitlines() if "|" in line and ")" in line)
    armed = [
        token.strip().rstrip("/*")
        for token in arm_line.replace(")", "").split("|")
        if token.strip()
    ]
    ignored = [
        line.strip()
        for line in (root / ".prettierignore").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    missing = [entry for entry in armed if not any(entry in line for line in ignored)]
    assert armed, "could not parse the exclusion arm from scripts/format-guard.sh"
    assert not missing, f"ignore file covers no entry for: {missing}"


def test_concision_contract_mirrored_in_all_surfaces():
    """Pin the full canonical concision body across every shipped surface.

    AC1 and AC2 claim one identical rule in the fragment, the assembled
    prompt, and both cognitive agents. An opening-clause needle passes after
    a partial body edit, so this test lifts the complete sentence set from
    the canonical bullet, strips the fragment-only closing sentence, and
    demands exactly one occurrence of the full string on every surface.
    The fragments-tree scan still rejects a fifth copy anywhere.
    """
    marker = "- **Manager-Facing Concision Contract:** "
    fragment = (REPO / "prompts/fragments/13-constraints.md").read_text(
        encoding="utf-8"
    )
    line = next(l for l in fragment.splitlines() if l.startswith(marker))
    body = line[len(marker) :]
    tail = (
        " It replaces every earlier length budget in this prompt and in "
        "both cognitive agents."
    )
    assert body.endswith(tail), "canonical body lost its fragment-only tail"
    shared = body[: -len(tail)]
    assert shared.startswith("Every user-facing response MUST answer first")
    assert len(shared) > 400, "canonical body extraction failed"

    surfaces = (
        "prompts/fragments/13-constraints.md",
        "system-prompt.md",
        "agents/cognitive-executor.md",
        "agents/cognitive-discovery.md",
    )
    for surface in surfaces:
        text = (REPO / surface).read_text(encoding="utf-8")
        assert text.count(shared) == 1, f"full-copy drift in {surface}"

    needle = "Every user-facing response MUST answer first"
    hits = sorted(
        path.name
        for path in (REPO / "prompts" / "fragments").rglob("*.md")
        if needle in path.read_text(encoding="utf-8")
    )
    assert hits == ["13-constraints.md"], f"unexpected concision copies: {hits}"


def test_reject_mode_tags_accepts_unified_body():
    _reject_mode_tags("unified body without markers", "fixture.md")


def test_reject_mode_tags_raises_on_opening_tag():
    with pytest.raises(ValueError, match="Leftover mode tag"):
        _reject_mode_tags("<!--MODE:manual-->x", "fixture.md")


def test_reject_mode_tags_raises_on_closing_tag():
    with pytest.raises(ValueError, match="Leftover mode tag"):
        _reject_mode_tags("x<!--/MODE:automatic-->", "fixture.md")


def test_reject_mode_tags_raises_on_paired_block():
    with pytest.raises(ValueError, match="Leftover mode tag"):
        _reject_mode_tags(
            "<!--MODE:manual-->\nhello\n<!--/MODE:manual-->",
            "fixture.md",
        )


def test_cognitive_mode_config_is_manual_by_default():
    """The code-backed switch ships locked to manual courier mode."""
    import json

    path = REPO / ".opencode" / "cognitive-mode.json"
    assert path.is_file(), "missing .opencode/cognitive-mode.json"
    # Index inspection still fails a staged or committed "relay" default.
    # An unstaged local relay override is ignored so the full suite can run
    # while the committed contract stays manual.
    if (REPO / ".git").exists():
        proc = subprocess.run(
            ["git", "show", ":.opencode/cognitive-mode.json"],
            cwd=REPO,
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode == 0, (
            f"git show :.opencode/cognitive-mode.json failed: {proc.stderr}"
        )
        raw = proc.stdout
    else:
        # Non-git checkouts have no index, so the worktree file is the contract.
        raw = path.read_text(encoding="utf-8")
    data = json.loads(raw)
    assert data.get("mode") == "manual"


def test_executor_documents_mechanical_manual_mode():
    """The executor carries a manual protocol with fenced QA/review handoffs."""
    text = _read(EXECUTOR)
    assert "## Manual Mode Protocol" in text
    section = text.split("## Manual Mode Protocol", 1)[1].split("## Planning Gate", 1)[
        0
    ]
    for needle in (
        ".opencode/cognitive-mode.json",
        "COGNITIVE_MODE",
        "MODE_LOCKED_MANUAL",
        "custom_context",
        "[QA Engineer]",
        "[Code Reviewer]",
        "Never call `brain_turn`",
    ):
        assert needle in section, needle


def test_discovery_documents_fast_path_manual_mode():
    """Discovery describes the batched fast path without mandatory subagent stitching."""
    text = DISCOVERY.read_text(encoding="utf-8")
    assert "one or two batched `custom_context` calls" in text
    assert "Do not spawn subagents or merge edits by default" in text


def test_prompt_refactor_uses_justification_not_reasoning_log():
    """The prompt-refactor template never emits the banned reasoning log tag."""
    text = (REPO / "skill-templates" / "prompt-refactor" / "SKILL.md").read_text(
        encoding="utf-8"
    )
    assert "reasoning_log" not in text
    assert "<justification>" in text


def test_skill_templates_document_dual_mode_awareness():
    """Skill templates branch on the code-backed mode instead of forcing automation."""
    search = (REPO / "skill-templates" / "code-search" / "SKILL.md").read_text(
        encoding="utf-8"
    )
    generate = (
        REPO / "skill-templates" / "kanban-lifecycle" / "templates" / "01-generate.md"
    ).read_text(encoding="utf-8")
    audit = (
        REPO / "skill-templates" / "governance" / "templates" / "audit.md"
    ).read_text(encoding="utf-8")
    assert "Never call `brain_turn` in manual mode" in search
    assert "In manual mode, keep the task in `tasks/backlog/`" in generate
    assert "[PROJECT_ROOT]/.opencode/cognitive-mode.json" in audit
    assert "manual mode, delivery is the `tasks/qa/` path" in audit


def _parse_jsonc(text):
    import json
    import re

    # Strip // and /* */ comments, then drop trailing commas before } or ].
    text = re.sub(r"//.*?$", "", text, flags=re.MULTILINE)
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
    text = re.sub(r",(\s*[}\]])", r"\1", text)
    return json.loads(text)


def test_smart_compact_config_tuned_for_200k_window():
    """The project smart-compact config is tuned for a 200k Hands window."""
    path = REPO / ".opencode" / "smart-compact.jsonc"
    cfg = _parse_jsonc(path.read_text(encoding="utf-8"))
    awareness = cfg["awareness"]
    pruning = cfg["pruning"]
    assert cfg["enabled"] is True
    assert awareness["contextWindowTokens"] == 200000
    assert 0 < awareness["autoTrimRatio"] <= 0.25
    assert 0 < awareness["warnAtTokens"] <= 50000
    assert awareness["warnAtTokens"] < awareness["emergencyAtTokens"] <= 100000
    assert pruning["preserveRecentTurns"] == 1
    assert "skill" in pruning["protectedTools"]
    assert "skill" not in pruning["discardTools"]


def test_executor_enforces_post_task_compact_and_200k_window():
    """The executor carries a 200k SmartCompact trigger and post-task reset."""
    text = _read(EXECUTOR)
    assert "200k" in text
    assert "36k" in text
    assert "60k" in text
    assert "200k budget with a reminder at 120k and an emergency at 160k" not in text
    assert "compact_context" in text
    assert 'mode: "compact"' in text and "keepTurns: 0" in text


def test_docs_compaction_aligned_to_200k():
    """docs/compaction.md carries the 200k numbers and no stale 500k/90k/150k pins."""
    text = (REPO / "docs" / "compaction.md").read_text(encoding="utf-8")
    for needle in ("200000", "36000", "60000", "0.20"):
        assert needle in text, f"missing {needle} in docs/compaction.md"
    for stale in ("500000", "90000", "150000"):
        assert stale not in text, f"stale {stale} in docs/compaction.md"


def test_prompt_composer_defaults_to_manual_prompt():
    """The composer fetches only the unified prompt and shows no mode switcher."""
    html = (REPO / "tools" / "prompt-composer" / "index.html").read_text(
        encoding="utf-8"
    )
    assert "system-prompt.manual.md" not in html
    assert "SYSTEM_PROMPT_URL" in html
    assert 'id="prompt-mode-badge"' in html
    assert "Unified Prompt" in html
    assert 'id="prompt-mode"' not in html
    assert "onPromptModeChange()" not in html
    assert "system-prompt.md" in html
    assert '<option value="automatic">' not in html
    readme = (REPO / "tools" / "prompt-composer" / "README.md").read_text(
        encoding="utf-8"
    )
    assert "GitHub Pages" in readme
    assert "system-prompt.md" in readme
    assert "system-prompt.manual.md" not in readme
    for stale in ("fragment sources", "manifest.txt", "authoring workflow"):
        assert stale not in readme, f"stale composer description: {stale}"


def test_docs_reconcile_dual_mode_switch():
    """Root and bound docs describe the code-backed mode switch consistently."""
    for name in ("AGENTS.md", "docs/architecture.md", "docs/brain-bridge.md"):
        text = (REPO / name).read_text(encoding="utf-8")
        for needle in (
            ".opencode/cognitive-mode.json",
            "COGNITIVE_MODE",
            "system-prompt.md",
        ):
            assert needle in text, f"{name} missing {needle}"
        assert "system-prompt.manual.md" not in text, f"{name} still names the manual twin"
    bridge = (REPO / "docs" / "brain-bridge.md").read_text(encoding="utf-8")
    assert "MODE_LOCKED_MANUAL" in bridge
    assert "Hands invokes brain_turn directly" not in bridge
    assert "MODE: MANUAL — xml-fenced blocks expected" not in bridge
    assert not (REPO / "docs" / "openchamber.md").exists()


def test_manual_mode_discovery_is_single_file_and_concise():
    """Manual Mode discovery compiles one file and outputs one path line only."""
    manual = _read(SHIPPED)
    assert "<hands_discovery_task>" in manual
    discovery_block = manual.split("<hands_discovery_task>", 1)[1].split(
        "</hands_discovery_task>", 1
    )[0]
    assert "### Context Manifest" not in discovery_block
    assert "Context-Paths:" not in discovery_block
    assert "custom_context.read_source_files" in discovery_block
    assert "Discovery report ready at" in discovery_block
    assert (
        "Do NOT create separate tree, graph, or signature report files"
        in discovery_block
    )
    assert "\\`context-reports" not in manual

    executor = _read(EXECUTOR)
    manual_sec = executor.split("## Manual Mode Protocol", 1)[1].split(
        "## Planning Gate", 1
    )[0]
    assert "Do NOT create separate" in manual_sec
    assert "Discovery report ready at" in manual_sec


def test_task_475_amendment_role_agent_skill_contracts():
    """Verify Task 475 amendment upgrades across prompts, agents, and skills."""
    for prompt_file in (SHIPPED,):
        text = _read(prompt_file)
        for needle in (
            "Failure Modes & Blast Radius",
            "24x24px",
            "aria-live",
            "32 KiB",
            "tasks/qa/",
            "QA_REJECTED",
            "[NIT]`-only items never block",
        ):
            assert needle in text, f"{prompt_file.name} missing {needle}"

    executor = _read(EXECUTOR)
    assert "In `manual` mode, never call `brain_turn`" in executor
    assert "avoid subagent sprawl" in executor

    discovery = _read(REPO / "agents" / "cognitive-discovery.md")
    assert "Stop-on-Satisfaction" in discovery

    prompt_refactor = _read(REPO / "skill-templates" / "prompt-refactor" / "SKILL.md")
    assert "Prefix Cache Hygiene" in prompt_refactor

    testing_verif = _read(
        REPO / "skill-templates" / "testing-verification" / "SKILL.md"
    )
    assert "4-Category Test Matrix" in testing_verif


def test_task_type_enum_synced_across_linter_docs_skills_prompts_and_agents():
    """VALID_TASK_TYPES_STR must appear on every canonical and generated surface."""
    import importlib

    server_path = REPO / "mcp-lint-server" / "server.py"
    spec = importlib.util.spec_from_file_location("lint_server_type_sync", server_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    enum = mod.VALID_TASK_TYPES_STR

    canonical = [
        REPO / "docs" / "data_model.md",
        REPO / "skill-templates" / "kanban-lifecycle" / "SKILL.md",
        REPO / "skill-templates" / "kanban-lifecycle" / "templates" / "01-generate.md",
        REPO / "skill-templates" / "kanban-lifecycle" / "templates" / "02-lint.md",
        REPO / "skill-templates" / "kanban-lifecycle" / "templates" / "04-archive.md",
        REPO / "prompts" / "fragments" / "13-constraints.md",
        REPO / "system-prompt.md",
        REPO / "agents" / "cognitive-executor.md",
    ]
    for path in canonical:
        assert enum in _read(path), f"{path.relative_to(REPO)} missing {enum}"

    executor_copies = sorted((REPO / "harnesses").glob("**/cognitive-executor.md"))
    skill_copies = sorted(
        (REPO / "harnesses").glob("**/kanban-lifecycle/SKILL.md")
    )
    assert executor_copies, "expected generated harness cognitive-executor.md copies"
    assert skill_copies, "expected generated harness kanban-lifecycle SKILL.md copies"
    for path in executor_copies + skill_copies:
        assert enum in _read(path), f"{path.relative_to(REPO)} missing {enum}"


def test_single_turn_brainstorm_plus_blueprint_contract():
    """Grounded brainstorm turns must deliver the Step 3 Blueprint in the same turn."""
    frag_05 = _read(REPO / "prompts" / "fragments" / "05-user_input_processing.md")
    frag_11 = _read(REPO / "prompts" / "fragments" / "11-execution_workflow.md")
    frag_12 = _read(REPO / "prompts" / "fragments" / "12-brainstorming_protocol.md")
    shipped = _read(SHIPPED)
    for text in (frag_11, shipped):
        assert "Same-Turn Blueprint Continuity" in text
        assert "in the SAME turn" in text
    assert "full Step 3 Markdown Blueprint in the SAME turn" in frag_05
    assert "full Step 3 Markdown Blueprint for the selected path in the same turn" in frag_12
    # Context-Before-Plan halt must remain enforced.
    assert "halt for Discovery first" in frag_05


def test_voice_normalization_wispr_rules_portable_and_english_only():
    """Step 0.7 and prompt-refactor cover disfluency, backtracking, and code-switching without leaks."""
    frag_05 = _read(REPO / "prompts" / "fragments" / "05-user_input_processing.md")
    skill = _read(REPO / "skill-templates" / "prompt-refactor" / "SKILL.md")
    executor = _read(EXECUTOR)
    conventions = _read(REPO / "docs" / "conventions.md")
    for text in (frag_05, skill, executor):
        lower = text.lower()
        assert "backtracking" in lower
        assert "false starts" in lower
        assert "canonical" in lower or "backticks" in lower
    assert "Voice-to-Text & Mixed-Language Normalization" in skill
    assert "backtracking" in conventions.lower()
    # Skill portability: zero HQ-specific repo paths in prompt-refactor template.
    for forbidden_hq in ("cognitive-lead-hq", "/home/mohammad", "mcp-brain-bridge"):
        assert forbidden_hq not in skill, f"HQ path leaked into portable skill: {forbidden_hq}"
    # English-only prompt artifact purity: zero Persian/Arabic script characters in these sources.
    non_latin = re.compile(r"[\u0600-\u06FF]")
    for label, text in (
        ("05-user_input_processing.md", frag_05),
        ("prompt-refactor/SKILL.md", skill),
        ("agents/cognitive-executor.md", executor),
    ):
        assert not non_latin.search(text), f"non-English literal leaked into {label}"


def test_executor_and_harnesses_enforce_always_english_and_prompt_refactor():
    """Every executor copy must forbid language mirroring and keep approval-literal bypass."""
    lang_policy = _read(REPO / "prompts" / "fragments" / "24-language_policy.md")
    assert "never mirror non-English user input" in lang_policy
    assert "standalone English approval literals" in lang_policy

    copies = [EXECUTOR]
    copies.extend(sorted((REPO / "harnesses").glob("*/agents/cognitive-executor.md")))
    copies.extend(sorted((REPO / "harnesses").glob("*/skills/cognitive-executor/SKILL.md")))
    assert len(copies) >= 9, f"expected source + generated executor copies, got {len(copies)}"
    for path in copies:
        text = _read(path)
        assert "Language & Normalization Hard Gate" in text, path
        assert "NEVER mirror Persian or any other non-English input language" in text, path
        assert "standalone English approval literals" in text, path
        # Zero task numbers or forbidden headless tokens in prompt-facing agent files.
        assert "Task 510" not in text, path
        assert "brain-viewer" not in text, path


def test_bounded_semantic_emoji_policy_preserves_approval_and_machine_guards():
    """Bounded semantic icons replace blanket prose ban while approval & machine gates stay strict."""
    frag_13 = _read(REPO / "prompts" / "fragments" / "13-constraints.md")
    frag_20 = _read(REPO / "prompts" / "fragments" / "20-communication_examples.md")
    shipped = _read(SHIPPED)
    executor = _read(EXECUTOR)

    for text in (frag_20, shipped):
        assert "No emoji." not in text
        assert "Bounded Semantic Emoji & Visual Readability Policy" in text
        assert "at most one per heading or status badge" in text
        assert "machine/audit channels" in text
    assert "never emit emoji" not in executor
    assert "restrained semantic status icon" in executor.lower()
    # Approval gate MUST keep rejecting emoji-only replies verbatim.
    assert "emoji-only replies" in frag_13
    assert "emoji-only replies" in shipped


def test_tri_mode_relay_documented_across_agents_skills_and_docs():
    """Tri-mode relay wording must land in agents, portable skills, and docs."""
    copies = [EXECUTOR]
    copies.extend(sorted((REPO / "harnesses").glob("*/agents/cognitive-executor.md")))
    copies.extend(sorted((REPO / "harnesses").glob("*/skills/cognitive-executor/SKILL.md")))
    assert len(copies) >= 9, f"expected source + generated executor copies, got {len(copies)}"
    required = (
        "### Relay Mode Protocol",
        "Execute relay handoff tasks/.relay/inbox/",
        "Handoff-ID:",
        "RELAY_PAUSED",
        "RELAY_APPROVAL_REQUIRED",
        "HUMAN_GATE_REQUIRED",
    )
    for path in copies:
        text = _read(path)
        for needle in required:
            assert needle in text, f"{needle!r} missing from {path}"
        assert "brain-viewer" not in text, path
        assert "render_output" not in text, path
        assert "Task 511" not in text, path

    discovery = _read(DISCOVERY)
    assert "In `relay` mode the manifest feeds `brain_turn(context_paths=[...])`" in discovery

    skill_paths = (
        REPO / "skill-templates" / "brain-orchestration" / "SKILL.md",
        REPO / "skill-templates" / "code-search" / "SKILL.md",
        REPO / "skill-templates" / "kanban-lifecycle" / "templates" / "01-generate.md",
        REPO / "skill-templates" / "governance" / "templates" / "audit.md",
    )
    for path in skill_paths:
        text = _read(path)
        assert "relay" in text, f"relay mode missing from {path}"

    search = _read(REPO / "skill-templates" / "code-search" / "SKILL.md")
    generate = _read(
        REPO / "skill-templates" / "kanban-lifecycle" / "templates" / "01-generate.md"
    )
    audit = _read(REPO / "skill-templates" / "governance" / "templates" / "audit.md")
    kanban = _read(REPO / "skill-templates" / "kanban-lifecycle" / "SKILL.md")
    assert "Never call `brain_turn` in manual mode" in search
    assert "In manual mode, keep the task in `tasks/backlog/`" in generate
    assert "[PROJECT_ROOT]/.opencode/cognitive-mode.json" in audit
    assert "manual mode, delivery is the `tasks/qa/` path" in audit
    assert "-exec basename {} \\;" in kanban
    assert "find tasks/ -type f -name \"*.md\" | grep -Eo" not in kanban

    for doc in (
        REPO / "AGENTS.md",
        REPO / "docs" / "architecture.md",
        REPO / "docs" / "brain-bridge.md",
    ):
        text = _read(doc)
        assert "manual" in text and "automatic" in text and "relay" in text, doc

    bridge_doc = _read(REPO / "docs" / "brain-bridge.md")
    assert "RELAY_PAUSED" in bridge_doc
    assert "Handoff-ID:" in bridge_doc


def test_self_improvement_sensor_and_workspace_body_file_contract():
    """Passive sensor logs, digest/export tools, and workspace body-file must ship together."""
    fragment_01 = _read(FRAGMENT_01)
    fragment_21 = _read(REPO / "prompts" / "fragments" / "21-self_improvement_protocol.md")
    shipped = _read(SHIPPED)
    for text in (fragment_01, shipped):
        assert "<system_version>10.0.2</system_version>" in text
    for text in (fragment_21, shipped):
        assert "tasks/.sessions/friction-sensors.jsonl" in text
        assert "tasks/.sessions/hq-sensor-exports.jsonl" in text
        assert "build_retrospective_digest" in text
        assert "export_hq_sensor_issue" in text
        assert "/tmp/hq-sensor-issue.md" not in text

    copies = [EXECUTOR]
    copies.extend(sorted((REPO / "harnesses").glob("*/agents/cognitive-executor.md")))
    copies.extend(sorted((REPO / "harnesses").glob("*/skills/cognitive-executor/SKILL.md")))
    assert len(copies) >= 9, f"expected source + generated executor copies, got {len(copies)}"
    for path in copies:
        text = _read(path)
        assert "build_retrospective_digest" in text, path
        assert "export_hq_sensor_issue" in text, path
        assert "brain-viewer" not in text, path
        assert "render_output" not in text, path
        assert "Task 512" not in text, path

    archive = _read(
        REPO / "skill-templates" / "kanban-lifecycle" / "templates" / "04-archive.md"
    )
    assert "build_retrospective_digest" in archive


def test_executor_inbox_pointer_authorizes_relay_qa_review_chaining() -> None:
    """Inbox pointers must authorize Relay Mode chaining even when git mode stays manual."""
    copies = [
        EXECUTOR,
        REPO / "harnesses" / "cognitive-lead-cursor" / "agents" / "cognitive-executor.md",
        REPO / "harnesses" / "cognitive-lead-opencode" / "agents" / "cognitive-executor.md",
        REPO / "harnesses" / "cognitive-lead-grok" / "agents" / "cognitive-executor.md",
    ]
    for path in copies:
        text = _read(path)
        lower = text.lower()
        assert "Execute relay handoff tasks/.relay/inbox/" in text, path
        assert "cognitive-mode.json" in text, path
        assert "manual" in lower, path
        assert "COGNITIVE_MODE" in text, path
        assert "unset" in lower, path
        assert "Relay Mode" in text, path
        assert "Handoff-ID:" in text, path
        assert "brain_turn" in text, path
        assert "QA" in text and "Code Review" in text, path
        assert "copy-paste" in lower, path
        assert "MODE_LOCKED_MANUAL" in text, path
        assert "only if" in lower or "only when" in lower, path
        assert "brain-viewer" not in text, path
        assert "Task 515" not in text, path


def test_executor_relay_mode_forbids_shell_question_tool_on_human_gates():
    """Relay Mode must idle on human gates and must not call the shell question tool."""
    copies = [EXECUTOR]
    copies.extend(sorted((REPO / "harnesses").glob("*/agents/cognitive-executor.md")))
    copies.extend(sorted((REPO / "harnesses").glob("*/skills/cognitive-executor/SKILL.md")))
    assert len(copies) >= 9, f"expected source + generated executor copies, got {len(copies)}"
    scope_guard = (
        "**Scope guard (direct automatic mode only — NOT relay mode):** This section applies ONLY to direct `automatic` mode without Brain ACP Chat."
    )
    for path in copies:
        text = _read(path)
        automatic = text.split("### Review-approval relay (automatic mode)", 1)[1].split(
            "### Review-approval & closure (manual courier mode)", 1
        )[0]
        assert scope_guard in automatic, path
        assert "skip this section completely" in automatic, path
        assert "NEVER call the shell `question` tool on `PO_REVIEW_PENDING`" in automatic, path
        relay = text.split('### Relay Mode Protocol (COGNITIVE_MODE=relay / mode: "relay")', 1)[1]
        assert "Human-Gate Idle Rule" in relay, path
        for needle in (
            "HUMAN_GATE_REQUIRED",
            "RELAY_APPROVAL_REQUIRED",
            "RELAY_PAUSED",
            "PO_REVIEW_PENDING",
        ):
            assert needle in relay, f"{needle!r} missing from Relay Mode Protocol in {path}"
        assert "NEVER invoke the shell `question` tool" in relay, path
        assert "go idle" in relay.lower() or "Hands is now idle" in relay, path
        assert "Brain ACP Chat" in relay, path
        assert "brain-viewer" not in text, path
        assert "render_output" not in text, path
        assert "Task 517" not in text, path


def _copy_prompt_tree(tmp_path: Path) -> Path:
    """Copy the live prompts tree so a negative assembly case cannot mutate sources.

    Args:
        tmp_path: Pytest scratch directory that owns the copied tree.

    Returns:
        The copied ``prompts/`` directory, whose parent layout matches the
        assembler include resolver (``fragments/`` beside ``shared/``).
    """
    dest = tmp_path / "prompts"
    shutil.copytree(REPO / "prompts", dest)
    return dest


def test_unified_system_prompt_retires_dual_mode_and_stages(tmp_path):
    """Unified prompt contract: one artifact, no mode tags, no stage twin.

    Happy: fragment and shipped prompt declare 10.0.2, the shipped prompt
    carries zero MODE tags, and ``--check`` exits 0.
    Boundary: the manual twin, stage manifest, and stage artifacts are gone,
    and Prompt Composer fetches only ``system-prompt.md``.
    Negative: a leftover MODE tag raises ``ValueError``, and the retired
    ``--mode manual`` / ``--stages`` flags exit non-zero.
    Concurrency: four parallel assemblies write byte-identical copies of the
    shipped prompt.
    """
    fragment = _read(FRAGMENT_01)
    shipped = _read(SHIPPED)
    assert "<system_version>10.0.2</system_version>" in fragment
    assert "<system_version>10.0.2</system_version>" in shipped
    assert "<!--MODE:" not in shipped
    assert "<!--/MODE:" not in shipped
    check = subprocess.run(
        [sys.executable, str(ASSEMBLER), "--check"],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    )
    assert check.returncode == 0, check.stderr

    assert not (REPO / "system-prompt.manual.md").exists()
    assert not (REPO / "prompts" / "stage-manifest.json").exists()
    stage_dir = REPO / "build" / "stage-prompts"
    stage_artifacts = (
        sorted(stage_dir.glob("system-prompt.*.md")) if stage_dir.is_dir() else []
    )
    assert stage_artifacts == []
    composer = _read(REPO / "tools" / "prompt-composer" / "index.html")
    assert "system-prompt.md" in composer
    assert "system-prompt.manual.md" not in composer
    assert '<option value="automatic">' not in composer

    prompts_copy = _copy_prompt_tree(tmp_path)
    stray = prompts_copy / "fragments" / "04-ai_objective.md"
    stray.write_text(
        stray.read_text(encoding="utf-8")
        + "\n<!--MODE:automatic-->\nstray automatic\n<!--/MODE:automatic-->\n"
        + "<!--MODE:manual-->\nstray manual\n<!--/MODE:manual-->\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError):
        assemble_system_prompt.assemble(
            output_path=str(tmp_path / "stray.md"),
            fragments_dir=str(prompts_copy / "fragments"),
            shared_dir=str(prompts_copy / "shared"),
            manifest_path=str(prompts_copy / "manifest.txt"),
        )
    for flag in ("--mode", "--stages"):
        args = [sys.executable, str(ASSEMBLER), flag]
        if flag == "--mode":
            args.append("manual")
        proc = subprocess.run(
            args,
            cwd=REPO,
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode != 0, flag

    shipped_bytes = SHIPPED.read_bytes()

    def _assemble_one(index: int) -> bytes:
        out = tmp_path / f"concurrent-{index}.md"
        assemble_system_prompt.assemble(
            output_path=str(out),
            fragments_dir=str(REPO / "prompts" / "fragments"),
            shared_dir=str(REPO / "prompts" / "shared"),
            manifest_path=str(REPO / "prompts" / "manifest.txt"),
        )
        return out.read_bytes()

    with ThreadPoolExecutor(max_workers=4) as pool:
        blobs = list(pool.map(_assemble_one, range(4)))
    assert len(blobs) == 4
    assert all(blob == shipped_bytes for blob in blobs)


def test_assembler_check_runs_from_outside_repo_cwd(tmp_path):
    """`--check` must resolve repo paths from the assembler file, not the process CWD."""
    result = subprocess.run(
        [sys.executable, str(ASSEMBLER), "--check"],
        cwd=str(tmp_path),
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "check: system-prompt.md is current" in result.stdout
    assert assemble_system_prompt.REPO_ROOT == REPO


def test_relay_execute_handoff_continuation_and_closure_gate_documented():
    """Relay continuation and the canonical closure pytest gate must be documented.

    Happy: executor, both Hands fragments, and the assembled prompt name
    ``execute_handoff``. The discovery fragment no longer orders an
    unconditional stop before the Relay ``brain_turn``. Conventions name
    the full ``uv run`` closure command, and the global workflow fragment
    does not hardcode the repository-specific pytest invocation.
    """
    executor = _read(EXECUTOR)
    fragment_09 = _read(FRAGMENT_09)
    fragment_11 = _read(REPO / "prompts" / "fragments" / "11-execution_workflow.md")
    shipped = _read(SHIPPED)
    conventions = _read(REPO / "docs" / "conventions.md")
    for text in (executor, fragment_09, fragment_11, shipped):
        assert "execute_handoff" in text
    assert "Once the report is generated, STOP." not in fragment_09
    assert "architecture mismatch): STOP." not in fragment_09
    assert "python -m pytest tests/ -q" not in fragment_11
    assert "python -m pytest tests/ -q" not in shipped
    assert (
        "rtk test uv run --offline --project mcp-context-server --with pytest "
        "--with agent-client-protocol==0.12.1 python -m pytest tests/ -q"
    ) in conventions


def test_mcp_lint_server_tests_do_not_poison_sys_modules_server_and_mobile_font_docs_match():
    """Lint tests must not shadow ``server``, and mobile font docs must match code.

    Happy: a fresh interpreter can import the lint regression module without
    placing ``server`` in ``sys.modules`` or the lint directory on ``sys.path``.
    Boundary: invoking the archive-path lint case still leaves the lint server
    registered only as ``mcp_lint_server_under_test``.
    Boundary: the mobile helper comment and the phone docs state the live
    14px portrait and 15px landscape defaults, not the stale 12px/14px pair.
    """
    lint_test = REPO / "mcp-lint-server" / "tests" / "test_deleted_skill_refs.py"
    lint_dir = REPO / "mcp-lint-server"
    probe = (
        "import importlib.util, sys, tempfile\n"
        "from pathlib import Path\n"
        f"path = Path({str(lint_test)!r})\n"
        "spec = importlib.util.spec_from_file_location('lint_deleted_skill_refs_probe', path)\n"
        "mod = importlib.util.module_from_spec(spec)\n"
        "sys.modules[spec.name] = mod\n"
        "spec.loader.exec_module(mod)\n"
        "with tempfile.TemporaryDirectory() as tmp_dir:\n"
        "    mod.test_archive_path_excluded_for_deleted_skill(Path(tmp_dir))\n"
        "assert 'server' not in sys.modules\n"
        "assert 'mcp_lint_server_under_test' in sys.modules\n"
        f"assert {str(lint_dir)!r} not in sys.path\n"
    )
    result = subprocess.run(
        [sys.executable, "-c", probe],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    mobile = _read(REPO / "scripts" / "web-shell-mobile.js")
    docs = _read(REPO / "docs" / "web-shell.md")
    assert "Portrait phones get 12px" not in mobile
    assert "Portrait phones get 14px, landscape phones get 15px." in mobile
    assert "12px in portrait, 14px in landscape" not in docs
    assert "14px in portrait, 15px in landscape" in docs


def test_relay_rule_violation_warning_forwards_via_brain_turn_and_t2_global_sync_gated():
    """Relay rule-violation halts forward to the Brain, and T2 global sync stays gated."""
    validation_shared = _read(REPO / "prompts" / "shared" / "validation-phase.md")
    fragment_09 = _read(FRAGMENT_09)
    fragment_13 = _read(REPO / "prompts" / "fragments" / "13-constraints.md")
    executor = _read(EXECUTOR)
    shipped = _read(SHIPPED)
    conventions = _read(REPO / "docs" / "conventions.md")
    llm_txt = _read(REPO / "LLM.txt")
    upgrade_mem = _read(REPO / ".opencode" / "memory" / "workflows" / "global-install-upgrade.md")
    for text in (validation_shared, fragment_09, executor, shipped):
        assert "RULE VIOLATION WARNING" in text
        assert "brain_turn(include_diff=False, context_paths=[])" in text
    assert "run no bash commands before validation passes" in executor
    for text in (fragment_13, shipped):
        assert "Exception (Manager-Approved T2 Global Sync):" in text
        assert "LLM.txt" in text
        assert "never restarting session-hosting daemons" in text
    for text in (conventions, executor):
        assert "Manager-approved T2 global upgrade" in text
        assert "uv sync --frozen" in text
    for text in (llm_txt, upgrade_mem):
        assert "With explicit Manager T2 approval" in text
        assert "never mid-`brain_turn`" in text
    assert "v10.0.2" in upgrade_mem
    assert "v10.0.0" not in upgrade_mem

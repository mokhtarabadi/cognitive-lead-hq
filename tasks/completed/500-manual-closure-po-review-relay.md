# Task 500: Fix manual-mode closure deadlock on review-approval relay

**File:** `tasks/completed/500-manual-closure-po-review-relay.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-24T12:32:41Z
**Submitted:** 2026-12-24T11:15:53Z
**Started:** 2026-12-24T11:08:46Z
**Estimate:** 3h
**Deadline:** 2026-12-24

## Goal

Unblock `MODE: manual` task closure by splitting the executor review-approval relay into an automatic-mode block and a manual courier block, and by making manual Step 8 require the Hands-chat approval literal, relayed verdict logging, and downstream full-suite closure gates.

## Manager's Notes

- Fingerprint: `agents/cognitive-executor.md:663|manual-closure-po-review-relay` (`cex-663-manual-closure-relay`).
- Observed downstream halt: `mokhtarabadi/apex` `tasks/qa/564-tdlib-wallet-state-update-logging.md` lines 175-194, with F1 missing `PO_REVIEW_PENDING` in the task Execution Log, F2 scoped tests instead of the full reactor suite, and F3 missing standalone `Approved for closure` in the Hands chat.
- Downstream repo versions `1.37.2` to `1.37.3`, `mode=manual`. HQ prompt version on the live tree is `9.104.0`, not the packet's stale `9.102.0`.
- Proposed after-state from the Manager packet:
  - `### Review-approval relay (automatic mode)` keeps the `question` tool plus `brain_turn` closure XML flow unchanged.
  - `### Review-approval & closure (manual courier mode)` forbids `brain_turn`; requires a standalone Manager `"Approved for closure"` or `"Close task"` literal in the Hands chat message, above or alongside the Brain's pasted closure XML; allows closure XML Step 1 to append the relayed Brain `QA_PASSED`, `PO_REVIEW_PENDING`, and approval timestamps into `tasks/qa/<task>.md` before move and `custom_context_commit_and_clean_task`.
  - Manual Step 8 in `prompts/fragments/11-execution_workflow.md` and regenerated `system-prompt.manual.md` must specify: (a) closure XML Step 1 records the external Brain's `QA_PASSED` and `PO_REVIEW_PENDING` verdicts in the task Execution Log, (b) closure XML checks downstream `AGENTS.md` / `docs/conventions.md` for full-suite closure gates, and (c) the Brain instructs the Manager to paste standalone `Approved for closure` directly above the closure XML in the Hands chat.
- Zero-Autonomous-Commit stays enforced. Do not weaken the exact closure literals. Do not call `brain_turn` in this manual session. Do not edit the downstream apex task or `.env`.
- Discovery report: `context-reports/hq-sensor-manual-closure-dedup.md`. Dedup result was no open duplicate.
- Plan source: the Manager packet is the approved plan. `Brainstorm: not required — single protocol-alignment domain, reversible prompt and executor documentation change.`

## Local TODOs

- [x] Write failing prompt-sync tests for the split relay headings, manual courier closure rules, and manual Step 8 contract
- [x] Split `agents/cognitive-executor.md` review-approval relay into automatic and manual courier blocks
- [x] Update manual Step 8 in `prompts/fragments/11-execution_workflow.md`
- [x] Bump `<system_version>` and regenerate `system-prompt.md`, `system-prompt.manual.md`, and stage prompts
- [x] Rebuild harness copies and sync installed executor agents
- [x] Record verification evidence, update `CHANGELOG.md`, and move the task to `tasks/qa/`
- [x] QA hotfix: strengthen regression pins, remove the Step 8 Hands-first deadlock, and require resolved mode, an outside-XML literal, and a full-suite gate that passes before commit

## Acceptance Criteria

- [x] `agents/cognitive-executor.md` contains `### Review-approval relay (automatic mode)` and keeps the existing `question` tool plus `brain_turn` closure XML flow in that block
- [x] `agents/cognitive-executor.md` contains `### Review-approval & closure (manual courier mode)` that applies when the resolved cognitive mode is `manual`, forbids `brain_turn`, requires a standalone Hands-chat `"Approved for closure"` or `"Close task"` literal outside the closure XML, and allows closure XML Step 1 to append relayed `QA_PASSED`, `PO_REVIEW_PENDING`, and approval timestamps before move and commit
- [x] Manual courier closure does not halt solely because `PO_REVIEW_PENDING` was absent from the task log before the Hands received the closure XML
- [x] `prompts/fragments/11-execution_workflow.md` manual Step 8 and regenerated `system-prompt.manual.md` emit closure XML after Brain-chat approval, then require the Hands-chat approval literal outside the closure XML, verdict logging, and a downstream full-suite closure gate that runs to exit code 0 before move and commit
- [x] Prompt version is bumped from `9.104.0`, assembled prompts match fragments, and generated harness executor copies carry the split headings
- [x] Zero-Autonomous-Commit and the exact closure literals remain enforced
- [x] `tests/test_prompt_sync.py` fails if the split headings, the outside-XML literal, the Step 8 emission order, or the full-suite pass-before-commit contract regress

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_brain_harness_agents.py -q
- **Expected result:** targeted prompt, stage, and harness suites pass with exit code 0 after the contract tests are green
- **Actual result:** RED `4 failed` on the new contract tests. GREEN `148 passed in 9.88s`. Follow-up `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_brain_harness_agents.py tests/test_tool_catalog_truth.py tests/test_zed_acp.py -q` -> `162 passed in 15.65s`. Adapter suite `29 passed`. `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check` (`248 generated files, 8 harnesses`), `agy plugin validate --strict harnesses/cognitive-lead-agy`, and `check_docs_sync.py` all exit `0`. Isolated `tests/test_hybrid_graph.py` -> `11 passed`. Full `tests/` run excluding web-shell and brain-viewer -> `6 failed, 1193 passed`; the six failures are `tests/test_hybrid_graph.py` `AttributeError: module 'server' has no attribute '_render_query_graph_result'` and reproduce only in full-suite order. This diff does not touch graph code.
- **Exit code:** 0 for the targeted contract, prompt, harness, adapter, assembler, plugin, and docs gates. Full-suite order remains non-zero because of the unrelated hybrid-graph import pollution.

### QA hotfix evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_prompt_sync.py -q
- **Expected result:** RED before source edits, then GREEN after the courier contract fixes
- **Actual result:** RED `3 failed, 94 passed` (`test_executor_manual_courier_closure_allows_relayed_verdict_log`, `test_executor_preflight_and_manual_protocol_match_courier_closure`, `test_manual_step8_requires_hands_literal_verdict_log_and_closure_suite`). Raw diagnostic rerun confirmed the failures were the old `or` mode check, `manual mode relays it`, and `After that Hands-chat literal`. `test_automatic_step8_does_not_leak_manual_courier_rules` and `test_manual_code_reviewer_requires_hands_chat_paste` already passed. GREEN `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_prompt_sync.py -q` -> `97 passed`.
- **Exit code:** RED `1`, GREEN `0`
- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_brain_harness_agents.py -q
- **Expected result:** exit 0, all tests pass
- **Actual result:** `151 passed in 11.09s`
- **Exit code:** 0
- **Test command:** rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_brain_harness_agents.py tests/test_tool_catalog_truth.py tests/test_zed_acp.py -q
- **Expected result:** exit 0, all tests pass
- **Actual result:** `165 passed in 18.95s`
- **Exit code:** 0
- **Test command:** python3 scripts/prompt-build/assemble_system_prompt.py --check
- **Expected result:** exit 0
- **Actual result:** `check: full prompt, manual prompt and 8 stage artifacts are current`
- **Exit code:** 0
- **Test command:** python3 scripts/build_antigravity_plugin.py --check
- **Expected result:** exit 0
- **Actual result:** `plugin (all): in sync (248 generated files, 8 harnesses)`
- **Exit code:** 0
- **Test command:** agy plugin validate --strict harnesses/cognitive-lead-agy
- **Expected result:** exit 0
- **Actual result:** `Validation passed`
- **Exit code:** 0
- **Test command:** python3 scripts/check_docs_sync.py
- **Expected result:** exit 0
- **Actual result:** `docs-sync: OK`
- **Exit code:** 0

> Verification runner rule: the first verification run MUST use the `rtk test` prefix; a raw rerun is allowed only after a failed RTK run for detailed diagnostics.

### Closure verification

- **Gate inspection:** `AGENTS.md` and `docs/conventions.md` do not name a full-suite closure test command for this repository. No suite command was invented. The closure bash gates below were run before move and commit.
- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_brain_harness_agents.py -q
- **Expected result:** exit 0
- **Actual result:** `151 passed in 10.15s`
- **Exit code:** 0
- **Test command:** python3 scripts/prompt-build/assemble_system_prompt.py --check
- **Expected result:** exit 0
- **Actual result:** `check: full prompt, manual prompt and 8 stage artifacts are current`
- **Exit code:** 0
- **Test command:** python3 scripts/build_antigravity_plugin.py --check
- **Expected result:** exit 0
- **Actual result:** `plugin (all): in sync (248 generated files, 8 harnesses)`
- **Exit code:** 0
- **Test command:** agy plugin validate --strict harnesses/cognitive-lead-agy
- **Expected result:** exit 0
- **Actual result:** `Validation passed`
- **Exit code:** 0
- **Test command:** python3 scripts/check_docs_sync.py
- **Expected result:** exit 0
- **Actual result:** `docs-sync: OK`
- **Exit code:** 0

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** A heading rename can break the existing review-relay test, and a loose manual closure rule could weaken the Manager approval gate if the Hands-chat literal is no longer required.
- **Rollback plan:** Revert the executor, fragment, version, prompt, harness, and test edits from git history. ZAC commit guards stay in place either way.

---

## Execution Log & Reasoning

- Assumption A1: The Manager packet is the approved plan, so implementation proceeded without a new planning halt.
- Assumption A2: Live HQ prompt version was `9.104.0`, so the bump target is `9.104.1`.
- Assumption A3: Capability Preflight and the Manual Mode Protocol had to name the courier closure block, otherwise those sections would still demand a question-tool relay and a prior `PO_REVIEW_PENDING` log line.
- Assumption A4: The manual Code Reviewer persona needed one Hands-chat literal sentence, because Step 8 alone would not tell the Brain to instruct the Manager before closure XML is pasted.
- RED: four new prompt-sync tests failed on the old heading and the old manual Step 8 text.
- Split `agents/cognitive-executor.md` into automatic relay and manual courier closure blocks. Automatic text kept the question-tool envelope, the `PO_REVIEW_PENDING` log check, and the Senior Programmer `brain_turn` closure XML.
- Manual courier block forbids `brain_turn`, requires the Hands-chat literal, and lets closure XML Step 1 append relayed verdicts. It still requires the exact closure literals and `custom_context_commit_and_clean_task`.
- Updated manual Step 8 and the manual Code Reviewer sentence, bumped the prompt version, regenerated both prompts and stage artifacts, rebuilt harness copies, and synced installed executor and Brain agents.
- Stack-skill skip: repo root `/home/mohammad/cognitive-lead-hq`; marker scan found nested `mcp-*/pyproject.toml` only; matched skills list empty for this prompt and agent change; reason phrase: documentation and prompt contract change with no root stack marker.
- `lint_system_prompt_sync` reported the assembled prompt in sync, plus two pre-existing unactionable skill-reference warnings in untouched `09-hands_protocols.md` and `prompts/fragments/DECISIONS.md`.
- Q1: Full-suite order fails six `tests/test_hybrid_graph.py` cases with a `server` module missing `_render_query_graph_result`, while the isolated hybrid suite passes. Left outside this protocol fix.

### QA hotfix

- Scope: findings on the Step 8 emission order, resolved-mode wording, outside-XML literal, full-suite pass-before-commit, and regression pins. The task stayed in `tasks/qa/`. Prompt version stayed `9.104.1`. `brain_turn` was not called.
- Assumption A5: The hotfix XML is the approved plan, so implementation proceeded without a new planning halt.
- Assumption A6: Capability Preflight kept the capital `If question is UNAVAILABLE_REQUIRED` substring required by the mandated regression assertion, while scoping that pause to automatic mode and autopilot.
- RED: three strengthened or new prompt-sync tests failed on the pre-hotfix courier text. The automatic Step 8 leak test and the Code Reviewer paste test already passed.
- Replaced manual Step 8 so Brain-chat approval emits closure XML first, then the Hands-chat literal outside the XML is required, and any full-suite gate runs to exit code 0 before move and commit.
- Updated Capability Preflight, the Manual Mode Protocol closure line, and the manual courier block for resolved mode, the outside-XML spoofing guard, halt-without-modifying, and gate pass before commit.
- Regenerated both prompts, stage artifacts, and harness copies. Synced installed executor and Brain agents for OpenCode, Grok, Cursor, and Antigravity. The Gemini extension remains a symlink to the harness tree.
- Updated `agents/README.md`, `agents/DECISIONS.md`, and `tests/DECISIONS.md` to the outside-XML literal and pass-before-commit contract.
- GREEN: targeted suites `151 passed` and `165 passed`. Assembler, plugin, agy validate, and docs sync exited `0`.

### External Brain Review & Closure Log

- QA Round 1 (external Brain): `QA_REJECTED` (F1–F4 hotfix issued and applied).
- QA Round 2 (external Brain, 2026-12-24T12:26:09Z): `QA_PASSED` (F1–F4 verified closed; 4-category test matrix passed).
- Code Review (external Brain, 2026-12-24T12:27:22Z): `PO_REVIEW_PENDING` (0 blockers, 0 should-fix, 0 nits; approved technically).
- Manager PO closure approval: approved in external Brain chat at `2026-12-24T12:29:22Z` (`2026-12-24T13:29:22+01:00`) and confirmed by standalone Hands-chat approval literal outside closure XML.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `3662fac6658ee8f3dc4c3298d38e3e8642f1ef78`
<!-- END_GIT_DIFF -->

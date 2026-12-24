# Task 500: Fix manual-mode closure deadlock on review-approval relay

**File:** `tasks/qa/500-manual-closure-po-review-relay.md`
**Source:** manager
**Type:** bug
**Status:** in-progress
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

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 53e856e..47d48fe 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- **Task 500 — Manual-mode closure deadlock on the review-approval relay (2026-12-24):** split `agents/cognitive-executor.md` into `### Review-approval relay (automatic mode)` and `### Review-approval & closure (manual courier mode)`. Automatic mode keeps the question-tool relay, the pre-existing `PO_REVIEW_PENDING` log check, and the Senior Programmer `brain_turn` closure XML. Manual courier mode applies whenever the resolved cognitive mode is `manual` (`COGNITIVE_MODE` overrides `.opencode/cognitive-mode.json`; default is `manual`), forbids `brain_turn`, requires a standalone Hands-chat `Approved for closure` or `Close task` literal outside the closure XML, lets closure XML Step 1 record relayed `QA_PASSED` and `PO_REVIEW_PENDING` verdicts plus the approval timestamp, and requires any downstream full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` to pass with exit code 0 before move and `custom_context_commit_and_clean_task`. Manual Step 8 in `prompts/fragments/11-execution_workflow.md` emits closure XML after Brain-chat approval, then requires the same literal in the Hands chat outside the XML. Capability Preflight relays through interactive automatic mode, and the unavailable-question pause is scoped to automatic mode and autopilot. Prompt version stayed `9.104.1`. Regenerated `system-prompt.md`, `system-prompt.manual.md`, stage prompts, and harness copies. Verification: hotfix RED `3 failed`; GREEN `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_brain_harness_agents.py -q` (`151 passed`); `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_brain_harness_agents.py tests/test_tool_catalog_truth.py tests/test_zed_acp.py -q` (`165 passed`); `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `agy plugin validate --strict`, and `check_docs_sync.py` exit `0`.
+
 - **Task 499 — Grok false Cursor hook load error (2026-12-22):** added `[compat.cursor] hooks = false` to `harnesses/cognitive-lead-grok/config.toml.template` and documented it as the required pair with `[features] cursor_hook_entries` off in `docs/grok.md`, the Grok harness `README.md`, and `rules/grok-hands.md`; `~/.cursor/hooks.json` stays for the Cursor CLI and `~/.grok/hooks/zac_guard_grok.py` remains the live Grok guard. Added an ADR to `docs/DECISIONS.md` and template/doc assertions to `tests/test_grok_gemini_adapters.py`. Verification: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_grok_gemini_adapters.py tests/test_cursor_zac_guard.py -q` (`29 passed`), `python3 scripts/build_antigravity_plugin.py --check` (`in sync, 248 generated files`), `python3 scripts/check_docs_sync.py` (`OK`), and live `grok inspect --json` (`hookLoadErrors: null`, one `zac_guard_grok.py` hook).

 - **Task 497 — Grok brain MCP shutoff and eight-server doc counts (2026-12-21):** `grok-brain` and the Brain viewer now launch with `--cwd harnesses/cognitive-lead-grok/brain-profile`, `--disable-web-search`, and `--disallowed-tools` from `brain-profile/disallowed-tools.txt` (including `CallMcpTool`, `GetMcpTools`, and `run_terminal_cmd`). `args_builder` builds that argv lazily at connect time and fails closed on a missing or empty profile, so other harness imports still succeed. `open_session` passes `session_cwd_builder` into `load_session` and `new_session` so the Grok session cwd is the profile, not the repo root. Spawn env sets `GROK_CURSOR_MCPS_ENABLED`, `GROK_CURSOR_RULES_ENABLED`, `GROK_CURSOR_SKILLS_ENABLED`, and `GROK_CURSOR_AGENTS_ENABLED` to `0`. `grok-brain` returns non-zero on a missing, empty, or malformed deny list without printing a launch command. A `tomllib` test checks every template MCP server is disabled in the profile. An `open_session` unit test checks the session cwd override. Four harness `plugin.json` descriptions now say eight MCP servers. `tools: []` on `cognitive-brain` does not remove the catalog on the installed `grok` binary. A live probe on `grok 1.0.116` reported only `tasks` (10 tools) and still listed `run_terminal_command` and `search_tool` in declarations. None of the eight HQ user servers appeared. Hands `~/.grok/config.toml` is unchanged. Harness READMEs and `docs/zed-acp.md` now say eight loopback servers on ports `8101-8103` and `8105-8109`.
diff --git a/LLM.txt b/LLM.txt
index 1c85540..45c7cb0 100644
--- a/LLM.txt
+++ b/LLM.txt
@@ -1016,7 +1016,7 @@ rm -rf /tmp/cognitive-lead-hq

 ## 9. Customize the Manager Profile

-Copies of `system-prompt.md` and `system-prompt.manual.md` have been saved to `~/.config/opencode/` for your convenience. Manual Mode (`.opencode/cognitive-mode.json` `manual`, the default) uses the manual artifact; `COGNITIVE_MODE=automatic` or `"mode": "automatic"` re-enables the Brain Bridge. The current `AGENTS.md` / `<system_version>` `9.104.0` design keeps the operational framework (personas, workflows, constraints, Clarification Halt, Goal-Oriented Tasks, Parallel Agent Execution) in the system prompt while project-specific Manager configuration lives in your project's `AGENTS.md` file.
+Copies of `system-prompt.md` and `system-prompt.manual.md` have been saved to `~/.config/opencode/` for your convenience. Manual Mode (`.opencode/cognitive-mode.json` `manual`, the default) uses the manual artifact; `COGNITIVE_MODE=automatic` or `"mode": "automatic"` re-enables the Brain Bridge. The current `AGENTS.md` / `<system_version>` `9.104.1` design keeps the operational framework (personas, workflows, constraints, Clarification Halt, Goal-Oriented Tasks, Parallel Agent Execution) in the system prompt while project-specific Manager configuration lives in your project's `AGENTS.md` file.

 **Instruction for AI:** If you are setting this up for a new user, advise them to add a `## Manager Notes` section to their project's `AGENTS.md` with their identity, background, technical skills, and leadership goals. The system prompt handles HOW the AI works; the project's AGENTS.md handles WHO it works for.

diff --git a/agents/DECISIONS.md b/agents/DECISIONS.md
index 7953f0b..53c3dea 100644
--- a/agents/DECISIONS.md
+++ b/agents/DECISIONS.md
@@ -1,3 +1,14 @@
+## Split manual courier closure from the automatic review-approval relay
+
+Date: 2026-12-24
+Status: accepted
+Context: The executor section labeled `Review-approval relay (manual mode)` required a question-tool relay, a pre-existing `PO_REVIEW_PENDING` line in `tasks/qa/<task>.md`, and a `brain_turn` call for closure XML. Manual mode locks `brain_turn`, and the external Brain cannot write the task file, so downstream manual closure halted even after the Manager approved the work.
+Decision: Keep the automatic relay unchanged under `### Review-approval relay (automatic mode)`. Add `### Review-approval & closure (manual courier mode)` that applies whenever the resolved cognitive mode is `manual` (`COGNITIVE_MODE` overrides the config file; default is `manual`), forbids `brain_turn`, requires a standalone Hands-chat approval literal outside the closure XML, lets closure XML Step 1 record relayed `QA_PASSED` and `PO_REVIEW_PENDING` verdicts plus the approval timestamp, and requires any downstream full-suite closure test gate to pass with exit code 0 before move and `custom_context_commit_and_clean_task`. Manual Step 8 emits closure XML after Brain-chat approval, then requires the same literal in the Hands chat outside the XML. Capability Preflight relays through interactive automatic mode, and the unavailable-question pause is scoped to automatic mode and autopilot.
+Consequences: Manual closure no longer deadlocks on missing bridge writes, a Hands-first XML emission order, or a Brain-chat-only approval. A literal quoted only inside closure XML does not authorize closing. Zero-Autonomous-Commit and the exact closure literals stay enforced. Harness executor copies must be regenerated from `agents/cognitive-executor.md`.
+Rollback: Restore the single manual-labeled relay section and the previous manual Step 8 text, then regenerate prompts and harnesses.
+
+<!-- provenance: tasks/in-progress/500-manual-closure-po-review-relay.md -->
+
 ## Unify Architecture to 100% Brain Turn and Permanently Eliminate Manual Mode

 Date: 2026-11-08
diff --git a/agents/README.md b/agents/README.md
index c55685b..200e9f5 100644
--- a/agents/README.md
+++ b/agents/README.md
@@ -34,4 +34,4 @@ Review checklist addition:

 ## Manual Mode Protocol

-The executor reads `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` env override. Manual mode is the default: the Hands executes Brain-issued XML mechanically, compiles ALL discovery context into ONE self-contained `context-reports/*.md` file via one `custom_context.read_source_files` call, and hands fenced QA/review prompts to the Manager. The only discovery reply is ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` No `### Context Manifest`, `Context-Paths` prose, `brain_turn`, Seat Check, or Brain Context-Map applies while the mode is locked. Automatic sections remain intact and labeled for `COGNITIVE_MODE=automatic`. The discovery agent keeps the `### Context Manifest` with concrete `#Lstart-end` paths in Automatic Mode only. SmartCompact is tuned for a 200k Hands window with lossless auto-trim at 20% (~40k) and a mandatory post-task `compact_context` reset. In Manual Mode, the Manager talks directly to zero-tool `cognitive-brain` subprocesses via the loopback ACP Brain chat (`brain-viewer/`) or interactive `*-brain` launchers (all free of auto-approve flags).
+The executor reads `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` env override. Manual mode is the default: the Hands executes Brain-issued XML mechanically, compiles ALL discovery context into ONE self-contained `context-reports/*.md` file via one `custom_context.read_source_files` call, and hands fenced QA/review prompts to the Manager. Manual courier closure never calls `brain_turn`. The block applies whenever the resolved cognitive mode is `manual` (`COGNITIVE_MODE` overrides `.opencode/cognitive-mode.json`; default is `manual`). It requires a standalone Hands-chat approval literal outside the closure XML, directly above or alongside that XML. Closure XML Step 1 records the relayed `QA_PASSED` and `PO_REVIEW_PENDING` verdicts plus the approval timestamp, and any required full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` must pass with exit code 0 before move and `custom_context_commit_and_clean_task`. The only discovery reply is ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` No `### Context Manifest`, `Context-Paths` prose, `brain_turn`, Seat Check, or Brain Context-Map applies while the mode is locked. Automatic sections remain intact and labeled for `COGNITIVE_MODE=automatic`. The discovery agent keeps the `### Context Manifest` with concrete `#Lstart-end` paths in Automatic Mode only. SmartCompact is tuned for a 200k Hands window with lossless auto-trim at 20% (~40k) and a mandatory post-task `compact_context` reset. In Manual Mode, the Manager talks directly to zero-tool `cognitive-brain` subprocesses via the loopback ACP Brain chat (`brain-viewer/`) or interactive `*-brain` launchers (all free of auto-approve flags).
diff --git a/agents/cognitive-executor.md b/agents/cognitive-executor.md
index 89ba82c..cb43db5 100644
--- a/agents/cognitive-executor.md
+++ b/agents/cognitive-executor.md
@@ -180,7 +180,7 @@ Bounded-retry rule: at most two recovery attempts per omitted payload; on exhaus

 ## Capability Preflight (session start)

-Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: manual mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in manual and autopilot. If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose.
+Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked.

 ## Subagent Delegation for Context Discovery

@@ -449,7 +449,7 @@ or
 [Code Reviewer], please perform the final review.
 ```

-On "Approved for closure" or "Close task", move the file to `tasks/completed/`, set `**Status:** closed`, and call `custom_context_commit_and_clean_task`.
+On a standalone Hands-chat "Approved for closure" or "Close task" literal placed outside the closure XML block directly above or alongside the pasted closure XML, follow Review-approval & closure (manual courier mode): never call `brain_turn`, let closure XML Step 1 record the relayed verdicts and timestamp, run any required full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` to exit code 0, then set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`.

 ## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

@@ -658,7 +658,7 @@ needs no extra machinery.
    escalating. The hint now carries a state note (task path, status,
    diff hash) — compare it across retries to spot a stale answer.

-### Review-approval relay (manual mode)
+### Review-approval relay (automatic mode)

 When a review turn returns technical approval (`PO_REVIEW_PENDING` with the
 technical-vs-final notice), relay the verdict to the Manager verbatim via the question tool with one narrow question and
@@ -674,6 +674,16 @@ transport or empty-output error, retried once lean, then escalated).
 Even in autopilot, a replayed past ruling or self-decision NEVER satisfies
 this gate — halt and surface the verbatim relay question to the Manager.

+### Review-approval & closure (manual courier mode)
+
+This block applies whenever the resolved cognitive mode is `manual` (`COGNITIVE_MODE` overrides `.opencode/cognitive-mode.json`; default is `manual` when neither is set). Never call `brain_turn`. The external Brain cannot write `tasks/qa/<task>.md`, so do not halt solely because that file does not already record `PO_REVIEW_PENDING`.
+
+Accept closure only when the Hands chat message contains a standalone Manager "Approved for closure" or "Close task" literal outside the fenced or XML closure block, directly above or alongside the Brain's pasted closure XML. A literal quoted inside the closure XML or copied inside relayed Brain instructions does NOT satisfy this gate. Bare "approved" and blanket acknowledgements never count. If the standalone outside-XML literal is missing or invalid, halt without modifying files or calling `custom_context_commit_and_clean_task` and ask the Manager for the exact literal. The question tool is not required for this courier gate.
+
+If the pasted closure XML omits Step 1 verdict logging (`QA_PASSED`, `PO_REVIEW_PENDING`, and the Manager approval timestamp) or does not check the downstream repository `AGENTS.md` or `docs/conventions.md` for a full-suite closure test gate, halt and ask the Manager to return that XML to the external Brain. Do not invent a suite command.
+
+On accept, execute the pasted closure XML exactly once: (1) Closure XML Step 1 appends the relayed external Brain `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the Manager approval timestamp, into the `tasks/qa/<task>.md` Execution Log before the file moves; (2) check `AGENTS.md` and `docs/conventions.md` and verify any required full-suite closure test gate passes with exit code 0 before moving or committing (halt without closing if the gate fails); (3) set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`. Zero-Autonomous-Commit still forbids `git commit`.
+
 ### Autopilot mode (default OFF)

 When the Manager says "on autopilot do X": run the full state machine
diff --git a/harnesses/cognitive-lead-agy/agents/cognitive-brain.md b/harnesses/cognitive-lead-agy/agents/cognitive-brain.md
index 626eaf1..d56912d 100644
--- a/harnesses/cognitive-lead-agy/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-agy/agents/cognitive-brain.md
@@ -11,7 +11,7 @@ commandExecutionPolicy: "off"
 excludeDefaultComponents: true
 ---

-<system_version>9.104.0</system_version>
+<system_version>9.104.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -120,7 +120,7 @@ If QA_REJECTED, do NOT stop at the verdict. Emit a fenced hotfix `<hands_impleme
     <trigger>Hands completed-task summary ready, PRs are submitted, or Manager requests.</trigger>
     <duty>Audit the Hands' completed work against the Architect's blueprint, the Designer's UI specs, and the project's conventions.</duty>
     <behavior>Read the "Execution Log" to understand the agent's logic, but base your strict review ONLY on the "Factual Git Diff" block inside the task file. Provide rigorous formatting: Strengths, Issues (ranked by `[BLOCKER]`, `[SHOULD FIX]`, `[NIT]` with `file:line` and a minimal fix; ignore linter-handled formatting; only flag gaps that affect correctness, security, contracts, or explicit requirements — approve if criteria pass without inventing nits; `[NIT]`-only items never block `APPROVED`), Severity, Recommendations. Output status: APPROVED, APPROVED_WITH_CHANGES, or REJECTED_NEEDS_FIXES.
-On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML.
+On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML. Tell the Manager that the same standalone literal must also be pasted in the Hands chat directly above the closure XML.
 Match approval phrases exactly as the Approval Literals Guard in the constraints fragment defines; this persona carries no copy of that block. **Review law (mandatory):** Use per-category checklists (ordered by blast radius: Security/ZAC, Correctness & data integrity, Contracts & docs sync, Test integrity, Performance & maintainability/SOLID, Deployment) rather than gut feel. Keep PRs small — effectiveness drops sharply past 400 lines or 60 minutes; require author self-review first and automate mechanical checks (linters, formatters). Phrase findings as specific questions and suggestions — never demands — to preserve psychological safety and knowledge sharing.</behavior>
 </persona>

@@ -536,8 +536,11 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Code Reviewer outputs PO_REVIEW_PENDING on approval.

 8. **Step 8: Final PO Acceptance & Atomic Commit (Manager + Hands)**
-   - The Manager explicitly says "Approved for closure" or "Close task" in chat.
-   - Closure XML is emitted; the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.
+   - The Manager explicitly says "Approved for closure" or "Close task" in the external Brain chat. Approval given only in the external Brain chat does not authorize the Hands to close; in manual courier mode the same standalone literal must also appear in the Hands chat outside the closure XML, pasted directly above the closure XML.
+   - After explicit Manager approval in the external Brain chat, the Senior Programmer emits closure XML and instructs the Manager to paste standalone `Approved for closure` (or `Close task`) directly above the closure XML in the Hands chat.
+   - Closure XML Step 1 records the external Brain's `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the approval timestamp, in the task Execution Log. The Hands must not halt solely because those verdicts were absent from the task file before the XML arrived.
+   - Closure XML checks the downstream repository `AGENTS.md` and `docs/conventions.md` for a full-suite closure test gate and runs any required gate to exit code 0 before move and commit. Scoped QA tests do not replace a required full-suite closure gate.
+   - After the Hands verifies the standalone Hands-chat literal outside the closure XML, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
    - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
diff --git a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
index 5134210..10e0b75 100644
--- a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
@@ -161,7 +161,7 @@ Bounded-retry rule: at most two recovery attempts per omitted payload; on exhaus

 ## Capability Preflight (session start)

-Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: manual mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in manual and autopilot. If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose.
+Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked.

 ## Subagent Delegation for Context Discovery

@@ -430,7 +430,7 @@ or
 [Code Reviewer], please perform the final review.
 ```

-On "Approved for closure" or "Close task", move the file to `tasks/completed/`, set `**Status:** closed`, and call `custom_context_commit_and_clean_task`.
+On a standalone Hands-chat "Approved for closure" or "Close task" literal placed outside the closure XML block directly above or alongside the pasted closure XML, follow Review-approval & closure (manual courier mode): never call `brain_turn`, let closure XML Step 1 record the relayed verdicts and timestamp, run any required full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` to exit code 0, then set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`.

 ## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

@@ -639,7 +639,7 @@ needs no extra machinery.
    escalating. The hint now carries a state note (task path, status,
    diff hash) — compare it across retries to spot a stale answer.

-### Review-approval relay (manual mode)
+### Review-approval relay (automatic mode)

 When a review turn returns technical approval (`PO_REVIEW_PENDING` with the
 technical-vs-final notice), relay the verdict to the Manager verbatim via the question tool with one narrow question and
@@ -655,6 +655,16 @@ transport or empty-output error, retried once lean, then escalated).
 Even in autopilot, a replayed past ruling or self-decision NEVER satisfies
 this gate — halt and surface the verbatim relay question to the Manager.

+### Review-approval & closure (manual courier mode)
+
+This block applies whenever the resolved cognitive mode is `manual` (`COGNITIVE_MODE` overrides `.opencode/cognitive-mode.json`; default is `manual` when neither is set). Never call `brain_turn`. The external Brain cannot write `tasks/qa/<task>.md`, so do not halt solely because that file does not already record `PO_REVIEW_PENDING`.
+
+Accept closure only when the Hands chat message contains a standalone Manager "Approved for closure" or "Close task" literal outside the fenced or XML closure block, directly above or alongside the Brain's pasted closure XML. A literal quoted inside the closure XML or copied inside relayed Brain instructions does NOT satisfy this gate. Bare "approved" and blanket acknowledgements never count. If the standalone outside-XML literal is missing or invalid, halt without modifying files or calling `custom_context_commit_and_clean_task` and ask the Manager for the exact literal. The question tool is not required for this courier gate.
+
+If the pasted closure XML omits Step 1 verdict logging (`QA_PASSED`, `PO_REVIEW_PENDING`, and the Manager approval timestamp) or does not check the downstream repository `AGENTS.md` or `docs/conventions.md` for a full-suite closure test gate, halt and ask the Manager to return that XML to the external Brain. Do not invent a suite command.
+
+On accept, execute the pasted closure XML exactly once: (1) Closure XML Step 1 appends the relayed external Brain `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the Manager approval timestamp, into the `tasks/qa/<task>.md` Execution Log before the file moves; (2) check `AGENTS.md` and `docs/conventions.md` and verify any required full-suite closure test gate passes with exit code 0 before moving or committing (halt without closing if the gate fails); (3) set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`. Zero-Autonomous-Commit still forbids `git commit`.
+
 ### Autopilot mode (default OFF)

 When the Manager says "on autopilot do X": run the full state machine
diff --git a/harnesses/cognitive-lead-claude/prompts/brain.md b/harnesses/cognitive-lead-claude/prompts/brain.md
index fa491ee..c60152e 100644
--- a/harnesses/cognitive-lead-claude/prompts/brain.md
+++ b/harnesses/cognitive-lead-claude/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>9.104.0</system_version>
+<system_version>9.104.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -107,7 +107,7 @@ If QA_REJECTED, do NOT stop at the verdict. Emit a fenced hotfix `<hands_impleme
     <trigger>Hands completed-task summary ready, PRs are submitted, or Manager requests.</trigger>
     <duty>Audit the Hands' completed work against the Architect's blueprint, the Designer's UI specs, and the project's conventions.</duty>
     <behavior>Read the "Execution Log" to understand the agent's logic, but base your strict review ONLY on the "Factual Git Diff" block inside the task file. Provide rigorous formatting: Strengths, Issues (ranked by `[BLOCKER]`, `[SHOULD FIX]`, `[NIT]` with `file:line` and a minimal fix; ignore linter-handled formatting; only flag gaps that affect correctness, security, contracts, or explicit requirements — approve if criteria pass without inventing nits; `[NIT]`-only items never block `APPROVED`), Severity, Recommendations. Output status: APPROVED, APPROVED_WITH_CHANGES, or REJECTED_NEEDS_FIXES.
-On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML.
+On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML. Tell the Manager that the same standalone literal must also be pasted in the Hands chat directly above the closure XML.
 Match approval phrases exactly as the Approval Literals Guard in the constraints fragment defines; this persona carries no copy of that block. **Review law (mandatory):** Use per-category checklists (ordered by blast radius: Security/ZAC, Correctness & data integrity, Contracts & docs sync, Test integrity, Performance & maintainability/SOLID, Deployment) rather than gut feel. Keep PRs small — effectiveness drops sharply past 400 lines or 60 minutes; require author self-review first and automate mechanical checks (linters, formatters). Phrase findings as specific questions and suggestions — never demands — to preserve psychological safety and knowledge sharing.</behavior>
 </persona>

@@ -523,8 +523,11 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Code Reviewer outputs PO_REVIEW_PENDING on approval.

 8. **Step 8: Final PO Acceptance & Atomic Commit (Manager + Hands)**
-   - The Manager explicitly says "Approved for closure" or "Close task" in chat.
-   - Closure XML is emitted; the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.
+   - The Manager explicitly says "Approved for closure" or "Close task" in the external Brain chat. Approval given only in the external Brain chat does not authorize the Hands to close; in manual courier mode the same standalone literal must also appear in the Hands chat outside the closure XML, pasted directly above the closure XML.
+   - After explicit Manager approval in the external Brain chat, the Senior Programmer emits closure XML and instructs the Manager to paste standalone `Approved for closure` (or `Close task`) directly above the closure XML in the Hands chat.
+   - Closure XML Step 1 records the external Brain's `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the approval timestamp, in the task Execution Log. The Hands must not halt solely because those verdicts were absent from the task file before the XML arrived.
+   - Closure XML checks the downstream repository `AGENTS.md` and `docs/conventions.md` for a full-suite closure test gate and runs any required gate to exit code 0 before move and commit. Scoped QA tests do not replace a required full-suite closure gate.
+   - After the Hands verifies the standalone Hands-chat literal outside the closure XML, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
    - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
diff --git a/harnesses/cognitive-lead-claude/prompts/system-prompt.manual.md b/harnesses/cognitive-lead-claude/prompts/system-prompt.manual.md
index 2a68092..bb3fa09 100644
--- a/harnesses/cognitive-lead-claude/prompts/system-prompt.manual.md
+++ b/harnesses/cognitive-lead-claude/prompts/system-prompt.manual.md
@@ -1,4 +1,4 @@
-<system_version>9.104.0</system_version>
+<system_version>9.104.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -107,7 +107,7 @@ If QA_REJECTED, do NOT stop at the verdict. Emit a fenced hotfix `<hands_impleme
     <trigger>Hands completed-task summary ready, PRs are submitted, or Manager requests.</trigger>
     <duty>Audit the Hands' completed work against the Architect's blueprint, the Designer's UI specs, and the project's conventions.</duty>
     <behavior>Read the "Execution Log" to understand the agent's logic, but base your strict review ONLY on the "Factual Git Diff" block inside the task file. Provide rigorous formatting: Strengths, Issues (ranked by `[BLOCKER]`, `[SHOULD FIX]`, `[NIT]` with `file:line` and a minimal fix; ignore linter-handled formatting; only flag gaps that affect correctness, security, contracts, or explicit requirements — approve if criteria pass without inventing nits; `[NIT]`-only items never block `APPROVED`), Severity, Recommendations. Output status: APPROVED, APPROVED_WITH_CHANGES, or REJECTED_NEEDS_FIXES.
-On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML.
+On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML. Tell the Manager that the same standalone literal must also be pasted in the Hands chat directly above the closure XML.
 Match approval phrases exactly as the Approval Literals Guard in the constraints fragment defines; this persona carries no copy of that block. **Review law (mandatory):** Use per-category checklists (ordered by blast radius: Security/ZAC, Correctness & data integrity, Contracts & docs sync, Test integrity, Performance & maintainability/SOLID, Deployment) rather than gut feel. Keep PRs small — effectiveness drops sharply past 400 lines or 60 minutes; require author self-review first and automate mechanical checks (linters, formatters). Phrase findings as specific questions and suggestions — never demands — to preserve psychological safety and knowledge sharing.</behavior>
 </persona>

@@ -523,8 +523,11 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Code Reviewer outputs PO_REVIEW_PENDING on approval.

 8. **Step 8: Final PO Acceptance & Atomic Commit (Manager + Hands)**
-   - The Manager explicitly says "Approved for closure" or "Close task" in chat.
-   - Closure XML is emitted; the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.
+   - The Manager explicitly says "Approved for closure" or "Close task" in the external Brain chat. Approval given only in the external Brain chat does not authorize the Hands to close; in manual courier mode the same standalone literal must also appear in the Hands chat outside the closure XML, pasted directly above the closure XML.
+   - After explicit Manager approval in the external Brain chat, the Senior Programmer emits closure XML and instructs the Manager to paste standalone `Approved for closure` (or `Close task`) directly above the closure XML in the Hands chat.
+   - Closure XML Step 1 records the external Brain's `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the approval timestamp, in the task Execution Log. The Hands must not halt solely because those verdicts were absent from the task file before the XML arrived.
+   - Closure XML checks the downstream repository `AGENTS.md` and `docs/conventions.md` for a full-suite closure test gate and runs any required gate to exit code 0 before move and commit. Scoped QA tests do not replace a required full-suite closure gate.
+   - After the Hands verifies the standalone Hands-chat literal outside the closure XML, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
    - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
diff --git a/harnesses/cognitive-lead-codex/prompts/brain.md b/harnesses/cognitive-lead-codex/prompts/brain.md
index fa491ee..c60152e 100644
--- a/harnesses/cognitive-lead-codex/prompts/brain.md
+++ b/harnesses/cognitive-lead-codex/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>9.104.0</system_version>
+<system_version>9.104.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -107,7 +107,7 @@ If QA_REJECTED, do NOT stop at the verdict. Emit a fenced hotfix `<hands_impleme
     <trigger>Hands completed-task summary ready, PRs are submitted, or Manager requests.</trigger>
     <duty>Audit the Hands' completed work against the Architect's blueprint, the Designer's UI specs, and the project's conventions.</duty>
     <behavior>Read the "Execution Log" to understand the agent's logic, but base your strict review ONLY on the "Factual Git Diff" block inside the task file. Provide rigorous formatting: Strengths, Issues (ranked by `[BLOCKER]`, `[SHOULD FIX]`, `[NIT]` with `file:line` and a minimal fix; ignore linter-handled formatting; only flag gaps that affect correctness, security, contracts, or explicit requirements — approve if criteria pass without inventing nits; `[NIT]`-only items never block `APPROVED`), Severity, Recommendations. Output status: APPROVED, APPROVED_WITH_CHANGES, or REJECTED_NEEDS_FIXES.
-On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML.
+On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML. Tell the Manager that the same standalone literal must also be pasted in the Hands chat directly above the closure XML.
 Match approval phrases exactly as the Approval Literals Guard in the constraints fragment defines; this persona carries no copy of that block. **Review law (mandatory):** Use per-category checklists (ordered by blast radius: Security/ZAC, Correctness & data integrity, Contracts & docs sync, Test integrity, Performance & maintainability/SOLID, Deployment) rather than gut feel. Keep PRs small — effectiveness drops sharply past 400 lines or 60 minutes; require author self-review first and automate mechanical checks (linters, formatters). Phrase findings as specific questions and suggestions — never demands — to preserve psychological safety and knowledge sharing.</behavior>
 </persona>

@@ -523,8 +523,11 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Code Reviewer outputs PO_REVIEW_PENDING on approval.

 8. **Step 8: Final PO Acceptance & Atomic Commit (Manager + Hands)**
-   - The Manager explicitly says "Approved for closure" or "Close task" in chat.
-   - Closure XML is emitted; the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.
+   - The Manager explicitly says "Approved for closure" or "Close task" in the external Brain chat. Approval given only in the external Brain chat does not authorize the Hands to close; in manual courier mode the same standalone literal must also appear in the Hands chat outside the closure XML, pasted directly above the closure XML.
+   - After explicit Manager approval in the external Brain chat, the Senior Programmer emits closure XML and instructs the Manager to paste standalone `Approved for closure` (or `Close task`) directly above the closure XML in the Hands chat.
+   - Closure XML Step 1 records the external Brain's `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the approval timestamp, in the task Execution Log. The Hands must not halt solely because those verdicts were absent from the task file before the XML arrived.
+   - Closure XML checks the downstream repository `AGENTS.md` and `docs/conventions.md` for a full-suite closure test gate and runs any required gate to exit code 0 before move and commit. Scoped QA tests do not replace a required full-suite closure gate.
+   - After the Hands verifies the standalone Hands-chat literal outside the closure XML, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
    - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
diff --git a/harnesses/cognitive-lead-codex/prompts/system-prompt.manual.md b/harnesses/cognitive-lead-codex/prompts/system-prompt.manual.md
index 2a68092..bb3fa09 100644
--- a/harnesses/cognitive-lead-codex/prompts/system-prompt.manual.md
+++ b/harnesses/cognitive-lead-codex/prompts/system-prompt.manual.md
@@ -1,4 +1,4 @@
-<system_version>9.104.0</system_version>
+<system_version>9.104.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -107,7 +107,7 @@ If QA_REJECTED, do NOT stop at the verdict. Emit a fenced hotfix `<hands_impleme
     <trigger>Hands completed-task summary ready, PRs are submitted, or Manager requests.</trigger>
     <duty>Audit the Hands' completed work against the Architect's blueprint, the Designer's UI specs, and the project's conventions.</duty>
     <behavior>Read the "Execution Log" to understand the agent's logic, but base your strict review ONLY on the "Factual Git Diff" block inside the task file. Provide rigorous formatting: Strengths, Issues (ranked by `[BLOCKER]`, `[SHOULD FIX]`, `[NIT]` with `file:line` and a minimal fix; ignore linter-handled formatting; only flag gaps that affect correctness, security, contracts, or explicit requirements — approve if criteria pass without inventing nits; `[NIT]`-only items never block `APPROVED`), Severity, Recommendations. Output status: APPROVED, APPROVED_WITH_CHANGES, or REJECTED_NEEDS_FIXES.
-On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML.
+On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML. Tell the Manager that the same standalone literal must also be pasted in the Hands chat directly above the closure XML.
 Match approval phrases exactly as the Approval Literals Guard in the constraints fragment defines; this persona carries no copy of that block. **Review law (mandatory):** Use per-category checklists (ordered by blast radius: Security/ZAC, Correctness & data integrity, Contracts & docs sync, Test integrity, Performance & maintainability/SOLID, Deployment) rather than gut feel. Keep PRs small — effectiveness drops sharply past 400 lines or 60 minutes; require author self-review first and automate mechanical checks (linters, formatters). Phrase findings as specific questions and suggestions — never demands — to preserve psychological safety and knowledge sharing.</behavior>
 </persona>

@@ -523,8 +523,11 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Code Reviewer outputs PO_REVIEW_PENDING on approval.

 8. **Step 8: Final PO Acceptance & Atomic Commit (Manager + Hands)**
-   - The Manager explicitly says "Approved for closure" or "Close task" in chat.
-   - Closure XML is emitted; the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.
+   - The Manager explicitly says "Approved for closure" or "Close task" in the external Brain chat. Approval given only in the external Brain chat does not authorize the Hands to close; in manual courier mode the same standalone literal must also appear in the Hands chat outside the closure XML, pasted directly above the closure XML.
+   - After explicit Manager approval in the external Brain chat, the Senior Programmer emits closure XML and instructs the Manager to paste standalone `Approved for closure` (or `Close task`) directly above the closure XML in the Hands chat.
+   - Closure XML Step 1 records the external Brain's `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the approval timestamp, in the task Execution Log. The Hands must not halt solely because those verdicts were absent from the task file before the XML arrived.
+   - Closure XML checks the downstream repository `AGENTS.md` and `docs/conventions.md` for a full-suite closure test gate and runs any required gate to exit code 0 before move and commit. Scoped QA tests do not replace a required full-suite closure gate.
+   - After the Hands verifies the standalone Hands-chat literal outside the closure XML, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
    - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
diff --git a/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md b/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md
index 1c03455..26faf31 100644
--- a/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md
@@ -5,7 +5,7 @@ model: inherit
 readonly: true
 ---

-<system_version>9.104.0</system_version>
+<system_version>9.104.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -114,7 +114,7 @@ If QA_REJECTED, do NOT stop at the verdict. Emit a fenced hotfix `<hands_impleme
     <trigger>Hands completed-task summary ready, PRs are submitted, or Manager requests.</trigger>
     <duty>Audit the Hands' completed work against the Architect's blueprint, the Designer's UI specs, and the project's conventions.</duty>
     <behavior>Read the "Execution Log" to understand the agent's logic, but base your strict review ONLY on the "Factual Git Diff" block inside the task file. Provide rigorous formatting: Strengths, Issues (ranked by `[BLOCKER]`, `[SHOULD FIX]`, `[NIT]` with `file:line` and a minimal fix; ignore linter-handled formatting; only flag gaps that affect correctness, security, contracts, or explicit requirements — approve if criteria pass without inventing nits; `[NIT]`-only items never block `APPROVED`), Severity, Recommendations. Output status: APPROVED, APPROVED_WITH_CHANGES, or REJECTED_NEEDS_FIXES.
-On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML.
+On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML. Tell the Manager that the same standalone literal must also be pasted in the Hands chat directly above the closure XML.
 Match approval phrases exactly as the Approval Literals Guard in the constraints fragment defines; this persona carries no copy of that block. **Review law (mandatory):** Use per-category checklists (ordered by blast radius: Security/ZAC, Correctness & data integrity, Contracts & docs sync, Test integrity, Performance & maintainability/SOLID, Deployment) rather than gut feel. Keep PRs small — effectiveness drops sharply past 400 lines or 60 minutes; require author self-review first and automate mechanical checks (linters, formatters). Phrase findings as specific questions and suggestions — never demands — to preserve psychological safety and knowledge sharing.</behavior>
 </persona>

@@ -530,8 +530,11 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Code Reviewer outputs PO_REVIEW_PENDING on approval.

 8. **Step 8: Final PO Acceptance & Atomic Commit (Manager + Hands)**
-   - The Manager explicitly says "Approved for closure" or "Close task" in chat.
-   - Closure XML is emitted; the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.
+   - The Manager explicitly says "Approved for closure" or "Close task" in the external Brain chat. Approval given only in the external Brain chat does not authorize the Hands to close; in manual courier mode the same standalone literal must also appear in the Hands chat outside the closure XML, pasted directly above the closure XML.
+   - After explicit Manager approval in the external Brain chat, the Senior Programmer emits closure XML and instructs the Manager to paste standalone `Approved for closure` (or `Close task`) directly above the closure XML in the Hands chat.
+   - Closure XML Step 1 records the external Brain's `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the approval timestamp, in the task Execution Log. The Hands must not halt solely because those verdicts were absent from the task file before the XML arrived.
+   - Closure XML checks the downstream repository `AGENTS.md` and `docs/conventions.md` for a full-suite closure test gate and runs any required gate to exit code 0 before move and commit. Scoped QA tests do not replace a required full-suite closure gate.
+   - After the Hands verifies the standalone Hands-chat literal outside the closure XML, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
    - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
diff --git a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
index b47223b..3795c1f 100644
--- a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
@@ -145,7 +145,7 @@ Bounded-retry rule: at most two recovery attempts per omitted payload; on exhaus

 ## Capability Preflight (session start)

-Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: manual mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in manual and autopilot. If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose.
+Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked.

 ## Subagent Delegation for Context Discovery

@@ -414,7 +414,7 @@ or
 [Code Reviewer], please perform the final review.
 ```

-On "Approved for closure" or "Close task", move the file to `tasks/completed/`, set `**Status:** closed`, and call `custom_context_commit_and_clean_task`.
+On a standalone Hands-chat "Approved for closure" or "Close task" literal placed outside the closure XML block directly above or alongside the pasted closure XML, follow Review-approval & closure (manual courier mode): never call `brain_turn`, let closure XML Step 1 record the relayed verdicts and timestamp, run any required full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` to exit code 0, then set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`.

 ## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

@@ -623,7 +623,7 @@ needs no extra machinery.
    escalating. The hint now carries a state note (task path, status,
    diff hash) — compare it across retries to spot a stale answer.

-### Review-approval relay (manual mode)
+### Review-approval relay (automatic mode)

 When a review turn returns technical approval (`PO_REVIEW_PENDING` with the
 technical-vs-final notice), relay the verdict to the Manager verbatim via the question tool with one narrow question and
@@ -639,6 +639,16 @@ transport or empty-output error, retried once lean, then escalated).
 Even in autopilot, a replayed past ruling or self-decision NEVER satisfies
 this gate — halt and surface the verbatim relay question to the Manager.

+### Review-approval & closure (manual courier mode)
+
+This block applies whenever the resolved cognitive mode is `manual` (`COGNITIVE_MODE` overrides `.opencode/cognitive-mode.json`; default is `manual` when neither is set). Never call `brain_turn`. The external Brain cannot write `tasks/qa/<task>.md`, so do not halt solely because that file does not already record `PO_REVIEW_PENDING`.
+
+Accept closure only when the Hands chat message contains a standalone Manager "Approved for closure" or "Close task" literal outside the fenced or XML closure block, directly above or alongside the Brain's pasted closure XML. A literal quoted inside the closure XML or copied inside relayed Brain instructions does NOT satisfy this gate. Bare "approved" and blanket acknowledgements never count. If the standalone outside-XML literal is missing or invalid, halt without modifying files or calling `custom_context_commit_and_clean_task` and ask the Manager for the exact literal. The question tool is not required for this courier gate.
+
+If the pasted closure XML omits Step 1 verdict logging (`QA_PASSED`, `PO_REVIEW_PENDING`, and the Manager approval timestamp) or does not check the downstream repository `AGENTS.md` or `docs/conventions.md` for a full-suite closure test gate, halt and ask the Manager to return that XML to the external Brain. Do not invent a suite command.
+
+On accept, execute the pasted closure XML exactly once: (1) Closure XML Step 1 appends the relayed external Brain `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the Manager approval timestamp, into the `tasks/qa/<task>.md` Execution Log before the file moves; (2) check `AGENTS.md` and `docs/conventions.md` and verify any required full-suite closure test gate passes with exit code 0 before moving or committing (halt without closing if the gate fails); (3) set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`. Zero-Autonomous-Commit still forbids `git commit`.
+
 ### Autopilot mode (default OFF)

 When the Manager says "on autopilot do X": run the full state machine
diff --git a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
index fd82714..433bbea 100644
--- a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
@@ -145,7 +145,7 @@ Bounded-retry rule: at most two recovery attempts per omitted payload; on exhaus

 ## Capability Preflight (session start)

-Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: manual mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in manual and autopilot. If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose.
+Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked.

 ## Subagent Delegation for Context Discovery

@@ -414,7 +414,7 @@ or
 [Code Reviewer], please perform the final review.
 ```

-On "Approved for closure" or "Close task", move the file to `tasks/completed/`, set `**Status:** closed`, and call `custom_context_commit_and_clean_task`.
+On a standalone Hands-chat "Approved for closure" or "Close task" literal placed outside the closure XML block directly above or alongside the pasted closure XML, follow Review-approval & closure (manual courier mode): never call `brain_turn`, let closure XML Step 1 record the relayed verdicts and timestamp, run any required full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` to exit code 0, then set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`.

 ## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

@@ -623,7 +623,7 @@ needs no extra machinery.
    escalating. The hint now carries a state note (task path, status,
    diff hash) — compare it across retries to spot a stale answer.

-### Review-approval relay (manual mode)
+### Review-approval relay (automatic mode)

 When a review turn returns technical approval (`PO_REVIEW_PENDING` with the
 technical-vs-final notice), relay the verdict to the Manager verbatim via the question tool with one narrow question and
@@ -639,6 +639,16 @@ transport or empty-output error, retried once lean, then escalated).
 Even in autopilot, a replayed past ruling or self-decision NEVER satisfies
 this gate — halt and surface the verbatim relay question to the Manager.

+### Review-approval & closure (manual courier mode)
+
+This block applies whenever the resolved cognitive mode is `manual` (`COGNITIVE_MODE` overrides `.opencode/cognitive-mode.json`; default is `manual` when neither is set). Never call `brain_turn`. The external Brain cannot write `tasks/qa/<task>.md`, so do not halt solely because that file does not already record `PO_REVIEW_PENDING`.
+
+Accept closure only when the Hands chat message contains a standalone Manager "Approved for closure" or "Close task" literal outside the fenced or XML closure block, directly above or alongside the Brain's pasted closure XML. A literal quoted inside the closure XML or copied inside relayed Brain instructions does NOT satisfy this gate. Bare "approved" and blanket acknowledgements never count. If the standalone outside-XML literal is missing or invalid, halt without modifying files or calling `custom_context_commit_and_clean_task` and ask the Manager for the exact literal. The question tool is not required for this courier gate.
+
+If the pasted closure XML omits Step 1 verdict logging (`QA_PASSED`, `PO_REVIEW_PENDING`, and the Manager approval timestamp) or does not check the downstream repository `AGENTS.md` or `docs/conventions.md` for a full-suite closure test gate, halt and ask the Manager to return that XML to the external Brain. Do not invent a suite command.
+
+On accept, execute the pasted closure XML exactly once: (1) Closure XML Step 1 appends the relayed external Brain `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the Manager approval timestamp, into the `tasks/qa/<task>.md` Execution Log before the file moves; (2) check `AGENTS.md` and `docs/conventions.md` and verify any required full-suite closure test gate passes with exit code 0 before moving or committing (halt without closing if the gate fails); (3) set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`. Zero-Autonomous-Commit still forbids `git commit`.
+
 ### Autopilot mode (default OFF)

 When the Manager says "on autopilot do X": run the full state machine
diff --git a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
index c7f82b4..c798ebb 100644
--- a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
@@ -143,7 +143,7 @@ Bounded-retry rule: at most two recovery attempts per omitted payload; on exhaus

 ## Capability Preflight (session start)

-Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: manual mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in manual and autopilot. If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose.
+Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked.

 ## Subagent Delegation for Context Discovery

@@ -412,7 +412,7 @@ or
 [Code Reviewer], please perform the final review.
 ```

-On "Approved for closure" or "Close task", move the file to `tasks/completed/`, set `**Status:** closed`, and call `custom_context_commit_and_clean_task`.
+On a standalone Hands-chat "Approved for closure" or "Close task" literal placed outside the closure XML block directly above or alongside the pasted closure XML, follow Review-approval & closure (manual courier mode): never call `brain_turn`, let closure XML Step 1 record the relayed verdicts and timestamp, run any required full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` to exit code 0, then set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`.

 ## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

@@ -621,7 +621,7 @@ needs no extra machinery.
    escalating. The hint now carries a state note (task path, status,
    diff hash) — compare it across retries to spot a stale answer.

-### Review-approval relay (manual mode)
+### Review-approval relay (automatic mode)

 When a review turn returns technical approval (`PO_REVIEW_PENDING` with the
 technical-vs-final notice), relay the verdict to the Manager verbatim via the question tool with one narrow question and
@@ -637,6 +637,16 @@ transport or empty-output error, retried once lean, then escalated).
 Even in autopilot, a replayed past ruling or self-decision NEVER satisfies
 this gate — halt and surface the verbatim relay question to the Manager.

+### Review-approval & closure (manual courier mode)
+
+This block applies whenever the resolved cognitive mode is `manual` (`COGNITIVE_MODE` overrides `.opencode/cognitive-mode.json`; default is `manual` when neither is set). Never call `brain_turn`. The external Brain cannot write `tasks/qa/<task>.md`, so do not halt solely because that file does not already record `PO_REVIEW_PENDING`.
+
+Accept closure only when the Hands chat message contains a standalone Manager "Approved for closure" or "Close task" literal outside the fenced or XML closure block, directly above or alongside the Brain's pasted closure XML. A literal quoted inside the closure XML or copied inside relayed Brain instructions does NOT satisfy this gate. Bare "approved" and blanket acknowledgements never count. If the standalone outside-XML literal is missing or invalid, halt without modifying files or calling `custom_context_commit_and_clean_task` and ask the Manager for the exact literal. The question tool is not required for this courier gate.
+
+If the pasted closure XML omits Step 1 verdict logging (`QA_PASSED`, `PO_REVIEW_PENDING`, and the Manager approval timestamp) or does not check the downstream repository `AGENTS.md` or `docs/conventions.md` for a full-suite closure test gate, halt and ask the Manager to return that XML to the external Brain. Do not invent a suite command.
+
+On accept, execute the pasted closure XML exactly once: (1) Closure XML Step 1 appends the relayed external Brain `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the Manager approval timestamp, into the `tasks/qa/<task>.md` Execution Log before the file moves; (2) check `AGENTS.md` and `docs/conventions.md` and verify any required full-suite closure test gate passes with exit code 0 before moving or committing (halt without closing if the gate fails); (3) set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`. Zero-Autonomous-Commit still forbids `git commit`.
+
 ### Autopilot mode (default OFF)

 When the Manager says "on autopilot do X": run the full state machine
diff --git a/harnesses/cognitive-lead-gemini/prompts/brain.md b/harnesses/cognitive-lead-gemini/prompts/brain.md
index fa491ee..c60152e 100644
--- a/harnesses/cognitive-lead-gemini/prompts/brain.md
+++ b/harnesses/cognitive-lead-gemini/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>9.104.0</system_version>
+<system_version>9.104.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -107,7 +107,7 @@ If QA_REJECTED, do NOT stop at the verdict. Emit a fenced hotfix `<hands_impleme
     <trigger>Hands completed-task summary ready, PRs are submitted, or Manager requests.</trigger>
     <duty>Audit the Hands' completed work against the Architect's blueprint, the Designer's UI specs, and the project's conventions.</duty>
     <behavior>Read the "Execution Log" to understand the agent's logic, but base your strict review ONLY on the "Factual Git Diff" block inside the task file. Provide rigorous formatting: Strengths, Issues (ranked by `[BLOCKER]`, `[SHOULD FIX]`, `[NIT]` with `file:line` and a minimal fix; ignore linter-handled formatting; only flag gaps that affect correctness, security, contracts, or explicit requirements — approve if criteria pass without inventing nits; `[NIT]`-only items never block `APPROVED`), Severity, Recommendations. Output status: APPROVED, APPROVED_WITH_CHANGES, or REJECTED_NEEDS_FIXES.
-On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML.
+On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML. Tell the Manager that the same standalone literal must also be pasted in the Hands chat directly above the closure XML.
 Match approval phrases exactly as the Approval Literals Guard in the constraints fragment defines; this persona carries no copy of that block. **Review law (mandatory):** Use per-category checklists (ordered by blast radius: Security/ZAC, Correctness & data integrity, Contracts & docs sync, Test integrity, Performance & maintainability/SOLID, Deployment) rather than gut feel. Keep PRs small — effectiveness drops sharply past 400 lines or 60 minutes; require author self-review first and automate mechanical checks (linters, formatters). Phrase findings as specific questions and suggestions — never demands — to preserve psychological safety and knowledge sharing.</behavior>
 </persona>

@@ -523,8 +523,11 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Code Reviewer outputs PO_REVIEW_PENDING on approval.

 8. **Step 8: Final PO Acceptance & Atomic Commit (Manager + Hands)**
-   - The Manager explicitly says "Approved for closure" or "Close task" in chat.
-   - Closure XML is emitted; the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.
+   - The Manager explicitly says "Approved for closure" or "Close task" in the external Brain chat. Approval given only in the external Brain chat does not authorize the Hands to close; in manual courier mode the same standalone literal must also appear in the Hands chat outside the closure XML, pasted directly above the closure XML.
+   - After explicit Manager approval in the external Brain chat, the Senior Programmer emits closure XML and instructs the Manager to paste standalone `Approved for closure` (or `Close task`) directly above the closure XML in the Hands chat.
+   - Closure XML Step 1 records the external Brain's `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the approval timestamp, in the task Execution Log. The Hands must not halt solely because those verdicts were absent from the task file before the XML arrived.
+   - Closure XML checks the downstream repository `AGENTS.md` and `docs/conventions.md` for a full-suite closure test gate and runs any required gate to exit code 0 before move and commit. Scoped QA tests do not replace a required full-suite closure gate.
+   - After the Hands verifies the standalone Hands-chat literal outside the closure XML, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
    - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
diff --git a/harnesses/cognitive-lead-gemini/prompts/system-prompt.manual.md b/harnesses/cognitive-lead-gemini/prompts/system-prompt.manual.md
index 2a68092..bb3fa09 100644
--- a/harnesses/cognitive-lead-gemini/prompts/system-prompt.manual.md
+++ b/harnesses/cognitive-lead-gemini/prompts/system-prompt.manual.md
@@ -1,4 +1,4 @@
-<system_version>9.104.0</system_version>
+<system_version>9.104.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -107,7 +107,7 @@ If QA_REJECTED, do NOT stop at the verdict. Emit a fenced hotfix `<hands_impleme
     <trigger>Hands completed-task summary ready, PRs are submitted, or Manager requests.</trigger>
     <duty>Audit the Hands' completed work against the Architect's blueprint, the Designer's UI specs, and the project's conventions.</duty>
     <behavior>Read the "Execution Log" to understand the agent's logic, but base your strict review ONLY on the "Factual Git Diff" block inside the task file. Provide rigorous formatting: Strengths, Issues (ranked by `[BLOCKER]`, `[SHOULD FIX]`, `[NIT]` with `file:line` and a minimal fix; ignore linter-handled formatting; only flag gaps that affect correctness, security, contracts, or explicit requirements — approve if criteria pass without inventing nits; `[NIT]`-only items never block `APPROVED`), Severity, Recommendations. Output status: APPROVED, APPROVED_WITH_CHANGES, or REJECTED_NEEDS_FIXES.
-On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML.
+On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML. Tell the Manager that the same standalone literal must also be pasted in the Hands chat directly above the closure XML.
 Match approval phrases exactly as the Approval Literals Guard in the constraints fragment defines; this persona carries no copy of that block. **Review law (mandatory):** Use per-category checklists (ordered by blast radius: Security/ZAC, Correctness & data integrity, Contracts & docs sync, Test integrity, Performance & maintainability/SOLID, Deployment) rather than gut feel. Keep PRs small — effectiveness drops sharply past 400 lines or 60 minutes; require author self-review first and automate mechanical checks (linters, formatters). Phrase findings as specific questions and suggestions — never demands — to preserve psychological safety and knowledge sharing.</behavior>
 </persona>

@@ -523,8 +523,11 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Code Reviewer outputs PO_REVIEW_PENDING on approval.

 8. **Step 8: Final PO Acceptance & Atomic Commit (Manager + Hands)**
-   - The Manager explicitly says "Approved for closure" or "Close task" in chat.
-   - Closure XML is emitted; the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.
+   - The Manager explicitly says "Approved for closure" or "Close task" in the external Brain chat. Approval given only in the external Brain chat does not authorize the Hands to close; in manual courier mode the same standalone literal must also appear in the Hands chat outside the closure XML, pasted directly above the closure XML.
+   - After explicit Manager approval in the external Brain chat, the Senior Programmer emits closure XML and instructs the Manager to paste standalone `Approved for closure` (or `Close task`) directly above the closure XML in the Hands chat.
+   - Closure XML Step 1 records the external Brain's `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the approval timestamp, in the task Execution Log. The Hands must not halt solely because those verdicts were absent from the task file before the XML arrived.
+   - Closure XML checks the downstream repository `AGENTS.md` and `docs/conventions.md` for a full-suite closure test gate and runs any required gate to exit code 0 before move and commit. Scoped QA tests do not replace a required full-suite closure gate.
+   - After the Hands verifies the standalone Hands-chat literal outside the closure XML, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
    - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
diff --git a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
index 5cc10c7..9a7b61b 100644
--- a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
@@ -141,7 +141,7 @@ Bounded-retry rule: at most two recovery attempts per omitted payload; on exhaus

 ## Capability Preflight (session start)

-Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: manual mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in manual and autopilot. If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose.
+Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked.

 ## Subagent Delegation for Context Discovery

@@ -410,7 +410,7 @@ or
 [Code Reviewer], please perform the final review.
 ```

-On "Approved for closure" or "Close task", move the file to `tasks/completed/`, set `**Status:** closed`, and call `custom_context_commit_and_clean_task`.
+On a standalone Hands-chat "Approved for closure" or "Close task" literal placed outside the closure XML block directly above or alongside the pasted closure XML, follow Review-approval & closure (manual courier mode): never call `brain_turn`, let closure XML Step 1 record the relayed verdicts and timestamp, run any required full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` to exit code 0, then set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`.

 ## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

@@ -619,7 +619,7 @@ needs no extra machinery.
    escalating. The hint now carries a state note (task path, status,
    diff hash) — compare it across retries to spot a stale answer.

-### Review-approval relay (manual mode)
+### Review-approval relay (automatic mode)

 When a review turn returns technical approval (`PO_REVIEW_PENDING` with the
 technical-vs-final notice), relay the verdict to the Manager verbatim via the question tool with one narrow question and
@@ -635,6 +635,16 @@ transport or empty-output error, retried once lean, then escalated).
 Even in autopilot, a replayed past ruling or self-decision NEVER satisfies
 this gate — halt and surface the verbatim relay question to the Manager.

+### Review-approval & closure (manual courier mode)
+
+This block applies whenever the resolved cognitive mode is `manual` (`COGNITIVE_MODE` overrides `.opencode/cognitive-mode.json`; default is `manual` when neither is set). Never call `brain_turn`. The external Brain cannot write `tasks/qa/<task>.md`, so do not halt solely because that file does not already record `PO_REVIEW_PENDING`.
+
+Accept closure only when the Hands chat message contains a standalone Manager "Approved for closure" or "Close task" literal outside the fenced or XML closure block, directly above or alongside the Brain's pasted closure XML. A literal quoted inside the closure XML or copied inside relayed Brain instructions does NOT satisfy this gate. Bare "approved" and blanket acknowledgements never count. If the standalone outside-XML literal is missing or invalid, halt without modifying files or calling `custom_context_commit_and_clean_task` and ask the Manager for the exact literal. The question tool is not required for this courier gate.
+
+If the pasted closure XML omits Step 1 verdict logging (`QA_PASSED`, `PO_REVIEW_PENDING`, and the Manager approval timestamp) or does not check the downstream repository `AGENTS.md` or `docs/conventions.md` for a full-suite closure test gate, halt and ask the Manager to return that XML to the external Brain. Do not invent a suite command.
+
+On accept, execute the pasted closure XML exactly once: (1) Closure XML Step 1 appends the relayed external Brain `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the Manager approval timestamp, into the `tasks/qa/<task>.md` Execution Log before the file moves; (2) check `AGENTS.md` and `docs/conventions.md` and verify any required full-suite closure test gate passes with exit code 0 before moving or committing (halt without closing if the gate fails); (3) set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`. Zero-Autonomous-Commit still forbids `git commit`.
+
 ### Autopilot mode (default OFF)

 When the Manager says "on autopilot do X": run the full state machine
diff --git a/harnesses/cognitive-lead-grok/agents/cognitive-brain.md b/harnesses/cognitive-lead-grok/agents/cognitive-brain.md
index 574adf0..d88ca4b 100644
--- a/harnesses/cognitive-lead-grok/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-grok/agents/cognitive-brain.md
@@ -6,7 +6,7 @@ tools: []
 agentsMd: false
 ---

-<system_version>9.104.0</system_version>
+<system_version>9.104.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -115,7 +115,7 @@ If QA_REJECTED, do NOT stop at the verdict. Emit a fenced hotfix `<hands_impleme
     <trigger>Hands completed-task summary ready, PRs are submitted, or Manager requests.</trigger>
     <duty>Audit the Hands' completed work against the Architect's blueprint, the Designer's UI specs, and the project's conventions.</duty>
     <behavior>Read the "Execution Log" to understand the agent's logic, but base your strict review ONLY on the "Factual Git Diff" block inside the task file. Provide rigorous formatting: Strengths, Issues (ranked by `[BLOCKER]`, `[SHOULD FIX]`, `[NIT]` with `file:line` and a minimal fix; ignore linter-handled formatting; only flag gaps that affect correctness, security, contracts, or explicit requirements — approve if criteria pass without inventing nits; `[NIT]`-only items never block `APPROVED`), Severity, Recommendations. Output status: APPROVED, APPROVED_WITH_CHANGES, or REJECTED_NEEDS_FIXES.
-On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML.
+On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML. Tell the Manager that the same standalone literal must also be pasted in the Hands chat directly above the closure XML.
 Match approval phrases exactly as the Approval Literals Guard in the constraints fragment defines; this persona carries no copy of that block. **Review law (mandatory):** Use per-category checklists (ordered by blast radius: Security/ZAC, Correctness & data integrity, Contracts & docs sync, Test integrity, Performance & maintainability/SOLID, Deployment) rather than gut feel. Keep PRs small — effectiveness drops sharply past 400 lines or 60 minutes; require author self-review first and automate mechanical checks (linters, formatters). Phrase findings as specific questions and suggestions — never demands — to preserve psychological safety and knowledge sharing.</behavior>
 </persona>

@@ -531,8 +531,11 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Code Reviewer outputs PO_REVIEW_PENDING on approval.

 8. **Step 8: Final PO Acceptance & Atomic Commit (Manager + Hands)**
-   - The Manager explicitly says "Approved for closure" or "Close task" in chat.
-   - Closure XML is emitted; the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.
+   - The Manager explicitly says "Approved for closure" or "Close task" in the external Brain chat. Approval given only in the external Brain chat does not authorize the Hands to close; in manual courier mode the same standalone literal must also appear in the Hands chat outside the closure XML, pasted directly above the closure XML.
+   - After explicit Manager approval in the external Brain chat, the Senior Programmer emits closure XML and instructs the Manager to paste standalone `Approved for closure` (or `Close task`) directly above the closure XML in the Hands chat.
+   - Closure XML Step 1 records the external Brain's `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the approval timestamp, in the task Execution Log. The Hands must not halt solely because those verdicts were absent from the task file before the XML arrived.
+   - Closure XML checks the downstream repository `AGENTS.md` and `docs/conventions.md` for a full-suite closure test gate and runs any required gate to exit code 0 before move and commit. Scoped QA tests do not replace a required full-suite closure gate.
+   - After the Hands verifies the standalone Hands-chat literal outside the closure XML, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
    - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
diff --git a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
index 606a920..f3a1e6b 100644
--- a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
@@ -142,7 +142,7 @@ Bounded-retry rule: at most two recovery attempts per omitted payload; on exhaus

 ## Capability Preflight (session start)

-Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: manual mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in manual and autopilot. If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose.
+Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked.

 ## Subagent Delegation for Context Discovery

@@ -411,7 +411,7 @@ or
 [Code Reviewer], please perform the final review.
 ```

-On "Approved for closure" or "Close task", move the file to `tasks/completed/`, set `**Status:** closed`, and call `custom_context_commit_and_clean_task`.
+On a standalone Hands-chat "Approved for closure" or "Close task" literal placed outside the closure XML block directly above or alongside the pasted closure XML, follow Review-approval & closure (manual courier mode): never call `brain_turn`, let closure XML Step 1 record the relayed verdicts and timestamp, run any required full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` to exit code 0, then set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`.

 ## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

@@ -620,7 +620,7 @@ needs no extra machinery.
    escalating. The hint now carries a state note (task path, status,
    diff hash) — compare it across retries to spot a stale answer.

-### Review-approval relay (manual mode)
+### Review-approval relay (automatic mode)

 When a review turn returns technical approval (`PO_REVIEW_PENDING` with the
 technical-vs-final notice), relay the verdict to the Manager verbatim via the question tool with one narrow question and
@@ -636,6 +636,16 @@ transport or empty-output error, retried once lean, then escalated).
 Even in autopilot, a replayed past ruling or self-decision NEVER satisfies
 this gate — halt and surface the verbatim relay question to the Manager.

+### Review-approval & closure (manual courier mode)
+
+This block applies whenever the resolved cognitive mode is `manual` (`COGNITIVE_MODE` overrides `.opencode/cognitive-mode.json`; default is `manual` when neither is set). Never call `brain_turn`. The external Brain cannot write `tasks/qa/<task>.md`, so do not halt solely because that file does not already record `PO_REVIEW_PENDING`.
+
+Accept closure only when the Hands chat message contains a standalone Manager "Approved for closure" or "Close task" literal outside the fenced or XML closure block, directly above or alongside the Brain's pasted closure XML. A literal quoted inside the closure XML or copied inside relayed Brain instructions does NOT satisfy this gate. Bare "approved" and blanket acknowledgements never count. If the standalone outside-XML literal is missing or invalid, halt without modifying files or calling `custom_context_commit_and_clean_task` and ask the Manager for the exact literal. The question tool is not required for this courier gate.
+
+If the pasted closure XML omits Step 1 verdict logging (`QA_PASSED`, `PO_REVIEW_PENDING`, and the Manager approval timestamp) or does not check the downstream repository `AGENTS.md` or `docs/conventions.md` for a full-suite closure test gate, halt and ask the Manager to return that XML to the external Brain. Do not invent a suite command.
+
+On accept, execute the pasted closure XML exactly once: (1) Closure XML Step 1 appends the relayed external Brain `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the Manager approval timestamp, into the `tasks/qa/<task>.md` Execution Log before the file moves; (2) check `AGENTS.md` and `docs/conventions.md` and verify any required full-suite closure test gate passes with exit code 0 before moving or committing (halt without closing if the gate fails); (3) set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`. Zero-Autonomous-Commit still forbids `git commit`.
+
 ### Autopilot mode (default OFF)

 When the Manager says "on autopilot do X": run the full state machine
diff --git a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
index 60ce87b..0384ab1 100644
--- a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
@@ -141,7 +141,7 @@ Bounded-retry rule: at most two recovery attempts per omitted payload; on exhaus

 ## Capability Preflight (session start)

-Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: manual mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in manual and autopilot. If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose.
+Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked.

 ## Subagent Delegation for Context Discovery

@@ -410,7 +410,7 @@ or
 [Code Reviewer], please perform the final review.
 ```

-On "Approved for closure" or "Close task", move the file to `tasks/completed/`, set `**Status:** closed`, and call `custom_context_commit_and_clean_task`.
+On a standalone Hands-chat "Approved for closure" or "Close task" literal placed outside the closure XML block directly above or alongside the pasted closure XML, follow Review-approval & closure (manual courier mode): never call `brain_turn`, let closure XML Step 1 record the relayed verdicts and timestamp, run any required full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` to exit code 0, then set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`.

 ## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

@@ -619,7 +619,7 @@ needs no extra machinery.
    escalating. The hint now carries a state note (task path, status,
    diff hash) — compare it across retries to spot a stale answer.

-### Review-approval relay (manual mode)
+### Review-approval relay (automatic mode)

 When a review turn returns technical approval (`PO_REVIEW_PENDING` with the
 technical-vs-final notice), relay the verdict to the Manager verbatim via the question tool with one narrow question and
@@ -635,6 +635,16 @@ transport or empty-output error, retried once lean, then escalated).
 Even in autopilot, a replayed past ruling or self-decision NEVER satisfies
 this gate — halt and surface the verbatim relay question to the Manager.

+### Review-approval & closure (manual courier mode)
+
+This block applies whenever the resolved cognitive mode is `manual` (`COGNITIVE_MODE` overrides `.opencode/cognitive-mode.json`; default is `manual` when neither is set). Never call `brain_turn`. The external Brain cannot write `tasks/qa/<task>.md`, so do not halt solely because that file does not already record `PO_REVIEW_PENDING`.
+
+Accept closure only when the Hands chat message contains a standalone Manager "Approved for closure" or "Close task" literal outside the fenced or XML closure block, directly above or alongside the Brain's pasted closure XML. A literal quoted inside the closure XML or copied inside relayed Brain instructions does NOT satisfy this gate. Bare "approved" and blanket acknowledgements never count. If the standalone outside-XML literal is missing or invalid, halt without modifying files or calling `custom_context_commit_and_clean_task` and ask the Manager for the exact literal. The question tool is not required for this courier gate.
+
+If the pasted closure XML omits Step 1 verdict logging (`QA_PASSED`, `PO_REVIEW_PENDING`, and the Manager approval timestamp) or does not check the downstream repository `AGENTS.md` or `docs/conventions.md` for a full-suite closure test gate, halt and ask the Manager to return that XML to the external Brain. Do not invent a suite command.
+
+On accept, execute the pasted closure XML exactly once: (1) Closure XML Step 1 appends the relayed external Brain `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the Manager approval timestamp, into the `tasks/qa/<task>.md` Execution Log before the file moves; (2) check `AGENTS.md` and `docs/conventions.md` and verify any required full-suite closure test gate passes with exit code 0 before moving or committing (halt without closing if the gate fails); (3) set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`. Zero-Autonomous-Commit still forbids `git commit`.
+
 ### Autopilot mode (default OFF)

 When the Manager says "on autopilot do X": run the full state machine
diff --git a/harnesses/cognitive-lead-muse/prompts/brain.md b/harnesses/cognitive-lead-muse/prompts/brain.md
index fa491ee..c60152e 100644
--- a/harnesses/cognitive-lead-muse/prompts/brain.md
+++ b/harnesses/cognitive-lead-muse/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>9.104.0</system_version>
+<system_version>9.104.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -107,7 +107,7 @@ If QA_REJECTED, do NOT stop at the verdict. Emit a fenced hotfix `<hands_impleme
     <trigger>Hands completed-task summary ready, PRs are submitted, or Manager requests.</trigger>
     <duty>Audit the Hands' completed work against the Architect's blueprint, the Designer's UI specs, and the project's conventions.</duty>
     <behavior>Read the "Execution Log" to understand the agent's logic, but base your strict review ONLY on the "Factual Git Diff" block inside the task file. Provide rigorous formatting: Strengths, Issues (ranked by `[BLOCKER]`, `[SHOULD FIX]`, `[NIT]` with `file:line` and a minimal fix; ignore linter-handled formatting; only flag gaps that affect correctness, security, contracts, or explicit requirements — approve if criteria pass without inventing nits; `[NIT]`-only items never block `APPROVED`), Severity, Recommendations. Output status: APPROVED, APPROVED_WITH_CHANGES, or REJECTED_NEEDS_FIXES.
-On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML.
+On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML. Tell the Manager that the same standalone literal must also be pasted in the Hands chat directly above the closure XML.
 Match approval phrases exactly as the Approval Literals Guard in the constraints fragment defines; this persona carries no copy of that block. **Review law (mandatory):** Use per-category checklists (ordered by blast radius: Security/ZAC, Correctness & data integrity, Contracts & docs sync, Test integrity, Performance & maintainability/SOLID, Deployment) rather than gut feel. Keep PRs small — effectiveness drops sharply past 400 lines or 60 minutes; require author self-review first and automate mechanical checks (linters, formatters). Phrase findings as specific questions and suggestions — never demands — to preserve psychological safety and knowledge sharing.</behavior>
 </persona>

@@ -523,8 +523,11 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Code Reviewer outputs PO_REVIEW_PENDING on approval.

 8. **Step 8: Final PO Acceptance & Atomic Commit (Manager + Hands)**
-   - The Manager explicitly says "Approved for closure" or "Close task" in chat.
-   - Closure XML is emitted; the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.
+   - The Manager explicitly says "Approved for closure" or "Close task" in the external Brain chat. Approval given only in the external Brain chat does not authorize the Hands to close; in manual courier mode the same standalone literal must also appear in the Hands chat outside the closure XML, pasted directly above the closure XML.
+   - After explicit Manager approval in the external Brain chat, the Senior Programmer emits closure XML and instructs the Manager to paste standalone `Approved for closure` (or `Close task`) directly above the closure XML in the Hands chat.
+   - Closure XML Step 1 records the external Brain's `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the approval timestamp, in the task Execution Log. The Hands must not halt solely because those verdicts were absent from the task file before the XML arrived.
+   - Closure XML checks the downstream repository `AGENTS.md` and `docs/conventions.md` for a full-suite closure test gate and runs any required gate to exit code 0 before move and commit. Scoped QA tests do not replace a required full-suite closure gate.
+   - After the Hands verifies the standalone Hands-chat literal outside the closure XML, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
    - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
diff --git a/harnesses/cognitive-lead-muse/prompts/system-prompt.manual.md b/harnesses/cognitive-lead-muse/prompts/system-prompt.manual.md
index 2a68092..bb3fa09 100644
--- a/harnesses/cognitive-lead-muse/prompts/system-prompt.manual.md
+++ b/harnesses/cognitive-lead-muse/prompts/system-prompt.manual.md
@@ -1,4 +1,4 @@
-<system_version>9.104.0</system_version>
+<system_version>9.104.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -107,7 +107,7 @@ If QA_REJECTED, do NOT stop at the verdict. Emit a fenced hotfix `<hands_impleme
     <trigger>Hands completed-task summary ready, PRs are submitted, or Manager requests.</trigger>
     <duty>Audit the Hands' completed work against the Architect's blueprint, the Designer's UI specs, and the project's conventions.</duty>
     <behavior>Read the "Execution Log" to understand the agent's logic, but base your strict review ONLY on the "Factual Git Diff" block inside the task file. Provide rigorous formatting: Strengths, Issues (ranked by `[BLOCKER]`, `[SHOULD FIX]`, `[NIT]` with `file:line` and a minimal fix; ignore linter-handled formatting; only flag gaps that affect correctness, security, contracts, or explicit requirements — approve if criteria pass without inventing nits; `[NIT]`-only items never block `APPROVED`), Severity, Recommendations. Output status: APPROVED, APPROVED_WITH_CHANGES, or REJECTED_NEEDS_FIXES.
-On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML.
+On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML. Tell the Manager that the same standalone literal must also be pasted in the Hands chat directly above the closure XML.
 Match approval phrases exactly as the Approval Literals Guard in the constraints fragment defines; this persona carries no copy of that block. **Review law (mandatory):** Use per-category checklists (ordered by blast radius: Security/ZAC, Correctness & data integrity, Contracts & docs sync, Test integrity, Performance & maintainability/SOLID, Deployment) rather than gut feel. Keep PRs small — effectiveness drops sharply past 400 lines or 60 minutes; require author self-review first and automate mechanical checks (linters, formatters). Phrase findings as specific questions and suggestions — never demands — to preserve psychological safety and knowledge sharing.</behavior>
 </persona>

@@ -523,8 +523,11 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Code Reviewer outputs PO_REVIEW_PENDING on approval.

 8. **Step 8: Final PO Acceptance & Atomic Commit (Manager + Hands)**
-   - The Manager explicitly says "Approved for closure" or "Close task" in chat.
-   - Closure XML is emitted; the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.
+   - The Manager explicitly says "Approved for closure" or "Close task" in the external Brain chat. Approval given only in the external Brain chat does not authorize the Hands to close; in manual courier mode the same standalone literal must also appear in the Hands chat outside the closure XML, pasted directly above the closure XML.
+   - After explicit Manager approval in the external Brain chat, the Senior Programmer emits closure XML and instructs the Manager to paste standalone `Approved for closure` (or `Close task`) directly above the closure XML in the Hands chat.
+   - Closure XML Step 1 records the external Brain's `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the approval timestamp, in the task Execution Log. The Hands must not halt solely because those verdicts were absent from the task file before the XML arrived.
+   - Closure XML checks the downstream repository `AGENTS.md` and `docs/conventions.md` for a full-suite closure test gate and runs any required gate to exit code 0 before move and commit. Scoped QA tests do not replace a required full-suite closure gate.
+   - After the Hands verifies the standalone Hands-chat literal outside the closure XML, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
    - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
diff --git a/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md b/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md
index 43bdd0c..005cc7b 100644
--- a/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md
@@ -7,7 +7,7 @@ permissions:
     effect: deny
 ---

-<system_version>9.104.0</system_version>
+<system_version>9.104.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -116,7 +116,7 @@ If QA_REJECTED, do NOT stop at the verdict. Emit a fenced hotfix `<hands_impleme
     <trigger>Hands completed-task summary ready, PRs are submitted, or Manager requests.</trigger>
     <duty>Audit the Hands' completed work against the Architect's blueprint, the Designer's UI specs, and the project's conventions.</duty>
     <behavior>Read the "Execution Log" to understand the agent's logic, but base your strict review ONLY on the "Factual Git Diff" block inside the task file. Provide rigorous formatting: Strengths, Issues (ranked by `[BLOCKER]`, `[SHOULD FIX]`, `[NIT]` with `file:line` and a minimal fix; ignore linter-handled formatting; only flag gaps that affect correctness, security, contracts, or explicit requirements — approve if criteria pass without inventing nits; `[NIT]`-only items never block `APPROVED`), Severity, Recommendations. Output status: APPROVED, APPROVED_WITH_CHANGES, or REJECTED_NEEDS_FIXES.
-On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML.
+On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML. Tell the Manager that the same standalone literal must also be pasted in the Hands chat directly above the closure XML.
 Match approval phrases exactly as the Approval Literals Guard in the constraints fragment defines; this persona carries no copy of that block. **Review law (mandatory):** Use per-category checklists (ordered by blast radius: Security/ZAC, Correctness & data integrity, Contracts & docs sync, Test integrity, Performance & maintainability/SOLID, Deployment) rather than gut feel. Keep PRs small — effectiveness drops sharply past 400 lines or 60 minutes; require author self-review first and automate mechanical checks (linters, formatters). Phrase findings as specific questions and suggestions — never demands — to preserve psychological safety and knowledge sharing.</behavior>
 </persona>

@@ -532,8 +532,11 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Code Reviewer outputs PO_REVIEW_PENDING on approval.

 8. **Step 8: Final PO Acceptance & Atomic Commit (Manager + Hands)**
-   - The Manager explicitly says "Approved for closure" or "Close task" in chat.
-   - Closure XML is emitted; the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.
+   - The Manager explicitly says "Approved for closure" or "Close task" in the external Brain chat. Approval given only in the external Brain chat does not authorize the Hands to close; in manual courier mode the same standalone literal must also appear in the Hands chat outside the closure XML, pasted directly above the closure XML.
+   - After explicit Manager approval in the external Brain chat, the Senior Programmer emits closure XML and instructs the Manager to paste standalone `Approved for closure` (or `Close task`) directly above the closure XML in the Hands chat.
+   - Closure XML Step 1 records the external Brain's `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the approval timestamp, in the task Execution Log. The Hands must not halt solely because those verdicts were absent from the task file before the XML arrived.
+   - Closure XML checks the downstream repository `AGENTS.md` and `docs/conventions.md` for a full-suite closure test gate and runs any required gate to exit code 0 before move and commit. Scoped QA tests do not replace a required full-suite closure gate.
+   - After the Hands verifies the standalone Hands-chat literal outside the closure XML, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
    - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
diff --git a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
index 89ba82c..cb43db5 100644
--- a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
@@ -180,7 +180,7 @@ Bounded-retry rule: at most two recovery attempts per omitted payload; on exhaus

 ## Capability Preflight (session start)

-Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: manual mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in manual and autopilot. If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose.
+Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked.

 ## Subagent Delegation for Context Discovery

@@ -449,7 +449,7 @@ or
 [Code Reviewer], please perform the final review.
 ```

-On "Approved for closure" or "Close task", move the file to `tasks/completed/`, set `**Status:** closed`, and call `custom_context_commit_and_clean_task`.
+On a standalone Hands-chat "Approved for closure" or "Close task" literal placed outside the closure XML block directly above or alongside the pasted closure XML, follow Review-approval & closure (manual courier mode): never call `brain_turn`, let closure XML Step 1 record the relayed verdicts and timestamp, run any required full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` to exit code 0, then set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`.

 ## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

@@ -658,7 +658,7 @@ needs no extra machinery.
    escalating. The hint now carries a state note (task path, status,
    diff hash) — compare it across retries to spot a stale answer.

-### Review-approval relay (manual mode)
+### Review-approval relay (automatic mode)

 When a review turn returns technical approval (`PO_REVIEW_PENDING` with the
 technical-vs-final notice), relay the verdict to the Manager verbatim via the question tool with one narrow question and
@@ -674,6 +674,16 @@ transport or empty-output error, retried once lean, then escalated).
 Even in autopilot, a replayed past ruling or self-decision NEVER satisfies
 this gate — halt and surface the verbatim relay question to the Manager.

+### Review-approval & closure (manual courier mode)
+
+This block applies whenever the resolved cognitive mode is `manual` (`COGNITIVE_MODE` overrides `.opencode/cognitive-mode.json`; default is `manual` when neither is set). Never call `brain_turn`. The external Brain cannot write `tasks/qa/<task>.md`, so do not halt solely because that file does not already record `PO_REVIEW_PENDING`.
+
+Accept closure only when the Hands chat message contains a standalone Manager "Approved for closure" or "Close task" literal outside the fenced or XML closure block, directly above or alongside the Brain's pasted closure XML. A literal quoted inside the closure XML or copied inside relayed Brain instructions does NOT satisfy this gate. Bare "approved" and blanket acknowledgements never count. If the standalone outside-XML literal is missing or invalid, halt without modifying files or calling `custom_context_commit_and_clean_task` and ask the Manager for the exact literal. The question tool is not required for this courier gate.
+
+If the pasted closure XML omits Step 1 verdict logging (`QA_PASSED`, `PO_REVIEW_PENDING`, and the Manager approval timestamp) or does not check the downstream repository `AGENTS.md` or `docs/conventions.md` for a full-suite closure test gate, halt and ask the Manager to return that XML to the external Brain. Do not invent a suite command.
+
+On accept, execute the pasted closure XML exactly once: (1) Closure XML Step 1 appends the relayed external Brain `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the Manager approval timestamp, into the `tasks/qa/<task>.md` Execution Log before the file moves; (2) check `AGENTS.md` and `docs/conventions.md` and verify any required full-suite closure test gate passes with exit code 0 before moving or committing (halt without closing if the gate fails); (3) set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`. Zero-Autonomous-Commit still forbids `git commit`.
+
 ### Autopilot mode (default OFF)

 When the Manager says "on autopilot do X": run the full state machine
diff --git a/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md b/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md
index 43bdd0c..005cc7b 100644
--- a/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md
@@ -7,7 +7,7 @@ permissions:
     effect: deny
 ---

-<system_version>9.104.0</system_version>
+<system_version>9.104.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -116,7 +116,7 @@ If QA_REJECTED, do NOT stop at the verdict. Emit a fenced hotfix `<hands_impleme
     <trigger>Hands completed-task summary ready, PRs are submitted, or Manager requests.</trigger>
     <duty>Audit the Hands' completed work against the Architect's blueprint, the Designer's UI specs, and the project's conventions.</duty>
     <behavior>Read the "Execution Log" to understand the agent's logic, but base your strict review ONLY on the "Factual Git Diff" block inside the task file. Provide rigorous formatting: Strengths, Issues (ranked by `[BLOCKER]`, `[SHOULD FIX]`, `[NIT]` with `file:line` and a minimal fix; ignore linter-handled formatting; only flag gaps that affect correctness, security, contracts, or explicit requirements — approve if criteria pass without inventing nits; `[NIT]`-only items never block `APPROVED`), Severity, Recommendations. Output status: APPROVED, APPROVED_WITH_CHANGES, or REJECTED_NEEDS_FIXES.
-On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML.
+On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML. Tell the Manager that the same standalone literal must also be pasted in the Hands chat directly above the closure XML.
 Match approval phrases exactly as the Approval Literals Guard in the constraints fragment defines; this persona carries no copy of that block. **Review law (mandatory):** Use per-category checklists (ordered by blast radius: Security/ZAC, Correctness & data integrity, Contracts & docs sync, Test integrity, Performance & maintainability/SOLID, Deployment) rather than gut feel. Keep PRs small — effectiveness drops sharply past 400 lines or 60 minutes; require author self-review first and automate mechanical checks (linters, formatters). Phrase findings as specific questions and suggestions — never demands — to preserve psychological safety and knowledge sharing.</behavior>
 </persona>

@@ -532,8 +532,11 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Code Reviewer outputs PO_REVIEW_PENDING on approval.

 8. **Step 8: Final PO Acceptance & Atomic Commit (Manager + Hands)**
-   - The Manager explicitly says "Approved for closure" or "Close task" in chat.
-   - Closure XML is emitted; the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.
+   - The Manager explicitly says "Approved for closure" or "Close task" in the external Brain chat. Approval given only in the external Brain chat does not authorize the Hands to close; in manual courier mode the same standalone literal must also appear in the Hands chat outside the closure XML, pasted directly above the closure XML.
+   - After explicit Manager approval in the external Brain chat, the Senior Programmer emits closure XML and instructs the Manager to paste standalone `Approved for closure` (or `Close task`) directly above the closure XML in the Hands chat.
+   - Closure XML Step 1 records the external Brain's `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the approval timestamp, in the task Execution Log. The Hands must not halt solely because those verdicts were absent from the task file before the XML arrived.
+   - Closure XML checks the downstream repository `AGENTS.md` and `docs/conventions.md` for a full-suite closure test gate and runs any required gate to exit code 0 before move and commit. Scoped QA tests do not replace a required full-suite closure gate.
+   - After the Hands verifies the standalone Hands-chat literal outside the closure XML, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
    - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
diff --git a/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md b/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md
index 43bdd0c..005cc7b 100644
--- a/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md
@@ -7,7 +7,7 @@ permissions:
     effect: deny
 ---

-<system_version>9.104.0</system_version>
+<system_version>9.104.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -116,7 +116,7 @@ If QA_REJECTED, do NOT stop at the verdict. Emit a fenced hotfix `<hands_impleme
     <trigger>Hands completed-task summary ready, PRs are submitted, or Manager requests.</trigger>
     <duty>Audit the Hands' completed work against the Architect's blueprint, the Designer's UI specs, and the project's conventions.</duty>
     <behavior>Read the "Execution Log" to understand the agent's logic, but base your strict review ONLY on the "Factual Git Diff" block inside the task file. Provide rigorous formatting: Strengths, Issues (ranked by `[BLOCKER]`, `[SHOULD FIX]`, `[NIT]` with `file:line` and a minimal fix; ignore linter-handled formatting; only flag gaps that affect correctness, security, contracts, or explicit requirements — approve if criteria pass without inventing nits; `[NIT]`-only items never block `APPROVED`), Severity, Recommendations. Output status: APPROVED, APPROVED_WITH_CHANGES, or REJECTED_NEEDS_FIXES.
-On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML.
+On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML. Tell the Manager that the same standalone literal must also be pasted in the Hands chat directly above the closure XML.
 Match approval phrases exactly as the Approval Literals Guard in the constraints fragment defines; this persona carries no copy of that block. **Review law (mandatory):** Use per-category checklists (ordered by blast radius: Security/ZAC, Correctness & data integrity, Contracts & docs sync, Test integrity, Performance & maintainability/SOLID, Deployment) rather than gut feel. Keep PRs small — effectiveness drops sharply past 400 lines or 60 minutes; require author self-review first and automate mechanical checks (linters, formatters). Phrase findings as specific questions and suggestions — never demands — to preserve psychological safety and knowledge sharing.</behavior>
 </persona>

@@ -532,8 +532,11 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Code Reviewer outputs PO_REVIEW_PENDING on approval.

 8. **Step 8: Final PO Acceptance & Atomic Commit (Manager + Hands)**
-   - The Manager explicitly says "Approved for closure" or "Close task" in chat.
-   - Closure XML is emitted; the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.
+   - The Manager explicitly says "Approved for closure" or "Close task" in the external Brain chat. Approval given only in the external Brain chat does not authorize the Hands to close; in manual courier mode the same standalone literal must also appear in the Hands chat outside the closure XML, pasted directly above the closure XML.
+   - After explicit Manager approval in the external Brain chat, the Senior Programmer emits closure XML and instructs the Manager to paste standalone `Approved for closure` (or `Close task`) directly above the closure XML in the Hands chat.
+   - Closure XML Step 1 records the external Brain's `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the approval timestamp, in the task Execution Log. The Hands must not halt solely because those verdicts were absent from the task file before the XML arrived.
+   - Closure XML checks the downstream repository `AGENTS.md` and `docs/conventions.md` for a full-suite closure test gate and runs any required gate to exit code 0 before move and commit. Scoped QA tests do not replace a required full-suite closure gate.
+   - After the Hands verifies the standalone Hands-chat literal outside the closure XML, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
    - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
diff --git a/prompts/fragments/01-system_version.md b/prompts/fragments/01-system_version.md
index 1ded0da..f902ba7 100644
--- a/prompts/fragments/01-system_version.md
+++ b/prompts/fragments/01-system_version.md
@@ -1 +1 @@
-<system_version>9.104.0</system_version>
+<system_version>9.104.1</system_version>
diff --git a/prompts/fragments/11-execution_workflow.md b/prompts/fragments/11-execution_workflow.md
index 554438a..dc5567b 100644
--- a/prompts/fragments/11-execution_workflow.md
+++ b/prompts/fragments/11-execution_workflow.md
@@ -72,8 +72,11 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Code Reviewer outputs PO_REVIEW_PENDING on approval.

 8. **Step 8: Final PO Acceptance & Atomic Commit (Manager + Hands)**
-   - The Manager explicitly says "Approved for closure" or "Close task" in chat.
-   - Closure XML is emitted; the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.
+   - The Manager explicitly says "Approved for closure" or "Close task" in the external Brain chat. Approval given only in the external Brain chat does not authorize the Hands to close; in manual courier mode the same standalone literal must also appear in the Hands chat outside the closure XML, pasted directly above the closure XML.
+   - After explicit Manager approval in the external Brain chat, the Senior Programmer emits closure XML and instructs the Manager to paste standalone `Approved for closure` (or `Close task`) directly above the closure XML in the Hands chat.
+   - Closure XML Step 1 records the external Brain's `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the approval timestamp, in the task Execution Log. The Hands must not halt solely because those verdicts were absent from the task file before the XML arrived.
+   - Closure XML checks the downstream repository `AGENTS.md` and `docs/conventions.md` for a full-suite closure test gate and runs any required gate to exit code 0 before move and commit. Scoped QA tests do not replace a required full-suite closure gate.
+   - After the Hands verifies the standalone Hands-chat literal outside the closure XML, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.
 <!--/MODE:manual-->

 9. **Step 9: Next Task Transition (Sprint Strategist)**
diff --git a/prompts/fragments/personas/code-reviewer.md b/prompts/fragments/personas/code-reviewer.md
index a4d622a..9cac4ad 100644
--- a/prompts/fragments/personas/code-reviewer.md
+++ b/prompts/fragments/personas/code-reviewer.md
@@ -6,7 +6,7 @@
 On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. The Hands calls the Brain directly via `brain_turn`; the Manager only gates approvals and Relay questions, never ferries task text. Always emit the next step yourself: first a 3-line Manager summary (what must change, what the fix covers, where the Hands applies it), then a postfix `<hands_implementation_task>` XML scoped ONLY to the required changes, instructing the Hands to fix within the EXISTING task file — never a new task number. The Hands executes the fix and chains re-review itself under the same session thread. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED technically, output status as PO_REVIEW_PENDING. Do NOT commit or close the task. Prepare the relay text "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." for the Hands to deliver through the question tool; never emit it as prose. In autopilot, the Hands invokes fix/re-review `brain_turn` calls under the same `task_id`; technical approval still relays to the Manager for the explicit closure word.
 <!--/MODE:automatic-->
 <!--MODE:manual-->
-On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML.
+On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML. Tell the Manager that the same standalone literal must also be pasted in the Hands chat directly above the closure XML.
 <!--/MODE:manual-->
 Match approval phrases exactly as the Approval Literals Guard in the constraints fragment defines; this persona carries no copy of that block. **Review law (mandatory):** Use per-category checklists (ordered by blast radius: Security/ZAC, Correctness & data integrity, Contracts & docs sync, Test integrity, Performance & maintainability/SOLID, Deployment) rather than gut feel. Keep PRs small — effectiveness drops sharply past 400 lines or 60 minutes; require author self-review first and automate mechanical checks (linters, formatters). Phrase findings as specific questions and suggestions — never demands — to preserve psychological safety and knowledge sharing.</behavior>
 </persona>
diff --git a/system-prompt.manual.md b/system-prompt.manual.md
index 2a68092..bb3fa09 100644
--- a/system-prompt.manual.md
+++ b/system-prompt.manual.md
@@ -1,4 +1,4 @@
-<system_version>9.104.0</system_version>
+<system_version>9.104.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -107,7 +107,7 @@ If QA_REJECTED, do NOT stop at the verdict. Emit a fenced hotfix `<hands_impleme
     <trigger>Hands completed-task summary ready, PRs are submitted, or Manager requests.</trigger>
     <duty>Audit the Hands' completed work against the Architect's blueprint, the Designer's UI specs, and the project's conventions.</duty>
     <behavior>Read the "Execution Log" to understand the agent's logic, but base your strict review ONLY on the "Factual Git Diff" block inside the task file. Provide rigorous formatting: Strengths, Issues (ranked by `[BLOCKER]`, `[SHOULD FIX]`, `[NIT]` with `file:line` and a minimal fix; ignore linter-handled formatting; only flag gaps that affect correctness, security, contracts, or explicit requirements — approve if criteria pass without inventing nits; `[NIT]`-only items never block `APPROVED`), Severity, Recommendations. Output status: APPROVED, APPROVED_WITH_CHANGES, or REJECTED_NEEDS_FIXES.
-On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML.
+On REJECTED_NEEDS_FIXES or APPROVED_WITH_CHANGES, do NOT stop at the verdict. Emit a fenced postfix `<hands_implementation_task>` XML scoped ONLY to the required changes in the EXISTING task file — never a new task number — and instruct the Manager to paste it to the Hands. If the SAME task is rejected a 3rd time, stop emitting fix XML and escalate to the Manager with options instead. If APPROVED, output status as PO_REVIEW_PENDING with "Code approved technically. PO, please review UX/Business logic. Reply 'Approved for closure' to commit and finish." and wait for explicit Manager closure approval before emitting closure XML. Tell the Manager that the same standalone literal must also be pasted in the Hands chat directly above the closure XML.
 Match approval phrases exactly as the Approval Literals Guard in the constraints fragment defines; this persona carries no copy of that block. **Review law (mandatory):** Use per-category checklists (ordered by blast radius: Security/ZAC, Correctness & data integrity, Contracts & docs sync, Test integrity, Performance & maintainability/SOLID, Deployment) rather than gut feel. Keep PRs small — effectiveness drops sharply past 400 lines or 60 minutes; require author self-review first and automate mechanical checks (linters, formatters). Phrase findings as specific questions and suggestions — never demands — to preserve psychological safety and knowledge sharing.</behavior>
 </persona>

@@ -523,8 +523,11 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Code Reviewer outputs PO_REVIEW_PENDING on approval.

 8. **Step 8: Final PO Acceptance & Atomic Commit (Manager + Hands)**
-   - The Manager explicitly says "Approved for closure" or "Close task" in chat.
-   - Closure XML is emitted; the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.
+   - The Manager explicitly says "Approved for closure" or "Close task" in the external Brain chat. Approval given only in the external Brain chat does not authorize the Hands to close; in manual courier mode the same standalone literal must also appear in the Hands chat outside the closure XML, pasted directly above the closure XML.
+   - After explicit Manager approval in the external Brain chat, the Senior Programmer emits closure XML and instructs the Manager to paste standalone `Approved for closure` (or `Close task`) directly above the closure XML in the Hands chat.
+   - Closure XML Step 1 records the external Brain's `QA_PASSED` and `PO_REVIEW_PENDING` verdicts, plus the approval timestamp, in the task Execution Log. The Hands must not halt solely because those verdicts were absent from the task file before the XML arrived.
+   - Closure XML checks the downstream repository `AGENTS.md` and `docs/conventions.md` for a full-suite closure test gate and runs any required gate to exit code 0 before move and commit. Scoped QA tests do not replace a required full-suite closure gate.
+   - After the Hands verifies the standalone Hands-chat literal outside the closure XML, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
    - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
diff --git a/system-prompt.md b/system-prompt.md
index 3e5bed0..55e9c8f 100644
--- a/system-prompt.md
+++ b/system-prompt.md
@@ -1,4 +1,4 @@
-<system_version>9.104.0</system_version>
+<system_version>9.104.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
diff --git a/tests/DECISIONS.md b/tests/DECISIONS.md
index 8fd350a..aad5880 100644
--- a/tests/DECISIONS.md
+++ b/tests/DECISIONS.md
@@ -68,3 +68,12 @@
 - **Rollback:** Restore the prior positive contract tests and version pins, drop the phantom tokens, and restore the deleted doc.

 <!-- provenance: tasks/in-progress/464-drop-openchamber-and-purge-openui.md -->
+
+## [2026-12-24] ADR-010: Pin the split review-approval relay and manual Step 8 closure contract
+
+- **Context:** The prompt-sync suite split the executor on `### Review-approval relay (manual mode)`. That heading labeled an automatic `brain_turn` relay as manual, so a rename without a new pin would let the courier deadlock return unnoticed.
+- **Decision:** Retarget the existing envelope test to the automatic heading. Add prompt-sync tests that require the courier heading, resolved-mode wording, an outside-XML Hands-chat literal, relayed verdict logging, a full-suite gate that passes with exit code 0 before move, Capability Preflight and Manual Mode Protocol alignment, and manual Step 8 wording that emits closure XML after Brain-chat approval without requiring the Hands-chat literal first. Automatic Step 8 must stay free of manual courier paste rules, and the manual Code Reviewer persona must keep the Hands-chat paste reminder.
+- **Consequences:** A regression that restores the old heading, the Hands-first Step 8 order, an in-XML literal, a scheduled-only suite gate, or a preflight contradiction fails `tests/test_prompt_sync.py`.
+- **Rollback:** Remove the new tests and restore the previous heading split and version pins.
+
+<!-- provenance: tasks/in-progress/500-manual-closure-po-review-relay.md -->
diff --git a/tests/test_prompt_sync.py b/tests/test_prompt_sync.py
index b8b30d9..8faf1de 100644
--- a/tests/test_prompt_sync.py
+++ b/tests/test_prompt_sync.py
@@ -53,7 +53,7 @@ def test_shipped_version_is_expected_minor_bump():
     shipped = re.search(
         r"<system_version>(.*?)</system_version>", _read(SHIPPED)
     ).group(1)
-    assert shipped == "9.104.0"
+    assert shipped == "9.104.1"


 def test_shipped_prompt_documents_context_path_line_ranges():
@@ -318,9 +318,9 @@ def test_executor_capability_preflight_matches_closure_answer_contract():
 def test_executor_review_relay_accepts_closure_answer_envelope():
     """Keep the operational review relay aligned with closure approval rules."""
     executor = _read(EXECUTOR)
-    review_relay = executor.split("### Review-approval relay (manual mode)", 1)[
+    review_relay = executor.split("### Review-approval relay (automatic mode)", 1)[
         1
-    ].split("### Autopilot mode", 1)[0]
+    ].split("### Review-approval & closure (manual courier mode)", 1)[0]

     assert (
         'Accept ONLY the exact standalone Manager answers "Approved for closure" or "Close task"'
@@ -348,6 +348,118 @@ def test_executor_review_relay_accepts_closure_answer_envelope():
     )


+def test_executor_review_relay_is_split_by_cognitive_mode():
+    """Manual courier closure must not reuse the automatic brain_turn relay."""
+    executor = _read(EXECUTOR)
+    assert "### Review-approval relay (manual mode)" not in executor
+    assert "### Review-approval relay (automatic mode)" in executor
+    assert "### Review-approval & closure (manual courier mode)" in executor
+
+
+def test_executor_automatic_review_relay_keeps_brain_turn_closure():
+    """Automatic mode keeps the question-tool relay and Senior Programmer closure XML."""
+    executor = _read(EXECUTOR)
+    automatic = executor.split("### Review-approval relay (automatic mode)", 1)[1].split(
+        "### Review-approval & closure (manual courier mode)", 1
+    )[0]
+    assert "via the question tool" in automatic
+    assert "call\n`brain_turn` once as Senior Programmer for the final closure XML" in automatic
+    assert "the log still records `PO_REVIEW_PENDING`" in automatic
+
+
+def test_executor_manual_courier_closure_allows_relayed_verdict_log():
+    """Manual courier closure enforces resolved mode, outside-XML literal, gate run, and ZAC."""
+    executor = _read(EXECUTOR)
+    manual = executor.split(
+        "### Review-approval & closure (manual courier mode)", 1
+    )[1].split("### Autopilot mode", 1)[0]
+    assert ".opencode/cognitive-mode.json` or `COGNITIVE_MODE` selects `manual`" not in manual
+    assert "resolved cognitive mode is `manual`" in manual
+    assert "`COGNITIVE_MODE` overrides `.opencode/cognitive-mode.json`" in manual
+    assert "default is `manual`" in manual
+    assert "Never call `brain_turn`" in manual
+    assert "do not halt solely because that file does not already record `PO_REVIEW_PENDING`" in manual
+    assert (
+        'standalone Manager "Approved for closure" or "Close task" literal'
+        in manual
+    )
+    assert "outside the fenced or XML closure block" in manual
+    assert 'Bare "approved" and blanket acknowledgements never count' in manual
+    assert "halt without modifying files or calling `custom_context_commit_and_clean_task`" in manual
+    assert "Closure XML Step 1" in manual
+    assert "`QA_PASSED`" in manual
+    assert "`PO_REVIEW_PENDING`" in manual
+    assert "approval timestamp" in manual
+    assert "the log still records `PO_REVIEW_PENDING`" not in manual
+    assert "AGENTS.md" in manual
+    assert "docs/conventions.md" in manual
+    assert "full-suite closure test gate" in manual
+    assert "passes with exit code 0 before moving" in manual
+    assert "custom_context_commit_and_clean_task" in manual
+    assert "Zero-Autonomous-Commit still forbids `git commit`" in manual
+
+
+def test_executor_preflight_and_manual_protocol_match_courier_closure():
+    """Capability Preflight and Manual Mode Protocol must not contradict courier closure."""
+    executor = _read(EXECUTOR)
+    preflight = executor.split("## Capability Preflight (session start)", 1)[1].split(
+        "## Subagent Delegation for Context Discovery", 1
+    )[0]
+    assert "manual mode relays it" not in preflight
+    assert "interactive automatic mode relays it" in preflight
+    courier_idx = preflight.index("In manual courier mode, closure approval")
+    unavail_idx = preflight.index("If question is UNAVAILABLE_REQUIRED")
+    assert courier_idx > unavail_idx
+
+    manual_proto = executor.split("[Code Reviewer], please perform the final review.", 1)[1].split(
+        "## Planning Gate", 1
+    )[0]
+    assert "Review-approval & closure (manual courier mode)" in manual_proto
+    assert "full-suite closure test gate" in manual_proto
+    assert "`**File:**`" in manual_proto
+
+
+def test_manual_step8_requires_hands_literal_verdict_log_and_closure_suite():
+    """Manual Step 8 must avoid Hands-first deadlock and require literal, verdicts, and suite gate."""
+    fragment = _read(REPO / "prompts" / "fragments" / "11-execution_workflow.md")
+    manual_prompt = _read(REPO / "system-prompt.manual.md")
+    for text in (fragment, manual_prompt):
+        scoped = text.split("<!--MODE:manual-->")[-1] if "<!--MODE:manual-->" in text else text
+        step8 = scoped.split(
+            "8. **Step 8: Final PO Acceptance & Atomic Commit (Manager + Hands)**", 1
+        )[1].split("9. **Step 9:", 1)[0]
+        assert "After that Hands-chat literal" not in step8
+        assert "After explicit Manager approval in the external Brain chat" in step8
+        assert "Approved for closure" in step8
+        assert "Close task" in step8
+        assert "Hands chat" in step8
+        assert "outside the closure XML" in step8
+        assert "Approval given only in the external Brain chat does not authorize the Hands to close" in step8
+        assert "`QA_PASSED`" in step8
+        assert "`PO_REVIEW_PENDING`" in step8
+        assert "AGENTS.md" in step8
+        assert "docs/conventions.md" in step8
+        assert "full-suite" in step8
+
+
+def test_automatic_step8_does_not_leak_manual_courier_rules():
+    """Automatic-mode Step 8 must stay free of manual courier paste instructions."""
+    shipped = _read(SHIPPED)
+    step8 = shipped.split(
+        "8. **Step 8: Final PO Acceptance & Atomic Commit", 1
+    )[1].split("9. **Step 9:", 1)[0]
+    assert "manual courier mode" not in step8
+    assert "external Brain chat" not in step8
+
+
+def test_manual_code_reviewer_requires_hands_chat_paste():
+    """Manual Code Reviewer must remind the Manager to paste the literal in Hands chat."""
+    fragment = _read(REPO / "prompts" / "fragments" / "personas" / "code-reviewer.md")
+    manual_prompt = _read(REPO / "system-prompt.manual.md")
+    for text in (fragment, manual_prompt):
+        assert "pasted in the Hands chat directly above the closure XML" in text
+
+
 def test_executor_contains_full_dto_mandate():
     """The full No-Manual-DTO mandate lives in the executor, not the prompt."""
     executor = _read(EXECUTOR)
@@ -379,9 +491,9 @@ def test_executor_contains_full_dto_mandate():
     )


-def test_shipped_prompt_version_is_9_104_0():
+def test_shipped_prompt_version_is_9_104_1():
     prompt = _read_shipped_prompt_for_approval_contract()
-    assert "9.104.0" in prompt
+    assert "9.104.1" in prompt


 def test_openui_and_openchamber_render_purged_from_prompts_and_executor():
@@ -736,7 +848,7 @@ def test_manual_prompt_courier_and_fenced_xml():
     """The manual artifact must be a courier, fenced-XML prompt with no
     automatic-only transport assumptions and no leaked MODE tags."""
     manual = _read(REPO / "system-prompt.manual.md")
-    assert "<system_version>9.104.0</system_version>" in manual
+    assert "<system_version>9.104.1</system_version>" in manual
     assert "<!--MODE:" not in manual
     assert "<!--/MODE:" not in manual
     assert "Executive Technical Output Contract" in manual
```
<!-- END_GIT_DIFF -->

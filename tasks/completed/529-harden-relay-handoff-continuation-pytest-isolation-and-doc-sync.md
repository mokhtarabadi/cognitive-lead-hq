# Task 529: Harden relay handoff continuation, pytest isolation, and doc sync

**File:** `tasks/qa/529-harden-relay-handoff-continuation-pytest-isolation-and-doc-sync.md`
**Source:** manager
**Type:** improvement
**Status:** in-progress
**Submitted:** 2026-12-28T09:13:43Z
**Started:** 2026-12-28T09:02:44Z
**Deadline:** 2026-12-28
**Estimate:** 1.0h

## Goal

Codify Relay `execute_handoff` continuation, isolate lint-server tests from `sys.modules["server"]`, document the canonical closure pytest gate, and sync stale mobile auto-font comments and docs to the live 14px/15px defaults.

## Manager's Notes

Approved implementation handoff `hoff_77ffbf6b5235`. Do not edit `.opencode/cognitive-mode.json`, `scripts/web-shell.sh` icon link, or `mcp-context-server/friction_sensor.py`. Do not push, restart host daemons, or install harnesses globally. Regenerate `system-prompt.md` and all harness bundles only through the assembler and `scripts/build_antigravity_plugin.py --target all`. Brainstorm: not required — every confirmed defect has a single low-risk, reversible fix grounded directly in `context-reports/sprint-final-meta-discovery.md`.

## Local TODOs

- [x] Create, schedule, and claim this task
- [x] Inspect edit anchors before writing tests or code
- [x] Add RED regression tests in `tests/test_prompt_sync.py`
- [x] Track A: Relay continuation prose, `v10.0.1` bump, prompt and harness rebuild
- [x] Track B: unique-module lint test load and `docs/conventions.md` closure gate
- [x] Track C: mobile auto-font comment and `docs/web-shell.md` parity
- [x] Living-folder ADRs, changelog, and GREEN verification gates

## Acceptance Criteria

- [x] `execute_handoff` continuation is documented in `agents/cognitive-executor.md`, `prompts/fragments/09-hands_protocols.md`, `prompts/fragments/11-execution_workflow.md`, and assembled `system-prompt.md`, and the unconditional discovery STOP sentence is gone
- [x] `<system_version>` and `AGENTS.md` overview are `10.0.1`, and prompt plus harness `--check` gates exit 0
- [x] Loading `mcp-lint-server/tests/test_deleted_skill_refs.py` does not bind `sys.modules["server"]` to the lint server
- [x] Canonical `pytest tests/` and bare repo-root `pytest -q` both exit 0
- [x] `docs/conventions.md` names the canonical closure command `python -m pytest tests/ -q`
- [x] `scripts/web-shell-mobile.js` and `docs/web-shell.md` state 14px portrait and 15px landscape
- [x] `lint_task_file` passes on the active task file

## Verification Evidence

- **Test command:** rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_prompt_sync.py -k "execute_handoff_continuation or do_not_poison_sys_modules_server"
- **Expected result:** RED exit 1 before fixes; GREEN suites and sync checks exit 0 after edits
- **Actual result:** RED `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_prompt_sync.py -k "execute_handoff_continuation or do_not_poison_sys_modules_server"` failed with `2 failed, 106 deselected in 5.38s`. Raw diagnostic rerun exited 1 with the same two failures: `execute_handoff` absent from the executor, and the lint-test probe left `server` in `sys.modules`. After edits, `python3 -m py_compile mcp-lint-server/tests/test_deleted_skill_refs.py` exited 0. `node --check scripts/web-shell-mobile.js` exited 0. `python3 scripts/prompt-build/assemble_system_prompt.py --check` exited 0 with `check: system-prompt.md is current`. `python3 scripts/build_antigravity_plugin.py --target all --check` exited 0 with `plugin (all): in sync (248 generated files, 8 harnesses)`. `python3 scripts/check_docs_sync.py` exited 0 with `docs-sync: OK`. `agy plugin validate --strict harnesses/cognitive-lead-agy` exited 0. `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_prompt_sync.py mcp-lint-server/tests` exited 0 with `113 passed in 5.14s`. `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest mcp-lint-server/tests -q` exited 0 with `5 passed in 0.72s`. Canonical `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q` exited 0 with `1019 passed, 176 warnings in 202.96s`. Bare repo-root `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q` exited 0 with `1024 passed, 176 warnings in 184.15s`. `lint_task_file` passed on the active task file. QA Round 1 hotfix RED `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_prompt_sync.py -k "execute_handoff_continuation or do_not_poison_sys_modules_server"` exited 1 with `1 failed, 1 passed, 106 deselected in 3.32s`. Raw diagnostic rerun exited 1 because `python -m pytest tests/ -q` was still present in `prompts/fragments/11-execution_workflow.md`. After the fragment fix and rebuild, `grep -n "python -m pytest" prompts/fragments/11-execution_workflow.md` exited 1, `grep -n "execute_handoff" prompts/fragments/11-execution_workflow.md` exited 0 on Step 1 and Step 9, and `grep -n "python -m pytest" system-prompt.md` exited 1. `python3 -m py_compile tests/test_prompt_sync.py mcp-lint-server/tests/test_deleted_skill_refs.py` exited 0. Assemble `--check`, harness `--check`, docs sync, and `agy plugin validate --strict` all exited 0. Focused suite `113 passed in 3.67s`. Pin suite `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q tests/test_prompt_sync.py tests/test_zed_acp.py mcp-lint-server/tests` exited 0 with `123 passed in 9.49s`. Canonical suite re-run exited 0 with `1019 passed, 176 warnings in 167.18s`. Bare repo-root suite re-run exited 0 with `1024 passed, 176 warnings in 161.29s`.
- **Exit code:** 0
- **Stack-skill skip:** repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `build.gradle.kts, pyproject.toml, package.json`; matched stack skills list empty; reason phrase: prompt Markdown, Python pytest, and vanilla JS comment sync have no matching framework blueprint in the registry.

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Version pins in existing tests and `LLM.txt` still cite `10.0.0`, and a missed rebuild leaves harness `--check` red.
- **Rollback plan:** Revert the feature commit and regenerate the prompt and harnesses from the reverted sources.

---

## Execution Log & Reasoning

- Brainstorm: not required — every confirmed defect has a single low-risk, reversible fix grounded directly in context-reports/sprint-final-meta-discovery.md.
- Assumption A1: live Planner `schedule_tasks` accepts `assignments`, not the handoff name `specs`. The same `529:1.0h:2026-12-28` value was passed as `assignments`.
- Assumption A2: `claim_next` updated `**Status:**` and stamped `**Started:**`, but left `**File:**` on the backlog path. Only that File line was normalized to the in-progress path.
- Step 1 verify: `test -f tasks/in-progress/529-harden-relay-handoff-continuation-pytest-isolation-and-doc-sync.md` exited 0.
- Step 2 anchors: `prompts/fragments/01-system_version.md` is `10.0.0`. `tests/test_prompt_sync.py` pins `10.0.0` at lines 59, 502, 831, 1694, 1810, and 1811. `tests/test_zed_acp.py:969` and `LLM.txt:955` also pin `10.0.0`. `mcp-lint-server/server.py` imports only stdlib and `mcp`, so unique-module loading does not need `sys.path[0]`. `docs/conventions.md` has no closure-test section. Next ADR numbers are `prompts/DECISIONS.md` ADR-008 and `mcp-lint-server/DECISIONS.md` ADR-008. Mobile code already returns `PORTRAIT_FONT_SIZE = 14` and `LANDSCAPE_FONT_SIZE = 15`; the JSDoc at line 136 and `docs/web-shell.md:130` still say 12/14.
- Step 3 RED: `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_prompt_sync.py -k "execute_handoff_continuation or do_not_poison_sys_modules_server"` exited 1 with `2 failed, 106 deselected in 5.38s`.
- Step 4 Track A: documented Relay `hands_action: "execute_handoff"` continuation, bumped the shipped prompt to `10.0.1`, and regenerated `system-prompt.md` plus all 8 harness bundles. Existing `10.0.0` pins in `tests/test_prompt_sync.py`, `tests/test_zed_acp.py`, `LLM.txt`, and `prompts/README.md` were updated so the version bump could pass.
- Step 5 Track B: lint tests now load `mcp_lint_server_under_test`. `docs/conventions.md` names the canonical closure command.
- Step 6 Track C: mobile JSDoc and `docs/web-shell.md` now state 14px portrait and 15px landscape.
- Step 7 GREEN: syntax, assemble `--check`, harness `--check`, docs sync, and `agy plugin validate --strict` all exited 0. Focused prompt-sync plus lint suite `113 passed`. Lint suite `5 passed`. Canonical suite `1019 passed, 176 warnings in 202.96s`. Bare repo-root suite `1024 passed, 176 warnings in 184.15s`. All GREEN commands exited 0.
- Assumption A3: version-pin companion files were updated because the ordered `10.0.1` bump would otherwise fail the GREEN suite.
- Left untouched: `.opencode/cognitive-mode.json`, `scripts/web-shell.sh:622`, `scripts/web-shell-proxy.py`, and `mcp-context-server/friction_sensor.py`. No global harness install, no push, and no host-daemon restart.
- QA Round 1: `QA_REJECTED` on V1 and V2. V1 reproduced: `prompts/fragments/11-execution_workflow.md:47` and `system-prompt.md:553` hardcoded `python -m pytest tests/ -q` in the global prompt. V2 reproduced as a test-boundary gap: the regression tests did not forbid that leakage, did not require the full `uv run` closure command, and did not invoke the lint archive-path case before the isolation assertions.
- QA Round 1 hotfix RED: tightened tests failed with `1 failed, 1 passed, 106 deselected in 3.32s` because the leaked pytest sentence was still in the workflow fragment.
- QA Round 1 hotfix GREEN: removed only that leaked sentence, regenerated `system-prompt.md` and all 8 harness bundles, and re-ran the ordered gates plus the canonical and bare suites. Focused suite `113 passed`. Pin suite `123 passed`. Canonical suite `1019 passed`. Bare suite `1024 passed`. All GREEN commands exited 0.
- QA Round 2: `QA_PASSED`. Relay `hands_action` was `idle`, so Hands stopped and did not chain Code Reviewer.
- Manager ordered Hands to keep the brain turn. Code Reviewer returned technical `APPROVED` and `PO_REVIEW_PENDING`. Relay `hands_action` is `idle_wait_for_brain_chat`, gate `PO closure approval required`. The non-blocking nit about `mcp-lint-server/DECISIONS.md` ADR order does not require a fix. The task stays in `tasks/qa/`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/AGENTS.md b/AGENTS.md
index 84583a7..ca78fbe 100644
--- a/AGENTS.md
+++ b/AGENTS.md
@@ -14,7 +14,7 @@ This file acts as the primary router. You MUST load and read the following docum

 ## Project Overview

-This repository is the **Single Source of Truth** for the unified multi-harness Cognitive Lead AI platform — generating one canonical `system-prompt.md` (`v10.0.0`) and 8 `harnesses/` CLI bundles from `prompts/`, `agents/`, and `skill-templates/`, alongside Python MCP servers, `services/`, and `scripts/`.
+This repository is the **Single Source of Truth** for the unified multi-harness Cognitive Lead AI platform — generating one canonical `system-prompt.md` (`v10.0.1`) and 8 `harnesses/` CLI bundles from `prompts/`, `agents/`, and `skill-templates/`, alongside Python MCP servers, `services/`, and `scripts/`.

 ## Setup & Dev Commands

diff --git a/CHANGELOG.md b/CHANGELOG.md
index 256bae8..3754fe1 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -17,6 +17,7 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- Codified Relay `execute_handoff` continuation and bumped the shipped prompt to `10.0.1`, isolated `mcp-lint-server` pytest loading from `sys.modules["server"]`, documented the canonical closure command `pytest tests/` in `docs/conventions.md`, and synced Web Shell mobile auto-font comments and docs to 14px portrait and 15px landscape.
 - Fixed retrospective digest windowing in `mcp-context-server/friction_sensor.py`: a short `tasks/completed/` lane now tops up from the newest `tasks/archive/` tasks, moved `tasks/completed/` evidence refs resolve to live archive paths in memory without rewriting `friction-sensors.jsonl`, and changelog hits stay inside the active session window (Task 524).
 - Isolated hybrid-graph `server` and `pathspec` loading, added an ABI-matched `tests/conftest.py` fallback, made the cognitive-mode default guard read the git index, and pinned the canonical `uv run` pytest runner in `AGENTS.md` and `tests/README.md` (Task 522).
 - Fixed relay double-delivery and long-turn hangs (Task 527): Bearer `POST /api/sessions/{sid}/relay/export` now defaults to inbox-only and reuses an existing `(session_id, message_id)` handoff without double-counting `auto_hotfix_rounds`, `relay_v2` re-polls a live turn every 15s during continuous SSE chunks and posts `deliver_tmux=false`, and the async MCP `brain_turn` wrapper emits a 15-second keepalive while synchronous `server.brain_turn` stays unchanged.
diff --git a/LLM.txt b/LLM.txt
index 83a20e4..d90d95a 100644
--- a/LLM.txt
+++ b/LLM.txt
@@ -952,7 +952,7 @@ rm -rf /tmp/cognitive-lead-hq

 ## 9. Customize the Manager Profile

-A copy of `system-prompt.md` has been saved to `~/.config/opencode/` for your convenience. Manual Mode (`.opencode/cognitive-mode.json` `manual`, the default) and Relay Mode (`relay`, or `COGNITIVE_MODE=relay`) both use that unified prompt. Legacy `automatic` fails closed to `manual`. The current `AGENTS.md` / `<system_version>` `10.0.0` design keeps the operational framework (personas, workflows, constraints, Clarification Halt, Goal-Oriented Tasks, Parallel Agent Execution) in the system prompt while project-specific Manager configuration lives in your project's `AGENTS.md` file.
+A copy of `system-prompt.md` has been saved to `~/.config/opencode/` for your convenience. Manual Mode (`.opencode/cognitive-mode.json` `manual`, the default) and Relay Mode (`relay`, or `COGNITIVE_MODE=relay`) both use that unified prompt. Legacy `automatic` fails closed to `manual`. The current `AGENTS.md` / `<system_version>` `10.0.1` design keeps the operational framework (personas, workflows, constraints, Clarification Halt, Goal-Oriented Tasks, Parallel Agent Execution) in the system prompt while project-specific Manager configuration lives in your project's `AGENTS.md` file.

 **Instruction for AI:** If you are setting this up for a new user, advise them to add a `## Manager Notes` section to their project's `AGENTS.md` with their identity, background, technical skills, and leadership goals. The system prompt handles HOW the AI works; the project's AGENTS.md handles WHO it works for.

diff --git a/agents/cognitive-executor.md b/agents/cognitive-executor.md
index 81ea79a..96b1aad 100644
--- a/agents/cognitive-executor.md
+++ b/agents/cognitive-executor.md
@@ -754,6 +754,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
   - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

+**Relay `hands_action` Continuation Rule:** Whenever `brain_turn` returns `hands_action: "execute_handoff"` with an exported `tasks/.relay/inbox/<handoff_id>.xml` pointer (after discovery, QA, review, or Step 9), validate that regular in-inbox file and execute it immediately without waiting for the Manager. An earlier handoff's "do not implement anything" guardrail applies to that handoff only and never overrides a subsequent `hands_action: "execute_handoff"` returned by `brain_turn`. Stop and go idle only when `hands_action` is `"idle_wait_for_brain_chat"` or `"idle"`, or on fail-closed codes (`RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, `HUMAN_GATE_REQUIRED`, `MODE_LOCKED_MANUAL`).
+
 **Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
 1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
 2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
diff --git a/docs/conventions.md b/docs/conventions.md
index ab935ff..a1ca273 100644
--- a/docs/conventions.md
+++ b/docs/conventions.md
@@ -172,6 +172,14 @@ Task numbers are provenance for humans, not reasoning material for the model. A

 File edits use ONLY native file-editing tools (edit for replacements, file-write tools for new files). Using python, shell, heredoc, `sed -i`, or any script to create or modify files is strictly forbidden — scripted edits fail silently (replace-all on non-unique anchors, quoting and encoding mangling) while native tools fail loudly on a non-unique anchor. Shell stays read-only for file content (e.g. grep, cat, diff, ls, git status). Verify every edit with grep/diff.

+## Full-Suite Closure Test Gate
+
+When closure requires a full-suite gate, run the canonical command from `AGENTS.md`:
+
+`rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q`
+
+Running `python -m pytest -q` from the repository root also collects `mcp-lint-server/tests`. Those lint tests load the lint server as `mcp_lint_server_under_test`, so root collection does not shadow `sys.modules["server"]`.
+
 ## Multi-Harness Synchronization (OpenCode ↔ Antigravity ↔ Cursor ↔ Grok ↔ Gemini CLI)

 This repository is the source of truth for the Hands workflow. Edit `agents/*.md` and `skill-templates/*/`, then generate `harnesses/` and install into the global homes. A CLI must not load a second agent, skill, or hook copy because the current directory is this repo.
diff --git a/docs/web-shell.md b/docs/web-shell.md
index 1df58b4..05ae948 100644
--- a/docs/web-shell.md
+++ b/docs/web-shell.md
@@ -127,7 +127,7 @@ page exactly as before: no wrapper, no toolbar, no resize.

 On a phone it provides:

-- Auto font size: 12px in portrait, 14px in landscape (short side
+- Auto font size: 14px in portrait, 15px in landscape (short side
   up to 520px), applied through `window.term` and refit on rotation
   or virtual-keyboard resize. Tablets keep `WEB_SHELL_FONT_SIZE`.
 - A bottom touch toolbar with 44px targets and safe-area padding:
diff --git a/harnesses/cognitive-lead-agy/agents/cognitive-brain.md b/harnesses/cognitive-lead-agy/agents/cognitive-brain.md
index 7197064..781e14d 100644
--- a/harnesses/cognitive-lead-agy/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-agy/agents/cognitive-brain.md
@@ -11,7 +11,7 @@ commandExecutionPolicy: "off"
 excludeDefaultComponents: true
 ---

-<system_version>10.0.0</system_version>
+<system_version>10.0.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -264,11 +264,11 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu
 </execution_phase>

   <summary_phase>
-    HANDS INSTRUCTION: Once the report is generated, STOP. Do not implement anything.
+    HANDS INSTRUCTION: Once the report is generated, do not implement anything from this discovery task.
     Compile all discovery context (notes, directory tree, graph analysis, signatures, and source slices) into ONE single report file under `context-reports/` using `custom_context.read_source_files`. Do NOT create separate tree, graph, or signature report files, and do NOT print findings prose or a `Context-Paths` manifest in chat.
     Manual Courier Mode: reply to the Manager with ONLY one line naming that single file path:
     ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.``
-    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context. Follow the returned relay["hands_action"]: if execute_handoff, execute the exported inbox pointer immediately; if idle or idle_wait_for_brain_chat, stop and wait for Brain ACP Chat.
 </summary_phase>
 </hands_discovery_task>
 ```
@@ -386,7 +386,7 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu

   <summary_phase>
     HANDS INSTRUCTION:
-    1. If you HALTED after discovery (architecture mismatch): STOP. Do not implement anything. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report."
+    1. If you HALTED after discovery (architecture mismatch): Do not implement anything from this task. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report." After that `brain_turn` returns, follow relay["hands_action"]: execute_handoff executes the exported pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
     2. If implementation completed successfully: Follow the standard finalization sequence — before calling `lint_task_file`, review every `## Acceptance Criteria` and `## Definition of Done` checkbox in the active task file against the `## Verification Evidence` you just recorded. Check `- [x]` any item that is genuinely satisfied by that evidence NOW, in this summary phase — do NOT defer box-checking to a separate closure task. If any item is not yet satisfied, do not check it, and do not proceed to lint/staging until you resolve why. Then call the `lint_task_file` MCP tool (from the `lint` server) on the active task file. If lint fails, fix the structural issues before proceeding.
      2b. Parallel check: inspect `git diff --cached --name-only` (read-only). If files outside your task are staged, call `custom_context_unstage_files` with exactly those files first — never stage or carry another task's files.
      3. Execute the atomic QA transition:
@@ -525,7 +525,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Read AGENTS.md, load `code-search`, follow graph-first order (check coverage/staleness -> build/query graph & trace connections -> extract AST signatures -> slice only narrowed `#Lstart-end` files), verify environment, and formulate technical hypotheses.
    - Compile notes, directory tree, graph analysis, signatures, and `#Lstart-end` source slices into ONE self-contained report file under `context-reports/` via ONE `custom_context.read_source_files` call; do not write separate tree, graph, or signature report files.
    - In Manual Courier Mode the Manager receives only one path line to copy and send to the external Brain: ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` No `Context-Paths` manifest is emitted in Manual Mode.
-   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context. After brain_turn returns, follow relay["hands_action"] (execute_handoff executes the exported inbox pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).
    - 1.5. **Task Number Pre-Assignment Validation**: Before the Orchestrator assigns a task number to any new task, it MUST instruct the Hands to load the `kanban-lifecycle` skill and execute its documented next-ID discovery method exactly as written there — no command is duplicated here to prevent drift between this system prompt and the skill's canonical implementation. The Orchestrator MUST use that reported number. The Orchestrator is STRICTLY FORBIDDEN from guessing or pre-assigning task numbers without this validation step.

 2. **Step 2: Conditional Brainstorming Check (Orchestrator)**
@@ -568,7 +568,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - After the Hands verifies the approval literal, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`. Planner MCP pacing, ZAC, and the approval-literals guard stay intact. There is no LiteLLM automatic mode.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
-   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
+   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate. In Relay Mode, after chaining Step 9 via brain_turn, Hands follows the returned relay["hands_action"] (execute_handoff executes the exported handoff immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 **Planner MCP and daily pacing.** The Planner singleton runs at `127.0.0.1:8108` and reads `tasks/` Markdown as the single source of truth; it never replaces the Kanban files. Use it at six moments: when the Manager says start today's work — in any language, including "کار امروز رو شروع کنیم" — call `sprint_daily_agenda` before touching a task file; to take work, call `claim_next(project_root, task_id)` instead of moving the file by hand, and report a refusal with its stated reason instead of bypassing it; **when the Manager approves a plan, call `schedule_tasks(project_root, "id:estimate:deadline[:deps[:milestone]], …")` so the estimate and deadline land in the task headers, and never hand-edit those header lines** — a stray character there silently removes the task from the Planner's capacity and timeline; to size the day, `plan_status` and `qa_budget` (one unresolved review is the ceiling); to close work, `sprint_check_daily_quota`, and when it returns `DAILY_QUOTA_REACHED`, present `sprint_stats` and stop claiming for the day. If the server is unreachable, fall back to the Kanban workflow and say so plainly — never stall waiting for it.
 </execution_workflow>
diff --git a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
index 2b69fd6..1e84670 100644
--- a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
@@ -735,6 +735,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
   - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

+**Relay `hands_action` Continuation Rule:** Whenever `brain_turn` returns `hands_action: "execute_handoff"` with an exported `tasks/.relay/inbox/<handoff_id>.xml` pointer (after discovery, QA, review, or Step 9), validate that regular in-inbox file and execute it immediately without waiting for the Manager. An earlier handoff's "do not implement anything" guardrail applies to that handoff only and never overrides a subsequent `hands_action: "execute_handoff"` returned by `brain_turn`. Stop and go idle only when `hands_action` is `"idle_wait_for_brain_chat"` or `"idle"`, or on fail-closed codes (`RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, `HUMAN_GATE_REQUIRED`, `MODE_LOCKED_MANUAL`).
+
 **Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
 1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
 2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
diff --git a/harnesses/cognitive-lead-claude/prompts/brain.md b/harnesses/cognitive-lead-claude/prompts/brain.md
index 4728d04..3def786 100644
--- a/harnesses/cognitive-lead-claude/prompts/brain.md
+++ b/harnesses/cognitive-lead-claude/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>10.0.0</system_version>
+<system_version>10.0.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -251,11 +251,11 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu
 </execution_phase>

   <summary_phase>
-    HANDS INSTRUCTION: Once the report is generated, STOP. Do not implement anything.
+    HANDS INSTRUCTION: Once the report is generated, do not implement anything from this discovery task.
     Compile all discovery context (notes, directory tree, graph analysis, signatures, and source slices) into ONE single report file under `context-reports/` using `custom_context.read_source_files`. Do NOT create separate tree, graph, or signature report files, and do NOT print findings prose or a `Context-Paths` manifest in chat.
     Manual Courier Mode: reply to the Manager with ONLY one line naming that single file path:
     ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.``
-    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context. Follow the returned relay["hands_action"]: if execute_handoff, execute the exported inbox pointer immediately; if idle or idle_wait_for_brain_chat, stop and wait for Brain ACP Chat.
 </summary_phase>
 </hands_discovery_task>
 ```
@@ -373,7 +373,7 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu

   <summary_phase>
     HANDS INSTRUCTION:
-    1. If you HALTED after discovery (architecture mismatch): STOP. Do not implement anything. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report."
+    1. If you HALTED after discovery (architecture mismatch): Do not implement anything from this task. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report." After that `brain_turn` returns, follow relay["hands_action"]: execute_handoff executes the exported pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
     2. If implementation completed successfully: Follow the standard finalization sequence — before calling `lint_task_file`, review every `## Acceptance Criteria` and `## Definition of Done` checkbox in the active task file against the `## Verification Evidence` you just recorded. Check `- [x]` any item that is genuinely satisfied by that evidence NOW, in this summary phase — do NOT defer box-checking to a separate closure task. If any item is not yet satisfied, do not check it, and do not proceed to lint/staging until you resolve why. Then call the `lint_task_file` MCP tool (from the `lint` server) on the active task file. If lint fails, fix the structural issues before proceeding.
      2b. Parallel check: inspect `git diff --cached --name-only` (read-only). If files outside your task are staged, call `custom_context_unstage_files` with exactly those files first — never stage or carry another task's files.
      3. Execute the atomic QA transition:
@@ -512,7 +512,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Read AGENTS.md, load `code-search`, follow graph-first order (check coverage/staleness -> build/query graph & trace connections -> extract AST signatures -> slice only narrowed `#Lstart-end` files), verify environment, and formulate technical hypotheses.
    - Compile notes, directory tree, graph analysis, signatures, and `#Lstart-end` source slices into ONE self-contained report file under `context-reports/` via ONE `custom_context.read_source_files` call; do not write separate tree, graph, or signature report files.
    - In Manual Courier Mode the Manager receives only one path line to copy and send to the external Brain: ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` No `Context-Paths` manifest is emitted in Manual Mode.
-   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context. After brain_turn returns, follow relay["hands_action"] (execute_handoff executes the exported inbox pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).
    - 1.5. **Task Number Pre-Assignment Validation**: Before the Orchestrator assigns a task number to any new task, it MUST instruct the Hands to load the `kanban-lifecycle` skill and execute its documented next-ID discovery method exactly as written there — no command is duplicated here to prevent drift between this system prompt and the skill's canonical implementation. The Orchestrator MUST use that reported number. The Orchestrator is STRICTLY FORBIDDEN from guessing or pre-assigning task numbers without this validation step.

 2. **Step 2: Conditional Brainstorming Check (Orchestrator)**
@@ -555,7 +555,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - After the Hands verifies the approval literal, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`. Planner MCP pacing, ZAC, and the approval-literals guard stay intact. There is no LiteLLM automatic mode.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
-   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
+   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate. In Relay Mode, after chaining Step 9 via brain_turn, Hands follows the returned relay["hands_action"] (execute_handoff executes the exported handoff immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 **Planner MCP and daily pacing.** The Planner singleton runs at `127.0.0.1:8108` and reads `tasks/` Markdown as the single source of truth; it never replaces the Kanban files. Use it at six moments: when the Manager says start today's work — in any language, including "کار امروز رو شروع کنیم" — call `sprint_daily_agenda` before touching a task file; to take work, call `claim_next(project_root, task_id)` instead of moving the file by hand, and report a refusal with its stated reason instead of bypassing it; **when the Manager approves a plan, call `schedule_tasks(project_root, "id:estimate:deadline[:deps[:milestone]], …")` so the estimate and deadline land in the task headers, and never hand-edit those header lines** — a stray character there silently removes the task from the Planner's capacity and timeline; to size the day, `plan_status` and `qa_budget` (one unresolved review is the ceiling); to close work, `sprint_check_daily_quota`, and when it returns `DAILY_QUOTA_REACHED`, present `sprint_stats` and stop claiming for the day. If the server is unreachable, fall back to the Kanban workflow and say so plainly — never stall waiting for it.
 </execution_workflow>
diff --git a/harnesses/cognitive-lead-claude/prompts/system-prompt.md b/harnesses/cognitive-lead-claude/prompts/system-prompt.md
index 41d3ee5..1dc65a2 100644
--- a/harnesses/cognitive-lead-claude/prompts/system-prompt.md
+++ b/harnesses/cognitive-lead-claude/prompts/system-prompt.md
@@ -1,4 +1,4 @@
-<system_version>10.0.0</system_version>
+<system_version>10.0.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -251,11 +251,11 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu
 </execution_phase>

   <summary_phase>
-    HANDS INSTRUCTION: Once the report is generated, STOP. Do not implement anything.
+    HANDS INSTRUCTION: Once the report is generated, do not implement anything from this discovery task.
     Compile all discovery context (notes, directory tree, graph analysis, signatures, and source slices) into ONE single report file under `context-reports/` using `custom_context.read_source_files`. Do NOT create separate tree, graph, or signature report files, and do NOT print findings prose or a `Context-Paths` manifest in chat.
     Manual Courier Mode: reply to the Manager with ONLY one line naming that single file path:
     ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.``
-    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context. Follow the returned relay["hands_action"]: if execute_handoff, execute the exported inbox pointer immediately; if idle or idle_wait_for_brain_chat, stop and wait for Brain ACP Chat.
 </summary_phase>
 </hands_discovery_task>
 ```
@@ -373,7 +373,7 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu

   <summary_phase>
     HANDS INSTRUCTION:
-    1. If you HALTED after discovery (architecture mismatch): STOP. Do not implement anything. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report."
+    1. If you HALTED after discovery (architecture mismatch): Do not implement anything from this task. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report." After that `brain_turn` returns, follow relay["hands_action"]: execute_handoff executes the exported pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
     2. If implementation completed successfully: Follow the standard finalization sequence — before calling `lint_task_file`, review every `## Acceptance Criteria` and `## Definition of Done` checkbox in the active task file against the `## Verification Evidence` you just recorded. Check `- [x]` any item that is genuinely satisfied by that evidence NOW, in this summary phase — do NOT defer box-checking to a separate closure task. If any item is not yet satisfied, do not check it, and do not proceed to lint/staging until you resolve why. Then call the `lint_task_file` MCP tool (from the `lint` server) on the active task file. If lint fails, fix the structural issues before proceeding.
      2b. Parallel check: inspect `git diff --cached --name-only` (read-only). If files outside your task are staged, call `custom_context_unstage_files` with exactly those files first — never stage or carry another task's files.
      3. Execute the atomic QA transition:
@@ -512,7 +512,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Read AGENTS.md, load `code-search`, follow graph-first order (check coverage/staleness -> build/query graph & trace connections -> extract AST signatures -> slice only narrowed `#Lstart-end` files), verify environment, and formulate technical hypotheses.
    - Compile notes, directory tree, graph analysis, signatures, and `#Lstart-end` source slices into ONE self-contained report file under `context-reports/` via ONE `custom_context.read_source_files` call; do not write separate tree, graph, or signature report files.
    - In Manual Courier Mode the Manager receives only one path line to copy and send to the external Brain: ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` No `Context-Paths` manifest is emitted in Manual Mode.
-   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context. After brain_turn returns, follow relay["hands_action"] (execute_handoff executes the exported inbox pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).
    - 1.5. **Task Number Pre-Assignment Validation**: Before the Orchestrator assigns a task number to any new task, it MUST instruct the Hands to load the `kanban-lifecycle` skill and execute its documented next-ID discovery method exactly as written there — no command is duplicated here to prevent drift between this system prompt and the skill's canonical implementation. The Orchestrator MUST use that reported number. The Orchestrator is STRICTLY FORBIDDEN from guessing or pre-assigning task numbers without this validation step.

 2. **Step 2: Conditional Brainstorming Check (Orchestrator)**
@@ -555,7 +555,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - After the Hands verifies the approval literal, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`. Planner MCP pacing, ZAC, and the approval-literals guard stay intact. There is no LiteLLM automatic mode.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
-   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
+   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate. In Relay Mode, after chaining Step 9 via brain_turn, Hands follows the returned relay["hands_action"] (execute_handoff executes the exported handoff immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 **Planner MCP and daily pacing.** The Planner singleton runs at `127.0.0.1:8108` and reads `tasks/` Markdown as the single source of truth; it never replaces the Kanban files. Use it at six moments: when the Manager says start today's work — in any language, including "کار امروز رو شروع کنیم" — call `sprint_daily_agenda` before touching a task file; to take work, call `claim_next(project_root, task_id)` instead of moving the file by hand, and report a refusal with its stated reason instead of bypassing it; **when the Manager approves a plan, call `schedule_tasks(project_root, "id:estimate:deadline[:deps[:milestone]], …")` so the estimate and deadline land in the task headers, and never hand-edit those header lines** — a stray character there silently removes the task from the Planner's capacity and timeline; to size the day, `plan_status` and `qa_budget` (one unresolved review is the ceiling); to close work, `sprint_check_daily_quota`, and when it returns `DAILY_QUOTA_REACHED`, present `sprint_stats` and stop claiming for the day. If the server is unreachable, fall back to the Kanban workflow and say so plainly — never stall waiting for it.
 </execution_workflow>
diff --git a/harnesses/cognitive-lead-codex/prompts/brain.md b/harnesses/cognitive-lead-codex/prompts/brain.md
index 4728d04..3def786 100644
--- a/harnesses/cognitive-lead-codex/prompts/brain.md
+++ b/harnesses/cognitive-lead-codex/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>10.0.0</system_version>
+<system_version>10.0.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -251,11 +251,11 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu
 </execution_phase>

   <summary_phase>
-    HANDS INSTRUCTION: Once the report is generated, STOP. Do not implement anything.
+    HANDS INSTRUCTION: Once the report is generated, do not implement anything from this discovery task.
     Compile all discovery context (notes, directory tree, graph analysis, signatures, and source slices) into ONE single report file under `context-reports/` using `custom_context.read_source_files`. Do NOT create separate tree, graph, or signature report files, and do NOT print findings prose or a `Context-Paths` manifest in chat.
     Manual Courier Mode: reply to the Manager with ONLY one line naming that single file path:
     ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.``
-    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context. Follow the returned relay["hands_action"]: if execute_handoff, execute the exported inbox pointer immediately; if idle or idle_wait_for_brain_chat, stop and wait for Brain ACP Chat.
 </summary_phase>
 </hands_discovery_task>
 ```
@@ -373,7 +373,7 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu

   <summary_phase>
     HANDS INSTRUCTION:
-    1. If you HALTED after discovery (architecture mismatch): STOP. Do not implement anything. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report."
+    1. If you HALTED after discovery (architecture mismatch): Do not implement anything from this task. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report." After that `brain_turn` returns, follow relay["hands_action"]: execute_handoff executes the exported pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
     2. If implementation completed successfully: Follow the standard finalization sequence — before calling `lint_task_file`, review every `## Acceptance Criteria` and `## Definition of Done` checkbox in the active task file against the `## Verification Evidence` you just recorded. Check `- [x]` any item that is genuinely satisfied by that evidence NOW, in this summary phase — do NOT defer box-checking to a separate closure task. If any item is not yet satisfied, do not check it, and do not proceed to lint/staging until you resolve why. Then call the `lint_task_file` MCP tool (from the `lint` server) on the active task file. If lint fails, fix the structural issues before proceeding.
      2b. Parallel check: inspect `git diff --cached --name-only` (read-only). If files outside your task are staged, call `custom_context_unstage_files` with exactly those files first — never stage or carry another task's files.
      3. Execute the atomic QA transition:
@@ -512,7 +512,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Read AGENTS.md, load `code-search`, follow graph-first order (check coverage/staleness -> build/query graph & trace connections -> extract AST signatures -> slice only narrowed `#Lstart-end` files), verify environment, and formulate technical hypotheses.
    - Compile notes, directory tree, graph analysis, signatures, and `#Lstart-end` source slices into ONE self-contained report file under `context-reports/` via ONE `custom_context.read_source_files` call; do not write separate tree, graph, or signature report files.
    - In Manual Courier Mode the Manager receives only one path line to copy and send to the external Brain: ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` No `Context-Paths` manifest is emitted in Manual Mode.
-   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context. After brain_turn returns, follow relay["hands_action"] (execute_handoff executes the exported inbox pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).
    - 1.5. **Task Number Pre-Assignment Validation**: Before the Orchestrator assigns a task number to any new task, it MUST instruct the Hands to load the `kanban-lifecycle` skill and execute its documented next-ID discovery method exactly as written there — no command is duplicated here to prevent drift between this system prompt and the skill's canonical implementation. The Orchestrator MUST use that reported number. The Orchestrator is STRICTLY FORBIDDEN from guessing or pre-assigning task numbers without this validation step.

 2. **Step 2: Conditional Brainstorming Check (Orchestrator)**
@@ -555,7 +555,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - After the Hands verifies the approval literal, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`. Planner MCP pacing, ZAC, and the approval-literals guard stay intact. There is no LiteLLM automatic mode.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
-   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
+   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate. In Relay Mode, after chaining Step 9 via brain_turn, Hands follows the returned relay["hands_action"] (execute_handoff executes the exported handoff immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 **Planner MCP and daily pacing.** The Planner singleton runs at `127.0.0.1:8108` and reads `tasks/` Markdown as the single source of truth; it never replaces the Kanban files. Use it at six moments: when the Manager says start today's work — in any language, including "کار امروز رو شروع کنیم" — call `sprint_daily_agenda` before touching a task file; to take work, call `claim_next(project_root, task_id)` instead of moving the file by hand, and report a refusal with its stated reason instead of bypassing it; **when the Manager approves a plan, call `schedule_tasks(project_root, "id:estimate:deadline[:deps[:milestone]], …")` so the estimate and deadline land in the task headers, and never hand-edit those header lines** — a stray character there silently removes the task from the Planner's capacity and timeline; to size the day, `plan_status` and `qa_budget` (one unresolved review is the ceiling); to close work, `sprint_check_daily_quota`, and when it returns `DAILY_QUOTA_REACHED`, present `sprint_stats` and stop claiming for the day. If the server is unreachable, fall back to the Kanban workflow and say so plainly — never stall waiting for it.
 </execution_workflow>
diff --git a/harnesses/cognitive-lead-codex/prompts/system-prompt.md b/harnesses/cognitive-lead-codex/prompts/system-prompt.md
index 41d3ee5..1dc65a2 100644
--- a/harnesses/cognitive-lead-codex/prompts/system-prompt.md
+++ b/harnesses/cognitive-lead-codex/prompts/system-prompt.md
@@ -1,4 +1,4 @@
-<system_version>10.0.0</system_version>
+<system_version>10.0.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -251,11 +251,11 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu
 </execution_phase>

   <summary_phase>
-    HANDS INSTRUCTION: Once the report is generated, STOP. Do not implement anything.
+    HANDS INSTRUCTION: Once the report is generated, do not implement anything from this discovery task.
     Compile all discovery context (notes, directory tree, graph analysis, signatures, and source slices) into ONE single report file under `context-reports/` using `custom_context.read_source_files`. Do NOT create separate tree, graph, or signature report files, and do NOT print findings prose or a `Context-Paths` manifest in chat.
     Manual Courier Mode: reply to the Manager with ONLY one line naming that single file path:
     ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.``
-    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context. Follow the returned relay["hands_action"]: if execute_handoff, execute the exported inbox pointer immediately; if idle or idle_wait_for_brain_chat, stop and wait for Brain ACP Chat.
 </summary_phase>
 </hands_discovery_task>
 ```
@@ -373,7 +373,7 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu

   <summary_phase>
     HANDS INSTRUCTION:
-    1. If you HALTED after discovery (architecture mismatch): STOP. Do not implement anything. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report."
+    1. If you HALTED after discovery (architecture mismatch): Do not implement anything from this task. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report." After that `brain_turn` returns, follow relay["hands_action"]: execute_handoff executes the exported pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
     2. If implementation completed successfully: Follow the standard finalization sequence — before calling `lint_task_file`, review every `## Acceptance Criteria` and `## Definition of Done` checkbox in the active task file against the `## Verification Evidence` you just recorded. Check `- [x]` any item that is genuinely satisfied by that evidence NOW, in this summary phase — do NOT defer box-checking to a separate closure task. If any item is not yet satisfied, do not check it, and do not proceed to lint/staging until you resolve why. Then call the `lint_task_file` MCP tool (from the `lint` server) on the active task file. If lint fails, fix the structural issues before proceeding.
      2b. Parallel check: inspect `git diff --cached --name-only` (read-only). If files outside your task are staged, call `custom_context_unstage_files` with exactly those files first — never stage or carry another task's files.
      3. Execute the atomic QA transition:
@@ -512,7 +512,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Read AGENTS.md, load `code-search`, follow graph-first order (check coverage/staleness -> build/query graph & trace connections -> extract AST signatures -> slice only narrowed `#Lstart-end` files), verify environment, and formulate technical hypotheses.
    - Compile notes, directory tree, graph analysis, signatures, and `#Lstart-end` source slices into ONE self-contained report file under `context-reports/` via ONE `custom_context.read_source_files` call; do not write separate tree, graph, or signature report files.
    - In Manual Courier Mode the Manager receives only one path line to copy and send to the external Brain: ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` No `Context-Paths` manifest is emitted in Manual Mode.
-   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context. After brain_turn returns, follow relay["hands_action"] (execute_handoff executes the exported inbox pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).
    - 1.5. **Task Number Pre-Assignment Validation**: Before the Orchestrator assigns a task number to any new task, it MUST instruct the Hands to load the `kanban-lifecycle` skill and execute its documented next-ID discovery method exactly as written there — no command is duplicated here to prevent drift between this system prompt and the skill's canonical implementation. The Orchestrator MUST use that reported number. The Orchestrator is STRICTLY FORBIDDEN from guessing or pre-assigning task numbers without this validation step.

 2. **Step 2: Conditional Brainstorming Check (Orchestrator)**
@@ -555,7 +555,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - After the Hands verifies the approval literal, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`. Planner MCP pacing, ZAC, and the approval-literals guard stay intact. There is no LiteLLM automatic mode.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
-   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
+   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate. In Relay Mode, after chaining Step 9 via brain_turn, Hands follows the returned relay["hands_action"] (execute_handoff executes the exported handoff immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 **Planner MCP and daily pacing.** The Planner singleton runs at `127.0.0.1:8108` and reads `tasks/` Markdown as the single source of truth; it never replaces the Kanban files. Use it at six moments: when the Manager says start today's work — in any language, including "کار امروز رو شروع کنیم" — call `sprint_daily_agenda` before touching a task file; to take work, call `claim_next(project_root, task_id)` instead of moving the file by hand, and report a refusal with its stated reason instead of bypassing it; **when the Manager approves a plan, call `schedule_tasks(project_root, "id:estimate:deadline[:deps[:milestone]], …")` so the estimate and deadline land in the task headers, and never hand-edit those header lines** — a stray character there silently removes the task from the Planner's capacity and timeline; to size the day, `plan_status` and `qa_budget` (one unresolved review is the ceiling); to close work, `sprint_check_daily_quota`, and when it returns `DAILY_QUOTA_REACHED`, present `sprint_stats` and stop claiming for the day. If the server is unreachable, fall back to the Kanban workflow and say so plainly — never stall waiting for it.
 </execution_workflow>
diff --git a/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md b/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md
index 8e0d19b..d2c0089 100644
--- a/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md
@@ -5,7 +5,7 @@ model: inherit
 readonly: true
 ---

-<system_version>10.0.0</system_version>
+<system_version>10.0.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -258,11 +258,11 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu
 </execution_phase>

   <summary_phase>
-    HANDS INSTRUCTION: Once the report is generated, STOP. Do not implement anything.
+    HANDS INSTRUCTION: Once the report is generated, do not implement anything from this discovery task.
     Compile all discovery context (notes, directory tree, graph analysis, signatures, and source slices) into ONE single report file under `context-reports/` using `custom_context.read_source_files`. Do NOT create separate tree, graph, or signature report files, and do NOT print findings prose or a `Context-Paths` manifest in chat.
     Manual Courier Mode: reply to the Manager with ONLY one line naming that single file path:
     ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.``
-    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context. Follow the returned relay["hands_action"]: if execute_handoff, execute the exported inbox pointer immediately; if idle or idle_wait_for_brain_chat, stop and wait for Brain ACP Chat.
 </summary_phase>
 </hands_discovery_task>
 ```
@@ -380,7 +380,7 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu

   <summary_phase>
     HANDS INSTRUCTION:
-    1. If you HALTED after discovery (architecture mismatch): STOP. Do not implement anything. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report."
+    1. If you HALTED after discovery (architecture mismatch): Do not implement anything from this task. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report." After that `brain_turn` returns, follow relay["hands_action"]: execute_handoff executes the exported pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
     2. If implementation completed successfully: Follow the standard finalization sequence — before calling `lint_task_file`, review every `## Acceptance Criteria` and `## Definition of Done` checkbox in the active task file against the `## Verification Evidence` you just recorded. Check `- [x]` any item that is genuinely satisfied by that evidence NOW, in this summary phase — do NOT defer box-checking to a separate closure task. If any item is not yet satisfied, do not check it, and do not proceed to lint/staging until you resolve why. Then call the `lint_task_file` MCP tool (from the `lint` server) on the active task file. If lint fails, fix the structural issues before proceeding.
      2b. Parallel check: inspect `git diff --cached --name-only` (read-only). If files outside your task are staged, call `custom_context_unstage_files` with exactly those files first — never stage or carry another task's files.
      3. Execute the atomic QA transition:
@@ -519,7 +519,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Read AGENTS.md, load `code-search`, follow graph-first order (check coverage/staleness -> build/query graph & trace connections -> extract AST signatures -> slice only narrowed `#Lstart-end` files), verify environment, and formulate technical hypotheses.
    - Compile notes, directory tree, graph analysis, signatures, and `#Lstart-end` source slices into ONE self-contained report file under `context-reports/` via ONE `custom_context.read_source_files` call; do not write separate tree, graph, or signature report files.
    - In Manual Courier Mode the Manager receives only one path line to copy and send to the external Brain: ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` No `Context-Paths` manifest is emitted in Manual Mode.
-   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context. After brain_turn returns, follow relay["hands_action"] (execute_handoff executes the exported inbox pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).
    - 1.5. **Task Number Pre-Assignment Validation**: Before the Orchestrator assigns a task number to any new task, it MUST instruct the Hands to load the `kanban-lifecycle` skill and execute its documented next-ID discovery method exactly as written there — no command is duplicated here to prevent drift between this system prompt and the skill's canonical implementation. The Orchestrator MUST use that reported number. The Orchestrator is STRICTLY FORBIDDEN from guessing or pre-assigning task numbers without this validation step.

 2. **Step 2: Conditional Brainstorming Check (Orchestrator)**
@@ -562,7 +562,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - After the Hands verifies the approval literal, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`. Planner MCP pacing, ZAC, and the approval-literals guard stay intact. There is no LiteLLM automatic mode.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
-   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
+   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate. In Relay Mode, after chaining Step 9 via brain_turn, Hands follows the returned relay["hands_action"] (execute_handoff executes the exported handoff immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 **Planner MCP and daily pacing.** The Planner singleton runs at `127.0.0.1:8108` and reads `tasks/` Markdown as the single source of truth; it never replaces the Kanban files. Use it at six moments: when the Manager says start today's work — in any language, including "کار امروز رو شروع کنیم" — call `sprint_daily_agenda` before touching a task file; to take work, call `claim_next(project_root, task_id)` instead of moving the file by hand, and report a refusal with its stated reason instead of bypassing it; **when the Manager approves a plan, call `schedule_tasks(project_root, "id:estimate:deadline[:deps[:milestone]], …")` so the estimate and deadline land in the task headers, and never hand-edit those header lines** — a stray character there silently removes the task from the Planner's capacity and timeline; to size the day, `plan_status` and `qa_budget` (one unresolved review is the ceiling); to close work, `sprint_check_daily_quota`, and when it returns `DAILY_QUOTA_REACHED`, present `sprint_stats` and stop claiming for the day. If the server is unreachable, fall back to the Kanban workflow and say so plainly — never stall waiting for it.
 </execution_workflow>
diff --git a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
index cce58bd..84ebf75 100644
--- a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
@@ -719,6 +719,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
   - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

+**Relay `hands_action` Continuation Rule:** Whenever `brain_turn` returns `hands_action: "execute_handoff"` with an exported `tasks/.relay/inbox/<handoff_id>.xml` pointer (after discovery, QA, review, or Step 9), validate that regular in-inbox file and execute it immediately without waiting for the Manager. An earlier handoff's "do not implement anything" guardrail applies to that handoff only and never overrides a subsequent `hands_action: "execute_handoff"` returned by `brain_turn`. Stop and go idle only when `hands_action` is `"idle_wait_for_brain_chat"` or `"idle"`, or on fail-closed codes (`RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, `HUMAN_GATE_REQUIRED`, `MODE_LOCKED_MANUAL`).
+
 **Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
 1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
 2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
diff --git a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
index ed00905..9c37e71 100644
--- a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
@@ -719,6 +719,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
   - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

+**Relay `hands_action` Continuation Rule:** Whenever `brain_turn` returns `hands_action: "execute_handoff"` with an exported `tasks/.relay/inbox/<handoff_id>.xml` pointer (after discovery, QA, review, or Step 9), validate that regular in-inbox file and execute it immediately without waiting for the Manager. An earlier handoff's "do not implement anything" guardrail applies to that handoff only and never overrides a subsequent `hands_action: "execute_handoff"` returned by `brain_turn`. Stop and go idle only when `hands_action` is `"idle_wait_for_brain_chat"` or `"idle"`, or on fail-closed codes (`RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, `HUMAN_GATE_REQUIRED`, `MODE_LOCKED_MANUAL`).
+
 **Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
 1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
 2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
diff --git a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
index 3835f4c..4b709db 100644
--- a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
@@ -717,6 +717,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
   - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

+**Relay `hands_action` Continuation Rule:** Whenever `brain_turn` returns `hands_action: "execute_handoff"` with an exported `tasks/.relay/inbox/<handoff_id>.xml` pointer (after discovery, QA, review, or Step 9), validate that regular in-inbox file and execute it immediately without waiting for the Manager. An earlier handoff's "do not implement anything" guardrail applies to that handoff only and never overrides a subsequent `hands_action: "execute_handoff"` returned by `brain_turn`. Stop and go idle only when `hands_action` is `"idle_wait_for_brain_chat"` or `"idle"`, or on fail-closed codes (`RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, `HUMAN_GATE_REQUIRED`, `MODE_LOCKED_MANUAL`).
+
 **Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
 1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
 2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
diff --git a/harnesses/cognitive-lead-gemini/prompts/brain.md b/harnesses/cognitive-lead-gemini/prompts/brain.md
index 4728d04..3def786 100644
--- a/harnesses/cognitive-lead-gemini/prompts/brain.md
+++ b/harnesses/cognitive-lead-gemini/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>10.0.0</system_version>
+<system_version>10.0.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -251,11 +251,11 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu
 </execution_phase>

   <summary_phase>
-    HANDS INSTRUCTION: Once the report is generated, STOP. Do not implement anything.
+    HANDS INSTRUCTION: Once the report is generated, do not implement anything from this discovery task.
     Compile all discovery context (notes, directory tree, graph analysis, signatures, and source slices) into ONE single report file under `context-reports/` using `custom_context.read_source_files`. Do NOT create separate tree, graph, or signature report files, and do NOT print findings prose or a `Context-Paths` manifest in chat.
     Manual Courier Mode: reply to the Manager with ONLY one line naming that single file path:
     ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.``
-    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context. Follow the returned relay["hands_action"]: if execute_handoff, execute the exported inbox pointer immediately; if idle or idle_wait_for_brain_chat, stop and wait for Brain ACP Chat.
 </summary_phase>
 </hands_discovery_task>
 ```
@@ -373,7 +373,7 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu

   <summary_phase>
     HANDS INSTRUCTION:
-    1. If you HALTED after discovery (architecture mismatch): STOP. Do not implement anything. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report."
+    1. If you HALTED after discovery (architecture mismatch): Do not implement anything from this task. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report." After that `brain_turn` returns, follow relay["hands_action"]: execute_handoff executes the exported pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
     2. If implementation completed successfully: Follow the standard finalization sequence — before calling `lint_task_file`, review every `## Acceptance Criteria` and `## Definition of Done` checkbox in the active task file against the `## Verification Evidence` you just recorded. Check `- [x]` any item that is genuinely satisfied by that evidence NOW, in this summary phase — do NOT defer box-checking to a separate closure task. If any item is not yet satisfied, do not check it, and do not proceed to lint/staging until you resolve why. Then call the `lint_task_file` MCP tool (from the `lint` server) on the active task file. If lint fails, fix the structural issues before proceeding.
      2b. Parallel check: inspect `git diff --cached --name-only` (read-only). If files outside your task are staged, call `custom_context_unstage_files` with exactly those files first — never stage or carry another task's files.
      3. Execute the atomic QA transition:
@@ -512,7 +512,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Read AGENTS.md, load `code-search`, follow graph-first order (check coverage/staleness -> build/query graph & trace connections -> extract AST signatures -> slice only narrowed `#Lstart-end` files), verify environment, and formulate technical hypotheses.
    - Compile notes, directory tree, graph analysis, signatures, and `#Lstart-end` source slices into ONE self-contained report file under `context-reports/` via ONE `custom_context.read_source_files` call; do not write separate tree, graph, or signature report files.
    - In Manual Courier Mode the Manager receives only one path line to copy and send to the external Brain: ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` No `Context-Paths` manifest is emitted in Manual Mode.
-   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context. After brain_turn returns, follow relay["hands_action"] (execute_handoff executes the exported inbox pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).
    - 1.5. **Task Number Pre-Assignment Validation**: Before the Orchestrator assigns a task number to any new task, it MUST instruct the Hands to load the `kanban-lifecycle` skill and execute its documented next-ID discovery method exactly as written there — no command is duplicated here to prevent drift between this system prompt and the skill's canonical implementation. The Orchestrator MUST use that reported number. The Orchestrator is STRICTLY FORBIDDEN from guessing or pre-assigning task numbers without this validation step.

 2. **Step 2: Conditional Brainstorming Check (Orchestrator)**
@@ -555,7 +555,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - After the Hands verifies the approval literal, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`. Planner MCP pacing, ZAC, and the approval-literals guard stay intact. There is no LiteLLM automatic mode.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
-   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
+   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate. In Relay Mode, after chaining Step 9 via brain_turn, Hands follows the returned relay["hands_action"] (execute_handoff executes the exported handoff immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 **Planner MCP and daily pacing.** The Planner singleton runs at `127.0.0.1:8108` and reads `tasks/` Markdown as the single source of truth; it never replaces the Kanban files. Use it at six moments: when the Manager says start today's work — in any language, including "کار امروز رو شروع کنیم" — call `sprint_daily_agenda` before touching a task file; to take work, call `claim_next(project_root, task_id)` instead of moving the file by hand, and report a refusal with its stated reason instead of bypassing it; **when the Manager approves a plan, call `schedule_tasks(project_root, "id:estimate:deadline[:deps[:milestone]], …")` so the estimate and deadline land in the task headers, and never hand-edit those header lines** — a stray character there silently removes the task from the Planner's capacity and timeline; to size the day, `plan_status` and `qa_budget` (one unresolved review is the ceiling); to close work, `sprint_check_daily_quota`, and when it returns `DAILY_QUOTA_REACHED`, present `sprint_stats` and stop claiming for the day. If the server is unreachable, fall back to the Kanban workflow and say so plainly — never stall waiting for it.
 </execution_workflow>
diff --git a/harnesses/cognitive-lead-gemini/prompts/system-prompt.md b/harnesses/cognitive-lead-gemini/prompts/system-prompt.md
index 41d3ee5..1dc65a2 100644
--- a/harnesses/cognitive-lead-gemini/prompts/system-prompt.md
+++ b/harnesses/cognitive-lead-gemini/prompts/system-prompt.md
@@ -1,4 +1,4 @@
-<system_version>10.0.0</system_version>
+<system_version>10.0.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -251,11 +251,11 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu
 </execution_phase>

   <summary_phase>
-    HANDS INSTRUCTION: Once the report is generated, STOP. Do not implement anything.
+    HANDS INSTRUCTION: Once the report is generated, do not implement anything from this discovery task.
     Compile all discovery context (notes, directory tree, graph analysis, signatures, and source slices) into ONE single report file under `context-reports/` using `custom_context.read_source_files`. Do NOT create separate tree, graph, or signature report files, and do NOT print findings prose or a `Context-Paths` manifest in chat.
     Manual Courier Mode: reply to the Manager with ONLY one line naming that single file path:
     ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.``
-    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context. Follow the returned relay["hands_action"]: if execute_handoff, execute the exported inbox pointer immediately; if idle or idle_wait_for_brain_chat, stop and wait for Brain ACP Chat.
 </summary_phase>
 </hands_discovery_task>
 ```
@@ -373,7 +373,7 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu

   <summary_phase>
     HANDS INSTRUCTION:
-    1. If you HALTED after discovery (architecture mismatch): STOP. Do not implement anything. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report."
+    1. If you HALTED after discovery (architecture mismatch): Do not implement anything from this task. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report." After that `brain_turn` returns, follow relay["hands_action"]: execute_handoff executes the exported pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
     2. If implementation completed successfully: Follow the standard finalization sequence — before calling `lint_task_file`, review every `## Acceptance Criteria` and `## Definition of Done` checkbox in the active task file against the `## Verification Evidence` you just recorded. Check `- [x]` any item that is genuinely satisfied by that evidence NOW, in this summary phase — do NOT defer box-checking to a separate closure task. If any item is not yet satisfied, do not check it, and do not proceed to lint/staging until you resolve why. Then call the `lint_task_file` MCP tool (from the `lint` server) on the active task file. If lint fails, fix the structural issues before proceeding.
      2b. Parallel check: inspect `git diff --cached --name-only` (read-only). If files outside your task are staged, call `custom_context_unstage_files` with exactly those files first — never stage or carry another task's files.
      3. Execute the atomic QA transition:
@@ -512,7 +512,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Read AGENTS.md, load `code-search`, follow graph-first order (check coverage/staleness -> build/query graph & trace connections -> extract AST signatures -> slice only narrowed `#Lstart-end` files), verify environment, and formulate technical hypotheses.
    - Compile notes, directory tree, graph analysis, signatures, and `#Lstart-end` source slices into ONE self-contained report file under `context-reports/` via ONE `custom_context.read_source_files` call; do not write separate tree, graph, or signature report files.
    - In Manual Courier Mode the Manager receives only one path line to copy and send to the external Brain: ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` No `Context-Paths` manifest is emitted in Manual Mode.
-   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context. After brain_turn returns, follow relay["hands_action"] (execute_handoff executes the exported inbox pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).
    - 1.5. **Task Number Pre-Assignment Validation**: Before the Orchestrator assigns a task number to any new task, it MUST instruct the Hands to load the `kanban-lifecycle` skill and execute its documented next-ID discovery method exactly as written there — no command is duplicated here to prevent drift between this system prompt and the skill's canonical implementation. The Orchestrator MUST use that reported number. The Orchestrator is STRICTLY FORBIDDEN from guessing or pre-assigning task numbers without this validation step.

 2. **Step 2: Conditional Brainstorming Check (Orchestrator)**
@@ -555,7 +555,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - After the Hands verifies the approval literal, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`. Planner MCP pacing, ZAC, and the approval-literals guard stay intact. There is no LiteLLM automatic mode.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
-   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
+   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate. In Relay Mode, after chaining Step 9 via brain_turn, Hands follows the returned relay["hands_action"] (execute_handoff executes the exported handoff immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 **Planner MCP and daily pacing.** The Planner singleton runs at `127.0.0.1:8108` and reads `tasks/` Markdown as the single source of truth; it never replaces the Kanban files. Use it at six moments: when the Manager says start today's work — in any language, including "کار امروز رو شروع کنیم" — call `sprint_daily_agenda` before touching a task file; to take work, call `claim_next(project_root, task_id)` instead of moving the file by hand, and report a refusal with its stated reason instead of bypassing it; **when the Manager approves a plan, call `schedule_tasks(project_root, "id:estimate:deadline[:deps[:milestone]], …")` so the estimate and deadline land in the task headers, and never hand-edit those header lines** — a stray character there silently removes the task from the Planner's capacity and timeline; to size the day, `plan_status` and `qa_budget` (one unresolved review is the ceiling); to close work, `sprint_check_daily_quota`, and when it returns `DAILY_QUOTA_REACHED`, present `sprint_stats` and stop claiming for the day. If the server is unreachable, fall back to the Kanban workflow and say so plainly — never stall waiting for it.
 </execution_workflow>
diff --git a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
index 0b2ca06..0c5e618 100644
--- a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
@@ -715,6 +715,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
   - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

+**Relay `hands_action` Continuation Rule:** Whenever `brain_turn` returns `hands_action: "execute_handoff"` with an exported `tasks/.relay/inbox/<handoff_id>.xml` pointer (after discovery, QA, review, or Step 9), validate that regular in-inbox file and execute it immediately without waiting for the Manager. An earlier handoff's "do not implement anything" guardrail applies to that handoff only and never overrides a subsequent `hands_action: "execute_handoff"` returned by `brain_turn`. Stop and go idle only when `hands_action` is `"idle_wait_for_brain_chat"` or `"idle"`, or on fail-closed codes (`RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, `HUMAN_GATE_REQUIRED`, `MODE_LOCKED_MANUAL`).
+
 **Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
 1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
 2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
diff --git a/harnesses/cognitive-lead-grok/agents/cognitive-brain.md b/harnesses/cognitive-lead-grok/agents/cognitive-brain.md
index db71381..8c91d25 100644
--- a/harnesses/cognitive-lead-grok/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-grok/agents/cognitive-brain.md
@@ -6,7 +6,7 @@ tools: []
 agentsMd: false
 ---

-<system_version>10.0.0</system_version>
+<system_version>10.0.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -259,11 +259,11 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu
 </execution_phase>

   <summary_phase>
-    HANDS INSTRUCTION: Once the report is generated, STOP. Do not implement anything.
+    HANDS INSTRUCTION: Once the report is generated, do not implement anything from this discovery task.
     Compile all discovery context (notes, directory tree, graph analysis, signatures, and source slices) into ONE single report file under `context-reports/` using `custom_context.read_source_files`. Do NOT create separate tree, graph, or signature report files, and do NOT print findings prose or a `Context-Paths` manifest in chat.
     Manual Courier Mode: reply to the Manager with ONLY one line naming that single file path:
     ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.``
-    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context. Follow the returned relay["hands_action"]: if execute_handoff, execute the exported inbox pointer immediately; if idle or idle_wait_for_brain_chat, stop and wait for Brain ACP Chat.
 </summary_phase>
 </hands_discovery_task>
 ```
@@ -381,7 +381,7 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu

   <summary_phase>
     HANDS INSTRUCTION:
-    1. If you HALTED after discovery (architecture mismatch): STOP. Do not implement anything. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report."
+    1. If you HALTED after discovery (architecture mismatch): Do not implement anything from this task. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report." After that `brain_turn` returns, follow relay["hands_action"]: execute_handoff executes the exported pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
     2. If implementation completed successfully: Follow the standard finalization sequence — before calling `lint_task_file`, review every `## Acceptance Criteria` and `## Definition of Done` checkbox in the active task file against the `## Verification Evidence` you just recorded. Check `- [x]` any item that is genuinely satisfied by that evidence NOW, in this summary phase — do NOT defer box-checking to a separate closure task. If any item is not yet satisfied, do not check it, and do not proceed to lint/staging until you resolve why. Then call the `lint_task_file` MCP tool (from the `lint` server) on the active task file. If lint fails, fix the structural issues before proceeding.
      2b. Parallel check: inspect `git diff --cached --name-only` (read-only). If files outside your task are staged, call `custom_context_unstage_files` with exactly those files first — never stage or carry another task's files.
      3. Execute the atomic QA transition:
@@ -520,7 +520,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Read AGENTS.md, load `code-search`, follow graph-first order (check coverage/staleness -> build/query graph & trace connections -> extract AST signatures -> slice only narrowed `#Lstart-end` files), verify environment, and formulate technical hypotheses.
    - Compile notes, directory tree, graph analysis, signatures, and `#Lstart-end` source slices into ONE self-contained report file under `context-reports/` via ONE `custom_context.read_source_files` call; do not write separate tree, graph, or signature report files.
    - In Manual Courier Mode the Manager receives only one path line to copy and send to the external Brain: ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` No `Context-Paths` manifest is emitted in Manual Mode.
-   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context. After brain_turn returns, follow relay["hands_action"] (execute_handoff executes the exported inbox pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).
    - 1.5. **Task Number Pre-Assignment Validation**: Before the Orchestrator assigns a task number to any new task, it MUST instruct the Hands to load the `kanban-lifecycle` skill and execute its documented next-ID discovery method exactly as written there — no command is duplicated here to prevent drift between this system prompt and the skill's canonical implementation. The Orchestrator MUST use that reported number. The Orchestrator is STRICTLY FORBIDDEN from guessing or pre-assigning task numbers without this validation step.

 2. **Step 2: Conditional Brainstorming Check (Orchestrator)**
@@ -563,7 +563,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - After the Hands verifies the approval literal, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`. Planner MCP pacing, ZAC, and the approval-literals guard stay intact. There is no LiteLLM automatic mode.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
-   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
+   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate. In Relay Mode, after chaining Step 9 via brain_turn, Hands follows the returned relay["hands_action"] (execute_handoff executes the exported handoff immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 **Planner MCP and daily pacing.** The Planner singleton runs at `127.0.0.1:8108` and reads `tasks/` Markdown as the single source of truth; it never replaces the Kanban files. Use it at six moments: when the Manager says start today's work — in any language, including "کار امروز رو شروع کنیم" — call `sprint_daily_agenda` before touching a task file; to take work, call `claim_next(project_root, task_id)` instead of moving the file by hand, and report a refusal with its stated reason instead of bypassing it; **when the Manager approves a plan, call `schedule_tasks(project_root, "id:estimate:deadline[:deps[:milestone]], …")` so the estimate and deadline land in the task headers, and never hand-edit those header lines** — a stray character there silently removes the task from the Planner's capacity and timeline; to size the day, `plan_status` and `qa_budget` (one unresolved review is the ceiling); to close work, `sprint_check_daily_quota`, and when it returns `DAILY_QUOTA_REACHED`, present `sprint_stats` and stop claiming for the day. If the server is unreachable, fall back to the Kanban workflow and say so plainly — never stall waiting for it.
 </execution_workflow>
diff --git a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
index 598d729..f2f01a0 100644
--- a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
@@ -716,6 +716,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
   - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

+**Relay `hands_action` Continuation Rule:** Whenever `brain_turn` returns `hands_action: "execute_handoff"` with an exported `tasks/.relay/inbox/<handoff_id>.xml` pointer (after discovery, QA, review, or Step 9), validate that regular in-inbox file and execute it immediately without waiting for the Manager. An earlier handoff's "do not implement anything" guardrail applies to that handoff only and never overrides a subsequent `hands_action: "execute_handoff"` returned by `brain_turn`. Stop and go idle only when `hands_action` is `"idle_wait_for_brain_chat"` or `"idle"`, or on fail-closed codes (`RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, `HUMAN_GATE_REQUIRED`, `MODE_LOCKED_MANUAL`).
+
 **Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
 1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
 2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
diff --git a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
index 8851acd..cfefde9 100644
--- a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
@@ -715,6 +715,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
   - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

+**Relay `hands_action` Continuation Rule:** Whenever `brain_turn` returns `hands_action: "execute_handoff"` with an exported `tasks/.relay/inbox/<handoff_id>.xml` pointer (after discovery, QA, review, or Step 9), validate that regular in-inbox file and execute it immediately without waiting for the Manager. An earlier handoff's "do not implement anything" guardrail applies to that handoff only and never overrides a subsequent `hands_action: "execute_handoff"` returned by `brain_turn`. Stop and go idle only when `hands_action` is `"idle_wait_for_brain_chat"` or `"idle"`, or on fail-closed codes (`RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, `HUMAN_GATE_REQUIRED`, `MODE_LOCKED_MANUAL`).
+
 **Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
 1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
 2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
diff --git a/harnesses/cognitive-lead-muse/prompts/brain.md b/harnesses/cognitive-lead-muse/prompts/brain.md
index 4728d04..3def786 100644
--- a/harnesses/cognitive-lead-muse/prompts/brain.md
+++ b/harnesses/cognitive-lead-muse/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>10.0.0</system_version>
+<system_version>10.0.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -251,11 +251,11 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu
 </execution_phase>

   <summary_phase>
-    HANDS INSTRUCTION: Once the report is generated, STOP. Do not implement anything.
+    HANDS INSTRUCTION: Once the report is generated, do not implement anything from this discovery task.
     Compile all discovery context (notes, directory tree, graph analysis, signatures, and source slices) into ONE single report file under `context-reports/` using `custom_context.read_source_files`. Do NOT create separate tree, graph, or signature report files, and do NOT print findings prose or a `Context-Paths` manifest in chat.
     Manual Courier Mode: reply to the Manager with ONLY one line naming that single file path:
     ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.``
-    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context. Follow the returned relay["hands_action"]: if execute_handoff, execute the exported inbox pointer immediately; if idle or idle_wait_for_brain_chat, stop and wait for Brain ACP Chat.
 </summary_phase>
 </hands_discovery_task>
 ```
@@ -373,7 +373,7 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu

   <summary_phase>
     HANDS INSTRUCTION:
-    1. If you HALTED after discovery (architecture mismatch): STOP. Do not implement anything. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report."
+    1. If you HALTED after discovery (architecture mismatch): Do not implement anything from this task. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report." After that `brain_turn` returns, follow relay["hands_action"]: execute_handoff executes the exported pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
     2. If implementation completed successfully: Follow the standard finalization sequence — before calling `lint_task_file`, review every `## Acceptance Criteria` and `## Definition of Done` checkbox in the active task file against the `## Verification Evidence` you just recorded. Check `- [x]` any item that is genuinely satisfied by that evidence NOW, in this summary phase — do NOT defer box-checking to a separate closure task. If any item is not yet satisfied, do not check it, and do not proceed to lint/staging until you resolve why. Then call the `lint_task_file` MCP tool (from the `lint` server) on the active task file. If lint fails, fix the structural issues before proceeding.
      2b. Parallel check: inspect `git diff --cached --name-only` (read-only). If files outside your task are staged, call `custom_context_unstage_files` with exactly those files first — never stage or carry another task's files.
      3. Execute the atomic QA transition:
@@ -512,7 +512,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Read AGENTS.md, load `code-search`, follow graph-first order (check coverage/staleness -> build/query graph & trace connections -> extract AST signatures -> slice only narrowed `#Lstart-end` files), verify environment, and formulate technical hypotheses.
    - Compile notes, directory tree, graph analysis, signatures, and `#Lstart-end` source slices into ONE self-contained report file under `context-reports/` via ONE `custom_context.read_source_files` call; do not write separate tree, graph, or signature report files.
    - In Manual Courier Mode the Manager receives only one path line to copy and send to the external Brain: ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` No `Context-Paths` manifest is emitted in Manual Mode.
-   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context. After brain_turn returns, follow relay["hands_action"] (execute_handoff executes the exported inbox pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).
    - 1.5. **Task Number Pre-Assignment Validation**: Before the Orchestrator assigns a task number to any new task, it MUST instruct the Hands to load the `kanban-lifecycle` skill and execute its documented next-ID discovery method exactly as written there — no command is duplicated here to prevent drift between this system prompt and the skill's canonical implementation. The Orchestrator MUST use that reported number. The Orchestrator is STRICTLY FORBIDDEN from guessing or pre-assigning task numbers without this validation step.

 2. **Step 2: Conditional Brainstorming Check (Orchestrator)**
@@ -555,7 +555,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - After the Hands verifies the approval literal, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`. Planner MCP pacing, ZAC, and the approval-literals guard stay intact. There is no LiteLLM automatic mode.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
-   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
+   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate. In Relay Mode, after chaining Step 9 via brain_turn, Hands follows the returned relay["hands_action"] (execute_handoff executes the exported handoff immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 **Planner MCP and daily pacing.** The Planner singleton runs at `127.0.0.1:8108` and reads `tasks/` Markdown as the single source of truth; it never replaces the Kanban files. Use it at six moments: when the Manager says start today's work — in any language, including "کار امروز رو شروع کنیم" — call `sprint_daily_agenda` before touching a task file; to take work, call `claim_next(project_root, task_id)` instead of moving the file by hand, and report a refusal with its stated reason instead of bypassing it; **when the Manager approves a plan, call `schedule_tasks(project_root, "id:estimate:deadline[:deps[:milestone]], …")` so the estimate and deadline land in the task headers, and never hand-edit those header lines** — a stray character there silently removes the task from the Planner's capacity and timeline; to size the day, `plan_status` and `qa_budget` (one unresolved review is the ceiling); to close work, `sprint_check_daily_quota`, and when it returns `DAILY_QUOTA_REACHED`, present `sprint_stats` and stop claiming for the day. If the server is unreachable, fall back to the Kanban workflow and say so plainly — never stall waiting for it.
 </execution_workflow>
diff --git a/harnesses/cognitive-lead-muse/prompts/system-prompt.md b/harnesses/cognitive-lead-muse/prompts/system-prompt.md
index 41d3ee5..1dc65a2 100644
--- a/harnesses/cognitive-lead-muse/prompts/system-prompt.md
+++ b/harnesses/cognitive-lead-muse/prompts/system-prompt.md
@@ -1,4 +1,4 @@
-<system_version>10.0.0</system_version>
+<system_version>10.0.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -251,11 +251,11 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu
 </execution_phase>

   <summary_phase>
-    HANDS INSTRUCTION: Once the report is generated, STOP. Do not implement anything.
+    HANDS INSTRUCTION: Once the report is generated, do not implement anything from this discovery task.
     Compile all discovery context (notes, directory tree, graph analysis, signatures, and source slices) into ONE single report file under `context-reports/` using `custom_context.read_source_files`. Do NOT create separate tree, graph, or signature report files, and do NOT print findings prose or a `Context-Paths` manifest in chat.
     Manual Courier Mode: reply to the Manager with ONLY one line naming that single file path:
     ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.``
-    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context. Follow the returned relay["hands_action"]: if execute_handoff, execute the exported inbox pointer immediately; if idle or idle_wait_for_brain_chat, stop and wait for Brain ACP Chat.
 </summary_phase>
 </hands_discovery_task>
 ```
@@ -373,7 +373,7 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu

   <summary_phase>
     HANDS INSTRUCTION:
-    1. If you HALTED after discovery (architecture mismatch): STOP. Do not implement anything. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report."
+    1. If you HALTED after discovery (architecture mismatch): Do not implement anything from this task. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report." After that `brain_turn` returns, follow relay["hands_action"]: execute_handoff executes the exported pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
     2. If implementation completed successfully: Follow the standard finalization sequence — before calling `lint_task_file`, review every `## Acceptance Criteria` and `## Definition of Done` checkbox in the active task file against the `## Verification Evidence` you just recorded. Check `- [x]` any item that is genuinely satisfied by that evidence NOW, in this summary phase — do NOT defer box-checking to a separate closure task. If any item is not yet satisfied, do not check it, and do not proceed to lint/staging until you resolve why. Then call the `lint_task_file` MCP tool (from the `lint` server) on the active task file. If lint fails, fix the structural issues before proceeding.
      2b. Parallel check: inspect `git diff --cached --name-only` (read-only). If files outside your task are staged, call `custom_context_unstage_files` with exactly those files first — never stage or carry another task's files.
      3. Execute the atomic QA transition:
@@ -512,7 +512,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Read AGENTS.md, load `code-search`, follow graph-first order (check coverage/staleness -> build/query graph & trace connections -> extract AST signatures -> slice only narrowed `#Lstart-end` files), verify environment, and formulate technical hypotheses.
    - Compile notes, directory tree, graph analysis, signatures, and `#Lstart-end` source slices into ONE self-contained report file under `context-reports/` via ONE `custom_context.read_source_files` call; do not write separate tree, graph, or signature report files.
    - In Manual Courier Mode the Manager receives only one path line to copy and send to the external Brain: ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` No `Context-Paths` manifest is emitted in Manual Mode.
-   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context. After brain_turn returns, follow relay["hands_action"] (execute_handoff executes the exported inbox pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).
    - 1.5. **Task Number Pre-Assignment Validation**: Before the Orchestrator assigns a task number to any new task, it MUST instruct the Hands to load the `kanban-lifecycle` skill and execute its documented next-ID discovery method exactly as written there — no command is duplicated here to prevent drift between this system prompt and the skill's canonical implementation. The Orchestrator MUST use that reported number. The Orchestrator is STRICTLY FORBIDDEN from guessing or pre-assigning task numbers without this validation step.

 2. **Step 2: Conditional Brainstorming Check (Orchestrator)**
@@ -555,7 +555,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - After the Hands verifies the approval literal, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`. Planner MCP pacing, ZAC, and the approval-literals guard stay intact. There is no LiteLLM automatic mode.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
-   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
+   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate. In Relay Mode, after chaining Step 9 via brain_turn, Hands follows the returned relay["hands_action"] (execute_handoff executes the exported handoff immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 **Planner MCP and daily pacing.** The Planner singleton runs at `127.0.0.1:8108` and reads `tasks/` Markdown as the single source of truth; it never replaces the Kanban files. Use it at six moments: when the Manager says start today's work — in any language, including "کار امروز رو شروع کنیم" — call `sprint_daily_agenda` before touching a task file; to take work, call `claim_next(project_root, task_id)` instead of moving the file by hand, and report a refusal with its stated reason instead of bypassing it; **when the Manager approves a plan, call `schedule_tasks(project_root, "id:estimate:deadline[:deps[:milestone]], …")` so the estimate and deadline land in the task headers, and never hand-edit those header lines** — a stray character there silently removes the task from the Planner's capacity and timeline; to size the day, `plan_status` and `qa_budget` (one unresolved review is the ceiling); to close work, `sprint_check_daily_quota`, and when it returns `DAILY_QUOTA_REACHED`, present `sprint_stats` and stop claiming for the day. If the server is unreachable, fall back to the Kanban workflow and say so plainly — never stall waiting for it.
 </execution_workflow>
diff --git a/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md b/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md
index ac44b5c..09db754 100644
--- a/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md
@@ -7,7 +7,7 @@ permissions:
     effect: deny
 ---

-<system_version>10.0.0</system_version>
+<system_version>10.0.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -260,11 +260,11 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu
 </execution_phase>

   <summary_phase>
-    HANDS INSTRUCTION: Once the report is generated, STOP. Do not implement anything.
+    HANDS INSTRUCTION: Once the report is generated, do not implement anything from this discovery task.
     Compile all discovery context (notes, directory tree, graph analysis, signatures, and source slices) into ONE single report file under `context-reports/` using `custom_context.read_source_files`. Do NOT create separate tree, graph, or signature report files, and do NOT print findings prose or a `Context-Paths` manifest in chat.
     Manual Courier Mode: reply to the Manager with ONLY one line naming that single file path:
     ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.``
-    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context. Follow the returned relay["hands_action"]: if execute_handoff, execute the exported inbox pointer immediately; if idle or idle_wait_for_brain_chat, stop and wait for Brain ACP Chat.
 </summary_phase>
 </hands_discovery_task>
 ```
@@ -382,7 +382,7 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu

   <summary_phase>
     HANDS INSTRUCTION:
-    1. If you HALTED after discovery (architecture mismatch): STOP. Do not implement anything. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report."
+    1. If you HALTED after discovery (architecture mismatch): Do not implement anything from this task. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report." After that `brain_turn` returns, follow relay["hands_action"]: execute_handoff executes the exported pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
     2. If implementation completed successfully: Follow the standard finalization sequence — before calling `lint_task_file`, review every `## Acceptance Criteria` and `## Definition of Done` checkbox in the active task file against the `## Verification Evidence` you just recorded. Check `- [x]` any item that is genuinely satisfied by that evidence NOW, in this summary phase — do NOT defer box-checking to a separate closure task. If any item is not yet satisfied, do not check it, and do not proceed to lint/staging until you resolve why. Then call the `lint_task_file` MCP tool (from the `lint` server) on the active task file. If lint fails, fix the structural issues before proceeding.
      2b. Parallel check: inspect `git diff --cached --name-only` (read-only). If files outside your task are staged, call `custom_context_unstage_files` with exactly those files first — never stage or carry another task's files.
      3. Execute the atomic QA transition:
@@ -521,7 +521,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Read AGENTS.md, load `code-search`, follow graph-first order (check coverage/staleness -> build/query graph & trace connections -> extract AST signatures -> slice only narrowed `#Lstart-end` files), verify environment, and formulate technical hypotheses.
    - Compile notes, directory tree, graph analysis, signatures, and `#Lstart-end` source slices into ONE self-contained report file under `context-reports/` via ONE `custom_context.read_source_files` call; do not write separate tree, graph, or signature report files.
    - In Manual Courier Mode the Manager receives only one path line to copy and send to the external Brain: ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` No `Context-Paths` manifest is emitted in Manual Mode.
-   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context. After brain_turn returns, follow relay["hands_action"] (execute_handoff executes the exported inbox pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).
    - 1.5. **Task Number Pre-Assignment Validation**: Before the Orchestrator assigns a task number to any new task, it MUST instruct the Hands to load the `kanban-lifecycle` skill and execute its documented next-ID discovery method exactly as written there — no command is duplicated here to prevent drift between this system prompt and the skill's canonical implementation. The Orchestrator MUST use that reported number. The Orchestrator is STRICTLY FORBIDDEN from guessing or pre-assigning task numbers without this validation step.

 2. **Step 2: Conditional Brainstorming Check (Orchestrator)**
@@ -564,7 +564,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - After the Hands verifies the approval literal, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`. Planner MCP pacing, ZAC, and the approval-literals guard stay intact. There is no LiteLLM automatic mode.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
-   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
+   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate. In Relay Mode, after chaining Step 9 via brain_turn, Hands follows the returned relay["hands_action"] (execute_handoff executes the exported handoff immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 **Planner MCP and daily pacing.** The Planner singleton runs at `127.0.0.1:8108` and reads `tasks/` Markdown as the single source of truth; it never replaces the Kanban files. Use it at six moments: when the Manager says start today's work — in any language, including "کار امروز رو شروع کنیم" — call `sprint_daily_agenda` before touching a task file; to take work, call `claim_next(project_root, task_id)` instead of moving the file by hand, and report a refusal with its stated reason instead of bypassing it; **when the Manager approves a plan, call `schedule_tasks(project_root, "id:estimate:deadline[:deps[:milestone]], …")` so the estimate and deadline land in the task headers, and never hand-edit those header lines** — a stray character there silently removes the task from the Planner's capacity and timeline; to size the day, `plan_status` and `qa_budget` (one unresolved review is the ceiling); to close work, `sprint_check_daily_quota`, and when it returns `DAILY_QUOTA_REACHED`, present `sprint_stats` and stop claiming for the day. If the server is unreachable, fall back to the Kanban workflow and say so plainly — never stall waiting for it.
 </execution_workflow>
diff --git a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
index 81ea79a..96b1aad 100644
--- a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
@@ -754,6 +754,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
   - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

+**Relay `hands_action` Continuation Rule:** Whenever `brain_turn` returns `hands_action: "execute_handoff"` with an exported `tasks/.relay/inbox/<handoff_id>.xml` pointer (after discovery, QA, review, or Step 9), validate that regular in-inbox file and execute it immediately without waiting for the Manager. An earlier handoff's "do not implement anything" guardrail applies to that handoff only and never overrides a subsequent `hands_action: "execute_handoff"` returned by `brain_turn`. Stop and go idle only when `hands_action` is `"idle_wait_for_brain_chat"` or `"idle"`, or on fail-closed codes (`RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, `HUMAN_GATE_REQUIRED`, `MODE_LOCKED_MANUAL`).
+
 **Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
 1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
 2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
diff --git a/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md b/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md
index ac44b5c..09db754 100644
--- a/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md
@@ -7,7 +7,7 @@ permissions:
     effect: deny
 ---

-<system_version>10.0.0</system_version>
+<system_version>10.0.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -260,11 +260,11 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu
 </execution_phase>

   <summary_phase>
-    HANDS INSTRUCTION: Once the report is generated, STOP. Do not implement anything.
+    HANDS INSTRUCTION: Once the report is generated, do not implement anything from this discovery task.
     Compile all discovery context (notes, directory tree, graph analysis, signatures, and source slices) into ONE single report file under `context-reports/` using `custom_context.read_source_files`. Do NOT create separate tree, graph, or signature report files, and do NOT print findings prose or a `Context-Paths` manifest in chat.
     Manual Courier Mode: reply to the Manager with ONLY one line naming that single file path:
     ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.``
-    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context. Follow the returned relay["hands_action"]: if execute_handoff, execute the exported inbox pointer immediately; if idle or idle_wait_for_brain_chat, stop and wait for Brain ACP Chat.
 </summary_phase>
 </hands_discovery_task>
 ```
@@ -382,7 +382,7 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu

   <summary_phase>
     HANDS INSTRUCTION:
-    1. If you HALTED after discovery (architecture mismatch): STOP. Do not implement anything. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report."
+    1. If you HALTED after discovery (architecture mismatch): Do not implement anything from this task. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report." After that `brain_turn` returns, follow relay["hands_action"]: execute_handoff executes the exported pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
     2. If implementation completed successfully: Follow the standard finalization sequence — before calling `lint_task_file`, review every `## Acceptance Criteria` and `## Definition of Done` checkbox in the active task file against the `## Verification Evidence` you just recorded. Check `- [x]` any item that is genuinely satisfied by that evidence NOW, in this summary phase — do NOT defer box-checking to a separate closure task. If any item is not yet satisfied, do not check it, and do not proceed to lint/staging until you resolve why. Then call the `lint_task_file` MCP tool (from the `lint` server) on the active task file. If lint fails, fix the structural issues before proceeding.
      2b. Parallel check: inspect `git diff --cached --name-only` (read-only). If files outside your task are staged, call `custom_context_unstage_files` with exactly those files first — never stage or carry another task's files.
      3. Execute the atomic QA transition:
@@ -521,7 +521,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Read AGENTS.md, load `code-search`, follow graph-first order (check coverage/staleness -> build/query graph & trace connections -> extract AST signatures -> slice only narrowed `#Lstart-end` files), verify environment, and formulate technical hypotheses.
    - Compile notes, directory tree, graph analysis, signatures, and `#Lstart-end` source slices into ONE self-contained report file under `context-reports/` via ONE `custom_context.read_source_files` call; do not write separate tree, graph, or signature report files.
    - In Manual Courier Mode the Manager receives only one path line to copy and send to the external Brain: ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` No `Context-Paths` manifest is emitted in Manual Mode.
-   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context. After brain_turn returns, follow relay["hands_action"] (execute_handoff executes the exported inbox pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).
    - 1.5. **Task Number Pre-Assignment Validation**: Before the Orchestrator assigns a task number to any new task, it MUST instruct the Hands to load the `kanban-lifecycle` skill and execute its documented next-ID discovery method exactly as written there — no command is duplicated here to prevent drift between this system prompt and the skill's canonical implementation. The Orchestrator MUST use that reported number. The Orchestrator is STRICTLY FORBIDDEN from guessing or pre-assigning task numbers without this validation step.

 2. **Step 2: Conditional Brainstorming Check (Orchestrator)**
@@ -564,7 +564,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - After the Hands verifies the approval literal, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`. Planner MCP pacing, ZAC, and the approval-literals guard stay intact. There is no LiteLLM automatic mode.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
-   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
+   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate. In Relay Mode, after chaining Step 9 via brain_turn, Hands follows the returned relay["hands_action"] (execute_handoff executes the exported handoff immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 **Planner MCP and daily pacing.** The Planner singleton runs at `127.0.0.1:8108` and reads `tasks/` Markdown as the single source of truth; it never replaces the Kanban files. Use it at six moments: when the Manager says start today's work — in any language, including "کار امروز رو شروع کنیم" — call `sprint_daily_agenda` before touching a task file; to take work, call `claim_next(project_root, task_id)` instead of moving the file by hand, and report a refusal with its stated reason instead of bypassing it; **when the Manager approves a plan, call `schedule_tasks(project_root, "id:estimate:deadline[:deps[:milestone]], …")` so the estimate and deadline land in the task headers, and never hand-edit those header lines** — a stray character there silently removes the task from the Planner's capacity and timeline; to size the day, `plan_status` and `qa_budget` (one unresolved review is the ceiling); to close work, `sprint_check_daily_quota`, and when it returns `DAILY_QUOTA_REACHED`, present `sprint_stats` and stop claiming for the day. If the server is unreachable, fall back to the Kanban workflow and say so plainly — never stall waiting for it.
 </execution_workflow>
diff --git a/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md b/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md
index ac44b5c..09db754 100644
--- a/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md
@@ -7,7 +7,7 @@ permissions:
     effect: deny
 ---

-<system_version>10.0.0</system_version>
+<system_version>10.0.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -260,11 +260,11 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu
 </execution_phase>

   <summary_phase>
-    HANDS INSTRUCTION: Once the report is generated, STOP. Do not implement anything.
+    HANDS INSTRUCTION: Once the report is generated, do not implement anything from this discovery task.
     Compile all discovery context (notes, directory tree, graph analysis, signatures, and source slices) into ONE single report file under `context-reports/` using `custom_context.read_source_files`. Do NOT create separate tree, graph, or signature report files, and do NOT print findings prose or a `Context-Paths` manifest in chat.
     Manual Courier Mode: reply to the Manager with ONLY one line naming that single file path:
     ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.``
-    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context. Follow the returned relay["hands_action"]: if execute_handoff, execute the exported inbox pointer immediately; if idle or idle_wait_for_brain_chat, stop and wait for Brain ACP Chat.
 </summary_phase>
 </hands_discovery_task>
 ```
@@ -382,7 +382,7 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu

   <summary_phase>
     HANDS INSTRUCTION:
-    1. If you HALTED after discovery (architecture mismatch): STOP. Do not implement anything. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report."
+    1. If you HALTED after discovery (architecture mismatch): Do not implement anything from this task. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report." After that `brain_turn` returns, follow relay["hands_action"]: execute_handoff executes the exported pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
     2. If implementation completed successfully: Follow the standard finalization sequence — before calling `lint_task_file`, review every `## Acceptance Criteria` and `## Definition of Done` checkbox in the active task file against the `## Verification Evidence` you just recorded. Check `- [x]` any item that is genuinely satisfied by that evidence NOW, in this summary phase — do NOT defer box-checking to a separate closure task. If any item is not yet satisfied, do not check it, and do not proceed to lint/staging until you resolve why. Then call the `lint_task_file` MCP tool (from the `lint` server) on the active task file. If lint fails, fix the structural issues before proceeding.
      2b. Parallel check: inspect `git diff --cached --name-only` (read-only). If files outside your task are staged, call `custom_context_unstage_files` with exactly those files first — never stage or carry another task's files.
      3. Execute the atomic QA transition:
@@ -521,7 +521,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Read AGENTS.md, load `code-search`, follow graph-first order (check coverage/staleness -> build/query graph & trace connections -> extract AST signatures -> slice only narrowed `#Lstart-end` files), verify environment, and formulate technical hypotheses.
    - Compile notes, directory tree, graph analysis, signatures, and `#Lstart-end` source slices into ONE self-contained report file under `context-reports/` via ONE `custom_context.read_source_files` call; do not write separate tree, graph, or signature report files.
    - In Manual Courier Mode the Manager receives only one path line to copy and send to the external Brain: ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` No `Context-Paths` manifest is emitted in Manual Mode.
-   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context. After brain_turn returns, follow relay["hands_action"] (execute_handoff executes the exported inbox pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).
    - 1.5. **Task Number Pre-Assignment Validation**: Before the Orchestrator assigns a task number to any new task, it MUST instruct the Hands to load the `kanban-lifecycle` skill and execute its documented next-ID discovery method exactly as written there — no command is duplicated here to prevent drift between this system prompt and the skill's canonical implementation. The Orchestrator MUST use that reported number. The Orchestrator is STRICTLY FORBIDDEN from guessing or pre-assigning task numbers without this validation step.

 2. **Step 2: Conditional Brainstorming Check (Orchestrator)**
@@ -564,7 +564,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - After the Hands verifies the approval literal, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`. Planner MCP pacing, ZAC, and the approval-literals guard stay intact. There is no LiteLLM automatic mode.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
-   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
+   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate. In Relay Mode, after chaining Step 9 via brain_turn, Hands follows the returned relay["hands_action"] (execute_handoff executes the exported handoff immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 **Planner MCP and daily pacing.** The Planner singleton runs at `127.0.0.1:8108` and reads `tasks/` Markdown as the single source of truth; it never replaces the Kanban files. Use it at six moments: when the Manager says start today's work — in any language, including "کار امروز رو شروع کنیم" — call `sprint_daily_agenda` before touching a task file; to take work, call `claim_next(project_root, task_id)` instead of moving the file by hand, and report a refusal with its stated reason instead of bypassing it; **when the Manager approves a plan, call `schedule_tasks(project_root, "id:estimate:deadline[:deps[:milestone]], …")` so the estimate and deadline land in the task headers, and never hand-edit those header lines** — a stray character there silently removes the task from the Planner's capacity and timeline; to size the day, `plan_status` and `qa_budget` (one unresolved review is the ceiling); to close work, `sprint_check_daily_quota`, and when it returns `DAILY_QUOTA_REACHED`, present `sprint_stats` and stop claiming for the day. If the server is unreachable, fall back to the Kanban workflow and say so plainly — never stall waiting for it.
 </execution_workflow>
diff --git a/mcp-lint-server/DECISIONS.md b/mcp-lint-server/DECISIONS.md
index b98dfb6..45918b5 100644
--- a/mcp-lint-server/DECISIONS.md
+++ b/mcp-lint-server/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: mcp-lint-server

+## [2026-12-28] ADR-008: Lint tests load the server under a private module name
+
+- **Context:** `mcp-lint-server/tests/test_deleted_skill_refs.py` inserted the lint directory on `sys.path` and imported `server`. Repo-root pytest collected that module before `tests/`, so `sys.modules["server"]` cached the lint server and brain tests lost `extract_task_diff`.
+- **Decision:** Load `mcp-lint-server/server.py` with `importlib.util.spec_from_file_location("mcp_lint_server_under_test", ...)` and never bind `sys.modules["server"]` or insert the lint directory onto `sys.path`.
+- **Consequences:** Bare `pytest -q` from the repository root can collect both `mcp-lint-server/tests` and `tests/` without module shadowing. The canonical closure gate remains `pytest tests/`.
+- **Rollback:** Restore the previous `sys.path` insert and `from server import` lines in the lint regression module.
+
 ## [2026-10-06] ADR-001: Initial Slice Baseline

 - **Context:** Baseline documentation initialized via init-folder-docs.
diff --git a/mcp-lint-server/README.md b/mcp-lint-server/README.md
index 47b3434..c1ff571 100644
--- a/mcp-lint-server/README.md
+++ b/mcp-lint-server/README.md
@@ -15,5 +15,6 @@ Lint MCP daemon: task-file validation (`lint_task_file`, incl. META-shape and pl
 - The path-drift comparison resolves both the `**File:**` header and the actual file against the caller's `project_root`, never the server process CWD. The server is a singleton started elsewhere, so CWD anchoring flags every relative header (it made `lint_all_tasks` report one false mismatch per file).
 - Prompt-sync checks must compare assembled output against committed `system-prompt.md`.
 - Keep checks offline and deterministic; no network in lint path.
+- `tests/test_deleted_skill_refs.py` loads `server.py` as `mcp_lint_server_under_test` and must not bind `sys.modules["server"]`, so repo-root pytest collection cannot shadow other services that also import `server`.
 - Planner metadata (`**Estimate:**`, `**Deadline:**`, `**Depends on:**`) is validated only when present: the Planner silently drops a value it cannot parse, so a malformed line must fail here instead. Absence is always valid — legacy task files carry none. The scan stops at `<!-- BEGIN_GIT_DIFF -->`, so template header lines quoted inside the injected diff cannot fail a task whose own headers are valid.
 - `VALID_TASK_TYPES` in `server.py` is the single source of truth for task `**Type:**` values: `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. `_check_task_file_structure` matches that header with a line-anchored regex on the pre-diff body only, so a Type line that appears only inside the injected git diff cannot satisfy the gate. Conventional Commit shorthands `feat` and `fix` are rejected with hints to use `feature` and `bug`.
diff --git a/mcp-lint-server/tests/test_deleted_skill_refs.py b/mcp-lint-server/tests/test_deleted_skill_refs.py
index 8b5c626..689077a 100644
--- a/mcp-lint-server/tests/test_deleted_skill_refs.py
+++ b/mcp-lint-server/tests/test_deleted_skill_refs.py
@@ -1,11 +1,39 @@
 """Regression coverage for deleted-skill references and META detection scope."""

+import importlib.util
 import sys
 from pathlib import Path

-sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
+_LINT_SERVER_PATH = Path(__file__).resolve().parents[1] / "server.py"

-from server import _check_bundle_meta_structure, _check_deleted_skill_refs
+
+def _load_lint_server():
+    """Load the lint server under a private module name.
+
+    Repo-root pytest also collects suites that ``import server`` for other
+    services. Caching this file as ``sys.modules["server"]`` would shadow
+    those modules, so the loader registers only
+    ``mcp_lint_server_under_test`` and never inserts the lint directory
+    onto ``sys.path``.
+    """
+    module_name = "mcp_lint_server_under_test"
+    existing = sys.modules.get(module_name)
+    if existing is not None:
+        return existing
+    spec = importlib.util.spec_from_file_location(module_name, _LINT_SERVER_PATH)
+    if spec is None or spec.loader is None:
+        raise ImportError(f"cannot load lint server from {_LINT_SERVER_PATH}")
+    module = importlib.util.module_from_spec(spec)
+    # Register before exec so intra-module imports resolve to this object.
+    sys.modules[module_name] = module
+    spec.loader.exec_module(module)
+    return module
+
+
+_lint_server = _load_lint_server()
+_check_bundle_meta_structure = _lint_server._check_bundle_meta_structure
+_check_deleted_skill_refs = _lint_server._check_deleted_skill_refs
+lint_markdown = _lint_server.lint_markdown


 def test_deleted_skill_reference_is_reported_on_line_mentioning_readme() -> None:
@@ -30,8 +58,6 @@ def test_deleted_skill_reference_is_reported_on_skill_attribution_line() -> None

 def test_archive_path_excluded_for_deleted_skill(tmp_path) -> None:
     """Archived prompts are outside live scan scope (via lint_markdown filter)."""
-    from server import lint_markdown
-
     text = "Load the task-generator skill here."
     live_dir = tmp_path / "agents"
     live_dir.mkdir(parents=True)
diff --git a/prompts/DECISIONS.md b/prompts/DECISIONS.md
index 6e2e032..f9e8ba3 100644
--- a/prompts/DECISIONS.md
+++ b/prompts/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: prompts

+## [2026-12-28] ADR-008: Relay execute_handoff continuation (`v10.0.1`)
+
+- **Context:** Relay `brain_turn` returns `hands_action: "execute_handoff"` when executable XML is exported to the inbox, but Hands protocol text named only the idle wait and an unconditional discovery STOP. A later exported pointer could be read as a stop instead of the next handoff.
+- **Decision:** Document that Hands executes a validated inbox pointer immediately when `hands_action` is `execute_handoff`, and idles only on `idle`, `idle_wait_for_brain_chat`, or the fail-closed relay codes. Bump the shipped prompt to `10.0.1` and regenerate the harness bundles.
+- **Consequences:** Discovery and Step 9 turns continue from the returned `hands_action` without a Manager ferry step. Manual Courier discovery still returns only the report path.
+- **Rollback:** Restore the previous fragment and executor wording, set the version back to `10.0.0`, and regenerate `system-prompt.md` and the harness bundles.
+
 ## [2026-12-27] ADR-007: One canonical system prompt (`v10.0.0`)

 - **Context:** Dual-mode assembly kept `system-prompt.md` and `system-prompt.manual.md` in sync by filtering mode blocks. That split drifted from the live `manual | relay` topology and left stage artifacts in the release set.
diff --git a/prompts/README.md b/prompts/README.md
index 115252e..32e682b 100644
--- a/prompts/README.md
+++ b/prompts/README.md
@@ -147,9 +147,9 @@ assembler to a temp path and compares the result to the committed
 `system-prompt.md`. Run it before any commit to confirm the fragments (the
 true source of truth) and the generated file are in sync.

-## Current Prompt Contract (`v10.0.0`)
+## Current Prompt Contract (`v10.0.1`)

-Shipped `<system_version>` is `10.0.0`. One `system-prompt.md` serves Manual Courier and Brain ACP Chat Relay. Grounded Phase 1.5 brainstorming emits the winning option's Step 3 Markdown Blueprint in the same turn, then pauses once at Step 4. If codebase context is absent, the Brain still halts for Discovery first. Self-improvement scans may also read `tasks/.sessions/friction-sensors.jsonl` and call `build_retrospective_digest` after an explicit retrospective trigger.
+Shipped `<system_version>` is `10.0.1`. One `system-prompt.md` serves Manual Courier and Brain ACP Chat Relay. Grounded Phase 1.5 brainstorming emits the winning option's Step 3 Markdown Blueprint in the same turn, then pauses once at Step 4. If codebase context is absent, the Brain still halts for Discovery first. Self-improvement scans may also read `tasks/.sessions/friction-sensors.jsonl` and call `build_retrospective_digest` after an explicit retrospective trigger.

 Step 0.7 voice-to-text normalization strips fillers, hesitations, and false starts, resolves mid-sentence backtracking, and restores canonical English technical tokens in backticks before translation. Non-English, mixed-language, and voice-dictated input stays always-English and loads `prompt-refactor`, except standalone English approval literals.

diff --git a/prompts/fragments/01-system_version.md b/prompts/fragments/01-system_version.md
index d9d0537..b3f39e8 100644
--- a/prompts/fragments/01-system_version.md
+++ b/prompts/fragments/01-system_version.md
@@ -1 +1 @@
-<system_version>10.0.0</system_version>
+<system_version>10.0.1</system_version>
diff --git a/prompts/fragments/09-hands_protocols.md b/prompts/fragments/09-hands_protocols.md
index a25ef4e..4023e90 100644
--- a/prompts/fragments/09-hands_protocols.md
+++ b/prompts/fragments/09-hands_protocols.md
@@ -17,11 +17,11 @@
 </execution_phase>

   <summary_phase>
-    HANDS INSTRUCTION: Once the report is generated, STOP. Do not implement anything.
+    HANDS INSTRUCTION: Once the report is generated, do not implement anything from this discovery task.
     Compile all discovery context (notes, directory tree, graph analysis, signatures, and source slices) into ONE single report file under `context-reports/` using `custom_context.read_source_files`. Do NOT create separate tree, graph, or signature report files, and do NOT print findings prose or a `Context-Paths` manifest in chat.
     Manual Courier Mode: reply to the Manager with ONLY one line naming that single file path:
     ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.``
-    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context. Follow the returned relay["hands_action"]: if execute_handoff, execute the exported inbox pointer immediately; if idle or idle_wait_for_brain_chat, stop and wait for Brain ACP Chat.
 </summary_phase>
 </hands_discovery_task>
 ```
@@ -105,7 +105,7 @@

   <summary_phase>
     HANDS INSTRUCTION:
-    1. If you HALTED after discovery (architecture mismatch): STOP. Do not implement anything. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report."
+    1. If you HALTED after discovery (architecture mismatch): Do not implement anything from this task. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report." After that `brain_turn` returns, follow relay["hands_action"]: execute_handoff executes the exported pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
     2. If implementation completed successfully: Follow the standard finalization sequence — before calling `lint_task_file`, review every `## Acceptance Criteria` and `## Definition of Done` checkbox in the active task file against the `## Verification Evidence` you just recorded. Check `- [x]` any item that is genuinely satisfied by that evidence NOW, in this summary phase — do NOT defer box-checking to a separate closure task. If any item is not yet satisfied, do not check it, and do not proceed to lint/staging until you resolve why. Then call the `lint_task_file` MCP tool (from the `lint` server) on the active task file. If lint fails, fix the structural issues before proceeding.
      2b. Parallel check: inspect `git diff --cached --name-only` (read-only). If files outside your task are staged, call `custom_context_unstage_files` with exactly those files first — never stage or carry another task's files.
      3. Execute the atomic QA transition:
diff --git a/prompts/fragments/11-execution_workflow.md b/prompts/fragments/11-execution_workflow.md
index a90641a..3e1cae5 100644
--- a/prompts/fragments/11-execution_workflow.md
+++ b/prompts/fragments/11-execution_workflow.md
@@ -6,7 +6,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Read AGENTS.md, load `code-search`, follow graph-first order (check coverage/staleness -> build/query graph & trace connections -> extract AST signatures -> slice only narrowed `#Lstart-end` files), verify environment, and formulate technical hypotheses.
    - Compile notes, directory tree, graph analysis, signatures, and `#Lstart-end` source slices into ONE self-contained report file under `context-reports/` via ONE `custom_context.read_source_files` call; do not write separate tree, graph, or signature report files.
    - In Manual Courier Mode the Manager receives only one path line to copy and send to the external Brain: ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` No `Context-Paths` manifest is emitted in Manual Mode.
-   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context. After brain_turn returns, follow relay["hands_action"] (execute_handoff executes the exported inbox pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).
    - 1.5. **Task Number Pre-Assignment Validation**: Before the Orchestrator assigns a task number to any new task, it MUST instruct the Hands to load the `kanban-lifecycle` skill and execute its documented next-ID discovery method exactly as written there — no command is duplicated here to prevent drift between this system prompt and the skill's canonical implementation. The Orchestrator MUST use that reported number. The Orchestrator is STRICTLY FORBIDDEN from guessing or pre-assigning task numbers without this validation step.

 2. **Step 2: Conditional Brainstorming Check (Orchestrator)**
@@ -49,7 +49,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - After the Hands verifies the approval literal, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`. Planner MCP pacing, ZAC, and the approval-literals guard stay intact. There is no LiteLLM automatic mode.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
-   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
+   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate. In Relay Mode, after chaining Step 9 via brain_turn, Hands follows the returned relay["hands_action"] (execute_handoff executes the exported handoff immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 **Planner MCP and daily pacing.** The Planner singleton runs at `127.0.0.1:8108` and reads `tasks/` Markdown as the single source of truth; it never replaces the Kanban files. Use it at six moments: when the Manager says start today's work — in any language, including "کار امروز رو شروع کنیم" — call `sprint_daily_agenda` before touching a task file; to take work, call `claim_next(project_root, task_id)` instead of moving the file by hand, and report a refusal with its stated reason instead of bypassing it; **when the Manager approves a plan, call `schedule_tasks(project_root, "id:estimate:deadline[:deps[:milestone]], …")` so the estimate and deadline land in the task headers, and never hand-edit those header lines** — a stray character there silently removes the task from the Planner's capacity and timeline; to size the day, `plan_status` and `qa_budget` (one unresolved review is the ceiling); to close work, `sprint_check_daily_quota`, and when it returns `DAILY_QUOTA_REACHED`, present `sprint_stats` and stop claiming for the day. If the server is unreachable, fall back to the Kanban workflow and say so plainly — never stall waiting for it.
 </execution_workflow>
diff --git a/scripts/web-shell-mobile.js b/scripts/web-shell-mobile.js
index 6cc83a0..310d3b1 100644
--- a/scripts/web-shell-mobile.js
+++ b/scripts/web-shell-mobile.js
@@ -133,7 +133,7 @@
    * - Explicit screen orientation ("portrait" or "landscape") overrides
    *   width < height so a soft keyboard shrinking innerHeight in portrait
    *   never switches to landscape font sizing.
-   * - Portrait phones get 12px, landscape phones get 14px.
+   * - Portrait phones get 14px, landscape phones get 15px.
    *
    * @param {{width: number, height: number, coarse: boolean, orientation?: string | null}} viewport
    * @returns {number | null} Font size in px, or null for no change.
diff --git a/system-prompt.md b/system-prompt.md
index 41d3ee5..1dc65a2 100644
--- a/system-prompt.md
+++ b/system-prompt.md
@@ -1,4 +1,4 @@
-<system_version>10.0.0</system_version>
+<system_version>10.0.1</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -251,11 +251,11 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu
 </execution_phase>

   <summary_phase>
-    HANDS INSTRUCTION: Once the report is generated, STOP. Do not implement anything.
+    HANDS INSTRUCTION: Once the report is generated, do not implement anything from this discovery task.
     Compile all discovery context (notes, directory tree, graph analysis, signatures, and source slices) into ONE single report file under `context-reports/` using `custom_context.read_source_files`. Do NOT create separate tree, graph, or signature report files, and do NOT print findings prose or a `Context-Paths` manifest in chat.
     Manual Courier Mode: reply to the Manager with ONLY one line naming that single file path:
     ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.``
-    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+    Relay Mode: feed that report path through `brain_turn(context_paths=[...])`. The Manager never ferries context. Follow the returned relay["hands_action"]: if execute_handoff, execute the exported inbox pointer immediately; if idle or idle_wait_for_brain_chat, stop and wait for Brain ACP Chat.
 </summary_phase>
 </hands_discovery_task>
 ```
@@ -373,7 +373,7 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu

   <summary_phase>
     HANDS INSTRUCTION:
-    1. If you HALTED after discovery (architecture mismatch): STOP. Do not implement anything. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report."
+    1. If you HALTED after discovery (architecture mismatch): Do not implement anything from this task. Manual Courier Mode outputs ONLY the single saved `context-reports/<file>.md` path for the Manager to send to the external Brain (no manifest, no verbose summary), then outputs exactly: "Discovery complete but architecture mismatch detected. Context report ready for the external Brain." Relay Mode feeds that report through `brain_turn(context_paths=[...])` and outputs exactly: "Discovery complete but architecture mismatch detected. Revised-plan `brain_turn` chained with the discovery report." After that `brain_turn` returns, follow relay["hands_action"]: execute_handoff executes the exported pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
     2. If implementation completed successfully: Follow the standard finalization sequence — before calling `lint_task_file`, review every `## Acceptance Criteria` and `## Definition of Done` checkbox in the active task file against the `## Verification Evidence` you just recorded. Check `- [x]` any item that is genuinely satisfied by that evidence NOW, in this summary phase — do NOT defer box-checking to a separate closure task. If any item is not yet satisfied, do not check it, and do not proceed to lint/staging until you resolve why. Then call the `lint_task_file` MCP tool (from the `lint` server) on the active task file. If lint fails, fix the structural issues before proceeding.
      2b. Parallel check: inspect `git diff --cached --name-only` (read-only). If files outside your task are staged, call `custom_context_unstage_files` with exactly those files first — never stage or carry another task's files.
      3. Execute the atomic QA transition:
@@ -512,7 +512,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - Read AGENTS.md, load `code-search`, follow graph-first order (check coverage/staleness -> build/query graph & trace connections -> extract AST signatures -> slice only narrowed `#Lstart-end` files), verify environment, and formulate technical hypotheses.
    - Compile notes, directory tree, graph analysis, signatures, and `#Lstart-end` source slices into ONE self-contained report file under `context-reports/` via ONE `custom_context.read_source_files` call; do not write separate tree, graph, or signature report files.
    - In Manual Courier Mode the Manager receives only one path line to copy and send to the external Brain: ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` No `Context-Paths` manifest is emitted in Manual Mode.
-   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context.
+   - In Relay Mode the Hands feeds that report back through `brain_turn(context_paths=[...])`. The Manager never ferries context. After brain_turn returns, follow relay["hands_action"] (execute_handoff executes the exported inbox pointer immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).
    - 1.5. **Task Number Pre-Assignment Validation**: Before the Orchestrator assigns a task number to any new task, it MUST instruct the Hands to load the `kanban-lifecycle` skill and execute its documented next-ID discovery method exactly as written there — no command is duplicated here to prevent drift between this system prompt and the skill's canonical implementation. The Orchestrator MUST use that reported number. The Orchestrator is STRICTLY FORBIDDEN from guessing or pre-assigning task numbers without this validation step.

 2. **Step 2: Conditional Brainstorming Check (Orchestrator)**
@@ -555,7 +555,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
    - After the Hands verifies the approval literal, records Step 1 verdicts, and passes any required full-suite closure test gate, the Hands sets status `closed`, updates the `**File:**` header, moves the file with `git mv`, then calls `custom_context_commit_and_clean_task`. Planner MCP pacing, ZAC, and the approval-literals guard stay intact. There is no LiteLLM automatic mode.

 9. **Step 9: Next Task Transition (Sprint Strategist)**
-   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate.
+   - Sprint Strategist verifies backlog priority and immediately initiates Step 1 on the next sprint candidate. In Relay Mode, after chaining Step 9 via brain_turn, Hands follows the returned relay["hands_action"] (execute_handoff executes the exported handoff immediately; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 **Planner MCP and daily pacing.** The Planner singleton runs at `127.0.0.1:8108` and reads `tasks/` Markdown as the single source of truth; it never replaces the Kanban files. Use it at six moments: when the Manager says start today's work — in any language, including "کار امروز رو شروع کنیم" — call `sprint_daily_agenda` before touching a task file; to take work, call `claim_next(project_root, task_id)` instead of moving the file by hand, and report a refusal with its stated reason instead of bypassing it; **when the Manager approves a plan, call `schedule_tasks(project_root, "id:estimate:deadline[:deps[:milestone]], …")` so the estimate and deadline land in the task headers, and never hand-edit those header lines** — a stray character there silently removes the task from the Planner's capacity and timeline; to size the day, `plan_status` and `qa_budget` (one unresolved review is the ceiling); to close work, `sprint_check_daily_quota`, and when it returns `DAILY_QUOTA_REACHED`, present `sprint_stats` and stop claiming for the day. If the server is unreachable, fall back to the Kanban workflow and say so plainly — never stall waiting for it.
 </execution_workflow>
diff --git a/tests/test_prompt_sync.py b/tests/test_prompt_sync.py
index 288c5bc..c3e8dea 100644
--- a/tests/test_prompt_sync.py
+++ b/tests/test_prompt_sync.py
@@ -56,7 +56,7 @@ def test_shipped_version_is_expected_minor_bump():
     shipped = re.search(
         r"<system_version>(.*?)</system_version>", _read(SHIPPED)
     ).group(1)
-    assert shipped == "10.0.0"
+    assert shipped == "10.0.1"


 def test_shipped_prompt_documents_context_path_line_ranges():
@@ -499,7 +499,8 @@ def test_executor_contains_full_dto_mandate():

 def test_shipped_prompt_version_is_10_0_0():
     prompt = _read_shipped_prompt_for_approval_contract()
-    assert "10.0.0" in prompt
+    assert "10.0.1" in prompt
+    assert "10.0.0" not in prompt
     assert "9.106.0" not in prompt


@@ -828,7 +829,7 @@ def test_unified_brain_turn_topology():
 def test_manual_prompt_courier_and_fenced_xml():
     """The unified prompt is a fenced courier-plus-relay artifact with no MODE tags."""
     shipped = _read(SHIPPED)
-    assert "<system_version>10.0.0</system_version>" in shipped
+    assert "<system_version>10.0.1</system_version>" in shipped
     assert "<!--MODE:" not in shipped
     assert "<!--/MODE:" not in shipped
     assert "Executive Technical Output Contract" in shipped
@@ -1691,7 +1692,7 @@ def test_self_improvement_sensor_and_workspace_body_file_contract():
     fragment_21 = _read(REPO / "prompts" / "fragments" / "21-self_improvement_protocol.md")
     shipped = _read(SHIPPED)
     for text in (fragment_01, shipped):
-        assert "<system_version>10.0.0</system_version>" in text
+        assert "<system_version>10.0.1</system_version>" in text
     for text in (fragment_21, shipped):
         assert "tasks/.sessions/friction-sensors.jsonl" in text
         assert "tasks/.sessions/hq-sensor-exports.jsonl" in text
@@ -1796,7 +1797,7 @@ def _copy_prompt_tree(tmp_path: Path) -> Path:
 def test_unified_system_prompt_retires_dual_mode_and_stages(tmp_path):
     """Unified prompt contract: one artifact, no mode tags, no stage twin.

-    Happy: fragment and shipped prompt declare 10.0.0, the shipped prompt
+    Happy: fragment and shipped prompt declare 10.0.1, the shipped prompt
     carries zero MODE tags, and ``--check`` exits 0.
     Boundary: the manual twin, stage manifest, and stage artifacts are gone,
     and Prompt Composer fetches only ``system-prompt.md``.
@@ -1807,8 +1808,8 @@ def test_unified_system_prompt_retires_dual_mode_and_stages(tmp_path):
     """
     fragment = _read(FRAGMENT_01)
     shipped = _read(SHIPPED)
-    assert "<system_version>10.0.0</system_version>" in fragment
-    assert "<system_version>10.0.0</system_version>" in shipped
+    assert "<system_version>10.0.1</system_version>" in fragment
+    assert "<system_version>10.0.1</system_version>" in shipped
     assert "<!--MODE:" not in shipped
     assert "<!--/MODE:" not in shipped
     check = subprocess.run(
@@ -1890,3 +1891,71 @@ def test_assembler_check_runs_from_outside_repo_cwd(tmp_path):
     assert result.returncode == 0, result.stderr
     assert "check: system-prompt.md is current" in result.stdout
     assert assemble_system_prompt.REPO_ROOT == REPO
+
+
+def test_relay_execute_handoff_continuation_and_closure_gate_documented():
+    """Relay continuation and the canonical closure pytest gate must be documented.
+
+    Happy: executor, both Hands fragments, and the assembled prompt name
+    ``execute_handoff``. The discovery fragment no longer orders an
+    unconditional stop before the Relay ``brain_turn``. Conventions name
+    the full ``uv run`` closure command, and the global workflow fragment
+    does not hardcode the repository-specific pytest invocation.
+    """
+    executor = _read(EXECUTOR)
+    fragment_09 = _read(FRAGMENT_09)
+    fragment_11 = _read(REPO / "prompts" / "fragments" / "11-execution_workflow.md")
+    shipped = _read(SHIPPED)
+    conventions = _read(REPO / "docs" / "conventions.md")
+    for text in (executor, fragment_09, fragment_11, shipped):
+        assert "execute_handoff" in text
+    assert "Once the report is generated, STOP." not in fragment_09
+    assert "architecture mismatch): STOP." not in fragment_09
+    assert "python -m pytest tests/ -q" not in fragment_11
+    assert "python -m pytest tests/ -q" not in shipped
+    assert (
+        "rtk test uv run --offline --project mcp-context-server --with pytest "
+        "--with agent-client-protocol==0.12.1 python -m pytest tests/ -q"
+    ) in conventions
+
+
+def test_mcp_lint_server_tests_do_not_poison_sys_modules_server_and_mobile_font_docs_match():
+    """Lint tests must not shadow ``server``, and mobile font docs must match code.
+
+    Happy: a fresh interpreter can import the lint regression module without
+    placing ``server`` in ``sys.modules`` or the lint directory on ``sys.path``.
+    Boundary: invoking the archive-path lint case still leaves the lint server
+    registered only as ``mcp_lint_server_under_test``.
+    Boundary: the mobile helper comment and the phone docs state the live
+    14px portrait and 15px landscape defaults, not the stale 12px/14px pair.
+    """
+    lint_test = REPO / "mcp-lint-server" / "tests" / "test_deleted_skill_refs.py"
+    lint_dir = REPO / "mcp-lint-server"
+    probe = (
+        "import importlib.util, sys, tempfile\n"
+        "from pathlib import Path\n"
+        f"path = Path({str(lint_test)!r})\n"
+        "spec = importlib.util.spec_from_file_location('lint_deleted_skill_refs_probe', path)\n"
+        "mod = importlib.util.module_from_spec(spec)\n"
+        "sys.modules[spec.name] = mod\n"
+        "spec.loader.exec_module(mod)\n"
+        "with tempfile.TemporaryDirectory() as tmp_dir:\n"
+        "    mod.test_archive_path_excluded_for_deleted_skill(Path(tmp_dir))\n"
+        "assert 'server' not in sys.modules\n"
+        "assert 'mcp_lint_server_under_test' in sys.modules\n"
+        f"assert {str(lint_dir)!r} not in sys.path\n"
+    )
+    result = subprocess.run(
+        [sys.executable, "-c", probe],
+        cwd=REPO,
+        capture_output=True,
+        text=True,
+        check=False,
+    )
+    assert result.returncode == 0, result.stderr
+    mobile = _read(REPO / "scripts" / "web-shell-mobile.js")
+    docs = _read(REPO / "docs" / "web-shell.md")
+    assert "Portrait phones get 12px" not in mobile
+    assert "Portrait phones get 14px, landscape phones get 15px." in mobile
+    assert "12px in portrait, 14px in landscape" not in docs
+    assert "14px in portrait, 15px in landscape" in docs
diff --git a/tests/test_zed_acp.py b/tests/test_zed_acp.py
index 3efbdd2..65ba424 100644
--- a/tests/test_zed_acp.py
+++ b/tests/test_zed_acp.py
@@ -964,9 +964,10 @@ def test_llm_txt_global_upgrade_workflow_shell_safety(tmp_path: Path) -> None:


 def test_llm_txt_synced_for_v9_106_0_and_tri_mode_relay_cutover() -> None:
-    """LLM.txt must cite 10.0.0 and document relay token, mode, and drift checks."""
+    """LLM.txt must cite 10.0.1 and document relay token, mode, and drift checks."""
     text = (REPO / "LLM.txt").read_text(encoding="utf-8")
-    assert "10.0.0" in text
+    assert "10.0.1" in text
+    assert "10.0.0" not in text
     assert "9.106.0" not in text
     assert "9.105.0" not in text
     assert "9.104.2" not in text
```
<!-- END_GIT_DIFF -->

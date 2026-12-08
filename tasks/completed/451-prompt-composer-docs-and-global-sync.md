# Task 451: Prompt Composer, Docs Reconciliation, and Global Sync

**File:** `tasks/qa/451-prompt-composer-docs-and-global-sync.md`
**Source:** orchestrator
**Type:** feature
**Status:** in-progress
**Submitted:** 2026-12-07T10:08:03Z
**Started:** 2026-12-07T09:05:31Z

## Source Context

### Variant A: Orchestrator (`**Source:** orchestrator`)

## Goal

Update `tools/prompt-composer` to fetch `system-prompt.manual.md` by default with a manual/automatic mode switcher, reconcile `AGENTS.md`, `LLM.txt`, `docs/{architecture,brain-bridge,compaction,openchamber}.md`, and `skill-templates/brain-orchestration/SKILL.md` with the dual-mode switch and current versions, and verify and sync global `~/.config/opencode/` artifacts.

## Blueprint Reference

Task 3 of the approved Option O1 blueprint. Preceding tasks delivered dual-mode prompt assembly and the code-backed `.opencode/cognitive-mode.json` switch. Execution is in Manual AI Studio Relay Mode: no `brain_turn` calls.

## Manager's Notes

- Manual AI Studio Relay Mode is active by default. Do NOT call `brain_turn`.
- Native `edit`/`write` only for repo files; no python/sed/heredoc file writes.
- Keep `.opencode/STOP_GOAL` intact.
- Preserve the exact substring `"QA/review chained via \`brain_turn\`"` inside `AGENTS.md` Automatic Mode notification branch.
- Never write task numbers into `AGENTS.md`, `skill-templates/`, or live prompt-facing prose.
- Keep `skill-templates/brain-orchestration/SKILL.md` fully project-agnostic and portable, with no HQ-only repo paths.
- Zero banned reasoning-extraction phrases in any edited file.
- Global `~/.config/opencode/` sync requires external-directory permission; if denied, report drift and copy commands instead of writing.
- Never restart `mcp-*` or `zen-bridge` systemd units autonomously; surface the Manager restart command instead.
- Claim via `claim_next` first; only on a quota refusal use the Manager's explicit `"proceed with Task 3"` authorization via `git mv` + header update + `sync_task_times`.

## Local TODOs

- [x] Create and claim the Kanban file
- [x] Write RED tests first in prompt-sync and brain-orchestration-skill suites
- [x] Update prompt-composer HTML, README, and DECISIONS
- [x] Reconcile AGENTS.md and docs
- [x] Update LLM.txt and brain-orchestration skill
- [x] Verify repo gates and update CHANGELOG
- [x] Global `~/.config/opencode/` sync audit

## Acceptance Criteria

- [x] (1) `tools/prompt-composer/index.html` defaults to `system-prompt.manual.md`, includes a persisted manual/automatic switcher for `system-prompt.md`, and `README.md` + `DECISIONS.md` reflect the actual tool rather than stale fragment-assembly wording.
- [x] (2) `AGENTS.md` and `docs/{architecture,brain-bridge}.md` reconcile Manual AI Studio Courier Mode (`manual` default via `.opencode/cognitive-mode.json`) with preserved Automatic Mode (`brain_turn`), while keeping `"QA/review chained via \`brain_turn\`"` intact.
- [x] (3) `docs/compaction.md` reconciles the `1000000` window with `120000`/`160000` thresholds from `.opencode/smart-compact.jsonc`, and `docs/openchamber.md` carries `2.4.2` / `2.8.1` with `@openchamber/web@2.9.0` noted as latest.
- [x] (4) `LLM.txt` syncs `system-prompt.manual.md` and `.opencode/cognitive-mode.json`, and `skill-templates/brain-orchestration/SKILL.md` stays portable while documenting the dual-mode switch.
- [x] (5) New RED-then-GREEN assertions in `tests/test_prompt_sync.py` and `tests/test_brain_orchestration_skill.py`, `scripts/check_docs_sync.py`, `assemble_system_prompt.py --check`, and `lint_task_file` pass.
- [x] (6) `~/.config/opencode/` global sync is verified via `cmp`/`diff`, or drift and copy commands are cleanly reported if external directory writes are skipped; Manager restart command is listed.

## Verification Evidence

- **Test command:** rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette --with pathspec python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_brain_orchestration_skill.py tests/test_brain_bridge.py tests/test_brain_preflight.py tests/test_mcp_servers.py tests/test_agent_facing_tool_outputs.py tests/test_tool_catalog_truth.py tests/test_agent_tool_gate.py tests/test_executor_recovery_gate.py tests/test_input_validation_pipeline.py -q
- **Expected result:** All targeted suites pass; exit code 0
- **Actual result:** `622 passed, 22 warnings in 15.97s`
- **Exit code:** `0`
- **RED run (Step 2, before doc/HTML/skill edits):** `rtk test uv run --with pytest --with pyyaml python -m pytest tests/test_prompt_sync.py tests/test_brain_orchestration_skill.py -q` → `3 failed, 89 passed in 1.14s`, exit `1`. The three failures are exactly `test_prompt_composer_defaults_to_manual_prompt`, `test_docs_reconcile_dual_mode_switch`, and `test_skill_documents_code_backed_dual_mode`.
- **Docs sync:** `python3 scripts/check_docs_sync.py` → `docs-sync: OK`, exit `0`.
- **Prompt freshness:** `python3 scripts/prompt-build/assemble_system_prompt.py --check` → `check: full prompt, manual prompt and 8 stage artifacts are current`, exit `0`.
- **Prompt-sync check:** `lint_system_prompt_sync` → system-prompt in sync; 2 known pre-existing D4 warnings (`09-hands_protocols.md`, `DECISIONS.md`).
- **Banned-phrase gate:** `grep -rnE 'reasoning_log|write down your analysis|step-by-step|chain-of-thought|show your work|explain your reasoning|reveal your reasoning|walk me through your thinking|reproduce your internal reasoning' prompts/fragments agents system-prompt.md system-prompt.manual.md skill-templates/prompt-refactor` → exit `1` (0 matches).
- **Lint:** `lint_task_file` passed on the active task file.
- **Global sync:** `~/.config/opencode/system-prompt.md`, `system-prompt.manual.md`, `build/stage-prompts/system-prompt.*.md` (8), `agents/cognitive-executor.md`, `agents/cognitive-discovery.md`, all skills, `mcp-brain-bridge/*.py`, `mcp-context-server/*.py` byte-identical; `agents/` holds only its two agent files; no skills-root README/DECISIONS. No `mcp-*` / `zen-bridge` restart performed. Manager restart command: `systemctl --user restart mcp-brain mcp-context`.
- **RED run (Step 2, before doc/HTML/skill edits):** `rtk test uv run --with pytest --with pyyaml python -m pytest tests/test_prompt_sync.py tests/test_brain_orchestration_skill.py -q` → `3 failed, 89 passed in 1.14s`, exit `1`. The three failures are exactly `test_prompt_composer_defaults_to_manual_prompt`, `test_docs_reconcile_dual_mode_switch`, and `test_skill_documents_code_backed_dual_mode`.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** A stale prompt URL or mode key breaks the composer for existing `localStorage` projects; a broken exact literal in `AGENTS.md` fails prompt-sync; an HQ-only path in the portable skill breaks portability tests; global copy drift leaves installed artifacts stale.
- **Rollback plan:** Restore the affected files from their prior contents, rebuild prompt artifacts with the assembler, re-run the targeted suites, and leave service restarts to the Manager.

---

## Execution Log & Reasoning

Execution in Manual AI Studio Relay Mode; no `brain_turn` was called and `.opencode/STOP_GOAL` stayed intact. Four parallel discovery agents mapped the prompt-composer tool, LLM/docs surfaces, AGENTS.md, and test/skill contracts before edits. All repo edits used native `edit`/`write`.

**Step 1 — Task file.** `NEXT_ID=451`, zero backlog collision, canonical orchestrator template, `lint_task_file` passed, `claim_next` claimed; header synced to `tasks/in-progress/`. No quota override was needed.

**Step 2 — RED first.** `test_prompt_composer_defaults_to_manual_prompt`, `test_docs_reconcile_dual_mode_switch`, and `test_skill_documents_code_backed_dual_mode` failed on unmodified sources. Later test adjustments only narrowed an over-broad negative check; no test was weakened.

**Step 3 — Prompt Composer.** Replaced `SYSTEM_PROMPT_URL` with `SYSTEM_PROMPT_URLS.{manual,automatic}`; manual loads `system-prompt.manual.md`, automatic loads `system-prompt.md`. Added a persisted per-project `prompt-mode` defaulting to `manual`, a `form-select` mode switcher wired to `onPromptModeChange()`, legacy-safe reads, and a refetch that reports mode and KB. README now describes the real standalone web tool; ADR-002 records the contract.

**Step 4 — AGENTS + docs.** `AGENTS.md` documents `.opencode/cognitive-mode.json`, `COGNITIVE_MODE`, `MODE_LOCKED_MANUAL`, `system-prompt.manual.md`, dual-mode context feeding, and both Manual/Automatic notifications. The exact `"QA/review chained via \`brain_turn\`"` sentence remains intact. `docs/architecture.md` splits Manual external courier vs Automatic Brain Bridge, `system-prompt.manual.md`, `system-prompt.md`, `--mode`, `MODE_LOCKED_MANUAL`, `--check`. `docs/brain-bridge.md` removes the stale `Hands invokes brain_turn directly` contradiction, explains `MODE: MANUAL`/`MODE: AUTOMATIC`, adds `COGNITIVE_MODE`, and notes `MODE_LOCKED_MANUAL`. `docs/compaction.md` reconciles `contextWindowTokens` `1000000` + `warnAtTokens` `120000` + `emergencyAtTokens` `160000`, removes the 200k/1M conflict, notes `STOP_GOAL`/`goal_block`. `docs/openchamber.md` updates `2.4.2` / `2.8.1`, `@openchamber/web` `2.9.0` latest. `docs/README.md` + `docs/DECISIONS.md` synced; ADR-010 recorded.

**Step 5 — LLM.txt + portable skill.** `LLM.txt` installs `system-prompt.manual.md`, `.opencode/cognitive-mode.json`, `COGNITIVE_MODE`, corrects stage artifacts to `~/.config/opencode/build/stage-prompts/`, and verifies `8` artifacts; `system-prompt.manual.md` and `.opencode/cognitive-mode.json` noted. `brain-orchestration/SKILL.md` documents `manual`/`automatic`, external courier vs MCP bridge, `MODE_LOCKED_MANUAL`, no HQ-only paths. README + ADR-009 recorded. Both `code-search` and `prompt-refactor` global copies synced in Step 450; re-synced everything in Step 7.

**Step 6 — Verification.** Full targeted `rtk test` → 622 passed. `check_docs_sync` OK; `assemble_system_prompt.py --check` current; `lint_system_prompt_sync` in sync with 2 known pre-existing D4 warnings; banned-phrase grep clean; `lint_task_file` passed. CHANGELOG appended under `[Unreleased]` → `### Added`. No version bump taken since this is an additive platform change on `[Unreleased]`, and no `system-prompt.md` edit was made. Skip record: no FastAPI app in scope; python-fastapi loaded for tooling-gate discipline; pytest + repo checks apply.

**Step 7 — Global sync.** `~/.config/opencode/system-prompt.md`, `system-prompt.manual.md`, `build/stage-prompts/system-prompt.*.md` (8), `agents/cognitive-executor.md`, `agents/cognitive-discovery.md`, `skills/*`, `mcp-brain-bridge/*.py`, `mcp-context-server/*.py` copied and byte-verified with `cmp`. `agents/` holds only two `.md` files; no root `README.md`/`DECISIONS.md` in skills; no stray agents docs. No service restarts performed. Manager restart command: `systemctl --user restart mcp-brain mcp-context`. (No external-directory denial occurred; writes succeeded.)

**Pre-existing notes (not introduced here):** `lint_system_prompt_sync` carries 2 known D4 warnings; pytest shows 22 warnings; repo test-suite full run not re-run beyond the targeted suite. No `git add`, `git commit`, `git checkout`, or `git push` was run; `git mv` only for Kanban.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/AGENTS.md b/AGENTS.md
index 0eda49f..1743b4d 100644
--- a/AGENTS.md
+++ b/AGENTS.md
@@ -29,7 +29,7 @@ This repository is the Headquarters for the Cognitive Lead AI multi-agent system
 - **Don't** edit `system-prompt.md` without updating the version identifier.
   -> **Do** increment the version inside `<system_version>` at the very top of `system-prompt.md`, update the active task file in `tasks/`, and log a formal entry in `CHANGELOG.md`.
 - **Don't** dump raw, multi-thousand-line files inline into the chat or rely on human copy-paste ferrying.
-  -> **Do** generate structured context reports via `custom_context`, extract targeted line ranges (`#Lstart-end`), and feed them directly into `brain_turn(context_paths=[...])`.
+  -> **Do** generate structured context reports via `custom_context`, extract targeted line ranges (`#Lstart-end`), and feed them directly into `brain_turn(context_paths=[...])` in Automatic Mode. In Manual Mode, paste the saved `context-reports/*.md` path and its Context-Paths manifest into the external Brain instead.
 - **Do** keep technical English inside: translate user non-English input to technical English immediately upon ingestion, before planning or task generation.
 - **Do** run all MCP servers under the Universal Code Mode Policy (`codemode: true` default): route every MCP tool call through the `execute` runtime as `tools.<server>.<tool>`.
 - **Don't** create monolithic state files like `TODO.md` or `STATE.md`.
@@ -50,7 +50,7 @@ This repository is the Headquarters for the Cognitive Lead AI multi-agent system
 - **Don't** carry over assumptions, partial results, or architectural hypotheses from a previous task.
   -> **Do** flush context and treat every task as contextually independent (Buffer Isolation directive in validation-phase). Flushing covers working execution assumptions only — the Brain session thread persists across tasks under the active session ID (`brain_turn(session_id=...)`), so conversational context survives task boundaries while each task is still judged on its own evidence.
 - **Don't** execute raw, informal, or non-English prompts directly.
-  -> **Do** ALWAYS process through the Input Validation Pipeline first: Validate → Translate → Enrich → Refactor → Execute. If the input is unclear, HALT and request clarification. NEVER proceed to task generation with unvalidated input. (Note: If you receive a standard XML task block, skip this and execute normally).
+  -> **Do** ALWAYS process through the Input Validation Pipeline first: Validate → Translate → Enrich → Refactor → Execute. If the input is unclear, HALT and request clarification. NEVER proceed to task generation with unvalidated input. In Manual Mode the external Brain runs Step 0 in chat; in Automatic Mode the Hands feeds direct input to a `brain_turn` planning round. (Note: If you receive a standard XML task block, skip this and execute normally).
 - **Don't** attempt to resolve cross-disciplinary ambiguity within a single persona.
   -> **Do** trigger the Multi-Agent Brainstorming Loop if the Manager explicitly requests brainstorming or a task exhibits cross-disciplinary ambiguity. Interpret the `<brainstorming_session>` results in backlog tasks as non-functional guidelines that govern execution.
 - **Don't** skip the execution workflow for trivial, single-file changes.
@@ -89,6 +89,7 @@ You MUST strictly adhere to these exact paths. Do not create duplicates elsewher
 - **Agent Skills:** `.opencode/skills/<skill-name>/SKILL.md` (Local workspace)
 - **Active Tasks:** `tasks/backlog/<task-number>-<name>.md` (backlog), `tasks/in-progress/`, `tasks/qa/`, `tasks/completed/`, `tasks/archive/`
 - **Bundle Tool:** `bundle_tasks` MCP tool (`mcp-context-server/server.py`) — deterministic meta-task bundler for `kanban-lifecycle`
+- **Cognitive Mode:** `.opencode/cognitive-mode.json` selects `manual` (default) or `automatic`; `COGNITIVE_MODE` overrides it. Manual Mode uses `system-prompt.manual.md` and an external Brain courier; Automatic Mode uses `system-prompt.md` plus the stage artifacts and the `brain_turn` bridge.

 ## 🛑 HQ-ONLY RULES (cognitive-lead-hq — Local, NOT part of global governance)

@@ -134,6 +135,7 @@ At the start of every task, you MUST call `search_memory` or `list_namespaces` t
 ## 🛑 BRAIN BRIDGE

 - Multi-project root resolution: always pass `project_root` (or set `BRAIN_PROJECT_ROOT` per project launch) when more than one project is active; a bridge log line about falling back to the install dir is a defect report, not a warning to ignore.
+- The code-backed switch in `.opencode/cognitive-mode.json` (`COGNITIVE_MODE` overrides) returns a `MODE_LOCKED_MANUAL` REPORT and disables `brain_turn` while `manual` is active. Set the config to `automatic` or `COGNITIVE_MODE=automatic` to re-enable the bridge.

 ## 🛑 MANDATORY END-OF-TASK SEQUENCE

@@ -147,4 +149,4 @@ When finishing a task, you MUST execute these exact steps in order:
 4. **QA Transition (implementation tasks only):** After successful staging, move the implementation task file from `tasks/in-progress/` to `tasks/qa/` via the explicitly authorized `git mv` — the ONLY autonomous Git operation, reserved for Kanban transitions. Discovery tasks stay in place. Do NOT move the task to `tasks/completed/` at this stage.
 5. **Kanban Metadata Synchronization (mandatory after ANY authorized `git mv`):** After the move, you MUST update the task file's `**File:**` metadata header to the new path. If the move happened AFTER staging, you MUST also re-run `lint_task_file` and call `custom_context_stage_and_inject_diff` again using the NEW task path before notifying the Manager — the re-stage keeps the injected diff and the staging state in sync with the final path. Never notify the Manager with a stale `**File:**` header.
 6. **Closure (Manager-authorized only):** Move the task to `tasks/completed/` and update its status to `closed` ONLY after the Manager explicitly says "Approved for closure" or "Close task"; after that closure move, update the `**File:**` metadata to the new `tasks/completed/` path; then use `custom_context_commit_and_clean_task` as the ONLY commit path.
-7. **Notify Manager:** Read the active task file's `**File:**` path, confirm it is under `tasks/qa/`, and include that actual path in the notification: "Reasoning logged, Git diff injected, QA/review chained via `brain_turn`. Manager, approvals and Relay answers only — no ferrying."
+7. **Notify Manager:** Read the active task file's `**File:**` path and confirm its lane. Automatic Mode notification: "Reasoning logged, Git diff injected, QA/review chained via `brain_turn`. Manager, approvals and Relay answers only — no ferrying." Manual Mode notification: "Reasoning logged, Git diff injected; QA/review prompt ready for the external Brain. Manager, paste the fenced prompt when ready — no autonomous Brain turn."
diff --git a/CHANGELOG.md b/CHANGELOG.md
index d24984f..cfcb2de 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Prompt Composer dual-mode, docs reconciliation, and global sync:** `tools/prompt-composer` now fetches `system-prompt.manual.md` by default with a persisted manual/automatic switcher that toggles `system-prompt.md`, and its README accurately describes the standalone Graphite Desk web tool; `AGENTS.md`, `docs/architecture.md`, `docs/brain-bridge.md`, `docs/compaction.md`, `docs/openchamber.md`, `docs/README.md`, `docs/DECISIONS.md`, `LLM.txt`, and `skill-templates/brain-orchestration/SKILL.md` are reconciled to the code-backed `.opencode/cognitive-mode.json` `manual`/`automatic` switch (`COGNITIVE_MODE` override, `MODE_LOCKED_MANUAL`, `system-prompt.manual.md`, external courier vs Brain Bridge). Compaction prose matches `contextWindowTokens` 1000000 + `warnAtTokens` 120000 + `emergencyAtTokens` 160000, `STOP_GOAL`/`goal_block`, and no 200k-vs-1M contradiction. OpenChamber `2.8.1` (`@openchamber/web`, latest `2.9.0` on npm), OpenCode `2.4.2`. `LLM.txt` installs `system-prompt.manual.md`, `.opencode/cognitive-mode.json`, and stage artifacts under `~/.config/opencode/build/stage-prompts/`. New RED-then-GREEN tests pin composer mode, docs reconciliation, and portable skill content. Verified targeted `rtk test ...` 622 passed, `check_docs_sync`, `assemble_system_prompt.py --check`, `lint_system_prompt_sync`, banned-phrase grep, and `lint_task_file`.
+
 - **Code-backed manual-mode switch and MCP fixes:** `.opencode/cognitive-mode.json` now defaults to `manual` with `COGNITIVE_MODE` as an env override. `mcp-brain-bridge/preflight.py` adds `resolve_cognitive_mode` with env > config > unset precedence and fail-closed manual on invalid input; `brain_turn` returns a `MODE_LOCKED_MANUAL` REPORT with zero provider calls when locked, while unconfigured legacy callers keep the automatic path and `COGNITIVE_MODE=automatic` re-enables the bridge. `agents/cognitive-executor.md` gains a Mechanical Manual Mode Protocol with a batched `custom_context` fast path and fenced QA/review handoffs; `agents/cognitive-discovery.md` uses one or two batched calls by default. `code-search`, task generation, governance audit, and `prompt-refactor` templates document dual-mode behavior, and the banned reasoning-extraction tag is replaced by `<justification>`. `mcp-context-server` adds `#Lstart-end` / `#Lstart-` / `#Lline` source slicing and replaces the substring-based skip count with an explicit renderer flag, fixing the false-skip on bodies containing `> Skipped:`. Living-folder README/DECISIONS in all four slices are synced. Verified RED 17 failed / GREEN targeted suites green and prompt-sync 84 passed.

 - **Dual-mode prompt assembly (`--mode manual|automatic`):** `scripts/prompt-build/assemble_system_prompt.py` now takes `--mode manual|automatic` (default automatic) and `--manual-output` (default `system-prompt.manual.md`). A `_filter_mode_blocks` step keeps only the matching balanced `<!--MODE:...-->` block per fragment and persona slice, and `_assert_resolved` rejects any surviving mode tag. `automatic` regenerates `system-prompt.md` + all eight stage artifacts (bare XML, `brain_turn`); `manual` generates `system-prompt.manual.md` (fenced XML, human courier, Executive Technical Output Contract in `13-constraints.md`). `--check` byte-gates both prompts and every stage artifact. Version bumped 9.98.0 → 9.99.0. Fragments/personas updated with balanced MODE blocks; ADR-004 in `prompts/DECISIONS.md`, ADR-018 in `prompts/fragments/DECISIONS.md`, ADR-005 in `scripts/DECISIONS.md`. Verified full assemble, `--stages`, `--mode manual`, `--check` (exit 0), split round-trip (exit 0), zero MODE-tag leaks, and zero banned reasoning-extraction phrases.
diff --git a/LLM.txt b/LLM.txt
index e40df39..35dfdb6 100644
--- a/LLM.txt
+++ b/LLM.txt
@@ -96,9 +96,11 @@ rm -f ~/.config/opencode/skills/{DECISIONS.md,README.md}
 cp /tmp/cognitive-lead-hq/agents/cognitive-{executor,discovery}.md ~/.config/opencode/agents/
 rm -f ~/.config/opencode/agents/{DECISIONS.md,README.md}
 cp /tmp/cognitive-lead-hq/system-prompt.md ~/.config/opencode/system-prompt.md
-# Stage-scoped prompt artifacts (Stage-aware Brain, task 396).
+cp /tmp/cognitive-lead-hq/system-prompt.manual.md ~/.config/opencode/system-prompt.manual.md
+# Stage-scoped prompt artifacts (Stage-aware Brain); stage files live under build/stage-prompts/.
 cd /tmp/cognitive-lead-hq && python3 scripts/prompt-build/assemble_system_prompt.py --stages
-cp build/stage-prompts/system-prompt.*.md ~/.config/opencode/
+mkdir -p ~/.config/opencode/build/stage-prompts
+cp build/stage-prompts/system-prompt.*.md ~/.config/opencode/build/stage-prompts/

 # 3. Refresh plugin caches so the next start reinstalls from the pushed sources.
 rm -rf ~/.cache/opencode/npm/git-opencode-*-plugin-* ~/.cache/opencode/packages/opencode-*-plugin*
@@ -114,7 +116,7 @@ systemctl --user restart zen-bridge
 diff -q /tmp/cognitive-lead-hq/system-prompt.md ~/.config/opencode/system-prompt.md
 ls -1d ~/.config/opencode/skills/*/ | wc -l          # expect 24
 ls ~/.config/opencode/agents/*.md | wc -l            # expect 2
-ls ~/.config/opencode/system-prompt.*.md | wc -l     # expect 7 (full + 6 stages)
+ls ~/.config/opencode/build/stage-prompts/system-prompt.*.md | wc -l     # expect 8 (stage artifacts)
 systemctl --user is-active mcp-brain mcp-context mcp-lint mcp-memory mcp-planner zen-bridge
 ```

@@ -193,12 +195,17 @@ cp /tmp/cognitive-lead-hq/zen-bridge/{proxy.py,pyproject.toml,README.md,DECISION
    ~/.config/opencode/zen-bridge/
 chmod +x ~/.config/opencode/zen-bridge/proxy.py

-# Preserve system-prompt.md globally for the user's Orchestrator
+# Preserve both system prompts globally for the user's Orchestrator
 cp /tmp/cognitive-lead-hq/system-prompt.md ~/.config/opencode/system-prompt.md
+cp /tmp/cognitive-lead-hq/system-prompt.manual.md ~/.config/opencode/system-prompt.manual.md

 # Vendor the non-interactive shell strategy globally (instructions file)
 cp /tmp/cognitive-lead-hq/docs/opencode-shell-strategy.md ~/.config/opencode/opencode-shell-strategy.md

+# Code-backed mode switch: projects ship `.opencode/cognitive-mode.json`
+# ({ "mode": "manual" } by default; set "automatic" or `COGNITIVE_MODE=automatic`
+# to re-enable `brain_turn`). `COGNITIVE_MODE` overrides the file per session.
+
 # --- credentials: create the repo .env, then seed it globally ---------------
 # 1. Create the repo .env from the template and fill the keys:
 #      cp /tmp/cognitive-lead-hq/.env.example /tmp/cognitive-lead-hq/.env
@@ -792,7 +799,7 @@ rm -rf /tmp/cognitive-lead-hq

 ## 9. Customize the Manager Profile

-A copy of `system-prompt.md` has been saved to `~/.config/opencode/system-prompt.md` for your convenience. V9.1.0 has removed the embedded `<manager_profile>` — the system prompt now provides the operational framework (personas, workflows, constraints) while project-specific Manager configuration lives in your project's `AGENTS.md` file. V9.1.0 adds three hardening enhancements: Clarification Halt (halt and ask when input is ambiguous), Goal-Oriented Tasks (load skills + treat multi-step as Goals), and Parallel Agent Execution (spawn parallel subagents for independent workstreams).
+Copies of `system-prompt.md` and `system-prompt.manual.md` have been saved to `~/.config/opencode/` for your convenience. Manual Mode (`.opencode/cognitive-mode.json` `manual`, the default) uses the manual artifact; `COGNITIVE_MODE=automatic` or `"mode": "automatic"` re-enables the Brain Bridge. V9.1.0 has removed the embedded `<manager_profile>` — the system prompt now provides the operational framework (personas, workflows, constraints) while project-specific Manager configuration lives in your project's `AGENTS.md` file. V9.1.0 adds three hardening enhancements: Clarification Halt (halt and ask when input is ambiguous), Goal-Oriented Tasks (load skills + treat multi-step as Goals), and Parallel Agent Execution (spawn parallel subagents for independent workstreams).

 **Instruction for AI:** If you are setting this up for a new user, advise them to add a `## Manager Notes` section to their project's `AGENTS.md` with their identity, background, technical skills, and leadership goals. The system prompt handles HOW the AI works; the project's AGENTS.md handles WHO it works for.

@@ -808,6 +815,10 @@ After completing all steps, verify:
 - [ ] `uv` is installed and available (`uv --version`)
 - [ ] `gh` is installed (`gh --version`)
 - [ ] `gh` is authenticated (`gh auth status`)
+- [ ] `~/.config/opencode/system-prompt.md` exists
+- [ ] `~/.config/opencode/system-prompt.manual.md` exists
+- [ ] `~/.config/opencode/build/stage-prompts/system-prompt.*.md` holds the 8 stage artifacts
+- [ ] `.opencode/cognitive-mode.json` in the active project selects `manual` (default) or `automatic`; `COGNITIVE_MODE` can override it
 - [ ] `~/.config/opencode/mcp-context-server/server.py` exists and is executable
 - [ ] `~/.config/opencode/mcp-memory-server/server.py` exists and is executable
 - [ ] `~/.config/opencode/mcp-lint-server/server.py` exists and is executable
diff --git a/docs/DECISIONS.md b/docs/DECISIONS.md
index d7a8045..2314885 100644
--- a/docs/DECISIONS.md
+++ b/docs/DECISIONS.md
@@ -65,3 +65,12 @@
 - **Alternatives considered:** (a) keep both contexts as optional — rejected, the Manager required their removal; (b) keep only one — rejected, the request covered both; (c) drop proxy support entirely — rejected, blowsh still needs an opt-in proxy path.
 - **Consequences:** no backend image is maintained here. An operator who needs a specific exit operates their own proxy and points blowsh at it; the deployment must share a Docker network with blowsh, publish no host ports, and keep `PROXY_BYPASS=localhost,127.0.0.1`.
 - **Rollback:** restore either directory from git history at the commit preceding this ADR and rebuild the image; the `PROXY_*` contract is unchanged.
+
+<!-- provenance: tasks/in-progress/451-prompt-composer-docs-and-global-sync.md -->
+
+## [2026-12-07] ADR-010: Dual-mode documentation and version reconciliation
+
+- **Context:** The docs still described Automatic Mode as the default and the Brain Bridge as the only path, while the code-backed `.opencode/cognitive-mode.json` switch defaults to Manual Mode and the bridge returns `MODE_LOCKED_MANUAL` when locked. Compaction prose mixed a 200k budget with a 1M window, and the OpenChamber version table lagged the verified install.
+- **Decision:** Document both topologies across `AGENTS.md`, `architecture.md`, and `brain-bridge.md`, name the manual artifact and the lock diagnostic, add `COGNITIVE_MODE` to the environment table, state the configured compaction numbers without a second budget, and update the version table to the verified `2.4.2` / `2.8.1` pair with `2.9.0` noted as latest. The exact Automatic Mode notification sentence stays in `AGENTS.md`.
+- **Consequences:** The docs no longer contradict the enforced switch or the installed versions. Manual readers get the courier path and `system-prompt.manual.md`; automatic readers keep the bridge contract.
+- **Rollback:** Restore the prior topology, environment, compaction, and version prose; re-run the prompt-sync suite.
diff --git a/docs/README.md b/docs/README.md
index 81c4dd4..bf767ad 100644
--- a/docs/README.md
+++ b/docs/README.md
@@ -7,7 +7,8 @@ Human-readable spec hub for conventions, architecture-adjacent guides, service t
 ## Files

 - `conventions.md` — Syntax, naming, file boundaries, and automation patterns (bound spec).
-- `brain-bridge.md` — Brain Bridge protocol reference for QA/review turns.
+- `architecture.md` — Repository topology for Manual and Automatic modes and the prompt assembly pipeline.
+- `brain-bridge.md` — Brain Bridge protocol reference for QA/review turns and the environment table.
 - `blowsh-proxy-options.md` — Overview of blowsh egress: direct by default, any HTTP proxy as an opt-in backend.
 - `blowsh-direct-egress.md` — Default mode: no proxy container, direct egress.
 - `compaction.md` — Context compaction and smart-compact usage.
diff --git a/docs/architecture.md b/docs/architecture.md
index 23d454e..feea58d 100644
--- a/docs/architecture.md
+++ b/docs/architecture.md
@@ -6,10 +6,19 @@ The Cognitive Lead AI HQ is the headquarters repository for a multi-agent AI orc

 ## Topology

-Two operating modes: **Automatic** (MCP Brain Bridge, default) and **Manual** (supervised approvals, Manager gates).
+Two operating modes are selected by `.opencode/cognitive-mode.json` (`manual` default, `COGNITIVE_MODE` environment override): **Manual Mode (External Brain Courier, Default)** and **Automatic Mode (MCP Brain Bridge, Opt-In)**.

-### Automatic Mode (MCP Brain Bridge)
+### Manual Mode (External Brain Courier, Default)

+- `system-prompt.manual.md` is the shipped prompt; XML blocks are fenced for a clean copy-paste handoff.
+- The Manager is the human courier between the external Brain and the Hands.
+- The Hands runs a fast-path `custom_context` discovery pass and returns a saved `context-reports/*.md` path plus its Context-Paths manifest.
+- `brain_turn` is locked: the bridge returns `MODE_LOCKED_MANUAL` without a provider call.
+
+### Automatic Mode (MCP Brain Bridge, Opt-In)
+
+- Set `mode` to `automatic` in the config or `COGNITIVE_MODE=automatic`.
+- `system-prompt.md` plus the stage artifacts are the shipped prompt set; XML is bare.
 - OpenCode runs with `mcp-brain-bridge` active.
 - The Hands calls `brain_turn` directly via the MCP server.
 - The Manager supervises and approves gates, never ferrying task text.
@@ -32,7 +41,7 @@ Two operating modes: **Automatic** (MCP Brain Bridge, default) and **Manual** (s

 ### Agent Architecture

-- **Brain (Cognitive Lead AI):** Receives system prompt + task context. Produces XML task blocks. Runs in external chat (Manual Mode) or via MCP (Automatic Mode).
+- **Brain (Cognitive Lead AI):** Receives `system-prompt.manual.md` in external chat (Manual Mode) or the assembled `system-prompt.md` via MCP (Automatic Mode). Produces XML task blocks in both topologies, fenced for the human courier in Manual Mode and bare through the bridge in Automatic Mode.
 - **Hands (Cognitive Executor):** Local execution agent. Reads task files, executes XML instructions, runs tests, stages diffs, manages Kanban state.
 - **Cognitive Discovery:** Read-only subagent for context gathering.

@@ -50,11 +59,11 @@ Two operating modes: **Automatic** (MCP Brain Bridge, default) and **Manual** (s

 ### Assembly Pipeline

-`system-prompt.md` is assembled from `prompts/fragments/` in `prompts/manifest.txt` order, with `<!--INCLUDE:shared/validation-phase.md|NEXT_PHASE=...-->` partials, stage-to-persona routing in `prompts/stage-manifest.json`, and the assembler byte-identity gate (`test_assembler_output_matches_shipped`) proving the shipped file equals the fragment set. The `<personas>` block composes the seven verbatim persona slices (in `personas/manifest.txt` order) spliced between the `<personas>` wrapper and the `<auto_load>` block of `06-personas-catalog.md`, so that `<roster_ref>` follows the seven persona elements.
+`system-prompt.md` and `system-prompt.manual.md` are assembled from one fragment set in `prompts/fragments/`, in `prompts/manifest.txt` order, with `<!--INCLUDE:shared/validation-phase.md|NEXT_PHASE=...-->` partials, stage-to-persona routing in `prompts/stage-manifest.json`, and the assembler byte-identity gate proving each shipped file equals its mode's fragment view. `--mode automatic` writes `system-prompt.md` plus the stage artifacts; `--mode manual` writes `system-prompt.manual.md`; `--check` gates both prompts and every stage artifact. The `<personas>` block composes the seven verbatim persona slices (in `personas/manifest.txt` order) spliced between the `<personas>` wrapper and the `<auto_load>` block of `06-personas-catalog.md`, so that `<roster_ref>` follows the seven persona elements.

 ### Key Data Flows

-- Brain → Hands: XML task blocks via `brain_turn` in every autonomy level
+- Brain → Hands: fenced XML task blocks pasted by the Manager in Manual Mode; bare XML task blocks via `brain_turn` in Automatic Mode
 - Hands → Brain: context reports, execution logs, verification evidence
 - Hands → Brain: every planning or verdict `brain_turn` carries a verified Context-Map (graph, capped directory tree, `context_paths` manifest) with one `Context-Map:` audit line beside the mode line
 - Hands → Manager: approval requests, QA/review verdicts, closure requests
diff --git a/docs/brain-bridge.md b/docs/brain-bridge.md
index 412c6d9..ab170a5 100644
--- a/docs/brain-bridge.md
+++ b/docs/brain-bridge.md
@@ -11,10 +11,16 @@ retired persona engine. The Hands calls it for every Brain turn
    attached task file contents. The prompt MUST open with a one-line
    mode statement because the Brain cannot know which emission shape is
    live: `MODE: AUTOMATIC (autopilot locked) — emit bare unfenced XML
-only; no copy-paste relay instructions` in autopilot, `MODE: MANUAL
-— xml-fenced blocks expected; no copy-paste task ferrying instructions (Hands invokes brain_turn directly)`
-   otherwise (a four-backtick ````xml wrapper when the body carries its
-   own fenced code).
+only; no copy-paste relay instructions` for a bridge turn, `MODE: MANUAL
+(external Brain courier) — emit fenced XML for the Manager` for a courier turn
+   (a four-backtick ````xml wrapper when the body carries its
+   own fenced code). The `MODE: MANUAL (supervised approvals)` and
+   `MODE: AUTOMATIC (autopilot locked)` prompt banners describe approval
+   posture; they do not enable the bridge. The code-backed switch in
+   `.opencode/cognitive-mode.json` (`COGNITIVE_MODE` override) decides the
+   topology: `manual` returns `MODE_LOCKED_MANUAL` with no provider call,
+   while `automatic` keeps the bridge path. External courier sessions use
+   `system-prompt.manual.md`; bridge sessions use `system-prompt.md`.
 2. **The bridge loads the system prompt** from the global install
    (`~/.config/opencode/system-prompt.md`, override via
    `BRAIN_SYSTEM_PROMPT`) and sends system + history + new prompt
@@ -129,6 +135,7 @@ repo-root `.env`). Real process env wins; blank counts as unset. See
 | `BRAIN_SYSTEM_PROMPT`           | `~/.config/opencode/system-prompt.md`                                                                                                                |
 | `BRAIN_SESSIONS_ROOT`           | `~/.config/opencode/brain-sessions`                                                                                                                  |
 | `OPENCODE_SESSION_ID`           | _(ambient, set by OpenCode V2)_ — auto-binds the turn to the active session when `session_id` is omitted; explicit `session_id` always wins          |
+| `COGNITIVE_MODE`                | unset — falls back to `<project_root>/.opencode/cognitive-mode.json`; `manual` or `automatic` override the file; invalid values and malformed config fail safe to `manual` |
 | `DECISION_MODEL`                | _(falls back to `BRAIN_MODEL` default)_                                                                                                              |
 | `DECISION_TEMPERATURE`          | `1.0`                                                                                                                                                |
 | `BRAIN_RISK_ROUTING_ENABLED`    | `true` (routing ON; set a falsy value to disable)                                                                                                    |
diff --git a/docs/compaction.md b/docs/compaction.md
index f77e3a0..399b49c 100644
--- a/docs/compaction.md
+++ b/docs/compaction.md
@@ -148,7 +148,7 @@ Four rules govern the numbers in that block.

 - **The emergency budget follows the window.** A positive `emergencyBudgetTokens` pins an exact number and behaves exactly as before. `0` means _derive_: the budget becomes `emergencyBudgetRatio` (default `0.6`) of the resolved context window, so a large-window model no longer warns from the first few turns. To switch the warning off, set `emergencyBudgetRatio` to `0` — **not** `emergencyBudgetTokens`, because zero there now means derive. An unknown window keeps the warning silent rather than firing against a guessed denominator.
 - **Awareness needs a denominator, and that number is a cap.** When the model registry entry carries no `limit.context`, set `awareness.contextWindowTokens` to the window size and the reminder states that the figure is configured rather than measured. With neither a registry limit nor a fallback, the advisory (and the lossless auto-trim that depends on the same ratio) stays inert — which is why the sample above carries an explicit `1000000` rather than the neutral `0`, and why a copied config with `0` here silently reproduces a plugin that never speaks. The same key is a hard ceiling: the plugin takes `min(registry limit, configured)`, so a project can lower the denominator below the model's real window and get a working budget instead of a percentage nobody ever reaches.
-- **Set the absolute pair where work degrades, not where the window ends.** `warnAtTokens` / `emergencyAtTokens` fire on token counts (`0` disables either). The global file leaves them at `0` so no machine-wide budget is imposed; a project that wants one pins it in its own `.opencode/smart-compact.jsonc` — this repo uses 200k / 120k / 160k on a 1M-token model.
+- **Set the absolute pair where work degrades, not where the window ends.** `warnAtTokens` / `emergencyAtTokens` fire on token counts (`0` disables either). The global file leaves them at `0` so no machine-wide budget is imposed; a project that wants one pins it in its own `.opencode/smart-compact.jsonc`. This repo sets `awareness.contextWindowTokens` to `1000000`, `warnAtTokens` to `120000`, and `emergencyAtTokens` to `160000`: the denominator is the model's 1M window, and the absolute thresholds mark where work degrades. There is no separate 200k budget.
 - **Auto-trim is armed by default.** `autoTrimRatio` defaults to `0.55`, so bulky completed tool results become notices without any manual call, one trim per sustained pressure period. Pruning is lossless — the original stays cached — so this is safe to leave on.

 ### Retrieving pruned content
@@ -159,7 +159,9 @@ Each omission notice carries a Content ID (e.g. `omitted-0001`). Prefer a cheap

 The plugin watches fill by itself and can take two actions. Neither one summarizes a turn, touches a user message, or aborts a step.

-Fill is measured against a **working budget**, not against the model ceiling. `awareness.contextWindowTokens` is a hard cap on the denominator — the plugin measures against `min(registry limit, configured)` — so a 1M-token model is still reported against the budget in which the work actually happens. That is the point: a ratio threshold on a 1M window is unreachable in practice. The shipped `warnRatio` 0.5 first speaks at 500k tokens, and a session's useful detail is long gone by then. This repo pins a 200k budget on a 1M window in `.opencode/smart-compact.jsonc` (warn at 120k, emergency at 160k).
+Fill is measured against a bounded denominator, not against an unverified model maximum. `awareness.contextWindowTokens` is a hard cap on that denominator — the plugin measures against `min(registry limit, configured)` — so this repo's `1000000` setting is a declared ceiling for a model whose registry does not publish a limit. The ratio pair stays as the window-relative path (`warnRatio` 0.5 would first speak at 500k tokens), while the absolute pair in `.opencode/smart-compact.jsonc` gives the useful early signal: warn at `120000` tokens and emergency at `160000`. Both are configured explicitly; no second 200k budget exists.
+
+In Manual Mode, wait hygiene is explicit: `.opencode/STOP_GOAL` brakes the idle loop, and an active goal is parked with `goal_block("Waiting for Manager relay")` before pausing for the Manager. Compaction at a task boundary uses `compact_context`; the task file remains the sole reconcile target.

 | Action                                       | Trigger                                                                                                                                                                    | Effect                                                                                                                       | Lossy?                                        |
 | -------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------- |
diff --git a/docs/openchamber.md b/docs/openchamber.md
index 1d26864..4257f5d 100644
--- a/docs/openchamber.md
+++ b/docs/openchamber.md
@@ -10,8 +10,10 @@

 | Component   | Version | Update command                                           | Source of truth                                                                  |
 | ----------- | ------- | -------------------------------------------------------- | -------------------------------------------------------------------------------- |
-| OpenCode    | 2.3.2   | `curl -fsSL https://opencode.ai/v2/install \| bash` (V2) | `opencode --version`; latest via `https://opencode.ai/update/api/latest/cli/npm` |
-| OpenChamber | 2.7.3   | `npm install -g @openchamber/web@latest`                 | `openchamber --version`; latest via `npm view @openchamber/web version`          |
+| OpenCode    | 2.4.2   | `curl -fsSL https://opencode.ai/v2/install \| bash` (V2) | `opencode --version`; latest via `https://opencode.ai/update/api/latest/cli/npm` |
+| OpenChamber | 2.8.1   | `npm install -g @openchamber/web@latest`                 | `openchamber --version`; latest via `npm view @openchamber/web version`          |
+
+Verified 2026-12-06: `@openchamber/web` latest on npm is `2.9.0`; the installed OpenChamber binary is `2.8.1`.

 OpenChamber and OpenCode update **separately**. OpenChamber offers OpenCode
 updates in its UI and restarts the server afterward; you can also run the V2
diff --git a/skill-templates/DECISIONS.md b/skill-templates/DECISIONS.md
index d8aad0a..51dc11a 100644
--- a/skill-templates/DECISIONS.md
+++ b/skill-templates/DECISIONS.md
@@ -63,3 +63,12 @@
 - **Decision:** Branch `code-search`, `01-generate.md`, and `governance/audit.md` on `.opencode/cognitive-mode.json`: manual mode hands a report path or fenced QA/review prompt to the Manager, automatic mode keeps `brain_turn(context_paths=[...])`. Keep the cognitive-mode config in the audit scope-confinement ignore list. Replace `reasoning_log` in `prompt-refactor` with the four-field `<justification>` contract. Sync both installed skill copies.
 - **Consequences:** Templates no longer force automation in a locked project, and downstream users get a portable manual path. The banned tag is gone from the refactor template and its installed copy.
 - **Rollback:** Restore the unconditional `brain_turn` wording in the four templates and both installed copies, and re-run the prompt-sync suite.
+
+<!-- provenance: tasks/in-progress/451-prompt-composer-docs-and-global-sync.md -->
+
+## [2026-12-07] ADR-009: Brain-orchestration documents the code-backed dual-mode switch
+
+- **Context:** The portable Brain orchestration skill framed manual vs autopilot purely as approval posture while the platform added a code-backed `manual`/`automatic` mode switch. The skill would otherwise contradict the enforced `MODE_LOCKED_MANUAL` lock.
+- **Decision:** Add a portable note that a project mode setting selects external courier vs MCP bridge, manual returns fenced XML plus a report handoff, automatic runs `brain_turn`, and `MODE_LOCKED_MANUAL` means no Brain call. Keep every reference deployment-contract, not HQ repository paths.
+- **Consequences:** Downstream harness projects get accurate dual-mode guidance; portability tests still reject HQ-specific paths.
+- **Rollback:** Remove the added paragraph from `## Modes and Approvals`, the README note, and this ADR; re-sync the installed copy.
diff --git a/skill-templates/README.md b/skill-templates/README.md
index 071b4f6..6bfb80d 100644
--- a/skill-templates/README.md
+++ b/skill-templates/README.md
@@ -17,3 +17,4 @@ Project-agnostic skill template catalog: source of truth copied into `.opencode/
 - Portable-core split is test-enforced for versioning and Brain orchestration: harness identifiers and HQ repository paths belong only in the labeled optional profile or deployed-contract wording.
 - Dual-mode awareness: `code-search`, task generation, and the governance audit branch on `.opencode/cognitive-mode.json`. Manual mode returns a saved report path and fenced QA/review prompts to the Manager; automatic mode feeds `brain_turn(context_paths=[...])`.
 - `prompt-refactor` emits a private-deliberation `<justification>` block and never the banned reasoning-extraction tag.
+- `brain-orchestration` documents both `manual` (external courier) and `automatic` (MCP bridge) topologies and the `MODE_LOCKED_MANUAL` lock diagnostic, while staying project-agnostic.
diff --git a/skill-templates/brain-orchestration/SKILL.md b/skill-templates/brain-orchestration/SKILL.md
index 7568797..f67e8da 100644
--- a/skill-templates/brain-orchestration/SKILL.md
+++ b/skill-templates/brain-orchestration/SKILL.md
@@ -30,6 +30,8 @@ The 9-step production line: discovery, optional brainstorm (required only when c

 ## Modes and Approvals

+The platform selects `manual` (default, external courier) vs `automatic` (MCP bridge) from a code-backed project mode setting; an environment override wins. Manual mode returns fenced XML and a saved report path for the Manager to relay; automatic mode runs `brain_turn` with bare XML, Context-Map, and Seat Check. `MODE_LOCKED_MANUAL` means `brain_turn` made no Brain call because `manual` is active. External courier mode and autopilot are independent axes.
+
 Manual mode: supervised approvals, the Manager gates each handoff. Autopilot: one plan-approval pause, then chained turns; only Relay questions and hard blockers interrupt. Approval phrases match as English literals only; blanket acknowledgements never count. Approval and closure questions ride the question tool; a required tool reported unavailable pauses with the relay block.

 ## Output Contracts
diff --git a/tests/test_brain_orchestration_skill.py b/tests/test_brain_orchestration_skill.py
index 8d0d9a4..1ffb1c8 100644
--- a/tests/test_brain_orchestration_skill.py
+++ b/tests/test_brain_orchestration_skill.py
@@ -85,3 +85,17 @@ def test_skill_hard_codes_no_hq_repository_paths():
         "prompts/stage-manifest.json",
     ):
         assert banned not in text, f"HQ repository path leaked into template: {banned}"
+
+
+def test_skill_documents_code_backed_dual_mode():
+    """The portable skill describes both modes without HQ repository paths."""
+    text = SKILL.read_text(encoding="utf-8")
+    for token in (
+        "manual",
+        "automatic",
+        "MODE_LOCKED_MANUAL",
+        "external courier",
+    ):
+        assert token in text, f"dual-mode contract missing from skill: {token}"
+    for banned in ("cognitive-lead-hq", "tasks/qa", "system-prompt.manual.md"):
+        assert banned not in text, f"HQ path leaked into portable skill: {banned}"
diff --git a/tests/test_prompt_sync.py b/tests/test_prompt_sync.py
index 4b1fc4b..78ddccb 100644
--- a/tests/test_prompt_sync.py
+++ b/tests/test_prompt_sync.py
@@ -1290,3 +1290,42 @@ def test_skill_templates_document_dual_mode_awareness():
     assert "In manual mode, keep the task in `tasks/backlog/`" in generate
     assert "[PROJECT_ROOT]/.opencode/cognitive-mode.json" in audit
     assert "manual mode, delivery is the `tasks/qa/` path" in audit
+
+
+def test_prompt_composer_defaults_to_manual_prompt():
+    """The composer fetches the manual prompt by default and keeps a switcher."""
+    html = (REPO / "tools" / "prompt-composer" / "index.html").read_text(
+        encoding="utf-8"
+    )
+    assert "system-prompt.manual.md" in html
+    assert "'prompt-mode': 'manual'" in html
+    assert 'id="prompt-mode"' in html
+    assert "onPromptModeChange()" in html
+    assert "system-prompt.md" in html
+    readme = (REPO / "tools" / "prompt-composer" / "README.md").read_text(
+        encoding="utf-8"
+    )
+    assert "GitHub Pages" in readme
+    assert "system-prompt.manual.md" in readme
+    for stale in ("fragment sources", "manifest.txt", "authoring workflow"):
+        assert stale not in readme, f"stale composer description: {stale}"
+
+
+def test_docs_reconcile_dual_mode_switch():
+    """Root and bound docs describe the code-backed mode switch consistently."""
+    for name in ("AGENTS.md", "docs/architecture.md", "docs/brain-bridge.md"):
+        text = (REPO / name).read_text(encoding="utf-8")
+        for needle in (
+            ".opencode/cognitive-mode.json",
+            "COGNITIVE_MODE",
+            "system-prompt.manual.md",
+        ):
+            assert needle in text, f"{name} missing {needle}"
+    bridge = (REPO / "docs" / "brain-bridge.md").read_text(encoding="utf-8")
+    assert "MODE_LOCKED_MANUAL" in bridge
+    assert "Hands invokes brain_turn directly" not in bridge
+    assert "MODE: MANUAL — xml-fenced blocks expected" not in bridge
+    versions = (REPO / "docs" / "openchamber.md").read_text(encoding="utf-8")
+    assert "2.4.2" in versions
+    assert "2.8.1" in versions
+    assert "2.9.0" in versions
diff --git a/tools/prompt-composer/DECISIONS.md b/tools/prompt-composer/DECISIONS.md
index a054cd6..d5c60f0 100644
--- a/tools/prompt-composer/DECISIONS.md
+++ b/tools/prompt-composer/DECISIONS.md
@@ -6,3 +6,12 @@
 - **Decision:** Adopting Living Folder Docs standard for this component.
 - **Consequences:** All future structural or contract changes must be recorded here.
 - **Rollback:** N/A (baseline adoption).
+
+<!-- provenance: tasks/in-progress/451-prompt-composer-docs-and-global-sync.md -->
+
+## [2026-12-07] ADR-002: Manual system prompt default with a persisted mode switcher
+
+- **Context:** The composer fetched only `system-prompt.md` from GitHub raw, which describes the Automatic Brain Bridge topology. Manual AI Studio Courier sessions need `system-prompt.manual.md`, and existing `localStorage` projects have no mode key.
+- **Decision:** Replace the single URL constant with `SYSTEM_PROMPT_URLS` covering `manual` and `automatic`. Default new and legacy projects to `manual`, persist the choice in each project's `localStorage` state, and refetch the selected prompt through `onPromptModeChange()`. README now documents the actual web tool rather than a fragment assembler.
+- **Consequences:** Opening the composer loads the courier prompt by default; switching to Automatic loads `system-prompt.md`. Existing saved projects remain readable because the mode falls back to `manual` at every read site.
+- **Rollback:** Restore the single URL constant, remove the mode control and state key, and restore the prior README description.
diff --git a/tools/prompt-composer/README.md b/tools/prompt-composer/README.md
index 3c86396..062a678 100644
--- a/tools/prompt-composer/README.md
+++ b/tools/prompt-composer/README.md
@@ -2,14 +2,21 @@

 ## Duties

-Static browser tool for composing and previewing system-prompt builds from fragment sources. Deploy artifact served via GitHub Pages.
+Standalone Graphite Desk web tool for composing a Brain↔Hands message and copying the resulting Markdown. Deploy artifact served via GitHub Pages.

 ## Files

-- `index.html` — Self-contained composer UI (fragment loading, ordering, preview, export).
+- `index.html` — Self-contained composer UI: project tabs in `localStorage`, a dual-mode system prompt fetcher, preset commands, and Markdown preview/export.
+- `README.md` — This contract.
+- `DECISIONS.md` — Architectural decisions for the slice.
+- `theme.css` — Graphite Desk token adapter over the vendored Bootstrap stylesheet.
+- `vendor/` — Vendored static assets; no build step.

 ## Key Risks & Invariants

-- Single-file invariant: no build step; keep everything in `index.html`.
-- Must track `prompts/manifest.txt` order and `prompts/README.md` authoring workflow.
+- Single-file invariant: UI behavior stays in `index.html`; no build step and no runtime dependencies beyond vendored assets.
+- The system prompt is fetched from GitHub raw, not assembled here. Manual mode loads `system-prompt.manual.md` by default; the mode selector switches to `system-prompt.md` for Automatic (Brain Bridge) use. The chosen mode is persisted per project in `localStorage`.
+- Missing or legacy `localStorage` entries default the mode to `manual` so existing projects keep working.
+- Presets insert text into the manager-message field only; they do not alter the fetched system prompt.
+- ZAC compliance: the tool emits Markdown for the Manager to copy. It never commits, stages, or pushes anything.
 - Deploy workflow (`.github/workflows/deploy-prompt-composer.yml`) serves this directory; path moves break Pages.
diff --git a/tools/prompt-composer/index.html b/tools/prompt-composer/index.html
index ef38149..37a4f53 100644
--- a/tools/prompt-composer/index.html
+++ b/tools/prompt-composer/index.html
@@ -40,7 +40,13 @@
     <section class="card section-gap" aria-labelledby="system-instructions-heading">
       <div class="card-header d-flex justify-content-between align-items-center">
         <span id="system-instructions-heading">1 · System instructions</span>
-        <span id="fetch-status" class="text-muted fw-normal" style="text-transform:none;letter-spacing:0"></span>
+        <div class="d-flex align-items-center gap-2">
+          <select id="prompt-mode" class="form-select form-select-sm w-auto" aria-label="System prompt mode" onchange="onPromptModeChange()">
+            <option value="manual">Manual (AI Studio Courier)</option>
+            <option value="automatic">Automatic (Brain Bridge)</option>
+          </select>
+          <span id="fetch-status" class="text-muted fw-normal" style="text-transform:none;letter-spacing:0"></span>
+        </div>
       </div>
       <div class="card-body">
         <div class="d-flex gap-2 mb-2">
@@ -156,7 +162,10 @@
      * Functions stay on the global scope because inline handlers call them.
      */

-    const SYSTEM_PROMPT_URL = 'https://raw.githubusercontent.com/mokhtarabadi/cognitive-lead-hq/main/system-prompt.md';
+    const SYSTEM_PROMPT_URLS = {
+      manual: 'https://raw.githubusercontent.com/mokhtarabadi/cognitive-lead-hq/main/system-prompt.manual.md',
+      automatic: 'https://raw.githubusercontent.com/mokhtarabadi/cognitive-lead-hq/main/system-prompt.md',
+    };

     /** @type {{ activeProject: string, projects: Record<string, Record<string, string>> }} */
     let appState = { activeProject: 'Default', projects: {} };
@@ -183,7 +192,7 @@
     }

     function getEmptyProjectState() {
-      return { 'system-prompt': '', 'manager-message': '', 'custom-notes': '', 'project-tree': '', 'context-report': '', 'task-file': '' };
+      return { 'system-prompt': '', 'prompt-mode': 'manual', 'manager-message': '', 'custom-notes': '', 'project-tree': '', 'context-report': '', 'task-file': '' };
     }

     function syncDOMToState() {
@@ -192,6 +201,8 @@
         const el = document.getElementById(id);
         if (el) proj[id] = el.value;
       });
+      const modeSelect = document.getElementById('prompt-mode');
+      if (modeSelect) proj['prompt-mode'] = modeSelect.value || 'manual';
       saveState();
     }

@@ -201,6 +212,8 @@
         const el = document.getElementById(id);
         if (el) el.value = proj[id] || '';
       });
+      const modeSelect = document.getElementById('prompt-mode');
+      if (modeSelect) modeSelect.value = proj['prompt-mode'] || 'manual';
     }

     function switchProject(name) {
@@ -306,18 +319,28 @@
     async function fetchSystemPrompt() {
       const textarea = document.getElementById('system-prompt');
       const status = document.getElementById('fetch-status');
-      status.textContent = 'Fetching…';
+      const modeSelect = document.getElementById('prompt-mode');
+      const proj = appState.projects[appState.activeProject];
+      const mode = (modeSelect && modeSelect.value) || proj['prompt-mode'] || 'manual';
+      status.textContent = `Fetching ${mode}…`;
       try {
-        const response = await fetch(SYSTEM_PROMPT_URL);
+        const response = await fetch(SYSTEM_PROMPT_URLS[mode]);
         if (!response.ok) throw new Error(`HTTP ${response.status}`);
         const text = await response.text();
         textarea.value = text;
-        status.textContent = `Loaded · ${(text.length / 1024).toFixed(1)} KB`;
+        proj['system-prompt'] = text;
+        status.textContent = `${mode} · ${(text.length / 1024).toFixed(1)} KB`;
+        saveState();
       } catch (error) {
         status.textContent = `Fetch failed (${error.message}) — paste manually.`;
       }
     }

+    function onPromptModeChange() {
+      syncDOMToState();
+      fetchSystemPrompt();
+    }
+
     function selectPreset(command) {
       const textarea = document.getElementById('manager-message');
       textarea.value = command;
```
<!-- END_GIT_DIFF -->

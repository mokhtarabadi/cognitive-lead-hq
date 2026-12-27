# Task 510: Prompt and Executor Upgrades (v9.105.0)

**File:** `tasks/completed/510-prompt-and-executor-upgrades-v9-105-0.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-27T09:04:20Z
**Submitted:** 2026-12-27T08:54:12Z
**Started:** 2026-12-27T08:48:41Z
**Estimate:** 4h
**Deadline:** 2026-12-28

## Goal

Deliver `v9.105.0` prompt and executor upgrades: single-turn brainstorm plus Markdown blueprint continuity, Wispr Flow–style voice-to-text normalization, hardened always-English and `prompt-refactor` enforcement across all 8 harnesses, and bounded semantic emoji plus visual readability and OpenUI composition guidance.

## Manager's Notes

Brainstorm: required — selected Option O1 (T1–T4); O2 lost due to double 248-file harness churn, O3 lost because it omitted Hands executor/voice upgrades.

Stack-skill note: root `/home/mohammad/cognitive-lead-hq`; markers scanned: `prompts/fragments/`, `agents/`, `skill-templates/`, `scripts/prompt-build/`, `tests/`; matched stack skills: `openui` (loaded); reason: this task updates prompt fragments, executor instructions, skill templates, generated harness bundles, and prompt-sync tests with no web/mobile/backend framework code changes.

Hard scope exclusions:
- Do not edit `brain-viewer/`, `mcp-brain-bridge/`, `mcp-context-server/`, `mcp-lint-server/`, `scripts/web-shell*`, `prompts/stage-manifest.json`, `.opencode/cognitive-mode.json`, `agents/cognitive-discovery.md`, or live `~/.config/opencode/` / systemd units.
- Do not alter `Approval Literals Guard` or `Manager-Facing Concision Contract`.
- Never hand-edit generated files (`system-prompt.md`, `system-prompt.manual.md`, `build/stage-prompts/*`, `harnesses/*`); generate them only via the assembler and harness builder.
- Never write task numbers or audit finding codes inside prompt-facing Markdown.
- Never write `brain-viewer`, `render_output`, or non-English script literals inside the executor, input-processing fragment, language policy, or prompt-refactor skill.
- Never hardcode HQ-specific repo paths inside `skill-templates/prompt-refactor/SKILL.md`.
- Never call `brain_turn`, `git add`, `git commit`, `git checkout`, or `git push`.

## Local TODOs

## Phase 1: Task Creation, Planner Scheduling, and TDD RED Tests

- [x] Step 1: Create, schedule, and claim the task
- [x] Step 2: Locate pinned `9.104.2` checks and write TDD RED tests

## Phase 2: Canonical Source Edits (`v9.105.0`)

- [x] Step 3: Bump `<system_version>`
- [x] Step 4: Upgrade input processing, execution workflow, and brainstorming protocol
- [x] Step 5: Upgrade constraints, communication examples, and language policy
- [x] Step 6: Upgrade `agents/cognitive-executor.md`
- [x] Step 7: Upgrade prompt-refactor, openui, and conventions

## Phase 3: Deterministic Prompt Assembly, Multi-Harness Rebuild, and GREEN Verification

- [x] Step 8: Format canonical sources and regenerate derived artifacts
- [x] Step 9: Run GREEN prompt, stage, input-validation, harness, and OpenUI suites

## Phase 4: Living Folder Docs, Changelog, Final Gate, and Atomic QA Transition

- [x] Step 10: Update living folder docs and `CHANGELOG.md`
- [x] Step 11: Final verification, lint, scope check, and QA transition

## Acceptance Criteria

- [x] Shipped prompt version is `9.105.0` in the fragment, `system-prompt.md`, and `system-prompt.manual.md`
- [x] Grounded brainstorm turns deliver the Step 3 Markdown Blueprint in the same turn, and the Context-Before-Plan halt remains
- [x] Step 0.7 and `prompt-refactor` cover disfluency, backtracking, false starts, and canonical technical tokens without HQ path leaks or non-English script literals
- [x] Every executor copy enforces the Language & Normalization Hard Gate and standalone English approval-literal bypass
- [x] Bounded semantic emoji policy replaces the blanket prose ban while approval gates still reject emoji-only replies
- [x] OpenUI skill gains the Visual Composition Playbook, keeps the HQ Chat Boundary, and stays under 23000 bytes
- [x] Generated prompts, stage artifacts, and harness bundles are regenerated and `--check` clean
- [x] Prompt, stage, input-validation, harness, and OpenUI test suites pass

## Verification Evidence

- **RED command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_prompt_sync.py tests/test_openui_skill.py -k "9_105_0 or minor_bump or single_turn_brainstorm or voice_normalization_wispr or enforce_always_english or bounded_semantic_emoji or openui_skill_file_and_registry_sync" -q`
- **RED expected:** failures before source edits
- **RED actual:** `grep -rn "9\.104\.2" tests/` found pins at `tests/test_prompt_sync.py:56`, `:496`, and `:851`, plus an unrelated path-parser sample in `tests/test_web_shell.py:5530`. RTK RED run: 7 failed, 99 deselected. Raw rerun failures: shipped version still `9.104.2`; missing same-turn blueprint contract; missing backtracking voice rules; missing language-mirror ban; blanket `No emoji.` still present; OpenUI skill missing `Visual Composition Playbook`.
- **RED exit code:** 1
- **GREEN command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_input_validation_pipeline.py tests/test_brain_harness_agents.py tests/test_openui_skill.py -q`
- **GREEN expected:** 166 passed, exit 0
- **GREEN actual (Step 9):** 166 passed in 11.64s
- **GREEN exit code (Step 9):** 0
- **Fresh assembler check:** `python3 scripts/prompt-build/assemble_system_prompt.py --check` → `check: full prompt, manual prompt and 8 stage artifacts are current`, exit 0
- **Fresh builder check:** `python3 scripts/build_antigravity_plugin.py --check` → `plugin (all): in sync (248 generated files, 8 harnesses)`, exit 0
- **Fresh docs sync:** `python3 scripts/check_docs_sync.py` → `docs-sync: OK`, exit 0
- **Fresh OpenUI size:** `wc -c skill-templates/openui/SKILL.md` → `20779`, under 23000
- **Fresh GREEN suite:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_input_validation_pipeline.py tests/test_brain_harness_agents.py tests/test_openui_skill.py -q` → `166 passed in 16.67s`, exit 0
- **Fresh prompt sync lint:** `lint_system_prompt_sync` → `system-prompt.md is in sync`, with two pre-existing unactionable skill-reference warnings on `09-hands_protocols.md:196` and `DECISIONS.md:94`
- **Prettier skip:** `command -v prettier` found no local binary, so canonical Markdown was not rewritten. Fragments remain prettierignored.
- **Stack-skill skip record:** root `/home/mohammad/cognitive-lead-hq`; markers scanned: `prompts/fragments/`, `agents/`, `skill-templates/`, `scripts/prompt-build/`, `tests/`; matched stack skills: `openui`; reason: prompt, executor, skill-template, harness, and prompt-sync changes with no web/mobile/backend framework code.
- **Scope check:** `git status --short` shows only allowed prompt, executor, skill, conventions, generated prompt/harness, test, living-doc, and changelog paths. `git diff --cached --name-only` is empty before QA transition. Zero edits under `brain-viewer/`, `mcp-*/`, `scripts/web-shell*`, `prompts/stage-manifest.json`, `.opencode/cognitive-mode.json`, or `agents/cognitive-discovery.md`.
- **Closure-gate check:** `git diff --cached --name-only` lists exactly the 58 Task 510 implementation files plus this task file, with zero foreign staged files and an empty unstaged worktree. `AGENTS.md` and `docs/conventions.md` name no mandatory full-suite closure test command, so no suite command was invented. Recorded green runs remain current with zero source edits since QA Round 1: `166 passed`, assembler `--check`, builder `--check` `248 generated files, 8 harnesses`, `lint_system_prompt_sync`, `check_docs_sync.py` `docs-sync: OK`, and `openui/SKILL.md` `20779 < 23000` bytes. See the closure-gate entry under `## Execution Log & Reasoning`.

> Verification runner rule: the first verification run MUST use the `rtk test` prefix. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded
- [x] `lint_system_prompt_sync` passes
- [x] Assembler `--check` and harness builder `--check` pass

## Risk & Rollback

- **Risk:** Prompt, executor, and harness copies drift, or the emoji policy weakens approval-literal and machine-channel guards.
- **Rollback plan:** Restore the previous fragment, executor, skill, and conventions sources, regenerate prompts and harnesses at `9.104.2`, and re-run the sync checks.

## Execution Log & Reasoning

Assumption A1: `claim_next` left `**File:**` and `**Status:**` on the backlog values, so both headers were corrected by hand before later lint.
Assumption A2: the unrelated `tests/test_web_shell.py` sample `foo/9.104.2` is a path-parser fixture, not a shipped-version pin, so it stayed unchanged.
Assumption A3: `LLM.txt` still cites the previous prompt version and sits outside the named GREEN suite and allowed edit list, so it was left untouched.
Assumption A4: `lint_system_prompt_sync` warnings on `09-hands_protocols.md:196` and `DECISIONS.md:94` are pre-existing and not introduced by this change.
Assumption A5: living-folder docs for `skill-templates/`, `docs/`, and `tests/` were updated because those slices changed contracts, even though the implementation checklist named the prompts and agents folders first.

Canonical sources now ship `<system_version>` `9.105.0`. Grounded brainstorming emits the Step 3 Markdown Blueprint in the same turn and still halts for Discovery when context is absent. Step 0.7 and `prompt-refactor` cover fillers, false starts, backtracking, and canonical technical tokens. Language policy and every generated executor copy forbid mirroring non-English input and keep standalone English approval-literal bypass. Bounded semantic icons replace the blanket prose ban, while approval gates still reject emoji-only replies. The OpenUI skill gained a Visual Composition Playbook, kept the HQ Chat Boundary, and stayed at 20779 bytes.

Generated `system-prompt.md`, `system-prompt.manual.md`, stage artifacts, and harness bundles were regenerated only through the assembler and harness builder. Approval Literals Guard and Manager-Facing Concision Contract text stayed unchanged. Prompt-facing sources contain no task numbers, `brain-viewer`, `render_output`, or non-English script literals. The portable prompt-refactor skill contains no HQ repository paths.

Living docs and `CHANGELOG.md` record the contract change under `[Unreleased]` / `### Changed`. Fresh assembler `--check`, builder `--check`, docs-sync, OpenUI size, five-suite RTK tests, and prompt-sync lint all passed. Next action is `lint_task_file`, then atomic QA transition.

Closure gate logged before the move. QA Round 1 verdict: `VERDICT: QA_PASSED`. Code Review verdict: `APPROVED` -> `PO_REVIEW_PENDING` (non-blocking `[NIT]` only on pre-existing `agents/README.md:21`). Manager explicit closure approval literal: `"Approved for closure"` at `2026-12-27T08:59:50Z` (`2026-12-27T09:59:50+01:00`). `AGENTS.md` and `docs/conventions.md` name no mandatory full-suite closure test command, so no suite command was invented. Pre-move staged scope was exactly the 58 Task 510 implementation files plus this task file, with zero foreign staged files. The recorded green verification runs remain current with zero source edits since QA Round 1: `166 passed`, `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check` `248 generated files, 8 harnesses`, `lint_system_prompt_sync`, `check_docs_sync.py` `docs-sync: OK`, and `openui/SKILL.md` `20779 < 23000` bytes.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `dd9654558ff8bf8efc3109f7fad51fc6ba071570`
<!-- END_GIT_DIFF -->

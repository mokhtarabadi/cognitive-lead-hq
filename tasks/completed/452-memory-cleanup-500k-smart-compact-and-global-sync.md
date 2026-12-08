# Task 452: Memory Cleanup, 500k SmartCompact, and Global Sync

**File:** `tasks/completed/452-memory-cleanup-500k-smart-compact-and-global-sync.md`
**Source:** orchestrator
**Type:** improvement
**Status:** closed
**Finished:** 2026-12-08T06:44:52Z
**Submitted:** 2026-12-08T06:32:08Z
**Started:** 2026-12-08T06:21:47Z

## Source Context

### Variant A: Orchestrator (`**Source:** orchestrator`)

## Goal

Clean up stale and duplicate `.opencode/memory/` shards and rebuild the memory index, tune SmartCompact (`.opencode/smart-compact.jsonc`, global `smart-compact.jsonc`, `docs/compaction.md`, `LLM.txt`) for a 500,000-token model with early lossless auto-trim and post-task compaction triggers in `agents/cognitive-executor.md`, and sync global `~/.config/opencode/` artifacts.

## Blueprint Reference

Manager-approved follow-up tuning after Tasks 449–451: 500k Hands model limit, early trim below ceiling, post-task reset, and full `.opencode/memory/` cleanup. Execution is in Manual AI Studio Relay Mode: no `brain_turn` calls.

## Manager's Notes

- Manual AI Studio Relay Mode is active by default. Do NOT call `brain_turn`.
- Native `edit`/`write` only for repo files.
- Keep `.opencode/STOP_GOAL` and `.opencode/cognitive-mode.json` (`manual`) intact.
- Preserve all tested invariants in `agents/cognitive-executor.md`: `Manager-Facing Concision Contract` single exact copy, `Omitted-Output Recovery Gate`, `No-Manual-DTO Mandate`, `Review-approval relay (manual mode)`, `Autopilot mode`, ZAC shell denies.
- Zero task numbers in `agents/`, `skill-templates/`, or prompt-facing prose.
- Zero banned reasoning-extraction phrases in any edited file.
- Never restart OpenCode, OpenChamber, or `mcp-*` / `zen-bridge` systemd units autonomously; surface exact restart instructions for the Manager at the end.
- For global sync, back up `~/.config/opencode/smart-compact.jsonc` and request `external_directory` approval when prompted.

## Local TODOs

- [x] Create and claim the Kanban task file
- [x] Check existing tests and write RED tests first
- [x] Tune smart-compact.jsonc, executor, docs/compaction.md, LLM.txt
- [x] Clean stale/duplicate memory shards and rebuild index
- [x] Update living folder docs and CHANGELOG
- [x] Run repo verification gates
- [x] Global sync audit and final checks

## Acceptance Criteria

- [x] (1) All identified stale `.opencode/memory/` shards updated/superseded, duplicate `brain-model-routing-2026-10-24` removed/consolidated, and `rebuild_memory_index` produces a clean `.opencode/memory/index.md`.
- [x] (2) `.opencode/smart-compact.jsonc` configured for 500k (`contextWindowTokens: 500000`, `autoTrimRatio: 0.20`, `warnRatio: 0.25`, `warnAtTokens: 90000`, `emergencyRatio: 0.45`, `emergencyAtTokens: 150000`, `rearmStep: 0.05`, `pruning.preserveRecentTurns: 1`, `pruning.taskMaxChars: 2048`, `pruning.taskMaxWords: 256`, `strategies.purgeErrors.turns: 2`, `strategies.stripReasoning.thresholdChars: 300`, `tokens.emergencyBudgetRatio: 0.5`).
- [x] (3) `agents/cognitive-executor.md`, `docs/compaction.md`, and `LLM.txt` enforce mandatory post-task trim/compact (`compact_context({ mode: "compact", keepTurns: 0 })` at closure / new task start, plus `mode: "trim"` before heavy QA handoffs) and align on the 500k numbers.
- [x] (4) New RED-then-GREEN tests in `tests/test_prompt_sync.py` verify `.opencode/smart-compact.jsonc` 500k bounds and post-task compact trigger without breaking existing invariants.
- [x] (5) `~/.config/opencode/smart-compact.jsonc` and `~/.config/opencode/agents/cognitive-executor.md` synced via `external_directory` approval and verified byte-identical via `cmp -s`.
- [x] (6) `lint_task_file`, `scripts/check_docs_sync.py`, `assemble_system_prompt.py --check`, banned-phrase grep, and targeted pytest suites all pass.

## Verification Evidence

- **Test command:** rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette --with pathspec python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_executor_recovery_gate.py tests/test_agent_tool_gate.py tests/test_tool_catalog_truth.py tests/test_input_validation_pipeline.py -q
- **Expected result:** All targeted suites pass; exit code 0
- **Actual result:** `142 passed in 5.98s` (targeted suite); `rebuild_memory_index` → 44 shards; `check_docs_sync` OK; `assemble_system_prompt.py --check` current; `lint_system_prompt_sync` in sync with 2 known pre-existing D4 warnings; banned-phrase grep exit 1; `lint_task_file` passed.
- **Exit code:** `0`
- **RED run (Step 2):** `rtk test uv run --with pytest --with pyyaml python -m pytest tests/test_prompt_sync.py -k "smart_compact_config_tuned or executor_enforces_post_task" -q` → `2 failed, 86 deselected`, exit `1`.
- **GREEN run (Step 6):** `rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette --with pathspec python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_executor_recovery_gate.py tests/test_agent_tool_gate.py tests/test_tool_catalog_truth.py tests/test_input_validation_pipeline.py -q` → `141 passed in 10.20s`, exit `0`.
- **Memory rebuild:** `tools.project_memory.rebuild_memory_index` → `Memory index built: 44 memories indexed`.
- **Duplicate removal:** `tools.project_memory.delete_memory` removed `opencode_config/brain-model-routing-2026-10-24`; `brain-model-routing-2026-11-22` now carries the consolidation note.
- **Global sync:** `.opencode/smart-compact.jsonc` → `~/.config/opencode/smart-compact.jsonc` and `agents/cognitive-executor.md` → `~/.config/opencode/agents/cognitive-executor.md` copied; `cmp -s` confirms byte identity. Remaining deployed artifacts verified byte-identical. No service restart performed. Manager restart command: `systemctl --user restart mcp-brain mcp-context` (and restart OpenCode/OpenChamber to load the new global smart-compact config).

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** A stale 200k reference could linger in docs or memory and mislead future sessions; the 500k auto-trim threshold could fire too aggressively on a long Hands task; a memory delete could remove needed history.
- **Rollback plan:** Restore `.opencode/smart-compact.jsonc`, `agents/cognitive-executor.md`, `docs/compaction.md`, and `LLM.txt` from their prior contents, restore deleted memory shards from git history, re-run the targeted suites, and leave global restarts to the Manager.

---

## Execution Log & Reasoning

Execution in Manual AI Studio Relay Mode; no `brain_turn` was called and `.opencode/STOP_GOAL` stayed intact. Four parallel discovery agents mapped the SmartCompact config, memory shards, living docs, and test pins before edits. All repo edits used native `edit`/`write`.

**Step 1 — Task file.** `NEXT_ID=452`, zero backlog collision, canonical orchestrator template, `lint_task_file` passed, `claim_next` claimed; header synced to `tasks/in-progress/`. No quota override was needed.

**Step 2 — RED first.** `test_smart_compact_config_tuned_for_500k_window` and `test_executor_enforces_post_task_compact_and_500k_window` failed on unmodified sources (`2 failed, 86 deselected`). A prelude `grep -rn "120000|160000|1000000" tests/` returned no SmartCompact threshold pins.

**Step 3 — Tuning.** `.opencode/smart-compact.jsonc` rewritten for 500k (`contextWindowTokens 500000`, `autoTrimRatio 0.20`, `warnRatio 0.25`, `warnAtTokens 90000`, `emergencyRatio 0.45`, `emergencyAtTokens 150000`, `rearmStep 0.05`, `preserveRecentTurns 1`, `taskMaxChars 2048`, `taskMaxWords 256`, `purgeErrors.turns 2`, `stripReasoning.thresholdChars 300`, `emergencyBudgetRatio 0.5`). `agents/cognitive-executor.md` replaced the stale "200k budget / 120k / 160k" sentence with the 500k config and added a mandatory `Post-task compaction` bullet (`compact_context` with `keepTurns: 0`, `mode: "compact"`/`"trim"` after closure/transition; `mode: "trim"`, `keepTurns: 1` before heavy QA handoffs). `docs/compaction.md` and `LLM.txt` were aligned to the same numbers, with stage artifacts directed to `~/.config/opencode/build/stage-prompts/`.

**Step 4 — Memory cleanup.** Updated `brain_turn_mode_line` (code-backed switch), `approval_gates_use_question_tool` (manual vs automatic gates), `global-install-upgrade` (25 skills, manual prompt + stage dest, superseded 2026-09-09 bullet), `upstream-upgrade-dep-sync` and `skill-sources-multiple-roots` (25 skills), `system-prompt-build-process` and `fragment-edit-regenerate-workflow` (personas, `--mode`, `--stages`, `--check`), `opencode_openchamber_versions_2026_11_02` (refreshed versions), `plugin_policy_magic_compact_2026_10_02` and `smart_compact_verified_2026_10_13` (SmartCompact 0.4.0 + 500k). `brain-model-routing-2026-10-24` was deleted via `delete_memory`; `brain-model-routing-2026-11-22` carries the consolidation note. `brain-hands-architecture-2026-08-21` and `mcp-tool-output-addressing` gained clarifying banners, and `active_proxy_mihomo_8118` plus `warp_magicdns_proxy_switch` were marked superseded by `all_proxies_disabled`. `rebuild_memory_index` now reports 44 shards.

**Step 5 — Living docs and CHANGELOG.** `agents/README.md`, `agents/DECISIONS.md`, `docs/DECISIONS.md`, and `CHANGELOG.md` were updated; ADRs recorded for the 500k tuning and post-task reset.

**Step 6 — Verification.** Targeted `rtk test` → 141 passed in 10.20s. `check_docs_sync` OK; `assemble_system_prompt.py --check` current; `lint_system_prompt_sync` in sync with 2 known pre-existing D4 warnings; banned-phrase grep exit 1; `lint_task_file` passed.

**Step 7 — Global sync.** Backed up `~/.config/opencode/smart-compact.jsonc` to a dated `.bak`, copied the repo config and `agents/cognitive-executor.md`, and verified byte identity via `cmp -s` for `smart-compact.jsonc`, `agents/cognitive-executor.md`, `agents/cognitive-discovery.md`, `system-prompt.md`, `system-prompt.manual.md`, 8 stage artifacts, `mcp-brain-bridge/*.py`, and `mcp-context-server/*.py`. `~/.config/opencode/agents/` holds only its two agent files and the skills root has no stray README/DECISIONS. No service restart was performed. Manager restart command: `systemctl --user restart mcp-brain mcp-context` (plus restart OpenCode/OpenChamber to load the new global smart-compact config).

**Pre-existing notes (not introduced here):** `lint_system_prompt_sync` carries 2 known D4 warnings; pytest shows 22 warnings; the full suite was not re-run beyond the targeted set. No `git add`, `git commit`, `git checkout`, or `git push` was run; `git mv` only for Kanban.

### QA Hotfix (docs/compaction.md + memory shards)

Reclaimed Task 452 from `tasks/qa/` to `tasks/in-progress/` via `git mv`; synced header and status. Added `test_docs_compaction_aligned_to_500k` to `tests/test_prompt_sync.py` and confirmed RED (`1 failed`), then GREEN (`1 passed`) after syncing `docs/compaction.md` JSONC snippet, L151/L162/L166-169, and merging the duplicate `- **Config:**` bullets. Fixed `.opencode/memory/workflows/global-install-upgrade.md` (`24` -> `25` skill DIRECTORIES) and `.opencode/memory/workflows/upstream-upgrade-dep-sync.md` (step 5 now installs `system-prompt.manual.md` and copies stage artifacts into `~/.config/opencode/build/stage-prompts/`). Ran `rebuild_memory_index` (44 shards). Re-verified targeted suite `142 passed`, `check_docs_sync` OK, `assemble_system_prompt.py --check` current, `lint_system_prompt_sync` in sync with the 2 known D4 warnings, banned-phrase grep exit 1, and `lint_task_file` passed. Global `smart-compact.jsonc` and `agents/cognitive-executor.md` remain byte-identical.

PO closure approval (verbatim): "Approved for closure". QA_PASSED and Code Review APPROVED / PO_REVIEW_PENDING recorded; moving to tasks/completed/ and committing via custom_context_commit_and_clean_task.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `dae11de98f5b0b0614a7bb352e958cac49279f1c`
<!-- END_GIT_DIFF -->

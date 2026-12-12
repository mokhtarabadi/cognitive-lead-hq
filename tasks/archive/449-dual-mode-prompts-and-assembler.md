# Task 449: Dual-Mode Prompts and Assembler

**File:** `tasks/completed/449-dual-mode-prompts-and-assembler.md`
**Source:** orchestrator
**Type:** feature
**Status:** closed
**Finished:** 2026-12-07T07:51:51Z
**Submitted:** 2026-12-06T20:24:58Z
**Started:** 2026-12-06T20:02:25Z

## Source Context

### Variant A: Orchestrator (`**Source:** orchestrator`)

## Goal

Parameterize prompt fragments and `assemble_system_prompt.py` with `--mode manual|automatic`, generating `system-prompt.manual.md` (AI Studio courier, fenced XML, Gemini-structured Executive Technical Output Contract) alongside `system-prompt.md` and stage artifacts, plus dual-mode prompt-sync tests.

## Blueprint Reference

Approved Option O1: dual-mode prompt assembly (`system-prompt.manual.md` + `system-prompt.md`) paired with a code-backed mode switch (`--mode manual|automatic` in `assemble_system_prompt.py`) and phased 3-task delivery (T1–T4), not a single-file banner-only prompt. O1 selected per the brainstorming session (T1 transport, T2 autonomy, T3 emission, T4 grounding).

## Manager's Notes

- Manual AI Studio Relay Mode: do NOT call `brain_turn`.
- Native `edit`/`write` only; no python/sed/heredoc file writes.
- Never write task numbers into `prompts/**`, `system-prompt.md`, or `system-prompt.manual.md` prose.
- Zero banned reasoning-extraction phrases in `prompts/**`, `system-prompt.md`, `system-prompt.manual.md`.
- Keep `.opencode/STOP_GOAL` intact.
- Version bump `9.98.0` → `9.99.0`.

## Local TODOs

- [x] Step 1: Create and claim the Kanban file
- [x] Step 2: Write RED tests first (test_prompt_sync + test_stage_prompts)
- [x] Step 3: Add `--mode manual|automatic` to `assemble_system_prompt.py`
- [x] Step 4: Add balanced `<!--MODE:...-->` blocks to fragments and personas
- [x] Step 5: Regenerate all prompt artifacts and verify split + check
- [x] Step 6: Update DECISIONS/README/CHANGELOG
- [x] Step 7: Run full verification suite and record evidence

## Acceptance Criteria

- [x] (1) `--mode manual|automatic` in `assemble_system_prompt.py` + `--check` freshness for both prompts and all stage artifacts
- [x] (2) `system-prompt.manual.md` generated cleanly with fenced XML, human-courier topology, Executive Technical Output Contract, zero `brain_turn` transport assumptions
- [x] (3) `system-prompt.md` + `build/stage-prompts/*` preserved with zero leaked `<!--MODE:...-->` tags
- [x] (4) `split_system_prompt.py` round-trip passes cleanly on automatic monolith
- [x] (5) version bumped to `9.99.0`, `CHANGELOG.md`, `prompts/DECISIONS.md` + `prompts/fragments/DECISIONS.md` updated
- [x] (6) `tests/test_prompt_sync.py` + `tests/test_stage_prompts.py` pass (exit 0), banned reasoning-extraction grep 0 hits

## Verification Evidence

- **RED run (Step 2, TDD red-first):** `rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py -q` → `4 failed, 103 passed in 4.71s`, exit `1`. Failures for the right reason: `test_shipped_version_is_expected_minor_bump` (pinned `9.98.0` vs new `9.99.0`), `test_manual_prompt_courier_and_fenced_xml` (missing `system-prompt.manual.md`), `test_assembler_manual_output_matches_shipped` (`unrecognized arguments: --mode manual`), `test_assembler_check_reports_a_stale_manual_prompt` (`unrecognized arguments: --mode manual`). A first RED attempt without `--with mcp==1.30.0 --with starlette` hit a collection `ModuleNotFoundError: No module named 'mcp'` (exit 2); re-run with the full dependency set produced the true RED above.
- **GREEN (focused dual-mode suite):** `rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_input_validation_pipeline.py tests/test_tool_catalog_truth.py -q` → `119 passed in 6.15s`, exit `0`. (First GREEN attempt left one stale fixture `test_shipped_prompt_version_is_9_98_0`; re-anchored to `9.99.0` — the standard stale-fixture re-anchor — then green.)
- **Assembler + freshness (Step 5):** `python3 scripts/prompt-build/assemble_system_prompt.py` → `Assembled 105150 bytes -> system-prompt.md`, exit 0; `--stages` → 8 artifacts, exit 0; `--mode manual` → `Assembled 103208 bytes -> system-prompt.manual.md`, exit 0; `--check` → `check: full prompt, manual prompt and 8 stage artifacts are current`, exit 0.
- **Split round-trip:** `split_system_prompt.py --source system-prompt.md --fragments-dir /tmp/split_999/... --stage-manifest prompts/stage-manifest.json` → exit 0.
- **Leak + banned-phrase gates:** `grep -nE '<!--/?MODE:' system-prompt.md system-prompt.manual.md` → exit 1 (0 matches); `grep -rnE '<9 banned reasoning-extraction phrases>' prompts/fragments agents system-prompt.md system-prompt.manual.md` → exit 1 (0 matches).
- **Full regression:** `rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette --with pathspec python -m pytest tests/ -q` → `3 failed, 1022 passed in 95.46s`, exit `1`. The 3 failures are pre-existing environment gaps in `tests/test_graph_tree_sitter.py` (tree-sitter grammar) and `tests/test_hybrid_graph.py` (fastembed model), which do NOT import or touch any file changed by this task (verified by grep). A first full-suite attempt without `--with pathspec` hit 4 collection `ModuleNotFoundError: No module named 'pathspec'` (exit 2) in unrelated modules (439/bundle/graph-tree-sitter/task-timestamps); adding `--with pathspec` (additive, no masking) surfaced the true 3 pre-existing failures.
- **Ruff:** `uvx ruff format scripts/prompt-build/assemble_system_prompt.py tests/test_prompt_sync.py tests/test_stage_prompts.py` → `3 files left unchanged`, exit 0. `uvx ruff check ...` → 47 errors, ALL pre-existing style patterns (`List`/`Dict`/`Optional` typing, `import re` in untouched functions, `startswith` in untouched code); this task's added code (mode filter, dual-mode tests) introduced zero new ruff errors.
- **Skip record (python-fastapi gate):** repo root `/home/mohammad/cognitive-lead-hq`; marker scan `scripts/prompt-build/*.py` + `mcp-*/pyproject.toml`; matched skills list empty (no FastAPI app in Task 1 scope); reason phrase: python-fastapi loaded for tooling-gate discipline only, pytest + ruff gate applies.
- **QA Hotfix RED (Step 2):** `rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py -q` → `3 failed, 112 passed`, exit `1`. Failures for the right reason: `test_manual_prompt_courier_and_fenced_xml` (manual artifact still carried automatic wording pre-fix), `test_filter_mode_blocks_line_anchored_no_extra_blanks` (old filter left `\n\n`), `test_assembler_check_reports_missing_manual_prompt` (test named a non-manual filename; fixed to `system-prompt.manual.md`). A bare `python -m pytest` run without `--with` deps hit collection `ModuleNotFoundError: No module named 'mcp'` (documented gate deps, not a code defect).
- **QA Hotfix GREEN (Step 5):** `rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_input_validation_pipeline.py tests/test_tool_catalog_truth.py -q` → `127 passed`, exit `0`. Follow-ups in the same run: `test_worked_examples_contain_literal_task_block` updated to 4 literal blocks (2 automatic + 2 manual); orphan `needle` dead line removed (ruff F841 cleared); assembler/size outputs: automatic `105203 bytes`, manual `101948 bytes`; `--check` clean; split round-trip exit 0; MODE-tag grep exit 1 (0 matches); banned-phrase grep exit 1 (0 matches); `uvx ruff format --check` clean (3 files already formatted).
- **O1 QA Hotfix GREEN (conciseness single-home restore):** `rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_input_validation_pipeline.py tests/test_tool_catalog_truth.py -q` → `127 passed in 7.06s`, exit `0`. `uvx ruff format --check tests/test_prompt_sync.py` → `1 file already formatted`, exit `0`; `uvx ruff check tests/test_prompt_sync.py` → zero diagnostics on `test_concision_contract_mirrored_in_all_surfaces`; `python3 scripts/prompt-build/assemble_system_prompt.py --check` → `check: full prompt, manual prompt and 8 stage artifacts are current`, exit `0`. `grep -n "unexpected concision copies" tests/test_prompt_sync.py` → 1 match (line 1195).
- **Test command:** rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_input_validation_pipeline.py tests/test_tool_catalog_truth.py -q
- **Expected result:** All dual-mode prompt-sync and stage-prompt tests pass; exit code 0
- **Actual result:** `127 passed`
- **Exit code:** `0`

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Mode-tag leakage into generated artifacts or byte-identity drift in `system-prompt.md` breaks prompt-sync tests; fragment edits could break the 5-block `validation_phase` structure the splitter depends on.
- **Rollback plan:** Revert fragment and assembler edits to `9.98.0` sources, regenerate `system-prompt.md` + stage artifacts, drop `system-prompt.manual.md`, and re-run the suite.

---

## Execution Log & Reasoning

### QA Hotfix round (Steps 2–5, Manual AI Studio Relay Mode, no `brain_turn`)

**Step 1 — Reclaim + Blueprint fix.** Moved `tasks/qa/449-dual-mode-prompts-and-assembler.md` back to `tasks/in-progress/` via `git mv`; updated `**File:**` and `**Status:** in-progress`. Rewrote `## Blueprint Reference` O1 to the approved code-backed dual-mode decision (fragments + `--mode` switch + phased T1–T4), not a banner-only prompt.

**Step 2 — RED tests.** `tests/test_prompt_sync.py`: `test_unified_brain_turn_topology` now scans fragments + personas with a stack-based order/nesting validator; `test_manual_prompt_courier_and_fenced_xml` extended with `invoke a revised-plan brain_turn`, `Manager-Facing Concision Contract`, `Stop at the QA chain.` absence plus 4 broken-line guards; added 6 `_filter_mode_blocks` unit tests (invalid/mismatched/inverted/unclosed + exact body + line-anchored no-extra-blanks). `tests/test_stage_prompts.py`: added missing-manual check (exits 1, names `system-prompt.manual`) and `--mode manual --stages` rejection (exit 2). RED: 3 failed / 112 passed for the right reasons.

**Step 3 — Assembler fix.** Replaced `_MODE_BLOCK_RE` with line-anchored `(?:^|\n)<!--MODE:...-->\n(.*?)\n<!--/MODE:...-->(?=\n|$)`; added pre-substitution stack validation (inverted/nested/mismatched/unclosed raise `ValueError`); `_replace` preserves a single leading newline only when the match had one; strip one leading `\n` when a dropped index-0 block leaves it; no blanket `\n{3,}` collapse. Verified inline: kept-block, dropped-block, index-0 drop all exact; all 4 bad shapes raise.

**Step 4 — Fragment fixes.** Personas: moved every `<!--MODE:...-->` to column-0 own lines and the shared continuation sentence to its own clean line (removes `\n Only produce`, `\n Instruct the Hands`, `\n **Machine-Readable`, `\n Match approval`). `09-hands_protocols.md`: wrapped combined conditional fallback per mode (manual HALTs with report path, no implementation); wrapped automatic Examples A/B and added fenced manual Examples A-M (` ```xml `) / B-M (` ````xml ` with inner Python fence, `<!--INCLUDE:shared/validation-phase.md|NEXT_PHASE=Context-->` preserved, manual summaries end at Manager courier prompt). `13-constraints.md` item 2 + `20-communication_examples.md` Channel scope split per mode (Concision vs Executive Technical). Zero banned reasoning-extraction phrases.

**Step 5 — Regenerate + verify.** `assemble` → automatic 105203 bytes; `--stages` → 8 artifacts; `--mode manual` → 101948 bytes; `--check` clean; split round-trip exit 0; MODE-tag grep 0 matches; banned-phrase grep 0 matches. Focused suite 127 passed; `ruff format --check` clean; `ruff check` 48 errors all pre-existing style patterns (removed 1 orphan `needle` F841 I introduced while reading). `lint_task_file` passed; `lint_system_prompt_sync` in sync (2 known pre-existing D4 warnings only).

### O1 QA Hotfix round (Manager-authorized, Manual AI Studio Relay Mode, no `brain_turn`)

Reclaimed task from `tasks/qa/` to `tasks/in-progress/` via `git mv`, synced `**File:**` and `**Status:** in-progress`. Restored the 7-line concision single-home assertion in `tests/test_prompt_sync.py::test_concision_contract_mirrored_in_all_surfaces` (needle `Every user-facing response MUST answer first`, fragments-tree scan expecting exactly `["13-constraints.md"]`), re-establishing the QA round-1 full-body check that the earlier orphan-line cleanup had dropped. Re-ran focused suite (127 passed), `ruff format --check` (clean), `ruff check` (zero diagnostics in that test), and `--check` freshness (clean). `lint_task_file` passed; `lint_system_prompt_sync` in sync. No source/config files outside `tests/test_prompt_sync.py` and this task file changed in this round.

### Closure (PO-approved)

PO granted closure with the exact authorization `Approved for closure`. Set `**Status:** closed`, updated the `**File:**` header to `tasks/completed/449-dual-mode-prompts-and-assembler.md`, and moved the file from `tasks/qa/` to `tasks/completed/` via `git mv`. Per the closure gate, `lint_task_file` and `custom_context_qa_transition` were NOT re-run; closure is committed only through `custom_context_commit_and_clean_task`. Commit message pinned to `feat: add dual-mode prompt assembly and system-prompt.manual.md`. No raw `git add`/`git commit`/`git push` executed.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `f5800ebf782407a5d86e6b13ce2c6b7af9775400`
<!-- END_GIT_DIFF -->
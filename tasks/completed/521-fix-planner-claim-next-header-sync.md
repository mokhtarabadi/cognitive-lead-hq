# Task 521: Fix planner claim_next header sync

**File:** `tasks/completed/521-fix-planner-claim-next-header-sync.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-27T20:47:25Z
**Submitted:** 2026-12-27T20:41:50Z
**Started:** 2026-12-27T20:39:02Z
**Estimate:** 0.5h

## Goal

Update `mcp-planner-server/server.py` `claim_next` so claiming a task atomically rewrites `**File:**` from `tasks/backlog/<name>.md` to `tasks/in-progress/<name>.md` and `**Status:**` to `in-progress` alongside stamping `**Started:**`.

## Manager's Notes

Evidence citations:

- `tasks/archive/513-brain-viewer-httpx-unit-and-graceful-sse-shutdown.md:92`
- `tasks/archive/514-fix-closure-xml-classification-and-relay-observability.md:97`
- `tasks/archive/515-full-auto-relay-chaining-ui-feedback-and-test-parity.md:119`
- `tasks/archive/517-relay-human-gate-idle-and-closure-provenance.md:95`

`claim_next` currently moves the file and stamps `**Started:**`, but it can leave `**File:**` on the backlog path. It rewrites `**Status:**` only when the value is exactly `open`. Initial statuses `backlog` and `open` must both end as `in-progress`. Preserve `**Estimate:**` and `**Deadline:**` headers. Do not change WIP, dependency, or QA-budget gates.

## Local TODOs

- [x] Inspect `claim_next` header rewrite behavior in `mcp-planner-server/server.py`
- [x] Add RED-first tests in `tests/test_planner_server.py` for `backlog` and `open` initial statuses
- [x] Rewrite `**File:**` and `**Status:**` atomically with the lane move and `**Started:**` stamp
- [x] Confirm `**Estimate:**` and `**Deadline:**` stay unchanged
- [x] Run the planner regression suite and record evidence

## Acceptance Criteria

- [x] RED-first unit tests in `tests/test_planner_server.py` cover `backlog` and `open` initial statuses
- [x] After a successful claim, `**File:**` is `tasks/in-progress/<name>.md` and `**Status:**` is `in-progress`
- [x] `**Started:**` is stamped, and `**Estimate:**` plus `**Deadline:**` are preserved
- [x] Existing planner claim gates and unrelated tests show zero regressions

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_planner_server.py tests/test_task_timestamps.py
- **Expected result:** RED first, then GREEN with header rewrite assertions passing
- **Actual result:** RED filter exited 1 with 4 failed. After the patch, `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_planner_server.py` reported `134 passed, 1 warning`. The mandated combined command exited 2 because `mcp-brain-bridge/.venv` cannot import `pathspec` while collecting `tests/test_task_timestamps.py`. The same interpreter and modules with `PYTHONPATH` set to `mcp-context-server/.venv/lib/python3.13/site-packages` reported `153 passed, 1 warning`. `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_planner_server.py tests/test_task_timestamps.py` reported `153 passed, 2 warnings`. `py_compile` of the planner server and planner tests exited 0.
- **Exit code:** planner suite 0; mandated combined command 2 on missing `pathspec`; pathspec-visible rerun 0; collecting-interpreter combined suite 0

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** A header rewrite could drop planner metadata or leave the file moved while headers stay stale.
- **Rollback plan:** Revert the `claim_next` header patch and the new planner tests.

---

## Execution Log & Reasoning

- Step 1: `schedule_tasks` left estimate unchanged at `0.5h` on `tasks/backlog/521-fix-planner-claim-next-header-sync.md`. `claim_next` moved the file to `tasks/in-progress/` and returned success. The live planner left `**File:**` on the backlog path, set `**Status:** in-progress`, and stamped `**Started:** 2026-12-27T20:39:02Z`. Bootstrap corrected only the File header to `tasks/in-progress/521-fix-planner-claim-next-header-sync.md`. Started and Estimate were left untouched. `head -n 10` confirmed File, Status, Started, and Estimate `0.5h`.
- Step 2: `mcp-planner-server/server.py` imports `os` at line 55, `re` at 56, `secrets` at 57, `shutil` at 58, `subprocess` at 59, `Path` at 65, and `Optional` at 66. `_stamp_header_once` is defined at line 985 and called from `claim_next` at line 1131. `claim_next` is defined at line 1034. Current success path moves first, replaces only `**Status:** open`, stamps Started, and swallows `OSError`. Graph `context-reports/graph_20261227_213226_7570d61d.json` was complete (106/106 files, 819/819 docs) and not stale, but `explain_node` found no `sym:mcp-planner-server/server.py#claim_next` or `_stamp_header_once` node, so callers were confirmed by grep. In `mcp-planner-server/` and `tests/`, `claim_next` callers are the definition plus tests in `tests/test_planner_server.py`, `tests/test_task_timestamps.py`, and `tests/test_planning_contracts.py`. `_stamp_header_once` callers are its definition, the claim_next call, and `tests/test_task_timestamps.py`. Existing claim tests at `tests/test_planner_server.py` lines 313-354 do not assert File or Status rewrites. `_write_task` writes an unbackticked `**File:**` line and names files `{id:03d}-task.md`.
- Stack-skill skip: root `/home/mohammad/cognitive-lead-hq`, marker `mcp-planner-server/pyproject.toml`, matched stack skills empty, reason Python MCP Starlette/FastMCP service with no matching framework stack blueprint.
- Assumption A1: the live `mcp-planner.service` still runs the pre-change installed copy, so this task's own File header needed the authorized bootstrap edit.
- Step 3 RED: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_planner_server.py -k "rewrites_file_and_status or rewrites_backlog_status or rolls_back_move or tracked_git_mv_passes_lint"` exited 1. All 4 new tests failed: open and tracked claims left `**File:**` on the backlog path; backlog status stayed `backlog` and File stayed unbackticked; rollback claim still succeeded because current `claim_next` never calls `os.replace` and swallows header `OSError`. Full failure text recovered with `rtk recall 8eedcb33ddedeb92`.
- Step 4: Added undecorated `_sync_claim_headers` immediately above `@_project_tool` on `claim_next`. The helper rewrites only the pre-`##` header zone, stamps Started through `_stamp_header_once`, and leaves body quotes untouched. `claim_next` now pre-reads the source, moves with `git mv` or `shutil.move`, writes a same-directory temp file, replaces atomically, and rolls the lane move back on `OSError`. `py_compile` exited 0. The 11-tool catalog test remains in the planner suite.
- Step 5: First combined RTK run exited 2 during collection of `tests/test_task_timestamps.py` with `ModuleNotFoundError: pathspec` (`rtk recall f189ad0d644e34c0`). Planner suite on the mandated interpreter then reported `134 passed`. Timestamp tests on the context-server project interpreter reported `19 passed`. Combined suites reported `153 passed` both with the collecting interpreter and with the bridge interpreter plus context-server `site-packages` on `PYTHONPATH`.
- Step 6: README measured-time section, ADR-018, and `CHANGELOG.md` `[Unreleased]` / `### Fixed` were updated. Re-verification repeated the same exits: mandated combined command 2, planner 134 passed, collecting interpreter 153 passed, `PYTHONPATH` rerun 153 passed. `git status -sb` shows `.opencode/cognitive-mode.json` still dirty from the pre-existing local relay switch, plus this task's source and doc edits. The index was empty. No `.tmp*` leftovers were found. This task did not edit the cognitive-mode file.
- Assumption A2: the prescribed bridge interpreter cannot collect timestamp tests without `pathspec`. That split is pre-existing. The passing gates are the planner suite on that interpreter and the combined suite once `pathspec` is importable.
- Living docs: `mcp-planner-server/README.md` and `DECISIONS.md` now state the claim header-sync contract. `tests/README.md` and `tests/DECISIONS.md` were read; the new planner tests stay inside the existing offline planner contract, so those test-slice docs were not changed.
- Summary: `lint_task_file` on `tasks/in-progress/521-fix-planner-claim-next-header-sync.md` passed. Acceptance criteria and definition-of-done boxes were checked against the recorded evidence. `git diff --cached --name-only` was empty and did not include `.opencode/cognitive-mode.json`.
- Pre-move closure audit:
  - `VERDICT: QA_PASSED` (QA Engineer Round 1; 0 reproducible defects)
  - `PO_REVIEW_PENDING` (Code Reviewer technical approval; 0 blockers, 0 should-fix, 0 nits)
  - Standalone Manager closure approval literal `"Approved for closure"` received in Brain ACP Chat at UTC `2026-12-27T20:45:56Z`
  - Closure gate check: `AGENTS.md` and `docs/conventions.md` name no repo-wide full-suite closure command. Zero source edits occurred since QA Round 1 (`134` planner / `153` combined passing, `py_compile` exit `0`).

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `fd97adc941bc22be5a2c80594950aa5c30d770cb`
<!-- END_GIT_DIFF -->

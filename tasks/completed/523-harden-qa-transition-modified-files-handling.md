# Task 523: Harden QA transition modified-files handling

**File:** `tasks/completed/523-harden-qa-transition-modified-files-handling.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-27T21:21:12Z
**Submitted:** 2026-12-27T20:58:28Z
**Started:** 2026-12-27T20:55:54Z
**Estimate:** 0.5h

## Goal

Harden `mcp-context-server/server.py` `custom_context_qa_transition` to pre-validate `modified_files` before moving the task file and automatically strip or remap the pre-move `task_file_path` if callers include it in `modified_files`, preventing partial-move staging failures.

## Manager's Notes

Evidence citation:

- `tasks/completed/520-final-cleanup-cwd-upgrade-workflow-and-v10-release.md:179`

The first QA transition moved the task file and then failed staging because `modified_files` still named the vanished in-progress path. Recovery used `stage_and_inject_diff`. The transition must stay atomic: validate paths first, remap the task file to its post-move path, and abort before any `git mv` when a listed path is missing.

## Local TODOs

- [x] Inspect `qa_transition` move and staging order in `mcp-context-server/server.py`
- [x] Add RED-first tests for a pre-move task path inside `modified_files`
- [x] Add RED-first tests that abort on a missing path before any lane move
- [x] Pre-validate `modified_files` and strip or remap the pre-move `task_file_path`
- [x] Run the context-server transition regression suite and record evidence

## Acceptance Criteria

- [x] RED-first tests prove passing `tasks/in-progress/<task>.md` inside `modified_files` succeeds atomically
- [x] After that call, the task file is in `tasks/qa/`, staged, and the factual diff is injected
- [x] Invalid missing paths abort cleanly BEFORE any `git mv` occurs
- [x] A failed pre-validation leaves the task file in its original lane

## Verification Evidence

- **Test command:** rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_friction_sensor.py tests/test_439_meta_contract.py tests/test_mcp_servers.py
- **Expected result:** Hotfix RED first, then GREEN for staged deletion, gitignore refusal, and task-file error prefix; 141 tests pass after the fix
- **Actual result:** Hotfix RED filter `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_friction_sensor.py -k "already_staged_deletion or untracked_gitignored or missing_markers"` exited 1 with 3 failed, 15 deselected. Full RED output: `rtk recall 8e409321dccf6395`. Failures were post-move `git add` exit 128 on `obsolete.py`, post-move ignored-file staging of `ignored.log`, and `invalid modified_files` wording on a malformed task file. After the patch, `python3 -m py_compile mcp-context-server/server.py tests/test_friction_sensor.py` exited 0. GREEN suite `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_friction_sensor.py tests/test_439_meta_contract.py tests/test_mcp_servers.py` reported 141 passed, 22 warnings in 22.75s. Stack-skill skip: root `/home/mohammad/cognitive-lead-hq`, marker `mcp-context-server/pyproject.toml`, matched stack skills empty, Python MCP FastMCP server with no matching framework stack blueprint. Prior implementation gate remains 138 passed before these three tests.
- **Exit code:** 0

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Remapping the wrong path could stage an unrelated file or hide a missing-file error after the lane move.
- **Rollback plan:** Revert the `qa_transition` validation and remap patch plus the new tests.

---

## Execution Log & Reasoning

- Step 1: `schedule_tasks` left `**Estimate:** 0.5h` unchanged. `claim_next` moved the file to `tasks/in-progress/` and set `**Status:** in-progress` with `**Started:** 2026-12-27T20:55:54Z`. Live planner left `**File:**` on the backlog path, so only that header was corrected to `tasks/in-progress/523-harden-qa-transition-modified-files-handling.md`. `**Started:**` and `**Estimate:**` were left untouched.
- Step 2: `mcp-context-server/server.py` imports `os` at line 21, `re` at line 22, `shutil` at line 23, `subprocess` at line 24, and `Path` at line 28. `qa_transition` starts at line 1698, with `@_project_tool` on line 1697. `tests/test_friction_sensor.py` holds the existing QA caller at lines 564-604.
- Step 3 RED: `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_friction_sensor.py -k "remaps_relative_pre_move or remaps_absolute_and_dot or aborts_before_move_on_missing or allows_deleted_tracked or aborts_before_move_on_workspace or never_remaps_unrelated"` exited 1. Result: 5 failed, 1 passed, 9 deselected. Relative and absolute pre-move paths failed after the lane move with `fatal: pathspec ... did not match any files`. Missing, escape, flag, and unrelated task paths also failed only after the move, so the task had already left `tasks/in-progress/`. `test_qa_transition_allows_deleted_tracked_file_in_modified_files` already passed because current `git add` stages a deleted tracked path. Full RED output: `rtk recall 72cfe697dceaea2b`.
- Step 4: Added undecorated `_prepare_qa_modified_files` immediately above `@_project_tool` on `qa_transition` at `mcp-context-server/server.py` line 1697. `qa_transition` now resolves the repo root, checks `**File:**` and diff markers, and validates `modified_files` before creating `tasks/qa/` or calling `git mv`. Staging uses the validated repo-relative list plus the destination. The success text includes `Remapped task path` only when the active task path was stripped.
- Step 5 GREEN: `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_friction_sensor.py tests/test_439_meta_contract.py tests/test_mcp_servers.py` exited 0 with 138 passed, 22 warnings in 37.28s.
- Step 6: Prepended ADR-025 above ADR-024, added the README atomicity bullet after the ZAC bullet, and appended the Unreleased Fixed changelog line while preserving the planner bullet. Re-ran the same regression command: exit 0, 138 passed, 22 warnings in 31.98s. `py_compile` exited 0. Index was clean before QA transition. `.opencode/cognitive-mode.json` remains a pre-existing unstaged local diff and was not edited by this task.

### QA Round 1 Hotfix

- `VERDICT: QA_REJECTED` Round 1 cited three findings. `V1` (blocker): an already-staged deletion found only by `git diff --cached` was placed in `validated_files`, then `git add` exited 128 after the lane move. `V2` (blocker): an untracked `.gitignore` path passed the exists check, then `git add` exited 1 after the lane move. `V3` (minor): unreadable task files and missing `**File:**` or diff markers returned `invalid modified_files` instead of `invalid task file`.
- RED-first tests were inserted after `test_qa_transition_never_remaps_unrelated_missing_task_path`: `test_qa_transition_allows_already_staged_deletion_without_git_add_crash`, `test_qa_transition_aborts_before_move_on_untracked_gitignored_file`, and `test_qa_transition_reports_invalid_task_file_before_move_on_missing_markers`.
- `_prepare_qa_modified_files` now returns a 4-tuple. Untracked ignored paths abort before `git mv` via `git check-ignore`. Disk-absent paths still in the index enter `files_to_stage`. Paths absent from disk and index but present in `git diff --cached --no-renames --name-only` enter `already_staged_deletions` and are never passed to `git add`. Task-file read and marker failures now say `invalid task file`. The success `Staged files:` line includes already-staged deletions. The helper stays undecorated above `@_project_tool`, so the 19-tool registry pin is unchanged.
- Living docs updated: README atomicity bullet, ADR-025 Decision and Rollback, and the Unreleased Fixed changelog line. The task file stayed in `tasks/qa/`. `.opencode/cognitive-mode.json` was not edited or staged.
- Assumption A1: the live `stage_and_inject_diff` daemon opens `task_file_path` relative to its own cwd. The first relative call staged the hotfix files, then failed with `No such file or directory`. The retry used absolute workspace paths and injected the factual diff. Cached names remain the five modified files plus this QA task.
- QA Round 2: VERDICT: QA_PASSED (141 passed, 0 failed; V1, V2, V3 closed).
- Code Review: PO_REVIEW_PENDING (0 blockers, 0 should-fix, 2 non-blocking NITs).
- Manager Closure Approval: Approved for closure at 2026-12-27T21:19:53Z.
- Closure gate: `AGENTS.md` and `docs/conventions.md` name no repo-wide full-suite closure test command. `docs/conventions.md` line 94 requires PO closure approval, which is recorded above. `git diff -- mcp-context-server/ tests/ CHANGELOG.md` was empty, so no code files changed after the verified 141-test green suite. No separate full-suite closure gate was run.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `da5799991f2e5ae600e5dac270c7919ea36f31c8`
<!-- END_GIT_DIFF -->

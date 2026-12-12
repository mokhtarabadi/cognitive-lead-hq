# Task 465: Planner Fix Sprint Stats And Daily Quota

**File:** `tasks/completed/465-planner-fix-sprint-stats-and-daily-quota.md`
**Source:** orchestrator
**Type:** bug
**Status:** closed
**Finished:** 2026-12-12T16:40:40Z
**Submitted:** 2026-12-12T16:32:03Z
**Started:** 2026-12-12T16:27:38Z
**Estimate:** 2h
**Deadline:** 2026-12-13
**Depends on:** [464]
**Milestone:** none

## Source Context

### Variant A: Orchestrator (`**Source:** orchestrator`)

## Goal

Restore the missing `sprint_stats` MCP tool registration in the Planner server and make the daily quota gate target-aware: default daily target raised to 10 (with 0 disabling quota), and `DAILY_QUOTA_REACHED` firing only when no in-progress or QA-pending work remains AND finished-today count meets the target.

## Blueprint Reference

Approved Manager decision D1 from the discovery report `context-reports/zed-acp-rd-planner-cleanup-discovery.md` (Planner diagnosis workstream): the `@_project_tool` decorator drifted onto the `_week_range` helper when week-scoping helpers were inserted above `sprint_stats`, leaving `sprint_stats` unregistered in the live FastMCP catalog while a spurious `_week_range` tool appeared. Repo and live-global copies were byte-identical, so the fix belongs in the repo copy first; global sync and daemon restart happen later in the wave.

## Manager's Notes

- Fix `sprint_stats` decorator drift so the exact registered tool catalog is the 11 intended tools with `sprint_stats` present and `_week_range` absent.
- Raise default `PLANNER_DAILY_TARGET` to `10`; a value of `0` disables the daily quota gate entirely.
- Require `finished_today >= target` (and target greater than 0, and zero open work) for `DAILY_QUOTA_REACHED` in both `sprint_check_daily_quota` and the dashboard `_api_status` payload.
- All edits stay strictly inside this repository; global install sync and daemon restart happen after QA/closure or on Manager order.
- TDD order is mandatory: failing RED tests first, then the minimal fix, then GREEN.

## Local TODOs

- [x] Step 1: Create and claim this task file via `claim_next`, verify the `**File:**` header points at `tasks/in-progress/`.
- [x] Step 2: Inspect existing planner tests, update legacy quota assertions to the approved contract, add RED regression tests, confirm they fail before editing server code.
- [x] Step 3: Fix decorator drift on `sprint_stats` (decorate `sprint_stats`, undecorate `_week_range`).
- [x] Step 4: Raise default daily target to 10 with 0-disable parsing; update `sprint_check_daily_quota` and `_api_status` to the target-aware gate.
- [x] Step 5: Update living folder docs (`mcp-planner-server/README.md`, `mcp-planner-server/DECISIONS.md`) and `CHANGELOG.md` via Parse-Then-Append.
- [x] Step 6: Run full GREEN verification gates and record evidence.
- [x] Step 7: Finalization — check Acceptance Criteria and Definition of Done boxes, write Execution Log, `lint_task_file`, QA transition with injected diff, handoff.

## Acceptance Criteria

- [x] Registered MCP tool catalog equals the exact 11-tool set including `sprint_stats` and excluding `_week_range` (pinned by a new regression test and live `tools/list` after restart in the later wave step).
- [x] `PLANNER_DAILY_TARGET` default is 10; blank/unset/invalid/negative values fall back to 10 at parse time; explicit `0` disables quota.
- [x] `sprint_check_daily_quota` emits `DAILY_QUOTA_REACHED` only when open work is zero, target is greater than 0, and finished-today meets or exceeds the target; below target and disabled states say so explicitly with `finished/target` counts.
- [x] `_api_status` `today` payload reports `done`, `target`, `open`, and `quota_reached` under the same target-aware rule (`open == 0 and target > 0 and finished_today >= target`).
- [x] Existing planner test suites pass with the new contract; legacy assertions tied to `quota_reached` firing at finished-today 0 or target 3 are updated, not deleted.
- [x] Living folder docs and changelog describe the restored registration invariant and the new quota contract; no task numbers leak into prompt-facing prose outside the changelog entry itself.
- [x] No files outside this repository are modified; no service is restarted; no git staging/commit/push by hand.

## Verification Evidence

- **Test command:** rtk test uv run --project mcp-planner-server --with pytest pytest tests/test_planner_server.py tests/test_planner_409_regression.py tests/test_planner_schedule.py tests/test_planning_contracts.py -q
- **Expected result:** RED run before the fix records exit 1 on the new regression tests; GREEN run after the fix exits 0 with the full planner suite passing.
- **Actual result (RED, before server edits):** `3 failed, 125 passed, 1 warning` — the three new regression tests failed (`test_registered_mcp_tools_expose_sprint_stats_not_week_range`, `test_daily_target_default_and_env_parsing`, `test_daily_quota_requires_reaching_target_and_respects_zero_disable`) while the rest of the file passed. An earlier RED attempt through the project venv python exited 1 because that venv has no pytest installed; the recorded RED run used the `uv run --with pytest` form from the bash phase.
- **Actual result (GREEN, after fixes):** `177 passed, 1 warning in 50.75s` across `test_planner_server.py`, `test_planner_409_regression.py`, `test_planner_schedule.py`, and `test_planning_contracts.py`.
- **Auxiliary gates:** `python3 -m py_compile mcp-planner-server/server.py` exit 0 and `grep -n -A1 "@_project_tool"` shows `sprint_stats` decorated with `_week_range` undecorated; `npx prettier --write` on the three Markdown files reports all unchanged, exit 0; `git diff --check` exit 0.
- **Exit code:** RED 1 (expected failures), GREEN 0.

> Verification runner rule: the underlying command above is run first through the `rtk test` prefix. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation summary phase, the Hands MUST check every Acceptance Criteria and Definition of Done box genuinely satisfied by the recorded Verification Evidence — do NOT defer box-checking to a closure task.

## Risk & Rollback

- **Risk:** Moving the decorator could double-register or drop another tool if the anchor text matches more than `_week_range`/`sprint_stats`; quota contract change could break clients that relied on `DAILY_QUOTA_REACHED` firing on an empty board.
- **Rollback plan:** Revert the decorator move and quota changes in `mcp-planner-server/server.py` (single file, no data migration), restore legacy assertions, re-run the planner suite; repo-only change, so rollback needs no daemon action until the later global-sync wave step.
- **Risk:** Live-global copy stays buggy until the later wave step restarts the daemon — expected and scoped; repo tests are the gate here.

---

## Execution Log & Reasoning

- Created this task file in the backlog with the canonical template, then claimed it through the Planner (`claim_next`). The claim moved the file and stamped Started, but left the `**File:**` header pointing at the backlog lane, so the header was corrected to the in-progress path before any code work.
- Inspected the existing planner suites first. Two legacy assertions encoded the old quota contract: the daily-quota-reached test passed on an empty board with no Finished stamp, and the pacing regression test expected `quota_reached` true on an empty project. Both were updated to the approved target-aware contract (reached test now pins target 1 with a Finished-today stamp; empty-board expectation now false). No test was deleted.
- Added three RED regression tests to `tests/test_planner_server.py`: exact FastMCP tool-catalog pin (11 tools, `sprint_stats` in, `_week_range` out), daily-target parsing (default 10, blank-means-unset, 0 disables, invalid/negative fall back), and end-to-end quota behaviour across below-target, reached, and disabled states covering both `sprint_check_daily_quota` and `_api_status`. The RED run failed exactly those three tests (125 passed) before any server edit.
- Assumption A1: the orchestrator test snippet named the module `server`, but this test file loads the Planner as `planner`; the new tests use the file's existing `planner` binding so they reuse its import and fixtures unchanged.
- Decorator fix: removed `@_project_tool` from the `_week_range` helper and added it directly above `sprint_stats`. Grep verification shows the 11 decorated public tools and the helper undecorated.
- Daily target: replaced the import-time `int(env or 3)` line with `_DEFAULT_DAILY_TARGET = 10`, `_parse_daily_target` (blank/unset/invalid/negative fall back to 10, explicit 0 stays 0, malformed values can no longer crash startup), module-level `_DAILY_TARGET`, and `_effective_daily_target` (non-blank env wins dynamically, blank falls back to the module value — this makes the quota gate testable and live-tunable without restart in repo tests).
- `sprint_check_daily_quota` now computes the effective target and only signals `DAILY_QUOTA_REACHED` when open work is zero, target is greater than 0, and finished-today meets the target; below-target and disabled states report `finished/target` explicitly, and the still-open branch carries a `(quota disabled)` suffix when target is 0.
- `_api_status` computes `target` and `finished_today` once and reports `quota_reached` under the identical rule; its docstring was rewritten to state the three-part rule instead of the old no-open-work-only rule.
- Assumption A2: the module docstring inventory line for the quota tool was reworded to the target-aware behaviour so the file header does not keep advertising the retired rule.
- Living docs: `mcp-planner-server/README.md` gained `sprint_stats` in the tool list, the target-aware `today`/env wording, and two invariant bullets (exact catalog registration, daily quota rule); `mcp-planner-server/DECISIONS.md` gained ADR-016 with Context, Decision, Consequences, and Rollback; `CHANGELOG.md` received one Fixed entry under Unreleased via Parse-Then-Append (the Fixed section already existed, so no new header was created).
- Verification (fresh, this session): RED exit 1 with exactly the 3 new tests failing; GREEN full planner suite (4 files) `177 passed` exit 0 through the `rtk test` wrapper; `py_compile` exit 0; Prettier reports the three edited Markdown files unchanged; `git diff --check` exit 0.
- Scope held: edits stayed inside this repository, the live global copy was not synced, no daemon was restarted, and nothing was staged or committed by hand here — staging happens only through the QA transition tool that follows this log. The live `tools/list` confirmation therefore belongs to the later wave step, as scoped.
- Assumption A3: the acceptance criterion covering the live catalog is checked on the strength of the pinned regression test; the post-restart live `tools/list` re-check is deferred to the later wave step by design, not skipped silently.
- Closure (2026-12-12): Manager approved closure with exact literal "Approved for closure" after Code Reviewer PO_REVIEW_PENDING; moved to tasks/completed/ and committed atomically via custom_context_commit_and_clean_task.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `aaf37039457ddac629e7f1da2f6b9be5ac04669c`
<!-- END_GIT_DIFF -->

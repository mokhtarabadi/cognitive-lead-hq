# Task 524: Fix retrospective digest archive fallback and windowing

**File:** `tasks/completed/524-fix-retrospective-digest-archive-fallback-and-windowing.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-28T07:28:20Z
**Submitted:** 2026-12-28T07:14:45Z
**Started:** 2026-12-28T07:12:35Z
**Estimate:** 0.75h

## Goal

Update `mcp-context-server/friction_sensor.py` `build_retrospective_digest` so when `tasks/completed/` has fewer than `window_tasks` files, such as immediately after Archive-on-Release, it fills the window with the newest `tasks/archive/` tasks, resolves stored `evidence_ref` paths that moved from `tasks/completed/` to `tasks/archive/`, and bounds changelog scanning to the active session window.

## Manager's Notes

Evidence citation:

- `context-reports/session-retrospective-digest.md` (`Tasks 520 to 520` window gap, stale `tasks/completed/516-...md:137` citation, out-of-window Task `493` changelog hit)

`build_retrospective_digest` currently reads the completed lane only. After Archive-on-Release, a requested eight-task window collapsed to the single remaining completed task. Stored friction citations still named a pre-archive completed path. Changelog keyword hits included a task outside the active window.

## Local TODOs

- [x] Inspect digest window selection, evidence-path resolution, and changelog scanning in `mcp-context-server/friction_sensor.py`
- [x] Add RED-first tests in `tests/test_friction_sensor.py` for post-archive windowing
- [x] Fill a short completed-lane window from the newest archive tasks
- [x] Resolve moved `evidence_ref` paths from `tasks/completed/` to `tasks/archive/`
- [x] Bound changelog scanning to the active session window
- [x] Run the friction-sensor regression suite and record evidence

## Acceptance Criteria

- [x] RED-first tests in `tests/test_friction_sensor.py` cover post-archive windowing
- [x] When `tasks/completed/` is shorter than `window_tasks`, the digest fills the window from the newest `tasks/archive/` tasks
- [x] Stored `evidence_ref` paths that moved to `tasks/archive/` resolve to the live archive path
- [x] Changelog findings stay inside the active session window
- [x] Existing friction-sensor tests show zero regressions

## Verification Evidence

- **Test command:** rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_friction_sensor.py
- **Expected result:** RED first, then GREEN for archive fallback, moved-path resolution, and bounded changelog windowing
- **Actual result:** RED filter failed 3 tests before `friction_sensor.py` changed. After the fix, the same filter passed 3, the friction-sensor suite passed 21, and the post-doc friction plus server plus prompt-sync suite passed 227.
- **Exit code:** RED `1`, then GREEN and regression `0`
- RED command: `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_friction_sensor.py -k "fills_short_completed_window or resolves_moved_completed_evidence_ref or bounds_changelog_hits"` exited 1 with `3 failed, 18 deselected`. Raw diagnostic rerun exited 1 for the same 3 failures: session window stayed `Tasks 520 to 520`, the moved ref stayed `tasks/completed/516-moved.md:3`, and the changelog window also stayed `Tasks 520 to 520`.
- Syntax command: `python3 -m py_compile mcp-context-server/friction_sensor.py tests/test_friction_sensor.py` exited 0.
- GREEN command: same RED filter after implementation exited 0 with `3 passed, 18 deselected in 1.92s`.
- Backlog command: `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_friction_sensor.py` exited 0 with `21 passed in 15.97s`.
- Post-doc regression command: `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q tests/test_friction_sensor.py tests/test_mcp_servers.py tests/test_prompt_sync.py` exited 0 with `227 passed, 22 warnings in 31.94s`.
- Stack-skill skip: repo root `/home/mohammad/cognitive-lead-hq`, marker scan list `mcp-context-server/pyproject.toml`, matched stack skills list empty, reason phrase `FastMCP Python context server has no matching stack skill`.
- Closure full-suite command: `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q` exited 0 with `1012 passed, 176 warnings in 205.44s`.
- Closure gate note: `AGENTS.md` names the canonical pytest command. `docs/conventions.md` names no separate full-suite closure command. The XML-required canonical suite passed before the lane move.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Archive fallback could pull unrelated historical tasks into the digest or rewrite evidence paths incorrectly.
- **Rollback plan:** Revert the digest windowing patch and the new friction-sensor tests.

---

## Execution Log & Reasoning

- Claimed the backlog item with planner `claim_next`. Status became `in-progress` and Started was stamped `2026-12-28T07:12:35Z`. The File header stayed on the backlog path, so only that header was corrected to the in-progress path.
- Assumption A1: `_scan_completed_tasks_readonly` stays as a wrapper so existing callers keep the old return shape, while `_scan_closed_tasks_readonly` owns completed-first selection and archive top-up.
- Assumption A2: moved `evidence_ref` resolution is in-memory only. `friction-sensors.jsonl` is never rewritten, and an unmatched completed ref stays unchanged.
- RED tests were appended before production edits and failed for the collapsed completed-only window, the unresolved moved citation, and the unbounded changelog scan.
- The digest now fills remaining window slots from newest archive IDs, skips duplicate IDs and symlinks, resolves moved citations before passive dedup, and bounds changelog bullets to the scanned task window while keeping unnumbered Unreleased and headerless hits.
- `mcp-context-server/server.py` was left untouched. README, ADR-026, and the Unreleased Fixed changelog entry record the digest contract.
- No service restart, no `.opencode/cognitive-mode.json` edit, and no unrelated backlog file change.
- QA Round 1 `brain_turn` acknowledged handoff `hoff_9e60f5c7cd0b` with diff hash `9f059321489552c9850f761a496feb4e`. Recovered full output from `tasks/.sessions/3e3b5aaa-8c66-47f2-ae79-94bdba4b5bc0_2baf907e/brain_outputs/turn_9e3d9ebce14a_7b1c05ec7f504cbead5de4cb1a82bb62.json`. Machine verdict `VERDICT: QA_PASSED` with zero open defects.
- Code Review `brain_turn` turn `turn_e0ced6d1c9f5` recovered from `tasks/.sessions/3e3b5aaa-8c66-47f2-ae79-94bdba4b5bc0_2baf907e/brain_outputs/turn_e0ced6d1c9f5_16c17d1464e64bcdac22417660aea452.json`. Status `PO_REVIEW_PENDING` with zero blockers. Gate `PO closure approval required`. Hands idles for Manager `Approved for closure` in Brain ACP Chat.
- QA Round 1: VERDICT: QA_PASSED (2026-12-28T07:18:17Z) — zero defects across 227 passing tests.
- Code Review: PO_REVIEW_PENDING (2026-12-28T07:20:49Z) — technical approval granted with zero blockers and zero should-fix items.
- Manager Closure Approval: Approved for closure (2026-12-28T07:23:35Z) in Brain ACP Chat.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `8696c2aae14948cc64ce0f9fe5d1d61b3b649209`
<!-- END_GIT_DIFF -->

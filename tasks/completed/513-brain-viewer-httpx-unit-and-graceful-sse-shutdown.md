# Task 513: Fix brain-viewer systemd httpx dependency and graceful SSE shutdown

**File:** `tasks/completed/513-brain-viewer-httpx-unit-and-graceful-sse-shutdown.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-27T12:54:46Z
**Submitted:** 2026-12-27T12:46:37Z
**Started:** 2026-12-27T12:43:08Z
**Estimate:** 1.5h
**Deadline:** 2026-12-27

## Goal

Add missing `--with 'httpx>=0.27'` and `TimeoutStopSec=10` to `services/brain-viewer.service`, update `docs/brain-viewer.md` launch flags and remove legacy `2>/dev/null`, wake and close open `/api/events` SSE streams immediately via `shutdown_event` + `timeout_graceful_shutdown=5` in `brain-viewer/server.py`, and add offline regression tests for dependency parity, fast SSE shutdown, and `cogntive:agent` tmux delivery.

## Manager's Notes

Brainstorm: not required — single-domain bug fix (missing httpx dependency and SSE shutdown hang in brain-viewer) with verified root causes and high reversibility; selected Option O1 over O2 (TimeoutStopSec-only would still SIGKILL before lifespan cleanup).

Stack-skill skip: root: /home/mohammad/cognitive-lead-hq; markers scanned: brain-viewer/server.py, services/brain-viewer.service, docs/brain-viewer.md, tests/test_brain_viewer_relay_delivery.py; matched stack skills: none; reason: Starlette/Uvicorn loopback service unit and SSE shutdown bug fix with no FastAPI/Flask/frontend framework migration.

Do not call `brain_turn`, do not run `git add`, `git commit`, `git checkout`, or `git push`, and do not restart systemd services or edit files outside `/home/mohammad/cognitive-lead-hq`. Do not edit `prompts/`, `system-prompt*.md`, `agents/`, `skill-templates/`, `mcp-context-server/`, `mcp-brain-bridge/`, `brain-viewer/tmux_delivery.py`, or `.opencode/cognitive-mode.json`.

## Local TODOs

- [x] Step 1: Create, schedule, and claim this task file
- [x] Step 2: Write failing offline regression tests first
- [x] Step 3: Add httpx and TimeoutStopSec to the user unit
- [x] Step 4: Wake and close SSE streams on shutdown
- [x] Step 5: Update operator docs launch flags and cutover snippet
- [x] Step 6: Update living folder docs and CHANGELOG
- [x] Step 7: Run verification gates, lint, and QA transition

## Acceptance Criteria

- [x] `services/brain-viewer.service` ExecStart includes `--with 'httpx>=0.27'` and the unit sets `TimeoutStopSec=10`
- [x] `docs/brain-viewer.md` launch command includes `--with 'httpx>=0.27'` and the cutover snippet uses `set -euo pipefail` with zero `2>/dev/null`
- [x] `brain-viewer/server.py` exposes `app.state.shutdown_event`, exits open `/api/events` streams when that event is set, and passes `timeout_graceful_shutdown=5` to Uvicorn
- [x] Offline tests cover third-party dependency parity, prompt SSE shutdown with zero remaining hub subscribers, and `cogntive:agent` tmux pointer delivery
- [x] `brain-viewer/README.md`, `brain-viewer/DECISIONS.md`, `tests/README.md`, `tests/DECISIONS.md`, and `CHANGELOG.md` record the dependency and graceful SSE stop contract

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer_relay_delivery.py tests/test_brain_viewer.py tests/test_brain_relay_v2.py
- **Expected result:** All selected suites pass with exit code 0 after the unit, docs, and SSE shutdown fixes.
- **Actual result:** GREEN. `rtk test` reported `64 passed, 1 warning in 20.34s`. Collect-only confirmed `64 tests collected`. `python3 -m py_compile brain-viewer/server.py` exited 0. `python3 scripts/check_docs_sync.py` printed `docs-sync: OK` and exited 0. `git diff --cached --name-only` was empty before QA transition.
- **Exit code:** 0

### RED run

- **Test command:** `mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer_relay_delivery.py -k "service_unit_and_docs or shutdown_event or cogntive_agent"`
- **Expected result:** Unit/docs and shutdown tests fail before the unit, docs, and server edits.
- **Actual result:** `FF.` with the two failures above. The tmux pane test passed because delivery already allowlists pane command `agent`.
- **Exit code:** 1

### GREEN gates

- **Compile:** `python3 -m py_compile brain-viewer/server.py` — exit 0
- **Test command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer_relay_delivery.py tests/test_brain_viewer.py tests/test_brain_relay_v2.py`
- **Expected result:** 64 collected tests pass with exit code 0
- **Actual result:** `64 passed, 1 warning in 20.34s`
- **Exit code:** 0
- **Docs sync:** `python3 scripts/check_docs_sync.py` — `docs-sync: OK`, exit 0
- **Index check:** `git diff --cached --name-only` — empty, exit 0
- **Stack-skill skip:** root `/home/mohammad/cognitive-lead-hq`; markers scanned `brain-viewer/server.py`, `services/brain-viewer.service`, `docs/brain-viewer.md`, `tests/test_brain_viewer_relay_delivery.py`; matched stack skills none; reason Starlette/Uvicorn loopback service bug fix with no FastAPI/Flask/frontend framework migration. Base gate is `rtk test` plus `lint_task_file`.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Incomplete SSE wake-up can still hang Uvicorn shutdown until systemd SIGKILLs the process, and a missed `--with httpx` keeps the user unit crash-looping after restart.
- **Rollback plan:** Revert `services/brain-viewer.service`, `brain-viewer/server.py`, `docs/brain-viewer.md`, the new tests, and the living-doc updates. Host drop-in cleanup stays outside this repo task.

---

## Execution Log & Reasoning

- Validation: AGENTS.md and referenced specs exist. Memory search for brain-viewer shutdown/httpx returned no shards. Mode is manual. No rule violation.
- Step 1: Created the backlog file, `schedule_tasks` wrote Estimate `1.5h` and Deadline `2026-12-27`, and `claim_next` moved the file to `tasks/in-progress/`.
- Assumption A1: `claim_next` left `**File:**` on the backlog path and `**Status:** backlog`, so both headers were corrected by hand to the in-progress path and `in-progress`.
- Pre-edit impact: scoped graph rebuild was complete. `sse_events` and `lifespan` are contained only by `brain-viewer/server.py`. `app.state.hub` is already assigned after Starlette construction.
- Step 2 RED: appended the three offline tests. Unit/docs and shutdown tests failed for the missing `httpx` flag and missing `shutdown_event`.
- Assumption A2: stock `httpx.ASGITransport` buffers the full SSE body until the generator ends, so the shutdown test arms `shutdown_event` after the hub subscriber appears, then asserts the completed body contains the initial `retry` and `ping` frames inside 1.5s.
- Steps 3-5: Unit ExecStart now includes `--with 'httpx>=0.27'` and `TimeoutStopSec=10`. `sse_events` races `queue.get()` against `shutdown_event.wait()`, cancels unfinished wait tasks, and unsubscribes in `finally`. Lifespan clears the event on entry and sets it as the first `finally` line. Uvicorn uses `timeout_graceful_shutdown=5`. Docs launch flags include `httpx`, and the cutover snippet uses DSP guards with zero `2>/dev/null`.
- Step 6: Updated `brain-viewer/{README,DECISIONS}.md` (ADR-022), `docs/README.md`, `tests/{README,DECISIONS}.md` (ADR-014), and `CHANGELOG.md` under `## [Unreleased]` `### Fixed`.
- Step 7: Compile, `rtk test` suite, and docs-sync all exited 0. Index was empty before QA transition.
- Pre-move closure audit:
  - `VERDICT: QA_PASSED` (QA Engineer Round 1)
  - `PO_REVIEW_PENDING` (Code Reviewer technical approval; 1 non-blocking nit)
  - Standalone Manager approval literal `"Approved for closure"` received at UTC timestamp `2026-12-27T12:52:14Z`
  - Full-suite closure test-gate check: neither `AGENTS.md` nor `docs/conventions.md` names a mandatory full-suite closure command. No extra suite was invented. Recorded green runs stay current (`64 passed`, `py_compile` exit 0, `docs-sync: OK`) with zero source edits since QA Round 1. Staged paths matched the Task 513 file set plus this task file.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `1a870bc857b20290b8fdfa941afcddfbf217f4d2`
<!-- END_GIT_DIFF -->

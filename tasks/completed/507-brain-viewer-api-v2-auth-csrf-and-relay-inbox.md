# Task 507: Brain viewer API v2 auth, CSRF, and relay inbox

**File:** `tasks/completed/507-brain-viewer-api-v2-auth-csrf-and-relay-inbox.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-26T19:25:01Z
**Submitted:** 2026-12-26T18:56:10Z
**Started:** 2026-12-26T18:43:28Z
**Estimate:** 4h
**Deadline:** 2026-12-28

## Goal

Harden Brain ACP Chat with API v2 loopback Bearer tokens, same-origin CSRF, 1-to-1 project binding, provenance-locked relay inbox export, and a `?v=18` Project & Relay strip.

## Manager's Notes

- **Brainstorm:** required — 7-seat session selected **Option O1** (loopback Bearer + cookie CSRF, SQLite schema v2, pure `gate_classifier.py`/`relay.py`, provenance-locked `tasks/.relay/inbox` export, and a compact Project & Relay strip).
- **Deciding tradeoffs:**
  - `T1`: Loopback-only Bearer tokens over exposing token auth through tunnels or forwarded headers.
  - `T2`: Same-origin CSRF plus `X-Requested-With: brain-viewer` on cookie token/relay mutations, keeping existing cookie login.
  - `T3`: 1-to-1 active `project_root` binding with worktree-safe canonicalization and explicit `force_rebind`.
  - `T4`: Provenance gate requiring Manager plan/closure literals before implementation/closure XML export; discovery and hotfix stay ungated.
  - `T5`: Inbox-file delivery under `tasks/.relay/inbox` with symlink refusal and atomic `0600` writes; tmux driver metadata is stored but inbox is the default port.
- **Rejected options:** `O2` (auto-execute Hands XML from the chat UI) and `O3` (cookie-only auth without CSRF or loopback Bearer).
- **Stack-skill skip note (Binding Fallback Rule):** Root `/home/mohammad/cognitive-lead-hq`; markers scanned: `pyproject.toml`, `package.json`, `brain-viewer/server.py`; matched exact stack skill: none (`brain-viewer` uses Starlette + vanilla JS). Loaded `python-fastapi` for Python typing, SOLID, and API boundary discipline only.
- **Scope exclusions:** Do not touch `mcp-brain-bridge/`, `scripts/web-shell-proxy.py`, `tools/prompt-composer/`, `system-prompt*.md`, `agents/`, or `brain-viewer/static/sw.js`.

## Local TODOs

- [x] Phase 1: Task file setup, `DESIGN.md` 4-state matrix, `gate_classifier.py`, and `relay.py`.
- [x] Phase 2: Loopback Bearer/CSRF helpers and SQLite schema v2.
- [x] Phase 3: API v2 wiring, `--create-token` CLI, and `?v=18` relay strip.
- [x] Phase 4: 4-category tests, living docs, and `CHANGELOG.md`.
- [x] Lint the task file and QA-transition.
- [x] QA Round 1 hotfix (F1-F5, M1)

## Phase 1: Task File Setup, DESIGN.md Update & Pure Relay/Gate Modules

### Local TODOs

- [x] Create, schedule, and claim this task; ignore `tasks/.relay/`.
- [x] Update `DESIGN.md` 4-State UI Matrix for the Project & Relay strip and Send to Hands action.
- [x] Create pure stdlib `brain-viewer/gate_classifier.py`.
- [x] Create `brain-viewer/relay.py` with project validation, provenance gates, and `HandsDeliveryPort`.

## Phase 2: Auth/CSRF Hardening & SQLite Store v2

### Local TODOs

- [x] Extend `brain-viewer/auth.py` with loopback Bearer and same-origin CSRF helpers.
- [x] Extend `brain-viewer/store.py` with idempotent schema v2 and CRUD.

## Phase 3: `brain-viewer/server.py` API v2, CLI Bootstrap & Static UI `?v=18`

### Local TODOs

- [x] Wire API v2, auth/CSRF, and provenance-locked relay in `brain-viewer/server.py`.
- [x] Upgrade `brain-viewer/static/{index.html,viewer.css,viewer.js}` to `?v=18`.

## Phase 4: 4-Category TDD Tests, Living Folder Docs & Verification

### Local TODOs

- [x] Write 4-category TDD tests in `tests/test_brain_viewer.py` and bump `?v=17` assertions to `?v=18`.
- [x] Update living folder docs, `docs/brain-viewer.md`, and `CHANGELOG.md`.
- [x] Run the verification commands, lint the task file, and QA-transition.

## Acceptance Criteria

- [x] `DESIGN.md` defines the 4-state matrix for `#relay-status-bar`/`#relay-popover` and `.btn-relay-export`.
- [x] `gate_classifier.py` extracts Hands XML with CommonMark fences, guards approval literals, and classifies assistant messages.
- [x] `relay.py` validates project roots, Hands targets, provenance, and writes symlink-safe inbox files.
- [x] Cookie auth gains same-origin CSRF; loopback Bearer tokens require scopes and reject forwarded requests.
- [x] Store schema v2 persists project binding, sender/gate metadata, API tokens, relay turns, and handoffs with 1-to-1 active `project_root`.
- [x] API v2 routes, `--create-token` CLI bootstrap, and `?v=18` relay strip/export UI are wired.
- [x] 4-category tests, unfiltered suites, docs sync, and living docs all pass.

## Verification Evidence

- **Test command:** rtk test uv run --offline --project mcp-brain-bridge --with pytest python -m pytest tests/test_brain_viewer.py -q
- **Expected result:** All unfiltered suites, syntax checks, and `scripts/check_docs_sync.py` exit `0`.
- **Actual result:** QA Round 1 hotfix suites: brain-viewer `45 passed, 1 warning`. Web-shell `127 passed`. MCP servers `100 passed, 22 warnings`. `python3 -m py_compile` and `node --check brain-viewer/static/viewer.js` succeeded. `python3 scripts/check_docs_sync.py` printed `docs-sync: OK`. `git diff --cached --name-only` listed only Task 507 files.
- **Exit code:** `0`

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

| Exact command | Expected result | Exit code |
| --- | --- | --- |
| `python3 -m py_compile brain-viewer/gate_classifier.py brain-viewer/relay.py brain-viewer/auth.py brain-viewer/store.py brain-viewer/server.py` | no output | `0` |
| `node --check brain-viewer/static/viewer.js` | no syntax error | `0` |
| `rtk test uv run --offline --project mcp-brain-bridge --with pytest python -m pytest tests/test_brain_viewer.py -q` | `45 passed, 1 warning` | `0` |
| `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_web_shell.py -q` | `127 passed` | `0` |
| `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_mcp_servers.py -q` | `100 passed, 22 warnings` | `0` |
| `python3 scripts/check_docs_sync.py` | `docs-sync: OK` | `0` |
| `git diff --cached --name-only` | only Task 507 files | `0` |

TDD RED (original implementation): first full-suite RTK run failed (`4 failed / 41 passed`). Failures were legacy schema unique-index creation before `project_root` existed, forwarded Bearer GET `/api/sessions` returning `401` instead of `403`, closure export scanning approval after the target XML, and Node sandbox / CSS selector gaps. After those fixes, a raw diagnostic rerun passed `45`, then the RTK-prefixed suite above passed.

TDD RED (QA Round 1): targeted RTK run of the four Task 507 tests failed (`4 failed / 41 deselected`). Raw diagnostic confirmed F1 port-mismatch login returned `200` instead of `403`, slug-only PATCH returned `200` instead of `400`, second closure export returned `200` instead of `409`, and the Node relay oracle failed before the F5 session-switch and token-wipe assertions. After F1–F5, the same targeted RTK run passed `4`, then the full unfiltered suites above passed.

Strict Tooling Gate skip: root `/home/mohammad/cognitive-lead-hq`; markers scanned `pyproject.toml`, `package.json`, `brain-viewer/server.py`; matched exact stack skill none (`brain-viewer` uses Starlette + vanilla JS). Loaded `python-fastapi` for discipline only. Gate used the XML bash-phase suites plus syntax and docs-sync checks.

Live browser QA skip: `127.0.0.1:8110` is the deployed unit and was not restarted onto this worktree, so a live snapshot would not exercise `?v=18`. UI coverage is the Node VM tests plus `node --check`.

Closure gate check: `AGENTS.md` and `docs/conventions.md` were read for a full-suite closure test command. Neither file names one. No suite command was invented. Already-recorded passing suites remain the evidence: `tests/test_brain_viewer.py` `45 passed`, `tests/test_web_shell.py` `127 passed`, `tests/test_mcp_servers.py` `100 passed`, and `scripts/check_docs_sync.py` `docs-sync: OK`.

## Definition of Done

The task is NOT done unless ALL of the following are true:

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** CSRF or Bearer regressions lock out the existing cookie chat, a project-root bind writes outside the worktree, or an unapproved implementation XML is exported.
- **Rollback plan:** Revert the listed brain-viewer, static, docs, test, `.gitignore`, `DESIGN.md`, and `CHANGELOG.md` files and restore `?v=17`.

## Execution Log & Reasoning

Manual courier mode is active. No `brain_turn` call was made.

- Assumption A1: when an assistant message contains more than one Hands XML block, the first complete block decides classification.
- Assumption A2: only the exact path `/tmp` is a forbidden project root; descendants remain bindable.
- Assumption A3: existing TestClient cookie POSTs omit `Origin`, so CSRF stays compatible unless Origin, Sec-Fetch-Site, or the explicit `X-Requested-With` header is required.
- Assumption A4: Planner `schedule_tasks` live schema uses `assignments=`, not `schedule=`. Used the estimate and deadline already recorded in the headers.
- Assumption A5: `claim_next` previously left `**File:**` on the backlog path; the header was corrected to the in-progress path.
- Assumption A6: TDD required the M1 oracles before the F1–F5 code edits, even though the hotfix XML listed tests last.
- Assumption A7: the first successful closure export still needs a fresh `PO_REVIEW_PENDING` and Manager approval after an earlier unexported closure XML, because F2 treats every preceding implementation or closure assistant turn as a boundary.
- Assumption A8: CLI `--create-token` ran under the pytest interpreter so the Starlette/ACP environment matched the suite; the XML `python3` form would miss that venv.
- Assumption A9: Node notification oracles set `document.hidden` because alerts default to unfocused-only; EventSource listeners are captured per instance so session reloads do not double-fire.

Phase 1 added gitignore `tasks/.relay/`, DESIGN 4-state rows, pure `gate_classifier.py` (CommonMark fences, ADR-008 early-close scan, truncated XML diagnostics, English approval literals), and `relay.py` (root validation, slug, Hands target, provenance, symlink-safe inbox delivery).

Phase 2 kept existing `auth.py` symbols and added Bearer mint/extract, loopback-direct checks, and same-origin CSRF. `store.py` gained additive schema v2. The active `project_root` unique index is created in `_migrate_schema()` after ALTER TABLE so legacy databases still migrate.

Phase 3 wired API v2, cookie CSRF, loopback Bearer scopes, project binding, classified turns, SSE `relay_gate`, inbox export/ack, and `--create-token`. Remaining GET routes moved from `_current_user` to `_require_auth` so forwarded Bearer requests return `403` instead of collapsing to `401`. Static assets bumped to `?v=18` with the relay strip, settings popover, and Send to Hands export. Logout wipes a newly minted token.

Phase 4 added five 4-category tests and bumped `?v=18` assertions. Living docs, ADR-020, operator guide, and CHANGELOG were updated. Scope exclusions stayed untouched: `mcp-brain-bridge/`, `scripts/web-shell-proxy.py`, `tools/prompt-composer/`, `system-prompt*.md`, `agents/`, and `brain-viewer/static/sw.js`.

QA Round 1 hotfix stayed on the existing QA task. F1 compares a Host header without a port against the Origin scheme default. F2 scopes closure provenance to messages after the latest preceding implementation or closure XML and exports `validate_project_slug`. F3 skips active-root uniqueness while a session is archived. F4 validates slug-only PATCH, lets expired-cookie logout return `200` after CSRF, records cancelled turns, includes `turn_id` on `turn_error`, and hydrates `GET /api/sessions/{id}` with `active_gate`. F5 wipes the minted token on every relay popover close and scopes the gate pill to the selected session. M1 extended the four Task 507 tests with deterministic oracles. ADR-020, `docs/brain-viewer.md`, and CHANGELOG were updated only where the previous sentences conflicted with those contracts.

Handoff block:
- Lane: qa
- Files-Touched: `CHANGELOG.md`, `brain-viewer/{auth.py,relay.py,store.py,server.py,static/viewer.js,DECISIONS.md}`, `docs/brain-viewer.md`, `tests/test_brain_viewer.py`
- Last-Verification: RTK brain-viewer `45 passed`, web-shell `127 passed`, mcp-servers `100 passed`, docs-sync OK
- Open-Blockers: none
- Next-Action: lint_task_file then stage_and_inject_diff

Closure gates recorded before move:
- QA Engineer Round 2 verdict: `QA_PASSED` (all Round 1 items `F1`–`F5` and `M1` verified closed)
- Code Reviewer final review verdict: `PO_REVIEW_PENDING` (technically approved, zero blockers)
- Manager closure approval: standalone literal `Approved for closure` recorded at `2026-12-26T19:19:59Z` (`2026-12-26T20:19:59+01:00`)
- Acceptance Criteria and Definition of Done checkboxes remain checked against the recorded Verification Evidence.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `c02e3e085cd92006ac5f2420f15e9373ef3dde78`
<!-- END_GIT_DIFF -->

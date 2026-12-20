# Task 496: Add close/kill session action to web-shell left sidebar

**File:** `tasks/completed/496-web-shell-close-session-sidebar.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-20T10:43:44Z
**Submitted:** 2026-12-20T10:33:47Z
**Started:** 2026-12-20T10:27:56Z
**Estimate:** 3h
**Deadline:** 2026-12-20

## Source Context

## Goal

Add a CSRF-protected `POST /api/tmux/kill-session` endpoint in `scripts/web-shell-proxy.py` and a two-click confirmation close/kill button on each session row in the `web-shell` left sidebar (`scripts/web-shell-sidebar.js`) so old tmux sessions can be removed directly from `https://shell.surfshield.org/`.

## Blueprint Reference

Brainstorm: required — Option O1 selected (tradeoffs T1-T3: locked POST /api/tmux/kill-session with multi-client switchover to deterministic fallback, 409 on last session, poll-safe 2-click x -> ? sidebar control with non-destructive actionError, sessions only); O2 rejected for sibling-tab disconnects and concurrent last-2-session race; O3 rejected for 260px rail clutter and out-of-scope window/pane kills.

## Manager's Notes

- Target app: **`web-shell`** (`ttyd` + `tmux` via `scripts/web-shell-proxy.py` and `scripts/web-shell-sidebar.js`, served behind `https://shell.surfshield.org/`), NOT `brain-viewer` (`127.0.0.1:8110`).
- Current verified state:
  - `scripts/web-shell-proxy.py` (lines 568–627) only exposes `GET /api/tmux/tree`, `POST /api/tmux/switch`, `POST /api/tmux/new-session`, and `POST /api/tmux/new-window`. There is no close/kill/delete endpoint.
  - `scripts/web-shell-sidebar.js` (lines 821–873) renders only chevron (collapse/expand), session switch button, and `+` (new window) per session header. There is no `⋯` menu or close button.
  - Users can currently only remove an old session from inside tmux (`tmux kill-session -t <name>` or `Ctrl+b s` -> `x` -> `y`).
- Keep the existing security model: exact `SESSION_RE` validation, `=session` exact tmux target prefix, `_check_csrf` same-origin enforcement on `POST /api/tmux/*`, `textContent` + `createElement` only rendering in the sidebar, and no page reload / WebSocket disconnect.
- Confirm whether window/pane kill buttons are out of scope (default: sessions only unless the Brain/Manager widens scope during planning).
- Never store credentials in task files, docs, or code.

## Local TODOs

- [x] Inspect `scripts/web-shell-proxy.py`, `scripts/web-shell-sidebar.js`, `docs/web-shell.md`, and `tests/test_web_shell.py`
- [x] Add `POST /api/tmux/kill-session` handler in `scripts/web-shell-proxy.py` with CSRF check, `SESSION_RE` validation, `has-session` existence check, active-client handling (switch attached client to another remaining session before killing if applicable, or reject cleanly if it is the last session—decide in plan), and updated tree response
- [x] Add a 2-click confirm close/kill button (`×` -> `?` with timeout reset) on each session header in `scripts/web-shell-sidebar.js` with accessible `aria-label`, matching theme styling, and keyboard/drawer behavior
- [x] Add unit/integration tests covering valid kill, missing session (`404`), invalid session name (`400`), CSRF rejection (`403`), and sidebar 2-click confirmation in `tests/test_web_shell.py`
- [x] Update `docs/web-shell.md` to document the new sidebar close/kill action and endpoint
- [x] Verify functionality and run `rtk test`

## Acceptance Criteria

- [x] `POST /api/tmux/kill-session` rejects non-POST methods (`405`), cross-origin requests (`403`), invalid session names (`400`), and nonexistent sessions (`404`)
- [x] Killing an existing detached or non-active tmux session succeeds (`200`) and returns the refreshed `/api/tmux/tree` payload without that session
- [x] Killing the currently attached/active session behaves safely per the approved plan (switches the client to a remaining session first or fails cleanly with a clear error) without dropping the browser tab into a broken state
- [x] Each session row in `scripts/web-shell-sidebar.js` shows a close/kill control requiring two clicks (confirm within timeout) so accidental single clicks never kill a session
- [x] Rendering stays XSS-safe (`createElement` + `textContent` only) and `docs/web-shell.md` documents the new action
- [x] Automated tests in `tests/test_web_shell.py` pass with exit code 0

## Verification Evidence

- **Test command:** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_web_shell.py -q`
- **Expected result:** All web-shell proxy and sidebar tests pass with exit code 0
- **Actual result:** `SUMMARY: 112 passed in 53.10s`
- **Exit code:** `0`
- **RED proxy run:** `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_web_shell.py -k "kill_session or kill_active" -q` -> `3 failed, 108 deselected in 2.70s` (exit `1`, `404` on unimplemented `/api/tmux/kill-session`)
- **GREEN proxy run:** same command -> `3 passed, 108 deselected in 2.78s` (exit `0`)
- **RED sidebar run:** `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_web_shell.py -k "test_sidebar_close_session_two_click_confirm_node_matrix" -q` -> `1 failed, 111 deselected in 0.76s` (exit `1`, `AssertionError: expected .clws-kill-sess on single session`)
- **GREEN sidebar run:** `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_web_shell.py -k "sidebar" -q` -> `7 passed, 105 deselected in 3.14s` (exit `0`)
- **Syntax & docs-sync gate:** `python3 -m py_compile scripts/web-shell-proxy.py && node --check scripts/web-shell-sidebar.js && python3 scripts/check_docs_sync.py` -> `docs-sync: OK` (exit `0`)
- **Task-number prose gate:** `grep -En "Task 496|#496" docs/web-shell.md scripts/README.md scripts/DECISIONS.md` -> 0 hits (exit `1`)
- **XSS & inline-script gate:** `grep -En "\.innerHTML|</script" scripts/web-shell-sidebar.js` -> 0 hits (exit `1`)
- **QA Round 1 RED regression run (`V1`–`V3`, `M1`):** `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_web_shell.py -k "test_sidebar_close_session_two_click_confirm_node_matrix" -q` -> `1 failed, 111 deselected in 0.69s` (exit `1`, `AssertionError: undefined !== true` on connected focus check `oldBtnArmed._focused`)
- **QA Round 1 GREEN full suite:** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_web_shell.py -q` -> `SUMMARY: 112 passed in 55.67s` (exit `0`)
- **QA Round 1 syntax/docs/XSS gate:** `node --check scripts/web-shell-sidebar.js && python3 scripts/check_docs_sync.py && grep -En "\.innerHTML|</script" scripts/web-shell-sidebar.js` -> `docs-sync: OK`, `xss_rc=1` (exit `0` for `node --check` and `check_docs_sync.py`, `1` = 0 hits for XSS grep)

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Accidentally killing an active tmux session running an agent or shell, or disconnecting the browser's attached tmux client when the last session is removed.
- **Rollback plan:** Revert the changes in `scripts/web-shell-proxy.py`, `scripts/web-shell-sidebar.js`, `docs/web-shell.md`, and `tests/test_web_shell.py`. Existing tmux sessions survive proxy restarts (`KillMode=process`).

---

## Execution Log & Reasoning

- **Stack skill fallback record:** This slice uses stdlib Python 3 `asyncio` (`scripts/web-shell-proxy.py`) and zero-build vanilla browser JS (`scripts/web-shell-sidebar.js`) inside HQ, so no downstream app stack skill matches and the global workflow skills (`kanban-lifecycle`, `testing-verification`, `versioning-and-release`) govern this task.
- **Schedule & claim:** Scheduled via Planner MCP (`schedule_tasks`: `496:3h:2026-12-20`) and claimed via `claim_next` into `tasks/in-progress/496-web-shell-close-session-sidebar.md`.
- **Implementation summary (Option O1, sessions only):**
  - `scripts/web-shell-proxy.py`: added `self._tmux_mutation_lock = asyncio.Lock()` in `WebShellProxy.__init__`, registered `POST /api/tmux/kill-session` in `_handle_api`, and implemented `_handle_kill_session` with strict `SESSION_RE` validation (`400`), raw line-based `list-sessions` check (`404`), sole-session guard (`409`), deterministic fallback selection (`web` if present, else first sorted), pre-kill migration of every live attached client on the target session (tolerating mid-flight disconnects while aborting with `500` if still live), exact `kill-session -t =<session>`, and refreshed tree response.
  - `scripts/web-shell-sidebar.js`: added `KILL_CONFIRM_MS = 4000`, `DESIGN.md` `--gd-*` CSS rules for `.clws-kill-sess` (including `min-width:30px` desktop / `min-width:44px` drawer touch target and `prefers-reduced-motion`), poll-safe `pendingKillSession` / `pendingKillTimer` / `killingSession` / `actionError` state, JSON `{error}` parsing in `apiRequest`, two-click `×` -> `?` button rendering with `createElement` + `textContent` only (disabled when `sessions.length <= 1`), focus transfer to the armed `?` button, TUI-safe `Escape` cancellation only when the armed button has focus, drawer/WS cleanup, and `pendingKillSession` getter on the controller.
  - `tests/test_web_shell.py`: added 3 proxy tests (`test_proxy_kill_session_validation_csrf_and_last_session_409`, `test_proxy_kill_active_session_migrates_all_attached_clients`, `test_proxy_concurrent_kill_session_preserves_last_surviving_session`) and 1 Node VM sidebar test (`test_sidebar_close_session_two_click_confirm_node_matrix`), verified red-first then green (`112 passed`).
  - Docs synced: `docs/web-shell.md`, `scripts/README.md`, `scripts/DECISIONS.md` (`ADR-018`) with zero task numbers in prose, plus `CHANGELOG.md` Parse-Then-Append entry.
  - Left `scripts/web-shell.sh`, A1 auth, and live `web-shell.service` untouched as instructed (live restart deferred until post-closure approval).
  - Note: Initial `test_sidebar_close_session_two_click_confirm_node_matrix` fake-DOM helper omitted `get firstChild()` and used `sandbox.WebShellSidebar` instead of `require()`; both test-harness issues were fixed in `tests/test_web_shell.py` without weakening any assertion.
- **QA Round 1 hotfix (`V1`, `V2`, `V3`, `M1`):**
  - `V1` (connected focus): deferred `btnToFocus.focus()` in `render(focusKillSessionName)` until after `listEl.appendChild(group)` so real browsers focus the newly armed `?` button.
  - `V2` (background refreshes preserve `actionError`): passed `{ preserveActionError: true }` from the delayed post-WS-open refresh, `visibilitychange`, `window` `focus`, and `setInterval` poll calls (keeping explicit `Retry` and initial `mountDom` load clearing `actionError`).
  - `V3` (mobile drawer focus guard): guarded `win.term.focus()` inside `killSession` with `!isDrawer` so mobile users stay in the drawer after closing a session.
  - `M1` (regression test oracles): updated `test_sidebar_close_session_two_click_confirm_node_matrix` in `tests/test_web_shell.py` to enforce DOM connectedness in `focus()`, use numeric tmux IDs (`@1`/`%1`, `@2`/`%2`), test `visibilitychange` + `window` `focus` preservation of `409` `actionError`, `404` follow-up `GET /api/tmux/tree` with preserved error text, in-flight double-click `disabled` + `aria-busy` guard, and mobile drawer `termFocusCalls === 0`. Total suite count stayed `112 passed`, so `CHANGELOG.md` remained unchanged.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `581d2418f6ad03c1c1dc301f8092aa6d6db9184d`
<!-- END_GIT_DIFF -->

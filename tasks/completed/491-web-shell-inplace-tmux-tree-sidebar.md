# Task 491: Web shell in-place Ctrl+b s tmux tree sidebar and hook fix

**File:** `tasks/completed/491-web-shell-inplace-tmux-tree-sidebar.md`
**Source:** orchestrator
**Type:** feature
**Status:** closed
**Finished:** 2026-12-19T13:21:56Z
**Submitted:** 2026-12-19T12:54:55Z
**Started:** 2026-12-19T12:43:11Z
**Estimate:** 4h
**Deadline:** 2026-12-20

## Goal

Fix the `(null):0: no current client` tmux view-mode bug caused by bare global `refresh-client -S` hooks and refactor the web-shell sidebar from `/?arg=` page reloads into a true in-place `Ctrl+b s` hierarchy (sessions -> windows -> panes) powered by a stdlib-only `asyncio` loopback control+proxy server (`scripts/web-shell-proxy.py`) fronting internal `ttyd`.

## Blueprint Reference

Brainstorm: required — Option M2 selected, tradeoffs T8-T9; M1 rejected for fragile TUI keystroke injection and slot races; M3 rejected for aiohttp venv coupling.

## Acceptance Criteria

- [x] Bare global `refresh-client -S` hooks removed from `scripts/web-shell.sh` and healed on attach (`tmux set-hook -gu ...`); creating detached sessions/windows never triggers `(null):0: no current client` or stuck `pane_in_mode == 1`.
- [x] Stdlib-only `scripts/web-shell-proxy.py` enforces Basic auth (`hmac.compare_digest`), strict `Origin`/CSRF (`403`), `Content-Type: application/json` (`415`), size bounds (`431`/`413`), regex input validation (`400`/`404`), raw bidirectional WebSocket tunnel, HTTP/1.1 forwarding, and clean `SIGTERM` child reap without touching the tmux server.
- [x] Multi-tab client isolation via validated `clws_client` query -> `@clws_tty_<client_id>` server option; switching, creating a session, or creating a window in Tab A leaves Tab B untouched and never hijacks an ambiguous client (`409`).
- [x] In-place `switch`, `new-session`, and `new-window` work via `POST /api/tmux/*` with zero page reloads and zero WebSocket disconnects.
- [x] `scripts/web-shell-sidebar.js` renders expandable `sessions -> windows -> panes` tree using `textContent` + `document.createElement` ONLY (`.innerHTML` banned, zero `</script`) and ONLY `DESIGN.md` Graphite Desk tokens (`#0B0E14`, `#141A23`, `#1B2430`, `#263141`, `#E6EBF2`, `#8C99AB`, `#5EEAD4`, `#04211D`, `#34D399`, `#FBBF24`, `#F87171`).
- [x] `WEB_SHELL_SIDEBAR=0` bypasses `scripts/web-shell-proxy.py`, execs `ttyd` directly, and omits `<script id="web-shell-sidebar">` with a distinct cache key.
- [x] 4-category automated test coverage (`Happy`, `Boundary`, `Negative`, `Concurrency/Race`) passes in `tests/test_web_shell.py` via `rtk test`.
- [x] Living docs synced: `docs/web-shell.md` (zero new task numbers in prose), `scripts/README.md`, `scripts/DECISIONS.md` (`ADR-016`), and `CHANGELOG.md` (Parse-Then-Append under `## [Unreleased]`).
- [x] Live T2 rollout verified: stale hooks removed, `cando` `mode=1` dismissed, `web-shell.service` restarted with all live tmux sessions intact, and live `401`/`200`/`403`/`/api/tmux/*`/in-place WS probes pass.

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -q
- **Expected result:** Exit code 0, all web-shell unit, proxy, hook-regression, and Node VM tests pass.
- **Actual result:** `SUMMARY: 105 passed in 51.70s` (QA Round 1 TDD Red: `2 failed, 5 passed, 98 deselected in 12.96s`; Green after V1-V5 fixes: `105 passed in 51.70s`).
- **Exit code:** 0
- **Additional checks:**
  - `bash -n scripts/web-shell.sh scripts/web-shell-tmux-restore.sh` -> exit 0
  - `python3 -m py_compile scripts/web-shell-proxy.py` -> exit 0
  - `node --check scripts/web-shell-osc52.js scripts/web-shell-sidebar.js scripts/web-shell-mobile.js` -> exit 0
  - `python3 scripts/check_docs_sync.py` -> `docs-sync: OK` (exit 0)
  - `grep -i '</script' scripts/web-shell-sidebar.js` -> zero matches
  - `grep -n '491' docs/web-shell.md` -> zero matches
  - Live T2 rollout (QA Round 1): `systemctl --user restart web-shell.service` -> `active`, `ss -ltnH | grep ':7681'` -> `127.0.0.1:7681`, live sessions `6`, `cando`, `web` all intact.
  - Live QA Round 1 probes: `LIVE_401_OK`, `LIVE_200_INDEX_OK`, `LIVE_200_TREE_OK: ['6', 'cando', 'web']`, `LIVE_403_CSRF_OK`, `LIVE_400_DUP_ORIGIN_OK`, `LIVE_409_UNREGISTERED_CLIENT_OK`.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every multi-phase task):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** A bug in `scripts/web-shell-proxy.py` WebSocket framing or `Origin` handling could drop live browser connections or fail to pass through `ttyd` frames; modifying hooks on the live tmux server could affect status updates if mistargeted.
- **Rollback plan:** Set `WEB_SHELL_SIDEBAR=0` in `~/.config/web-shell/env` and restart `systemctl --user restart web-shell.service` to bypass the proxy and exec `ttyd` directly (sessions survive under `KillMode=process`). Revert the git changes to restore the previous launcher and sidebar.

## Local TODOs

- [x] Phase 1: Task setup, schedule, claim, and TDD red tests in `tests/test_web_shell.py`
- [x] Phase 2: Stdlib `scripts/web-shell-proxy.py` loopback proxy and `/api/tmux/*` control plane
- [x] Phase 3: Clean up `scripts/web-shell.sh` hooks and refactor `scripts/web-shell-sidebar.js` to in-place `Ctrl+b s` tree
- [x] Phase 4: Verify tests, execute authorized T2 live rollout and probes, sync docs/`ADR-016`/`CHANGELOG.md`, lint, and transition to QA

## Phase 1: Task Setup & TDD Red

### Local TODOs

- [x] Create canonical task file in `tasks/backlog/`, schedule, and claim into `tasks/in-progress/`
- [x] Add failing TDD tests in `tests/test_web_shell.py` covering hook regression, proxy auth/CSRF/Origin/WS/SIGTERM, multi-tab isolation, and `Ctrl+b s` tree Node VM matrix

## Phase 2: Stdlib Loopback Proxy

### Local TODOs

- [x] Create `scripts/web-shell-proxy.py` (stdlib `asyncio` only) with auth, CSRF/Origin guards, `/api/tmux/*` endpoints, HTTP forwarding, raw WS tunnel, and clean `SIGTERM` child reap

## Phase 3: Launcher & In-Place Tree Sidebar

### Local TODOs

- [x] Remove `--tmux-sessions-title`, `set-titles`, and bare `refresh-client -S` hooks in `scripts/web-shell.sh`, add `clws_client` TTY tracking, and wire proxy when `WEB_SHELL_SIDEBAR=1`
- [x] Refactor `scripts/web-shell-sidebar.js` into an in-place `Ctrl+b s` expandable tree UI (`sessions -> windows -> panes`) using `DESIGN.md` tokens and `textContent` only

## Phase 4: Verification, Live Rollout & Docs Sync

### Local TODOs

- [x] Run syntax checks and full `rtk test` pytest suite
- [x] Apply authorized T2 live hook cleanup, clear `cando` `mode=1`, restart `web-shell.service`, and run live probes
- [x] Sync `docs/web-shell.md`, `scripts/README.md`, `scripts/DECISIONS.md` (`ADR-016`), and `CHANGELOG.md`
- [x] Re-run final verification, check AC/DoD boxes, run `lint_task_file`, and transition to `tasks/qa/`

## Execution Log & Reasoning

Stack-skill skip: root=. | markers_scanned=[scripts/web-shell-proxy.py, scripts/web-shell.sh, scripts/web-shell-sidebar.js, tests/test_web_shell.py] | matched_skills=[] | reason=stdlib Python asyncio + bash + vanilla-JS maintenance slice with pytest test harness; no matching stack blueprint in registry.

### Changes Implemented

- Created `scripts/web-shell-proxy.py` (stdlib Python 3 `asyncio` only): Basic auth via `hmac.compare_digest`, strict `_origin_matches_host` validation on `/ws` and all `POST /api/tmux/*` mutations (`Sec-Fetch-Site: same-origin` fallback only when `Origin` is absent), required `Content-Type: application/json` (`415`), `16 KiB` header cap (`431`), `8 KiB` body cap (`413`), strict identifier regexes (`400`/`404`), raw bidirectional `/ws` tunnel stripping untrusted `?arg=` and forwarding validated `clws_client`, `GET /api/tmux/tree` and `POST /api/tmux/{switch,new-session,new-window}` via list-argv `asyncio.create_subprocess_exec("tmux", ...)`, per-tab `@clws_tty_<client_id>` resolution (`409` when ambiguous), and clean `SIGTERM` child termination without touching the tmux server.
- Updated `scripts/web-shell.sh`: removed `--tmux-sessions-title`, `set-titles`, `status-interval 5`, and all 7 bare `refresh-client -S` global hooks; added self-healing `tmux set-hook -gu` on attach; handled `cl_<hex>` client tags by recording `@clws_tty_<tag>` on the default session (without pruning sibling tags mid-attach, avoiding a concurrent-attach race caught by the multi-tab test); routed through `scripts/web-shell-proxy.py` when `WEB_SHELL_SIDEBAR=1` and kept direct `exec ttyd` when `WEB_SHELL_SIDEBAR=0`.
- Refactored `scripts/web-shell-sidebar.js`: replaced `OSC 2` title parsing and `/?arg=` page reloads with an in-place `Ctrl+b s` expandable tree (`sessions -> windows -> panes`), `textContent`/`createElement`-only rendering (zero `.innerHTML`, zero `</script`), `DESIGN.md` Graphite Desk tokens, `[mode]` warning badge, `Retry`/`Reconnect` error recovery, `window.term` mount poll, and `clws_client` WebSocket URL injection preserving 0/1/2-arg arity and static readyState constants.
- Updated `tests/test_web_shell.py` with TDD red-first regression tests covering hook absence, proxy auth/CSRF/Origin/bounds/validation/WS tunnel, `SIGTERM` child reaping, multi-tab isolation, and the tree sidebar Node VM matrix (`102 passed`).
- Synced `docs/web-shell.md` (zero task numbers in prose), `scripts/README.md`, `scripts/DECISIONS.md` (`ADR-016`), and `CHANGELOG.md` (Parse-Then-Append under `## [Unreleased]`).
- Executed authorized T2 live rollout: cleared the 7 stale bare `refresh-client -S` hooks and `cando` `mode=1`, restarted `web-shell.service` with all 3 live sessions intact (`6`/`agy`, `cando`, `web`), and verified live `401`/`200`/`403`/`/api/tmux/*`/in-place WS probes.

### QA Round 1 hotfix (V1-V5, T-M1..T-M4)

- [x] Reopen Task 491 from `tasks/qa/` back to `tasks/in-progress/` and sync `**File:**` header
- [x] Add failing TDD Red regression tests for V1-V5 and T-M1..T-M4 in `tests/test_web_shell.py`
- [x] Fix V1 (child cleanup on startup failure), V2 (pane-only switch resolves owning window), V3 (no sole-client hijack on explicit `client_id`), V4 (`@clws_tty_*` refcount cleanup on WS close), and V5 (timeout, CR/LF, duplicate singleton header, truncated body guards) in `scripts/web-shell-proxy.py`
- [x] Add 400ms post-open follow-up `refreshTree()` in `scripts/web-shell-sidebar.js`
- [x] Run syntax checks, full `rtk test` suite, restart `web-shell.service`, run live HTTP/WS/CSRF/400/409 probes, update `CHANGELOG.md`, lint, and transition back to `tasks/qa/`

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `19d9e71d7bb3a12ad93eb9eec70564ed941f92bb`
<!-- END_GIT_DIFF -->

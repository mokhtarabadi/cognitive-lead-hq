# Task 491: Web shell in-place Ctrl+b s tmux tree sidebar and hook fix

**File:** `tasks/qa/491-web-shell-inplace-tmux-tree-sidebar.md`
**Source:** orchestrator
**Type:** feature
**Status:** in-progress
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
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 31c8962..55d2baa 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -14,6 +14,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Task 491 — Web shell in-place `Ctrl+b s` tmux tree sidebar, stdlib loopback proxy, and hook fix (2026-12-19):** added stdlib-only `asyncio` `scripts/web-shell-proxy.py` fronting internal `ttyd` with Basic auth (`hmac.compare_digest`), strict `Origin`/CSRF (`403`), `application/json` (`415`), header/body bounds (`431`/`413`), regex input allowlists (`400`/`404`), raw bidirectional `/ws` tunneling (stripping untrusted `?arg=`), `GET /api/tmux/tree` and `POST /api/tmux/{switch,new-session,new-window}` with per-tab `@clws_tty_<client_id>` isolation (`409` if ambiguous), and clean `SIGTERM` child reap. Updated `scripts/web-shell.sh` to remove `--tmux-sessions-title`, `set-titles`, and the 7 bare global `refresh-client -S` hooks (plus self-healing `set-hook -gu`), register `@clws_tty_<client_tag>`, and route through the proxy when `WEB_SHELL_SIDEBAR=1` (`WEB_SHELL_SIDEBAR=0` execs `ttyd` directly). Refactored `scripts/web-shell-sidebar.js` into an expandable `sessions -> windows -> panes` tree (`DESIGN.md` Graphite Desk tokens, `textContent`-only, zero page reloads on switch/create, `[mode]` badge, `Retry`/`Reconnect`). Updated `tests/test_web_shell.py` (`105 passed` via `rtk test`), `docs/web-shell.md`, `scripts/README.md`, and `scripts/DECISIONS.md` (`ADR-016`). QA Round 1 hardened `scripts/web-shell-proxy.py` (V1 startup-failure child reap, V2 pane-only switch resolving owning inactive window, V3 strict explicit `client_id` isolation without sole-client hijack, V4 refcounted `@clws_tty_*` cleanup on WS close, V5 HTTP read timeout / CR-LF / duplicate singleton header / truncated body guards) and added a 400ms post-open `refreshTree()` in `scripts/web-shell-sidebar.js`.
+
 - **Task 488 — BrainViewer O2 rename, inline selection commenting, `code-server` workflow docs, and SEO `README.md` (2026-12-18):** renamed `mcp-brain-viewer/` -> `brain-viewer/` and `services/mcp-brain-viewer.service` -> `services/brain-viewer.service` via `git mv` with WAL-safe legacy SQLite fallback in `brain-viewer/server.py` (`_default_db_path()`) and updated `# Sibling Docs:` headers across `brain-viewer/`. Added inline selection commenting across rendered Markdown, OpenUI, and Code blocks (`#selection-comment-popover`, `#review-comments-tray`, `bv_review_comments:<id>` `localStorage` queue, `Jump`/`Edit`/`Clear all`, `textContent`-only XSS-safe rendering, `Escape` unwind priority, and structured `### Manager Inline Review Comments` / `> **MANAGER REVIEW:**` submission) in `brain-viewer/static/{index.html,viewer.css,viewer.js}` (`?v=11`), with 4-category Node VM and `_default_db_path()` regression tests in `tests/test_brain_viewer.py` (`31 passed`). Added `services/code-server.service` and `docs/code-server.md` (with `<your-generated-password>` redaction), synced `docs/{brain-viewer,services,README,antigravity,DECISIONS}.md`, `services/README.md`, `agents/README.md`, `brain-viewer/{README,DECISIONS}.md` (`ADR-012`, `ADR-013`), and `LLM.txt` (`§7.5`, `§7.9`, `§10`), and rewrote root `README.md` for SEO and architectural accuracy.

 - **Task 486 — BrainViewer Focus Mode, Browser Fullscreen fallback, and swipeable compact sidebar actions (2026-12-18):** added `#btn-focus-mode` (collapsing `#inbox-sidebar`, `.app-header`, and `#acp-meta-bar` with persisted `bv_focus_mode` preference), `#btn-fullscreen-toggle` (`document.documentElement.requestFullscreen()` paired with `.focus-mode` and graceful CSS fallback when unavailable or denied), floating always-reachable `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`), `Alt+Shift+F` shortcut and prioritized `Escape` unwind (`#slash-menu` -> open row actions -> mobile drawer -> Focus Mode), single-open swipe-to-reveal + `⋯` (`.session-more-btn`) sidebar row actions (preserving DOM indices), and compact responsive header rules in `mcp-brain-viewer/static/{index.html,viewer.css,viewer.js}` (`?v=10`); documented in `mcp-brain-viewer/{README.md,DECISIONS.md}` (`ADR-011`) and `docs/brain-viewer.md`, with 4-category Node VM regression coverage in `tests/test_brain_viewer.py` (`29 passed`).
diff --git a/docs/web-shell.md b/docs/web-shell.md
index 9595c30..38f5764 100644
--- a/docs/web-shell.md
+++ b/docs/web-shell.md
@@ -162,22 +162,29 @@ cloudflared tunnel --url http://127.0.0.1:7682

 ## Sessions sidebar

-The served page includes a sessions sidebar (`WEB_SHELL_SIDEBAR=1`, the
-default):
+The served page includes an in-place `Ctrl+b s` tmux tree sidebar
+(`WEB_SHELL_SIDEBAR=1`, the default) backed by a stdlib-only loopback proxy
+(`scripts/web-shell-proxy.py`):

 - Desktop: a 260px rail that can be collapsed (the choice persists in
   `localStorage`) and refits the terminal.
 - Phone (max-width 859px): a slide-over drawer with a backdrop, closed
   by `Escape` or a backdrop tap.
-- Each row is a real link to `/?arg=<session>` (ttyd `-a` forwards the
-  argument to the attach child), so tapping a session switches to it.
-- `+ New session` validates the name, and `Paste` sends clipboard text
-  to the terminal.
-- Data arrives as a serialized OSC 2 window title
-  (`__CLWS_SESSIONS_V1__:<base64>`) produced by
-  `web-shell.sh --tmux-sessions-title`. The sidebar re-validates every
-  name and renders with `textContent` only, never markup.
-- Set `WEB_SHELL_SIDEBAR=0` to serve the page without the sidebar.
+- Expandable hierarchy: `sessions -> windows -> panes` (split panes appear
+  under their window automatically, and active copy/view-mode panes show a
+  `[mode]` indicator).
+- Clicking any session, window, or pane calls `POST /api/tmux/switch` in-place
+  for that browser tab (`clws_client` -> `@clws_tty_<id>`) with zero page
+  reloads and zero WebSocket disconnects. Other tabs stay on their own target.
+- `+` on a session calls `POST /api/tmux/new-window`; `+ New session` validates
+  the name and calls `POST /api/tmux/new-session` in-place; `Paste` sends
+  clipboard text to the terminal.
+- The sidebar re-validates every payload and renders with `textContent` only,
+  never markup. Global bare `refresh-client -S` hooks and the old `OSC 2`
+  title serializer are removed so detached creates never trigger
+  `(null):0: no current client`.
+- Set `WEB_SHELL_SIDEBAR=0` to bypass `scripts/web-shell-proxy.py`, exec
+  `ttyd` directly, and serve the page without the sidebar.

 ## Modern TUI keyboard and copy/paste

diff --git a/scripts/DECISIONS.md b/scripts/DECISIONS.md
index 0255ecf..3a16377 100644
--- a/scripts/DECISIONS.md
+++ b/scripts/DECISIONS.md
@@ -110,3 +110,14 @@
   - DESIGN.md tokens only: Void `#0B0E14`, Panel `#141A23`, Raised `#1B2430`, Hairline `#263141`, Chalk `#E6EBF2`, Ash `#8C99AB`, Signal Mint `#5EEAD4`, Ink on Mint `#04211D`, plus state colors.
 - **Consequences:** The restore spinner is bounded and cannot orphan. Sessions switch by mouse or touch, and the title stream carries only names, counts, and sanitized commands. Extended keys and CSI u improve Neovim and agent TUIs. The title command runs every status interval (5s), so it is kept cheap. Sidebar data depends on ttyd's url-arg mode, which also means any argument reaching the child is strictly validated.
 - **Rollback:** Set `WEB_SHELL_SIDEBAR=0`, remove the wrapper line from `~/.config/tmux/tmux.conf`, restore `@continuum-restore on`, and revert the launcher/osc52 edits. Each layer is independent, and the cached index rebuilds from the changed key inputs.
+
+## [2026-12-19] ADR-016: Stdlib loopback proxy and in-place `Ctrl+b s` tmux tree sidebar (hook fix)
+
+- **Context:** Bare global `refresh-client -S` hooks installed by the OSC 2 sidebar serializer caused detached session/window creations to display `(null):0: no current client` and leave panes stuck in `pane_in_mode == 1`. Reloading the page on `/?arg=<session>` also tore down the browser WebSocket on every session switch and could not navigate individual windows or split panes.
+- **Decision (Option M2):**
+  - Remove `--tmux-sessions-title`, `set-titles`, `status-interval 5`, and all 7 bare `refresh-client -S` global hooks from `scripts/web-shell.sh`, and explicitly run `tmux set-hook -gu` on attach so running servers self-heal.
+  - Add stdlib-only `asyncio` `scripts/web-shell-proxy.py` fronting internal `ttyd` on `127.0.0.1`, exposing Basic-auth, CSRF/Origin-hardened `/api/tmux/{tree,switch,new-session,new-window}` endpoints, raw bidirectional `/ws` tunneling (stripping untrusted `?arg=`), strict input/size bounds, per-tab `@clws_tty_<client_id>` isolation (`409` on ambiguity), and clean `SIGTERM` child reaping without touching tmux.
+  - Refactor `scripts/web-shell-sidebar.js` into an expandable `sessions -> windows -> panes` tree using `textContent` + `document.createElement` only and `DESIGN.md` Graphite Desk tokens, switching and creating sessions/windows in-place with zero page reloads or WS disconnects.
+  - Keep `WEB_SHELL_SIDEBAR=0` as a direct-`ttyd` bypass (no proxy spawned, sidebar script omitted, distinct cache key).
+- **Consequences:** Detached session/window creation no longer triggers `(null):0: no current client`, multi-tab switching is isolated per browser tab, and window/pane navigation matches `Ctrl+b s` without dropping the live terminal stream. Zero third-party Python dependencies are required.
+- **Rollback:** Set `WEB_SHELL_SIDEBAR=0` in `~/.config/web-shell/env` and run `systemctl --user restart web-shell.service` (`KillMode=process`, tmux sessions survive), or revert the `scripts/web-shell*` changes.
diff --git a/scripts/README.md b/scripts/README.md
index 0305c8d..bedadb7 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -9,9 +9,10 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 - `check_docs_sync.py` — Docs-sync gate: repo vs global `opencode.json` permission deny-set parity plus orphan-script scan.
 - `build_antigravity_plugin.py` — Unified 8-harness plugin builder (`HARNESS_REGISTRY`) generating all active Hands plugin/extension adapters from OpenCode sources: Antigravity (`harnesses/cognitive-lead-agy/`, splitting >23 KB `SKILL.md` bodies into `references/continued-*.md`), OpenCode baseline (`harnesses/cognitive-lead-opencode/`), Cursor (`harnesses/cognitive-lead-cursor/`, emitting both `cognitive-executor` and `cognitive-discovery` agents), Grok Build TUI (`harnesses/cognitive-lead-grok/`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`), plus syncing `zac_guard.py` into scaffolded future harnesses (`cognitive-lead-claude`, `cognitive-lead-codex`, `cognitive-lead-muse`). Supports `--target all|antigravity|opencode|cursor|grok|gemini|claude|codex|muse` and `--check` (with manifest uniqueness validation). It also emits the zero-tool `cognitive-brain` profiles from `system-prompt.manual.md` plus the OpenUI skill (OpenCode `brain-profile/`, Gemini `prompts/brain.md` and `settings.brain.json`, Claude `prompts/brain.md` and `launch-brain.sh`). `system-prompt.manual.md` itself stays untouched.
 - `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`). Interactive `agy`/`agy acp` and `grok`/`grok agent` inject `--agent cognitive-executor`. `oc-hands` is plain `opencode` (`default_agent` is `cognitive-executor`; OpenCode 2.4.5 rejects `--agent`). Other subcommands (`plugin`, `mcp`, `extensions`, `update`) pass through. `*-brain` launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) select the zero-tool Brain agent with no auto-approve flags.
-- `web-shell.sh` — Localhost-only web shell: `ttyd` (basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, origin check `-O`, URL-arg `-a` multi-session routing, client cap `-m`, cached `ttyd -I` index injecting PWA metadata plus the OSC 52 bridge, the sessions sidebar, and the mobile layer) serving one shared tmux session (`WEB_SHELL_SESSION`, `WEB_SHELL_PORT`); `--tmux-attach` child creates the target session race-free (exact-match `has-session -t "=${SESSION}"`), wires `allow-passthrough`/`set-clipboard`/`mouse`/`extended-keys` CSI u/`history-limit 50000`/idempotent `terminal-features` (`clipboard` + `extkeys`), opens the opt-in `pipe-pane` sink atomically through `if-shell -F`, then attaches with `exec tmux new-session -A -s "$SESSION"`; `--tmux-sessions-title` serializes OSC 2 session lists for the sidebar; `--log-sink` rotates `0600` logs under a `0700` directory and prunes strictly session-scoped `^{session}-\d{8}T\d{6}Z-\d+\.log$` files. `WEB_SHELL_SIDEBAR` toggles the sidebar, `rightClickSelectsWord=false` preserves TUI paste, and Zmodem/trzsz/Sixel stay binary-gated. See `docs/web-shell.md`.
+- `web-shell.sh` — Localhost-only web shell: launches `scripts/web-shell-proxy.py` fronting internal `ttyd` when `WEB_SHELL_SIDEBAR=1` (or execs `ttyd` directly when `WEB_SHELL_SIDEBAR=0`). Basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, origin check `-O`, URL-arg `-a` client-tag/fallback routing, client cap `-m`, cached `ttyd -I` index injecting PWA metadata plus the OSC 52 bridge, the sessions sidebar, and the mobile layer; `--tmux-attach` creates the target session race-free (exact-match `has-session -t "=${SESSION}"`), wires `allow-passthrough`/`set-clipboard`/`mouse`/`extended-keys` CSI u/`history-limit 50000`/idempotent `terminal-features`, unsets stale bare global `refresh-client -S` hooks, records optional `@clws_tty_<client_tag>`, opens the opt-in `pipe-pane` sink atomically through `if-shell -F`, then attaches with `exec tmux new-session -A -s "$SESSION"`; `--log-sink` rotates `0600` logs under a `0700` directory and prunes strictly session-scoped `^{session}-\d{8}T\d{6}Z-\d+\.log$` files. `rightClickSelectsWord=false` preserves TUI paste, and Zmodem/trzsz/Sixel stay binary-gated. See `docs/web-shell.md`.
+- `web-shell-proxy.py` — Stdlib-only `asyncio` loopback HTTP/WebSocket reverse proxy and `/api/tmux/*` control plane (`GET /api/tmux/tree`, `POST /api/tmux/{switch,new-session,new-window}`): constant-time Basic auth (`hmac.compare_digest`), strict `Origin`/CSRF (`403`), `application/json` (`415`), header/body bounds (`431`/`413`), regex input allowlists, raw bidirectional `/ws` tunnel stripping untrusted `?arg=`, per-tab `@clws_tty_<id>` client isolation (`409` if ambiguous), and clean `SIGTERM` child reap without touching tmux. See `docs/web-shell.md` and ADR-016.
 - `web-shell-osc52.js` — Write-only OSC 52 clipboard bridge (Node-testable streaming parser + browser WebSocket shim, read queries blocked, 1 MiB cap, toast fallback); also owns the pure `handleTerminalKeyEvent` copy/paste and CSI-u Shift+Enter policy; embedded into the served page, never committed as minified HTML.
-- `web-shell-sidebar.js` — Sessions sidebar (Node-testable OSC 2 parser plus name validators, DESIGN.md Graphite Desk 4-state UI, 260px desktop rail / mobile drawer, paste and new-session controls). See `docs/web-shell.md`.
+- `web-shell-sidebar.js` — In-place `Ctrl+b s` tmux tree sidebar (Node-testable validators, `normalizeTreePayload`, `appendClientIdToWsUrl`, `DESIGN.md` Graphite Desk expandable `sessions -> windows -> panes` UI, `textContent`-only rendering, 260px desktop rail / mobile drawer, in-place switch/new-session/new-window, paste control). See `docs/web-shell.md` and ADR-016.
 - `web-shell-tmux-restore.sh` — Bounded tmux-resurrect boot restore wrapper (validated timeout, once-per-server guard, process-group spinner cleanup). See ADR-015.
 - `web-shell-mobile.js` — Coarse-pointer-only mobile layer (Node-testable auto-font rules + fixed touch-key table; phone font 12px/14px via `window.term`, 44px toolbar sending ttyd INPUT frames including `^R` copy-mode search, wake lock); injected after the OSC 52 bridge, desktops untouched. See `docs/web-shell.md` (On a phone) and ADR-008.
 - `web-shell.tmux.conf` — Canonical tmux persistence config, installed as `~/.config/tmux/tmux.conf`: `tmux-resurrect` + `tmux-continuum` settings with `if-shell`-guarded plugin sourcing and the bounded `run-shell -b` restore wrapper. See ADR-015.
diff --git a/scripts/web-shell-proxy.py b/scripts/web-shell-proxy.py
new file mode 100644
index 0000000..2fe3386
--- /dev/null
+++ b/scripts/web-shell-proxy.py
@@ -0,0 +1,1152 @@
+#!/usr/bin/env python3
+# Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
+"""Stdlib-only asyncio loopback proxy and tmux control plane for web-shell.
+
+Fronts an internal ``ttyd`` listener on ``127.0.0.1`` and adds authenticated,
+CSRF-hardened ``/api/tmux/*`` endpoints so the browser sidebar can render and
+switch a ``Ctrl+b s`` hierarchy (sessions -> windows -> panes) in-place with
+zero page reloads and zero WebSocket disconnects.
+
+Security invariants:
+- Zero third-party imports (stdlib Python 3 only).
+- Basic auth enforced on every route using ``hmac.compare_digest``.
+- Strict ``Origin``/``Host`` validation on ``/ws`` (when ``--check-origin 1``)
+  and on all ``POST /api/tmux/*`` mutations (with ``Sec-Fetch-Site: same-origin``
+  fallback only when ``Origin`` is absent, plus required ``application/json``).
+- Hard header (16 KiB -> 431) and JSON body (8 KiB -> 413) bounds.
+- Every tmux command executes via ``asyncio.create_subprocess_exec`` list argv
+  against exact targets (``=<session>``, ``@<id>``, ``%<id>``) — never a shell.
+- ``SIGTERM``/``SIGINT`` stops the listener, terminates only the supervised
+  child process, and never touches the tmux server.
+"""
+
+from __future__ import annotations
+
+import argparse
+import asyncio
+import base64
+import hmac
+import json
+import os
+import re
+import signal
+import socket
+import sys
+import urllib.parse
+from typing import Any
+
+# Hard wire bounds to bound memory per connection on the loopback proxy.
+MAX_HEADER_BYTES = 16384
+MAX_BODY_BYTES = 8192
+HTTP_READ_TIMEOUT_SEC = 10.0
+SINGLETON_HEADERS = frozenset(
+    {
+        "host",
+        "origin",
+        "authorization",
+        "content-length",
+        "transfer-encoding",
+        "content-type",
+    }
+)
+HEADER_NAME_RE = re.compile(r"^[!#$%&'*+\-.^_`|~0-9A-Za-z]+$")
+
+# Tree payload caps aligned with scripts/web-shell-sidebar.js.
+MAX_SESSIONS = 32
+MAX_WINDOWS_PER_SESSION = 64
+MAX_PANES_PER_WINDOW = 32
+
+# Strict allowlist patterns for tmux identifiers and browser client tags.
+SESSION_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$")
+WINDOW_ID_RE = re.compile(r"^@[0-9]{1,8}$")
+PANE_ID_RE = re.compile(r"^%[0-9]{1,8}$")
+WINDOW_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,31}$")
+CLIENT_ID_RE = re.compile(r"^cl_[0-9a-f]{16,32}$")
+CMD_CLEAN_RE = re.compile(r"[^A-Za-z0-9._+-]")
+
+INTERNAL_PORT_SENTINEL = "__PROXY_INTERNAL_PORT__"
+HTTP_REASON_PHRASES = {
+    200: "OK",
+    400: "Bad Request",
+    401: "Unauthorized",
+    403: "Forbidden",
+    404: "Not Found",
+    405: "Method Not Allowed",
+    409: "Conflict",
+    413: "Payload Too Large",
+    415: "Unsupported Media Type",
+    431: "Request Header Fields Too Large",
+    500: "Internal Server Error",
+    502: "Bad Gateway",
+}
+
+
+def _pick_free_loopback_port() -> int:
+    """Reserve and release an ephemeral TCP port on ``127.0.0.1``."""
+    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
+        sock.bind(("127.0.0.1", 0))
+        return int(sock.getsockname()[1])
+
+
+def _validate_credential(credential: str) -> str:
+    """Validate ``user:password`` format and return the expected Basic header."""
+    if not credential or ":" not in credential:
+        raise SystemExit("error: WEB_SHELL_CREDENTIAL must be 'user:password'")
+    user, password = credential.split(":", 1)
+    if (
+        not user
+        or any(ch.isspace() for ch in user)
+        or len(password) < 8
+        or not password.strip()
+    ):
+        raise SystemExit(
+            "error: WEB_SHELL_CREDENTIAL must be 'user:password' "
+            "(non-empty user without spaces, min 8 non-whitespace chars password)"
+        )
+    token = base64.b64encode(credential.encode("utf-8")).decode("ascii")
+    return f"Basic {token}"
+
+
+def _host_and_port(raw_host: str, default_port: int) -> tuple[str, int] | None:
+    """Parse an HTTP ``Host`` header value into ``(lowercase_hostname, port)``."""
+    if not raw_host or any(ch.isspace() for ch in raw_host) or "@" in raw_host:
+        return None
+    if "/" in raw_host or "?" in raw_host or "#" in raw_host:
+        return None
+    parsed = urllib.parse.urlsplit(f"http://{raw_host}")
+    if not parsed.hostname or parsed.username is not None or parsed.password is not None:
+        return None
+    try:
+        port = parsed.port if parsed.port is not None else default_port
+    except ValueError:
+        return None
+    return parsed.hostname.lower(), port
+
+
+def _origin_matches_host(origin: str, host: str) -> bool:
+    """Strictly verify that an ``Origin`` header matches the request ``Host``."""
+    if not origin or not host:
+        return False
+    parsed = urllib.parse.urlsplit(origin)
+    if parsed.scheme not in ("http", "https"):
+        return False
+    # Reject userinfo, paths, queries, or fragments embedded inside Origin.
+    if (
+        parsed.username is not None
+        or parsed.password is not None
+        or parsed.path not in ("", "/")
+        or parsed.query
+        or parsed.fragment
+        or not parsed.hostname
+    ):
+        return False
+    if parsed.path == "/":
+        return False
+    default_port = 443 if parsed.scheme == "https" else 80
+    try:
+        origin_port = parsed.port if parsed.port is not None else default_port
+    except ValueError:
+        return False
+    host_pair = _host_and_port(host, default_port)
+    if host_pair is None:
+        return False
+    return parsed.hostname.lower() == host_pair[0] and origin_port == host_pair[1]
+
+
+async def _tmux_exec(*args: str) -> tuple[int, str, str]:
+    """Execute one ``tmux`` command using list argv (never a shell)."""
+    proc = await asyncio.create_subprocess_exec(
+        "tmux",
+        *args,
+        stdout=asyncio.subprocess.PIPE,
+        stderr=asyncio.subprocess.PIPE,
+    )
+    stdout_b, stderr_b = await proc.communicate()
+    return (
+        int(proc.returncode or 0),
+        stdout_b.decode("utf-8", errors="replace"),
+        stderr_b.decode("utf-8", errors="replace"),
+    )
+
+
+async def _list_live_clients() -> list[dict[str, str]]:
+    """Return attached tmux clients with their current session, window, and pane."""
+    rc, out, _err = await _tmux_exec(
+        "list-clients",
+        "-F",
+        "#{client_tty}\t#{session_name}\t#{window_id}\t#{pane_id}",
+    )
+    if rc != 0:
+        return []
+    clients: list[dict[str, str]] = []
+    for line in out.splitlines():
+        parts = line.split("\t")
+        if len(parts) < 4:
+            continue
+        tty, sess, win_id, pane_id = parts[0], parts[1], parts[2], parts[3]
+        if tty:
+            clients.append(
+                {"tty": tty, "session": sess, "window": win_id, "pane": pane_id}
+            )
+    return clients
+
+
+async def _resolve_client_tty(
+    client_id: str | None,
+    live_clients: list[dict[str, str]],
+) -> str | None:
+    """Resolve a browser tab's ``client_id`` to a live tmux client TTY safely.
+
+    When an explicit ``client_id`` is provided, ONLY its live registered
+    ``@clws_tty_<client_id>`` TTY is accepted; unregistered, malformed, or stale
+    tags return ``None`` so another browser tab or local terminal is never hijacked.
+    When ``client_id`` is ``None``, falls back to the sole live client only when
+    exactly one client is attached.
+    """
+    live_by_tty = {item["tty"]: item for item in live_clients}
+    if client_id is not None:
+        if not CLIENT_ID_RE.match(client_id):
+            return None
+        rc, out, _err = await _tmux_exec(
+            "show-option", "-gqv", f"@clws_tty_{client_id}"
+        )
+        tty = out.strip() if rc == 0 else ""
+        if tty and tty in live_by_tty:
+            return tty
+        return None
+    if len(live_clients) == 1:
+        return live_clients[0]["tty"]
+    return None
+
+
+async def _ensure_session_ergonomics(session: str) -> None:
+    """Keep mouse and OSC 52 passthrough enabled on newly created/switched sessions."""
+    await _tmux_exec("set-option", "-t", f"={session}:", "mouse", "on")
+    await _tmux_exec("set-option", "-t", f"={session}:", "allow-passthrough", "on")
+
+
+async def _build_tree(client_id: str | None) -> dict[str, Any]:
+    """Query tmux and return the normalized ``sessions -> windows -> panes`` tree."""
+    live_clients = await _list_live_clients()
+    resolved_tty = await _resolve_client_tty(client_id, live_clients)
+    active_session = ""
+    active_window = ""
+    active_pane = ""
+    if resolved_tty:
+        match = next((c for c in live_clients if c["tty"] == resolved_tty), None)
+        if match:
+            active_session = match["session"]
+            active_window = match["window"]
+            active_pane = match["pane"]
+
+    rc_s, out_s, _ = await _tmux_exec(
+        "list-sessions",
+        "-F",
+        "#{session_id}\t#{session_name}\t#{session_attached}",
+    )
+    sessions_map: dict[str, dict[str, Any]] = {}
+    if rc_s == 0:
+        for line in out_s.splitlines():
+            parts = line.split("\t")
+            if len(parts) < 3:
+                continue
+            sid, sname, attached = parts[0], parts[1], parts[2]
+            if not SESSION_RE.match(sname):
+                continue
+            if len(sessions_map) >= MAX_SESSIONS:
+                break
+            sessions_map[sname] = {
+                "id": sid,
+                "name": sname,
+                "attached": attached not in ("0", ""),
+                "windows": [],
+            }
+
+    windows_map: dict[tuple[str, str], dict[str, Any]] = {}
+    rc_w, out_w, _ = await _tmux_exec(
+        "list-windows",
+        "-a",
+        "-F",
+        "#{session_name}\t#{window_id}\t#{window_index}\t#{window_name}\t#{window_active}",
+    )
+    if rc_w == 0:
+        for line in out_w.splitlines():
+            parts = line.split("\t")
+            if len(parts) < 5:
+                continue
+            sname, wid, widx_s, wname, wactive = parts[:5]
+            sess_obj = sessions_map.get(sname)
+            if sess_obj is None or not WINDOW_ID_RE.match(wid):
+                continue
+            if len(sess_obj["windows"]) >= MAX_WINDOWS_PER_SESSION:
+                continue
+            try:
+                widx = int(widx_s)
+            except ValueError:
+                widx = 0
+            win_obj: dict[str, Any] = {
+                "id": wid,
+                "index": widx,
+                "name": wname[:64],
+                "active": wactive == "1",
+                "panes": [],
+            }
+            sess_obj["windows"].append(win_obj)
+            windows_map[(sname, wid)] = win_obj
+
+    rc_p, out_p, _ = await _tmux_exec(
+        "list-panes",
+        "-a",
+        "-F",
+        "#{session_name}\t#{window_id}\t#{pane_id}\t#{pane_index}\t#{pane_current_command}\t#{pane_active}\t#{pane_in_mode}",
+    )
+    if rc_p == 0:
+        for line in out_p.splitlines():
+            parts = line.split("\t")
+            if len(parts) < 7:
+                continue
+            sname, wid, pid, pidx_s, cmd, pactive, pmode = parts[:7]
+            win_obj = windows_map.get((sname, wid))
+            if win_obj is None or not PANE_ID_RE.match(pid):
+                continue
+            if len(win_obj["panes"]) >= MAX_PANES_PER_WINDOW:
+                continue
+            try:
+                pidx = int(pidx_s)
+            except ValueError:
+                pidx = 0
+            clean_cmd = CMD_CLEAN_RE.sub("", cmd)[:24]
+            win_obj["panes"].append(
+                {
+                    "id": pid,
+                    "index": pidx,
+                    "cmd": clean_cmd,
+                    "active": pactive == "1",
+                    "mode": pmode == "1",
+                }
+            )
+
+    sessions = sorted(sessions_map.values(), key=lambda item: item["name"])
+    for sess in sessions:
+        sess["windows"].sort(key=lambda item: item["index"])
+        for win in sess["windows"]:
+            win["panes"].sort(key=lambda item: item["index"])
+
+    return {
+        "active_session": active_session,
+        "active_window": active_window,
+        "active_pane": active_pane,
+        "sessions": sessions,
+    }
+
+
+def _http_response_bytes(
+    status: int,
+    body: bytes,
+    content_type: str = "application/json; charset=utf-8",
+    extra_headers: list[tuple[str, str]] | None = None,
+) -> bytes:
+    """Serialize one complete HTTP/1.1 response with ``Connection: close``."""
+    reason = HTTP_REASON_PHRASES.get(status, "Error")
+    headers = [
+        ("Content-Type", content_type),
+        ("Content-Length", str(len(body))),
+        ("Cache-Control", "no-store"),
+        ("Connection", "close"),
+    ]
+    if extra_headers:
+        headers.extend(extra_headers)
+    head_lines = [f"HTTP/1.1 {status} {reason}"] + [f"{k}: {v}" for k, v in headers]
+    return ("\r\n".join(head_lines) + "\r\n\r\n").encode("iso-8859-1") + body
+
+
+def _json_response(
+    status: int,
+    payload: dict[str, Any],
+    extra_headers: list[tuple[str, str]] | None = None,
+) -> bytes:
+    """Encode a JSON response body with ``no-store`` caching headers."""
+    body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
+    return _http_response_bytes(status, body, extra_headers=extra_headers)
+
+
+class WebShellProxy:
+    """Loopback HTTP/WebSocket reverse proxy with tmux control endpoints."""
+
+    def __init__(
+        self,
+        *,
+        host: str,
+        port: int,
+        upstream_port: int | None,
+        check_origin: bool,
+        expected_auth: str,
+    ) -> None:
+        self.host = host
+        self.port = port
+        self.upstream_port = upstream_port
+        self.check_origin = check_origin
+        self.expected_auth = expected_auth
+        self._active_writers: set[asyncio.StreamWriter] = set()
+        self._active_client_ids: dict[str, int] = {}
+        self.server: asyncio.AbstractServer | None = None
+
+    async def start(self) -> None:
+        """Bind the loopback TCP listener."""
+        self.server = await asyncio.start_server(
+            self._handle_client,
+            self.host,
+            self.port,
+        )
+
+    async def close(self) -> None:
+        """Close the listener and abort active proxy sockets within 2 seconds."""
+        if self.server is not None:
+            self.server.close()
+        for writer in list(self._active_writers):
+            try:
+                writer.close()
+            except OSError:
+                pass
+        if self.server is not None:
+            try:
+                await asyncio.wait_for(self.server.wait_closed(), timeout=2.0)
+            except asyncio.TimeoutError:
+                pass
+
+    def _is_authorized(self, headers: dict[str, str]) -> bool:
+        """Constant-time HTTP Basic authentication check."""
+        auth = headers.get("authorization", "")
+        return hmac.compare_digest(auth, self.expected_auth)
+
+    async def _send_and_close(
+        self, writer: asyncio.StreamWriter, raw: bytes
+    ) -> None:
+        """Write one complete HTTP response and flush."""
+        writer.write(raw)
+        await writer.drain()
+
+    async def _read_http_head(
+        self, reader: asyncio.StreamReader
+    ) -> tuple[str, str, str, list[tuple[str, str]], dict[str, str], bytes] | str | None:
+        """Read HTTP request line and headers with strict 16 KiB, timeout, and smuggling guards.
+
+        Returns ``None`` on EOF/timeout, ``"too_large"`` on >16 KiB headers,
+        ``"bad_request"`` on lone CR/LF or duplicate singleton headers, or a tuple
+        of ``(method, target, version, raw_headers, lower_headers, remainder)``.
+        """
+        buf = bytearray()
+        while b"\r\n\r\n" not in buf:
+            try:
+                chunk = await asyncio.wait_for(
+                    reader.read(4096), timeout=HTTP_READ_TIMEOUT_SEC
+                )
+            except asyncio.TimeoutError:
+                return None
+            if not chunk:
+                return None
+            buf.extend(chunk)
+            if len(buf) > MAX_HEADER_BYTES and b"\r\n\r\n" not in buf:
+                return "too_large"
+        split_at = buf.index(b"\r\n\r\n")
+        head_bytes = bytes(buf[:split_at])
+        if len(head_bytes) > MAX_HEADER_BYTES:
+            return "too_large"
+        rest = bytes(buf[split_at + 4 :])
+        lines = head_bytes.decode("iso-8859-1").split("\r\n")
+        if not lines:
+            return None
+        # Reject any lone CR or LF inside request line or headers (smuggling guard).
+        for line in lines:
+            if "\r" in line or "\n" in line:
+                return "bad_request"
+        parts = lines[0].split(" ")
+        if len(parts) != 3:
+            return "bad_request"
+        method, target, version = parts
+        if not method or not target.startswith("/") or not version.startswith("HTTP/1."):
+            return "bad_request"
+        raw_headers: list[tuple[str, str]] = []
+        lower_headers: dict[str, str] = {}
+        for line in lines[1:]:
+            if ":" not in line:
+                return "bad_request"
+            k, v = line.split(":", 1)
+            key = k.strip()
+            val = v.strip()
+            if not HEADER_NAME_RE.match(key):
+                return "bad_request"
+            lower_k = key.lower()
+            if lower_k in SINGLETON_HEADERS and lower_k in lower_headers:
+                return "bad_request"
+            raw_headers.append((key, val))
+            lower_headers[lower_k] = val
+        return method, target, version, raw_headers, lower_headers, rest
+
+    async def _read_json_body(
+        self,
+        reader: asyncio.StreamReader,
+        headers: dict[str, str],
+        initial: bytes,
+    ) -> tuple[int, dict[str, Any] | None]:
+        """Validate ``Content-Type`` and ``Content-Length`` and parse a complete JSON object."""
+        ctype = headers.get("content-type", "").split(";", 1)[0].strip().lower()
+        if ctype != "application/json":
+            return 415, None
+        raw_len = headers.get("content-length")
+        if raw_len is None:
+            return 400, None
+        try:
+            content_length = int(raw_len)
+        except ValueError:
+            return 400, None
+        if content_length < 0:
+            return 400, None
+        if content_length > MAX_BODY_BYTES:
+            return 413, None
+        data = bytearray(initial)
+        while len(data) < content_length:
+            try:
+                chunk = await asyncio.wait_for(
+                    reader.read(min(4096, content_length - len(data))),
+                    timeout=HTTP_READ_TIMEOUT_SEC,
+                )
+            except asyncio.TimeoutError:
+                return 400, None
+            if not chunk:
+                break
+            data.extend(chunk)
+        if len(data) > MAX_BODY_BYTES:
+            return 413, None
+        if len(data) < content_length:
+            return 400, None
+        try:
+            parsed = json.loads(bytes(data[:content_length]).decode("utf-8"))
+        except (UnicodeDecodeError, json.JSONDecodeError):
+            return 400, None
+        if not isinstance(parsed, dict):
+            return 400, None
+        return 200, parsed
+
+    def _check_csrf(self, headers: dict[str, str]) -> bool:
+        """Enforce same-origin on state-changing ``POST /api/tmux/*`` requests."""
+        origin = headers.get("origin", "")
+        host = headers.get("host", "")
+        if origin:
+            return _origin_matches_host(origin, host)
+        # Fallback allowed only when the browser explicitly attests same-origin.
+        return headers.get("sec-fetch-site", "").lower() == "same-origin"
+
+    async def _handle_api(
+        self,
+        method: str,
+        parsed_url: urllib.parse.SplitResult,
+        headers: dict[str, str],
+        reader: asyncio.StreamReader,
+        rest: bytes,
+        writer: asyncio.StreamWriter,
+    ) -> None:
+        """Dispatch ``/api/tmux/*`` control-plane requests."""
+        path = parsed_url.path
+        qs = urllib.parse.parse_qs(parsed_url.query)
+        if path == "/api/tmux/tree":
+            if method != "GET":
+                await self._send_and_close(
+                    writer, _json_response(405, {"error": "method not allowed"})
+                )
+                return
+            raw_cid = qs.get("client_id", [None])[0]
+            tree = await _build_tree(raw_cid)
+            await self._send_and_close(writer, _json_response(200, tree))
+            return
+
+        if path not in (
+            "/api/tmux/switch",
+            "/api/tmux/new-session",
+            "/api/tmux/new-window",
+        ):
+            await self._send_and_close(
+                writer, _json_response(404, {"error": "not found"})
+            )
+            return
+
+        if method != "POST":
+            await self._send_and_close(
+                writer, _json_response(405, {"error": "method not allowed"})
+            )
+            return
+
+        if not self._check_csrf(headers):
+            await self._send_and_close(
+                writer, _json_response(403, {"error": "cross-origin request rejected"})
+            )
+            return
+
+        body_status, payload = await self._read_json_body(reader, headers, rest)
+        if body_status != 200 or payload is None:
+            await self._send_and_close(
+                writer,
+                _json_response(body_status, {"error": HTTP_REASON_PHRASES[body_status]}),
+            )
+            return
+
+        raw_cid = payload.get("client_id")
+        if raw_cid is not None:
+            if not isinstance(raw_cid, str) or not CLIENT_ID_RE.match(raw_cid):
+                await self._send_and_close(
+                    writer, _json_response(400, {"error": "invalid client_id"})
+                )
+                return
+            cid: str | None = raw_cid
+        else:
+            cid = None
+
+        if path == "/api/tmux/switch":
+            await self._handle_switch(payload, cid, writer)
+        elif path == "/api/tmux/new-session":
+            await self._handle_new_session(payload, cid, writer)
+        elif path == "/api/tmux/new-window":
+            await self._handle_new_window(payload, cid, writer)
+
+    async def _handle_switch(
+        self,
+        payload: dict[str, Any],
+        client_id: str | None,
+        writer: asyncio.StreamWriter,
+    ) -> None:
+        """Switch the resolved tmux client in-place to ``session[:window[.pane]]``."""
+        session = payload.get("session")
+        window_id = payload.get("window_id")
+        pane_id = payload.get("pane_id")
+        if not isinstance(session, str) or not SESSION_RE.match(session):
+            await self._send_and_close(
+                writer, _json_response(400, {"error": "invalid session name"})
+            )
+            return
+        if window_id is not None and (
+            not isinstance(window_id, str) or not WINDOW_ID_RE.match(window_id)
+        ):
+            await self._send_and_close(
+                writer, _json_response(400, {"error": "invalid window_id"})
+            )
+            return
+        if pane_id is not None and (
+            not isinstance(pane_id, str) or not PANE_ID_RE.match(pane_id)
+        ):
+            await self._send_and_close(
+                writer, _json_response(400, {"error": "invalid pane_id"})
+            )
+            return
+
+        rc, _out, _err = await _tmux_exec("has-session", "-t", f"={session}")
+        if rc != 0:
+            await self._send_and_close(
+                writer, _json_response(404, {"error": "session not found"})
+            )
+            return
+
+        if window_id is not None:
+            rc_w, out_w, _ = await _tmux_exec(
+                "display-message", "-p", "-t", window_id, "#{session_name}"
+            )
+            if rc_w != 0 or out_w.strip() != session:
+                await self._send_and_close(
+                    writer, _json_response(404, {"error": "window not found in session"})
+                )
+                return
+
+        target_window: str | None = window_id
+        if pane_id is not None:
+            rc_p, out_p, _ = await _tmux_exec(
+                "display-message",
+                "-p",
+                "-t",
+                pane_id,
+                "#{session_name}\t#{window_id}",
+            )
+            parts = out_p.strip().split("\t") if rc_p == 0 else []
+            if (
+                len(parts) != 2
+                or parts[0] != session
+                or (window_id is not None and parts[1] != window_id)
+                or not WINDOW_ID_RE.match(parts[1])
+            ):
+                await self._send_and_close(
+                    writer, _json_response(404, {"error": "pane not found in target"})
+                )
+                return
+            if target_window is None:
+                target_window = parts[1]
+
+        live_clients = await _list_live_clients()
+        tty = await _resolve_client_tty(client_id, live_clients)
+        if not tty:
+            await self._send_and_close(
+                writer,
+                _json_response(409, {"error": "no unambiguous attached tmux client"}),
+            )
+            return
+
+        await _ensure_session_ergonomics(session)
+        if target_window is not None:
+            rc_sel_w, _ow, err_sel_w = await _tmux_exec(
+                "select-window", "-t", target_window
+            )
+            if rc_sel_w != 0:
+                await self._send_and_close(
+                    writer,
+                    _json_response(
+                        500, {"error": f"select-window failed: {err_sel_w.strip()}"}
+                    ),
+                )
+                return
+        if pane_id is not None:
+            rc_sel_p, _op, err_sel_p = await _tmux_exec(
+                "select-pane", "-t", pane_id
+            )
+            if rc_sel_p != 0:
+                await self._send_and_close(
+                    writer,
+                    _json_response(
+                        500, {"error": f"select-pane failed: {err_sel_p.strip()}"}
+                    ),
+                )
+                return
+        rc_sw, _out, err_sw = await _tmux_exec(
+            "switch-client", "-c", tty, "-t", f"={session}"
+        )
+        if rc_sw != 0:
+            await self._send_and_close(
+                writer, _json_response(500, {"error": f"switch failed: {err_sw.strip()}"})
+            )
+            return
+
+        tree = await _build_tree(client_id)
+        await self._send_and_close(writer, _json_response(200, tree))
+
+    async def _handle_new_session(
+        self,
+        payload: dict[str, Any],
+        client_id: str | None,
+        writer: asyncio.StreamWriter,
+    ) -> None:
+        """Create a detached tmux session (idempotent) and switch this client into it."""
+        name = payload.get("name")
+        if not isinstance(name, str) or not SESSION_RE.match(name):
+            await self._send_and_close(
+                writer, _json_response(400, {"error": "invalid session name"})
+            )
+            return
+
+        rc_new, _out, err_new = await _tmux_exec("new-session", "-d", "-s", name)
+        if rc_new != 0:
+            rc_has, _o2, _e2 = await _tmux_exec("has-session", "-t", f"={name}")
+            if rc_has != 0:
+                await self._send_and_close(
+                    writer,
+                    _json_response(500, {"error": f"cannot create session: {err_new.strip()}"}),
+                )
+                return
+
+        await _ensure_session_ergonomics(name)
+        live_clients = await _list_live_clients()
+        tty = await _resolve_client_tty(client_id, live_clients)
+        if tty:
+            await _tmux_exec("switch-client", "-c", tty, "-t", f"={name}")
+        tree = await _build_tree(client_id)
+        await self._send_and_close(writer, _json_response(200, tree))
+
+    async def _handle_new_window(
+        self,
+        payload: dict[str, Any],
+        client_id: str | None,
+        writer: asyncio.StreamWriter,
+    ) -> None:
+        """Create a new window in ``session`` and switch this client into it."""
+        session = payload.get("session")
+        name = payload.get("name")
+        if not isinstance(session, str) or not SESSION_RE.match(session):
+            await self._send_and_close(
+                writer, _json_response(400, {"error": "invalid session name"})
+            )
+            return
+        if name is not None and name != "":
+            if not isinstance(name, str) or not WINDOW_NAME_RE.match(name):
+                await self._send_and_close(
+                    writer, _json_response(400, {"error": "invalid window name"})
+                )
+                return
+
+        rc_has, _o, _e = await _tmux_exec("has-session", "-t", f"={session}")
+        if rc_has != 0:
+            await self._send_and_close(
+                writer, _json_response(404, {"error": "session not found"})
+            )
+            return
+
+        cmd = ["new-window", "-P", "-F", "#{window_id}", "-t", f"={session}:"]
+        if isinstance(name, str) and name:
+            cmd.extend(["-n", name])
+        rc_nw, _out_nw, err_nw = await _tmux_exec(*cmd)
+        if rc_nw != 0:
+            await self._send_and_close(
+                writer,
+                _json_response(500, {"error": f"cannot create window: {err_nw.strip()}"}),
+            )
+            return
+
+        await _ensure_session_ergonomics(session)
+        live_clients = await _list_live_clients()
+        tty = await _resolve_client_tty(client_id, live_clients)
+        if tty:
+            await _tmux_exec("switch-client", "-c", tty, "-t", f"={session}")
+        tree = await _build_tree(client_id)
+        await self._send_and_close(writer, _json_response(200, tree))
+
+    async def _pipe_stream(
+        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
+    ) -> None:
+        """Forward raw bytes from ``reader`` to ``writer`` until EOF or error."""
+        try:
+            while True:
+                chunk = await reader.read(65536)
+                if not chunk:
+                    break
+                writer.write(chunk)
+                await writer.drain()
+        except (ConnectionError, OSError, asyncio.CancelledError):
+            pass
+        finally:
+            try:
+                if writer.can_write_eof():
+                    writer.write_eof()
+            except (OSError, RuntimeError):
+                pass
+
+    async def _proxy_ws(
+        self,
+        parsed_url: urllib.parse.SplitResult,
+        raw_headers: list[tuple[str, str]],
+        lower_headers: dict[str, str],
+        reader: asyncio.StreamReader,
+        rest: bytes,
+        writer: asyncio.StreamWriter,
+    ) -> None:
+        """Tunnel a validated ``/ws`` upgrade bidirectionally to internal ``ttyd``."""
+        if self.check_origin:
+            origin = lower_headers.get("origin", "")
+            host = lower_headers.get("host", "")
+            if not _origin_matches_host(origin, host):
+                await self._send_and_close(
+                    writer, _json_response(403, {"error": "origin mismatch"})
+                )
+                return
+
+        if self.upstream_port is None:
+            await self._send_and_close(
+                writer, _json_response(502, {"error": "upstream unavailable"})
+            )
+            return
+
+        # Strip untrusted ?arg= and forward only a validated clws_client tag as ?arg=.
+        qs = urllib.parse.parse_qs(parsed_url.query)
+        raw_cid = qs.get("clws_client", [None])[0]
+        validated_cid = (
+            raw_cid if (raw_cid and CLIENT_ID_RE.match(raw_cid)) else None
+        )
+        if validated_cid:
+            upstream_target = f"/ws?arg={urllib.parse.quote(validated_cid, safe='')}"
+        else:
+            upstream_target = "/ws"
+
+        try:
+            up_reader, up_writer = await asyncio.open_connection(
+                "127.0.0.1", self.upstream_port
+            )
+        except OSError:
+            await self._send_and_close(
+                writer, _json_response(502, {"error": "upstream unavailable"})
+            )
+            return
+
+        self._active_writers.add(up_writer)
+        if validated_cid:
+            self._active_client_ids[validated_cid] = (
+                self._active_client_ids.get(validated_cid, 0) + 1
+            )
+        try:
+            req_lines = [f"GET {upstream_target} HTTP/1.1"]
+            for key, val in raw_headers:
+                req_lines.append(f"{key}: {val}")
+            up_writer.write(
+                ("\r\n".join(req_lines) + "\r\n\r\n").encode("iso-8859-1") + rest
+            )
+            await up_writer.drain()
+
+            t1 = asyncio.create_task(self._pipe_stream(reader, up_writer))
+            t2 = asyncio.create_task(self._pipe_stream(up_reader, writer))
+            done, pending = await asyncio.wait(
+                {t1, t2}, return_when=asyncio.FIRST_COMPLETED
+            )
+            for task in pending:
+                task.cancel()
+            await asyncio.gather(*pending, *done, return_exceptions=True)
+        finally:
+            self._active_writers.discard(up_writer)
+            try:
+                up_writer.close()
+                await up_writer.wait_closed()
+            except OSError:
+                pass
+            if validated_cid:
+                remaining = self._active_client_ids.get(validated_cid, 1) - 1
+                if remaining <= 0:
+                    self._active_client_ids.pop(validated_cid, None)
+                    await _tmux_exec(
+                        "set-option", "-gu", f"@clws_tty_{validated_cid}"
+                    )
+                else:
+                    self._active_client_ids[validated_cid] = remaining
+
+    async def _proxy_http(
+        self,
+        method: str,
+        target: str,
+        raw_headers: list[tuple[str, str]],
+        rest: bytes,
+        writer: asyncio.StreamWriter,
+    ) -> None:
+        """Forward a standard HTTP/1.1 request to internal ``ttyd`` with ``Connection: close``."""
+        if self.upstream_port is None:
+            await self._send_and_close(
+                writer, _json_response(502, {"error": "upstream unavailable"})
+            )
+            return
+
+        try:
+            up_reader, up_writer = await asyncio.open_connection(
+                "127.0.0.1", self.upstream_port
+            )
+        except OSError:
+            await self._send_and_close(
+                writer, _json_response(502, {"error": "upstream unavailable"})
+            )
+            return
+
+        self._active_writers.add(up_writer)
+        try:
+            lines = [f"{method} {target} HTTP/1.1"]
+            for key, val in raw_headers:
+                if key.lower() == "connection":
+                    continue
+                lines.append(f"{key}: {val}")
+            lines.append("Connection: close")
+            up_writer.write(
+                ("\r\n".join(lines) + "\r\n\r\n").encode("iso-8859-1") + rest
+            )
+            await up_writer.drain()
+            await self._pipe_stream(up_reader, writer)
+        finally:
+            self._active_writers.discard(up_writer)
+            try:
+                up_writer.close()
+                await up_writer.wait_closed()
+            except OSError:
+                pass
+
+    async def _handle_client(
+        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
+    ) -> None:
+        """Main per-connection handler enforcing auth before dispatching."""
+        self._active_writers.add(writer)
+        try:
+            head = await self._read_http_head(reader)
+            if head is None:
+                return
+            if head == "too_large":
+                await self._send_and_close(
+                    writer, _json_response(431, {"error": "headers too large"})
+                )
+                return
+            if head == "bad_request":
+                await self._send_and_close(
+                    writer, _json_response(400, {"error": "malformed request"})
+                )
+                return
+            method, target, _version, raw_headers, lower_headers, rest = head
+
+            if not self._is_authorized(lower_headers):
+                await self._send_and_close(
+                    writer,
+                    _json_response(
+                        401,
+                        {"error": "authentication required"},
+                        extra_headers=[("WWW-Authenticate", 'Basic realm="ttyd"')],
+                    ),
+                )
+                return
+
+            parsed_url = urllib.parse.urlsplit(target)
+            if parsed_url.path.startswith("/api/tmux/"):
+                await self._handle_api(
+                    method, parsed_url, lower_headers, reader, rest, writer
+                )
+                return
+
+            is_ws = (
+                parsed_url.path == "/ws"
+                and lower_headers.get("upgrade", "").lower() == "websocket"
+            )
+            if is_ws:
+                await self._proxy_ws(
+                    parsed_url, raw_headers, lower_headers, reader, rest, writer
+                )
+                return
+
+            await self._proxy_http(method, target, raw_headers, rest, writer)
+        except (ConnectionError, OSError):
+            pass
+        finally:
+            self._active_writers.discard(writer)
+            try:
+                writer.close()
+                await writer.wait_closed()
+            except OSError:
+                pass
+
+
+async def _wait_for_upstream(
+    port: int, child: asyncio.subprocess.Process, timeout: float = 5.0
+) -> int | None:
+    """Wait until the internal child accepts TCP connections or exits early."""
+    loop = asyncio.get_running_loop()
+    deadline = loop.time() + timeout
+    while loop.time() < deadline:
+        if child.returncode is not None:
+            return int(child.returncode)
+        try:
+            reader, writer = await asyncio.open_connection("127.0.0.1", port)
+            writer.close()
+            await writer.wait_closed()
+            return None
+        except OSError:
+            await asyncio.sleep(0.05)
+    raise RuntimeError(f"internal upstream did not listen on 127.0.0.1:{port}")
+
+
+async def _terminate_child(child: asyncio.subprocess.Process) -> None:
+    """Gracefully terminate and reap the supervised child process."""
+    if child.returncode is not None:
+        return
+    try:
+        child.terminate()
+    except ProcessLookupError:
+        return
+    try:
+        await asyncio.wait_for(child.wait(), timeout=3.0)
+    except asyncio.TimeoutError:
+        try:
+            child.kill()
+        except ProcessLookupError:
+            return
+        await asyncio.wait_for(child.wait(), timeout=3.0)
+
+
+async def _run(args: argparse.Namespace) -> int:
+    """Supervise optional child ``ttyd`` and run the proxy until shutdown."""
+    expected_auth = _validate_credential(os.environ.get("WEB_SHELL_CREDENTIAL", ""))
+    check_origin = args.check_origin == "1"
+    child: asyncio.subprocess.Process | None = None
+    proxy: WebShellProxy | None = None
+    upstream_port: int | None = args.upstream_port
+
+    child_argv = list(args.child)
+    if child_argv and child_argv[0] == "--":
+        child_argv = child_argv[1:]
+
+    try:
+        if not args.no_child:
+            if not child_argv:
+                raise SystemExit(
+                    "error: missing child command after '--' (or pass --no-child)"
+                )
+            internal_port = _pick_free_loopback_port()
+            resolved_argv = [
+                str(internal_port) if tok == INTERNAL_PORT_SENTINEL else tok
+                for tok in child_argv
+            ]
+            child = await asyncio.create_subprocess_exec(*resolved_argv)
+            upstream_port = internal_port
+            early_rc = await _wait_for_upstream(internal_port, child)
+            if early_rc is not None:
+                return early_rc
+
+        proxy = WebShellProxy(
+            host=args.host,
+            port=args.port,
+            upstream_port=upstream_port,
+            check_origin=check_origin,
+            expected_auth=expected_auth,
+        )
+        await proxy.start()
+
+        stop_event = asyncio.Event()
+        loop = asyncio.get_running_loop()
+
+        def _request_stop() -> None:
+            stop_event.set()
+
+        for sig in (signal.SIGTERM, signal.SIGINT):
+            try:
+                loop.add_signal_handler(sig, _request_stop)
+            except NotImplementedError:
+                pass
+
+        child_wait: asyncio.Task[int] | None = (
+            asyncio.create_task(child.wait()) if child is not None else None
+        )
+        stop_wait = asyncio.create_task(stop_event.wait())
+        tasks = {stop_wait}
+        if child_wait is not None:
+            tasks.add(child_wait)
+        done, pending = await asyncio.wait(
+            tasks, return_when=asyncio.FIRST_COMPLETED
+        )
+        for task in pending:
+            task.cancel()
+        await asyncio.gather(*pending, return_exceptions=True)
+
+        if stop_wait in done:
+            return 0
+        if child_wait in done:
+            return int(child_wait.result())
+        return 0
+    finally:
+        if proxy is not None:
+            await proxy.close()
+        if child is not None:
+            await _terminate_child(child)
+
+
+def _parse_args(argv: list[str]) -> argparse.Namespace:
+    """Parse CLI arguments."""
+    parser = argparse.ArgumentParser(
+        description="Stdlib loopback proxy and tmux control plane for web-shell."
+    )
+    parser.add_argument("--host", default="127.0.0.1")
+    parser.add_argument("--port", type=int, required=True)
+    parser.add_argument("--check-origin", choices=("0", "1"), default="1")
+    parser.add_argument("--no-child", action="store_true")
+    parser.add_argument("--upstream-port", type=int, default=None)
+    parser.add_argument("child", nargs=argparse.REMAINDER)
+    return parser.parse_args(argv)
+
+
+def main(argv: list[str] | None = None) -> int:
+    """Entry point."""
+    args = _parse_args(sys.argv[1:] if argv is None else argv)
+    return asyncio.run(_run(args))
+
+
+if __name__ == "__main__":
+    raise SystemExit(main())
diff --git a/scripts/web-shell-sidebar.js b/scripts/web-shell-sidebar.js
index 7a0bd3f..fc1a098 100644
--- a/scripts/web-shell-sidebar.js
+++ b/scripts/web-shell-sidebar.js
@@ -1,253 +1,225 @@
 // Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
 /**
- * Sessions sidebar for the Cognitive Lead web shell.
+ * In-place Ctrl+b s tmux tree sidebar for the Cognitive Lead web shell.
  *
  * Injected beside web-shell-osc52.js and web-shell-mobile.js inside <head>.
- * Renders a mouse-clickable tmux session list (collapsible 260px desktop rail /
- * <=859px mobile slide-over drawer), a validated new-session form, and a paste
- * button, using DESIGN.md Graphite Desk tokens only.
- *
- * Session data arrives as a serialized OSC 2 (or OSC 0) window title produced
- * by `web-shell.sh --tmux-sessions-title`:
- *   __CLWS_SESSIONS_V1__:<base64 JSON>
+ * Renders an expandable sessions -> windows -> panes hierarchy backed by the
+ * stdlib loopback proxy (`scripts/web-shell-proxy.py`, `/api/tmux/*`) so
+ * switching sessions, windows, or panes and creating new sessions/windows all
+ * happen in-place with zero page reloads and zero WebSocket disconnects.
  *
  * Security invariants:
- * - Rendering uses textContent and createElement only; innerHTML is banned so a
- *   hostile session name or command can never become markup.
- * - The title payload is size-capped (32 KiB) and every session name is
- *   re-validated before it reaches the DOM or a URL.
- * - WebSocket proxy preserves exact constructor arity and static readyState
- *   constants (CONNECTING, OPEN, CLOSING, CLOSED) so ttyd and mobile.js stay intact.
+ * - Rendering uses textContent and createElement only; markup string assignment
+ *   is banned so hostile session, window, or command names stay plain text.
+ * - Tree payloads are size-capped (128 KiB) and every identifier is strictly
+ *   re-validated before entering the DOM or any request body.
+ * - WebSocket proxy preserves exact 0/1/2-arg constructor arity and static
+ *   readyState constants (CONNECTING, OPEN, CLOSING, CLOSED).
  * - Never include a literal closing script tag in this file because it is
  *   embedded verbatim inside an inline script block.
  */
 (function (root) {
   "use strict";

-  /** Sentinel prefix that marks a title as a sessions payload. */
-  var SENTINEL_PREFIX = "__CLWS_SESSIONS_V1__:";
-  /** Hard cap on a title we are willing to parse (32 KiB). */
-  var MAX_TITLE_BYTES = 32 * 1024;
   /** Session names: same contract as the launcher (max 48 chars). */
   var SESSION_NAME_RE = /^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$/;
-  /** Maximum number of sessions rendered from one payload. */
-  var MAX_SESSIONS = 32;
+  /** Tmux window IDs (`@<digits>`). */
+  var WINDOW_ID_RE = /^@[0-9]{1,8}$/;
+  /** Tmux pane IDs (`%<digits>`). */
+  var PANE_ID_RE = /^%[0-9]{1,8}$/;
+  /** Tmux window names (optional on create, max 32 chars). */
+  var WINDOW_NAME_RE = /^[A-Za-z0-9][A-Za-z0-9._-]{0,31}$/;
+  /** Browser tab client identifier attached to `/ws` and `/api/tmux/*`. */
+  var CLIENT_ID_RE = /^cl_[0-9a-f]{16,32}$/;
   /** Terminal command sanitizer: shell-safe characters only, max 24. */
   var CMD_RE = /[^A-Za-z0-9._+-]/g;
+  /** Hard caps on normalized tree payloads. */
+  var MAX_TREE_BYTES = 128 * 1024;
+  var MAX_SESSIONS = 32;
+  var MAX_WINDOWS = 64;
+  var MAX_PANES = 32;
   /** localStorage key persisting desktop collapse preference. */
   var STORAGE_KEY = "web-shell-sidebar-collapsed";
+  /** Visibility-aware tree refresh interval in milliseconds. */
+  var POLL_INTERVAL_MS = 2500;

   /**
-   * Decode Base64 into a UTF-8 string.
+   * Generate a random per-tab client tag (`cl_<16 hex>`).
    *
-   * @param {string} encoded Canonical Base64.
-   * @returns {string} Decoded text.
+   * @param {object | null} win Browser window (uses crypto.getRandomValues when available).
+   * @returns {string} Validated client tag matching CLIENT_ID_RE.
    */
-  function _base64DecodeUtf8(encoded) {
-    var bytes;
-    if (typeof Buffer !== "undefined" && typeof Buffer.from === "function") {
-      bytes = new Uint8Array(Buffer.from(encoded, "base64"));
+  function generateClientId(win) {
+    var hex = "";
+    var cryptoObj = win && win.crypto;
+    if (cryptoObj && typeof cryptoObj.getRandomValues === "function") {
+      var bytes = new Uint8Array(8);
+      cryptoObj.getRandomValues(bytes);
+      for (var i = 0; i < bytes.length; i++) {
+        hex += ("0" + bytes[i].toString(16)).slice(-2);
+      }
     } else {
-      var bin = atob(encoded);
-      bytes = new Uint8Array(bin.length);
-      for (var i = 0; i < bin.length; i++) {
-        bytes[i] = bin.charCodeAt(i);
+      for (var j = 0; j < 16; j++) {
+        hex += Math.floor(Math.random() * 16).toString(16);
       }
     }
-    if (typeof TextDecoder === "function") {
-      return new TextDecoder("utf-8", { fatal: false }).decode(bytes);
-    }
-    var out = "";
-    for (var j = 0; j < bytes.length; j++) {
-      out += String.fromCharCode(bytes[j]);
-    }
-    return out;
+    return "cl_" + hex;
   }

   /**
-   * Parse a serialized sessions title into a validated model.
+   * Validate a user-typed tmux session name.
    *
-   * @param {string} title Raw OSC 0/2 title.
-   * @returns {{active: string, sessions: Array<{n: string, w: number, t: number, c: string}>} | null}
-   *   Validated model, or null for a non-sentinel, malformed, oversize, or unsafe payload.
+   * @param {string} name Candidate name.
+   * @returns {boolean} True when it matches the launcher contract.
    */
-  function parseSessionTitle(title) {
-    if (typeof title !== "string" || !title.length || title.length > MAX_TITLE_BYTES) {
-      return null;
-    }
-    // Only sentinel-prefixed titles are ours; normal shell titles stay untouched.
-    if (title.indexOf(SENTINEL_PREFIX) !== 0) {
-      return null;
-    }
-    var encoded = title.slice(SENTINEL_PREFIX.length);
-    // Strict Base64 shape before touching a decoder.
-    if (encoded.length % 4 !== 0 || !/^[A-Za-z0-9+/]+={0,2}$/.test(encoded)) {
-      return null;
-    }
-    var data;
-    try {
-      data = JSON.parse(_base64DecodeUtf8(encoded));
-    } catch (_err) {
-      return null;
-    }
-    if (!data || typeof data !== "object") {
-      return null;
-    }
-    if (typeof data.a !== "string" || !SESSION_NAME_RE.test(data.a)) {
-      return null;
-    }
-    if (!Array.isArray(data.s)) {
-      return null;
-    }
-    var sessions = [];
-    for (var i = 0; i < data.s.length && sessions.length < MAX_SESSIONS; i++) {
-      var item = data.s[i];
-      if (!item || typeof item !== "object") {
-        continue;
-      }
-      // Re-validate every name: the payload crossed a terminal and is untrusted.
-      if (typeof item.n !== "string" || !SESSION_NAME_RE.test(item.n)) {
-        continue;
-      }
-      var windows =
-        typeof item.w === "number" && item.w >= 0 && item.w < 10000 ? Math.floor(item.w) : 0;
-      var cmd =
-        typeof item.c === "string" ? item.c.replace(CMD_RE, "").slice(0, 24) : "";
-      sessions.push({ n: item.n, w: windows, t: item.t ? 1 : 0, c: cmd });
-    }
-    if (!sessions.length) {
-      return null;
-    }
-    return { active: data.a, sessions: sessions };
+  function validateNewSessionName(name) {
+    return typeof name === "string" && SESSION_NAME_RE.test(name);
   }

   /**
-   * Stateful OSC 0/2 title parser over raw terminal output bytes.
+   * Validate a tmux window name.
    *
-   * Recognizes `ESC ] (0|2) ; <title> (BEL | ESC \\)` across arbitrary chunk
-   * boundaries and invokes `onSessions` only for valid sessions payloads.
+   * @param {string} name Candidate window name.
+   * @returns {boolean} True when it matches WINDOW_NAME_RE.
+   */
+  function validateWindowName(name) {
+    return typeof name === "string" && WINDOW_NAME_RE.test(name);
+  }
+
+  /**
+   * Attach `clws_client=<clientId>` to `/ws` URLs without clobbering other params.
    *
-   * @param {(model: object) => void} onSessions Callback for a parsed payload.
-   * @returns {{ feed: (chunk: Uint8Array) => void, reset: () => void }}
+   * Non-`/ws` URLs and invalid client IDs are returned unchanged.
+   *
+   * @param {string} url Candidate WebSocket URL.
+   * @param {string} clientId Validated client tag.
+   * @returns {string} Rewritten URL or original input.
    */
-  function createOsc2SessionParser(onSessions) {
-    var callback = typeof onSessions === "function" ? onSessions : function () {};
-    var STATE_IDLE = 0;
-    var STATE_ESC = 1;
-    var STATE_OSC = 2;
-    var STATE_OSC_CODE = 3;
-    var STATE_TITLE = 4;
-    var STATE_TITLE_ESC = 5;
-    var state = STATE_IDLE;
-    var chars = [];
-    var total = 0;
-
-    function reset() {
-      state = STATE_IDLE;
-      chars = [];
-      total = 0;
-    }
-
-    function finish() {
-      var title = chars.join("");
-      reset();
-      var parsed = parseSessionTitle(title);
-      if (parsed) {
-        callback(parsed);
-      }
-    }
-
-    function feed(chunk) {
-      if (!chunk || !chunk.length) {
-        return;
-      }
-      for (var i = 0; i < chunk.length; i++) {
-        var b = chunk[i];
-        if (state === STATE_IDLE) {
-          if (b === 0x1b) {
-            state = STATE_ESC;
-          }
-          continue;
-        }
-        if (state === STATE_ESC) {
-          if (b === 0x5d) {
-            state = STATE_OSC;
-          } else if (b !== 0x1b) {
-            state = STATE_IDLE;
-          }
-          continue;
-        }
-        if (state === STATE_OSC) {
-          // Accept both OSC 0 (0x30) and OSC 2 (0x32) window title codes.
-          if (b === 0x30 || b === 0x32) {
-            state = STATE_OSC_CODE;
-          } else if (b === 0x1b) {
-            state = STATE_ESC;
-          } else {
-            state = STATE_IDLE;
-          }
-          continue;
-        }
-        if (state === STATE_OSC_CODE) {
-          if (b === 0x3b) {
-            state = STATE_TITLE;
-            chars = [];
-            total = 0;
-          } else if (b === 0x1b) {
-            state = STATE_ESC;
-          } else {
-            state = STATE_IDLE;
-          }
+  function appendClientIdToWsUrl(url, clientId) {
+    if (typeof url !== "string" || typeof clientId !== "string" || !CLIENT_ID_RE.test(clientId)) {
+      return url;
+    }
+    var hashIdx = url.indexOf("#");
+    var hash = hashIdx >= 0 ? url.slice(hashIdx) : "";
+    var base = hashIdx >= 0 ? url.slice(0, hashIdx) : url;
+    var qIdx = base.indexOf("?");
+    var pathPart = qIdx >= 0 ? base.slice(0, qIdx) : base;
+    var queryPart = qIdx >= 0 ? base.slice(qIdx + 1) : "";
+
+    // Match path ending cleanly with `/ws` (supports ws://host/ws and relative /ws).
+    if (!/(^|\/)ws$/.test(pathPart)) {
+      return url;
+    }
+
+    var params = [];
+    if (queryPart) {
+      var pairs = queryPart.split("&");
+      for (var i = 0; i < pairs.length; i++) {
+        var pair = pairs[i];
+        if (!pair) {
           continue;
         }
-        if (state === STATE_TITLE) {
-          if (b === 0x07) {
-            finish();
-          } else if (b === 0x1b) {
-            state = STATE_TITLE_ESC;
-          } else if (total >= MAX_TITLE_BYTES) {
-            // Memory bound: drop an oversize title immediately.
-            reset();
-          } else {
-            chars.push(String.fromCharCode(b));
-            total += 1;
-          }
+        var eq = pair.indexOf("=");
+        var key = eq >= 0 ? pair.slice(0, eq) : pair;
+        if (key === "clws_client") {
           continue;
         }
-        if (state === STATE_TITLE_ESC) {
-          if (b === 0x5c) {
-            finish();
-          } else if (b === 0x1b) {
-            reset();
-            state = STATE_ESC;
-          } else {
-            reset();
-          }
-        }
+        params.push(pair);
       }
     }
-
-    return { feed: feed, reset: reset };
+    params.push("clws_client=" + encodeURIComponent(clientId));
+    return pathPart + "?" + params.join("&") + hash;
   }

   /**
-   * Validate a user-typed session name.
+   * Validate and normalize a `/api/tmux/tree` JSON response.
    *
-   * @param {string} name Candidate name.
-   * @returns {boolean} True when it matches the launcher contract.
-   */
-  function validateNewSessionName(name) {
-    return typeof name === "string" && SESSION_NAME_RE.test(name);
-  }
-
-  /**
-   * Build the URL that opens a session through ttyd's url-arg switch.
+   * Enforces size cap (128 KiB), identifier regexes, command sanitization, and
+   * array bounds so untrusted or malformed payloads never break the sidebar.
    *
-   * @param {string} name Validated session name.
-   * @returns {string} Relative URL such as `/?arg=work`.
+   * @param {object} raw Raw decoded JSON response.
+   * @returns {{active_session: string, active_window: string, active_pane: string, sessions: Array<object>} | null}
    */
-  function buildSessionUrl(name) {
-    return "/?arg=" + encodeURIComponent(String(name));
+  function normalizeTreePayload(raw) {
+    if (!raw || typeof raw !== "object" || !Array.isArray(raw.sessions)) {
+      return null;
+    }
+    try {
+      var serialized = JSON.stringify(raw);
+      if (serialized.length > MAX_TREE_BYTES) {
+        return null;
+      }
+    } catch (_err) {
+      return null;
+    }
+
+    var activeSession =
+      typeof raw.active_session === "string" && SESSION_NAME_RE.test(raw.active_session)
+        ? raw.active_session
+        : "";
+    var activeWindow =
+      typeof raw.active_window === "string" && WINDOW_ID_RE.test(raw.active_window)
+        ? raw.active_window
+        : "";
+    var activePane =
+      typeof raw.active_pane === "string" && PANE_ID_RE.test(raw.active_pane)
+        ? raw.active_pane
+        : "";
+
+    var sessions = [];
+    for (var i = 0; i < raw.sessions.length && sessions.length < MAX_SESSIONS; i++) {
+      var s = raw.sessions[i];
+      if (!s || typeof s !== "object" || typeof s.name !== "string" || !SESSION_NAME_RE.test(s.name)) {
+        continue;
+      }
+      var windows = [];
+      if (Array.isArray(s.windows)) {
+        for (var j = 0; j < s.windows.length && windows.length < MAX_WINDOWS; j++) {
+          var w = s.windows[j];
+          if (!w || typeof w !== "object" || typeof w.id !== "string" || !WINDOW_ID_RE.test(w.id)) {
+            continue;
+          }
+          var panes = [];
+          if (Array.isArray(w.panes)) {
+            for (var k = 0; k < w.panes.length && panes.length < MAX_PANES; k++) {
+              var p = w.panes[k];
+              if (!p || typeof p !== "object" || typeof p.id !== "string" || !PANE_ID_RE.test(p.id)) {
+                continue;
+              }
+              var cleanCmd =
+                typeof p.cmd === "string" ? p.cmd.replace(CMD_RE, "").slice(0, 24) : "";
+              panes.push({
+                id: p.id,
+                index: typeof p.index === "number" && p.index >= 0 ? Math.floor(p.index) : k,
+                cmd: cleanCmd,
+                active: !!p.active,
+                mode: !!p.mode,
+              });
+            }
+          }
+          windows.push({
+            id: w.id,
+            index: typeof w.index === "number" && w.index >= 0 ? Math.floor(w.index) : j,
+            name: typeof w.name === "string" ? w.name.slice(0, 64) : "",
+            active: !!w.active,
+            panes: panes,
+          });
+        }
+      }
+      sessions.push({
+        id: typeof s.id === "string" ? s.id.slice(0, 16) : "",
+        name: s.name,
+        attached: !!s.attached,
+        windows: windows,
+      });
+    }
+
+    return {
+      active_session: activeSession,
+      active_window: activeWindow,
+      active_pane: activePane,
+      sessions: sessions,
+    };
   }

   /** Graphite Desk tokens mirrored verbatim from DESIGN.md. */
@@ -265,7 +237,7 @@
     danger: "#F87171",
   };

-  /** Static stylesheet: layout, desktop collapse, top-right open trigger, mobile drawer, reduced motion. */
+  /** Static stylesheet: Graphite Desk rail, expandable tree rows, drawer, and reduced motion. */
   var SIDEBAR_CSS = [
     "#web-shell-sidebar{position:fixed;top:0;left:0;bottom:0;width:260px;box-sizing:border-box;",
     "display:flex;flex-direction:column;gap:10px;padding:12px;",
@@ -285,24 +257,42 @@
     "#web-shell-sidebar .clws-head{display:flex;align-items:center;justify-content:space-between;gap:8px}",
     "#web-shell-sidebar .clws-title{font-weight:600;font-size:14px;color:" + TOKENS.text + "}",
     "#web-shell-sidebar button{background:" + TOKENS.raised + ";color:" + TOKENS.text + ";",
-    "border:1px solid " + TOKENS.border + ";border-radius:6px;padding:8px 10px;min-height:32px;",
-    "font:inherit;cursor:pointer}",
+    "border:1px solid " + TOKENS.border + ";border-radius:6px;padding:6px 8px;min-height:32px;",
+    "font:inherit;cursor:pointer;text-align:left}",
     "#web-shell-sidebar button:hover{border-color:" + TOKENS.accent + "}",
-    "#web-shell-sidebar button:focus-visible,#web-shell-sidebar a:focus-visible{",
-    "outline:2px solid " + TOKENS.accent + ";outline-offset:2px}",
+    "#web-shell-sidebar button:focus-visible{outline:2px solid " + TOKENS.accent + ";outline-offset:2px}",
     "#web-shell-new-session-submit{background:" + TOKENS.accent + ";color:" + TOKENS.accentInk + ";",
-    "border-color:" + TOKENS.accent + ";font-weight:600}",
+    "border-color:" + TOKENS.accent + ";font-weight:600;text-align:center}",
     "#web-shell-sidebar-status{min-height:18px;color:" + TOKENS.muted + ";font-size:12px}",
     "#web-shell-sidebar-status.clws-error{color:" + TOKENS.danger + ";",
     "background:rgba(248,113,113,0.1);border:1px solid " + TOKENS.danger + ";border-radius:6px;padding:6px 8px}",
     "#web-shell-sidebar-list{display:flex;flex-direction:column;gap:6px}",
-    "#web-shell-sidebar-list a{display:flex;flex-direction:column;justify-content:center;gap:2px;",
-    "box-sizing:border-box;min-height:40px;padding:6px 8px;border-radius:6px;text-decoration:none;",
-    "color:" + TOKENS.text + ";background:" + TOKENS.bg + ";",
+    "#web-shell-sidebar-list .clws-session-group{display:flex;flex-direction:column;gap:2px}",
+    "#web-shell-sidebar-list .clws-session-header{display:flex;align-items:center;gap:4px;",
+    "min-height:40px;padding:2px;border-radius:6px;background:" + TOKENS.bg + ";",
     "border-left:2px solid transparent}",
-    "#web-shell-sidebar-list a:hover{background:" + TOKENS.raised + "}",
-    "#web-shell-sidebar-list a[aria-current=page]{background:" + TOKENS.raised + ";border-left:2px solid " + TOKENS.accent + "}",
-    "#web-shell-sidebar-list .clws-meta{color:" + TOKENS.muted + ";font-size:11px}",
+    "#web-shell-sidebar-list .clws-session-header[data-active=true]{background:" + TOKENS.raised + ";border-left:2px solid " + TOKENS.accent + "}",
+    "#web-shell-sidebar-list .clws-chevron{min-width:28px;min-height:32px;padding:0;text-align:center;",
+    "background:transparent;border-color:transparent;color:" + TOKENS.muted + "}",
+    "#web-shell-sidebar-list .clws-session-btn{flex:1;min-width:0;display:flex;align-items:center;gap:6px;",
+    "background:transparent;border-color:transparent;padding:4px 6px;min-height:36px}",
+    "#web-shell-sidebar-list .clws-session-name{font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}",
+    "#web-shell-sidebar-list .clws-badge{color:" + TOKENS.muted + ";font:11px/1 ui-monospace,SFMono-Regular,Menlo,monospace;",
+    "background:" + TOKENS.raised + ";border:1px solid " + TOKENS.border + ";border-radius:4px;padding:2px 4px}",
+    "#web-shell-sidebar-list .clws-add-win{min-width:30px;min-height:32px;padding:0;text-align:center}",
+    "#web-shell-sidebar-list .clws-windows{display:flex;flex-direction:column;gap:2px;padding-left:14px}",
+    "#web-shell-sidebar-list .clws-window-btn,#web-shell-sidebar-list .clws-pane-btn{",
+    "display:flex;align-items:center;justify-content:space-between;gap:6px;width:100%;box-sizing:border-box;",
+    "min-height:32px;padding:4px 8px;border-radius:6px;background:" + TOKENS.bg + ";",
+    "border:1px solid transparent;border-left:2px solid transparent;color:" + TOKENS.text + "}",
+    "#web-shell-sidebar-list .clws-window-btn:hover,#web-shell-sidebar-list .clws-pane-btn:hover{background:" + TOKENS.raised + "}",
+    "#web-shell-sidebar-list [aria-current=page]{background:" + TOKENS.raised + ";border-left:2px solid " + TOKENS.accent + "}",
+    "#web-shell-sidebar-list .clws-pane-btn{padding-left:20px;font-size:12px;color:" + TOKENS.muted + "}",
+    "#web-shell-sidebar-list .clws-pane-btn[aria-current=page]{color:" + TOKENS.text + "}",
+    "#web-shell-sidebar-list .clws-meta{color:" + TOKENS.muted + ";font:11px/1 ui-monospace,SFMono-Regular,Menlo,monospace}",
+    "#web-shell-sidebar-list .clws-mode{color:" + TOKENS.warning + ";background:rgba(251,191,36,0.1);",
+    "border:1px solid " + TOKENS.warning + ";border-radius:4px;padding:1px 4px;font:11px/1.2 ui-monospace,SFMono-Regular,Menlo,monospace}",
+    "#web-shell-sidebar-list .clws-healthy{color:" + TOKENS.success + "}",
     "#web-shell-sidebar form{display:flex;gap:6px}",
     "#web-shell-sidebar input{flex:1;min-width:0;background:" + TOKENS.bg + ";color:" + TOKENS.text + ";",
     "border:1px solid " + TOKENS.border + ";border-radius:6px;padding:8px;font:inherit}",
@@ -312,17 +302,13 @@
     "body.clws-drawer #web-shell-sidebar{width:min(85vw,300px);transform:translateX(-100%);visibility:hidden;pointer-events:none}",
     "body.clws-drawer #web-shell-sidebar.clws-open{transform:translateX(0);visibility:visible;pointer-events:auto}",
     "body.clws-drawer #web-shell-sidebar-backdrop.clws-open{display:block}",
-    "body.clws-drawer #web-shell-sidebar-list a,body.clws-drawer #web-shell-sidebar button{min-height:44px}",
+    "body.clws-drawer #web-shell-sidebar-list .clws-session-header,body.clws-drawer #web-shell-sidebar-list button,body.clws-drawer #web-shell-sidebar button{min-height:44px}",
     "@media (max-width:520px){#web-shell-sidebar input{font-size:16px}}",
     "@media (prefers-reduced-motion:reduce){#web-shell-sidebar{transition:none}}",
   ].join("");

   /**
    * Safe localStorage read wrapper (handles disabled/private storage without throwing).
-   *
-   * @param {Storage | null} storage
-   * @param {string} key
-   * @returns {string | null}
    */
   function safeGetStorage(storage, key) {
     if (!storage || typeof storage.getItem !== "function") {
@@ -337,10 +323,6 @@

   /**
    * Safe localStorage write wrapper.
-   *
-   * @param {Storage | null} storage
-   * @param {string} key
-   * @param {string} value
    */
   function safeSetStorage(storage, key, value) {
     if (!storage || typeof storage.setItem !== "function") {
@@ -354,14 +336,14 @@
   }

   /**
-   * Install the sidebar layer into a browser-like environment.
+   * Install the in-place Ctrl+b s tree sidebar into a browser-like environment.
    *
    * Safe to invoke from <head> while document.readyState === "loading" and
-   * document.body === null: wraps WebSocket immediately so frame #1 is never
-   * missed, and defers DOM mounting + layout sizing until document.body exists.
+   * document.body === null: wraps WebSocket immediately so `/ws` receives
+   * `clws_client`, and defers DOM mounting until document.body exists.
    *
-   * @param {object} [env] Optional dependency injection for tests (document, window, navigator, localStorage).
-   * @returns {object | null} Controller with render/ingest/toggle helpers, or null when no document exists.
+   * @param {object} [env] Optional dependency injection for Node VM tests.
+   * @returns {object | null} Controller object or null when no document exists.
    */
   function installSidebarLayer(env) {
     var scope = env || {};
@@ -370,7 +352,7 @@
     if (!doc || !doc.createElement) {
       return null;
     }
-    // Idempotency guard in browser runs (skip when explicit test env injects a fresh sandbox).
+    // Idempotency guard in browser runs (skip when explicit test env injects a sandbox).
     if (!env && win && win.__webShellSidebarInstalled) {
       return win.__webShellSidebarController || null;
     }
@@ -382,13 +364,23 @@
     var storage =
       scope.localStorage ||
       (typeof localStorage !== "undefined" ? localStorage : null);
+    var fetchFn =
+      scope.fetch ||
+      (win && typeof win.fetch === "function" ? win.fetch.bind(win) : null) ||
+      (typeof fetch === "function" ? fetch : null);
+    var clientId =
+      typeof scope.clientId === "string" && CLIENT_ID_RE.test(scope.clientId)
+        ? scope.clientId
+        : generateClientId(win);

-    var lastModel = null;
-    var connected = false;
-    var failed = false;
+    var lastTree = null;
+    var collapsedSessions = {};
+    var wsDisconnected = false;
+    var apiError = "";
     var mounted = false;
     var isDrawer = false;
     var desktopCollapsed = safeGetStorage(storage, STORAGE_KEY) === "1";
+    var setTimeoutFn = scope.setTimeout || (win && win.setTimeout) || (typeof setTimeout === "function" ? setTimeout : null);

     var rootEl = null;
     var listEl = null;
@@ -409,10 +401,7 @@
     }

     /**
-     * Synchronize body classes, aria-hidden, and #terminal-container width/margin
-     * with the current drawer/collapsed state, then refit xterm if mounted.
-     *
-     * @param {boolean} [refocus] Focus window.term after layout update.
+     * Synchronize body classes, aria-hidden, and #terminal-container offset, then refit xterm.
      */
     function applyLayout(refocus) {
       if (!mounted || !doc.body) {
@@ -452,10 +441,154 @@
       }
     }

+    function updateDocumentTitle(tree) {
+      if (!tree || !tree.active_session) {
+        return;
+      }
+      var activeWinName = "";
+      for (var i = 0; i < tree.sessions.length; i++) {
+        var s = tree.sessions[i];
+        if (s.name !== tree.active_session) {
+          continue;
+        }
+        for (var j = 0; j < s.windows.length; j++) {
+          if (s.windows[j].id === tree.active_window || (!tree.active_window && s.windows[j].active)) {
+            activeWinName = s.windows[j].name;
+            break;
+          }
+        }
+      }
+      doc.title =
+        tree.active_session +
+        (activeWinName ? " \u00b7 " + activeWinName : "") +
+        " \u2014 Web Shell";
+    }
+
+    function applyTree(raw) {
+      var normalized = normalizeTreePayload(raw);
+      if (!normalized) {
+        return false;
+      }
+      lastTree = normalized;
+      apiError = "";
+      updateDocumentTitle(normalized);
+      render();
+      return true;
+    }
+
+    function apiRequest(method, url, body) {
+      if (!fetchFn) {
+        return Promise.reject(new Error("fetch unavailable"));
+      }
+      var opts = {
+        method: method,
+        headers: { "Content-Type": "application/json" },
+      };
+      if (body !== undefined) {
+        opts.body = JSON.stringify(body);
+      }
+      return fetchFn(url, opts).then(function (resp) {
+        if (!resp || !resp.ok) {
+          throw new Error("HTTP " + (resp ? resp.status : "error"));
+        }
+        return resp.json();
+      });
+    }
+
+    function refreshTree() {
+      if (!fetchFn) {
+        return Promise.resolve(false);
+      }
+      var url = "/api/tmux/tree?client_id=" + encodeURIComponent(clientId);
+      return apiRequest("GET", url)
+        .then(function (data) {
+          if (!applyTree(data)) {
+            apiError = "Invalid tmux tree response";
+            render();
+            return false;
+          }
+          return true;
+        })
+        .catch(function (err) {
+          apiError = err && err.message ? err.message : "Failed to load tmux tree";
+          render();
+          return false;
+        });
+    }
+
+    function switchTarget(payload) {
+      var reqBody = {
+        client_id: clientId,
+        session: payload.session,
+      };
+      if (payload.window_id) {
+        reqBody.window_id = payload.window_id;
+      }
+      if (payload.pane_id) {
+        reqBody.pane_id = payload.pane_id;
+      }
+      return apiRequest("POST", "/api/tmux/switch", reqBody)
+        .then(function (data) {
+          applyTree(data);
+          if (isDrawer) {
+            closeDrawer();
+          }
+          if (win && win.term && typeof win.term.focus === "function") {
+            win.term.focus();
+          }
+        })
+        .catch(function (err) {
+          apiError = err && err.message ? err.message : "Switch failed";
+          render();
+        });
+    }
+
+    function createWindowInSession(sessionName) {
+      return apiRequest("POST", "/api/tmux/new-window", {
+        client_id: clientId,
+        session: sessionName,
+      })
+        .then(function (data) {
+          collapsedSessions[sessionName] = false;
+          applyTree(data);
+          if (isDrawer) {
+            closeDrawer();
+          }
+          if (win && win.term && typeof win.term.focus === "function") {
+            win.term.focus();
+          }
+        })
+        .catch(function (err) {
+          apiError = err && err.message ? err.message : "New window failed";
+          render();
+        });
+    }
+
+    function createSession(name) {
+      return apiRequest("POST", "/api/tmux/new-session", {
+        client_id: clientId,
+        name: name,
+      })
+        .then(function (data) {
+          if (inputEl) {
+            inputEl.value = "";
+          }
+          applyTree(data);
+          if (isDrawer) {
+            closeDrawer();
+          }
+          if (win && win.term && typeof win.term.focus === "function") {
+            win.term.focus();
+          }
+        })
+        .catch(function (err) {
+          apiError = err && err.message ? err.message : "New session failed";
+          render();
+        });
+    }
+
     /**
-     * Reflect the current connection/session state in the UI.
-     *
-     * States: Loading, Error/Disconnected, Empty/Single hint, Success rows.
+     * Render the 4-state Ctrl+b s tree using textContent + createElement only.
      */
     function render() {
       if (!mounted || !listEl || !statusEl) {
@@ -464,14 +597,16 @@
       while (listEl.firstChild) {
         listEl.removeChild(listEl.firstChild);
       }
+      var hasError = wsDisconnected || !!apiError;
       if (statusEl.classList) {
-        if (failed) {
+        if (hasError) {
           statusEl.classList.add("clws-error");
         } else {
           statusEl.classList.remove("clws-error");
         }
       }
-      if (failed) {
+
+      if (wsDisconnected) {
         statusEl.textContent = "Disconnected";
         var reconnect = doc.createElement("button");
         reconnect.id = "web-shell-sidebar-reconnect";
@@ -485,65 +620,178 @@
         listEl.appendChild(reconnect);
         return;
       }
-      if (!connected || !lastModel) {
+
+      if (apiError) {
+        statusEl.textContent = apiError;
+        var retry = doc.createElement("button");
+        retry.id = "web-shell-sidebar-retry";
+        retry.type = "button";
+        retry.textContent = "Retry";
+        retry.addEventListener("click", function () {
+          refreshTree();
+        });
+        listEl.appendChild(retry);
+        return;
+      }
+
+      if (!lastTree) {
         statusEl.textContent = "Connecting to tmux...";
         return;
       }
-      var sessions = lastModel.sessions;
+
+      var sessions = lastTree.sessions;
       if (sessions.length <= 1) {
         statusEl.textContent = sessions.length ? "Only one session" : "No sessions yet";
       } else {
         statusEl.textContent = sessions.length + " sessions";
       }
+
       for (var i = 0; i < sessions.length; i++) {
-        var item = sessions[i];
-        var row = doc.createElement("a");
-        row.href = buildSessionUrl(item.n);
-        row.setAttribute("data-session", item.n);
-        if (item.n === lastModel.active) {
-          row.setAttribute("aria-current", "page");
-        }
-        var name = doc.createElement("span");
-        name.className = "clws-name";
-        // textContent only: a hostile name can never become markup.
-        name.textContent = item.n;
-        var meta = doc.createElement("span");
-        meta.className = "clws-meta";
-        meta.textContent =
-          item.w + (item.w === 1 ? " window" : " windows") + (item.c ? " | " + item.c : "");
-        row.appendChild(name);
-        row.appendChild(meta);
-        listEl.appendChild(row);
-      }
-    }
+        (function (sess) {
+          var isSessActive = sess.name === lastTree.active_session;
+          var isCollapsed = !!collapsedSessions[sess.name];

-    /**
-     * Apply a validated sessions payload and keep the document title clean.
-     *
-     * @param {{active: string, sessions: Array<object>}} model Parsed payload.
-     */
-    function applySessions(model) {
-      lastModel = model;
-      connected = true;
-      failed = false;
-      doc.title = model.active + " \u2014 Web Shell";
-      render();
-    }
+          var group = doc.createElement("div");
+          group.className = "clws-session-group";

-    /**
-     * Feed raw terminal bytes through the OSC 0/2 parser.
-     *
-     * @param {Uint8Array} chunk Raw output bytes.
-     */
-    function ingest(chunk) {
-      oscParser.feed(chunk);
-    }
+          var header = doc.createElement("div");
+          header.className = "clws-session-header";
+          header.setAttribute("data-session", sess.name);
+          header.setAttribute("data-active", isSessActive ? "true" : "false");

-    var oscParser = createOsc2SessionParser(applySessions);
+          var chevron = doc.createElement("button");
+          chevron.type = "button";
+          chevron.className = "clws-chevron";
+          chevron.setAttribute("aria-label", (isCollapsed ? "Expand " : "Collapse ") + sess.name);
+          chevron.textContent = isCollapsed ? "\u25b8" : "\u25be";
+          chevron.addEventListener("click", function (ev) {
+            if (ev && ev.stopPropagation) {
+              ev.stopPropagation();
+            }
+            collapsedSessions[sess.name] = !collapsedSessions[sess.name];
+            render();
+          });
+
+          var sessBtn = doc.createElement("button");
+          sessBtn.type = "button";
+          sessBtn.className = "clws-session-btn";
+          sessBtn.setAttribute("data-session", sess.name);
+          if (isSessActive) {
+            sessBtn.setAttribute("aria-current", "page");
+          }
+          var sName = doc.createElement("span");
+          sName.className = "clws-session-name";
+          sName.textContent = sess.name;
+          var sBadge = doc.createElement("span");
+          sBadge.className = "clws-badge";
+          sBadge.textContent = sess.windows.length + "w";
+          sessBtn.appendChild(sName);
+          sessBtn.appendChild(sBadge);
+          sessBtn.addEventListener("click", function () {
+            switchTarget({ session: sess.name });
+          });
+
+          var addWinBtn = doc.createElement("button");
+          addWinBtn.type = "button";
+          addWinBtn.className = "clws-add-win";
+          addWinBtn.setAttribute("aria-label", "New window in " + sess.name);
+          addWinBtn.textContent = "+";
+          addWinBtn.addEventListener("click", function (ev) {
+            if (ev && ev.stopPropagation) {
+              ev.stopPropagation();
+            }
+            createWindowInSession(sess.name);
+          });
+
+          header.appendChild(chevron);
+          header.appendChild(sessBtn);
+          header.appendChild(addWinBtn);
+          group.appendChild(header);
+
+          if (!isCollapsed && sess.windows.length) {
+            var winsBox = doc.createElement("div");
+            winsBox.className = "clws-windows";
+            for (var j = 0; j < sess.windows.length; j++) {
+              (function (w) {
+                var isWinActive = isSessActive && (w.id === lastTree.active_window || (!lastTree.active_window && w.active));
+                var activePaneObj = null;
+                for (var pIdx = 0; pIdx < w.panes.length; pIdx++) {
+                  if (w.panes[pIdx].active) {
+                    activePaneObj = w.panes[pIdx];
+                    break;
+                  }
+                }
+                if (!activePaneObj && w.panes.length) {
+                  activePaneObj = w.panes[0];
+                }
+
+                var winBtn = doc.createElement("button");
+                winBtn.type = "button";
+                winBtn.className = "clws-window-btn";
+                winBtn.setAttribute("data-session", sess.name);
+                winBtn.setAttribute("data-window-id", w.id);
+                if (isWinActive && w.panes.length <= 1) {
+                  winBtn.setAttribute("aria-current", "page");
+                }
+                var winLabel = doc.createElement("span");
+                winLabel.textContent = w.index + ": " + w.name;
+                var winMeta = doc.createElement("span");
+                winMeta.className = "clws-meta";
+                winMeta.textContent = activePaneObj && activePaneObj.cmd ? activePaneObj.cmd : "";
+                winBtn.appendChild(winLabel);
+                if (w.panes.length <= 1 && activePaneObj && activePaneObj.mode) {
+                  var wMode = doc.createElement("span");
+                  wMode.className = "clws-mode";
+                  wMode.textContent = "[mode]";
+                  winBtn.appendChild(wMode);
+                } else if (winMeta.textContent) {
+                  winBtn.appendChild(winMeta);
+                }
+                winBtn.addEventListener("click", function () {
+                  switchTarget({ session: sess.name, window_id: w.id });
+                });
+                winsBox.appendChild(winBtn);
+
+                // Expand nested panes automatically when a window is split.
+                if (w.panes.length > 1) {
+                  for (var k = 0; k < w.panes.length; k++) {
+                    (function (p) {
+                      var isPaneActive = isWinActive && (p.id === lastTree.active_pane || (!lastTree.active_pane && p.active));
+                      var paneBtn = doc.createElement("button");
+                      paneBtn.type = "button";
+                      paneBtn.className = "clws-pane-btn";
+                      paneBtn.setAttribute("data-session", sess.name);
+                      paneBtn.setAttribute("data-window-id", w.id);
+                      paneBtn.setAttribute("data-pane-id", p.id);
+                      if (isPaneActive) {
+                        paneBtn.setAttribute("aria-current", "page");
+                      }
+                      var pLabel = doc.createElement("span");
+                      pLabel.textContent = "pane " + p.index + (p.cmd ? " \u00b7 " + p.cmd : "");
+                      paneBtn.appendChild(pLabel);
+                      if (p.mode) {
+                        var pMode = doc.createElement("span");
+                        pMode.className = "clws-mode";
+                        pMode.textContent = "[mode]";
+                        paneBtn.appendChild(pMode);
+                      }
+                      paneBtn.addEventListener("click", function () {
+                        switchTarget({ session: sess.name, window_id: w.id, pane_id: p.id });
+                      });
+                      winsBox.appendChild(paneBtn);
+                    })(w.panes[k]);
+                  }
+                }
+              })(sess.windows[j]);
+            }
+            group.appendChild(winsBox);
+          }
+
+          listEl.appendChild(group);
+        })(sessions[i]);
+      }
+    }

-    /**
-     * Open the mobile drawer.
-     */
     function openDrawer() {
       if (!mounted || !rootEl || !backdropEl) {
         return;
@@ -553,9 +801,6 @@
       rootEl.setAttribute("aria-hidden", "false");
     }

-    /**
-     * Close the mobile drawer.
-     */
     function closeDrawer() {
       if (!mounted || !rootEl || !backdropEl) {
         return;
@@ -567,68 +812,47 @@
       }
     }

-    /**
-     * Collapse or expand the desktop rail and refit the terminal.
-     *
-     * @param {boolean} [force] Desired state; toggles when omitted.
-     */
     function toggleCollapse(force) {
       desktopCollapsed = typeof force === "boolean" ? force : !desktopCollapsed;
       safeSetStorage(storage, STORAGE_KEY, desktopCollapsed ? "1" : "0");
       applyLayout(true);
     }

-    // Wrap window.WebSocket IMMEDIATELY (even during <head>) so frame #1 is captured,
-    // preserving exact constructor arity and static readyState constants for ttyd + mobile.js.
+    // Wrap window.WebSocket IMMEDIATELY (even inside <head>) so `/ws` receives
+    // `clws_client` and lifecycle listeners bind before ttyd opens the socket.
     if (win && typeof win.WebSocket === "function") {
       var NativeSidebarWS = win.WebSocket;
       var SidebarWSProxy = function () {
         var args = Array.prototype.slice.call(arguments);
+        if (args.length >= 1 && typeof args[0] === "string") {
+          args[0] = appendClientIdToWsUrl(args[0], clientId);
+        }
         var ws =
           args.length === 0
             ? new NativeSidebarWS()
             : args.length === 1
               ? new NativeSidebarWS(args[0])
               : new NativeSidebarWS(args[0], args[1]);
-        var blobChain = Promise.resolve();
         ws.addEventListener("open", function () {
-          failed = false;
-          render();
+          wsDisconnected = false;
+          apiError = "";
+          refreshTree();
+          if (!env && typeof setTimeoutFn === "function") {
+            setTimeoutFn(function () {
+              if (!wsDisconnected) {
+                refreshTree();
+              }
+            }, 400);
+          }
         });
         ws.addEventListener("close", function () {
-          connected = false;
-          failed = true;
+          wsDisconnected = true;
           render();
         });
         ws.addEventListener("error", function () {
-          failed = true;
+          wsDisconnected = true;
           render();
         });
-        ws.addEventListener("message", function (event) {
-          var data = event && event.data;
-          if (data instanceof Uint8Array) {
-            if (data.length > 1 && data[0] === 0x30) {
-              ingest(data.subarray(1));
-            }
-          } else if (data instanceof ArrayBuffer) {
-            var view = new Uint8Array(data);
-            if (view.length > 1 && view[0] === 0x30) {
-              ingest(view.subarray(1));
-            }
-          } else if (typeof Blob !== "undefined" && data instanceof Blob && typeof data.arrayBuffer === "function") {
-            blobChain = blobChain
-              .then(function () {
-                return data.arrayBuffer();
-              })
-              .then(function (ab) {
-                var v = new Uint8Array(ab);
-                if (v.length > 1 && v[0] === 0x30) {
-                  ingest(v.subarray(1));
-                }
-              })
-              .catch(function () {});
-          }
-        });
         return ws;
       };
       SidebarWSProxy.prototype = NativeSidebarWS.prototype;
@@ -684,7 +908,7 @@

       listEl = doc.createElement("nav");
       listEl.id = "web-shell-sidebar-list";
-      listEl.setAttribute("aria-label", "session list");
+      listEl.setAttribute("aria-label", "session tree");

       var form = doc.createElement("form");
       form.id = "web-shell-new-session-form";
@@ -736,10 +960,18 @@
           closeDrawer();
         }
       });
+      doc.addEventListener("visibilitychange", function () {
+        if (doc.visibilityState === "visible") {
+          refreshTree();
+        }
+      });
       if (win && typeof win.addEventListener === "function") {
         win.addEventListener("resize", function () {
           applyLayout(false);
         });
+        win.addEventListener("focus", function () {
+          refreshTree();
+        });
       }

       form.addEventListener("submit", function (ev) {
@@ -753,9 +985,7 @@
           return;
         }
         inputEl.setAttribute("aria-invalid", "false");
-        if (win && win.location && typeof win.location.assign === "function") {
-          win.location.assign(buildSessionUrl(name));
-        }
+        createSession(name);
       });

       pasteBtn.addEventListener("click", function () {
@@ -778,53 +1008,41 @@

       applyLayout(false);
       render();
+      refreshTree();
     }

-    // Mount immediately when body already exists (DOM ready / tests), else on DOMContentLoaded.
     if (doc.body && doc.readyState !== "loading") {
       mountDom();
     } else if (typeof doc.addEventListener === "function") {
       doc.addEventListener("DOMContentLoaded", mountDom);
     }

-    // Poll briefly for window.term so we attach OSC 0/2 handlers and re-apply
-    // #terminal-container offset + term.fit() as soon as ttyd mounts xterm.
-    var oscAttached = false;
+    // Poll briefly for window.term so #terminal-container offset and term.fit()
+    // apply as soon as ttyd mounts xterm after DOMContentLoaded.
     var layoutAppliedForTerm = false;
-    var oscPolls = 0;
-    function attachOscHandler() {
-      if (win && win.term) {
-        if (!layoutAppliedForTerm) {
-          layoutAppliedForTerm = true;
-          mountDom();
-          applyLayout(false);
-        }
-        if (
-          !oscAttached &&
-          win.term.parser &&
-          typeof win.term.parser.registerOscHandler === "function"
-        ) {
-          oscAttached = true;
-          var oscHandler = function (title) {
-            var parsed = parseSessionTitle(title);
-            if (!parsed) {
-              return false;
-            }
-            applySessions(parsed);
-            return true;
-          };
-          win.term.parser.registerOscHandler(2, oscHandler);
-          win.term.parser.registerOscHandler(0, oscHandler);
-        }
-        if (oscAttached) {
-          return;
-        }
+    var termPolls = 0;
+    function waitForTerm() {
+      if (win && win.term && !layoutAppliedForTerm) {
+        layoutAppliedForTerm = true;
+        mountDom();
+        applyLayout(false);
+        return;
       }
-      if (oscPolls++ < 50 && typeof setTimeout === "function") {
-        setTimeout(attachOscHandler, 100);
+      if (termPolls++ < 50 && typeof setTimeoutFn === "function") {
+        setTimeoutFn(waitForTerm, 100);
       }
     }
-    attachOscHandler();
+    waitForTerm();
+
+    // Visibility-aware periodic refresh keeps multi-tab/CLI changes reflected.
+    var setIntervalFn = scope.setInterval || (win && win.setInterval) || (typeof setInterval === "function" ? setInterval : null);
+    if (!env && typeof setIntervalFn === "function") {
+      setIntervalFn(function () {
+        if (!wsDisconnected && doc.visibilityState !== "hidden") {
+          refreshTree();
+        }
+      }, POLL_INTERVAL_MS);
+    }

     var controller = {
       get root() {
@@ -842,22 +1060,20 @@
       get isDrawer() {
         return isDrawer;
       },
-      applySessions: applySessions,
-      ingest: ingest,
+      get clientId() {
+        return clientId;
+      },
+      applyTree: applyTree,
+      refreshTree: refreshTree,
       render: render,
       applyLayout: applyLayout,
       toggleCollapse: toggleCollapse,
       openDrawer: openDrawer,
       closeDrawer: closeDrawer,
-      setConnected: function (value) {
-        connected = !!value;
-        render();
-      },
       setFailed: function (value) {
-        failed = !!value;
+        wsDisconnected = !!value;
         render();
       },
-      attachOscHandler: attachOscHandler,
     };
     if (!env && win) {
       win.__webShellSidebarController = controller;
@@ -867,13 +1083,14 @@

   if (typeof module !== "undefined" && module.exports) {
     module.exports = {
-      SENTINEL_PREFIX: SENTINEL_PREFIX,
-      MAX_TITLE_BYTES: MAX_TITLE_BYTES,
       SESSION_NAME_RE: SESSION_NAME_RE,
-      parseSessionTitle: parseSessionTitle,
-      createOsc2SessionParser: createOsc2SessionParser,
+      WINDOW_ID_RE: WINDOW_ID_RE,
+      PANE_ID_RE: PANE_ID_RE,
+      CLIENT_ID_RE: CLIENT_ID_RE,
       validateNewSessionName: validateNewSessionName,
-      buildSessionUrl: buildSessionUrl,
+      validateWindowName: validateWindowName,
+      normalizeTreePayload: normalizeTreePayload,
+      appendClientIdToWsUrl: appendClientIdToWsUrl,
       installSidebarLayer: installSidebarLayer,
     };
   } else {
diff --git a/scripts/web-shell.sh b/scripts/web-shell.sh
index 2189162..47893f2 100755
--- a/scripts/web-shell.sh
+++ b/scripts/web-shell.sh
@@ -226,80 +226,31 @@ PY
 	exec python3 -c "$PY_SRC" "$LOG_DIR" "$SESSION" "$LOG_MAX_BYTES" "$LOG_KEEP"
 fi

-# Internal serializer consumed by tmux `set-titles-string`: prints one OSC 2 title
-# carrying the validated session list for the browser sidebar. Only names, window
-# counts, attached flags, and sanitized active-pane commands are encoded.
-if [[ "${1:-}" == "--tmux-sessions-title" ]]; then
-	ACTIVE="${2:-web}"
-	validate_session_name "$ACTIVE"
-	command -v tmux >/dev/null || exit 0
-	command -v python3 >/dev/null || exit 0
-	export CLWS_ACTIVE="$ACTIVE"
-	export CLWS_SESSIONS="$(tmux list-sessions -F '#{session_name}	#{session_windows}	#{session_attached}' 2>&1 || true)"
-	export CLWS_PANES="$(tmux list-panes -a -F '#{session_name}	#{window_active}	#{pane_active}	#{pane_current_command}' 2>&1 || true)"
-	exec python3 - <<'PY'
-import base64
-import json
-import os
-import re
-
-NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$")
-CMD_CLEAN = re.compile(r"[^A-Za-z0-9._+-]")
-
-active = os.environ["CLWS_ACTIVE"]
-items = []
-for line in os.environ.get("CLWS_SESSIONS", "").splitlines():
-    parts = line.split("\t")
-    if len(parts) < 3:
-        continue
-    name, windows, attached = parts[0], parts[1], parts[2]
-    if not NAME_RE.match(name):
-        continue
-    try:
-        win_count = max(0, min(int(windows), 9999))
-    except ValueError:
-        win_count = 0
-    items.append(
-        {"n": name, "w": win_count, "t": 0 if attached in ("0", "") else 1, "c": ""}
-    )
-
-# Active pane command per session (first active window/pane wins).
-commands = {}
-for line in os.environ.get("CLWS_PANES", "").splitlines():
-    parts = line.split("\t")
-    if len(parts) < 4:
-        continue
-    name, win_active, pane_active, cmd = parts[0], parts[1], parts[2], parts[3]
-    if win_active == "1" and pane_active == "1" and name not in commands:
-        commands[name] = CMD_CLEAN.sub("", cmd)[:24]
-
-for item in items:
-    item["c"] = commands.get(item["n"], "")
-items.sort(key=lambda item: item["n"])
-items = items[:32]
-payload = {"a": active, "s": items}
-encoded = base64.b64encode(
-    json.dumps(payload, separators=(",", ":")).encode("utf-8")
-).decode("ascii")
-print("__CLWS_SESSIONS_V1__:" + encoded)
-PY
-fi
-
 # Child entry point executed by ttyd on each WebSocket connection.
-# Arguments: --tmux-attach [default_session] [url-arg target session].
+# Arguments: --tmux-attach [default_session] [url-arg target session OR cl_<hex> client tag].
 # Step 1 creates the target session detached if absent, tolerating a simultaneous-create
 # race only when exact session `=${SESSION}` exists (so `web` never matches `web-mobile`).
-# Step 2 configures TUI ergonomics (extended keys, history, mouse, titles, hooks) and opens
-# the opt-in pipe-pane sink atomically inside tmux's single-threaded event loop
-# (`if-shell -F`), so concurrent connects never spawn two sinks.
+# Step 2 configures TUI ergonomics (extended keys, history, mouse), unsets stale bare
+# global `refresh-client -S` hooks that caused `(null):0: no current client`, registers
+# optional `@clws_tty_<client_tag>` for multi-tab in-place switching, and opens the
+# opt-in pipe-pane sink atomically inside tmux's single-threaded event loop (`if-shell -F`).
 # Step 3 attaches with `new-session -A`, which never detaches sibling clients.
 if [[ "${1:-}" == "--tmux-attach" ]]; then
 	if (($# > 3)); then
-		echo "error: --tmux-attach accepts at most <default_session> <target_session> (got $# arguments)" >&2
+		echo "error: --tmux-attach accepts at most <default_session> <target_session|client_tag> (got $# arguments)" >&2
 		exit 2
 	fi
 	DEFAULT_SESSION="${2:-web}"
-	SESSION="${3:-$DEFAULT_SESSION}"
+	ARG3="${3:-}"
+	CLIENT_TAG=""
+	if [[ "$ARG3" =~ ^cl_[0-9a-f]{16,32}$ ]]; then
+		CLIENT_TAG="$ARG3"
+		SESSION="$DEFAULT_SESSION"
+	elif [[ -n "$ARG3" ]]; then
+		SESSION="$ARG3"
+	else
+		SESSION="$DEFAULT_SESSION"
+	fi
 	validate_session_name "$DEFAULT_SESSION"
 	validate_session_name "$SESSION"
 	command -v tmux >/dev/null || {
@@ -344,16 +295,25 @@ if [[ "${1:-}" == "--tmux-attach" ]]; then
 	fi
 	FEATURES="$(tr ',' '\n' <<<"$FEATURES" | awk 'NF && !seen[$0]++' | paste -sd, -)"
 	tmux set-option -s terminal-features "$FEATURES"
-	tmux set-option -g set-titles on
-	tmux set-option -g status-interval 5
-	ESCAPED_SCRIPT="${SCRIPT_PATH//\'/\'\\\'\'}"
-	tmux set-option -g set-titles-string "#(bash '${ESCAPED_SCRIPT}' --tmux-sessions-title '#{session_name}')"
+	# Self-heal any already-running tmux server by removing stale bare refresh-client -S
+	# global hooks (which trigger `(null):0: no current client` view mode on detached creates).
 	for hook in client-attached client-session-changed session-created session-closed session-renamed window-linked window-unlinked; do
-		tmux set-hook -g "$hook" "refresh-client -S"
+		tmux set-hook -gu "$hook"
 	done
+	# Record this browser tab's PTY so the loopback control plane switches only this client.
+	if [[ -n "$CLIENT_TAG" ]]; then
+		CLIENT_TTY="$(tty 2>&1 || true)"
+		if [[ "$CLIENT_TTY" =~ ^/dev/pts/[0-9]+$ ]]; then
+			tmux set-option -g "@clws_tty_${CLIENT_TAG}" "$CLIENT_TTY"
+		fi
+		# Note: stale @clws_tty_* cleanup is safe to leave to live-client matching in
+		# web-shell-proxy.py (which always verifies TTY presence in `tmux list-clients`)
+		# so concurrent tab attaches never prune each other before `exec tmux` completes.
+	fi
 	if [[ -n "$LOG_DIR" ]]; then
 		# Evaluate `#{pane_pipe} == 0` synchronously inside tmux's event loop
 		# (`if-shell -F`) so simultaneous connects cannot both open a sink.
+		ESCAPED_SCRIPT="${SCRIPT_PATH//\'/\'\\\'\'}"
 		SINK_CMD="bash '${ESCAPED_SCRIPT}' --log-sink '${LOG_DIR}' '${SESSION}' '${LOG_MAX_BYTES}' '${LOG_KEEP}'"
 		tmux if-shell -F -t "=${SESSION}:" '#{==:#{pane_pipe},0}' "pipe-pane -t \"=${SESSION}:\" \"${SINK_CMD}\""
 	fi
@@ -375,6 +335,7 @@ LOG_KEEP="${WEB_SHELL_LOG_KEEP:-5}"
 OSC52_JS="${SCRIPT_DIR}/web-shell-osc52.js"
 MOBILE_JS="${SCRIPT_DIR}/web-shell-mobile.js"
 SIDEBAR_JS="${SCRIPT_DIR}/web-shell-sidebar.js"
+PROXY_PY="${SCRIPT_DIR}/web-shell-proxy.py"

 # Validate WEB_SHELL_CREDENTIAL format: non-empty user (no spaces), colon, >=8 non-whitespace password chars.
 if [[ -z "$CREDENTIAL" ]]; then
@@ -434,6 +395,10 @@ if [[ "$SIDEBAR" == "1" && ! -r "$SIDEBAR_JS" ]]; then
 	echo "error: sessions sidebar script not readable at '${SIDEBAR_JS}'" >&2
 	exit 2
 fi
+if [[ "$SIDEBAR" == "1" && ! -r "$PROXY_PY" ]]; then
+	echo "error: web-shell loopback proxy not readable at '${PROXY_PY}'" >&2
+	exit 2
+fi

 # Capture listening TCP sockets without piping into grep -q (avoids SIGPIPE exit 141 under pipefail)
 # and match exact port boundaries across localhost and wildcard binds (avoids 7681 matching 76810).
@@ -690,9 +655,14 @@ PY
 THEME_JSON='{"background":"#0b0e14","foreground":"#e6ebf2","cursor":"#5eead4","cursorAccent":"#04211d","selectionBackground":"#263141","black":"#141a23","red":"#f87171","green":"#34d399","yellow":"#fbbf24","blue":"#7dd3fc","magenta":"#c084fc","cyan":"#5eead4","white":"#e6ebf2","brightBlack":"#8c99ab","brightRed":"#fca5a5","brightGreen":"#86efac","brightYellow":"#fde047","brightBlue":"#93c5fd","brightMagenta":"#d8b4fe","brightCyan":"#7dd3fc","brightWhite":"#ffffff"}'

 # Assemble ttyd argv cleanly as a Bash array so JSON quoting is preserved without word-splitting.
+TTYD_PORT="$PORT"
+if [[ "$SIDEBAR" == "1" ]]; then
+	# Let scripts/web-shell-proxy.py own the public loopback port and replace the sentinel with a free port.
+	TTYD_PORT="__PROXY_INTERNAL_PORT__"
+fi
 TTYD_ARGS=(
 	-i 127.0.0.1
-	-p "$PORT"
+	-p "$TTYD_PORT"
 	-c "$CREDENTIAL"
 	-W
 	-a
@@ -737,6 +707,9 @@ TTYD_ARGS+=(
 	bash "$SCRIPT_PATH" --tmux-attach "$SESSION"
 )

-echo "serving tmux session '${SESSION}' at http://127.0.0.1:${PORT} (localhost only, max_clients=${MAX_CLIENTS}, check_origin=${CHECK_ORIGIN}, OSC 52 + mobile + PWA enabled)"
+echo "serving tmux session '${SESSION}' at http://127.0.0.1:${PORT} (localhost only, max_clients=${MAX_CLIENTS}, check_origin=${CHECK_ORIGIN}, sidebar=${SIDEBAR}, OSC 52 + mobile + PWA enabled)"
 echo "front it with: cloudflared tunnel --url http://127.0.0.1:${PORT}"
+if [[ "$SIDEBAR" == "1" ]]; then
+	exec python3 "$PROXY_PY" --host 127.0.0.1 --port "$PORT" --check-origin "$CHECK_ORIGIN" -- ttyd "${TTYD_ARGS[@]}"
+fi
 exec ttyd "${TTYD_ARGS[@]}"
diff --git a/tests/test_web_shell.py b/tests/test_web_shell.py
index 5e226a0..d3ec906 100644
--- a/tests/test_web_shell.py
+++ b/tests/test_web_shell.py
@@ -1165,6 +1165,7 @@ def test_concurrent_tmux_attach_is_race_free_and_sets_session_options(
         _terminate(procs, masters)


+
 def test_log_sink_rotates_retains_and_restricts_modes(tmp_path: pathlib.Path) -> None:
     """The log sink keeps 0700/0600 modes, size-capped rotation, and the newest N files."""
     log_dir = tmp_path / "logs"
@@ -1251,6 +1252,7 @@ def test_pipe_pane_logging_is_opt_in_and_single_sink(tmp_path: pathlib.Path) ->
         _terminate(procs, masters)


+
 def test_launcher_rejects_log_dir_regular_file_and_secret_symlink(
     tmp_path: pathlib.Path,
 ) -> None:
@@ -1471,6 +1473,7 @@ def test_prefix_session_web_does_not_collide_with_web_mobile(
         _terminate(procs, masters)


+
 def test_concurrent_pipe_pane_attach_creates_single_log_sink(
     tmp_path: pathlib.Path,
 ) -> None:
@@ -1537,6 +1540,7 @@ def test_concurrent_pipe_pane_attach_creates_single_log_sink(
         _terminate(procs, masters)


+
 def _copy_restore_fixture(home: pathlib.Path) -> pathlib.Path:
     """Mirror the host layout under an isolated HOME: wrapper tree, tmux config, plugin symlink."""
     wrapper_dir = home / "cognitive-lead-hq" / "scripts"
@@ -1680,6 +1684,7 @@ def test_tmux_restore_wrapper_completes_under_attached_pty_without_hanging(
         _terminate(procs, masters)


+
 def test_tmux_restore_wrapper_timeout_kills_orphan_spinner_and_clears_status(
     tmp_path: pathlib.Path,
 ) -> None:
@@ -1753,7 +1758,7 @@ def test_sidebar_js_bans_innerhtml() -> None:


 def test_sidebar_helpers_and_dom_runtime_node_matrix() -> None:
-    """Sidebar helpers, OSC 2 parsing, and the Graphite Desk 4-state UI behave in a fake DOM."""
+    """Tree sidebar helpers, XSS guards, and Graphite Desk Ctrl+b s UI behave in a fake DOM."""
     if not shutil.which("node"):
         pytest.skip("node not available")
     node_script = r"""
@@ -1762,56 +1767,105 @@ const fs = require("fs");
 const assert = require("assert");
 const sandbox = {
   module: { exports: {} }, exports: {}, console, Buffer, TextDecoder, Uint8Array,
-  setTimeout, atob: (s) => Buffer.from(s, "base64").toString("binary"),
+  setTimeout, clearTimeout, setInterval, clearInterval,
 };
 sandbox.globalThis = sandbox;
 vm.createContext(sandbox);
 vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), sandbox);
 const {
-  SENTINEL_PREFIX, MAX_TITLE_BYTES, parseSessionTitle, createOsc2SessionParser,
-  validateNewSessionName, buildSessionUrl, installSidebarLayer,
+  SESSION_NAME_RE, WINDOW_ID_RE, PANE_ID_RE, CLIENT_ID_RE,
+  validateNewSessionName, validateWindowName, normalizeTreePayload,
+  appendClientIdToWsUrl, installSidebarLayer,
 } = sandbox.module.exports;

-const b64 = (obj) => Buffer.from(JSON.stringify(obj), "utf8").toString("base64");
-const titleOf = (obj) => SENTINEL_PREFIX + b64(obj);
-
-// --- parseSessionTitle: happy, malformed, non-sentinel, oversize, filtering, XSS ---
-const valid = { a: "web", s: [{ n: "web", w: 2, t: 1, c: "bash" }, { n: "work", w: 1, t: 0, c: "nvim" }] };
-let parsed = parseSessionTitle(titleOf(valid));
-assert(parsed && parsed.active === "web" && parsed.sessions.length === 2);
-assert.strictEqual(parsed.sessions[1].n, "work");
-assert.strictEqual(parseSessionTitle(SENTINEL_PREFIX + Buffer.from("{not-json").toString("base64")), null);
-assert.strictEqual(parseSessionTitle("bash"), null);
-assert.strictEqual(parseSessionTitle(""), null);
-assert.strictEqual(parseSessionTitle(SENTINEL_PREFIX + "A".repeat(MAX_TITLE_BYTES)), null);
-const filtered = parseSessionTitle(titleOf({ a: "web", s: [{ n: "bad name", w: 1 }, { n: "ok", w: 1 }] }));
-assert.deepStrictEqual(Array.from(filtered.sessions, (s) => s.n), ["ok"]);
-const xss = parseSessionTitle(titleOf({ a: "web", s: [{ n: "web", w: 1, c: "<script>alert(1)</script>" }] }));
-assert.strictEqual(xss.sessions[0].c, "scriptalert1script");
-
-// --- OSC 2 parser across byte boundaries ---
-let got = null;
-const p = createOsc2SessionParser((m) => { got = m; });
-for (const byte of Buffer.from("\x1b]2;" + titleOf(valid) + "\x07", "utf8")) {
-  p.feed(new Uint8Array([byte]));
-}
-assert(got && got.active === "web");
+assert(Object.prototype.toString.call(SESSION_NAME_RE) === "[object RegExp]");
+assert(Object.prototype.toString.call(WINDOW_ID_RE) === "[object RegExp]");
+assert(Object.prototype.toString.call(PANE_ID_RE) === "[object RegExp]");
+assert(Object.prototype.toString.call(CLIENT_ID_RE) === "[object RegExp]");

-// --- validateNewSessionName / buildSessionUrl ---
+// --- Validators ---
 assert.strictEqual(validateNewSessionName("work"), true);
 assert.strictEqual(validateNewSessionName("agent_1"), true);
-for (const bad of ["", "-bad", "a:b", "x".repeat(49)]) {
+for (const bad of ["", "-bad", "a:b", "a.b", "bad name", "x".repeat(49)]) {
   assert.strictEqual(validateNewSessionName(bad), false, bad);
 }
-assert.strictEqual(buildSessionUrl("work"), "/?arg=work");
-assert.strictEqual(buildSessionUrl("a b"), "/?arg=a%20b");
+assert.strictEqual(validateWindowName("agent"), true);
+assert.strictEqual(validateWindowName("log.1_a-b"), true);
+for (const bad of ["", "-bad", "a:b", "bad name", "x".repeat(33)]) {
+  assert.strictEqual(validateWindowName(bad), false, bad);
+}
+
+// --- appendClientIdToWsUrl ---
+assert.strictEqual(
+  appendClientIdToWsUrl("ws://127.0.0.1:7681/ws", "cl_0123456789abcdef"),
+  "ws://127.0.0.1:7681/ws?clws_client=cl_0123456789abcdef"
+);
+assert.strictEqual(
+  appendClientIdToWsUrl("ws://127.0.0.1:7681/ws?arg=foo", "cl_0123456789abcdef"),
+  "ws://127.0.0.1:7681/ws?arg=foo&clws_client=cl_0123456789abcdef"
+);
+assert.strictEqual(
+  appendClientIdToWsUrl("ws://127.0.0.1:7681/ws?clws_client=old", "cl_0123456789abcdef"),
+  "ws://127.0.0.1:7681/ws?clws_client=cl_0123456789abcdef"
+);
+assert.strictEqual(
+  appendClientIdToWsUrl("ws://127.0.0.1:7681/other", "cl_0123456789abcdef"),
+  "ws://127.0.0.1:7681/other"
+);
+
+// --- normalizeTreePayload: happy, filtering, XSS sanitization, malformed/oversize ---
+assert.strictEqual(normalizeTreePayload(null), null);
+assert.strictEqual(normalizeTreePayload({}), null);
+assert.strictEqual(normalizeTreePayload({ sessions: "nope" }), null);
+const validTree = normalizeTreePayload({
+  active_session: "cando",
+  active_window: "@5",
+  active_pane: "%5",
+  sessions: [
+    { id: "$1", name: "bad name", attached: true, windows: [] },
+    {
+      id: "$5",
+      name: "cando",
+      attached: true,
+      windows: [
+        {
+          id: "@5",
+          index: 0,
+          name: "<script>alert(1)</script>",
+          active: true,
+          panes: [
+            { id: "%5", index: 0, cmd: "<script>agy</script>", active: true, mode: true },
+            { id: "%6", index: 1, cmd: "bash", active: false, mode: false },
+          ],
+        },
+        { id: "badwin", index: 1, name: "dropme", active: false, panes: [] },
+      ],
+    },
+  ],
+});
+assert(validTree);
+assert.strictEqual(validTree.active_session, "cando");
+assert.strictEqual(validTree.sessions.length, 1);
+assert.strictEqual(validTree.sessions[0].windows.length, 1);
+assert.strictEqual(validTree.sessions[0].windows[0].name, "<script>alert(1)</script>");
+assert.strictEqual(validTree.sessions[0].windows[0].panes[0].cmd, "scriptagyscript");
+assert.strictEqual(validTree.sessions[0].windows[0].panes[0].mode, true);
+assert.strictEqual(validTree.sessions[0].windows[0].panes.length, 2);
+
+// Oversize payload (> 128 KiB) rejected
+assert.strictEqual(normalizeTreePayload({
+  sessions: Array.from({ length: 4000 }, (_, i) => ({ id: "$" + i, name: "s" + i, windows: [] })),
+}), null);

 // --- fake DOM ---
-function makeClassList() {
+function makeClassList(owner) {
   const set = new Set();
+  const sync = () => { owner.className = Array.from(set).join(" "); };
   return {
-    add: (c) => set.add(c), remove: (c) => set.delete(c),
-    contains: (c) => set.has(c), toggle: (c) => (set.has(c) ? set.delete(c) : set.add(c)),
+    add: (c) => { set.add(c); sync(); },
+    remove: (c) => { set.delete(c); sync(); },
+    contains: (c) => set.has(c),
+    toggle: (c) => { if (set.has(c)) set.delete(c); else set.add(c); sync(); },
   };
 }
 function makeEl(tag) {
@@ -1832,140 +1886,208 @@ function makeEl(tag) {
     addEventListener(type, fn) { (this._listeners[type] = this._listeners[type] || []).push(fn); },
     dispatch(type, ev) { (this._listeners[type] || []).forEach((fn) => fn(ev || {})); },
   };
-  el.classList = makeClassList();
+  el.classList = makeClassList(el);
   return el;
 }
+function walkAll(root, pred, out = []) {
+  if (!root) return out;
+  if (pred(root)) out.push(root);
+  for (const child of root.children || []) walkAll(child, pred, out);
+  return out;
+}
 function makeDoc() {
   const body = makeEl("body");
   const head = makeEl("head");
   const doc = {
-    body, head, documentElement: makeEl("html"), title: "", _listeners: {},
+    body, head, documentElement: makeEl("html"), title: "", readyState: "complete",
+    visibilityState: "visible", _listeners: {},
     createElement: (t) => makeEl(t),
     createTextNode: (t) => ({ nodeType: 3, textContent: t }),
     getElementById(id) {
-      const walk = (el) => {
-        if (el.id === id) return el;
-        for (const child of el.children) {
-          const hit = walk(child);
-          if (hit) return hit;
-        }
-        return null;
-      };
-      return walk(body) || walk(head);
+      return walkAll(body, (e) => e.id === id)[0] || walkAll(head, (e) => e.id === id)[0] || null;
     },
     addEventListener(type, fn) { (this._listeners[type] = this._listeners[type] || []).push(fn); },
-    dispatch(type, ev) { (this._listeners[type] || []).forEach((fn) => fn(ev)); },
+    dispatch(type, ev) { (this._listeners[type] || []).forEach((fn) => fn(ev || {})); },
   };
   return doc;
 }
 function makeTerm() {
-  let osc2 = null;
   const pastes = [];
   let fits = 0;
   let focuses = 0;
   return {
-    parser: { registerOscHandler: (code, fn) => { if (code === 2) osc2 = fn; } },
-    fit: () => fits++, paste: (t) => pastes.push(t), focus: () => focuses++,
-    _osc2: () => osc2, _pastes: pastes, _fits: () => fits,
+    fit: () => fits++,
+    paste: (t) => pastes.push(t),
+    focus: () => focuses++,
+    _pastes: pastes,
+    _fits: () => fits,
+    _focuses: () => focuses,
   };
 }
-function makeWin(term, mobile) {
-  return {
+function makeStorage() {
+  const map = {};
+  return { getItem: (k) => (k in map ? map[k] : null), setItem: (k, v) => { map[k] = v; } };
+}
+
+async function runDom() {
+  const fetchCalls = [];
+  let nextTree = {
+    active_session: "cando",
+    active_window: "@5",
+    active_pane: "%6",
+    sessions: [
+      {
+        id: "$5",
+        name: "cando",
+        attached: true,
+        windows: [
+          {
+            id: "@5",
+            index: 0,
+            name: "<script>main</script>",
+            active: true,
+            panes: [
+              { id: "%5", index: 0, cmd: "agy", active: false, mode: true },
+              { id: "%6", index: 1, cmd: "bash", active: true, mode: false },
+            ],
+          },
+          {
+            id: "@7",
+            index: 1,
+            name: "logs",
+            active: false,
+            panes: [{ id: "%7", index: 0, cmd: "tail", active: true, mode: false }],
+          },
+        ],
+      },
+    ],
+  };
+  let failNextFetch = false;
+  const fakeFetch = async (url, init) => {
+    fetchCalls.push({ url, method: (init && init.method) || "GET", body: init && init.body ? JSON.parse(init.body) : null });
+    if (failNextFetch) {
+      failNextFetch = false;
+      return { ok: false, status: 500, json: async () => ({ error: "boom" }) };
+    }
+    return { ok: true, status: 200, json: async () => nextTree };
+  };
+
+  const doc = makeDoc();
+  const term = makeTerm();
+  const win = {
     term,
-    matchMedia: (q) => ({ matches: !!mobile, media: q, addEventListener() {} }),
+    fetch: fakeFetch,
+    matchMedia: (q) => ({ matches: false, media: q, addEventListener() {} }),
     location: {
       assigned: [],
       assign(u) { this.assigned.push(u); },
       reload() { this.reloaded = true; },
     },
+    addEventListener() {},
   };
-}
-function makeStorage() {
-  const map = {};
-  return { getItem: (k) => (k in map ? map[k] : null), setItem: (k, v) => { map[k] = v; } };
-}
+  const storage = makeStorage();
+  const nav = { clipboard: { readText: () => Promise.resolve("hello-clip") } };
+  const c = installSidebarLayer({
+    document: doc,
+    window: win,
+    navigator: nav,
+    localStorage: storage,
+    fetch: fakeFetch,
+    clientId: "cl_0123456789abcdef",
+  });
+  assert(c);
+
+  await new Promise((r) => setImmediate(r));
+  assert.strictEqual(c.status.textContent, "Only one session");
+  assert.strictEqual(doc.title, "cando \u00b7 <script>main</script> \u2014 Web Shell");
+
+  const winBtns = walkAll(c.list, (e) => e.getAttribute("data-window-id") === "@5");
+  assert(winBtns.length >= 1, "window button @5 must exist");
+  const paneBtns = walkAll(c.list, (e) => e.getAttribute("data-pane-id"));
+  assert.strictEqual(paneBtns.length, 2, "multi-pane window must render 2 pane rows");
+  const modeBadges = walkAll(c.list, (e) => e.textContent === "[mode]");
+  assert.strictEqual(modeBadges.length, 1, "[mode] warning badge must render");
+
+  fetchCalls.length = 0;
+  const win7 = walkAll(c.list, (e) => e.getAttribute("data-window-id") === "@7")[0];
+  win7.dispatch("click", { preventDefault() {} });
+  await new Promise((r) => setImmediate(r));
+  assert.strictEqual(win.location.assigned.length, 0, "must never reload page on switch");
+  assert.strictEqual(fetchCalls[0].url, "/api/tmux/switch");
+  assert.strictEqual(fetchCalls[0].method, "POST");
+  assert.strictEqual(fetchCalls[0].body.session, "cando");
+  assert.strictEqual(fetchCalls[0].body.window_id, "@7");
+  assert(term._focuses() >= 1);
+
+  fetchCalls.length = 0;
+  const pane5 = walkAll(c.list, (e) => e.getAttribute("data-pane-id") === "%5")[0];
+  pane5.dispatch("click", { preventDefault() {} });
+  await new Promise((r) => setImmediate(r));
+  assert.strictEqual(fetchCalls[0].url, "/api/tmux/switch");
+  assert.strictEqual(fetchCalls[0].body.pane_id, "%5");

-// --- desktop: 4-state UI, collapse, paste, form, OSC 2 handler, CSS contract ---
-const doc = makeDoc();
-const term = makeTerm();
-const win = makeWin(term, false);
-const storage = makeStorage();
-const nav = { clipboard: { readText: () => ({ then: (ok) => ok("hello") }) } };
-const c = installSidebarLayer({ document: doc, window: win, navigator: nav, localStorage: storage });
-assert(c);
-// Loading
-assert.strictEqual(c.status.textContent, "Connecting to tmux...");
-// Error / Disconnected
-c.setFailed(true);
-assert.strictEqual(c.status.textContent, "Disconnected");
-assert(doc.getElementById("web-shell-sidebar-reconnect"), "reconnect button missing");
-c.setFailed(false);
-// Empty / single hint
-c.applySessions({ active: "web", sessions: [{ n: "web", w: 1, t: 1, c: "bash" }] });
-assert.strictEqual(c.status.textContent, "Only one session");
-// Success
-c.applySessions({ active: "web", sessions: [{ n: "web", w: 2, t: 1, c: "bash" }, { n: "work", w: 1, t: 0, c: "nvim" }] });
-const rows = c.list.children;
-assert.strictEqual(rows.length, 2);
-assert.strictEqual(rows[0].getAttribute("aria-current"), "page");
-assert.strictEqual(rows[1].getAttribute("aria-current"), null);
-assert.strictEqual(rows[1].href, "/?arg=work");
-// XSS stays text
-c.applySessions({ active: "web", sessions: [{ n: "web", w: 1, c: "scriptalert1script" }] });
-const meta = c.list.children[0].children[1];
-assert.strictEqual(meta.children.length, 0);
-assert.strictEqual(meta.textContent, "1 window | scriptalert1script");
-// Collapse / expand with fit + persisted state
-const container = makeEl("div");
-container.id = "terminal-container";
-doc.body.appendChild(container);
-c.toggleCollapse();
-assert.strictEqual(storage.getItem("web-shell-sidebar-collapsed"), "1");
-assert.strictEqual(container.style.marginLeft, "0px");
-assert(term._fits() > 0);
-c.toggleCollapse();
-assert.strictEqual(storage.getItem("web-shell-sidebar-collapsed"), "0");
-assert.strictEqual(container.style.marginLeft, "260px");
-assert.strictEqual(container.style.width, "calc(100% - 260px)");
-// Paste button
-doc.getElementById("web-shell-sidebar-paste").dispatch("click");
-assert.deepStrictEqual(term._pastes, ["hello"]);
-// New session form validation
-const input = c.input;
-const form = doc.getElementById("web-shell-new-session-form");
-let prevented = 0;
-input.value = "bad name";
-form.dispatch("submit", { preventDefault: () => prevented++ });
-assert.strictEqual(prevented, 1);
-assert.strictEqual(input.getAttribute("aria-invalid"), "true");
-input.value = "worksess";
-form.dispatch("submit", { preventDefault: () => prevented++ });
-assert.deepStrictEqual(win.location.assigned, ["/?arg=worksess"]);
-// OSC 2 handler: ours consumed, normal titles untouched
-const osc2 = term._osc2();
-assert.strictEqual(typeof osc2, "function");
-assert.strictEqual(osc2("normal title"), false);
-assert.strictEqual(osc2(titleOf({ a: "work", s: [{ n: "work", w: 1 }] })), true);
-assert.strictEqual(doc.title, "work \u2014 Web Shell");
-// CSS contract: DESIGN.md tokens plus responsive/reduced-motion rules
-const css = doc.getElementById("web-shell-sidebar-style").textContent;
-for (const token of ["#0B0E14", "#141A23", "#1B2430", "#263141", "#E6EBF2", "#8C99AB", "#5EEAD4", "260px", "min(85vw,300px)", "rgba(4,7,12,0.72)", "prefers-reduced-motion", "border-left:2px solid #5EEAD4", "min-height:44px", "min-height:40px"]) {
-  assert(css.includes(token), "missing CSS token: " + token);
+  fetchCalls.length = 0;
+  const newWinBtn = walkAll(c.list, (e) => e.getAttribute("aria-label") === "New window in cando")[0];
+  assert(newWinBtn, "new window + button missing");
+  newWinBtn.dispatch("click", { preventDefault() {}, stopPropagation() {} });
+  await new Promise((r) => setImmediate(r));
+  assert.strictEqual(fetchCalls[0].url, "/api/tmux/new-window");
+  assert.strictEqual(fetchCalls[0].body.session, "cando");
+
+  const input = c.input;
+  const form = doc.getElementById("web-shell-new-session-form");
+  input.value = "bad name";
+  form.dispatch("submit", { preventDefault() {} });
+  assert.strictEqual(input.getAttribute("aria-invalid"), "true");
+  fetchCalls.length = 0;
+  input.value = "worksess";
+  form.dispatch("submit", { preventDefault() {} });
+  await new Promise((r) => setImmediate(r));
+  assert.strictEqual(win.location.assigned.length, 0);
+  assert.strictEqual(fetchCalls[0].url, "/api/tmux/new-session");
+  assert.strictEqual(fetchCalls[0].body.name, "worksess");
+  assert.strictEqual(input.value, "");
+
+  failNextFetch = true;
+  await c.refreshTree();
+  assert(doc.getElementById("web-shell-sidebar-retry"), "Retry button expected on API failure");
+
+  doc.getElementById("web-shell-sidebar-paste").dispatch("click");
+  await new Promise((r) => setImmediate(r));
+  assert.deepStrictEqual(term._pastes, ["hello-clip"]);
+
+  const container = makeEl("div");
+  container.id = "terminal-container";
+  doc.body.appendChild(container);
+  c.toggleCollapse();
+  assert.strictEqual(storage.getItem("web-shell-sidebar-collapsed"), "1");
+  assert.strictEqual(container.style.marginLeft, "0px");
+  assert(term._fits() > 0);
+  c.toggleCollapse();
+  assert.strictEqual(storage.getItem("web-shell-sidebar-collapsed"), "0");
+  assert.strictEqual(container.style.marginLeft, "260px");
+  assert.strictEqual(container.style.width, "calc(100% - 260px)");
+
+  const css = doc.getElementById("web-shell-sidebar-style").textContent;
+  for (const token of ["#0B0E14", "#141A23", "#1B2430", "#263141", "#E6EBF2", "#8C99AB", "#5EEAD4", "#04211D", "#34D399", "#FBBF24", "#F87171", "260px", "min(85vw,300px)", "rgba(4,7,12,0.72)", "prefers-reduced-motion", "border-left:2px solid #5EEAD4", "min-height:44px", "min-height:40px", "min-height:32px"]) {
+    assert(css.includes(token), "missing CSS token: " + token);
+  }
+
+  const doc2 = makeDoc();
+  const term2 = makeTerm();
+  const win2 = { term: term2, fetch: fakeFetch, matchMedia: (q) => ({ matches: true, media: q, addEventListener() {} }), addEventListener() {} };
+  const c2 = installSidebarLayer({ document: doc2, window: win2, navigator: nav, localStorage: makeStorage(), fetch: fakeFetch, clientId: "cl_0123456789abcdef" });
+  assert.strictEqual(c2.isDrawer, true);
+  assert(doc2.body.classList.contains("clws-drawer"));
+  doc2.getElementById("web-shell-sidebar-open").dispatch("click");
+  assert(c2.root.classList.contains("clws-open"));
+  assert(doc2.getElementById("web-shell-sidebar-backdrop").classList.contains("clws-open"));
+  doc2.dispatch("keydown", { key: "Escape" });
+  assert(!c2.root.classList.contains("clws-open"));
+  console.log("SIDEBAR_TREE_MATRIX_OK");
 }

-// --- mobile drawer: open, backdrop, Escape close ---
-const doc2 = makeDoc();
-const term2 = makeTerm();
-const win2 = makeWin(term2, true);
-const c2 = installSidebarLayer({ document: doc2, window: win2, navigator: nav, localStorage: makeStorage() });
-assert.strictEqual(c2.isDrawer, true);
-assert(doc2.body.classList.contains("clws-drawer"));
-doc2.getElementById("web-shell-sidebar-open").dispatch("click");
-assert(c2.root.classList.contains("clws-open"));
-assert(doc2.getElementById("web-shell-sidebar-backdrop").classList.contains("clws-open"));
-doc2.dispatch("keydown", { key: "Escape" });
-assert(!c2.root.classList.contains("clws-open"));
-console.log("SIDEBAR_MATRIX_OK");
+runDom().catch((err) => { console.error(err); process.exit(1); });
 """
     res = subprocess.run(
         [
@@ -1979,8 +2101,8 @@ console.log("SIDEBAR_MATRIX_OK");
         timeout=30,
         check=False,
     )
-    assert res.returncode == 0, res.stderr
-    assert "SIDEBAR_MATRIX_OK" in res.stdout
+    assert res.returncode == 0, f"stdout={res.stdout}\nstderr={res.stderr}"
+    assert "SIDEBAR_TREE_MATRIX_OK" in res.stdout


 def test_sidebar_toggle_changes_cache_key_and_omits_script(
@@ -2106,16 +2228,30 @@ function makeSocket() {
   };
 }

-function runCase(opts) {
+async function runCase(opts) {
   const doc = makeDoc({ readyState: "loading", body: null });
   const term = makeTerm();
-  let wins = 0;
+  let fetchCount = 0;
+  const fakeFetch = async () => {
+    fetchCount++;
+    return {
+      ok: true,
+      status: 200,
+      json: async () => ({
+        active_session: "web",
+        active_window: "@1",
+        active_pane: "%1",
+        sessions: [{ id: "$1", name: "web", attached: true, windows: [{ id: "@1", index: 0, name: "bash", active: true, panes: [{ id: "%1", index: 0, cmd: "bash", active: true, mode: false }] }] }],
+      }),
+    };
+  };
   const win = {
     document: doc,
     term: null,
     WebSocket: null,
+    fetch: fakeFetch,
     localStorage: makeStorage(),
-    navigator: { clipboard: { readText: () => ({ then: (ok) => ok("clip") }) }, platform: "Linux" },
+    navigator: { clipboard: { readText: () => Promise.resolve("clip") }, platform: "Linux" },
     matchMedia: (q) => {
       if (q === "(max-width: 859px)") return { matches: !!opts.mobile, media: q, addEventListener() {} };
       if (q === "(max-width: 520px)") return { matches: !!opts.mobile, media: q, addEventListener() {} };
@@ -2126,8 +2262,11 @@ function runCase(opts) {
     visualViewport: null,
     setTimeout,
     clearTimeout,
+    setInterval,
+    clearInterval,
     requestAnimationFrame: (cb) => cb(),
     screen: { wakeLock: null },
+    addEventListener() {},
     console,
     atob: (s) => Buffer.from(s, "base64").toString("binary"),
   };
@@ -2151,10 +2290,13 @@ function runCase(opts) {
     navigator: win.navigator,
     localStorage: win.localStorage,
     WebSocket: win.WebSocket,
+    fetch: fakeFetch,
     screen: win.screen,
     console,
     setTimeout,
     clearTimeout,
+    setInterval,
+    clearInterval,
     requestAnimationFrame: win.requestAnimationFrame,
     atob: win.atob,
     Buffer,
@@ -2187,13 +2329,13 @@ function runCase(opts) {
   assert.strictEqual(sandbox.window.WebSocket.CLOSING, 2);
   assert.strictEqual(sandbox.window.WebSocket.CLOSED, 3);

-  // 0-arg, 1-arg, and 2-arg construction arity preserved.
+  // 0-arg, 1-arg, and 2-arg construction arity preserved + /ws gets clws_client tag.
   const ws0 = new sandbox.window.WebSocket();
   assert.strictEqual(ws0.url, undefined);
   const ws1 = new sandbox.window.WebSocket("ws://127.0.0.1:7681/ws");
-  assert.strictEqual(ws1.url, "ws://127.0.0.1:7681/ws");
+  assert(/^ws:\/\/127\.0\.0\.1:7681\/ws\?clws_client=cl_[0-9a-f]{16,32}$/.test(ws1.url), ws1.url);
   const ws2 = new sandbox.window.WebSocket("ws://127.0.0.1:7681/ws", ["tty"]);
-  assert.strictEqual(ws2.url, "ws://127.0.0.1:7681/ws");
+  assert(/^ws:\/\/127\.0\.0\.1:7681\/ws\?clws_client=cl_[0-9a-f]{16,32}$/.test(ws2.url), ws2.url);

   // Mount DOM after head-load.
   doc.body = makeEl("body");
@@ -2231,12 +2373,11 @@ function runCase(opts) {
     assert.strictEqual(termContainer.style.marginLeft, "0px");
   }

-  // Publish term and let poll attach.
+  // Publish term and let the controller apply layout + fit.
   sandbox.window.term = term;
   win.term = term;
-  // Manually tick the OSC poll by re-running the attach on the exposed controller when present.
-  if (sandbox.window.__webShellSidebarController && typeof sandbox.window.__webShellSidebarController.attachOscHandler === "function") {
-    sandbox.window.__webShellSidebarController.attachOscHandler();
+  if (sandbox.window.__webShellSidebarController && typeof sandbox.window.__webShellSidebarController.applyLayout === "function") {
+    sandbox.window.__webShellSidebarController.applyLayout(false);
   }

   if (!opts.mobile) {
@@ -2262,21 +2403,18 @@ function runCase(opts) {
     assert(style.textContent.includes("right:12px"));
   }

+  // WS open refreshes tree automatically.
+  const before = fetchCount;
+  ws2.dispatch("open", {});
+  await new Promise((r) => setImmediate(r));
+  assert(fetchCount > before, "WS open must refresh tree");
+
   // Close event drives disconnected state automatically.
   ws2.dispatch("close", {});
   const status = doc.getElementById("web-shell-sidebar-status");
   assert.strictEqual(status.textContent, "Disconnected");
   assert(doc.getElementById("web-shell-sidebar-reconnect"), "reconnect button expected");

-  // Valid OSC 0 binary frame recovers the sidebar.
-  const payload = Buffer.from(JSON.stringify({ a: "web", s: [{ n: "web", w: 2, t: 1, c: "bash" }] }), "utf8").toString("base64");
-  const frame = Buffer.concat([Buffer.from([0x30]), Buffer.from("\x1b]0;__CLWS_SESSIONS_V1__:" + payload + "\x07", "utf8")]);
-  ws2.dispatch("message", { data: frame });
-  // If Blob path exists, also ensure ArrayBuffer works.
-  const ab = frame.buffer.slice(frame.byteOffset, frame.byteOffset + frame.byteLength);
-  ws2.dispatch("message", { data: ab });
-  assert.notStrictEqual(status.textContent, "Disconnected");
-
   // Re-executing sidebar script is a no-op.
   vm.runInContext(sidebarSrc, sandbox, { filename: "web-shell-sidebar.js" });
   assert.strictEqual(sandbox.window.__webShellSidebarInstalled, true);
@@ -2289,9 +2427,13 @@ function runCase(opts) {
   return { ok: true };
 }

-runCase({ mobile: false, width: 1280, height: 800 });
-runCase({ mobile: true, width: 390, height: 844 });
-console.log("SIDEBAR_HEAD_CHAIN_OK");
+Promise.all([
+  runCase({ mobile: false, width: 1280, height: 800 }),
+  runCase({ mobile: true, width: 390, height: 844 }),
+]).then(() => { console.log("SIDEBAR_HEAD_CHAIN_OK"); process.exit(0); }).catch((err) => {
+  console.error(err);
+  process.exit(1);
+});
 """
     res = subprocess.run(
         [
@@ -2335,10 +2477,10 @@ def test_tmux_attach_url_arg_validation() -> None:
         assert res.returncode == 2, (args, res.returncode, res.stderr)


-def test_tmux_attach_url_arg_routes_to_target_and_sessions_title(
+def test_tmux_attach_url_arg_routes_to_target_and_registers_client_tag(
     tmp_path: pathlib.Path,
 ) -> None:
-    """A url-arg session attaches the target (not the default) and the title serializer lists both."""
+    """Client tags register @clws_tty_<id> on default web; explicit session names still route for fallback."""
     env = _isolated_tmux_env(tmp_path)
     procs: list[subprocess.Popen[bytes]] = []
     masters: list[int] = []
@@ -2357,41 +2499,33 @@ def test_tmux_attach_url_arg_routes_to_target_and_sessions_title(
             timeout=10,
             check=False,
         )
+        tag = "cl_0123456789abcdef"
+        tag_proc, tag_master = _spawn_attach(env, "web", (tag,))
+        procs.append(tag_proc)
+        masters.append(tag_master)
+        time.sleep(1.2)
+        names_after_tag = _tmux(
+            env, "list-sessions", "-F", "#{session_name}"
+        ).stdout.split()
+        assert "web" in names_after_tag
+        assert tag not in names_after_tag, (
+            f"client tag leaked as session: {names_after_tag}"
+        )
+        tty_opt = _tmux(
+            env, "show-option", "-gqv", f"@clws_tty_{tag}"
+        ).stdout.strip()
+        assert re.fullmatch(r"/dev/pts/[0-9]+", tty_opt), repr(tty_opt)
+
         proc, master = _spawn_attach(env, "web", ("work",))
         procs.append(proc)
         masters.append(master)
-        time.sleep(1.5)
+        time.sleep(1.2)
         names = _tmux(env, "list-sessions", "-F", "#{session_name}").stdout.split()
         assert "web" in names and "work" in names, names
-        assert _tmux(env, "show-options", "-g", "-v", "mouse").stdout.strip() == "off"
-        assert (
-            _tmux(env, "show-options", "-t", "=web:", "-v", "mouse").stdout.strip()
-            == ""
-        )
         assert (
             _tmux(env, "show-options", "-t", "=work:", "-v", "mouse").stdout.strip()
             == "on"
         )
-
-        title_res = subprocess.run(
-            [BASH, str(LAUNCHER), "--tmux-sessions-title", "work"],
-            env=env,
-            capture_output=True,
-            text=True,
-            timeout=15,
-            check=False,
-        )
-        assert title_res.returncode == 0, title_res.stderr
-        assert title_res.stdout.startswith("__CLWS_SESSIONS_V1__:")
-        payload = json.loads(
-            base64.b64decode(title_res.stdout.strip().split(":", 1)[1])
-        )
-        assert payload["a"] == "work"
-        by_name = {item["n"]: item for item in payload["s"]}
-        assert {"web", "work"} <= set(by_name), by_name
-        assert by_name["work"]["w"] >= 1
-        for item in payload["s"]:
-            assert re.fullmatch(r"[A-Za-z0-9._+-]{0,24}", item["c"]), item
     finally:
         subprocess.run(
             ["tmux", "kill-server"],
@@ -2403,6 +2537,7 @@ def test_tmux_attach_url_arg_routes_to_target_and_sessions_title(
         _terminate(procs, masters)


+
 def test_tmux_tui_ergonomics_extended_keys_history_and_bash_enter(
     tmp_path: pathlib.Path,
 ) -> None:
@@ -2455,3 +2590,1004 @@ def test_tmux_tui_ergonomics_extended_keys_history_and_bash_enter(
             check=False,
         )
         _terminate(procs, masters)
+
+
+
+# ---------------------------------------------------------------------------
+# Task 491: Hook regression, stdlib loopback proxy, multi-tab in-place tree
+# ---------------------------------------------------------------------------
+
+PROXY_PY = REPO_ROOT / "scripts" / "web-shell-proxy.py"
+
+
+def _basic_auth(cred: str = "user:strongpass1") -> str:
+    """Build an HTTP Basic Authorization header from user:password."""
+    return "Basic " + base64.b64encode(cred.encode("utf-8")).decode("ascii")
+
+
+def _wait_for_tcp(port: int, timeout: float = 5.0) -> None:
+    """Poll until loopback TCP port accepts connections."""
+    deadline = time.monotonic() + timeout
+    while time.monotonic() < deadline:
+        try:
+            with socket.create_connection(("127.0.0.1", port), timeout=0.25):
+                return
+        except OSError:
+            time.sleep(0.05)
+    raise AssertionError(f"proxy port 127.0.0.1:{port} did not become ready")
+
+
+def _http_raw(
+    port: int,
+    method: str,
+    path: str,
+    headers: dict[str, str] | None = None,
+    body: bytes = b"",
+) -> tuple[int, dict[str, str], bytes]:
+    """Send one raw HTTP/1.1 request over loopback and return (status, lower-headers, body)."""
+    req_lines = [f"{method} {path} HTTP/1.1", f"Host: 127.0.0.1:{port}"]
+    hdrs = dict(headers or {})
+    if body and "Content-Length" not in hdrs:
+        hdrs["Content-Length"] = str(len(body))
+    hdrs.setdefault("Connection", "close")
+    for k, v in hdrs.items():
+        req_lines.append(f"{k}: {v}")
+    raw = ("\r\n".join(req_lines) + "\r\n\r\n").encode("iso-8859-1") + body
+    with socket.create_connection(("127.0.0.1", port), timeout=5) as sock:
+        sock.sendall(raw)
+        chunks: list[bytes] = []
+        while True:
+            data = sock.recv(65536)
+            if not data:
+                break
+            chunks.append(data)
+    data = b"".join(chunks)
+    head, rest = data.split(b"\r\n\r\n", 1)
+    lines = head.decode("iso-8859-1").split("\r\n")
+    status = int(lines[0].split()[1])
+    resp_headers: dict[str, str] = {}
+    for line in lines[1:]:
+        if ":" in line:
+            k, v = line.split(":", 1)
+            resp_headers[k.strip().lower()] = v.strip()
+    return status, resp_headers, rest
+
+
+def _start_fake_upstream_ws_http() -> (
+    tuple[int, threading.Event, threading.Thread, list[str]]
+):
+    """Start a minimal loopback HTTP + raw WebSocket echo upstream server."""
+    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
+    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
+    srv.bind(("127.0.0.1", 0))
+    srv.listen(8)
+    srv.settimeout(0.25)
+    port = srv.getsockname()[1]
+    stop = threading.Event()
+    captured_requests: list[str] = []
+
+    def serve() -> None:
+        try:
+            while not stop.is_set():
+                try:
+                    conn, _addr = srv.accept()
+                except socket.timeout:
+                    continue
+                threading.Thread(target=_handle, args=(conn,), daemon=True).start()
+        finally:
+            srv.close()
+
+    def _handle(conn: socket.socket) -> None:
+        with conn:
+            conn.settimeout(3.0)
+            buf = b""
+            while b"\r\n\r\n" not in buf:
+                chunk = conn.recv(4096)
+                if not chunk:
+                    return
+                buf += chunk
+            head, rest = buf.split(b"\r\n\r\n", 1)
+            text = head.decode("iso-8859-1")
+            req_line = text.split("\r\n", 1)[0]
+            captured_requests.append(req_line)
+            if "upgrade: websocket" in text.lower():
+                conn.sendall(
+                    b"HTTP/1.1 101 Switching Protocols\r\n"
+                    b"Upgrade: websocket\r\n"
+                    b"Connection: Upgrade\r\n\r\n"
+                )
+                if rest:
+                    conn.sendall(rest)
+                while True:
+                    try:
+                        chunk = conn.recv(4096)
+                    except OSError:
+                        break
+                    if not chunk:
+                        break
+                    conn.sendall(chunk)
+            else:
+                body = b"upstream-ok"
+                conn.sendall(
+                    b"HTTP/1.1 200 OK\r\n"
+                    b"Content-Type: text/plain\r\n"
+                    + f"Content-Length: {len(body)}\r\n".encode("ascii")
+                    + b"Connection: close\r\n\r\n"
+                    + body
+                )
+
+    t = threading.Thread(target=serve, daemon=True)
+    t.start()
+    return port, stop, t, captured_requests
+
+
+def test_creating_detached_session_and_window_never_triggers_no_current_client(
+    tmp_path: pathlib.Path,
+) -> None:
+    """Global bare refresh-client -S hooks must be absent so detached creates never enter view mode."""
+    env = _isolated_tmux_env(tmp_path)
+    procs: list[subprocess.Popen[bytes]] = []
+    masters: list[int] = []
+    try:
+        # Pre-seed stale global hooks on the isolated server to prove self-healing on attach.
+        _tmux(env, "new-session", "-d", "-s", "seed")
+        _tmux(env, "set-hook", "-g", "session-created", "refresh-client -S")
+        _tmux(env, "set-hook", "-g", "window-linked", "refresh-client -S")
+        attach, master = _spawn_attach(env, "web")
+        procs.append(attach)
+        masters.append(master)
+        time.sleep(1.2)
+        hooks_out = _tmux(env, "show-hooks", "-g").stdout
+        assert "refresh-client -S" not in hooks_out, hooks_out
+        _tmux(env, "new-session", "-d", "-s", "cando")
+        _tmux(env, "new-window", "-d", "-t", "=cando:")
+        time.sleep(0.6)
+        mode = _tmux(
+            env, "display-message", "-p", "-t", "=cando:0.0", "#{pane_in_mode}"
+        ).stdout.strip()
+        assert mode == "0", f"pane unexpectedly entered mode={mode}"
+        pane_text = _tmux(env, "capture-pane", "-p", "-t", "=cando:0.0").stdout
+        assert "no current client" not in pane_text, pane_text
+    finally:
+        subprocess.run(
+            ["tmux", "kill-server"],
+            env=env,
+            capture_output=True,
+            timeout=10,
+            check=False,
+        )
+        _terminate(procs, masters)
+
+
+
+def test_proxy_auth_origin_csrf_and_input_validation(
+    tmp_path: pathlib.Path,
+) -> None:
+    """Proxy enforces Basic auth, Origin/CSRF, Content-Type, bounds, validation, and WS tunnel."""
+    assert PROXY_PY.is_file(), "scripts/web-shell-proxy.py missing"
+    env = _isolated_tmux_env(tmp_path)
+    cred = "user:strongpass1"
+    env["WEB_SHELL_CREDENTIAL"] = cred
+    proxy_port = _free_loopback_port()
+    upstream_port, stop_ev, upstream_thread, captured_requests = (
+        _start_fake_upstream_ws_http()
+    )
+    proxy_proc: subprocess.Popen[str] | None = None
+    try:
+        _tmux(env, "new-session", "-d", "-s", "web")
+        proxy_proc = subprocess.Popen(
+            [
+                "python3",
+                str(PROXY_PY),
+                "--host",
+                "127.0.0.1",
+                "--port",
+                str(proxy_port),
+                "--check-origin",
+                "1",
+                "--no-child",
+                "--upstream-port",
+                str(upstream_port),
+            ],
+            env=env,
+            stdout=subprocess.PIPE,
+            stderr=subprocess.PIPE,
+            text=True,
+        )
+        _wait_for_tcp(proxy_port)
+        auth = _basic_auth(cred)
+        origin = f"http://127.0.0.1:{proxy_port}"
+
+        for path in ("/", "/api/tmux/tree"):
+            code, hdrs, _ = _http_raw(proxy_port, "GET", path)
+            assert code == 401, (path, code)
+            assert "www-authenticate" in hdrs
+            assert hdrs.get("cache-control") == "no-store"
+
+        code, _, _ = _http_raw(
+            proxy_port,
+            "GET",
+            "/api/tmux/tree",
+            headers={"Authorization": _basic_auth("user:wrongpassword")},
+        )
+        assert code == 401
+
+        code, _, body = _http_raw(
+            proxy_port, "GET", "/", headers={"Authorization": auth}
+        )
+        assert code == 200 and body == b"upstream-ok"
+
+        code, hdrs, body = _http_raw(
+            proxy_port, "GET", "/api/tmux/tree", headers={"Authorization": auth}
+        )
+        assert code == 200
+        assert hdrs.get("cache-control") == "no-store"
+        tree = json.loads(body.decode("utf-8"))
+        assert any(s["name"] == "web" for s in tree["sessions"])
+
+        code, _, _ = _http_raw(
+            proxy_port,
+            "POST",
+            "/api/tmux/switch",
+            headers={
+                "Authorization": auth,
+                "Content-Type": "application/json",
+                "Origin": "https://evil.example",
+            },
+            body=json.dumps({"session": "web"}).encode("utf-8"),
+        )
+        assert code == 403
+
+        code, _, _ = _http_raw(
+            proxy_port,
+            "POST",
+            "/api/tmux/switch",
+            headers={"Authorization": auth, "Content-Type": "application/json"},
+            body=json.dumps({"session": "web"}).encode("utf-8"),
+        )
+        assert code == 403
+
+        code, _, _ = _http_raw(
+            proxy_port,
+            "POST",
+            "/api/tmux/switch",
+            headers={
+                "Authorization": auth,
+                "Content-Type": "text/plain",
+                "Origin": origin,
+            },
+            body=b'{"session":"web"}',
+        )
+        assert code == 415
+
+        code, _, _ = _http_raw(
+            proxy_port,
+            "POST",
+            "/api/tmux/switch",
+            headers={
+                "Authorization": auth,
+                "Content-Type": "application/json",
+                "Origin": origin,
+            },
+            body=b"{" + b" " * 8200 + b"}",
+        )
+        assert code == 413
+
+        bad_payloads = [
+            ("/api/tmux/switch", {"session": "-bad"}, 400),
+            ("/api/tmux/switch", {"session": "web", "window_id": "bad"}, 400),
+            ("/api/tmux/switch", {"session": "web", "pane_id": ";id"}, 400),
+            ("/api/tmux/new-session", {"name": "a:b"}, 400),
+            ("/api/tmux/switch", {"session": "nonexistent_sess"}, 404),
+        ]
+        for path, payload, expected in bad_payloads:
+            code, _, _ = _http_raw(
+                proxy_port,
+                "POST",
+                path,
+                headers={
+                    "Authorization": auth,
+                    "Content-Type": "application/json",
+                    "Origin": origin,
+                },
+                body=json.dumps(payload).encode("utf-8"),
+            )
+            assert code == expected, (path, payload, code)
+
+        code, _, _ = _http_raw(
+            proxy_port,
+            "GET",
+            "/ws?clws_client=cl_0123456789abcdef",
+            headers={
+                "Authorization": auth,
+                "Upgrade": "websocket",
+                "Connection": "Upgrade",
+                "Origin": "https://evil.example",
+                "Sec-WebSocket-Key": base64.b64encode(b"0123456789abcdef").decode(),
+                "Sec-WebSocket-Version": "13",
+            },
+        )
+        assert code == 403
+
+        with socket.create_connection(("127.0.0.1", proxy_port), timeout=5) as sock:
+            req = (
+                "GET /ws?arg=evil&clws_client=cl_0123456789abcdef HTTP/1.1\r\n"
+                f"Host: 127.0.0.1:{proxy_port}\r\n"
+                f"Authorization: {auth}\r\n"
+                "Upgrade: websocket\r\n"
+                "Connection: Upgrade\r\n"
+                f"Origin: {origin}\r\n"
+                "Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==\r\n"
+                "Sec-WebSocket-Version: 13\r\n\r\n"
+            ).encode("ascii")
+            sock.sendall(req)
+            resp = b""
+            while b"\r\n\r\n" not in resp:
+                resp += sock.recv(4096)
+            assert resp.startswith(b"HTTP/1.1 101 ")
+            # Pre-seed @clws_tty tag to verify V4 cleanup when WS closes.
+            _tmux(
+                env,
+                "set-option",
+                "-g",
+                "@clws_tty_cl_0123456789abcdef",
+                "/dev/pts/99",
+            )
+            sock.sendall(b"ping-tunnel")
+            assert sock.recv(64) == b"ping-tunnel"
+
+        # T-M3: ?arg=evil stripped and only validated clws_client forwarded.
+        assert "GET /ws?arg=cl_0123456789abcdef HTTP/1.1" in captured_requests, (
+            captured_requests
+        )
+        assert not any("arg=evil" in line for line in captured_requests), (
+            captured_requests
+        )
+
+        # V4: @clws_tty_<client_id> is unset when the WS closes.
+        deadline = time.monotonic() + 2.0
+        tag_val = "stale"
+        while time.monotonic() < deadline:
+            tag_val = _tmux(
+                env, "show-option", "-gqv", "@clws_tty_cl_0123456789abcdef"
+            ).stdout.strip()
+            if not tag_val:
+                break
+            time.sleep(0.05)
+        assert tag_val == "", f"expected @clws_tty tag cleared on WS close, got {tag_val!r}"
+
+        # T-M2: >16 KiB header block -> 431.
+        code, _, _ = _http_raw(
+            proxy_port,
+            "GET",
+            "/api/tmux/tree",
+            headers={"Authorization": auth, "X-Pad": "a" * 17000},
+        )
+        assert code == 431, f"expected 431 on oversize headers, got {code}"
+
+        # T-M2: Sec-Fetch-Site same-origin succeeds without Origin; cross-site returns 403.
+        code, _, _ = _http_raw(
+            proxy_port,
+            "POST",
+            "/api/tmux/new-session",
+            headers={
+                "Authorization": auth,
+                "Content-Type": "application/json",
+                "Sec-Fetch-Site": "same-origin",
+            },
+            body=json.dumps({"name": "secfetch_ok"}).encode("utf-8"),
+        )
+        assert code == 200, f"expected 200 on Sec-Fetch-Site: same-origin, got {code}"
+        code, _, _ = _http_raw(
+            proxy_port,
+            "POST",
+            "/api/tmux/new-session",
+            headers={
+                "Authorization": auth,
+                "Content-Type": "application/json",
+                "Sec-Fetch-Site": "cross-site",
+            },
+            body=json.dumps({"name": "secfetch_bad"}).encode("utf-8"),
+        )
+        assert code == 403, f"expected 403 on Sec-Fetch-Site: cross-site, got {code}"
+
+        # T-M3 (V5): duplicate Origin header -> 400.
+        raw_dup_origin = (
+            "POST /api/tmux/switch HTTP/1.1\r\n"
+            f"Host: 127.0.0.1:{proxy_port}\r\n"
+            f"Authorization: {auth}\r\n"
+            "Content-Type: application/json\r\n"
+            "Origin: https://evil.example\r\n"
+            f"Origin: {origin}\r\n"
+            "Content-Length: 17\r\n"
+            "Connection: close\r\n\r\n"
+            '{"session":"web"}'
+        ).encode("iso-8859-1")
+        with socket.create_connection(("127.0.0.1", proxy_port), timeout=5) as s_dup:
+            s_dup.sendall(raw_dup_origin)
+            raw_resp = s_dup.recv(4096)
+        assert int(raw_resp.split(b"\r\n", 1)[0].split()[1]) == 400, raw_resp
+
+        # T-M3 (V5): lone LF inside header value -> 400.
+        raw_lone_lf = (
+            "GET /api/tmux/tree HTTP/1.1\r\n"
+            f"Host: 127.0.0.1:{proxy_port}\r\n"
+            f"Authorization: {auth}\r\n"
+            "X-Bad: a\nb\r\n"
+            "Connection: close\r\n\r\n"
+        ).encode("iso-8859-1")
+        with socket.create_connection(("127.0.0.1", proxy_port), timeout=5) as s_lf:
+            s_lf.sendall(raw_lone_lf)
+            raw_resp = s_lf.recv(4096)
+        assert int(raw_resp.split(b"\r\n", 1)[0].split()[1]) == 400, raw_resp
+
+        # T-M3 (V5): truncated JSON body (Content-Length 500, 17 bytes sent) -> 400.
+        raw_trunc = (
+            "POST /api/tmux/switch HTTP/1.1\r\n"
+            f"Host: 127.0.0.1:{proxy_port}\r\n"
+            f"Authorization: {auth}\r\n"
+            "Content-Type: application/json\r\n"
+            f"Origin: {origin}\r\n"
+            "Content-Length: 500\r\n"
+            "Connection: close\r\n\r\n"
+            '{"session":"web"}'
+        ).encode("iso-8859-1")
+        with socket.create_connection(("127.0.0.1", proxy_port), timeout=5) as s_tr:
+            s_tr.sendall(raw_trunc)
+            s_tr.shutdown(socket.SHUT_WR)
+            raw_resp = s_tr.recv(4096)
+        assert int(raw_resp.split(b"\r\n", 1)[0].split()[1]) == 400, raw_resp
+    finally:
+        stop_ev.set()
+        if proxy_proc and proxy_proc.poll() is None:
+            proxy_proc.terminate()
+            proxy_proc.wait(timeout=5)
+        upstream_thread.join(timeout=2)
+        subprocess.run(
+            ["tmux", "kill-server"],
+            env=env,
+            capture_output=True,
+            timeout=10,
+            check=False,
+        )
+
+
+def test_proxy_sigterm_reaps_internal_ttyd_without_killing_tmux(
+    tmp_path: pathlib.Path,
+) -> None:
+    """SIGTERM on the proxy exits 0, reaps its child process, and keeps tmux sessions alive."""
+    assert PROXY_PY.is_file(), "scripts/web-shell-proxy.py missing"
+    env = _isolated_tmux_env(tmp_path)
+    env["WEB_SHELL_CREDENTIAL"] = "user:strongpass1"
+    proxy_port = _free_loopback_port()
+    pid_file = tmp_path / "child.pid"
+    child_script = tmp_path / "fake_child.py"
+    child_script.write_text(
+        "import os, pathlib, socket, sys, time\n"
+        "port = int(sys.argv[1])\n"
+        "pathlib.Path(sys.argv[2]).write_text(str(os.getpid()), encoding='utf-8')\n"
+        "s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)\n"
+        "s.bind(('127.0.0.1', port)); s.listen(4)\n"
+        "try:\n"
+        "    while True: time.sleep(0.5)\n"
+        "finally:\n"
+        "    s.close()\n",
+        encoding="utf-8",
+    )
+    proxy_proc: subprocess.Popen[str] | None = None
+    try:
+        _tmux(env, "new-session", "-d", "-s", "keepalive")
+        proxy_proc = subprocess.Popen(
+            [
+                "python3",
+                str(PROXY_PY),
+                "--host",
+                "127.0.0.1",
+                "--port",
+                str(proxy_port),
+                "--check-origin",
+                "1",
+                "--",
+                "python3",
+                str(child_script),
+                "__PROXY_INTERNAL_PORT__",
+                str(pid_file),
+            ],
+            env=env,
+            stdout=subprocess.PIPE,
+            stderr=subprocess.PIPE,
+            text=True,
+        )
+        _wait_for_tcp(proxy_port)
+        child_pid = int(pid_file.read_text(encoding="utf-8").strip())
+        proxy_proc.terminate()
+        rc = proxy_proc.wait(timeout=5)
+        assert rc == 0, f"expected clean exit 0 on SIGTERM, got {rc}"
+        for _ in range(20):
+            try:
+                os.kill(child_pid, 0)
+            except ProcessLookupError:
+                break
+            time.sleep(0.1)
+        else:
+            pytest.fail(f"internal child {child_pid} survived proxy SIGTERM")
+        sessions = _tmux(env, "list-sessions", "-F", "#{session_name}").stdout.split()
+        assert "keepalive" in sessions
+    finally:
+        if proxy_proc and proxy_proc.poll() is None:
+            proxy_proc.kill()
+            proxy_proc.wait(timeout=5)
+        subprocess.run(
+            ["tmux", "kill-server"],
+            env=env,
+            capture_output=True,
+            timeout=10,
+            check=False,
+        )
+
+
+def test_proxy_multitab_inplace_switch_new_session_and_new_window(
+    tmp_path: pathlib.Path,
+) -> None:
+    """In-place new-session, new-window, and pane switch in Tab A leave Tab B on web."""
+    assert PROXY_PY.is_file(), "scripts/web-shell-proxy.py missing"
+    env = _isolated_tmux_env(tmp_path)
+    cred = "user:strongpass1"
+    env["WEB_SHELL_CREDENTIAL"] = cred
+    proxy_port = _free_loopback_port()
+    procs: list[subprocess.Popen[bytes]] = []
+    masters: list[int] = []
+    proxy_proc: subprocess.Popen[str] | None = None
+    try:
+        tab_a = "cl_1111111111111111"
+        tab_b = "cl_2222222222222222"
+        pa, ma = _spawn_attach(env, "web", (tab_a,))
+        pb, mb = _spawn_attach(env, "web", (tab_b,))
+        procs.extend([pa, pb])
+        masters.extend([ma, mb])
+        time.sleep(1.5)
+        tty_a = _tmux(env, "show-option", "-gqv", f"@clws_tty_{tab_a}").stdout.strip()
+        tty_b = _tmux(env, "show-option", "-gqv", f"@clws_tty_{tab_b}").stdout.strip()
+        assert tty_a and tty_b and tty_a != tty_b, (tty_a, tty_b)
+
+        proxy_proc = subprocess.Popen(
+            [
+                "python3",
+                str(PROXY_PY),
+                "--host",
+                "127.0.0.1",
+                "--port",
+                str(proxy_port),
+                "--check-origin",
+                "1",
+                "--no-child",
+            ],
+            env=env,
+            stdout=subprocess.PIPE,
+            stderr=subprocess.PIPE,
+            text=True,
+        )
+        _wait_for_tcp(proxy_port)
+        hdrs = {
+            "Authorization": _basic_auth(cred),
+            "Content-Type": "application/json",
+            "Origin": f"http://127.0.0.1:{proxy_port}",
+        }
+
+        def post(path: str, payload: dict[str, object]) -> dict[str, object]:
+            code, _, body = _http_raw(
+                proxy_port,
+                "POST",
+                path,
+                headers=hdrs,
+                body=json.dumps(payload).encode("utf-8"),
+            )
+            assert code == 200, (path, code, body)
+            return json.loads(body.decode("utf-8"))
+
+        t1 = post("/api/tmux/new-session", {"name": "cando", "client_id": tab_a})
+        assert t1["active_session"] == "cando"
+        assert (
+            _tmux(
+                env, "display-message", "-p", "-t", tty_a, "#{session_name}"
+            ).stdout.strip()
+            == "cando"
+        )
+        assert (
+            _tmux(
+                env, "display-message", "-p", "-t", tty_b, "#{session_name}"
+            ).stdout.strip()
+            == "web"
+        )
+
+        t2 = post(
+            "/api/tmux/new-window",
+            {"session": "cando", "name": "agent", "client_id": tab_a},
+        )
+        assert t2["active_session"] == "cando"
+        cando_obj = next(s for s in t2["sessions"] if s["name"] == "cando")
+        assert len(cando_obj["windows"]) == 2
+        agent_win = next(w for w in cando_obj["windows"] if w["name"] == "agent")
+        assert (
+            _tmux(
+                env, "display-message", "-p", "-t", tty_b, "#{session_name}"
+            ).stdout.strip()
+            == "web"
+        )
+
+        _tmux(env, "split-window", "-t", "=cando:agent")
+        code, _, body = _http_raw(
+            proxy_port,
+            "GET",
+            f"/api/tmux/tree?client_id={tab_a}",
+            headers={"Authorization": _basic_auth(cred)},
+        )
+        assert code == 200
+        tree = json.loads(body.decode("utf-8"))
+        cando_obj2 = next(s for s in tree["sessions"] if s["name"] == "cando")
+        agent_win2 = next(w for w in cando_obj2["windows"] if w["name"] == "agent")
+        assert len(agent_win2["panes"]) == 2
+        pane0 = agent_win2["panes"][0]["id"]
+
+        t3 = post(
+            "/api/tmux/switch",
+            {
+                "session": "cando",
+                "window_id": agent_win["id"],
+                "pane_id": pane0,
+                "client_id": tab_a,
+            },
+        )
+        assert t3["active_pane"] == pane0
+        assert (
+            _tmux(
+                env, "display-message", "-p", "-t", tty_b, "#{session_name}"
+            ).stdout.strip()
+            == "web"
+        )
+    finally:
+        if proxy_proc and proxy_proc.poll() is None:
+            proxy_proc.terminate()
+            proxy_proc.wait(timeout=5)
+        subprocess.run(
+            ["tmux", "kill-server"],
+            env=env,
+            capture_output=True,
+            timeout=10,
+            check=False,
+        )
+        _terminate(procs, masters)
+
+
+def test_proxy_startup_failure_reaps_internal_child(tmp_path: pathlib.Path) -> None:
+    """V1: Bind failure on the public port must terminate and reap the internal child."""
+    env = _isolated_tmux_env(tmp_path)
+    env["WEB_SHELL_CREDENTIAL"] = "user:strongpass1"
+    busy_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
+    busy_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
+    busy_sock.bind(("127.0.0.1", 0))
+    busy_sock.listen(1)
+    busy_port = busy_sock.getsockname()[1]
+    pid_file = tmp_path / "orphan.pid"
+    child_script = tmp_path / "fake_child.py"
+    child_script.write_text(
+        "import os, pathlib, socket, sys, time\n"
+        "port = int(sys.argv[1])\n"
+        "pathlib.Path(sys.argv[2]).write_text(str(os.getpid()), encoding='utf-8')\n"
+        "s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)\n"
+        "s.bind(('127.0.0.1', port)); s.listen(4)\n"
+        "try:\n"
+        "    while True: time.sleep(0.5)\n"
+        "finally:\n"
+        "    s.close()\n",
+        encoding="utf-8",
+    )
+    try:
+        res = subprocess.run(
+            [
+                "python3",
+                str(PROXY_PY),
+                "--host",
+                "127.0.0.1",
+                "--port",
+                str(busy_port),
+                "--check-origin",
+                "1",
+                "--",
+                "python3",
+                str(child_script),
+                "__PROXY_INTERNAL_PORT__",
+                str(pid_file),
+            ],
+            env=env,
+            capture_output=True,
+            text=True,
+            timeout=10,
+            check=False,
+        )
+        assert res.returncode != 0, "expected non-zero exit when public port is busy"
+        child_pid = int(pid_file.read_text(encoding="utf-8").strip())
+        deadline = time.monotonic() + 3.0
+        while time.monotonic() < deadline:
+            try:
+                os.kill(child_pid, 0)
+            except ProcessLookupError:
+                break
+            time.sleep(0.05)
+        else:
+            pytest.fail(f"internal child {child_pid} survived startup bind failure")
+    finally:
+        busy_sock.close()
+
+
+def test_proxy_pane_only_switch_inactive_window_and_client_isolation_409(
+    tmp_path: pathlib.Path,
+) -> None:
+    """V2 + V3: pane-only switch selects owning inactive window; explicit unknown/stale client_id returns 409."""
+    env = _isolated_tmux_env(tmp_path)
+    cred = "user:strongpass1"
+    env["WEB_SHELL_CREDENTIAL"] = cred
+    proxy_port = _free_loopback_port()
+    procs: list[subprocess.Popen[bytes]] = []
+    masters: list[int] = []
+    proxy_proc: subprocess.Popen[str] | None = None
+    try:
+        tab_a = "cl_aaaaaaaaaaaaaaaa"
+        tab_b = "cl_bbbbbbbbbbbbbbbb"
+        pa, ma = _spawn_attach(env, "web", (tab_a,))
+        pb, mb = _spawn_attach(env, "web", (tab_b,))
+        procs.extend([pa, pb])
+        masters.extend([ma, mb])
+        time.sleep(1.5)
+        tty_a = _tmux(env, "show-option", "-gqv", f"@clws_tty_{tab_a}").stdout.strip()
+        tty_b = _tmux(env, "show-option", "-gqv", f"@clws_tty_{tab_b}").stdout.strip()
+        assert tty_a and tty_b and tty_a != tty_b, (tty_a, tty_b)
+
+        proxy_proc = subprocess.Popen(
+            [
+                "python3",
+                str(PROXY_PY),
+                "--host",
+                "127.0.0.1",
+                "--port",
+                str(proxy_port),
+                "--check-origin",
+                "1",
+                "--no-child",
+            ],
+            env=env,
+            stdout=subprocess.PIPE,
+            stderr=subprocess.PIPE,
+            text=True,
+        )
+        _wait_for_tcp(proxy_port)
+        hdrs = {
+            "Authorization": _basic_auth(cred),
+            "Content-Type": "application/json",
+            "Origin": f"http://127.0.0.1:{proxy_port}",
+        }
+
+        # Missing client_id with 2 live clients -> 409.
+        code, _, _ = _http_raw(
+            proxy_port,
+            "POST",
+            "/api/tmux/switch",
+            headers=hdrs,
+            body=json.dumps({"session": "web"}).encode("utf-8"),
+        )
+        assert code == 409, code
+
+        # Malformed client_id -> 400.
+        code, _, _ = _http_raw(
+            proxy_port,
+            "POST",
+            "/api/tmux/switch",
+            headers=hdrs,
+            body=json.dumps({"session": "web", "client_id": "bad!"}).encode("utf-8"),
+        )
+        assert code == 400, code
+
+        # Create session cando with w0 (split) and w1 (active), switch Tab A to cando:w1.
+        _tmux(env, "new-session", "-d", "-s", "cando", "-n", "w0")
+        w0_id = _tmux(
+            env, "list-windows", "-t", "=cando:", "-F", "#{window_id}"
+        ).stdout.strip()
+        _tmux(env, "split-window", "-t", w0_id)
+        panes_w0 = _tmux(
+            env, "list-panes", "-t", w0_id, "-F", "#{pane_id}"
+        ).stdout.split()
+        assert len(panes_w0) == 2
+        pane_in_w0 = panes_w0[0]
+        w1_id = _tmux(
+            env, "new-window", "-P", "-F", "#{window_id}", "-t", "=cando:", "-n", "w1"
+        ).stdout.strip()
+        _tmux(env, "switch-client", "-c", tty_a, "-t", "=cando")
+        _tmux(env, "select-window", "-t", w1_id)
+
+        # V2: pane_id ONLY (no window_id) switches to inactive w0 and selects pane_in_w0.
+        code, _, body = _http_raw(
+            proxy_port,
+            "POST",
+            "/api/tmux/switch",
+            headers=hdrs,
+            body=json.dumps(
+                {"session": "cando", "pane_id": pane_in_w0, "client_id": tab_a}
+            ).encode("utf-8"),
+        )
+        assert code == 200, (code, body)
+        tree = json.loads(body.decode("utf-8"))
+        assert tree["active_window"] == w0_id, tree
+        assert tree["active_pane"] == pane_in_w0, tree
+        assert (
+            _tmux(
+                env, "display-message", "-p", "-t", tty_a, "#{window_id}|#{pane_id}"
+            ).stdout.strip()
+            == f"{w0_id}|{pane_in_w0}"
+        )
+        assert (
+            _tmux(
+                env, "display-message", "-p", "-t", tty_b, "#{session_name}"
+            ).stdout.strip()
+            == "web"
+        )
+
+        # V3: terminate Tab A so ONLY Tab B remains; explicit unknown/stale tags MUST return 409.
+        _terminate([pa], [ma])
+        time.sleep(0.5)
+        for bad_tag in ("cl_deadbeefdeadbeef", tab_a):
+            code, _, _ = _http_raw(
+                proxy_port,
+                "POST",
+                "/api/tmux/switch",
+                headers=hdrs,
+                body=json.dumps({"session": "cando", "client_id": bad_tag}).encode(
+                    "utf-8"
+                ),
+            )
+            assert code == 409, f"expected 409 for {bad_tag}, got {code}"
+            assert (
+                _tmux(
+                    env, "display-message", "-p", "-t", tty_b, "#{session_name}"
+                ).stdout.strip()
+                == "web"
+            )
+    finally:
+        if proxy_proc and proxy_proc.poll() is None:
+            proxy_proc.terminate()
+            proxy_proc.wait(timeout=5)
+        subprocess.run(
+            ["tmux", "kill-server"],
+            env=env,
+            capture_output=True,
+            timeout=10,
+            check=False,
+        )
+        _terminate(procs, masters)
+
+
+def test_proxy_concurrent_api_requests_preserve_tab_isolation(
+    tmp_path: pathlib.Path,
+) -> None:
+    """T-M4: Concurrent new-session/tree/switch requests succeed cleanly without hijacking tabs."""
+    env = _isolated_tmux_env(tmp_path)
+    cred = "user:strongpass1"
+    env["WEB_SHELL_CREDENTIAL"] = cred
+    proxy_port = _free_loopback_port()
+    procs: list[subprocess.Popen[bytes]] = []
+    masters: list[int] = []
+    proxy_proc: subprocess.Popen[str] | None = None
+    try:
+        tab_a = "cl_1234567890abcdef"
+        tab_b = "cl_fedcba0987654321"
+        pa, ma = _spawn_attach(env, "web", (tab_a,))
+        pb, mb = _spawn_attach(env, "web", (tab_b,))
+        procs.extend([pa, pb])
+        masters.extend([ma, mb])
+        time.sleep(1.5)
+        tty_a = _tmux(env, "show-option", "-gqv", f"@clws_tty_{tab_a}").stdout.strip()
+        tty_b = _tmux(env, "show-option", "-gqv", f"@clws_tty_{tab_b}").stdout.strip()
+        assert tty_a and tty_b and tty_a != tty_b, (tty_a, tty_b)
+
+        proxy_proc = subprocess.Popen(
+            [
+                "python3",
+                str(PROXY_PY),
+                "--host",
+                "127.0.0.1",
+                "--port",
+                str(proxy_port),
+                "--check-origin",
+                "1",
+                "--no-child",
+            ],
+            env=env,
+            stdout=subprocess.PIPE,
+            stderr=subprocess.PIPE,
+            text=True,
+        )
+        _wait_for_tcp(proxy_port)
+        hdrs = {
+            "Authorization": _basic_auth(cred),
+            "Content-Type": "application/json",
+            "Origin": f"http://127.0.0.1:{proxy_port}",
+        }
+        barrier = threading.Barrier(4)
+        results: list[tuple[str, int]] = []
+        lock = threading.Lock()
+
+        def worker(label: str, method: str, path: str, body: bytes = b"") -> None:
+            barrier.wait(timeout=10)
+            req_hdrs = (
+                hdrs if method == "POST" else {"Authorization": _basic_auth(cred)}
+            )
+            code, _, _ = _http_raw(
+                proxy_port, method, path, headers=req_hdrs, body=body
+            )
+            with lock:
+                results.append((label, code))
+
+        threads = [
+            threading.Thread(
+                target=worker,
+                args=(
+                    "new1",
+                    "POST",
+                    "/api/tmux/new-session",
+                    json.dumps({"name": "racesess", "client_id": tab_a}).encode(),
+                ),
+            ),
+            threading.Thread(
+                target=worker,
+                args=(
+                    "new2",
+                    "POST",
+                    "/api/tmux/new-session",
+                    json.dumps({"name": "racesess", "client_id": tab_a}).encode(),
+                ),
+            ),
+            threading.Thread(
+                target=worker,
+                args=("tree_b", "GET", f"/api/tmux/tree?client_id={tab_b}"),
+            ),
+            threading.Thread(
+                target=worker,
+                args=(
+                    "switch_b",
+                    "POST",
+                    "/api/tmux/switch",
+                    json.dumps({"session": "web", "client_id": tab_b}).encode(),
+                ),
+            ),
+        ]
+        for t in threads:
+            t.start()
+        for t in threads:
+            t.join(timeout=15)
+
+        assert len(results) == 4, results
+        assert all(code == 200 for _, code in results), results
+        assert (
+            _tmux(
+                env, "display-message", "-p", "-t", tty_a, "#{session_name}"
+            ).stdout.strip()
+            == "racesess"
+        )
+        assert (
+            _tmux(
+                env, "display-message", "-p", "-t", tty_b, "#{session_name}"
+            ).stdout.strip()
+            == "web"
+        )
+    finally:
+        if proxy_proc and proxy_proc.poll() is None:
+            proxy_proc.terminate()
+            proxy_proc.wait(timeout=5)
+        subprocess.run(
+            ["tmux", "kill-server"],
+            env=env,
+            capture_output=True,
+            timeout=10,
+            check=False,
+        )
+        _terminate(procs, masters)
+
```
<!-- END_GIT_DIFF -->

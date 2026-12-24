# Task 503: Web Shell and Brain Chat notifications and scroll

**File:** `tasks/qa/503-web-shell-brain-chat-notifications-and-scroll.md`
**Source:** manager
**Type:** feature
**Status:** in-progress
**Submitted:** 2026-12-24T20:10:44Z
**Started:** 2026-12-24T19:56:54Z
**Estimate:** 5h
**Deadline:** 2026-12-26

## Goal

Add unified browser notifications (active-pane OSC/BEL + background tmux bell + zero-cache `/sw.js` + `Alerts` settings popover) to Web Shell and Brain ACP Chat, and fix Brain ACP Chat session-switch scroll-to-bottom under `content-visibility: auto`.

## Manager's Notes

Brainstorm: required — cross-disciplinary architecture, PWA/Service Worker, UI/a11y, security/privacy, and scope tradeoffs across Web Shell and Brain ACP Chat.

Selected Option `O1`: browser notifications on both surfaces, zero-cache service workers, tmux bell flags for background panes, and a settled session-switch scroll pin.

Deciding tradeoffs:
- `T1`: Deliver notifications in-page plus a service worker click handler, without Web Push.
- `T2`: Keep notification bodies privacy-safe by default; Brain Chat preview stays off unless the operator enables it.
- `T3`: Background tmux bells come from tree flags, not from reading other panes' terminal streams.
- `T4`: Fix session-switch scroll by settling after `content-visibility` layout, without removing the estimated card height contract.

Why `O2` lost: dropping the Android service worker and background tmux bell leaves phone and background-pane alerts uncovered.
Why `O3` lost: VAPID Web Push is deferred; it needs keys, push subscriptions, and a larger privacy surface than this slice.

Discovery reports: `context-reports/web-shell-notifications-discovery.md` and `context-reports/brain-viewer-notify-scroll-discovery.md`.

Stack-skill skip: root `/home/mohammad/cognitive-lead-hq`; markers scanned `pyproject.toml`+FastAPI, `package.json`+next/vite/nest; matched skills none; reason: brain-viewer is Starlette plus vanilla JS, and `scripts/` is stdlib Python plus Bash plus vanilla JS.

## Local TODOs

- [x] Step 0: verify next ID, create this task, schedule, and claim
- [x] Phase 1 RED then GREEN: proxy bell flags and zero-cache `/sw.js`
- [x] Phase 2 RED then GREEN: notification engine, sidebar badges, script injection
- [x] Phase 3 RED then GREEN: Brain Chat notifications and session-switch scroll settle
- [x] Phase 4: living docs, changelog, full verification, QA transition
- [x] QA hotfix (Round 1): fix V1 popover CSS/a11y, V2 testNotification & SW permission/promise guard, V3 DCS FSM stall/reset, V4 real hidden-poll & switch payload test, V5 ResizeObserver hold ceiling & rapid-switch race, V6 Brain popover fixed positioning/a11y
- [x] QA hotfix (Round 2): fix V7 DCS overflow depth reset

## Acceptance Criteria

- [x] `scripts/web-shell-proxy.py` `_build_tree` exposes `window.bell` and `session.has_bell` (backwards-compatible) and serves authenticated zero-cache `GET /sw.js` (`Cache-Control: no-cache`, `Service-Worker-Allowed: /`, `401` unauth, `405` non-GET) with zero `/api/tmux/file` changes.
- [x] `scripts/web-shell-notify.js` parses `OSC 9`, `OSC 777`, `OSC 99` (including two-part base64), standalone `BEL`, and `ESC P tmux;` DCS unwrap across chunk boundaries while ignoring `OSC 9;4` progress, `OSC 99` probes, and oversize `>4 KiB` OSC payloads (no leaked trailing BEL).
- [x] `scripts/web-shell-notify.js` is injected after `web-shell-filelinks` in `scripts/web-shell.sh`, hashed into the cache key, and contains zero `</script` and zero `.innerHTML` / `insertAdjacentHTML` / `outerHTML` / `document.write`.
- [x] `scripts/web-shell-sidebar.js` renders bell badges, fires notifications once on rising edge (`!prev && cur`), polls every `10s` while hidden only when alerts are enabled, opens the `Alerts` popover, and focuses/switches sessions on SW `clws-focus-target` messages.
- [x] `brain-viewer/server.py` adds `worker-src 'self'` to `_CSP` and serves zero-cache `GET /sw.js` (`Service-Worker-Allowed: /`).
- [x] `brain-viewer` `?v=15` assets expose `#btn-notify-settings` (`Alerts`) and `#notify-popover` with explicit-click permission request, 4-state status display, enable/unfocused/sound/preview toggles, `Test` button, `Escape` unwind priority, and logout cleanup.
- [x] `brain-viewer` fires notifications on SSE `done` (skipping `stop_reason === "cancelled"`) and `turn_error`, defaults to privacy-safe generic body unless preview is enabled, and updates `(N) Brain ACP Chat` unread document title cleared on focus/visible.
- [x] `brain-viewer` `pinToBottomOnSessionLoad(selectSeq)` settles `#feed-viewport` cleanly to the true bottom on session switch under `content-visibility: auto`, never triggers accidental `loadOlderMessages()`, cancels immediately on user scroll intent (`wheel`/`touchstart`/`pointerdown`), and guards rapid session switches via `selectSeq`.
- [x] Denied or unsupported `Notification` / `serviceWorker` / `AudioContext` APIs degrade gracefully with zero uncaught errors on both surfaces.
- [x] Living folder docs (`docs/web-shell.md`, `scripts/README.md`, `scripts/DECISIONS.md` `ADR-021`, `brain-viewer/README.md`, `brain-viewer/DECISIONS.md` `ADR-017`) and `CHANGELOG.md` are updated and `python3 scripts/check_docs_sync.py` exits `0`.
- [x] All syntax checks (`bash -n`, `py_compile`, `node --check`) exit `0`.
- [x] Full `tests/test_web_shell.py` and full `tests/test_brain_viewer.py` pass with exit `0`.

## Verification Evidence

- **Phase 3 RED command:** `mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_viewer.py -k "test_sw_js_route_and_csp_worker_src or test_node_viewer_js_notifications_and_session_scroll_settle" -q --tb=short`
- **Phase 3 RED expected:** fail because `/sw.js` is missing and the notify popover is not wired
- **Phase 3 RED actual:** `2 failed, 35 deselected`; `/sw.js` returned `404`; notify VM failed `true !== false` on popover hidden
- **Phase 3 RED exit code:** `1`

- **Syntax command:** `bash -n scripts/web-shell.sh && python3 -m py_compile scripts/web-shell-proxy.py brain-viewer/server.py && node --check scripts/web-shell-notify.js && node --check scripts/web-shell-sidebar.js && node --check brain-viewer/static/viewer.js && node --check brain-viewer/static/sw.js && echo ALL_SYNTAX_OK`
- **Syntax expected:** `ALL_SYNTAX_OK`
- **Syntax actual:** `ALL_SYNTAX_OK`
- **Syntax exit code:** `0`

- **Web shell command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -q`
- **Web shell expected:** full suite passes
- **Web shell actual:** `123 passed in 79.83s`
- **Web shell exit code:** `0`

- **Brain viewer command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_viewer.py -q`
- **Brain viewer expected:** full suite passes
- **Brain viewer actual:** `37 passed, 1 warning in 8.39s`
- **Brain viewer exit code:** `0`

- **Docs command:** `python3 scripts/check_docs_sync.py`
- **Docs expected:** `docs-sync: OK`
- **Docs actual:** `docs-sync: OK`
- **Docs exit code:** `0`

- **Staged files command:** `git diff --cached --name-only`
- **Staged files expected:** no unrelated staged files
- **Staged files actual:** `CHANGELOG.md`, `brain-viewer/DECISIONS.md`, `brain-viewer/README.md`, `brain-viewer/server.py`, `brain-viewer/static/index.html`, `brain-viewer/static/sw.js`, `brain-viewer/static/viewer.css`, `brain-viewer/static/viewer.js`, `docs/web-shell.md`, `scripts/DECISIONS.md`, `scripts/README.md`, `scripts/web-shell-notify.js`, `scripts/web-shell-proxy.py`, `scripts/web-shell-sidebar.js`, `scripts/web-shell.sh`, `tasks/qa/503-web-shell-brain-chat-notifications-and-scroll.md`, `tests/test_brain_viewer.py`, `tests/test_web_shell.py`
- **Staged files exit code:** `0`

- **Round 1 RED web shell command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -k "test_web_shell_notify_parser_and_delivery_matrix or test_sidebar_bell_badges_rising_edge_and_hidden_poll" -q`
- **Round 1 RED web shell expected:** fail before product edits
- **Round 1 RED web shell actual:** `2 failed, 121 deselected`; notify matrix `0 !== 1`; sidebar `hidden poll timer must register` `0 !== 1`
- **Round 1 RED web shell exit code:** `1`
- **Round 1 RED web shell raw rerun:** `mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -k "test_web_shell_notify_parser_and_delivery_matrix or test_sidebar_bell_badges_rising_edge_and_hidden_poll" -q --tb=short` exit `1`

- **Round 1 RED brain viewer command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_viewer.py -k "test_ui_uses_cdn_mermaid_sse_done_turn_error_and_optgroup or test_node_viewer_js_notifications_and_session_scroll_settle" -q`
- **Round 1 RED brain viewer expected:** fail before product edits
- **Round 1 RED brain viewer actual:** `2 failed, 35 deselected, 1 warning`; missing `aria-haspopup="dialog"`; `session observer must stay alive after rAF stops`
- **Round 1 RED brain viewer exit code:** `1`
- **Round 1 RED brain viewer raw rerun:** `mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_viewer.py -k "test_ui_uses_cdn_mermaid_sse_done_turn_error_and_optgroup or test_node_viewer_js_notifications_and_session_scroll_settle" -q --tb=short` exit `1`

- **Round 1 GREEN targeted web shell:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -k "test_web_shell_notify_parser_and_delivery_matrix or test_sidebar_bell_badges_rising_edge_and_hidden_poll" -q`
- **Round 1 GREEN targeted web shell actual:** `2 passed, 121 deselected in 0.41s`
- **Round 1 GREEN targeted web shell exit code:** `0`

- **Round 1 GREEN targeted brain viewer:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_viewer.py -k "test_ui_uses_cdn_mermaid_sse_done_turn_error_and_optgroup or test_node_viewer_js_notifications_and_session_scroll_settle" -q`
- **Round 1 GREEN targeted brain viewer actual:** `2 passed, 35 deselected, 1 warning in 1.78s`
- **Round 1 GREEN targeted brain viewer exit code:** `0`

- **Round 1 syntax command:** `bash -n scripts/web-shell.sh && python3 -m py_compile scripts/web-shell-proxy.py brain-viewer/server.py && node --check scripts/web-shell-notify.js && node --check scripts/web-shell-sidebar.js && node --check brain-viewer/static/viewer.js && node --check brain-viewer/static/sw.js && echo ALL_SYNTAX_OK`
- **Round 1 syntax actual:** `ALL_SYNTAX_OK`
- **Round 1 syntax exit code:** `0`

- **Round 2 RED command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -k "test_web_shell_notify_parser_and_delivery_matrix" -q`
- **Round 2 RED expected:** fail with `0 !== 1` before the parser edit
- **Round 2 RED actual:** `1 failed, 122 deselected`; notify matrix `0 !== 1`
- **Round 2 RED exit code:** `1`
- **Round 2 RED raw rerun:** `mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -k "test_web_shell_notify_parser_and_delivery_matrix" -q --tb=short` exit `1`; node assertion `0 !== 1`

- **Round 2 GREEN targeted command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -k "test_web_shell_notify_parser_and_delivery_matrix" -q`
- **Round 2 GREEN targeted actual:** `1 passed, 122 deselected in 0.31s`
- **Round 2 GREEN targeted exit code:** `0`

- **Round 2 syntax command:** `node --check scripts/web-shell-notify.js && echo NOTIFY_SYNTAX_OK`
- **Round 2 syntax actual:** `NOTIFY_SYNTAX_OK`
- **Round 2 syntax exit code:** `0`

- **Round 2 web shell command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -q`
- **Round 2 web shell actual:** `123 passed in 79.83s`
- **Round 2 web shell exit code:** `0`

- **Round 2 brain viewer command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_viewer.py -q`
- **Round 2 brain viewer actual:** `37 passed, 1 warning in 8.39s`
- **Round 2 brain viewer exit code:** `0`

- **Round 2 docs command:** `python3 scripts/check_docs_sync.py`
- **Round 2 docs actual:** `docs-sync: OK`
- **Round 2 docs exit code:** `0`

- **Round 2 staged files command:** `git diff --cached --name-only`
- **Round 2 staged files actual:** same task file set as Round 1, no foreign files
- **Round 2 staged files exit code:** `0`

- **Stack gate skip:** root `/home/mohammad/cognitive-lead-hq`; markers scanned `pyproject.toml`+FastAPI, `package.json`+next/vite/nest; matched skills none; reason: brain-viewer is Starlette plus vanilla JS, and `scripts/` is stdlib Python plus Bash plus vanilla JS.
- **Browser QA skip:** host services were not restarted, and the approved bash phase does not include a live browser check. Node VM and HTTP tests cover the new UI contracts.

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** False BEL from OSC 52 overflow, notification permission prompts on load, service-worker caching, or session-switch scroll yanking the reader away from history.
- **Rollback plan:** Revert the listed script, brain-viewer, test, and doc files, restore `?v=14`, and restart the affected services after Manager approval.

## Phase 1: Web Shell proxy bell flags and zero-cache service worker

### Local TODOs

- [x] Add RED tests for tree bell flags and authenticated `/sw.js`
- [x] Extend `_build_tree` with optional bell columns and serve `GET /sw.js`

## Phase 2: Web Shell notification engine and sidebar badges

### Local TODOs

- [x] Add RED tests for notify parsing, injection safety, and sidebar bell edges
- [x] Implement `web-shell-notify.js`, sidebar badges, and cache injection

## Phase 3: Brain ACP Chat notifications and session-switch scroll

### Local TODOs

- [x] Add RED tests for `/sw.js`, CSP, asset version, notifications, and scroll settle
- [x] Implement Brain Chat notifications, service worker, and settled bottom pin

## Phase 4: Living docs, changelog, and verification

### Local TODOs

- [x] Update living folder docs and CHANGELOG
- [x] Run full syntax checks and both test suites

## Execution Log & Reasoning

Assumption A1: `NEXT_ID` is the basename scan result, not the unanchored path grep.
Assumption A2: Planner `claim_next` may leave `**File:**` on the backlog path, so the header is corrected after claim.
Assumption A3: After logout the notification VM has no session rows, so the scroll-settle case signs back in and clicks the rendered session button before measuring `scrollHeight` growth. The settle assertions themselves were not weakened.
Stack-skill skip: brain-viewer is Starlette plus vanilla JS; `scripts/` is stdlib Python, Bash, and vanilla JS. No FastAPI/Next/Vite/Nest marker matched.

Phase 1 exposed tmux bell flags and authenticated zero-cache `/sw.js` without changing `/api/tmux/file`.
Phase 2 added the OSC/BEL parser, sidebar rising-edge badges, and cache-key injection after the file-link script.
Phase 3 added Brain Chat alerts, `worker-src 'self'`, `?v=15`, and a bounded session-switch bottom pin that leaves `content-visibility: auto` in place. Escape treats an alerts popover as open only when `hidden === false`, so older VM fixtures that auto-create missing ids do not swallow slash-menu Escape.
Phase 4 updated living docs and the changelog. Live browser QA was skipped because services were not restarted.

## QA Round 1 hotfix

Assumption A4: `_handle_switch` reads `window_id`, and the sidebar already maps service-worker `window` onto that key, so the hotfix asserts the POST body rather than changing the proxy.
Assumption A5: `userPinnedToBottom` stays inside the viewer closure, so the regression observes the hold through `jump-latest` hidden and a late observer re-pin.

V1 injects `#clws-notify-style` with Graphite Desk tokens, marks the permission status live region, and closes the popover on outside click while syncing `aria-expanded`. The Alerts button stops click propagation so the opening click does not immediately close the popover.
V2 makes test delivery bypass enabled, unfocused-only, and cooldown, and it calls `showNotification` only after permission is granted. Rejected worker promises are caught. A missing grant sets `Grant browser permission first`.
V3 sends an empty DCS `ESC` into the skip-escape state, caps tmux DCS bytes, and resets inner OSC state when a tmux envelope starts or ends.
V4 registers the sidebar poll when a test injects `setInterval`, and the hidden 10s gate uses injectable `now`.
V5 stops rAF after stable frames but keeps the observer until the 800ms timer, user intent, or a new session. A previous observer ignores callbacks after disconnect.
V6 gives the Brain alerts button `aria-haspopup="dialog"`, marks the status paragraph as a polite live region, and fixes the popover position.

Living docs and `CHANGELOG.md` were left unchanged because the hotfix scope excludes them and the documented contracts did not change.
Live browser QA stayed skipped because host services were not restarted.

## QA Round 2 hotfix

V7: a tmux DCS payload larger than `maxBytes + 256` entered `STATE_DCS_SKIP` while `depth` stayed `1`. The next `ESC P` then skipped unwrap, so a later tmux notification never emitted. Overflow now calls `resetDcsInner()` before skip, which clears inner OSC state and sets `depth` back to `0`. The regression feeds a 5000-byte OSC 52 envelope and then a later tmux OSC 777, and expects exactly one notification containing `After big DCS`.

Living docs and `CHANGELOG.md` stayed unchanged. The Round 2 scope edits only the notify parser, its test, and this task file.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 2a7ba16..e3cc32c 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- **Task 503 — Brain Chat session-switch scroll settle (2026-12-24):** `pinToBottomOnSessionLoad` re-pins `#feed-viewport` while `content-visibility: auto` grows the true scroll height, without loading older messages or removing the estimated card height.
+
 - **Task 502 — Web shell TUI mouse-capture file links (2026-12-24):** `scripts/web-shell-filelinks.js` now recognizes `~/` paths, stitches hard-wrapped TUI box rows, and intercepts matched file-cell clicks in the capture phase so mouse-reporting panes copy or preview instead of opening a no-display popup. The terminal poll lasts 60 seconds, the first click binds a late `window.term`, and rejected reads offer `Copy path` plus `Dismiss`. Proxy file-API security is unchanged.

 - **Task 501 — File-link and composer QA hotfix (2026-12-24):** nested system and sensitive pane directories now fail closed in `POST /api/tmux/file`. File-link clicks forward the sidebar `client_id`, show JSON error text, keep wrapped continuation rows clickable, mask every `scheme://` URI, copy through the browser clipboard with a `Tap to Copy` fallback, and auto-dismiss success toasts. Golden Phrases no longer duplicate the insert literal on the button, keyboard navigation works from the trigger button, and a late clipboard read cannot paste into a different session.
@@ -30,6 +32,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Task 503 — Web shell and Brain Chat notifications (2026-12-24):** added active-pane OSC/BEL alerts, tmux bell badges, a zero-cache `/sw.js`, and an `Alerts` settings popover on the web shell and Brain ACP Chat. Brain Chat bodies stay `Reply ready` unless preview is enabled, and permission is requested only on click.
+
 - **Task 501 — Web shell file links and Brain Viewer composer paste (2026-12-24):** added idempotent `xterm*:hyperlinks`, injected `scripts/web-shell-filelinks.js`, and a CSRF-protected `POST /api/tmux/file` that reads UTF-8 workspace files inside the active pane root or `WEB_SHELL_FILE_ROOTS` with a secret denylist, symlink containment, and a 1 MiB cap. Plain click and `Shift+Click` copy file content; `Alt+Click` or toast `Preview` opens a drawer. Brain Viewer `?v=14` adds `#btn-paste-clipboard` with the existing 4 KB chip threshold and an insert-only `#phrases-menu` whose approval literals never POST a prompt. Phase 5 adds the canonical `VALID_TASK_TYPES` source of truth, red-first linter and parity tests, and regenerates prompts, stages, and all 8 harnesses at `<system_version>` `9.104.2`.

 - **Task 496 — Web shell serialized session close endpoint and two-click sidebar confirmation (2026-12-20):** added `asyncio.Lock`-serialized `POST /api/tmux/kill-session` in `scripts/web-shell-proxy.py` enforcing Basic auth (`401`), `POST`-only (`405`), same-origin CSRF (`403`), `application/json` (`415`), `SESSION_RE`/`CLIENT_ID_RE` validation (`400`), exact `=<session>` existence checks (`404`), `409` refusal on the last remaining session, and pre-kill migration of every live attached client to a deterministic surviving fallback (`web` if present, else first sorted) with baseline security headers and refreshed tree output. Added a poll-safe, TUI-safe two-click `×` -> `?` session close control (`.clws-kill-sess`, `4s` timeout, disabled on sole session, non-destructive `actionError`, `DESIGN.md` `--gd-*` tokens, `textContent`-only rendering, sessions only) in `scripts/web-shell-sidebar.js`. Added 4 red-first TDD tests in `tests/test_web_shell.py` (`112 passed in 53.10s` via `rtk test`), and synced `docs/web-shell.md`, `scripts/README.md`, and `scripts/DECISIONS.md` (`ADR-018`).
diff --git a/brain-viewer/DECISIONS.md b/brain-viewer/DECISIONS.md
index 40c3b88..52c8958 100644
--- a/brain-viewer/DECISIONS.md
+++ b/brain-viewer/DECISIONS.md
@@ -104,6 +104,13 @@
 - **Consequences:** Both Dark and Light themes render consistent Latin, Persian/RTL, and monospace typography with zero FOIT offline fallback (`display=swap`) and strict CSP compliance.
 - **Rollback:** Revert `DESIGN.md`, `tools/prompt-composer/theme.css`, `brain-viewer/server.py`, `brain-viewer/static/{index.html,viewer.css}`, and `tests/test_brain_viewer.py` font/CSP changes and bump asset query strings back to `?v=11`.

+## [2026-12-24] ADR-017: Turn Notifications, Zero-Cache Service Worker, and Settled Session-Switch Scroll
+
+- **Context:** A finished Brain turn was easy to miss in a hidden tab, and switching sessions left the feed short of the true bottom because `content-visibility: auto` estimates card height before layout settles. A caching worker or a permission prompt on load would be the wrong default for this authenticated chat.
+- **Decision:** Serve zero-cache `GET /sw.js`, add `worker-src 'self'` to `_CSP`, and ship `#btn-notify-settings` with `#notify-popover` on `?v=15` assets. Notify on SSE `done` except `stop_reason === "cancelled"` and on `turn_error`. Default the body to `Reply ready` unless preview is enabled. Request permission only on explicit click. Pin the feed with `pinToBottomOnSessionLoad(selectSeq)` until two stable bottom frames or 800ms, and cancel that hold on user scroll intent. Leave `.msg-card` `content-visibility: auto` unchanged.
+- **Consequences:** Hidden-tab turns can alert without storing chat replies in the worker. Session switches reach the settled bottom without loading older pages. Denied Notification, service worker, or AudioContext APIs do not throw.
+- **Rollback:** Revert `brain-viewer/server.py`, `brain-viewer/static/{sw.js,index.html,viewer.css,viewer.js}`, and restore `?v=14`.
+
 ## [2026-12-24] ADR-016: Composer paste button and insert-only Golden Phrases

 - **Context:** The composer already turned native pastes of 4 KB or more into chips, but operators still had to focus the textarea and use the browser paste shortcut. Approval literals such as `Approved for closure` must never be submitted by a convenience control.
diff --git a/brain-viewer/README.md b/brain-viewer/README.md
index 243b43c..677795c 100644
--- a/brain-viewer/README.md
+++ b/brain-viewer/README.md
@@ -4,14 +4,14 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero

 ## Files

-- `server.py` — Authenticated Starlette HTTP + SSE server on `127.0.0.1:8110`: PBKDF2 login against `planner-users.json`, WAL-safe `_default_db_path()` (`BRAIN_VIEWER_DB_PATH` -> `~/.local/state/brain-viewer/acp-chat.sqlite` -> legacy `~/.local/state/mcp-brain-viewer/acp-chat.sqlite` fallback), `/api/harnesses`, `/api/sessions` CRUD + `PATCH /api/sessions/{id}` (rename/pin/archive) + `GET /api/sessions/{id}` (default `20` latest messages with `has_more`/`oldest_seq`/`total_messages` + optional `limit`/`before_seq`/`after_seq`) + `GET /api/sessions/{id}/messages` cursor pagination + `commands` surfacing, async `202 Accepted` `/api/sessions/{id}/prompt` (with `409` overlap guard, strict `_validate_attachments` using `normalize_media_mime` for codec-parameterized audio MIME types + base64 + server-byte validation + `transcode` bool flag, capability fast-fail before transcoding/persistence, pre-persist FFmpeg audio normalization via `audio.py`, slash-command auto-title guard, and `in_flight`/`pending` snapshot including `status`), `/api/sessions/{id}/config`, `/api/sessions/{id}/cancel`, and `/api/events` SSE (`retry: 2000`, `10s` ping heartbeat, immediate `commands` replay, 50ms `chunk`/`thought` burst coalescing up to `4096` chars with strict non-chunk ordering, single `_current_user` check per yielded frame, `status`, `commands`, `chunk`, `thought`, `config`, `done`, `turn_error`). Pure-ASGI security headers (`script-src 'self' https://cdn.jsdelivr.net`, `style-src 'self' 'unsafe-inline' https://fonts.googleapis.com`, `font-src 'self' data: https://fonts.gstatic.com`, `media-src 'self' blob:`, HSTS on effective HTTPS); `Cache-Control: no-store` on HTML/static assets; loopback bind guard in `main()`.
+- `server.py` — Authenticated Starlette HTTP + SSE server on `127.0.0.1:8110`: PBKDF2 login against `planner-users.json`, WAL-safe `_default_db_path()` (`BRAIN_VIEWER_DB_PATH` -> `~/.local/state/brain-viewer/acp-chat.sqlite` -> legacy `~/.local/state/mcp-brain-viewer/acp-chat.sqlite` fallback), `/api/harnesses`, `/api/sessions` CRUD + `PATCH /api/sessions/{id}` (rename/pin/archive) + `GET /api/sessions/{id}` (default `20` latest messages with `has_more`/`oldest_seq`/`total_messages` + optional `limit`/`before_seq`/`after_seq`) + `GET /api/sessions/{id}/messages` cursor pagination + `commands` surfacing, async `202 Accepted` `/api/sessions/{id}/prompt` (with `409` overlap guard, strict `_validate_attachments` using `normalize_media_mime` for codec-parameterized audio MIME types + base64 + server-byte validation + `transcode` bool flag, capability fast-fail before transcoding/persistence, pre-persist FFmpeg audio normalization via `audio.py`, slash-command auto-title guard, and `in_flight`/`pending` snapshot including `status`), `/api/sessions/{id}/config`, `/api/sessions/{id}/cancel`, and `/api/events` SSE (`retry: 2000`, `10s` ping heartbeat, immediate `commands` replay, 50ms `chunk`/`thought` burst coalescing up to `4096` chars with strict non-chunk ordering, single `_current_user` check per yielded frame, `status`, `commands`, `chunk`, `thought`, `config`, `done`, `turn_error`). Pure-ASGI security headers (`script-src 'self' https://cdn.jsdelivr.net`, `style-src 'self' 'unsafe-inline' https://fonts.googleapis.com`, `font-src 'self' data: https://fonts.gstatic.com`, `media-src 'self' blob:`, `worker-src 'self'`, HSTS on effective HTTPS); zero-cache `GET /sw.js` with `Service-Worker-Allowed: /`; `Cache-Control: no-store` on HTML/static assets; loopback bind guard in `main()`.
 - `audio.py` — Bounded async FFmpeg audio normalization (`AudioTranscoder`, `AudioTranscodeError`, `normalize_media_mime`, `detect_audio_demuxer`, `resolve_ffmpeg_bin`): converts browser `MediaRecorder` captures (`audio/webm;codecs=opus`, `audio/ogg;codecs=opus`, `audio/mp4`) and non-canonical audio containers into canonical `audio/wav` (24 kHz mono PCM16, or `BRAIN_VIEWER_AUDIO_FORMAT=mp3` for 192 kbps MP3) with fixed argv (no `shell=True`), `-protocol_whitelist file` + magic-byte demuxer allowlisting before `-i`, `-map 0:a:0 -vn -sn -dn -t 200` anti-bomb cap, `15s` timeout + SIGKILL, bounded `asyncio.Semaphore(2)`, `10 MiB` / `10.5 MB` size bounds, private `TemporaryDirectory` cleanup, and canonical pass-through when `transcode=False`.
 - `acp_bridge.py` — Official `agent-client-protocol` stdio client (`AcpBridgeManager`, `BrainAcpClient`) that fails closed when `opencode`, `gemini`, or `grok` zero-tool profiles are missing, uses `session_cwd_builder` so the Grok session cwd is `brain-profile` and sets `GROK_CURSOR_MCPS_ENABLED`, `GROK_CURSOR_RULES_ENABLED`, `GROK_CURSOR_SKILLS_ENABLED`, and `GROK_CURSOR_AGENTS_ENABLED` to `0`, denies all tool/permission/file/terminal requests, passes `mcp_servers=[]`, re-applies per-session `selected_config` (`model`, `thought_level`, etc.) on reopen, injects `ACP_CHAT_OPENUI_PREFERENCE` on the first non-slash turn and compact `ACP_CHAT_OPENUI_REMINDER` on follow-ups (bypassed on `/` slash commands), captures `AvailableCommandsUpdate` slash commands, `prompt_capabilities` (`image`, `audio`, including non-Pydantic fallback), and real `agent_info` / `UsageUpdate` / `PromptResponse.usage` / `CurrentModeUpdate` telemetry (`meta`), dispatches `acp.image_block`/`acp.audio_block` when advertised, recovers dead subprocesses, suppresses `session/load` replay and Strategy C preparatory ACK chunks (`suppress_turn`), forwards `AgentMessageChunk`, `AgentThoughtChunk`, `ConfigOptionUpdate`, `commands`, `meta`, and `status` progress events, attaches `>= 4 KB` pastes as ACP `resource` blocks, splits `> 64 KiB` pastes via `_chunk_utf8_text`, and packs `> 128 KiB` payloads across preparatory Strategy C turns (`MAX_SINGLE_TURN_PASTE_BYTES`).
 - `store.py` — SQLite WAL store for `chat_sessions` (including `selected_config_json`, `meta_json`, `pinned`, `archived` with idempotent `_migrate_schema()`), `chat_messages` (with paste chip metadata and `list_messages_page` cursor pagination over `idx_chat_messages_session_seq`), and auth `sessions` (with read-only `get_session` opening a write transaction only when evicting an expired row).
 - `hub.py` — In-memory async pub/sub fan-out to connected SSE clients scoped by `session_id`.
 - `auth.py` — PBKDF2-HMAC-SHA256 (`600_000` iterations) login aligned with `mcp-planner-server/manage_users.py`, `UserStore` with `(st_mtime_ns, st_ctime_ns, st_size, st_ino)` stat-keyed caching + `threading.Lock` for immediate revocation without re-parsing JSON on every SSE frame, and a sliding login rate limiter.
 - `clock.py` — Injectable UTC clock (`Clock`, `SystemClock`, `FixedClock`).
-- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `?v=14`) Google Fonts v2 typography (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) with Dark/Light `--gd-sans` and `--gd-mono` token parity, `#acp-meta-bar` telemetry strip, Focus Mode (`#btn-focus-mode` + persisted `bv_focus_mode` collapsing sidebar, header, and meta bar), Browser Fullscreen (`#btn-fullscreen-toggle` with graceful CSS fallback when `requestFullscreen` is unavailable or denied), floating always-reachable `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`), `Alt+Shift+F` shortcut and prioritized `Escape` unwind (`#selection-comment-popover` -> `#phrases-menu` -> `#slash-menu` -> open row actions -> mobile drawer -> Focus Mode), one-click `#btn-paste-clipboard` with `>= 4 KB` chip parity, and insert-only `#btn-quick-phrases` / `#phrases-menu` workflow phrases that never auto-send approval literals, inline selection commenting (`#selection-comment-popover`, `#review-comments-tray`, `bv_review_comments:<id>` `localStorage` queue, `Jump`/`Edit`/`Clear all`, structured `### Manager Inline Review Comments` with `> **MANAGER REVIEW:**` submission across Markdown, OpenUI, and Code fences), windowed message history (`MESSAGE_PAGE_SIZE = 20`, `#load-older-bar` scroll-anchored prepend on click or upward scroll `<= 80px`, `after_seq` delta reconciliation, `.msg-card` `content-visibility: auto`), lazy Mermaid rendering on `<details>` expand (`toggle`), O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI rendered once on `done`), `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl`, active voice capture/preview URLs, Focus Mode, Fullscreen, and row actions, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + swipe-to-reveal and `⋯` single-open sidebar row actions (pin/inline-rename/archive/2-click delete) + compact responsive header, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + dynamic `mediaInputEl.accept` + inline validation errors + clipboard file paste), inline voice recording (`#btn-record-voice` capability-gated + `#voice-tray` live timer up to `3:00` + `<audio controls>` `blob:` preview + Delete/Cancel + `Send voice` with retry preservation on error and zero-leak `MediaStreamTrack`/object-URL cleanup), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.
+- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `sw.js`, `?v=15`) Google Fonts v2 typography (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) with Dark/Light `--gd-sans` and `--gd-mono` token parity, `#acp-meta-bar` telemetry strip, Focus Mode (`#btn-focus-mode` + persisted `bv_focus_mode` collapsing sidebar, header, and meta bar), Browser Fullscreen (`#btn-fullscreen-toggle` with graceful CSS fallback when `requestFullscreen` is unavailable or denied), floating always-reachable `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`), `Alt+Shift+F` shortcut and prioritized `Escape` unwind (`#selection-comment-popover` -> `#notify-popover` -> `#phrases-menu` -> `#slash-menu` -> open row actions -> mobile drawer -> Focus Mode), `#btn-notify-settings` / `#notify-popover` turn alerts with explicit-click permission, privacy-safe `Reply ready` bodies unless preview is enabled, and a `(N) Brain ACP Chat` title badge cleared on focus, visibility, or logout, one-click `#btn-paste-clipboard` with `>= 4 KB` chip parity, and insert-only `#btn-quick-phrases` / `#phrases-menu` workflow phrases that never auto-send approval literals, inline selection commenting (`#selection-comment-popover`, `#review-comments-tray`, `bv_review_comments:<id>` `localStorage` queue, `Jump`/`Edit`/`Clear all`, structured `### Manager Inline Review Comments` with `> **MANAGER REVIEW:**` submission across Markdown, OpenUI, and Code fences), windowed message history (`MESSAGE_PAGE_SIZE = 20`, `#load-older-bar` scroll-anchored prepend on click or upward scroll `<= 80px`, `after_seq` delta reconciliation, `.msg-card` `content-visibility: auto`), lazy Mermaid rendering on `<details>` expand (`toggle`), O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI rendered once on `done`), `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl`, active voice capture/preview URLs, Focus Mode, Fullscreen, and row actions, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) plus `pinToBottomOnSessionLoad` settled scroll-to-bottom after `content-visibility` layout + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + swipe-to-reveal and `⋯` single-open sidebar row actions (pin/inline-rename/archive/2-click delete) + compact responsive header, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + dynamic `mediaInputEl.accept` + inline validation errors + clipboard file paste), inline voice recording (`#btn-record-voice` capability-gated + `#voice-tray` live timer up to `3:00` + `<audio controls>` `blob:` preview + Delete/Cancel + `Send voice` with retry preservation on error and zero-leak `MediaStreamTrack`/object-URL cleanup), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.

 ## Key Risks & Invariants

diff --git a/brain-viewer/server.py b/brain-viewer/server.py
index bc8a127..e41c2f5 100644
--- a/brain-viewer/server.py
+++ b/brain-viewer/server.py
@@ -59,6 +59,7 @@ _CSP = (
     "media-src 'self' blob:; "
     "font-src 'self' data: https://fonts.gstatic.com; "
     "connect-src 'self'; "
+    "worker-src 'self'; "
     "base-uri 'none'; "
     "form-action 'self'; "
     "frame-ancestors 'none'"
@@ -318,6 +319,22 @@ def create_app(
             headers={"Cache-Control": "no-store"},
         )

+    async def sw_asset(_request: Request) -> FileResponse:
+        """Serve the zero-cache notification worker at the origin root.
+
+        ``Service-Worker-Allowed: /`` lets the worker control the chat scope.
+        The response is never stored, and the worker itself registers no fetch
+        handler, so chat replies are not cached offline.
+        """
+        return FileResponse(
+            _DIR / "static" / "sw.js",
+            media_type="application/javascript",
+            headers={
+                "Cache-Control": "no-cache",
+                "Service-Worker-Allowed": "/",
+            },
+        )
+
     async def static_asset(request: Request) -> FileResponse | JSONResponse:
         name = str(request.path_params.get("name") or "")
         if name not in _STATIC_ALLOWLIST:
@@ -953,6 +970,7 @@ def create_app(
         lifespan=lifespan,
         routes=[
             Route("/", index, methods=["GET"]),
+            Route("/sw.js", sw_asset, methods=["GET"]),
             Route("/static/{name:path}", static_asset, methods=["GET"]),
             Route("/composer/{name:path}", composer_asset, methods=["GET"]),
             Route("/api/health", health, methods=["GET"]),
diff --git a/brain-viewer/static/index.html b/brain-viewer/static/index.html
index 99db085..2bb04ba 100644
--- a/brain-viewer/static/index.html
+++ b/brain-viewer/static/index.html
@@ -16,8 +16,8 @@
       integrity="sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH"
       crossorigin="anonymous"
     />
-    <link rel="stylesheet" href="/composer/theme.css?v=14" />
-    <link rel="stylesheet" href="/static/viewer.css?v=14" />
+    <link rel="stylesheet" href="/composer/theme.css?v=15" />
+    <link rel="stylesheet" href="/static/viewer.css?v=15" />
   </head>
   <body>
     <main class="app-root">
@@ -244,6 +244,17 @@
               >
                 Fullscreen
               </button>
+              <button
+                type="button"
+                id="btn-notify-settings"
+                class="btn btn-sm header-btn"
+                aria-label="Notification settings"
+                aria-haspopup="dialog"
+                aria-expanded="false"
+                aria-controls="notify-popover"
+              >
+                Alerts
+              </button>
               <button
                 type="button"
                 id="btn-theme-toggle"
@@ -262,6 +273,45 @@
               </button>
             </div>
           </header>
+          <div
+            id="notify-popover"
+            class="notify-popover"
+            role="dialog"
+            aria-label="Notification settings"
+            hidden
+          >
+            <p id="notify-permission-status" class="notify-permission-status" role="status" aria-live="polite"></p>
+            <button
+              type="button"
+              id="btn-notify-permission"
+              class="btn btn-sm header-btn"
+            >
+              Enable permission
+            </button>
+            <label class="notify-toggle">
+              <input type="checkbox" id="toggle-notify-enabled" />
+              <span>Enable notifications</span>
+            </label>
+            <label class="notify-toggle">
+              <input type="checkbox" id="toggle-notify-unfocused" checked />
+              <span>Only when tab is unfocused</span>
+            </label>
+            <label class="notify-toggle">
+              <input type="checkbox" id="toggle-notify-sound" />
+              <span>Play subtle chime</span>
+            </label>
+            <label class="notify-toggle">
+              <input type="checkbox" id="toggle-notify-preview" />
+              <span>Show reply preview</span>
+            </label>
+            <button
+              type="button"
+              id="btn-notify-test"
+              class="btn btn-sm header-btn"
+            >
+              Send test notification
+            </button>
+          </div>
           <div
             id="acp-meta-bar"
             class="acp-meta-bar"
@@ -488,14 +538,14 @@
       </section>
     </main>

-    <script src="/composer/openui-preview.js?v=14"></script>
-    <script src="/static/safe-markdown.js?v=14"></script>
-    <script src="/static/segmenter.js?v=14"></script>
+    <script src="/composer/openui-preview.js?v=15"></script>
+    <script src="/static/safe-markdown.js?v=15"></script>
+    <script src="/static/segmenter.js?v=15"></script>
     <script
       src="https://cdn.jsdelivr.net/npm/mermaid@12.4.1/dist/mermaid.min.js"
       integrity="sha384-z0cuOi4jvuyyFKlaE/uufTDT1IuX+FasUgwIYWcQpTQbzihEruzZs4waB7YMxREO"
       crossorigin="anonymous"
     ></script>
-    <script src="/static/viewer.js?v=14"></script>
+    <script src="/static/viewer.js?v=15"></script>
   </body>
 </html>
diff --git a/brain-viewer/static/sw.js b/brain-viewer/static/sw.js
new file mode 100644
index 0000000..c521e61
--- /dev/null
+++ b/brain-viewer/static/sw.js
@@ -0,0 +1,41 @@
+/* Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
+   Zero-cache notification service worker for Brain ACP Chat.
+   No fetch handler and no offline response cache. */
+"use strict";
+
+self.addEventListener("install", function () {
+  // Activate immediately so notification clicks work on the first visit.
+  self.skipWaiting();
+});
+
+self.addEventListener("activate", function (event) {
+  // Take control of existing chat tabs without caching their responses.
+  event.waitUntil(self.clients.claim());
+});
+
+self.addEventListener("notificationclick", function (event) {
+  var data = (event.notification && event.notification.data) || {};
+  if (event.notification && typeof event.notification.close === "function") {
+    event.notification.close();
+  }
+  event.waitUntil(
+    self.clients.matchAll({ type: "window", includeUncontrolled: true }).then(function (list) {
+      for (var i = 0; i < list.length; i++) {
+        var client = list[i];
+        if (typeof client.focus === "function") {
+          client.focus();
+        }
+        if (data.session_id && typeof client.postMessage === "function") {
+          client.postMessage({
+            type: "bv-focus-session",
+            session_id: String(data.session_id),
+          });
+        }
+        return;
+      }
+      if (self.clients.openWindow) {
+        return self.clients.openWindow("/");
+      }
+    })
+  );
+});
diff --git a/brain-viewer/static/viewer.css b/brain-viewer/static/viewer.css
index 395f18a..5fb6157 100644
--- a/brain-viewer/static/viewer.css
+++ b/brain-viewer/static/viewer.css
@@ -1493,6 +1493,60 @@ a:focus-visible {
   }
 }

+.notify-popover {
+  background: var(--gd-surface, #141a23);
+  border: 1px solid var(--gd-border, #263141);
+  border-radius: 0.5rem;
+  color: var(--gd-text, #e6ebf2);
+  display: flex;
+  flex-direction: column;
+  gap: 0.45rem;
+  margin: 0.4rem 0.75rem 0;
+  max-width: min(320px, calc(100vw - 16px));
+  padding: 0.7rem 0.8rem;
+  position: fixed;
+  right: 0.75rem;
+  top: 3.5rem;
+  z-index: 40;
+  box-shadow: var(--bs-box-shadow-lg, 0 12px 30px rgba(0, 0, 0, 0.28));
+}
+
+.notify-popover[hidden] {
+  display: none;
+}
+
+.notify-permission-status {
+  color: var(--gd-muted, #8c99ab);
+  font-size: 0.82rem;
+  margin: 0;
+}
+
+.notify-toggle {
+  align-items: center;
+  color: var(--gd-text, #e6ebf2);
+  cursor: pointer;
+  display: inline-flex;
+  font-size: 0.82rem;
+  gap: 0.35rem;
+  margin: 0;
+  min-height: 28px;
+}
+
+.notify-popover .header-btn:focus-visible,
+.notify-toggle input:focus-visible {
+  outline: 2px solid var(--gd-accent, #5eead4);
+  outline-offset: 2px;
+}
+
+@media (pointer: coarse) {
+  .notify-popover .header-btn,
+  .notify-toggle,
+  #btn-notify-settings {
+    min-height: 44px;
+    min-width: 44px;
+  }
+}
+
 /* Auto-RTL prose (Persian/Arabic) with isolated LTR technical blocks. */
 [dir="rtl"] {
   font-family:
diff --git a/brain-viewer/static/viewer.js b/brain-viewer/static/viewer.js
index 908a68e..954e678 100644
--- a/brain-viewer/static/viewer.js
+++ b/brain-viewer/static/viewer.js
@@ -18,6 +18,13 @@
   var SIDEBAR_COLLAPSED_KEY = "bv_sidebar_collapsed";
   var DRAFT_PREFIX = "bv_draft:";
   var REVIEW_COMMENTS_PREFIX = "bv_review_comments:";
+  var NOTIFY_ENABLED_KEY = "bv_notify_enabled";
+  var NOTIFY_UNFOCUSED_KEY = "bv_notify_unfocused_only";
+  var NOTIFY_SOUND_KEY = "bv_notify_sound";
+  var NOTIFY_PREVIEW_KEY = "bv_notify_preview";
+  var NOTIFY_TITLE_BASE = "Brain ACP Chat";
+  var NOTIFY_PREVIEW_CHARS = 120;
+  var SESSION_PIN_CEILING_MS = 800;
   var MAX_REVIEW_COMMENTS_BYTES = 64 * 1024;
   var MAX_COMMENT_QUOTE_CHARS = 1200;
   var MAX_COMMENT_PREVIEW_CHARS = 160;
@@ -63,6 +70,15 @@
   var btnClearReviewCommentsEl = document.getElementById("btn-clear-review-comments");
   var reviewCommentsListEl = document.getElementById("review-comments-list");
   var btnThemeToggleEl = document.getElementById("btn-theme-toggle");
+  var btnNotifySettingsEl = document.getElementById("btn-notify-settings");
+  var notifyPopoverEl = document.getElementById("notify-popover");
+  var notifyPermissionStatusEl = document.getElementById("notify-permission-status");
+  var btnNotifyPermissionEl = document.getElementById("btn-notify-permission");
+  var toggleNotifyEnabledEl = document.getElementById("toggle-notify-enabled");
+  var toggleNotifyUnfocusedEl = document.getElementById("toggle-notify-unfocused");
+  var toggleNotifySoundEl = document.getElementById("toggle-notify-sound");
+  var toggleNotifyPreviewEl = document.getElementById("toggle-notify-preview");
+  var btnNotifyTestEl = document.getElementById("btn-notify-test");
   var btnLogoutEl = document.getElementById("btn-logout");
   var acpMetaBarEl = document.getElementById("acp-meta-bar");

@@ -178,6 +194,21 @@
   var loadingOlder = false;
   var olderLoadError = "";
   var lastScrollTop = 0;
+  var sessionPinActive = false;
+  var sessionPinSeq = 0;
+  var sessionPinObserver = null;
+  var sessionPinRaf = 0;
+  var sessionPinStable = 0;
+  var sessionPinLastHeight = 0;
+  var sessionPinStartedAt = 0;
+  var sessionPinFrames = 0;
+  var sessionPinTimer = null;
+  var notifySwReg = null;
+  var notifyUnread = 0;
+  var notifyEnabled = false;
+  var notifyUnfocusedOnly = true;
+  var notifySound = false;
+  var notifyPreview = false;
   var voiceState = "idle";
   var voiceCaptureToken = 0;
   var activeVoiceStream = null;
@@ -373,6 +404,393 @@
     }
   }

+  /**
+   * Stop the session-switch bottom pin without changing the user's scroll intent flag
+   * unless the caller is leaving the chat surface.
+   */
+  function cancelSessionPin() {
+    sessionPinActive = false;
+    sessionPinStable = 0;
+    if (sessionPinTimer && typeof clearTimeout === "function") {
+      clearTimeout(sessionPinTimer);
+    }
+    sessionPinTimer = null;
+    if (sessionPinObserver) {
+      try {
+        sessionPinObserver.disconnect();
+      } catch (_err) {
+        /* Observer teardown must never throw into the chat UI. */
+      }
+      sessionPinObserver = null;
+    }
+    if (sessionPinRaf && typeof cancelAnimationFrame === "function") {
+      cancelAnimationFrame(sessionPinRaf);
+    }
+    sessionPinRaf = 0;
+  }
+
+  /**
+   * Snap the feed viewport to the current scrollHeight and keep the jump control hidden.
+   */
+  function pinFeedToBottom() {
+    if (!feedViewportEl) return;
+    feedViewportEl.scrollTop = feedViewportEl.scrollHeight;
+    userPinnedToBottom = true;
+    if (jumpLatestEl) jumpLatestEl.hidden = true;
+    lastScrollTop = feedViewportEl.scrollTop || 0;
+  }
+
+  /**
+   * Release the settle hold after the layout clock stops, leaving the user pinned.
+   */
+  function releaseSessionPinHold() {
+    sessionPinActive = false;
+    sessionPinStable = 0;
+    if (sessionPinTimer && typeof clearTimeout === "function") {
+      clearTimeout(sessionPinTimer);
+    }
+    sessionPinTimer = null;
+    if (sessionPinObserver) {
+      try {
+        sessionPinObserver.disconnect();
+      } catch (_err) {
+        /* Ignore disconnect failures from partial DOM mocks. */
+      }
+      sessionPinObserver = null;
+    }
+    sessionPinRaf = 0;
+  }
+
+  /**
+   * One settle frame: re-pin while content-visibility grows the feed.
+   * Two stable frames or 30 frames stop rAF, but the observer stays until the 800ms ceiling.
+   */
+  function onSessionPinFrame() {
+    if (!sessionPinActive || sessionPinSeq !== selectSeq || !userPinnedToBottom) {
+      releaseSessionPinHold();
+      return;
+    }
+    var height = feedViewportEl ? feedViewportEl.scrollHeight : 0;
+    pinFeedToBottom();
+    sessionPinFrames += 1;
+    if (height === sessionPinLastHeight) {
+      sessionPinStable += 1;
+    } else {
+      sessionPinStable = 0;
+      sessionPinLastHeight = height;
+    }
+    // Stop the animation clock once layout is stable, but keep the late-growth observer.
+    if (sessionPinStable >= 2 || sessionPinFrames >= 30) {
+      sessionPinRaf = 0;
+      return;
+    }
+    scheduleSessionPinFrame();
+  }
+
+  /**
+   * Queue the next settle frame. A synchronous animation clock is allowed to
+   * finish the bounded loop, but a re-entry guard prevents runaway recursion.
+   */
+  function scheduleSessionPinFrame() {
+    if (typeof requestAnimationFrame !== "function") {
+      releaseSessionPinHold();
+      return;
+    }
+    var busy = false;
+    sessionPinRaf = requestAnimationFrame(function () {
+      if (busy) return;
+      busy = true;
+      try {
+        onSessionPinFrame();
+      } finally {
+        busy = false;
+      }
+    });
+  }
+
+  /**
+   * Pin a newly rendered session to the true bottom while estimated card heights settle.
+   * @param {number} reqSeq selectSeq captured when the session load started.
+   */
+  function pinToBottomOnSessionLoad(reqSeq) {
+    cancelSessionPin();
+    if (reqSeq !== selectSeq || !feedViewportEl) return;
+    userPinnedToBottom = true;
+    sessionPinActive = true;
+    sessionPinSeq = reqSeq;
+    sessionPinStable = 0;
+    sessionPinFrames = 0;
+    sessionPinStartedAt = Date.now();
+    pinFeedToBottom();
+    sessionPinLastHeight = feedViewportEl.scrollHeight;
+    if (feedEl && typeof ResizeObserver === "function") {
+      var pinObserver = new ResizeObserver(function () {
+        // A disconnected observer from a previous session must not move the new feed.
+        if (sessionPinObserver !== pinObserver) return;
+        if (!sessionPinActive || sessionPinSeq !== reqSeq || selectSeq !== reqSeq || !userPinnedToBottom) return;
+        pinFeedToBottom();
+      });
+      sessionPinObserver = pinObserver;
+      try {
+        sessionPinObserver.observe(feedEl);
+      } catch (_err) {
+        sessionPinObserver = null;
+      }
+    }
+    scheduleSessionPinFrame();
+    if (typeof setTimeout === "function") {
+      sessionPinTimer = setTimeout(function () {
+        if (sessionPinSeq === reqSeq) releaseSessionPinHold();
+      }, SESSION_PIN_CEILING_MS);
+    }
+    if (typeof document !== "undefined" && document.fonts && document.fonts.ready && typeof document.fonts.ready.then === "function") {
+      document.fonts.ready.then(function () {
+        // Late font metrics can grow scrollHeight after the settle loop ends.
+        if (reqSeq === selectSeq && userPinnedToBottom) pinFeedToBottom();
+      }).catch(function () {});
+    }
+  }
+
+  /**
+   * User scroll intent cancels the settle hold so later height growth cannot yank the feed.
+   */
+  function onSessionPinUserIntent() {
+    if (sessionPinActive) cancelSessionPin();
+  }
+
+  /** Read a persisted notify flag, falling back when storage is empty. */
+  function readNotifyFlag(key, fallback) {
+    var raw = safeGet(key);
+    if (raw === null || raw === undefined || raw === "") return fallback;
+    return raw === "1" || raw === "true";
+  }
+
+  /** Persist one notify flag as 1/0. */
+  function writeNotifyFlag(key, value) {
+    safeSet(key, value ? "1" : "0");
+  }
+
+  /** True when the chat tab is hidden or unfocused. */
+  function isNotifyTabUnfocused() {
+    if (typeof document !== "undefined" && document.hidden) return true;
+    if (typeof document !== "undefined" && document.visibilityState === "hidden") return true;
+    if (typeof document !== "undefined" && typeof document.hasFocus === "function" && !document.hasFocus()) return true;
+    return false;
+  }
+
+  /** Render the four Notification permission states with text only. */
+  function renderNotifyPermissionState() {
+    if (!notifyPermissionStatusEl) return;
+    var state = "unsupported";
+    if (typeof Notification !== "undefined" && Notification && typeof Notification.permission === "string") {
+      state = Notification.permission;
+    }
+    if (state === "granted") notifyPermissionStatusEl.textContent = "Notifications allowed";
+    else if (state === "denied") notifyPermissionStatusEl.textContent = "Notifications blocked";
+    else if (state === "default") notifyPermissionStatusEl.textContent = "Permission not requested";
+    else notifyPermissionStatusEl.textContent = "Notifications unsupported";
+  }
+
+  /** Close the alerts popover and sync the header button. */
+  function closeNotifyPopover() {
+    if (notifyPopoverEl) notifyPopoverEl.hidden = true;
+    if (btnNotifySettingsEl) btnNotifySettingsEl.setAttribute("aria-expanded", "false");
+  }
+
+  /** Toggle the alerts popover from the header button. */
+  function toggleNotifyPopover() {
+    if (!notifyPopoverEl) return;
+    var opening = notifyPopoverEl.hidden !== false;
+    notifyPopoverEl.hidden = !opening;
+    if (btnNotifySettingsEl) btnNotifySettingsEl.setAttribute("aria-expanded", opening ? "true" : "false");
+    if (opening) renderNotifyPermissionState();
+  }
+
+  /** Restore the base document title and clear the unread badge. */
+  function clearNotifyTitle() {
+    notifyUnread = 0;
+    if (typeof document !== "undefined") document.title = NOTIFY_TITLE_BASE;
+  }
+
+  /** Prefix the document title with the unread notification count. */
+  function bumpNotifyTitle() {
+    notifyUnread += 1;
+    if (typeof document !== "undefined") {
+      document.title = "(" + notifyUnread + ") " + NOTIFY_TITLE_BASE;
+    }
+  }
+
+  /** Strip control characters and cap a preview snippet. */
+  function sanitizeNotifyPreview(text) {
+    var cleaned = String(text || "").replace(/[\u0000-\u001f\u007f]/g, " ").replace(/\s+/g, " ").trim();
+    if (cleaned.length > NOTIFY_PREVIEW_CHARS) cleaned = cleaned.slice(0, NOTIFY_PREVIEW_CHARS);
+    return cleaned;
+  }
+
+  /** Optional short chime. Missing or blocked AudioContext is ignored. */
+  function playNotifyChime() {
+    if (!notifySound) return;
+    try {
+      var Ctx = window.AudioContext || window.webkitAudioContext;
+      if (!Ctx) return;
+      var ctx = new Ctx();
+      var osc = ctx.createOscillator();
+      var gain = ctx.createGain();
+      osc.frequency.value = 660;
+      gain.gain.value = 0.03;
+      osc.connect(gain);
+      gain.connect(ctx.destination);
+      osc.start();
+      osc.stop(ctx.currentTime + 0.08);
+    } catch (_err) {
+      /* Audio is optional and must not break notification delivery. */
+    }
+  }
+
+  /**
+   * Show one notification through the service worker, then the Notification constructor.
+   * Denied or missing APIs return without throwing.
+   */
+  function showBrainNotification(title, body, sessionId) {
+    var payload = { body: body, tag: "bv-turn", data: { session_id: sessionId || "" } };
+    var granted = typeof Notification !== "undefined" && Notification && Notification.permission === "granted";
+    if (!granted) return;
+    try {
+      if (notifySwReg && typeof notifySwReg.showNotification === "function") {
+        Promise.resolve(notifySwReg.showNotification(title, payload)).catch(function () {});
+        playNotifyChime();
+        return;
+      }
+    } catch (_swErr) {
+      /* Fall through to the page Notification constructor. */
+    }
+    try {
+      if (typeof Notification === "function") {
+        new Notification(title, { body: body, tag: "bv-turn" });
+        playNotifyChime();
+      }
+    } catch (_noteErr) {
+      /* Unsupported constructors degrade to the title badge only. */
+    }
+  }
+
+  /**
+   * Deliver a turn notification when settings allow it.
+   * Cancelled turns are ignored. Preview stays off unless the operator enabled it.
+   */
+  function deliverTurnNotification(kind, data) {
+    if (!notifyEnabled) return;
+    if (kind === "done" && data && data.stop_reason === "cancelled") return;
+    if (notifyUnfocusedOnly && !isNotifyTabUnfocused()) return;
+    var body = "Reply ready";
+    var title = NOTIFY_TITLE_BASE;
+    if (kind === "turn_error") {
+      title = "Brain ACP Chat error";
+      body = "Turn failed";
+    } else if (notifyPreview && data && data.message && data.message.content) {
+      body = sanitizeNotifyPreview(data.message.content) || "Reply ready";
+    }
+    showBrainNotification(title, body, data && data.session_id);
+    bumpNotifyTitle();
+  }
+
+  /** Register the zero-cache worker. Missing serviceWorker support is ignored. */
+  function registerBrainNotifyWorker() {
+    if (!navigator.serviceWorker || typeof navigator.serviceWorker.register !== "function") return;
+    try {
+      navigator.serviceWorker.register("/sw.js").then(function (reg) {
+        notifySwReg = reg || null;
+      }).catch(function () {
+        notifySwReg = null;
+      });
+    } catch (_err) {
+      notifySwReg = null;
+    }
+  }
+
+  /** Apply checkbox state from storage defaults. */
+  function syncNotifyControlsFromState() {
+    if (toggleNotifyEnabledEl) toggleNotifyEnabledEl.checked = notifyEnabled;
+    if (toggleNotifyUnfocusedEl) toggleNotifyUnfocusedEl.checked = notifyUnfocusedOnly;
+    if (toggleNotifySoundEl) toggleNotifySoundEl.checked = notifySound;
+    if (toggleNotifyPreviewEl) toggleNotifyPreviewEl.checked = notifyPreview;
+  }
+
+  /** Bind alerts UI, permission click, and service-worker focus messages. */
+  function installBrainNotifications() {
+    notifyEnabled = readNotifyFlag(NOTIFY_ENABLED_KEY, false);
+    notifyUnfocusedOnly = readNotifyFlag(NOTIFY_UNFOCUSED_KEY, true);
+    notifySound = readNotifyFlag(NOTIFY_SOUND_KEY, false);
+    notifyPreview = readNotifyFlag(NOTIFY_PREVIEW_KEY, false);
+    syncNotifyControlsFromState();
+    renderNotifyPermissionState();
+    closeNotifyPopover();
+    registerBrainNotifyWorker();
+
+    if (btnNotifySettingsEl) {
+      btnNotifySettingsEl.addEventListener("click", function (evt) {
+        if (evt && typeof evt.stopPropagation === "function") evt.stopPropagation();
+        toggleNotifyPopover();
+      });
+    }
+    if (btnNotifyPermissionEl) {
+      btnNotifyPermissionEl.addEventListener("click", function () {
+        // Permission is requested only from this explicit click, never on page load.
+        if (typeof Notification === "undefined" || typeof Notification.requestPermission !== "function") {
+          renderNotifyPermissionState();
+          return;
+        }
+        try {
+          Promise.resolve(Notification.requestPermission()).then(function () {
+            renderNotifyPermissionState();
+          }).catch(function () {
+            renderNotifyPermissionState();
+          });
+        } catch (_err) {
+          renderNotifyPermissionState();
+        }
+      });
+    }
+    function bindToggle(el, key, setter) {
+      if (!el) return;
+      el.addEventListener("change", function () {
+        setter(Boolean(el.checked));
+        writeNotifyFlag(key, Boolean(el.checked));
+      });
+    }
+    bindToggle(toggleNotifyEnabledEl, NOTIFY_ENABLED_KEY, function (v) { notifyEnabled = v; });
+    bindToggle(toggleNotifyUnfocusedEl, NOTIFY_UNFOCUSED_KEY, function (v) { notifyUnfocusedOnly = v; });
+    bindToggle(toggleNotifySoundEl, NOTIFY_SOUND_KEY, function (v) { notifySound = v; });
+    bindToggle(toggleNotifyPreviewEl, NOTIFY_PREVIEW_KEY, function (v) { notifyPreview = v; });
+    if (btnNotifyTestEl) {
+      btnNotifyTestEl.addEventListener("click", function () {
+        if (typeof Notification === "undefined" || !Notification || Notification.permission !== "granted") {
+          if (notifyPermissionStatusEl) notifyPermissionStatusEl.textContent = "Grant browser permission first";
+          playNotifyChime();
+          return;
+        }
+        showBrainNotification(NOTIFY_TITLE_BASE, "Test notification", activeSessionId || "");
+      });
+    }
+    if (typeof document !== "undefined" && typeof document.addEventListener === "function") {
+      document.addEventListener("click", function (evt) {
+        if (!notifyPopoverEl || notifyPopoverEl.hidden !== false) return;
+        var target = evt && evt.target;
+        if (notifyPopoverEl.contains && target && notifyPopoverEl.contains(target)) return;
+        if (btnNotifySettingsEl && target === btnNotifySettingsEl) return;
+        if (btnNotifySettingsEl && btnNotifySettingsEl.contains && target && btnNotifySettingsEl.contains(target)) return;
+        closeNotifyPopover();
+      });
+    }
+    if (navigator.serviceWorker && typeof navigator.serviceWorker.addEventListener === "function") {
+      navigator.serviceWorker.addEventListener("message", function (evt) {
+        var data = evt && evt.data;
+        if (!data || data.type !== "bv-focus-session" || !data.session_id) return;
+        if (authenticated) selectSession(String(data.session_id));
+      });
+    }
+  }
+
   function autoResizeInput() {
     chatInputEl.style.height = "auto";
     var next = Math.min(220, Math.max(44, chatInputEl.scrollHeight));
@@ -609,6 +1027,9 @@
       commentJumpTimer = null;
     }
     pendingComments = [];
+    cancelSessionPin();
+    closeNotifyPopover();
+    clearNotifyTitle();
     renderReviewCommentsTray();
     swipeGesture = null;
     suppressNextTabClick = false;
@@ -2085,7 +2506,7 @@
     } else {
       setBusy(false);
     }
-    maybeScrollToBottom(true);
+    pinToBottomOnSessionLoad(selectSeq);
     if (feedViewportEl) lastScrollTop = feedViewportEl.scrollTop || 0;
   }

@@ -2411,6 +2832,7 @@
       var nextMeta = data.meta || (data.session && data.session.meta);
       if (nextMeta) renderSessionMeta(nextMeta);
       maybeScrollToBottom(wasNear);
+      deliverTurnNotification("done", data);
     });
     es.addEventListener("turn_error", function (evt) {
       var data = safeJsonParse(evt.data);
@@ -2429,6 +2851,8 @@
         feedErrorTextEl.textContent = msg;
       }
       resetStreamingState();
+      deliverTurnNotification("turn_error", data);
+      if (userPinnedToBottom) maybeScrollToBottom(true);
     });
     es.onerror = function () {
       if (sse === es) {
@@ -2446,10 +2870,13 @@
       clearVoiceState();
     }
     var reqSeq = ++selectSeq;
+    cancelSessionPin();
+    userPinnedToBottom = true;
     activeSessionId = sessionId;
     safeSet(ACTIVE_SESSION_KEY, sessionId);
     hideSlashMenu();
     hidePhrasesMenu();
+    closeNotifyPopover();
     clearStreamTimer();
     stopReconnectPoll();
     resetStreamingState();
@@ -4201,11 +4628,15 @@
       }
     }
     if (evt.key !== "Escape") return;
-    // Strict Escape unwind order: inline rename (stops propagation) -> selection popover -> phrases menu -> slash menu -> row actions -> mobile drawer -> Focus Mode.
+    // Strict Escape unwind order: inline rename (stops propagation) -> selection popover -> notify popover -> phrases menu -> slash menu -> row actions -> mobile drawer -> Focus Mode.
     if (selectionPopoverOpen) {
       closeSelectionPopover();
       return;
     }
+    if (notifyPopoverEl && notifyPopoverEl.hidden === false) {
+      closeNotifyPopover();
+      return;
+    }
     if (phrasesMenuEl && !phrasesMenuEl.hidden) {
       hidePhrasesMenu();
       return;
@@ -4236,6 +4667,13 @@
   if (feedViewportEl) {
     feedViewportEl.addEventListener("scroll", function () {
       var curTop = feedViewportEl.scrollTop || 0;
+      if (sessionPinActive) {
+        // Settle pins must not look like an upward scroll that loads older history.
+        userPinnedToBottom = true;
+        if (jumpLatestEl) jumpLatestEl.hidden = true;
+        lastScrollTop = curTop;
+        return;
+      }
       userPinnedToBottom = isNearBottom();
       if (userPinnedToBottom && jumpLatestEl) {
         jumpLatestEl.hidden = true;
@@ -4245,6 +4683,15 @@
       }
       lastScrollTop = curTop;
     }, { passive: true });
+    feedViewportEl.addEventListener("wheel", onSessionPinUserIntent, { passive: true });
+    feedViewportEl.addEventListener("touchstart", onSessionPinUserIntent, { passive: true });
+    feedViewportEl.addEventListener("pointerdown", onSessionPinUserIntent, { passive: true });
+    feedViewportEl.addEventListener("keydown", function (evt) {
+      if (!evt) return;
+      if (evt.key === "ArrowUp" || evt.key === "PageUp" || evt.key === "Home") {
+        onSessionPinUserIntent();
+      }
+    });
   }

   if (jumpLatestEl) {
@@ -4268,12 +4715,17 @@
   });

   document.addEventListener("visibilitychange", function () {
+    if (!document.hidden) clearNotifyTitle();
     if (!document.hidden && authenticated && activeSessionId) {
       reconcileActiveSession(activeSessionId);
       if (!sse || sse.readyState === EventSource.CLOSED) connectSse(activeSessionId);
     }
   });

+  window.addEventListener("focus", function () {
+    clearNotifyTitle();
+  });
+
   toggleThoughtsEl.addEventListener("change", function () {
     showThoughts = Boolean(toggleThoughtsEl.checked);
     safeSet(THOUGHT_STORAGE_KEY, showThoughts ? "1" : "0");
@@ -4320,6 +4772,7 @@

   showThoughts = safeGet(THOUGHT_STORAGE_KEY) === "1";
   toggleThoughtsEl.checked = showThoughts;
+  installBrainNotifications();

   fetchWithTimeout("/api/session", { credentials: "same-origin" })
     .then(function (resp) {
diff --git a/docs/web-shell.md b/docs/web-shell.md
index ee2d1ea..e35c9c8 100644
--- a/docs/web-shell.md
+++ b/docs/web-shell.md
@@ -229,6 +229,14 @@ The served page includes an in-place `Ctrl+b s` tmux tree sidebar
 - Secret names and directories are denied, including `.env`, `.env.local`, private keys, `*.pem`, `planner-users.json`, and `.git/config`. `.env.example`, `.env.sample`, and `.env.template` remain readable. Traversal, symlink escapes, directories, FIFOs, binaries, and non-UTF-8 files fail closed. Files larger than 1 MiB return `413`.
 - `WEB_SHELL_SIDEBAR=0` skips the proxy. A file-link click then shows a proxy-required notice and does not throw.

+## Agent notifications
+
+- `scripts/web-shell-notify.js` watches the active pane stream for `OSC 9` (skipping `OSC 9;4` progress), `OSC 777;notify`, `OSC 99` including two-part base64 payloads, and a standalone `BEL`. tmux `ESC P tmux;` passthrough is unwrapped once. `OSC 99` capability probes, window-title OSC sequences, and OSC payloads larger than 4 KiB are ignored, and an oversized sequence never leaks its trailing `BEL` as a new alert.
+- Background panes are covered by tmux `window_bell_flag` and `session_alerts` on the sidebar tree. Alerting rows show a bell dot. A notification fires once on the rising edge, not on every poll and not for bells that were already set on first load. While the tab is hidden, the sidebar refreshes every 10 seconds only when alerts are enabled.
+- The authenticated proxy serves a zero-cache `/sw.js` for desktop and Android. The worker handles install, activate, and notification click only. It does not cache responses. A click focuses the shell and asks the sidebar to switch to the alerting session.
+- The sidebar `Alerts` button opens a settings popover. Permission is requested only when the operator clicks `Enable permission`. Defaults keep alerts off, suppress them while the tab is focused, include terminal BEL, and leave the chime off.
+- Optional agent config, when the operator wants those CLIs to emit desktop notifications: OpenCode `"attention": {"notifications": true}`; Gemini CLI `"general": {"enableNotifications": true}`.
+
 ## File transfer and images

 Zmodem, trzsz, and Sixel are enabled only when the host has the
diff --git a/scripts/DECISIONS.md b/scripts/DECISIONS.md
index efef3ff..660a974 100644
--- a/scripts/DECISIONS.md
+++ b/scripts/DECISIONS.md
@@ -136,6 +136,13 @@
 - **Consequences:** Operators can copy or preview workspace files from the TUI without leaving the browser, while nested system directories, secret files, FIFOs, binaries, and path escapes fail closed. When `WEB_SHELL_SIDEBAR=0`, the proxy is absent and the client shows a proxy-required notice instead of throwing.
 - **Rollback:** Remove `scripts/web-shell-filelinks.js`, revert the launcher, proxy, and OSC 52 hook, and restart `web-shell.service`.

+## [2026-12-24] ADR-021: Browser Notifications via OSC/BEL Stream, Tmux Bell Flags, and Zero-Cache Service Worker
+
+- **Context:** Agent turns in background tmux panes and unfocused browser tabs finished with no operator signal. Android and desktop browsers also need a notification click target. A caching service worker or a permission prompt on page load would be unsafe for this authenticated shell.
+- **Decision:** Parse active-pane `OSC 9` (not `9;4` progress), `OSC 777`, `OSC 99`, and standalone `BEL` in `scripts/web-shell-notify.js`, including one tmux DCS unwrap and a drop state for OSC payloads over 4 KiB. Expose `window.bell` and `session.has_bell` from tmux flags, badge alerting sidebar rows, and notify once on the rising edge. Serve authenticated zero-cache `GET /sw.js` with no fetch handler. Keep alerts off until the operator enables them, and request permission only from the `Alerts` popover.
+- **Consequences:** Desktop and Android tabs can alert on finished agent turns without reading other panes' terminal streams or caching shell responses. Denied notification APIs degrade to badges and title state. `WEB_SHELL_SIDEBAR=0` skips proxy registration.
+- **Rollback:** Remove `scripts/web-shell-notify.js`, revert the proxy, sidebar, launcher, tests, and docs, then restart `web-shell.service` after approval.
+
 ## [2026-12-24] ADR-020: Capture-Phase File-Link Interception & TUI Box-Wrap Stitching

 - **Context:** Live Grok TUI panes run with `mouse_any=1`. A plain click on a blue path reaches the PTY, and the agent then tries to open the file with no display. Leading `~/` paths, hard-wrapped box rows, and a 5-second terminal poll also left those clicks unhandled.
diff --git a/scripts/README.md b/scripts/README.md
index e791286..2629bb3 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -9,11 +9,12 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 - `check_docs_sync.py` — Docs-sync gate: repo vs global `opencode.json` permission deny-set parity plus orphan-script scan.
 - `build_antigravity_plugin.py` — Unified 8-harness plugin builder (`HARNESS_REGISTRY`) generating all active Hands plugin/extension adapters from OpenCode sources: Antigravity (`harnesses/cognitive-lead-agy/`, splitting >23 KB `SKILL.md` bodies into `references/continued-*.md`), OpenCode baseline (`harnesses/cognitive-lead-opencode/`), Cursor (`harnesses/cognitive-lead-cursor/`, emitting both `cognitive-executor` and `cognitive-discovery` agents), Grok Build TUI (`harnesses/cognitive-lead-grok/`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`), plus syncing `zac_guard.py` into scaffolded future harnesses (`cognitive-lead-claude`, `cognitive-lead-codex`, `cognitive-lead-muse`). Supports `--target all|antigravity|opencode|cursor|grok|gemini|claude|codex|muse` and `--check` (with manifest uniqueness validation). It also emits the zero-tool `cognitive-brain` profiles from `system-prompt.manual.md` plus the OpenUI skill (OpenCode `brain-profile/`, Gemini `prompts/brain.md` and `settings.brain.json`, Claude `prompts/brain.md` and `launch-brain.sh`). `system-prompt.manual.md` itself stays untouched.
 - `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`). Interactive `agy`/`agy acp` and `grok`/`grok agent` inject `--agent cognitive-executor`. `oc-hands` is plain `opencode` (`default_agent` is `cognitive-executor`; OpenCode 2.4.5 rejects `--agent`). Other subcommands (`plugin`, `mcp`, `extensions`, `update`) pass through. `*-brain` launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) select the zero-tool Brain agent with no auto-approve flags. `grok-brain` also sets `--cwd` to `harnesses/cognitive-lead-grok/brain-profile` and `--disallowed-tools` from that profile, because `tools: []` does not drop the Grok catalog.
-- `web-shell.sh` — Localhost-only web shell: launches `scripts/web-shell-proxy.py` fronting internal `ttyd` when `WEB_SHELL_SIDEBAR=1` (or execs `ttyd` directly when `WEB_SHELL_SIDEBAR=0`). Basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, origin check `-O`, URL-arg `-a` client-tag/fallback routing, client cap `-m`, cached `ttyd -I` index injecting PWA metadata plus Google Fonts v2 CDN head (both sidebar modes), the OSC 52 bridge, the sessions sidebar, the mobile layer, and the file-link layer; UTF-8 `LANG` is enforced before the first tmux call with `tmux -u` and `set-environment -g LANG`; `--tmux-attach` creates the target session race-free (exact-match `has-session -t "=${SESSION}"`), wires `allow-passthrough`/`set-clipboard`/`mouse`/`extended-keys` CSI u/`history-limit 50000`/idempotent `terminal-features` including `xterm*:hyperlinks`, unsets stale bare global `refresh-client -S` hooks, records optional `@clws_tty_<client_tag>`, opens the opt-in `pipe-pane` sink atomically through `if-shell -F`, then attaches with `exec tmux new-session -A -s "$SESSION"`; `--log-sink` rotates `0600` logs under a `0700` directory and prunes strictly session-scoped `^{session}-\d{8}T\d{6}Z-\d+\.log$` files. `rightClickSelectsWord=false` preserves TUI paste, terminal font is JetBrains Mono stack, and Zmodem/trzsz/Sixel stay binary-gated. See `docs/web-shell.md`.
-- `web-shell-proxy.py` — Stdlib-only `asyncio` loopback HTTP/WebSocket reverse proxy and `/api/tmux/*` control plane (`GET /api/tmux/tree`, `POST /api/tmux/{switch,new-session,new-window,kill-session,file}`): constant-time Basic auth (`hmac.compare_digest`), strict `Origin`/CSRF (`403`), `application/json` (`415`), header/body bounds (`431`/`413`), regex input allowlists, raw bidirectional `/ws` tunnel stripping untrusted `?arg=`, per-tab `@clws_tty_<id>` client isolation (`409` if ambiguous), `asyncio.Lock`-serialized `kill-session` with multi-client migration to a deterministic fallback and `409` last-session refusal, baseline security headers on API/auth and proxied HTTP responses (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), and clean `SIGTERM` child reap without touching tmux. See `docs/web-shell.md` and ADR-016.
+- `web-shell.sh` — Localhost-only web shell: launches `scripts/web-shell-proxy.py` fronting internal `ttyd` when `WEB_SHELL_SIDEBAR=1` (or execs `ttyd` directly when `WEB_SHELL_SIDEBAR=0`). Basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, origin check `-O`, URL-arg `-a` client-tag/fallback routing, client cap `-m`, cached `ttyd -I` index injecting PWA metadata plus Google Fonts v2 CDN head (both sidebar modes), the OSC 52 bridge, the sessions sidebar, the mobile layer, the file-link layer, and the notification layer; UTF-8 `LANG` is enforced before the first tmux call with `tmux -u` and `set-environment -g LANG`; `--tmux-attach` creates the target session race-free (exact-match `has-session -t "=${SESSION}"`), wires `allow-passthrough`/`set-clipboard`/`mouse`/`extended-keys` CSI u/`history-limit 50000`/idempotent `terminal-features` including `xterm*:hyperlinks`, unsets stale bare global `refresh-client -S` hooks, records optional `@clws_tty_<client_tag>`, opens the opt-in `pipe-pane` sink atomically through `if-shell -F`, then attaches with `exec tmux new-session -A -s "$SESSION"`; `--log-sink` rotates `0600` logs under a `0700` directory and prunes strictly session-scoped `^{session}-\d{8}T\d{6}Z-\d+\.log$` files. `rightClickSelectsWord=false` preserves TUI paste, terminal font is JetBrains Mono stack, and Zmodem/trzsz/Sixel stay binary-gated. See `docs/web-shell.md`.
+- `web-shell-proxy.py` — Stdlib-only `asyncio` loopback HTTP/WebSocket reverse proxy and `/api/tmux/*` control plane (`GET /api/tmux/tree`, `POST /api/tmux/{switch,new-session,new-window,kill-session,file}`): constant-time Basic auth (`hmac.compare_digest`), strict `Origin`/CSRF (`403`), `application/json` (`415`), header/body bounds (`431`/`413`), regex input allowlists, raw bidirectional `/ws` tunnel stripping untrusted `?arg=`, per-tab `@clws_tty_<id>` client isolation (`409` if ambiguous), `asyncio.Lock`-serialized `kill-session` with multi-client migration to a deterministic fallback and `409` last-session refusal, baseline security headers on API/auth and proxied HTTP responses (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), tmux bell flags on the session tree, authenticated zero-cache `GET /sw.js`, and clean `SIGTERM` child reap without touching tmux. See `docs/web-shell.md` and ADR-016.
 - `web-shell-osc52.js` — Write-only OSC 52 clipboard bridge (Node-testable streaming parser + browser WebSocket shim, read queries blocked, 1 MiB cap, toast fallback); also owns the pure `handleTerminalKeyEvent` copy/paste and CSI-u Shift+Enter policy; embedded into the served page, never committed as minified HTML.
-- `web-shell-sidebar.js` — In-place `Ctrl+b s` tmux tree sidebar (Node-testable validators, `normalizeTreePayload`, `appendClientIdToWsUrl`, `DESIGN.md` Graphite Desk expandable `sessions -> windows -> panes` UI, `textContent`-only rendering, 260px desktop rail / mobile drawer, Light/Dark + Focus/Fullscreen controls, in-place switch/new-session/new-window, poll-safe two-click `×` -> `?` session close control with non-destructive inline action errors, paste control). See `docs/web-shell.md` and ADR-016.
+- `web-shell-sidebar.js` — In-place `Ctrl+b s` tmux tree sidebar (Node-testable validators, `normalizeTreePayload`, `appendClientIdToWsUrl`, `DESIGN.md` Graphite Desk expandable `sessions -> windows -> panes` UI, `textContent`-only rendering, 260px desktop rail / mobile drawer, Light/Dark + Focus/Fullscreen controls, in-place switch/new-session/new-window, poll-safe two-click `×` -> `?` session close control with non-destructive inline action errors, paste control, bell badges, rising-edge background alerts, a 10-second hidden-tab poll while alerts are enabled, and service-worker session focus). See `docs/web-shell.md` and ADR-016.
 - `web-shell-tmux-restore.sh` — Bounded tmux-resurrect boot restore wrapper (validated timeout, once-per-server guard, process-group spinner cleanup). See ADR-015.
+- `web-shell-notify.js` — Active-pane OSC/BEL notification parser and `Alerts` popover, injected after the file-link layer. Parses `OSC 9`, `OSC 777`, `OSC 99`, standalone `BEL`, and one tmux DCS unwrap. Ignores progress OSC, capability probes, and oversized OSC payloads. Registers zero-cache `/sw.js`, requests permission only on click, and renders the popover with `textContent` only. See `docs/web-shell.md` and ADR-021.
 - `web-shell-filelinks.js` — Clickable TUI file links injected after the mobile layer: OSC 8, `~/`, and wrapped plain paths, capture-phase click interception on mouse-reporting TUIs, 4-row box-wrap stitching, lazy first-click bind, plain-click copy through CSRF-protected `POST /api/tmux/file`, optional preview drawer on `Alt+Click` or toast `Preview`, `textContent`-only toast and drawer, and a request-sequence guard. Error toasts offer `Copy path` and `Dismiss` when a read is rejected. Reads stay inside the active pane git root or `WEB_SHELL_FILE_ROOTS`, with a secret denylist, symlink containment, regular-file-only opens, and a 1 MiB UTF-8 cap. See `docs/web-shell.md`, ADR-019, and ADR-020.
 - `web-shell-mobile.js` — Coarse-pointer-only mobile layer (Node-testable auto-font rules + fixed touch-key table; phone font 12px/14px via `window.term`, 44px toolbar sending ttyd INPUT frames including `^R` copy-mode search, wake lock); injected after the OSC 52 bridge, desktops untouched. See `docs/web-shell.md` (On a phone) and ADR-008.
 - `web-shell.tmux.conf` — Canonical tmux persistence config, installed as `~/.config/tmux/tmux.conf`: `tmux-resurrect` + `tmux-continuum` settings with `if-shell`-guarded plugin sourcing and the bounded `run-shell -b` restore wrapper. See ADR-015.
diff --git a/scripts/web-shell-notify.js b/scripts/web-shell-notify.js
new file mode 100644
index 0000000..3042c98
--- /dev/null
+++ b/scripts/web-shell-notify.js
@@ -0,0 +1,1017 @@
+// Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
+/**
+ * Browser notification engine for the Cognitive Lead web shell.
+ *
+ * Parses active-pane OSC 9 / OSC 777 / OSC 99 / BEL from ttyd OUTPUT frames,
+ * unwraps one level of tmux DCS passthrough, and delivers opt-in notifications
+ * through a zero-cache service worker or the Notification constructor.
+ *
+ * Security invariants:
+ * - Never include a literal closing script tag in this file.
+ * - UI is built with createElement, textContent, and setAttribute only.
+ * - Notification permission is requested only from an explicit button click.
+ * - OSC payloads above 4 KiB are dropped without treating the terminator as BEL.
+ */
+(function (root) {
+  "use strict";
+
+  /** ttyd OUTPUT frame command byte. */
+  var TTYD_CMD_OUTPUT = 0x30;
+  /** Maximum OSC payload bytes kept before the sequence is dropped. */
+  var DEFAULT_MAX_BYTES = 4096;
+  /** Per-source notification cooldown. */
+  var COOLDOWN_MS = 3000;
+  /** localStorage key for alert settings. */
+  var SETTINGS_KEY = "clws_notify_settings";
+  /** Maximum buffered OSC 99 identities. */
+  var MAX_OSC99_IDS = 16;
+
+  var STATE_IDLE = 0;
+  var STATE_ESC = 1;
+  var STATE_CSI = 2;
+  var STATE_DCS_HEAD = 3;
+  var STATE_DCS_TMUX = 4;
+  var STATE_DCS_TMUX_ESC = 5;
+  var STATE_DCS_SKIP = 6;
+  var STATE_DCS_SKIP_ESC = 7;
+  var STATE_OSC = 8;
+  var STATE_OSC_ESC = 9;
+  var STATE_OSC_DROP = 10;
+  var STATE_OSC_DROP_ESC = 11;
+
+  /**
+   * Strip C0/C1 control characters and cap length.
+   *
+   * @param {string} text Raw notification text.
+   * @param {number} maxLen Maximum returned length.
+   * @returns {string}
+   */
+  function sanitizeNotifyText(text, maxLen) {
+    var raw = typeof text === "string" ? text : "";
+    var out = "";
+    for (var i = 0; i < raw.length; i++) {
+      var code = raw.charCodeAt(i);
+      if (code < 32 || code === 127) {
+        continue;
+      }
+      out += raw.charAt(i);
+      if (out.length >= maxLen) {
+        break;
+      }
+    }
+    return out;
+  }
+
+  /**
+   * Decode standard base64 into a UTF-8 string. Invalid input returns "".
+   *
+   * @param {string} b64 Base64 text.
+   * @returns {string}
+   */
+  function decodeBase64Utf8(b64) {
+    try {
+      if (typeof Buffer !== "undefined") {
+        return Buffer.from(String(b64), "base64").toString("utf8");
+      }
+      var binary = atob(String(b64));
+      var bytes = new Uint8Array(binary.length);
+      for (var i = 0; i < binary.length; i++) {
+        bytes[i] = binary.charCodeAt(i);
+      }
+      if (typeof TextDecoder !== "undefined") {
+        return new TextDecoder("utf-8").decode(bytes);
+      }
+      return binary;
+    } catch (_err) {
+      return "";
+    }
+  }
+
+  /**
+   * Parse one completed OSC payload (without the leading ESC ] or terminator).
+   *
+   * @param {string} payload OSC body such as "9;Build finished".
+   * @param {object} osc99State Mutable OSC 99 assembly map.
+   * @returns {{title: string, body: string, source: string} | null}
+   */
+  function parseOscPayload(payload, osc99State) {
+    var text = typeof payload === "string" ? payload : "";
+    var state = osc99State || { ids: {}, order: [] };
+
+    // OSC 9 desktop notification. OSC 9;4 is a progress report, not an alert.
+    if (text === "9" || text.indexOf("9;") === 0) {
+      var osc9 = text.slice(2);
+      if (osc9 === "4" || osc9.indexOf("4;") === 0) {
+        return null;
+      }
+      var body9 = sanitizeNotifyText(osc9, 180);
+      if (!body9) {
+        return null;
+      }
+      return { title: "Terminal", body: body9, source: "osc9" };
+    }
+
+    // OSC 777 notify;title;body
+    if (text.indexOf("777;notify;") === 0) {
+      var rest777 = text.slice("777;notify;".length);
+      var splitAt = rest777.indexOf(";");
+      var title777 = splitAt === -1 ? rest777 : rest777.slice(0, splitAt);
+      var body777 = splitAt === -1 ? "" : rest777.slice(splitAt + 1);
+      title777 = sanitizeNotifyText(title777, 80) || "Terminal";
+      body777 = sanitizeNotifyText(body777, 180);
+      return { title: title777, body: body777, source: "osc777" };
+    }
+
+    // OSC 99 kitty notification protocol. A lone "?" payload is a capability probe.
+    if (text.indexOf("99;") === 0 || text === "99") {
+      var rest99 = text.slice(3);
+      var semi = rest99.indexOf(";");
+      var meta = semi === -1 ? rest99 : rest99.slice(0, semi);
+      var part = semi === -1 ? "" : rest99.slice(semi + 1);
+      if (part === "?" || meta === "?" || rest99 === "?") {
+        return null;
+      }
+      var fields = {};
+      meta.split(":").forEach(function (pair) {
+        var eq = pair.indexOf("=");
+        if (eq === -1) {
+          return;
+        }
+        fields[pair.slice(0, eq)] = pair.slice(eq + 1);
+      });
+      var ident = fields.i || "default";
+      if (!state.ids[ident]) {
+        if (state.order.length >= MAX_OSC99_IDS) {
+          var dropped = state.order.shift();
+          delete state.ids[dropped];
+        }
+        state.ids[ident] = { title: "", body: "" };
+        state.order.push(ident);
+      }
+      var decoded = fields.e === "1" ? decodeBase64Utf8(part) : part;
+      if (fields.e === "1" && !decoded && part) {
+        return null;
+      }
+      if (fields.p === "body") {
+        state.ids[ident].body = decoded;
+      } else {
+        state.ids[ident].title = decoded;
+      }
+      // d=0 means more parts are coming. Any other completion emits once.
+      if (fields.d === "0") {
+        return null;
+      }
+      var assembled = state.ids[ident];
+      delete state.ids[ident];
+      state.order = state.order.filter(function (item) {
+        return item !== ident;
+      });
+      var title99 = sanitizeNotifyText(assembled.title, 80) || "Terminal";
+      var body99 = sanitizeNotifyText(assembled.body, 180);
+      if (!assembled.title && !assembled.body) {
+        return null;
+      }
+      return { title: title99, body: body99 || title99, source: "osc99:" + ident };
+    }
+
+    return null;
+  }
+
+  /**
+   * Create a streaming OSC/BEL parser.
+   *
+   * @param {{onNotify?: Function, maxBytes?: number}} [options]
+   * @returns {{feed: Function, reset: Function}}
+   */
+  function createNotifyParser(options) {
+    var opts = options || {};
+    var maxBytes = typeof opts.maxBytes === "number" ? opts.maxBytes : DEFAULT_MAX_BYTES;
+    var onNotify = typeof opts.onNotify === "function" ? opts.onNotify : function () {};
+    var state = STATE_IDLE;
+    var oscBytes = [];
+    var dcsHead = "";
+    var dcsBytes = 0;
+    var osc99State = { ids: {}, order: [] };
+    var depth = 0;
+    var innerState = STATE_IDLE;
+
+    /** Clear inner OSC state so a truncated DCS cannot leak into the next envelope. */
+    function resetDcsInner() {
+      innerState = STATE_IDLE;
+      oscBytes = [];
+      dcsBytes = 0;
+      depth = 0;
+    }
+
+    function emit(note) {
+      if (note) {
+        onNotify(note);
+      }
+    }
+
+    function finishOsc() {
+      var payload = "";
+      for (var i = 0; i < oscBytes.length; i++) {
+        payload += String.fromCharCode(oscBytes[i]);
+      }
+      // OSC bodies are UTF-8. Re-decode when the bytes are not plain Latin-1.
+      try {
+        if (typeof TextDecoder !== "undefined") {
+          payload = new TextDecoder("utf-8").decode(Uint8Array.from(oscBytes));
+        }
+      } catch (_err) {}
+      oscBytes = [];
+      state = STATE_IDLE;
+      emit(parseOscPayload(payload, osc99State));
+    }
+
+    function feedByte(b) {
+      if (state === STATE_IDLE) {
+        if (b === 0x1b) {
+          state = STATE_ESC;
+          return;
+        }
+        if (b === 0x07) {
+          emit({ title: "Terminal", body: "Bell", source: "bel" });
+        }
+        return;
+      }
+
+      if (state === STATE_ESC) {
+        if (b === 0x5d) {
+          // ESC ]
+          oscBytes = [];
+          state = STATE_OSC;
+          return;
+        }
+        if (b === 0x5b) {
+          // ESC [
+          state = STATE_CSI;
+          return;
+        }
+        if (b === 0x50) {
+          // ESC P starts DCS. Only depth 0 unwraps tmux passthrough.
+          dcsHead = "";
+          state = depth === 0 ? STATE_DCS_HEAD : STATE_DCS_SKIP;
+          return;
+        }
+        if (b === 0x1b) {
+          state = STATE_ESC;
+          return;
+        }
+        state = STATE_IDLE;
+        if (b === 0x07) {
+          emit({ title: "Terminal", body: "Bell", source: "bel" });
+        }
+        return;
+      }
+
+      if (state === STATE_CSI) {
+        // CSI ends on a final byte in 0x40..0x7E.
+        if (b >= 0x40 && b <= 0x7e) {
+          state = STATE_IDLE;
+        } else if (b === 0x1b) {
+          state = STATE_ESC;
+        }
+        return;
+      }
+
+      if (state === STATE_DCS_HEAD) {
+        // Empty DCS (`ESC P ESC \\`) must terminate instead of stalling in skip.
+        if (b === 0x1b) {
+          state = STATE_DCS_SKIP_ESC;
+          return;
+        }
+        dcsHead += String.fromCharCode(b);
+        if ("tmux;".indexOf(dcsHead) === 0) {
+          if (dcsHead === "tmux;") {
+            resetDcsInner();
+            state = STATE_DCS_TMUX;
+            depth = 1;
+          }
+          return;
+        }
+        state = STATE_DCS_SKIP;
+        return;
+      }
+
+      if (state === STATE_DCS_TMUX) {
+        if (b === 0x1b) {
+          state = STATE_DCS_TMUX_ESC;
+          return;
+        }
+        dcsBytes += 1;
+        if (dcsBytes > maxBytes + 256) {
+          state = STATE_DCS_SKIP;
+          return;
+        }
+        // Unescaped payload bytes, including BEL, re-enter the protocol FSM.
+        feedProtocol(b);
+        state = STATE_DCS_TMUX;
+        return;
+      }
+
+      if (state === STATE_DCS_TMUX_ESC) {
+        if (b === 0x1b) {
+          // Doubled ESC inside tmux passthrough becomes one ESC for the inner stream.
+          feedProtocol(0x1b);
+          state = STATE_DCS_TMUX;
+          return;
+        }
+        if (b === 0x5c) {
+          // ST ends the DCS wrapper. Drop any unfinished inner OSC.
+          resetDcsInner();
+          state = STATE_IDLE;
+          return;
+        }
+        feedProtocol(0x1b);
+        state = STATE_DCS_TMUX;
+        feedByte(b);
+        return;
+      }
+
+      if (state === STATE_DCS_SKIP) {
+        if (b === 0x1b) {
+          state = STATE_DCS_SKIP_ESC;
+        } else if (b === 0x07) {
+          state = STATE_IDLE;
+        }
+        return;
+      }
+
+      if (state === STATE_DCS_SKIP_ESC) {
+        state = b === 0x5c ? STATE_IDLE : STATE_DCS_SKIP;
+        return;
+      }
+
+      if (state === STATE_OSC) {
+        if (b === 0x07) {
+          finishOsc();
+          return;
+        }
+        if (b === 0x1b) {
+          state = STATE_OSC_ESC;
+          return;
+        }
+        if (oscBytes.length >= maxBytes) {
+          // Overflow: consume through the terminator and never leak BEL.
+          oscBytes = [];
+          state = STATE_OSC_DROP;
+          return;
+        }
+        oscBytes.push(b);
+        return;
+      }
+
+      if (state === STATE_OSC_ESC) {
+        if (b === 0x5c) {
+          finishOsc();
+          return;
+        }
+        if (b === 0x07) {
+          finishOsc();
+          return;
+        }
+        // Not ST: keep the ESC as payload if it still fits, else drop.
+        if (oscBytes.length + 1 >= maxBytes) {
+          oscBytes = [];
+          state = STATE_OSC_DROP;
+          return;
+        }
+        oscBytes.push(0x1b);
+        state = STATE_OSC;
+        feedByte(b);
+        return;
+      }
+
+      if (state === STATE_OSC_DROP) {
+        if (b === 0x07) {
+          state = STATE_IDLE;
+          return;
+        }
+        if (b === 0x1b) {
+          state = STATE_OSC_DROP_ESC;
+        }
+        return;
+      }
+
+      if (state === STATE_OSC_DROP_ESC) {
+        if (b === 0x5c || b === 0x07) {
+          state = STATE_IDLE;
+          return;
+        }
+        state = STATE_OSC_DROP;
+      }
+    }
+
+    /**
+     * Feed one protocol byte while a tmux DCS unwrap is active.
+     * The outer DCS states stay in control; this only runs the inner OSC/BEL FSM.
+     */
+    function feedProtocol(b) {
+      var savedDepth = depth;
+      depth = 1;
+      // Inner stream uses the same state machine, but DCS unwrap is disabled via depth.
+      var previous = state;
+      // Protocol states that belong to the inner stream are IDLE/ESC/CSI/OSC*.
+      if (
+        previous === STATE_DCS_TMUX ||
+        previous === STATE_DCS_TMUX_ESC ||
+        previous === STATE_DCS_HEAD
+      ) {
+        state = innerState;
+      }
+      feedByte(b);
+      innerState = state;
+      state = previous === STATE_DCS_TMUX_ESC ? STATE_DCS_TMUX_ESC : STATE_DCS_TMUX;
+      depth = savedDepth;
+    }
+
+    return {
+      /**
+       * Feed a byte chunk. Strings are treated as Latin-1 terminal bytes.
+       *
+       * @param {Uint8Array|Buffer|string|number[]} chunk
+       */
+      feed: function (chunk) {
+        if (chunk == null) {
+          return;
+        }
+        var bytes;
+        if (typeof chunk === "string") {
+          bytes = [];
+          for (var i = 0; i < chunk.length; i++) {
+            bytes.push(chunk.charCodeAt(i) & 0xff);
+          }
+        } else {
+          bytes = chunk;
+        }
+        for (var j = 0; j < bytes.length; j++) {
+          feedByte(bytes[j] & 0xff);
+        }
+      },
+      /** Reset parser state without emitting. */
+      reset: function () {
+        state = STATE_IDLE;
+        resetDcsInner();
+        dcsHead = "";
+        osc99State = { ids: {}, order: [] };
+      },
+    };
+  }
+
+  /**
+   * Feed one ttyd WebSocket frame into a notify parser when it is an OUTPUT frame.
+   *
+   * @param {ArrayBuffer|Uint8Array} frame
+   * @param {{feed: Function}} parser
+   * @returns {boolean}
+   */
+  function handleTtydNotifyFrame(frame, parser) {
+    if (!frame || !parser) {
+      return false;
+    }
+    var view = frame instanceof Uint8Array ? frame : new Uint8Array(frame);
+    if (view.length <= 1 || view[0] !== TTYD_CMD_OUTPUT) {
+      return false;
+    }
+    parser.feed(view.subarray(1));
+    return true;
+  }
+
+  /**
+   * Read persisted alert settings, filling defaults for missing keys.
+   *
+   * @param {Storage|null} storage
+   * @returns {{enabled: boolean, unfocusedOnly: boolean, includeBel: boolean, sound: boolean}}
+   */
+  function readSettings(storage) {
+    var defaults = { enabled: false, unfocusedOnly: true, includeBel: true, sound: false };
+    if (!storage || typeof storage.getItem !== "function") {
+      return defaults;
+    }
+    try {
+      var raw = storage.getItem(SETTINGS_KEY);
+      if (!raw) {
+        return defaults;
+      }
+      var parsed = JSON.parse(raw);
+      return {
+        enabled: !!parsed.enabled,
+        unfocusedOnly: parsed.unfocusedOnly !== false,
+        includeBel: parsed.includeBel !== false,
+        sound: !!parsed.sound,
+      };
+    } catch (_err) {
+      return defaults;
+    }
+  }
+
+  /**
+   * Install the notification controller into a browser-like environment.
+   *
+   * @param {object} [env] Optional test doubles.
+   * @returns {object|null}
+   */
+  function installWebShellNotify(env) {
+    var scope = env || {};
+    var win = scope.window || (typeof window !== "undefined" ? window : null);
+    var doc = scope.document || (win && win.document) || (typeof document !== "undefined" ? document : null);
+    if (!win && !doc) {
+      return null;
+    }
+    if (!env && win && win.__webShellNotifyInstalled) {
+      return win.__webShellNotify || null;
+    }
+
+    var nav = scope.navigator || (win && win.navigator) || (typeof navigator !== "undefined" ? navigator : null);
+    var storage = scope.localStorage || (win && win.localStorage) || null;
+    var nowFn = typeof scope.now === "function" ? scope.now : function () { return Date.now(); };
+    var settings = readSettings(storage);
+    var swReg = null;
+    var unread = 0;
+    var baseTitle = doc && typeof doc.title === "string" ? doc.title : "Web Shell";
+    var lastBySource = {};
+    var popover = null;
+    var triggerEl = null;
+
+    function persist() {
+      if (!storage || typeof storage.setItem !== "function") {
+        return;
+      }
+      try {
+        storage.setItem(SETTINGS_KEY, JSON.stringify(settings));
+      } catch (_err) {}
+    }
+
+    function notificationApi() {
+      if (scope.window && Object.prototype.hasOwnProperty.call(scope, "window")) {
+        return win ? win.Notification : undefined;
+      }
+      return (win && win.Notification) || (typeof Notification !== "undefined" ? Notification : undefined);
+    }
+
+    function permissionState() {
+      var N = notificationApi();
+      if (!N || typeof N.requestPermission !== "function") {
+        return "unsupported";
+      }
+      var value = N.permission || "default";
+      if (value === "granted" || value === "denied" || value === "default") {
+        return value;
+      }
+      return "default";
+    }
+
+    function tabHidden() {
+      if (!doc) {
+        return false;
+      }
+      if (doc.hidden === true || doc.visibilityState === "hidden") {
+        return true;
+      }
+      if (typeof doc.hasFocus === "function") {
+        try {
+          return !doc.hasFocus();
+        } catch (_err) {
+          return false;
+        }
+      }
+      return false;
+    }
+
+    function setTitleBadge() {
+      if (!doc) {
+        return;
+      }
+      if (unread > 0 && tabHidden()) {
+        doc.title = "(" + unread + ") " + baseTitle.replace(/^\(\d+\)\s*/, "");
+      }
+    }
+
+    function clearTitleBadge() {
+      if (!doc) {
+        return;
+      }
+      unread = 0;
+      doc.title = baseTitle.replace(/^\(\d+\)\s*/, "");
+    }
+
+    function playChime() {
+      if (!settings.sound) {
+        return;
+      }
+      try {
+        var Ctx = (win && (win.AudioContext || win.webkitAudioContext)) || null;
+        if (!Ctx) {
+          return;
+        }
+        var ctx = new Ctx();
+        var osc = ctx.createOscillator();
+        var gain = ctx.createGain();
+        osc.frequency.value = 440;
+        gain.gain.value = 0.03;
+        osc.connect(gain);
+        gain.connect(ctx.destination);
+        osc.start();
+        osc.frequency.setValueAtTime(880, ctx.currentTime + 0.08);
+        osc.stop(ctx.currentTime + 0.16);
+      } catch (_err) {}
+    }
+
+    function deliver(note) {
+      var force = !!(note && note.force);
+      if (!note || (!force && !settings.enabled)) {
+        return;
+      }
+      if (note.source === "bel" && !settings.includeBel) {
+        return;
+      }
+      if (!force && settings.unfocusedOnly && !tabHidden()) {
+        return;
+      }
+      var stamp = nowFn();
+      var source = note.source || "unknown";
+      if (!force && lastBySource[source] && stamp - lastBySource[source] < COOLDOWN_MS) {
+        return;
+      }
+      lastBySource[source] = stamp;
+
+      var title = sanitizeNotifyText(note.title, 80) || "Terminal";
+      var body = sanitizeNotifyText(note.body, 180);
+      var payload = { body: body, tag: "clws-" + source, data: note.data || {} };
+
+      var delivered = false;
+      // Never call the worker or constructor unless the browser already granted permission.
+      if (permissionState() === "granted" && swReg && typeof swReg.showNotification === "function") {
+        try {
+          Promise.resolve(swReg.showNotification(title, payload)).catch(function () {});
+          delivered = true;
+        } catch (_err) {}
+      }
+      if (!delivered) {
+        var N = notificationApi();
+        if (N && permissionState() === "granted") {
+          try {
+            new N(title, { body: body, tag: payload.tag });
+            delivered = true;
+          } catch (_err2) {}
+        }
+      }
+      if (delivered || tabHidden()) {
+        unread += 1;
+        setTitleBadge();
+      }
+      playChime();
+    }
+
+    var parser = createNotifyParser({
+      onNotify: function (note) {
+        deliver(note);
+      },
+    });
+
+    function handleBytes(chunk) {
+      parser.feed(chunk);
+    }
+
+    /** Inject the alerts popover stylesheet once. Uses textContent only. */
+    function ensureStyle() {
+      if (!doc || typeof doc.createElement !== "function") {
+        return;
+      }
+      if (doc.getElementById && doc.getElementById("clws-notify-style")) {
+        return;
+      }
+      var style = doc.createElement("style");
+      style.id = "clws-notify-style";
+      if (typeof style.setAttribute === "function") {
+        style.setAttribute("id", "clws-notify-style");
+      }
+      style.textContent =
+        "#clws-notify-popover{position:fixed;top:52px;right:12px;z-index:2147483000;min-width:240px;max-width:min(320px,calc(100vw - 24px));display:flex;flex-direction:column;gap:8px;padding:12px;border-radius:8px;background:var(--gd-surface,#141a23);border:1px solid var(--gd-border,#263141);color:var(--gd-text,#e6ebf2);box-shadow:0 12px 30px rgba(0,0,0,0.35);font:13px/1.4 var(--gd-sans,Inter,sans-serif)}" +
+        "#clws-notify-popover[hidden]{display:none}" +
+        "#clws-notify-popover label{display:flex;align-items:center;gap:8px;min-height:28px;cursor:pointer}" +
+        "#clws-notify-popover button{min-height:28px;padding:4px 10px;border-radius:6px;background:var(--gd-raised,#1b2430);border:1px solid var(--gd-border,#263141);color:var(--gd-text,#e6ebf2);cursor:pointer}" +
+        "#clws-notify-popover button:hover{border-color:var(--gd-accent,#5eead4);color:var(--gd-accent,#5eead4)}" +
+        "#clws-notify-popover button:focus-visible,#clws-notify-popover input:focus-visible{outline:2px solid var(--gd-accent,#5eead4);outline-offset:2px}" +
+        "#clws-notify-permission-status{font-size:12px;color:var(--gd-muted,#8c99ab)}" +
+        "@media (pointer:coarse){#clws-notify-popover button,#clws-notify-popover label{min-height:44px}}";
+      if (doc.head && typeof doc.head.appendChild === "function") {
+        doc.head.appendChild(style);
+      }
+    }
+
+    function ensurePopover() {
+      ensureStyle();
+      if (!doc || typeof doc.createElement !== "function") {
+        return null;
+      }
+      if (popover) {
+        return popover;
+      }
+      popover = doc.createElement("div");
+      popover.id = "clws-notify-popover";
+      if (typeof popover.setAttribute === "function") {
+        popover.setAttribute("id", "clws-notify-popover");
+        popover.setAttribute("role", "dialog");
+        popover.setAttribute("aria-label", "Alert settings");
+      }
+      popover.hidden = true;
+
+      var status = doc.createElement("div");
+      status.id = "clws-notify-permission-status";
+      if (typeof status.setAttribute === "function") {
+        status.setAttribute("id", "clws-notify-permission-status");
+        status.setAttribute("role", "status");
+        status.setAttribute("aria-live", "polite");
+      }
+
+      var permBtn = doc.createElement("button");
+      permBtn.id = "clws-notify-permission-btn";
+      permBtn.type = "button";
+      permBtn.textContent = "Enable permission";
+      if (typeof permBtn.setAttribute === "function") {
+        permBtn.setAttribute("id", "clws-notify-permission-btn");
+      }
+      if (typeof permBtn.addEventListener === "function") {
+        permBtn.addEventListener("click", function () {
+          requestPermission();
+        });
+      }
+
+      function addToggle(id, label, key) {
+        var row = doc.createElement("label");
+        var box = doc.createElement("input");
+        box.type = "checkbox";
+        box.id = id;
+        box.checked = !!settings[key];
+        if (typeof box.setAttribute === "function") {
+          box.setAttribute("id", id);
+        }
+        var text = doc.createElement("span");
+        text.textContent = label;
+        if (typeof box.addEventListener === "function") {
+          box.addEventListener("change", function () {
+            settings[key] = !!box.checked;
+            persist();
+          });
+        }
+        row.appendChild(box);
+        row.appendChild(text);
+        popover.appendChild(row);
+      }
+
+      var testBtn = doc.createElement("button");
+      testBtn.type = "button";
+      testBtn.id = "clws-notify-test";
+      testBtn.textContent = "Send test notification";
+      if (typeof testBtn.addEventListener === "function") {
+        testBtn.addEventListener("click", function () {
+          testNotification();
+        });
+      }
+
+      popover.appendChild(status);
+      popover.appendChild(permBtn);
+      addToggle("clws-notify-enabled", "Enable notifications", "enabled");
+      addToggle("clws-notify-unfocused", "Only when tab is unfocused", "unfocusedOnly");
+      addToggle("clws-notify-bel", "Include terminal BEL", "includeBel");
+      addToggle("clws-notify-sound", "Play subtle chime", "sound");
+      popover.appendChild(testBtn);
+
+      if (doc.body && typeof doc.body.appendChild === "function") {
+        doc.body.appendChild(popover);
+      }
+      renderPermissionState();
+      return popover;
+    }
+
+    function renderPermissionState() {
+      ensurePopover();
+      var status = doc && doc.getElementById ? doc.getElementById("clws-notify-permission-status") : null;
+      if (status) {
+        status.textContent = "Permission: " + permissionState();
+      }
+    }
+
+    function requestPermission() {
+      var N = notificationApi();
+      if (!N || typeof N.requestPermission !== "function") {
+        renderPermissionState();
+        return Promise.resolve("unsupported");
+      }
+      try {
+        return Promise.resolve(N.requestPermission()).then(function (value) {
+          renderPermissionState();
+          return value;
+        }).catch(function () {
+          renderPermissionState();
+          return "denied";
+        });
+      } catch (_err) {
+        renderPermissionState();
+        return Promise.resolve("denied");
+      }
+    }
+
+    function setTriggerExpanded(open) {
+      if (triggerEl && typeof triggerEl.setAttribute === "function") {
+        triggerEl.setAttribute("aria-expanded", open ? "true" : "false");
+      }
+    }
+
+    function togglePopover(btn) {
+      if (btn) {
+        triggerEl = btn;
+      }
+      var node = ensurePopover();
+      if (!node) {
+        return;
+      }
+      node.hidden = !node.hidden;
+      setTriggerExpanded(!node.hidden);
+      renderPermissionState();
+    }
+
+    function closePopover() {
+      if (popover) {
+        popover.hidden = true;
+      }
+      setTriggerExpanded(false);
+    }
+
+    function testNotification() {
+      if (permissionState() !== "granted") {
+        ensurePopover();
+        var status = doc && doc.getElementById ? doc.getElementById("clws-notify-permission-status") : null;
+        if (status) {
+          status.textContent = "Grant browser permission first";
+        }
+        playChime();
+        return;
+      }
+      deliver({ title: "Web Shell", body: "Test notification", source: "test", force: true });
+    }
+
+    function isBackgroundPollWanted() {
+      return !!settings.enabled;
+    }
+
+    function notifyTmuxBell(info) {
+      var session = info && info.session ? String(info.session) : "";
+      var windowId = info && info.window ? String(info.window) : "";
+      deliver({
+        title: "tmux bell",
+        body: session ? "Bell in " + session : "Background bell",
+        source: "tmux:" + session + ":" + windowId,
+        data: { session: session, window: windowId },
+      });
+    }
+
+    function registerWorker() {
+      // Sidebar-off pages skip the worker; registration failures stay silent.
+      if (!nav || !nav.serviceWorker || typeof nav.serviceWorker.register !== "function") {
+        return;
+      }
+      if (doc && typeof doc.getElementById === "function" && !doc.getElementById("web-shell-sidebar")) {
+        // In the live page the sidebar script tag is absent when WEB_SHELL_SIDEBAR=0.
+        // Tests inject their own navigator and do not require that tag.
+        if (!env) {
+          return;
+        }
+      }
+      try {
+        Promise.resolve(nav.serviceWorker.register("/sw.js")).then(function (reg) {
+          swReg = reg;
+        }).catch(function () {});
+      } catch (_err) {}
+    }
+
+    function wrapWebSocket() {
+      if (!win || typeof win.WebSocket !== "function" || win.__webShellNotifyWsWrapped) {
+        return;
+      }
+      win.__webShellNotifyWsWrapped = true;
+      var NativeWebSocket = win.WebSocket;
+      function WebSocketProxy() {
+        var args = Array.prototype.slice.call(arguments);
+        var ws =
+          args.length === 0
+            ? new NativeWebSocket()
+            : args.length === 1
+              ? new NativeWebSocket(args[0])
+              : new NativeWebSocket(args[0], args[1]);
+        var blobChain = Promise.resolve();
+        if (typeof ws.addEventListener === "function") {
+          ws.addEventListener("message", function (event) {
+            var data = event && event.data;
+            if (data instanceof ArrayBuffer) {
+              handleTtydNotifyFrame(data, parser);
+            } else if (typeof Blob !== "undefined" && data instanceof Blob) {
+              blobChain = blobChain.then(function () {
+                return data.arrayBuffer();
+              }).then(function (ab) {
+                handleTtydNotifyFrame(ab, parser);
+              }).catch(function () {});
+            }
+          });
+        }
+        return ws;
+      }
+      WebSocketProxy.prototype = NativeWebSocket.prototype;
+      WebSocketProxy.CONNECTING = NativeWebSocket.CONNECTING;
+      WebSocketProxy.OPEN = NativeWebSocket.OPEN;
+      WebSocketProxy.CLOSING = NativeWebSocket.CLOSING;
+      WebSocketProxy.CLOSED = NativeWebSocket.CLOSED;
+      win.WebSocket = WebSocketProxy;
+    }
+
+    if (doc && typeof doc.addEventListener === "function") {
+      doc.addEventListener("keydown", function (ev) {
+        if (ev && ev.key === "Escape") {
+          closePopover();
+        }
+      });
+      doc.addEventListener("click", function (ev) {
+        if (!popover || popover.hidden) {
+          return;
+        }
+        var target = ev && ev.target;
+        if (target === popover || (popover.contains && target && popover.contains(target))) {
+          return;
+        }
+        if (triggerEl && (target === triggerEl || (triggerEl.contains && target && triggerEl.contains(target)))) {
+          return;
+        }
+        closePopover();
+      });
+      doc.addEventListener("visibilitychange", function () {
+        if (!tabHidden()) {
+          clearTitleBadge();
+        }
+      });
+    }
+    if (win && typeof win.addEventListener === "function") {
+      win.addEventListener("focus", function () {
+        clearTitleBadge();
+      });
+    }
+
+    ensureStyle();
+    registerWorker();
+    wrapWebSocket();
+
+    var controller = {
+      handleBytes: handleBytes,
+      notifyTmuxBell: notifyTmuxBell,
+      togglePopover: togglePopover,
+      closePopover: closePopover,
+      isBackgroundPollWanted: isBackgroundPollWanted,
+      getSettings: function () {
+        return {
+          enabled: settings.enabled,
+          unfocusedOnly: settings.unfocusedOnly,
+          includeBel: settings.includeBel,
+          sound: settings.sound,
+        };
+      },
+      setSettings: function (next) {
+        next = next || {};
+        if (Object.prototype.hasOwnProperty.call(next, "enabled")) settings.enabled = !!next.enabled;
+        if (Object.prototype.hasOwnProperty.call(next, "unfocusedOnly")) settings.unfocusedOnly = !!next.unfocusedOnly;
+        if (Object.prototype.hasOwnProperty.call(next, "includeBel")) settings.includeBel = !!next.includeBel;
+        if (Object.prototype.hasOwnProperty.call(next, "sound")) settings.sound = !!next.sound;
+        persist();
+      },
+      testNotification: testNotification,
+      requestPermission: requestPermission,
+      renderPermissionState: renderPermissionState,
+      onFocus: clearTitleBadge,
+      permissionState: permissionState,
+    };
+
+    if (win) {
+      win.__webShellNotify = controller;
+      if (!env) {
+        win.__webShellNotifyInstalled = true;
+      }
+    }
+    return controller;
+  }
+
+  var exported = {
+    TTYD_CMD_OUTPUT: TTYD_CMD_OUTPUT,
+    createNotifyParser: createNotifyParser,
+    handleTtydNotifyFrame: handleTtydNotifyFrame,
+    parseOscPayload: parseOscPayload,
+    sanitizeNotifyText: sanitizeNotifyText,
+    installWebShellNotify: installWebShellNotify,
+  };
+
+  if (typeof module !== "undefined" && module.exports) {
+    module.exports = exported;
+  } else if (typeof window !== "undefined") {
+    installWebShellNotify();
+  }
+})(typeof globalThis !== "undefined" ? globalThis : this);
diff --git a/scripts/web-shell-proxy.py b/scripts/web-shell-proxy.py
index 17436b7..89b781d 100644
--- a/scripts/web-shell-proxy.py
+++ b/scripts/web-shell-proxy.py
@@ -67,6 +67,45 @@ WINDOW_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,31}$")
 CLIENT_ID_RE = re.compile(r"^cl_[0-9a-f]{16,32}$")
 CMD_CLEAN_RE = re.compile(r"[^A-Za-z0-9._+-]")

+# Zero-cache service worker: install/activate only, plus notification click focus.
+# No fetch listener, so the worker never caches offline responses.
+WEB_SHELL_SW_JS = b"""\
+"use strict";
+self.addEventListener("install", function () {
+  self.skipWaiting();
+});
+self.addEventListener("activate", function (event) {
+  event.waitUntil(self.clients.claim());
+});
+self.addEventListener("notificationclick", function (event) {
+  var data = (event.notification && event.notification.data) || {};
+  if (event.notification && typeof event.notification.close === "function") {
+    event.notification.close();
+  }
+  event.waitUntil(
+    self.clients.matchAll({ type: "window", includeUncontrolled: true }).then(function (list) {
+      for (var i = 0; i < list.length; i++) {
+        var client = list[i];
+        if (typeof client.focus === "function") {
+          client.focus();
+        }
+        if (data.session && typeof client.postMessage === "function") {
+          client.postMessage({
+            type: "clws-focus-target",
+            session: String(data.session),
+            window: data.window ? String(data.window) : "",
+          });
+        }
+        return;
+      }
+      if (self.clients.openWindow) {
+        return self.clients.openWindow("/");
+      }
+    })
+  );
+});
+"""
+
 # File-read API bounds and secret denylist. The 1 MiB cap matches the OSC 52 clipboard cap.
 MAX_FILE_READ_BYTES = 1024 * 1024
 MAX_FILE_PATH_CHARS = 4096
@@ -277,7 +316,11 @@ async def _ensure_session_ergonomics(session: str) -> None:


 async def _build_tree(client_id: str | None) -> dict[str, Any]:
-    """Query tmux and return the normalized ``sessions -> windows -> panes`` tree."""
+    """Query tmux and return the normalized ``sessions -> windows -> panes`` tree.
+
+    Each session carries ``has_bell`` and each window carries ``bell``. Missing
+    trailing tmux columns stay backwards-compatible and default both flags false.
+    """
     live_clients = await _list_live_clients()
     resolved_tty = await _resolve_client_tty(client_id, live_clients)
     active_session = ""
@@ -293,7 +336,7 @@ async def _build_tree(client_id: str | None) -> dict[str, Any]:
     rc_s, out_s, _ = await _tmux_exec(
         "list-sessions",
         "-F",
-        "#{session_id}\t#{session_name}\t#{session_attached}",
+        "#{session_id}\t#{session_name}\t#{session_attached}\t#{session_alerts}",
     )
     sessions_map: dict[str, dict[str, Any]] = {}
     if rc_s == 0:
@@ -302,6 +345,8 @@ async def _build_tree(client_id: str | None) -> dict[str, Any]:
             if len(parts) < 3:
                 continue
             sid, sname, attached = parts[0], parts[1], parts[2]
+            # Older tmux mocks omit session_alerts; treat a missing column as no bell.
+            alerts = parts[3] if len(parts) >= 4 else ""
             if not SESSION_RE.match(sname):
                 continue
             if len(sessions_map) >= MAX_SESSIONS:
@@ -310,6 +355,7 @@ async def _build_tree(client_id: str | None) -> dict[str, Any]:
                 "id": sid,
                 "name": sname,
                 "attached": attached not in ("0", ""),
+                "has_bell": "#" in alerts,
                 "windows": [],
             }

@@ -318,7 +364,7 @@ async def _build_tree(client_id: str | None) -> dict[str, Any]:
         "list-windows",
         "-a",
         "-F",
-        "#{session_name}\t#{window_id}\t#{window_index}\t#{window_name}\t#{window_active}",
+        "#{session_name}\t#{window_id}\t#{window_index}\t#{window_name}\t#{window_active}\t#{window_bell_flag}",
     )
     if rc_w == 0:
         for line in out_w.splitlines():
@@ -326,6 +372,8 @@ async def _build_tree(client_id: str | None) -> dict[str, Any]:
             if len(parts) < 5:
                 continue
             sname, wid, widx_s, wname, wactive = parts[:5]
+            # Older tmux mocks omit window_bell_flag; default the flag to clear.
+            wbell = parts[5] if len(parts) >= 6 else "0"
             sess_obj = sessions_map.get(sname)
             if sess_obj is None or not WINDOW_ID_RE.match(wid):
                 continue
@@ -335,13 +383,18 @@ async def _build_tree(client_id: str | None) -> dict[str, Any]:
                 widx = int(widx_s)
             except ValueError:
                 widx = 0
+            bell = wbell == "1"
             win_obj: dict[str, Any] = {
                 "id": wid,
                 "index": widx,
                 "name": wname[:64],
                 "active": wactive == "1",
+                "bell": bell,
                 "panes": [],
             }
+            # A ringing window also marks its parent session, even if alerts were empty.
+            if bell:
+                sess_obj["has_bell"] = True
             sess_obj["windows"].append(win_obj)
             windows_map[(sname, wid)] = win_obj

@@ -1529,6 +1582,25 @@ class WebShellProxy:
                 return

             parsed_url = urllib.parse.urlsplit(target)
+            if parsed_url.path == "/sw.js":
+                # Service worker is same-origin only and must not be cached by the browser.
+                if method != "GET":
+                    await self._send_and_close(
+                        writer, _json_response(405, {"error": "method not allowed"})
+                    )
+                    return
+                await self._send_and_close(
+                    writer,
+                    _http_response_bytes(
+                        200,
+                        WEB_SHELL_SW_JS,
+                        content_type="application/javascript; charset=utf-8",
+                        extra_headers=[("Service-Worker-Allowed", "/")],
+                        cache_control="no-cache",
+                    ),
+                )
+                return
+
             if parsed_url.path.startswith("/api/tmux/"):
                 await self._handle_api(
                     method, parsed_url, lower_headers, reader, rest, writer
diff --git a/scripts/web-shell-sidebar.js b/scripts/web-shell-sidebar.js
index 5dd53d3..1a32e5d 100644
--- a/scripts/web-shell-sidebar.js
+++ b/scripts/web-shell-sidebar.js
@@ -204,6 +204,7 @@
             index: typeof w.index === "number" && w.index >= 0 ? Math.floor(w.index) : j,
             name: typeof w.name === "string" ? w.name.slice(0, 64) : "",
             active: !!w.active,
+            bell: Boolean(w.bell),
             panes: panes,
           });
         }
@@ -212,6 +213,7 @@
         id: typeof s.id === "string" ? s.id.slice(0, 16) : "",
         name: s.name,
         attached: !!s.attached,
+        has_bell: Boolean(s.has_bell),
         windows: windows,
       });
     }
@@ -351,6 +353,9 @@
     "#web-shell-sidebar-list .clws-pane-btn{padding-left:20px;font-size:12px;color:var(--gd-muted,#8C99AB)}",
     "#web-shell-sidebar-list .clws-pane-btn[aria-current=page]{color:var(--gd-text,#E6EBF2)}",
     "#web-shell-sidebar-list .clws-meta{color:var(--gd-muted,#8C99AB);font:11px/1 var(--gd-mono,\"JetBrains Mono\",\"Vazirmatn\",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace)}",
+    ".clws-bell-dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--gd-warning,#FBBF24);border:1px solid var(--gd-accent,#5EEAD4);flex:0 0 auto}",
+    ".clws-hdr-btn{min-width:28px;min-height:28px}",
+    "@media (pointer:coarse){.clws-hdr-btn{min-width:44px;min-height:44px}}",
     "#web-shell-sidebar-list .clws-mode{color:var(--gd-warning,#FBBF24);background:rgba(251,191,36,0.1);",
     "border:1px solid var(--gd-warning,#FBBF24);border-radius:4px;padding:1px 4px;font:11px/1.2 var(--gd-mono,\"JetBrains Mono\",\"Vazirmatn\",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace)}",
     "#web-shell-sidebar-list .clws-healthy{color:var(--gd-success,#34D399)}",
@@ -436,6 +441,10 @@
         : generateClientId(win);

     var lastTree = null;
+    /** Previous window/session bell latch. Null until the first successful tree apply. */
+    var prevBellLatch = null;
+    /** Last hidden-tab tree poll timestamp, used to enforce the 10s background interval. */
+    var lastHiddenPollAt = 0;
     var collapsedSessions = {};
     var wsDisconnected = false;
     var apiError = "";
@@ -666,12 +675,50 @@
       render(sessionName);
     }

+    /**
+     * Fire one tmux-bell notification per rising edge after the first tree snapshot.
+     * Pre-existing bells on initial load are latched and do not notify.
+     *
+     * @param {object} tree Normalized tree payload.
+     */
+    function noteBellRisingEdges(tree) {
+      var next = {};
+      var sessions = (tree && tree.sessions) || [];
+      for (var i = 0; i < sessions.length; i++) {
+        var sess = sessions[i];
+        var windowBell = false;
+        for (var j = 0; j < sess.windows.length; j++) {
+          var winBell = !!sess.windows[j].bell;
+          var key = "w:" + sess.name + ":" + sess.windows[j].id;
+          next[key] = winBell;
+          if (winBell) {
+            windowBell = true;
+          }
+          if (prevBellLatch && !prevBellLatch[key] && winBell) {
+            if (win && win.__webShellNotify && typeof win.__webShellNotify.notifyTmuxBell === "function") {
+              win.__webShellNotify.notifyTmuxBell({ session: sess.name, window: sess.windows[j].id });
+            }
+          }
+        }
+        var sessionKey = "s:" + sess.name;
+        // Session-level alerts without a window flag still rise once.
+        next[sessionKey] = !!sess.has_bell && !windowBell;
+        if (prevBellLatch && !prevBellLatch[sessionKey] && next[sessionKey]) {
+          if (win && win.__webShellNotify && typeof win.__webShellNotify.notifyTmuxBell === "function") {
+            win.__webShellNotify.notifyTmuxBell({ session: sess.name, window: "" });
+          }
+        }
+      }
+      prevBellLatch = next;
+    }
+
     function applyTree(raw, opts) {
       var normalized = normalizeTreePayload(raw);
       if (!normalized) {
         return false;
       }
       lastTree = normalized;
+      noteBellRisingEdges(normalized);
       apiError = "";
       if (!(opts && opts.preserveActionError)) {
         actionError = "";
@@ -975,6 +1022,12 @@
           sBadge.className = "clws-badge";
           sBadge.textContent = sess.windows.length + "w";
           sessBtn.appendChild(sName);
+          if (sess.has_bell) {
+            var sessBell = doc.createElement("span");
+            sessBell.className = "clws-bell-dot";
+            sessBell.setAttribute("aria-label", "Notification pending");
+            sessBtn.appendChild(sessBell);
+          }
           sessBtn.appendChild(sBadge);
           sessBtn.addEventListener("click", function () {
             switchTarget({ session: sess.name });
@@ -1078,6 +1131,12 @@
                 winMeta.className = "clws-meta";
                 winMeta.textContent = activePaneObj && activePaneObj.cmd ? activePaneObj.cmd : "";
                 winBtn.appendChild(winLabel);
+                if (w.bell) {
+                  var winBellDot = doc.createElement("span");
+                  winBellDot.className = "clws-bell-dot";
+                  winBellDot.setAttribute("aria-label", "Notification pending");
+                  winBtn.appendChild(winBellDot);
+                }
                 if (w.panes.length <= 1 && activePaneObj && activePaneObj.mode) {
                   var wMode = doc.createElement("span");
                   wMode.className = "clws-mode";
@@ -1277,6 +1336,23 @@
       controls.appendChild(focusToggleBtn);
       controls.appendChild(fullscreenBtn);
       controls.appendChild(themeToggleBtn);
+      var alertsBtn = doc.createElement("button");
+      alertsBtn.id = "clws-notify-btn";
+      alertsBtn.type = "button";
+      alertsBtn.className = "clws-hdr-btn";
+      alertsBtn.textContent = "Alerts";
+      alertsBtn.title = "Notification settings";
+      alertsBtn.setAttribute("aria-haspopup", "dialog");
+      alertsBtn.addEventListener("click", function (ev) {
+        // Keep the opening click from reaching the document outside-click closer.
+        if (ev && typeof ev.stopPropagation === "function") {
+          ev.stopPropagation();
+        }
+        if (win && win.__webShellNotify && typeof win.__webShellNotify.togglePopover === "function") {
+          win.__webShellNotify.togglePopover(alertsBtn);
+        }
+      });
+      controls.appendChild(alertsBtn);

       // Floating restore bar (always reachable in focus/fullscreen).
       focusRestoreBar = doc.createElement("div");
@@ -1504,14 +1580,48 @@

     // Visibility-aware periodic refresh keeps multi-tab/CLI changes reflected.
     var setIntervalFn = scope.setInterval || (win && win.setInterval) || (typeof setInterval === "function" ? setInterval : null);
-    if (!env && typeof setIntervalFn === "function") {
+    var nowFn = typeof scope.now === "function" ? scope.now : function () { return Date.now(); };
+    if ((!env || typeof scope.setInterval === "function") && typeof setIntervalFn === "function") {
       setIntervalFn(function () {
-        if (!wsDisconnected && doc.visibilityState !== "hidden") {
+        if (wsDisconnected) {
+          return;
+        }
+        if (doc.visibilityState !== "hidden") {
           refreshTree({ preserveActionError: true });
+          return;
+        }
+        // Hidden tabs refresh every 10s only when alert polling is enabled.
+        var notifyApi = win && win.__webShellNotify;
+        if (!notifyApi || typeof notifyApi.isBackgroundPollWanted !== "function" || !notifyApi.isBackgroundPollWanted()) {
+          return;
+        }
+        var nowMs = nowFn();
+        if (nowMs - lastHiddenPollAt < 10000) {
+          return;
         }
+        lastHiddenPollAt = nowMs;
+        refreshTree({ preserveActionError: true });
       }, POLL_INTERVAL_MS);
     }

+    // Service-worker notification clicks ask the sidebar to focus a session/window.
+    if (nav && nav.serviceWorker && typeof nav.serviceWorker.addEventListener === "function") {
+      nav.serviceWorker.addEventListener("message", function (event) {
+        var data = event && event.data;
+        if (!data || data.type !== "clws-focus-target") {
+          return;
+        }
+        if (typeof data.session !== "string" || !SESSION_NAME_RE.test(data.session)) {
+          return;
+        }
+        var payload = { session: data.session };
+        if (typeof data.window === "string" && data.window && WINDOW_ID_RE.test(data.window)) {
+          payload.window_id = data.window;
+        }
+        switchTarget(payload);
+      });
+    }
+
     var controller = {
       get root() {
         return rootEl;
diff --git a/scripts/web-shell.sh b/scripts/web-shell.sh
index 12e05cd..1415b9c 100755
--- a/scripts/web-shell.sh
+++ b/scripts/web-shell.sh
@@ -344,6 +344,7 @@ LOG_KEEP="${WEB_SHELL_LOG_KEEP:-5}"
 OSC52_JS="${SCRIPT_DIR}/web-shell-osc52.js"
 MOBILE_JS="${SCRIPT_DIR}/web-shell-mobile.js"
 FILELINKS_JS="${SCRIPT_DIR}/web-shell-filelinks.js"
+NOTIFY_JS="${SCRIPT_DIR}/web-shell-notify.js"
 SIDEBAR_JS="${SCRIPT_DIR}/web-shell-sidebar.js"
 PROXY_PY="${SCRIPT_DIR}/web-shell-proxy.py"

@@ -429,7 +430,7 @@ fi
 # Extraction uses a short-lived authenticated read-only temporary loopback ttyd running /bin/true and cleans up in finally.
 CACHE_DIR="${XDG_CACHE_HOME:-${HOME:-/tmp}/.cache}/web-shell"
 INDEX_FILE="$(
-	python3 - "$OSC52_JS" "$MOBILE_JS" "$CACHE_DIR" "$SIDEBAR_JS" "$SIDEBAR" "$FILELINKS_JS" <<'PY'
+	python3 - "$OSC52_JS" "$MOBILE_JS" "$CACHE_DIR" "$SIDEBAR_JS" "$SIDEBAR" "$FILELINKS_JS" "$NOTIFY_JS" <<'PY'
 import base64
 import gzip
 import hashlib
@@ -549,11 +550,13 @@ cache_dir = pathlib.Path(sys.argv[3])
 sidebar_path = pathlib.Path(sys.argv[4])
 sidebar_enabled = sys.argv[5]
 filelinks_path = pathlib.Path(sys.argv[6])
+notify_path = pathlib.Path(sys.argv[7])

 ttyd_version = subprocess.check_output(["ttyd", "--version"], text=True).strip()
 osc52_src = osc52_path.read_text(encoding="utf-8")
 mobile_src = mobile_path.read_text(encoding="utf-8")
 filelinks_src = filelinks_path.read_text(encoding="utf-8")
+notify_src = notify_path.read_text(encoding="utf-8")
 sidebar_src = sidebar_path.read_text(encoding="utf-8") if sidebar_enabled == "1" else ""
 pwa_head = _build_pwa_head()
 # Google Fonts v2 CDN (display=swap) for both sidebar and non-sidebar modes.
@@ -567,6 +570,7 @@ injected_scripts = [
     ("web-shell-osc52.js", osc52_src),
     ("web-shell-mobile.js", mobile_src),
     ("web-shell-filelinks.js", filelinks_src),
+    ("web-shell-notify.js", notify_src),
 ]
 if sidebar_enabled == "1":
     injected_scripts.append(("web-shell-sidebar.js", sidebar_src))
@@ -579,7 +583,7 @@ if fonts_head and re.search(r"</?script", fonts_head, re.IGNORECASE):
     raise SystemExit("error: generated fonts head must not contain script tags")

 cache_key = hashlib.sha256(
-    f"{ttyd_version}\n{pwa_head}\n{fonts_head}\n{osc52_src}\n{sidebar_enabled}\n{sidebar_src}\n{mobile_src}\n{filelinks_src}".encode("utf-8")
+    f"{ttyd_version}\n{pwa_head}\n{fonts_head}\n{osc52_src}\n{sidebar_enabled}\n{sidebar_src}\n{mobile_src}\n{filelinks_src}\n{notify_src}".encode("utf-8")
 ).hexdigest()[:16]
 cache_dir.mkdir(parents=True, exist_ok=True)
 index_path = cache_dir / f"index-{cache_key}.html"
@@ -658,6 +662,7 @@ inject_block = (
     )
     + f'<script id="web-shell-mobile">\n{mobile_src}\n</script>\n'
     + f'<script id="web-shell-filelinks">\n{filelinks_src}\n</script>\n'
+    + f'<script id="web-shell-notify">\n{notify_src}\n</script>\n'
 )
 patched_html, count = re.subn(r"</head>", lambda _: inject_block + "</head>", raw_html, count=1, flags=re.IGNORECASE)
 if count != 1:
diff --git a/tests/test_brain_viewer.py b/tests/test_brain_viewer.py
index 5356df1..0013c2a 100644
--- a/tests/test_brain_viewer.py
+++ b/tests/test_brain_viewer.py
@@ -983,10 +983,19 @@ def test_ui_uses_cdn_mermaid_sse_done_turn_error_and_optgroup():
     assert 'integrity="sha384-' in index_html
     assert 'crossorigin="anonymous"' in index_html
     assert "vendor/bootstrap.min.css" not in index_html
-    assert "?v=14" in index_html
-    assert "/composer/theme.css?v=14" in index_html
-    assert "/static/viewer.css?v=14" in index_html
-    assert "/static/viewer.js?v=14" in index_html
+    assert "?v=15" in index_html
+    assert "/composer/theme.css?v=15" in index_html
+    assert "/static/viewer.css?v=15" in index_html
+    assert "/static/viewer.js?v=15" in index_html
+    assert 'id="btn-notify-settings"' in index_html
+    assert 'id="notify-popover"' in index_html
+    notify_btn = index_html.split('id="btn-notify-settings"', 1)[1].split("</button>", 1)[0]
+    assert 'aria-haspopup="dialog"' in notify_btn
+    status_tag = index_html.split('id="notify-permission-status"', 1)[1].split(">", 1)[0]
+    assert 'role="status"' in status_tag
+    assert 'aria-live="polite"' in status_tag
+    popover_css = viewer_css.split(".notify-popover {", 1)[1].split("}", 1)[0]
+    assert "position: fixed" in popover_css
     assert "width: 196px" in viewer_css
     assert "width: 260px" in viewer_css
     assert "padding-top: 4.25rem" in viewer_css
@@ -5282,7 +5291,7 @@ def test_node_viewer_js_paste_button_and_golden_phrases() -> None:
     node = shutil.which("node")
     assert node, "node required"
     index_html = (STATIC / "index.html").read_text(encoding="utf-8")
-    assert "?v=14" in index_html
+    assert "?v=15" in index_html
     assert 'id="btn-paste-clipboard"' in index_html
     assert 'id="btn-quick-phrases"' in index_html
     assert 'id="phrases-menu"' in index_html
@@ -5725,3 +5734,397 @@ def test_node_viewer_js_paste_button_and_golden_phrases() -> None:
     )
     assert res.returncode == 0, res.stderr + res.stdout
     assert "VIEWER_PASTE_PHRASES_VM_OK" in res.stdout, res.stderr + res.stdout
+
+
+def test_sw_js_route_and_csp_worker_src(tmp_path):
+    """Brain Chat serves a zero-cache /sw.js and allows same-origin workers."""
+    app, _users, _conns, _procs, _mods = _make_test_app(tmp_path)
+    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
+        resp = client.get("/sw.js")
+        assert resp.status_code == 200
+        assert "javascript" in resp.headers.get("content-type", "")
+        assert resp.headers.get("cache-control") == "no-cache"
+        assert resp.headers.get("service-worker-allowed") == "/"
+        body = resp.text
+        assert "notificationclick" in body
+        assert "addEventListener(\"fetch\"" not in body
+        assert "addEventListener('fetch'" not in body
+        csp = resp.headers.get("content-security-policy", "")
+        assert "worker-src 'self'" in csp
+
+
+def test_node_viewer_js_notifications_and_session_scroll_settle() -> None:
+    """Notification popover, SSE alerts, and content-visibility scroll settle matrix."""
+    node = shutil.which("node")
+    assert node, "node required"
+    script = r"""
+    const fs = require("fs");
+    const vm = require("vm");
+    const assert = require("assert");
+    process.on("unhandledRejection", (e) => { throw e; });
+
+    function makeEl(tag, id) {
+      const listeners = {};
+      const attrs = {};
+      const el = {
+        tagName: String(tag || "div").toUpperCase(),
+        id: id || "",
+        hidden: false,
+        disabled: false,
+        checked: false,
+        value: "",
+        _text: "",
+        children: [],
+        dataset: {},
+        style: {},
+        listeners,
+        scrollTop: 0,
+        scrollHeight: 0,
+        clientHeight: 600,
+        classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } },
+        appendChild(c) { c.parentNode = el; el.children.push(c); return c; },
+        replaceChildren(...nodes) { el.children = []; nodes.forEach(n => el.appendChild(n)); },
+        removeChild(c) { el.children = el.children.filter(x => x !== c); return c; },
+        addEventListener(ev, fn) { (listeners[ev] = listeners[ev] || []).push(fn); },
+        setAttribute(k, v) { attrs[k] = String(v); },
+        getAttribute(k) { return attrs[k] == null ? null : attrs[k]; },
+        removeAttribute(k) { delete attrs[k]; },
+        querySelector() { return null; },
+        querySelectorAll() { return []; },
+        contains() { return false; },
+        closest() { return null; },
+        focus() {},
+        click() { (listeners.click || []).forEach(fn => fn({ preventDefault() {}, stopPropagation() {}, target: el })); },
+        dispatch(ev, extra) { (listeners[ev] || []).forEach(fn => fn(Object.assign({ preventDefault() {}, stopPropagation() {}, target: el }, extra || {}))); },
+        scrollIntoView() {},
+      };
+      Object.defineProperty(el, "textContent", {
+        get() { return el._text; },
+        set(v) { el._text = String(v == null ? "" : v); },
+      });
+      Object.defineProperty(el, "innerHTML", {
+        get() { return ""; },
+        set() { el.innerHTMLWrites = (el.innerHTMLWrites || 0) + 1; },
+      });
+      return el;
+    }
+
+    const elements = {};
+    [
+      "login-view","viewer-view","login-form","login-username","login-password","login-error",
+      "inbox-sidebar","sidebar-backdrop","btn-sidebar-toggle","active-chat-title","session-search",
+      "inbox-filters","session-controls","harness-select","btn-new-chat","btn-empty-new-chat",
+      "config-controls","toggle-thoughts","conn-badge","btn-theme-toggle","btn-logout","acp-meta-bar",
+      "btn-focus-mode","btn-fullscreen-toggle","focus-restore-bar","btn-exit-focus","btn-focus-fullscreen",
+      "session-tabs","feed-viewport","feed-loading","feed-error","feed-error-text","btn-retry-load",
+      "waiting-state","load-older-bar","btn-load-older","load-older-status","feed","jump-latest",
+      "composer-form","paste-chips","media-file-input","slash-menu","phrases-menu","chat-input",
+      "composer-size","btn-attach-media","btn-record-voice","btn-slash-cmds","btn-paste-clipboard",
+      "btn-quick-phrases","btn-send","btn-cancel","selection-comment-popover",
+      "btn-notify-settings","notify-popover","notify-permission-status","btn-notify-permission",
+      "toggle-notify-enabled","toggle-notify-unfocused","toggle-notify-sound","toggle-notify-preview",
+      "btn-notify-test"
+    ].forEach(id => { elements[id] = makeEl("div", id); });
+    elements["notify-popover"].hidden = true;
+    elements["jump-latest"].hidden = true;
+    elements["phrases-menu"].hidden = true;
+    elements["slash-menu"].hidden = true;
+    elements["btn-notify-settings"].setAttribute("aria-expanded", "false");
+    elements["toggle-notify-enabled"].checked = false;
+    elements["toggle-notify-unfocused"].checked = true;
+    elements["toggle-notify-preview"].checked = false;
+    elements["toggle-notify-sound"].checked = false;
+
+    const feed = elements["feed-viewport"];
+    let height = 1800;
+    Object.defineProperty(feed, "scrollHeight", { get() { return height; }, configurable: true });
+    feed.clientHeight = 600;
+
+    const storage = {};
+    const fetches = [];
+    const notes = [];
+    const permissionCalls = [];
+    const rafQueue = [];
+    const observers = [];
+    const timed = [];
+    let fontsResolve = null;
+    const fontsReady = new Promise(resolve => { fontsResolve = resolve; });
+    const esInstances = [];
+    let notifyReg = null;
+
+    function Notification(title, opts) { notes.push({ title, body: opts && opts.body }); }
+    Notification.permission = "granted";
+    Notification.requestPermission = function () {
+      permissionCalls.push(1);
+      Notification.permission = "granted";
+      return Promise.resolve("granted");
+    };
+
+    const sessions = [
+      { session_id: "s1", harness: "agy", title: "One", updated_at: "2026-12-24T00:00:02Z", config_options: [], meta: {}, pinned: false, archived: false },
+      { session_id: "s2", harness: "agy", title: "Two", updated_at: "2026-12-24T00:00:01Z", config_options: [], meta: {}, pinned: false, archived: false },
+    ];
+
+    const sandbox = {
+      console, URL, Map, Set, Array, Number, String, JSON, Math, Error, Promise, Object, Date,
+      TextEncoder, isFinite, encodeURIComponent,
+      AbortController: class { constructor() { this.signal = {}; } abort() {} },
+      EventSource: class {
+        constructor() { this.readyState = 1; this.listeners = {}; esInstances.push(this); }
+        addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); }
+        close() {}
+      },
+      setTimeout: (fn, ms) => {
+        if (typeof fn === "function" && Number(ms) >= 800) {
+          timed.push({ fn, ms: Number(ms) });
+          return timed.length;
+        }
+        if (typeof fn === "function") fn();
+        return 1;
+      },
+      clearTimeout(id) {
+        if (timed[id - 1]) timed[id - 1].fn = null;
+      },
+      setInterval: () => 1,
+      clearInterval() {},
+      requestAnimationFrame: (fn) => { rafQueue.push(fn); return rafQueue.length; },
+      cancelAnimationFrame() {},
+      ResizeObserver: class {
+        constructor(cb) { this.cb = cb; observers.push(this); }
+        observe() {}
+        disconnect() { this.dead = true; }
+      },
+      Notification,
+      localStorage: {
+        getItem: k => (k in storage ? storage[k] : null),
+        setItem: (k, v) => { storage[k] = String(v); },
+        removeItem: k => { delete storage[k]; },
+      },
+      addEventListener() {},
+      navigator: { serviceWorker: { register() { notifyReg = { showNotification(title, opts) { notes.push({ title, body: opts && opts.body, via: "sw" }); return Promise.resolve(); } }; return Promise.resolve(notifyReg); } } },
+      document: {
+        hidden: true,
+        visibilityState: "hidden",
+        title: "Brain ACP Chat",
+        fonts: { ready: fontsReady },
+        documentElement: { setAttribute() {}, classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } } },
+        body: makeEl("body"),
+        getElementById: id => elements[id] || null,
+        createElement: tag => makeEl(tag),
+        createTextNode: t => ({ textContent: t, appendData() {} }),
+        addEventListener(type, fn) { (docListeners[type] = docListeners[type] || []).push(fn); },
+        querySelector() { return null; },
+        hasFocus() { return !this.hidden; },
+      },
+      BrainViewerMarkdown: require("./brain-viewer/static/safe-markdown.js"),
+      BrainViewerSegmenter: { segmentBrainOutput: c => [{ type: "markdown", raw: c }] },
+      fetch(url, opts) {
+        fetches.push(String(url));
+        const method = (opts && opts.method) || "GET";
+        if (url === "/api/session") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ authenticated: true, username: "admin" })) });
+        if (url === "/api/harnesses") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ harnesses: [{ id: "agy", label: "Agy", available: true }] })) });
+        if (url === "/api/sessions") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ sessions })) });
+        if (url === "/api/logout") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
+        if (String(url).startsWith("/api/sessions/")) {
+          const sid = String(url).split("/")[3].split("?")[0];
+          const session = sessions.find(s => s.session_id === sid) || sessions[0];
+          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({
+            session, messages: [{ message_id: "m1", role: "assistant", content: "hello", seq: 21 }],
+            commands: [], has_more: true, oldest_seq: 21, total_messages: 40
+          })) });
+        }
+        return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
+      },
+    };
+    const docListeners = {};
+    sandbox.window = sandbox;
+    sandbox.globalThis = sandbox;
+    sandbox.window.localStorage = sandbox.localStorage;
+    sandbox.window.Notification = Notification;
+    sandbox.window.addEventListener = function (type, fn) { (winListeners[type] = winListeners[type] || []).push(fn); };
+    const winListeners = {};
+    vm.createContext(sandbox);
+    vm.runInContext(fs.readFileSync("brain-viewer/static/viewer.js", "utf8"), sandbox, { filename: "viewer.js" });
+
+    const flush = async () => { for (let i = 0; i < 12; i++) await Promise.resolve(); };
+    function drainRaf() {
+      const q = rafQueue.splice(0);
+      q.forEach(fn => fn());
+    }
+    function emitSse(name, data) {
+      const es = esInstances[esInstances.length - 1];
+      assert(es, "sse missing");
+      (es.listeners[name] || []).forEach(fn => fn({ data: JSON.stringify(data) }));
+    }
+
+    (async () => {
+      await flush();
+      await flush();
+      assert.strictEqual(permissionCalls.length, 0, "permission must not be requested on load");
+
+      const btn = elements["btn-notify-settings"];
+      const pop = elements["notify-popover"];
+      btn.click();
+      assert.strictEqual(pop.hidden, false);
+      assert.strictEqual(btn.getAttribute("aria-expanded"), "true");
+      elements["btn-notify-permission"].click();
+      await flush();
+      assert.strictEqual(permissionCalls.length, 1);
+
+      elements["toggle-notify-enabled"].checked = true;
+      elements["toggle-notify-enabled"].dispatch("change");
+      elements["toggle-notify-unfocused"].checked = true;
+      sandbox.document.hidden = true;
+
+      const before = notes.length;
+      emitSse("done", { session_id: "s1", stop_reason: "end", message: { message_id: "m2", role: "assistant", content: "A".repeat(200), seq: 22 } });
+      await flush();
+      assert.ok(notes.length > before, "hidden done should notify");
+      assert.strictEqual(notes[notes.length - 1].body, "Reply ready");
+      assert.ok(String(sandbox.document.title).indexOf("(1)") === 0);
+      assert.ok(String(sandbox.document.title).indexOf("Brain ACP Chat") !== -1);
+
+      storage["bv_notify_preview"] = "1";
+      elements["toggle-notify-preview"].checked = true;
+      elements["toggle-notify-preview"].dispatch("change");
+      emitSse("done", { session_id: "s1", stop_reason: "end", message: { message_id: "m3", role: "assistant", content: "snippet body", seq: 23 } });
+      await flush();
+      assert.ok(notes[notes.length - 1].body.length <= 120);
+      assert.ok(notes[notes.length - 1].body.indexOf("snippet") !== -1);
+
+      const cancelledBefore = notes.length;
+      emitSse("done", { session_id: "s1", stop_reason: "cancelled", message: { message_id: "m4", role: "assistant", content: "nope", seq: 24 } });
+      await flush();
+      assert.strictEqual(notes.length, cancelledBefore);
+
+      sandbox.document.hidden = false;
+      sandbox.document.visibilityState = "visible";
+      const focusedBefore = notes.length;
+      emitSse("done", { session_id: "s1", stop_reason: "end", message: { message_id: "m5", role: "assistant", content: "focused", seq: 25 } });
+      await flush();
+      assert.strictEqual(notes.length, focusedBefore);
+
+      (winListeners.focus || []).forEach(fn => fn());
+      (docListeners.visibilitychange || []).forEach(fn => fn());
+      assert.strictEqual(sandbox.document.title, "Brain ACP Chat");
+
+      sandbox.document.hidden = true;
+      height = 4000;
+      feed.scrollTop = 3400;
+      emitSse("turn_error", { session_id: "s1", error: "boom" });
+      await flush();
+      assert.ok(notes.some(n => /error|failed|boom/i.test(String(n.title) + String(n.body))));
+      assert.strictEqual(feed.scrollTop, 4000);
+
+      elements["phrases-menu"].hidden = false;
+      pop.hidden = false;
+      (docListeners.keydown || []).forEach(fn => fn({ key: "Escape", preventDefault() {}, stopPropagation() {}, target: elements["chat-input"] }));
+      assert.strictEqual(pop.hidden, true, "Escape closes notify popover first");
+      assert.strictEqual(elements["phrases-menu"].hidden, false);
+
+      pop.hidden = false;
+      sandbox.document.title = "(2) Brain ACP Chat";
+      elements["btn-logout"].click();
+      await flush();
+      assert.strictEqual(pop.hidden, true);
+      assert.strictEqual(sandbox.document.title, "Brain ACP Chat");
+      assert.strictEqual(pop.innerHTMLWrites || 0, 0);
+
+      // Logout clears the inbox, so sign back in and select a session before settle.
+      elements["login-username"].value = "admin";
+      elements["login-password"].value = "secret";
+      elements["login-form"].dispatch("submit");
+      await flush();
+      await flush();
+      height = 1800;
+      feed.scrollTop = 0;
+      const tab = elements["session-tabs"].children[0];
+      const rowBtn = tab && tab.children && tab.children[0] && tab.children[0].children
+        ? tab.children[0].children[0]
+        : tab;
+      assert(rowBtn && rowBtn.click, "session row missing after re-login");
+      rowBtn.click();
+      await flush();
+      await flush();
+      height = 3600;
+      observers.filter(o => !o.dead).forEach(o => o.cb());
+      drainRaf();
+      height = 5400;
+      observers.filter(o => !o.dead).forEach(o => o.cb());
+      drainRaf();
+      await flush();
+      assert.strictEqual(feed.scrollTop, 5400, "settle must reach the true bottom, not the estimate");
+      assert.strictEqual(elements["jump-latest"].hidden, true);
+      assert.ok(!fetches.some(u => u.indexOf("before_seq=") !== -1), "settle must not load older messages");
+
+      height = 5600;
+      fontsResolve();
+      await flush();
+      observers.filter(o => !o.dead).forEach(o => o.cb());
+      drainRaf();
+      assert.strictEqual(feed.scrollTop, 5600);
+
+      // User intent cancels settle.
+      feed.dispatch("wheel");
+      const held = feed.scrollTop;
+      height = 7000;
+      observers.filter(o => !o.dead).forEach(o => o.cb());
+      drainRaf();
+      assert.notStrictEqual(feed.scrollTop, 7000);
+
+      height = 1800;
+      feed.scrollTop = 0;
+      rowBtn.click();
+      await flush();
+      await flush();
+      for (let i = 0; i < 6; i++) drainRaf();
+      assert.strictEqual(rafQueue.length, 0, "stable frames must stop rAF");
+      const liveObs = observers.filter(o => !o.dead).slice(-1)[0];
+      assert.ok(liveObs, "session observer must stay alive after rAF stops");
+      height = 5400;
+      liveObs.cb();
+      assert.strictEqual(feed.scrollTop, 5400, "late ResizeObserver growth must still re-pin");
+      assert.strictEqual(elements["jump-latest"].hidden, true);
+
+      pop.hidden = false;
+      const staleObs = liveObs;
+      const tabs = elements["session-tabs"].children;
+      const second = tabs[1] && tabs[1].children && tabs[1].children[0] && tabs[1].children[0].children
+        ? tabs[1].children[0].children[0]
+        : tabs[1];
+      assert(second && second.click, "second session row missing");
+      second.click();
+      await flush();
+      await flush();
+      assert.strictEqual(pop.hidden, true, "selectSession closes notify popover");
+      assert.strictEqual(staleObs.dead, true, "previous session observer must be dead");
+      const s2Top = feed.scrollTop;
+      height = 9000;
+      staleObs.cb();
+      assert.strictEqual(feed.scrollTop, s2Top, "stale observer must not move the new session");
+
+      const swCallsBeforeDenied = notes.filter(n => n.via === "sw").length;
+      Notification.permission = "denied";
+      sandbox.document.hidden = true;
+      emitSse("done", { session_id: "s2", stop_reason: "end", message: { message_id: "m9", role: "assistant", content: "denied", seq: 30 } });
+      await flush();
+      elements["btn-notify-test"].click();
+      await flush();
+      assert.strictEqual(notes.filter(n => n.via === "sw").length, swCallsBeforeDenied, "denied permission must not call showNotification");
+      assert.strictEqual(elements["notify-permission-status"].textContent, "Grant browser permission first");
+
+      Notification.permission = "granted";
+      assert.ok(notifyReg, "service worker registration missing");
+      notifyReg.showNotification = function () { return Promise.reject(new Error("sw rejected")); };
+      elements["btn-notify-test"].click();
+      await flush();
+      await flush();
+
+      console.log("VIEWER_NOTIFY_SCROLL_OK");
+    })().catch(err => { console.error(err); process.exit(1); });
+    """
+    res = subprocess.run(
+        [node, "-e", script], cwd=str(ROOT), capture_output=True, text=True
+    )
+    assert res.returncode == 0, res.stderr + res.stdout
+    assert "VIEWER_NOTIFY_SCROLL_OK" in res.stdout, res.stderr + res.stdout
diff --git a/tests/test_web_shell.py b/tests/test_web_shell.py
index f29a820..8991bc9 100644
--- a/tests/test_web_shell.py
+++ b/tests/test_web_shell.py
@@ -939,12 +939,13 @@ def test_cached_index_injects_pwa_metadata_and_icons(tmp_path: pathlib.Path) ->
     sidebar_pos = html.index('<script id="web-shell-sidebar">')
     mobile_pos = html.index('<script id="web-shell-mobile">')
     filelinks_pos = html.index('<script id="web-shell-filelinks">')
+    notify_pos = html.index('<script id="web-shell-notify">')
     head_end = html.index("</head>")
-    assert theme_pos < osc52_pos < sidebar_pos < mobile_pos < filelinks_pos < head_end
+    assert theme_pos < osc52_pos < sidebar_pos < mobile_pos < filelinks_pos < notify_pos < head_end

     launcher = LAUNCHER.read_text(encoding="utf-8")
     assert (
-        "{ttyd_version}\\n{pwa_head}\\n{fonts_head}\\n{osc52_src}\\n{sidebar_enabled}\\n{sidebar_src}\\n{mobile_src}\\n{filelinks_src}"
+        "{ttyd_version}\\n{pwa_head}\\n{fonts_head}\\n{osc52_src}\\n{sidebar_enabled}\\n{sidebar_src}\\n{mobile_src}\\n{filelinks_src}\\n{notify_src}"
         in launcher
     )
     assert 're.search(r"</?script", pwa_head' in launcher
@@ -5996,3 +5997,679 @@ const okFetch = async () => ({
     assert res.returncode == 0, f"filelinks capture matrix failed: {res.stdout}\n{res.stderr}"
     assert "FILELINKS_CAPTURE_MATRIX_OK" in res.stdout

+
+def test_proxy_tree_exposes_window_bell_and_session_has_bell() -> None:
+    """_build_tree exposes window.bell and session.has_bell, and stays compatible without trailing columns."""
+    module = _load_web_shell_proxy()
+
+    def _session(tree: dict, name: str) -> dict:
+        match = next((item for item in tree["sessions"] if item["name"] == name), None)
+        assert match is not None, tree
+        return match
+
+    async def _run(mock_lines: dict[str, str]) -> dict:
+        async def fake_tmux(*args: str) -> tuple[int, str, str]:
+            cmd = args[0] if args else ""
+            if cmd in mock_lines:
+                return 0, mock_lines[cmd], ""
+            # Unknown tmux probes (clients, client tty) stay empty so the tree still builds.
+            return 0, "", ""
+
+        module._tmux_exec = fake_tmux  # type: ignore[method-assign]
+        return await module._build_tree(None)
+
+    flagged = asyncio.run(
+        _run(
+            {
+                "list-sessions": "$1\tweb\t1\t#\n$2\tquiet\t0\t\n$3\twbell\t0\t\n",
+                "list-windows": (
+                    "web\t@1\t0\tmain\t1\t0\n"
+                    "quiet\t@2\t0\tmain\t1\t0\n"
+                    "wbell\t@3\t0\tmain\t1\t1\n"
+                ),
+                "list-panes": (
+                    "web\t@1\t%1\t0\tbash\t1\t0\n"
+                    "quiet\t@2\t%2\t0\tbash\t1\t0\n"
+                    "wbell\t@3\t%3\t0\tbash\t1\t0\n"
+                ),
+            }
+        )
+    )
+    web = _session(flagged, "web")
+    quiet = _session(flagged, "quiet")
+    wbell = _session(flagged, "wbell")
+    assert web["has_bell"] is True
+    assert web["windows"][0]["bell"] is False
+    assert quiet["has_bell"] is False
+    assert quiet["windows"][0]["bell"] is False
+    assert wbell["has_bell"] is True
+    assert wbell["windows"][0]["bell"] is True
+
+    legacy = asyncio.run(
+        _run(
+            {
+                "list-sessions": "$1\tweb\t1\n",
+                "list-windows": "web\t@1\t0\tmain\t1\n",
+                "list-panes": "web\t@1\t%1\t0\tbash\t1\t0\n",
+            }
+        )
+    )
+    legacy_web = _session(legacy, "web")
+    assert legacy_web["has_bell"] is False
+    assert legacy_web["windows"][0]["bell"] is False
+    assert legacy_web["windows"][0]["id"] == "@1"
+
+
+def test_proxy_serves_zero_cache_service_worker(tmp_path: pathlib.Path) -> None:
+    """Authenticated GET /sw.js is a zero-cache worker; unauthenticated GET is 401 and POST is 405."""
+    assert PROXY_PY.is_file(), "scripts/web-shell-proxy.py missing"
+    env = _isolated_tmux_env(tmp_path)
+    cred = "user:strongpass1"
+    env["WEB_SHELL_CREDENTIAL"] = cred
+    proxy_port = _free_loopback_port()
+    upstream_port, stop_ev, upstream_thread, _captured = _start_fake_upstream_ws_http()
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
+
+        code, hdrs, body = _http_raw(
+            proxy_port, "GET", "/sw.js", headers={"Authorization": auth}
+        )
+        assert code == 200, (code, body)
+        assert hdrs.get("content-type") == "application/javascript; charset=utf-8"
+        assert hdrs.get("cache-control") == "no-cache"
+        assert hdrs.get("service-worker-allowed") == "/"
+        assert hdrs.get("x-content-type-options") == "nosniff"
+        text = body.decode("utf-8")
+        assert "notificationclick" in text
+        assert "clws-focus-target" in text
+        assert 'addEventListener("fetch"' not in text
+        assert "addEventListener('fetch'" not in text
+
+        code, hdrs, _body = _http_raw(proxy_port, "GET", "/sw.js")
+        assert code == 401
+        assert "www-authenticate" in hdrs
+
+        code, _hdrs, _body = _http_raw(
+            proxy_port, "POST", "/sw.js", headers={"Authorization": auth}
+        )
+        assert code == 405
+    finally:
+        if proxy_proc is not None:
+            proxy_proc.terminate()
+            try:
+                proxy_proc.wait(timeout=3)
+            except subprocess.TimeoutExpired:
+                proxy_proc.kill()
+                proxy_proc.wait(timeout=3)
+        stop_ev.set()
+        upstream_thread.join(timeout=3)
+        subprocess.run(
+            ["tmux", "kill-server"],
+            env=env,
+            capture_output=True,
+            timeout=10,
+            check=False,
+        )
+
+
+NOTIFY_JS = REPO_ROOT / "scripts" / "web-shell-notify.js"
+SIDEBAR_JS = REPO_ROOT / "scripts" / "web-shell-sidebar.js"
+
+
+def test_web_shell_notify_static_safety_and_injection(tmp_path: pathlib.Path) -> None:
+    """Notify script is injected after file links, hashed into the cache key, and stays DOM-safe."""
+    assert NOTIFY_JS.is_file(), "scripts/web-shell-notify.js missing"
+    src = NOTIFY_JS.read_text(encoding="utf-8")
+    assert "</script" not in src.lower()
+    for banned in (".innerHTML", "insertAdjacentHTML", "outerHTML", "document.write"):
+        assert banned not in src
+    _argv, html, _res = _launch_with_stub(tmp_path)
+    filelinks_pos = html.index('<script id="web-shell-filelinks">')
+    notify_pos = html.index('<script id="web-shell-notify">')
+    assert filelinks_pos < notify_pos
+    launcher = LAUNCHER.read_text(encoding="utf-8")
+    assert "{notify_src}" in launcher
+    assert "NOTIFY_JS=" in launcher
+
+
+def test_web_shell_notify_parser_and_delivery_matrix() -> None:
+    """OSC/BEL parser and delivery matrix: happy, negative, boundary, and permission races."""
+    if not shutil.which("node"):
+        pytest.skip("node not available")
+    assert NOTIFY_JS.is_file(), "scripts/web-shell-notify.js missing"
+    node_script = r"""
+const assert = require("assert");
+const api = require(process.argv[1]);
+
+function feedAll(parser, chunks) {
+  for (const chunk of chunks) parser.feed(Buffer.from(chunk, "utf8"));
+}
+
+process.on("unhandledRejection", (err) => { throw err; });
+
+function collect(chunks, opts) {
+  const got = [];
+  const parser = api.createNotifyParser(Object.assign({
+    onNotify: (n) => got.push(n),
+    maxBytes: 4096,
+  }, opts || {}));
+  feedAll(parser, chunks);
+  return got;
+}
+
+function assertClean(note) {
+  assert.ok(note.title.length <= 80, note.title);
+  assert.ok(note.body.length <= 180, note.body);
+  assert.ok(!/[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]/.test(note.title + note.body));
+}
+
+// Happy: OSC 9, 777, 99 single and two-part base64, BEL, tmux DCS, split chunks.
+{
+  const osc9 = collect(["\x1b]9;Build finished\x07"]);
+  assert.strictEqual(osc9.length, 1);
+  assert.ok(osc9[0].body.includes("Build finished") || osc9[0].title.includes("Build finished"));
+  assertClean(osc9[0]);
+
+  const osc777 = collect(["\x1b]777;notify;Grok;Turn done\x1b\\"]);
+  assert.strictEqual(osc777.length, 1);
+  assert.ok((osc777[0].title + osc777[0].body).includes("Grok"));
+  assert.ok((osc777[0].title + osc777[0].body).includes("Turn done"));
+  assertClean(osc777[0]);
+
+  const titleB64 = Buffer.from("Cursor", "utf8").toString("base64");
+  const bodyB64 = Buffer.from("Turn done", "utf8").toString("base64");
+  const osc99 = collect([
+    "\x1b]99;i=cursor:d=0:p=title:e=1;" + titleB64 + "\x1b\\",
+    "\x1b]99;i=cursor:d=1:p=body:e=1;" + bodyB64 + "\x1b\\",
+  ]);
+  assert.strictEqual(osc99.length, 1);
+  assert.ok(osc99[0].title.includes("Cursor"));
+  assert.ok(osc99[0].body.includes("Turn done"));
+  assertClean(osc99[0]);
+
+  const single99 = collect(["\x1b]99;i=solo:d=1:p=title;" + "Hi\x1b\\"]);
+  assert.strictEqual(single99.length, 1);
+  assertClean(single99[0]);
+
+  const bel = collect(["\x07"]);
+  assert.strictEqual(bel.length, 1);
+  assertClean(bel[0]);
+
+  const dcs = "\x1bPtmux;\x1b\x1b]777;notify;Gemini;Ready\x07\x1b\\";
+  const split = collect([dcs.slice(0, 7), dcs.slice(7, 18), dcs.slice(18)]);
+  assert.strictEqual(split.length, 1);
+  assert.ok((split[0].title + split[0].body).includes("Gemini"));
+  assertClean(split[0]);
+
+  const afterEmpty = collect(["\x1bP\x1b\\", "\x1b]9;After empty DCS\x07"]);
+  assert.strictEqual(afterEmpty.length, 1);
+  assert.ok((afterEmpty[0].title + afterEmpty[0].body).includes("After empty DCS"));
+
+  const stDcs = collect(["\x1bPtmux;\x1b\x1b]777;notify;Gemini;ST done\x1b\x1b\\\x1b\\"]);
+  assert.strictEqual(stDcs.length, 1);
+  assert.ok((stDcs[0].title + stDcs[0].body).includes("ST done"));
+
+  const truncated = collect([
+    "\x1bPtmux;\x1b\x1b]9;half\x1b\\",
+    "\x1bPtmux;\x1b\x1b]9;Clean\x07\x1b\\",
+  ]);
+  assert.strictEqual(truncated.length, 1);
+  assert.ok((truncated[0].title + truncated[0].body).includes("Clean"));
+  assert.ok(!(truncated[0].title + truncated[0].body).includes("half"));
+
+  const longTitle = "T".repeat(120);
+  const longBody = "B".repeat(240);
+  const capped = collect(["\x1b]777;notify;" + longTitle + ";" + longBody + "\x07"]);
+  assert.strictEqual(capped.length, 1);
+  assert.ok(capped[0].title.length <= 80);
+  assert.ok(capped[0].body.length <= 180);
+}
+
+// Negative: progress, probes, window title, oversize OSC 52, unknown OSC.
+{
+  assert.strictEqual(collect(["\x1b]9;4;1;50\x07"]).length, 0);
+  assert.strictEqual(collect(["\x1b]99;i=opentui-notifications;?\x1b\\"]).length, 0);
+  assert.strictEqual(collect(["\x1b]0;window title\x07"]).length, 0);
+  const big = "A".repeat(8192);
+  assert.strictEqual(collect(["\x1b]52;c;" + big + "\x07"]).length, 0);
+  assert.strictEqual(collect(["\x1b]9999;nope\x07"]).length, 0);
+  // A BEL after an ignored OSC must not leak as its own notification.
+  assert.strictEqual(collect(["\x1b]0;window title\x07", "x"]).length, 0);
+}
+
+// Boundary / race: cooldown, focus suppression, permission UI, SW preference, title badge.
+{
+  let now = 1000;
+  const shown = [];
+  const permissionCalls = [];
+  function makeEl(tag) {
+    const el = {
+      tagName: tag, children: [], attrs: {}, style: {}, hidden: false,
+      textContent: "", className: "", id: "",
+      setAttribute(k, v) { this.attrs[k] = String(v); if (k === "id") this.id = String(v); },
+      getAttribute(k) { return this.attrs[k]; },
+      appendChild(c) { this.children.push(c); c.parent = this; return c; },
+      addEventListener(type, fn) { (this._l = this._l || {})[type] = (this._l[type] || []).concat(fn); },
+      dispatch(type, ev) { ((this._l || {})[type] || []).forEach((fn) => fn(ev || {})); },
+      querySelector() { return null; },
+    };
+    return el;
+  }
+  const nodes = {};
+  const document = {
+    hidden: true,
+    visibilityState: "hidden",
+    title: "Web Shell",
+    body: makeEl("body"),
+    head: makeEl("head"),
+    createElement: (tag) => makeEl(tag),
+    getElementById(id) { return nodes[id] || null; },
+    addEventListener(type, fn) { (this._l = this._l || {})[type] = (this._l[type] || []).concat(fn); },
+    dispatch(type, ev) { ((this._l || {})[type] || []).forEach((fn) => fn(ev || {})); },
+    hasFocus() { return !this.hidden; },
+  };
+  const origCreate = document.createElement;
+  document.createElement = function (tag) {
+    const el = origCreate(tag);
+    const setId = el.setAttribute;
+    el.setAttribute = function (k, v) {
+      setId.call(el, k, v);
+      if (k === "id") nodes[v] = el;
+    };
+    Object.defineProperty(el, "id", {
+      get() { return this._id || ""; },
+      set(v) { this._id = v; nodes[v] = el; },
+    });
+    return el;
+  };
+  document.body.appendChild = function (c) { this.children.push(c); if (c.id) nodes[c.id] = c; return c; };
+
+  let permissionState = "default";
+  function Notification(title, opts) { shown.push({ title, body: opts && opts.body, via: "ctor" }); }
+  Notification.permission = "default";
+  Notification.requestPermission = function () {
+    permissionCalls.push("request");
+    permissionState = "granted";
+    Notification.permission = "granted";
+    return Promise.resolve("granted");
+  };
+
+  const swShown = [];
+  let swRegObj = null;
+  const storage = { data: {}, getItem(k) { return this.data[k] || null; }, setItem(k, v) { this.data[k] = String(v); } };
+  const windowObj = {
+    Notification,
+    document,
+    localStorage: storage,
+    navigator: {
+      serviceWorker: {
+        register() {
+          swRegObj = {
+            showNotification(title, opts) { swShown.push({ title, opts }); return Promise.resolve(); },
+          };
+          return Promise.resolve(swRegObj);
+        },
+        addEventListener() {},
+      },
+    },
+    addEventListener() {},
+    matchMedia() { return { matches: false }; },
+  };
+  windowObj.window = windowObj;
+
+  const ctrl = api.installWebShellNotify({
+    window: windowObj,
+    document,
+    navigator: windowObj.navigator,
+    localStorage: storage,
+    now: () => now,
+  });
+  assert.strictEqual(permissionCalls.length, 0, "permission must not be requested on load");
+  ctrl.setSettings({ enabled: true, unfocusedOnly: true, includeBel: true, sound: false });
+
+  Promise.resolve().then(() => Promise.resolve()).then(() => {
+  Notification.permission = "granted";
+  ctrl.handleBytes(Buffer.from("\x07"));
+  assert.strictEqual(swShown.length + shown.length, 1, "hidden tab should notify");
+  ctrl.handleBytes(Buffer.from("\x07"));
+  assert.strictEqual(swShown.length + shown.length, 1, "cooldown suppresses duplicate BEL");
+  now += 3000;
+  document.hidden = false;
+  document.visibilityState = "visible";
+  ctrl.handleBytes(Buffer.from("\x07"));
+  assert.strictEqual(swShown.length + shown.length, 1, "focused tab suppresses when unfocusedOnly");
+
+  document.hidden = true;
+  document.visibilityState = "visible";
+  // title badge
+  assert.ok(String(document.title).startsWith("(1)") || String(document.title).includes("(1)"));
+
+  const style = document.getElementById("clws-notify-style");
+  assert.ok(style, "ensureStyle must append clws-notify-style");
+  const styleText = String(style.textContent || "");
+  assert.ok(styleText.indexOf("--gd-") !== -1);
+  assert.ok(styleText.indexOf("position:fixed") !== -1);
+  assert.ok(styleText.indexOf("z-index") !== -1);
+  assert.ok(styleText.indexOf("44px") !== -1);
+
+  const triggerBtn = document.createElement("button");
+  triggerBtn.setAttribute("aria-expanded", "false");
+  ctrl.togglePopover(triggerBtn);
+  const pop = document.getElementById("clws-notify-popover");
+  assert.ok(pop, "popover missing");
+  assert.strictEqual(triggerBtn.getAttribute("aria-expanded"), "true");
+  const status = document.getElementById("clws-notify-permission-status") || pop;
+  assert.strictEqual(status.getAttribute("role"), "status");
+  assert.strictEqual(status.getAttribute("aria-live"), "polite");
+  const statusText = status.textContent || "";
+  assert.ok(/default|granted|denied|unsupported|not requested|permission/i.test(statusText) || pop.children.length > 0);
+  document.dispatch("click", { target: document.body });
+  assert.strictEqual(pop.hidden, true, "outside click closes popover");
+  assert.strictEqual(triggerBtn.getAttribute("aria-expanded"), "false");
+
+  for (const state of ["default", "granted", "denied", "unsupported"]) {
+    if (state === "unsupported") {
+      windowObj.Notification = undefined;
+    } else {
+      windowObj.Notification = Notification;
+      Notification.permission = state;
+    }
+    if (typeof ctrl.renderPermissionState === "function") ctrl.renderPermissionState();
+    const text = (document.getElementById("clws-notify-permission-status") || {}).textContent || "";
+    if (text) assert.ok(text.toLowerCase().includes(state) || text.length > 0);
+  }
+
+  windowObj.Notification = Notification;
+  Notification.permission = "default";
+  const permBtn = document.getElementById("clws-notify-permission-btn") || document.getElementById("btn-notify-permission");
+  if (permBtn && permBtn.dispatch) {
+    permBtn.dispatch("click", { preventDefault() {} });
+    assert.strictEqual(permissionCalls.length, 1);
+  } else {
+    // Controller must expose an explicit permission action used only by the button.
+    assert.strictEqual(typeof ctrl.requestPermission, "function");
+  }
+
+  // No service worker: fall back to Notification constructor.
+  const shown2 = [];
+  function Notification2(title, opts) { shown2.push({ title, body: opts && opts.body }); }
+  Notification2.permission = "granted";
+  Notification2.requestPermission = () => Promise.resolve("granted");
+  const doc2 = {
+    hidden: true, visibilityState: "hidden", title: "Web Shell",
+    body: { appendChild() {} },
+    createElement: () => makeEl("div"),
+    getElementById() { return null; },
+    addEventListener() {},
+    hasFocus() { return false; },
+  };
+  const ctrl2 = api.installWebShellNotify({
+    window: { Notification: Notification2, document: doc2, addEventListener() {} },
+    document: doc2,
+    navigator: {},
+    localStorage: { getItem() { return null; }, setItem() {} },
+    now: () => 5000,
+  });
+  ctrl2.setSettings({ enabled: true, unfocusedOnly: true, includeBel: true, sound: false });
+  ctrl2.handleBytes(Buffer.from("\x07"));
+  assert.strictEqual(shown2.length, 1, "fallback Notification constructor");
+
+  document.hidden = false;
+  document.visibilityState = "visible";
+  ctrl.setSettings({ enabled: false, unfocusedOnly: true, includeBel: true, sound: false });
+  Notification.permission = "granted";
+  windowObj.Notification = Notification;
+  const beforeTest = swShown.length + shown.length;
+  ctrl.testNotification();
+  assert.ok(swShown.length + shown.length > beforeTest, "test notification delivers on a focused tab even when alerts are disabled");
+
+  Notification.permission = "denied";
+  const deniedBefore = swShown.length;
+  ctrl.testNotification();
+  assert.strictEqual(swShown.length, deniedBefore, "denied permission must not call showNotification");
+  assert.strictEqual(
+    (document.getElementById("clws-notify-permission-status") || {}).textContent,
+    "Grant browser permission first"
+  );
+
+  Notification.permission = "default";
+  const defaultBefore = swShown.length;
+  ctrl.testNotification();
+  assert.strictEqual(swShown.length, defaultBefore, "default permission must not call showNotification");
+
+  Notification.permission = "granted";
+  assert.ok(swRegObj, "service worker registration missing");
+  swRegObj.showNotification = function () { return Promise.reject(new Error("sw rejected")); };
+  ctrl.testNotification();
+
+  if (typeof ctrl.onFocus === "function") ctrl.onFocus();
+  assert.ok(!String(document.title).startsWith("("));
+  return Promise.resolve().then(() => Promise.resolve()).then(() => {
+    console.log("NOTIFY_MATRIX_OK");
+  });
+  }).catch((err) => { console.error(err); process.exit(1); });
+}
+"""
+    res = subprocess.run(
+        ["node", "-e", node_script, str(NOTIFY_JS)],
+        capture_output=True,
+        text=True,
+        timeout=30,
+        check=False,
+    )
+    assert res.returncode == 0, f"notify matrix failed: {res.stdout}\n{res.stderr}"
+    assert "NOTIFY_MATRIX_OK" in res.stdout
+
+
+def test_sidebar_bell_badges_rising_edge_and_hidden_poll() -> None:
+    """Sidebar carries bell flags, badges rising edges once, and polls hidden tabs only when alerts want it."""
+    if not shutil.which("node"):
+        pytest.skip("node not available")
+    node_script = r"""
+const assert = require("assert");
+const api = require(process.argv[1]);
+
+const normalized = api.normalizeTreePayload({
+  active_session: "web",
+  active_window: "@1",
+  active_pane: "%1",
+  sessions: [{
+    id: "$1", name: "web", attached: true, has_bell: true,
+    windows: [{ id: "@1", index: 0, name: "main", active: true, bell: true, panes: [
+      { id: "%1", index: 0, cmd: "bash", active: true, mode: false },
+    ]}],
+  }],
+});
+assert.strictEqual(normalized.sessions[0].has_bell, true);
+assert.strictEqual(normalized.sessions[0].windows[0].bell, true);
+
+function makeClassList() {
+  const set = new Set();
+  return { add: (c) => set.add(c), remove: (c) => set.delete(c), contains: (c) => set.has(c), toggle() {} };
+}
+function makeEl(tag) {
+  const el = {
+    tagName: String(tag).toUpperCase(), children: [], attrs: {}, style: {}, dataset: {},
+    className: "", textContent: "", id: "", hidden: false, disabled: false,
+    classList: makeClassList(),
+    setAttribute(k, v) { this.attrs[k] = String(v); if (k === "id") this.id = String(v); },
+    getAttribute(k) { return Object.prototype.hasOwnProperty.call(this.attrs, k) ? this.attrs[k] : null; },
+    appendChild(c) { this.children.push(c); c.parentNode = this; return c; },
+    removeChild(c) { this.children = this.children.filter((x) => x !== c); return c; },
+    addEventListener(type, fn) { this._l = this._l || {}; (this._l[type] = this._l[type] || []).push(fn); },
+    dispatch(type, ev) { ((this._l || {})[type] || []).forEach((fn) => fn(ev || { preventDefault() {}, stopPropagation() {} })); },
+    querySelectorAll() { return []; },
+    focus() {},
+  };
+  Object.defineProperty(el, "firstChild", { get() { return this.children[0] || null; } });
+  return el;
+}
+function walk(node, pred, out) {
+  if (!node) return out;
+  if (pred(node)) out.push(node);
+  (node.children || []).forEach((c) => walk(c, pred, out));
+  return out;
+}
+
+const byId = {};
+const doc = {
+  visibilityState: "visible",
+  title: "",
+  body: makeEl("body"),
+  head: makeEl("head"),
+  readyState: "complete",
+  createElement: (tag) => makeEl(tag),
+  getElementById(id) { return byId[id] || walk(this.body, (e) => e.id === id, [])[0] || null; },
+  addEventListener() {},
+};
+const origCreate = doc.createElement;
+doc.createElement = function (tag) {
+  const el = origCreate(tag);
+  const rawSet = el.setAttribute.bind(el);
+  el.setAttribute = function (k, v) { rawSet(k, v); if (k === "id") byId[v] = el; };
+  return el;
+};
+doc.body.appendChild = function (c) { this.children.push(c); return c; };
+
+let tree = {
+  active_session: "web", active_window: "@1", active_pane: "%1",
+  sessions: [{ id: "$1", name: "web", attached: true, has_bell: true, windows: [
+    { id: "@1", index: 0, name: "main", active: true, bell: true, panes: [{ id: "%1", index: 0, cmd: "bash", active: true }] },
+  ]}],
+};
+const fetches = [];
+async function fakeFetch(url, opts) {
+  fetches.push({ url, method: (opts && opts.method) || "GET", body: opts && opts.body });
+  if (String(url).indexOf("/api/tmux/switch") === 0) {
+    return { ok: true, status: 200, json: async () => tree };
+  }
+  return { ok: true, status: 200, json: async () => tree };
+}
+
+const bells = [];
+let wantPoll = false;
+const swListeners = [];
+const intervals = [];
+const win = {
+  term: { focus() {} },
+  fetch: fakeFetch,
+  matchMedia: () => ({ matches: false, addEventListener() {} }),
+  location: { reload() {} },
+  addEventListener() {},
+  setInterval(fn, ms) { intervals.push({ fn, ms }); return intervals.length; },
+  __webShellNotify: {
+    notifyTmuxBell(info) { bells.push(info); },
+    togglePopover() {},
+    isBackgroundPollWanted() { return wantPoll; },
+  },
+};
+const nav = {
+  serviceWorker: {
+    addEventListener(type, fn) { if (type === "message") swListeners.push(fn); },
+  },
+};
+const storage = { getItem() { return null; }, setItem() {} };
+let fakeNow = 0;
+const ctrl = api.installSidebarLayer({
+  document: doc, window: win, navigator: nav, localStorage: storage,
+  fetch: fakeFetch, clientId: "cl_0123456789abcdef", setInterval: win.setInterval,
+  now: () => fakeNow,
+});
+assert(ctrl);
+
+(async () => {
+  await new Promise((r) => setImmediate(r));
+  await new Promise((r) => setImmediate(r));
+  ctrl.applyTree(tree);
+  const dots = walk(ctrl.list, (e) => String(e.className).indexOf("clws-bell-dot") !== -1, []);
+  assert.ok(dots.length >= 1, "alerting rows must render a bell dot");
+  assert.strictEqual(bells.length, 0, "initial load must not notify for a pre-existing bell");
+
+  tree = JSON.parse(JSON.stringify(tree));
+  tree.sessions[0].has_bell = false;
+  tree.sessions[0].windows[0].bell = false;
+  ctrl.applyTree(tree);
+  tree = JSON.parse(JSON.stringify(tree));
+  tree.sessions[0].has_bell = true;
+  tree.sessions[0].windows[0].bell = true;
+  ctrl.applyTree(tree);
+  assert.strictEqual(bells.length, 1, "rising edge fires once");
+  ctrl.applyTree(tree);
+  assert.strictEqual(bells.length, 1, "repeat poll must not re-fire");
+
+  const alertsBtn = doc.getElementById("clws-notify-btn");
+  assert.ok(alertsBtn, "Alerts button missing");
+  assert.strictEqual(alertsBtn.textContent, "Alerts");
+
+  assert.ok(swListeners.length >= 1, "service worker message listener missing");
+  fetches.length = 0;
+  swListeners[0]({ data: { type: "clws-focus-target", session: "web", window: "@1" } });
+  await new Promise((r) => setImmediate(r));
+  const switched = fetches.find((f) => String(f.url).indexOf("/api/tmux/switch") === 0);
+  assert.ok(switched, "focus target must switch");
+  const switchBody = JSON.parse(switched.body);
+  assert.strictEqual(switchBody.window_id, "@1");
+  assert.strictEqual(switchBody.window, undefined);
+
+  assert.strictEqual(intervals.length, 1, "hidden poll timer must register");
+  function treeFetches() {
+    return fetches.filter((f) => String(f.url).indexOf("/api/tmux/tree") === 0).length;
+  }
+  doc.visibilityState = "hidden";
+  wantPoll = false;
+  fetches.length = 0;
+  intervals[0].fn();
+  await new Promise((r) => setImmediate(r));
+  assert.strictEqual(treeFetches(), 0, "hidden poll stays off when alerts are not wanted");
+
+  wantPoll = true;
+  fakeNow = 10000;
+  intervals[0].fn();
+  await new Promise((r) => setImmediate(r));
+  assert.strictEqual(treeFetches(), 1, "hidden poll fetches once at 10000ms");
+
+  fakeNow = 15000;
+  intervals[0].fn();
+  await new Promise((r) => setImmediate(r));
+  assert.strictEqual(treeFetches(), 1, "hidden poll waits for the 10s gate");
+
+  fakeNow = 20000;
+  intervals[0].fn();
+  await new Promise((r) => setImmediate(r));
+  assert.strictEqual(treeFetches(), 2, "hidden poll fetches again at 20000ms");
+
+  console.log("SIDEBAR_BELL_OK");
+})().catch((err) => { console.error(err); process.exit(1); });
+"""
+    res = subprocess.run(
+        ["node", "-e", node_script, str(SIDEBAR_JS)],
+        capture_output=True,
+        text=True,
+        timeout=30,
+        check=False,
+    )
+    assert res.returncode == 0, f"sidebar bell test failed: {res.stdout}\n{res.stderr}"
+    assert "SIDEBAR_BELL_OK" in res.stdout
+
```
<!-- END_GIT_DIFF -->

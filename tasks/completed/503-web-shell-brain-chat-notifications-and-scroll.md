# Task 503: Web Shell and Brain Chat notifications and scroll

**File:** `tasks/completed/503-web-shell-brain-chat-notifications-and-scroll.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-24T20:43:28Z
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
- [x] Closure Step 1: inspect closure gate, log relayed verdicts, verify AC and DoD
- [x] Closure Step 2: set status closed, rewrite File header, move to completed
- [x] Closure Step 3: lint_task_file passed and staged set is only this task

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

## Closure

Closure gate inspection: `AGENTS.md` and `docs/conventions.md` name no additional full-suite closure test command beyond the recorded Round 2 evidence (`tests/test_web_shell.py` 123 passed, `tests/test_brain_viewer.py` 37 passed, `python3 scripts/check_docs_sync.py` OK, syntax checks OK). No extra suite was invented or run.
Every `## Acceptance Criteria` and `## Definition of Done` checkbox is checked.

- `2026-12-24T21:33:29+01:00` — External Brain `[QA Engineer]` Round 3: `VERDICT: QA_PASSED` (`V1`–`V7` verified closed; `tests/test_web_shell.py` 123 passed, `tests/test_brain_viewer.py` 37 passed, `docs-sync: OK`).
- `2026-12-24T21:38:07+01:00` — External Brain `[Code Reviewer]` Final Review: `PO_REVIEW_PENDING` (0 blockers, 0 should-fix, 0 nits).
- `2026-12-24T21:40:01+01:00` — Manager PO Closure Approval: `Approved for closure`.
- `2026-12-24T21:42:00+01:00` — Manager Hands-chat standalone literal: `Approved for closure`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `3e40c62ea23a046e699f40569ed127549f68ce19`
<!-- END_GIT_DIFF -->

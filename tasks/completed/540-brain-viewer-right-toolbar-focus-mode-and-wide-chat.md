# Task 540: Brain Viewer Right Toolbar, Focus Mode, and Wide Chat Layout

**File:** `tasks/qa/540-brain-viewer-right-toolbar-focus-mode-and-wide-chat.md`
**Source:** manager
**Type:** improvement
**Status:** in-progress
**Submitted:** 2026-12-29T14:11:18Z
**Started:** 2026-12-29T14:00:07Z
**Estimate:** 2h
**Deadline:** 2026-12-31
**Depends on:** [539]

## Goal

Move the `brain-viewer` top toolbar to a clean, responsive collapsible right-hand rail, add a reading/focus mode toggle, widen the chat/Markdown render column, and trim excessive outer empty padding.

## Manager's Notes

- Confirmed in D2: `"make sure it responsive, and good focus mode for reading, and use enough width with less empty spaces"`.
- Runs after Task 539 so deleted relay controls are not restyled.
- Must obey `DESIGN.md` tokens (`--gd-*`), WCAG 2.2 AA (`>=24x24px` interactive targets, `44px` on coarse touch, focus-not-obscured, RTL safety).
- Verify via `browser-qa` headless Chromium across desktop and mobile widths.

## Local TODOs

- [x] Read `brain-viewer/` static HTML/CSS/JS and `DESIGN.md` tokens
- [x] Move top toolbar controls into a responsive collapsible right-hand rail
- [x] Add/verify reading focus mode toggle (`Alt+Shift+F` and button control)
- [x] Widen chat/Markdown column and trim excessive outer padding while keeping readability
- [x] Verify desktop and mobile layouts, console cleanliness, and a11y via `browser-qa`

## Acceptance Criteria

- [x] Top toolbar lives in a responsive collapsible right-hand rail on desktop and collapses cleanly on narrow/mobile viewports.
- [x] Focus/reading mode hides chrome cleanly with a reachable restore control.
- [x] Chat/Markdown render column uses wider viewport width with reduced outer padding while preserving readable contrast and RTL/LTR BiDi isolation.
- [x] All interactive targets satisfy WCAG 2.2 AA (`>=24x24px`, `44px` coarse touch) using `DESIGN.md` semantic tokens only.
- [x] `browser-qa` headless Chromium verification shows zero console errors and clean responsive snapshots across desktop and mobile widths.

## Verification Evidence

- **RED command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_brain_viewer.py -k "v22 or right_utility_rail or test_ui_uses_cdn_mermaid" -v`
- **RED expected:** non-zero exit before production edits, because assets still use `?v=21` and `#btn-toolbar-toggle` / `#utility-rail` are absent.
- **RED actual:** `3 failed, 47 deselected` (`test_ui_uses_cdn_mermaid_sse_done_turn_error_and_optgroup`, `test_static_assets_v22_and_hidden_login_a11y_css_guard`, `test_node_viewer_js_right_utility_rail_focus_and_wide_chat`). First failures: `assert '?v=22' in index_html` and `assert 'id="btn-toolbar-toggle"' in header_block`.
- **RED exit code:** `1`
- **RED diagnostic (raw after RTK fail):** `uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_brain_viewer.py -k "v22 or right_utility_rail or test_ui_uses_cdn_mermaid" -v --tb=short` exit `1`.
- **Test command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_brain_viewer.py -q`
- **Expected result:** `brain-viewer` unit tests pass and `browser-qa` desktop/mobile verification confirms clean layout with zero console errors.
- **GREEN command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_brain_viewer.py -q`
- **GREEN actual:** `50 passed, 2 warnings`
- **GREEN exit code:** `0`
- **Syntax:** `node --check brain-viewer/static/viewer.js` exit `0`
- **Docs sync:** `python3 scripts/check_docs_sync.py` printed `docs-sync: OK`, exit `0`
- **browser-qa login 1440x900:** accessibility tree showed only Brain ACP Chat, Username, Password, Login. Glyph count `0`, leaked `::before` `0`, `#viewer-view` hidden. Local `?v=22` assets all HTTP 200. Console recorded the known unauthenticated `GET /api/session` 401 probe and no other errors.
- **browser-qa desktop 1440x900:** `#utility-rail` width `52`, right edge `1440`. `#feed` and `.composer-box` max-width `1160px`. Collapse set rail `display:none`, `inert`, `aria-hidden=true`, toggle `aria-expanded=false`. Expand restored the rail. Focus Mode hid sidebar, header, meta bar, and rail; `#focus-restore-bar` stayed visible at `[1331,10,96,38]`; canvas max-width `1320px`. Dark theme rail used `rgb(20, 26, 35)` on `rgb(38, 49, 65)` border. `scrollWidth` equaled `innerWidth`.
- **browser-qa tablet 800x900:** closed rail `aria-expanded=false`, hidden, `inert`. Open rail width `64` at x `736`. Rail buttons and header toggle measured `44x44` or larger. Opening `#btn-sidebar-toggle` closed the right rail. `scrollWidth=800`.
- **browser-qa mobile 390x844:** closed rail `aria-expanded=false`. Open rail width `64` at x `326`. Minimum rail target `44`. `scrollWidth=390`.
- **Teardown:** ephemeral PID stopped, `/tmp/bv-qa-540-RlnGoL` removed, port `18110` closed. Live `brain-viewer.service` stayed `ActiveState=active`, `MainPID=2963355`, `NRestarts=0`.
- **Actual result:** unit suite, docs sync, and ephemeral browser-qa passed. The only console error was the known login `401` session probe.
- **Exit code:** `0`
- **QA Round 1 hotfix RED command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_brain_viewer.py -k "right_utility_rail" -v`
- **QA Round 1 hotfix RED expected:** exit `1` before the `B1`–`B3` production edits, because the narrow/coarse block lacked Focus Mode viewport padding, the rail coarse block lacked `64px` sizing, and `Alt+Shift+T` still toggled the rail in Focus Mode.
- **QA Round 1 hotfix RED actual:** `1 failed, 49 deselected`. First failure: `assert '.chat-workspace.focus-mode .feed-viewport' in coarse_narrow_block`.
- **QA Round 1 hotfix RED exit code:** `1`
- **QA Round 1 hotfix RED diagnostic (raw after RTK fail):** `uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_brain_viewer.py -k "right_utility_rail" -v --tb=short` exit `1`. Assertion at `tests/test_brain_viewer.py:7557`.
- **QA Round 1 hotfix GREEN command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_brain_viewer.py -k "right_utility_rail" -v`
- **QA Round 1 hotfix GREEN actual:** `1 passed, 49 deselected, 2 warnings`
- **QA Round 1 hotfix GREEN exit code:** `0`
- **QA Round 1 hotfix full suite:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_brain_viewer.py -q` → `50 passed, 2 warnings`, exit `0`
- **QA Round 1 hotfix syntax:** `node --check brain-viewer/static/viewer.js` exit `0`
- **QA Round 1 hotfix docs sync:** `python3 scripts/check_docs_sync.py` printed `docs-sync: OK`, exit `0`
- **QA Round 1 hotfix live service:** `systemctl --user show -p ActiveState -p MainPID -p NRestarts brain-viewer.service` → `ActiveState=active`, `MainPID=2963355`, `NRestarts=0`
- **QA Round 1 stack skip:** repo root `/home/mohammad/cognitive-lead-hq`; markers `pyproject.toml, package.json`; matched stack skills empty; reason scoped QA hotfix on vanilla static CSS/JS in `brain-viewer/static/`.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Moving toolbar controls could break existing DOM IDs, keyboard shortcuts, mobile drawer behavior, or focus visibility.
- **Rollback plan:** Revert the `brain-viewer` HTML/CSS/JS edits and bump static asset cache version back.

---

## Execution Log & Reasoning

_(Seeded into backlog during Task 538. Scheduled after Task 539 so deleted relay controls are not restyled.)_

- Brainstorm: not required — Task 540 is a reversible, single-domain frontend UI/UX layout change (static HTML/CSS/JS + DESIGN.md) with zero backend, schema, security, or cross-disciplinary ambiguity.
- Selected path: Option O1 (collapsible `52px` right utility rail on desktop, `64px` end-edge slide-over rail on `<= 859px`, Focus Mode hiding all 4 chrome surfaces, `1160px`/`1320px` wide chat canvas with trimmed outer padding, `?v=22`).
- Step 1 complete: `schedule_tasks` left estimate/deadline/deps unchanged; `claim_next` moved the file to `tasks/in-progress/`; `test -f` exited 0.
- Assumption A1: also bump the leftover `?v=21` pin in `test_node_viewer_js_paste_button_and_golden_phrases` so the full suite can go GREEN after the asset bump. The XML named only the UI and static-asset tests.
- Stack skip: repo root `/home/mohammad/cognitive-lead-hq`; markers `pyproject.toml, package.json`; matched stack skills empty; reason vanilla static HTML/CSS/JS in `brain-viewer/static/` with no frontend build framework.
- sop-maintenance loaded from `.opencode/skills/sop-maintenance/SKILL.md` because the global Grok copy was absent.
- Step 2 RED recorded before production edits. Steps 3-7 implemented Option O1 and the suite returned `50 passed`.
- Assumption A2: inserted ADR-031 at the top of `brain-viewer/DECISIONS.md` because that file is newest-first.
- Assumption A3: ephemeral server used live flags `--users-path` and `--db-path`; `--users-file` is not a `server.py` flag.
- Assumption A4: Playwright found three gaps outside the literal CSS snippet. Collapsed or focus-hidden chrome leaked Bootstrap `::before` glyphs, `<=859px` header buttons stayed `28px` because later `.header-btn` rules overrode the earlier `44px` rule, and the backdrop blocked `#btn-sidebar-toggle` while the right rail was open. Fixed by setting rail `hidden`, adding a Focus Mode `::before` guard, raising narrow-viewport targets to `44px`, and giving `.app-header` `z-index: 16`.
- Step 8 used an ephemeral `127.0.0.1:18110` instance and did not restart live `brain-viewer.service`.
- QA Round 1 hotfix `B1`: `toggleRightRail()` now returns immediately while `focusMode` is true, so `Alt+Shift+T` cannot open a hidden mobile rail or backdrop and cannot mutate `bv_right_rail_collapsed`.
- QA Round 1 hotfix `B2`: `.chat-workspace.focus-mode .feed-viewport` padding `4.25rem` and `scroll-padding-top: 4.5rem` now live in `@media (max-width: 859px), (pointer: coarse)`, so narrow fine-pointer and coarse-pointer viewports both clear the `44px` `#focus-restore-bar`.
- QA Round 1 hotfix `B3`: `@media (pointer: coarse)` now sets `--bv-right-rail-width: 64px` and `.utility-rail .font-zoom-group { width: 48px; }`, and the redundant coarse-only Focus Mode viewport rule was removed. Existing `.session-tab-actions` and `.session-tab-row.actions-open` rules stayed unchanged. Added rules use no hard-coded hex.
- Assumption A5: the XML sample split `viewer_css.split("@media (pointer: coarse) {", 1)` matches the earlier `.msg-action-btn` coarse block at `viewer.css` line 682. The regression isolates the later coarse block that owns `.focus-restore-bar .header-btn` and `.session-tab-actions`, then asserts the `64px` rail token and `48px` zoom group inside that block.
- Assumption A6: the hotfix documentation phase scoped notes to this task file only, so `CHANGELOG.md`, `DESIGN.md`, `brain-viewer/README.md`, and `brain-viewer/DECISIONS.md` were not edited again.
- QA Round 1 RED failed on the missing narrow/coarse Focus Mode viewport rule before production edits. After the `B1`–`B3` fixes, the targeted rail test, the full `tests/test_brain_viewer.py` suite, `node --check`, and docs sync all exited `0`. Live `brain-viewer.service` stayed `MainPID=2963355` with `NRestarts=0`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index e704f06..03af432 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,7 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- Brain ACP Chat moves workspace controls into a collapsible `52px` right utility rail (`#utility-rail`, `#btn-toolbar-toggle`, `Alt+Shift+T`), hides that rail in Focus Mode, widens the chat canvas to `1160px` / `1320px`, and bumps static assets to `?v=22` (Task 540).
 - Web Shell now defaults to the DOM renderer, restores the Vazirmatn terminal stack after ttyd truncates `fontFamily`, and adds an `Alt+Shift+R` RTL reading drawer with chrome `dir="auto"` parity (Task 526).

 ### Changed
diff --git a/DESIGN.md b/DESIGN.md
index 0878c10..2606d72 100644
--- a/DESIGN.md
+++ b/DESIGN.md
@@ -162,6 +162,8 @@ The workbench is the same instrument panel used as a chat. Tokens stay `--bg`, `
 ### Unified Shell Chrome (Brain ACP Chat & Web Shell)

 - **Sidebar rail:** `260px` desktop sidebar on `--gd-surface`; `<= 859px` collapses into a `min(85vw, 300px)` slide-over drawer with `rgba(4,7,12,0.72)` backdrop.
+- **Right utility rail:** `52px` desktop rail (`#utility-rail`) on `--gd-surface` with a `1px solid var(--gd-border)` leading divider holding icon-only workspace controls (`#btn-focus-mode`, `#btn-fullscreen-toggle`, vertical font zoom, `#btn-notify-settings`, `#btn-theme-toggle`, `#btn-install-app`, bottom-pinned `#btn-logout`), collapsible via `#btn-toolbar-toggle` / `Alt+Shift+T` (`bv_right_rail_collapsed`); `<= 859px` collapses into a `64px` end-edge slide-over rail over `rgba(4,7,12,0.72)` backdrop, mutually exclusive with the left sidebar drawer.
+- **Wide chat & Markdown canvas:** `--bv-chat-max-width: 1160px` default and `--bv-focus-max-width: 1320px` in Focus Mode with trimmed outer viewport padding (`0.65rem 0.9rem` desktop, `0.5rem 0.55rem` `<= 859px`) and `scroll-padding-top` (`3.25rem` desktop / `4.5rem` coarse touch) so focused elements stay unobstructed beneath `#focus-restore-bar`.
 - **Active row:** 2px `solid var(--gd-accent)` leading border on the active session/window/pane row; hover lifts to `--gd-raised`.
 - **Focus Mode:** `Alt+Shift+F` toggles Focus Mode (hide sidebar/chrome; terminal/chat fills viewport). `Escape` exits Focus Mode in Brain ACP Chat; in Web Shell `Escape` closes drawer only (never steals TUI `Escape`).
 - **RTL Reader:** `Alt+Shift+R` toggles the Web Shell RTL / BiDi reading drawer (`#clws-rtl-reader`). `Escape` closes that drawer only while it is open.
@@ -184,6 +186,7 @@ Both the **Multi-Voice Composer Tray** (`brain-viewer`) and the **Web Shell Reco
 | **Project & Relay Strip** (`#relay-status-bar`, `#relay-popover`) | `--gd-surface` pill (`Manual · Unbound`) + compact `.btn-icon-only` `bi-link-45deg` bind trigger (`32x32px` desktop / `44x44px` coarse touch). | `--gd-info` / `--gd-accent` pill (`<project_slug> · <mode>`) while a turn or export runs. | `--gd-danger` border/text naming invalid project root, binding conflict (`409`), or blocked gate while preserving manual XML copy. | `--gd-warning` gate highlight (`Plan ready`, `Clarification needed`, `PO closure pending`) paired with a gate-specific polite live announcement and browser notification. |
 | **Send to Hands Action** (`.btn-relay-export` on XML cards) | Shown on assistant cards with `xml_count > 0` in bound sessions (`bi-send-arrow-up` + `.sr-only` `"Send to Hands"`). | Disabled with `aria-busy="true"` while `POST /api/sessions/{id}/relay/export` runs. | `--gd-danger` inline status showing exact `409`/`403` gate or path reason; XML copy stays active. | Swaps icon to `bi-check2` (`Exported`) and copies the 1-line `tasks/.relay/inbox/<id>.xml` trigger pointer to clipboard. |
 | **Relay Pause and tmux Driver** (`#btn-relay-pause`, `#relay-paused-badge`, `#relay-driver-select`, `#relay-tmux-window`, `#relay-delivery-badge`, `#relay-working-badge`, `?v=21`) | Pause button hidden while unbound. Driver defaults to inbox. Window defaults to `hands`. | Bound session shows icon-only pause (`bi-pause-circle`, `aria-pressed="false"`, `>=24x24px`, visible `:focus-visible`). | Paused badge uses `--gd-warning` on `--gd-raised` and reads `Paused` or `Paused · <reason>` via `textContent`. Pressed pause uses `--gd-danger` and `bi-play-circle`. tmux fallback surfaces `tmux_warning` inline and keeps XML copy active. | Resume clears the badge, restores `aria-pressed="false"`, and announces the new relay state through the polite live region. |
+| **Right Utility Rail & Wide Chat Canvas** (`#utility-rail`, `#btn-toolbar-toggle`, `#feed`, `?v=22`) | Desktop rail expanded on `--gd-surface` with `--gd-border` divider; `#btn-toolbar-toggle` `aria-expanded="true"`. Mobile rail off-canvas, `inert`, `aria-hidden="true"`. Chat canvas `--bv-chat-max-width` `1160px`. | Toggle collapses or opens the rail; Focus Mode hides the rail and widens the canvas to `--bv-focus-max-width` `1320px` with `#focus-restore-bar` reachable. | Storage write failure still toggles the rail in memory. Escape closes an open mobile rail before the sidebar drawer. | Collapse, expand, and Focus Mode announce through the polite live region using `--gd-text` / `--gd-muted` only. |

 ### Graphite Desk App Icons & Dual Installable PWA

diff --git a/brain-viewer/DECISIONS.md b/brain-viewer/DECISIONS.md
index e86d8ff..fcd66cc 100644
--- a/brain-viewer/DECISIONS.md
+++ b/brain-viewer/DECISIONS.md
@@ -1,5 +1,12 @@
 # Decisions: mcp-brain-viewer

+## [2026-12-29] ADR-031: Collapsible Right Utility Rail, Focus Mode Rail Hiding, and Wide Chat Canvas
+
+- **Context:** Workspace controls lived in the top header, the chat column stayed near `880px`/`920px`, and Focus Mode left unused side space. The Manager asked for a responsive layout, a reading Focus Mode, and a wider canvas with less empty padding.
+- **Decision:** Select Option O1 over Option O2. Move icon-only workspace controls into a collapsible `52px` right utility rail (`#utility-rail`) toggled by `#btn-toolbar-toggle` and `Alt+Shift+T`, persist desktop collapse in `bv_right_rail_collapsed`, and collapse the rail into a `64px` end-edge slide-over on `<= 859px` that is mutually exclusive with the left sidebar drawer. Focus Mode hides the sidebar, header, meta bar, and utility rail, keeps `#focus-restore-bar` reachable, and widens the canvas to `1320px`. Default chat canvas is `1160px` with trimmed viewport padding. Static assets bump to `?v=22`.
+- **Consequences:** Header chrome stays slim, reading width increases, and mobile overlays cannot stack. Escape closes the mobile right rail before the left drawer and Focus Mode. Desktop collapse survives reload; mobile open state does not.
+- **Rollback:** Revert the `brain-viewer` HTML/CSS/JS rail layout, restore the previous canvas widths, and bump the asset query back.
+
 ## [2026-12-29] ADR-029: Fail-closed Grok exclusion from Brain ACP

 - **Context:** `grok 2.0.31 [unified]` rejects `--agent` on `agent stdio`, and a live no-`--agent` probe booted Hands identity instead of `cognitive-brain`. Project `[agent]` overrides are not a reliable Brain selector.
diff --git a/brain-viewer/README.md b/brain-viewer/README.md
index bedf250..c7941a2 100644
--- a/brain-viewer/README.md
+++ b/brain-viewer/README.md
@@ -12,7 +12,7 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero
 - `auth.py` — PBKDF2-HMAC-SHA256 (`600_000` iterations) login aligned with `mcp-planner-server/manage_users.py`, `UserStore` with stat-keyed caching + `threading.Lock`, sliding login rate limiter, and same-origin CSRF helper `check_same_origin_request`.
 - `clock.py` — Injectable UTC clock (`Clock`, `SystemClock`, `FixedClock`).
 - `pwa_icons.py` — Pure-stdlib Graphite Desk PNG/SVG icon generator for `/manifest.webmanifest`, `/icon.svg`, `/apple-touch-icon.png`, `/icon-192.png`, `/icon-512.png`, and `/icon-maskable-512.png`.
-- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `sw.js`, `?v=21`): Google Fonts v2 (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`), pinned `bootstrap-icons@1.11.3` CDN CSS with SHA-384 SRI, icon-only chrome controls, Chrome-installable PWA, Dark/Light tokens, persisted font zoom (`bv_font_scale_v1`), Focus Mode & Browser Fullscreen, prioritized `Escape` unwind, `#btn-notify-settings` / `#notify-popover` turn alerts, one-click `#btn-paste-clipboard`, insert-only `#btn-quick-phrases`, inline selection commenting (`bv_review_comments:<id>`), windowed message history, lazy Mermaid rendering, streaming plain text with tail-capped thoughts, multi-voice drafts (`bv_voice_drafts_v1` IndexedDB), CSS `[hidden]` / `[hidden] .bi::before` login a11y guard, and mobile drawer.
+- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `sw.js`, `?v=22`): Google Fonts v2 (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`), pinned `bootstrap-icons@1.11.3` CDN CSS with SHA-384 SRI, icon-only chrome controls, Chrome-installable PWA, Dark/Light tokens, persisted font zoom (`bv_font_scale_v1`), Focus Mode & Browser Fullscreen, collapsible `52px` right utility rail (`#utility-rail`, `#btn-toolbar-toggle`, `Alt+Shift+T`, `64px` mobile slide-over), `1160px`/`1320px` wide chat canvas, prioritized `Escape` unwind, `#btn-notify-settings` / `#notify-popover` turn alerts, one-click `#btn-paste-clipboard`, insert-only `#btn-quick-phrases`, inline selection commenting (`bv_review_comments:<id>`), windowed message history, lazy Mermaid rendering, streaming plain text with tail-capped thoughts, multi-voice drafts (`bv_voice_drafts_v1` IndexedDB), CSS `[hidden]` / `[hidden] .bi::before` login a11y guard, and mobile drawer.

 ## Key Risks & Invariants

@@ -26,4 +26,5 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero
 - CDN-first fonts/Bootstrap: Google Fonts v2 (`Inter` / `Vazirmatn` / `JetBrains Mono`, `display=swap`) plus pinned jsDelivr Bootstrap 5.3.3 CSS with SHA-384 SRI. Zero vendored frontend files.
 - Auto-RTL: Persian/Arabic prose is detected per block and rendered `dir="rtl"`, with code, XML, Mermaid, and timestamps isolated `dir="ltr"`.
 - Sidebar is `260px` on desktop (collapsible) and a slide-over drawer on mobile; theme toggle (`Alt+Shift+L`) and search focus (`Ctrl/Cmd+K`) are available.
+- Right utility rail is `52px` on desktop (`#utility-rail`, collapsible via `#btn-toolbar-toggle` / `Alt+Shift+T`, persisted as `bv_right_rail_collapsed`) and a `64px` end-edge slide-over on `<= 859px`, mutually exclusive with the left drawer. Chat canvas is `1160px` by default and `1320px` in Focus Mode.
 - Message actions are minimal: assistant `Copy`/`Copy fences`/`Expand all`-`Collapse all`, user `Copy`/`Reuse`, and `HH:MM` timestamps.
diff --git a/brain-viewer/static/index.html b/brain-viewer/static/index.html
index 6293f99..fd4f43c 100644
--- a/brain-viewer/static/index.html
+++ b/brain-viewer/static/index.html
@@ -30,8 +30,8 @@
       integrity="sha384-XGjxtQfXaH2tnPFa9x+ruJTuLE3Aa6LhHSWRr1XeTyhezb4abCG4ccI5AkVDxqC+"
       crossorigin="anonymous"
     />
-    <link rel="stylesheet" href="/composer/theme.css?v=21" />
-    <link rel="stylesheet" href="/static/viewer.css?v=21" />
+    <link rel="stylesheet" href="/composer/theme.css?v=22" />
+    <link rel="stylesheet" href="/static/viewer.css?v=22" />
   </head>
   <body>
     <main class="app-root">
@@ -265,80 +265,19 @@
             <span id="conn-badge" class="badge badge-idle" aria-live="polite"
               >Offline</span
             >
-            <div class="header-actions">
-              <div class="font-zoom-group" role="group" aria-label="Chat text size">
-                <button type="button" id="btn-font-dec" class="btn-icon-sm font-zoom-btn btn-icon-only" aria-label="Decrease text size" title="Decrease text size"><i class="bi bi-dash-lg" aria-hidden="true"></i><span class="sr-only">A-</span></button>
-                <button type="button" id="btn-font-reset" class="btn-icon-sm font-zoom-reset" aria-label="Reset text size to 100%" title="Reset text size">100%</button>
-                <button type="button" id="btn-font-inc" class="btn-icon-sm font-zoom-btn btn-icon-only" aria-label="Increase text size" title="Increase text size"><i class="bi bi-plus-lg" aria-hidden="true"></i><span class="sr-only">A+</span></button>
-              </div>
-              <button
-                type="button"
-                id="btn-install-app"
-                class="btn btn-sm header-btn btn-icon-only"
-                title="Install Brain ACP Chat app"
-                aria-label="Install Brain ACP Chat app"
-                hidden
-              >
-                <i class="bi bi-download" aria-hidden="true"></i>
-                <span class="sr-only">Install app</span>
-              </button>
-              <button
-                type="button"
-                id="btn-focus-mode"
-                class="btn btn-sm header-btn btn-icon-only"
-                title="Collapse surrounding controls (Alt+Shift+F)"
-                aria-label="Toggle focus mode"
-                aria-pressed="false"
-              >
-                <i class="bi bi-arrows-angle-expand" aria-hidden="true"></i>
-                <span class="sr-only">Focus</span>
-              </button>
-              <button
-                type="button"
-                id="btn-fullscreen-toggle"
-                class="btn btn-sm header-btn btn-icon-only"
-                title="Toggle fullscreen focus mode"
-                aria-label="Toggle fullscreen mode"
-                aria-pressed="false"
-              >
-                <i class="bi bi-fullscreen" aria-hidden="true"></i>
-                <span class="sr-only">Fullscreen</span>
-              </button>
-              <button
-                type="button"
-                id="btn-notify-settings"
-                class="btn btn-sm header-btn btn-icon-only"
-                title="Notification settings"
-                aria-label="Notification settings"
-                aria-haspopup="dialog"
-                aria-expanded="false"
-                aria-controls="notify-popover"
-              >
-                <i class="bi bi-bell" aria-hidden="true"></i>
-                <span class="sr-only">Alerts</span>
-              </button>
-              <button
-                type="button"
-                id="btn-theme-toggle"
-                class="btn btn-sm header-btn btn-icon-only"
-                title="Switch color theme"
-                aria-label="Switch color theme"
-              >
-                <i class="bi bi-sun" aria-hidden="true"></i>
-                <span class="sr-only">Light</span>
-              </button>
-              <button
-                type="button"
-                id="btn-logout"
-                class="btn btn-sm header-btn btn-icon-only"
-                title="Logout"
-                aria-label="Logout"
-                hidden
-              >
-                <i class="bi bi-box-arrow-right" aria-hidden="true"></i>
-                <span class="sr-only">Logout</span>
-              </button>
-            </div>
+            <button
+              type="button"
+              id="btn-toolbar-toggle"
+              class="btn btn-sm header-btn btn-icon-only"
+              title="Toggle right toolbar (Alt+Shift+T)"
+              aria-label="Toggle right toolbar"
+              aria-controls="utility-rail"
+              aria-expanded="true"
+              hidden
+            >
+              <i class="bi bi-layout-sidebar-inset-reverse" aria-hidden="true"></i>
+              <span class="sr-only">Tools</span>
+            </button>
           </header>
           <div
             id="notify-popover"
@@ -672,17 +611,93 @@
             </div>
           </form>
         </div>
+        <aside id="utility-rail" class="utility-rail" aria-label="Workspace tools">
+          <div class="header-actions">
+            <button
+              type="button"
+              id="btn-focus-mode"
+              class="btn btn-sm header-btn btn-icon-only"
+              title="Collapse surrounding controls (Alt+Shift+F)"
+              aria-label="Toggle focus mode"
+              aria-pressed="false"
+            >
+              <i class="bi bi-arrows-angle-expand" aria-hidden="true"></i>
+              <span class="sr-only">Focus</span>
+            </button>
+            <button
+              type="button"
+              id="btn-fullscreen-toggle"
+              class="btn btn-sm header-btn btn-icon-only"
+              title="Toggle fullscreen focus mode"
+              aria-label="Toggle fullscreen mode"
+              aria-pressed="false"
+            >
+              <i class="bi bi-fullscreen" aria-hidden="true"></i>
+              <span class="sr-only">Fullscreen</span>
+            </button>
+            <div class="font-zoom-group" role="group" aria-label="Chat text size">
+              <button type="button" id="btn-font-dec" class="btn-icon-sm font-zoom-btn btn-icon-only" aria-label="Decrease text size" title="Decrease text size"><i class="bi bi-dash-lg" aria-hidden="true"></i><span class="sr-only">A-</span></button>
+              <button type="button" id="btn-font-reset" class="btn-icon-sm font-zoom-reset" aria-label="Reset text size to 100%" title="Reset text size">100%</button>
+              <button type="button" id="btn-font-inc" class="btn-icon-sm font-zoom-btn btn-icon-only" aria-label="Increase text size" title="Increase text size"><i class="bi bi-plus-lg" aria-hidden="true"></i><span class="sr-only">A+</span></button>
+            </div>
+            <button
+              type="button"
+              id="btn-notify-settings"
+              class="btn btn-sm header-btn btn-icon-only"
+              title="Notification settings"
+              aria-label="Notification settings"
+              aria-haspopup="dialog"
+              aria-expanded="false"
+              aria-controls="notify-popover"
+            >
+              <i class="bi bi-bell" aria-hidden="true"></i>
+              <span class="sr-only">Alerts</span>
+            </button>
+            <button
+              type="button"
+              id="btn-theme-toggle"
+              class="btn btn-sm header-btn btn-icon-only"
+              title="Switch color theme"
+              aria-label="Switch color theme"
+            >
+              <i class="bi bi-sun" aria-hidden="true"></i>
+              <span class="sr-only">Light</span>
+            </button>
+            <button
+              type="button"
+              id="btn-install-app"
+              class="btn btn-sm header-btn btn-icon-only"
+              title="Install Brain ACP Chat app"
+              aria-label="Install Brain ACP Chat app"
+              hidden
+            >
+              <i class="bi bi-download" aria-hidden="true"></i>
+              <span class="sr-only">Install app</span>
+            </button>
+            <button
+              type="button"
+              id="btn-logout"
+              class="btn btn-sm header-btn btn-icon-only"
+              title="Logout"
+              aria-label="Logout"
+              hidden
+            >
+              <i class="bi bi-box-arrow-right" aria-hidden="true"></i>
+              <span class="sr-only">Logout</span>
+            </button>
+          </div>
+        </aside>
       </section>
     </main>

-    <script src="/composer/openui-preview.js?v=21"></script>
-    <script src="/static/safe-markdown.js?v=21"></script>
-    <script src="/static/segmenter.js?v=21"></script>
+    <script src="/composer/openui-preview.js?v=22"></script>
+    <script src="/static/safe-markdown.js?v=22"></script>
+    <script src="/static/segmenter.js?v=22"></script>
     <script
       src="https://cdn.jsdelivr.net/npm/mermaid@12.4.1/dist/mermaid.min.js"
       integrity="sha384-z0cuOi4jvuyyFKlaE/uufTDT1IuX+FasUgwIYWcQpTQbzihEruzZs4waB7YMxREO"
       crossorigin="anonymous"
     ></script>
-    <script src="/static/viewer.js?v=21"></script>
+    <script src="/static/viewer.js?v=22"></script>
   </body>
 </html>
diff --git a/brain-viewer/static/sw.js b/brain-viewer/static/sw.js
index 66177f4..ea2af13 100644
--- a/brain-viewer/static/sw.js
+++ b/brain-viewer/static/sw.js
@@ -1,7 +1,7 @@
 /* Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
    Zero-cache notification service worker for Brain ACP Chat.
    No fetch handler and no offline response cache.
-   Asset version ?v=21. */
+   Asset version ?v=22. */
 "use strict";

 self.addEventListener("install", function () {
diff --git a/brain-viewer/static/viewer.css b/brain-viewer/static/viewer.css
index 813b59e..13d56cc 100644
--- a/brain-viewer/static/viewer.css
+++ b/brain-viewer/static/viewer.css
@@ -7,6 +7,9 @@
   --bv-text-base: calc(15.5px * var(--bv-font-scale, 1));
   --bv-text-lg: calc(17.5px * var(--bv-font-scale, 1));
   --bv-text-mono: calc(14px * var(--bv-font-scale, 1));
+  --bv-chat-max-width: 1160px;
+  --bv-focus-max-width: 1320px;
+  --bv-right-rail-width: 52px;
 }

 .sr-only {
@@ -104,6 +107,15 @@
   display: none !important;
 }

+/* Focus Mode hides chrome with display:none; suppress the same ::before glyph leak. */
+.chat-workspace.focus-mode .inbox-sidebar .bi::before,
+.chat-workspace.focus-mode .app-header .bi::before,
+.chat-workspace.focus-mode .acp-meta-bar .bi::before,
+.chat-workspace.focus-mode .utility-rail .bi::before {
+  content: none !important;
+  display: none !important;
+}
+
 html,
 body {
   height: 100%;
@@ -350,8 +362,10 @@ a:focus-visible {
   border-block-end: 1px solid var(--gd-border, #263141);
   display: flex;
   flex-wrap: wrap;
-  gap: 0.6rem;
-  padding: 0.55rem 0.9rem;
+  gap: 0.5rem;
+  padding: 0.4rem 0.75rem;
+  position: relative;
+  z-index: 16;
 }

 .app-header h1 {
@@ -404,6 +418,58 @@ a:focus-visible {
   gap: 0.4rem;
 }

+/* Collapsible right-hand utility rail (52px desktop, 64px slide-over <= 859px). */
+.utility-rail {
+  align-items: center;
+  background: var(--gd-surface);
+  border-inline-start: 1px solid var(--gd-border);
+  display: flex;
+  flex-direction: column;
+  flex-shrink: 0;
+  gap: 0.45rem;
+  overflow-y: auto;
+  padding: 0.5rem 4px;
+  width: var(--bv-right-rail-width);
+}
+
+.utility-rail .header-actions {
+  align-items: center;
+  display: flex;
+  flex: 1;
+  flex-direction: column;
+  gap: 0.45rem;
+  width: 100%;
+}
+
+.utility-rail #btn-logout {
+  margin-top: auto;
+}
+
+.utility-rail .font-zoom-group {
+  flex-direction: column;
+  width: 40px;
+}
+
+.utility-rail .font-zoom-btn,
+.utility-rail .font-zoom-reset {
+  min-height: 28px;
+  min-width: 32px;
+  padding: 0.15rem 0;
+  width: 100%;
+}
+
+.utility-rail .font-zoom-reset {
+  border-block: 1px solid var(--gd-border);
+  border-inline: none;
+  font-size: 12px;
+}
+
+@media (min-width: 860px) {
+  .chat-workspace.right-rail-collapsed .utility-rail {
+    display: none;
+  }
+}
+
 .header-btn {
   background: var(--gd-raised, #1b2430);
   border: 1px solid var(--gd-border, #263141);
@@ -474,14 +540,14 @@ a:focus-visible {
 .feed-viewport {
   flex: 1;
   overflow-y: auto;
-  padding: 1rem;
+  padding: 0.65rem 0.9rem;
   position: relative;
 }

 .feed-loading {
   color: var(--gd-muted, #8c99ab);
   margin: 0 auto 0.75rem;
-  max-width: 880px;
+  max-width: var(--bv-chat-max-width);
   padding: 0.5rem 0.75rem;
 }

@@ -495,7 +561,7 @@ a:focus-visible {
   gap: 0.75rem;
   justify-content: space-between;
   margin: 0 auto 0.75rem;
-  max-width: 880px;
+  max-width: var(--bv-chat-max-width);
   padding: 0.65rem 0.9rem;
 }

@@ -525,7 +591,7 @@ a:focus-visible {
   flex-direction: column;
   gap: 0.9rem;
   margin: 0 auto;
-  max-width: 880px;
+  max-width: var(--bv-chat-max-width);
 }

 .msg-card {
@@ -534,7 +600,7 @@ a:focus-visible {
   border-radius: 0.5rem;
   contain-intrinsic-size: auto 180px;
   content-visibility: auto;
-  padding: 0.9rem 1rem;
+  padding: 0.75rem 0.9rem;
 }

 .msg-card.msg-user {
@@ -760,10 +826,10 @@ a:focus-visible {
   border: 1px solid var(--gd-border, #263141);
   border-radius: 0.75rem;
   box-shadow: var(--bs-box-shadow-lg, 0 12px 30px rgba(0, 0, 0, 0.18));
-  margin: 0 auto 0.6rem;
-  max-width: 920px;
-  padding: 0.7rem 1rem max(0.85rem, env(safe-area-inset-bottom));
-  width: calc(100% - 1.5rem);
+  margin: 0 auto 0.45rem;
+  max-width: var(--bv-chat-max-width);
+  padding: 0.55rem 0.75rem max(0.7rem, env(safe-area-inset-bottom));
+  width: calc(100% - 1rem);
 }

 .composer-box:focus-within {
@@ -836,6 +902,36 @@ a:focus-visible {
     display: flex;
     transform: translateX(0);
   }
+
+  .feed-viewport {
+    padding: 0.5rem 0.55rem;
+  }
+
+  /* End-edge slide-over rail stays off-canvas until .right-rail-open. */
+  .utility-rail {
+    inset-block: 0;
+    inset-inline-end: 0;
+    position: fixed;
+    transform: translateX(100%);
+    transition: transform 0.18s ease;
+    visibility: hidden;
+    width: 64px;
+    z-index: 20;
+  }
+
+  [dir="rtl"] .utility-rail {
+    transform: translateX(-100%);
+  }
+
+  .chat-workspace.right-rail-open .utility-rail {
+    display: flex;
+    transform: translateX(0);
+    visibility: visible;
+  }
+
+  .utility-rail .font-zoom-group {
+    width: 48px;
+  }
 }

 @media (max-width: 520px) {
@@ -854,8 +950,12 @@ a:focus-visible {

   .composer-box {
     border-radius: 0.5rem;
-    padding: 0.55rem 0.65rem max(0.75rem, env(safe-area-inset-bottom));
-    width: calc(100% - 0.75rem);
+    padding: 0.5rem 0.55rem max(0.65rem, env(safe-area-inset-bottom));
+    width: calc(100% - 0.5rem);
+  }
+
+  .msg-card {
+    padding: 0.65rem 0.7rem;
   }
 }

@@ -1226,7 +1326,7 @@ a:focus-visible {
   flex-direction: column;
   gap: 0.35rem;
   margin: 0 auto 0.75rem;
-  max-width: 880px;
+  max-width: var(--bv-chat-max-width);
 }

 .load-older-btn {
@@ -1418,17 +1518,22 @@ a:focus-visible {

 .chat-workspace.focus-mode .inbox-sidebar,
 .chat-workspace.focus-mode .app-header,
-.chat-workspace.focus-mode .acp-meta-bar {
+.chat-workspace.focus-mode .acp-meta-bar,
+.chat-workspace.focus-mode .utility-rail {
   display: none;
 }

 .chat-workspace.focus-mode .feed-viewport {
   padding-top: 2.75rem;
+  scroll-padding-top: 3.25rem;
 }

 .chat-workspace.focus-mode .feed,
+.chat-workspace.focus-mode .feed-loading,
+.chat-workspace.focus-mode .feed-error,
+.chat-workspace.focus-mode .load-older-bar,
 .chat-workspace.focus-mode .composer-box {
-  max-width: 980px;
+  max-width: var(--bv-focus-max-width);
 }

 .focus-restore-bar {
@@ -1462,6 +1567,22 @@ a:focus-visible {
   }
 }

+/* Narrow viewports need 44px touch targets; later .header-btn 28px rules would otherwise win. */
+@media (max-width: 859px), (pointer: coarse) {
+  .header-btn,
+  .utility-rail .header-btn,
+  .utility-rail .font-zoom-btn,
+  .utility-rail .font-zoom-reset {
+    min-height: 44px;
+    min-width: 44px;
+  }
+
+  .chat-workspace.focus-mode .feed-viewport {
+    padding-top: 4.25rem;
+    scroll-padding-top: 4.5rem;
+  }
+}
+
 @media (max-width: 640px) {
   .composer-hint {
     display: none;
@@ -1469,8 +1590,12 @@ a:focus-visible {
 }

 @media (pointer: coarse) {
-  .chat-workspace.focus-mode .feed-viewport {
-    padding-top: 4.25rem;
+  :root {
+    --bv-right-rail-width: 64px;
+  }
+
+  .utility-rail .font-zoom-group {
+    width: 48px;
   }

   .focus-restore-bar .header-btn,
@@ -1691,12 +1816,22 @@ a:focus-visible {
   max-width: min(320px, calc(100vw - 16px));
   padding: 0.7rem 0.8rem;
   position: fixed;
-  right: 0.75rem;
+  inset-inline-end: calc(var(--bv-right-rail-width) + 0.65rem);
   top: 3.5rem;
   z-index: 40;
   box-shadow: var(--bs-box-shadow-lg, 0 12px 30px rgba(0, 0, 0, 0.28));
 }

+.chat-workspace.right-rail-collapsed .notify-popover {
+  inset-inline-end: 0.75rem;
+}
+
+@media (max-width: 859px) {
+  .notify-popover {
+    inset-inline-end: 0.75rem;
+  }
+}
+
 .notify-popover[hidden] {
   display: none;
 }
diff --git a/brain-viewer/static/viewer.js b/brain-viewer/static/viewer.js
index e312db5..7294a4d 100644
--- a/brain-viewer/static/viewer.js
+++ b/brain-viewer/static/viewer.js
@@ -25,6 +25,7 @@
   var THEME_STORAGE_KEY = "bv_theme";
   var FOCUS_STORAGE_KEY = "bv_focus_mode";
   var SIDEBAR_COLLAPSED_KEY = "bv_sidebar_collapsed";
+  var RIGHT_RAIL_COLLAPSED_KEY = "bv_right_rail_collapsed";
   var DRAFT_PREFIX = "bv_draft:";
   var REVIEW_COMMENTS_PREFIX = "bv_review_comments:";
   var NOTIFY_ENABLED_KEY = "bv_notify_enabled";
@@ -49,6 +50,8 @@
   var inboxSidebarEl = document.getElementById("inbox-sidebar");
   var sidebarBackdropEl = document.getElementById("sidebar-backdrop");
   var btnSidebarToggleEl = document.getElementById("btn-sidebar-toggle");
+  var utilityRailEl = document.getElementById("utility-rail");
+  var btnToolbarToggleEl = document.getElementById("btn-toolbar-toggle");
   var activeChatTitleEl = document.getElementById("active-chat-title");
   var sessionSearchEl = document.getElementById("session-search");
   var inboxFiltersEl = document.getElementById("inbox-filters");
@@ -512,19 +515,141 @@
   }

   function setMobileDrawer(open) {
+    if (!viewerViewEl) return;
     if (open) {
+      // Opening the left drawer closes the mobile right rail so only one overlay is active.
+      if (viewerViewEl.classList && viewerViewEl.classList.contains("right-rail-open")) {
+        setMobileRightRail(false, { silent: true });
+      }
       viewerViewEl.classList.add("sidebar-open");
-      if (sidebarBackdropEl) sidebarBackdropEl.hidden = false;
       if (btnSidebarToggleEl) btnSidebarToggleEl.setAttribute("aria-expanded", "true");
     } else {
       viewerViewEl.classList.remove("sidebar-open");
-      if (sidebarBackdropEl) sidebarBackdropEl.hidden = true;
       // On desktop keep aria-expanded reflecting collapsed state; on mobile drawer is closed.
       if (btnSidebarToggleEl) {
         var collapsed = viewerViewEl && viewerViewEl.classList.contains("sidebar-collapsed");
         btnSidebarToggleEl.setAttribute("aria-expanded", isMobileViewport() ? "false" : (collapsed ? "false" : "true"));
       }
     }
+    syncBackdrop();
+  }
+
+  /**
+   * Show the shared backdrop only while the left drawer or the mobile right rail is open.
+   * @returns {void}
+   */
+  function syncBackdrop() {
+    if (!sidebarBackdropEl || !viewerViewEl || !viewerViewEl.classList) return;
+    var overlayOpen =
+      viewerViewEl.classList.contains("sidebar-open") ||
+      viewerViewEl.classList.contains("right-rail-open");
+    sidebarBackdropEl.hidden = !overlayOpen;
+  }
+
+  /**
+   * Keep the toolbar toggle and utility rail accessibility state aligned with viewport and open/collapsed state.
+   * @returns {void}
+   */
+  function syncUtilityRailA11y() {
+    if (!viewerViewEl || !viewerViewEl.classList) return;
+    var mobile = isMobileViewport();
+    var railOpen = !focusMode && (mobile
+      ? viewerViewEl.classList.contains("right-rail-open")
+      : !viewerViewEl.classList.contains("right-rail-collapsed"));
+    if (btnToolbarToggleEl) {
+      btnToolbarToggleEl.setAttribute("aria-expanded", railOpen ? "true" : "false");
+      if (btnToolbarToggleEl.classList) btnToolbarToggleEl.classList.toggle("is-active", railOpen);
+    }
+    if (!utilityRailEl) return;
+    // Closed, collapsed, or focus-hidden rails stay inert. The hidden attribute also
+    // engages the existing [hidden] .bi::before guard so Bootstrap glyphs cannot leak.
+    utilityRailEl.inert = !railOpen;
+    utilityRailEl.hidden = !railOpen;
+    if (railOpen) {
+      if (typeof utilityRailEl.removeAttribute === "function") utilityRailEl.removeAttribute("aria-hidden");
+    } else if (typeof utilityRailEl.setAttribute === "function") {
+      utilityRailEl.setAttribute("aria-hidden", "true");
+    }
+  }
+
+  /**
+   * Open or close the mobile right utility rail and close the left drawer when opening.
+   * @param {boolean} open Whether the mobile rail should be open.
+   * @param {{silent?: boolean, announce?: boolean}=} opts Skip or force the polite announcement.
+   * @returns {void}
+   */
+  function setMobileRightRail(open, opts) {
+    if (!viewerViewEl || !viewerViewEl.classList) return;
+    if (open) {
+      // Opening the right rail closes the left drawer so the two overlays stay mutually exclusive.
+      if (viewerViewEl.classList.contains("sidebar-open")) {
+        setMobileDrawer(false);
+      }
+      viewerViewEl.classList.add("right-rail-open");
+    } else {
+      viewerViewEl.classList.remove("right-rail-open");
+    }
+    syncBackdrop();
+    syncUtilityRailA11y();
+    if (opts && opts.silent) return;
+    if (!opts || opts.announce !== false) {
+      announceA11y(open ? "Toolbar expanded" : "Toolbar collapsed");
+    }
+  }
+
+  /**
+   * Restore the persisted desktop right-rail collapsed preference and resync accessibility state.
+   * @returns {void}
+   */
+  function applyPersistedRightRailCollapsed() {
+    if (!viewerViewEl || !viewerViewEl.classList) return;
+    var storedCollapsed = safeGet(RIGHT_RAIL_COLLAPSED_KEY);
+    var collapsed = storedCollapsed === "1" || storedCollapsed === "true";
+    viewerViewEl.classList.toggle("right-rail-collapsed", collapsed);
+    syncUtilityRailA11y();
+  }
+
+  /**
+   * Toggle the right utility rail for the current viewport and persist the desktop preference.
+   * @returns {void}
+   */
+  function toggleRightRail() {
+    // Focus Mode hides all surrounding chrome; never open a hidden mobile rail or backdrop.
+    if (!authenticated || focusMode || !viewerViewEl || !viewerViewEl.classList) return;
+    if (isMobileViewport()) {
+      setMobileRightRail(!viewerViewEl.classList.contains("right-rail-open"));
+      return;
+    }
+    var collapsed = viewerViewEl.classList.toggle("right-rail-collapsed");
+    safeSet(RIGHT_RAIL_COLLAPSED_KEY, collapsed ? "true" : "false");
+    syncUtilityRailA11y();
+    announceA11y(collapsed ? "Toolbar collapsed" : "Toolbar expanded");
+  }
+
+  /**
+   * Clear mobile overlay classes after a resize across the 859px breakpoint and resync chrome state.
+   * @returns {void}
+   */
+  function syncResponsiveDrawers() {
+    if (!viewerViewEl || !viewerViewEl.classList) return;
+    if (!isMobileViewport()) {
+      viewerViewEl.classList.remove("sidebar-open");
+      viewerViewEl.classList.remove("right-rail-open");
+      applyPersistedRightRailCollapsed();
+    }
+    syncBackdrop();
+    syncUtilityRailA11y();
+    if (btnSidebarToggleEl) {
+      if (isMobileViewport()) {
+        btnSidebarToggleEl.setAttribute(
+          "aria-expanded",
+          viewerViewEl.classList.contains("sidebar-open") ? "true" : "false"
+        );
+      } else {
+        var sidebarCollapsed = viewerViewEl.classList.contains("sidebar-collapsed");
+        btnSidebarToggleEl.setAttribute("aria-expanded", sidebarCollapsed ? "false" : "true");
+      }
+    }
   }

   function applyPersistedSidebarCollapsed() {
@@ -1217,6 +1342,8 @@
     sessionControlsEl.hidden = true;
     btnLogoutEl.hidden = true;
     if (btnSidebarToggleEl) btnSidebarToggleEl.hidden = true;
+    if (btnToolbarToggleEl) btnToolbarToggleEl.hidden = true;
+    setMobileRightRail(false, { silent: true });
     if (activeChatTitleEl) activeChatTitleEl.textContent = "";
     renderSessionMeta(null);
     sessions = [];
@@ -1237,9 +1364,11 @@
     sessionControlsEl.hidden = false;
     btnLogoutEl.hidden = false;
     if (btnSidebarToggleEl) btnSidebarToggleEl.hidden = false;
+    if (btnToolbarToggleEl) btnToolbarToggleEl.hidden = false;
     applyPersistedSidebarCollapsed();
+    applyPersistedRightRailCollapsed();
     if (safeGet(FOCUS_STORAGE_KEY) === "1") {
-      applyFocusMode(true, { ephemeral: true });
+      applyFocusMode(true, { ephemeral: true, silent: true });
     } else {
       syncFullscreenButtons();
     }
@@ -1290,13 +1419,16 @@
   /** Enable or disable Focus Mode (collapsing sidebar, header, and meta bar with a floating restore pill). */
   function applyFocusMode(enabled, opts) {
     var next = Boolean(enabled) && authenticated;
+    var prevFocus = focusMode;
     focusMode = next;
     if (viewerViewEl && viewerViewEl.classList) {
       viewerViewEl.classList.toggle("focus-mode", next);
     }
     if (next) {
-      // Close any open drawers or popovers so no backdrop or menu stays stranded in focus mode.
+      // Close any open drawers, the right rail, or popovers so no backdrop or menu stays stranded in focus mode.
       setMobileDrawer(false);
+      setMobileRightRail(false, { silent: true });
+      closeNotifyPopover();
       setOpenActionSession(null);
       closeSelectionPopover();
       hideSlashMenu();
@@ -1317,6 +1449,10 @@
     if (!opts || !opts.ephemeral) {
       safeSet(FOCUS_STORAGE_KEY, next ? "1" : "0");
     }
+    if (prevFocus !== next && (!opts || !opts.silent)) {
+      announceA11y(next ? "Focus mode enabled" : "Focus mode disabled");
+    }
+    syncUtilityRailA11y();
     syncFullscreenButtons();
   }

@@ -4744,12 +4880,23 @@
     });
   }

+  if (btnToolbarToggleEl) {
+    btnToolbarToggleEl.addEventListener("click", function () {
+      toggleRightRail();
+    });
+  }
+
   if (sidebarBackdropEl) {
     sidebarBackdropEl.addEventListener("click", function () {
       setMobileDrawer(false);
+      setMobileRightRail(false, { silent: true });
     });
   }

+  if (typeof window !== "undefined" && typeof window.addEventListener === "function") {
+    window.addEventListener("resize", syncResponsiveDrawers);
+  }
+
   if (sessionTabsEl) {
     sessionTabsEl.addEventListener(
       "touchstart",
@@ -5427,6 +5574,19 @@
       toggleTheme();
       return;
     }
+    // Alt+Shift+T toggles the right utility rail while authenticated.
+    if (
+      authenticated &&
+      evt.altKey &&
+      evt.shiftKey &&
+      !evt.ctrlKey &&
+      !evt.metaKey &&
+      String(evt.key || "").toLowerCase() === "t"
+    ) {
+      evt.preventDefault();
+      toggleRightRail();
+      return;
+    }
     // Ctrl/Cmd+K focuses session search; expand/open sidebar so the target is visible.
     if (
       authenticated &&
@@ -5469,7 +5629,7 @@
       }
     }
     if (evt.key !== "Escape") return;
-    // Strict Escape unwind order: inline rename (stops propagation) -> selection popover -> notify popover -> phrases menu -> slash menu -> row actions -> mobile drawer -> Focus Mode.
+    // Strict Escape unwind order: inline rename (stops propagation) -> selection popover -> notify popover -> phrases menu -> slash menu -> row actions -> mobile right rail -> mobile drawer -> Focus Mode.
     if (selectionPopoverOpen) {
       closeSelectionPopover();
       return;
@@ -5490,6 +5650,10 @@
       setOpenActionSession(null);
       return;
     }
+    if (viewerViewEl && viewerViewEl.classList && viewerViewEl.classList.contains("right-rail-open")) {
+      setMobileRightRail(false, { announce: true });
+      return;
+    }
     if (viewerViewEl && viewerViewEl.classList && viewerViewEl.classList.contains("sidebar-open")) {
       setMobileDrawer(false);
       return;
diff --git a/docs/brain-viewer.md b/docs/brain-viewer.md
index 362bb5e..8579c91 100644
--- a/docs/brain-viewer.md
+++ b/docs/brain-viewer.md
@@ -45,10 +45,11 @@ systemctl --user enable --now brain-viewer.service

 ## Focus Mode, Fullscreen & Sidebar Actions

-- **Focus Mode (`#btn-focus-mode`, `Alt+Shift+F`):** Collapses `#inbox-sidebar`, `.app-header`, and `#acp-meta-bar` via `.chat-workspace.focus-mode`, expands `.feed` and `.composer-box` to `980px`, persists the preference in `localStorage` (`bv_focus_mode`), and keeps the floating `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`) pinned at the top-end corner so controls are always reachable.
+- **Focus Mode (`#btn-focus-mode`, `Alt+Shift+F`):** Collapses `#inbox-sidebar`, `.app-header`, `#acp-meta-bar`, and `#utility-rail` via `.chat-workspace.focus-mode`, expands the chat canvas to `1320px`, persists the preference in `localStorage` (`bv_focus_mode`), and keeps the floating `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`) pinned at the top-end corner so controls are always reachable.
 - **Browser Fullscreen (`#btn-fullscreen-toggle`):** Pairs `.focus-mode` with `document.documentElement.requestFullscreen()` and syncs on `fullscreenchange`. If the Fullscreen API is unavailable or rejected, it falls back cleanly to CSS Focus Mode without throwing.
 - **Unified sidebar:** Desktop uses a `260px` collapsible sidebar (`#btn-sidebar-toggle`, persisted as `bv_sidebar_collapsed`); mobile (`<= 859px`) uses a slide-over drawer with backdrop.
-- **Escape & Shortcuts:** `Alt+Shift+F` toggles Focus Mode; `Alt+Shift+L` toggles Light/Dark theme (`bv_theme`); `Ctrl/Cmd+K` focuses session search (expanding/opening the sidebar when needed). `Escape` unwinds strictly in order: inline rename -> `#selection-comment-popover` -> `#notify-popover` -> `#phrases-menu` -> `#slash-menu` -> open sidebar row actions -> mobile sidebar drawer -> Focus Mode + Browser Fullscreen.
+- **Right utility rail (`#utility-rail`, `#btn-toolbar-toggle`, `Alt+Shift+T`):** Desktop uses a `52px` collapsible rail persisted as `bv_right_rail_collapsed`. Narrow viewports (`<= 859px`) use a `64px` end-edge slide-over that is mutually exclusive with the left drawer. Default chat canvas is `1160px`; Focus Mode widens it to `1320px`.
+- **Escape & Shortcuts:** `Alt+Shift+F` toggles Focus Mode; `Alt+Shift+T` toggles the right utility rail; `Alt+Shift+L` toggles Light/Dark theme (`bv_theme`); `Ctrl/Cmd+K` focuses session search (expanding/opening the sidebar when needed). `Escape` unwinds strictly in order: inline rename -> `#selection-comment-popover` -> `#notify-popover` -> `#phrases-menu` -> `#slash-menu` -> open sidebar row actions -> mobile right rail -> mobile sidebar drawer -> Focus Mode + Browser Fullscreen.
 - **Composer Paste (`#btn-paste-clipboard`):** Reads `navigator.clipboard.readText()` and inserts at the caret only for the session that started the read. Text under `4096` UTF-8 bytes flashes `Pasted`. Text of `4096` UTF-8 bytes or more becomes a `Pasted file` chip and flashes `Attached`. An empty clipboard flashes `Empty`. A denied or missing clipboard API shows an error that names `Ctrl+V` and returns focus to `#chat-input`.
 - **Golden Phrases (`#btn-quick-phrases`, `#phrases-menu`):** Opens a curated insert-only menu. Clicking a phrase, including `Approved`, `Approved for closure`, and `Close task`, only fills `#chat-input`. Arrow keys, `Enter`, and `Tab` work while the trigger button is focused. Selection never submits the composer. The phrases menu and slash menu close each other.
 - **Swipe-to-Reveal & `⋯` Row Actions:** Each sidebar session row exposes a `⋯` (`.session-more-btn`) toggle and supports horizontal touch swipe-left (open) / swipe-right (close) with a vertical-scroll guard (`|dx| > |dy| * 1.2`) and single-open exclusivity.
diff --git a/tests/test_brain_viewer.py b/tests/test_brain_viewer.py
index 5f425d6..46959e8 100644
--- a/tests/test_brain_viewer.py
+++ b/tests/test_brain_viewer.py
@@ -982,10 +982,12 @@ def test_ui_uses_cdn_mermaid_sse_done_turn_error_and_optgroup():
     assert 'integrity="sha384-' in index_html
     assert 'crossorigin="anonymous"' in index_html
     assert "vendor/bootstrap.min.css" not in index_html
-    assert "?v=21" in index_html
-    assert "/composer/theme.css?v=21" in index_html
-    assert "/static/viewer.css?v=21" in index_html
-    assert "/static/viewer.js?v=21" in index_html
+    assert "?v=22" in index_html
+    assert "/composer/theme.css?v=22" in index_html
+    assert "/static/viewer.css?v=22" in index_html
+    assert "/static/viewer.js?v=22" in index_html
+    assert "utility-rail" in index_html and "utility-rail" in viewer_js
+    assert "btn-toolbar-toggle" in index_html and "btn-toolbar-toggle" in viewer_js
     assert 'id="btn-notify-settings"' in index_html
     assert 'id="notify-popover"' in index_html
     notify_btn = index_html.split('id="btn-notify-settings"', 1)[1].split("</button>", 1)[0]
@@ -5295,7 +5297,7 @@ def test_node_viewer_js_paste_button_and_golden_phrases() -> None:
     node = shutil.which("node")
     assert node, "node required"
     index_html = (STATIC / "index.html").read_text(encoding="utf-8")
-    assert "?v=21" in index_html
+    assert "?v=22" in index_html
     assert 'id="btn-paste-clipboard"' in index_html
     assert 'id="btn-quick-phrases"' in index_html
     assert 'id="phrases-menu"' in index_html
@@ -7032,15 +7034,15 @@ def _make_bound_project(tmp_path: Path, name: str = "relay-proj") -> Path:
     return root


-def test_static_assets_v21_and_hidden_login_a11y_css_guard() -> None:
-    """Static assets use ?v=21 and the hidden login workspace stays out of the layout."""
+def test_static_assets_v22_and_hidden_login_a11y_css_guard() -> None:
+    """Static assets use ?v=22 and the hidden login workspace stays out of the layout."""
     index_html = (STATIC / "index.html").read_text(encoding="utf-8")
     viewer_css = (STATIC / "viewer.css").read_text(encoding="utf-8")
     sw_js = (STATIC / "sw.js").read_text(encoding="utf-8")
-    assert "?v=21" in index_html
-    assert "?v=20" not in index_html
-    assert "?v=21" in sw_js
-    assert "?v=20" not in sw_js
+    assert "?v=22" in index_html
+    assert "?v=21" not in index_html
+    assert "?v=22" in sw_js
+    assert "?v=21" not in sw_js
     assert 'id="relay-working-badge"' not in index_html
     assert 'id="relay-status-bar"' not in index_html
     assert "[hidden]" in viewer_css
@@ -7507,4 +7509,336 @@ def test_store_unarchives_legacy_session_after_dropping_obsolete_unique_index(
     store.close()


+def test_node_viewer_js_right_utility_rail_focus_and_wide_chat() -> None:
+    """4-category matrix for collapsible right utility rail, focus chrome hiding, and wide chat canvas."""
+    index_html = (STATIC / "index.html").read_text(encoding="utf-8")
+    viewer_css = (STATIC / "viewer.css").read_text(encoding="utf-8")
+
+    # Static HTML structure: .header-actions moved out of .app-header into aside#utility-rail inside #viewer-view.
+    header_block = index_html.split('<header class="app-header">', 1)[1].split("</header>", 1)[0]
+    assert 'id="btn-toolbar-toggle"' in header_block
+    assert 'aria-controls="utility-rail"' in header_block
+    assert 'class="header-actions"' not in header_block
+
+    assert '<aside id="utility-rail" class="utility-rail"' in index_html
+    rail_block = index_html.split('<aside id="utility-rail"', 1)[1].split("</aside>", 1)[0]
+    assert 'class="header-actions"' in rail_block
+    for control_id in (
+        "btn-focus-mode",
+        "btn-fullscreen-toggle",
+        "btn-font-dec",
+        "btn-font-reset",
+        "btn-font-inc",
+        "btn-notify-settings",
+        "btn-theme-toggle",
+        "btn-install-app",
+        "btn-logout",
+    ):
+        assert f'id="{control_id}"' in rail_block, f"{control_id} missing from #utility-rail"
+
+    # Ensure #utility-rail stays inside #viewer-view so hidden login a11y guard suppresses rail icons.
+    viewer_block = index_html.split('<section id="viewer-view"', 1)[1].split("</section>", 1)[0]
+    assert 'id="utility-rail"' in viewer_block
+
+    # CSS tokens & wide canvas measures (zero hard-coded hex inside .utility-rail block).
+    assert "--bv-chat-max-width: 1160px;" in viewer_css
+    assert "--bv-focus-max-width: 1320px;" in viewer_css
+    assert "--bv-right-rail-width: 52px;" in viewer_css
+    assert ".chat-workspace.focus-mode .utility-rail" in viewer_css
+    assert ".chat-workspace.right-rail-collapsed .utility-rail" in viewer_css
+    assert "scroll-padding-top: 3.25rem" in viewer_css
+    rail_css = viewer_css.split(".utility-rail {", 1)[1].split("}", 1)[0]
+    assert "var(--gd-surface)" in rail_css
+    assert "var(--gd-border)" in rail_css
+    assert "#" not in rail_css, f"hard-coded hex in .utility-rail: {rail_css}"
+
+    # B2: narrow fine-pointer and coarse-pointer viewports both clear the 44px focus restore bar.
+    coarse_narrow_block = viewer_css.split("@media (max-width: 859px), (pointer: coarse) {\n  .header-btn,", 1)[1].split("\n}\n\n@media (max-width: 640px)", 1)[0]
+    assert ".chat-workspace.focus-mode .feed-viewport" in coarse_narrow_block
+    assert "padding-top: 4.25rem;" in coarse_narrow_block
+    assert "scroll-padding-top: 4.5rem;" in coarse_narrow_block
+    # B3: the rail coarse block is not the first `@media (pointer: coarse)` in this file.
+    # Isolate the block that owns focus-restore and session-tab sizing, which stays after the hotfix.
+    coarse_focus_idx = viewer_css.find(".focus-restore-bar .header-btn,\n  .session-more-btn,")
+    assert coarse_focus_idx != -1
+    coarse_block_start = viewer_css.rfind("@media (pointer: coarse) {", 0, coarse_focus_idx)
+    assert coarse_block_start != -1
+    coarse_only_block = viewer_css[coarse_block_start:].split("\n}\n", 1)[0]
+    assert "--bv-right-rail-width: 64px;" in coarse_only_block
+    assert ".utility-rail .font-zoom-group" in coarse_only_block
+    assert "width: 48px;" in coarse_only_block
+
+    # Node VM 4-category behavior matrix for viewer.js right rail + focus mode.
+    node = shutil.which("node")
+    assert node, "node required"
+    script = r"""
+    const fs = require("fs");
+    const vm = require("vm");
+    const assert = require("assert");
+
+    function makeEl(idOrTag) {
+      const classes = new Set();
+      const listeners = {};
+      const attrs = {};
+      let rawText = "";
+      const el = {
+        id: idOrTag || "",
+        tagName: String(idOrTag || "").toUpperCase(),
+        hidden: false,
+        disabled: false,
+        inert: false,
+        value: "",
+        src: "",
+        get textContent() { return el.children.length ? el.children.map(c => c.textContent || "").join("") : rawText; },
+        set textContent(v) { el.children = []; rawText = String(v == null ? "" : v); },
+        innerHTML: "",
+        tabIndex: 0,
+        scrollHeight: 20,
+        scrollTop: 0,
+        clientHeight: 200,
+        children: [],
+        dataset: {},
+        style: {},
+        listeners,
+        attrs,
+        classList: {
+          add: c => classes.add(c),
+          remove: c => classes.delete(c),
+          toggle: (c, f) => (f === undefined ? (classes.has(c) ? (classes.delete(c), false) : (classes.add(c), true)) : (f ? (classes.add(c), true) : (classes.delete(c), false))),
+          contains: c => classes.has(c),
+        },
+        get className() { return Array.from(classes).join(" "); },
+        set className(v) { classes.clear(); String(v || "").split(/\s+/).filter(Boolean).forEach(c => classes.add(c)); },
+        appendChild: c => { c.parentNode = el; el.children.push(c); return c; },
+        insertBefore: (c, ref) => { c.parentNode = el; const i = ref ? el.children.indexOf(ref) : -1; if (i >= 0) el.children.splice(i, 0, c); else el.children.push(c); return c; },
+        removeChild: c => { const i = el.children.indexOf(c); if (i !== -1) { el.children.splice(i, 1); c.parentNode = null; } return c; },
+        replaceChildren: (...nodes) => { el.children = []; nodes.forEach(n => el.appendChild(n)); },
+        addEventListener: (ev, fn) => { (listeners[ev] = listeners[ev] || []).push(fn); },
+        setAttribute: (k, v) => { attrs[k] = String(v); },
+        getAttribute: k => (k in attrs ? attrs[k] : null),
+        removeAttribute: k => { delete attrs[k]; },
+        querySelector: () => null,
+        querySelectorAll: () => [],
+        contains: () => false,
+        focus: () => {},
+        click: () => { (listeners.click || []).forEach(fn => fn({ preventDefault: () => {}, stopPropagation: () => {} })); },
+      };
+      return el;
+    }
+
+    function createEnv(initialWidth, seedStorage, throwOnSet) {
+      const elements = {};
+      [
+        "login-view", "viewer-view", "login-form", "login-username", "login-password", "login-error",
+        "inbox-sidebar", "sidebar-backdrop", "btn-sidebar-toggle", "active-chat-title",
+        "session-search", "inbox-filters", "session-controls", "harness-select",
+        "btn-new-chat", "btn-empty-new-chat", "config-controls", "toggle-thoughts",
+        "conn-badge", "btn-toolbar-toggle", "utility-rail", "btn-theme-toggle", "btn-logout",
+        "btn-install-app", "btn-font-dec", "btn-font-reset", "btn-font-inc", "bv-a11y-status",
+        "btn-notify-settings", "notify-popover", "notify-permission-status", "btn-notify-permission",
+        "toggle-notify-enabled", "toggle-notify-unfocused", "toggle-notify-sound", "toggle-notify-preview",
+        "btn-notify-test", "acp-meta-bar", "session-tabs", "btn-focus-mode", "btn-fullscreen-toggle",
+        "focus-restore-bar", "btn-exit-focus", "btn-focus-fullscreen", "feed-viewport", "feed-loading",
+        "feed-error", "feed-error-text", "btn-retry-load", "waiting-state", "load-older-bar",
+        "btn-load-older", "load-older-status", "feed", "jump-latest", "composer-form", "voice-tray",
+        "voice-rec-dot", "voice-status", "voice-timer", "voice-preview-audio", "voice-meta",
+        "btn-voice-stop", "btn-voice-cancel", "btn-voice-delete", "btn-voice-send", "paste-chips",
+        "media-file-input", "btn-attach-media", "btn-record-voice", "slash-menu", "phrases-menu",
+        "chat-input", "composer-size", "btn-slash-cmds", "btn-send", "btn-cancel"
+      ].forEach(id => { elements[id] = makeEl(id); });
+      elements["focus-restore-bar"].hidden = true;
+      elements["notify-popover"].hidden = true;
+      elements["slash-menu"].hidden = true;
+      elements["phrases-menu"].hidden = true;
+      elements["sidebar-backdrop"].hidden = true;
+
+      const storage = Object.assign({}, seedStorage || {});
+      const docListeners = {};
+      const winListeners = {};
+      const sessionsData = [
+        { session_id: "s1", harness: "agy", title: "Wide Chat", in_flight: false, pinned: false, archived: false, meta: {}, selected_config: {} },
+      ];
+      const docObj = {
+        fullscreenElement: null,
+        documentElement: { dir: "ltr", style: { setProperty: () => {} }, setAttribute: () => {}, removeAttribute: () => {} },
+        hidden: false,
+        getElementById: id => elements[id] || null,
+        createElement: tag => makeEl(tag),
+        createTextNode: text => ({ textContent: text, appendData: () => {} }),
+        addEventListener: (ev, fn) => { (docListeners[ev] = docListeners[ev] || []).push(fn); },
+      };
+      const winObj = {
+        isSecureContext: true,
+        innerWidth: initialWidth,
+        addEventListener: (ev, fn) => { (winListeners[ev] = winListeners[ev] || []).push(fn); },
+        localStorage: {
+          getItem: k => (Object.prototype.hasOwnProperty.call(storage, k) ? storage[k] : null),
+          setItem: (k, v) => { if (throwOnSet) throw new Error("quota"); storage[k] = String(v); },
+          removeItem: k => { delete storage[k]; },
+        },
+        document: docObj,
+      };
+      const sandbox = {
+        console, Date, document: docObj, window: winObj, navigator: {},
+        AbortController: class { abort() {} },
+        EventSource: class { addEventListener() {} close() {} },
+        TextEncoder: global.TextEncoder,
+        BrainViewerSegmenter: { segmentBrainOutput: c => [{ type: "markdown", raw: c }] },
+        BrainViewerMarkdown: { renderSafeMarkdown: c => c, sanitizeHtmlAllowlist: c => c },
+        fetch: url => {
+          if (url === "/api/session") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ authenticated: true, username: "admin" })) });
+          if (url === "/api/harnesses") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ harnesses: [{ id: "agy", label: "agy" }] })) });
+          if (url === "/api/sessions") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ sessions: sessionsData })) });
+          if (url.startsWith("/api/sessions/s1")) return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session: sessionsData[0], messages: [], has_more: false, oldest_seq: null, total_messages: 0 })) });
+          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
+        },
+        setTimeout, clearTimeout, setInterval: () => 1, clearInterval: () => {},
+        requestAnimationFrame: fn => setTimeout(fn, 0),
+      };
+      winObj.fetch = sandbox.fetch;
+      const code = fs.readFileSync("brain-viewer/static/viewer.js", "utf8");
+      vm.runInNewContext(code, sandbox);
+      return {
+        elements, storage, winObj,
+        fireDoc: (ev, payload) => (docListeners[ev] || []).forEach(fn => fn(payload)),
+        fireWin: (ev, payload) => (winListeners[ev] || []).forEach(fn => fn(payload)),
+      };
+    }
+
+    (async () => {
+      // 1. Happy (Desktop 1440px): toggle rail, persist, Alt+Shift+T, Focus Mode a11y status
+      const d = createEnv(1440, {}, false);
+      for (let i = 0; i < 10; i++) await new Promise(r => setImmediate(r));
+      assert.strictEqual(d.elements["btn-toolbar-toggle"].hidden, false);
+      assert.strictEqual(d.elements["viewer-view"].classList.contains("right-rail-collapsed"), false);
+      assert.strictEqual(d.elements["btn-toolbar-toggle"].getAttribute("aria-expanded"), "true");
+      assert.strictEqual(d.elements["utility-rail"].inert, false);
+
+      d.elements["btn-toolbar-toggle"].click();
+      assert.strictEqual(d.elements["viewer-view"].classList.contains("right-rail-collapsed"), true);
+      assert.strictEqual(d.elements["btn-toolbar-toggle"].getAttribute("aria-expanded"), "false");
+      assert.strictEqual(d.elements["utility-rail"].inert, true);
+      assert.strictEqual(d.storage["bv_right_rail_collapsed"], "true");
+      assert.ok(d.elements["bv-a11y-status"].textContent.toLowerCase().includes("collapsed"));
+
+      d.fireDoc("keydown", { key: "t", altKey: true, shiftKey: true, ctrlKey: false, metaKey: false, preventDefault: () => {} });
+      assert.strictEqual(d.elements["viewer-view"].classList.contains("right-rail-collapsed"), false);
+      assert.strictEqual(d.elements["btn-toolbar-toggle"].getAttribute("aria-expanded"), "true");
+      assert.strictEqual(d.storage["bv_right_rail_collapsed"], "false");
+
+      // Focus Mode closes notify popover and announces status
+      d.elements["notify-popover"].hidden = false;
+      d.elements["btn-focus-mode"].click();
+      assert.strictEqual(d.elements["viewer-view"].classList.contains("focus-mode"), true);
+      assert.strictEqual(d.elements["notify-popover"].hidden, true);
+      assert.ok(d.elements["bv-a11y-status"].textContent.toLowerCase().includes("focus"));
+      // B1: Alt+Shift+T must not mutate the hidden desktop rail while Focus Mode is active.
+      const prevStored = d.storage["bv_right_rail_collapsed"];
+      d.elements["bv-a11y-status"].textContent = "";
+      d.fireDoc("keydown", { key: "t", altKey: true, shiftKey: true, ctrlKey: false, metaKey: false, preventDefault: () => {} });
+      assert.strictEqual(d.storage["bv_right_rail_collapsed"], prevStored);
+      assert.strictEqual(d.elements["viewer-view"].classList.contains("right-rail-collapsed"), false);
+      assert.strictEqual(d.elements["bv-a11y-status"].textContent, "");
+      d.elements["btn-exit-focus"].click();
+      assert.strictEqual(d.elements["viewer-view"].classList.contains("focus-mode"), false);
+
+      // Persisted desktop collapsed state restores on reload
+      const d2 = createEnv(1440, { bv_right_rail_collapsed: "true" }, false);
+      for (let i = 0; i < 10; i++) await new Promise(r => setImmediate(r));
+      assert.strictEqual(d2.elements["viewer-view"].classList.contains("right-rail-collapsed"), true);
+      assert.strictEqual(d2.elements["btn-toolbar-toggle"].getAttribute("aria-expanded"), "false");
+
+      // 2. Boundary (Mobile 700px): inert when closed, mutual exclusion with left sidebar, backdrop close, resize cleanup
+      const m = createEnv(700, { bv_right_rail_collapsed: "true" }, false);
+      for (let i = 0; i < 10; i++) await new Promise(r => setImmediate(r));
+      assert.strictEqual(m.elements["viewer-view"].classList.contains("right-rail-open"), false);
+      assert.strictEqual(m.elements["utility-rail"].inert, true);
+      assert.strictEqual(m.elements["utility-rail"].getAttribute("aria-hidden"), "true");
+      assert.strictEqual(m.elements["btn-toolbar-toggle"].getAttribute("aria-expanded"), "false");
+
+      m.elements["btn-toolbar-toggle"].click();
+      assert.strictEqual(m.elements["viewer-view"].classList.contains("right-rail-open"), true);
+      assert.strictEqual(m.elements["sidebar-backdrop"].hidden, false);
+      assert.strictEqual(m.elements["utility-rail"].inert, false);
+      assert.strictEqual(m.elements["utility-rail"].getAttribute("aria-hidden"), null);
+
+      // Opening left sidebar closes right rail cleanly
+      m.elements["btn-sidebar-toggle"].click();
+      assert.strictEqual(m.elements["viewer-view"].classList.contains("sidebar-open"), true);
+      assert.strictEqual(m.elements["viewer-view"].classList.contains("right-rail-open"), false);
+      assert.strictEqual(m.elements["sidebar-backdrop"].hidden, false);
+
+      // Opening right rail closes left sidebar cleanly
+      m.elements["btn-toolbar-toggle"].click();
+      assert.strictEqual(m.elements["viewer-view"].classList.contains("right-rail-open"), true);
+      assert.strictEqual(m.elements["viewer-view"].classList.contains("sidebar-open"), false);
+
+      // Backdrop click closes right rail
+      m.elements["sidebar-backdrop"].click();
+      assert.strictEqual(m.elements["viewer-view"].classList.contains("right-rail-open"), false);
+      assert.strictEqual(m.elements["sidebar-backdrop"].hidden, true);
+
+      // 3. Negative: Escape unwind closes notify -> right-rail-open -> sidebar-open -> focus-mode; storage throw fails soft
+      m.elements["btn-focus-mode"].click();
+      m.elements["viewer-view"].classList.add("sidebar-open");
+      m.elements["viewer-view"].classList.add("right-rail-open");
+      m.elements["notify-popover"].hidden = false;
+      m.fireDoc("keydown", { key: "Escape" });
+      assert.strictEqual(m.elements["notify-popover"].hidden, true, "1st Escape closes notify popover");
+      m.fireDoc("keydown", { key: "Escape" });
+      assert.strictEqual(m.elements["viewer-view"].classList.contains("right-rail-open"), false, "2nd Escape closes mobile right rail");
+      m.fireDoc("keydown", { key: "Escape" });
+      assert.strictEqual(m.elements["viewer-view"].classList.contains("sidebar-open"), false, "3rd Escape closes mobile left sidebar");
+      m.fireDoc("keydown", { key: "Escape" });
+      assert.strictEqual(m.elements["viewer-view"].classList.contains("focus-mode"), false, "4th Escape exits focus mode");
+
+      // B1: while innerWidth is still 700, Focus Mode must ignore Alt+Shift+T and keep the mobile rail closed.
+      m.elements["btn-focus-mode"].click();
+      assert.strictEqual(m.elements["viewer-view"].classList.contains("focus-mode"), true);
+      m.elements["bv-a11y-status"].textContent = "";
+      m.fireDoc("keydown", { key: "t", altKey: true, shiftKey: true, ctrlKey: false, metaKey: false, preventDefault: () => {} });
+      assert.strictEqual(m.elements["viewer-view"].classList.contains("right-rail-open"), false);
+      assert.strictEqual(m.elements["sidebar-backdrop"].hidden, true);
+      assert.strictEqual(m.elements["utility-rail"].hidden, true);
+      assert.strictEqual(m.elements["bv-a11y-status"].textContent, "");
+      m.elements["btn-exit-focus"].click();
+      assert.strictEqual(m.elements["viewer-view"].classList.contains("focus-mode"), false);
+
+      // Breakpoint resize from mobile (with open right rail) to desktop clears mobile overlay state
+      m.elements["btn-toolbar-toggle"].click();
+      assert.strictEqual(m.elements["viewer-view"].classList.contains("right-rail-open"), true);
+      m.winObj.innerWidth = 1280;
+      m.fireWin("resize", {});
+      assert.strictEqual(m.elements["viewer-view"].classList.contains("right-rail-open"), false);
+      assert.strictEqual(m.elements["sidebar-backdrop"].hidden, true);
+      assert.strictEqual(m.elements["btn-toolbar-toggle"].getAttribute("aria-expanded"), "false");
+
+      // Storage write failure fails soft
+      const failSt = createEnv(1440, {}, true);
+      for (let i = 0; i < 10; i++) await new Promise(r => setImmediate(r));
+      assert.doesNotThrow(() => failSt.elements["btn-toolbar-toggle"].click());
+      assert.strictEqual(failSt.elements["viewer-view"].classList.contains("right-rail-collapsed"), true);
+
+      // 4. Concurrency/Race: Logout closes mobile right rail, hides toggle, ignores Alt+Shift+T, preserves desktop preference
+      const lg = createEnv(700, { bv_right_rail_collapsed: "true" }, false);
+      for (let i = 0; i < 10; i++) await new Promise(r => setImmediate(r));
+      lg.elements["btn-toolbar-toggle"].click();
+      assert.strictEqual(lg.elements["viewer-view"].classList.contains("right-rail-open"), true);
+      lg.elements["btn-logout"].click();
+      for (let i = 0; i < 4; i++) await new Promise(r => setImmediate(r));
+      assert.strictEqual(lg.elements["viewer-view"].classList.contains("right-rail-open"), false);
+      assert.strictEqual(lg.elements["sidebar-backdrop"].hidden, true);
+      assert.strictEqual(lg.elements["btn-toolbar-toggle"].hidden, true);
+      assert.strictEqual(lg.storage["bv_right_rail_collapsed"], "true");
+      lg.fireDoc("keydown", { key: "t", altKey: true, shiftKey: true, ctrlKey: false, metaKey: false, preventDefault: () => {} });
+      assert.strictEqual(lg.elements["viewer-view"].classList.contains("right-rail-open"), false, "Alt+Shift+T ignored while logged out");
+      console.log("RIGHT_RAIL_WIDE_CHAT_OK");
+    })().catch(err => { console.error(err); process.exit(1); });
+    """
+    res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
+    assert res.returncode == 0, res.stderr + res.stdout
+    assert "RIGHT_RAIL_WIDE_CHAT_OK" in res.stdout, res.stderr + res.stdout
+
+
+
```
<!-- END_GIT_DIFF -->

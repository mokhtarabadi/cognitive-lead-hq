# Task 506: Icon-first buttons and Chrome-installable PWA across Brain ACP Chat and Web Shell

**File:** `tasks/qa/506-icon-buttons-and-installable-pwa.md`
**Source:** manager
**Type:** feature
**Status:** in-progress
**Submitted:** 2026-12-25T20:06:07Z
**Started:** 2026-12-25T19:52:56Z
**Estimate:** 5h
**Deadline:** 2026-12-27

## Goal

Replace text chrome/toolbar/action buttons across Brain ACP Chat and Web Shell with compact accessible icon-only controls (`bootstrap-icons@1.11.3` pinned CDN CSS with SHA-384 SRI + `.sr-only` labels), design a Graphite Desk app icon for Brain ACP Chat, and enable full Chrome standalone PWA installation (HTTP `/manifest.webmanifest`, pure-stdlib `180`/`192`/`512`/`maskable-512` PNG + SVG icons, `beforeinstallprompt` install buttons) on both surfaces.

## Manager's Notes

- **Brainstorm:** required — selected **Option O1** (`bootstrap-icons@1.11.3` CDN CSS with SHA-384 SRI + `.sr-only` accessible icon-only buttons; pure-stdlib PNG `180`/`192`/`512`/`maskable-512` + SVG icons and HTTP `/manifest.webmanifest` on Brain Chat and Web Shell `SIDEBAR=1` with upgraded `SIDEBAR=0` fallback; `beforeinstallprompt` install controls).
- **Deciding tradeoffs:**
  - `T1`: Bootstrap Icons CSS over Material Symbols ligatures & Lucide JS.
  - `T2`: `<i class="bi ...">` + `.sr-only` preserving a11y and legacy `textContent` pins.
  - `T3`: Public `GET`-only static manifest/icons on `web-shell-proxy.py` keeping `/`, `/sw.js`, `/ws`, `/token`, `/api/tmux/*` 100% Basic-Auth-locked.
  - `T4`: HTTP manifest in `SIDEBAR=1` + upgraded `192`/`512` `data:` fallback in `SIDEBAR=0`.
  - `T5`: Pure-stdlib `struct`+`zlib` PNG generation, zero vendored binaries.
- **Rejected options:** `O2` (offline ligature text overflow + Android `401` manifest risk) and `O3` (JS DOM mutation churn + committed binary PNG bloat).
- **Stack-skill skip note (Binding Fallback Rule):** Root `/home/mohammad/cognitive-lead-hq`; markers scanned: `pyproject.toml`, `package.json`, `brain-viewer/server.py`, `scripts/web-shell.sh`; matched stack skills: none exact (`brain-viewer` uses Starlette + vanilla JS and `web-shell` uses Bash + Python asyncio + vanilla JS). Loaded `python-fastapi` for Python discipline only.
- **Scope exclusions:** Zero offline caching in `sw.js`, zero vendored third-party assets, `tools/prompt-composer/` untouched.

## Local TODOs

- [x] Phase 1: Compute authentic `bootstrap-icons@1.11.3` SRI, update `DESIGN.md`, and create `brain-viewer/pwa_icons.py`.
- [x] Phase 2: Wire Brain ACP Chat PWA routes/CSP, icon-only controls, `?v=17`, and `beforeinstallprompt`.
- [x] Phase 3: Add Web Shell proxy PWA routes, launcher head, icon-only chrome, and `#web-shell-install-app`.
- [x] Phase 4: Add 4-category TDD tests, run full unfiltered suites, update docs & `CHANGELOG.md`, lint, and QA transition.
- [x] QA Round 1 hotfix (F1-F4)
- [x] QA Round 2 hotfix (F1/M1)

## Acceptance Criteria

- [x] `DESIGN.md` updated FIRST with `bootstrap-icons@1.11.3` CDN SRI, `.btn-icon-only` / `.clws-icon-btn` contracts, Graphite Desk app icons, and 4-State UI Matrix for icon toolbars and `Install App`.
- [x] Pure-stdlib `brain-viewer/pwa_icons.py` generates valid SVG and `180`/`192`/`512`/`maskable-512` PNG icons and `/manifest.webmanifest` (`id: "/?app=brain-acp-chat"`, `display: "standalone"`).
- [x] Brain ACP Chat serves public `GET`-only `/manifest.webmanifest`, `/icon.svg`, `/apple-touch-icon.png`, `/icon-192.png`, `/icon-512.png`, `/icon-maskable-512.png`; updates `_CSP` (`font-src ... https://cdn.jsdelivr.net`, `manifest-src 'self'`); bumps assets to `?v=17`; converts buttons to icon-only with `.sr-only`; wires `#btn-install-app` (`beforeinstallprompt` / `appinstalled`).
- [x] Web Shell proxy serves public `GET`-only `/manifest.webmanifest`, `/icon.svg`, `/apple-touch-icon.png`, `/icon-192.png`, `/icon-512.png`, `/icon-maskable-512.png` while keeping `/`, `/sw.js`, `/ws`, `/token`, `/api/tmux/*` 100% Basic-Auth-locked (`401`); `scripts/web-shell.sh` injects `bootstrap-icons@1.11.3` SRI and `SIDEBAR=1` HTTP manifest / `SIDEBAR=0` upgraded `192`/`512` `data:` fallback; chrome buttons use `bi-*` + `.clws-sr-only` + `#web-shell-install-app`.
- [x] Zero `fetch` handlers or offline caching added to either `sw.js`, zero vendored third-party assets, zero `innerHTML` or `</script` literals in Web Shell scripts.
- [x] 4-category TDD tests in `tests/test_brain_viewer.py` and `tests/test_web_shell.py` pass under unfiltered `rtk test`, plus `tests/test_mcp_servers.py` and `scripts/check_docs_sync.py` exit `0`.
- [x] Living docs (`brain-viewer/{README,DECISIONS}.md`, `scripts/{README,DECISIONS}.md`), `docs/{brain-viewer,web-shell}.md`, and `CHANGELOG.md` updated and synced.

## Verification Evidence

- **Test command:** `rtk test uv run --offline --project mcp-brain-bridge --with pytest python -m pytest tests/test_brain_viewer.py -q` (plus `tests/test_web_shell.py -q` and `tests/test_mcp_servers.py -q`)
- **Expected result:** All unfiltered suites, syntax/hygiene checks, and docs-sync gate exit `0`.
- **Actual result:**
  - `python3 -m py_compile brain-viewer/pwa_icons.py brain-viewer/server.py scripts/web-shell-proxy.py && node --check brain-viewer/static/viewer.js scripts/web-shell-sidebar.js scripts/web-shell-filelinks.js scripts/web-shell-reconnect.js && bash -n scripts/web-shell.sh && ! grep -qi "</script" scripts/web-shell-sidebar.js scripts/web-shell-filelinks.js scripts/web-shell-reconnect.js && ! grep -q "innerHTML" scripts/web-shell-sidebar.js scripts/web-shell-filelinks.js scripts/web-shell-reconnect.js && python3 scripts/check_docs_sync.py`: `docs-sync: OK`, `STATIC_AND_DOCS_OK`, exit `0`.
  - `rtk test uv run --offline --project mcp-brain-bridge --with pytest python -m pytest tests/test_brain_viewer.py -k test_node_viewer_js_pwa_install_prompt_matrix -q` (TDD RED before Step 2): `1 failed, 39 deselected, 1 warning in 2.15s`, exit `1` (`'Chat actions' !== 'Actions for Chat One'`).
  - `node --check brain-viewer/static/viewer.js && python3 scripts/check_docs_sync.py`: `docs-sync: OK`, exit `0`.
  - `rtk test uv run --offline --project mcp-brain-bridge --with pytest python -m pytest tests/test_brain_viewer.py -q`: `40 passed, 1 warning in 7.42s`, exit `0` (full unfiltered suite, QA Round 2 hotfix).
  - `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_web_shell.py -q`: `127 passed in 73.65s (0:01:13)`, exit `0` (full unfiltered suite, QA Round 2 hotfix).
  - `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_mcp_servers.py -q`: `100 passed, 22 warnings in 14.27s`, exit `0` (full unfiltered suite, QA Round 2 hotfix).
  - `python3 scripts/check_docs_sync.py`: `docs-sync: OK`, exit `0`.
- **Exit code:** `0`

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true:

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Broken icon rendering on CDN miss, wrong SRI hash blocking stylesheet load, or accidental auth bypass on non-PWA proxy routes.
- **Rollback plan:** Revert Task 506 commits/files cleanly; restore `?v=16` in `brain-viewer/static/index.html` and remove `pwa_icons.py` / public PWA route allowlist.

## Phase 1: DESIGN.md, Verified bootstrap-icons SRI & Pure-Stdlib Icon Generator

### Local TODOs

- [x] Compute authentic `bootstrap-icons@1.11.3` SHA-384 SRI hash and update `DESIGN.md` FIRST.
- [x] Create pure-stdlib Graphite Desk icon generator `brain-viewer/pwa_icons.py`.

## Phase 2: Brain ACP Chat Icon Buttons, App Icon & Installable PWA

### Local TODOs

- [x] Wire Brain ACP Chat PWA routes & `_CSP` in `brain-viewer/server.py`.
- [x] Upgrade `brain-viewer/static/index.html`, `viewer.css`, and `viewer.js` to icon-only buttons, `?v=17`, PWA `<head>`, and `beforeinstallprompt`.

## Phase 3: Web Shell Icon Buttons & Installable PWA

### Local TODOs

- [x] Add pure-stdlib PWA manifest & icon routes to `scripts/web-shell-proxy.py`.
- [x] Upgrade `scripts/web-shell.sh` with `bootstrap-icons` SRI and `SIDEBAR=1` HTTP manifest / `SIDEBAR=0` `192`/`512` `data:` fallback.
- [x] Convert Web Shell chrome buttons to compact icon-only controls + add `#web-shell-install-app` in `scripts/web-shell-{sidebar,filelinks,reconnect}.js`.

## Phase 4: 4-Category TDD Suites, Living Folder Docs & QA Transition

### Local TODOs

- [x] Write & verify 4-category TDD tests in `tests/test_brain_viewer.py` and `tests/test_web_shell.py`.
- [x] Update living folder docs, user docs, `CHANGELOG.md`, and run full unfiltered verification.

## Execution Log & Reasoning

- **Authentic Computed SRI Hash (`bootstrap-icons@1.11.3/font/bootstrap-icons.min.css`):** `sha384-XGjxtQfXaH2tnPFa9x+ruJTuLE3Aa6LhHSWRr1XeTyhezb4abCG4ccI5AkVDxqC+`
- **Phase 1 (`DESIGN.md` & `brain-viewer/pwa_icons.py`):** Updated `DESIGN.md` first with Bootstrap Icons 1.11.3 CDN SRI, `.btn-icon-only` / `.clws-icon-btn` accessibility rules, Graphite Desk app icons, and 4-State UI Matrix entries for Icon Toolbars and Install App. Created pure-stdlib `brain-viewer/pwa_icons.py` generating valid SVG and `180`/`192`/`512`/`maskable-512` RGBA PNGs (integer-upscaled base grid, 20% safe-zone inset on maskable) plus `build_brain_manifest_bytes()`.
- **Phase 2 (Brain ACP Chat):** Added public `GET`-only `/manifest.webmanifest`, `/icon.svg`, `/apple-touch-icon.png`, `/icon-192.png`, `/icon-512.png`, `/icon-maskable-512.png` routes to `brain-viewer/server.py`, appended `https://cdn.jsdelivr.net` to `font-src`, and added `manifest-src 'self'` while keeping `connect-src 'self'` and `sw.js` zero-cache with zero `fetch` handlers. Upgraded `index.html` (`?v=17`, PWA `<head>`, `bootstrap-icons@1.11.3` SRI, `#btn-install-app`, icon-only buttons with `.sr-only`), `viewer.css` (`.btn-icon-only`, `44px` coarse targets), and `viewer.js` (pure-DOM `setButtonIcon`, `syncRecordVoiceIcon` preserving `#voice-count-badge`, and `installBrainPwaPrompt()` with standalone check and single-flight re-entrancy guard).
- **Phase 3 (Web Shell):** Added pure-stdlib Graphite Desk terminal icon/manifest builders and exact `GET`-only `_PUBLIC_PWA_ROUTES` allowlist to `scripts/web-shell-proxy.py` (keeping `/`, `/sw.js`, `/ws`, `/token`, `/api/tmux/*` strictly behind `401` Basic Auth). Upgraded `scripts/web-shell.sh` with `bootstrap-icons@1.11.3` SRI and `SIDEBAR=1` HTTP manifest / `SIDEBAR=0` upgraded `192`/`512`/`maskable-512` `data:` fallback. Converted chrome buttons in `scripts/web-shell-{sidebar,filelinks,reconnect}.js` to `bi-*` + `.clws-sr-only` icon buttons (zero `innerHTML`, zero `</script`) and wired `#web-shell-install-app`.
- **Phase 4 (TDD Tests & Docs):** Updated existing test stubs for real DOM `Node.textContent` / `DOMTokenList` semantics, added `test_brain_viewer_pwa_manifest_icons_csp_and_sri`, `test_node_viewer_js_pwa_install_prompt_matrix`, `test_web_shell_proxy_public_pwa_routes_and_auth_lock`, and `SIDEBAR=1`/`SIDEBAR=0` assertions in `test_cached_index_injects_pwa_metadata_and_icons`. Synced `brain-viewer/{README,DECISIONS}.md` (`ADR-019`), `scripts/{README,DECISIONS}.md` (`ADR-023`), `docs/{brain-viewer,web-shell}.md`, and `CHANGELOG.md`. All full unfiltered suites and `check_docs_sync.py` exited `0`.
- **QA Round 1 Hotfix (F1–F4):**
  - `F1`: Hoisted `setIconButton()` and `fullscreenBtn` inside `createSidebar` in `scripts/web-shell-sidebar.js`, replacing raw `.textContent = ...` updates in `applyTheme`, `applyFocusMode`, `handleFullscreenChange` (both `fullscreenBtn` and `focusFullscreenBtn`), and `render()` (`#web-shell-sidebar-reconnect`, `#web-shell-sidebar-retry`, tree `add-win`, and all 4 `kill-sess` states) with pure-DOM icon + `.clws-sr-only` controls.
  - `F2`: Fixed `isShellStandalone()` in `scripts/web-shell-sidebar.js` to check `win && win.navigator && win.navigator.standalone === true` instead of undefined `nav`.
  - `F3`: Updated `applyFocusMode` (`#btn-focus-mode`) and session row action buttons (`moreBtn`, `pinBtn`, `renameBtn`, `archBtn`, `closeBtn`) in `brain-viewer/static/viewer.js` to use `setButtonIcon(...)`, and updated the recursive `textContent` getter in `tests/test_brain_viewer.py::test_node_viewer_js_focus_fullscreen_and_swipe_actions`.
  - `F4`: Added `test_web_shell_sidebar_icon_buttons_and_pwa_install_matrix` in `tests/test_web_shell.py` (icon retention across theme/focus/fullscreen/tree/reconnect, `beforeinstallprompt` accepted/dismissed/double-click/`appinstalled`, standalone check via both `matchMedia` and `win.navigator.standalone`, plus `filelinks`/`reconnect` hygiene), and expanded `test_node_viewer_js_pwa_install_prompt_matrix` in `tests/test_brain_viewer.py` with `"dismissed"` outcome and `F3` dynamic icon DOM checks. All 267 unfiltered tests (`40` + `127` + `100`) and `check_docs_sync.py` exited `0`.
- **QA Round 2 Hotfix (F1/M1):**
  - `F1/M1`: Fixed `setButtonIcon()` in `brain-viewer/static/viewer.js` so `opts.ariaLabel` takes precedence over `titleText` when setting `aria-label` (preserving unique context-qualified labels such as `"Actions for Chat One"`, `"Rename Chat One"`, `"Delete Chat One"`, and `"Confirm delete Chat One"` while keeping concise tooltip `title`s).
  - Extended `tests/test_brain_viewer.py::test_node_viewer_js_pwa_install_prompt_matrix` with `navStandalone` boundary check, `deferLongTimers` queue, `opts.ariaLabel` assertions, and confirm-delete arm/disarm transition assertions (re-querying the live DOM node after `renderTabs()` rebuilds rows). Verified TDD RED (`'Chat actions' !== 'Actions for Chat One'`) before patching and GREEN after patching.
  - `Assumption A1`: Asserted `bi-trash` (matching the existing icon class at `brain-viewer/static/viewer.js:2523`) instead of renaming it to `bi-trash3` during this `ariaLabel`-scoped hotfix.
  - Used `stage_and_inject_diff` instead of `qa_transition` because the task file is already in `tasks/qa/`. All 267 unfiltered tests (`40` + `127` + `100`) and `check_docs_sync.py` exited `0`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index df01361..329e8de 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Task 506 — Icon-first buttons and Chrome-installable PWA (2026-12-25):** updated `DESIGN.md` with `bootstrap-icons@1.11.3` pinned CDN CSS + verified SHA-384 SRI, `.btn-icon-only`/`.clws-icon-btn` accessibility contracts, Graphite Desk app icons, and 4-State UI Matrix. Added pure-stdlib `brain-viewer/pwa_icons.py` and public `GET`-only `/manifest.webmanifest`, `/icon.svg`, `/apple-touch-icon.png`, `/icon-192.png`, `/icon-512.png`, `/icon-maskable-512.png` routes on both `brain-viewer/server.py` (with `manifest-src 'self'` and `cdn.jsdelivr.net` in `font-src`, `?v=17`) and `scripts/web-shell-proxy.py` (keeping `/`, `/sw.js`, `/ws`, `/token`, `/api/tmux/*` Basic-Auth-locked `401`). Upgraded `scripts/web-shell.sh` (`SIDEBAR=1` HTTP manifest / `SIDEBAR=0` upgraded `192`/`512`/`maskable` `data:` fallback + `bootstrap-icons@1.11.3` SRI), converted chrome buttons across both apps to `bi-*` + `.sr-only`/`.clws-sr-only` icon controls, and wired `#btn-install-app` / `#web-shell-install-app` (`beforeinstallprompt` / `appinstalled`). Zero offline caching added to `sw.js`, zero vendored third-party assets.
+
 - **Task 505 — Unified typography, Brain Chat multi-voice drafts, and Web Shell auto-reconnect (2026-12-25):** updated `DESIGN.md` with the unified type scale (`15.5px` body, `12.5px` label floor, `14px` mono), mobile terminal defaults (`14px`/`15px`), `clws_font_size_v1` zoom, and 4-State UI contracts. Brain ACP Chat (`?v=16`) adds persisted `A-`/`100%`/`A+` zoom (`bv_font_scale_v1`), `#bv-a11y-status` live announcements, multi-voice recording up to 4 clips (shared cap with image attachments), hybrid `#voice-tray` / `#voice-clips-list` preserving all legacy IDs, client-local `blob:` Download (`brain-voice-YYYYMMDD-HHMMSS-N.<ext>`), and per-session `Map` + fail-soft `IndexedDB` (`bv_voice_drafts_v1`) draft persistence with `sessionSwitchGen` / `sentClipIds` race guards. Web Shell adds `scripts/web-shell-reconnect.js` (two-tier `/token` + synthetic `Enter` + `3-per-60s` bounded reload guard, standalone `#web-shell-reconnect-banner`, sidebar sync), upgrades mobile defaults to `14px`/`15px` while keeping desktop `16px`, adds `clws_font_size_v1` (`10..28`) zoom controls, and unifies `sidebar`/`filelinks`/`notify` chrome typography.

 ## [9.104.2] - 2026-12-25
diff --git a/DESIGN.md b/DESIGN.md
index 920ce2c..f7372c9 100644
--- a/DESIGN.md
+++ b/DESIGN.md
@@ -107,17 +107,18 @@ Line-height is `1.25` for display headings, `1.3` for section headings, `1.6` fo

 ## 4. Component Stylings

-### Implementation baseline — Bootstrap 5.3.3 (pinned jsDelivr CDN + SRI)
+### Implementation baseline — Bootstrap 5.3.3 & Bootstrap Icons 1.11.3 (pinned jsDelivr CDN + SRI)

-Surfaces load Bootstrap 5.3.3 CSS from pinned jsDelivr CDN with verified SHA-384 SRI (`crossorigin="anonymous"`) and local `theme.css`. Third-party scripts load from pinned jsDelivr URLs with SRI. No build step and no node toolchain. Zero vendored third-party CSS/font/JS files in `vendor/` directories. `theme.css` maps the palette above onto Bootstrap's variables (`--bs-body-bg`, `--bs-border-color`, `--bs-primary`, `--bs-border-radius*`, `--bs-focus-ring-color`, `--bs-font-monospace`) and adds the few primitives Bootstrap lacks: `.chip`, `.page`, `.label`, `.gd-dialog`, `.mono`. Components below therefore name the Bootstrap class where one exists; only what Bootstrap has no equivalent for is a thin custom layer on the same tokens. A screen that needs a class outside this set is a design change, not an implementation detail.
+Surfaces load Bootstrap 5.3.3 CSS and `bootstrap-icons@1.11.3` CSS (`https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css`, SHA-384 SRI `sha384-XGjxtQfXaH2tnPFa9x+ruJTuLE3Aa6LhHSWRr1XeTyhezb4abCG4ccI5AkVDxqC+`, zero JS execution) from pinned jsDelivr CDN with verified SHA-384 SRI (`crossorigin="anonymous"`) alongside Google Fonts v2 CDN (`Inter`, `Vazirmatn`, `JetBrains Mono`) and local `theme.css`. Third-party scripts load from pinned jsDelivr URLs with SRI. No build step and no node toolchain. Zero vendored third-party CSS/font/JS/PNG files in `vendor/` directories. `theme.css` maps the palette above onto Bootstrap's variables (`--bs-body-bg`, `--bs-border-color`, `--bs-primary`, `--bs-border-radius*`, `--bs-focus-ring-color`, `--bs-font-monospace`) and adds the few primitives Bootstrap lacks: `.chip`, `.page`, `.label`, `.gd-dialog`, `.mono`. Components below therefore name the Bootstrap class where one exists; only what Bootstrap has no equivalent for is a thin custom layer on the same tokens. A screen that needs a class outside this set is a design change, not an implementation detail.

-### Buttons
+### Buttons & Icon-Only Chrome Controls

 - `btn btn-primary` — accent fill, ink text, radius 6, height 32 (`btn-sm` inside cards).
 - `btn btn-outline-secondary` — hairline border, transparent fill, hover raises the surface.
 - `btn btn-outline-danger` — danger text and border, 12% danger fill on hover only.
 - Ghost actions are `btn btn-outline-secondary` without a fill; text links carry no underline until hover.
 - Transitions 120ms `ease-out` on background, border, color; `btn` never transforms.
+- **Icon-Only Chrome Buttons (`.btn-icon-only` / `.clws-icon-btn`):** Compact `32x32px` desktop (`44x44px` on coarse touch pointers / `<= 859px`), centered flex, `line-height: 1`, `font-size: 1rem` icon glyph, visible `2px solid var(--gd-accent)` `:focus-visible` outline. Every icon button carries `<i class="bi bi-..." aria-hidden="true"></i>` + `<span class="sr-only">Label</span>` (`.clws-sr-only` in Web Shell) + `aria-label` + `title` so screen readers, keyboard users, and existing `textContent` contracts stay intact. Visible text is kept only on auth form submit, notification consent dialog actions, literal mobile terminal keycaps, and live `100%` / `Auto` font-size readouts.

 ### Cards & Lanes

@@ -176,6 +177,14 @@ Both the **Multi-Voice Composer Tray** (`brain-viewer`) and the **Web Shell Reco
 | --- | --- | --- | --- | --- |
 | **Multi-Voice Composer Tray** (`#voice-tray`, `#voice-clips-list`) | Tray hidden; `#btn-record-voice` ready (`--gd-muted` icon, badge hidden). | Recording/requesting/sending: `--gd-danger` dot + `--gd-text` status + tabular-nums timer; `#voice-clips-list` shows active clip count (up to 4). | Inline `--gd-danger` border/text message; queued clips and `blob:` URLs stay preserved for Retry or Download. | Clips ready (`--gd-surface`/`--gd-raised`): single clip mirrors `#voice-preview-audio` + Download; 2–4 clips list rows with `<audio>`, Download, and Remove. |
 | **Web Shell Reconnect Banner** (`#web-shell-reconnect-banner`) | Hidden while WebSocket is `OPEN` and steady (`#web-shell-conn-dot` `--gd-success`). | `reconnecting` / `offline`: floating pill (`--gd-raised`, `--gd-warning` border) with attempt/countdown text, `Retry now`, and `Reload`. | `auth_required` / `failed`: `--gd-danger` border with clear action copy (`Reload` or `Retry now` + `Reload`). | Transient `Reconnected` notice (`--gd-success` border, auto-hides after `2s`) while syncing sidebar dot and tmux tree. |
+| **Icon Toolbars** (`.btn-icon-only`, `.clws-icon-btn`) | Hairline `--gd-border`, `--gd-muted`/`--gd-text` glyph, `aria-label` + `title` + `.sr-only` text. | Pressed/active (`aria-pressed="true"` / `.is-active`): `--gd-accent` border/text; recording mic uses `--gd-danger`. | Disabled/unavailable: `opacity: 0.45`, `cursor: not-allowed`; copy error swaps icon to `bi-exclamation-triangle`. | Transient confirmation swaps glyph (`bi-check2` / `bi-clipboard-check`) without shifting button width. |
+| **Install App Button** (`#btn-install-app`, `#web-shell-install-app`) | Hidden when already `display-mode: standalone` or before `beforeinstallprompt` fires. | Prompt in flight: button disabled (single-flight re-entrancy guard) while awaiting `userChoice`. | Dismissed or unavailable: button hides cleanly with zero thrown errors. | `accepted` / `appinstalled`: button hides and announces installation via polite live region. |
+
+### Graphite Desk App Icons & Dual Installable PWA
+
+- **Brain ACP Chat** (`id: "/?app=brain-acp-chat"`, `name: "Brain ACP Chat"`, `short_name: "Brain Chat"`): `#0b0e14` canvas, `#141a23`/`#263141` frame, `#5eead4` neural/chat spark emblem, `#e6ebf2` accent nodes.
+- **Web Shell** (`id: "/?app=cognitive-web-shell"`, `name: "Cognitive Lead Web Shell"`, `short_name: "Web Shell"`): `#0b0e14` canvas, `#263141` border, `#5eead4` `>` prompt chevron, `#e6ebf2` `_` cursor bar.
+- Both surfaces generate icons deterministically via pure Python stdlib (`struct` + `zlib`, zero committed binaries): `180x180` (`apple-touch-icon`), `192x192` (`any`), `512x512` (`any`), `512x512` (`maskable` with full-bleed `#0b0e14` background and 20% safe-zone inset), plus scalable `icon.svg`. Service workers remain zero-cache notification workers only (zero `fetch` handlers).

 ## 5. Layout Principles

diff --git a/brain-viewer/DECISIONS.md b/brain-viewer/DECISIONS.md
index a16c60d..654ae33 100644
--- a/brain-viewer/DECISIONS.md
+++ b/brain-viewer/DECISIONS.md
@@ -104,6 +104,13 @@
 - **Consequences:** Both Dark and Light themes render consistent Latin, Persian/RTL, and monospace typography with zero FOIT offline fallback (`display=swap`) and strict CSP compliance.
 - **Rollback:** Revert `DESIGN.md`, `tools/prompt-composer/theme.css`, `brain-viewer/server.py`, `brain-viewer/static/{index.html,viewer.css}`, and `tests/test_brain_viewer.py` font/CSP changes and bump asset query strings back to `?v=11`.

+## [2026-12-25] ADR-019: Icon-Only Chrome Buttons (`bootstrap-icons@1.11.3` SRI) and Chrome-Installable PWA
+
+- **Context:** Text-labeled chrome/toolbar/action buttons crowded narrow mobile and desktop viewports, and Brain ACP Chat lacked a Web App Manifest, app icons, and `beforeinstallprompt` install button for standalone Chrome installation.
+- **Decision:** Adopt Option O1: load `bootstrap-icons@1.11.3` from pinned jsDelivr CDN with verified SHA-384 SRI (`sha384-XGjxtQfXaH2tnPFa9x+ruJTuLE3Aa6LhHSWRr1XeTyhezb4abCG4ccI5AkVDxqC+`, zero vendoring), allow `https://cdn.jsdelivr.net` in `font-src` and add `manifest-src 'self'` in `_CSP`, convert chrome/toolbar/action buttons to compact `.btn-icon-only` controls with `<i class="bi ...">` + `<span class="sr-only">`, create pure-stdlib `brain-viewer/pwa_icons.py` (`180`/`192`/`512`/`maskable-512` PNG + SVG + `/manifest.webmanifest`), expose public `GET`-only PWA routes in `brain-viewer/server.py`, wire `#btn-install-app` (`beforeinstallprompt` / `appinstalled` with single-flight re-entrancy guard and standalone hide), keep `sw.js` zero-cache with zero `fetch` handlers, and bump assets to `?v=17`.
+- **Consequences:** Both desktop and mobile UIs are denser and installable as standalone Graphite Desk apps without vendored binaries or offline reply caching.
+- **Rollback:** Revert `brain-viewer/pwa_icons.py`, `brain-viewer/server.py`, `brain-viewer/static/{index.html,viewer.css,viewer.js}`, and `DESIGN.md`, and restore `?v=16`.
+
 ## [2026-12-25] ADR-018: Unified Typography Zoom, Multi-Voice Drafts (IndexedDB), and Client Download

 - **Context:** Switching chat sessions destroyed recorded draft voice clips (`pendingVoiceClip` was a singleton cleared inside `selectSession()`), users could not record multiple voice clips or download drafts locally before sending, and small `0.72–0.78rem` metadata labels hurt readability.
diff --git a/brain-viewer/README.md b/brain-viewer/README.md
index 98b7866..cde4263 100644
--- a/brain-viewer/README.md
+++ b/brain-viewer/README.md
@@ -11,7 +11,7 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero
 - `hub.py` — In-memory async pub/sub fan-out to connected SSE clients scoped by `session_id`.
 - `auth.py` — PBKDF2-HMAC-SHA256 (`600_000` iterations) login aligned with `mcp-planner-server/manage_users.py`, `UserStore` with `(st_mtime_ns, st_ctime_ns, st_size, st_ino)` stat-keyed caching + `threading.Lock` for immediate revocation without re-parsing JSON on every SSE frame, and a sliding login rate limiter.
 - `clock.py` — Injectable UTC clock (`Clock`, `SystemClock`, `FixedClock`).
-- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `sw.js`, `?v=16`) Google Fonts v2 typography (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) with Dark/Light `--gd-sans` and `--gd-mono` token parity, persisted `A-`/`100%`/`A+` font zoom (`bv_font_scale_v1`, `[0.85, 1.35]`), `#bv-a11y-status` polite live region, `#acp-meta-bar` telemetry strip, Focus Mode (`#btn-focus-mode` + persisted `bv_focus_mode` collapsing sidebar, header, and meta bar), Browser Fullscreen (`#btn-fullscreen-toggle` with graceful CSS fallback when `requestFullscreen` is unavailable or denied), floating always-reachable `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`), `Alt+Shift+F` shortcut and prioritized `Escape` unwind (`#selection-comment-popover` -> `#notify-popover` -> `#phrases-menu` -> `#slash-menu` -> open row actions -> mobile drawer -> Focus Mode), `#btn-notify-settings` / `#notify-popover` turn alerts with explicit-click permission, privacy-safe `Reply ready` bodies unless preview is enabled, and a `(N) Brain ACP Chat` title badge cleared on focus, visibility, or logout, one-click `#btn-paste-clipboard` with `>= 4 KB` chip parity, and insert-only `#btn-quick-phrases` / `#phrases-menu` workflow phrases that never auto-send approval literals, inline selection commenting (`#selection-comment-popover`, `#review-comments-tray`, `bv_review_comments:<id>` `localStorage` queue, `Jump`/`Edit`/`Clear all`, structured `### Manager Inline Review Comments` with `> **MANAGER REVIEW:**` submission across Markdown, OpenUI, and Code fences), windowed message history (`MESSAGE_PAGE_SIZE = 20`, `#load-older-bar` scroll-anchored prepend on click or upward scroll `<= 80px`, `after_seq` delta reconciliation, `.msg-card` `content-visibility: auto`), lazy Mermaid rendering on `<details>` expand (`toggle`), O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI rendered once on `done`), `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl`, active voice capture/preview URLs and `bv_voice_drafts_v1` IndexedDB store, Focus Mode, Fullscreen, and row actions, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) plus `pinToBottomOnSessionLoad` settled scroll-to-bottom after `content-visibility` layout + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + swipe-to-reveal and `⋯` single-open sidebar row actions (pin/inline-rename/archive/2-click delete) + compact responsive header, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + dynamic `mediaInputEl.accept` + inline validation errors + clipboard file paste), inline multi-voice recording (`#btn-record-voice` with `#voice-count-badge` capability-gated + hybrid `#voice-tray` preserving `#voice-preview-audio` for single clip and `#voice-clips-list` for 2–4 clips + per-clip client Download with sanitized UTC filename + per-session `Map` + fail-soft `bv_voice_drafts_v1` IndexedDB persistence + `#btn-voice-add` up to combined cap 4 + retry preservation on error and zero-leak `MediaStreamTrack`/object-URL cleanup), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.
+- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `sw.js`, `?v=17`) Google Fonts v2 typography (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) plus pinned `bootstrap-icons@1.11.3` CDN CSS with SHA-384 SRI, icon-only chrome controls (`.btn-icon-only` + `.sr-only`), Chrome-installable PWA (`#btn-install-app`, `/manifest.webmanifest`, `pwa_icons.py` pure-stdlib `180`/`192`/`512`/`maskable-512` PNG + SVG icons), Dark/Light `--gd-sans` and `--gd-mono` token parity, persisted `A-`/`100%`/`A+` font zoom (`bv_font_scale_v1`, `[0.85, 1.35]`), `#bv-a11y-status` polite live region, `#acp-meta-bar` telemetry strip, Focus Mode (`#btn-focus-mode` + persisted `bv_focus_mode` collapsing sidebar, header, and meta bar), Browser Fullscreen (`#btn-fullscreen-toggle` with graceful CSS fallback when `requestFullscreen` is unavailable or denied), floating always-reachable `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`), `Alt+Shift+F` shortcut and prioritized `Escape` unwind (`#selection-comment-popover` -> `#notify-popover` -> `#phrases-menu` -> `#slash-menu` -> open row actions -> mobile drawer -> Focus Mode), `#btn-notify-settings` / `#notify-popover` turn alerts with explicit-click permission, privacy-safe `Reply ready` bodies unless preview is enabled, and a `(N) Brain ACP Chat` title badge cleared on focus, visibility, or logout, one-click `#btn-paste-clipboard` with `>= 4 KB` chip parity, and insert-only `#btn-quick-phrases` / `#phrases-menu` workflow phrases that never auto-send approval literals, inline selection commenting (`#selection-comment-popover`, `#review-comments-tray`, `bv_review_comments:<id>` `localStorage` queue, `Jump`/`Edit`/`Clear all`, structured `### Manager Inline Review Comments` with `> **MANAGER REVIEW:**` submission across Markdown, OpenUI, and Code fences), windowed message history (`MESSAGE_PAGE_SIZE = 20`, `#load-older-bar` scroll-anchored prepend on click or upward scroll `<= 80px`, `after_seq` delta reconciliation, `.msg-card` `content-visibility: auto`), lazy Mermaid rendering on `<details>` expand (`toggle`), O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI rendered once on `done`), `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl`, active voice capture/preview URLs and `bv_voice_drafts_v1` IndexedDB store, Focus Mode, Fullscreen, and row actions, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) plus `pinToBottomOnSessionLoad` settled scroll-to-bottom after `content-visibility` layout + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + swipe-to-reveal and `⋯` single-open sidebar row actions (pin/inline-rename/archive/2-click delete) + compact responsive header, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + dynamic `mediaInputEl.accept` + inline validation errors + clipboard file paste), inline multi-voice recording (`#btn-record-voice` with `#voice-count-badge` capability-gated + hybrid `#voice-tray` preserving `#voice-preview-audio` for single clip and `#voice-clips-list` for 2–4 clips + per-clip client Download with sanitized UTC filename + per-session `Map` + fail-soft `bv_voice_drafts_v1` IndexedDB persistence + `#btn-voice-add` up to combined cap 4 + retry preservation on error and zero-leak `MediaStreamTrack`/object-URL cleanup), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.

 ## Key Risks & Invariants

diff --git a/brain-viewer/pwa_icons.py b/brain-viewer/pwa_icons.py
new file mode 100644
index 0000000..65aa3cc
--- /dev/null
+++ b/brain-viewer/pwa_icons.py
@@ -0,0 +1,188 @@
+# Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
+"""Pure-stdlib Graphite Desk PWA manifest and icon generator for Brain ACP Chat.
+
+Generates deterministic SVG and RGBA PNG icons (180, 192, 512, and maskable
+512 with a 20% safe-zone inset) using only Python stdlib (``functools``,
+``json``, ``struct``, ``zlib``) — zero Pillow dependency and zero committed
+binary image assets.
+"""
+
+from __future__ import annotations
+
+import functools
+import json
+import struct
+import zlib
+
+# Graphite Desk dark palette tokens (aligned with DESIGN.md).
+_BG = (0x0B, 0x0E, 0x14, 0xFF)
+_SURFACE = (0x14, 0x1A, 0x23, 0xFF)
+_BORDER = (0x26, 0x31, 0x41, 0xFF)
+_ACCENT = (0x5E, 0xEA, 0xD4, 0xFF)
+_INFO = (0x7D, 0xD3, 0xFC, 0xFF)
+_TEXT = (0xE6, 0xEB, 0xF2, 0xFF)
+_TRANSPARENT = (0, 0, 0, 0)
+
+BRAIN_MANIFEST_DICT: dict[str, object] = {
+    "id": "/?app=brain-acp-chat",
+    "name": "Brain ACP Chat",
+    "short_name": "Brain Chat",
+    "description": "Cognitive Lead zero-tool ACP Brain chat workbench",
+    "start_url": "/",
+    "scope": "/",
+    "display": "standalone",
+    "background_color": "#0b0e14",
+    "theme_color": "#0b0e14",
+    "icons": [
+        {
+            "src": "/icon-192.png",
+            "sizes": "192x192",
+            "type": "image/png",
+            "purpose": "any",
+        },
+        {
+            "src": "/icon-512.png",
+            "sizes": "512x512",
+            "type": "image/png",
+            "purpose": "any",
+        },
+        {
+            "src": "/icon-maskable-512.png",
+            "sizes": "512x512",
+            "type": "image/png",
+            "purpose": "maskable",
+        },
+        {
+            "src": "/icon.svg",
+            "sizes": "any",
+            "type": "image/svg+xml",
+            "purpose": "any",
+        },
+    ],
+}
+
+
+def build_brain_manifest_bytes() -> bytes:
+    """Return the canonical UTF-8 Web App Manifest JSON for Brain ACP Chat."""
+    return json.dumps(BRAIN_MANIFEST_DICT, separators=(",", ":")).encode("utf-8")
+
+
+def build_brain_svg_icon() -> bytes:
+    """Return the scalable Graphite Desk Brain ACP Chat SVG icon (no scripts)."""
+    svg = (
+        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
+        '<rect x="2" y="2" width="60" height="60" rx="14" fill="#0b0e14" stroke="#263141" stroke-width="3"/>'
+        '<rect x="10" y="12" width="44" height="32" rx="9" fill="#141a23" stroke="#5eead4" stroke-width="2.5"/>'
+        '<path d="M22 44 L18 53 L30 44" fill="#141a23" stroke="#5eead4" stroke-width="2.5" stroke-linejoin="round"/>'
+        '<path d="M32 19 L34.8 26.2 L42 29 L34.8 31.8 L32 39 L29.2 31.8 L22 29 L29.2 26.2 Z" fill="#5eead4"/>'
+        '<circle cx="19" cy="21" r="2.2" fill="#e6ebf2"/>'
+        '<circle cx="45" cy="21" r="2.2" fill="#7dd3fc"/>'
+        '<circle cx="45" cy="36" r="2" fill="#e6ebf2"/>'
+        "</svg>"
+    )
+    return svg.encode("utf-8")
+
+
+def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
+    crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
+    return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)
+
+
+def _in_round_rect(x: float, y: float, x0: float, y0: float, x1: float, y1: float, r: float) -> bool:
+    if x < x0 or x > x1 or y < y0 or y > y1:
+        return False
+    cx = max(x0 + r, min(x, x1 - r))
+    cy = max(y0 + r, min(y, y1 - r))
+    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r
+
+
+def _in_circle(x: float, y: float, cx: float, cy: float, r: float) -> bool:
+    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r
+
+
+def _in_spark(x: float, y: float, cx: float, cy: float, outer: float, inner: float) -> bool:
+    """Return True inside a 4-point diamond/star spark centered at (cx, cy)."""
+    dx = abs(x - cx)
+    dy = abs(y - cy)
+    if dx > outer or dy > outer:
+        return False
+    # Concave astroid-like approximation for crisp pixel rendering.
+    return (dx / outer) ** 0.55 + (dy / outer) ** 0.55 <= 1.0 or (dx + dy <= inner)
+
+
+def _sample_brain_pixel(u: float, v: float, *, maskable: bool) -> tuple[int, int, int, int]:
+    """Sample one normalized icon coordinate ``(u, v)`` in ``[0, 64]``."""
+    if maskable:
+        # Full-bleed background with 20% safe-zone inset (scale 0.6 centered at 32,32).
+        su = (u - 32.0) / 0.6 + 32.0
+        sv = (v - 32.0) / 0.6 + 32.0
+        if not (0.0 <= su <= 64.0 and 0.0 <= sv <= 64.0):
+            return _BG
+        u, v = su, sv
+    else:
+        if not _in_round_rect(u, v, 1.0, 1.0, 63.0, 63.0, 14.0):
+            return _TRANSPARENT
+        if not _in_round_rect(u, v, 4.0, 4.0, 60.0, 60.0, 11.5):
+            return _BORDER
+
+    # Outer chat bubble border + inner raised surface.
+    in_bubble_outer = _in_round_rect(u, v, 10.0, 12.0, 54.0, 44.0, 9.0)
+    in_bubble_inner = _in_round_rect(u, v, 12.8, 14.8, 51.2, 41.2, 6.8)
+    # Chat tail triangle pointing down-left.
+    in_tail = (43.0 <= v <= 53.0) and (u >= 18.0 + (53.0 - v) * 0.25) and (u <= 30.0 - (v - 43.0) * 1.1)
+
+    if _in_spark(u, v, 32.0, 28.0, 10.8, 4.2):
+        return _ACCENT
+    if _in_circle(u, v, 19.0, 21.0, 2.3):
+        return _TEXT
+    if _in_circle(u, v, 45.0, 21.0, 2.3):
+        return _INFO
+    if _in_circle(u, v, 45.0, 35.0, 2.1):
+        return _TEXT
+    if in_bubble_inner:
+        return _SURFACE
+    if in_bubble_outer or in_tail:
+        return _ACCENT
+    return _BG
+
+
+@functools.lru_cache(maxsize=8)
+def build_brain_png_icon(size: int, *, maskable: bool = False) -> bytes:
+    """Render a deterministic RGBA PNG icon of exact dimensions ``(size, size)``.
+
+    Uses a crisp base grid with integer row/column upscaling so 512x512 icons
+    encode in a few milliseconds using pure stdlib ``zlib`` + ``struct``.
+    """
+    if size <= 0 or size > 2048:
+        raise ValueError(f"icon size out of bounds: {size}")
+    if size >= 256 and size % 4 == 0:
+        scale = 4
+    elif size >= 180 and size % 2 == 0:
+        scale = 2
+    else:
+        scale = 1
+    base = size // scale
+
+    raw_rows = bytearray()
+    for by in range(base):
+        v = ((by + 0.5) / base) * 64.0
+        row_pixels = bytearray(base * scale * 4)
+        offset = 0
+        for bx in range(base):
+            u = ((bx + 0.5) / base) * 64.0
+            r, g, b, a = _sample_brain_pixel(u, v, maskable=maskable)
+            chunk = bytes((r, g, b, a)) * scale
+            row_pixels[offset : offset + len(chunk)] = chunk
+            offset += len(chunk)
+        for _ in range(scale):
+            raw_rows.append(0)  # PNG filter type 0 (None)
+            raw_rows.extend(row_pixels)
+
+    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
+    idat = zlib.compress(bytes(raw_rows), level=6)
+    return (
+        b"\x89PNG\r\n\x1a\n"
+        + _png_chunk(b"IHDR", ihdr)
+        + _png_chunk(b"IDAT", idat)
+        + _png_chunk(b"IEND", b"")
+    )
diff --git a/brain-viewer/server.py b/brain-viewer/server.py
index e41c2f5..1b843fa 100644
--- a/brain-viewer/server.py
+++ b/brain-viewer/server.py
@@ -29,7 +29,7 @@ if str(_DIR) not in sys.path:
 import uvicorn
 from starlette.applications import Starlette
 from starlette.requests import Request
-from starlette.responses import FileResponse, JSONResponse, StreamingResponse
+from starlette.responses import FileResponse, JSONResponse, Response, StreamingResponse
 from starlette.routing import Route

 from acp_bridge import AcpBridgeManager, _extract_selected_config
@@ -37,6 +37,11 @@ from audio import AudioTranscodeError, AudioTranscoder, normalize_media_mime
 from auth import LoginRateLimiter, UserStore, hash_session_token
 from clock import Clock, SystemClock
 from hub import ViewerHub
+from pwa_icons import (
+    build_brain_manifest_bytes,
+    build_brain_png_icon,
+    build_brain_svg_icon,
+)
 from store import ViewerStore

 SESSION_COOKIE = "bv_session"
@@ -57,9 +62,10 @@ _CSP = (
     "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com; "
     "img-src 'self' data:; "
     "media-src 'self' blob:; "
-    "font-src 'self' data: https://fonts.gstatic.com; "
+    "font-src 'self' data: https://fonts.gstatic.com https://cdn.jsdelivr.net; "
     "connect-src 'self'; "
     "worker-src 'self'; "
+    "manifest-src 'self'; "
     "base-uri 'none'; "
     "form-action 'self'; "
     "frame-ancestors 'none'"
@@ -335,6 +341,54 @@ def create_app(
             },
         )

+    async def manifest_asset(_request: Request) -> Response:
+        """Serve the Brain ACP Chat Web App Manifest for standalone installation."""
+        return Response(
+            content=build_brain_manifest_bytes(),
+            media_type="application/manifest+json; charset=utf-8",
+            headers={"Cache-Control": "no-cache"},
+        )
+
+    async def icon_svg_asset(_request: Request) -> Response:
+        """Serve the scalable Graphite Desk Brain ACP Chat SVG icon."""
+        return Response(
+            content=build_brain_svg_icon(),
+            media_type="image/svg+xml; charset=utf-8",
+            headers={"Cache-Control": "public, max-age=3600"},
+        )
+
+    async def icon_180_asset(_request: Request) -> Response:
+        """Serve the 180x180 Apple touch PNG icon."""
+        return Response(
+            content=build_brain_png_icon(180),
+            media_type="image/png",
+            headers={"Cache-Control": "public, max-age=3600"},
+        )
+
+    async def icon_192_asset(_request: Request) -> Response:
+        """Serve the 192x192 PWA PNG icon."""
+        return Response(
+            content=build_brain_png_icon(192),
+            media_type="image/png",
+            headers={"Cache-Control": "public, max-age=3600"},
+        )
+
+    async def icon_512_asset(_request: Request) -> Response:
+        """Serve the 512x512 PWA PNG icon."""
+        return Response(
+            content=build_brain_png_icon(512),
+            media_type="image/png",
+            headers={"Cache-Control": "public, max-age=3600"},
+        )
+
+    async def icon_maskable_512_asset(_request: Request) -> Response:
+        """Serve the 512x512 maskable PWA PNG icon (20% safe-zone inset)."""
+        return Response(
+            content=build_brain_png_icon(512, maskable=True),
+            media_type="image/png",
+            headers={"Cache-Control": "public, max-age=3600"},
+        )
+
     async def static_asset(request: Request) -> FileResponse | JSONResponse:
         name = str(request.path_params.get("name") or "")
         if name not in _STATIC_ALLOWLIST:
@@ -971,6 +1025,12 @@ def create_app(
         routes=[
             Route("/", index, methods=["GET"]),
             Route("/sw.js", sw_asset, methods=["GET"]),
+            Route("/manifest.webmanifest", manifest_asset, methods=["GET"]),
+            Route("/icon.svg", icon_svg_asset, methods=["GET"]),
+            Route("/apple-touch-icon.png", icon_180_asset, methods=["GET"]),
+            Route("/icon-192.png", icon_192_asset, methods=["GET"]),
+            Route("/icon-512.png", icon_512_asset, methods=["GET"]),
+            Route("/icon-maskable-512.png", icon_maskable_512_asset, methods=["GET"]),
             Route("/static/{name:path}", static_asset, methods=["GET"]),
             Route("/composer/{name:path}", composer_asset, methods=["GET"]),
             Route("/api/health", health, methods=["GET"]),
diff --git a/brain-viewer/static/index.html b/brain-viewer/static/index.html
index 59ef0b8..ca60c94 100644
--- a/brain-viewer/static/index.html
+++ b/brain-viewer/static/index.html
@@ -4,6 +4,14 @@
     <meta charset="utf-8" />
     <meta name="viewport" content="width=device-width, initial-scale=1" />
     <title>Brain ACP Chat</title>
+    <meta name="theme-color" content="#0b0e14" />
+    <meta name="mobile-web-app-capable" content="yes" />
+    <meta name="apple-mobile-web-app-capable" content="yes" />
+    <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent" />
+    <meta name="apple-mobile-web-app-title" content="Brain Chat" />
+    <link rel="icon" type="image/svg+xml" href="/icon.svg" />
+    <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png" />
+    <link rel="manifest" href="/manifest.webmanifest" />
     <link rel="preconnect" href="https://fonts.googleapis.com" />
     <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
     <link
@@ -16,8 +24,14 @@
       integrity="sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH"
       crossorigin="anonymous"
     />
-    <link rel="stylesheet" href="/composer/theme.css?v=16" />
-    <link rel="stylesheet" href="/static/viewer.css?v=16" />
+    <link
+      rel="stylesheet"
+      href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css"
+      integrity="sha384-XGjxtQfXaH2tnPFa9x+ruJTuLE3Aa6LhHSWRr1XeTyhezb4abCG4ccI5AkVDxqC+"
+      crossorigin="anonymous"
+    />
+    <link rel="stylesheet" href="/composer/theme.css?v=17" />
+    <link rel="stylesheet" href="/static/viewer.css?v=17" />
   </head>
   <body>
     <main class="app-root">
@@ -56,9 +70,12 @@
             <button
               type="button"
               id="btn-new-chat"
-              class="btn btn-sm btn-primary new-chat-btn"
+              class="btn btn-sm btn-primary new-chat-btn btn-icon-only"
+              title="New chat"
+              aria-label="New chat"
             >
-              + New Chat
+              <i class="bi bi-plus-lg" aria-hidden="true"></i>
+              <span class="sr-only">+ New Chat</span>
             </button>
           </div>
           <div class="inbox-search-wrap">
@@ -79,20 +96,33 @@
           >
             <button
               type="button"
-              class="inbox-filter-btn active"
+              class="inbox-filter-btn btn-icon-only active"
               data-filter="all"
+              title="All chats"
+              aria-label="All chats"
             >
-              All
+              <i class="bi bi-chat-dots" aria-hidden="true"></i>
+              <span class="sr-only">All</span>
             </button>
-            <button type="button" class="inbox-filter-btn" data-filter="pinned">
-              Pinned
+            <button
+              type="button"
+              class="inbox-filter-btn btn-icon-only"
+              data-filter="pinned"
+              title="Pinned chats"
+              aria-label="Pinned chats"
+            >
+              <i class="bi bi-pin-angle" aria-hidden="true"></i>
+              <span class="sr-only">Pinned</span>
             </button>
             <button
               type="button"
-              class="inbox-filter-btn"
+              class="inbox-filter-btn btn-icon-only"
               data-filter="archived"
+              title="Archived chats"
+              aria-label="Archived chats"
             >
-              Archived
+              <i class="bi bi-archive" aria-hidden="true"></i>
+              <span class="sr-only">Archived</span>
             </button>
           </div>
           <nav
@@ -115,21 +145,23 @@
           <button
             type="button"
             id="btn-exit-focus"
-            class="btn btn-sm header-btn"
+            class="btn btn-sm header-btn btn-icon-only"
             title="Restore sidebar and header controls (Esc)"
             aria-label="Restore header and sidebar"
           >
-            Show controls
+            <i class="bi bi-eye" aria-hidden="true"></i>
+            <span class="sr-only">Show controls</span>
           </button>
           <button
             type="button"
             id="btn-focus-fullscreen"
-            class="btn btn-sm header-btn"
+            class="btn btn-sm header-btn btn-icon-only"
             title="Toggle browser fullscreen"
             aria-label="Toggle browser fullscreen"
             aria-pressed="false"
           >
-            Fullscreen
+            <i class="bi bi-fullscreen" aria-hidden="true"></i>
+            <span class="sr-only">Fullscreen</span>
           </button>
         </div>

@@ -143,10 +175,12 @@
           <button
             type="button"
             id="btn-selection-comment"
-            class="btn btn-sm btn-primary selection-comment-trigger"
+            class="btn btn-sm btn-primary selection-comment-trigger btn-icon-only"
+            title="Add review comment on selection"
             aria-label="Add review comment on selection"
           >
-            Comment
+            <i class="bi bi-chat-left-quote" aria-hidden="true"></i>
+            <span class="sr-only">Comment</span>
           </button>
           <div
             id="selection-comment-editor"
@@ -181,16 +215,22 @@
               <button
                 type="button"
                 id="btn-selection-comment-cancel"
-                class="btn btn-sm header-btn"
+                class="btn btn-sm header-btn btn-icon-only"
+                title="Cancel comment"
+                aria-label="Cancel comment"
               >
-                Cancel
+                <i class="bi bi-x-lg" aria-hidden="true"></i>
+                <span class="sr-only">Cancel</span>
               </button>
               <button
                 type="button"
                 id="btn-selection-comment-save"
-                class="btn btn-sm btn-primary"
+                class="btn btn-sm btn-primary btn-icon-only"
+                title="Add comment"
+                aria-label="Add comment"
               >
-                Add
+                <i class="bi bi-check-lg" aria-hidden="true"></i>
+                <span class="sr-only">Add</span>
               </button>
             </div>
           </div>
@@ -201,11 +241,13 @@
             <button
               type="button"
               id="btn-sidebar-toggle"
-              class="btn btn-sm header-btn"
+              class="btn btn-sm header-btn btn-icon-only"
+              title="Toggle sidebar"
               aria-label="Toggle sidebar"
               aria-expanded="true"
             >
-              Chats
+              <i class="bi bi-layout-sidebar" aria-hidden="true"></i>
+              <span class="sr-only">Chats</span>
             </button>
             <h1>Brain ACP Chat</h1>
             <span
@@ -225,56 +267,76 @@
             >
             <div class="header-actions">
               <div class="font-zoom-group" role="group" aria-label="Chat text size">
-                <button type="button" id="btn-font-dec" class="btn-icon-sm font-zoom-btn" aria-label="Decrease text size" title="Decrease text size">A-</button>
+                <button type="button" id="btn-font-dec" class="btn-icon-sm font-zoom-btn btn-icon-only" aria-label="Decrease text size" title="Decrease text size"><i class="bi bi-dash-lg" aria-hidden="true"></i><span class="sr-only">A-</span></button>
                 <button type="button" id="btn-font-reset" class="btn-icon-sm font-zoom-reset" aria-label="Reset text size to 100%" title="Reset text size">100%</button>
-                <button type="button" id="btn-font-inc" class="btn-icon-sm font-zoom-btn" aria-label="Increase text size" title="Increase text size">A+</button>
+                <button type="button" id="btn-font-inc" class="btn-icon-sm font-zoom-btn btn-icon-only" aria-label="Increase text size" title="Increase text size"><i class="bi bi-plus-lg" aria-hidden="true"></i><span class="sr-only">A+</span></button>
               </div>
+              <button
+                type="button"
+                id="btn-install-app"
+                class="btn btn-sm header-btn btn-icon-only"
+                title="Install Brain ACP Chat app"
+                aria-label="Install Brain ACP Chat app"
+                hidden
+              >
+                <i class="bi bi-download" aria-hidden="true"></i>
+                <span class="sr-only">Install app</span>
+              </button>
               <button
                 type="button"
                 id="btn-focus-mode"
-                class="btn btn-sm header-btn"
+                class="btn btn-sm header-btn btn-icon-only"
                 title="Collapse surrounding controls (Alt+Shift+F)"
                 aria-label="Toggle focus mode"
                 aria-pressed="false"
               >
-                Focus
+                <i class="bi bi-arrows-angle-expand" aria-hidden="true"></i>
+                <span class="sr-only">Focus</span>
               </button>
               <button
                 type="button"
                 id="btn-fullscreen-toggle"
-                class="btn btn-sm header-btn"
+                class="btn btn-sm header-btn btn-icon-only"
                 title="Toggle fullscreen focus mode"
                 aria-label="Toggle fullscreen mode"
                 aria-pressed="false"
               >
-                Fullscreen
+                <i class="bi bi-fullscreen" aria-hidden="true"></i>
+                <span class="sr-only">Fullscreen</span>
               </button>
               <button
                 type="button"
                 id="btn-notify-settings"
-                class="btn btn-sm header-btn"
+                class="btn btn-sm header-btn btn-icon-only"
+                title="Notification settings"
                 aria-label="Notification settings"
                 aria-haspopup="dialog"
                 aria-expanded="false"
                 aria-controls="notify-popover"
               >
-                Alerts
+                <i class="bi bi-bell" aria-hidden="true"></i>
+                <span class="sr-only">Alerts</span>
               </button>
               <button
                 type="button"
                 id="btn-theme-toggle"
-                class="btn btn-sm header-btn"
+                class="btn btn-sm header-btn btn-icon-only"
+                title="Switch color theme"
                 aria-label="Switch color theme"
               >
-                Light
+                <i class="bi bi-sun" aria-hidden="true"></i>
+                <span class="sr-only">Light</span>
               </button>
               <button
                 type="button"
                 id="btn-logout"
-                class="btn btn-sm header-btn"
+                class="btn btn-sm header-btn btn-icon-only"
+                title="Logout"
+                aria-label="Logout"
                 hidden
               >
-                Logout
+                <i class="bi bi-box-arrow-right" aria-hidden="true"></i>
+                <span class="sr-only">Logout</span>
               </button>
             </div>
           </header>
@@ -340,9 +402,12 @@
               <button
                 type="button"
                 id="btn-retry-load"
-                class="btn btn-sm header-btn"
+                class="btn btn-sm header-btn btn-icon-only"
+                title="Retry loading session"
+                aria-label="Retry loading session"
               >
-                Retry
+                <i class="bi bi-arrow-clockwise" aria-hidden="true"></i>
+                <span class="sr-only">Retry</span>
               </button>
             </div>
             <div id="waiting-state" class="waiting-state">
@@ -368,9 +433,12 @@
               <button
                 type="button"
                 id="btn-load-older"
-                class="btn btn-sm header-btn load-older-btn"
+                class="btn btn-sm header-btn load-older-btn btn-icon-only"
+                title="Load older messages"
+                aria-label="Load older messages"
               >
-                Load older messages
+                <i class="bi bi-clock-history" aria-hidden="true"></i>
+                <span class="sr-only">Load older messages</span>
               </button>
               <span
                 id="load-older-status"
@@ -379,8 +447,9 @@
               ></span>
             </div>
             <div id="feed" class="feed"></div>
-            <button type="button" id="jump-latest" class="jump-latest" hidden>
-              Jump to latest ↓
+            <button type="button" id="jump-latest" class="jump-latest btn-icon-only" title="Jump to latest" aria-label="Jump to latest" hidden>
+              <i class="bi bi-arrow-down" aria-hidden="true"></i>
+              <span class="sr-only">Jump to latest ↓</span>
             </button>
           </div>

@@ -421,52 +490,68 @@
                 <button
                   type="button"
                   id="btn-voice-add"
-                  class="btn btn-sm header-btn btn-secondary-sm"
+                  class="btn btn-sm header-btn btn-secondary-sm btn-icon-only"
+                  title="Record another voice clip"
                   aria-label="Record another voice clip"
                   hidden
                 >
-                  + Add voice
+                  <i class="bi bi-plus-circle" aria-hidden="true"></i>
+                  <span class="sr-only">+ Add voice</span>
                 </button>
                 <button
                   type="button"
                   id="btn-voice-download"
-                  class="btn btn-sm header-btn btn-secondary-sm"
+                  class="btn btn-sm header-btn btn-secondary-sm btn-icon-only"
+                  title="Download recorded voice clip"
                   aria-label="Download recorded voice clip"
                   hidden
                 >
-                  Download
+                  <i class="bi bi-download" aria-hidden="true"></i>
+                  <span class="sr-only">Download</span>
                 </button>
                 <button
                   type="button"
                   id="btn-voice-stop"
-                  class="btn btn-sm btn-primary"
+                  class="btn btn-sm btn-primary btn-icon-only"
+                  title="Stop recording"
+                  aria-label="Stop recording"
                   hidden
                 >
-                  Stop
+                  <i class="bi bi-stop-fill" aria-hidden="true"></i>
+                  <span class="sr-only">Stop</span>
                 </button>
                 <button
                   type="button"
                   id="btn-voice-cancel"
-                  class="btn btn-sm header-btn"
+                  class="btn btn-sm header-btn btn-icon-only"
+                  title="Cancel recording"
+                  aria-label="Cancel recording"
                   hidden
                 >
-                  Cancel
+                  <i class="bi bi-x-lg" aria-hidden="true"></i>
+                  <span class="sr-only">Cancel</span>
                 </button>
                 <button
                   type="button"
                   id="btn-voice-delete"
-                  class="btn btn-sm header-btn voice-delete-btn"
+                  class="btn btn-sm header-btn voice-delete-btn btn-icon-only"
+                  title="Delete recorded voice"
+                  aria-label="Delete recorded voice"
                   hidden
                 >
-                  Delete
+                  <i class="bi bi-trash" aria-hidden="true"></i>
+                  <span class="sr-only">Delete</span>
                 </button>
                 <button
                   type="button"
                   id="btn-voice-send"
-                  class="btn btn-sm btn-primary"
+                  class="btn btn-sm btn-primary btn-icon-only"
+                  title="Send voice"
+                  aria-label="Send voice"
                   hidden
                 >
-                  Send voice
+                  <i class="bi bi-send-fill" aria-hidden="true"></i>
+                  <span class="sr-only">Send voice</span>
                 </button>
               </div>
             </div>
@@ -486,9 +571,12 @@
                 <button
                   type="button"
                   id="btn-clear-review-comments"
-                  class="btn btn-sm header-btn review-comments-clear"
+                  class="btn btn-sm header-btn review-comments-clear btn-icon-only"
+                  title="Clear all review comments"
+                  aria-label="Clear all review comments"
                 >
-                  Clear all
+                  <i class="bi bi-trash" aria-hidden="true"></i>
+                  <span class="sr-only">Clear all</span>
                 </button>
               </div>
               <div id="review-comments-list" class="review-comments-list"></div>
@@ -526,48 +614,59 @@
                 <button
                   type="button"
                   id="btn-attach-media"
-                  class="btn btn-sm header-btn"
+                  class="btn btn-sm header-btn btn-icon-only"
                   title="Attach image or audio"
+                  aria-label="Attach image or audio"
                   hidden
                 >
-                  + Media
+                  <i class="bi bi-paperclip" aria-hidden="true"></i>
+                  <span class="sr-only">+ Media</span>
                 </button>
                 <button
                   type="button"
                   id="btn-record-voice"
-                  class="btn btn-sm header-btn voice-record-btn"
+                  class="btn btn-sm header-btn voice-record-btn btn-icon-only"
                   title="Record voice message"
                   aria-label="Record voice message"
                   hidden
                 >
-                  Voice
+                  <i class="bi bi-mic" aria-hidden="true"></i>
+                  <span class="sr-only">Voice</span>
                   <span id="voice-count-badge" class="voice-badge-count" hidden></span>
                 </button>
                 <button
                   type="button"
                   id="btn-slash-cmds"
-                  class="btn btn-sm header-btn"
+                  class="btn btn-sm header-btn btn-icon-only"
                   title="ACP Slash Commands"
+                  aria-label="ACP Slash Commands"
                   hidden
                 >
-                  /
+                  <i class="bi bi-slash-square" aria-hidden="true"></i>
+                  <span class="sr-only">/</span>
                 </button>
-                <button id="btn-paste-clipboard" type="button" class="btn btn-sm header-btn" title="Paste from clipboard" aria-label="Paste from clipboard">Paste</button>
-                <button id="btn-quick-phrases" type="button" class="btn btn-sm header-btn" title="Insert workflow phrase" aria-label="Insert workflow phrase" aria-haspopup="menu" aria-expanded="false" aria-controls="phrases-menu">Phrases ▾</button>
+                <button id="btn-paste-clipboard" type="button" class="btn btn-sm header-btn btn-icon-only" title="Paste from clipboard" aria-label="Paste from clipboard"><i class="bi bi-clipboard-plus" aria-hidden="true"></i><span class="sr-only">Paste</span></button>
+                <button id="btn-quick-phrases" type="button" class="btn btn-sm header-btn btn-icon-only" title="Insert workflow phrase" aria-label="Insert workflow phrase" aria-haspopup="menu" aria-expanded="false" aria-controls="phrases-menu"><i class="bi bi-lightning-charge" aria-hidden="true"></i><span class="sr-only">Phrases ▾</span></button>
                 <button
                   type="button"
                   id="btn-cancel"
-                  class="btn btn-sm header-btn"
+                  class="btn btn-sm header-btn btn-icon-only"
+                  title="Stop generation"
+                  aria-label="Stop generation"
                   hidden
                 >
-                  Stop
+                  <i class="bi bi-stop-circle" aria-hidden="true"></i>
+                  <span class="sr-only">Stop</span>
                 </button>
                 <button
                   type="submit"
                   id="btn-send"
-                  class="btn btn-sm btn-primary"
+                  class="btn btn-sm btn-primary btn-icon-only"
+                  title="Send message"
+                  aria-label="Send message"
                 >
-                  Send
+                  <i class="bi bi-send-fill" aria-hidden="true"></i>
+                  <span class="sr-only">Send</span>
                 </button>
               </div>
             </div>
@@ -576,14 +675,14 @@
       </section>
     </main>

-    <script src="/composer/openui-preview.js?v=16"></script>
-    <script src="/static/safe-markdown.js?v=16"></script>
-    <script src="/static/segmenter.js?v=16"></script>
+    <script src="/composer/openui-preview.js?v=17"></script>
+    <script src="/static/safe-markdown.js?v=17"></script>
+    <script src="/static/segmenter.js?v=17"></script>
     <script
       src="https://cdn.jsdelivr.net/npm/mermaid@12.4.1/dist/mermaid.min.js"
       integrity="sha384-z0cuOi4jvuyyFKlaE/uufTDT1IuX+FasUgwIYWcQpTQbzihEruzZs4waB7YMxREO"
       crossorigin="anonymous"
     ></script>
-    <script src="/static/viewer.js?v=16"></script>
+    <script src="/static/viewer.js?v=17"></script>
   </body>
 </html>
diff --git a/brain-viewer/static/viewer.css b/brain-viewer/static/viewer.css
index 24ded9d..a9c8f58 100644
--- a/brain-viewer/static/viewer.css
+++ b/brain-viewer/static/viewer.css
@@ -21,6 +21,33 @@
   width: 1px;
 }

+.btn-icon-only {
+  align-items: center;
+  display: inline-flex;
+  gap: 0.25rem;
+  justify-content: center;
+  line-height: 1;
+  min-height: 32px;
+  min-width: 32px;
+  padding: 0.3rem;
+}
+
+.btn-icon-only > .bi {
+  font-size: 1rem;
+  line-height: 1;
+}
+
+.voice-record-btn {
+  position: relative;
+}
+
+@media (max-width: 859px), (pointer: coarse) {
+  .btn-icon-only {
+    min-height: 44px;
+    min-width: 44px;
+  }
+}
+
 .font-zoom-group {
   align-items: center;
   background: var(--gd-raised, #1b2430);
diff --git a/brain-viewer/static/viewer.js b/brain-viewer/static/viewer.js
index 9ffb3ee..ac9abdd 100644
--- a/brain-viewer/static/viewer.js
+++ b/brain-viewer/static/viewer.js
@@ -89,6 +89,7 @@
   var toggleNotifyPreviewEl = document.getElementById("toggle-notify-preview");
   var btnNotifyTestEl = document.getElementById("btn-notify-test");
   var btnLogoutEl = document.getElementById("btn-logout");
+  var btnInstallAppEl = document.getElementById("btn-install-app");
   var btnFontDecEl = document.getElementById("btn-font-dec");
   var btnFontResetEl = document.getElementById("btn-font-reset");
   var btnFontIncEl = document.getElementById("btn-font-inc");
@@ -244,6 +245,132 @@
   var voiceClipSeq = 0;
   var currentFontScale = FONT_SCALE_DEFAULT;
   var voiceIdbPromise = null;
+  var deferredInstallPrompt = null;
+  var installPromptBusy = false;
+
+  /**
+   * Render a Bootstrap Icon + screen-reader label inside a button using pure DOM APIs.
+   * Never uses innerHTML; falls back to textContent for minimal test stubs.
+   */
+  function setButtonIcon(btn, iconClass, label, opts) {
+    if (!btn) return;
+    var text = String(label || "");
+    var titleText = opts && opts.title ? String(opts.title) : text;
+    if (typeof btn.setAttribute === "function") {
+      btn.setAttribute("aria-label", titleText);
+      btn.setAttribute("title", titleText);
+    }
+    if (btn.classList && typeof btn.classList.add === "function") {
+      btn.classList.add("btn-icon-only");
+    }
+    if (typeof document.createElement === "function" && typeof btn.replaceChildren === "function") {
+      var icon = document.createElement("i");
+      icon.className = "bi " + iconClass;
+      if (typeof icon.setAttribute === "function") icon.setAttribute("aria-hidden", "true");
+      var sr = document.createElement("span");
+      sr.className = "sr-only";
+      sr.textContent = text;
+      btn.replaceChildren(icon, sr);
+    } else {
+      btn.textContent = text;
+    }
+  }
+
+  /** Toggle the mic icon inside #btn-record-voice without removing #voice-count-badge. */
+  function syncRecordVoiceIcon(isActive) {
+    if (!btnRecordVoiceEl) return;
+    var cls = "bi " + (isActive ? "bi-mic-fill" : "bi-mic");
+    if (typeof btnRecordVoiceEl.querySelector === "function") {
+      var existing = btnRecordVoiceEl.querySelector("i");
+      if (existing) {
+        existing.className = cls;
+        return;
+      }
+    }
+    if (Array.isArray(btnRecordVoiceEl.children)) {
+      for (var i = 0; i < btnRecordVoiceEl.children.length; i++) {
+        var child = btnRecordVoiceEl.children[i];
+        if (child && String(child.tagName || "").toUpperCase() === "I") {
+          child.className = cls;
+          return;
+        }
+      }
+    }
+  }
+
+  /** Return true when running inside an installed standalone PWA window. */
+  function isStandalonePwa() {
+    try {
+      if (typeof window !== "undefined" && window.matchMedia && window.matchMedia("(display-mode: standalone)").matches) {
+        return true;
+      }
+      if (typeof navigator !== "undefined" && navigator.standalone === true) {
+        return true;
+      }
+    } catch (err) {
+      // Ignore matchMedia errors in older browsers or stubs.
+    }
+    return false;
+  }
+
+  /** Wire Chrome/Edge beforeinstallprompt and appinstalled events to #btn-install-app. */
+  function installBrainPwaPrompt() {
+    if (!btnInstallAppEl || typeof window === "undefined" || typeof window.addEventListener !== "function") {
+      return;
+    }
+    if (isStandalonePwa()) {
+      btnInstallAppEl.hidden = true;
+      return;
+    }
+    window.addEventListener("beforeinstallprompt", function (ev) {
+      if (isStandalonePwa()) {
+        btnInstallAppEl.hidden = true;
+        return;
+      }
+      if (ev && typeof ev.preventDefault === "function") ev.preventDefault();
+      deferredInstallPrompt = ev;
+      btnInstallAppEl.disabled = false;
+      btnInstallAppEl.hidden = false;
+    });
+    window.addEventListener("appinstalled", function () {
+      deferredInstallPrompt = null;
+      installPromptBusy = false;
+      btnInstallAppEl.disabled = false;
+      btnInstallAppEl.hidden = true;
+      announceA11y("Brain ACP Chat installed");
+    });
+    btnInstallAppEl.addEventListener("click", function () {
+      if (installPromptBusy || !deferredInstallPrompt) return;
+      installPromptBusy = true;
+      btnInstallAppEl.disabled = true;
+      var promptEvent = deferredInstallPrompt;
+      deferredInstallPrompt = null;
+      var p;
+      try {
+        p = promptEvent.prompt();
+      } catch (err) {
+        installPromptBusy = false;
+        btnInstallAppEl.disabled = false;
+        btnInstallAppEl.hidden = true;
+        return;
+      }
+      Promise.resolve(p)
+        .then(function () { return promptEvent.userChoice; })
+        .then(function (choice) {
+          if (choice && choice.outcome === "accepted") {
+            announceA11y("Brain ACP Chat installed");
+          }
+        })
+        .catch(function () {
+          // Dismissed or unavailable prompt must never throw.
+        })
+        .then(function () {
+          installPromptBusy = false;
+          btnInstallAppEl.disabled = false;
+          btnInstallAppEl.hidden = true;
+        });
+    });
+  }

   function safeGet(key) {
     try {
@@ -842,11 +969,11 @@
       btnLoadOlderEl.disabled = loadingOlder;
       btnLoadOlderEl.setAttribute("aria-busy", loadingOlder ? "true" : "false");
       if (olderLoadError) {
-        btnLoadOlderEl.textContent = "Retry loading older messages";
+        setButtonIcon(btnLoadOlderEl, "bi-arrow-clockwise", "Retry loading older messages");
       } else if (loadingOlder) {
-        btnLoadOlderEl.textContent = "Loading older messages...";
+        setButtonIcon(btnLoadOlderEl, "bi-hourglass-split", "Loading older messages...");
       } else {
-        btnLoadOlderEl.textContent = "Load older messages";
+        setButtonIcon(btnLoadOlderEl, "bi-clock-history", "Load older messages");
       }
     }
     if (loadOlderStatusEl) {
@@ -886,7 +1013,12 @@
       document.documentElement.setAttribute("data-bs-theme", currentTheme);
     }
     if (btnThemeToggleEl) {
-      btnThemeToggleEl.textContent = currentTheme === "light" ? "Dark" : "Light";
+      setButtonIcon(
+        btnThemeToggleEl,
+        currentTheme === "light" ? "bi-moon-stars" : "bi-sun",
+        currentTheme === "light" ? "Dark" : "Light",
+        { title: currentTheme === "light" ? "Switch to dark theme" : "Switch to light theme" }
+      );
     }
     if (feedEl && typeof feedEl.querySelectorAll === "function") {
       var diagrams = feedEl.querySelectorAll(".mermaid-body");
@@ -1112,12 +1244,22 @@
   function syncFullscreenButtons() {
     var isFs = isBrowserFullscreen();
     if (btnFullscreenToggleEl) {
-      btnFullscreenToggleEl.textContent = isFs ? "Exit FS" : "Fullscreen";
+      setButtonIcon(
+        btnFullscreenToggleEl,
+        isFs ? "bi-fullscreen-exit" : "bi-fullscreen",
+        isFs ? "Exit FS" : "Fullscreen",
+        { title: isFs ? "Exit fullscreen" : "Toggle fullscreen focus mode" }
+      );
       btnFullscreenToggleEl.setAttribute("aria-pressed", isFs ? "true" : "false");
       if (btnFullscreenToggleEl.classList) btnFullscreenToggleEl.classList.toggle("is-active", isFs);
     }
     if (btnFocusFullscreenEl) {
-      btnFocusFullscreenEl.textContent = isFs ? "Exit FS" : "Fullscreen";
+      setButtonIcon(
+        btnFocusFullscreenEl,
+        isFs ? "bi-fullscreen-exit" : "bi-fullscreen",
+        isFs ? "Exit FS" : "Fullscreen",
+        { title: isFs ? "Exit fullscreen" : "Toggle browser fullscreen" }
+      );
       btnFocusFullscreenEl.setAttribute("aria-pressed", isFs ? "true" : "false");
       if (btnFocusFullscreenEl.classList) btnFocusFullscreenEl.classList.toggle("is-active", isFs);
     }
@@ -1155,6 +1297,12 @@
     if (btnFocusModeEl) {
       btnFocusModeEl.setAttribute("aria-pressed", next ? "true" : "false");
       if (btnFocusModeEl.classList) btnFocusModeEl.classList.toggle("is-active", next);
+      setButtonIcon(
+        btnFocusModeEl,
+        next ? "bi-arrows-angle-contract" : "bi-arrows-angle-expand",
+        next ? "Exit focus" : "Focus",
+        { title: "Collapse surrounding controls (Alt+Shift+F)" }
+      );
     }
     if (!opts || !opts.ephemeral) {
       safeSet(FOCUS_STORAGE_KEY, next ? "1" : "0");
@@ -1262,23 +1410,25 @@
   function makeCopyButton(rawText, label) {
     var btn = document.createElement("button");
     btn.type = "button";
-    btn.className = "copy-btn";
-    btn.textContent = label || "Copy";
+    btn.className = "copy-btn btn-icon-only";
+    var baseLabel = label || "Copy";
+    var baseIcon = baseLabel.toLowerCase().indexOf("fence") >= 0 ? "bi-code-square" : "bi-clipboard";
+    setButtonIcon(btn, baseIcon, baseLabel);
     btn.setAttribute("aria-live", "polite");
     btn.addEventListener("click", function (evt) {
       evt.stopPropagation();
       copyTextToClipboard(rawText)
         .then(function () {
-          btn.textContent = "Copied";
+          setButtonIcon(btn, "bi-check2", "Copied");
           setTimeout(function () {
-            btn.textContent = label || "Copy";
+            setButtonIcon(btn, baseIcon, baseLabel);
           }, 1600);
         })
         .catch(function () {
           // Non-blocking feedback: clipboard can fail in insecure contexts or denied permission.
-          btn.textContent = "Copy failed";
+          setButtonIcon(btn, "bi-exclamation-triangle", "Copy failed");
           setTimeout(function () {
-            btn.textContent = label || "Copy";
+            setButtonIcon(btn, baseIcon, baseLabel);
           }, 1600);
         });
     });
@@ -1620,15 +1770,19 @@
       if (details.length >= 2) {
         var toggleBtn = document.createElement("button");
         toggleBtn.type = "button";
-        toggleBtn.className = "msg-action-btn toggle-fences-btn";
-        toggleBtn.textContent = "Expand all";
-        toggleBtn.setAttribute("aria-label", "Expand or collapse all fenced blocks");
+        toggleBtn.className = "msg-action-btn toggle-fences-btn btn-icon-only";
+        setButtonIcon(toggleBtn, "bi-arrows-expand", "Expand all", { title: "Expand or collapse all fenced blocks" });
         toggleBtn.addEventListener("click", function (evt) {
           evt.stopPropagation();
           var allOpen = true;
           details.forEach(function (d) { if (!d.open) allOpen = false; });
           details.forEach(function (d) { d.open = !allOpen; });
-          toggleBtn.textContent = allOpen ? "Expand all" : "Collapse all";
+          setButtonIcon(
+            toggleBtn,
+            allOpen ? "bi-arrows-expand" : "bi-arrows-collapse",
+            allOpen ? "Expand all" : "Collapse all",
+            { title: allOpen ? "Expand all fenced blocks" : "Collapse all fenced blocks" }
+          );
         });
         actions.appendChild(toggleBtn);
       }
@@ -1641,9 +1795,8 @@

       var reuseBtn = document.createElement("button");
       reuseBtn.type = "button";
-      reuseBtn.className = "msg-action-btn reuse-prompt-btn";
-      reuseBtn.textContent = "Reuse";
-      reuseBtn.setAttribute("aria-label", "Edit prompt in composer");
+      reuseBtn.className = "msg-action-btn reuse-prompt-btn btn-icon-only";
+      setButtonIcon(reuseBtn, "bi-arrow-return-left", "Reuse", { title: "Edit prompt in composer" });
       reuseBtn.addEventListener("click", function (evt) {
         evt.stopPropagation();
         if (!chatInputEl) return;
@@ -1946,9 +2099,10 @@
   function flashPasteButtonLabel(label, ms) {
     if (!btnPasteClipboardEl) return;
     if (pasteFeedbackTimer) clearTimeout(pasteFeedbackTimer);
-    btnPasteClipboardEl.textContent = label;
+    var iconCls = label === "Pasted" || label === "Attached" ? "bi-clipboard-check" : "bi-clipboard-plus";
+    setButtonIcon(btnPasteClipboardEl, iconCls, label, { title: label });
     pasteFeedbackTimer = setTimeout(function () {
-      if (btnPasteClipboardEl) btnPasteClipboardEl.textContent = "Paste";
+      if (btnPasteClipboardEl) setButtonIcon(btnPasteClipboardEl, "bi-clipboard-plus", "Paste", { title: "Paste from clipboard" });
       pasteFeedbackTimer = null;
     }, ms);
   }
@@ -2271,9 +2425,10 @@
       var moreBtn = document.createElement("button");
       moreBtn.type = "button";
       moreBtn.className = "session-more-btn";
-      moreBtn.textContent = "⋯";
-      moreBtn.title = "Chat actions";
-      moreBtn.setAttribute("aria-label", "Actions for " + (sess.title || "chat"));
+      setButtonIcon(moreBtn, "bi-three-dots", "⋯", {
+        title: "Chat actions",
+        ariaLabel: "Actions for " + (sess.title || "chat"),
+      });
       moreBtn.setAttribute("aria-expanded", isActionsOpen ? "true" : "false");
       moreBtn.addEventListener("click", function (evt) {
         evt.stopPropagation();
@@ -2287,9 +2442,11 @@
       var pinBtn = document.createElement("button");
       pinBtn.type = "button";
       pinBtn.className = "session-act-btn";
-      pinBtn.title = sess.pinned ? "Unpin chat" : "Pin chat";
-      pinBtn.setAttribute("aria-label", pinBtn.title);
-      pinBtn.textContent = sess.pinned ? "★" : "☆";
+      var pinLabel = sess.pinned ? "Unpin chat" : "Pin chat";
+      setButtonIcon(pinBtn, sess.pinned ? "bi-pin-angle-fill" : "bi-pin-angle", sess.pinned ? "★" : "☆", {
+        title: pinLabel,
+        ariaLabel: pinLabel,
+      });
       pinBtn.tabIndex = isActionsOpen ? 0 : -1;
       pinBtn.addEventListener("click", function (evt) {
         evt.stopPropagation();
@@ -2300,9 +2457,10 @@
       var renameBtn = document.createElement("button");
       renameBtn.type = "button";
       renameBtn.className = "session-act-btn";
-      renameBtn.title = "Rename chat";
-      renameBtn.setAttribute("aria-label", "Rename " + sess.title);
-      renameBtn.textContent = "✎";
+      setButtonIcon(renameBtn, "bi-pencil", "✎", {
+        title: "Rename chat",
+        ariaLabel: "Rename " + sess.title,
+      });
       renameBtn.tabIndex = isActionsOpen ? 0 : -1;
       renameBtn.addEventListener("click", function (evt) {
         evt.stopPropagation();
@@ -2346,9 +2504,11 @@
       var archBtn = document.createElement("button");
       archBtn.type = "button";
       archBtn.className = "session-act-btn";
-      archBtn.title = sess.archived ? "Unarchive chat" : "Archive chat";
-      archBtn.setAttribute("aria-label", archBtn.title);
-      archBtn.textContent = sess.archived ? "↩" : "▤";
+      var archLabel = sess.archived ? "Unarchive chat" : "Archive chat";
+      setButtonIcon(archBtn, sess.archived ? "bi-arrow-counterclockwise" : "bi-archive", sess.archived ? "↩" : "▤", {
+        title: archLabel,
+        ariaLabel: archLabel,
+      });
       archBtn.tabIndex = isActionsOpen ? 0 : -1;
       archBtn.addEventListener("click", function (evt) {
         evt.stopPropagation();
@@ -2360,9 +2520,10 @@
       closeBtn.type = "button";
       var confirming = confirmDeleteId === sess.session_id;
       closeBtn.className = "session-act-btn" + (confirming ? " confirm-delete" : "");
-      closeBtn.setAttribute("aria-label", confirming ? "Confirm delete " + sess.title : "Delete " + sess.title);
-      closeBtn.title = confirming ? "Click again to confirm delete" : "Delete chat";
-      closeBtn.textContent = confirming ? "?" : "×";
+      setButtonIcon(closeBtn, confirming ? "bi-check-lg" : "bi-trash", confirming ? "?" : "×", {
+        title: confirming ? "Click again to confirm delete" : "Delete chat",
+        ariaLabel: confirming ? "Confirm delete " + sess.title : "Delete " + sess.title,
+      });
       closeBtn.tabIndex = isActionsOpen ? 0 : -1;
       closeBtn.addEventListener("click", function (evt) {
         evt.stopPropagation();
@@ -3876,6 +4037,7 @@
     if (btnRecordVoiceEl) {
       btnRecordVoiceEl.classList.toggle("is-active", isRec || isReq);
       btnRecordVoiceEl.disabled = isReq || isRec || isSend || totalMedia >= MAX_VOICE_MEDIA_TOTAL;
+      syncRecordVoiceIcon(isRec || isReq);
     }
     setBusy(sessionBusy);
     if (!voiceTrayEl) return;
@@ -3977,18 +4139,16 @@
             acts.className = "voice-clip-actions";
             var dlBtn = document.createElement("button");
             dlBtn.type = "button";
-            dlBtn.className = "btn btn-sm header-btn";
-            dlBtn.textContent = "Download";
-            dlBtn.setAttribute("aria-label", "Download " + (clip.filename || "voice clip"));
+            dlBtn.className = "btn btn-sm header-btn btn-icon-only";
+            setButtonIcon(dlBtn, "bi-download", "Download", { title: "Download " + (clip.filename || "voice clip") });
             dlBtn.addEventListener("click", function () {
               downloadVoiceClip(clip);
             });
             var rmBtn = document.createElement("button");
             rmBtn.type = "button";
-            rmBtn.className = "btn btn-sm header-btn voice-delete-btn";
-            rmBtn.textContent = "Remove";
+            rmBtn.className = "btn btn-sm header-btn voice-delete-btn btn-icon-only";
+            setButtonIcon(rmBtn, "bi-trash", "Remove", { title: "Remove " + (clip.filename || "voice clip") });
             rmBtn.disabled = isSend;
-            rmBtn.setAttribute("aria-label", "Remove " + (clip.filename || "voice clip"));
             rmBtn.addEventListener("click", function () {
               removeVoiceClipById(activeSessionId, clip.id);
             });
@@ -4027,12 +4187,12 @@
     if (btnVoiceDeleteEl) {
       btnVoiceDeleteEl.hidden = !(isPrev || isSend);
       btnVoiceDeleteEl.disabled = isSend;
-      btnVoiceDeleteEl.textContent = multiMode ? "Clear all (" + clips.length + ")" : "Delete";
+      setButtonIcon(btnVoiceDeleteEl, "bi-trash", multiMode ? "Clear all (" + clips.length + ")" : "Delete");
     }
     if (btnVoiceSendEl) {
       btnVoiceSendEl.hidden = !(isPrev || isSend);
       btnVoiceSendEl.disabled = isSend || sessionBusy;
-      btnVoiceSendEl.textContent = multiMode ? "Send " + clips.length + " clips" : "Send voice";
+      setButtonIcon(btnVoiceSendEl, "bi-send-fill", multiMode ? "Send " + clips.length + " clips" : "Send voice");
     }
   }

@@ -5041,18 +5201,16 @@

       var jumpBtn = document.createElement("button");
       jumpBtn.type = "button";
-      jumpBtn.className = "review-comment-act-btn";
-      jumpBtn.textContent = "Jump";
-      jumpBtn.setAttribute("aria-label", "Jump to commented message");
+      jumpBtn.className = "review-comment-act-btn btn-icon-only";
+      setButtonIcon(jumpBtn, "bi-box-arrow-in-up-right", "Jump", { title: "Jump to commented message" });
       jumpBtn.addEventListener("click", function () {
         jumpToCommentMessage(item.messageId, item.msgSeq);
       });

       var editBtn = document.createElement("button");
       editBtn.type = "button";
-      editBtn.className = "review-comment-act-btn";
-      editBtn.textContent = "Edit";
-      editBtn.setAttribute("aria-label", "Edit review comment");
+      editBtn.className = "review-comment-act-btn btn-icon-only";
+      setButtonIcon(editBtn, "bi-pencil", "Edit", { title: "Edit review comment" });
       editBtn.addEventListener("click", function (evt) {
         if (evt && typeof evt.stopPropagation === "function") evt.stopPropagation();
         var rect = reviewCommentsTrayEl && typeof reviewCommentsTrayEl.getBoundingClientRect === "function"
@@ -5449,6 +5607,7 @@
   showThoughts = safeGet(THOUGHT_STORAGE_KEY) === "1";
   toggleThoughtsEl.checked = showThoughts;
   installBrainNotifications();
+  installBrainPwaPrompt();

   fetchWithTimeout("/api/session", { credentials: "same-origin" })
     .then(function (resp) {
diff --git a/docs/brain-viewer.md b/docs/brain-viewer.md
index bd618e6..534e567 100644
--- a/docs/brain-viewer.md
+++ b/docs/brain-viewer.md
@@ -64,8 +64,8 @@ systemctl --user enable --now brain-viewer.service

 ## Typography & CSP

-- **CDN-first webfonts (`display=swap`) & font zoom:** `brain-viewer`, prompt-composer, planner, and web-shell load `Inter`, `Vazirmatn` (Persian/RTL), and `JetBrains Mono` from Google Fonts v2 CDN. Bootstrap 5.3.3 CSS loads from pinned jsDelivr with SHA-384 SRI (`crossorigin="anonymous"`). Zero vendored frontend assets; `tools/prompt-composer/theme.css` keeps the shared `--gd-sans` / `--gd-mono` tokens across Dark and Light themes. Chat prose defaults to `15.5px` (`12.5px` floor for labels/chips, `14px` mono) and can be zoomed via header `A-`/`100%`/`A+` controls (`bv_font_scale_v1`, `0.85..1.35`).
-- **CSP allowlist (`brain-viewer/server.py`):** `_CSP` permits `style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com` and `font-src 'self' data: https://fonts.gstatic.com`, while keeping `script-src 'self' https://cdn.jsdelivr.net`, `connect-src 'self'`, and `frame-ancestors 'none'`.
+- **CDN-first webfonts (`display=swap`), icon-only buttons & PWA:** `brain-viewer` loads `Inter`, `Vazirmatn` (Persian/RTL), and `JetBrains Mono` from Google Fonts v2 CDN, Bootstrap 5.3.3 CSS, and `bootstrap-icons@1.11.3` CSS from pinned jsDelivr with verified SHA-384 SRI (`crossorigin="anonymous"`). Chrome/toolbar/action buttons use compact `.btn-icon-only` controls (`bi-*` + `.sr-only` + `aria-label` + `title`). Pure-stdlib `brain-viewer/pwa_icons.py` serves public `GET`-only `/manifest.webmanifest` (`id: "/?app=brain-acp-chat"`, `display: "standalone"`), `/icon.svg`, `/apple-touch-icon.png`, `/icon-192.png`, `/icon-512.png`, and `/icon-maskable-512.png`, paired with `#btn-install-app` (`beforeinstallprompt` / `appinstalled`). Zero vendored assets and zero offline caching in `/sw.js`. Chat prose defaults to `15.5px` (`12.5px` floor for labels/chips, `14px` mono) and can be zoomed via header `A-`/`100%`/`A+` controls (`bv_font_scale_v1`, `0.85..1.35`).
+- **CSP allowlist (`brain-viewer/server.py`):** `_CSP` permits `style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com`, `font-src 'self' data: https://fonts.gstatic.com https://cdn.jsdelivr.net`, and `manifest-src 'self'`, while keeping `script-src 'self' https://cdn.jsdelivr.net`, `connect-src 'self'`, and `frame-ancestors 'none'`.

 ## Auto-RTL (Persian / Arabic / RTL Languages)

diff --git a/docs/web-shell.md b/docs/web-shell.md
index 5a185c7..f91c965 100644
--- a/docs/web-shell.md
+++ b/docs/web-shell.md
@@ -237,9 +237,10 @@ The served page includes an in-place `Ctrl+b s` tmux tree sidebar
 - The sidebar `Alerts` button opens a settings popover. Permission is requested only when the operator clicks `Enable permission`. Defaults keep alerts off, suppress them while the tab is focused, include terminal BEL, and leave the chime off.
 - Optional agent config, when the operator wants those CLIs to emit desktop notifications: OpenCode `"attention": {"notifications": true}`; Gemini CLI `"general": {"enableNotifications": true}`.

-## Auto-reconnect & font zoom
+## Auto-reconnect, icon buttons, PWA & font zoom

-- **Two-tier reconnect (`scripts/web-shell-reconnect.js`):** Works in both `WEB_SHELL_SIDEBAR=1` and `WEB_SHELL_SIDEBAR=0`. After a `/ws` close (including clean `1000` and abnormal `1006`), waits `400ms` grace, probes `GET /token` with exponential backoff (`1s..15s`), halts immediately on `401`/`403` (`Session authentication required — reload to sign in`), tries Tier 1 in-place recovery via synthetic `Enter` on `window.term.textarea` (`2500ms` wait), and falls back to Tier 2 reload capped at `3` reloads per `60s` (`sessionStorage` `clws_reload_guard_v1`). A standalone `#web-shell-reconnect-banner` shows status and `Retry now`/`Reload` actions, while `scripts/web-shell-sidebar.js` syncs `#web-shell-conn-dot`, status text, and tmux tree refresh.
+- **Two-tier reconnect (`scripts/web-shell-reconnect.js`):** Works in both `WEB_SHELL_SIDEBAR=1` and `WEB_SHELL_SIDEBAR=0`. After a `/ws` close (including clean `1000` and abnormal `1006`), waits `400ms` grace, probes `GET /token` with exponential backoff (`1s..15s`), halts immediately on `401`/`403` (`Session authentication required — reload to sign in`), tries Tier 1 in-place recovery via synthetic `Enter` on `window.term.textarea` (`2500ms` wait), and falls back to Tier 2 reload capped at `3` reloads per `60s` (`sessionStorage` `clws_reload_guard_v1`). A standalone `#web-shell-reconnect-banner` shows status and icon-only `Retry now`/`Reload` actions, while `scripts/web-shell-sidebar.js` syncs `#web-shell-conn-dot`, status text, and tmux tree refresh.
+- **Icon-first chrome & Chrome-installable PWA:** `scripts/web-shell.sh` loads pinned `bootstrap-icons@1.11.3` CSS with verified SHA-384 SRI in both sidebar modes. With `WEB_SHELL_SIDEBAR=1`, `scripts/web-shell-proxy.py` serves public `GET`-only `/manifest.webmanifest` (`id: "/?app=cognitive-web-shell"`, `display: "standalone"`), `/icon.svg`, `/apple-touch-icon.png`, `/icon-192.png`, `/icon-512.png`, and `/icon-maskable-512.png` (keeping `/`, `/sw.js`, `/ws`, `/token`, and `/api/tmux/*` strictly behind Basic Auth `401`). With `WEB_SHELL_SIDEBAR=0`, the launcher emits an upgraded `data:` URI manifest containing `192x192`, `512x512`, `maskable-512`, and SVG icons. Sidebar `#web-shell-install-app` surfaces Chrome's `beforeinstallprompt` cleanly.
 - **Terminal typography & zoom:** Desktop defaults to `WEB_SHELL_FONT_SIZE=16`; mobile phones default to `14px` portrait / `15px` landscape. Sidebar `A-`/`Auto`/`A+` controls adjust terminal font size within `10..28px` and persist `clws_font_size_v1` in `localStorage`, taking precedence over mobile auto-sizing until reset to `Auto`.

 ## File transfer and images
diff --git a/scripts/DECISIONS.md b/scripts/DECISIONS.md
index 2dea6a8..aca248d 100644
--- a/scripts/DECISIONS.md
+++ b/scripts/DECISIONS.md
@@ -136,6 +136,13 @@
 - **Consequences:** Operators can copy or preview workspace files from the TUI without leaving the browser, while nested system directories, secret files, FIFOs, binaries, and path escapes fail closed. When `WEB_SHELL_SIDEBAR=0`, the proxy is absent and the client shows a proxy-required notice instead of throwing.
 - **Rollback:** Remove `scripts/web-shell-filelinks.js`, revert the launcher, proxy, and OSC 52 hook, and restart `web-shell.service`.

+## [2026-12-25] ADR-023: Web Shell Icon-Only Chrome (`bootstrap-icons@1.11.3` SRI) and Public HTTP PWA Routes
+
+- **Context:** Web Shell sidebar/toast/reconnect buttons consumed vertical space on mobile, and `data:` URI manifests lack reliable Chrome/Android WebAPK installability behind HTTP Basic Auth.
+- **Decision:** Add pure-stdlib Graphite Desk terminal icon and manifest builders (`180`/`192`/`512`/`maskable-512` PNG + SVG + `/manifest.webmanifest`, `id: "/?app=cognitive-web-shell"`) to `scripts/web-shell-proxy.py` on an exact `GET`-only `_PUBLIC_PWA_ROUTES` allowlist (leaving `/`, `/sw.js`, `/ws`, `/token`, `/api/tmux/*` 100% strictly behind `401` Basic Auth); inject `bootstrap-icons@1.11.3` CDN CSS with verified SHA-384 SRI plus `SIDEBAR=1` HTTP manifest / `SIDEBAR=0` upgraded `192`/`512`/`maskable-512` `data:` fallback in `scripts/web-shell.sh`; convert chrome buttons in `web-shell-{sidebar,filelinks,reconnect}.js` to `bi-*` + `.clws-sr-only` icon buttons (zero `innerHTML`, zero `</script`); and add `#web-shell-install-app` wired to `beforeinstallprompt` / `appinstalled`.
+- **Consequences:** Web Shell installs cleanly in Chrome as a standalone app while keeping every authenticated shell/API route strictly locked behind Basic Auth.
+- **Rollback:** Revert `scripts/web-shell-proxy.py`, `scripts/web-shell.sh`, and `scripts/web-shell-{sidebar,filelinks,reconnect}.js`.
+
 ## [2026-12-25] ADR-022: Two-Tier WebSocket Auto-Reconnect and Unified Terminal Typography Zoom

 - **Context:** `ttyd 1.7.7` has no reconnect delay/backoff option: any WebSocket `error` flips `doReconnect = false`, and after a single immediate failed reconnect it stops forever showing `"Press ⏎ to Reconnect"`. Separately, mobile portrait `12px` text was cramped and chrome scripts lacked unified `14px` sizing and runtime font zoom.
diff --git a/scripts/README.md b/scripts/README.md
index 5cd21d3..ef55fa0 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -10,7 +10,7 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 - `build_antigravity_plugin.py` — Unified 8-harness plugin builder (`HARNESS_REGISTRY`) generating all active Hands plugin/extension adapters from OpenCode sources: Antigravity (`harnesses/cognitive-lead-agy/`, splitting >23 KB `SKILL.md` bodies into `references/continued-*.md`), OpenCode baseline (`harnesses/cognitive-lead-opencode/`), Cursor (`harnesses/cognitive-lead-cursor/`, emitting both `cognitive-executor` and `cognitive-discovery` agents), Grok Build TUI (`harnesses/cognitive-lead-grok/`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`), plus syncing `zac_guard.py` into scaffolded future harnesses (`cognitive-lead-claude`, `cognitive-lead-codex`, `cognitive-lead-muse`). Supports `--target all|antigravity|opencode|cursor|grok|gemini|claude|codex|muse` and `--check` (with manifest uniqueness validation). It also emits the zero-tool `cognitive-brain` profiles from `system-prompt.manual.md` plus the OpenUI skill (OpenCode `brain-profile/`, Gemini `prompts/brain.md` and `settings.brain.json`, Claude `prompts/brain.md` and `launch-brain.sh`). `system-prompt.manual.md` itself stays untouched.
 - `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`). Interactive `agy`/`agy acp` and `grok`/`grok agent` inject `--agent cognitive-executor`. `oc-hands` is plain `opencode` (`default_agent` is `cognitive-executor`; OpenCode 2.4.5 rejects `--agent`). Other subcommands (`plugin`, `mcp`, `extensions`, `update`) pass through. `*-brain` launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) select the zero-tool Brain agent with no auto-approve flags. `grok-brain` also sets `--cwd` to `harnesses/cognitive-lead-grok/brain-profile` and `--disallowed-tools` from that profile, because `tools: []` does not drop the Grok catalog.
 - `web-shell.sh` — Localhost-only web shell: launches `scripts/web-shell-proxy.py` fronting internal `ttyd` when `WEB_SHELL_SIDEBAR=1` (or execs `ttyd` directly when `WEB_SHELL_SIDEBAR=0`). Basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, origin check `-O`, URL-arg `-a` client-tag/fallback routing, client cap `-m`, cached `ttyd -I` index injecting PWA metadata plus Google Fonts v2 CDN head (both sidebar modes), the OSC 52 bridge, the sessions sidebar, the mobile layer, the file-link layer, the notification layer, and the two-tier auto-reconnect engine (`web-shell-reconnect.js`); UTF-8 `LANG` is enforced before the first tmux call with `tmux -u` and `set-environment -g LANG`; `--tmux-attach` creates the target session race-free (exact-match `has-session -t "=${SESSION}"`), wires `allow-passthrough`/`set-clipboard`/`mouse`/`extended-keys` CSI u/`history-limit 50000`/idempotent `terminal-features` including `xterm*:hyperlinks`, unsets stale bare global `refresh-client -S` hooks, records optional `@clws_tty_<client_tag>`, opens the opt-in `pipe-pane` sink atomically through `if-shell -F`, then attaches with `exec tmux new-session -A -s "$SESSION"`; `--log-sink` rotates `0600` logs under a `0700` directory and prunes strictly session-scoped `^{session}-\d{8}T\d{6}Z-\d+\.log$` files. `rightClickSelectsWord=false` preserves TUI paste, terminal font is JetBrains Mono stack, and Zmodem/trzsz/Sixel stay binary-gated. See `docs/web-shell.md`.
-- `web-shell-proxy.py` — Stdlib-only `asyncio` loopback HTTP/WebSocket reverse proxy and `/api/tmux/*` control plane (`GET /api/tmux/tree`, `POST /api/tmux/{switch,new-session,new-window,kill-session,file}`): constant-time Basic auth (`hmac.compare_digest`), strict `Origin`/CSRF (`403`), `application/json` (`415`), header/body bounds (`431`/`413`), regex input allowlists, raw bidirectional `/ws` tunnel stripping untrusted `?arg=`, per-tab `@clws_tty_<id>` client isolation (`409` if ambiguous), `asyncio.Lock`-serialized `kill-session` with multi-client migration to a deterministic fallback and `409` last-session refusal, baseline security headers on API/auth and proxied HTTP responses (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), tmux bell flags on the session tree, authenticated zero-cache `GET /sw.js`, and clean `SIGTERM` child reap without touching tmux. See `docs/web-shell.md` and ADR-016.
+- `web-shell-proxy.py` — Stdlib-only `asyncio` loopback HTTP/WebSocket reverse proxy and `/api/tmux/*` control plane (`GET /api/tmux/tree`, `POST /api/tmux/{switch,new-session,new-window,kill-session,file}`): constant-time Basic auth (`hmac.compare_digest`), public `GET`-only static PWA routes (`/manifest.webmanifest`, `/icon.svg`, `/apple-touch-icon.png`, `/icon-192.png`, `/icon-512.png`, `/icon-maskable-512.png` with pure-stdlib Graphite Desk PNG/SVG icons; `/` and `/sw.js` and `/api/tmux/*` stay strictly `401` without auth), strict `Origin`/CSRF (`403`), `application/json` (`415`), header/body bounds (`431`/`413`), regex input allowlists, raw bidirectional `/ws` tunnel stripping untrusted `?arg=`, per-tab `@clws_tty_<id>` client isolation (`409` if ambiguous), `asyncio.Lock`-serialized `kill-session` with multi-client migration to a deterministic fallback and `409` last-session refusal, baseline security headers on API/auth and proxied HTTP responses (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), tmux bell flags on the session tree, authenticated zero-cache `GET /sw.js`, and clean `SIGTERM` child reap without touching tmux. See `docs/web-shell.md` and ADR-016 / ADR-023.
 - `web-shell-osc52.js` — Write-only OSC 52 clipboard bridge (Node-testable streaming parser + browser WebSocket shim, read queries blocked, 1 MiB cap, toast fallback); also owns the pure `handleTerminalKeyEvent` copy/paste and CSI-u Shift+Enter policy; embedded into the served page, never committed as minified HTML.
 - `web-shell-sidebar.js` — In-place `Ctrl+b s` tmux tree sidebar (Node-testable validators, `normalizeTreePayload`, `appendClientIdToWsUrl`, `DESIGN.md` Graphite Desk expandable `sessions -> windows -> panes` UI, `textContent`-only rendering, 260px desktop rail / mobile drawer, Light/Dark + Focus/Fullscreen controls, in-place switch/new-session/new-window, poll-safe two-click `×` -> `?` session close control with non-destructive inline action errors, paste control, bell badges, rising-edge background alerts, a 10-second hidden-tab poll while alerts are enabled, and service-worker session focus). See `docs/web-shell.md` and ADR-016.
 - `web-shell-tmux-restore.sh` — Bounded tmux-resurrect boot restore wrapper (validated timeout, once-per-server guard, process-group spinner cleanup). See ADR-015.
diff --git a/scripts/web-shell-filelinks.js b/scripts/web-shell-filelinks.js
index 746176f..7e5ccaf 100644
--- a/scripts/web-shell-filelinks.js
+++ b/scripts/web-shell-filelinks.js
@@ -741,7 +741,8 @@
         "#clws-filelinks-toast,#clws-filelinks-drawer{font-family:var(--gd-sans, Inter, Vazirmatn, system-ui, sans-serif);font-size:14px;line-height:1.5;color:var(--gd-text, #e6ebf2);}" +
         "#clws-filelinks-toast{position:fixed;right:16px;bottom:16px;z-index:40;background:var(--gd-surface, #141a23);border:1px solid var(--gd-border, #263141);border-radius:8px;padding:8px 12px;}" +
         "#clws-filelinks-drawer{position:fixed;top:0;right:0;bottom:0;width:min(420px, 100vw);z-index:41;background:var(--gd-surface, #141a23);border-left:1px solid var(--gd-border, #263141);padding:12px;overflow:auto;}" +
-        "#clws-filelinks-toast button,#clws-filelinks-drawer button{font-size:13px;min-height:32px;min-width:32px;margin-left:8px;}" +
+        "#clws-filelinks-toast button,#clws-filelinks-drawer button{font-size:13px;min-height:32px;min-width:32px;margin-left:8px;display:inline-flex;align-items:center;justify-content:center;}" +
+        ".clws-sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0;}" +
         "@media (pointer: coarse){#clws-filelinks-toast button,#clws-filelinks-drawer button{min-height:44px;min-width:44px;}}" +
         "#clws-filelinks-toast button:focus,#clws-filelinks-drawer button:focus{outline:2px solid var(--gd-accent, #5eead4);}" +
         "#clws-filelinks-drawer pre{white-space:pre-wrap;font-family:var(--gd-mono, \"JetBrains Mono\", ui-monospace, monospace);font-size:13.5px;line-height:1.55;color:var(--gd-text, #e6ebf2);}";
@@ -752,10 +753,32 @@
       }
     }

+    function iconForLabel(label) {
+      var low = String(label || "").toLowerCase();
+      if (low.indexOf("preview") >= 0) return "bi-eye";
+      if (low.indexOf("path") >= 0) return "bi-link-45deg";
+      if (low.indexOf("copy") >= 0) return "bi-clipboard";
+      if (low.indexOf("close") >= 0 || low.indexOf("dismiss") >= 0) return "bi-x-lg";
+      return "bi-app";
+    }
+
     function button(label, onClick, className) {
       var btn = doc.createElement("button");
       btn.type = "button";
-      btn.textContent = label;
+      btn.setAttribute("aria-label", label);
+      btn.setAttribute("title", label);
+      if (typeof doc.createElement === "function" && typeof btn.appendChild === "function") {
+        var icon = doc.createElement("i");
+        icon.className = "bi " + iconForLabel(label);
+        if (typeof icon.setAttribute === "function") icon.setAttribute("aria-hidden", "true");
+        var sr = doc.createElement("span");
+        sr.className = "clws-sr-only";
+        sr.textContent = label;
+        btn.appendChild(icon);
+        btn.appendChild(sr);
+      } else {
+        btn.textContent = label;
+      }
       if (className) {
         btn.className = className;
       }
diff --git a/scripts/web-shell-proxy.py b/scripts/web-shell-proxy.py
index 89b781d..e97180c 100644
--- a/scripts/web-shell-proxy.py
+++ b/scripts/web-shell-proxy.py
@@ -26,6 +26,7 @@ import argparse
 import asyncio
 import base64
 import errno
+import functools
 import hmac
 import json
 import os
@@ -33,6 +34,8 @@ import pathlib
 import re
 import signal
 import socket
+import struct
+import zlib
 import stat
 import sys
 import urllib.parse
@@ -472,6 +475,149 @@ def _http_response_bytes(
     return ("\r\n".join(head_lines) + "\r\n\r\n").encode("iso-8859-1") + body


+WEB_SHELL_MANIFEST_DICT: dict[str, Any] = {
+    "id": "/?app=cognitive-web-shell",
+    "name": "Cognitive Lead Web Shell",
+    "short_name": "Web Shell",
+    "description": "Cognitive Lead tmux terminal web shell",
+    "start_url": "/",
+    "scope": "/",
+    "display": "standalone",
+    "background_color": "#0b0e14",
+    "theme_color": "#0b0e14",
+    "icons": [
+        {
+            "src": "/icon-192.png",
+            "sizes": "192x192",
+            "type": "image/png",
+            "purpose": "any",
+        },
+        {
+            "src": "/icon-512.png",
+            "sizes": "512x512",
+            "type": "image/png",
+            "purpose": "any",
+        },
+        {
+            "src": "/icon-maskable-512.png",
+            "sizes": "512x512",
+            "type": "image/png",
+            "purpose": "maskable",
+        },
+        {
+            "src": "/icon.svg",
+            "sizes": "any",
+            "type": "image/svg+xml",
+            "purpose": "any",
+        },
+    ],
+}
+
+
+def build_web_shell_manifest_bytes() -> bytes:
+    """Return the canonical UTF-8 Web App Manifest JSON for Web Shell."""
+    return json.dumps(WEB_SHELL_MANIFEST_DICT, separators=(",", ":")).encode("utf-8")
+
+
+def build_web_shell_svg_icon() -> bytes:
+    """Return the scalable Graphite Desk terminal SVG icon (no scripts)."""
+    svg = (
+        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
+        '<rect x="2" y="2" width="60" height="60" rx="12" fill="#0b0e14" stroke="#263141" stroke-width="4"/>'
+        '<polyline points="16,20 30,32 16,44" fill="none" stroke="#5eead4" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
+        '<rect x="34" y="40" width="16" height="5" rx="2" fill="#e6ebf2"/>'
+        "</svg>"
+    )
+    return svg.encode("utf-8")
+
+
+def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
+    """Pack one PNG chunk with length prefix and IEEE CRC32."""
+    crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
+    return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)
+
+
+@functools.lru_cache(maxsize=8)
+def build_web_shell_png_icon(size: int, *, maskable: bool = False) -> bytes:
+    """Render a deterministic RGBA PNG terminal icon (>_) using pure stdlib."""
+    bg = (0x0B, 0x0E, 0x14, 0xFF)
+    border = (0x26, 0x31, 0x41, 0xFF)
+    accent = (0x5E, 0xEA, 0xD4, 0xFF)
+    fg = (0xE6, 0xEB, 0xF2, 0xFF)
+    transparent = (0, 0, 0, 0)
+
+    if size >= 256 and size % 4 == 0:
+        scale = 4
+    elif size >= 180 and size % 2 == 0:
+        scale = 2
+    else:
+        scale = 1
+    base = size // scale
+
+    raw_rows = bytearray()
+    for by in range(base):
+        v = ((by + 0.5) / base) * 64.0
+        row_pixels = bytearray(base * scale * 4)
+        offset = 0
+        for bx in range(base):
+            u = ((bx + 0.5) / base) * 64.0
+            if maskable:
+                su = (u - 32.0) / 0.6 + 32.0
+                sv = (v - 32.0) / 0.6 + 32.0
+                if not (0.0 <= su <= 64.0 and 0.0 <= sv <= 64.0):
+                    px = bg
+                else:
+                    uu, vv = su, sv
+                    px = bg
+                    dx = uu - 16.0
+                    if 0.0 <= dx <= 14.0 and (abs((vv - 20.0) - dx) <= 2.6 or abs((44.0 - vv) - dx) <= 2.6):
+                        px = accent
+                    elif 34.0 <= uu <= 50.0 and 39.5 <= vv <= 45.0:
+                        px = fg
+            else:
+                # Rounded square border frame.
+                dx_r = max(0.0, max(12.0 - u, u - 52.0))
+                dy_r = max(0.0, max(12.0 - v, v - 52.0))
+                if dx_r * dx_r + dy_r * dy_r > 100.0:
+                    px = transparent
+                else:
+                    px = bg
+                    if dx_r * dx_r + dy_r * dy_r > 64.0:
+                        px = border
+                    elif (
+                        0.0 <= (u - 16.0) <= 14.0
+                        and (abs((v - 20.0) - (u - 16.0)) <= 2.6 or abs((44.0 - v) - (u - 16.0)) <= 2.6)
+                    ):
+                        px = accent
+                    elif 34.0 <= u <= 50.0 and 39.5 <= v <= 45.0:
+                        px = fg
+            chunk = bytes(px) * scale
+            row_pixels[offset : offset + len(chunk)] = chunk
+            offset += len(chunk)
+        for _ in range(scale):
+            raw_rows.append(0)
+            raw_rows.extend(row_pixels)
+
+    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
+    idat = zlib.compress(bytes(raw_rows), level=6)
+    return (
+        b"\x89PNG\r\n\x1a\n"
+        + _png_chunk(b"IHDR", ihdr)
+        + _png_chunk(b"IDAT", idat)
+        + _png_chunk(b"IEND", b"")
+    )
+
+
+_PUBLIC_PWA_ROUTES: dict[str, tuple[str, str, Any]] = {
+    "/manifest.webmanifest": ("application/manifest+json; charset=utf-8", "no-cache", build_web_shell_manifest_bytes),
+    "/icon.svg": ("image/svg+xml; charset=utf-8", "public, max-age=3600", build_web_shell_svg_icon),
+    "/apple-touch-icon.png": ("image/png", "public, max-age=3600", lambda: build_web_shell_png_icon(180)),
+    "/icon-192.png": ("image/png", "public, max-age=3600", lambda: build_web_shell_png_icon(192)),
+    "/icon-512.png": ("image/png", "public, max-age=3600", lambda: build_web_shell_png_icon(512)),
+    "/icon-maskable-512.png": ("image/png", "public, max-age=3600", lambda: build_web_shell_png_icon(512, maskable=True)),
+}
+
+
 def _json_response(
     status: int,
     payload: dict[str, Any],
@@ -1569,6 +1715,27 @@ class WebShellProxy:
                 )
                 return
             method, target, _version, raw_headers, lower_headers, rest = head
+            parsed_url = urllib.parse.urlsplit(target)
+
+            # Public GET-only static PWA manifest & icons so Chrome/Android WebAPK fetchers succeed without 401.
+            pwa_entry = _PUBLIC_PWA_ROUTES.get(parsed_url.path)
+            if pwa_entry is not None:
+                if method != "GET":
+                    await self._send_and_close(
+                        writer, _json_response(405, {"error": "method not allowed"})
+                    )
+                    return
+                content_type, cache_control, builder = pwa_entry
+                await self._send_and_close(
+                    writer,
+                    _http_response_bytes(
+                        200,
+                        builder(),
+                        content_type=content_type,
+                        cache_control=cache_control,
+                    ),
+                )
+                return

             if not self._is_authorized(lower_headers):
                 await self._send_and_close(
@@ -1581,7 +1748,6 @@ class WebShellProxy:
                 )
                 return

-            parsed_url = urllib.parse.urlsplit(target)
             if parsed_url.path == "/sw.js":
                 # Service worker is same-origin only and must not be cached by the browser.
                 if method != "GET":
diff --git a/scripts/web-shell-reconnect.js b/scripts/web-shell-reconnect.js
index 096364a..62eef6d 100644
--- a/scripts/web-shell-reconnect.js
+++ b/scripts/web-shell-reconnect.js
@@ -600,6 +600,7 @@
         "font:inherit;font-size:13px;cursor:pointer}" +
         "#web-shell-reconnect-banner button:hover{border-color:var(--gd-accent,#5eead4);color:var(--gd-accent,#5eead4)}" +
         "#web-shell-reconnect-banner button:focus-visible{outline:2px solid var(--gd-accent,#5eead4);outline-offset:2px}" +
+        ".clws-sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}" +
         "@media (pointer:coarse){#web-shell-reconnect-banner button{min-height:44px}}";
       if (doc.head && typeof doc.head.appendChild === "function") {
         doc.head.appendChild(style);
@@ -621,14 +622,32 @@
       var retryBtn = doc.createElement("button");
       retryBtn.id = "web-shell-reconnect-retry";
       retryBtn.type = "button";
-      retryBtn.textContent = "Retry now";
+      retryBtn.setAttribute("aria-label", "Retry now");
+      retryBtn.setAttribute("title", "Retry now");
+      var retryIcon = doc.createElement("i");
+      retryIcon.className = "bi bi-arrow-repeat";
+      retryIcon.setAttribute("aria-hidden", "true");
+      var retrySr = doc.createElement("span");
+      retrySr.className = "clws-sr-only";
+      retrySr.textContent = "Retry now";
+      retryBtn.appendChild(retryIcon);
+      retryBtn.appendChild(retrySr);
       retryBtn.addEventListener("click", function () {
         controller.triggerNow();
       });
       var reloadBtn = doc.createElement("button");
       reloadBtn.id = "web-shell-reconnect-reload";
       reloadBtn.type = "button";
-      reloadBtn.textContent = "Reload";
+      reloadBtn.setAttribute("aria-label", "Reload page");
+      reloadBtn.setAttribute("title", "Reload page");
+      var reloadIcon = doc.createElement("i");
+      reloadIcon.className = "bi bi-arrow-clockwise";
+      reloadIcon.setAttribute("aria-hidden", "true");
+      var reloadSr = doc.createElement("span");
+      reloadSr.className = "clws-sr-only";
+      reloadSr.textContent = "Reload";
+      reloadBtn.appendChild(reloadIcon);
+      reloadBtn.appendChild(reloadSr);
       reloadBtn.addEventListener("click", function () {
         controller.reloadNow();
       });
diff --git a/scripts/web-shell-sidebar.js b/scripts/web-shell-sidebar.js
index 73c2eea..eae4b69 100644
--- a/scripts/web-shell-sidebar.js
+++ b/scripts/web-shell-sidebar.js
@@ -311,6 +311,9 @@
     "body.clws-collapsed #web-shell-sidebar-open,body.clws-drawer #web-shell-sidebar-open{display:inline-flex}",
     "body.clws-drawer #web-shell-sidebar-open{min-width:44px;min-height:44px}",
     "#web-shell-sidebar .clws-head{display:flex;align-items:center;justify-content:space-between;gap:8px}",
+    "#web-shell-sidebar .clws-sr-only,.clws-sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}",
+    "#web-shell-sidebar .clws-icon-btn,.clws-icon-btn{display:inline-flex;align-items:center;justify-content:center;min-width:32px;min-height:32px;padding:4px 6px;line-height:1;text-align:center}",
+    "#web-shell-sidebar .clws-icon-btn .bi,.clws-icon-btn .bi{font-size:15px;line-height:1}",
     "#web-shell-sidebar .clws-title{font-weight:600;font-size:15px;line-height:1.3;color:var(--gd-text,#E6EBF2)}",
     "#web-shell-sidebar .clws-title-wrap{display:inline-flex;align-items:center;gap:6px;min-width:0}",
     "#web-shell-sidebar .clws-conn-dot{display:inline-block;width:8px;height:8px;border-radius:999px;flex:0 0 auto;background:var(--gd-success,#34D399)}",
@@ -470,6 +473,7 @@
     var backdropEl = null;
     var themeToggleBtn = null;
     var focusToggleBtn = null;
+    var fullscreenBtn = null;
     var focusRestoreBar = null;
     var exitFocusBtn = null;
     var focusFullscreenBtn = null;
@@ -493,13 +497,51 @@
       }
     }

+    /**
+     * Render a button as an icon-only control using Bootstrap Icons plus a
+     * visually hidden label span so screen readers and textContent lookups
+     * stay intact without raw HTML assignment.
+     */
+    function setIconButton(btn, iconClass, label, title) {
+      if (!btn) return;
+      var text = String(label || "");
+      var tip = title ? String(title) : text;
+      if (typeof btn.setAttribute === "function") {
+        btn.setAttribute("aria-label", tip);
+        btn.setAttribute("title", tip);
+      }
+      if (btn.classList && typeof btn.classList.add === "function") {
+        btn.classList.add("clws-icon-btn");
+      }
+      if (typeof doc.createElement === "function" && typeof btn.replaceChildren === "function") {
+        var icon = doc.createElement("i");
+        icon.className = "bi " + iconClass;
+        if (typeof icon.setAttribute === "function") icon.setAttribute("aria-hidden", "true");
+        var sr = doc.createElement("span");
+        sr.className = "clws-sr-only";
+        sr.textContent = text;
+        btn.replaceChildren(icon, sr);
+      } else {
+        btn.textContent = text;
+      }
+    }
+
     function applyTheme(theme, opts) {
       currentTheme = normalizeTheme(theme);
       var htmlEl = doc && doc.documentElement;
       if (htmlEl && htmlEl.setAttribute) htmlEl.setAttribute("data-bs-theme", currentTheme);
       var meta = doc && typeof doc.querySelector === "function" ? doc.querySelector('meta[name="theme-color"]') : null;
       if (meta && meta.setAttribute) meta.setAttribute("content", currentTheme === "light" ? "#F6F8FB" : "#0B0E14");
-      if (themeToggleBtn) themeToggleBtn.textContent = currentTheme === "light" ? "Dark" : "Light";
+      if (themeToggleBtn) {
+        setIconButton(
+          themeToggleBtn,
+          currentTheme === "light" ? "bi-moon-stars" : "bi-sun",
+          currentTheme === "light" ? "Dark" : "Light",
+          currentTheme === "light"
+            ? "Switch to dark theme (Alt+Shift+L)"
+            : "Switch to light theme (Alt+Shift+L)"
+        );
+      }
       if (!opts || opts.persist !== false) safeSetStorage(storage, THEME_STORAGE_KEY, currentTheme);
       var t = getTerm();
       if (t && t.options) {
@@ -515,7 +557,12 @@
       }
       if (focusRestoreBar) focusRestoreBar.hidden = !focusMode;
       if (focusToggleBtn) {
-        focusToggleBtn.textContent = focusMode ? "Exit focus" : "Focus";
+        setIconButton(
+          focusToggleBtn,
+          focusMode ? "bi-arrows-angle-contract" : "bi-arrows-angle-expand",
+          focusMode ? "Exit focus" : "Focus",
+          "Focus mode (Alt+Shift+F)"
+        );
         focusToggleBtn.setAttribute("aria-pressed", focusMode ? "true" : "false");
       }
       if (!opts || opts.persist !== false) safeSetStorage(storage, FOCUS_STORAGE_KEY, focusMode ? "1" : "0");
@@ -563,9 +610,13 @@
     }

     function handleFullscreenChange() {
-      if (focusFullscreenBtn && doc) {
+      if (doc) {
         var isFs = !!(doc.fullscreenElement || doc.webkitFullscreenElement);
-        focusFullscreenBtn.textContent = isFs ? "Exit FS" : "Fullscreen";
+        var fsIcon = isFs ? "bi-fullscreen-exit" : "bi-fullscreen";
+        var fsLabel = isFs ? "Exit FS" : "Fullscreen";
+        var fsTitle = isFs ? "Exit fullscreen" : "Toggle fullscreen";
+        if (fullscreenBtn) setIconButton(fullscreenBtn, fsIcon, fsLabel, fsTitle);
+        if (focusFullscreenBtn) setIconButton(focusFullscreenBtn, fsIcon, fsLabel, fsTitle);
       }
       fitTerm();
     }
@@ -955,7 +1006,7 @@
         var reconnect = doc.createElement("button");
         reconnect.id = "web-shell-sidebar-reconnect";
         reconnect.type = "button";
-        reconnect.textContent = "Reconnect";
+        setIconButton(reconnect, "bi-arrow-repeat", "Reconnect", "Reconnect");
         reconnect.addEventListener("click", function () {
           var liveRc = win && win.__clwsReconnect;
           if (liveRc && typeof liveRc.getState === "function") {
@@ -982,7 +1033,7 @@
         var retry = doc.createElement("button");
         retry.id = "web-shell-sidebar-retry";
         retry.type = "button";
-        retry.textContent = "Retry";
+        setIconButton(retry, "bi-arrow-clockwise", "Retry", "Retry loading sessions");
         retry.addEventListener("click", function () {
           actionError = "";
           refreshTree();
@@ -1062,8 +1113,7 @@
           var addWinBtn = doc.createElement("button");
           addWinBtn.type = "button";
           addWinBtn.className = "clws-add-win";
-          addWinBtn.setAttribute("aria-label", "New window in " + sess.name);
-          addWinBtn.textContent = "+";
+          setIconButton(addWinBtn, "bi-plus-lg", "+", "New window in " + sess.name);
           addWinBtn.addEventListener("click", function (ev) {
             if (ev && ev.stopPropagation) {
               ev.stopPropagation();
@@ -1086,21 +1136,14 @@
           if (isKilling) {
             killBtn.disabled = true;
             killBtn.setAttribute("aria-busy", "true");
-            killBtn.setAttribute("aria-label", "Closing session " + sess.name);
-            killBtn.title = "Closing session " + sess.name;
-            killBtn.textContent = "\u2026";
+            setIconButton(killBtn, "bi-hourglass-split", "\u2026", "Closing session " + sess.name);
           } else if (isArmed) {
+            setIconButton(killBtn, "bi-question-lg", "?", "Click again to close session " + sess.name);
             killBtn.setAttribute("aria-label", "Confirm close session " + sess.name);
-            killBtn.title = "Click again to close session " + sess.name;
-            killBtn.textContent = "?";
           } else if (isLastSession) {
-            killBtn.setAttribute("aria-label", "Cannot close the last remaining session");
-            killBtn.title = "Cannot close the last remaining session";
-            killBtn.textContent = "\u00d7";
+            setIconButton(killBtn, "bi-x-lg", "\u00d7", "Cannot close the last remaining session");
           } else {
-            killBtn.setAttribute("aria-label", "Close session " + sess.name);
-            killBtn.title = "Close session " + sess.name;
-            killBtn.textContent = "\u00d7";
+            setIconButton(killBtn, "bi-x-lg", "\u00d7", "Close session " + sess.name);
           }
           killBtn.addEventListener("click", function (ev) {
             if (ev && ev.stopPropagation) {
@@ -1335,30 +1378,26 @@
       var collapseBtn = doc.createElement("button");
       collapseBtn.id = "web-shell-sidebar-collapse";
       collapseBtn.type = "button";
-      collapseBtn.textContent = "Collapse";
-      collapseBtn.title = "Collapse sidebar";
+      setIconButton(collapseBtn, "bi-layout-sidebar-inset", "Collapse", "Collapse sidebar");
       head.appendChild(titleWrap);
       head.appendChild(collapseBtn);

-      // Compact controls: Focus / Fullscreen / Theme toggle (DESIGN.md unified shell chrome).
+      // Compact controls: Focus / Fullscreen / Theme / Alerts / Install (DESIGN.md unified shell chrome).
       var controls = doc.createElement("div");
       controls.className = "clws-controls";
       focusToggleBtn = doc.createElement("button");
       focusToggleBtn.id = "web-shell-focus-mode";
       focusToggleBtn.type = "button";
-      focusToggleBtn.textContent = "Focus";
+      setIconButton(focusToggleBtn, "bi-arrows-angle-expand", "Focus", "Focus mode (Alt+Shift+F)");
       focusToggleBtn.setAttribute("aria-pressed", "false");
-      focusToggleBtn.title = "Focus mode (Alt+Shift+F)";
-      var fullscreenBtn = doc.createElement("button");
+      fullscreenBtn = doc.createElement("button");
       fullscreenBtn.id = "web-shell-fullscreen-toggle";
       fullscreenBtn.type = "button";
-      fullscreenBtn.textContent = "Fullscreen";
-      fullscreenBtn.title = "Toggle fullscreen";
+      setIconButton(fullscreenBtn, "bi-fullscreen", "Fullscreen", "Toggle fullscreen");
       themeToggleBtn = doc.createElement("button");
       themeToggleBtn.id = "web-shell-theme-toggle";
       themeToggleBtn.type = "button";
-      themeToggleBtn.textContent = "Light";
-      themeToggleBtn.title = "Switch color theme (Alt+Shift+L)";
+      setIconButton(themeToggleBtn, "bi-sun", "Light", "Switch color theme (Alt+Shift+L)");
       controls.appendChild(focusToggleBtn);
       controls.appendChild(fullscreenBtn);
       controls.appendChild(themeToggleBtn);
@@ -1366,8 +1405,7 @@
       alertsBtn.id = "clws-notify-btn";
       alertsBtn.type = "button";
       alertsBtn.className = "clws-hdr-btn";
-      alertsBtn.textContent = "Alerts";
-      alertsBtn.title = "Notification settings";
+      setIconButton(alertsBtn, "bi-bell", "Alerts", "Notification settings");
       alertsBtn.setAttribute("aria-haspopup", "dialog");
       alertsBtn.addEventListener("click", function (ev) {
         // Keep the opening click from reaching the document outside-click closer.
@@ -1380,6 +1418,63 @@
       });
       controls.appendChild(alertsBtn);

+      // Chrome/Edge standalone PWA install trigger (hidden until beforeinstallprompt fires).
+      var installBtn = doc.createElement("button");
+      installBtn.id = "web-shell-install-app";
+      installBtn.type = "button";
+      installBtn.className = "clws-hdr-btn";
+      installBtn.hidden = true;
+      setIconButton(installBtn, "bi-download", "Install app", "Install Web Shell app");
+      var deferredShellInstall = null;
+      var shellInstallBusy = false;
+      function isShellStandalone() {
+        try {
+          if (win && win.matchMedia && win.matchMedia("(display-mode: standalone)").matches) return true;
+          if (win && win.navigator && win.navigator.standalone === true) return true;
+        } catch (_err) {}
+        return false;
+      }
+      if (win && typeof win.addEventListener === "function" && !isShellStandalone()) {
+        win.addEventListener("beforeinstallprompt", function (ev) {
+          if (isShellStandalone()) { installBtn.hidden = true; return; }
+          if (ev && typeof ev.preventDefault === "function") ev.preventDefault();
+          deferredShellInstall = ev;
+          installBtn.disabled = false;
+          installBtn.hidden = false;
+        });
+        win.addEventListener("appinstalled", function () {
+          deferredShellInstall = null;
+          shellInstallBusy = false;
+          installBtn.disabled = false;
+          installBtn.hidden = true;
+        });
+      }
+      installBtn.addEventListener("click", function () {
+        if (shellInstallBusy || !deferredShellInstall) return;
+        shellInstallBusy = true;
+        installBtn.disabled = true;
+        var promptEv = deferredShellInstall;
+        deferredShellInstall = null;
+        var res;
+        try {
+          res = promptEv.prompt();
+        } catch (_err) {
+          shellInstallBusy = false;
+          installBtn.disabled = false;
+          installBtn.hidden = true;
+          return;
+        }
+        Promise.resolve(res)
+          .then(function () { return promptEv.userChoice; })
+          .catch(function () {})
+          .then(function () {
+            shellInstallBusy = false;
+            installBtn.disabled = false;
+            installBtn.hidden = true;
+          });
+      });
+      controls.appendChild(installBtn);
+
       // Terminal font-size zoom controls persisted under clws_font_size_v1.
       var FONT_SIZE_KEY = "clws_font_size_v1";
       var FONT_SIZE_MIN = 10;
@@ -1391,8 +1486,7 @@
       var fontDecBtn = doc.createElement("button");
       fontDecBtn.id = "web-shell-font-dec";
       fontDecBtn.type = "button";
-      fontDecBtn.textContent = "A-";
-      fontDecBtn.title = "Decrease terminal font size";
+      setIconButton(fontDecBtn, "bi-dash-lg", "A-", "Decrease terminal font size");
       var fontResetBtn = doc.createElement("button");
       fontResetBtn.id = "web-shell-font-reset";
       fontResetBtn.type = "button";
@@ -1401,8 +1495,7 @@
       var fontIncBtn = doc.createElement("button");
       fontIncBtn.id = "web-shell-font-inc";
       fontIncBtn.type = "button";
-      fontIncBtn.textContent = "A+";
-      fontIncBtn.title = "Increase terminal font size";
+      setIconButton(fontIncBtn, "bi-plus-lg", "A+", "Increase terminal font size");

       function readZoomOverride() {
         try {
@@ -1490,18 +1583,18 @@
       exitFocusBtn = doc.createElement("button");
       exitFocusBtn.id = "web-shell-exit-focus";
       exitFocusBtn.type = "button";
-      exitFocusBtn.textContent = "Show controls";
+      setIconButton(exitFocusBtn, "bi-eye", "Show controls", "Show controls");
       focusFullscreenBtn = doc.createElement("button");
       focusFullscreenBtn.id = "web-shell-focus-fullscreen";
       focusFullscreenBtn.type = "button";
-      focusFullscreenBtn.textContent = "Fullscreen";
+      setIconButton(focusFullscreenBtn, "bi-fullscreen", "Fullscreen", "Toggle fullscreen");
       focusRestoreBar.appendChild(exitFocusBtn);
       focusRestoreBar.appendChild(focusFullscreenBtn);

       var openBtn = doc.createElement("button");
       openBtn.id = "web-shell-sidebar-open";
       openBtn.type = "button";
-      openBtn.textContent = "Sessions";
+      setIconButton(openBtn, "bi-layout-sidebar", "Sessions", "Open sessions sidebar");
       openBtn.setAttribute("aria-controls", "web-shell-sidebar");

       statusEl = doc.createElement("div");
@@ -1522,14 +1615,14 @@
       var submit = doc.createElement("button");
       submit.id = "web-shell-new-session-submit";
       submit.type = "submit";
-      submit.textContent = "+ New session";
+      setIconButton(submit, "bi-plus-lg", "+ New session", "Create new session");
       form.appendChild(inputEl);
       form.appendChild(submit);

       var pasteBtn = doc.createElement("button");
       pasteBtn.id = "web-shell-sidebar-paste";
       pasteBtn.type = "button";
-      pasteBtn.textContent = "Paste";
+      setIconButton(pasteBtn, "bi-clipboard-plus", "Paste", "Paste into terminal");

       backdropEl = doc.createElement("div");
       backdropEl.id = "web-shell-sidebar-backdrop";
diff --git a/scripts/web-shell.sh b/scripts/web-shell.sh
index 5bf0f69..5a4669f 100755
--- a/scripts/web-shell.sh
+++ b/scripts/web-shell.sh
@@ -457,34 +457,50 @@ def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
     return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)


-def _build_terminal_png_icon(size: int = 180) -> bytes:
-    """Generate a deterministic 180x180 RGB PNG icon (Graphite Desk dark surface + >_ prompt) with stdlib only."""
+def _build_terminal_png_icon(size: int = 180, *, maskable: bool = False) -> bytes:
+    """Generate a deterministic RGB PNG icon (Graphite Desk dark surface + >_ prompt) with stdlib only."""
     bg = (0x0B, 0x0E, 0x14)
     border = (0x26, 0x31, 0x41)
     accent = (0x5E, 0xEA, 0xD4)
     fg = (0xE6, 0xEB, 0xF2)

+    scale = 4 if (size >= 256 and size % 4 == 0) else (2 if (size >= 180 and size % 2 == 0) else 1)
+    base = size // scale
     rows = bytearray()
-    for y in range(size):
-        rows.append(0)  # Filter type 0 (None)
-        for x in range(size):
+    for by in range(base):
+        v = ((by + 0.5) / base) * 64.0
+        row_pixels = bytearray(base * scale * 3)
+        offset = 0
+        for bx in range(base):
+            u = ((bx + 0.5) / base) * 64.0
             color = bg
-            # Subtle framed inset border inside the icon canvas.
-            if 12 <= x < size - 12 and 12 <= y < size - 12:
-                if x < 16 or x >= size - 16 or y < 16 or y >= size - 16:
-                    color = border
-            # Left chevron '>' glyph in Signal Mint accent.
-            dx = x - 46
-            if 0 <= dx <= 38:
-                if abs((y - 52) - dx) <= 6 or abs((128 - y) - dx) <= 6:
+            if maskable:
+                su = (u - 32.0) / 0.6 + 32.0
+                sv = (v - 32.0) / 0.6 + 32.0
+                if 0.0 <= su <= 64.0 and 0.0 <= sv <= 64.0:
+                    dx = su - 16.0
+                    if 0.0 <= dx <= 14.0 and (abs((sv - 20.0) - dx) <= 2.6 or abs((44.0 - sv) - dx) <= 2.6):
+                        color = accent
+                    elif 34.0 <= su <= 50.0 and 39.5 <= sv <= 45.0:
+                        color = fg
+            else:
+                if 4.0 <= u < 60.0 and 4.0 <= v < 60.0:
+                    if u < 6.0 or u >= 58.0 or v < 6.0 or v >= 58.0:
+                        color = border
+                dx = u - 16.0
+                if 0.0 <= dx <= 14.0 and (abs((v - 20.0) - dx) <= 2.6 or abs((44.0 - v) - dx) <= 2.6):
                     color = accent
-            # Right underscore '_' cursor glyph in high-contrast foreground.
-            if 96 <= x <= 138 and 118 <= y <= 130:
-                color = fg
-            rows.extend(color)
+                if 34.0 <= u <= 50.0 and 39.5 <= v <= 45.0:
+                    color = fg
+            chunk = bytes(color) * scale
+            row_pixels[offset : offset + len(chunk)] = chunk
+            offset += len(chunk)
+        for _ in range(scale):
+            rows.append(0)
+            rows.extend(row_pixels)

     ihdr = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
-    idat = zlib.compress(bytes(rows), level=9)
+    idat = zlib.compress(bytes(rows), level=6)
     return (
         b"\x89PNG\r\n\x1a\n"
         + _png_chunk(b"IHDR", ihdr)
@@ -493,8 +509,25 @@ def _build_terminal_png_icon(size: int = 180) -> bytes:
     )


-def _build_pwa_head() -> str:
-    """Build deterministic PWA <head> tags using data: URIs (ttyd -I serves one HTML document only)."""
+def _build_pwa_head(sidebar_enabled: str) -> str:
+    """Build PWA <head> tags: HTTP manifest/icons when proxied (SIDEBAR=1), upgraded data: URIs otherwise."""
+    meta_tags = (
+        '<meta name="theme-color" content="#0b0e14">',
+        '<meta name="mobile-web-app-capable" content="yes">',
+        '<meta name="apple-mobile-web-app-capable" content="yes">',
+        '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">',
+        '<meta name="apple-mobile-web-app-title" content="Web Shell">',
+    )
+    if sidebar_enabled == "1":
+        return "\n".join(
+            meta_tags
+            + (
+                '<link rel="icon" type="image/svg+xml" href="/icon.svg">',
+                '<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">',
+                '<link rel="manifest" href="/manifest.webmanifest" crossorigin="use-credentials">',
+            )
+        )
+
     svg_icon = (
         '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
         '<rect x="2" y="2" width="60" height="60" rx="12" fill="#0b0e14" stroke="#263141" stroke-width="4"/>'
@@ -503,9 +536,13 @@ def _build_pwa_head() -> str:
         "</svg>"
     )
     svg_b64 = base64.b64encode(svg_icon.encode("utf-8")).decode("ascii")
-    png_b64 = base64.b64encode(_build_terminal_png_icon(180)).decode("ascii")
+    png_180_b64 = base64.b64encode(_build_terminal_png_icon(180)).decode("ascii")
+    png_192_b64 = base64.b64encode(_build_terminal_png_icon(192)).decode("ascii")
+    png_512_b64 = base64.b64encode(_build_terminal_png_icon(512)).decode("ascii")
+    png_mask_512_b64 = base64.b64encode(_build_terminal_png_icon(512, maskable=True)).decode("ascii")

     manifest = {
+        "id": "/?app=cognitive-web-shell",
         "name": "Cognitive Lead Web Shell",
         "short_name": "Web Shell",
         "start_url": "/",
@@ -515,11 +552,23 @@ def _build_pwa_head() -> str:
         "theme_color": "#0b0e14",
         "icons": [
             {
-                "src": f"data:image/png;base64,{png_b64}",
-                "sizes": "180x180",
+                "src": f"data:image/png;base64,{png_192_b64}",
+                "sizes": "192x192",
                 "type": "image/png",
                 "purpose": "any",
             },
+            {
+                "src": f"data:image/png;base64,{png_512_b64}",
+                "sizes": "512x512",
+                "type": "image/png",
+                "purpose": "any",
+            },
+            {
+                "src": f"data:image/png;base64,{png_mask_512_b64}",
+                "sizes": "512x512",
+                "type": "image/png",
+                "purpose": "maskable",
+            },
             {
                 "src": f"data:image/svg+xml;base64,{svg_b64}",
                 "sizes": "any",
@@ -532,14 +581,10 @@ def _build_pwa_head() -> str:
     ).decode("ascii")

     return "\n".join(
-        (
-            '<meta name="theme-color" content="#0b0e14">',
-            '<meta name="mobile-web-app-capable" content="yes">',
-            '<meta name="apple-mobile-web-app-capable" content="yes">',
-            '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">',
-            '<meta name="apple-mobile-web-app-title" content="Web Shell">',
+        meta_tags
+        + (
             f'<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,{svg_b64}">',
-            f'<link rel="apple-touch-icon" sizes="180x180" href="data:image/png;base64,{png_b64}">',
+            f'<link rel="apple-touch-icon" sizes="180x180" href="data:image/png;base64,{png_180_b64}">',
             f'<link rel="manifest" href="data:application/manifest+json;base64,{manifest_b64}">',
         )
     )
@@ -563,12 +608,13 @@ if not reconnect_path.is_file():
     raise SystemExit(f"error: missing reconnect script: {reconnect_path}")
 reconnect_src = reconnect_path.read_text(encoding="utf-8")
 sidebar_src = sidebar_path.read_text(encoding="utf-8") if sidebar_enabled == "1" else ""
-pwa_head = _build_pwa_head()
-# Google Fonts v2 CDN (display=swap) for both sidebar and non-sidebar modes.
+pwa_head = _build_pwa_head(sidebar_enabled)
+# Google Fonts v2 CDN (display=swap) + pinned Bootstrap Icons 1.11.3 CDN SRI for both sidebar modes.
 fonts_head = (
     '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
     '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
-    '<link id="web-shell-fonts" rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&family=Vazirmatn:wght@400;500;600;700&display=swap">'
+    '<link id="web-shell-fonts" rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&family=Vazirmatn:wght@400;500;600;700&display=swap">\n'
+    '<link id="web-shell-icons" rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css" integrity="sha384-XGjxtQfXaH2tnPFa9x+ruJTuLE3Aa6LhHSWRr1XeTyhezb4abCG4ccI5AkVDxqC+" crossorigin="anonymous">'
 )

 injected_scripts = [
diff --git a/tests/test_brain_viewer.py b/tests/test_brain_viewer.py
index 172d171..31e2dcd 100644
--- a/tests/test_brain_viewer.py
+++ b/tests/test_brain_viewer.py
@@ -983,10 +983,10 @@ def test_ui_uses_cdn_mermaid_sse_done_turn_error_and_optgroup():
     assert 'integrity="sha384-' in index_html
     assert 'crossorigin="anonymous"' in index_html
     assert "vendor/bootstrap.min.css" not in index_html
-    assert "?v=16" in index_html
-    assert "/composer/theme.css?v=16" in index_html
-    assert "/static/viewer.css?v=16" in index_html
-    assert "/static/viewer.js?v=16" in index_html
+    assert "?v=17" in index_html
+    assert "/composer/theme.css?v=17" in index_html
+    assert "/static/viewer.css?v=17" in index_html
+    assert "/static/viewer.js?v=17" in index_html
     assert 'id="btn-notify-settings"' in index_html
     assert 'id="notify-popover"' in index_html
     notify_btn = index_html.split('id="btn-notify-settings"', 1)[1].split("</button>", 1)[0]
@@ -1292,7 +1292,7 @@ def test_node_viewer_js_thought_throttling_incremental_poll_and_theme_toggle():

       elements["btn-theme-toggle"].click();
       assert.strictEqual(docTheme, "light");
-      assert.strictEqual(elements["btn-theme-toggle"].textContent, "Dark");
+      assert.strictEqual(elements["btn-theme-toggle"].getAttribute("aria-label"), "Switch to dark theme");
       elements["btn-theme-toggle"].click();
       assert.strictEqual(docTheme, "dark");
     })().catch(err => { console.error(err); process.exit(1); });
@@ -2958,7 +2958,7 @@ def test_node_viewer_js_windowed_history_scroll_anchor_lazy_mermaid_and_cleanup(
       assert.strictEqual(elements["feed"].children.length, 20, "500 keeps mounted cards");
       assert.strictEqual(elements["load-older-status"].hidden, false);
       assert.strictEqual(elements["load-older-status"].classList.contains("is-error"), true);
-      assert(elements["btn-load-older"].textContent.includes("Retry"), "button offers Retry on error");
+      assert((elements["btn-load-older"].textContent || (elements["btn-load-older"].children || []).map(c => c.textContent || "").join("")).includes("Retry"), "button offers Retry on error");

       elements["btn-load-older"].click();
       await new Promise(r => setImmediate(r));
@@ -3951,6 +3951,7 @@ def test_node_viewer_js_focus_fullscreen_and_swipe_actions():
       const classes = new Set();
       const listeners = {};
       const attrs = {};
+      let rawText = "";
       const el = {
         id: idOrTag || "",
         tagName: String(idOrTag || "").toUpperCase(),
@@ -3958,7 +3959,8 @@ def test_node_viewer_js_focus_fullscreen_and_swipe_actions():
         disabled: false,
         value: "",
         src: "",
-        textContent: "",
+        get textContent() { return el.children.length ? el.children.map(c => c.textContent || "").join("") : rawText; },
+        set textContent(v) { el.children = []; rawText = String(v == null ? "" : v); },
         innerHTML: "",
         tabIndex: 0,
         scrollHeight: 20,
@@ -5019,8 +5021,9 @@ def test_node_viewer_message_actions_sidebar_shortcuts_and_copy_failure():
         classList: {
           _set: new Set(),
           _sync() { if (this._owner) this._owner.className = Array.from(this._set).join(" "); },
-          add(c) { this._set.add(c); this._sync(); },
-          remove(c) { this._set.delete(c); this._sync(); },
+          _seed() { if (this._owner && this._owner.className) { String(this._owner.className).split(/\s+/).filter(Boolean).forEach(x => this._set.add(x)); } },
+          add(c) { this._seed(); this._set.add(c); this._sync(); },
+          remove(c) { this._seed(); this._set.delete(c); this._sync(); },
           toggle(c, f) { if (f === undefined) { if (this._set.has(c)) { this._set.delete(c); this._sync(); return false; } this._set.add(c); this._sync(); return true; } if (f) this._set.add(c); else this._set.delete(c); this._sync(); return Boolean(f); },
           contains(c) { return this._set.has(c); }
         },
@@ -5031,7 +5034,7 @@ def test_node_viewer_message_actions_sidebar_shortcuts_and_copy_failure():
         insertBefore(c, ref) { c.parentNode = this; const idx = this.children.indexOf(ref); if (idx >= 0) this.children.splice(idx, 0, c); else this.children.push(c); return c; },
         removeChild(c) { const idx = this.children.indexOf(c); if (idx >= 0) { this.children.splice(idx, 1); c.parentNode = null; } return c; },
         replaceChild(n, o) { const idx = this.children.indexOf(o); if (idx >= 0) { this.children[idx] = n; n.parentNode = this; o.parentNode = null; } return o; },
-        replaceChildren() { this.children = []; },
+        replaceChildren(...items) { this.children = items.filter(Boolean); items.forEach(x => { if (x) x.parentNode = this; }); },
         addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); },
         focus() { this.focused = true; elements.__active = this; },
         blur() { this.focused = false; },
@@ -5230,7 +5233,7 @@ def test_node_viewer_message_actions_sidebar_shortcuts_and_copy_failure():
       failClipboard = true;
       assert.doesNotThrow(() => copyResp.click());
       for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r));
-      assert.strictEqual(copyResp.textContent, "Copy failed", "got: " + copyResp.textContent);
+      assert.strictEqual(copyResp.textContent || (copyResp.children || []).map(c => c.textContent || "").join(""), "Copy failed", "got: " + copyResp.textContent);

       assert(elements["feed"].children.length > 0, "feed empty after clipboard");
       // Sidebar toggle persists
@@ -5291,7 +5294,7 @@ def test_node_viewer_js_paste_button_and_golden_phrases() -> None:
     node = shutil.which("node")
     assert node, "node required"
     index_html = (STATIC / "index.html").read_text(encoding="utf-8")
-    assert "?v=16" in index_html
+    assert "?v=17" in index_html
     assert 'id="btn-paste-clipboard"' in index_html
     assert 'id="btn-quick-phrases"' in index_html
     assert 'id="phrases-menu"' in index_html
@@ -5511,7 +5514,7 @@ def test_node_viewer_js_paste_button_and_golden_phrases() -> None:
       assert.strictEqual(input.dir, "ltr");
       assert.ok(storage["bv_draft:s1"], "draft saved after paste");
       assert.ok(input.focused, "composer focused after paste");
-      assert.ok(String(pasteBtn.textContent).includes("Pasted"), pasteBtn.textContent);
+      assert.ok(String(pasteBtn.textContent || (pasteBtn.children || []).map(c => c.textContent || "").join("")).includes("Pasted"), pasteBtn.textContent);

       clipboardText = "سلام دنیا";
       input.value = "";
@@ -6675,3 +6678,296 @@ def test_node_viewer_js_multi_voice_drafts_download_and_font_scale() -> None:
     )
     assert res.returncode == 0, res.stderr + res.stdout
     assert "MULTI_VOICE_AND_FONT_SCALE_OK" in res.stdout, res.stderr + res.stdout
+
+
+def test_brain_viewer_pwa_manifest_icons_csp_and_sri(tmp_path: Path) -> None:
+    """Happy/Negative/Boundary checks for /manifest.webmanifest, PNG/SVG icons, CSP, and Bootstrap Icons SRI."""
+    import struct
+
+    app, _users, _conns, _procs, _mods = _make_test_app(tmp_path)
+    with TestClient(app) as client:
+        html_resp = client.get("/")
+        assert html_resp.status_code == 200
+        csp = html_resp.headers.get("content-security-policy", "")
+        assert "manifest-src 'self'" in csp
+        assert "font-src 'self' data: https://fonts.gstatic.com https://cdn.jsdelivr.net" in csp
+        html = html_resp.text
+        assert 'rel="manifest" href="/manifest.webmanifest"' in html
+        assert 'rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png"' in html
+        assert 'rel="icon" type="image/svg+xml" href="/icon.svg"' in html
+        assert "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css" in html
+        assert "sha384-XGjxtQfXaH2tnPFa9x+ruJTuLE3Aa6LhHSWRr1XeTyhezb4abCG4ccI5AkVDxqC+" in html
+        assert 'id="btn-install-app"' in html
+
+        manifest_resp = client.get("/manifest.webmanifest")
+        assert manifest_resp.status_code == 200
+        assert "application/manifest+json" in manifest_resp.headers.get("content-type", "")
+        assert manifest_resp.headers.get("cache-control") == "no-cache"
+        manifest = manifest_resp.json()
+        assert manifest["id"] == "/?app=brain-acp-chat"
+        assert manifest["display"] == "standalone"
+        assert manifest["start_url"] == "/"
+        assert manifest["theme_color"] == "#0b0e14"
+        assert manifest["background_color"] == "#0b0e14"
+        assert {icon["sizes"] for icon in manifest["icons"]} == {"192x192", "512x512", "any"}
+        assert any(icon.get("purpose") == "maskable" for icon in manifest["icons"])
+
+        for route, expected_dim in (
+            ("/apple-touch-icon.png", (180, 180)),
+            ("/icon-192.png", (192, 192)),
+            ("/icon-512.png", (512, 512)),
+            ("/icon-maskable-512.png", (512, 512)),
+        ):
+            r = client.get(route)
+            assert r.status_code == 200, route
+            assert r.headers.get("content-type") == "image/png"
+            assert r.content.startswith(b"\x89PNG\r\n\x1a\n")
+            assert struct.unpack(">II", r.content[16:24]) == expected_dim
+
+        svg_resp = client.get("/icon.svg")
+        assert svg_resp.status_code == 200
+        assert "image/svg+xml" in svg_resp.headers.get("content-type", "")
+        svg_text = svg_resp.text
+        assert "<svg" in svg_text and "</script" not in svg_text.lower()
+
+        # Negative: POST rejected on GET-only manifest and icon routes.
+        assert client.post("/manifest.webmanifest").status_code == 405
+        assert client.post("/icon-192.png").status_code == 405
+
+    sw_src = (STATIC / "sw.js").read_text(encoding="utf-8")
+    assert 'addEventListener("fetch"' not in sw_src
+    assert "addEventListener('fetch'" not in sw_src
+
+
+def test_node_viewer_js_pwa_install_prompt_matrix() -> None:
+    """4-category Node matrix for #btn-install-app beforeinstallprompt, standalone hide, double-click guard, and appinstalled."""
+    node = shutil.which("node")
+    assert node, "node required"
+    script = r"""
+    const fs = require("fs");
+    const vm = require("vm");
+    const assert = require("assert");
+
+    function makeEl(tag, id) {
+      const listeners = {};
+      const children = [];
+      const attrs = {};
+      const classes = new Set();
+      let rawText = "";
+      const el = {
+        tagName: (tag || "DIV").toUpperCase(),
+        id: id || "",
+        get className() { return Array.from(classes).join(" "); },
+        set className(v) {
+          classes.clear();
+          String(v || "").split(/\s+/).filter(Boolean).forEach(c => classes.add(c));
+        },
+        hidden: id === "btn-install-app",
+        disabled: false,
+        checked: false,
+        value: "",
+        get textContent() { return children.length ? children.map(c => c.textContent).join("") : rawText; },
+        set textContent(v) { children.length = 0; rawText = String(v == null ? "" : v); },
+        dataset: {},
+        children,
+        style: { setProperty() {}, getPropertyValue() { return ""; } },
+        classList: {
+          add(...cs) { cs.forEach(c => c && classes.add(c)); },
+          remove(...cs) { cs.forEach(c => classes.delete(c)); },
+          toggle(c, force) {
+            if (force === true) { classes.add(c); return true; }
+            if (force === false) { classes.delete(c); return false; }
+            if (classes.has(c)) { classes.delete(c); return false; }
+            classes.add(c); return true;
+          },
+          contains(c) { return classes.has(c); },
+        },
+        setAttribute(k, v) { attrs[k] = String(v); },
+        getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null; },
+        removeAttribute(k) { delete attrs[k]; },
+        appendChild(c) { children.push(c); return c; },
+        removeChild() {},
+        replaceChildren(...items) { children.length = 0; rawText = ""; items.forEach(x => children.push(x)); },
+        addEventListener(t, fn) { (listeners[t] = listeners[t] || []).push(fn); },
+        click() { if (!el.disabled) (listeners.click || []).forEach(fn => fn({ preventDefault() {}, stopPropagation() {} })); },
+        querySelector(sel) {
+          if (sel === "i.bi" || sel === "i") return children.find(c => c.tagName === "I" && c.classList.contains("bi")) || null;
+          if (sel === ".sr-only" || sel === "span.sr-only") return children.find(c => c.tagName === "SPAN" && c.classList.contains("sr-only")) || null;
+          for (const c of children) {
+            if (sel.startsWith(".") && c.classList.contains(sel.slice(1))) return c;
+            const nested = c.querySelector(sel);
+            if (nested) return nested;
+          }
+          return null;
+        },
+        querySelectorAll(sel) {
+          const out = [];
+          for (const c of children) {
+            if (sel.startsWith(".") && c.classList.contains(sel.slice(1))) out.push(c);
+            out.push(...c.querySelectorAll(sel));
+          }
+          return out;
+        },
+        focus() {},
+        pause() {},
+      };
+      return el;
+    }
+
+    function runBoot(standalone, authed = false) {
+      const els = {};
+      const ids = [
+        "login-view", "viewer-view", "login-form", "login-username", "login-password", "login-error",
+        "inbox-sidebar", "sidebar-backdrop", "btn-sidebar-toggle", "active-chat-title", "session-search",
+        "inbox-filters", "harness-select", "btn-new-chat", "btn-empty-new-chat", "session-controls",
+        "config-controls", "toggle-thoughts", "conn-badge", "btn-focus-mode", "btn-fullscreen-toggle",
+        "btn-exit-focus", "btn-focus-fullscreen", "focus-restore-bar", "btn-theme-toggle", "btn-logout",
+        "btn-install-app", "btn-font-dec", "btn-font-reset", "btn-font-inc", "bv-a11y-status",
+        "btn-notify-settings", "notify-popover", "notify-permission-status", "btn-notify-permission",
+        "toggle-notify-enabled", "toggle-notify-unfocused", "toggle-notify-sound", "toggle-notify-preview",
+        "btn-notify-test", "acp-meta-bar", "session-tabs", "feed-viewport", "feed-loading", "feed-error",
+        "feed-error-text", "btn-retry-load", "waiting-state", "load-older-bar", "btn-load-older",
+        "load-older-status", "feed", "jump-latest", "composer-form", "voice-tray", "voice-rec-dot",
+        "voice-status", "voice-timer", "voice-preview-audio", "voice-meta", "voice-clips-list",
+        "btn-voice-add", "btn-voice-download", "voice-count-badge", "btn-voice-stop", "btn-voice-cancel",
+        "btn-voice-delete", "btn-voice-send", "paste-chips", "media-file-input", "btn-attach-media",
+        "btn-record-voice", "slash-menu", "phrases-menu", "btn-paste-clipboard", "btn-quick-phrases",
+        "chat-input", "composer-size", "btn-slash-cmds", "btn-send", "btn-cancel",
+      ];
+      ids.forEach(id => { els[id] = makeEl("DIV", id); });
+      const winListeners = {};
+      const sandbox = {
+        console, Promise, Set, Map, Array, Object, JSON, Math, Number, String, Boolean, RegExp, Error, Date,
+        AbortController: class { constructor() { this.signal = {}; } abort() {} },
+        EventSource: class { constructor() {} addEventListener() {} close() {} },
+        navigator: { standalone: false },
+        document: {
+          documentElement: makeEl("HTML", ""),
+          body: makeEl("BODY", ""),
+          head: makeEl("HEAD", ""),
+          visibilityState: "visible",
+          hidden: false,
+          getElementById: id => els[id] || null,
+          createElement: tag => makeEl(tag, ""),
+          querySelectorAll: () => [],
+          querySelector: () => null,
+          addEventListener() {},
+        },
+        window: {
+          localStorage: { getItem: () => null, setItem() {}, removeItem() {} },
+          matchMedia: q => ({ matches: standalone && q.includes("standalone"), addEventListener() {} }),
+          addEventListener(t, fn) { (winListeners[t] = winListeners[t] || []).push(fn); },
+          scrollTo() {},
+        },
+        fetch: (url) => {
+          if (!authed) {
+            return Promise.resolve({ ok: false, status: 401, text: () => Promise.resolve("{}") });
+          }
+          const u = String(url || "");
+          if (u.includes("/api/auth/me")) {
+            return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ username: "ops" })) });
+          }
+          if (u.includes("/api/sessions") && !u.includes("/messages") && !u.includes("/events")) {
+            return Promise.resolve({
+              ok: true, status: 200,
+              text: () => Promise.resolve(JSON.stringify({
+                sessions: [{ session_id: "s1", title: "Chat One", harness: "brain", pinned: false, archived: false, updated_at: "2026-12-25T19:00:00Z" }],
+              })),
+            });
+          }
+          if (u.includes("/messages")) {
+            return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ messages: [], has_more: false })) });
+          }
+          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
+        },
+        setTimeout: fn => { fn(); return 1; },
+        clearTimeout() {},
+        setInterval: () => 1,
+        clearInterval() {},
+        requestAnimationFrame: fn => { fn(); return 1; },
+        cancelAnimationFrame() {},
+      };
+      sandbox.globalThis = sandbox;
+      vm.runInNewContext(fs.readFileSync("brain-viewer/static/viewer.js", "utf8"), sandbox);
+      return { els, fire: (t, ev) => (winListeners[t] || []).forEach(fn => fn(ev)) };
+    }
+
+    const flush = async () => { for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r)); };
+
+    (async () => {
+      // Happy + Concurrency/Race: beforeinstallprompt reveals button; double-click calls prompt() exactly once
+      const app1 = runBoot(false);
+      assert.strictEqual(app1.els["btn-install-app"].hidden, true);
+      let promptCalls = 0;
+      let resolveChoice;
+      app1.fire("beforeinstallprompt", {
+        preventDefault() {},
+        prompt() { promptCalls += 1; return Promise.resolve(); },
+        userChoice: new Promise(r => { resolveChoice = r; }),
+      });
+      assert.strictEqual(app1.els["btn-install-app"].hidden, false);
+      app1.els["btn-install-app"].click();
+      app1.els["btn-install-app"].click();
+      assert.strictEqual(promptCalls, 1, "double-click calls prompt() once");
+      assert.strictEqual(app1.els["btn-install-app"].disabled, true);
+      resolveChoice({ outcome: "accepted" });
+      await flush();
+      assert.strictEqual(app1.els["btn-install-app"].hidden, true);
+      assert.ok(app1.els["bv-a11y-status"].textContent.includes("installed"));
+
+      // Boundary: standalone mode keeps install button hidden even if beforeinstallprompt fires
+      const app2 = runBoot(true);
+      app2.fire("beforeinstallprompt", { preventDefault() {}, prompt() {}, userChoice: Promise.resolve({ outcome: "dismissed" }) });
+      assert.strictEqual(app2.els["btn-install-app"].hidden, true);
+
+      // Negative: appinstalled hides button cleanly
+      const app3 = runBoot(false);
+      app3.fire("beforeinstallprompt", { preventDefault() {}, prompt() {}, userChoice: Promise.resolve({ outcome: "dismissed" }) });
+      assert.strictEqual(app3.els["btn-install-app"].hidden, false);
+      app3.fire("appinstalled", {});
+      assert.strictEqual(app3.els["btn-install-app"].hidden, true);
+
+      // Dismissed outcome hides button without announcing "installed"
+      const app4 = runBoot(false);
+      app4.fire("beforeinstallprompt", {
+        preventDefault() {},
+        prompt() { return Promise.resolve(); },
+        userChoice: Promise.resolve({ outcome: "dismissed" }),
+      });
+      assert.strictEqual(app4.els["btn-install-app"].hidden, false);
+      app4.els["btn-install-app"].click();
+      await flush();
+      assert.strictEqual(app4.els["btn-install-app"].hidden, true);
+      assert.ok(!app4.els["bv-a11y-status"].textContent.includes("installed"), "dismissed must not announce installed");
+
+      // F3: dynamic icon DOM children on theme toggle, focus toggle, and session row actions
+      const assertIconBtn = (btn, name) => {
+        assert.ok(btn, `${name} must exist`);
+        assert.ok(btn.querySelector("i.bi"), `${name} must contain <i class="bi ...">`);
+        const sr = btn.querySelector(".sr-only");
+        assert.ok(sr && sr.textContent.length > 0, `${name} must contain non-empty .sr-only`);
+      };
+      const app5 = runBoot(false, true);
+      await flush();
+      app5.els["btn-theme-toggle"].click();
+      assertIconBtn(app5.els["btn-theme-toggle"], "btn-theme-toggle after click");
+      app5.els["btn-focus-mode"].click();
+      assertIconBtn(app5.els["btn-focus-mode"], "btn-focus-mode after enter");
+      assert.ok(app5.els["btn-focus-mode"].querySelector("i.bi").classList.contains("bi-arrows-angle-contract"));
+      app5.els["btn-focus-mode"].click();
+      assertIconBtn(app5.els["btn-focus-mode"], "btn-focus-mode after exit");
+      assert.ok(app5.els["btn-focus-mode"].querySelector("i.bi").classList.contains("bi-arrows-angle-expand"));
+
+      const moreBtns = app5.els["session-tabs"].querySelectorAll(".session-more-btn");
+      assert.strictEqual(moreBtns.length, 1, "expected one rendered session more button");
+      assertIconBtn(moreBtns[0], "session moreBtn");
+      const actBtns = app5.els["session-tabs"].querySelectorAll(".session-act-btn");
+      assert.strictEqual(actBtns.length, 4, "expected pin, rename, archive, delete buttons");
+      actBtns.forEach((b, idx) => assertIconBtn(b, `session actBtn[${idx}]`));
+
+      console.log("BRAIN_PWA_INSTALL_OK");
+    })().catch(err => { console.error(err); process.exit(1); });
+    """
+    res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
+    assert res.returncode == 0, res.stderr + res.stdout
+    assert "BRAIN_PWA_INSTALL_OK" in res.stdout, res.stderr + res.stdout
diff --git a/tests/test_web_shell.py b/tests/test_web_shell.py
index 4b8ec09..7bfed65 100644
--- a/tests/test_web_shell.py
+++ b/tests/test_web_shell.py
@@ -898,41 +898,11 @@ def test_cached_index_injects_pwa_metadata_and_icons(tmp_path: pathlib.Path) ->
         in html
     )
     assert '<meta name="apple-mobile-web-app-title" content="Web Shell">' in html
-
-    manifest_match = re.search(
-        r'<link rel="manifest" href="data:application/manifest\+json;base64,([^"]+)">',
-        html,
-    )
-    assert manifest_match, "manifest link missing"
-    manifest = json.loads(base64.b64decode(manifest_match.group(1)))
-    assert manifest["display"] == "standalone"
-    assert manifest["start_url"] == "/"
-    assert manifest["scope"] == "/"
-    assert manifest["theme_color"] == "#0b0e14"
-    assert manifest["background_color"] == "#0b0e14"
-    assert {icon["type"] for icon in manifest["icons"]} == {
-        "image/png",
-        "image/svg+xml",
-    }
-
-    png_match = re.search(
-        r'<link rel="apple-touch-icon" sizes="180x180" href="data:image/png;base64,([^"]+)">',
-        html,
-    )
-    assert png_match, "apple-touch-icon missing"
-    png = base64.b64decode(png_match.group(1))
-    assert png.startswith(b"\x89PNG\r\n\x1a\n")
-    width, height = struct.unpack(">II", png[16:24])
-    assert (width, height) == (180, 180)
-
-    svg_match = re.search(
-        r'<link rel="icon" type="image/svg\+xml" href="data:image/svg\+xml;base64,([^"]+)">',
-        html,
-    )
-    assert svg_match, "favicon missing"
-    svg = base64.b64decode(svg_match.group(1)).decode("utf-8")
-    assert "<svg" in svg
-    assert "</script" not in svg
+    assert '<link rel="icon" type="image/svg+xml" href="/icon.svg">' in html
+    assert '<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">' in html
+    assert '<link rel="manifest" href="/manifest.webmanifest" crossorigin="use-credentials">' in html
+    assert "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css" in html
+    assert "sha384-XGjxtQfXaH2tnPFa9x+ruJTuLE3Aa6LhHSWRr1XeTyhezb4abCG4ccI5AkVDxqC+" in html

     theme_pos = html.index('<meta name="theme-color"')
     osc52_pos = html.index('<script id="web-shell-osc52">')
@@ -953,6 +923,39 @@ def test_cached_index_injects_pwa_metadata_and_icons(tmp_path: pathlib.Path) ->
         < head_end
     )

+    # SIDEBAR=0 fallback emits upgraded data: URI manifest with 192/512/maskable icons and bootstrap-icons SRI.
+    _argv0, html0, _res0 = _launch_with_stub(tmp_path / "sidebar0", extra_overrides={"WEB_SHELL_SIDEBAR": "0"})
+    assert "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css" in html0
+    manifest_match = re.search(
+        r'<link rel="manifest" href="data:application/manifest\+json;base64,([^"]+)">',
+        html0,
+    )
+    assert manifest_match, "SIDEBAR=0 data manifest missing"
+    manifest = json.loads(base64.b64decode(manifest_match.group(1)))
+    assert manifest["id"] == "/?app=cognitive-web-shell"
+    assert manifest["display"] == "standalone"
+    assert manifest["start_url"] == "/"
+    assert manifest["scope"] == "/"
+    assert manifest["theme_color"] == "#0b0e14"
+    assert manifest["background_color"] == "#0b0e14"
+    assert {icon["sizes"] for icon in manifest["icons"]} == {"192x192", "512x512", "any"}
+    assert any(icon.get("purpose") == "maskable" for icon in manifest["icons"])
+    png_match = re.search(
+        r'<link rel="apple-touch-icon" sizes="180x180" href="data:image/png;base64,([^"]+)">',
+        html0,
+    )
+    assert png_match, "SIDEBAR=0 apple-touch-icon missing"
+    png = base64.b64decode(png_match.group(1))
+    assert png.startswith(b"\x89PNG\r\n\x1a\n")
+    assert struct.unpack(">II", png[16:24]) == (180, 180)
+    svg_match = re.search(
+        r'<link rel="icon" type="image/svg\+xml" href="data:image/svg\+xml;base64,([^"]+)">',
+        html0,
+    )
+    assert svg_match, "SIDEBAR=0 favicon missing"
+    svg = base64.b64decode(svg_match.group(1)).decode("utf-8")
+    assert "<svg" in svg and "</script" not in svg
+
     launcher = LAUNCHER.read_text(encoding="utf-8")
     assert (
         "{ttyd_version}\\n{pwa_head}\\n{fonts_head}\\n{osc52_src}\\n{sidebar_enabled}\\n{sidebar_src}\\n{mobile_src}\\n{filelinks_src}\\n{notify_src}\\n{reconnect_src}"
@@ -5086,7 +5089,15 @@ function makeEl(tag) {
     id: "",
     className: "",
     hidden: false,
-    textContent: "",
+    _text: "",
+    get textContent() {
+      if (this._text) return this._text;
+      return (this.children || []).map((c) => c.textContent || "").join("");
+    },
+    set textContent(v) {
+      this._text = String(v == null ? "" : v);
+      if (this._text) this.children = [];
+    },
     children: [],
     attributes: {},
     style: {},
@@ -5595,7 +5606,15 @@ function makeEl(tag) {
     id: "",
     className: "",
     hidden: false,
-    textContent: "",
+    _text: "",
+    get textContent() {
+      if (this._text) return this._text;
+      return (this.children || []).map((c) => c.textContent || "").join("");
+    },
+    set textContent(v) {
+      this._text = String(v == null ? "" : v);
+      if (this._text) this.children = [];
+    },
     children: [],
     attributes: {},
     style: {},
@@ -7092,3 +7111,391 @@ const flush = async () => { for (let i = 0; i < 6; i++) await new Promise((r) =>
     assert res.returncode == 0, f"reconnect matrix failed: {res.stdout}\n{res.stderr}"
     assert "RECONNECT_MATRIX_OK" in res.stdout

+
+def test_web_shell_proxy_public_pwa_routes_and_auth_lock(tmp_path: pathlib.Path) -> None:
+    """Public GET-only PWA manifest/icons return 200 without auth; POST returns 405; / and /sw.js stay 401."""
+    env = _isolated_tmux_env(tmp_path)
+    cred = "mgr:super-secret-pass"
+    env["WEB_SHELL_CREDENTIAL"] = cred
+    proxy_port = _free_loopback_port()
+    upstream_port, stop_ev, upstream_thread, _captured = _start_fake_upstream_ws_http()
+    proxy_proc: subprocess.Popen[str] | None = None
+    try:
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
+        # Unauthenticated GET succeeds on all public PWA manifest/icon routes.
+        code, hdrs, body = _http_raw(proxy_port, "GET", "/manifest.webmanifest")
+        assert code == 200
+        assert "application/manifest+json" in hdrs.get("content-type", "")
+        assert hdrs.get("cache-control") == "no-cache"
+        assert hdrs.get("x-content-type-options") == "nosniff"
+        manifest = json.loads(body.decode("utf-8"))
+        assert manifest["id"] == "/?app=cognitive-web-shell"
+        assert manifest["display"] == "standalone"
+        assert {icon["sizes"] for icon in manifest["icons"]} == {"192x192", "512x512", "any"}
+        assert any(icon.get("purpose") == "maskable" for icon in manifest["icons"])
+
+        for route, expected_dim in (
+            ("/apple-touch-icon.png", (180, 180)),
+            ("/icon-192.png", (192, 192)),
+            ("/icon-512.png", (512, 512)),
+            ("/icon-maskable-512.png", (512, 512)),
+        ):
+            c, h, b = _http_raw(proxy_port, "GET", route)
+            assert c == 200, route
+            assert h.get("content-type") == "image/png"
+            assert h.get("x-content-type-options") == "nosniff"
+            assert b.startswith(b"\x89PNG\r\n\x1a\n")
+            assert struct.unpack(">II", b[16:24]) == expected_dim
+
+        sc, sh, sb = _http_raw(proxy_port, "GET", "/icon.svg")
+        assert sc == 200
+        assert "image/svg+xml" in sh.get("content-type", "")
+        assert b"<svg" in sb and b"</script" not in sb.lower()
+
+        # Negative: POST rejected on GET-only PWA routes.
+        pc, _ph, _pb = _http_raw(proxy_port, "POST", "/manifest.webmanifest")
+        assert pc == 405
+        ic, _ih, _ib = _http_raw(proxy_port, "POST", "/icon-192.png")
+        assert ic == 405
+
+        # Security invariant: /, /sw.js, and /api/tmux/tree stay strictly 401 without auth.
+        for protected in ("/", "/sw.js", "/api/tmux/tree"):
+            uc, _uh, _ub = _http_raw(proxy_port, "GET", protected)
+            assert uc == 401, protected
+
+        # Authenticated GET /sw.js still returns zero-cache worker with no fetch handler.
+        ac, ah, ab = _http_raw(proxy_port, "GET", "/sw.js", headers={"Authorization": auth})
+        assert ac == 200
+        assert ah.get("cache-control") == "no-cache"
+        assert b'addEventListener("fetch"' not in ab
+        assert b"addEventListener('fetch'" not in ab
+    finally:
+        if proxy_proc is not None and proxy_proc.poll() is None:
+            proxy_proc.terminate()
+            try:
+                proxy_proc.wait(timeout=5)
+            except subprocess.TimeoutExpired:
+                proxy_proc.kill()
+        stop_ev.set()
+        upstream_thread.join(timeout=2)
+
+
+def test_web_shell_sidebar_icon_buttons_and_pwa_install_matrix() -> None:
+    """4-category Node matrix for sidebar icon retention (F1), PWA install & standalone (F2), and filelinks/reconnect icons."""
+    node = shutil.which("node")
+    assert node, "node required"
+    script = r"""
+    const fs = require("fs");
+    const vm = require("vm");
+    const assert = require("assert");
+
+    function makeEl(tag, id) {
+      const listeners = {};
+      const children = [];
+      const attrs = {};
+      const classes = new Set();
+      let rawText = "";
+      const el = {
+        tagName: (tag || "DIV").toUpperCase(),
+        get id() { return el._id; },
+        set id(v) { el._id = String(v || ""); },
+        _id: id || "",
+        get className() { return Array.from(classes).join(" "); },
+        set className(v) {
+          classes.clear();
+          String(v || "").split(/\s+/).filter(Boolean).forEach(c => classes.add(c));
+        },
+        type: "",
+        hidden: false,
+        disabled: false,
+        value: "",
+        title: "",
+        dataset: {},
+        children,
+        style: { setProperty() {}, getPropertyValue() { return ""; }, removeProperty() {} },
+        classList: {
+          add(...cs) { cs.forEach(c => c && classes.add(c)); },
+          remove(...cs) { cs.forEach(c => classes.delete(c)); },
+          toggle(c, force) {
+            if (force === true) { classes.add(c); return true; }
+            if (force === false) { classes.delete(c); return false; }
+            if (classes.has(c)) { classes.delete(c); return false; }
+            classes.add(c); return true;
+          },
+          contains(c) { return classes.has(c); },
+        },
+        get textContent() {
+          return children.length ? children.map(c => c.textContent).join("") : rawText;
+        },
+        set textContent(v) {
+          children.length = 0;
+          rawText = String(v == null ? "" : v);
+        },
+        setAttribute(k, v) { attrs[k] = String(v); },
+        getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null; },
+        removeAttribute(k) { delete attrs[k]; },
+        appendChild(c) { children.push(c); return c; },
+        prepend(c) { children.unshift(c); },
+        removeChild(c) {
+          const i = children.indexOf(c);
+          if (i >= 0) children.splice(i, 1);
+        },
+        replaceChildren(...items) {
+          children.length = 0;
+          rawText = "";
+          items.forEach(x => children.push(x));
+        },
+        addEventListener(t, fn) { (listeners[t] = listeners[t] || []).push(fn); },
+        click() {
+          if (!el.disabled) (listeners.click || []).forEach(fn => fn({ preventDefault() {}, stopPropagation() {} }));
+        },
+        querySelector(sel) {
+          if (sel === "i.bi" || sel === "i") return children.find(c => c.tagName === "I" && c.classList.contains("bi")) || null;
+          if (sel === ".clws-sr-only" || sel === "span.clws-sr-only") {
+            return children.find(c => c.tagName === "SPAN" && c.classList.contains("clws-sr-only")) || null;
+          }
+          for (const c of children) {
+            if (sel.startsWith("#") && c.id === sel.slice(1)) return c;
+            if (sel.startsWith(".") && c.classList.contains(sel.slice(1))) return c;
+            const nested = c.querySelector(sel);
+            if (nested) return nested;
+          }
+          return null;
+        },
+        querySelectorAll(sel) {
+          const out = [];
+          for (const c of children) {
+            if (sel.startsWith("#") && c.id === sel.slice(1)) out.push(c);
+            else if (sel.startsWith(".") && c.classList.contains(sel.slice(1))) out.push(c);
+            else if (c.tagName === sel.toUpperCase()) out.push(c);
+            out.push(...c.querySelectorAll(sel));
+          }
+          return out;
+        },
+        focus() {},
+        contains(target) { return target === el || children.some(c => c.contains(target)); },
+      };
+      return el;
+    }
+
+    function assertIconBtn(btn, name) {
+      assert.ok(btn, `${name} must exist`);
+      const icon = btn.querySelector("i.bi");
+      const sr = btn.querySelector(".clws-sr-only");
+      assert.ok(icon, `${name} must retain <i class="bi ...">`);
+      assert.ok(sr && sr.textContent.length > 0, `${name} must retain non-empty .clws-sr-only`);
+      assert.ok(btn.getAttribute("aria-label"), `${name} must have aria-label`);
+      assert.ok(btn.getAttribute("title"), `${name} must have title`);
+    }
+
+    function bootSidebar({ displayStandalone = false, navStandalone = false, disconnected = false } = {}) {
+      const root = makeEl("HTML", "");
+      const head = makeEl("HEAD", "");
+      const body = makeEl("BODY", "");
+      const meta = makeEl("META", "");
+      meta.setAttribute("name", "theme-color");
+      head.appendChild(meta);
+      const winListeners = {};
+      const docListeners = {};
+      const doc = {
+        documentElement: root,
+        head,
+        body,
+        fullscreenElement: null,
+        webkitFullscreenElement: null,
+        createElement: tag => makeEl(tag, ""),
+        getElementById(id) {
+          return body.querySelector("#" + id) || head.querySelector("#" + id) || null;
+        },
+        querySelector(sel) {
+          if (sel === 'meta[name="theme-color"]') return meta;
+          return body.querySelector(sel) || head.querySelector(sel) || null;
+        },
+        addEventListener(t, fn) { (docListeners[t] = docListeners[t] || []).push(fn); },
+        activeElement: null,
+      };
+      const store = new Map();
+      const win = {
+        document: doc,
+        navigator: { standalone: navStandalone },
+        location: { href: "http://127.0.0.1/", origin: "http://127.0.0.1", pathname: "/", reload() {} },
+        localStorage: {
+          getItem: k => store.has(k) ? store.get(k) : null,
+          setItem: (k, v) => store.set(k, String(v)),
+          removeItem: k => store.delete(k),
+        },
+        matchMedia: q => ({ matches: displayStandalone && q.includes("standalone"), addEventListener() {} }),
+        addEventListener(t, fn) { (winListeners[t] = winListeners[t] || []).push(fn); },
+        removeEventListener() {},
+        term: { options: {}, fit() {}, focus() {} },
+        __clwsReconnect: disconnected
+          ? { getState: () => ({ state: "reconnecting", attempt: 2 }), triggerNow() {}, reloadNow() {} }
+          : { getState: () => ({ state: "connected", attempt: 0 }), triggerNow() {}, reloadNow() {} },
+      };
+      const sandbox = {
+        console, Promise, Set, Map, Array, Object, JSON, Math, Number, String, Boolean, RegExp, Error, Date,
+        window: win,
+        document: doc,
+        setTimeout: () => 1,
+        clearTimeout() {},
+        setInterval: () => 1,
+        clearInterval() {},
+        fetch: () => Promise.resolve({
+          ok: true,
+          status: 200,
+          json: () => Promise.resolve({
+            active_session: "main",
+            sessions: [
+              { name: "main", windows: [{ index: 0, name: "sh", active: true, panes: [{ id: "%0", active: true }] }] },
+              { name: "ops", windows: [{ index: 0, name: "log", active: true, panes: [{ id: "%1", active: true }] }] },
+            ],
+          }),
+        }),
+      };
+      sandbox.globalThis = sandbox;
+      vm.runInNewContext(fs.readFileSync("scripts/web-shell-sidebar.js", "utf8"), sandbox);
+      const api = win.__webShellSidebarController;
+      assert.ok(api, "sidebar API mounted");
+      return {
+        api, doc, win,
+        fireWin: (t, ev) => (winListeners[t] || []).forEach(fn => fn(ev)),
+        fireDoc: (t, ev) => (docListeners[t] || []).forEach(fn => fn(ev)),
+      };
+    }
+
+    const flush = async () => { for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r)); };
+
+    (async () => {
+      // 1. Happy + Icon retention (F1) across theme, focus, fullscreen, tree, and reconnect
+      const s = bootSidebar();
+      await flush();
+      const themeBtn = s.doc.getElementById("web-shell-theme-toggle");
+      const focusBtn = s.doc.getElementById("web-shell-focus-mode");
+      const fsBtn = s.doc.getElementById("web-shell-fullscreen-toggle");
+      const focusFsBtn = s.doc.getElementById("web-shell-focus-fullscreen");
+      const installBtn = s.doc.getElementById("web-shell-install-app");
+      assertIconBtn(themeBtn, "theme initial");
+      assertIconBtn(focusBtn, "focus initial");
+      assertIconBtn(fsBtn, "fullscreen initial");
+      assertIconBtn(focusFsBtn, "focus-fullscreen initial");
+      assertIconBtn(installBtn, "install initial");
+
+      s.api.applyTheme("light");
+      assertIconBtn(themeBtn, "theme after applyTheme(light)");
+      assert.ok(themeBtn.querySelector("i.bi").classList.contains("bi-moon-stars"));
+      themeBtn.click();
+      assertIconBtn(themeBtn, "theme after toggle click");
+      assert.ok(themeBtn.querySelector("i.bi").classList.contains("bi-sun"));
+
+      focusBtn.click();
+      assertIconBtn(focusBtn, "focus after enter");
+      assert.ok(focusBtn.querySelector("i.bi").classList.contains("bi-arrows-angle-contract"));
+      focusBtn.click();
+      assertIconBtn(focusBtn, "focus after exit");
+      assert.ok(focusBtn.querySelector("i.bi").classList.contains("bi-arrows-angle-expand"));
+
+      s.doc.fullscreenElement = s.doc.documentElement;
+      s.fireDoc("fullscreenchange", {});
+      assertIconBtn(fsBtn, "fullscreen entered");
+      assertIconBtn(focusFsBtn, "focus-fullscreen entered");
+      assert.ok(fsBtn.querySelector("i.bi").classList.contains("bi-fullscreen-exit"));
+      s.doc.fullscreenElement = null;
+      s.fireDoc("fullscreenchange", {});
+      assertIconBtn(fsBtn, "fullscreen exited");
+      assert.ok(fsBtn.querySelector("i.bi").classList.contains("bi-fullscreen"));
+
+      // Verify tree buttons carry icons
+      const addWin = s.doc.querySelector(".clws-add-win");
+      const killBtn = s.doc.querySelector(".clws-kill-sess");
+      assertIconBtn(addWin, "tree add-win");
+      assertIconBtn(killBtn, "tree kill-sess");
+
+      // Verify reconnect button carries icon when disconnected
+      s.api.setFailed(true);
+      const rcBtn = s.doc.getElementById("web-shell-sidebar-reconnect");
+      assertIconBtn(rcBtn, "sidebar reconnect");
+
+      // 2. PWA Install (beforeinstallprompt + accepted + dismissed + appinstalled + F2 standalone)
+      assert.strictEqual(installBtn.hidden, true);
+      let promptCalls = 0;
+      let resolveChoice;
+      s.fireWin("beforeinstallprompt", {
+        preventDefault() {},
+        prompt() { promptCalls += 1; return Promise.resolve(); },
+        userChoice: new Promise(r => { resolveChoice = r; }),
+      });
+      assert.strictEqual(installBtn.hidden, false);
+      installBtn.click();
+      installBtn.click();
+      assert.strictEqual(promptCalls, 1, "double-click calls prompt() once");
+      assert.strictEqual(installBtn.disabled, true);
+      resolveChoice({ outcome: "accepted" });
+      await flush();
+      assert.strictEqual(installBtn.hidden, true);
+
+      // Dismissed outcome hides button cleanly
+      s.fireWin("beforeinstallprompt", {
+        preventDefault() {},
+        prompt() { return Promise.resolve(); },
+        userChoice: Promise.resolve({ outcome: "dismissed" }),
+      });
+      assert.strictEqual(installBtn.hidden, false);
+      installBtn.click();
+      await flush();
+      assert.strictEqual(installBtn.hidden, true);
+
+      // appinstalled hides button cleanly
+      s.fireWin("beforeinstallprompt", {
+        preventDefault() {},
+        prompt() { return Promise.resolve(); },
+        userChoice: Promise.resolve({ outcome: "dismissed" }),
+      });
+      assert.strictEqual(installBtn.hidden, false);
+      s.fireWin("appinstalled", {});
+      assert.strictEqual(installBtn.hidden, true);
+
+      // Boundary (F2): standalone via matchMedia AND via win.navigator.standalone
+      const sa1 = bootSidebar({ displayStandalone: true });
+      sa1.fireWin("beforeinstallprompt", { preventDefault() {}, prompt() {}, userChoice: Promise.resolve({ outcome: "dismissed" }) });
+      assert.strictEqual(sa1.doc.getElementById("web-shell-install-app").hidden, true);
+
+      const sa2 = bootSidebar({ navStandalone: true });
+      sa2.fireWin("beforeinstallprompt", { preventDefault() {}, prompt() {}, userChoice: Promise.resolve({ outcome: "dismissed" }) });
+      assert.strictEqual(sa2.doc.getElementById("web-shell-install-app").hidden, true);
+
+      // 3. Verify filelinks and reconnect scripts contain icon classes + .clws-sr-only and zero innerHTML
+      const flSrc = fs.readFileSync("scripts/web-shell-filelinks.js", "utf8");
+      const rcSrc = fs.readFileSync("scripts/web-shell-reconnect.js", "utf8");
+      assert.ok(flSrc.includes("clws-sr-only") && flSrc.includes("bi-"));
+      assert.ok(rcSrc.includes("clws-sr-only") && rcSrc.includes("bi-arrow-repeat") && rcSrc.includes("bi-arrow-clockwise"));
+      assert.ok(!flSrc.includes("innerHTML") && !rcSrc.includes("innerHTML"));
+
+      console.log("SIDEBAR_ICON_AND_PWA_MATRIX_OK");
+    })().catch(err => { console.error(err); process.exit(1); });
+    """
+    res = subprocess.run([node, "-e", script], cwd=str(REPO_ROOT), capture_output=True, text=True)
+    assert res.returncode == 0, res.stderr + res.stdout
+    assert "SIDEBAR_ICON_AND_PWA_MATRIX_OK" in res.stdout, res.stderr + res.stdout
+
+
```
<!-- END_GIT_DIFF -->

# Task 506: Icon-first buttons and Chrome-installable PWA across Brain ACP Chat and Web Shell

**File:** `tasks/completed/506-icon-buttons-and-installable-pwa.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-25T20:41:08Z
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
- **QA Round 3:** VERDICT: QA_PASSED (2026-12-25, 267/267 unfiltered tests, docs-sync: OK).
- **Code Review:** APPROVED -> PO_REVIEW_PENDING (2026-12-25, 0 blockers).
- **PO Closure Approval:** Manager explicitly replied "Approved for closure" at 2026-12-25T21:39:05+01:00.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `6a6ea5cc0221b521b4ff9811cf4bb6bcea479339`
<!-- END_GIT_DIFF -->

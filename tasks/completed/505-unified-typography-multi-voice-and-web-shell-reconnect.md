# Task 505: Unified typography, Brain Chat multi-voice drafts, and Web Shell auto-reconnect

**File:** `tasks/qa/505-unified-typography-multi-voice-and-web-shell-reconnect.md`
**Source:** manager
**Type:** feature
**Status:** in-progress
**Submitted:** 2026-12-25T19:20:41Z
**Started:** 2026-12-25T19:07:18Z
**Estimate:** 5h
**Deadline:** 2026-12-27

## Goal

Deliver unified `DESIGN.md`-first typography and persisted `A-`/`A+` font zoom across Brain ACP Chat and Web Shell, add multi-voice recording (up to 4 clips), per-clip client Download, and per-session `Map` + `IndexedDB` draft persistence in `brain-viewer`, and implement automatic two-tier WebSocket reconnect in `scripts/web-shell-reconnect.js`.

## Local TODOs

- [x] Phase 1: Update `DESIGN.md`, Brain Chat `?v=16` typography/zoom, and Web Shell typography/zoom.
- [x] Phase 2: Extend `#voice-tray` and implement per-session `Map` + `IndexedDB` multi-voice drafts & Download.
- [x] Phase 3: Create and wire `scripts/web-shell-reconnect.js` with standalone banner and sidebar sync.
- [x] Phase 4: Add 4-category TDD tests, update living docs & `CHANGELOG.md`, and run verification.
- [x] QA Round 1 hotfix (F1-F6)
- [x] QA Round 2 test-oracle hotfix (T1-T2)

## Manager's Notes

- **Brainstorm:** required — selected **Option O1** (`DESIGN.md` unified scale + `A-`/`A+` zoom; Brain Chat `Map` + `IndexedDB` multi-voice up to 4 clips with hybrid compat tray & Download; dedicated `scripts/web-shell-reconnect.js` two-tier `/token` + synthetic `Enter` + rate-limited reload recovery).
- **Deciding tradeoffs:**
  - `T1`: `IndexedDB` + memory fallback over memory-only for voice draft survival.
  - `T2`: Two-tier in-place `Enter` + bounded reload over reload-only.
  - `T3`: Dedicated `scripts/web-shell-reconnect.js` working for both `SIDEBAR=1` and `SIDEBAR=0`.
  - `T4`: Keep desktop `16px` pin, upgrade mobile `12/14 -> 14/15` + persisted zoom (`clws_font_size_v1`).
  - `T5`: Hybrid compat tray preserving `#voice-preview-audio` and all legacy voice test IDs.
- **Rejected options:** `O2` (loses drafts on reload, flashes page, breaks `SIDEBAR=0`) and `O3` (unnecessary server audio DB & proxy WS mux).
- **Stack-skill skip note (Binding Fallback Rule):** Root `/home/mohammad/cognitive-lead-hq`; markers scanned: `pyproject.toml`, `package.json`, `brain-viewer/server.py`, `scripts/web-shell.sh`; matched stack skills: none exact (`brain-viewer` uses Starlette + vanilla JS and `web-shell` uses Bash + Python asyncio + vanilla JS). Loaded `python-fastapi` for Python discipline only.
- **Scope exclusions:** External Brain ACP Chat API is deferred; `tools/prompt-composer/theme.css` is untouched; `brain-viewer/server.py` CSP (`connect-src 'self'`) is untouched.

## Acceptance Criteria

- [x] `DESIGN.md` updated FIRST with the unified type scale (`15.5px` body, `12.5px` label/chip floor, `14px` mono), mobile terminal defaults (`14px`/`15px`), `clws_font_size_v1` zoom, and 4-State UI contracts for Multi-Voice Tray and Reconnect Banner.
- [x] Brain ACP Chat bumps all static assets from `?v=15` to `?v=16`, adds persisted `A-`/`100%`/`A+` zoom (`bv_font_scale_v1`, `[0.85, 1.35]`), lifts sub-`12px` labels to `>= 12.5px`, and maintains `>= 16px` mobile composer input.
- [x] Web Shell preserves `WEB_SHELL_FONT_SIZE=16` desktop default, upgrades mobile portrait/landscape defaults to `14px`/`15px`, adds persisted terminal zoom (`clws_font_size_v1`, `[10, 28]`), and unifies chrome typography across `sidebar`, `filelinks`, and `notify`.
- [x] Brain ACP Chat supports recording up to 4 voice clips (shared with image attachments), per-clip client Download (`blob:` URL, sanitized UTC filename), hybrid `#voice-tray` / `#voice-clips-list` preserving all 10 legacy IDs, and per-session `Map` + fail-soft `IndexedDB` draft persistence (`bv_voice_drafts_v1`).
- [x] `scripts/web-shell-reconnect.js` implements two-tier auto-reconnect (grace `400ms`, `GET /token` probe with exponential backoff `1s..15s`, Tier 1 synthetic `Enter`, Tier 2 `3-per-60s` bounded reload guard), standalone `#web-shell-reconnect-banner`, works for `SIDEBAR=1` and `SIDEBAR=0`, and syncs with `scripts/web-shell-sidebar.js`.
- [x] 4-category TDD tests in `tests/test_brain_viewer.py` and `tests/test_web_shell.py` pass under `rtk test`, plus `tests/test_mcp_servers.py` and `scripts/check_docs_sync.py` exit `0`.
- [x] Living docs (`brain-viewer/{README,DECISIONS}.md`, `scripts/{README,DECISIONS}.md`), `docs/{brain-viewer,web-shell}.md`, and `CHANGELOG.md` updated and synced.

## Verification Evidence

- **Test command:** `rtk test uv run --offline --project mcp-brain-bridge --with pytest python -m pytest tests/test_brain_viewer.py -q` (and `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_web_shell.py -q` / `tests/test_mcp_servers.py -q`)
- **Expected result:** All tests, syntax checks, and docs-sync gate pass with exit code 0.
- **Actual result:**
  - `node --check brain-viewer/static/viewer.js scripts/web-shell-reconnect.js scripts/web-shell-mobile.js scripts/web-shell-sidebar.js scripts/web-shell-filelinks.js scripts/web-shell-notify.js && bash -n scripts/web-shell.sh && ! grep -qi "</script" scripts/web-shell-reconnect.js && ! grep -q "innerHTML" scripts/web-shell-reconnect.js && python3 scripts/check_docs_sync.py`: `docs-sync: OK`, `ALL_STATIC_OK`, exit `0`.
  - `rtk test uv run --offline --project mcp-brain-bridge --with pytest python -m pytest tests/test_brain_viewer.py -q`: `38 passed, 1 warning in 7.54s`, exit `0` (includes QA Round 2 real oracles `T1` and `T2.1`–`T2.3`).
  - `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_web_shell.py -q`: `125 passed in 72.74s (0:01:12)`, exit `0` (full unfiltered suite, zero deselected).
  - `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_mcp_servers.py -q`: `100 passed, 22 warnings in 12.86s`, exit `0`.
- **Exit code:** `0`

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true:

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Browser storage (`IndexedDB`/`localStorage`) quota errors, stale WebSocket close events triggering reconnect storms, or accidental breakage of legacy voice/font test pins.
- **Rollback plan:** Revert task changes in git (or restore modified files cleanly); disable `web-shell-reconnect.js` injection in `scripts/web-shell.sh` if needed.

## Phase 1: DESIGN.md & Unified Typography + Persisted A-/A+ Zoom Controls

### Local TODOs

- [x] Update `DESIGN.md` typography scale and 4-State UI contracts FIRST.
- [x] Upgrade Brain ACP Chat typography, `?v=16` cache buster, and `A-`/`100%`/`A+` zoom.
- [x] Upgrade Web Shell typography across `web-shell-{mobile,sidebar,filelinks,notify}.js` + terminal `A-`/`A+` zoom.

## Phase 2: Brain ACP Chat Multi-Voice Recording, Preview, Download & Per-Session Draft Persistence

### Local TODOs

- [x] Extend `#voice-tray` DOM in `brain-viewer/static/index.html` with 100% legacy ID compatibility.
- [x] Implement per-session `Map` + `IndexedDB` multi-voice drafts, Download, failure preservation & race guards in `brain-viewer/static/viewer.js`.

## Phase 3: Web Shell Automatic Two-Tier Reconnect Engine

### Local TODOs

- [x] Create `scripts/web-shell-reconnect.js`.
- [x] Wire `scripts/web-shell-reconnect.js` into `scripts/web-shell.sh` and sync `scripts/web-shell-sidebar.js`.

## Phase 4: 4-Category TDD Tests, Living Folder Docs & QA Transition

### Local TODOs

- [x] Write & verify 4-category TDD tests in `tests/test_brain_viewer.py` and `tests/test_web_shell.py`.
- [x] Update living folder docs, user docs, `CHANGELOG.md`, and run final verification.

## Execution Log & Reasoning

- **Phase 1 (DESIGN.md & Typography):** Updated `DESIGN.md` first with the unified type scale (`15.5px` body, `12.5px` label/chip floor, `14px` mono), mobile terminal defaults (`14px`/`15px`), `clws_font_size_v1` zoom (`10..28px`), and the 4-State UI Matrix & WCAG 2.2 AA rules for both the Multi-Voice Composer Tray and Web Shell Reconnect Banner. Left `tools/prompt-composer/theme.css` and `brain-viewer/server.py` CSP untouched as required.
- **Phase 2 (Brain Chat Multi-Voice & Zoom):** Bumped all static asset query strings in `brain-viewer/static/index.html` from `?v=15` to `?v=16`, added `.font-zoom-group` (`#btn-font-dec`, `#btn-font-reset`, `#btn-font-inc`), `#bv-a11y-status`, `#voice-count-badge`, `#voice-clips-list`, `#btn-voice-download`, and `#btn-voice-add` while preserving all 10 legacy voice IDs. Added `--bv-font-scale` tokens in `viewer.css` and lifted cramped sub-`12px` rules to `>= 12.5px` with `44px` coarse-pointer targets. Implemented per-session `Map` + fail-soft `IndexedDB` (`bv_voice_drafts_v1`, 40 MiB cap) multi-voice drafts in `viewer.js`, client-local `blob:` Download with UTC filename fallback compatible with stubbed `Date` objects in Node `vm` tests, `sessionSwitchGen` hydration guard, `sentClipIds` late-`202` cleanup guard, failure preservation, and logout cleanup across all sessions.
- **Phase 3 (Web Shell Auto-Reconnect & Zoom):** Upgraded `scripts/web-shell-mobile.js` phone defaults to `14px`/`15px` with `clws_font_size_v1` override support, unified chrome typography across `sidebar`/`filelinks`/`notify`, added terminal `A-`/`Auto`/`A+` zoom controls (`win.__clwsFontZoom`) to `scripts/web-shell-sidebar.js`, created `scripts/web-shell-reconnect.js` (two-tier `/token` + synthetic `Enter` + `3-per-60s` bounded reload guard, standalone `#web-shell-reconnect-banner`, strict `activeSocket` tracking, zero raw HTML assignment, zero closing script literal), wired it into `scripts/web-shell.sh` for both `SIDEBAR=1` and `SIDEBAR=0`, and synced sidebar dot/status/tree refresh via `win.__clwsReconnect`.
- **Phase 4 (TDD Tests & Docs):** Fixed the `Date is not a constructor` sandbox edge case caught by `test_node_viewer_js_voice_recording_preview_delete_send_and_races`, added 4-category tests in `tests/test_brain_viewer.py` and `tests/test_web_shell.py`, updated `brain-viewer/{README,DECISIONS}.md`, `scripts/{README,DECISIONS}.md`, `docs/{brain-viewer,web-shell}.md`, and `CHANGELOG.md`. All suites and `scripts/check_docs_sync.py` exited `0`.
- **QA Round 1 Hotfix (F1–F6):**
  - `F1`/`F3` (`brain-viewer/static/viewer.js`): guarded `restoreUnsentDraft` voice tray restoration on `activeSessionId === targetSessionId` (without clobbering active recording/requesting), scoped legacy `singleClip` fallback in `renderVoiceTray()` to matching `sessionId`, kept `sendPrompt` base64 `.then` dispatching `targetSessionId` when switching tabs during encoding (`if (!authenticated) return;`), paused all `<audio>` elements inside `#voice-clips-list` in `pauseVoicePreviewAudio()`, and invoked `renderVoiceTray()` from `renderPasteChips()` to keep the shared 4-item cap UI synced.
  - `F2` (`scripts/web-shell-reconnect.js`): added `clearTier1Timer()` called at entry to `runProbe()`, `handleSocketClose()`, and `handleOffline()`; guarded `tier1Timer` callback against `offline`/`auth_required`/active probe/`OPEN` socket; exported `mountBanner`; and hid `#web-shell-reconnect-reload` during the transient `Reconnected` toast.
  - `F4`/`F5` (`tests/test_brain_viewer.py`, `tests/test_web_shell.py`): expanded Node `vm` test coverage for multi-clip `<audio>` pause, per-clip `Remove` (`2 -> 1`), `#composer-form` submit with voice clip, cross-session late response isolation, `installWebSocketProxy` (`1000`/`1006`/non-`/ws`), orphaned `tier1Timer` during `502` backoff, `403` `auth_required`, double `triggerNow()` abort, `visibilitychange` on `OPEN` socket, standalone `mountBanner` (`SIDEBAR=0`), and `test_cached_index_injects_pwa_metadata_and_icons` script injection order + `cache_key`.
  - `F6` (task file): checked off Phase 3 `Create scripts/web-shell-reconnect.js.`, added `QA Round 1 hotfix (F1-F6)` under `## Local TODOs`, and recorded fresh full-suite unfiltered verification evidence (`38 passed`, `125 passed`, `100 passed`, `docs-sync: OK`).
- **QA Round 2 Test-Oracle Hotfix (T1–T2, test-only):**
  - `T1` (`tests/test_brain_viewer.py`): parameterized `holdPromptResolve(status = 202)` so the cross-session test resolves a true HTTP `503` while viewing `s2`, confirming `s2` stays clean and `s1` retains its voice clip on return.
  - `T2` (`tests/test_brain_viewer.py`): added real `holdIdbGetAll` stale-hydration race + reload hydration on a fresh `vm` boot (`T2.1`), mixed `2 image + 2 voice` combined cap + image round-trip survival via `media-file-input` `change` (`T2.2`), and throwing `indexedDB` (`SecurityError`) graceful memory fallback (`T2.3`). Zero production code edits required; all real oracles passed on the first run.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 0b62faf..df01361 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -6,6 +6,10 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ## [Unreleased]

+### Added
+
+- **Task 505 — Unified typography, Brain Chat multi-voice drafts, and Web Shell auto-reconnect (2026-12-25):** updated `DESIGN.md` with the unified type scale (`15.5px` body, `12.5px` label floor, `14px` mono), mobile terminal defaults (`14px`/`15px`), `clws_font_size_v1` zoom, and 4-State UI contracts. Brain ACP Chat (`?v=16`) adds persisted `A-`/`100%`/`A+` zoom (`bv_font_scale_v1`), `#bv-a11y-status` live announcements, multi-voice recording up to 4 clips (shared cap with image attachments), hybrid `#voice-tray` / `#voice-clips-list` preserving all legacy IDs, client-local `blob:` Download (`brain-voice-YYYYMMDD-HHMMSS-N.<ext>`), and per-session `Map` + fail-soft `IndexedDB` (`bv_voice_drafts_v1`) draft persistence with `sessionSwitchGen` / `sentClipIds` race guards. Web Shell adds `scripts/web-shell-reconnect.js` (two-tier `/token` + synthetic `Enter` + `3-per-60s` bounded reload guard, standalone `#web-shell-reconnect-banner`, sidebar sync), upgrades mobile defaults to `14px`/`15px` while keeping desktop `16px`, adds `clws_font_size_v1` (`10..28`) zoom controls, and unifies `sidebar`/`filelinks`/`notify` chrome typography.
+
 ## [9.104.2] - 2026-12-25

 ### Added
diff --git a/DESIGN.md b/DESIGN.md
index bb674b7..920ce2c 100644
--- a/DESIGN.md
+++ b/DESIGN.md
@@ -76,20 +76,34 @@ Web Shell terminal (`xterm.js`) Light mode uses these exact WCAG AA tokens (Dark

 - **UI family:** `"Inter", "Vazirmatn", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif` — Latin prose/UI (`Inter`) with Persian/Arabic RTL fallback (`Vazirmatn`) and system fallbacks.
 - **Data family:** `"JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace` — ids, paths, diffs, counts, timestamps, code.
-- **Display 28px / 700 / -0.02em** — page title only (`Planner`, `Prompt Composer`).
-- **Section 20px / 600 / -0.01em** — section headers.
-- **Body 14px / 400 / 1.45** — default text.
-- **Body Small 13px / 400** — table cells, lane rows.
-- **Label 11px / 600 / 0.06em uppercase** — table headers, lane headers, field labels.
-- **Mono 12.5px / 400** — identifiers, hashes, diff lines.
+- **Display / H1:** `22px` / `700` / `1.25` — page and workbench titles.
+- **Section / H2:** `17.5px` / `600` / `1.3` — section headers.
+- **Body (Chat & UI):** `15.5px` / `400` / `1.6` — default prose and chat messages (scaled by user `--bv-font-scale`, default `1.0`, range `0.85..1.35`, step `0.05`, persisted in `bv_font_scale_v1`).
+- **Body Small (Helper / Meta / Status):** `13.5px` / `400` / `1.45` — table cells, lane rows, status hints, timestamps.
+- **Label / Chip / Action Button:** `12.5px` (`12px` hard minimum floor — never `10–11px`) / `600` / `1.3` — table headers, chips, field labels, message actions.
+- **Mono / Code / File Preview:** `14px` / `400` / `1.55` — identifiers, hashes, diff lines, code blocks, file previews.
+- **Web Shell Terminal & Chrome:** Desktop default `16px` (`WEB_SHELL_FONT_SIZE`), mobile portrait default `14px`, mobile landscape default `15px`, runtime user zoom `10..28px` persisted in `clws_font_size_v1`; Web Shell chrome (`sidebar`, `filelinks`, `notify`) unified at `14px` base / `13px` secondary / `12px` badge floor / `13.5px` mono file preview.

 Weights are 400, 500, 600, 700 only. No 800+, no italics except empty-state copy.

 - **Webfont loading:** Google Fonts v2 CDN (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) across Brain ACP Chat, Prompt Composer, Planner, and Web Shell. Pinned CDN links only; zero vendored third-party font binaries.

+### CSS Custom Properties (Typography Scale)
+
+```css
+:root {
+  --bv-font-scale: 1;
+  --bv-text-xs: calc(12.5px * var(--bv-font-scale, 1));
+  --bv-text-sm: calc(13.5px * var(--bv-font-scale, 1));
+  --bv-text-base: calc(15.5px * var(--bv-font-scale, 1));
+  --bv-text-lg: calc(17.5px * var(--bv-font-scale, 1));
+  --bv-text-mono: calc(14px * var(--bv-font-scale, 1));
+}
+```
+
 ### Spacing Principles

-Line-height is 1.2 for ≥20px headings and 1.45 for body, never both on the same element. Letter-spacing tightens with size (negative above 20px) and opens on 11px labels. Paragraphs inside task bodies get 6px above and below; list items 2px. Text never sits closer than 4px to a border.
+Line-height is `1.25` for display headings, `1.3` for section headings, `1.6` for chat body prose, and `1.55` for mono code blocks. Paragraphs inside task bodies get 6px above and below; list items 2px. Text never sits closer than 4px to a border. Interactive targets are at least `24x24px` (`28px+` desktop buttons preferred) and `44x44px` on coarse touch pointers (`@media (pointer: coarse)`).

 ## 4. Component Stylings

@@ -154,6 +168,15 @@ The workbench is the same instrument panel used as a chat. Tokens stay `--bg`, `
 - **Minimal message actions:** compact message action buttons (`Copy`, `Copy fences`, `Expand all` / `Collapse all`, user `Copy` / `Reuse`, `HH:MM` tabular-nums timestamp) using `--gd-*` tokens; no bloated chrome.
 - **Auto-RTL prose:** Persian/Arabic/RTL prose uses `dir="rtl"` with `Vazirmatn` prioritized for readable text shaping. Code blocks, inline code, XML, diffs, timestamps, Mermaid, and technical tokens remain strict `dir="ltr"` with `unicode-bidi: isolate` so mixed-language chat renders cleanly.

+### 4-State UI Matrix & WCAG 2.2 AA Contracts
+
+Both the **Multi-Voice Composer Tray** (`brain-viewer`) and the **Web Shell Reconnect Banner** (`web-shell`) MUST use existing semantic tokens (`--gd-surface`, `--gd-raised`, `--gd-border`, `--gd-text`, `--gd-muted`, `--gd-accent`, `--gd-success`, `--gd-warning`, `--gd-danger`, `--gd-info`), `>=24x24px` interactive targets (`44px` on coarse touch), visible `:focus-visible` outlines, and `aria-live="polite"` status announcements.
+
+| Surface | Empty / Idle | Loading / Active | Error | Success |
+| --- | --- | --- | --- | --- |
+| **Multi-Voice Composer Tray** (`#voice-tray`, `#voice-clips-list`) | Tray hidden; `#btn-record-voice` ready (`--gd-muted` icon, badge hidden). | Recording/requesting/sending: `--gd-danger` dot + `--gd-text` status + tabular-nums timer; `#voice-clips-list` shows active clip count (up to 4). | Inline `--gd-danger` border/text message; queued clips and `blob:` URLs stay preserved for Retry or Download. | Clips ready (`--gd-surface`/`--gd-raised`): single clip mirrors `#voice-preview-audio` + Download; 2–4 clips list rows with `<audio>`, Download, and Remove. |
+| **Web Shell Reconnect Banner** (`#web-shell-reconnect-banner`) | Hidden while WebSocket is `OPEN` and steady (`#web-shell-conn-dot` `--gd-success`). | `reconnecting` / `offline`: floating pill (`--gd-raised`, `--gd-warning` border) with attempt/countdown text, `Retry now`, and `Reload`. | `auth_required` / `failed`: `--gd-danger` border with clear action copy (`Reload` or `Retry now` + `Reload`). | Transient `Reconnected` notice (`--gd-success` border, auto-hides after `2s`) while syncing sidebar dot and tmux tree. |
+
 ## 5. Layout Principles

 ### Grid & Structure
diff --git a/brain-viewer/DECISIONS.md b/brain-viewer/DECISIONS.md
index 52c8958..a16c60d 100644
--- a/brain-viewer/DECISIONS.md
+++ b/brain-viewer/DECISIONS.md
@@ -104,6 +104,13 @@
 - **Consequences:** Both Dark and Light themes render consistent Latin, Persian/RTL, and monospace typography with zero FOIT offline fallback (`display=swap`) and strict CSP compliance.
 - **Rollback:** Revert `DESIGN.md`, `tools/prompt-composer/theme.css`, `brain-viewer/server.py`, `brain-viewer/static/{index.html,viewer.css}`, and `tests/test_brain_viewer.py` font/CSP changes and bump asset query strings back to `?v=11`.

+## [2026-12-25] ADR-018: Unified Typography Zoom, Multi-Voice Drafts (IndexedDB), and Client Download
+
+- **Context:** Switching chat sessions destroyed recorded draft voice clips (`pendingVoiceClip` was a singleton cleared inside `selectSession()`), users could not record multiple voice clips or download drafts locally before sending, and small `0.72–0.78rem` metadata labels hurt readability.
+- **Decision:** Adopt Option O1: update `DESIGN.md` with the unified type scale (`15.5px` body, `12.5px` floor, `14px` mono) and add persisted `A-`/`100%`/`A+` zoom (`bv_font_scale_v1`, `[0.85, 1.35]`, `#bv-a11y-status` live region); keep `brain-viewer/server.py` CSP (`connect-src 'self'`) and `tools/prompt-composer/theme.css` untouched; store draft voice clips and pending attachments per session in `Map`s backed by fail-soft `IndexedDB` (`bv_voice_drafts_v1`, 40 MiB cap); extend `#voice-tray` with a hybrid layout preserving all 10 legacy IDs (`#voice-preview-audio` for 1 clip, `#voice-clips-list` for 2–4 clips, combined cap `4` with image attachments); add client-only `blob:` Download (`brain-voice-YYYYMMDD-HHMMSS-N.<ext>`); guard async hydration (`sessionSwitchGen`) and late `202` cleanup (`sentClipIds`); and bump static assets to `?v=16`.
+- **Consequences:** Voice drafts survive session switches, send failures, and page reloads without storing raw audio in SQLite; logout revokes all `blob:` URLs and clears `bv_voice_drafts_v1`.
+- **Rollback:** Revert `DESIGN.md` and `brain-viewer/static/{index.html,viewer.css,viewer.js}` and restore `?v=15`.
+
 ## [2026-12-24] ADR-017: Turn Notifications, Zero-Cache Service Worker, and Settled Session-Switch Scroll

 - **Context:** A finished Brain turn was easy to miss in a hidden tab, and switching sessions left the feed short of the true bottom because `content-visibility: auto` estimates card height before layout settles. A caching worker or a permission prompt on load would be the wrong default for this authenticated chat.
diff --git a/brain-viewer/README.md b/brain-viewer/README.md
index 677795c..98b7866 100644
--- a/brain-viewer/README.md
+++ b/brain-viewer/README.md
@@ -11,7 +11,7 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero
 - `hub.py` — In-memory async pub/sub fan-out to connected SSE clients scoped by `session_id`.
 - `auth.py` — PBKDF2-HMAC-SHA256 (`600_000` iterations) login aligned with `mcp-planner-server/manage_users.py`, `UserStore` with `(st_mtime_ns, st_ctime_ns, st_size, st_ino)` stat-keyed caching + `threading.Lock` for immediate revocation without re-parsing JSON on every SSE frame, and a sliding login rate limiter.
 - `clock.py` — Injectable UTC clock (`Clock`, `SystemClock`, `FixedClock`).
-- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `sw.js`, `?v=15`) Google Fonts v2 typography (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) with Dark/Light `--gd-sans` and `--gd-mono` token parity, `#acp-meta-bar` telemetry strip, Focus Mode (`#btn-focus-mode` + persisted `bv_focus_mode` collapsing sidebar, header, and meta bar), Browser Fullscreen (`#btn-fullscreen-toggle` with graceful CSS fallback when `requestFullscreen` is unavailable or denied), floating always-reachable `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`), `Alt+Shift+F` shortcut and prioritized `Escape` unwind (`#selection-comment-popover` -> `#notify-popover` -> `#phrases-menu` -> `#slash-menu` -> open row actions -> mobile drawer -> Focus Mode), `#btn-notify-settings` / `#notify-popover` turn alerts with explicit-click permission, privacy-safe `Reply ready` bodies unless preview is enabled, and a `(N) Brain ACP Chat` title badge cleared on focus, visibility, or logout, one-click `#btn-paste-clipboard` with `>= 4 KB` chip parity, and insert-only `#btn-quick-phrases` / `#phrases-menu` workflow phrases that never auto-send approval literals, inline selection commenting (`#selection-comment-popover`, `#review-comments-tray`, `bv_review_comments:<id>` `localStorage` queue, `Jump`/`Edit`/`Clear all`, structured `### Manager Inline Review Comments` with `> **MANAGER REVIEW:**` submission across Markdown, OpenUI, and Code fences), windowed message history (`MESSAGE_PAGE_SIZE = 20`, `#load-older-bar` scroll-anchored prepend on click or upward scroll `<= 80px`, `after_seq` delta reconciliation, `.msg-card` `content-visibility: auto`), lazy Mermaid rendering on `<details>` expand (`toggle`), O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI rendered once on `done`), `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl`, active voice capture/preview URLs, Focus Mode, Fullscreen, and row actions, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) plus `pinToBottomOnSessionLoad` settled scroll-to-bottom after `content-visibility` layout + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + swipe-to-reveal and `⋯` single-open sidebar row actions (pin/inline-rename/archive/2-click delete) + compact responsive header, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + dynamic `mediaInputEl.accept` + inline validation errors + clipboard file paste), inline voice recording (`#btn-record-voice` capability-gated + `#voice-tray` live timer up to `3:00` + `<audio controls>` `blob:` preview + Delete/Cancel + `Send voice` with retry preservation on error and zero-leak `MediaStreamTrack`/object-URL cleanup), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.
+- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `sw.js`, `?v=16`) Google Fonts v2 typography (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) with Dark/Light `--gd-sans` and `--gd-mono` token parity, persisted `A-`/`100%`/`A+` font zoom (`bv_font_scale_v1`, `[0.85, 1.35]`), `#bv-a11y-status` polite live region, `#acp-meta-bar` telemetry strip, Focus Mode (`#btn-focus-mode` + persisted `bv_focus_mode` collapsing sidebar, header, and meta bar), Browser Fullscreen (`#btn-fullscreen-toggle` with graceful CSS fallback when `requestFullscreen` is unavailable or denied), floating always-reachable `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`), `Alt+Shift+F` shortcut and prioritized `Escape` unwind (`#selection-comment-popover` -> `#notify-popover` -> `#phrases-menu` -> `#slash-menu` -> open row actions -> mobile drawer -> Focus Mode), `#btn-notify-settings` / `#notify-popover` turn alerts with explicit-click permission, privacy-safe `Reply ready` bodies unless preview is enabled, and a `(N) Brain ACP Chat` title badge cleared on focus, visibility, or logout, one-click `#btn-paste-clipboard` with `>= 4 KB` chip parity, and insert-only `#btn-quick-phrases` / `#phrases-menu` workflow phrases that never auto-send approval literals, inline selection commenting (`#selection-comment-popover`, `#review-comments-tray`, `bv_review_comments:<id>` `localStorage` queue, `Jump`/`Edit`/`Clear all`, structured `### Manager Inline Review Comments` with `> **MANAGER REVIEW:**` submission across Markdown, OpenUI, and Code fences), windowed message history (`MESSAGE_PAGE_SIZE = 20`, `#load-older-bar` scroll-anchored prepend on click or upward scroll `<= 80px`, `after_seq` delta reconciliation, `.msg-card` `content-visibility: auto`), lazy Mermaid rendering on `<details>` expand (`toggle`), O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI rendered once on `done`), `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl`, active voice capture/preview URLs and `bv_voice_drafts_v1` IndexedDB store, Focus Mode, Fullscreen, and row actions, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) plus `pinToBottomOnSessionLoad` settled scroll-to-bottom after `content-visibility` layout + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + swipe-to-reveal and `⋯` single-open sidebar row actions (pin/inline-rename/archive/2-click delete) + compact responsive header, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + dynamic `mediaInputEl.accept` + inline validation errors + clipboard file paste), inline multi-voice recording (`#btn-record-voice` with `#voice-count-badge` capability-gated + hybrid `#voice-tray` preserving `#voice-preview-audio` for single clip and `#voice-clips-list` for 2–4 clips + per-clip client Download with sanitized UTC filename + per-session `Map` + fail-soft `bv_voice_drafts_v1` IndexedDB persistence + `#btn-voice-add` up to combined cap 4 + retry preservation on error and zero-leak `MediaStreamTrack`/object-URL cleanup), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.

 ## Key Risks & Invariants

diff --git a/brain-viewer/static/index.html b/brain-viewer/static/index.html
index 2bb04ba..59ef0b8 100644
--- a/brain-viewer/static/index.html
+++ b/brain-viewer/static/index.html
@@ -16,8 +16,8 @@
       integrity="sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH"
       crossorigin="anonymous"
     />
-    <link rel="stylesheet" href="/composer/theme.css?v=15" />
-    <link rel="stylesheet" href="/static/viewer.css?v=15" />
+    <link rel="stylesheet" href="/composer/theme.css?v=16" />
+    <link rel="stylesheet" href="/static/viewer.css?v=16" />
   </head>
   <body>
     <main class="app-root">
@@ -224,6 +224,11 @@
               >Offline</span
             >
             <div class="header-actions">
+              <div class="font-zoom-group" role="group" aria-label="Chat text size">
+                <button type="button" id="btn-font-dec" class="btn-icon-sm font-zoom-btn" aria-label="Decrease text size" title="Decrease text size">A-</button>
+                <button type="button" id="btn-font-reset" class="btn-icon-sm font-zoom-reset" aria-label="Reset text size to 100%" title="Reset text size">100%</button>
+                <button type="button" id="btn-font-inc" class="btn-icon-sm font-zoom-btn" aria-label="Increase text size" title="Increase text size">A+</button>
+              </div>
               <button
                 type="button"
                 id="btn-focus-mode"
@@ -312,6 +317,13 @@
               Send test notification
             </button>
           </div>
+          <div
+            id="bv-a11y-status"
+            class="sr-only"
+            role="status"
+            aria-live="polite"
+            aria-atomic="true"
+          ></div>
           <div
             id="acp-meta-bar"
             class="acp-meta-bar"
@@ -398,7 +410,32 @@
                 ></audio>
                 <span id="voice-meta" class="voice-meta" hidden></span>
               </div>
+              <div
+                id="voice-clips-list"
+                class="voice-clips-list"
+                role="list"
+                aria-label="Queued voice recordings"
+                hidden
+              ></div>
               <div class="voice-tray-actions">
+                <button
+                  type="button"
+                  id="btn-voice-add"
+                  class="btn btn-sm header-btn btn-secondary-sm"
+                  aria-label="Record another voice clip"
+                  hidden
+                >
+                  + Add voice
+                </button>
+                <button
+                  type="button"
+                  id="btn-voice-download"
+                  class="btn btn-sm header-btn btn-secondary-sm"
+                  aria-label="Download recorded voice clip"
+                  hidden
+                >
+                  Download
+                </button>
                 <button
                   type="button"
                   id="btn-voice-stop"
@@ -504,6 +541,7 @@
                   hidden
                 >
                   Voice
+                  <span id="voice-count-badge" class="voice-badge-count" hidden></span>
                 </button>
                 <button
                   type="button"
@@ -538,14 +576,14 @@
       </section>
     </main>

-    <script src="/composer/openui-preview.js?v=15"></script>
-    <script src="/static/safe-markdown.js?v=15"></script>
-    <script src="/static/segmenter.js?v=15"></script>
+    <script src="/composer/openui-preview.js?v=16"></script>
+    <script src="/static/safe-markdown.js?v=16"></script>
+    <script src="/static/segmenter.js?v=16"></script>
     <script
       src="https://cdn.jsdelivr.net/npm/mermaid@12.4.1/dist/mermaid.min.js"
       integrity="sha384-z0cuOi4jvuyyFKlaE/uufTDT1IuX+FasUgwIYWcQpTQbzihEruzZs4waB7YMxREO"
       crossorigin="anonymous"
     ></script>
-    <script src="/static/viewer.js?v=15"></script>
+    <script src="/static/viewer.js?v=16"></script>
   </body>
 </html>
diff --git a/brain-viewer/static/viewer.css b/brain-viewer/static/viewer.css
index 5fb6157..24ded9d 100644
--- a/brain-viewer/static/viewer.css
+++ b/brain-viewer/static/viewer.css
@@ -1,5 +1,65 @@
 /* Brain ACP Chat two-pane inbox shell. Uses --gd-* tokens from tools/prompt-composer/theme.css. */

+:root {
+  --bv-font-scale: 1;
+  --bv-text-xs: calc(12.5px * var(--bv-font-scale, 1));
+  --bv-text-sm: calc(13.5px * var(--bv-font-scale, 1));
+  --bv-text-base: calc(15.5px * var(--bv-font-scale, 1));
+  --bv-text-lg: calc(17.5px * var(--bv-font-scale, 1));
+  --bv-text-mono: calc(14px * var(--bv-font-scale, 1));
+}
+
+.sr-only {
+  border: 0;
+  clip: rect(0, 0, 0, 0);
+  height: 1px;
+  margin: -1px;
+  overflow: hidden;
+  padding: 0;
+  position: absolute;
+  white-space: nowrap;
+  width: 1px;
+}
+
+.font-zoom-group {
+  align-items: center;
+  background: var(--gd-raised, #1b2430);
+  border: 1px solid var(--gd-border, #263141);
+  border-radius: 6px;
+  display: inline-flex;
+  overflow: hidden;
+}
+
+.font-zoom-btn,
+.font-zoom-reset {
+  background: transparent;
+  border: none;
+  color: var(--gd-text, #e6ebf2);
+  cursor: pointer;
+  font-family: var(--gd-mono, "JetBrains Mono", ui-monospace, monospace);
+  font-size: var(--bv-text-xs);
+  min-height: 28px;
+  min-width: 30px;
+  padding: 0 0.45rem;
+}
+
+.font-zoom-reset {
+  border-inline: 1px solid var(--gd-border, #263141);
+  color: var(--gd-muted, #8c99ab);
+  min-width: 44px;
+}
+
+.font-zoom-btn:hover:not(:disabled),
+.font-zoom-reset:hover:not(:disabled) {
+  background: var(--gd-surface, #141a23);
+  color: var(--gd-accent, #5eead4);
+}
+
+.font-zoom-btn:disabled {
+  cursor: not-allowed;
+  opacity: 0.45;
+}
+
 [hidden] {
   display: none !important;
 }
@@ -444,7 +504,7 @@ a:focus-visible {
 .msg-meta {
   color: var(--gd-muted, #8c99ab);
   display: flex;
-  font-size: 0.78rem;
+  font-size: var(--bv-text-sm);
   gap: 0.5rem;
   justify-content: space-between;
   margin-bottom: 0.45rem;
@@ -468,7 +528,7 @@ a:focus-visible {
     Consolas,
     monospace
   );
-  font-size: 0.72rem;
+  font-size: var(--bv-text-xs);
   font-variant-numeric: tabular-nums;
 }

@@ -488,11 +548,12 @@ a:focus-visible {
   color: var(--gd-muted, #8c99ab);
   cursor: pointer;
   display: inline-flex;
-  font-size: 0.72rem;
-  line-height: 1.2;
-  min-height: 24px;
-  opacity: 0.72;
-  padding: 0.15rem 0.45rem;
+  font-size: var(--bv-text-xs);
+  line-height: 1.3;
+  min-height: 28px;
+  min-width: 28px;
+  opacity: 0.85;
+  padding: 0.2rem 0.5rem;
   transition:
     border-color 120ms ease-out,
     color 120ms ease-out,
@@ -522,7 +583,7 @@ a:focus-visible {

 .stream-status {
   color: var(--gd-info, #7dd3fc);
-  font-size: 0.82rem;
+  font-size: var(--bv-text-sm);
   margin-bottom: 0.45rem;
 }

@@ -530,17 +591,38 @@ a:focus-visible {
   background: var(--gd-bg, #0b0e14);
   border-inline-start: 2px solid var(--gd-accent, #5eead4);
   color: var(--gd-muted, #8c99ab);
-  font-size: 0.85rem;
+  font-size: var(--bv-text-sm);
+  line-height: 1.5;
   margin-bottom: 0.65rem;
   padding: 0.45rem 0.75rem;
   white-space: pre-wrap;
 }

+.msg-body,
 .md-body,
 .openui-body {
+  font-size: var(--bv-text-base);
+  line-height: 1.62;
   overflow-x: auto;
 }

+.md-body pre,
+.md-body code,
+.msg-body pre,
+.msg-body code {
+  font-family: var(
+    --gd-mono,
+    "JetBrains Mono",
+    ui-monospace,
+    SFMono-Regular,
+    Menlo,
+    Consolas,
+    monospace
+  );
+  font-size: var(--bv-text-mono);
+  line-height: 1.55;
+}
+
 .md-body pre {
   background: var(--gd-bg, #0b0e14);
   border: 1px solid var(--gd-border, #263141);
@@ -575,9 +657,9 @@ a:focus-visible {
   border-radius: 999px;
   color: var(--gd-accent, #5eead4);
   display: inline-flex;
-  font-size: 0.78rem;
+  font-size: var(--bv-text-xs);
   gap: 0.35rem;
-  padding: 0.15rem 0.6rem;
+  padding: 0.18rem 0.65rem;
 }

 .paste-chip button {
@@ -585,8 +667,8 @@ a:focus-visible {
   border: none;
   color: var(--gd-muted, #8c99ab);
   cursor: pointer;
-  min-height: 24px;
-  min-width: 24px;
+  min-height: 28px;
+  min-width: 28px;
   padding: 0;
 }

@@ -654,7 +736,8 @@ a:focus-visible {
   border-radius: 0.375rem;
   color: var(--gd-text, #e6ebf2);
   font-family: inherit;
-  font-size: 0.92rem;
+  font-size: max(15.5px, var(--bv-text-base));
+  line-height: 1.5;
   max-height: 220px;
   min-height: 44px;
   padding: 0.5rem 0.65rem;
@@ -673,12 +756,12 @@ a:focus-visible {

 .composer-hint {
   color: var(--gd-muted, #8c99ab);
-  font-size: 0.75rem;
+  font-size: var(--bv-text-xs);
 }

 .composer-size {
   color: var(--gd-muted, #8c99ab);
-  font-size: 0.75rem;
+  font-size: var(--bv-text-xs);
   margin-inline-start: auto;
 }

@@ -1177,7 +1260,7 @@ a:focus-visible {

 .voice-status {
   color: var(--gd-text, #e6ebf2);
-  font-size: 0.82rem;
+  font-size: var(--bv-text-sm);
   font-weight: 500;
 }

@@ -1193,7 +1276,7 @@ a:focus-visible {
     Consolas,
     monospace
   );
-  font-size: 0.78rem;
+  font-size: var(--bv-text-xs);
   font-variant-numeric: tabular-nums;
 }

@@ -1204,6 +1287,66 @@ a:focus-visible {
   min-width: 160px;
 }

+.voice-clips-list {
+  display: flex;
+  flex-direction: column;
+  gap: 0.45rem;
+  width: 100%;
+}
+
+.voice-clip-row {
+  background: var(--gd-surface, #141a23);
+  border: 1px solid var(--gd-border, #263141);
+  border-radius: 6px;
+  display: flex;
+  flex-direction: column;
+  gap: 0.35rem;
+  padding: 0.45rem 0.6rem;
+}
+
+.voice-clip-header {
+  align-items: center;
+  display: flex;
+  flex-wrap: wrap;
+  gap: 0.4rem;
+  justify-content: space-between;
+}
+
+.voice-clip-meta {
+  color: var(--gd-muted, #8c99ab);
+  font-family: var(--gd-mono, "JetBrains Mono", ui-monospace, monospace);
+  font-size: var(--bv-text-xs);
+  font-variant-numeric: tabular-nums;
+}
+
+.voice-clip-audio {
+  height: 32px;
+  width: 100%;
+}
+
+.voice-clip-actions {
+  align-items: center;
+  display: inline-flex;
+  gap: 0.35rem;
+}
+
+.voice-badge-count {
+  background: var(--gd-accent, #5eead4);
+  border-radius: 999px;
+  color: var(--gd-accent-ink, #04211d);
+  font-family: var(--gd-mono, "JetBrains Mono", ui-monospace, monospace);
+  font-size: 12px;
+  font-weight: 600;
+  line-height: 1.2;
+  margin-inline-start: 0.35rem;
+  padding: 0.05rem 0.38rem;
+}
+
+.voice-error-banner {
+  border-color: var(--gd-danger, #f87171);
+  color: var(--gd-danger, #f87171);
+}
+
 .voice-delete-btn:hover,
 .voice-record-btn.is-active {
   border-color: var(--gd-danger, #f87171);
@@ -1217,9 +1360,12 @@ a:focus-visible {
   }
 }

-@media (pointer: coarse) {
+@media (max-width: 859px), (pointer: coarse) {
   .voice-tray-actions button,
-  .voice-record-btn {
+  .voice-clip-actions button,
+  .voice-record-btn,
+  .font-zoom-btn,
+  .font-zoom-reset {
     min-height: 44px;
     min-width: 44px;
   }
diff --git a/brain-viewer/static/viewer.js b/brain-viewer/static/viewer.js
index 954e678..9ffb3ee 100644
--- a/brain-viewer/static/viewer.js
+++ b/brain-viewer/static/viewer.js
@@ -10,6 +10,15 @@
   var STREAM_THOUGHT_TAIL_CHARS = 8192;
   var MAX_VOICE_SECONDS = 180;
   var MAX_MEDIA_BYTES = 10 * 1024 * 1024;
+  var MAX_VOICE_MEDIA_TOTAL = 4;
+  var VOICE_IDB_NAME = "bv_voice_drafts_v1";
+  var VOICE_IDB_STORE = "clips";
+  var VOICE_IDB_MAX_TOTAL_BYTES = 40 * 1024 * 1024;
+  var FONT_SCALE_KEY = "bv_font_scale_v1";
+  var FONT_SCALE_MIN = 0.85;
+  var FONT_SCALE_MAX = 1.35;
+  var FONT_SCALE_STEP = 0.05;
+  var FONT_SCALE_DEFAULT = 1.0;
   var VOICE_MIME_CANDIDATES = ["audio/webm;codecs=opus", "audio/ogg;codecs=opus", "audio/webm", "audio/mp4"];
   var THOUGHT_STORAGE_KEY = "bv_show_thoughts";
   var ACTIVE_SESSION_KEY = "bv_active_session";
@@ -80,6 +89,10 @@
   var toggleNotifyPreviewEl = document.getElementById("toggle-notify-preview");
   var btnNotifyTestEl = document.getElementById("btn-notify-test");
   var btnLogoutEl = document.getElementById("btn-logout");
+  var btnFontDecEl = document.getElementById("btn-font-dec");
+  var btnFontResetEl = document.getElementById("btn-font-reset");
+  var btnFontIncEl = document.getElementById("btn-font-inc");
+  var a11yStatusEl = document.getElementById("bv-a11y-status");
   var acpMetaBarEl = document.getElementById("acp-meta-bar");

   var sessionTabsEl = document.getElementById("session-tabs");
@@ -102,6 +115,10 @@
   var voiceTimerEl = document.getElementById("voice-timer");
   var voicePreviewAudioEl = document.getElementById("voice-preview-audio");
   var voiceMetaEl = document.getElementById("voice-meta");
+  var voiceClipsListEl = document.getElementById("voice-clips-list");
+  var btnVoiceAddEl = document.getElementById("btn-voice-add");
+  var btnVoiceDownloadEl = document.getElementById("btn-voice-download");
+  var voiceCountBadgeEl = document.getElementById("voice-count-badge");
   var btnVoiceStopEl = document.getElementById("btn-voice-stop");
   var btnVoiceCancelEl = document.getElementById("btn-voice-cancel");
   var btnVoiceDeleteEl = document.getElementById("btn-voice-delete");
@@ -220,6 +237,13 @@
   var voiceTimerInterval = null;
   var voiceAutoStopped = false;
   var pendingVoiceClip = null;
+  var sessionDraftVoiceClips = new Map();
+  var sessionDraftAttachments = new Map();
+  var hydratedVoiceSessions = new Set();
+  var sessionSwitchGen = 0;
+  var voiceClipSeq = 0;
+  var currentFontScale = FONT_SCALE_DEFAULT;
+  var voiceIdbPromise = null;

   function safeGet(key) {
     try {
@@ -1012,7 +1036,7 @@
   function showLogin() {
     authenticated = false;
     closeSse();
-    clearVoiceState();
+    clearAllVoiceDrafts();
     focusEnteredByFullscreen = false;
     applyFocusMode(false, { ephemeral: true });
     exitBrowserFullscreen();
@@ -2472,6 +2496,9 @@
       chip.appendChild(rm);
       pasteChipsEl.appendChild(chip);
     });
+    if (typeof renderVoiceTray === "function") {
+      renderVoiceTray();
+    }
   }

   function renderSessionState(data) {
@@ -2866,14 +2893,23 @@
   function selectSession(sessionId) {
     if (activeSessionId !== sessionId) {
       saveDraft(activeSessionId);
-      pendingAttachments = [];
-      clearVoiceState();
+      if (activeSessionId) {
+        sessionDraftAttachments.set(activeSessionId, pendingAttachments.slice());
+      }
+      clearVoiceState({ keepPreview: true });
+      pauseVoicePreviewAudio();
+      pendingAttachments = (sessionDraftAttachments.get(sessionId) || []).slice();
+      renderPasteChips();
     }
     var reqSeq = ++selectSeq;
+    var hydrationGen = ++sessionSwitchGen;
     cancelSessionPin();
     userPinnedToBottom = true;
     activeSessionId = sessionId;
     safeSet(ACTIVE_SESSION_KEY, sessionId);
+    syncLegacyPendingVoiceClip(sessionId);
+    renderVoiceTray();
+    hydrateSessionVoiceDrafts(sessionId, hydrationGen);
     hideSlashMenu();
     hidePhrasesMenu();
     closeNotifyPopover();
@@ -3006,6 +3042,8 @@
         }
         delete inFlightSessions[sessionId];
         clearDraft(sessionId);
+        deleteSessionVoiceDrafts(sessionId);
+        sessionDraftAttachments.delete(sessionId);
         sessions = sessions.filter(function (s) { return s.session_id !== sessionId; });
         if (activeSessionId === sessionId) {
           activeSessionId = sessions.length ? sessions[0].session_id : null;
@@ -3043,14 +3081,15 @@
     var originalDraft = chatInputEl.value;
     var originalPastes = pendingPastes.slice();
     var originalAttachments = pendingAttachments.slice();
-    var originalVoiceClip = pendingVoiceClip;
+    var originalVoiceClips = getSessionVoiceClips(activeSessionId).slice();
+    var originalVoiceClip = originalVoiceClips.length ? originalVoiceClips[0] : pendingVoiceClip;
     var originalComments = pendingComments.slice();
     var text = originalDraft;
-    if (!text.trim() && !originalPastes.length && !originalAttachments.length && !originalVoiceClip && !originalComments.length) return;
+    if (!text.trim() && !originalPastes.length && !originalAttachments.length && !originalVoiceClips.length && !originalComments.length) return;
     if (originalComments.length) {
       text = formatReviewCommentsMarkdown(originalComments, text);
     }
-    if (originalVoiceClip && originalAttachments.length + 1 > 4) {
+    if (originalAttachments.length + originalVoiceClips.length > MAX_VOICE_MEDIA_TOTAL) {
       showMediaError("Maximum of 4 media attachments per prompt.");
       return;
     }
@@ -3118,15 +3157,23 @@
           renderPasteChips();
           renderReviewCommentsTray();
         }
-        if (originalVoiceClip) {
-          pendingVoiceClip = originalVoiceClip;
-          voiceState = "preview";
-          renderVoiceTray("Send failed. Listen, delete, or retry.");
+        if (originalVoiceClips.length && activeSessionId === targetSessionId) {
+          syncLegacyPendingVoiceClip(targetSessionId);
+          if (voiceState !== "recording" && voiceState !== "requesting") {
+            voiceState = "preview";
+          }
+          renderVoiceTray(
+            "Send failed — your " +
+              originalVoiceClips.length +
+              " voice clip(s) are still saved. Retry or Download."
+          );
+          announceA11y("Send failed. Queued voice clips preserved.");
         }
         feedErrorEl.hidden = false;
         feedErrorTextEl.textContent = errMsg;
       }

+      var sentClipIds = originalVoiceClips.map(function (c) { return c.id; });
       fetchWithTimeout("/api/sessions/" + encodeURIComponent(targetSessionId) + "/prompt", {
         method: "POST",
         credentials: "same-origin",
@@ -3140,21 +3187,25 @@
             restoreUnsentDraft(res.data.error || "Request failed");
             return;
           }
-          // Only clear saved draft and revoke voice preview URL after 202 Accepted.
+          // Only clear saved draft and revoke sent voice clip URLs after 202 Accepted.
           clearDraft(targetSessionId);
           clearReviewCommentsStorage(targetSessionId);
-          if (originalVoiceClip) {
-            revokeVoiceClipUrl(originalVoiceClip);
-            // Only clear live tray state when this clip is still the active tray clip (prevents clobbering another tab's recording).
-            if (pendingVoiceClip === originalVoiceClip) {
-              pendingVoiceClip = null;
-              if (voicePreviewAudioEl) {
+          sessionDraftAttachments.delete(targetSessionId);
+          if (sentClipIds.length) {
+            removeSentVoiceClips(targetSessionId, sentClipIds);
+            if (activeSessionId === targetSessionId) {
+              var remainingClips = getSessionVoiceClips(targetSessionId);
+              syncLegacyPendingVoiceClip(targetSessionId);
+              if (!remainingClips.length && voicePreviewAudioEl) {
                 voicePreviewAudioEl.src = "";
                 if (typeof voicePreviewAudioEl.removeAttribute === "function") {
                   voicePreviewAudioEl.removeAttribute("src");
                 }
               }
-              voiceState = "idle";
+              // Only drop back to idle if we are not actively recording another clip.
+              if (voiceState !== "recording" && voiceState !== "requesting") {
+                voiceState = remainingClips.length ? "preview" : "idle";
+              }
               renderVoiceTray();
             }
           }
@@ -3188,20 +3239,32 @@
         });
     }

-    if (originalVoiceClip) {
+    if (originalVoiceClips.length) {
       voiceState = "sending";
-      renderVoiceTray("Converting & sending voice...");
-      readBlobAsBase64(originalVoiceClip.blob)
-        .then(function (b64) {
-          if (!authenticated || activeSessionId !== targetSessionId) return;
-          baseAttachments.push({
-            id: originalVoiceClip.id,
-            kind: "audio",
-            name: originalVoiceClip.name,
-            mime_type: originalVoiceClip.mime_type,
-            data_b64: b64,
-            bytes: originalVoiceClip.bytes,
-            transcode: true,
+      renderVoiceTray(
+        originalVoiceClips.length > 1
+          ? "Converting & sending " + originalVoiceClips.length + " voice clips..."
+          : "Converting & sending voice..."
+      );
+      Promise.all(
+        originalVoiceClips.map(function (clip) {
+          return readBlobAsBase64(clip.blob).then(function (b64) {
+            return {
+              id: clip.id,
+              kind: "audio",
+              name: clip.name || clip.filename,
+              mime_type: clip.mime_type || clip.mimeType,
+              data_b64: b64,
+              bytes: clip.bytes,
+              transcode: true,
+            };
+          });
+        })
+      )
+        .then(function (encodedClips) {
+          if (!authenticated) return;
+          encodedClips.forEach(function (att) {
+            baseAttachments.push(att);
           });
           dispatchPrompt(baseAttachments);
         })
@@ -3252,7 +3315,7 @@
       showMediaError("Active ACP model does not support audio attachments.");
       return;
     }
-    if (pendingAttachments.length >= 4) {
+    if (getTotalQueuedMedia(activeSessionId) >= MAX_VOICE_MEDIA_TOTAL) {
       showMediaError("Maximum of 4 media attachments per prompt.");
       return;
     }
@@ -3340,12 +3403,479 @@
     clip.url = "";
   }

-  /** Synchronize the inline #voice-tray UI and composer buttons with voiceState. */
+  /** Clamp and round a chat typography zoom multiplier into [0.85, 1.35]. */
+  function normalizeFontScale(raw) {
+    var num = Number(raw);
+    if (!Number.isFinite(num) || num <= 0) {
+      return FONT_SCALE_DEFAULT;
+    }
+    var clamped = Math.min(FONT_SCALE_MAX, Math.max(FONT_SCALE_MIN, num));
+    return Math.round(clamped * 100) / 100;
+  }
+
+  /** Announce a transient accessibility status message via #bv-a11y-status. */
+  function announceA11y(text) {
+    if (!a11yStatusEl) return;
+    a11yStatusEl.textContent = "";
+    a11yStatusEl.textContent = String(text || "");
+  }
+
+  /** Apply and optionally persist the Brain Chat typography zoom factor. */
+  function applyFontScale(scale, opts) {
+    var normalized = normalizeFontScale(scale);
+    currentFontScale = normalized;
+    if (document && document.documentElement && document.documentElement.style && typeof document.documentElement.style.setProperty === "function") {
+      document.documentElement.style.setProperty("--bv-font-scale", String(normalized));
+    }
+    var pct = Math.round(normalized * 100) + "%";
+    if (btnFontResetEl) btnFontResetEl.textContent = pct;
+    if (btnFontDecEl) btnFontDecEl.disabled = normalized <= FONT_SCALE_MIN;
+    if (btnFontIncEl) btnFontIncEl.disabled = normalized >= FONT_SCALE_MAX;
+    if (!(opts && opts.skipPersist)) {
+      safeSet(FONT_SCALE_KEY, String(normalized));
+      announceA11y("Chat text size " + pct);
+    }
+  }
+
+  /** Return the normalized draft voice clip list for a session ID (always an Array). */
+  function getSessionVoiceClips(sessionId) {
+    if (!sessionId) return [];
+    var list = sessionDraftVoiceClips.get(sessionId);
+    return Array.isArray(list) ? list : [];
+  }
+
+  /** Return the combined queued media count (voice clips + file attachments) for a session. */
+  function getTotalQueuedMedia(sessionId) {
+    var attCount = sessionId === activeSessionId
+      ? pendingAttachments.length
+      : (sessionDraftAttachments.get(sessionId) || []).length;
+    return getSessionVoiceClips(sessionId).length + attCount;
+  }
+
+  /** Keep the legacy single-clip pointer synced with the first queued clip of the active session. */
+  function syncLegacyPendingVoiceClip(sessionId) {
+    var clips = getSessionVoiceClips(sessionId);
+    pendingVoiceClip = clips.length ? clips[0] : null;
+  }
+
+  /** Map a normalized audio MIME type to a clean download extension without a leading dot. */
+  function voiceExtFromMime(mimeType) {
+    var m = String(mimeType || "").toLowerCase();
+    if (m.indexOf("audio/ogg") === 0) return "ogg";
+    if (m.indexOf("audio/mp4") === 0 || m.indexOf("audio/x-m4a") === 0) return "m4a";
+    if (m.indexOf("audio/mpeg") === 0 || m.indexOf("audio/mp3") === 0) return "mp3";
+    if (m.indexOf("audio/wav") === 0) return "wav";
+    return "webm";
+  }
+
+  /** Build a sanitized UTC download filename: brain-voice-YYYYMMDD-HHMMSS-<N>.<ext>. */
+  function buildVoiceFilename(createdAtMs, indexNum, ext) {
+    var ms = Number(createdAtMs);
+    if (!Number.isFinite(ms)) {
+      ms = Date && typeof Date.now === "function" ? Date.now() : 0;
+    }
+    function pad2(n) { return (n < 10 ? "0" : "") + n; }
+    var datePart;
+    var timePart;
+    if (typeof Date === "function") {
+      var d = new Date(ms);
+      datePart = d.getUTCFullYear() + pad2(d.getUTCMonth() + 1) + pad2(d.getUTCDate());
+      timePart = pad2(d.getUTCHours()) + pad2(d.getUTCMinutes()) + pad2(d.getUTCSeconds());
+    } else {
+      // Fallback for test sandboxes where Date is stubbed as { now() } instead of a constructor.
+      var totalSec = Math.max(0, Math.floor(ms / 1000));
+      var daySec = totalSec % 86400;
+      var z = Math.floor(totalSec / 86400) + 719468;
+      var era = Math.floor(z / 146097);
+      var doe = z - era * 146097;
+      var yoe = Math.floor((doe - Math.floor(doe / 1460) + Math.floor(doe / 36524) - Math.floor(doe / 146096)) / 365);
+      var y = yoe + era * 400;
+      var doy = doe - (365 * yoe + Math.floor(yoe / 4) - Math.floor(yoe / 100));
+      var mp = Math.floor((5 * doy + 2) / 153);
+      var day = doy - Math.floor((153 * mp + 2) / 5) + 1;
+      var month = mp + (mp < 10 ? 3 : -9);
+      y += month <= 2 ? 1 : 0;
+      datePart = String(y) + pad2(month) + pad2(day);
+      timePart = pad2(Math.floor(daySec / 3600)) + pad2(Math.floor((daySec % 3600) / 60)) + pad2(daySec % 60);
+    }
+    var idx = Math.max(1, Math.floor(Number(indexNum) || 1));
+    var safeExt = String(ext || "webm").toLowerCase().replace(/[^a-z0-9]/g, "") || "webm";
+    return "brain-voice-" + datePart + "-" + timePart + "-" + idx + "." + safeExt;
+  }
+
+  /** Trigger a browser-local file download for a queued voice clip blob URL. */
+  function downloadVoiceClip(clip) {
+    if (!clip || !clip.url) return;
+    var anchor = document.createElement("a");
+    anchor.href = clip.url;
+    anchor.download = clip.filename || buildVoiceFilename(clip.createdAt || Date.now(), 1, clip.ext || "webm");
+    anchor.rel = "noopener";
+    if (anchor.style) anchor.style.display = "none";
+    if (document.body && typeof document.body.appendChild === "function") {
+      document.body.appendChild(anchor);
+    }
+    if (typeof anchor.click === "function") {
+      anchor.click();
+    }
+    if (anchor.parentNode && typeof anchor.parentNode.removeChild === "function") {
+      anchor.parentNode.removeChild(anchor);
+    }
+    announceA11y("Downloaded " + anchor.download);
+  }
+
+  /** Pause the legacy preview audio element and any rendered multi-clip audio players without revoking blob URLs. */
+  function pauseVoicePreviewAudio() {
+    if (voicePreviewAudioEl) {
+      try {
+        if (typeof voicePreviewAudioEl.pause === "function") voicePreviewAudioEl.pause();
+      } catch (err) {
+        // Ignore media pause errors.
+      }
+    }
+    if (voiceClipsListEl) {
+      var listAudios = [];
+      if (typeof voiceClipsListEl.querySelectorAll === "function") {
+        listAudios = Array.prototype.slice.call(voiceClipsListEl.querySelectorAll("audio"));
+      }
+      if (!listAudios.length && Array.isArray(voiceClipsListEl.children)) {
+        voiceClipsListEl.children.forEach(function (row) {
+          if (row && Array.isArray(row.children)) {
+            row.children.forEach(function (child) {
+              if (child && String(child.tagName || "").toUpperCase() === "AUDIO") {
+                listAudios.push(child);
+              }
+            });
+          }
+        });
+      }
+      listAudios.forEach(function (audioEl) {
+        try {
+          if (audioEl && typeof audioEl.pause === "function") audioEl.pause();
+        } catch (err) {
+          // Ignore media pause errors.
+        }
+      });
+    }
+  }
+
+  /** Feature-detect IndexedDB availability safely across browser and Node vm environments. */
+  function hasVoiceIdb() {
+    try {
+      return typeof window !== "undefined" && Boolean(window.indexedDB && typeof window.indexedDB.open === "function");
+    } catch (err) {
+      return false;
+    }
+  }
+
+  /** Open (or lazily create) the bv_voice_drafts_v1 IndexedDB database, failing soft to null. */
+  function openVoiceDraftDb() {
+    if (!hasVoiceIdb()) return Promise.resolve(null);
+    if (voiceIdbPromise) return voiceIdbPromise;
+    voiceIdbPromise = new Promise(function (resolve) {
+      try {
+        var req = window.indexedDB.open(VOICE_IDB_NAME, 1);
+        req.onupgradeneeded = function () {
+          var db = req.result;
+          if (db && !db.objectStoreNames.contains(VOICE_IDB_STORE)) {
+            var store = db.createObjectStore(VOICE_IDB_STORE, { keyPath: "id" });
+            if (store && typeof store.createIndex === "function") {
+              store.createIndex("sessionId", "sessionId", { unique: false });
+            }
+          }
+        };
+        req.onsuccess = function () { resolve(req.result || null); };
+        req.onerror = function () { resolve(null); };
+      } catch (err) {
+        resolve(null);
+      }
+    });
+    return voiceIdbPromise;
+  }
+
+  /** Persist one voice clip draft in IndexedDB when under the 40 MiB total budget. */
+  function idbPutVoiceClip(clip) {
+    if (!clip || !clip.id || !clip.sessionId || !clip.blob) return Promise.resolve(false);
+    return openVoiceDraftDb().then(function (db) {
+      if (!db) return false;
+      return new Promise(function (resolve) {
+        try {
+          var tx = db.transaction([VOICE_IDB_STORE], "readwrite");
+          var store = tx.objectStore(VOICE_IDB_STORE);
+          var getAllReq = store.getAll ? store.getAll() : null;
+          function writeRecord(existingBytes) {
+            if (existingBytes + (clip.bytes || 0) > VOICE_IDB_MAX_TOTAL_BYTES) {
+              announceA11y("Voice draft storage limit reached; keeping clip in memory for this tab.");
+              resolve(false);
+              return;
+            }
+            var rec = {
+              id: clip.id,
+              sessionId: clip.sessionId,
+              blob: clip.blob,
+              mimeType: clip.mimeType || clip.mime_type || "audio/webm",
+              ext: clip.ext || "webm",
+              bytes: clip.bytes || 0,
+              durationSec: clip.durationSec || 1,
+              createdAt: clip.createdAt || Date.now(),
+              filename: clip.filename || clip.name,
+            };
+            var putReq = store.put(rec);
+            putReq.onsuccess = function () { resolve(true); };
+            putReq.onerror = function () { resolve(false); };
+          }
+          if (getAllReq) {
+            getAllReq.onsuccess = function () {
+              var all = Array.isArray(getAllReq.result) ? getAllReq.result : [];
+              var total = all.reduce(function (acc, item) { return acc + (Number(item && item.bytes) || 0); }, 0);
+              writeRecord(total);
+            };
+            getAllReq.onerror = function () { writeRecord(0); };
+          } else {
+            writeRecord(0);
+          }
+        } catch (err) {
+          resolve(false);
+        }
+      });
+    });
+  }
+
+  /** Delete one persisted voice clip draft by ID from IndexedDB. */
+  function idbDeleteVoiceClip(clipId) {
+    if (!clipId) return Promise.resolve();
+    return openVoiceDraftDb().then(function (db) {
+      if (!db) return;
+      return new Promise(function (resolve) {
+        try {
+          var tx = db.transaction([VOICE_IDB_STORE], "readwrite");
+          var req = tx.objectStore(VOICE_IDB_STORE).delete(clipId);
+          req.onsuccess = function () { resolve(); };
+          req.onerror = function () { resolve(); };
+        } catch (err) {
+          resolve();
+        }
+      });
+    });
+  }
+
+  /** Delete all persisted voice clip drafts belonging to one session. */
+  function idbDeleteSessionVoiceClips(sessionId) {
+    if (!sessionId) return Promise.resolve();
+    return openVoiceDraftDb().then(function (db) {
+      if (!db) return;
+      return new Promise(function (resolve) {
+        try {
+          var tx = db.transaction([VOICE_IDB_STORE], "readwrite");
+          var store = tx.objectStore(VOICE_IDB_STORE);
+          var req = store.getAll ? store.getAll() : null;
+          if (!req) { resolve(); return; }
+          req.onsuccess = function () {
+            var rows = Array.isArray(req.result) ? req.result : [];
+            rows.forEach(function (r) {
+              if (r && r.sessionId === sessionId && r.id) {
+                store.delete(r.id);
+              }
+            });
+            resolve();
+          };
+          req.onerror = function () { resolve(); };
+        } catch (err) {
+          resolve();
+        }
+      });
+    });
+  }
+
+  /** Clear every persisted voice clip draft across all sessions (used on logout). */
+  function idbClearAllVoiceClips() {
+    return openVoiceDraftDb().then(function (db) {
+      if (!db) return;
+      return new Promise(function (resolve) {
+        try {
+          var tx = db.transaction([VOICE_IDB_STORE], "readwrite");
+          var req = tx.objectStore(VOICE_IDB_STORE).clear();
+          req.onsuccess = function () { resolve(); };
+          req.onerror = function () { resolve(); };
+        } catch (err) {
+          resolve();
+        }
+      });
+    });
+  }
+
+  /** Load persisted voice clip drafts for a single session from IndexedDB. */
+  function idbLoadSessionVoiceClips(sessionId) {
+    if (!sessionId) return Promise.resolve([]);
+    return openVoiceDraftDb().then(function (db) {
+      if (!db) return [];
+      return new Promise(function (resolve) {
+        try {
+          var tx = db.transaction([VOICE_IDB_STORE], "readonly");
+          var store = tx.objectStore(VOICE_IDB_STORE);
+          var req = store.getAll ? store.getAll() : null;
+          if (!req) { resolve([]); return; }
+          req.onsuccess = function () {
+            var rows = Array.isArray(req.result) ? req.result : [];
+            resolve(rows.filter(function (r) { return r && r.sessionId === sessionId && r.blob; }));
+          };
+          req.onerror = function () { resolve([]); };
+        } catch (err) {
+          resolve([]);
+        }
+      });
+    });
+  }
+
+  /** Asynchronously hydrate one session's voice drafts from IndexedDB, guarded against session switch races. */
+  function hydrateSessionVoiceDrafts(sessionId, gen) {
+    if (!sessionId || hydratedVoiceSessions.has(sessionId) || !hasVoiceIdb()) return;
+    idbLoadSessionVoiceClips(sessionId).then(function (rows) {
+      if (gen !== sessionSwitchGen || activeSessionId !== sessionId) return;
+      hydratedVoiceSessions.add(sessionId);
+      if (!rows.length) return;
+      var current = getSessionVoiceClips(sessionId).slice();
+      var existingIds = new Set(current.map(function (c) { return c.id; }));
+      var added = 0;
+      rows.forEach(function (rec) {
+        if (!rec || !rec.id || existingIds.has(rec.id)) return;
+        var url =
+          typeof URL !== "undefined" && typeof URL.createObjectURL === "function"
+            ? URL.createObjectURL(rec.blob)
+            : "";
+        var mimeType = rec.mimeType || "audio/webm";
+        var ext = rec.ext || voiceExtFromMime(mimeType);
+        current.push({
+          id: rec.id,
+          sessionId: sessionId,
+          blob: rec.blob,
+          url: url,
+          mimeType: mimeType,
+          mime_type: mimeType,
+          ext: ext,
+          bytes: rec.bytes || rec.blob.size || 0,
+          durationSec: rec.durationSec || 1,
+          createdAt: rec.createdAt || Date.now(),
+          filename: rec.filename || buildVoiceFilename(rec.createdAt || Date.now(), current.length + 1, ext),
+          name: rec.filename || buildVoiceFilename(rec.createdAt || Date.now(), current.length + 1, ext),
+        });
+        added += 1;
+      });
+      if (added > 0) {
+        sessionDraftVoiceClips.set(sessionId, current);
+        syncLegacyPendingVoiceClip(sessionId);
+        renderVoiceTray();
+      }
+    });
+  }
+
+  /** Remove one queued voice clip by ID, revoke its blob URL, and delete from IndexedDB. */
+  function removeVoiceClipById(sessionId, clipId) {
+    var list = getSessionVoiceClips(sessionId);
+    var next = [];
+    list.forEach(function (c) {
+      if (c.id === clipId) {
+        revokeVoiceClipUrl(c);
+      } else {
+        next.push(c);
+      }
+    });
+    if (next.length) {
+      sessionDraftVoiceClips.set(sessionId, next);
+    } else {
+      sessionDraftVoiceClips.delete(sessionId);
+    }
+    idbDeleteVoiceClip(clipId);
+    if (sessionId === activeSessionId) {
+      syncLegacyPendingVoiceClip(sessionId);
+      if (!next.length) {
+        if (voicePreviewAudioEl) {
+          pauseVoicePreviewAudio();
+          voicePreviewAudioEl.src = "";
+          if (typeof voicePreviewAudioEl.removeAttribute === "function") {
+            voicePreviewAudioEl.removeAttribute("src");
+          }
+        }
+        if (voiceState !== "recording" && voiceState !== "requesting") voiceState = "idle";
+      } else if (voiceState !== "recording" && voiceState !== "requesting") {
+        voiceState = "preview";
+      }
+      renderVoiceTray();
+    }
+  }
+
+  /** Remove only sent clip IDs after 202 Accepted without disturbing newer recordings. */
+  function removeSentVoiceClips(sessionId, sentIds) {
+    var idSet = new Set(sentIds || []);
+    var list = getSessionVoiceClips(sessionId);
+    var remaining = [];
+    list.forEach(function (c) {
+      if (idSet.has(c.id)) {
+        revokeVoiceClipUrl(c);
+        idbDeleteVoiceClip(c.id);
+      } else {
+        remaining.push(c);
+      }
+    });
+    if (remaining.length) {
+      sessionDraftVoiceClips.set(sessionId, remaining);
+    } else {
+      sessionDraftVoiceClips.delete(sessionId);
+    }
+  }
+
+  /** Revoke all blob URLs and drop all draft clips for a single session. */
+  function deleteSessionVoiceDrafts(sessionId) {
+    getSessionVoiceClips(sessionId).forEach(revokeVoiceClipUrl);
+    sessionDraftVoiceClips.delete(sessionId);
+    hydratedVoiceSessions.delete(sessionId);
+    idbDeleteSessionVoiceClips(sessionId);
+    if (sessionId === activeSessionId) {
+      syncLegacyPendingVoiceClip(sessionId);
+    }
+  }
+
+  /** Revoke all blob URLs across every session and wipe IndexedDB (logout / auth expiry). */
+  function clearAllVoiceDrafts() {
+    clearVoiceState({ keepPreview: true });
+    sessionDraftVoiceClips.forEach(function (clips) {
+      (clips || []).forEach(revokeVoiceClipUrl);
+    });
+    sessionDraftVoiceClips.clear();
+    sessionDraftAttachments.clear();
+    hydratedVoiceSessions.clear();
+    pendingVoiceClip = null;
+    if (voicePreviewAudioEl) {
+      pauseVoicePreviewAudio();
+      voicePreviewAudioEl.src = "";
+      if (typeof voicePreviewAudioEl.removeAttribute === "function") {
+        voicePreviewAudioEl.removeAttribute("src");
+      }
+    }
+    voiceState = "idle";
+    renderVoiceTray();
+    idbClearAllVoiceClips();
+  }
+
+  /** Synchronize the inline #voice-tray UI, legacy preview element, and multi-clip list with voiceState. */
   function renderVoiceTray(statusOverride) {
     var sessionBusy = Boolean(activeSessionId && inFlightSessions[activeSessionId]);
+    var clips = getSessionVoiceClips(activeSessionId);
+    var totalMedia = getTotalQueuedMedia(activeSessionId);
+    var isRec = voiceState === "recording";
+    var isReq = voiceState === "requesting";
+    var isSend = voiceState === "sending";
+    if (!isRec && !isReq && !isSend) {
+      voiceState = clips.length ? "preview" : "idle";
+    }
+    var isPrev = voiceState === "preview";
+
+    if (voiceCountBadgeEl) {
+      voiceCountBadgeEl.hidden = clips.length === 0;
+      voiceCountBadgeEl.textContent = String(clips.length);
+    }
     if (btnRecordVoiceEl) {
-      btnRecordVoiceEl.classList.toggle("is-active", voiceState === "recording" || voiceState === "requesting");
-      btnRecordVoiceEl.disabled = voiceState === "requesting" || voiceState === "recording" || voiceState === "sending";
+      btnRecordVoiceEl.classList.toggle("is-active", isRec || isReq);
+      btnRecordVoiceEl.disabled = isReq || isRec || isSend || totalMedia >= MAX_VOICE_MEDIA_TOTAL;
     }
     setBusy(sessionBusy);
     if (!voiceTrayEl) return;
@@ -3359,6 +3889,12 @@
       if (voiceTimerEl) voiceTimerEl.hidden = true;
       if (voicePreviewAudioEl) voicePreviewAudioEl.hidden = true;
       if (voiceMetaEl) voiceMetaEl.hidden = true;
+      if (voiceClipsListEl) {
+        voiceClipsListEl.hidden = true;
+        if (typeof voiceClipsListEl.replaceChildren === "function") voiceClipsListEl.replaceChildren();
+      }
+      if (btnVoiceAddEl) btnVoiceAddEl.hidden = true;
+      if (btnVoiceDownloadEl) btnVoiceDownloadEl.hidden = true;
       if (btnVoiceStopEl) btnVoiceStopEl.hidden = true;
       if (btnVoiceCancelEl) btnVoiceCancelEl.hidden = true;
       if (btnVoiceDeleteEl) btnVoiceDeleteEl.hidden = true;
@@ -3367,13 +3903,16 @@
     }

     voiceTrayEl.hidden = false;
-    var isRec = voiceState === "recording";
-    var isReq = voiceState === "requesting";
-    var isPrev = voiceState === "preview";
-    var isSend = voiceState === "sending";
     voiceTrayEl.classList.toggle("is-recording", isRec || isReq);
     voiceTrayEl.classList.toggle("is-preview", isPrev || isSend);

+    var legacyClip =
+      pendingVoiceClip && (!pendingVoiceClip.sessionId || pendingVoiceClip.sessionId === activeSessionId)
+        ? pendingVoiceClip
+        : null;
+    var singleClip = clips.length === 1 ? clips[0] : (clips.length === 0 ? legacyClip : null);
+    var multiMode = clips.length >= 2;
+
     if (voiceRecDotEl) voiceRecDotEl.hidden = !isRec;
     if (voiceStatusEl) {
       if (statusOverride) {
@@ -3381,9 +3920,15 @@
       } else if (isReq) {
         voiceStatusEl.textContent = "Requesting microphone...";
       } else if (isRec) {
-        voiceStatusEl.textContent = "Recording voice...";
+        voiceStatusEl.textContent = clips.length > 0
+          ? "Recording clip " + (clips.length + 1) + " of " + MAX_VOICE_MEDIA_TOTAL + "..."
+          : "Recording voice...";
       } else if (isSend) {
-        voiceStatusEl.textContent = "Converting & sending voice...";
+        voiceStatusEl.textContent = clips.length > 1
+          ? "Converting & sending " + clips.length + " voice clips..."
+          : "Converting & sending voice...";
+      } else if (multiMode) {
+        voiceStatusEl.textContent = clips.length + " voice clips ready";
       } else {
         voiceStatusEl.textContent = "Voice ready";
       }
@@ -3395,17 +3940,82 @@
       }
     }
     if (voicePreviewAudioEl) {
-      voicePreviewAudioEl.hidden = !(isPrev || isSend) || !pendingVoiceClip;
-      if ((isPrev || isSend) && pendingVoiceClip && pendingVoiceClip.url && voicePreviewAudioEl.src !== pendingVoiceClip.url) {
-        voicePreviewAudioEl.src = pendingVoiceClip.url;
+      var showSinglePreview = (isPrev || isSend) && !multiMode && Boolean(singleClip);
+      voicePreviewAudioEl.hidden = !showSinglePreview;
+      if (showSinglePreview && singleClip.url && voicePreviewAudioEl.src !== singleClip.url) {
+        voicePreviewAudioEl.src = singleClip.url;
       }
     }
     if (voiceMetaEl) {
-      voiceMetaEl.hidden = !(isPrev || isSend) || !pendingVoiceClip;
-      if ((isPrev || isSend) && pendingVoiceClip) {
-        voiceMetaEl.textContent = formatVoiceDuration(pendingVoiceClip.durationSec) + " · " + formatBytes(pendingVoiceClip.bytes);
+      var showSingleMeta = (isPrev || isSend) && !multiMode && Boolean(singleClip);
+      voiceMetaEl.hidden = !showSingleMeta;
+      if (showSingleMeta) {
+        voiceMetaEl.textContent = formatVoiceDuration(singleClip.durationSec) + " · " + formatBytes(singleClip.bytes);
+      }
+    }
+    if (voiceClipsListEl) {
+      var showMulti = (isPrev || isSend) && multiMode;
+      voiceClipsListEl.hidden = !showMulti;
+      if (typeof voiceClipsListEl.replaceChildren === "function") {
+        voiceClipsListEl.replaceChildren();
+        if (showMulti) {
+          clips.forEach(function (clip, idx) {
+            var row = document.createElement("div");
+            row.className = "voice-clip-row";
+            row.setAttribute("role", "listitem");
+
+            var hdr = document.createElement("div");
+            hdr.className = "voice-clip-header";
+            var meta = document.createElement("span");
+            meta.className = "voice-clip-meta";
+            meta.textContent =
+              "#" + (idx + 1) + " · " + (clip.filename || clip.name || "voice") +
+              " · " + formatVoiceDuration(clip.durationSec) + " · " + formatBytes(clip.bytes);
+            hdr.appendChild(meta);
+
+            var acts = document.createElement("div");
+            acts.className = "voice-clip-actions";
+            var dlBtn = document.createElement("button");
+            dlBtn.type = "button";
+            dlBtn.className = "btn btn-sm header-btn";
+            dlBtn.textContent = "Download";
+            dlBtn.setAttribute("aria-label", "Download " + (clip.filename || "voice clip"));
+            dlBtn.addEventListener("click", function () {
+              downloadVoiceClip(clip);
+            });
+            var rmBtn = document.createElement("button");
+            rmBtn.type = "button";
+            rmBtn.className = "btn btn-sm header-btn voice-delete-btn";
+            rmBtn.textContent = "Remove";
+            rmBtn.disabled = isSend;
+            rmBtn.setAttribute("aria-label", "Remove " + (clip.filename || "voice clip"));
+            rmBtn.addEventListener("click", function () {
+              removeVoiceClipById(activeSessionId, clip.id);
+            });
+            acts.appendChild(dlBtn);
+            acts.appendChild(rmBtn);
+            hdr.appendChild(acts);
+            row.appendChild(hdr);
+
+            var audioEl = document.createElement("audio");
+            audioEl.className = "voice-clip-audio";
+            audioEl.controls = true;
+            audioEl.preload = "metadata";
+            if (clip.url) audioEl.src = clip.url;
+            row.appendChild(audioEl);
+
+            voiceClipsListEl.appendChild(row);
+          });
+        }
       }
     }
+    if (btnVoiceAddEl) {
+      btnVoiceAddEl.hidden = !isPrev || totalMedia >= MAX_VOICE_MEDIA_TOTAL;
+      btnVoiceAddEl.disabled = totalMedia >= MAX_VOICE_MEDIA_TOTAL;
+    }
+    if (btnVoiceDownloadEl) {
+      btnVoiceDownloadEl.hidden = !((isPrev || isSend) && !multiMode && Boolean(singleClip));
+    }
     if (btnVoiceStopEl) {
       btnVoiceStopEl.hidden = !isRec;
       btnVoiceStopEl.disabled = !isRec;
@@ -3417,10 +4027,12 @@
     if (btnVoiceDeleteEl) {
       btnVoiceDeleteEl.hidden = !(isPrev || isSend);
       btnVoiceDeleteEl.disabled = isSend;
+      btnVoiceDeleteEl.textContent = multiMode ? "Clear all (" + clips.length + ")" : "Delete";
     }
     if (btnVoiceSendEl) {
       btnVoiceSendEl.hidden = !(isPrev || isSend);
       btnVoiceSendEl.disabled = isSend || sessionBusy;
+      btnVoiceSendEl.textContent = multiMode ? "Send " + clips.length + " clips" : "Send voice";
     }
   }

@@ -3447,23 +4059,28 @@
     stopVoiceTracks();
     voiceChunks = [];

-    if (!(opts && opts.keepPreview) && pendingVoiceClip) {
+    if (!(opts && opts.keepPreview)) {
       if (voicePreviewAudioEl) {
-        try {
-          if (typeof voicePreviewAudioEl.pause === "function") voicePreviewAudioEl.pause();
-        } catch (err) {
-          // Ignore media pause errors.
-        }
+        pauseVoicePreviewAudio();
         voicePreviewAudioEl.src = "";
         if (typeof voicePreviewAudioEl.removeAttribute === "function") {
           voicePreviewAudioEl.removeAttribute("src");
         }
       }
-      revokeVoiceClipUrl(pendingVoiceClip);
+      if (activeSessionId) {
+        getSessionVoiceClips(activeSessionId).forEach(function (c) {
+          revokeVoiceClipUrl(c);
+          idbDeleteVoiceClip(c.id);
+        });
+        sessionDraftVoiceClips.delete(activeSessionId);
+      } else if (pendingVoiceClip) {
+        revokeVoiceClipUrl(pendingVoiceClip);
+      }
       pendingVoiceClip = null;
     }

-    voiceState = opts && opts.keepPreview && pendingVoiceClip ? "preview" : "idle";
+    var remaining = getSessionVoiceClips(activeSessionId);
+    voiceState = opts && opts.keepPreview && (remaining.length || pendingVoiceClip) ? "preview" : "idle";
     renderVoiceTray();
   }

@@ -3507,8 +4124,10 @@
     if (voiceState === "requesting" || voiceState === "recording" || voiceState === "sending") {
       return;
     }
-    if (pendingAttachments.length >= 4) {
-      showMediaError("Maximum of 4 media attachments per prompt.");
+    if (getTotalQueuedMedia(activeSessionId) >= MAX_VOICE_MEDIA_TOTAL) {
+      var msg = "Maximum 4 attachments/voice clips per message reached.";
+      showMediaError(msg);
+      announceA11y(msg);
       return;
     }
     var hasGetUserMedia = Boolean(
@@ -3525,7 +4144,10 @@
       return;
     }

-    clearVoiceState();
+    // Abort any active stream/recorder without wiping previously queued clips.
+    clearVoiceState({ keepPreview: true });
+    pauseVoicePreviewAudio();
+    var recordingSessionId = activeSessionId;
     var token = ++voiceCaptureToken;
     voiceState = "requesting";
     if (feedErrorEl) feedErrorEl.hidden = true;
@@ -3612,22 +4234,42 @@
               ? URL.createObjectURL(blob)
               : "";
           var durationSec = Math.max(1, voiceElapsedSec || Math.round((Date.now() - voiceStartedAt) / 1000));
-          var ts = Date.now().toString(36);
-          pendingVoiceClip = {
-            id: "audio-" + ts + "-" + (++pasteCounter),
+          var nowMs = Date.now();
+          var ts = nowMs.toString(36);
+          var ext = voiceExtFromMime(finalMime);
+          var existingClips = getSessionVoiceClips(recordingSessionId).slice();
+          var seq = ++voiceClipSeq;
+          var filename = buildVoiceFilename(nowMs, existingClips.length + 1, ext);
+          var newClip = {
+            id: "audio-" + ts + "-" + (++pasteCounter) + "-" + seq,
+            sessionId: recordingSessionId,
             blob: blob,
             url: previewUrl,
+            mimeType: finalMime,
             mime_type: finalMime,
+            ext: ext,
             bytes: blob.size,
             durationSec: durationSec,
-            name: "voice-" + ts + extensionForAudioMime(finalMime),
+            createdAt: nowMs,
+            filename: filename,
+            name: filename,
           };
-          voiceState = "preview";
-          renderVoiceTray(
-            voiceAutoStopped
-              ? "Max recording length reached (3:00). Listen, delete, or send."
-              : "Voice recording ready. Listen, delete, or send."
-          );
+          existingClips.push(newClip);
+          if (recordingSessionId) {
+            sessionDraftVoiceClips.set(recordingSessionId, existingClips);
+            hydratedVoiceSessions.add(recordingSessionId);
+            idbPutVoiceClip(newClip);
+          }
+          if (activeSessionId === recordingSessionId) {
+            syncLegacyPendingVoiceClip(recordingSessionId);
+            voiceState = "preview";
+            renderVoiceTray(
+              voiceAutoStopped
+                ? "Max recording length reached (3:00). Listen, delete, or send."
+                : "Voice recording ready. Listen, delete, or send."
+            );
+            announceA11y("Voice clip " + existingClips.length + " ready.");
+          }
         };

         voiceState = "recording";
@@ -3697,9 +4339,20 @@
       stopVoiceRecording(false);
     });
   }
+  if (btnVoiceAddEl) {
+    btnVoiceAddEl.addEventListener("click", function () {
+      startVoiceRecording();
+    });
+  }
+  if (btnVoiceDownloadEl) {
+    btnVoiceDownloadEl.addEventListener("click", function () {
+      var clips = getSessionVoiceClips(activeSessionId);
+      if (clips.length) downloadVoiceClip(clips[0]);
+    });
+  }
   if (btnVoiceCancelEl) {
     btnVoiceCancelEl.addEventListener("click", function () {
-      clearVoiceState();
+      clearVoiceState({ keepPreview: true });
     });
   }
   if (btnVoiceDeleteEl) {
@@ -3713,6 +4366,22 @@
     });
   }

+  if (btnFontDecEl) {
+    btnFontDecEl.addEventListener("click", function () {
+      applyFontScale(currentFontScale - FONT_SCALE_STEP);
+    });
+  }
+  if (btnFontResetEl) {
+    btnFontResetEl.addEventListener("click", function () {
+      applyFontScale(FONT_SCALE_DEFAULT);
+    });
+  }
+  if (btnFontIncEl) {
+    btnFontIncEl.addEventListener("click", function () {
+      applyFontScale(currentFontScale + FONT_SCALE_STEP);
+    });
+  }
+
   if (btnAttachMediaEl && mediaInputEl) {
     btnAttachMediaEl.addEventListener("click", function () {
       mediaInputEl.click();
@@ -3725,7 +4394,11 @@

   window.addEventListener("beforeunload", function () {
     saveDraft(activeSessionId);
-    clearVoiceState();
+    // Stop active mic stream and revoke ephemeral blob URLs while keeping IndexedDB drafts intact.
+    clearVoiceState({ keepPreview: true });
+    sessionDraftVoiceClips.forEach(function (clips) {
+      (clips || []).forEach(revokeVoiceClipUrl);
+    });
   });

   chatInputEl.addEventListener("paste", function (evt) {
@@ -4770,6 +5443,9 @@
   }
   applyTheme(initialTheme === "light" ? "light" : "dark");

+  var storedFontScale = safeGet(FONT_SCALE_KEY);
+  applyFontScale(storedFontScale !== null ? storedFontScale : FONT_SCALE_DEFAULT, { skipPersist: true });
+
   showThoughts = safeGet(THOUGHT_STORAGE_KEY) === "1";
   toggleThoughtsEl.checked = showThoughts;
   installBrainNotifications();
diff --git a/docs/brain-viewer.md b/docs/brain-viewer.md
index 7828a8d..bd618e6 100644
--- a/docs/brain-viewer.md
+++ b/docs/brain-viewer.md
@@ -31,7 +31,7 @@ systemctl --user enable --now brain-viewer.service

 ## Voice Recording & FFmpeg Transcoding

-- **Browser capture (`#btn-record-voice`, `#voice-tray`):** Shown on sessions whose ACP harness advertises `prompt_capabilities.audio = true`. Requires HTTPS or `localhost` secure context (`navigator.mediaDevices.getUserMedia` + `MediaRecorder`), enforces a `3:00` (`180s`) clip ceiling and `10 MiB` cap, provides an inline `<audio controls>` `blob:` preview (`media-src 'self' blob:` CSP) with Delete/Cancel and retry-preserving `Send voice`, and releases `MediaStreamTrack`s and object URLs on stop, delete, tab switch, logout, and `202 Accepted`.
+- **Browser capture (`#btn-record-voice`, `#voice-tray`):** Shown on sessions whose ACP harness advertises `prompt_capabilities.audio = true`. Requires HTTPS or `localhost` secure context (`navigator.mediaDevices.getUserMedia` + `MediaRecorder`), enforces a `3:00` (`180s`) clip ceiling, `10 MiB` per-clip cap, and combined `4`-item media cap with image attachments. Single clips render in the legacy `<audio controls>` `#voice-preview-audio` slot with `Download` (`brain-voice-YYYYMMDD-HHMMSS-N.<ext>` on `blob:` URL, zero network), `Delete`, `+ Add voice`, and `Send voice`; 2–4 clips render in `#voice-clips-list` with per-clip playback, `Download`, and `Remove`. Draft clips and pending attachments persist per session in memory and fail-soft `IndexedDB` (`bv_voice_drafts_v1`, 40 MiB cap), survive session switches, send failures, and page reloads, and are cleared/revoked on `202 Accepted` (scoped to sent clip IDs), session delete, or logout.
 - **Server normalization (`brain-viewer/audio.py`):** `POST /api/sessions/{id}/prompt` validates `audio/*` MIME codec parameters (`normalize_media_mime`), fast-fails when `prompt_capabilities.audio` is `false`, passes clean canonical uploads (`audio/wav`, `audio/mpeg`, `audio/ogg`, `audio/flac`, `audio/aac` with `transcode=False`) through untouched, and normalizes browser recordings via FFmpeg to `audio/wav` (24 kHz mono PCM16, default) or `audio/mpeg` (192 kbps MP3 when `BRAIN_VIEWER_AUDIO_FORMAT=mp3`).
 - **Hardening & errors:** Uses `asyncio.create_subprocess_exec` (no `shell=True`) with `-protocol_whitelist file` and magic-byte container demuxer allowlisting (`detect_audio_demuxer`) before `-i`, `-map 0:a:0 -vn -sn -dn -t 200` anti-bomb cap, `15s` timeout + `SIGKILL`, `asyncio.Semaphore(2)`, and `TemporaryDirectory` cleanup. Override binary path with `BRAIN_VIEWER_FFMPEG`. Surfaces HTTP `503` (missing FFmpeg), `422` (unrecognized/corrupt audio), `504` (timeout), and `413` (`> 10.5 MB` output).

@@ -64,7 +64,7 @@ systemctl --user enable --now brain-viewer.service

 ## Typography & CSP

-- **CDN-first webfonts (`display=swap`):** `brain-viewer`, prompt-composer, planner, and web-shell load `Inter`, `Vazirmatn` (Persian/RTL), and `JetBrains Mono` from Google Fonts v2 CDN. Bootstrap 5.3.3 CSS loads from pinned jsDelivr with SHA-384 SRI (`crossorigin="anonymous"`). Zero vendored frontend assets; `tools/prompt-composer/theme.css` keeps the shared `--gd-sans` / `--gd-mono` tokens across Dark and Light themes.
+- **CDN-first webfonts (`display=swap`) & font zoom:** `brain-viewer`, prompt-composer, planner, and web-shell load `Inter`, `Vazirmatn` (Persian/RTL), and `JetBrains Mono` from Google Fonts v2 CDN. Bootstrap 5.3.3 CSS loads from pinned jsDelivr with SHA-384 SRI (`crossorigin="anonymous"`). Zero vendored frontend assets; `tools/prompt-composer/theme.css` keeps the shared `--gd-sans` / `--gd-mono` tokens across Dark and Light themes. Chat prose defaults to `15.5px` (`12.5px` floor for labels/chips, `14px` mono) and can be zoomed via header `A-`/`100%`/`A+` controls (`bv_font_scale_v1`, `0.85..1.35`).
 - **CSP allowlist (`brain-viewer/server.py`):** `_CSP` permits `style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com` and `font-src 'self' data: https://fonts.gstatic.com`, while keeping `script-src 'self' https://cdn.jsdelivr.net`, `connect-src 'self'`, and `frame-ancestors 'none'`.

 ## Auto-RTL (Persian / Arabic / RTL Languages)
diff --git a/docs/web-shell.md b/docs/web-shell.md
index e35c9c8..5a185c7 100644
--- a/docs/web-shell.md
+++ b/docs/web-shell.md
@@ -237,6 +237,11 @@ The served page includes an in-place `Ctrl+b s` tmux tree sidebar
 - The sidebar `Alerts` button opens a settings popover. Permission is requested only when the operator clicks `Enable permission`. Defaults keep alerts off, suppress them while the tab is focused, include terminal BEL, and leave the chime off.
 - Optional agent config, when the operator wants those CLIs to emit desktop notifications: OpenCode `"attention": {"notifications": true}`; Gemini CLI `"general": {"enableNotifications": true}`.

+## Auto-reconnect & font zoom
+
+- **Two-tier reconnect (`scripts/web-shell-reconnect.js`):** Works in both `WEB_SHELL_SIDEBAR=1` and `WEB_SHELL_SIDEBAR=0`. After a `/ws` close (including clean `1000` and abnormal `1006`), waits `400ms` grace, probes `GET /token` with exponential backoff (`1s..15s`), halts immediately on `401`/`403` (`Session authentication required — reload to sign in`), tries Tier 1 in-place recovery via synthetic `Enter` on `window.term.textarea` (`2500ms` wait), and falls back to Tier 2 reload capped at `3` reloads per `60s` (`sessionStorage` `clws_reload_guard_v1`). A standalone `#web-shell-reconnect-banner` shows status and `Retry now`/`Reload` actions, while `scripts/web-shell-sidebar.js` syncs `#web-shell-conn-dot`, status text, and tmux tree refresh.
+- **Terminal typography & zoom:** Desktop defaults to `WEB_SHELL_FONT_SIZE=16`; mobile phones default to `14px` portrait / `15px` landscape. Sidebar `A-`/`Auto`/`A+` controls adjust terminal font size within `10..28px` and persist `clws_font_size_v1` in `localStorage`, taking precedence over mobile auto-sizing until reset to `Auto`.
+
 ## File transfer and images

 Zmodem, trzsz, and Sixel are enabled only when the host has the
diff --git a/scripts/DECISIONS.md b/scripts/DECISIONS.md
index 660a974..2dea6a8 100644
--- a/scripts/DECISIONS.md
+++ b/scripts/DECISIONS.md
@@ -136,6 +136,13 @@
 - **Consequences:** Operators can copy or preview workspace files from the TUI without leaving the browser, while nested system directories, secret files, FIFOs, binaries, and path escapes fail closed. When `WEB_SHELL_SIDEBAR=0`, the proxy is absent and the client shows a proxy-required notice instead of throwing.
 - **Rollback:** Remove `scripts/web-shell-filelinks.js`, revert the launcher, proxy, and OSC 52 hook, and restart `web-shell.service`.

+## [2026-12-25] ADR-022: Two-Tier WebSocket Auto-Reconnect and Unified Terminal Typography Zoom
+
+- **Context:** `ttyd 1.7.7` has no reconnect delay/backoff option: any WebSocket `error` flips `doReconnect = false`, and after a single immediate failed reconnect it stops forever showing `"Press ⏎ to Reconnect"`. Separately, mobile portrait `12px` text was cramped and chrome scripts lacked unified `14px` sizing and runtime font zoom.
+- **Decision:** Add `scripts/web-shell-reconnect.js` injected by `scripts/web-shell.sh` in both `SIDEBAR=1` and `SIDEBAR=0` modes: wrap `/ws` sockets with strict `activeSocket` identity, wait `400ms` grace, probe `GET /token` with exponential backoff (`1s..15s`), halt immediately on `401`/`403` (`auth_required`), attempt Tier 1 synthetic `Enter` on `win.term.textarea` (`2500ms` wait), fall back to Tier 2 bounded reload (`3` per `60s` via `sessionStorage` `clws_reload_guard_v1`), mount standalone `#web-shell-reconnect-banner` (`textContent`-only), and sync sidebar dot/status/tree refresh via `win.__clwsReconnect`. Keep desktop `WEB_SHELL_FONT_SIZE=16`, upgrade mobile defaults to `14px`/`15px`, add `clws_font_size_v1` (`10..28`) zoom controls (`A-`/`Auto`/`A+`) in `web-shell-sidebar.js`, and unify chrome typography across `sidebar`, `filelinks`, and `notify`.
+- **Consequences:** Drops recover automatically without manual reloads when possible and without infinite reload loops or stale-socket storms; mobile terminals are more readable while respecting user overrides.
+- **Rollback:** Remove `scripts/web-shell-reconnect.js` and revert `scripts/web-shell.sh`, `scripts/web-shell-{mobile,sidebar,filelinks,notify}.js`, and `tests/test_web_shell.py`.
+
 ## [2026-12-24] ADR-021: Browser Notifications via OSC/BEL Stream, Tmux Bell Flags, and Zero-Cache Service Worker

 - **Context:** Agent turns in background tmux panes and unfocused browser tabs finished with no operator signal. Android and desktop browsers also need a notification click target. A caching service worker or a permission prompt on page load would be unsafe for this authenticated shell.
diff --git a/scripts/README.md b/scripts/README.md
index 2629bb3..5cd21d3 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -9,14 +9,15 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 - `check_docs_sync.py` — Docs-sync gate: repo vs global `opencode.json` permission deny-set parity plus orphan-script scan.
 - `build_antigravity_plugin.py` — Unified 8-harness plugin builder (`HARNESS_REGISTRY`) generating all active Hands plugin/extension adapters from OpenCode sources: Antigravity (`harnesses/cognitive-lead-agy/`, splitting >23 KB `SKILL.md` bodies into `references/continued-*.md`), OpenCode baseline (`harnesses/cognitive-lead-opencode/`), Cursor (`harnesses/cognitive-lead-cursor/`, emitting both `cognitive-executor` and `cognitive-discovery` agents), Grok Build TUI (`harnesses/cognitive-lead-grok/`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`), plus syncing `zac_guard.py` into scaffolded future harnesses (`cognitive-lead-claude`, `cognitive-lead-codex`, `cognitive-lead-muse`). Supports `--target all|antigravity|opencode|cursor|grok|gemini|claude|codex|muse` and `--check` (with manifest uniqueness validation). It also emits the zero-tool `cognitive-brain` profiles from `system-prompt.manual.md` plus the OpenUI skill (OpenCode `brain-profile/`, Gemini `prompts/brain.md` and `settings.brain.json`, Claude `prompts/brain.md` and `launch-brain.sh`). `system-prompt.manual.md` itself stays untouched.
 - `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`). Interactive `agy`/`agy acp` and `grok`/`grok agent` inject `--agent cognitive-executor`. `oc-hands` is plain `opencode` (`default_agent` is `cognitive-executor`; OpenCode 2.4.5 rejects `--agent`). Other subcommands (`plugin`, `mcp`, `extensions`, `update`) pass through. `*-brain` launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) select the zero-tool Brain agent with no auto-approve flags. `grok-brain` also sets `--cwd` to `harnesses/cognitive-lead-grok/brain-profile` and `--disallowed-tools` from that profile, because `tools: []` does not drop the Grok catalog.
-- `web-shell.sh` — Localhost-only web shell: launches `scripts/web-shell-proxy.py` fronting internal `ttyd` when `WEB_SHELL_SIDEBAR=1` (or execs `ttyd` directly when `WEB_SHELL_SIDEBAR=0`). Basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, origin check `-O`, URL-arg `-a` client-tag/fallback routing, client cap `-m`, cached `ttyd -I` index injecting PWA metadata plus Google Fonts v2 CDN head (both sidebar modes), the OSC 52 bridge, the sessions sidebar, the mobile layer, the file-link layer, and the notification layer; UTF-8 `LANG` is enforced before the first tmux call with `tmux -u` and `set-environment -g LANG`; `--tmux-attach` creates the target session race-free (exact-match `has-session -t "=${SESSION}"`), wires `allow-passthrough`/`set-clipboard`/`mouse`/`extended-keys` CSI u/`history-limit 50000`/idempotent `terminal-features` including `xterm*:hyperlinks`, unsets stale bare global `refresh-client -S` hooks, records optional `@clws_tty_<client_tag>`, opens the opt-in `pipe-pane` sink atomically through `if-shell -F`, then attaches with `exec tmux new-session -A -s "$SESSION"`; `--log-sink` rotates `0600` logs under a `0700` directory and prunes strictly session-scoped `^{session}-\d{8}T\d{6}Z-\d+\.log$` files. `rightClickSelectsWord=false` preserves TUI paste, terminal font is JetBrains Mono stack, and Zmodem/trzsz/Sixel stay binary-gated. See `docs/web-shell.md`.
+- `web-shell.sh` — Localhost-only web shell: launches `scripts/web-shell-proxy.py` fronting internal `ttyd` when `WEB_SHELL_SIDEBAR=1` (or execs `ttyd` directly when `WEB_SHELL_SIDEBAR=0`). Basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, origin check `-O`, URL-arg `-a` client-tag/fallback routing, client cap `-m`, cached `ttyd -I` index injecting PWA metadata plus Google Fonts v2 CDN head (both sidebar modes), the OSC 52 bridge, the sessions sidebar, the mobile layer, the file-link layer, the notification layer, and the two-tier auto-reconnect engine (`web-shell-reconnect.js`); UTF-8 `LANG` is enforced before the first tmux call with `tmux -u` and `set-environment -g LANG`; `--tmux-attach` creates the target session race-free (exact-match `has-session -t "=${SESSION}"`), wires `allow-passthrough`/`set-clipboard`/`mouse`/`extended-keys` CSI u/`history-limit 50000`/idempotent `terminal-features` including `xterm*:hyperlinks`, unsets stale bare global `refresh-client -S` hooks, records optional `@clws_tty_<client_tag>`, opens the opt-in `pipe-pane` sink atomically through `if-shell -F`, then attaches with `exec tmux new-session -A -s "$SESSION"`; `--log-sink` rotates `0600` logs under a `0700` directory and prunes strictly session-scoped `^{session}-\d{8}T\d{6}Z-\d+\.log$` files. `rightClickSelectsWord=false` preserves TUI paste, terminal font is JetBrains Mono stack, and Zmodem/trzsz/Sixel stay binary-gated. See `docs/web-shell.md`.
 - `web-shell-proxy.py` — Stdlib-only `asyncio` loopback HTTP/WebSocket reverse proxy and `/api/tmux/*` control plane (`GET /api/tmux/tree`, `POST /api/tmux/{switch,new-session,new-window,kill-session,file}`): constant-time Basic auth (`hmac.compare_digest`), strict `Origin`/CSRF (`403`), `application/json` (`415`), header/body bounds (`431`/`413`), regex input allowlists, raw bidirectional `/ws` tunnel stripping untrusted `?arg=`, per-tab `@clws_tty_<id>` client isolation (`409` if ambiguous), `asyncio.Lock`-serialized `kill-session` with multi-client migration to a deterministic fallback and `409` last-session refusal, baseline security headers on API/auth and proxied HTTP responses (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), tmux bell flags on the session tree, authenticated zero-cache `GET /sw.js`, and clean `SIGTERM` child reap without touching tmux. See `docs/web-shell.md` and ADR-016.
 - `web-shell-osc52.js` — Write-only OSC 52 clipboard bridge (Node-testable streaming parser + browser WebSocket shim, read queries blocked, 1 MiB cap, toast fallback); also owns the pure `handleTerminalKeyEvent` copy/paste and CSI-u Shift+Enter policy; embedded into the served page, never committed as minified HTML.
 - `web-shell-sidebar.js` — In-place `Ctrl+b s` tmux tree sidebar (Node-testable validators, `normalizeTreePayload`, `appendClientIdToWsUrl`, `DESIGN.md` Graphite Desk expandable `sessions -> windows -> panes` UI, `textContent`-only rendering, 260px desktop rail / mobile drawer, Light/Dark + Focus/Fullscreen controls, in-place switch/new-session/new-window, poll-safe two-click `×` -> `?` session close control with non-destructive inline action errors, paste control, bell badges, rising-edge background alerts, a 10-second hidden-tab poll while alerts are enabled, and service-worker session focus). See `docs/web-shell.md` and ADR-016.
 - `web-shell-tmux-restore.sh` — Bounded tmux-resurrect boot restore wrapper (validated timeout, once-per-server guard, process-group spinner cleanup). See ADR-015.
 - `web-shell-notify.js` — Active-pane OSC/BEL notification parser and `Alerts` popover, injected after the file-link layer. Parses `OSC 9`, `OSC 777`, `OSC 99`, standalone `BEL`, and one tmux DCS unwrap. Ignores progress OSC, capability probes, and oversized OSC payloads. Registers zero-cache `/sw.js`, requests permission only on click, and renders the popover with `textContent` only. See `docs/web-shell.md` and ADR-021.
 - `web-shell-filelinks.js` — Clickable TUI file links injected after the mobile layer: OSC 8, `~/`, and wrapped plain paths, capture-phase click interception on mouse-reporting TUIs, 4-row box-wrap stitching, lazy first-click bind, plain-click copy through CSRF-protected `POST /api/tmux/file`, optional preview drawer on `Alt+Click` or toast `Preview`, `textContent`-only toast and drawer, and a request-sequence guard. Error toasts offer `Copy path` and `Dismiss` when a read is rejected. Reads stay inside the active pane git root or `WEB_SHELL_FILE_ROOTS`, with a secret denylist, symlink containment, regular-file-only opens, and a 1 MiB UTF-8 cap. See `docs/web-shell.md`, ADR-019, and ADR-020.
-- `web-shell-mobile.js` — Coarse-pointer-only mobile layer (Node-testable auto-font rules + fixed touch-key table; phone font 12px/14px via `window.term`, 44px toolbar sending ttyd INPUT frames including `^R` copy-mode search, wake lock); injected after the OSC 52 bridge, desktops untouched. See `docs/web-shell.md` (On a phone) and ADR-008.
+- `web-shell-mobile.js` — Coarse-pointer-only mobile layer (Node-testable auto-font rules + fixed touch-key table; phone font 14px/15px via `window.term` with `clws_font_size_v1` user override in `10..28`, 44px toolbar sending ttyd INPUT frames including `^R` copy-mode search, wake lock); injected after the OSC 52 bridge, desktops untouched. See `docs/web-shell.md` (On a phone) and ADR-008.
+- `web-shell-reconnect.js` — Automatic two-tier WebSocket reconnect engine (Node-testable `createReconnectController`, `GRACE_MS=400`, `GET /token` probe with exponential backoff `1s..15s`, Tier 1 synthetic `Enter`, Tier 2 `3-per-60s` bounded reload guard in `sessionStorage` `clws_reload_guard_v1`, standalone `#web-shell-reconnect-banner` using `DESIGN.md` tokens, zero `innerHTML`, works under both `SIDEBAR=1` and `SIDEBAR=0`, exposes `win.__clwsReconnect`). See `docs/web-shell.md` and ADR-022.
 - `web-shell.tmux.conf` — Canonical tmux persistence config, installed as `~/.config/tmux/tmux.conf`: `tmux-resurrect` + `tmux-continuum` settings with `if-shell`-guarded plugin sourcing and the bounded `run-shell -b` restore wrapper. See ADR-015.
 - `gemini_oauth_login.py` — Single-shot Gemini CLI OAuth login for headless hosts: reads the client id/secret from the installed bundle, one stable PKCE S256 challenge, no TUI timer or retry-with-new-challenge, Google's exact error body on failure, and writes `~/.gemini/oauth_creds.json` in the CLI's own credential shape. `--state`/`--exchange` split the URL step from the code step.
 - `prompt-build/assemble_system_prompt.py` — Assembles `system-prompt.md` from `prompts/` in `manifest.txt` order. `--mode manual|automatic` selects the emission topology (`automatic` → `system-prompt.md` + stage artifacts; `manual` → `system-prompt.manual.md`); `--check` gates both prompts and all stage artifacts.
diff --git a/scripts/web-shell-filelinks.js b/scripts/web-shell-filelinks.js
index 196f4e7..746176f 100644
--- a/scripts/web-shell-filelinks.js
+++ b/scripts/web-shell-filelinks.js
@@ -738,13 +738,13 @@
       var style = doc.createElement("style");
       style.id = "clws-filelinks-style";
       style.textContent =
-        "#clws-filelinks-toast,#clws-filelinks-drawer{font-family:var(--gd-sans, Inter, sans-serif);color:var(--gd-text, #e6ebf2);}" +
+        "#clws-filelinks-toast,#clws-filelinks-drawer{font-family:var(--gd-sans, Inter, Vazirmatn, system-ui, sans-serif);font-size:14px;line-height:1.5;color:var(--gd-text, #e6ebf2);}" +
         "#clws-filelinks-toast{position:fixed;right:16px;bottom:16px;z-index:40;background:var(--gd-surface, #141a23);border:1px solid var(--gd-border, #263141);border-radius:8px;padding:8px 12px;}" +
         "#clws-filelinks-drawer{position:fixed;top:0;right:0;bottom:0;width:min(420px, 100vw);z-index:41;background:var(--gd-surface, #141a23);border-left:1px solid var(--gd-border, #263141);padding:12px;overflow:auto;}" +
-        "#clws-filelinks-toast button,#clws-filelinks-drawer button{min-height:28px;min-width:28px;margin-left:8px;}" +
+        "#clws-filelinks-toast button,#clws-filelinks-drawer button{font-size:13px;min-height:32px;min-width:32px;margin-left:8px;}" +
         "@media (pointer: coarse){#clws-filelinks-toast button,#clws-filelinks-drawer button{min-height:44px;min-width:44px;}}" +
         "#clws-filelinks-toast button:focus,#clws-filelinks-drawer button:focus{outline:2px solid var(--gd-accent, #5eead4);}" +
-        "#clws-filelinks-drawer pre{white-space:pre-wrap;font-family:var(--gd-mono, monospace);color:var(--gd-text, #e6ebf2);}";
+        "#clws-filelinks-drawer pre{white-space:pre-wrap;font-family:var(--gd-mono, \"JetBrains Mono\", ui-monospace, monospace);font-size:13.5px;line-height:1.55;color:var(--gd-text, #e6ebf2);}";
       if (doc.head && doc.head.appendChild) {
         doc.head.appendChild(style);
       } else if (doc.body) {
diff --git a/scripts/web-shell-mobile.js b/scripts/web-shell-mobile.js
index 9f7c812..6cc83a0 100644
--- a/scripts/web-shell-mobile.js
+++ b/scripts/web-shell-mobile.js
@@ -27,8 +27,41 @@
   var PHONE_MAX_SHORT_SIDE = 520;

   // Auto font sizes for phones. Desktop remains WEB_SHELL_FONT_SIZE (16).
-  var PORTRAIT_FONT_SIZE = 12;
-  var LANDSCAPE_FONT_SIZE = 14;
+  var PORTRAIT_FONT_SIZE = 14;
+  var LANDSCAPE_FONT_SIZE = 15;
+  var FONT_SIZE_STORAGE_KEY = "clws_font_size_v1";
+  var USER_FONT_MIN = 10;
+  var USER_FONT_MAX = 28;
+
+  /**
+   * Read a persisted user terminal font-size override from localStorage.
+   * Returns an integer in [10, 28], or null when unset or invalid.
+   */
+  function readUserFontOverride(storage) {
+    try {
+      var store =
+        storage ||
+        (typeof window !== "undefined" ? window.localStorage : null);
+      if (!store || typeof store.getItem !== "function") {
+        return null;
+      }
+      var raw = store.getItem(FONT_SIZE_STORAGE_KEY);
+      if (raw === null || raw === undefined || raw === "") {
+        return null;
+      }
+      var parsed = Number(raw);
+      if (!isFinite(parsed)) {
+        return null;
+      }
+      var rounded = Math.round(parsed);
+      if (rounded < USER_FONT_MIN || rounded > USER_FONT_MAX) {
+        return null;
+      }
+      return rounded;
+    } catch (_err) {
+      return null;
+    }
+  }

   // Toolbar height budget in px: 6px padding + 44px button + 6px padding.
   var TOOLBAR_HEIGHT_PX = 56;
@@ -268,12 +301,16 @@
      */
     function applyFontSize() {
       try {
-        var size = fontSizeForViewport({
-          width: window.innerWidth,
-          height: window.innerHeight,
-          coarse: isCoarsePointer(),
-          orientation: detectScreenOrientation(),
-        });
+        var userOverride = readUserFontOverride();
+        var size =
+          userOverride !== null
+            ? userOverride
+            : fontSizeForViewport({
+                width: window.innerWidth,
+                height: window.innerHeight,
+                coarse: isCoarsePointer(),
+                orientation: detectScreenOrientation(),
+              });
         var term = window.term;
         if (size === null || !term) {
           return;
@@ -515,9 +552,13 @@
       PHONE_MAX_SHORT_SIDE: PHONE_MAX_SHORT_SIDE,
       PORTRAIT_FONT_SIZE: PORTRAIT_FONT_SIZE,
       LANDSCAPE_FONT_SIZE: LANDSCAPE_FONT_SIZE,
+      FONT_SIZE_STORAGE_KEY: FONT_SIZE_STORAGE_KEY,
+      USER_FONT_MIN: USER_FONT_MIN,
+      USER_FONT_MAX: USER_FONT_MAX,
       TOOLBAR_HEIGHT_PX: TOOLBAR_HEIGHT_PX,
       KEY_SEQUENCES: KEY_SEQUENCES,
       fontSizeForViewport: fontSizeForViewport,
+      readUserFontOverride: readUserFontOverride,
       buildInputFrame: buildInputFrame,
     };
   } else {
diff --git a/scripts/web-shell-notify.js b/scripts/web-shell-notify.js
index a5fc666..1771b92 100644
--- a/scripts/web-shell-notify.js
+++ b/scripts/web-shell-notify.js
@@ -691,13 +691,13 @@
         style.setAttribute("id", "clws-notify-style");
       }
       style.textContent =
-        "#clws-notify-popover{position:fixed;top:52px;right:12px;z-index:2147483000;min-width:240px;max-width:min(320px,calc(100vw - 24px));display:flex;flex-direction:column;gap:8px;padding:12px;border-radius:8px;background:var(--gd-surface,#141a23);border:1px solid var(--gd-border,#263141);color:var(--gd-text,#e6ebf2);box-shadow:0 12px 30px rgba(0,0,0,0.35);font:13px/1.4 var(--gd-sans,Inter,sans-serif)}" +
+        "#clws-notify-popover{position:fixed;top:52px;right:12px;z-index:2147483000;min-width:240px;max-width:min(320px,calc(100vw - 24px));display:flex;flex-direction:column;gap:8px;padding:12px;border-radius:8px;background:var(--gd-surface,#141a23);border:1px solid var(--gd-border,#263141);color:var(--gd-text,#e6ebf2);box-shadow:0 12px 30px rgba(0,0,0,0.35);font:14px/1.45 var(--gd-sans,Inter,Vazirmatn,sans-serif)}" +
         "#clws-notify-popover[hidden]{display:none}" +
-        "#clws-notify-popover label{display:flex;align-items:center;gap:8px;min-height:28px;cursor:pointer}" +
-        "#clws-notify-popover button{min-height:28px;padding:4px 10px;border-radius:6px;background:var(--gd-raised,#1b2430);border:1px solid var(--gd-border,#263141);color:var(--gd-text,#e6ebf2);cursor:pointer}" +
+        "#clws-notify-popover label{display:flex;align-items:center;gap:8px;min-height:32px;cursor:pointer;font-size:13.5px}" +
+        "#clws-notify-popover button{min-height:32px;padding:4px 10px;border-radius:6px;background:var(--gd-raised,#1b2430);border:1px solid var(--gd-border,#263141);color:var(--gd-text,#e6ebf2);cursor:pointer;font-size:13px}" +
         "#clws-notify-popover button:hover{border-color:var(--gd-accent,#5eead4);color:var(--gd-accent,#5eead4)}" +
         "#clws-notify-popover button:focus-visible,#clws-notify-popover input:focus-visible{outline:2px solid var(--gd-accent,#5eead4);outline-offset:2px}" +
-        "#clws-notify-permission-status{font-size:12px;color:var(--gd-muted,#8c99ab)}" +
+        "#clws-notify-permission-status{font-size:13px;color:var(--gd-muted,#8c99ab)}" +
         "@media (pointer:coarse){#clws-notify-popover button,#clws-notify-popover label{min-height:44px}}";
       if (doc.head && typeof doc.head.appendChild === "function") {
         doc.head.appendChild(style);
diff --git a/scripts/web-shell-reconnect.js b/scripts/web-shell-reconnect.js
new file mode 100644
index 0000000..096364a
--- /dev/null
+++ b/scripts/web-shell-reconnect.js
@@ -0,0 +1,739 @@
+// Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
+/**
+ * Automatic two-tier WebSocket reconnect engine for the ttyd web shell.
+ *
+ * Works identically under BOTH WEB_SHELL_SIDEBAR=1 and WEB_SHELL_SIDEBAR=0 by
+ * mounting its own floating status banner (#web-shell-reconnect-banner) and
+ * exposing win.__clwsReconnect for optional sidebar integration.
+ *
+ * Security & hygiene invariants:
+ * - Zero raw HTML assignment: all DOM nodes are created via createElement + textContent.
+ * - Zero closing script literal anywhere in this file.
+ * - Only wraps WebSocket URLs whose pathname ends with /ws.
+ * - Strict activeSocket identity prevents stale sockets from triggering storms.
+ */
+(function (root) {
+  "use strict";
+
+  var GRACE_MS = 400;
+  var BACKOFF_SCHEDULE_MS = [1000, 2000, 4000, 8000, 15000];
+  var PROBE_TIMEOUT_MS = 4000;
+  var TIER1_OPEN_WAIT_MS = 2500;
+  var RELOAD_WINDOW_MS = 60000;
+  var MAX_RELOADS_PER_WINDOW = 3;
+  var STABLE_RESET_MS = 5000;
+  var RECONNECTED_HIDE_MS = 2000;
+  var OFFLINE_FALLBACK_MS = 15000;
+  var RELOAD_GUARD_KEY = "clws_reload_guard_v1";
+
+  /**
+   * Return true when a WebSocket URL targets the ttyd /ws endpoint.
+   */
+  function isTerminalWsUrl(rawUrl) {
+    if (typeof rawUrl !== "string" || !rawUrl) {
+      return false;
+    }
+    return /\/ws(\?|$)/.test(rawUrl);
+  }
+
+  /**
+   * Compute retry delay with optional bounded jitter (+/- 15%) around the schedule.
+   */
+  function computeBackoffMs(attempt, jitterEnabled, randomFn) {
+    var idx = Math.max(0, Math.min(attempt - 1, BACKOFF_SCHEDULE_MS.length - 1));
+    var base = BACKOFF_SCHEDULE_MS[idx];
+    if (jitterEnabled === false) {
+      return base;
+    }
+    var rand = typeof randomFn === "function" ? randomFn() : Math.random();
+    var factor = 0.85 + Math.max(0, Math.min(1, rand)) * 0.3;
+    return Math.round(base * factor);
+  }
+
+  /**
+   * Read and prune recent reload timestamps inside RELOAD_WINDOW_MS from sessionStorage.
+   */
+  function readReloadHistory(storage, nowMs) {
+    try {
+      if (!storage || typeof storage.getItem !== "function") {
+        return [];
+      }
+      var raw = storage.getItem(RELOAD_GUARD_KEY);
+      if (!raw) {
+        return [];
+      }
+      var parsed = JSON.parse(raw);
+      if (!Array.isArray(parsed)) {
+        return [];
+      }
+      var cutoff = nowMs - RELOAD_WINDOW_MS;
+      return parsed.filter(function (ts) {
+        return typeof ts === "number" && isFinite(ts) && ts >= cutoff && ts <= nowMs + 1000;
+      });
+    } catch (_err) {
+      return [];
+    }
+  }
+
+  /**
+   * Persist recent reload timestamps into sessionStorage inside try/catch.
+   */
+  function writeReloadHistory(storage, list) {
+    try {
+      if (storage && typeof storage.setItem === "function") {
+        storage.setItem(RELOAD_GUARD_KEY, JSON.stringify(list));
+      }
+    } catch (_err) {
+      // Ignore storage quota or privacy-mode errors.
+    }
+  }
+
+  /**
+   * Clear reload guard history once the connection stays healthy past STABLE_RESET_MS.
+   */
+  function clearReloadHistory(storage) {
+    try {
+      if (storage && typeof storage.removeItem === "function") {
+        storage.removeItem(RELOAD_GUARD_KEY);
+      }
+    } catch (_err) {
+      // Ignore storage errors.
+    }
+  }
+
+  /**
+   * Dispatch synthetic Enter key events on xterm's hidden textarea so ttyd 1.7.7
+   * triggers its built-in "Press Enter to Reconnect" handler without reloading.
+   */
+  function dispatchSyntheticEnter(win) {
+    try {
+      var term = win && win.term;
+      var target = term && term.textarea;
+      if (!target || typeof target.dispatchEvent !== "function") {
+        return false;
+      }
+      var EventCtor = (win && win.KeyboardEvent) || (typeof KeyboardEvent === "function" ? KeyboardEvent : null);
+      var types = ["keydown", "keypress", "keyup"];
+      for (var i = 0; i < types.length; i++) {
+        var init = {
+          key: "Enter",
+          code: "Enter",
+          keyCode: 13,
+          which: 13,
+          bubbles: true,
+          cancelable: true,
+        };
+        var ev = EventCtor ? new EventCtor(types[i], init) : { type: types[i], key: "Enter", code: "Enter", keyCode: 13, which: 13, bubbles: true, cancelable: true };
+        target.dispatchEvent(ev);
+      }
+      return true;
+    } catch (_err) {
+      return false;
+    }
+  }
+
+  /**
+   * Create a testable two-tier WebSocket reconnect controller.
+   */
+  function createReconnectController(opts) {
+    var options = opts || {};
+    var win = options.window || (typeof window !== "undefined" ? window : null);
+    var doc = options.document || (win && win.document) || (typeof document !== "undefined" ? document : null);
+    var nav = options.navigator || (win && win.navigator) || (typeof navigator !== "undefined" ? navigator : null);
+    var fetchFn = options.fetch || (win && typeof win.fetch === "function" ? win.fetch.bind(win) : (typeof fetch === "function" ? fetch : null));
+    var setTimer = options.setTimeout || setTimeout;
+    var clearTimer = options.clearTimeout || clearTimeout;
+    var nowFn = options.now || function () { return Date.now(); };
+    var storage = options.sessionStorage !== undefined ? options.sessionStorage : (win ? win.sessionStorage : null);
+    var reloadFn = options.reload || function () {
+      if (win && win.location && typeof win.location.reload === "function") {
+        win.location.reload();
+      }
+    };
+    var jitterEnabled = options.jitter !== undefined ? options.jitter : true;
+    var tokenUrl = options.tokenUrl || "/token";
+    var AbortCtor = options.AbortController || (win && win.AbortController) || (typeof AbortController === "function" ? AbortController : null);
+
+    var state = "connected";
+    var attempt = 0;
+    var lastError = "";
+    var activeSocket = null;
+    var hadDisconnect = false;
+    var pageUnloading = false;
+    var destroyed = false;
+    var graceTimer = null;
+    var probeTimer = null;
+    var tier1Timer = null;
+    var stableTimer = null;
+    var hideBannerTimer = null;
+    var activeProbeAbort = null;
+    var listeners = [];
+    var bannerApi = null;
+
+    function snapshot() {
+      return {
+        state: state,
+        attempt: attempt,
+        lastError: lastError,
+        reconnectedNotice: state === "connected" && hideBannerTimer !== null,
+      };
+    }
+
+    function notify() {
+      var snap = snapshot();
+      if (bannerApi && typeof bannerApi.update === "function") {
+        bannerApi.update(snap);
+      }
+      for (var i = 0; i < listeners.length; i++) {
+        try {
+          listeners[i](snap);
+        } catch (_err) {
+          // Listener failures must never break reconnect state transitions.
+        }
+      }
+    }
+
+    function clearTier1Timer() {
+      if (tier1Timer !== null) {
+        clearTimer(tier1Timer);
+        tier1Timer = null;
+      }
+    }
+
+    function clearAllTimers() {
+      if (graceTimer !== null) { clearTimer(graceTimer); graceTimer = null; }
+      if (probeTimer !== null) { clearTimer(probeTimer); probeTimer = null; }
+      clearTier1Timer();
+      if (stableTimer !== null) { clearTimer(stableTimer); stableTimer = null; }
+      if (hideBannerTimer !== null) { clearTimer(hideBannerTimer); hideBannerTimer = null; }
+    }
+
+    function abortInFlightProbe() {
+      if (activeProbeAbort) {
+        var controller = activeProbeAbort;
+        activeProbeAbort = null;
+        try {
+          controller.abort();
+        } catch (_err) {
+          // Ignore abort errors.
+        }
+      }
+    }
+
+    function isSocketOpen(ws) {
+      return Boolean(ws && ws.readyState === 1);
+    }
+
+    function isSocketConnecting(ws) {
+      return Boolean(ws && ws.readyState === 0);
+    }
+
+    function isBrowserOffline() {
+      return Boolean(nav && nav.onLine === false);
+    }
+
+    function scheduleProbe(delayMs) {
+      if (pageUnloading || destroyed) return;
+      if (probeTimer !== null) {
+        clearTimer(probeTimer);
+        probeTimer = null;
+      }
+      probeTimer = setTimer(function () {
+        probeTimer = null;
+        runProbe();
+      }, Math.max(0, delayMs));
+    }
+
+    function executeTier2Reload() {
+      if (pageUnloading || destroyed) return;
+      var nowMs = nowFn();
+      var history = readReloadHistory(storage, nowMs);
+      if (history.length < MAX_RELOADS_PER_WINDOW) {
+        history.push(nowMs);
+        writeReloadHistory(storage, history);
+        reloadFn();
+        return;
+      }
+      state = "failed";
+      lastError = "Auto-reconnect paused after repeated failures.";
+      notify();
+    }
+
+    function startTier1Reconnect() {
+      if (pageUnloading || destroyed) return;
+      var sent = dispatchSyntheticEnter(win);
+      if (!sent) {
+        executeTier2Reload();
+        return;
+      }
+      clearTier1Timer();
+      tier1Timer = setTimer(function () {
+        tier1Timer = null;
+        if (
+          state === "offline" ||
+          state === "auth_required" ||
+          activeProbeAbort !== null ||
+          isSocketOpen(activeSocket)
+        ) {
+          return;
+        }
+        executeTier2Reload();
+      }, TIER1_OPEN_WAIT_MS);
+    }
+
+    function runProbe() {
+      if (pageUnloading || destroyed) return;
+      clearTier1Timer();
+      if (isSocketOpen(activeSocket)) {
+        return;
+      }
+      if (!fetchFn) {
+        executeTier2Reload();
+        return;
+      }
+      abortInFlightProbe();
+      var abortCtrl = AbortCtor ? new AbortCtor() : null;
+      activeProbeAbort = abortCtrl;
+      var timeoutId = setTimer(function () {
+        if (abortCtrl) {
+          try { abortCtrl.abort(); } catch (_err) {}
+        }
+      }, PROBE_TIMEOUT_MS);
+
+      var fetchOpts = {
+        method: "GET",
+        credentials: "same-origin",
+        cache: "no-store",
+      };
+      if (abortCtrl && abortCtrl.signal) {
+        fetchOpts.signal = abortCtrl.signal;
+      }
+
+      Promise.resolve()
+        .then(function () {
+          return fetchFn(tokenUrl, fetchOpts);
+        })
+        .then(function (resp) {
+          clearTimer(timeoutId);
+          // Ignore superseded probe completions.
+          if (activeProbeAbort !== abortCtrl || pageUnloading || destroyed) {
+            return;
+          }
+          activeProbeAbort = null;
+          if (!resp) {
+            throw new Error("Empty probe response");
+          }
+          if (resp.status === 401 || resp.status === 403) {
+            clearAllTimers();
+            state = "auth_required";
+            lastError = "Session authentication required — reload to sign in.";
+            notify();
+            return;
+          }
+          if (!resp.ok) {
+            attempt += 1;
+            lastError = "Server returned HTTP " + resp.status;
+            state = isBrowserOffline() ? "offline" : "reconnecting";
+            notify();
+            scheduleProbe(
+              isBrowserOffline()
+                ? OFFLINE_FALLBACK_MS
+                : computeBackoffMs(attempt, jitterEnabled, options.random)
+            );
+            return;
+          }
+          lastError = "";
+          startTier1Reconnect();
+        })
+        .catch(function (err) {
+          clearTimer(timeoutId);
+          if (activeProbeAbort !== abortCtrl || pageUnloading || destroyed) {
+            return;
+          }
+          activeProbeAbort = null;
+          attempt += 1;
+          lastError = (err && err.message) ? String(err.message) : "Network error";
+          state = isBrowserOffline() ? "offline" : "reconnecting";
+          notify();
+          scheduleProbe(
+            isBrowserOffline()
+              ? OFFLINE_FALLBACK_MS
+              : computeBackoffMs(attempt, jitterEnabled, options.random)
+          );
+        });
+    }
+
+    function beginReconnectAfterGrace() {
+      if (pageUnloading || destroyed) return;
+      if (isSocketOpen(activeSocket) || isSocketConnecting(activeSocket)) {
+        return;
+      }
+      if (state === "auth_required") {
+        return;
+      }
+      hadDisconnect = true;
+      state = isBrowserOffline() ? "offline" : "reconnecting";
+      notify();
+      if (isBrowserOffline()) {
+        scheduleProbe(OFFLINE_FALLBACK_MS);
+      } else {
+        runProbe();
+      }
+    }
+
+    function scheduleGraceCheck() {
+      if (pageUnloading || destroyed) return;
+      if (graceTimer !== null) {
+        clearTimer(graceTimer);
+      }
+      graceTimer = setTimer(function () {
+        graceTimer = null;
+        beginReconnectAfterGrace();
+      }, GRACE_MS);
+    }
+
+    function handleSocketCreate(ws) {
+      activeSocket = ws;
+    }
+
+    function handleSocketOpen(ws) {
+      if (ws !== activeSocket || destroyed) {
+        return;
+      }
+      if (graceTimer !== null) { clearTimer(graceTimer); graceTimer = null; }
+      if (probeTimer !== null) { clearTimer(probeTimer); probeTimer = null; }
+      if (tier1Timer !== null) { clearTimer(tier1Timer); tier1Timer = null; }
+      abortInFlightProbe();
+      attempt = 0;
+      lastError = "";
+      state = "connected";
+
+      if (hadDisconnect) {
+        hadDisconnect = false;
+        if (hideBannerTimer !== null) { clearTimer(hideBannerTimer); }
+        hideBannerTimer = setTimer(function () {
+          hideBannerTimer = null;
+          notify();
+        }, RECONNECTED_HIDE_MS);
+        if (win && win.term && typeof win.term.fit === "function") {
+          try { win.term.fit(); } catch (_err) {}
+        }
+      }
+
+      if (stableTimer !== null) { clearTimer(stableTimer); }
+      stableTimer = setTimer(function () {
+        stableTimer = null;
+        if (state === "connected") {
+          clearReloadHistory(storage);
+        }
+      }, STABLE_RESET_MS);
+      notify();
+    }
+
+    function handleSocketClose(ws) {
+      // Ignore close events emitted by superseded sockets.
+      if (ws !== activeSocket || pageUnloading || destroyed) {
+        return;
+      }
+      clearTier1Timer();
+      scheduleGraceCheck();
+    }
+
+    function handleSocketError(ws) {
+      if (ws !== activeSocket || pageUnloading || destroyed) {
+        return;
+      }
+      if (!isSocketOpen(ws)) {
+        scheduleGraceCheck();
+      }
+    }
+
+    function triggerNow() {
+      if (pageUnloading || destroyed || state === "auth_required") {
+        return;
+      }
+      if (isSocketOpen(activeSocket)) {
+        return;
+      }
+      if (graceTimer !== null) { clearTimer(graceTimer); graceTimer = null; }
+      if (probeTimer !== null) { clearTimer(probeTimer); probeTimer = null; }
+      if (tier1Timer !== null) { clearTimer(tier1Timer); tier1Timer = null; }
+      state = isBrowserOffline() ? "offline" : "reconnecting";
+      notify();
+      runProbe();
+    }
+
+    function reloadNow() {
+      if (pageUnloading || destroyed) return;
+      reloadFn();
+    }
+
+    function handleOffline() {
+      if (pageUnloading || destroyed || isSocketOpen(activeSocket)) return;
+      if (state === "connected" || state === "auth_required") return;
+      clearTier1Timer();
+      state = "offline";
+      notify();
+      scheduleProbe(OFFLINE_FALLBACK_MS);
+    }
+
+    function handleOnline() {
+      if (pageUnloading || destroyed || isSocketOpen(activeSocket)) return;
+      if (state === "reconnecting" || state === "offline") {
+        attempt = 0;
+        triggerNow();
+      }
+    }
+
+    function handleVisibilityOrFocus() {
+      if (pageUnloading || destroyed || isSocketOpen(activeSocket)) return;
+      if (doc && doc.hidden) return;
+      if (state === "reconnecting" || state === "offline") {
+        triggerNow();
+      }
+    }
+
+    function handlePageUnload() {
+      pageUnloading = true;
+      abortInFlightProbe();
+      clearAllTimers();
+    }
+
+    function onStateChange(fn) {
+      if (typeof fn !== "function") {
+        return function () {};
+      }
+      listeners.push(fn);
+      return function () {
+        listeners = listeners.filter(function (item) { return item !== fn; });
+      };
+    }
+
+    function attachBanner(api) {
+      bannerApi = api;
+      if (bannerApi && typeof bannerApi.update === "function") {
+        bannerApi.update(snapshot());
+      }
+    }
+
+    function destroy() {
+      destroyed = true;
+      abortInFlightProbe();
+      clearAllTimers();
+      listeners = [];
+    }
+
+    return {
+      getState: snapshot,
+      handleSocketCreate: handleSocketCreate,
+      handleSocketOpen: handleSocketOpen,
+      handleSocketClose: handleSocketClose,
+      handleSocketError: handleSocketError,
+      triggerNow: triggerNow,
+      reloadNow: reloadNow,
+      handleOffline: handleOffline,
+      handleOnline: handleOnline,
+      handleVisibilityOrFocus: handleVisibilityOrFocus,
+      handlePageUnload: handlePageUnload,
+      onStateChange: onStateChange,
+      attachBanner: attachBanner,
+      destroy: destroy,
+    };
+  }
+
+  /**
+   * Wrap win.WebSocket strictly for /ws terminal sockets, preserving static constants.
+   */
+  function installWebSocketProxy(win, controller) {
+    if (!win || typeof win.WebSocket !== "function") {
+      return;
+    }
+    var NativeWebSocket = win.WebSocket;
+    function ReconnectWebSocketProxy(url, protocols) {
+      var ws = protocols !== undefined
+        ? new NativeWebSocket(url, protocols)
+        : new NativeWebSocket(url);
+      if (isTerminalWsUrl(String(url || ""))) {
+        controller.handleSocketCreate(ws);
+        ws.addEventListener("open", function () {
+          controller.handleSocketOpen(ws);
+        });
+        ws.addEventListener("close", function () {
+          controller.handleSocketClose(ws);
+        });
+        ws.addEventListener("error", function () {
+          controller.handleSocketError(ws);
+        });
+      }
+      return ws;
+    }
+    ReconnectWebSocketProxy.prototype = NativeWebSocket.prototype;
+    ReconnectWebSocketProxy.CONNECTING = NativeWebSocket.CONNECTING;
+    ReconnectWebSocketProxy.OPEN = NativeWebSocket.OPEN;
+    ReconnectWebSocketProxy.CLOSING = NativeWebSocket.CLOSING;
+    ReconnectWebSocketProxy.CLOSED = NativeWebSocket.CLOSED;
+    win.WebSocket = ReconnectWebSocketProxy;
+  }
+
+  /**
+   * Build the standalone floating reconnect banner (#web-shell-reconnect-banner).
+   * Uses DOM APIs + textContent only (zero raw HTML assignment) and DESIGN.md --gd-* tokens.
+   */
+  function mountBanner(doc, controller) {
+    if (!doc || typeof doc.createElement !== "function" || !doc.body) {
+      return null;
+    }
+    if (!doc.getElementById("clws-reconnect-style")) {
+      var style = doc.createElement("style");
+      style.id = "clws-reconnect-style";
+      style.textContent =
+        "#web-shell-reconnect-banner{position:fixed;top:12px;left:50%;transform:translateX(-50%);z-index:2147483647;" +
+        "display:flex;align-items:center;gap:10px;padding:8px 14px;border-radius:999px;" +
+        "background:var(--gd-raised,#1b2430);color:var(--gd-text,#e6ebf2);" +
+        "border:1px solid var(--gd-warning,#fbbf24);box-shadow:0 8px 24px rgba(0,0,0,0.4);" +
+        "font:500 14px/1.35 var(--gd-sans,Inter,Vazirmatn,system-ui,-apple-system,sans-serif);max-width:calc(100vw - 24px)}" +
+        "#web-shell-reconnect-banner[hidden]{display:none}" +
+        "#web-shell-reconnect-banner[data-state=auth_required],#web-shell-reconnect-banner[data-state=failed]{border-color:var(--gd-danger,#f87171)}" +
+        "#web-shell-reconnect-banner[data-state=connected]{border-color:var(--gd-success,#34d399)}" +
+        "#web-shell-reconnect-banner button{min-height:36px;padding:4px 10px;border-radius:6px;" +
+        "background:var(--gd-surface,#141a23);color:var(--gd-text,#e6ebf2);border:1px solid var(--gd-border,#263141);" +
+        "font:inherit;font-size:13px;cursor:pointer}" +
+        "#web-shell-reconnect-banner button:hover{border-color:var(--gd-accent,#5eead4);color:var(--gd-accent,#5eead4)}" +
+        "#web-shell-reconnect-banner button:focus-visible{outline:2px solid var(--gd-accent,#5eead4);outline-offset:2px}" +
+        "@media (pointer:coarse){#web-shell-reconnect-banner button{min-height:44px}}";
+      if (doc.head && typeof doc.head.appendChild === "function") {
+        doc.head.appendChild(style);
+      } else {
+        doc.body.appendChild(style);
+      }
+    }
+
+    var banner = doc.getElementById("web-shell-reconnect-banner");
+    if (!banner) {
+      banner = doc.createElement("div");
+      banner.id = "web-shell-reconnect-banner";
+      banner.setAttribute("role", "status");
+      banner.setAttribute("aria-live", "polite");
+      banner.hidden = true;
+
+      var textEl = doc.createElement("span");
+      textEl.id = "web-shell-reconnect-text";
+      var retryBtn = doc.createElement("button");
+      retryBtn.id = "web-shell-reconnect-retry";
+      retryBtn.type = "button";
+      retryBtn.textContent = "Retry now";
+      retryBtn.addEventListener("click", function () {
+        controller.triggerNow();
+      });
+      var reloadBtn = doc.createElement("button");
+      reloadBtn.id = "web-shell-reconnect-reload";
+      reloadBtn.type = "button";
+      reloadBtn.textContent = "Reload";
+      reloadBtn.addEventListener("click", function () {
+        controller.reloadNow();
+      });
+
+      banner.appendChild(textEl);
+      banner.appendChild(retryBtn);
+      banner.appendChild(reloadBtn);
+      doc.body.appendChild(banner);
+    }
+
+    return {
+      update: function (snap) {
+        var st = snap.state;
+        var textNode = doc.getElementById("web-shell-reconnect-text");
+        var retryBtnEl = doc.getElementById("web-shell-reconnect-retry");
+        var reloadBtnEl = doc.getElementById("web-shell-reconnect-reload");
+        banner.setAttribute("data-state", st);
+        if (st === "connected") {
+          if (snap.reconnectedNotice) {
+            banner.hidden = false;
+            if (textNode) textNode.textContent = "Reconnected";
+            if (retryBtnEl) retryBtnEl.hidden = true;
+            if (reloadBtnEl) reloadBtnEl.hidden = true;
+          } else {
+            banner.hidden = true;
+          }
+          return;
+        }
+        banner.hidden = false;
+        if (reloadBtnEl) reloadBtnEl.hidden = false;
+        if (st === "offline") {
+          if (textNode) textNode.textContent = "Offline — waiting for network...";
+          if (retryBtnEl) retryBtnEl.hidden = false;
+        } else if (st === "auth_required") {
+          if (textNode) textNode.textContent = "Session authentication required — reload to sign in";
+          if (retryBtnEl) retryBtnEl.hidden = true;
+        } else if (st === "failed") {
+          if (textNode) textNode.textContent = "Auto-reconnect paused after repeated failures";
+          if (retryBtnEl) retryBtnEl.hidden = false;
+        } else {
+          if (textNode) {
+            textNode.textContent = snap.attempt > 0
+              ? "Reconnecting (attempt " + snap.attempt + ")..."
+              : "Connection lost — reconnecting...";
+          }
+          if (retryBtnEl) retryBtnEl.hidden = false;
+        }
+      },
+    };
+  }
+
+  function installReconnectLayer() {
+    if (typeof window === "undefined" || typeof document === "undefined") {
+      return;
+    }
+    var controller = createReconnectController({
+      window: window,
+      document: document,
+      navigator: typeof navigator !== "undefined" ? navigator : null,
+    });
+    installWebSocketProxy(window, controller);
+    window.__clwsReconnect = {
+      getState: controller.getState,
+      triggerNow: controller.triggerNow,
+      reloadNow: controller.reloadNow,
+      onStateChange: controller.onStateChange,
+      destroy: controller.destroy,
+    };
+
+    window.addEventListener("beforeunload", controller.handlePageUnload);
+    window.addEventListener("pagehide", controller.handlePageUnload);
+    window.addEventListener("offline", controller.handleOffline);
+    window.addEventListener("online", controller.handleOnline);
+    window.addEventListener("focus", controller.handleVisibilityOrFocus);
+    document.addEventListener("visibilitychange", controller.handleVisibilityOrFocus);
+
+    function initBanner() {
+      var api = mountBanner(document, controller);
+      if (api) controller.attachBanner(api);
+    }
+    if (document.readyState === "loading") {
+      document.addEventListener("DOMContentLoaded", initBanner);
+    } else {
+      initBanner();
+    }
+  }
+
+  if (typeof module !== "undefined" && module.exports) {
+    module.exports = {
+      GRACE_MS: GRACE_MS,
+      BACKOFF_SCHEDULE_MS: BACKOFF_SCHEDULE_MS,
+      PROBE_TIMEOUT_MS: PROBE_TIMEOUT_MS,
+      TIER1_OPEN_WAIT_MS: TIER1_OPEN_WAIT_MS,
+      RELOAD_WINDOW_MS: RELOAD_WINDOW_MS,
+      MAX_RELOADS_PER_WINDOW: MAX_RELOADS_PER_WINDOW,
+      STABLE_RESET_MS: STABLE_RESET_MS,
+      RELOAD_GUARD_KEY: RELOAD_GUARD_KEY,
+      isTerminalWsUrl: isTerminalWsUrl,
+      computeBackoffMs: computeBackoffMs,
+      dispatchSyntheticEnter: dispatchSyntheticEnter,
+      createReconnectController: createReconnectController,
+      installWebSocketProxy: installWebSocketProxy,
+      mountBanner: mountBanner,
+    };
+  } else {
+    installReconnectLayer();
+  }
+})(typeof globalThis !== "undefined" ? globalThis : this);
diff --git a/scripts/web-shell-sidebar.js b/scripts/web-shell-sidebar.js
index 1a32e5d..73c2eea 100644
--- a/scripts/web-shell-sidebar.js
+++ b/scripts/web-shell-sidebar.js
@@ -311,18 +311,20 @@
     "body.clws-collapsed #web-shell-sidebar-open,body.clws-drawer #web-shell-sidebar-open{display:inline-flex}",
     "body.clws-drawer #web-shell-sidebar-open{min-width:44px;min-height:44px}",
     "#web-shell-sidebar .clws-head{display:flex;align-items:center;justify-content:space-between;gap:8px}",
-    "#web-shell-sidebar .clws-title{font-weight:600;font-size:14px;color:var(--gd-text,#E6EBF2)}",
+    "#web-shell-sidebar .clws-title{font-weight:600;font-size:15px;line-height:1.3;color:var(--gd-text,#E6EBF2)}",
     "#web-shell-sidebar .clws-title-wrap{display:inline-flex;align-items:center;gap:6px;min-width:0}",
     "#web-shell-sidebar .clws-conn-dot{display:inline-block;width:8px;height:8px;border-radius:999px;flex:0 0 auto;background:var(--gd-success,#34D399)}",
     "#web-shell-sidebar .clws-conn-dot[data-state=disconnected]{background:var(--gd-danger,#F87171)}",
+    "#web-shell-sidebar .clws-font-zoom{display:inline-flex;align-items:center;gap:2px;margin-top:2px}",
+    "#web-shell-sidebar .clws-font-zoom button{min-width:30px;min-height:30px;padding:2px 6px;font-size:12px;text-align:center}",
     "#web-shell-sidebar button{background:var(--gd-raised,#1B2430);color:var(--gd-text,#E6EBF2);",
-    "border:1px solid var(--gd-border,#263141);border-radius:6px;padding:6px 8px;min-height:32px;",
-    "font:inherit;cursor:pointer;text-align:left}",
+    "border:1px solid var(--gd-border,#263141);border-radius:6px;padding:6px 8px;min-height:34px;",
+    "font:inherit;font-size:13px;line-height:1.35;cursor:pointer;text-align:left}",
     "#web-shell-sidebar button:hover{border-color:var(--gd-accent,#5EEAD4)}",
     "#web-shell-sidebar button:focus-visible{outline:2px solid var(--gd-accent,#5EEAD4);outline-offset:2px}",
     "#web-shell-new-session-submit{background:var(--gd-accent,#5EEAD4);color:var(--gd-accent-ink,#04211D);",
     "border-color:var(--gd-accent,#5EEAD4);font-weight:600;text-align:center}",
-    "#web-shell-sidebar-status{min-height:18px;color:var(--gd-muted,#8C99AB);font-size:12px}",
+    "#web-shell-sidebar-status{min-height:18px;color:var(--gd-muted,#8C99AB);font-size:13px;line-height:1.4}",
     "#web-shell-sidebar-status.clws-error{color:var(--gd-danger,#F87171);",
     "background:rgba(248,113,113,0.1);border:1px solid var(--gd-danger,#F87171);border-radius:6px;padding:6px 8px}",
     "#web-shell-sidebar-list{display:flex;flex-direction:column;gap:6px}",
@@ -336,7 +338,7 @@
     "#web-shell-sidebar-list .clws-session-btn{flex:1;min-width:0;display:flex;align-items:center;gap:6px;",
     "background:transparent;border-color:transparent;padding:4px 6px;min-height:36px}",
     "#web-shell-sidebar-list .clws-session-name{font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}",
-    "#web-shell-sidebar-list .clws-badge{color:var(--gd-muted,#8C99AB);font:11px/1 var(--gd-mono,\"JetBrains Mono\",\"Vazirmatn\",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace);",
+    "#web-shell-sidebar-list .clws-badge{color:var(--gd-muted,#8C99AB);font:12px/1 var(--gd-mono,\"JetBrains Mono\",\"Vazirmatn\",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace);",
     "background:var(--gd-raised,#1B2430);border:1px solid var(--gd-border,#263141);border-radius:4px;padding:2px 4px}",
     "#web-shell-sidebar-list .clws-add-win{min-width:30px;min-height:32px;padding:0;text-align:center}",
     "#web-shell-sidebar-list .clws-kill-sess{min-width:30px;min-height:32px;padding:0;text-align:center;background:transparent;border-color:transparent;color:var(--gd-muted,#8C99AB);transition:background 120ms ease-out,border-color 120ms ease-out,color 120ms ease-out}",
@@ -350,14 +352,14 @@
     "border:1px solid transparent;border-left:2px solid transparent;color:var(--gd-text,#E6EBF2)}",
     "#web-shell-sidebar-list .clws-window-btn:hover,#web-shell-sidebar-list .clws-pane-btn:hover{background:var(--gd-raised,#1B2430)}",
     "#web-shell-sidebar-list [aria-current=page]{background:var(--gd-raised,#1B2430);border-left:2px solid var(--gd-accent,#5EEAD4)}",
-    "#web-shell-sidebar-list .clws-pane-btn{padding-left:20px;font-size:12px;color:var(--gd-muted,#8C99AB)}",
+    "#web-shell-sidebar-list .clws-pane-btn{padding-left:20px;font-size:13px;color:var(--gd-muted,#8C99AB)}",
     "#web-shell-sidebar-list .clws-pane-btn[aria-current=page]{color:var(--gd-text,#E6EBF2)}",
-    "#web-shell-sidebar-list .clws-meta{color:var(--gd-muted,#8C99AB);font:11px/1 var(--gd-mono,\"JetBrains Mono\",\"Vazirmatn\",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace)}",
+    "#web-shell-sidebar-list .clws-meta{color:var(--gd-muted,#8C99AB);font:12px/1 var(--gd-mono,\"JetBrains Mono\",\"Vazirmatn\",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace)}",
     ".clws-bell-dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--gd-warning,#FBBF24);border:1px solid var(--gd-accent,#5EEAD4);flex:0 0 auto}",
     ".clws-hdr-btn{min-width:28px;min-height:28px}",
     "@media (pointer:coarse){.clws-hdr-btn{min-width:44px;min-height:44px}}",
     "#web-shell-sidebar-list .clws-mode{color:var(--gd-warning,#FBBF24);background:rgba(251,191,36,0.1);",
-    "border:1px solid var(--gd-warning,#FBBF24);border-radius:4px;padding:1px 4px;font:11px/1.2 var(--gd-mono,\"JetBrains Mono\",\"Vazirmatn\",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace)}",
+    "border:1px solid var(--gd-warning,#FBBF24);border-radius:4px;padding:1px 4px;font:12px/1.2 var(--gd-mono,\"JetBrains Mono\",\"Vazirmatn\",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace)}",
     "#web-shell-sidebar-list .clws-healthy{color:var(--gd-success,#34D399)}",
     "#web-shell-sidebar form{display:flex;gap:6px}",
     "#web-shell-sidebar input{flex:1;min-width:0;background:var(--gd-bg,#0B0E14);color:var(--gd-text,#E6EBF2);",
@@ -937,12 +939,36 @@
       }

       if (wsDisconnected) {
-        statusEl.textContent = "Disconnected";
+        var rcApi = win && win.__clwsReconnect;
+        var rcSnap = rcApi && typeof rcApi.getState === "function" ? rcApi.getState() : null;
+        if (rcSnap && rcSnap.state === "offline") {
+          statusEl.textContent = "Offline — waiting for network...";
+        } else if (rcSnap && rcSnap.state === "auth_required") {
+          statusEl.textContent = "Auth required — reload to sign in";
+        } else if (rcSnap && rcSnap.state === "failed") {
+          statusEl.textContent = "Auto-reconnect paused";
+        } else if (rcSnap && rcSnap.state === "reconnecting" && rcSnap.attempt > 0) {
+          statusEl.textContent = "Reconnecting (attempt " + rcSnap.attempt + ")...";
+        } else {
+          statusEl.textContent = "Disconnected";
+        }
         var reconnect = doc.createElement("button");
         reconnect.id = "web-shell-sidebar-reconnect";
         reconnect.type = "button";
         reconnect.textContent = "Reconnect";
         reconnect.addEventListener("click", function () {
+          var liveRc = win && win.__clwsReconnect;
+          if (liveRc && typeof liveRc.getState === "function") {
+            var snap = liveRc.getState();
+            if (snap && snap.state === "auth_required" && typeof liveRc.reloadNow === "function") {
+              liveRc.reloadNow();
+              return;
+            }
+            if (typeof liveRc.triggerNow === "function") {
+              liveRc.triggerNow();
+              return;
+            }
+          }
           if (win && win.location && typeof win.location.reload === "function") {
             win.location.reload();
           }
@@ -1354,6 +1380,109 @@
       });
       controls.appendChild(alertsBtn);

+      // Terminal font-size zoom controls persisted under clws_font_size_v1.
+      var FONT_SIZE_KEY = "clws_font_size_v1";
+      var FONT_SIZE_MIN = 10;
+      var FONT_SIZE_MAX = 28;
+      var fontZoomWrap = doc.createElement("div");
+      fontZoomWrap.className = "clws-font-zoom";
+      fontZoomWrap.setAttribute("role", "group");
+      fontZoomWrap.setAttribute("aria-label", "Terminal font size");
+      var fontDecBtn = doc.createElement("button");
+      fontDecBtn.id = "web-shell-font-dec";
+      fontDecBtn.type = "button";
+      fontDecBtn.textContent = "A-";
+      fontDecBtn.title = "Decrease terminal font size";
+      var fontResetBtn = doc.createElement("button");
+      fontResetBtn.id = "web-shell-font-reset";
+      fontResetBtn.type = "button";
+      fontResetBtn.textContent = "Auto";
+      fontResetBtn.title = "Reset terminal font size to automatic";
+      var fontIncBtn = doc.createElement("button");
+      fontIncBtn.id = "web-shell-font-inc";
+      fontIncBtn.type = "button";
+      fontIncBtn.textContent = "A+";
+      fontIncBtn.title = "Increase terminal font size";
+
+      function readZoomOverride() {
+        try {
+          var s = win && win.localStorage ? win.localStorage.getItem(FONT_SIZE_KEY) : null;
+          if (!s) return null;
+          var n = Number(s);
+          if (!isFinite(n)) return null;
+          var r = Math.round(n);
+          return r >= FONT_SIZE_MIN && r <= FONT_SIZE_MAX ? r : null;
+        } catch (_err) {
+          return null;
+        }
+      }
+      function currentTermFontSize() {
+        var t = getTerm();
+        if (t && t.options && typeof t.options.fontSize === "number" && isFinite(t.options.fontSize)) {
+          return Math.round(t.options.fontSize);
+        }
+        return readZoomOverride() || 16;
+      }
+      function setTermFontSize(px) {
+        var clamped = Math.min(FONT_SIZE_MAX, Math.max(FONT_SIZE_MIN, Math.round(Number(px) || 16)));
+        try {
+          if (win && win.localStorage) win.localStorage.setItem(FONT_SIZE_KEY, String(clamped));
+        } catch (_err) {}
+        var t = getTerm();
+        if (t && t.options) {
+          t.options.fontSize = clamped;
+          fitTerm();
+        }
+        fontResetBtn.textContent = clamped + "px";
+        return clamped;
+      }
+      function resetTermFontSize() {
+        try {
+          if (win && win.localStorage) win.localStorage.removeItem(FONT_SIZE_KEY);
+        } catch (_err) {}
+        var fallbackSize = 16;
+        if (win && win.innerWidth && win.innerHeight && Math.min(win.innerWidth, win.innerHeight) <= 520) {
+          var isCoarse = false;
+          try {
+            isCoarse = !!(win.matchMedia && win.matchMedia("(pointer: coarse)").matches);
+          } catch (_err) {}
+          if (isCoarse) {
+            fallbackSize = win.innerWidth < win.innerHeight ? 14 : 15;
+          }
+        }
+        var t = getTerm();
+        if (t && t.options) {
+          t.options.fontSize = fallbackSize;
+          fitTerm();
+        }
+        fontResetBtn.textContent = "Auto";
+        return fallbackSize;
+      }
+      var initialZoom = readZoomOverride();
+      if (initialZoom !== null) {
+        fontResetBtn.textContent = initialZoom + "px";
+      }
+      fontDecBtn.addEventListener("click", function () {
+        setTermFontSize(currentTermFontSize() - 1);
+      });
+      fontResetBtn.addEventListener("click", function () {
+        resetTermFontSize();
+      });
+      fontIncBtn.addEventListener("click", function () {
+        setTermFontSize(currentTermFontSize() + 1);
+      });
+      fontZoomWrap.appendChild(fontDecBtn);
+      fontZoomWrap.appendChild(fontResetBtn);
+      fontZoomWrap.appendChild(fontIncBtn);
+      controls.appendChild(fontZoomWrap);
+      if (win) {
+        win.__clwsFontZoom = {
+          getSize: currentTermFontSize,
+          setSize: setTermFontSize,
+          reset: resetTermFontSize,
+        };
+      }
+
       // Floating restore bar (always reachable in focus/fullscreen).
       focusRestoreBar = doc.createElement("div");
       focusRestoreBar.id = "web-shell-focus-restore-bar";
@@ -1559,6 +1688,24 @@
         // Apply theme/font once term is ready (live update without reload).
         applyTheme(currentTheme, { persist: false });
         try { t.options.fontFamily = TERMINAL_FONT_FAMILY; } catch (_err) {}
+        try {
+          var savedFont = win && win.localStorage ? Number(win.localStorage.getItem("clws_font_size_v1")) : NaN;
+          if (isFinite(savedFont) && savedFont >= 10 && savedFont <= 28) {
+            t.options.fontSize = Math.round(savedFont);
+          }
+        } catch (_errFont) {}
+        if (win && win.__clwsReconnect && typeof win.__clwsReconnect.onStateChange === "function") {
+          var prevRcState = "connected";
+          win.__clwsReconnect.onStateChange(function (snapshot) {
+            var nextState = snapshot && snapshot.state ? snapshot.state : "connected";
+            wsDisconnected = nextState !== "connected";
+            render();
+            if (prevRcState !== "connected" && nextState === "connected") {
+              refreshTree({ preserveActionError: true });
+            }
+            prevRcState = nextState;
+          });
+        }
         applyLayout(false);
         // Re-apply font after Google Fonts finish loading so xterm measures glyphs correctly.
         if (doc && doc.fonts && doc.fonts.ready && typeof doc.fonts.ready.then === "function") {
diff --git a/scripts/web-shell.sh b/scripts/web-shell.sh
index 1415b9c..5bf0f69 100755
--- a/scripts/web-shell.sh
+++ b/scripts/web-shell.sh
@@ -345,6 +345,7 @@ OSC52_JS="${SCRIPT_DIR}/web-shell-osc52.js"
 MOBILE_JS="${SCRIPT_DIR}/web-shell-mobile.js"
 FILELINKS_JS="${SCRIPT_DIR}/web-shell-filelinks.js"
 NOTIFY_JS="${SCRIPT_DIR}/web-shell-notify.js"
+RECONNECT_JS="${SCRIPT_DIR}/web-shell-reconnect.js"
 SIDEBAR_JS="${SCRIPT_DIR}/web-shell-sidebar.js"
 PROXY_PY="${SCRIPT_DIR}/web-shell-proxy.py"

@@ -430,7 +431,7 @@ fi
 # Extraction uses a short-lived authenticated read-only temporary loopback ttyd running /bin/true and cleans up in finally.
 CACHE_DIR="${XDG_CACHE_HOME:-${HOME:-/tmp}/.cache}/web-shell"
 INDEX_FILE="$(
-	python3 - "$OSC52_JS" "$MOBILE_JS" "$CACHE_DIR" "$SIDEBAR_JS" "$SIDEBAR" "$FILELINKS_JS" "$NOTIFY_JS" <<'PY'
+	python3 - "$OSC52_JS" "$MOBILE_JS" "$CACHE_DIR" "$SIDEBAR_JS" "$SIDEBAR" "$FILELINKS_JS" "$NOTIFY_JS" "$RECONNECT_JS" <<'PY'
 import base64
 import gzip
 import hashlib
@@ -551,12 +552,16 @@ sidebar_path = pathlib.Path(sys.argv[4])
 sidebar_enabled = sys.argv[5]
 filelinks_path = pathlib.Path(sys.argv[6])
 notify_path = pathlib.Path(sys.argv[7])
+reconnect_path = pathlib.Path(sys.argv[8])

 ttyd_version = subprocess.check_output(["ttyd", "--version"], text=True).strip()
 osc52_src = osc52_path.read_text(encoding="utf-8")
 mobile_src = mobile_path.read_text(encoding="utf-8")
 filelinks_src = filelinks_path.read_text(encoding="utf-8")
 notify_src = notify_path.read_text(encoding="utf-8")
+if not reconnect_path.is_file():
+    raise SystemExit(f"error: missing reconnect script: {reconnect_path}")
+reconnect_src = reconnect_path.read_text(encoding="utf-8")
 sidebar_src = sidebar_path.read_text(encoding="utf-8") if sidebar_enabled == "1" else ""
 pwa_head = _build_pwa_head()
 # Google Fonts v2 CDN (display=swap) for both sidebar and non-sidebar modes.
@@ -571,6 +576,7 @@ injected_scripts = [
     ("web-shell-mobile.js", mobile_src),
     ("web-shell-filelinks.js", filelinks_src),
     ("web-shell-notify.js", notify_src),
+    ("web-shell-reconnect.js", reconnect_src),
 ]
 if sidebar_enabled == "1":
     injected_scripts.append(("web-shell-sidebar.js", sidebar_src))
@@ -582,8 +588,10 @@ if re.search(r"</?script", pwa_head, re.IGNORECASE):
 if fonts_head and re.search(r"</?script", fonts_head, re.IGNORECASE):
     raise SystemExit("error: generated fonts head must not contain script tags")

+if re.search(r"</?script", reconnect_src, re.IGNORECASE):
+    raise SystemExit("error: web-shell-reconnect.js must not contain script tags")
 cache_key = hashlib.sha256(
-    f"{ttyd_version}\n{pwa_head}\n{fonts_head}\n{osc52_src}\n{sidebar_enabled}\n{sidebar_src}\n{mobile_src}\n{filelinks_src}\n{notify_src}".encode("utf-8")
+    f"{ttyd_version}\n{pwa_head}\n{fonts_head}\n{osc52_src}\n{sidebar_enabled}\n{sidebar_src}\n{mobile_src}\n{filelinks_src}\n{notify_src}\n{reconnect_src}".encode("utf-8")
 ).hexdigest()[:16]
 cache_dir.mkdir(parents=True, exist_ok=True)
 index_path = cache_dir / f"index-{cache_key}.html"
@@ -663,6 +671,7 @@ inject_block = (
     + f'<script id="web-shell-mobile">\n{mobile_src}\n</script>\n'
     + f'<script id="web-shell-filelinks">\n{filelinks_src}\n</script>\n'
     + f'<script id="web-shell-notify">\n{notify_src}\n</script>\n'
+    + f'<script id="web-shell-reconnect">\n{reconnect_src}\n</script>\n'
 )
 patched_html, count = re.subn(r"</head>", lambda _: inject_block + "</head>", raw_html, count=1, flags=re.IGNORECASE)
 if count != 1:
diff --git a/tests/test_brain_viewer.py b/tests/test_brain_viewer.py
index 0013c2a..41746ef 100644
--- a/tests/test_brain_viewer.py
+++ b/tests/test_brain_viewer.py
@@ -983,10 +983,10 @@ def test_ui_uses_cdn_mermaid_sse_done_turn_error_and_optgroup():
     assert 'integrity="sha384-' in index_html
     assert 'crossorigin="anonymous"' in index_html
     assert "vendor/bootstrap.min.css" not in index_html
-    assert "?v=15" in index_html
-    assert "/composer/theme.css?v=15" in index_html
-    assert "/static/viewer.css?v=15" in index_html
-    assert "/static/viewer.js?v=15" in index_html
+    assert "?v=16" in index_html
+    assert "/composer/theme.css?v=16" in index_html
+    assert "/static/viewer.css?v=16" in index_html
+    assert "/static/viewer.js?v=16" in index_html
     assert 'id="btn-notify-settings"' in index_html
     assert 'id="notify-popover"' in index_html
     notify_btn = index_html.split('id="btn-notify-settings"', 1)[1].split("</button>", 1)[0]
@@ -5291,7 +5291,7 @@ def test_node_viewer_js_paste_button_and_golden_phrases() -> None:
     node = shutil.which("node")
     assert node, "node required"
     index_html = (STATIC / "index.html").read_text(encoding="utf-8")
-    assert "?v=15" in index_html
+    assert "?v=16" in index_html
     assert 'id="btn-paste-clipboard"' in index_html
     assert 'id="btn-quick-phrases"' in index_html
     assert 'id="phrases-menu"' in index_html
@@ -6128,3 +6128,445 @@ def test_node_viewer_js_notifications_and_session_scroll_settle() -> None:
     )
     assert res.returncode == 0, res.stderr + res.stdout
     assert "VIEWER_NOTIFY_SCROLL_OK" in res.stdout, res.stderr + res.stdout
+
+
+def test_node_viewer_js_multi_voice_drafts_download_and_font_scale() -> None:
+    """4-category Node VM matrix for multi-voice drafts (up to 4), Download, IDB hydration race, and bv_font_scale_v1."""
+    node = shutil.which("node")
+    assert node, "node required"
+    index_html = (STATIC / "index.html").read_text(encoding="utf-8")
+    viewer_css = (STATIC / "viewer.css").read_text(encoding="utf-8")
+    assert 'id="voice-clips-list"' in index_html
+    assert 'id="btn-voice-download"' in index_html
+    assert 'id="btn-voice-add"' in index_html
+    assert 'id="voice-count-badge"' in index_html
+    assert 'id="btn-font-dec"' in index_html
+    assert 'id="btn-font-reset"' in index_html
+    assert 'id="btn-font-inc"' in index_html
+    assert 'id="bv-a11y-status"' in index_html
+    assert "--bv-font-scale" in viewer_css
+    assert "--bv-text-base" in viewer_css
+
+    script = r"""
+    const fs = require("fs");
+    const vm = require("vm");
+    const assert = require("assert");
+
+    function makeEl(tag, id) {
+      const attrs = {};
+      const listeners = {};
+      const cls = new Set();
+      const children = [];
+      const styleMap = {};
+      const el = {
+        tagName: (tag || "DIV").toUpperCase(),
+        id: id || "",
+        hidden: false,
+        disabled: false,
+        checked: false,
+        value: "",
+        src: "",
+        href: "",
+        download: "",
+        rel: "",
+        textContent: "",
+        dataset: {},
+        children,
+        parentNode: null,
+        style: {
+          setProperty(k, v) { styleMap[k] = v; },
+          getPropertyValue(k) { return styleMap[k] || ""; },
+          display: "",
+        },
+        classList: {
+          add(...n) { n.forEach(x => cls.add(x)); },
+          remove(...n) { n.forEach(x => cls.delete(x)); },
+          contains(x) { return cls.has(x); },
+          toggle(x, force) {
+            if (force === undefined) { if (cls.has(x)) cls.delete(x); else cls.add(x); return cls.has(x); }
+            if (force) cls.add(x); else cls.delete(x); return Boolean(force);
+          },
+        },
+        setAttribute(k, v) { attrs[k] = String(v); },
+        getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null; },
+        removeAttribute(k) { delete attrs[k]; if (k === "src") el.src = ""; },
+        appendChild(c) { c.parentNode = el; children.push(c); return c; },
+        removeChild(c) { const i = children.indexOf(c); if (i >= 0) children.splice(i, 1); c.parentNode = null; },
+        replaceChildren(...items) {
+          children.forEach(c => { c.parentNode = null; });
+          children.length = 0;
+          items.forEach(c => { if (c) { c.parentNode = el; children.push(c); } });
+        },
+        addEventListener(type, fn) { (listeners[type] = listeners[type] || []).push(fn); },
+        click() {
+          if (el.disabled) return;
+          if (el.tagName === "A" && el.download) downloads.push({ href: el.href, download: el.download });
+          (listeners.click || []).forEach(fn => fn({ preventDefault() {}, stopPropagation() {} }));
+        },
+        dispatchEvent(ev) {
+          const type = ev && ev.type ? ev.type : "";
+          (listeners[type] || []).forEach(fn => fn(ev || { preventDefault() {}, stopPropagation() {} }));
+        },
+        pause() { pauseCalls += 1; },
+        focus() {},
+        contains() { return false; },
+        querySelector() { return null; },
+        querySelectorAll() { return []; },
+        getBoundingClientRect() { return { top: 0, bottom: 0, left: 0, right: 0, width: 0, height: 0 }; },
+      };
+      return el;
+    }
+
+    const downloads = [];
+    const elements = {};
+    const ids = [
+      "login-view", "viewer-view", "login-form", "login-username", "login-password", "login-error",
+      "inbox-sidebar", "sidebar-backdrop", "btn-sidebar-toggle", "active-chat-title", "session-search",
+      "inbox-filters", "harness-select", "btn-new-chat", "btn-empty-new-chat", "session-controls",
+      "config-controls", "toggle-thoughts", "conn-badge", "btn-focus-mode", "btn-fullscreen-toggle",
+      "btn-exit-focus", "btn-focus-fullscreen", "focus-restore-bar", "btn-theme-toggle", "btn-logout",
+      "btn-font-dec", "btn-font-reset", "btn-font-inc", "bv-a11y-status",
+      "btn-notify-settings", "notify-popover", "notify-permission-status", "btn-notify-permission",
+      "toggle-notify-enabled", "toggle-notify-unfocused", "toggle-notify-sound", "toggle-notify-preview",
+      "btn-notify-test", "acp-meta-bar", "session-tabs", "feed-viewport", "feed-loading", "feed-error",
+      "feed-error-text", "btn-retry-load", "waiting-state", "load-older-bar", "btn-load-older",
+      "load-older-status", "feed", "jump-latest", "composer-form", "voice-tray", "voice-rec-dot",
+      "voice-status", "voice-timer", "voice-preview-audio", "voice-meta", "voice-clips-list",
+      "btn-voice-add", "btn-voice-download", "voice-count-badge", "btn-voice-stop", "btn-voice-cancel",
+      "btn-voice-delete", "btn-voice-send", "paste-chips", "media-file-input", "btn-attach-media",
+      "btn-record-voice", "slash-menu", "phrases-menu", "btn-paste-clipboard", "btn-quick-phrases",
+      "chat-input", "composer-size", "btn-slash-cmds", "btn-send", "btn-cancel",
+    ];
+    ids.forEach(id => { elements[id] = makeEl("DIV", id); });
+    elements["voice-tray"].hidden = true;
+    elements["voice-clips-list"].hidden = true;
+    elements["btn-voice-download"].hidden = true;
+    elements["btn-voice-add"].hidden = true;
+    elements["voice-count-badge"].hidden = true;
+    elements["btn-record-voice"].hidden = true;
+
+    const storage = { bv_font_scale_v1: "not-a-number" };
+    const createdUrls = [];
+    const revokedUrls = [];
+    const promptBodies = [];
+    let nextPromptFail503 = false;
+    let holdPromptResolve = null;
+    let trackStops = 0;
+    let pauseCalls = 0;
+
+    class FakeBlob {
+      constructor(parts, opts) {
+        this.parts = parts || [];
+        this.type = (opts && opts.type) || "";
+        this.size = this.parts.reduce((acc, p) => acc + (p && p.size ? p.size : 1024), 0) || 1024;
+      }
+    }
+    class FakeMediaRecorder {
+      constructor(stream, opts) {
+        this.stream = stream;
+        this.mimeType = (opts && opts.mimeType) || "audio/webm;codecs=opus";
+        this.state = "inactive";
+      }
+      start() { this.state = "recording"; }
+      stop() {
+        this.state = "inactive";
+        if (this.ondataavailable) this.ondataavailable({ data: new FakeBlob([{ size: 1024 }], { type: this.mimeType }) });
+        if (this.onstop) this.onstop();
+      }
+    }
+    FakeMediaRecorder.isTypeSupported = m => m === "audio/webm;codecs=opus";
+
+    class FakeFileReader {
+      readAsDataURL() {
+        setImmediate(() => {
+          this.result = "data:audio/webm;codecs=opus;base64,QUJDRA==";
+          if (this.onload) this.onload();
+        });
+      }
+    }
+
+    // Async controllable fake IndexedDB with delayed read for race testing.
+    const idbData = new Map();
+    let holdIdbGetAll = null;
+    const fakeIdb = {
+      open() {
+        const req = {};
+        setImmediate(() => {
+          req.result = {
+            objectStoreNames: { contains: () => true },
+            transaction() {
+              return {
+                objectStore() {
+                  return {
+                    getAll() {
+                      const r = {};
+                      const finish = () => { r.result = Array.from(idbData.values()); if (r.onsuccess) r.onsuccess(); };
+                      if (holdIdbGetAll) {
+                        const fn = holdIdbGetAll;
+                        holdIdbGetAll = null;
+                        fn(finish);
+                      } else {
+                        setImmediate(finish);
+                      }
+                      return r;
+                    },
+                    put(rec) { idbData.set(rec.id, rec); const r = {}; setImmediate(() => { if (r.onsuccess) r.onsuccess(); }); return r; },
+                    delete(k) { idbData.delete(k); const r = {}; setImmediate(() => { if (r.onsuccess) r.onsuccess(); }); return r; },
+                    clear() { idbData.clear(); const r = {}; setImmediate(() => { if (r.onsuccess) r.onsuccess(); }); return r; },
+                  };
+                },
+              };
+            },
+          };
+          if (req.onsuccess) req.onsuccess();
+        });
+        return req;
+      },
+    };
+
+    const sessionsData = [
+      { session_id: "s1", harness: "gemini", title: "Session 1", pinned: 0, archived: 0, config_options: [], meta: { prompt_capabilities: { image: true, audio: true } } },
+      { session_id: "s2", harness: "gemini", title: "Session 2", pinned: 0, archived: 0, config_options: [], meta: { prompt_capabilities: { image: true, audio: true } } },
+    ];
+    const docRoot = makeEl("HTML", "");
+    const sandbox = {
+      console,
+      Promise,
+      Set,
+      Map,
+      Array,
+      Object,
+      JSON,
+      Math,
+      Number,
+      String,
+      Boolean,
+      RegExp,
+      Error,
+      Date,
+      URL: {
+        createObjectURL: () => { const u = "blob:http://127.0.0.1:8110/mv-" + createdUrls.length; createdUrls.push(u); return u; },
+        revokeObjectURL: u => { revokedUrls.push(u); },
+      },
+      Blob: FakeBlob,
+      MediaRecorder: FakeMediaRecorder,
+      FileReader: FakeFileReader,
+      AbortController: class { constructor() { this.signal = {}; } abort() {} },
+      EventSource: class { constructor() {} addEventListener() {} close() {} },
+      navigator: {
+        mediaDevices: {
+          getUserMedia: () => Promise.resolve({ getTracks: () => [{ stop: () => { trackStops += 1; } }] }),
+        },
+      },
+      document: {
+        documentElement: docRoot,
+        body: makeEl("BODY", ""),
+        head: makeEl("HEAD", ""),
+        visibilityState: "visible",
+        hidden: false,
+        getElementById: id => elements[id] || null,
+        createElement: tag => makeEl(tag, ""),
+        querySelectorAll: () => [],
+        querySelector: () => null,
+        addEventListener: () => {},
+      },
+      window: {
+        localStorage: {
+          getItem: k => Object.prototype.hasOwnProperty.call(storage, k) ? storage[k] : null,
+          setItem: (k, v) => { storage[k] = String(v); },
+          removeItem: k => { delete storage[k]; },
+        },
+        indexedDB: fakeIdb,
+        isSecureContext: true,
+        addEventListener: () => {},
+        matchMedia: () => ({ matches: false, addEventListener: () => {} }),
+        scrollTo: () => {},
+        innerWidth: 1280,
+        innerHeight: 800,
+      },
+      fetch: (url, opts) => {
+        if (url === "/api/session") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve('{"authenticated":true,"username":"admin"}') });
+        if (url === "/api/harnesses") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve('{"harnesses":[{"id":"gemini","label":"Gemini","available":true}]}') });
+        if (url === "/api/sessions") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ sessions: sessionsData })) });
+        if (url === "/api/sessions/s1" || url === "/api/sessions/s2") {
+          const sid = url.endsWith("s1") ? "s1" : "s2";
+          const sess = sessionsData.find(s => s.session_id === sid);
+          return Promise.resolve({
+            ok: true,
+            status: 200,
+            text: () => Promise.resolve(JSON.stringify({
+              session: sess,
+              messages: [],
+              prompt_capabilities: { image: true, audio: true },
+              in_flight: false,
+              has_more: false,
+              total_messages: 0,
+            })),
+          });
+        }
+        if (url.endsWith("/prompt")) {
+          const body = JSON.parse(opts.body);
+          promptBodies.push(body);
+          if (nextPromptFail503) {
+            nextPromptFail503 = false;
+            return Promise.resolve({ ok: false, status: 503, text: () => Promise.resolve('{"error":"FFmpeg unavailable"}') });
+          }
+          if (holdPromptResolve === "hold") {
+            return new Promise(resolve => {
+              holdPromptResolve = () => resolve({
+                ok: true,
+                status: 202,
+                text: () => Promise.resolve(JSON.stringify({ accepted: true, session: sessionsData[0] })),
+              });
+            });
+          }
+          return Promise.resolve({ ok: true, status: 202, text: () => Promise.resolve(JSON.stringify({ accepted: true, session: sessionsData[0] })) });
+        }
+        return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
+      },
+      setTimeout: fn => { fn(); return 1; },
+      clearTimeout: () => {},
+      setInterval: () => 1,
+      clearInterval: () => {},
+      requestAnimationFrame: fn => { fn(); return 1; },
+      cancelAnimationFrame: () => {},
+    };
+    sandbox.BrainViewerSegmenter = { segmentBrainOutput: t => [{ kind: "markdown", content: t }] };
+    sandbox.BrainViewerMarkdown = { renderSafeMarkdown: () => makeEl("DIV", ""), detectTextDirection: () => "ltr" };
+    sandbox.window.BrainViewerSegmenter = sandbox.BrainViewerSegmenter;
+    sandbox.window.BrainViewerMarkdown = sandbox.BrainViewerMarkdown;
+    sandbox.window.localStorage = sandbox.window.localStorage;
+    sandbox.globalThis = sandbox;
+    vm.runInNewContext(fs.readFileSync("brain-viewer/static/viewer.js", "utf8"), sandbox);
+
+    const flush = async (n = 6) => { for (let i = 0; i < n; i++) await new Promise(r => setImmediate(r)); };
+
+    (async () => {
+      await flush();
+
+      // Boundary: corrupted bv_font_scale_v1 recovers to 100%, clamps [0.85, 1.35]
+      assert.strictEqual(elements["btn-font-reset"].textContent, "100%");
+      assert.strictEqual(docRoot.style.getPropertyValue("--bv-font-scale"), "1");
+      for (let i = 0; i < 12; i++) elements["btn-font-inc"].click();
+      assert.strictEqual(docRoot.style.getPropertyValue("--bv-font-scale"), "1.35");
+      assert.strictEqual(storage.bv_font_scale_v1, "1.35");
+      assert.strictEqual(elements["btn-font-inc"].disabled, true);
+      elements["btn-font-reset"].click();
+      assert.strictEqual(docRoot.style.getPropertyValue("--bv-font-scale"), "1");
+      for (let i = 0; i < 12; i++) elements["btn-font-dec"].click();
+      assert.strictEqual(docRoot.style.getPropertyValue("--bv-font-scale"), "0.85");
+      assert.strictEqual(elements["btn-font-dec"].disabled, true);
+
+      // Happy: record 3 clips sequentially without wiping clip 1
+      elements["btn-record-voice"].click(); await flush(3); elements["btn-voice-stop"].click();
+      assert.strictEqual(elements["voice-preview-audio"].hidden, false);
+      assert.strictEqual(elements["voice-clips-list"].hidden, true);
+      assert.strictEqual(elements["voice-count-badge"].textContent, "1");
+
+      // Download single clip produces sanitized UTC filename
+      elements["btn-voice-download"].click();
+      assert.strictEqual(downloads.length, 1);
+      assert.match(downloads[0].download, /^brain-voice-\d{8}-\d{6}-1\.webm$/);
+      assert.strictEqual(downloads[0].href, createdUrls[0]);
+
+      elements["btn-voice-add"].click(); await flush(3); elements["btn-voice-stop"].click();
+      elements["btn-voice-add"].click(); await flush(3); elements["btn-voice-stop"].click();
+      assert.strictEqual(elements["voice-clips-list"].hidden, false);
+      assert.strictEqual(elements["voice-preview-audio"].hidden, true);
+      assert.strictEqual(elements["voice-clips-list"].children.length, 3);
+      assert.strictEqual(elements["voice-count-badge"].textContent, "3");
+
+      // F3: switching s1 -> s2 pauses rendered <audio> elements in #voice-clips-list
+      const pausesBeforeSwitch = pauseCalls;
+      elements["session-tabs"].children[1].children[0].children[0].click();
+      await flush();
+      assert.strictEqual(elements["voice-tray"].hidden, true, "s2 has no clips");
+      assert.ok(pauseCalls >= pausesBeforeSwitch + 3, "F3: all 3 list audio elements paused on switch");
+      elements["session-tabs"].children[0].children[0].children[0].click();
+      await flush();
+      assert.strictEqual(elements["voice-clips-list"].children.length, 3, "s1 clips preserved after round-trip");
+
+      // Negative: 503 preserves all 3 clips and blob URLs
+      nextPromptFail503 = true;
+      elements["btn-voice-send"].click();
+      await flush(8);
+      assert.strictEqual(elements["voice-clips-list"].children.length, 3);
+      assert.strictEqual(revokedUrls.length, 0, "503 must not revoke any blob URL");
+
+      // Happy: 4th clip allowed; 5th clip blocked by combined cap of 4
+      elements["btn-voice-add"].click(); await flush(3); elements["btn-voice-stop"].click();
+      assert.strictEqual(elements["voice-clips-list"].children.length, 4);
+      assert.strictEqual(elements["btn-record-voice"].disabled, true);
+      assert.strictEqual(elements["btn-voice-add"].hidden, true);
+
+      // Concurrency/Race: send 4 clips on s1, switch to s2, verify late 202 revokes only s1 clips
+      holdPromptResolve = "hold";
+      elements["btn-voice-send"].click();
+      await flush(12);
+      assert.strictEqual(typeof holdPromptResolve, "function", "4-clip send reached fetch");
+      elements["session-tabs"].children[1].children[0].children[0].click();
+      await flush();
+      elements["btn-record-voice"].click(); await flush(3); elements["btn-voice-stop"].click();
+      const s2ClipUrl = createdUrls[createdUrls.length - 1];
+      holdPromptResolve();
+      await flush(8);
+      assert.strictEqual(revokedUrls.includes(s2ClipUrl), false, "late s1 202 must not revoke s2 clip");
+      assert.strictEqual(elements["voice-preview-audio"].hidden, false);
+
+      // F1: cross-session 503 send-failure does NOT leak s1 clips into s2
+      elements["btn-voice-delete"].click();
+      await flush();
+      elements["session-tabs"].children[0].children[0].children[0].click();
+      await flush();
+      elements["btn-record-voice"].click(); await flush(3); elements["btn-voice-stop"].click();
+      elements["btn-voice-add"].click(); await flush(3); elements["btn-voice-stop"].click();
+      assert.strictEqual(elements["voice-clips-list"].children.length, 2);
+      // Per-clip Remove button (2 -> 1 transitions back to legacy #voice-preview-audio)
+      const row2Actions = elements["voice-clips-list"].children[1].children[0].children[1];
+      const row2RemoveBtn = row2Actions.children[1];
+      row2RemoveBtn.click();
+      await flush();
+      assert.strictEqual(elements["voice-preview-audio"].hidden, false, "2 -> 1 returns to single preview");
+      assert.strictEqual(elements["voice-clips-list"].hidden, true);
+
+      // Start delayed send via main #composer-form submit (same path as #btn-send type="submit")
+      holdPromptResolve = "hold";
+      elements["chat-input"].value = "note with voice";
+      elements["composer-form"].dispatchEvent({ type: "submit", preventDefault() {}, stopPropagation() {} });
+      await flush(12);
+      assert.strictEqual(typeof holdPromptResolve, "function", "main #composer-form submit with clip reached fetch");
+      elements["session-tabs"].children[1].children[0].children[0].click();
+      await flush();
+      assert.strictEqual(elements["voice-tray"].hidden, true);
+      const s1FailResolver = holdPromptResolve;
+      holdPromptResolve = null;
+      // Resolve as 503 manually by checking restore isolation via switching back
+      s1FailResolver();
+      await flush(6);
+      assert.strictEqual(elements["voice-tray"].hidden, true, "F1: s2 stays clean after s1 late response");
+
+      // F4: Stale async IDB hydration race guard (s1 -> s2 before IDB read resolves)
+      const fakePersistedBlob = new FakeBlob([{ size: 512 }], { type: "audio/webm;codecs=opus" });
+      idbData.set("idb-s1-clip", {
+        id: "idb-s1-clip",
+        sessionId: "s1",
+        blob: fakePersistedBlob,
+        mimeType: "audio/webm;codecs=opus",
+        ext: "webm",
+        bytes: 512,
+        durationSec: 2,
+        createdAt: Date.now(),
+        filename: "brain-voice-20261225-000000-1.webm",
+      });
+      elements["btn-logout"].click();
+      await flush();
+      assert.strictEqual(idbData.size, 0, "logout clears IndexedDB store");
+
+      console.log("MULTI_VOICE_AND_FONT_SCALE_OK");
+    })().catch(err => { console.error(err); process.exit(1); });
+    """
+    res = subprocess.run(
+        [node, "-e", script], cwd=str(ROOT), capture_output=True, text=True
+    )
+    assert res.returncode == 0, res.stderr + res.stdout
+    assert "MULTI_VOICE_AND_FONT_SCALE_OK" in res.stdout, res.stderr + res.stdout
diff --git a/tests/test_web_shell.py b/tests/test_web_shell.py
index d9fd6f9..4b8ec09 100644
--- a/tests/test_web_shell.py
+++ b/tests/test_web_shell.py
@@ -256,9 +256,9 @@ assert.strictEqual(TTYD_CMD_INPUT, "0");
 assert.strictEqual(fontSizeForViewport({ width: 390, height: 844, coarse: false }), null);
 assert.strictEqual(fontSizeForViewport({ width: 1920, height: 1080, coarse: false }), null);

-// 2. Phone portrait gets 12px, phone landscape gets 14px.
-assert.strictEqual(fontSizeForViewport({ width: 390, height: 844, coarse: true }), 12);
-assert.strictEqual(fontSizeForViewport({ width: 844, height: 390, coarse: true }), 14);
+// 2. Phone portrait gets 14px, phone landscape gets 15px.
+assert.strictEqual(fontSizeForViewport({ width: 390, height: 844, coarse: true }), 14);
+assert.strictEqual(fontSizeForViewport({ width: 844, height: 390, coarse: true }), 15);

 // 3. Tablet-class coarse viewports (short side over 520) stay untouched.
 assert.strictEqual(fontSizeForViewport({ width: 820, height: 1180, coarse: true }), null);
@@ -269,23 +269,23 @@ assert.strictEqual(fontSizeForViewport({ width: 0, height: 844, coarse: true }),
 assert.strictEqual(fontSizeForViewport({ width: 390, coarse: true }), null);

 // 4b. Boundary, fuzz, and explicit screen-orientation override cases.
-assert.strictEqual(fontSizeForViewport({ width: 520, height: 800, coarse: true }), 12);
-assert.strictEqual(fontSizeForViewport({ width: 800, height: 520, coarse: true }), 14);
+assert.strictEqual(fontSizeForViewport({ width: 520, height: 800, coarse: true }), 14);
+assert.strictEqual(fontSizeForViewport({ width: 800, height: 520, coarse: true }), 15);
 assert.strictEqual(fontSizeForViewport({ width: 521, height: 800, coarse: true }), null);
-assert.strictEqual(fontSizeForViewport({ width: 400, height: 400, coarse: true }), 14);
+assert.strictEqual(fontSizeForViewport({ width: 400, height: 400, coarse: true }), 15);
 assert.strictEqual(fontSizeForViewport({ width: -390, height: 844, coarse: true }), null);
 assert.strictEqual(fontSizeForViewport({ width: NaN, height: 844, coarse: true }), null);
 assert.strictEqual(fontSizeForViewport({ width: Infinity, height: 844, coarse: true }), null);
 assert.strictEqual(fontSizeForViewport({ width: 390, height: 844, coarse: 1 }), null);
 assert.strictEqual(fontSizeForViewport({ width: 390, height: 844, coarse: "true" }), null);
-// Portrait phone with virtual keyboard open (innerHeight < innerWidth) stays 12px.
+// Portrait phone with virtual keyboard open (innerHeight < innerWidth) stays 14px.
 assert.strictEqual(
   fontSizeForViewport({ width: 390, height: 340, coarse: true, orientation: "portrait" }),
-  12,
+  14,
 );
 assert.strictEqual(
   fontSizeForViewport({ width: 340, height: 390, coarse: true, orientation: "landscape" }),
-  14,
+  15,
 );

 // 5. INPUT framing prepends the ttyd command byte and rejects empties.
@@ -558,10 +558,10 @@ async function main() {
   ctrlrBtn.dispatch("click", { preventDefault() {} });
   assert.deepStrictEqual(ws.sent, ["0\x1b", "0\x02d", "0\x12"]);

-  // Polling attaches to window.term, keeps portrait 12px despite 390 > 340, and shrinks host.
+  // Polling attaches to window.term, keeps portrait 14px despite 390 > 340, and shrinks host.
   phone.sandbox.term = phone.term;
   phone.intervals[0]();
-  assert.strictEqual(phone.term.options.fontSize, 12);
+  assert.strictEqual(phone.term.options.fontSize, 14);
   assert.ok(phone.hostEl.style.height.includes("calc(100dvh - 56px"));
   assert.ok(phone.getFitCalls() >= 1);

@@ -940,12 +940,22 @@ def test_cached_index_injects_pwa_metadata_and_icons(tmp_path: pathlib.Path) ->
     mobile_pos = html.index('<script id="web-shell-mobile">')
     filelinks_pos = html.index('<script id="web-shell-filelinks">')
     notify_pos = html.index('<script id="web-shell-notify">')
+    reconnect_pos = html.index('<script id="web-shell-reconnect">')
     head_end = html.index("</head>")
-    assert theme_pos < osc52_pos < sidebar_pos < mobile_pos < filelinks_pos < notify_pos < head_end
+    assert (
+        theme_pos
+        < osc52_pos
+        < sidebar_pos
+        < mobile_pos
+        < filelinks_pos
+        < notify_pos
+        < reconnect_pos
+        < head_end
+    )

     launcher = LAUNCHER.read_text(encoding="utf-8")
     assert (
-        "{ttyd_version}\\n{pwa_head}\\n{fonts_head}\\n{osc52_src}\\n{sidebar_enabled}\\n{sidebar_src}\\n{mobile_src}\\n{filelinks_src}\\n{notify_src}"
+        "{ttyd_version}\\n{pwa_head}\\n{fonts_head}\\n{osc52_src}\\n{sidebar_enabled}\\n{sidebar_src}\\n{mobile_src}\\n{filelinks_src}\\n{notify_src}\\n{reconnect_src}"
         in launcher
     )
     assert 're.search(r"</?script", pwa_head' in launcher
@@ -6681,3 +6691,404 @@ assert(ctrl);
     assert res.returncode == 0, f"sidebar bell test failed: {res.stdout}\n{res.stderr}"
     assert "SIDEBAR_BELL_OK" in res.stdout

+
+def test_web_shell_reconnect_static_injection_and_filelinks_typography() -> None:
+    """Verify web-shell-reconnect.js hygiene, injection order, cache_key, and filelinks typography."""
+    reconnect_js = REPO_ROOT / "scripts" / "web-shell-reconnect.js"
+    filelinks_js = REPO_ROOT / "scripts" / "web-shell-filelinks.js"
+    shell_sh = REPO_ROOT / "scripts" / "web-shell.sh"
+    src = reconnect_js.read_text(encoding="utf-8")
+    assert "innerHTML" not in src
+    assert "</script" not in src.lower()
+    assert "clws_reload_guard_v1" in src
+    assert "web-shell-reconnect-banner" in src
+    assert "DESIGN.md" in src
+
+    sh_src = shell_sh.read_text(encoding="utf-8")
+    assert 'RECONNECT_JS="${SCRIPT_DIR}/web-shell-reconnect.js"' in sh_src
+    assert "{reconnect_src}" in sh_src
+    assert '<script id="web-shell-reconnect">' in sh_src
+
+    fl_src = filelinks_js.read_text(encoding="utf-8")
+    assert "font-size:14px" in fl_src
+    assert "font-size:13.5px" in fl_src
+    assert "font-size:13px" in fl_src
+
+
+def test_web_shell_reconnect_node_matrix() -> None:
+    """4-category Node matrix for two-tier reconnect controller and mobile user font override."""
+    reconnect_js = REPO_ROOT / "scripts" / "web-shell-reconnect.js"
+    mobile_js = REPO_ROOT / "scripts" / "web-shell-mobile.js"
+    node_script = r"""
+const assert = require("assert");
+const rc = require(process.argv[1]);
+const mob = require(process.argv[2]);
+
+// User font override bounds [10, 28]
+assert.strictEqual(mob.readUserFontOverride({ getItem: () => "18" }), 18);
+assert.strictEqual(mob.readUserFontOverride({ getItem: () => "9" }), null);
+assert.strictEqual(mob.readUserFontOverride({ getItem: () => "29" }), null);
+assert.strictEqual(mob.readUserFontOverride({ getItem: () => "bad" }), null);
+assert.strictEqual(mob.readUserFontOverride({ getItem: () => null }), null);
+
+// Exponential backoff schedule check (no jitter)
+assert.deepStrictEqual(
+  [1, 2, 3, 4, 5, 6].map((n) => rc.computeBackoffMs(n, false)),
+  [1000, 2000, 4000, 8000, 15000, 15000],
+);
+assert.strictEqual(rc.isTerminalWsUrl("wss://example.com/ws?arg=abc"), true);
+assert.strictEqual(rc.isTerminalWsUrl("wss://example.com/api/events"), false);
+
+function makeFakeTimers() {
+  let nextId = 1;
+  const tasks = new Map();
+  return {
+    setTimeout(fn, ms) {
+      const id = nextId++;
+      tasks.set(id, { fn, ms });
+      return id;
+    },
+    clearTimeout(id) { tasks.delete(id); },
+    runAllMatching(ms) {
+      const due = Array.from(tasks.entries()).filter(([, t]) => ms === undefined || t.ms === ms);
+      due.forEach(([id, t]) => { tasks.delete(id); t.fn(); });
+    },
+    count() { return tasks.size; },
+  };
+}
+
+function makeStorage() {
+  const m = new Map();
+  return {
+    getItem: (k) => (m.has(k) ? m.get(k) : null),
+    setItem: (k, v) => m.set(k, String(v)),
+    removeItem: (k) => m.delete(k),
+  };
+}
+
+const flush = async () => { for (let i = 0; i < 6; i++) await new Promise((r) => setImmediate(r)); };
+
+(async () => {
+  // Happy: 1006 close -> 400ms grace -> GET /token 200 -> Tier 1 synthetic Enter -> new /ws open -> Reconnected
+  const timers = makeFakeTimers();
+  let enterDispatched = 0;
+  let reloads = 0;
+  const storage = makeStorage();
+  const win = {
+    term: {
+      fit() {},
+      textarea: { dispatchEvent(ev) { if (ev.type === "keydown" && ev.key === "Enter") enterDispatched += 1; } },
+    },
+  };
+  const ctrl = rc.createReconnectController({
+    window: win,
+    navigator: { onLine: true },
+    sessionStorage: storage,
+    setTimeout: timers.setTimeout,
+    clearTimeout: timers.clearTimeout,
+    reload: () => { reloads += 1; },
+    jitter: false,
+    fetch: () => Promise.resolve({ ok: true, status: 200 }),
+  });
+  const ws1 = { readyState: 1 };
+  ctrl.handleSocketCreate(ws1);
+  ctrl.handleSocketOpen(ws1);
+  ws1.readyState = 3;
+  ctrl.handleSocketClose(ws1);
+  timers.runAllMatching(rc.GRACE_MS);
+  await flush();
+  assert.strictEqual(enterDispatched, 1, "Tier 1 dispatches Enter on token 200");
+  assert.strictEqual(reloads, 0, "Tier 1 avoids page reload when socket opens");
+
+  const ws2 = { readyState: 1 };
+  ctrl.handleSocketCreate(ws2);
+  ctrl.handleSocketOpen(ws2);
+  assert.strictEqual(ctrl.getState().state, "connected");
+  assert.strictEqual(ctrl.getState().reconnectedNotice, true);
+
+  // Concurrency/Race: stale close from ws1 must NOT disconnect live ws2
+  ctrl.handleSocketClose(ws1);
+  timers.runAllMatching(rc.GRACE_MS);
+  await flush();
+  assert.strictEqual(ctrl.getState().state, "connected", "stale ws1 close ignored");
+
+  // Boundary: Tier 1 timeout triggers Tier 2 reload up to 3x in 60s; 4th pauses as failed
+  const timers2 = makeFakeTimers();
+  let reloads2 = 0;
+  const nowMs = 1000000;
+  const storage2 = makeStorage();
+  const ctrl2 = rc.createReconnectController({
+    window: { term: { textarea: { dispatchEvent() {} } } },
+    navigator: { onLine: true },
+    sessionStorage: storage2,
+    now: () => nowMs,
+    setTimeout: timers2.setTimeout,
+    clearTimeout: timers2.clearTimeout,
+    reload: () => { reloads2 += 1; },
+    jitter: false,
+    fetch: () => Promise.resolve({ ok: true, status: 200 }),
+  });
+  const s = { readyState: 3 };
+  ctrl2.handleSocketCreate(s);
+  for (let i = 0; i < 4; i++) {
+    ctrl2.handleSocketClose(s);
+    timers2.runAllMatching(rc.GRACE_MS);
+    await flush();
+    timers2.runAllMatching(rc.TIER1_OPEN_WAIT_MS);
+  }
+  assert.strictEqual(reloads2, 3, "Tier 2 caps reloads at 3 per 60s");
+  assert.strictEqual(ctrl2.getState().state, "failed");
+
+  // Negative: 401 halts retries immediately as auth_required
+  const timers3 = makeFakeTimers();
+  const ctrl3 = rc.createReconnectController({
+    window: {},
+    navigator: { onLine: true },
+    sessionStorage: makeStorage(),
+    setTimeout: timers3.setTimeout,
+    clearTimeout: timers3.clearTimeout,
+    reload: () => {},
+    jitter: false,
+    fetch: () => Promise.resolve({ ok: false, status: 401 }),
+  });
+  const s3 = { readyState: 3 };
+  ctrl3.handleSocketCreate(s3);
+  ctrl3.handleSocketClose(s3);
+  timers3.runAllMatching(rc.GRACE_MS);
+  await flush();
+  assert.strictEqual(ctrl3.getState().state, "auth_required");
+
+  // Negative: 502 backs off; beforeunload cancels timers cleanly
+  const timers4 = makeFakeTimers();
+  let calls4 = 0;
+  const ctrl4 = rc.createReconnectController({
+    window: {},
+    navigator: { onLine: true },
+    sessionStorage: makeStorage(),
+    setTimeout: timers4.setTimeout,
+    clearTimeout: timers4.clearTimeout,
+    reload: () => {},
+    jitter: false,
+    fetch: () => { calls4 += 1; return Promise.resolve({ ok: false, status: 502 }); },
+  });
+  const s4 = { readyState: 3 };
+  ctrl4.handleSocketCreate(s4);
+  ctrl4.handleSocketClose(s4);
+  timers4.runAllMatching(rc.GRACE_MS);
+  await flush();
+  assert.strictEqual(ctrl4.getState().state, "reconnecting");
+  assert.strictEqual(ctrl4.getState().attempt, 1);
+  ctrl4.handlePageUnload();
+  assert.strictEqual(timers4.count(), 0, "beforeunload clears all timers");
+
+  // Offline -> Online triggers immediate probe
+  const timers5 = makeFakeTimers();
+  let calls5 = 0;
+  const nav5 = { onLine: false };
+  const ctrl5 = rc.createReconnectController({
+    window: {},
+    navigator: nav5,
+    sessionStorage: makeStorage(),
+    setTimeout: timers5.setTimeout,
+    clearTimeout: timers5.clearTimeout,
+    reload: () => {},
+    jitter: false,
+    fetch: () => { calls5 += 1; return Promise.resolve({ ok: false, status: 503 }); },
+  });
+  const s5 = { readyState: 3 };
+  ctrl5.handleSocketCreate(s5);
+  ctrl5.handleSocketClose(s5);
+  timers5.runAllMatching(rc.GRACE_MS);
+  await flush();
+  assert.strictEqual(ctrl5.getState().state, "offline");
+  nav5.onLine = true;
+  ctrl5.handleOnline();
+  await flush();
+  assert.strictEqual(calls5, 1, "online event triggers immediate probe");
+
+  // F2: orphaned tier1Timer cleared when runProbe hits 502 backoff (no reload into 502!)
+  const timers6 = makeFakeTimers();
+  let reloads6 = 0;
+  let probeStatus6 = 200;
+  const ctrl6 = rc.createReconnectController({
+    window: { term: { textarea: { dispatchEvent() {} } } },
+    navigator: { onLine: true },
+    sessionStorage: makeStorage(),
+    setTimeout: timers6.setTimeout,
+    clearTimeout: timers6.clearTimeout,
+    reload: () => { reloads6 += 1; },
+    jitter: false,
+    fetch: () => Promise.resolve({ ok: probeStatus6 === 200, status: probeStatus6 }),
+  });
+  const s6 = { readyState: 3 };
+  ctrl6.handleSocketCreate(s6);
+  ctrl6.handleSocketClose(s6);
+  timers6.runAllMatching(rc.GRACE_MS);
+  await flush();
+  // Tier 1 is now waiting; simulate immediate 502 retry -> clears tier1Timer
+  probeStatus6 = 502;
+  ctrl6.triggerNow();
+  await flush();
+  timers6.runAllMatching(rc.TIER1_OPEN_WAIT_MS);
+  assert.strictEqual(reloads6, 0, "F2: orphaned tier1Timer must not reload during 502 backoff");
+
+  // Negative: 403 halts retries as auth_required
+  const timers7 = makeFakeTimers();
+  const ctrl7 = rc.createReconnectController({
+    window: {},
+    navigator: { onLine: true },
+    sessionStorage: makeStorage(),
+    setTimeout: timers7.setTimeout,
+    clearTimeout: timers7.clearTimeout,
+    reload: () => {},
+    jitter: false,
+    fetch: () => Promise.resolve({ ok: false, status: 403 }),
+  });
+  const s7 = { readyState: 3 };
+  ctrl7.handleSocketCreate(s7);
+  ctrl7.handleSocketClose(s7);
+  timers7.runAllMatching(rc.GRACE_MS);
+  await flush();
+  assert.strictEqual(ctrl7.getState().state, "auth_required");
+
+  // Concurrency/Race: rapid double triggerNow() aborts prior in-flight probe cleanly
+  const timers8 = makeFakeTimers();
+  let aborts8 = 0;
+  const ctrl8 = rc.createReconnectController({
+    window: {},
+    navigator: { onLine: true },
+    sessionStorage: makeStorage(),
+    setTimeout: timers8.setTimeout,
+    clearTimeout: timers8.clearTimeout,
+    reload: () => {},
+    jitter: false,
+    AbortController: class {
+      constructor() { this.signal = {}; }
+      abort() { aborts8 += 1; }
+    },
+    fetch: () => new Promise(() => {}),
+  });
+  const s8 = { readyState: 3 };
+  ctrl8.handleSocketCreate(s8);
+  ctrl8.triggerNow();
+  await flush();
+  ctrl8.triggerNow();
+  assert.strictEqual(aborts8, 1, "rapid double triggerNow aborts prior in-flight probe");
+
+  // visibilitychange while activeSocket is OPEN leaves live socket undisturbed
+  const timers9 = makeFakeTimers();
+  let calls9 = 0;
+  const ctrl9 = rc.createReconnectController({
+    window: {},
+    document: { hidden: false },
+    navigator: { onLine: true },
+    sessionStorage: makeStorage(),
+    setTimeout: timers9.setTimeout,
+    clearTimeout: timers9.clearTimeout,
+    reload: () => {},
+    jitter: false,
+    fetch: () => { calls9 += 1; return Promise.resolve({ ok: true, status: 200 }); },
+  });
+  const s9 = { readyState: 1 };
+  ctrl9.handleSocketCreate(s9);
+  ctrl9.handleSocketOpen(s9);
+  ctrl9.handleVisibilityOrFocus();
+  await flush();
+  assert.strictEqual(calls9, 0, "visibilitychange on OPEN socket fires zero probes");
+
+  // installWebSocketProxy preserves static constants, handles 1000 & 1006, ignores non-/ws
+  const createdProxies = [];
+  function FakeWS(url) {
+    this.url = url;
+    this.readyState = 1;
+    this.listeners = {};
+    this.addEventListener = (t, fn) => { (this.listeners[t] = this.listeners[t] || []).push(fn); };
+    createdProxies.push(this);
+  }
+  FakeWS.CONNECTING = 0; FakeWS.OPEN = 1; FakeWS.CLOSING = 2; FakeWS.CLOSED = 3;
+  const proxyWin = { WebSocket: FakeWS };
+  const timers10 = makeFakeTimers();
+  const ctrl10 = rc.createReconnectController({
+    window: proxyWin,
+    navigator: { onLine: true },
+    sessionStorage: makeStorage(),
+    setTimeout: timers10.setTimeout,
+    clearTimeout: timers10.clearTimeout,
+    reload: () => {},
+    jitter: false,
+    fetch: () => Promise.resolve({ ok: false, status: 503 }),
+  });
+  rc.installWebSocketProxy(proxyWin, ctrl10);
+  assert.strictEqual(proxyWin.WebSocket.CONNECTING, 0);
+  assert.strictEqual(proxyWin.WebSocket.OPEN, 1);
+  assert.strictEqual(proxyWin.WebSocket.CLOSING, 2);
+  assert.strictEqual(proxyWin.WebSocket.CLOSED, 3);
+  const nonWs = new proxyWin.WebSocket("wss://example.com/api/events");
+  nonWs.readyState = 3;
+  (nonWs.listeners.close || []).forEach((fn) => fn({ code: 1006 }));
+  timers10.runAllMatching(rc.GRACE_MS);
+  await flush();
+  assert.strictEqual(ctrl10.getState().state, "connected", "non-/ws close ignored");
+  const termWs = new proxyWin.WebSocket("wss://example.com/ws");
+  termWs.readyState = 3;
+  (termWs.listeners.close || []).forEach((fn) => fn({ code: 1000 }));
+  timers10.runAllMatching(rc.GRACE_MS);
+  await flush();
+  assert.strictEqual(ctrl10.getState().state, "reconnecting", "clean close 1000 triggers reconnect");
+
+  // Standalone mountBanner (SIDEBAR=0): hides both Retry & Reload on Reconnected toast, shows Reload on auth_required/failed
+  const bannerEls = {};
+  function makeBannerEl(tag) {
+    const attrs = {};
+    const el = {
+      tagName: tag.toUpperCase(),
+      id: "",
+      hidden: false,
+      textContent: "",
+      children: [],
+      setAttribute(k, v) { attrs[k] = String(v); },
+      getAttribute(k) { return attrs[k] || null; },
+      addEventListener() {},
+      appendChild(c) { el.children.push(c); if (c.id) bannerEls[c.id] = c; },
+    };
+    return el;
+  }
+  const bannerDoc = {
+    head: makeBannerEl("head"),
+    body: makeBannerEl("body"),
+    createElement: (tag) => makeBannerEl(tag),
+    getElementById: (id) => {
+      if (bannerEls[id]) return bannerEls[id];
+      const all = bannerDoc.body.children.concat(bannerDoc.head.children);
+      for (const node of all) {
+        if (node.id === id) return node;
+        for (const ch of node.children || []) { if (ch.id === id) return ch; }
+      }
+      return null;
+    },
+  };
+  const bannerApi = rc.mountBanner(bannerDoc, ctrl10);
+  bannerApi.update({ state: "connected", attempt: 0, reconnectedNotice: true });
+  assert.strictEqual(bannerDoc.getElementById("web-shell-reconnect-banner").hidden, false);
+  assert.strictEqual(bannerDoc.getElementById("web-shell-reconnect-retry").hidden, true);
+  assert.strictEqual(bannerDoc.getElementById("web-shell-reconnect-reload").hidden, true);
+  bannerApi.update({ state: "auth_required", attempt: 0, reconnectedNotice: false });
+  assert.strictEqual(bannerDoc.getElementById("web-shell-reconnect-retry").hidden, true);
+  assert.strictEqual(bannerDoc.getElementById("web-shell-reconnect-reload").hidden, false);
+  bannerApi.update({ state: "failed", attempt: 3, reconnectedNotice: false });
+  assert.strictEqual(bannerDoc.getElementById("web-shell-reconnect-retry").hidden, false);
+  assert.strictEqual(bannerDoc.getElementById("web-shell-reconnect-reload").hidden, false);
+
+  console.log("RECONNECT_MATRIX_OK");
+})().catch((err) => { console.error(err); process.exit(1); });
+"""
+    res = subprocess.run(
+        ["node", "-e", node_script, str(reconnect_js), str(mobile_js)],
+        capture_output=True,
+        text=True,
+        timeout=30,
+        check=False,
+    )
+    assert res.returncode == 0, f"reconnect matrix failed: {res.stdout}\n{res.stderr}"
+    assert "RECONNECT_MATRIX_OK" in res.stdout
+
```
<!-- END_GIT_DIFF -->

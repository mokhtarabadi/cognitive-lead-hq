# Task 505: Unified typography, Brain Chat multi-voice drafts, and Web Shell auto-reconnect

**File:** `tasks/completed/505-unified-typography-multi-voice-and-web-shell-reconnect.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-25T19:38:54Z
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
- **External Brain QA Round 3 Verdict:** `VERDICT: QA_PASSED` (2026-12-25T19:34Z; 263/263 unfiltered tests passing across `test_brain_viewer.py`, `test_web_shell.py`, `test_mcp_servers.py`, plus `check_docs_sync.py` OK).
- **External Brain Code Review Verdict:** `PO_REVIEW_PENDING` / technically `APPROVED` (2026-12-25T19:35Z; 0 blockers, 0 should-fix, 2 non-blocking nits).
- **Manager Closure Approval:** `Approved for closure` received at `2026-12-25T19:36:08Z` (`2026-12-25T20:36:08+01:00`).

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `cf54a28305a27e2ee333f1c7c9375d74a10bc75b`
<!-- END_GIT_DIFF -->

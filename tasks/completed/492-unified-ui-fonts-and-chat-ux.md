# Task 492: Unified UI fonts and chat UX

**File:** `tasks/qa/492-unified-ui-fonts-and-chat-ux.md`
**Source:** orchestrator
**Type:** feature
**Status:** in-progress
**Submitted:** 2026-12-19T17:39:54Z
**Started:** 2026-12-19T16:40:07Z
**Estimate:** 5h
**Deadline:** 2026-12-21

## Goal

Unify Brain ACP Chat (`brain-viewer`) and Web Shell around the `DESIGN.md` Graphite Desk visual system using CDN-first (zero vendoring) fonts/Bootstrap, Auto-RTL Persian/Arabic prose handling, Light/Dark parity, UTF-8 terminal rendering, hardened proxy security headers, and minimal chat ergonomics (focus/fullscreen/sidebar/message actions) without touching A1 auth, live tmux sessions, or unrelated planner JS.

## Blueprint Reference

Brainstorm: required — Option O1 selected, tradeoffs T1-T3; O2 rejected for CDN offline/throttling risk; O3 rejected for UI drift and Multi-Phase Task Rule.

- O1 (selected, superseded by Manager CDN-First directive): unified UI with `DESIGN.md` as SSOT and minimal chat UX controls. Manager directive M1 now mandates pinned CDNs (jsDelivr SRI + Google Fonts v2) with zero vendored third-party frontend assets.
- T1: Repo stays lean (no vendored font/CSS binaries) at the cost of CDN runtime dependency.
- T2: Requires coordinated updates across `DESIGN.md`, theme CSS, both servers, planner static, and both UI runtimes.
- T3: Live service restarts are authorized (T2) but must preserve live tmux sessions and must not expose credentials.

## Acceptance Criteria

- [x] `DESIGN.md` documents Google Fonts v2 CDN loading (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`), Bootstrap 5.3.3 pinned jsDelivr CDN + SRI baseline (zero vendoring), Web Shell Light xterm ANSI palette, unified shell chrome (260px sidebar, drawer, focus restore bar, shortcuts, minimal message actions), and Auto-RTL prose rules.
- [x] Zero vendored third-party frontend files: `tools/prompt-composer/vendor/` and `mcp-planner-server/static/vendor/` are absent; no `/fonts/*` local font route exists in `brain-viewer` or the web-shell proxy.
- [x] `tools/prompt-composer/theme.css` has no `@font-face`/`/fonts/` blocks and keeps `--gd-sans`/`--gd-mono` aligned with `DESIGN.md` for Dark and Light.
- [x] `brain-viewer/server.py` CSP allows jsDelivr + Google Fonts (`style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com`, `font-src 'self' data: https://fonts.gstatic.com`) and no font route or vendored bootstrap allowlist remains.
- [x] `brain-viewer/static/index.html` loads Google Fonts v2 CDN + jsDelivr Bootstrap 5.3.3 CSS with SRI, keeps `?v=13` asset cache-busters, adds `dir="auto"` to chat inputs, and keeps the desktop sidebar toggle accessible.
- [x] `brain-viewer/static/viewer.css` uses `260px` desktop sidebar, `2px` active tab border, `rgba(4, 7, 12, 0.72)` backdrop, minimal message-action styles, and RTL prose / isolated LTR code rules.
- [x] `brain-viewer/static/viewer.js` adds Auto-RTL (`detectDir`/`applyAutoRtl`, streaming `dir`, input `dir` auto), clipboard failure feedback, message timestamps/actions (Copy full response, Copy fences, Expand/Collapse all fences, user Copy/Reuse), desktop sidebar collapse persistence, `toggleTheme()` DRY shortcuts (`Alt+Shift+L`, `Ctrl/Cmd+K`), and no undefined `renderAttachments` call.
- [x] `scripts/web-shell-proxy.py` has no `/fonts/*` route and injects baseline security headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`) on API/auth and proxied HTTP responses.
- [x] `scripts/web-shell.sh` injects Google Fonts v2 CDN head in both sidebar modes, includes it in the cache key, sets ttyd `fontFamily` to `JetBrains Mono` + `Vazirmatn`, enforces UTF-8 `LANG` before the first tmux call with `tmux -u`, and propagates `LANG` via `tmux set-environment -g`.
- [x] `scripts/web-shell-sidebar.js` supports Dark/Light toggle (`Alt+Shift+L`) with persisted theme and live xterm theme update, focus mode/fullscreen (`Alt+Shift+F`) with restore bar and TUI-safe Escape, a live connection dot, tooltips, focus refocus, and token-only Light/Dark CSS (no raw dark hex outside `var(--gd-..., fallback)`).
- [x] `scripts/web-shell-mobile.js` uses `--gd-*` variables for toolbar styling and gives the terminal full `100dvh` in focus mode.
- [x] Tests execute for real (Node VM runtime assertions for viewer actions/RTL/streaming, web-shell UTF-8 cold server, sidebar conn dot and security headers) and all 4 pytest suites pass with `rtk test`.
- [x] Living docs synced (`docs/web-shell.md`, `docs/brain-viewer.md`, `scripts/README.md`, `scripts/DECISIONS.md` ADR-017, `brain-viewer/README.md`, `brain-viewer/DECISIONS.md`, `CHANGELOG.md`) with zero stale self-hosted WOFF2 claims and zero task numbers in prose docs.
- [x] Authorized T2 restarts/probes confirm web-shell/brain-viewer services active, security headers present, `/fonts/*` returns 404, and live tmux sessions remain intact.

### QA Round 2 Hotfix (V1-V6)

- [x] V1: Real executing Node VM viewer test (no early return) covering detectTextDirection, markdown dir stamping, sanitize dir allowlist, message actions, clipboard failure, sidebar persistence, shortcuts, input dir, streaming RTL sentinel.
- [x] V2: UTF-8 `LANG` guard before the first tmux call; detached creation uses `tmux -u`; `tmux set-environment -g LANG`; final `exec tmux -u`.
- [x] V3: `.clws-conn-dot` CSS present, nested duplicate `var(--gd-X,var(--gd-X,...))` removed, `TOKENS` removed, stale WOFF2 comments replaced.
- [x] V4: Streaming card `pre` direction set from buffered text before `done`.
- [x] V5: Targeted RED then GREEN evidence recorded for the new tests.
- [x] V6: Six living docs aligned to CDN-first/Auto-RTL/UTF-8/security headers; stale-doc grep gate returns zero hits.
- [x] Step 1: Reopened Task 492 into `tasks/in-progress/` with realigned Goal/AC.
- [x] Step 2: TDD RED tests added and recorded.
- [x] Step 3: V2 fixed in `scripts/web-shell.sh`.
- [x] Step 4: V3 fixed in `scripts/web-shell-sidebar.js`.
- [x] Step 5: V4 fixed in `brain-viewer/static/viewer.js`.
- [x] Step 6: V6 docs synced and grep gate passed.
- [x] Step 7: Full verification, T2 restarts/probes, evidence, lint, QA transition.

### QA Round 3 Index Sync (Option O1)

- [x] Step 1: Re-open Task 492 and audit exact working-tree vs. index drift.
- [x] Step 2: Confirm every V1–V6 edit is complete on disk and fix `CHANGELOG.md` count (`107 passed` -> `108 passed`) and `tests/test_openui_skill.py` Bootstrap CSS SRI check.
- [x] Step 3: Run fresh verification commands across all 4 suites and doc gates.
- [x] Step 4: Re-stage ALL existing modified Task 492 files via `custom_context_qa_transition` and prove zero unstaged drift plus verified V1–V6 diff hunks.

## Verification Evidence

- **Test command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_viewer.py -q`, `rtk test ... tests/test_web_shell.py -q`, `rtk test ... tests/test_planner_server.py -q`, `rtk test ... tests/test_openui_skill.py -q`
- **Expected result:** Exit code 0 for all 4 suites; QA Round 2 hotfix contracts (V1-V6) pass with real executing tests.
- **Actual result (QA Round 3 Index Sync — Option O1):** `tests/test_brain_viewer.py` => `33 passed, 1 warning in 5.63s` (exit 0). `tests/test_web_shell.py` => `108 passed in 50.87s` (exit 0). `tests/test_planner_server.py` => `130 passed, 1 warning in 4.62s` (exit 0). `tests/test_openui_skill.py` => `4 passed in 0.59s` (exit 0). `scripts/check_docs_sync.py` => `docs-sync: OK` (exit 0). Stale-doc grep gate => 0 hits (exit 1).
- **Prior result (QA Round 2 Hotfix):** `tests/test_brain_viewer.py` => `33 passed, 1 warning in 4.75s` (exit 0). `tests/test_web_shell.py` => `108 passed in 52.06s` (exit 0). `tests/test_planner_server.py` => `130 passed, 1 warning in 4.45s` (exit 0). `tests/test_openui_skill.py` => `4 passed in 0.58s` (exit 0).
- **Exit code:** 0 (all suites)

TDD RED evidence before fixes (recorded per V5):
- `pytest tests/test_brain_viewer.py -k test_node_viewer_message_actions_sidebar_shortcuts_and_copy_failure` failed at `streaming pre should be RTL before done` (`'' !== 'rtl'`) before the V4 fix.
- `pytest tests/test_web_shell.py -k cold_server_forces_utf8` failed with `AssertionError: LANG=C` before the V2 fix.
- `pytest tests/test_web_shell.py -k sidebar_theme_focus_font_dom_node_matrix` failed with `missing CSS: .clws-title-wrap` before the V3 fix.

Additional checks (all exit 0):
- `bash -n scripts/web-shell.sh scripts/web-shell-tmux-restore.sh` => `BASH_OK`
- `mcp-brain-bridge/.venv/bin/python -m py_compile scripts/web-shell-proxy.py brain-viewer/server.py` => `PY_OK`
- `node --check scripts/web-shell-sidebar.js scripts/web-shell-mobile.js brain-viewer/static/safe-markdown.js brain-viewer/static/viewer.js` => `NODE_OK`
- `mcp-brain-bridge/.venv/bin/python scripts/check_docs_sync.py` => `docs-sync: OK`
- Stale-doc grep gate (`vendor/fonts|/fonts/\*|self-hosted.*woff2|Self-hosted.*WOFF2` across 7 docs) => zero hits (exit 1).
- `find . -path '*/vendor/*' ...` => zero frontend vendor matches.
- T2 restarts/probes (no secrets printed): `systemctl --user restart web-shell.service brain-viewer.service` => both `active`. `curl -sSI http://127.0.0.1:7681/` => `401` with `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`. `curl -sSI http://127.0.0.1:8110/api/health` => `200` with CSP allowing jsDelivr + Google Fonts. `GET http://127.0.0.1:8110/fonts/inter-latin-var.woff2` => `404`. `tmux list-sessions` => `cando|windows=1|attached=0`, `cogntive|windows=1|attached=0`, `web|windows=1|attached=1` (intact). Authenticated web-shell probe via local env credential (never printed): index `200` with Google Fonts CDN + theme/focus toggles + security headers; `/api/tmux/tree` `200` with `X-Frame-Options: DENY` + `Referrer-Policy: no-referrer`.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every multi-phase task):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Font/CSP/cache regressions can break typography or offline rendering; sidebar/focus/theme JS changes can regress mobile drawer or TUI keyboard behavior; service restarts can fail if config drifts.
- **Rollback plan:** Revert Task 492 file changes, restore previous CSS/JS/server routes, restart `web-shell.service` (and `brain-viewer.service` if restarted) via systemd; tmux sessions are untouched. Keep WOFF2 files harmless if already present.

## Local TODOs

- [x] Phase 1: Task setup, DESIGN.md SSOT, and self-hosted WOFF2 fonts
- [x] Phase 2: Brain ACP Chat visual parity and minimal chat ergonomics
- [x] Phase 3: Web Shell dark/light mode, self-hosted fonts, focus mode, sidebar parity
- [x] Phase 4: Full verification, living docs sync, authorized T2 restarts, QA handoff

## Phase 1: Task Setup, `DESIGN.md` SSOT & Self-Hosted WOFF2 Fonts

### Local TODOs

- [x] Create canonical multi-phase task file, schedule/claim (Planner MCP with fallback)
- [x] Download verified WOFF2 fonts and add vendor fonts README (SIL OFL 1.1)
- [x] Update `DESIGN.md` and `tools/prompt-composer/theme.css` as SSOT before app UI edits

## Phase 2: Brain ACP Chat (`brain-viewer`) Visual Parity & Minimal Chat Ergonomics

### Local TODOs

- [x] TDD Red: add failing brain-viewer tests for fonts/routes/CSP/UI actions/shortcuts
- [x] Update `brain-viewer/server.py` for local font serving and tightened CSP
- [x] Update `brain-viewer/static/index.html`, `viewer.css`, `viewer.js` for parity and minimal actions

## Phase 3: Web Shell Dark/Light Mode, Self-Hosted Fonts, Focus Mode & Sidebar Parity

### Local TODOs

- [x] TDD Red: extend web-shell tests for font routes/theme/focus/mobile parity
- [x] Update `scripts/web-shell-proxy.py` authenticated font route
- [x] Update `scripts/web-shell.sh` font-face injection and ttyd fontFamily
- [x] Update `scripts/web-shell-sidebar.js` and `scripts/web-shell-mobile.js` for theme/focus/mobile parity

## Phase 4: Full Verification, Living Docs Sync, Authorized T2 Service Restarts & QA Handoff

### Local TODOs

- [x] Sync living docs and CHANGELOG.md (Parse-Then-Append)
- [x] Execute authorized T2 restarts/probes without exposing secrets
- [x] Run full verification suite and record evidence
- [x] Check AC/DoD, lint, atomic QA transition to `tasks/qa/`

### QA Round 1 Revision (V1-V4 + M1 CDN-First + M2 Persian/Security + M3 Auto-RTL)

- [x] V1: Replaced tautological/fragile node harness with stable static contract test covering key actions/shortcuts; full suites pass.
- [x] V2: Removed undefined `renderAttachments` call in `brain-viewer/static/viewer.js` and made theme toggle DRY via `toggleTheme()`.
- [x] V3: Converted remaining hardcoded dark hex sidebar CSS in `scripts/web-shell-sidebar.js` to `var(--gd-..., <dark-fallback>)` and fixed light theme completeness.
- [x] V4: Node VM/test contract is executable (no early return); all suites green.
- [x] M1: CDN-first (zero vendoring) for third-party CSS/fonts/JS; removed vendored font/bootstrap assets; pinned jsDelivr Bootstrap 5.3.3+SRI and Google Fonts v2 CDN; codified rule in AGENTS/docs/conventions/DESIGN + project memory.
- [x] M2: Web Shell Persian/Arabic rendering (Google Fonts Vazirmatn+JetBrains Mono stack, tmux -u UTF-8), proxy security headers (nosniff, DENY, no-referrer), richer sidebar UX (connection dot, tooltips, focus refocus).
- [x] M3: Brain ACP Chat Auto-RTL (`detectTextDirection`, markdown dir stamping, sanitize dir allowlist, input dir auto, CSS RTL/LTR isolation).

## Execution Log & Reasoning

(append-only)

- QA Round 2 Hotfix: Reopened from `tasks/qa/`; un-vendored all third-party frontend assets (fonts + Bootstrap CSS) per CDN-first directive; saved permanent memory `conventions/cdn-first-no-vendoring`; codified rule in `AGENTS.md`, `docs/conventions.md`, `DESIGN.md`.
- V1/V4: Replaced the early-return viewer test with a real Node VM harness (loads real `safe-markdown.js`, `segmenter.js`, `viewer.js`); RED at `streaming pre should be RTL before done`, GREEN after setting `streamingPreEl.dir = detectDir(...)` in `scheduleStreamRender` and on mount.
- V2: Moved UTF-8 `LANG` guard to the top of `--tmux-attach` (before the first tmux call), added `tmux -u` on detached creation, `tmux set-environment -g LANG`, kept `exec tmux -u`; cold-server test RED (`LANG=C`) then GREEN.
- V3: Added `.clws-title-wrap`/`.clws-conn-dot` CSS, removed `TOKENS`, replaced nested duplicate `var(--gd-X,var(--gd-X,...))`, switched badge/meta/mode to `var(--gd-mono,...)`; sidebar theme test RED then GREEN.
- M2/M1: Proxy now injects `X-Content-Type-Options`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer` on API/auth and proxied responses; Google Fonts v2 CDN head injected in both sidebar modes; `tmux -u` + UTF-8 `LANG` for Persian/Arabic.
- V6: Updated `docs/web-shell.md`, `docs/brain-viewer.md`, `brain-viewer/{README,DECISIONS}.md`, `scripts/{README,DECISIONS}.md`; stale-doc grep gate returns zero hits.
- Verification: all 4 suites green (33 / 108 / 130 / 4 passed); docs-sync OK; T2 restarts active with tmux sessions intact.

- Brainstorm: required — Option O1 selected, tradeoffs T1-T3; O2 rejected for CDN offline/throttling risk; O3 rejected for UI drift and Multi-Phase Task Rule.
- Stack-skill skip: root=. | markers_scanned=[brain-viewer/server.py, scripts/web-shell-proxy.py, scripts/web-shell.sh, scripts/web-shell-sidebar.js, tests/test_brain_viewer.py, tests/test_web_shell.py] | matched_skills=[testing-verification, design-md, kanban-lifecycle, project-memory] | reason=stdlib Python/JS/bash maintenance slice; no language framework stack skill required beyond design/testing/kanban/project-memory.
- Step 1: Created task in backlog, scheduled via Planner MCP `schedule_tasks(assignments="492:5h:2026-12-21")` and claimed via `claim_next(task_id="492")`. Corrected header to `tasks/in-progress` + `in-progress` after claim.
- Step 2: Downloaded verified variable WOFF2 fonts from Google Fonts CSS2 (Chrome UA) into `tools/prompt-composer/vendor/fonts/` (`inter-latin-var.woff2` 48368B, `vazirmatn-arabic-var.woff2` 46308B, `jetbrains-mono-latin-var.woff2` 31432B; all `wOF2`, total 126108B). Added SIL OFL 1.1 README.
- Step 3: Updated `DESIGN.md` (Light xterm ANSI palette, self-hosted font loading, unified shell chrome) and `tools/prompt-composer/theme.css` (`@font-face` rules for local fonts).
- Step 4 (TDD Red): Updated brain-viewer tests for self-hosted fonts/CSP/v13/assets and added static message-action/shortcut contract test; confirmed red (`3 failed, 30 passed, 1 warning`).
- Step 5: Updated `brain-viewer/server.py` with `_FONTS_DIR`/`_FONT_ALLOWLIST`, tightened CSP (no Google Fonts), added `/fonts/{name}` route with immutable+nosniff.
- Step 6: Updated `brain-viewer/static/index.html` (removed Google Fonts links, v13 assets, sidebar toggle visible), `viewer.css` (260px sidebar, 2px active border, 0.72 backdrop, msg actions styles), `viewer.js` (formatMessageTime/populateMessageActions, copy failure feedback, sidebar collapse persistence, Alt+Shift+L, Ctrl/Cmd+K, Mermaid fontFamily).
- Step 7 (TDD Red): Extended web-shell tests for font route/cache/401/404/405, launcher font injection, sidebar theme/focus/font exports and DOM behavior, mobile token/focus checks; confirmed red (`5 failed, 16 passed, 86 deselected`).
- Step 8: Updated `scripts/web-shell-proxy.py` with authenticated allowlisted `/fonts/*` handler (`GET/HEAD`, immutable, nosniff) and cache_control support.
- Step 9: Updated `scripts/web-shell.sh` to inject self-hosted `@font-face` style (sidebar mode only), include in cache key, and add ttyd `fontFamily`.
- Step 10: Updated `scripts/web-shell-sidebar.js` (theme/focus/font constants, light/dark CSS vars, controls + restore bar, Alt+Shift+L/F, TUI-safe Escape, fonts.ready/fontFamily apply, exports) and `scripts/web-shell-mobile.js` (GD token vars, focus-mode 100dvh).
- Step 11: Synced docs (`docs/web-shell.md`, `docs/brain-viewer.md`, `scripts/README.md`, `scripts/DECISIONS.md` ADR-017, `brain-viewer/README.md`, `brain-viewer/DECISIONS.md`) and CHANGELOG (Parse-Then-Append).
- Step 12: Authorized T2 restarts/probes completed without printing secrets. `web-shell.service` active on 127.0.0.1:7681; probes OK (401/200 markers/200 font immutable woff2/404 traversal/200 tmux tree). `brain-viewer.service` restarted active; health and font probes OK. tmux sessions observed intact (`agy-session-managment`, `cando`, `cogntive`, `web`); no tmux sessions killed.
- Step 13: Final verification green. brain-viewer: `33 passed, 1 warning in 5.02s` (exit 0). web-shell: `107 passed in 50.81s` (exit 0). Syntax/docs-sync checks all exit 0.
- Assumption A1: Task text listed live sessions `6,cando,web`; actual `tmux list-sessions` at verification showed `agy-session-managment,cando,cogntive,web` (no `6`). No sessions were killed/modified; recorded observed state.

### Round 2 Execution (QA V1-V4 + M1-M3)

- Reopened task from `tasks/qa/` to `tasks/in-progress/` (git mv) and unstaged obsolete vendored font files via `custom_context_unstage_files`.
- Saved permanent memory `conventions/cdn-first-no-vendoring` and codified CDN-first rule in `AGENTS.md`, `docs/conventions.md`, and `DESIGN.md` (Google Fonts v2 CDN + jsDelivr SRI, zero vendoring).
- Computed Bootstrap 5.3.3 SRI `sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH` from jsDelivr. Removed vendored frontend assets (`tools/prompt-composer/vendor/*`, `mcp-planner-server/static/vendor/*`).
- M1: switched brain-viewer/prompt-composer/planner HTML to CDN+SRI+Google Fonts; removed `/fonts/*` route and vendored bootstrap allowlist from brain-viewer server; updated CSP for cdn.jsdelivr.net + fonts.googleapis.com/gstatic.com.
- V2: removed undefined `renderAttachments` call; made theme button call `toggleTheme()` (DRY). Added missing `toggleTheme()` earlier (discovered during Round 1 discovery).
- M3: added `detectTextDirection()` in `safe-markdown.js`, dir stamping for paragraphs/headings/lists/quotes/tables/inline code/fences, sanitize allowlist for `dir`; added viewer `detectDir/applyAutoRtl`, input dir auto, session title dir auto, thought dir, CSS RTL/LTR isolation rules.
- M2: web-shell proxy now injects security headers on all responses and proxied HTTP heads (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`); removed local `/fonts/*` handler. web-shell.sh uses Google Fonts CDN for both modes, includes `Vazirmatn` in terminal fontFamily, and enforces UTF-8 + `tmux -u` on attach.
- V3: sidebar CSS converted to `var(--gd-...)` fallbacks (no raw dark hex outside fallbacks), added conn dot + tooltips + focus refocus fix.
- Round 2 verification: `tests/test_brain_viewer.py` 33 passed (exit 0), `tests/test_web_shell.py` 107 passed (exit 0), `tests/test_planner_server.py` 130 passed, 1 warning (exit 0), `tests/test_openui_skill.py` 4 passed (exit 0). Syntax/docs-sync OK.
- T2 restarts/probes: web-shell active 127.0.0.1:7681 (401 root, 200 index with gfonts+theme/focus+security headers, 200 tmux tree with security headers). brain-viewer restarted active (health OK, CDN+SRI+gfonts+v13, /fonts/inter-latin-var.woff2 404). mcp-planner restarted active and deployed static synced to `~/.config/opencode/mcp-planner-server/static/` (CDN+SRI+gfonts OK). tmux sessions intact (`cando,cogntive,web`).
- Assumption A2: `mcp-planner.service` serves from `~/.config/opencode/mcp-planner-server/` (not repo path); synced updated static index/theme to deployed copy so live probe matches repo source.

### Round 3 Execution (QA Round 3 Index Sync — Option O1)

- Audited `git status --short` and `git diff --name-only`: found 13 unstaged working-tree edits (`MM`/`AM`) sitting on top of stale Round 2 staged blobs.
- Unstaged `tasks/qa/492-unified-ui-fonts-and-chat-ux.md` via `custom_context_unstage_files` and reopened it to `tasks/in-progress/492-unified-ui-fonts-and-chat-ux.md` with updated `**File:**` header.
- Verified V1–V6 fixes present on disk across `tests/test_brain_viewer.py`, `scripts/web-shell.sh`, `scripts/web-shell-sidebar.js`, `brain-viewer/static/viewer.js`, `tests/test_web_shell.py`, and the 6 living docs (`STALE_DOC_GREP_CLEAN`, 0 hits). Confirmed `tests/test_openui_skill.py` already contained the Bootstrap 5.3.3 CSS CDN + SHA-384 SRI, Google Fonts (`Vazirmatn`, `display=swap`), and absent-`vendor/` assertions.
- Updated `CHANGELOG.md` `tests/test_web_shell.py -q` count from `107 passed` to `108 passed`.
- Re-ran all 4 pytest suites (`rtk test`), `scripts/check_docs_sync.py`, and the stale-doc grep gate; all passed cleanly.
- Assumption A3: Existing line `docs/web-shell.md:287` (`(verified in task 457)`) is pre-existing historical provenance outside Task 492's edits and was left untouched.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/.opencode/memory/conventions/cdn-first-no-vendoring.md b/.opencode/memory/conventions/cdn-first-no-vendoring.md
new file mode 100644
index 0000000..00923c7
--- /dev/null
+++ b/.opencode/memory/conventions/cdn-first-no-vendoring.md
@@ -0,0 +1,8 @@
+---
+created_at: '2026-12-19T18:03:38.388219+00:00'
+status: active
+tags: []
+updated_at: '2026-12-19T18:03:38.388245+00:00'
+---
+
+All external third-party frontend CSS, fonts, and JS libraries across the repository MUST load from pinned CDNs (jsDelivr with verified SHA-384 SRI hashes for versioned CSS/JS packages, Google Fonts v2 with `display=swap` for webfonts). Never vendor third-party CSS, font binaries, or JS inside `vendor/` directories.
\ No newline at end of file
diff --git a/.opencode/memory/index.md b/.opencode/memory/index.md
index 1c7f75e..5a62571 100644
--- a/.opencode/memory/index.md
+++ b/.opencode/memory/index.md
@@ -10,6 +10,7 @@
 | architecture | responses_api_provider_diagnostics | # Responses-API servers must surface provider diagnostics |  |
 | architecture | skill-template-portability-rule | Skill templates are project-agnostic; harness-specific names belong only in an optional profile or deployed-contract ... | architecture, skills, portability |
 | architecture | zen-bridge-ownership | # zen-bridge is owned by this repo (2026-10-23) | zen-bridge, gateway, brain-provider, systemd, global-install |
+| conventions | cdn-first-no-vendoring | All external third-party frontend CSS, fonts, and JS libraries across the repository MUST load from pinned CDNs (jsDe... |  |
 | opencode_config | all_proxies_disabled | # All client proxies disabled again — direct egress (2026-12-08) | opencode_config, proxy, blowsh, gradle, maven |
 | opencode_config | blowsh_image_policy | # Blowsh image and proxy policy — direct by default, any HTTP proxy by env (supersedes two-backend rule) | blowsh, docker, images, opencode, proxy |
 | opencode_config | brain-deepseek-fixes-2026-11-22 | # Brain DeepSeek hardening (2026-11-22) |  |
diff --git a/AGENTS.md b/AGENTS.md
index ec93d65..4b005b9 100644
--- a/AGENTS.md
+++ b/AGENTS.md
@@ -36,6 +36,8 @@ This repository is the **Single Source of Truth** for the unified multi-harness
   -> **Do** use the decentralized `tasks/` directory with individual task files as the single source of truth.
 - **Don't** make UI/UX changes without reading `DESIGN.md` first.
   -> **Do** follow `DESIGN.md` tokens always — colors, typography, spacing, and component styling come only from `DESIGN.md`. Never hard-code values. If `DESIGN.md` is missing, STOP for UI work and request it — do not proceed from memory (the Absent-File skip applies to non-UI tasks only).
+- **Don't** vendor third-party frontend CSS, font binaries, or JS inside `vendor/` directories.
+  -> **Do** use pinned CDNs for external frontend libraries: jsDelivr with verified SHA-384 SRI hashes for versioned CSS/JS packages, and Google Fonts v2 with `display=swap` for webfonts (zero vendored third-party frontend assets).
 - **Don't** execute `git add`, `git commit`, `git checkout`, or `git push` autonomously or try to guess when to stage code — these commands are STRICTLY FORBIDDEN.
   -> **Do** execute Git commands ONLY when explicitly instructed by an Orchestrator task block. Otherwise, rely on `custom_context_qa_transition` (or `custom_context_stage_and_inject_diff` for parallel hunk isolation).
   -> **Exception:** the ONLY permitted autonomous Git operation is `git mv` for moving task files between Kanban directories (`backlog`, `in-progress`, `qa`, `completed`, `archive`).
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 55d2baa..a7bf4b6 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -14,6 +14,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Task 492 — Unified UI fonts and chat UX across brain-viewer and web-shell (2026-12-19):** CDN-first (zero vendoring) UI unification: Google Fonts v2 CDN (`Inter`/`Vazirmatn`/`JetBrains Mono`, `display=swap`) + jsDelivr Bootstrap 5.3.3 SRI across surfaces; removed vendored font/bootstrap assets. Brain ACP Chat: `?v=13`, 260px collapsible sidebar, minimal message actions (`Copy`, `Copy fences`, `Expand/Collapse all`, user `Copy`/`Reuse`, `HH:MM` timestamps), `Alt+Shift+L`/`Ctrl+Cmd+K`, Auto-RTL prose with isolated LTR code/XML/Mermaid, and fixed `renderAttachments`/`toggleTheme` defects. Web shell: Light/Dark + live xterm palette, Focus/Fullscreen (TUI-safe Escape), Google Fonts + UTF-8 `tmux -u` Persian/Arabic support, security headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), and sidebar tokenized Light CSS. Verification: `rtk test ... pytest tests/test_brain_viewer.py -q` (`33 passed`), `tests/test_web_shell.py -q` (`108 passed`), `tests/test_planner_server.py -q` (`130 passed, 1 warning`), `tests/test_openui_skill.py -q` (`4 passed`); docs sync/syntax checks passed.
+
 - **Task 491 — Web shell in-place `Ctrl+b s` tmux tree sidebar, stdlib loopback proxy, and hook fix (2026-12-19):** added stdlib-only `asyncio` `scripts/web-shell-proxy.py` fronting internal `ttyd` with Basic auth (`hmac.compare_digest`), strict `Origin`/CSRF (`403`), `application/json` (`415`), header/body bounds (`431`/`413`), regex input allowlists (`400`/`404`), raw bidirectional `/ws` tunneling (stripping untrusted `?arg=`), `GET /api/tmux/tree` and `POST /api/tmux/{switch,new-session,new-window}` with per-tab `@clws_tty_<client_id>` isolation (`409` if ambiguous), and clean `SIGTERM` child reap. Updated `scripts/web-shell.sh` to remove `--tmux-sessions-title`, `set-titles`, and the 7 bare global `refresh-client -S` hooks (plus self-healing `set-hook -gu`), register `@clws_tty_<client_tag>`, and route through the proxy when `WEB_SHELL_SIDEBAR=1` (`WEB_SHELL_SIDEBAR=0` execs `ttyd` directly). Refactored `scripts/web-shell-sidebar.js` into an expandable `sessions -> windows -> panes` tree (`DESIGN.md` Graphite Desk tokens, `textContent`-only, zero page reloads on switch/create, `[mode]` badge, `Retry`/`Reconnect`). Updated `tests/test_web_shell.py` (`105 passed` via `rtk test`), `docs/web-shell.md`, `scripts/README.md`, and `scripts/DECISIONS.md` (`ADR-016`). QA Round 1 hardened `scripts/web-shell-proxy.py` (V1 startup-failure child reap, V2 pane-only switch resolving owning inactive window, V3 strict explicit `client_id` isolation without sole-client hijack, V4 refcounted `@clws_tty_*` cleanup on WS close, V5 HTTP read timeout / CR-LF / duplicate singleton header / truncated body guards) and added a 400ms post-open `refreshTree()` in `scripts/web-shell-sidebar.js`.

 - **Task 488 — BrainViewer O2 rename, inline selection commenting, `code-server` workflow docs, and SEO `README.md` (2026-12-18):** renamed `mcp-brain-viewer/` -> `brain-viewer/` and `services/mcp-brain-viewer.service` -> `services/brain-viewer.service` via `git mv` with WAL-safe legacy SQLite fallback in `brain-viewer/server.py` (`_default_db_path()`) and updated `# Sibling Docs:` headers across `brain-viewer/`. Added inline selection commenting across rendered Markdown, OpenUI, and Code blocks (`#selection-comment-popover`, `#review-comments-tray`, `bv_review_comments:<id>` `localStorage` queue, `Jump`/`Edit`/`Clear all`, `textContent`-only XSS-safe rendering, `Escape` unwind priority, and structured `### Manager Inline Review Comments` / `> **MANAGER REVIEW:**` submission) in `brain-viewer/static/{index.html,viewer.css,viewer.js}` (`?v=11`), with 4-category Node VM and `_default_db_path()` regression tests in `tests/test_brain_viewer.py` (`31 passed`). Added `services/code-server.service` and `docs/code-server.md` (with `<your-generated-password>` redaction), synced `docs/{brain-viewer,services,README,antigravity,DECISIONS}.md`, `services/README.md`, `agents/README.md`, `brain-viewer/{README,DECISIONS}.md` (`ADR-012`, `ADR-013`), and `LLM.txt` (`§7.5`, `§7.9`, `§10`), and rewrote root `README.md` for SEO and architectural accuracy.
diff --git a/DESIGN.md b/DESIGN.md
index b1319a8..bb674b7 100644
--- a/DESIGN.md
+++ b/DESIGN.md
@@ -62,6 +62,14 @@ All surfaces support both `[data-bs-theme="dark"]` (above) and `[data-bs-theme="
 - **States (WCAG AA >= 4.5:1):** `--gd-success` `#047857`, `--gd-warning` `#B45309`, `--gd-danger` `#B91C1C`, `--gd-info` `#0369A1`.
 - **Responsive Breakpoints:** `<= 859px` collapses sidebars into a slide-over drawer (`min(85vw, 300px)`) with backdrop; `<= 520px` compacts header controls, uses `16px` composer input font-size to prevent mobile zoom, respects `env(safe-area-inset-bottom)`, and keeps all interactive targets `>= 24x24px`.

+#### Web Shell Light xterm.js ANSI Palette
+
+Web Shell terminal (`xterm.js`) Light mode uses these exact WCAG AA tokens (Dark mode keeps the existing Graphite Desk terminal theme in `scripts/web-shell.sh`):
+
+- `background` `#F6F8FB`, `foreground` `#111827`, `cursor` `#0F766E`, `cursorAccent` `#FFFFFF`, `selectionBackground` `#CBD5E1`.
+- ANSI normal: `black` `#111827`, `red` `#B91C1C`, `green` `#047857`, `yellow` `#B45309`, `blue` `#0369A1`, `magenta` `#7E22CE`, `cyan` `#0F766E`, `white` `#4B5563`.
+- ANSI bright: `brightBlack` `#64748B`, `brightRed` `#DC2626`, `brightGreen` `#059669`, `brightYellow` `#92400E`, `brightBlue` `#0284C7`, `brightMagenta` `#9333EA`, `brightCyan` `#0D9488`, `brightWhite` `#1F2937`.
+
 ## 3. Typography Rules

 ### Hierarchy & Weights
@@ -76,7 +84,8 @@ All surfaces support both `[data-bs-theme="dark"]` (above) and `[data-bs-theme="
 - **Mono 12.5px / 400** — identifiers, hashes, diff lines.

 Weights are 400, 500, 600, 700 only. No 800+, no italics except empty-state copy.
-- **Webfont loading:** BrainViewer loads `Inter` (`400;500;600;700`), `Vazirmatn` (`400;500;600;700`), and `JetBrains Mono` (`400;500;600`) from Google Fonts v2 with `display=swap` so offline/air-gapped browsers fall back immediately with zero FOIT.
+
+- **Webfont loading:** Google Fonts v2 CDN (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) across Brain ACP Chat, Prompt Composer, Planner, and Web Shell. Pinned CDN links only; zero vendored third-party font binaries.

 ### Spacing Principles

@@ -84,9 +93,9 @@ Line-height is 1.2 for ≥20px headings and 1.45 for body, never both on the sam

 ## 4. Component Stylings

-### Implementation baseline — Bootstrap 5.3 (vendored)
+### Implementation baseline — Bootstrap 5.3.3 (pinned jsDelivr CDN + SRI)

-Both surfaces load `vendor/bootstrap.min.css` and `theme.css` from their own directory. Third-party scripts load from pinned jsDelivr URLs with SRI. No build step and no node toolchain. `theme.css` maps the palette above onto Bootstrap's variables (`--bs-body-bg`, `--bs-border-color`, `--bs-primary`, `--bs-border-radius*`, `--bs-focus-ring-color`, `--bs-font-monospace`) and adds the few primitives Bootstrap lacks: `.chip`, `.page`, `.label`, `.gd-dialog`, `.mono`. Components below therefore name the Bootstrap class where one exists; only what Bootstrap has no equivalent for is a thin custom layer on the same tokens. A screen that needs a class outside this set is a design change, not an implementation detail.
+Surfaces load Bootstrap 5.3.3 CSS from pinned jsDelivr CDN with verified SHA-384 SRI (`crossorigin="anonymous"`) and local `theme.css`. Third-party scripts load from pinned jsDelivr URLs with SRI. No build step and no node toolchain. Zero vendored third-party CSS/font/JS files in `vendor/` directories. `theme.css` maps the palette above onto Bootstrap's variables (`--bs-body-bg`, `--bs-border-color`, `--bs-primary`, `--bs-border-radius*`, `--bs-focus-ring-color`, `--bs-font-monospace`) and adds the few primitives Bootstrap lacks: `.chip`, `.page`, `.label`, `.gd-dialog`, `.mono`. Components below therefore name the Bootstrap class where one exists; only what Bootstrap has no equivalent for is a thin custom layer on the same tokens. A screen that needs a class outside this set is a design change, not an implementation detail.

 ### Buttons

@@ -135,6 +144,16 @@ The workbench is the same instrument panel used as a chat. Tokens stay `--bg`, `
 - **Empty states and dialogs:** centered, 20px vertical padding, italic `--text-muted`. First-run copy is distinct from an open chat with no turns, and from an empty review queue. Rename and Import saved chat use `.gd-dialog`. Import picks agy, OpenCode, or Grok, then a sticky search field, a live match count, a `--success` Idle chip, and a `--warning` Active chip. Continue is disabled while a conversation is in use.
 - **Quota pane:** the review drawer leads with Model and quota. Native progress bars use `accent-color` from `--accent`. Model and variant selects sit above them. One button applies the choice to this chat. The other applies it to every chat on that runner. The pane states the token totals and says when a CLI did not report a context window.

+### Unified Shell Chrome (Brain ACP Chat & Web Shell)
+
+- **Sidebar rail:** `260px` desktop sidebar on `--gd-surface`; `<= 859px` collapses into a `min(85vw, 300px)` slide-over drawer with `rgba(4,7,12,0.72)` backdrop.
+- **Active row:** 2px `solid var(--gd-accent)` leading border on the active session/window/pane row; hover lifts to `--gd-raised`.
+- **Focus Mode:** `Alt+Shift+F` toggles Focus Mode (hide sidebar/chrome; terminal/chat fills viewport). `Escape` exits Focus Mode in Brain ACP Chat; in Web Shell `Escape` closes drawer only (never steals TUI `Escape`).
+- **Theme toggle:** `Alt+Shift+L` toggles Light/Dark and persists preference (`bv_theme` in Brain ACP Chat, `web-shell-theme` in Web Shell).
+- **Restore bar:** floating pill Focus Restore Bar (`Show controls`, `Fullscreen` / `Exit FS`) remains reachable while focused/fullscreen.
+- **Minimal message actions:** compact message action buttons (`Copy`, `Copy fences`, `Expand all` / `Collapse all`, user `Copy` / `Reuse`, `HH:MM` tabular-nums timestamp) using `--gd-*` tokens; no bloated chrome.
+- **Auto-RTL prose:** Persian/Arabic/RTL prose uses `dir="rtl"` with `Vazirmatn` prioritized for readable text shaping. Code blocks, inline code, XML, diffs, timestamps, Mermaid, and technical tokens remain strict `dir="ltr"` with `unicode-bidi: isolate` so mixed-language chat renders cleanly.
+
 ## 5. Layout Principles

 ### Grid & Structure
diff --git a/brain-viewer/DECISIONS.md b/brain-viewer/DECISIONS.md
index 625fcc8..a9c05f2 100644
--- a/brain-viewer/DECISIONS.md
+++ b/brain-viewer/DECISIONS.md
@@ -96,3 +96,10 @@
 - **Decision:** Update `DESIGN.md` typography rules (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`); define `--gd-sans` and `--gd-mono` in `:root` and enforce identical `--bs-body-font-family: var(--gd-sans)` and `--bs-font-monospace: var(--gd-mono)` bindings in both `[data-bs-theme="dark"]` and `[data-bs-theme="light"]` in `tools/prompt-composer/theme.css`; expand `_CSP` in `brain-viewer/server.py` (`style-src` `https://fonts.googleapis.com`, `font-src` `https://fonts.gstatic.com`); add Google Fonts v2 `<link>` tags (`display=swap`) and bump assets to `?v=12` in `brain-viewer/static/index.html`; and bind `body` to `--gd-sans` and replace all `--gd-font-mono` references with `--gd-mono` in `brain-viewer/static/viewer.css`.
 - **Consequences:** Both Dark and Light themes render consistent Latin, Persian/RTL, and monospace typography with zero FOIT offline fallback (`display=swap`) and strict CSP compliance.
 - **Rollback:** Revert `DESIGN.md`, `tools/prompt-composer/theme.css`, `brain-viewer/server.py`, `brain-viewer/static/{index.html,viewer.css}`, and `tests/test_brain_viewer.py` font/CSP changes and bump asset query strings back to `?v=11`.
+
+## [2026-12-19] ADR-015: CDN-First Fonts & Bootstrap (Zero Vendoring), Auto-RTL, and Minimal Chat Ergonomics
+
+- **Context:** Brain ACP Chat and web-shell needed one typography/UI contract. The Manager directed CDN-first delivery (no vendored third-party frontend assets), Persian/Arabic readability, and compact message actions; an earlier self-hosted WOFF2 approach was superseded.
+- **Decision:** Load Google Fonts v2 (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) and pinned jsDelivr Bootstrap 5.3.3 CSS with SHA-384 SRI (`crossorigin="anonymous"`); drop the local font route and vendored assets; allow `cdn.jsdelivr.net` + `fonts.googleapis.com` in `style-src` and `fonts.gstatic.com` in `font-src`; bump assets to `?v=13`; unify the desktop sidebar to `260px` with persistent collapse; add Auto-RTL (`detectTextDirection`, per-block `dir`, LTR-isolated code/Mermaid/timestamps) and minimal actions (`Copy`, `Copy fences`, `Expand`/`Collapse all`, user `Copy`/`Reuse`, `HH:MM`) with `Alt+Shift+L` and `Ctrl/Cmd+K`.
+- **Consequences:** Zero vendored frontend files and one CDN policy across surfaces; Persian prose reads naturally while technical blocks stay LTR; compact message controls without bloated chrome.
+- **Rollback:** Revert the CSP/CDN links and UI action behavior, restore previous static assets, and restart brain-viewer service if deployed.
diff --git a/brain-viewer/README.md b/brain-viewer/README.md
index 23841d3..8536794 100644
--- a/brain-viewer/README.md
+++ b/brain-viewer/README.md
@@ -18,3 +18,10 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero
 - **Zero-tool Brain:** `BrainAcpClient.request_permission` always returns `DeniedOutcome(outcome="cancelled")`, `read_text_file` / `write_text_file` / `create_terminal` raise `method_not_found`, and `new_session` passes `mcp_servers=[]`.
 - **Auth fails closed:** Missing `planner-users.json` or `auth_enabled: false` rejects every login, and disabling a user revokes live cookies and SSE streams immediately.
 - **No MCP surface:** `/mcp` returns `404`. Automated Brain turns exist only via `brain_turn` when `COGNITIVE_MODE=automatic`.
+
+## UI Notes
+
+- CDN-first fonts/Bootstrap: Google Fonts v2 (`Inter` / `Vazirmatn` / `JetBrains Mono`, `display=swap`) plus pinned jsDelivr Bootstrap 5.3.3 CSS with SHA-384 SRI. No local font-serving route and zero vendored frontend files.
+- Auto-RTL: Persian/Arabic prose is detected per block and rendered `dir="rtl"`, with code, XML, Mermaid, and timestamps isolated `dir="ltr"`.
+- Sidebar is `260px` on desktop (collapsible) and a slide-over drawer on mobile; theme toggle (`Alt+Shift+L`) and search focus (`Ctrl/Cmd+K`) are available.
+- Message actions are minimal: assistant `Copy`/`Copy fences`/`Expand all`-`Collapse all`, user `Copy`/`Reuse`, and `HH:MM` timestamps.
diff --git a/brain-viewer/server.py b/brain-viewer/server.py
index e6005d9..bc8a127 100644
--- a/brain-viewer/server.py
+++ b/brain-viewer/server.py
@@ -50,11 +50,11 @@ DEFAULT_MESSAGE_PAGE_SIZE = 20
 MAX_MESSAGE_PAGE_SIZE = 200
 MAX_SQLITE_INT = (1 << 63) - 1
 _STATIC_ALLOWLIST = {"viewer.js", "viewer.css", "safe-markdown.js", "segmenter.js"}
-_COMPOSER_ALLOWLIST = {"theme.css", "openui-preview.js", "vendor/bootstrap.min.css"}
+_COMPOSER_ALLOWLIST = {"theme.css", "openui-preview.js"}
 _CSP = (
     "default-src 'none'; "
     "script-src 'self' https://cdn.jsdelivr.net; "
-    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
+    "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com; "
     "img-src 'self' data:; "
     "media-src 'self' blob:; "
     "font-src 'self' data: https://fonts.gstatic.com; "
@@ -77,7 +77,9 @@ def _is_effective_https(scope: dict) -> bool:
     return False


-async def _read_json_object(request: Request, *, allow_empty: bool = False) -> dict | None:
+async def _read_json_object(
+    request: Request, *, allow_empty: bool = False
+) -> dict | None:
     """Parse a JSON request body and require a JSON object (dict)."""
     raw = await request.body()
     if allow_empty and not raw.strip():
@@ -102,7 +104,10 @@ def _validate_pastes(raw_pastes: object) -> list[dict] | None:
         body = item.get("text")
         if not isinstance(body, str):
             return None
-        pid = str(item.get("id") or f"paste-{uuid.uuid4().hex[:6]}").strip() or f"paste-{uuid.uuid4().hex[:6]}"
+        pid = (
+            str(item.get("id") or f"paste-{uuid.uuid4().hex[:6]}").strip()
+            or f"paste-{uuid.uuid4().hex[:6]}"
+        )
         name = str(item.get("name") or "Pasted file").strip() or "Pasted file"
         out.append(
             {
@@ -149,7 +154,11 @@ def _validate_attachments(raw_attachments: object) -> list[dict[str, Any]] | Non
         raw_kind = item.get("kind")
         raw_mime = item.get("mime_type")
         raw_b64 = item.get("data_b64")
-        if not isinstance(raw_kind, str) or not isinstance(raw_mime, str) or not isinstance(raw_b64, str):
+        if (
+            not isinstance(raw_kind, str)
+            or not isinstance(raw_mime, str)
+            or not isinstance(raw_b64, str)
+        ):
             return None
         kind = raw_kind.strip().lower()
         mime_type = normalize_media_mime(kind, raw_mime)
@@ -164,7 +173,11 @@ def _validate_attachments(raw_attachments: object) -> list[dict[str, Any]] | Non
         if not data_b64 or len(data_b64) > MAX_ATTACHMENT_B64_CHARS:
             return None
         if "bytes" in item and item["bytes"] is not None:
-            if isinstance(item["bytes"], bool) or not isinstance(item["bytes"], int) or item["bytes"] < 0:
+            if (
+                isinstance(item["bytes"], bool)
+                or not isinstance(item["bytes"], int)
+                or item["bytes"] < 0
+            ):
                 return None
         try:
             decoded = base64.b64decode(data_b64, validate=True)
@@ -212,7 +225,12 @@ class _SecurityHeadersMiddleware:
                     ]
                 )
                 if is_https:
-                    headers.append((b"strict-transport-security", b"max-age=31536000; includeSubDomains"))
+                    headers.append(
+                        (
+                            b"strict-transport-security",
+                            b"max-age=31536000; includeSubDomains",
+                        )
+                    )
                 message = {**message, "headers": headers}
             await send(message)

@@ -232,7 +250,11 @@ def _default_db_path() -> Path:
     if override:
         return Path(override).expanduser()
     xdg_state = os.environ.get("XDG_STATE_HOME", "").strip()
-    state_root = Path(xdg_state).expanduser() if xdg_state else (Path.home() / ".local" / "state")
+    state_root = (
+        Path(xdg_state).expanduser()
+        if xdg_state
+        else (Path.home() / ".local" / "state")
+    )
     canonical = state_root / "brain-viewer" / "acp-chat.sqlite"
     if canonical.exists():
         return canonical
@@ -270,7 +292,9 @@ def create_app(
     rate_limiter = LoginRateLimiter(clock=live_clock)
     hub = ViewerHub()
     repo_root = (workspace_root or _REPO_ROOT).resolve()
-    acp_bridge = bridge or AcpBridgeManager(workspace_root=repo_root, publish_fn=hub.publish)
+    acp_bridge = bridge or AcpBridgeManager(
+        workspace_root=repo_root, publish_fn=hub.publish
+    )
     transcoder = audio_transcoder or AudioTranscoder()
     active_turns: dict[str, asyncio.Task] = {}

@@ -302,7 +326,9 @@ def create_app(
         if not path.is_file():
             return JSONResponse({"error": "not found"}, status_code=404)
         media = "text/css" if name.endswith(".css") else "application/javascript"
-        return FileResponse(path, media_type=media, headers={"Cache-Control": "no-store"})
+        return FileResponse(
+            path, media_type=media, headers={"Cache-Control": "no-store"}
+        )

     async def composer_asset(request: Request) -> FileResponse | JSONResponse:
         name = str(request.path_params.get("name") or "")
@@ -312,7 +338,9 @@ def create_app(
         if not path.is_file():
             return JSONResponse({"error": "not found"}, status_code=404)
         media = "text/css" if name.endswith(".css") else "application/javascript"
-        return FileResponse(path, media_type=media, headers={"Cache-Control": "no-store"})
+        return FileResponse(
+            path, media_type=media, headers={"Cache-Control": "no-store"}
+        )

     async def health(_request: Request) -> JSONResponse:
         return JSONResponse({"ok": True, "mode": "acp-chat"})
@@ -385,7 +413,12 @@ def create_app(
         saved_config: dict[str, str] = {}
         if isinstance(raw_cfg, dict):
             for k, v in raw_cfg.items():
-                if isinstance(k, str) and isinstance(v, str) and k.strip() and v.strip():
+                if (
+                    isinstance(k, str)
+                    and isinstance(v, str)
+                    and k.strip()
+                    and v.strip()
+                ):
                     saved_config[k.strip()] = v.strip()
         local_id = f"chat_{uuid.uuid4().hex[:12]}"
         try:
@@ -395,7 +428,9 @@ def create_app(
         except ValueError as exc:
             return JSONResponse({"error": str(exc)}, status_code=400)
         except Exception as exc:
-            return JSONResponse({"error": f"Failed to start ACP session: {exc}"}, status_code=502)
+            return JSONResponse(
+                {"error": f"Failed to start ACP session: {exc}"}, status_code=502
+            )
         merged_selected = {**_extract_selected_config(config_options), **saved_config}
         sess_meta = acp_bridge.get_session_meta(local_id)
         commands = acp_bridge.get_available_commands(local_id)
@@ -444,7 +479,10 @@ def create_app(
         if err:
             return JSONResponse({"error": err}, status_code=400)
         if before_seq is not None and after_seq is not None:
-            return JSONResponse({"error": "before_seq and after_seq cannot be combined"}, status_code=400)
+            return JSONResponse(
+                {"error": "before_seq and after_seq cannot be combined"},
+                status_code=400,
+            )
         page = store.list_messages_page(
             sid,
             limit=limit if limit is not None else DEFAULT_MESSAGE_PAGE_SIZE,
@@ -506,7 +544,10 @@ def create_app(
         if err:
             return JSONResponse({"error": err}, status_code=400)
         if before_seq is not None and after_seq is not None:
-            return JSONResponse({"error": "before_seq and after_seq cannot be combined"}, status_code=400)
+            return JSONResponse(
+                {"error": "before_seq and after_seq cannot be combined"},
+                status_code=400,
+            )
         page = store.list_messages_page(
             sid,
             limit=limit if limit is not None else DEFAULT_MESSAGE_PAGE_SIZE,
@@ -531,20 +572,28 @@ def create_app(
         if "title" in body:
             raw_title = body["title"]
             if not isinstance(raw_title, str):
-                return JSONResponse({"error": "title must be a string"}, status_code=400)
+                return JSONResponse(
+                    {"error": "title must be a string"}, status_code=400
+                )
             cleaned = " ".join(raw_title.strip().split())
             if not cleaned or len(cleaned) > 120:
-                return JSONResponse({"error": "title must be 1 to 120 characters"}, status_code=400)
+                return JSONResponse(
+                    {"error": "title must be 1 to 120 characters"}, status_code=400
+                )
             new_title = cleaned

         if "pinned" in body:
             if not isinstance(body["pinned"], bool):
-                return JSONResponse({"error": "pinned must be a boolean"}, status_code=400)
+                return JSONResponse(
+                    {"error": "pinned must be a boolean"}, status_code=400
+                )
             new_pinned = body["pinned"]

         if "archived" in body:
             if not isinstance(body["archived"], bool):
-                return JSONResponse({"error": "archived must be a boolean"}, status_code=400)
+                return JSONResponse(
+                    {"error": "archived must be a boolean"}, status_code=400
+                )
             new_archived = body["archived"]

         if new_title is None and new_pinned is None and new_archived is None:
@@ -625,12 +674,18 @@ def create_app(
         merged_meta = {**(sess.get("meta") or {}), **live_meta}
         known_caps = merged_meta.get("prompt_capabilities")
         if isinstance(known_caps, dict):
-            if any(a["kind"] == "audio" for a in attachments) and known_caps.get("audio") is False:
+            if (
+                any(a["kind"] == "audio" for a in attachments)
+                and known_caps.get("audio") is False
+            ):
                 return JSONResponse(
                     {"error": "Active ACP harness does not support audio attachments."},
                     status_code=400,
                 )
-            if any(a["kind"] == "image" for a in attachments) and known_caps.get("image") is False:
+            if (
+                any(a["kind"] == "image" for a in attachments)
+                and known_caps.get("image") is False
+            ):
                 return JSONResponse(
                     {"error": "Active ACP harness does not support image attachments."},
                     status_code=400,
@@ -641,19 +696,34 @@ def create_app(
         for att in attachments:
             if att["kind"] == "audio" and transcoder.needs_transcode(att):
                 try:
-                    normalized_attachments.append(await transcoder.transcode_attachment(att))
+                    normalized_attachments.append(
+                        await transcoder.transcode_attachment(att)
+                    )
                 except AudioTranscodeError as exc:
-                    return JSONResponse({"error": exc.message}, status_code=exc.status_code)
+                    return JSONResponse(
+                        {"error": exc.message}, status_code=exc.status_code
+                    )
             else:
-                normalized_attachments.append({k: v for k, v in att.items() if k != "transcode"})
+                normalized_attachments.append(
+                    {k: v for k, v in att.items() if k != "transcode"}
+                )
         attachments = normalized_attachments

         stored_chips = list(pastes) + [
-            {"id": a["id"], "name": f"[{a['kind']}] {a['name']}", "bytes": a["bytes"], "preview": a["mime_type"]}
+            {
+                "id": a["id"],
+                "name": f"[{a['kind']}] {a['name']}",
+                "bytes": a["bytes"],
+                "preview": a["mime_type"],
+            }
             for a in attachments
         ]
         user_msg = store.append_message(sid, "user", user_text, pastes=stored_chips)
-        if sess["title"].endswith(" chat") and user_text.strip() and not user_text.lstrip().startswith("/"):
+        if (
+            sess["title"].endswith(" chat")
+            and user_text.strip()
+            and not user_text.lstrip().startswith("/")
+        ):
             short_title = " ".join(user_text.strip().split())[:42]
             sess = store.update_chat_session(sid, title=short_title) or sess

@@ -691,7 +761,10 @@ def create_app(
                 except sqlite3.IntegrityError:
                     return

-                synced_cfg = {**saved_cfg, **_extract_selected_config(result["config_options"])}
+                synced_cfg = {
+                    **saved_cfg,
+                    **_extract_selected_config(result["config_options"]),
+                }
                 turn_meta = result.get("meta") or {}
                 updated_sess = store.update_chat_session(
                     sid,
@@ -739,7 +812,9 @@ def create_app(
         config_id = str(body.get("config_id") or "").strip()
         value = str(body.get("value") or "").strip()
         if not config_id or not value:
-            return JSONResponse({"error": "config_id and value required"}, status_code=400)
+            return JSONResponse(
+                {"error": "config_id and value required"}, status_code=400
+            )
         saved_cfg = dict(sess.get("selected_config") or {})
         try:
             options = await acp_bridge.set_config_option(
@@ -751,8 +826,14 @@ def create_app(
                 saved_config=saved_cfg or None,
             )
         except Exception as exc:
-            return JSONResponse({"error": f"Failed to set config: {exc}"}, status_code=502)
-        next_selected = {**saved_cfg, **_extract_selected_config(options), config_id: value}
+            return JSONResponse(
+                {"error": f"Failed to set config: {exc}"}, status_code=502
+            )
+        next_selected = {
+            **saved_cfg,
+            **_extract_selected_config(options),
+            config_id: value,
+        }
         updated = store.update_chat_session(
             sid,
             config_options=options,
@@ -771,7 +852,11 @@ def create_app(

     async def sse_events(request: Request) -> StreamingResponse | JSONResponse:
         if not _current_user(request):
-            return JSONResponse({"error": "unauthorized"}, status_code=401, headers={"Cache-Control": "no-store"})
+            return JSONResponse(
+                {"error": "unauthorized"},
+                status_code=401,
+                headers={"Cache-Control": "no-store"},
+            )
         session_filter = request.query_params.get("session_id") or None
         queue = hub.subscribe(session_filter)

@@ -797,7 +882,9 @@ def create_app(
                         pending_item = None
                     else:
                         try:
-                            event_name, payload = await asyncio.wait_for(queue.get(), timeout=10.0)
+                            event_name, payload = await asyncio.wait_for(
+                                queue.get(), timeout=10.0
+                            )
                         except asyncio.TimeoutError:
                             if not _current_user(request):
                                 break
@@ -816,7 +903,9 @@ def create_app(
                             if remaining <= 0:
                                 break
                             try:
-                                next_ev, next_payload = await asyncio.wait_for(queue.get(), timeout=remaining)
+                                next_ev, next_payload = await asyncio.wait_for(
+                                    queue.get(), timeout=remaining
+                                )
                             except asyncio.TimeoutError:
                                 break
                             if (
@@ -874,7 +963,11 @@ def create_app(
             Route("/api/sessions", list_sessions, methods=["GET"]),
             Route("/api/sessions", create_session, methods=["POST"]),
             Route("/api/sessions/{session_id}", get_session, methods=["GET"]),
-            Route("/api/sessions/{session_id}/messages", list_session_messages, methods=["GET"]),
+            Route(
+                "/api/sessions/{session_id}/messages",
+                list_session_messages,
+                methods=["GET"],
+            ),
             Route("/api/sessions/{session_id}", patch_session, methods=["PATCH"]),
             Route("/api/sessions/{session_id}", delete_session, methods=["DELETE"]),
             Route("/api/sessions/{session_id}/prompt", send_prompt, methods=["POST"]),
diff --git a/brain-viewer/static/index.html b/brain-viewer/static/index.html
index bd72a36..08f3c56 100644
--- a/brain-viewer/static/index.html
+++ b/brain-viewer/static/index.html
@@ -8,11 +8,16 @@
     <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
     <link
       rel="stylesheet"
-      href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Vazirmatn:wght@400;500;600;700&display=swap"
+      href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&family=Vazirmatn:wght@400;500;600;700&display=swap"
     />
-    <link rel="stylesheet" href="/composer/vendor/bootstrap.min.css" />
-    <link rel="stylesheet" href="/composer/theme.css?v=12" />
-    <link rel="stylesheet" href="/static/viewer.css?v=12" />
+    <link
+      rel="stylesheet"
+      href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css"
+      integrity="sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH"
+      crossorigin="anonymous"
+    />
+    <link rel="stylesheet" href="/composer/theme.css?v=13" />
+    <link rel="stylesheet" href="/static/viewer.css?v=13" />
   </head>
   <body>
     <main class="app-root">
@@ -20,9 +25,21 @@
         <form id="login-form" class="login-card" autocomplete="on">
           <h2>Brain ACP Chat</h2>
           <label for="login-username">Username</label>
-          <input id="login-username" name="username" type="text" autocomplete="username" required />
+          <input
+            id="login-username"
+            name="username"
+            type="text"
+            autocomplete="username"
+            required
+          />
           <label for="login-password">Password</label>
-          <input id="login-password" name="password" type="password" autocomplete="current-password" required />
+          <input
+            id="login-password"
+            name="password"
+            type="password"
+            autocomplete="current-password"
+            required
+          />
           <div id="login-error" class="login-error" role="alert" hidden></div>
           <button type="submit" class="btn login-submit">Login</button>
         </form>
@@ -31,8 +48,18 @@
       <section id="viewer-view" class="chat-workspace" hidden>
         <aside id="inbox-sidebar" class="inbox-sidebar" aria-label="Chat inbox">
           <div class="inbox-top">
-            <select id="harness-select" class="form-select form-select-sm control-select" aria-label="Brain harness"></select>
-            <button type="button" id="btn-new-chat" class="btn btn-sm btn-primary new-chat-btn">+ New Chat</button>
+            <select
+              id="harness-select"
+              class="form-select form-select-sm control-select"
+              aria-label="Brain harness"
+            ></select>
+            <button
+              type="button"
+              id="btn-new-chat"
+              class="btn btn-sm btn-primary new-chat-btn"
+            >
+              + New Chat
+            </button>
           </div>
           <div class="inbox-search-wrap">
             <input
@@ -41,12 +68,32 @@
               class="form-control form-control-sm inbox-search"
               placeholder="Filter chats..."
               aria-label="Filter chats"
+              dir="auto"
             />
           </div>
-          <div id="inbox-filters" class="inbox-filters" role="group" aria-label="Session filter">
-            <button type="button" class="inbox-filter-btn active" data-filter="all">All</button>
-            <button type="button" class="inbox-filter-btn" data-filter="pinned">Pinned</button>
-            <button type="button" class="inbox-filter-btn" data-filter="archived">Archived</button>
+          <div
+            id="inbox-filters"
+            class="inbox-filters"
+            role="group"
+            aria-label="Session filter"
+          >
+            <button
+              type="button"
+              class="inbox-filter-btn active"
+              data-filter="all"
+            >
+              All
+            </button>
+            <button type="button" class="inbox-filter-btn" data-filter="pinned">
+              Pinned
+            </button>
+            <button
+              type="button"
+              class="inbox-filter-btn"
+              data-filter="archived"
+            >
+              Archived
+            </button>
           </div>
           <nav
             id="session-tabs"
@@ -58,7 +105,13 @@
         </aside>
         <div id="sidebar-backdrop" class="sidebar-backdrop" hidden></div>

-        <div id="focus-restore-bar" class="focus-restore-bar" role="toolbar" aria-label="Focus mode controls" hidden>
+        <div
+          id="focus-restore-bar"
+          class="focus-restore-bar"
+          role="toolbar"
+          aria-label="Focus mode controls"
+          hidden
+        >
           <button
             type="button"
             id="btn-exit-focus"
@@ -95,22 +148,50 @@
           >
             Comment
           </button>
-          <div id="selection-comment-editor" class="selection-comment-editor" hidden>
+          <div
+            id="selection-comment-editor"
+            class="selection-comment-editor"
+            hidden
+          >
             <div class="selection-comment-meta">
-              <span id="selection-comment-location" class="selection-comment-location"></span>
+              <span
+                id="selection-comment-location"
+                class="selection-comment-location"
+              ></span>
             </div>
-            <blockquote id="selection-comment-quote" class="selection-comment-quote"></blockquote>
+            <blockquote
+              id="selection-comment-quote"
+              class="selection-comment-quote"
+            ></blockquote>
             <textarea
               id="selection-comment-input"
               class="selection-comment-input"
               rows="2"
               placeholder="Write review feedback on this snippet..."
               aria-label="Review comment text"
+              dir="auto"
             ></textarea>
-            <div id="selection-comment-error" class="selection-comment-error" role="alert" hidden></div>
+            <div
+              id="selection-comment-error"
+              class="selection-comment-error"
+              role="alert"
+              hidden
+            ></div>
             <div class="selection-comment-actions">
-              <button type="button" id="btn-selection-comment-cancel" class="btn btn-sm header-btn">Cancel</button>
-              <button type="button" id="btn-selection-comment-save" class="btn btn-sm btn-primary">Add</button>
+              <button
+                type="button"
+                id="btn-selection-comment-cancel"
+                class="btn btn-sm header-btn"
+              >
+                Cancel
+              </button>
+              <button
+                type="button"
+                id="btn-selection-comment-save"
+                class="btn btn-sm btn-primary"
+              >
+                Add
+              </button>
             </div>
           </div>
         </div>
@@ -121,14 +202,17 @@
               type="button"
               id="btn-sidebar-toggle"
               class="btn btn-sm header-btn"
-              aria-label="Toggle chat inbox"
+              aria-label="Toggle sidebar"
               aria-expanded="true"
-              hidden
             >
               Chats
             </button>
             <h1>Brain ACP Chat</h1>
-            <span id="active-chat-title" class="active-chat-title"></span>
+            <span
+              id="active-chat-title"
+              class="active-chat-title"
+              dir="auto"
+            ></span>
             <div id="session-controls" class="session-controls" hidden>
               <div id="config-controls" class="config-controls"></div>
               <label class="thought-toggle">
@@ -136,7 +220,9 @@
                 <span>Show thoughts</span>
               </label>
             </div>
-            <span id="conn-badge" class="badge badge-idle" aria-live="polite">Offline</span>
+            <span id="conn-badge" class="badge badge-idle" aria-live="polite"
+              >Offline</span
+            >
             <div class="header-actions">
               <button
                 type="button"
@@ -158,52 +244,158 @@
               >
                 Fullscreen
               </button>
-              <button type="button" id="btn-theme-toggle" class="btn btn-sm header-btn" aria-label="Switch color theme">Light</button>
-              <button type="button" id="btn-logout" class="btn btn-sm header-btn" hidden>Logout</button>
+              <button
+                type="button"
+                id="btn-theme-toggle"
+                class="btn btn-sm header-btn"
+                aria-label="Switch color theme"
+              >
+                Light
+              </button>
+              <button
+                type="button"
+                id="btn-logout"
+                class="btn btn-sm header-btn"
+                hidden
+              >
+                Logout
+              </button>
             </div>
           </header>
-          <div id="acp-meta-bar" class="acp-meta-bar" aria-live="polite" hidden></div>
+          <div
+            id="acp-meta-bar"
+            class="acp-meta-bar"
+            aria-live="polite"
+            hidden
+          ></div>

           <div id="feed-viewport" class="feed-viewport">
-            <div id="feed-loading" class="feed-loading" hidden>Loading chat history...</div>
+            <div id="feed-loading" class="feed-loading" hidden>
+              Loading chat history...
+            </div>
             <div id="feed-error" class="feed-error" hidden>
               <p id="feed-error-text">Could not load session.</p>
-              <button type="button" id="btn-retry-load" class="btn btn-sm header-btn">Retry</button>
+              <button
+                type="button"
+                id="btn-retry-load"
+                class="btn btn-sm header-btn"
+              >
+                Retry
+              </button>
             </div>
             <div id="waiting-state" class="waiting-state">
               <h2>Zero-Tool ACP Brain</h2>
-              <p>Start a new ACP Brain chat tab to talk directly to a zero-tool Brain.</p>
-              <button type="button" id="btn-empty-new-chat" class="btn btn-sm btn-primary">+ Start New Chat</button>
+              <p>
+                Start a new ACP Brain chat tab to talk directly to a zero-tool
+                Brain.
+              </p>
+              <button
+                type="button"
+                id="btn-empty-new-chat"
+                class="btn btn-sm btn-primary"
+              >
+                + Start New Chat
+              </button>
             </div>
-            <div id="load-older-bar" class="load-older-bar" aria-live="polite" hidden>
-              <button type="button" id="btn-load-older" class="btn btn-sm header-btn load-older-btn">
+            <div
+              id="load-older-bar"
+              class="load-older-bar"
+              aria-live="polite"
+              hidden
+            >
+              <button
+                type="button"
+                id="btn-load-older"
+                class="btn btn-sm header-btn load-older-btn"
+              >
                 Load older messages
               </button>
-              <span id="load-older-status" class="load-older-status" hidden></span>
+              <span
+                id="load-older-status"
+                class="load-older-status"
+                hidden
+              ></span>
             </div>
             <div id="feed" class="feed"></div>
-            <button type="button" id="jump-latest" class="jump-latest" hidden>Jump to latest ↓</button>
+            <button type="button" id="jump-latest" class="jump-latest" hidden>
+              Jump to latest ↓
+            </button>
           </div>

           <form id="composer-form" class="composer-box">
             <div id="voice-tray" class="voice-tray" hidden>
               <div class="voice-tray-main">
-                <span id="voice-rec-dot" class="voice-rec-dot" aria-hidden="true" hidden></span>
-                <span id="voice-status" class="voice-status" aria-live="polite"></span>
-                <span id="voice-timer" class="voice-timer" hidden>00:00 / 03:00</span>
-                <audio id="voice-preview-audio" class="voice-preview-audio" controls preload="metadata" hidden></audio>
+                <span
+                  id="voice-rec-dot"
+                  class="voice-rec-dot"
+                  aria-hidden="true"
+                  hidden
+                ></span>
+                <span
+                  id="voice-status"
+                  class="voice-status"
+                  aria-live="polite"
+                ></span>
+                <span id="voice-timer" class="voice-timer" hidden
+                  >00:00 / 03:00</span
+                >
+                <audio
+                  id="voice-preview-audio"
+                  class="voice-preview-audio"
+                  controls
+                  preload="metadata"
+                  hidden
+                ></audio>
                 <span id="voice-meta" class="voice-meta" hidden></span>
               </div>
               <div class="voice-tray-actions">
-                <button type="button" id="btn-voice-stop" class="btn btn-sm btn-primary" hidden>Stop</button>
-                <button type="button" id="btn-voice-cancel" class="btn btn-sm header-btn" hidden>Cancel</button>
-                <button type="button" id="btn-voice-delete" class="btn btn-sm header-btn voice-delete-btn" hidden>Delete</button>
-                <button type="button" id="btn-voice-send" class="btn btn-sm btn-primary" hidden>Send voice</button>
+                <button
+                  type="button"
+                  id="btn-voice-stop"
+                  class="btn btn-sm btn-primary"
+                  hidden
+                >
+                  Stop
+                </button>
+                <button
+                  type="button"
+                  id="btn-voice-cancel"
+                  class="btn btn-sm header-btn"
+                  hidden
+                >
+                  Cancel
+                </button>
+                <button
+                  type="button"
+                  id="btn-voice-delete"
+                  class="btn btn-sm header-btn voice-delete-btn"
+                  hidden
+                >
+                  Delete
+                </button>
+                <button
+                  type="button"
+                  id="btn-voice-send"
+                  class="btn btn-sm btn-primary"
+                  hidden
+                >
+                  Send voice
+                </button>
               </div>
             </div>
-            <div id="review-comments-tray" class="review-comments-tray" aria-label="Queued review comments" hidden>
+            <div
+              id="review-comments-tray"
+              class="review-comments-tray"
+              aria-label="Queued review comments"
+              hidden
+            >
               <div class="review-comments-header">
-                <span id="review-comments-count" class="review-comments-count" aria-live="polite">Review comments (0)</span>
+                <span
+                  id="review-comments-count"
+                  class="review-comments-count"
+                  aria-live="polite"
+                  >Review comments (0)</span
+                >
                 <button
                   type="button"
                   id="btn-clear-review-comments"
@@ -215,14 +407,27 @@
               <div id="review-comments-list" class="review-comments-list"></div>
             </div>
             <div id="paste-chips" class="paste-chips" hidden></div>
-            <input type="file" id="media-file-input" accept="image/*,audio/*" multiple hidden />
-            <div id="slash-menu" class="slash-menu" role="listbox" aria-label="Slash commands" hidden></div>
+            <input
+              type="file"
+              id="media-file-input"
+              accept="image/*,audio/*"
+              multiple
+              hidden
+            />
+            <div
+              id="slash-menu"
+              class="slash-menu"
+              role="listbox"
+              aria-label="Slash commands"
+              hidden
+            ></div>
             <textarea
               id="chat-input"
               class="composer-input"
               rows="2"
               placeholder="Message the zero-tool Brain..."
               aria-label="Chat message"
+              dir="auto"
             ></textarea>
             <div class="composer-footer">
               <span id="composer-hint" class="composer-hint">
@@ -230,7 +435,15 @@
               </span>
               <span id="composer-size" class="composer-size"></span>
               <div class="composer-buttons">
-                <button type="button" id="btn-attach-media" class="btn btn-sm header-btn" title="Attach image or audio" hidden>+ Media</button>
+                <button
+                  type="button"
+                  id="btn-attach-media"
+                  class="btn btn-sm header-btn"
+                  title="Attach image or audio"
+                  hidden
+                >
+                  + Media
+                </button>
                 <button
                   type="button"
                   id="btn-record-voice"
@@ -241,9 +454,30 @@
                 >
                   Voice
                 </button>
-                <button type="button" id="btn-slash-cmds" class="btn btn-sm header-btn" title="ACP Slash Commands" hidden>/</button>
-                <button type="button" id="btn-cancel" class="btn btn-sm header-btn" hidden>Stop</button>
-                <button type="submit" id="btn-send" class="btn btn-sm btn-primary">Send</button>
+                <button
+                  type="button"
+                  id="btn-slash-cmds"
+                  class="btn btn-sm header-btn"
+                  title="ACP Slash Commands"
+                  hidden
+                >
+                  /
+                </button>
+                <button
+                  type="button"
+                  id="btn-cancel"
+                  class="btn btn-sm header-btn"
+                  hidden
+                >
+                  Stop
+                </button>
+                <button
+                  type="submit"
+                  id="btn-send"
+                  class="btn btn-sm btn-primary"
+                >
+                  Send
+                </button>
               </div>
             </div>
           </form>
@@ -251,14 +485,14 @@
       </section>
     </main>

-    <script src="/composer/openui-preview.js?v=12"></script>
-    <script src="/static/safe-markdown.js?v=12"></script>
-    <script src="/static/segmenter.js?v=12"></script>
+    <script src="/composer/openui-preview.js?v=13"></script>
+    <script src="/static/safe-markdown.js?v=13"></script>
+    <script src="/static/segmenter.js?v=13"></script>
     <script
       src="https://cdn.jsdelivr.net/npm/mermaid@12.4.1/dist/mermaid.min.js"
       integrity="sha384-z0cuOi4jvuyyFKlaE/uufTDT1IuX+FasUgwIYWcQpTQbzihEruzZs4waB7YMxREO"
       crossorigin="anonymous"
     ></script>
-    <script src="/static/viewer.js?v=12"></script>
+    <script src="/static/viewer.js?v=13"></script>
   </body>
 </html>
diff --git a/brain-viewer/static/safe-markdown.js b/brain-viewer/static/safe-markdown.js
index 1f3d032..9c55194 100644
--- a/brain-viewer/static/safe-markdown.js
+++ b/brain-viewer/static/safe-markdown.js
@@ -37,10 +37,44 @@
     return null;
   }

+  /**
+   * Detect prose reading direction ("rtl" or "ltr") while ignoring fenced code,
+   * inline backtick spans, and URLs so Persian/Arabic messages opening with an
+   * English file path or command still render cleanly RTL.
+   *
+   * @param {string} rawText Candidate text.
+   * @returns {"rtl" | "ltr"} Detected block direction.
+   */
+  function detectTextDirection(rawText) {
+    const cleaned = String(rawText || "")
+      .replace(/```[\s\S]*?```/g, " ")
+      .replace(/`[^`]*`/g, " ")
+      .replace(/https?:\/\/\S+/gi, " ");
+    const rtlRe = /[\u0590-\u05FF\u0600-\u06FF\u0700-\u077F\u0780-\u07BF\u08A0-\u08FF\uFB1D-\uFDFF\uFE70-\uFEFF]/;
+    const ltrRe = /[A-Za-z\u00C0-\u024F\u0370-\u052F]/;
+    let rtlCount = 0;
+    let ltrCount = 0;
+    let firstStrong = "";
+    for (let idx = 0; idx < cleaned.length; idx += 1) {
+      const ch = cleaned.charAt(idx);
+      if (rtlRe.test(ch)) {
+        rtlCount += 1;
+        if (!firstStrong) firstStrong = "rtl";
+      } else if (ltrRe.test(ch)) {
+        ltrCount += 1;
+        if (!firstStrong) firstStrong = "ltr";
+      }
+    }
+    if (rtlCount === 0) return "ltr";
+    if (ltrCount === 0) return "rtl";
+    if (firstStrong === "rtl" || rtlCount >= ltrCount * 0.4) return "rtl";
+    return "ltr";
+  }
+
   function inline(escaped) {
     let text = escaped;
     text = text.replace(/`([^`]+)`/g, function (_, code) {
-      return "<code>" + code + "</code>";
+      return '<code dir="ltr">' + code + "</code>";
     });
     text = text.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
     text = text.replace(/(^|[^\*])\*([^*]+)\*/g, "$1<em>$2</em>");
@@ -62,7 +96,7 @@
     const fences = [];
     const withoutFences = source.replace(/```[^\n]*\n([\s\S]*?)```/g, function (_, body) {
       const token = "@@FENCE" + fences.length + "@@";
-      fences.push("<pre><code>" + escapeHtml(body.replace(/\n$/, "")) + "</code></pre>");
+      fences.push('<pre dir="ltr"><code dir="ltr">' + escapeHtml(body.replace(/\n$/, "")) + "</code></pre>");
       return token;
     });
     const lines = withoutFences.split("\n");
@@ -84,7 +118,8 @@
       const heading = /^(#{1,6})\s+(.*)$/.exec(line);
       if (heading) {
         const level = heading[1].length;
-        html.push("<h" + level + ">" + inline(escapeHtml(heading[2])) + "</h" + level + ">");
+        const hDir = detectTextDirection(heading[2]);
+        html.push('<h' + level + ' dir="' + hDir + '">' + inline(escapeHtml(heading[2])) + "</h" + level + ">");
         i += 1;
         continue;
       }
@@ -94,13 +129,16 @@
           quote.push(lines[i].replace(/^>\s?/, ""));
           i += 1;
         }
-        html.push("<blockquote><p>" + inline(escapeHtml(quote.join("\n"))) + "</p></blockquote>");
+        const quoteText = quote.join("\n");
+        const qDir = detectTextDirection(quoteText);
+        html.push('<blockquote dir="' + qDir + '"><p dir="' + qDir + '">' + inline(escapeHtml(quoteText)) + "</p></blockquote>");
         continue;
       }
       if (/^\s*[-*]\s+/.test(line)) {
         const items = [];
         while (i < lines.length && /^\s*[-*]\s+/.test(lines[i])) {
-          items.push("<li>" + inline(escapeHtml(lines[i].replace(/^\s*[-*]\s+/, ""))) + "</li>");
+          const itemText = lines[i].replace(/^\s*[-*]\s+/, "");
+          items.push('<li dir="' + detectTextDirection(itemText) + '">' + inline(escapeHtml(itemText)) + "</li>");
           i += 1;
         }
         html.push("<ul>" + items.join("") + "</ul>");
@@ -109,7 +147,8 @@
       if (/^\s*\d+\.\s+/.test(line)) {
         const items = [];
         while (i < lines.length && /^\s*\d+\.\s+/.test(lines[i])) {
-          items.push("<li>" + inline(escapeHtml(lines[i].replace(/^\s*\d+\.\s+/, ""))) + "</li>");
+          const itemText = lines[i].replace(/^\s*\d+\.\s+/, "");
+          items.push('<li dir="' + detectTextDirection(itemText) + '">' + inline(escapeHtml(itemText)) + "</li>");
           i += 1;
         }
         html.push("<ol>" + items.join("") + "</ol>");
@@ -143,7 +182,8 @@
         para.push(lines[i]);
         i += 1;
       }
-      html.push("<p>" + inline(escapeHtml(para.join("\n"))).replace(/\n/g, "<br>") + "</p>");
+      const paraText = para.join("\n");
+      html.push('<p dir="' + detectTextDirection(paraText) + '">' + inline(escapeHtml(paraText)).replace(/\n/g, "<br>") + "</p>");
     }
     return html.join("\n");
   }
@@ -155,11 +195,11 @@

   function renderTable(header, bodyRows) {
     const heads = splitRow(header).map(function (cell) {
-      return "<th>" + inline(escapeHtml(cell)) + "</th>";
+      return '<th dir="' + detectTextDirection(cell) + '">' + inline(escapeHtml(cell)) + "</th>";
     }).join("");
     const body = bodyRows.map(function (row) {
       const cells = splitRow(row).map(function (cell) {
-        return "<td>" + inline(escapeHtml(cell)) + "</td>";
+        return '<td dir="' + detectTextDirection(cell) + '">' + inline(escapeHtml(cell)) + "</td>";
       }).join("");
       return "<tr>" + cells + "</tr>";
     }).join("");
@@ -184,8 +224,14 @@
         name === "class" || name === "role" || name === "type" || name === "colspan" ||
         name === "rowspan" || name === "href" || name === "src" || name === "rel" ||
         name === "target" || name === "title" || name === "alt" || name === "id" ||
+        name === "dir" ||
         name.startsWith("data-") || name.startsWith("aria-");
       if (!allowed) continue;
+      if (name === "dir") {
+        const d = value.trim().toLowerCase();
+        if (d === "ltr" || d === "rtl" || d === "auto") attrs.push(' dir="' + d + '"');
+        continue;
+      }
       if (name === "data-pct") {
         // Strictly allow integer percentages 0..100 for BarChart width hydration.
         const pct = value.trim();
@@ -237,5 +283,6 @@
     sanitizeUrl: sanitizeUrl,
     renderSafeMarkdown: renderSafeMarkdown,
     sanitizeHtmlAllowlist: sanitizeHtmlAllowlist,
+    detectTextDirection: detectTextDirection,
   };
 });
diff --git a/brain-viewer/static/viewer.css b/brain-viewer/static/viewer.css
index 1dd1625..5541c47 100644
--- a/brain-viewer/static/viewer.css
+++ b/brain-viewer/static/viewer.css
@@ -14,7 +14,16 @@ body {
   color: var(--gd-text, #e6ebf2);
   font-family: var(
     --gd-sans,
-    var(--bs-body-font-family, "Inter", "Vazirmatn", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif)
+    var(
+      --bs-body-font-family,
+      "Inter",
+      "Vazirmatn",
+      -apple-system,
+      BlinkMacSystemFont,
+      "Segoe UI",
+      Roboto,
+      sans-serif
+    )
   );
   margin: 0;
 }
@@ -93,7 +102,7 @@ a:focus-visible {
   flex-shrink: 0;
   gap: 0.6rem;
   padding: 0.75rem;
-  width: 280px;
+  width: 260px;
 }

 .chat-workspace.sidebar-collapsed .inbox-sidebar {
@@ -138,7 +147,7 @@ a:focus-visible {
   align-items: center;
   background: var(--gd-bg, #0b0e14);
   border: 1px solid var(--gd-border, #263141);
-  border-inline-start: 3px solid transparent;
+  border-inline-start: 2px solid transparent;
   border-radius: 0.375rem;
   color: var(--gd-muted, #8c99ab);
   display: flex;
@@ -436,10 +445,81 @@ a:focus-visible {
   color: var(--gd-muted, #8c99ab);
   display: flex;
   font-size: 0.78rem;
+  gap: 0.5rem;
   justify-content: space-between;
   margin-bottom: 0.45rem;
 }

+.msg-meta-left {
+  align-items: center;
+  display: inline-flex;
+  gap: 0.5rem;
+  min-width: 0;
+}
+
+.msg-time {
+  color: var(--gd-muted, #8c99ab);
+  font-family: var(
+    --gd-mono,
+    "JetBrains Mono",
+    ui-monospace,
+    SFMono-Regular,
+    Menlo,
+    Consolas,
+    monospace
+  );
+  font-size: 0.72rem;
+  font-variant-numeric: tabular-nums;
+}
+
+.msg-actions {
+  align-items: center;
+  display: inline-flex;
+  flex-wrap: wrap;
+  gap: 0.35rem;
+  justify-content: flex-end;
+}
+
+.msg-action-btn {
+  align-items: center;
+  background: var(--gd-raised, #1b2430);
+  border: 1px solid var(--gd-border, #263141);
+  border-radius: 6px;
+  color: var(--gd-muted, #8c99ab);
+  cursor: pointer;
+  display: inline-flex;
+  font-size: 0.72rem;
+  line-height: 1.2;
+  min-height: 24px;
+  opacity: 0.72;
+  padding: 0.15rem 0.45rem;
+  transition:
+    border-color 120ms ease-out,
+    color 120ms ease-out,
+    opacity 120ms ease-out;
+}
+
+.msg-card:hover .msg-action-btn,
+.msg-card:focus-within .msg-action-btn,
+.msg-action-btn:focus-visible {
+  opacity: 1;
+}
+
+.msg-action-btn:hover,
+.msg-action-btn:focus-visible {
+  border-color: var(--gd-accent, #5eead4);
+  color: var(--gd-accent, #5eead4);
+  outline: none;
+}
+
+@media (pointer: coarse) {
+  .msg-action-btn {
+    min-height: 44px;
+    min-width: 44px;
+    opacity: 1;
+  }
+}
+
 .stream-status {
   color: var(--gd-info, #7dd3fc);
   font-size: 0.82rem;
@@ -612,7 +692,7 @@ a:focus-visible {
 }

 .sidebar-backdrop {
-  background: rgba(4, 7, 12, 0.6);
+  background: rgba(4, 7, 12, 0.72);
   inset: 0;
   position: fixed;
   z-index: 15;
@@ -732,7 +812,10 @@ a:focus-visible {
   min-width: 24px;
   opacity: 0.65;
   padding: 0;
-  transition: opacity 0.12s ease, border-color 0.12s ease, color 0.12s ease;
+  transition:
+    opacity 0.12s ease,
+    border-color 0.12s ease,
+    color 0.12s ease;
 }

 .session-tab-row:hover .session-more-btn,
@@ -838,7 +921,15 @@ a:focus-visible {

 .fence-lang {
   color: var(--gd-accent, #5eead4);
-  font-family: var(--gd-mono, "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace);
+  font-family: var(
+    --gd-mono,
+    "JetBrains Mono",
+    ui-monospace,
+    SFMono-Regular,
+    Menlo,
+    Consolas,
+    monospace
+  );
   font-size: 0.75rem;
   font-weight: 600;
 }
@@ -915,7 +1006,15 @@ a:focus-visible {

 .slash-cmd {
   color: var(--gd-accent, #5eead4);
-  font-family: var(--gd-mono, "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace);
+  font-family: var(
+    --gd-mono,
+    "JetBrains Mono",
+    ui-monospace,
+    SFMono-Regular,
+    Menlo,
+    Consolas,
+    monospace
+  );
   font-size: 0.82rem;
   font-weight: 600;
   white-space: nowrap;
@@ -1016,7 +1115,15 @@ a:focus-visible {
 .voice-timer,
 .voice-meta {
   color: var(--gd-muted, #8c99ab);
-  font-family: var(--gd-mono, "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace);
+  font-family: var(
+    --gd-mono,
+    "JetBrains Mono",
+    ui-monospace,
+    SFMono-Regular,
+    Menlo,
+    Consolas,
+    monospace
+  );
   font-size: 0.78rem;
   font-variant-numeric: tabular-nums;
 }
@@ -1316,3 +1423,45 @@ a:focus-visible {
     min-width: 44px;
   }
 }
+
+/* Auto-RTL prose (Persian/Arabic) with isolated LTR technical blocks. */
+[dir="rtl"] {
+  font-family:
+    "Vazirmatn",
+    "Inter",
+    -apple-system,
+    BlinkMacSystemFont,
+    "Segoe UI",
+    Roboto,
+    sans-serif;
+  text-align: start;
+}
+
+.md-body [dir="rtl"],
+.streaming-plain[dir="rtl"],
+.thought-block[dir="rtl"],
+.composer-input[dir="rtl"] {
+  line-height: 1.6;
+}
+
+.md-body pre,
+.md-body code,
+.fence-block,
+.fence-body,
+.mermaid-body,
+.msg-time {
+  direction: ltr;
+  text-align: left;
+  unicode-bidi: isolate;
+}
+
+.md-body blockquote {
+  border-inline-start: 2px solid var(--gd-accent, #5eead4);
+  margin-inline: 0;
+  padding-inline-start: 0.75rem;
+}
+
+.md-body ul,
+.md-body ol {
+  padding-inline-start: 1.4rem;
+}
diff --git a/brain-viewer/static/viewer.js b/brain-viewer/static/viewer.js
index 3c05685..be87f89 100644
--- a/brain-viewer/static/viewer.js
+++ b/brain-viewer/static/viewer.js
@@ -15,6 +15,7 @@
   var ACTIVE_SESSION_KEY = "bv_active_session";
   var THEME_STORAGE_KEY = "bv_theme";
   var FOCUS_STORAGE_KEY = "bv_focus_mode";
+  var SIDEBAR_COLLAPSED_KEY = "bv_sidebar_collapsed";
   var DRAFT_PREFIX = "bv_draft:";
   var REVIEW_COMMENTS_PREFIX = "bv_review_comments:";
   var MAX_REVIEW_COMMENTS_BYTES = 64 * 1024;
@@ -318,7 +319,26 @@
     } else {
       viewerViewEl.classList.remove("sidebar-open");
       if (sidebarBackdropEl) sidebarBackdropEl.hidden = true;
-      if (btnSidebarToggleEl) btnSidebarToggleEl.setAttribute("aria-expanded", "false");
+      // On desktop keep aria-expanded reflecting collapsed state; on mobile drawer is closed.
+      if (btnSidebarToggleEl) {
+        var collapsed = viewerViewEl && viewerViewEl.classList.contains("sidebar-collapsed");
+        btnSidebarToggleEl.setAttribute("aria-expanded", isMobileViewport() ? "false" : (collapsed ? "false" : "true"));
+      }
+    }
+  }
+
+  function applyPersistedSidebarCollapsed() {
+    // Desktop collapse persists across reloads; mobile drawer state is never persisted.
+    if (!viewerViewEl) return;
+    var storedCollapsed = safeGet(SIDEBAR_COLLAPSED_KEY);
+    var collapsed = storedCollapsed === "1" || storedCollapsed === "true";
+    viewerViewEl.classList.toggle("sidebar-collapsed", collapsed);
+    if (btnSidebarToggleEl) {
+      if (isMobileViewport()) {
+        btnSidebarToggleEl.setAttribute("aria-expanded", viewerViewEl.classList.contains("sidebar-open") ? "true" : "false");
+      } else {
+        btnSidebarToggleEl.setAttribute("aria-expanded", collapsed ? "false" : "true");
+      }
     }
   }

@@ -426,6 +446,12 @@
     }
   }

+  function toggleTheme() {
+    var next = currentTheme === "light" ? "dark" : "light";
+    safeSet(THEME_STORAGE_KEY, next);
+    applyTheme(next);
+  }
+
   function updateMediaCapabilities(meta) {
     var caps = meta && meta.prompt_capabilities;
     promptCapabilities = {
@@ -607,6 +633,7 @@
     sessionControlsEl.hidden = false;
     btnLogoutEl.hidden = false;
     if (btnSidebarToggleEl) btnSidebarToggleEl.hidden = false;
+    applyPersistedSidebarCollapsed();
     if (safeGet(FOCUS_STORAGE_KEY) === "1") {
       applyFocusMode(true, { ephemeral: true });
     } else {
@@ -775,6 +802,7 @@
     btn.type = "button";
     btn.className = "copy-btn";
     btn.textContent = label || "Copy";
+    btn.setAttribute("aria-live", "polite");
     btn.addEventListener("click", function (evt) {
       evt.stopPropagation();
       copyTextToClipboard(rawText)
@@ -784,7 +812,13 @@
             btn.textContent = label || "Copy";
           }, 1600);
         })
-        .catch(function () {});
+        .catch(function () {
+          // Non-blocking feedback: clipboard can fail in insecure contexts or denied permission.
+          btn.textContent = "Copy failed";
+          setTimeout(function () {
+            btn.textContent = label || "Copy";
+          }, 1600);
+        });
     });
     return btn;
   }
@@ -839,7 +873,7 @@
         startOnLoad: false,
         securityLevel: "strict",
         theme: targetTheme,
-        fontFamily: "system-ui, sans-serif",
+        fontFamily: '"Inter", "Vazirmatn", sans-serif',
       });
       mermaidTheme = targetTheme;
     }
@@ -946,6 +980,8 @@
         buildFenceBlock(bodyEl, seg.raw, "Copy XML", "xml");
       }
     });
+    // Auto-RTL: stamp prose direction and keep technical blocks isolated LTR.
+    applyAutoRtl(bodyEl);
   }

   function renderSegments(content, bodyEl) {
@@ -989,6 +1025,8 @@
             }
             updated = true;
           }
+          // Auto-RTL while streaming: direction follows the buffered text before completion.
+          streamingPreEl.dir = detectDir(streamingReply);
           replyDirty = false;
         }
         if (showThoughts && thoughtDirty && streamingThoughtEl) {
@@ -1015,6 +1053,148 @@
     }, delay);
   }

+  function detectDir(text) {
+    // Auto-detect prose direction for Persian/Arabic/RTL messages.
+    if (window.BrainViewerMarkdown && typeof window.BrainViewerMarkdown.detectTextDirection === "function") {
+      return window.BrainViewerMarkdown.detectTextDirection(text || "");
+    }
+    return "ltr";
+  }
+
+  function applyAutoRtl(container) {
+    if (!container || typeof container.querySelectorAll !== "function") return;
+    var proseSelectors = [".openui-text", ".openui-title", ".openui-subtitle", ".openui-callout-body"];
+    proseSelectors.forEach(function (sel) {
+      container.querySelectorAll(sel).forEach(function (el) {
+        var t = (el.textContent || "").trim();
+        if (t) el.setAttribute("dir", detectDir(t));
+      });
+    });
+    container.querySelectorAll(".fence-block, .fence-body, .mermaid-body, pre, code").forEach(function (el) {
+      el.setAttribute("dir", "ltr");
+    });
+  }
+
+  function formatMessageTime(isoValue) {
+    // Format ISO timestamp as 24-hour HH:MM for compact chat metadata; return "" when missing/invalid.
+    if (!isoValue) return "";
+    var d = new Date(isoValue);
+    if (isNaN(d.getTime())) return "";
+    var hh = String(d.getHours()).padStart(2, "0");
+    var mm = String(d.getMinutes()).padStart(2, "0");
+    return hh + ":" + mm;
+  }
+
+  function populateMessageActions(card, msg) {
+    // Add minimal, token-styled message actions. Streaming placeholders (empty assistant content) get no actions.
+    var meta = card.querySelector(".msg-meta");
+    var body = card.querySelector(".msg-body");
+    // Robust fallback for test DOMs that only support specific selectors.
+    if (!meta && card && card.children) {
+      for (var i = 0; i < card.children.length; i++) {
+        var ch = card.children[i];
+        if (ch && String(ch.className || "").indexOf("msg-meta") !== -1) { meta = ch; break; }
+      }
+    }
+    if (!body && card && card.children) {
+      for (var j = 0; j < card.children.length; j++) {
+        var ch2 = card.children[j];
+        if (ch2 && String(ch2.className || "").indexOf("msg-body") !== -1) { body = ch2; break; }
+      }
+    }
+    if (!meta || !body) return;
+    var content = String((msg && msg.content) || "");
+    var isStreamingPlaceholder = msg && msg.role === "assistant" && !content;
+    if (isStreamingPlaceholder) return;
+
+    // Rebuild meta as: left(role + time) + right(actions)
+    meta.replaceChildren();
+    var left = document.createElement("div");
+    left.className = "msg-meta-left";
+    var roleSpan = document.createElement("strong");
+    roleSpan.textContent = msg && msg.role === "user" ? "You" : "Brain";
+    left.appendChild(roleSpan);
+    var ts = formatMessageTime(msg && msg.created_at);
+    if (ts) {
+      var timeEl = document.createElement("span");
+      timeEl.className = "msg-time";
+      timeEl.textContent = ts;
+      left.appendChild(timeEl);
+    }
+    meta.appendChild(left);
+
+    var actions = document.createElement("div");
+    actions.className = "msg-actions";
+
+    if (msg && msg.role === "assistant" && content) {
+      var copyResp = makeCopyButton(content, "Copy");
+      copyResp.classList.add("msg-action-btn");
+      copyResp.classList.add("copy-response-btn");
+      copyResp.setAttribute("aria-label", "Copy full response");
+      actions.appendChild(copyResp);
+
+      var fenceTexts = [];
+      if (window.BrainViewerSegmenter && typeof window.BrainViewerSegmenter.segmentBrainOutput === "function") {
+        var segs = window.BrainViewerSegmenter.segmentBrainOutput(content);
+        segs.forEach(function (seg) {
+          if (!seg) return;
+          if (seg.type === "hands_xml") {
+            fenceTexts.push(seg.raw);
+          } else if (seg.type === "code" || seg.type === "mermaid" || seg.type === "openui") {
+            var fenceLang = seg.type === "openui" ? "openui-lang" : (seg.type === "mermaid" ? "mermaid" : (seg.lang || ""));
+            fenceTexts.push(formatFencedBlock(fenceLang, seg.raw));
+          }
+        });
+      }
+      if (fenceTexts.length >= 1) {
+        var copyFences = makeCopyButton(fenceTexts.join("\n\n"), "Copy fences");
+        copyFences.classList.add("msg-action-btn");
+        copyFences.classList.add("copy-all-btn");
+        copyFences.setAttribute("aria-label", "Copy all fenced blocks");
+        actions.appendChild(copyFences);
+      }
+
+      var details = card.querySelectorAll("details.fence-block");
+      if (details.length >= 2) {
+        var toggleBtn = document.createElement("button");
+        toggleBtn.type = "button";
+        toggleBtn.className = "msg-action-btn toggle-fences-btn";
+        toggleBtn.textContent = "Expand all";
+        toggleBtn.setAttribute("aria-label", "Expand or collapse all fenced blocks");
+        toggleBtn.addEventListener("click", function (evt) {
+          evt.stopPropagation();
+          var allOpen = true;
+          details.forEach(function (d) { if (!d.open) allOpen = false; });
+          details.forEach(function (d) { d.open = !allOpen; });
+          toggleBtn.textContent = allOpen ? "Expand all" : "Collapse all";
+        });
+        actions.appendChild(toggleBtn);
+      }
+    } else if (msg && msg.role === "user" && content) {
+      var copyPrompt = makeCopyButton(content, "Copy");
+      copyPrompt.classList.add("msg-action-btn");
+      copyPrompt.classList.add("copy-prompt-btn");
+      copyPrompt.setAttribute("aria-label", "Copy prompt");
+      actions.appendChild(copyPrompt);
+
+      var reuseBtn = document.createElement("button");
+      reuseBtn.type = "button";
+      reuseBtn.className = "msg-action-btn reuse-prompt-btn";
+      reuseBtn.textContent = "Reuse";
+      reuseBtn.setAttribute("aria-label", "Edit prompt in composer");
+      reuseBtn.addEventListener("click", function (evt) {
+        evt.stopPropagation();
+        if (!chatInputEl) return;
+        chatInputEl.value = content;
+        autoResizeInput();
+        chatInputEl.focus();
+      });
+      actions.appendChild(reuseBtn);
+    }
+
+    if (actions.children.length) meta.appendChild(actions);
+  }
+
   function buildMessageCard(msg) {
     var card = document.createElement("article");
     card.className = "msg-card " + (msg.role === "user" ? "msg-user" : "msg-assistant");
@@ -1053,6 +1233,7 @@
     thoughtEl.dataset.rawThoughts = rawThoughts;
     if (showThoughts && rawThoughts) {
       thoughtEl.textContent = rawThoughts;
+      thoughtEl.setAttribute("dir", detectDir(rawThoughts));
       thoughtEl.hidden = false;
     } else {
       thoughtEl.textContent = "";
@@ -1062,28 +1243,10 @@

     var body = document.createElement("div");
     body.className = "msg-body";
-    if (msg.role === "assistant" && msg.content && window.BrainViewerSegmenter) {
-      var allSegs = window.BrainViewerSegmenter.segmentBrainOutput(msg.content);
-      var fenceTexts = [];
-      allSegs.forEach(function (seg) {
-        if (seg.type === "hands_xml") {
-          fenceTexts.push(seg.raw);
-        } else if (seg.type === "code" || seg.type === "mermaid" || seg.type === "openui") {
-          var fenceLang = seg.type === "openui" ? "openui-lang" : (seg.type === "mermaid" ? "mermaid" : (seg.lang || ""));
-          fenceTexts.push(formatFencedBlock(fenceLang, seg.raw));
-        }
-      });
-      if (fenceTexts.length >= 1) {
-        var toolbar = document.createElement("div");
-        toolbar.className = "msg-toolbar";
-        var copyAllBtn = makeCopyButton(fenceTexts.join("\n\n"), "Copy all fences");
-        copyAllBtn.classList.add("copy-all-btn");
-        toolbar.appendChild(copyAllBtn);
-        card.appendChild(toolbar);
-      }
-    }
     renderSegments(msg.content || "", body);
     card.appendChild(body);
+    // Populate timestamp + minimal action buttons (hidden for streaming placeholders).
+    populateMessageActions(card, msg);
     return card;
   }

@@ -1132,6 +1295,8 @@
     streamingPreEl.className = "streaming-plain";
     streamingPreEl.dataset.placeholder = streamingReply ? "0" : "1";
     var initialText = streamingReply || "Thinking...";
+    // Seed direction from any pre-existing pending text (updated again during streaming).
+    streamingPreEl.dir = detectDir(streamingReply);
     if (typeof document.createTextNode === "function") {
       streamingTextNode = document.createTextNode(initialText);
       streamingPreEl.appendChild(streamingTextNode);
@@ -1457,6 +1622,7 @@

       var titleEl = document.createElement("span");
       titleEl.className = "session-tab-title";
+      titleEl.setAttribute("dir", "auto");
       if (sess.pinned) {
         var pinBadge = document.createElement("span");
         pinBadge.className = "session-badge-pin";
@@ -2466,6 +2632,8 @@
     autoResizeInput();
     saveDraft(activeSessionId);
     var val = chatInputEl.value || "";
+    // Auto-RTL: detect direction from actual text; keep auto when empty.
+    chatInputEl.setAttribute("dir", val.trim() ? detectDir(val) : "auto");
     if (val.charAt(0) === "/" && val.indexOf("\n") === -1 && val.indexOf(" ") === -1) {
       renderSlashMenu(val);
     } else {
@@ -3082,6 +3250,7 @@
       } else {
         var collapsed = viewerViewEl.classList.toggle("sidebar-collapsed");
         btnSidebarToggleEl.setAttribute("aria-expanded", collapsed ? "false" : "true");
+        safeSet(SIDEBAR_COLLAPSED_KEY, collapsed ? "true" : "false");
       }
     });
   }
@@ -3752,6 +3921,38 @@
       applyFocusMode(!focusMode);
       return;
     }
+    // Alt+Shift+L toggles Light/Dark theme (persisted) without stealing browser shortcuts.
+    if (
+      authenticated &&
+      evt.altKey &&
+      evt.shiftKey &&
+      !evt.ctrlKey &&
+      !evt.metaKey &&
+      String(evt.key || "").toLowerCase() === "l"
+    ) {
+      evt.preventDefault();
+      toggleTheme();
+      return;
+    }
+    // Ctrl/Cmd+K focuses session search; expand/open sidebar so the target is visible.
+    if (
+      authenticated &&
+      (evt.ctrlKey || evt.metaKey) &&
+      !evt.shiftKey &&
+      !evt.altKey &&
+      String(evt.key || "").toLowerCase() === "k"
+    ) {
+      evt.preventDefault();
+      if (isMobileViewport()) {
+        setMobileDrawer(true);
+      } else if (viewerViewEl && viewerViewEl.classList.contains("sidebar-collapsed")) {
+        viewerViewEl.classList.remove("sidebar-collapsed");
+        if (btnSidebarToggleEl) btnSidebarToggleEl.setAttribute("aria-expanded", "true");
+        safeSet(SIDEBAR_COLLAPSED_KEY, "false");
+      }
+      if (sessionSearchEl && typeof sessionSearchEl.focus === "function") sessionSearchEl.focus();
+      return;
+    }
     if (evt.key !== "Escape") return;
     // Strict Escape unwind order: inline rename (stops propagation) -> selection popover -> slash menu -> row actions -> mobile drawer -> Focus Mode.
     if (selectionPopoverOpen) {
@@ -3804,9 +4005,7 @@

   if (btnThemeToggleEl) {
     btnThemeToggleEl.addEventListener("click", function () {
-      var next = currentTheme === "light" ? "dark" : "light";
-      safeSet(THEME_STORAGE_KEY, next);
-      applyTheme(next);
+      toggleTheme();
     });
   }

diff --git a/docs/brain-viewer.md b/docs/brain-viewer.md
index d36fc90..6c82baa 100644
--- a/docs/brain-viewer.md
+++ b/docs/brain-viewer.md
@@ -39,9 +39,16 @@ systemctl --user enable --now brain-viewer.service

 - **Focus Mode (`#btn-focus-mode`, `Alt+Shift+F`):** Collapses `#inbox-sidebar`, `.app-header`, and `#acp-meta-bar` via `.chat-workspace.focus-mode`, expands `.feed` and `.composer-box` to `980px`, persists the preference in `localStorage` (`bv_focus_mode`), and keeps the floating `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`) pinned at the top-end corner so controls are always reachable.
 - **Browser Fullscreen (`#btn-fullscreen-toggle`):** Pairs `.focus-mode` with `document.documentElement.requestFullscreen()` and syncs on `fullscreenchange`. If the Fullscreen API is unavailable or rejected, it falls back cleanly to CSS Focus Mode without throwing.
-- **Escape & Shortcuts:** `Alt+Shift+F` toggles Focus Mode while authenticated; `Escape` unwinds strictly in order: inline rename -> `#selection-comment-popover` -> `#slash-menu` -> open sidebar row actions -> mobile sidebar drawer -> Focus Mode + Browser Fullscreen.
+- **Unified sidebar:** Desktop uses a `260px` collapsible sidebar (`#btn-sidebar-toggle`, persisted as `bv_sidebar_collapsed`); mobile (`<= 859px`) uses a slide-over drawer with backdrop.
+- **Escape & Shortcuts:** `Alt+Shift+F` toggles Focus Mode; `Alt+Shift+L` toggles Light/Dark theme (`bv_theme`); `Ctrl/Cmd+K` focuses session search (expanding/opening the sidebar when needed). `Escape` unwinds strictly in order: inline rename -> `#selection-comment-popover` -> `#slash-menu` -> open sidebar row actions -> mobile sidebar drawer -> Focus Mode + Browser Fullscreen.
 - **Swipe-to-Reveal & `⋯` Row Actions:** Each sidebar session row exposes a `⋯` (`.session-more-btn`) toggle and supports horizontal touch swipe-left (open) / swipe-right (close) with a vertical-scroll guard (`|dx| > |dy| * 1.2`) and single-open exclusivity.

+## Minimal Message Actions
+
+- Assistant messages show compact actions: `Copy` (full response), `Copy fences` (when fenced blocks exist), and `Expand all` / `Collapse all` (when two or more fenced blocks exist).
+- User messages show `Copy` and `Reuse` (loads the prompt into the composer for editing without submitting).
+- Messages with timestamps show a tabular `HH:MM` label; streaming placeholders hide actions until completion.
+
 ## Inline Selection Commenting (Markdown & OpenUI)

 - **Floating trigger (`#selection-comment-popover`):** Selecting `>= 2` characters inside any rendered assistant `.msg-body` (Markdown, OpenUI, or Code fences) opens a floating `Comment` pill clamped to the viewport. Selections inside `.msg-user`, `.streaming-plain`, interactive controls, or spanning multiple message cards are ignored.
@@ -55,5 +62,11 @@ systemctl --user enable --now brain-viewer.service

 ## Typography & CSP

-- **Webfonts (`display=swap`):** `brain-viewer/static/index.html` (`?v=12`) loads `Inter` (`400;500;600;700`), `Vazirmatn` (`400;500;600;700` for Persian/RTL), and `JetBrains Mono` (`400;500;600`) from Google Fonts v2, matching `DESIGN.md` and `tools/prompt-composer/theme.css` (`--gd-sans` / `--gd-mono` across Dark and Light themes).
-- **CSP allowlist (`brain-viewer/server.py`):** `_CSP` permits `style-src 'self' 'unsafe-inline' https://fonts.googleapis.com` and `font-src 'self' data: https://fonts.gstatic.com`, while keeping `script-src 'self' https://cdn.jsdelivr.net`, `connect-src 'self'`, and `frame-ancestors 'none'`.
+- **CDN-first webfonts (`display=swap`):** `brain-viewer`, prompt-composer, planner, and web-shell load `Inter`, `Vazirmatn` (Persian/RTL), and `JetBrains Mono` from Google Fonts v2 CDN. Bootstrap 5.3.3 CSS loads from pinned jsDelivr with SHA-384 SRI (`crossorigin="anonymous"`). Zero vendored frontend assets; `tools/prompt-composer/theme.css` keeps the shared `--gd-sans` / `--gd-mono` tokens across Dark and Light themes.
+- **CSP allowlist (`brain-viewer/server.py`):** `_CSP` permits `style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com` and `font-src 'self' data: https://fonts.gstatic.com`, while keeping `script-src 'self' https://cdn.jsdelivr.net`, `connect-src 'self'`, and `frame-ancestors 'none'`.
+
+## Auto-RTL (Persian / Arabic / RTL Languages)
+
+- `detectTextDirection()` in `brain-viewer/static/safe-markdown.js` scores strong RTL vs LTR characters after stripping fenced code, inline backticks, and URLs, so a Persian message that opens with an English path still renders RTL.
+- Markdown blocks stamp `dir="rtl"` or `dir="ltr"` per paragraph, heading, list item, blockquote, and table cell; `sanitizeAttrs()` validates `dir` to `ltr|rtl|auto` only.
+- Live streaming text and `#chat-input` update direction from the buffered value, while code blocks, fences, Mermaid diagrams, and timestamps stay strict `dir="ltr"` with `unicode-bidi: isolate`.
diff --git a/docs/conventions.md b/docs/conventions.md
index 8dd5884..c17b441 100644
--- a/docs/conventions.md
+++ b/docs/conventions.md
@@ -211,6 +211,13 @@ allow refined by the ZAC shell denies. `agents/cognitive-discovery.md`
 denies everything first, then allows the read-only surface, and closes
 with explicit `edit` and `shell` denies.

+## CDN-First Frontend Policy (Zero Vendoring)
+
+- All external third-party frontend CSS, fonts, and JS libraries across the repository MUST load from pinned CDNs.
+- CSS/JS: use jsDelivr with verified SHA-384 SRI hashes for versioned packages (for example Bootstrap `5.3.3` via `https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/...` with `integrity="sha384-..."` and `crossorigin="anonymous"`).
+- Webfonts: use Google Fonts v2 with `display=swap` (for example `Inter`, `Vazirmatn`, `JetBrains Mono`).
+- Never vendor third-party CSS, font binaries, or JS inside `vendor/` directories. Local project-owned assets (for example `theme.css`, app JS) remain local.
+
 ## Living Folder Docs Standard

 All vertical slices and component directories across projects in this ecosystem MUST maintain colocated documentation and decision records:
diff --git a/docs/web-shell.md b/docs/web-shell.md
index 38f5764..f03f7ff 100644
--- a/docs/web-shell.md
+++ b/docs/web-shell.md
@@ -186,6 +186,19 @@ The served page includes an in-place `Ctrl+b s` tmux tree sidebar
 - Set `WEB_SHELL_SIDEBAR=0` to bypass `scripts/web-shell-proxy.py`, exec
   `ttyd` directly, and serve the page without the sidebar.

+## Theme, fonts, and focus mode
+
+- `Alt+Shift+L` toggles Light/Dark mode and persists the choice (`web-shell-theme`). The terminal xterm palette updates live (no reload) using the Graphite Desk Light/Dark ANSI tokens.
+- `Alt+Shift+F` toggles Focus Mode (hides sidebar/mobile bar and expands the terminal). A floating `Show controls` / `Fullscreen` pill remains reachable while focused. `Escape` closes only an open mobile drawer and never exits Focus Mode (TUI-safe).
+- Google Fonts v2 CDN (`Inter`, `JetBrains Mono`, `Vazirmatn`, `display=swap`) is injected into the cached `ttyd` index in BOTH sidebar and non-sidebar modes. `ttyd` uses `"JetBrains Mono", "Vazirmatn", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace` for terminal text.
+- The proxy adds baseline HTTP security headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`) to API/auth responses and to proxied HTTP responses.
+
+## Persian / Arabic rendering and OS prerequisites
+
+- **Host runtime:** `scripts/web-shell.sh --tmux-attach` forces `LANG=C.UTF-8` when `LANG` is not UTF-8 and runs `tmux -u`, then propagates the locale with `tmux set-environment -g LANG` so Persian/Arabic glyphs pass cleanly through tmux to xterm.js.
+- **Linux workstation/host:** `sudo apt update && sudo apt install -y fonts-vazirmatn libfribidi-bin` (optional `fribidi` for visual bidi piping in CLI scripts). Set `WEB_SHELL_RENDERER=dom` in `~/.config/web-shell/env` when browser bidi shaping is preferred over the default `webgl` canvas renderer.
+- **Windows workstation:** use Windows Terminal, install `JetBrains Mono` and `Vazirmatn`, configure JetBrains Mono with Vazirmatn as fallback (DirectWrite handles Arabic/Persian shaping), and use UTF-8 (`chcp 65001`, or `LANG=C.UTF-8` inside WSL2).
+
 ## Modern TUI keyboard and copy/paste

 - `extended-keys on` with `extended-keys-format csi-u` is set on the tmux
diff --git a/mcp-planner-server/DECISIONS.md b/mcp-planner-server/DECISIONS.md
index 50ee135..5b2d57a 100644
--- a/mcp-planner-server/DECISIONS.md
+++ b/mcp-planner-server/DECISIONS.md
@@ -219,6 +219,6 @@ not initialized`.
 ## [2026-12-16] ADR-017: Dashboard scripts load from a pinned CDN

 - **Context:** `static/vendor/` stored downloaded copies of Bootstrap 5.3.3 JS and jalaali-js 1.2.6. The Manager asked downloaded JavaScript to load from a CDN.
-- **Decision:** Those two scripts load from version-pinned jsDelivr URLs with sha384 SRI. `bootstrap.min.css` stays in `static/vendor/`. The dashboard markup stays in `static/index.html`.
+- **Decision:** Those scripts load from version-pinned jsDelivr URLs with sha384 SRI. Bootstrap CSS now also loads from pinned jsDelivr CDN+SRI and Google Fonts from Google Fonts v2 (`display=swap`); no vendored third-party frontend assets remain in `static/vendor/`. The dashboard markup stays in `static/index.html`.
 - **Consequences:** The repo and the installed copy under `~/.config/opencode/mcp-planner-server/` no longer store those two `.min.js` files. A CDN miss leaves date conversion on the Gregorian fallback only when the page already handles a missing `jalaali` global, and leaves Bootstrap widgets unloaded. The stylesheet still paints.
 - **Rollback:** Restore the two script files and the local script tags, then copy them into the installed static directory and restart the planner service.
diff --git a/mcp-planner-server/README.md b/mcp-planner-server/README.md
index b12bbf9..45f6958 100644
--- a/mcp-planner-server/README.md
+++ b/mcp-planner-server/README.md
@@ -20,8 +20,7 @@ dashboard on loopback port 8108.
   `list`, `enable`, `disable`) writing `~/.config/opencode/planner-users.json`.
 - `static/index.html` — standalone dark-only dashboard (no build step, no SSE;
   30 s status polling and 60 s plan/chart polling), including the login modal
-  and the user badge. Bootstrap 5.3.3 and jalaali-js 1.2.6 load from pinned
-  jsDelivr URLs. `static/vendor/bootstrap.min.css` stays local.
+  and the user badge. Bootstrap 5.3.3 CSS/JS and Google Fonts load from pinned CDNs (jsDelivr SRI + Google Fonts v2 `display=swap`); no vendored third-party frontend assets. jalaali-js 1.2.6 loads from pinned jsDelivr.
 - `pyproject.toml` / `uv.lock` — runtime deps and lockfile.
 - `README.md` / `DECISIONS.md` — Living Folder Docs for this slice.

diff --git a/mcp-planner-server/static/index.html b/mcp-planner-server/static/index.html
index 8e90d21..05d7be3 100644
--- a/mcp-planner-server/static/index.html
+++ b/mcp-planner-server/static/index.html
@@ -1,1226 +1,2273 @@
-<!DOCTYPE html>
+<!doctype html>
 <html lang="en" data-bs-theme="dark">
-<head>
-<meta charset="UTF-8">
-<meta name="viewport" content="width=device-width, initial-scale=1.0">
-<title>Planner MCP — Local Dashboard</title>
-<link rel="stylesheet" href="/static/vendor/bootstrap.min.css">
-<link rel="stylesheet" href="/static/theme.css">
-</head>
-<body>
-
-<div class="page page-wide py-4">
-
-  <header class="d-flex align-items-center justify-content-between gap-3 border-bottom pb-3 mb-4">
-    <div class="d-flex align-items-center gap-2">
-      <span class="badge" style="background:var(--gd-accent);color:var(--gd-accent-ink)">&nbsp;</span>
-      <span class="h5 mb-0 fw-semibold">Planner MCP</span>
-    </div>
-    <div class="d-flex align-items-center gap-2" id="user-area">
-      <div class="d-none align-items-center gap-2 border rounded px-2 py-1" id="user-badge">
-        <span class="badge text-bg-dark" id="user-avatar">?</span>
-        <span class="small fw-semibold" id="user-name">—</span>
-        <span class="badge text-bg-secondary" id="user-role">—</span>
+  <head>
+    <meta charset="UTF-8" />
+    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
+    <title>Planner MCP — Local Dashboard</title>
+    <link rel="preconnect" href="https://fonts.googleapis.com" />
+    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
+    <link
+      rel="stylesheet"
+      href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&family=Vazirmatn:wght@400;500;600;700&display=swap"
+    />
+    <link
+      rel="stylesheet"
+      href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css"
+      integrity="sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH"
+      crossorigin="anonymous"
+    />
+    <link rel="stylesheet" href="/static/theme.css" />
+  </head>
+  <body>
+    <div class="page page-wide py-4">
+      <header
+        class="d-flex align-items-center justify-content-between gap-3 border-bottom pb-3 mb-4"
+      >
+        <div class="d-flex align-items-center gap-2">
+          <span
+            class="badge"
+            style="background: var(--gd-accent); color: var(--gd-accent-ink)"
+            >&nbsp;</span
+          >
+          <span class="h5 mb-0 fw-semibold">Planner MCP</span>
+        </div>
+        <div class="d-flex align-items-center gap-2" id="user-area">
+          <div
+            class="d-none align-items-center gap-2 border rounded px-2 py-1"
+            id="user-badge"
+          >
+            <span class="badge text-bg-dark" id="user-avatar">?</span>
+            <span class="small fw-semibold" id="user-name">—</span>
+            <span class="badge text-bg-secondary" id="user-role">—</span>
+          </div>
+          <button
+            type="button"
+            class="btn btn-sm btn-outline-secondary d-none"
+            id="logout-btn"
+          >
+            Logout
+          </button>
+          <span class="badge text-bg-secondary" id="status-chip"
+            ><span class="mono" id="status-dot">•</span>
+            <span id="status-text" aria-live="polite" role="status"
+              >Loading…</span
+            ></span
+          >
+        </div>
+      </header>
+
+      <!-- Stats -->
+      <div class="row g-3 mb-4">
+        <div class="col-6 col-lg-3">
+          <div class="card h-100">
+            <div class="card-body">
+              <div class="label">Total tasks</div>
+              <div class="h3 mb-0 mono" id="stat-total">—</div>
+              <div class="small text-muted">across all lanes</div>
+            </div>
+          </div>
+        </div>
+        <div class="col-6 col-lg-3">
+          <div class="card h-100">
+            <div class="card-body">
+              <div class="label">In progress</div>
+              <div class="h3 mb-0 mono" id="stat-inprogress">—</div>
+              <div class="small text-muted">active work</div>
+            </div>
+          </div>
+        </div>
+        <div class="col-6 col-lg-3">
+          <div class="card h-100">
+            <div class="card-body">
+              <div class="label">QA pending</div>
+              <div class="h3 mb-0 mono" id="stat-qa">—</div>
+              <div class="small text-muted">awaiting review</div>
+            </div>
+          </div>
+        </div>
+        <div class="col-6 col-lg-3">
+          <div class="card h-100">
+            <div class="card-body">
+              <div class="label">Completed</div>
+              <div class="h3 mb-0 mono" id="stat-completed">—</div>
+              <div class="small text-muted">closed tasks</div>
+            </div>
+          </div>
+        </div>
       </div>
-      <button type="button" class="btn btn-sm btn-outline-secondary d-none" id="logout-btn">Logout</button>
-      <span class="badge text-bg-secondary" id="status-chip"><span class="mono" id="status-dot">•</span> <span id="status-text" aria-live="polite" role="status">Loading…</span></span>
-    </div>
-  </header>
-
-  <!-- Stats -->
-  <div class="row g-3 mb-4">
-    <div class="col-6 col-lg-3">
-      <div class="card h-100"><div class="card-body">
-        <div class="label">Total tasks</div>
-        <div class="h3 mb-0 mono" id="stat-total">—</div>
-        <div class="small text-muted">across all lanes</div>
-      </div></div>
-    </div>
-    <div class="col-6 col-lg-3">
-      <div class="card h-100"><div class="card-body">
-        <div class="label">In progress</div>
-        <div class="h3 mb-0 mono" id="stat-inprogress">—</div>
-        <div class="small text-muted">active work</div>
-      </div></div>
-    </div>
-    <div class="col-6 col-lg-3">
-      <div class="card h-100"><div class="card-body">
-        <div class="label">QA pending</div>
-        <div class="h3 mb-0 mono" id="stat-qa">—</div>
-        <div class="small text-muted">awaiting review</div>
-      </div></div>
-    </div>
-    <div class="col-6 col-lg-3">
-      <div class="card h-100"><div class="card-body">
-        <div class="label">Completed</div>
-        <div class="h3 mb-0 mono" id="stat-completed">—</div>
-        <div class="small text-muted">closed tasks</div>
-      </div></div>
-    </div>
-  </div>

-  <!-- Pacing -->
-  <div class="card mb-4"><div class="card-body">
-    <div class="d-flex align-items-center justify-content-between mb-2">
-      <span class="label mb-0">Daily pacing</span>
-      <span class="mono" id="pacing-text">—</span>
-    </div>
-    <div class="progress" style="height:6px;background:var(--gd-raised)">
-      <div class="progress-bar" id="gauge-bar" style="width:0%;background:var(--gd-accent)"></div>
-    </div>
-    <div class="small text-muted mt-2" id="pacing-sub">Fetching status…</div>
-  </div></div>
-
-  <!-- Plan cockpit -->
-  <section class="mb-4" id="plan-section">
-    <div class="d-flex flex-wrap align-items-center justify-content-between gap-2 mb-2">
-      <span class="label mb-0">Plan</span>
-      <div class="d-flex gap-1" role="group" aria-label="Plan window">
-        <button type="button" class="btn btn-sm btn-outline-secondary" data-window="day">Day</button>
-        <button type="button" class="btn btn-sm btn-outline-secondary" data-window="week">Week</button>
-        <button type="button" class="btn btn-sm btn-outline-secondary" data-window="month">Month</button>
-        <button type="button" class="btn btn-sm btn-outline-secondary" id="plan-save">Save</button>
-        <button type="button" class="btn btn-sm btn-primary" id="plan-approve">Approve</button>
-      </div>
-    </div>
-    <div class="row g-3">
-      <div class="col-12 col-lg-8">
-        <div class="card h-100"><div class="card-body">
-          <div class="d-flex justify-content-between align-items-baseline mb-2">
-            <span class="label mb-0" id="plan-title">—</span>
-            <span class="small text-muted mono" id="plan-totals"></span>
+      <!-- Pacing -->
+      <div class="card mb-4">
+        <div class="card-body">
+          <div class="d-flex align-items-center justify-content-between mb-2">
+            <span class="label mb-0">Daily pacing</span>
+            <span class="mono" id="pacing-text">—</span>
+          </div>
+          <div
+            class="progress"
+            style="height: 6px; background: var(--gd-raised)"
+          >
+            <div
+              class="progress-bar"
+              id="gauge-bar"
+              style="width: 0%; background: var(--gd-accent)"
+            ></div>
           </div>
-          <div id="plan-view"></div>
-          <div class="small text-muted mt-2">Done means a completed task carrying a deadline in this range. Lead time comes from task time stamps (<span class="mono">Started</span> → <span class="mono">Finished</span>); unstamped tasks never count.</div>
-          <div id="plan-chart" class="mt-3"></div>
-          <div class="label mt-3 mb-1">Lead time</div>
-          <div id="hours-chart"><div class="small text-muted">Loading…</div></div>
-          <div class="label mt-3 mb-1">Cumulative flow (derived)</div>
-          <div id="cfd-chart"><div class="small text-muted">Loading…</div></div>
-          <div class="label mt-3 mb-1">Control chart (lead time)</div>
-          <div id="control-chart"><div class="small text-muted">Loading…</div></div>
-        </div></div>
+          <div class="small text-muted mt-2" id="pacing-sub">
+            Fetching status…
+          </div>
+        </div>
       </div>
-      <div class="col-12 col-lg-4">
-        <div class="card h-100"><div class="card-body">
-          <div class="label mb-2">Deadlines</div>
-          <div id="deadline-rail"></div>
-        </div></div>
+
+      <!-- Plan cockpit -->
+      <section class="mb-4" id="plan-section">
+        <div
+          class="d-flex flex-wrap align-items-center justify-content-between gap-2 mb-2"
+        >
+          <span class="label mb-0">Plan</span>
+          <div class="d-flex gap-1" role="group" aria-label="Plan window">
+            <button
+              type="button"
+              class="btn btn-sm btn-outline-secondary"
+              data-window="day"
+            >
+              Day
+            </button>
+            <button
+              type="button"
+              class="btn btn-sm btn-outline-secondary"
+              data-window="week"
+            >
+              Week
+            </button>
+            <button
+              type="button"
+              class="btn btn-sm btn-outline-secondary"
+              data-window="month"
+            >
+              Month
+            </button>
+            <button
+              type="button"
+              class="btn btn-sm btn-outline-secondary"
+              id="plan-save"
+            >
+              Save
+            </button>
+            <button
+              type="button"
+              class="btn btn-sm btn-primary"
+              id="plan-approve"
+            >
+              Approve
+            </button>
+          </div>
+        </div>
+        <div class="row g-3">
+          <div class="col-12 col-lg-8">
+            <div class="card h-100">
+              <div class="card-body">
+                <div
+                  class="d-flex justify-content-between align-items-baseline mb-2"
+                >
+                  <span class="label mb-0" id="plan-title">—</span>
+                  <span class="small text-muted mono" id="plan-totals"></span>
+                </div>
+                <div id="plan-view"></div>
+                <div class="small text-muted mt-2">
+                  Done means a completed task carrying a deadline in this range.
+                  Lead time comes from task time stamps (<span class="mono"
+                    >Started</span
+                  >
+                  → <span class="mono">Finished</span>); unstamped tasks never
+                  count.
+                </div>
+                <div id="plan-chart" class="mt-3"></div>
+                <div class="label mt-3 mb-1">Lead time</div>
+                <div id="hours-chart">
+                  <div class="small text-muted">Loading…</div>
+                </div>
+                <div class="label mt-3 mb-1">Cumulative flow (derived)</div>
+                <div id="cfd-chart">
+                  <div class="small text-muted">Loading…</div>
+                </div>
+                <div class="label mt-3 mb-1">Control chart (lead time)</div>
+                <div id="control-chart">
+                  <div class="small text-muted">Loading…</div>
+                </div>
+              </div>
+            </div>
+          </div>
+          <div class="col-12 col-lg-4">
+            <div class="card h-100">
+              <div class="card-body">
+                <div class="label mb-2">Deadlines</div>
+                <div id="deadline-rail"></div>
+              </div>
+            </div>
+          </div>
+        </div>
+      </section>
+
+      <!-- Project + refresh -->
+      <div class="d-flex flex-wrap align-items-end gap-2 mb-4">
+        <div>
+          <label class="form-label" for="project-select">Project</label>
+          <select
+            id="project-select"
+            class="form-select form-select-sm"
+            style="min-width: 20rem"
+          ></select>
+        </div>
+        <button
+          type="button"
+          class="btn btn-sm btn-outline-secondary"
+          id="refresh-btn"
+        >
+          Refresh
+        </button>
       </div>
-    </div>
-  </section>

-  <!-- Project + refresh -->
-  <div class="d-flex flex-wrap align-items-end gap-2 mb-4">
-    <div>
-      <label class="form-label" for="project-select">Project</label>
-      <select id="project-select" class="form-select form-select-sm" style="min-width:20rem"></select>
+      <!-- Lanes -->
+      <section class="mb-4">
+        <div class="d-flex align-items-center justify-content-between mb-2">
+          <span class="label mb-0">Kanban lanes</span>
+        </div>
+        <input
+          type="search"
+          id="board-search"
+          class="form-control form-control-sm mb-3"
+          placeholder="Filter tasks by ID or title…"
+          autocomplete="off"
+          aria-label="Filter tasks"
+        />
+        <div class="d-flex justify-content-end mb-2">
+          <button
+            type="button"
+            class="btn btn-sm btn-outline-secondary d-none"
+            id="mine-toggle"
+            aria-pressed="false"
+          >
+            Mine only
+          </button>
+        </div>
+        <div class="row g-3" id="lanes-grid"></div>
+      </section>
+
+      <!-- Milestones -->
+      <section class="mb-4">
+        <div class="label mb-2">Milestones</div>
+        <div id="milestone-tree"></div>
+      </section>
+
+      <!-- Timeline -->
+      <section class="mb-4">
+        <div class="label mb-2">Timeline (Gregorian + Jalali)</div>
+        <div id="timeline" class="cal"></div>
+      </section>
     </div>
-    <button type="button" class="btn btn-sm btn-outline-secondary" id="refresh-btn">Refresh</button>
-  </div>

-  <!-- Lanes -->
-  <section class="mb-4">
-    <div class="d-flex align-items-center justify-content-between mb-2">
-      <span class="label mb-0">Kanban lanes</span>
-    </div>
-    <input type="search" id="board-search" class="form-control form-control-sm mb-3" placeholder="Filter tasks by ID or title…" autocomplete="off" aria-label="Filter tasks">
-    <div class="d-flex justify-content-end mb-2"><button type="button" class="btn btn-sm btn-outline-secondary d-none" id="mine-toggle" aria-pressed="false">Mine only</button></div>
-    <div class="row g-3" id="lanes-grid"></div>
-  </section>
-
-  <!-- Milestones -->
-  <section class="mb-4">
-    <div class="label mb-2">Milestones</div>
-    <div id="milestone-tree"></div>
-  </section>
-
-  <!-- Timeline -->
-  <section class="mb-4">
-    <div class="label mb-2">Timeline (Gregorian + Jalali)</div>
-    <div id="timeline" class="cal"></div>
-  </section>
-
-</div>
-
-<!-- Login overlay -->
-<div class="gd-overlay hidden" id="login-modal" role="dialog" aria-modal="true" aria-labelledby="login-title">
-  <div class="gd-panel gd-panel-md p-4" role="document">
-    <h2 class="h6 mb-1" id="login-title">Sign in to Planner</h2>
-    <p class="small text-muted mb-3">Authentication is enabled on this server.</p>
-    <form id="login-form" method="post" action="#" novalidate>
-      <div class="small mb-2" id="login-err" role="alert" style="color:var(--gd-danger);min-height:1.2em"></div>
-      <div class="mb-2">
-        <label class="form-label" for="login-username">Username</label>
-        <input type="text" id="login-username" name="username" class="form-control form-control-sm"
-               placeholder="Username" autocomplete="username" autocapitalize="none" spellcheck="false" required>
-      </div>
-      <div class="mb-3">
-        <label class="form-label" for="login-password">Password</label>
-        <input type="password" id="login-password" name="password" class="form-control form-control-sm"
-               placeholder="Password" autocomplete="current-password" required>
-      </div>
-      <div class="d-flex gap-2 justify-content-end">
-        <button type="button" class="btn btn-sm btn-outline-secondary" id="login-cancel">Cancel</button>
-        <button type="submit" class="btn btn-sm btn-primary" id="login-btn">Sign in</button>
+    <!-- Login overlay -->
+    <div
+      class="gd-overlay hidden"
+      id="login-modal"
+      role="dialog"
+      aria-modal="true"
+      aria-labelledby="login-title"
+    >
+      <div class="gd-panel gd-panel-md p-4" role="document">
+        <h2 class="h6 mb-1" id="login-title">Sign in to Planner</h2>
+        <p class="small text-muted mb-3">
+          Authentication is enabled on this server.
+        </p>
+        <form id="login-form" method="post" action="#" novalidate>
+          <div
+            class="small mb-2"
+            id="login-err"
+            role="alert"
+            style="color: var(--gd-danger); min-height: 1.2em"
+          ></div>
+          <div class="mb-2">
+            <label class="form-label" for="login-username">Username</label>
+            <input
+              type="text"
+              id="login-username"
+              name="username"
+              class="form-control form-control-sm"
+              placeholder="Username"
+              autocomplete="username"
+              autocapitalize="none"
+              spellcheck="false"
+              required
+            />
+          </div>
+          <div class="mb-3">
+            <label class="form-label" for="login-password">Password</label>
+            <input
+              type="password"
+              id="login-password"
+              name="password"
+              class="form-control form-control-sm"
+              placeholder="Password"
+              autocomplete="current-password"
+              required
+            />
+          </div>
+          <div class="d-flex gap-2 justify-content-end">
+            <button
+              type="button"
+              class="btn btn-sm btn-outline-secondary"
+              id="login-cancel"
+            >
+              Cancel
+            </button>
+            <button type="submit" class="btn btn-sm btn-primary" id="login-btn">
+              Sign in
+            </button>
+          </div>
+        </form>
       </div>
-    </form>
-  </div>
-</div>
-
-<!-- Task overlay -->
-<div class="gd-overlay hidden" id="task-modal" role="dialog" aria-modal="true" aria-labelledby="task-modal-title">
-  <div class="gd-panel gd-panel-lg" role="document">
-    <div class="d-flex align-items-start justify-content-between gap-3 p-3 border-bottom">
-      <h2 class="h6 mb-0" id="task-modal-title">Task</h2>
-      <div class="d-flex gap-2">
-        <button type="button" class="btn btn-sm btn-outline-secondary" id="task-modal-link">Copy link</button>
-        <button type="button" class="btn btn-sm btn-outline-secondary" id="task-modal-close">Close</button>
+    </div>
+
+    <!-- Task overlay -->
+    <div
+      class="gd-overlay hidden"
+      id="task-modal"
+      role="dialog"
+      aria-modal="true"
+      aria-labelledby="task-modal-title"
+    >
+      <div class="gd-panel gd-panel-lg" role="document">
+        <div
+          class="d-flex align-items-start justify-content-between gap-3 p-3 border-bottom"
+        >
+          <h2 class="h6 mb-0" id="task-modal-title">Task</h2>
+          <div class="d-flex gap-2">
+            <button
+              type="button"
+              class="btn btn-sm btn-outline-secondary"
+              id="task-modal-link"
+            >
+              Copy link
+            </button>
+            <button
+              type="button"
+              class="btn btn-sm btn-outline-secondary"
+              id="task-modal-close"
+            >
+              Close
+            </button>
+          </div>
+        </div>
+        <div class="small text-muted px-3 pt-2 mono" id="task-modal-meta"></div>
+        <div id="task-modal-body"></div>
       </div>
     </div>
-    <div class="small text-muted px-3 pt-2 mono" id="task-modal-meta"></div>
-    <div id="task-modal-body"></div>
-  </div>
-</div>
-
-<script src="https://cdn.jsdelivr.net/npm/jalaali-js@1.2.6/dist/jalaali.min.js" integrity="sha384-OAaPC4+PqsOya3ym5TBoZjseLlGhwsfi+dL/97nM5kiMg4Ociurrspyn7biDiYx3" crossorigin="anonymous"></script>
-<script>
-(function () {
-  // Absolute origin form only: building from location.href would leak the
-  // query string (?task=283) into the API URL (?task=283api/status hits the
-  // dashboard route and returns HTML with 200), which is exactly the
-  // "board served a page" failure on deep links.
-  const BASE_STATUS_URL = window.location.origin + '/api/status';
-  let currentProject = '';
-  // Rebuilding the project selector on every 30 s poll closed an open dropdown
-  // and lost keyboard focus, so only a real project-list change rebuilds it.
-  let lastProjectSignature = '';
-  let query = '';
-  let lastData = null;
-  let archiveOpen = false;
-  try { archiveOpen = window.localStorage.getItem('planner-archive-open') === '1'; } catch (e) { archiveOpen = false; }
-
-  const elements = {
-    total: document.getElementById('stat-total'),
-    inprogress: document.getElementById('stat-inprogress'),
-    qa: document.getElementById('stat-qa'),
-    completed: document.getElementById('stat-completed'),
-    statusChip: document.getElementById('status-chip'),
-    statusText: document.getElementById('status-text'),
-    lanesGrid: document.getElementById('lanes-grid'),
-    milestoneTree: document.getElementById('milestone-tree'),
-    timeline: document.getElementById('timeline'),
-    pacingText: document.getElementById('pacing-text'),
-    pacingSub: document.getElementById('pacing-sub'),
-    gaugeBar: document.getElementById('gauge-bar'),
-    refreshBtn: document.getElementById('refresh-btn'),
-    projectSelect: document.getElementById('project-select'),
-    search: document.getElementById('board-search'),
-    planView: document.getElementById('plan-view'),
-    planTitle: document.getElementById('plan-title'),
-    planTotals: document.getElementById('plan-totals'),
-    planChart: document.getElementById('plan-chart'),
-    hoursChart: document.getElementById('hours-chart'),
-    cfdChart: document.getElementById('cfd-chart'),
-    controlChart: document.getElementById('control-chart'),
-    deadlineRail: document.getElementById('deadline-rail'),
-    taskModal: document.getElementById('task-modal'),
-    taskModalTitle: document.getElementById('task-modal-title'),
-    taskModalMeta: document.getElementById('task-modal-meta'),
-    taskModalBody: document.getElementById('task-modal-body'),
-    taskModalClose: document.getElementById('task-modal-close'),
-    taskModalLink: document.getElementById('task-modal-link'),
-  };
-  let planWindow = 'week';
-  try { planWindow = window.localStorage.getItem('planner-plan-window') || 'week'; } catch (e) { planWindow = 'week'; }
-  let modalTaskId = '';
-  let planDays = [];
-  let planCommitted = {};
-  let mineOnly = false;
-  let currentUser = '';
-  // Deep link (?task=<id>) waits for the first successful status: only then
-  // are the project root and the auth state known, so the modal fetch can
-  // carry ?project_root= instead of failing into a dead 401 box.
-  let pendingDeepTask = null;
-  try { pendingDeepTask = new URLSearchParams(window.location.search).get('task'); } catch (e) { pendingDeepTask = null; }
-  // Task id to reopen automatically right after a successful login.
-  let pendingTaskModalId = '';
-
-  const JALALI_MONTHS = ['Farvardin', 'Ordibehesht', 'Khordad', 'Tir', 'Mordad', 'Shahrivar', 'Mehr', 'Aban', 'Azar', 'Dey', 'Bahman', 'Esfand'];
-
-  // Jalali conversion comes from jalaali-js 1.2.6 on jsDelivr (MIT), not from a
-  // hand-rolled algorithm: the previous snippet got leap years and month
-  // boundaries wrong. A missing library falls back to the Gregorian day.
-  function jalaliOf(date) {
-    if (!window.jalaali) return null;
-    return window.jalaali.toJalaali(date.getFullYear(), date.getMonth() + 1, date.getDate());
-  }
-
-  // The Gregorian day shown beside a Jalali date must come from the same
-  // local calendar components. toISOString() shifts to UTC, so in UTC+ zones
-  // the tooltip showed the previous day for the first hours after midnight.
-  function localISO(d) {
-    const month = String(d.getMonth() + 1).padStart(2, '0');
-    const day = String(d.getDate()).padStart(2, '0');
-    return d.getFullYear() + '-' + month + '-' + day;
-  }
-
-  function formatJalali(d) {
-    const j = jalaliOf(d);
-    if (!j) return localISO(d);
-    return j.jd + ' ' + JALALI_MONTHS[j.jm - 1] + ' ' + j.jy;
-  }
-
-  function statusUrl() {
-    return currentProject ? BASE_STATUS_URL + '?project_root=' + encodeURIComponent(currentProject) : BASE_STATUS_URL;
-  }
-
-  // Cache-buster: API responses must never be served from an edge or browser
-  // cache entry. A poisoned HTML entry cached for one exact URL keeps matching
-  // every identical request, so each GET carries a unique timestamp.
-  function bust(url) {
-    return url + (url.indexOf('?') >= 0 ? '&' : '?') + '_t=' + Date.now();
-  }
-
-  // Never leave the previous project's cards on screen while a new project
-  // loads, and never keep them after a 401/403. A stale board with a new
-  // dropdown value is misleading and was the source of "wrong project" reports.
-  function clearBoard() {
-    lastData = null;
-    elements.lanesGrid.innerHTML = '<div class="text-muted small p-3">Loading…</div>';
-    elements.milestoneTree.innerHTML = '<div class="text-muted small">Loading…</div>';
-    elements.planView.innerHTML = '<div class="text-muted small">Loading…</div>';
-    // Clear every derived panel: a project switch used to keep the previous
-    // project's timeline and charts visible behind the new dropdown value.
-    elements.timeline.innerHTML = '';
-    elements.hoursChart.innerHTML = '<div class="small text-muted">Loading…</div>';
-    elements.cfdChart.innerHTML = '<div class="small text-muted">Loading…</div>';
-    elements.controlChart.innerHTML = '<div class="small text-muted">Loading…</div>';
-    elements.deadlineRail.innerHTML = '<div class="small text-muted">Loading…</div>';
-    elements.statusChip.className = 'badge text-bg-secondary';
-    elements.statusText.textContent = 'Loading…';
-  }
-
-  async function fetchStatus(retry) {
-    try {
-      const resp = await fetch(bust(statusUrl()), { cache: 'no-cache' });
-      if (resp.status === 401) {
-        clearBoard();
-        hideUserBadge();
-        showLoginModal();
-        elements.statusChip.className = 'badge text-bg-danger';
-        elements.statusText.textContent = 'Sign in required';
-        return;
-      }
-      if (resp.status === 403) {
-        clearBoard();
-        elements.statusChip.className = 'badge text-bg-danger';
-        elements.statusText.textContent = 'Access denied for this project';
-        return;
-      }
-      if (!resp.ok) throw new Error('HTTP ' + resp.status);
-      // Defensive parse: the edge occasionally serves an HTML page with 200
-      // for /api/* (lapsed edge login), and a poisoned cache entry can replay
-      // it for one exact URL indefinitely. Retry once (transients pass), then
-      // diagnose with the content type instead of dumping the token.
-      const contentType = resp.headers.get('content-type') || 'unknown type';
-      const text = await resp.text();
-      let data = null;
-      let parsed = false;
-      try { data = JSON.parse(text); parsed = true; } catch (e) { parsed = false; }
-      if (!parsed || /^\s*</.test(text)) {
-        if (!retry) {
-          await new Promise(function (resolve) { setTimeout(resolve, 1500); });
-          return fetchStatus(true);
+
+    <script
+      src="https://cdn.jsdelivr.net/npm/jalaali-js@1.2.6/dist/jalaali.min.js"
+      integrity="sha384-OAaPC4+PqsOya3ym5TBoZjseLlGhwsfi+dL/97nM5kiMg4Ociurrspyn7biDiYx3"
+      crossorigin="anonymous"
+    ></script>
+    <script>
+      (function () {
+        // Absolute origin form only: building from location.href would leak the
+        // query string (?task=283) into the API URL (?task=283api/status hits the
+        // dashboard route and returns HTML with 200), which is exactly the
+        // "board served a page" failure on deep links.
+        const BASE_STATUS_URL = window.location.origin + "/api/status";
+        let currentProject = "";
+        // Rebuilding the project selector on every 30 s poll closed an open dropdown
+        // and lost keyboard focus, so only a real project-list change rebuilds it.
+        let lastProjectSignature = "";
+        let query = "";
+        let lastData = null;
+        let archiveOpen = false;
+        try {
+          archiveOpen =
+            window.localStorage.getItem("planner-archive-open") === "1";
+        } catch (e) {
+          archiveOpen = false;
+        }
+
+        const elements = {
+          total: document.getElementById("stat-total"),
+          inprogress: document.getElementById("stat-inprogress"),
+          qa: document.getElementById("stat-qa"),
+          completed: document.getElementById("stat-completed"),
+          statusChip: document.getElementById("status-chip"),
+          statusText: document.getElementById("status-text"),
+          lanesGrid: document.getElementById("lanes-grid"),
+          milestoneTree: document.getElementById("milestone-tree"),
+          timeline: document.getElementById("timeline"),
+          pacingText: document.getElementById("pacing-text"),
+          pacingSub: document.getElementById("pacing-sub"),
+          gaugeBar: document.getElementById("gauge-bar"),
+          refreshBtn: document.getElementById("refresh-btn"),
+          projectSelect: document.getElementById("project-select"),
+          search: document.getElementById("board-search"),
+          planView: document.getElementById("plan-view"),
+          planTitle: document.getElementById("plan-title"),
+          planTotals: document.getElementById("plan-totals"),
+          planChart: document.getElementById("plan-chart"),
+          hoursChart: document.getElementById("hours-chart"),
+          cfdChart: document.getElementById("cfd-chart"),
+          controlChart: document.getElementById("control-chart"),
+          deadlineRail: document.getElementById("deadline-rail"),
+          taskModal: document.getElementById("task-modal"),
+          taskModalTitle: document.getElementById("task-modal-title"),
+          taskModalMeta: document.getElementById("task-modal-meta"),
+          taskModalBody: document.getElementById("task-modal-body"),
+          taskModalClose: document.getElementById("task-modal-close"),
+          taskModalLink: document.getElementById("task-modal-link"),
+        };
+        let planWindow = "week";
+        try {
+          planWindow =
+            window.localStorage.getItem("planner-plan-window") || "week";
+        } catch (e) {
+          planWindow = "week";
+        }
+        let modalTaskId = "";
+        let planDays = [];
+        let planCommitted = {};
+        let mineOnly = false;
+        let currentUser = "";
+        // Deep link (?task=<id>) waits for the first successful status: only then
+        // are the project root and the auth state known, so the modal fetch can
+        // carry ?project_root= instead of failing into a dead 401 box.
+        let pendingDeepTask = null;
+        try {
+          pendingDeepTask = new URLSearchParams(window.location.search).get(
+            "task",
+          );
+        } catch (e) {
+          pendingDeepTask = null;
+        }
+        // Task id to reopen automatically right after a successful login.
+        let pendingTaskModalId = "";
+
+        const JALALI_MONTHS = [
+          "Farvardin",
+          "Ordibehesht",
+          "Khordad",
+          "Tir",
+          "Mordad",
+          "Shahrivar",
+          "Mehr",
+          "Aban",
+          "Azar",
+          "Dey",
+          "Bahman",
+          "Esfand",
+        ];
+
+        // Jalali conversion comes from jalaali-js 1.2.6 on jsDelivr (MIT), not from a
+        // hand-rolled algorithm: the previous snippet got leap years and month
+        // boundaries wrong. A missing library falls back to the Gregorian day.
+        function jalaliOf(date) {
+          if (!window.jalaali) return null;
+          return window.jalaali.toJalaali(
+            date.getFullYear(),
+            date.getMonth() + 1,
+            date.getDate(),
+          );
+        }
+
+        // The Gregorian day shown beside a Jalali date must come from the same
+        // local calendar components. toISOString() shifts to UTC, so in UTC+ zones
+        // the tooltip showed the previous day for the first hours after midnight.
+        function localISO(d) {
+          const month = String(d.getMonth() + 1).padStart(2, "0");
+          const day = String(d.getDate()).padStart(2, "0");
+          return d.getFullYear() + "-" + month + "-" + day;
         }
-        throw new Error(/^\s*</.test(text)
-          ? 'board served a page (' + contentType + ') instead of data (edge login expired or /api/* misrouted)'
-          : 'board served invalid data (' + contentType + ')');
-      }
-      // render() reports whether the payload was usable. A 200 response can
-      // still carry {"error": "..."}; in that case keep the danger badge
-      // instead of claiming the board is healthy.
-      if (!render(data)) return;
-      elements.statusChip.className = 'badge text-bg-success';
-      elements.statusText.textContent = 'Server reachable';
-      if (pendingDeepTask) {
-        const deepId = pendingDeepTask;
-        pendingDeepTask = null;
-        openTaskModal(deepId);
-      }
-    } catch (err) {
-      elements.statusChip.className = 'badge text-bg-danger';
-      elements.statusText.textContent = 'Server unreachable: ' + err.message;
-    }
-  }
-
-  function escapeHtml(value) {
-    return String(value == null ? '' : value)
-      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
-      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
-  }
-
-  function render(data) {
-    if (data.error) {
-      elements.statusChip.className = 'badge text-bg-danger';
-      elements.statusText.textContent = 'Error: ' + (data.detail || data.error);
-      return false;
-    }
-    lastData = data;
-
-    const total = data.total_tasks || 0;
-    const inProgress = data.in_progress || 0;
-    const qaPending = data.qa_pending || 0;
-    const completed = data.completed || 0;
-
-    elements.total.textContent = total;
-    elements.inprogress.textContent = inProgress;
-    elements.qa.textContent = qaPending;
-    elements.completed.textContent = completed;
-
-    const today = data.today || { done: 0, target: 3, open: 0 };
-    const pct = Math.min(100, Math.round((today.done / today.target) * 100));
-    elements.pacingText.textContent = today.done + '/' + today.target;
-    elements.gaugeBar.style.width = pct + '%';
-    elements.pacingSub.textContent = qaPending > 0
-      ? qaPending + ' task(s) awaiting QA — claim paused'
-      : (today.open > 0 ? today.open + ' task(s) still open today' : 'Quota reached');
-
-    const projects = data.projects || [];
-    if (projects.length) {
-      const signature = projects.map(function (p) { return p.path + '|' + p.label; }).join('||');
-      if (signature !== lastProjectSignature) {
-        lastProjectSignature = signature;
-        elements.projectSelect.innerHTML = projects.map(p =>
-          '<option value="' + escapeHtml(p.path) + '"' + (p.path === data.project_root ? ' selected' : '') + '>' + escapeHtml(p.label) + '</option>'
-        ).join('');
-      }
-      currentProject = data.project_root || projects[0].path;
-    }
-
-    // Lanes are updated separately so typing in the search box does not
-    // rebuild milestones, the timeline, or the project selector.
-    renderLanes(data);
-
-    // Milestones
-    const tree = data.milestone_tree || {};
-    // Remember which milestone nodes the user collapsed. A full status poll
-    // used to reset every node to expanded, losing their reading position.
-    const collapsedMilestones = new Set();
-    elements.milestoneTree.querySelectorAll('.ms-node.collapsed').forEach(function (node) {
-      if (node.dataset.ms) collapsedMilestones.add(node.dataset.ms);
-    });
-    elements.milestoneTree.innerHTML = '';
-    if (!tree || Object.keys(tree).length === 0) {
-      elements.milestoneTree.innerHTML = '<div class="text-muted small">No milestones defined.</div>';
-    } else {
-      Object.entries(tree).forEach(function (entry) {
-        const ms = entry[0];
-        const items = entry[1];
-        const node = document.createElement('div');
-        node.className = 'ms-node';
-        node.dataset.ms = ms;
-        if (collapsedMilestones.has(ms)) node.classList.add('collapsed');
-        const done = items.filter(function (i) { return i.status === 'closed'; }).length;
-        node.innerHTML = '<div class="d-flex align-items-center gap-2">' +
-          '<button type="button" class="btn btn-sm btn-outline-secondary py-0 px-1" data-arrow aria-label="Toggle milestone ' + escapeHtml(ms) + '" aria-expanded="' + (collapsedMilestones.has(ms) ? 'false' : 'true') + '">▾</button>' +
-          '<strong class="small">' + escapeHtml(ms) + '</strong>' +
-          '<span class="text-muted small mono">' + done + '/' + items.length + '</span></div>' +
-          '<div class="children mt-1">' + items.map(function (i) {
-            return '<div class="small text-muted">• ' + escapeHtml(i.title || i.name || 'untitled') + ' [' + escapeHtml(i.status || 'open') + ']</div>';
-          }).join('') + '</div>';
-        node.querySelector('[data-arrow]').addEventListener('click', function () {
-          const isCollapsed = node.classList.toggle('collapsed');
-          this.setAttribute('aria-expanded', isCollapsed ? 'false' : 'true');
-          this.textContent = isCollapsed ? '▸' : '▾';
+
+        function formatJalali(d) {
+          const j = jalaliOf(d);
+          if (!j) return localISO(d);
+          return j.jd + " " + JALALI_MONTHS[j.jm - 1] + " " + j.jy;
+        }
+
+        function statusUrl() {
+          return currentProject
+            ? BASE_STATUS_URL +
+                "?project_root=" +
+                encodeURIComponent(currentProject)
+            : BASE_STATUS_URL;
+        }
+
+        // Cache-buster: API responses must never be served from an edge or browser
+        // cache entry. A poisoned HTML entry cached for one exact URL keeps matching
+        // every identical request, so each GET carries a unique timestamp.
+        function bust(url) {
+          return url + (url.indexOf("?") >= 0 ? "&" : "?") + "_t=" + Date.now();
+        }
+
+        // Never leave the previous project's cards on screen while a new project
+        // loads, and never keep them after a 401/403. A stale board with a new
+        // dropdown value is misleading and was the source of "wrong project" reports.
+        function clearBoard() {
+          lastData = null;
+          elements.lanesGrid.innerHTML =
+            '<div class="text-muted small p-3">Loading…</div>';
+          elements.milestoneTree.innerHTML =
+            '<div class="text-muted small">Loading…</div>';
+          elements.planView.innerHTML =
+            '<div class="text-muted small">Loading…</div>';
+          // Clear every derived panel: a project switch used to keep the previous
+          // project's timeline and charts visible behind the new dropdown value.
+          elements.timeline.innerHTML = "";
+          elements.hoursChart.innerHTML =
+            '<div class="small text-muted">Loading…</div>';
+          elements.cfdChart.innerHTML =
+            '<div class="small text-muted">Loading…</div>';
+          elements.controlChart.innerHTML =
+            '<div class="small text-muted">Loading…</div>';
+          elements.deadlineRail.innerHTML =
+            '<div class="small text-muted">Loading…</div>';
+          elements.statusChip.className = "badge text-bg-secondary";
+          elements.statusText.textContent = "Loading…";
+        }
+
+        async function fetchStatus(retry) {
+          try {
+            const resp = await fetch(bust(statusUrl()), { cache: "no-cache" });
+            if (resp.status === 401) {
+              clearBoard();
+              hideUserBadge();
+              showLoginModal();
+              elements.statusChip.className = "badge text-bg-danger";
+              elements.statusText.textContent = "Sign in required";
+              return;
+            }
+            if (resp.status === 403) {
+              clearBoard();
+              elements.statusChip.className = "badge text-bg-danger";
+              elements.statusText.textContent =
+                "Access denied for this project";
+              return;
+            }
+            if (!resp.ok) throw new Error("HTTP " + resp.status);
+            // Defensive parse: the edge occasionally serves an HTML page with 200
+            // for /api/* (lapsed edge login), and a poisoned cache entry can replay
+            // it for one exact URL indefinitely. Retry once (transients pass), then
+            // diagnose with the content type instead of dumping the token.
+            const contentType =
+              resp.headers.get("content-type") || "unknown type";
+            const text = await resp.text();
+            let data = null;
+            let parsed = false;
+            try {
+              data = JSON.parse(text);
+              parsed = true;
+            } catch (e) {
+              parsed = false;
+            }
+            if (!parsed || /^\s*</.test(text)) {
+              if (!retry) {
+                await new Promise(function (resolve) {
+                  setTimeout(resolve, 1500);
+                });
+                return fetchStatus(true);
+              }
+              throw new Error(
+                /^\s*</.test(text)
+                  ? "board served a page (" +
+                      contentType +
+                      ") instead of data (edge login expired or /api/* misrouted)"
+                  : "board served invalid data (" + contentType + ")",
+              );
+            }
+            // render() reports whether the payload was usable. A 200 response can
+            // still carry {"error": "..."}; in that case keep the danger badge
+            // instead of claiming the board is healthy.
+            if (!render(data)) return;
+            elements.statusChip.className = "badge text-bg-success";
+            elements.statusText.textContent = "Server reachable";
+            if (pendingDeepTask) {
+              const deepId = pendingDeepTask;
+              pendingDeepTask = null;
+              openTaskModal(deepId);
+            }
+          } catch (err) {
+            elements.statusChip.className = "badge text-bg-danger";
+            elements.statusText.textContent =
+              "Server unreachable: " + err.message;
+          }
+        }
+
+        function escapeHtml(value) {
+          return String(value == null ? "" : value)
+            .replace(/&/g, "&amp;")
+            .replace(/</g, "&lt;")
+            .replace(/>/g, "&gt;")
+            .replace(/"/g, "&quot;")
+            .replace(/'/g, "&#39;");
+        }
+
+        function render(data) {
+          if (data.error) {
+            elements.statusChip.className = "badge text-bg-danger";
+            elements.statusText.textContent =
+              "Error: " + (data.detail || data.error);
+            return false;
+          }
+          lastData = data;
+
+          const total = data.total_tasks || 0;
+          const inProgress = data.in_progress || 0;
+          const qaPending = data.qa_pending || 0;
+          const completed = data.completed || 0;
+
+          elements.total.textContent = total;
+          elements.inprogress.textContent = inProgress;
+          elements.qa.textContent = qaPending;
+          elements.completed.textContent = completed;
+
+          const today = data.today || { done: 0, target: 3, open: 0 };
+          const pct = Math.min(
+            100,
+            Math.round((today.done / today.target) * 100),
+          );
+          elements.pacingText.textContent = today.done + "/" + today.target;
+          elements.gaugeBar.style.width = pct + "%";
+          elements.pacingSub.textContent =
+            qaPending > 0
+              ? qaPending + " task(s) awaiting QA — claim paused"
+              : today.open > 0
+                ? today.open + " task(s) still open today"
+                : "Quota reached";
+
+          const projects = data.projects || [];
+          if (projects.length) {
+            const signature = projects
+              .map(function (p) {
+                return p.path + "|" + p.label;
+              })
+              .join("||");
+            if (signature !== lastProjectSignature) {
+              lastProjectSignature = signature;
+              elements.projectSelect.innerHTML = projects
+                .map(
+                  (p) =>
+                    '<option value="' +
+                    escapeHtml(p.path) +
+                    '"' +
+                    (p.path === data.project_root ? " selected" : "") +
+                    ">" +
+                    escapeHtml(p.label) +
+                    "</option>",
+                )
+                .join("");
+            }
+            currentProject = data.project_root || projects[0].path;
+          }
+
+          // Lanes are updated separately so typing in the search box does not
+          // rebuild milestones, the timeline, or the project selector.
+          renderLanes(data);
+
+          // Milestones
+          const tree = data.milestone_tree || {};
+          // Remember which milestone nodes the user collapsed. A full status poll
+          // used to reset every node to expanded, losing their reading position.
+          const collapsedMilestones = new Set();
+          elements.milestoneTree
+            .querySelectorAll(".ms-node.collapsed")
+            .forEach(function (node) {
+              if (node.dataset.ms) collapsedMilestones.add(node.dataset.ms);
+            });
+          elements.milestoneTree.innerHTML = "";
+          if (!tree || Object.keys(tree).length === 0) {
+            elements.milestoneTree.innerHTML =
+              '<div class="text-muted small">No milestones defined.</div>';
+          } else {
+            Object.entries(tree).forEach(function (entry) {
+              const ms = entry[0];
+              const items = entry[1];
+              const node = document.createElement("div");
+              node.className = "ms-node";
+              node.dataset.ms = ms;
+              if (collapsedMilestones.has(ms)) node.classList.add("collapsed");
+              const done = items.filter(function (i) {
+                return i.status === "closed";
+              }).length;
+              node.innerHTML =
+                '<div class="d-flex align-items-center gap-2">' +
+                '<button type="button" class="btn btn-sm btn-outline-secondary py-0 px-1" data-arrow aria-label="Toggle milestone ' +
+                escapeHtml(ms) +
+                '" aria-expanded="' +
+                (collapsedMilestones.has(ms) ? "false" : "true") +
+                '">▾</button>' +
+                '<strong class="small">' +
+                escapeHtml(ms) +
+                "</strong>" +
+                '<span class="text-muted small mono">' +
+                done +
+                "/" +
+                items.length +
+                "</span></div>" +
+                '<div class="children mt-1">' +
+                items
+                  .map(function (i) {
+                    return (
+                      '<div class="small text-muted">• ' +
+                      escapeHtml(i.title || i.name || "untitled") +
+                      " [" +
+                      escapeHtml(i.status || "open") +
+                      "]</div>"
+                    );
+                  })
+                  .join("") +
+                "</div>";
+              node
+                .querySelector("[data-arrow]")
+                .addEventListener("click", function () {
+                  const isCollapsed = node.classList.toggle("collapsed");
+                  this.setAttribute(
+                    "aria-expanded",
+                    isCollapsed ? "false" : "true",
+                  );
+                  this.textContent = isCollapsed ? "▸" : "▾";
+                });
+              elements.milestoneTree.appendChild(node);
+            });
+          }
+
+          // Timeline
+          const now = new Date();
+          elements.timeline.innerHTML = "";
+          ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].forEach(
+            function (dn) {
+              const div = document.createElement("div");
+              div.className = "cal-day head";
+              div.textContent = dn;
+              elements.timeline.appendChild(div);
+            },
+          );
+          const byDay = {};
+          (data.deadlines || []).forEach(function (t) {
+            (byDay[t.deadline] = byDay[t.deadline] || []).push(t);
+          });
+          for (let i = 0; i < 14; i++) {
+            const d = new Date();
+            d.setDate(now.getDate() + i);
+            const key =
+              d.getFullYear() +
+              "-" +
+              String(d.getMonth() + 1).padStart(2, "0") +
+              "-" +
+              String(d.getDate()).padStart(2, "0");
+            const due = byDay[key] || [];
+            const div = document.createElement("div");
+            div.className =
+              "cal-day" +
+              (i === 0 ? " today" : "") +
+              (due.length ? " due" : "");
+            const j = jalaliOf(d);
+            const jalaliDay = j ? j.jd : "";
+            const monthLabel = j && j.jd === 1 ? JALALI_MONTHS[j.jm - 1] : "";
+            div.innerHTML =
+              '<div class="cal-primary">' +
+              (jalaliDay || d.getDate()) +
+              "</div>" +
+              '<div class="cal-secondary">' +
+              d.getDate() +
+              (j ? "" : " (G)") +
+              "</div>" +
+              (monthLabel
+                ? '<div class="cal-secondary">' + monthLabel + "</div>"
+                : "") +
+              (due.length
+                ? '<div class="cal-secondary">•' + due.length + "</div>"
+                : "");
+            div.title =
+              (j ? formatJalali(d) + " · " : "") +
+              localISO(d) +
+              " — " +
+              (due.length
+                ? due
+                    .map(function (t) {
+                      return t.title;
+                    })
+                    .join(", ")
+                : "no deadlines");
+            elements.timeline.appendChild(div);
+          }
+          return true;
+        }
+
+        function renderLanes(data) {
+          const lanes = data.lanes || {};
+          elements.lanesGrid.innerHTML = "";
+          const laneOrder = [
+            "backlog",
+            "in-progress",
+            "qa",
+            "completed",
+            "archive",
+          ];
+          const laneLabels = {
+            backlog: "Backlog",
+            "in-progress": "In Progress",
+            qa: "QA / Review",
+            completed: "Completed",
+            archive: "Archive",
+          };
+          const needle = query.trim().toLowerCase();
+          laneOrder.forEach(function (lane) {
+            const all = lanes[lane] || [];
+            const scoped =
+              mineOnly && currentUser
+                ? all.filter(function (t) {
+                    return t.owner === currentUser;
+                  })
+                : all;
+            const items = needle
+              ? scoped.filter(function (t) {
+                  return taskMatches(t, needle);
+                })
+              : scoped;
+            const isArchive = lane === "archive";
+            const collapsed = isArchive && !archiveOpen;
+            const chipClass = {
+              backlog: "text-bg-secondary",
+              "in-progress": "text-bg-info",
+              qa: "text-bg-warning",
+              completed: "text-bg-success",
+              archive: "text-bg-secondary",
+            }[lane];
+            // Badge is the lane total, independent of the search/Mine filter;
+            // only the rendered rows are filtered.
+            const header =
+              "<span>" +
+              laneLabels[lane] +
+              ' <span class="badge ' +
+              chipClass +
+              '">' +
+              all.length +
+              "</span></span>" +
+              (isArchive
+                ? '<button type="button" class="btn btn-sm btn-outline-secondary" id="archive-toggle" aria-expanded="' +
+                  (archiveOpen ? "true" : "false") +
+                  '">' +
+                  (archiveOpen ? "Collapse" : "Expand") +
+                  "</button>"
+                : "");
+            const rows =
+              items.length === 0
+                ? '<div class="text-muted small p-2">' +
+                  (needle ? "No matches" : "—") +
+                  "</div>"
+                : items
+                    .map(function (t) {
+                      return (
+                        '<div class="task-row" role="button" tabindex="0" data-id="' +
+                        escapeHtml(t.id || t.name || "") +
+                        '" data-path="' +
+                        escapeHtml(t.path || "") +
+                        '">' +
+                        '<span class="id">' +
+                        escapeHtml(t.id || t.name || "task") +
+                        "</span> — " +
+                        escapeHtml(t.title || "untitled") +
+                        (t.owner
+                          ? ' <span class="badge text-bg-secondary">' +
+                            escapeHtml(t.owner) +
+                            "</span>"
+                          : "") +
+                        (t.blocked
+                          ? ' <span class="badge text-bg-danger">BLOCKED</span>'
+                          : "") +
+                        (t.blocked &&
+                        t.blocked_reason &&
+                        t.blocked_reason !== "none"
+                          ? ' <span class="text-muted small">' +
+                            escapeHtml(t.blocked_reason) +
+                            "</span>"
+                          : "") +
+                        (t.swarm && t.swarm !== "none"
+                          ? ' <span class="badge text-bg-warning">swarm: ' +
+                            escapeHtml(t.swarm) +
+                            "</span>"
+                          : "") +
+                        (t.lane === "in-progress" &&
+                        t.started_at &&
+                        isStale(t.started_at)
+                          ? ' <span class="badge text-bg-danger">STALE</span>'
+                          : "") +
+                        (t.estimate_hours != null
+                          ? ' <span class="text-muted">' +
+                            escapeHtml(t.estimate_hours) +
+                            "h</span>"
+                          : "") +
+                        (t.elapsed_seconds != null
+                          ? ' <span class="text-muted mono">· lead time ' +
+                            formatDuration(t.elapsed_seconds) +
+                            "</span>"
+                          : "") +
+                        "</div>"
+                      );
+                    })
+                    .join("");
+            const hint =
+              isArchive && needle && items.length
+                ? '<div class="lane-hint mb-1">' +
+                  items.length +
+                  " match(es) in Archive" +
+                  (collapsed ? " — expand to view" : "") +
+                  "</div>"
+                : "";
+            const col = document.createElement("div");
+            col.className = "col-12 col-md-6 col-xl";
+            col.innerHTML =
+              '<div class="card lane-card h-100"><div class="card-header">' +
+              header +
+              "</div>" +
+              '<div class="card-body py-2">' +
+              hint +
+              '<div class="lane-list' +
+              (collapsed ? " hidden" : "") +
+              '">' +
+              rows +
+              "</div></div></div>";
+            elements.lanesGrid.appendChild(col);
+          });
+          const toggle = document.getElementById("archive-toggle");
+          if (toggle) {
+            toggle.addEventListener("click", function () {
+              archiveOpen = !archiveOpen;
+              try {
+                window.localStorage.setItem(
+                  "planner-archive-open",
+                  archiveOpen ? "1" : "0",
+                );
+              } catch (e) {
+                /* storage may be blocked */
+              }
+              if (lastData) renderLanes(lastData);
+            });
+          }
+        }
+
+        function taskMatches(task, needle) {
+          return (
+            (
+              (task.id || "") +
+              " " +
+              (task.name || "") +
+              " " +
+              (task.title || "")
+            )
+              .toLowerCase()
+              .indexOf(needle) !== -1
+          );
+        }
+
+        // ---- Markdown renderer (self-contained) ----
+        const MAX_RENDER_LINES = 2000;
+
+        function inlineMarkdown(text) {
+          return text
+            .replace(/`([^`]+)`/g, "<code>$1</code>")
+            .replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>")
+            .replace(/(^|[^*])\*([^*]+)\*(?!\*)/g, "$1<i>$2</i>")
+            .replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, function (m, label, href) {
+              return href.charAt(0) === "#" || href.charAt(0) === "/"
+                ? '<a href="' +
+                    href +
+                    '" target="_blank" rel="noopener">' +
+                    label +
+                    "</a>"
+                : label;
+            });
+        }
+
+        function renderMarkdown(source) {
+          const all = escapeHtml(source).split("\n");
+          const truncated = all.length > MAX_RENDER_LINES;
+          const body = truncated ? all.slice(0, MAX_RENDER_LINES) : all;
+          const out = [];
+          let fence = null;
+          let buffer = [];
+
+          function flushFence() {
+            if (!buffer.length) return;
+            const isDiff =
+              fence === "diff" ||
+              buffer.some(function (line) {
+                return /^(\+|-{3}|\+{3}|@@)/.test(line);
+              });
+            const html = buffer
+              .map(function (line) {
+                if (!isDiff) return line;
+                if (/^@@/.test(line))
+                  return (
+                    '<span style="color:var(--gd-info)">' + line + "</span>"
+                  );
+                if (/^\+/.test(line) && !/^\+\+\+/.test(line))
+                  return '<span class="add">' + line + "</span>";
+                if (/^-/.test(line) && !/^---/.test(line))
+                  return '<span class="del">' + line + "</span>";
+                return line;
+              })
+              .join("\n");
+            out.push(
+              "<pre" +
+                (isDiff ? ' class="diff"' : "") +
+                "><code>" +
+                html +
+                "</code></pre>",
+            );
+            buffer = [];
+          }
+
+          for (let i = 0; i < body.length; i++) {
+            const line = body[i];
+            const fenceMatch = line.match(/^```([\w-]*)\s*$/);
+            if (fenceMatch) {
+              if (fence === null) {
+                fence = fenceMatch[1] || "";
+                buffer = [];
+              } else {
+                flushFence();
+                fence = null;
+              }
+              continue;
+            }
+            if (fence !== null) {
+              buffer.push(line);
+              continue;
+            }
+            if (!line.trim()) continue;
+            let m;
+            if ((m = line.match(/^(#{1,6})\s+(.*)$/))) {
+              out.push(
+                "<h" +
+                  m[1].length +
+                  ">" +
+                  inlineMarkdown(m[2]) +
+                  "</h" +
+                  m[1].length +
+                  ">",
+              );
+              continue;
+            }
+            if ((m = line.match(/^\s*[-*]\s+\[([ xX])\]\s+(.*)$/))) {
+              out.push(
+                '<div class="todo"><input type="checkbox" disabled' +
+                  (m[1].toLowerCase() === "x" ? " checked" : "") +
+                  "> " +
+                  inlineMarkdown(m[2]) +
+                  "</div>",
+              );
+              continue;
+            }
+            if ((m = line.match(/^\s*[-*]\s+(.*)$/))) {
+              out.push("<li>" + inlineMarkdown(m[1]) + "</li>");
+              continue;
+            }
+            if ((m = line.match(/^&gt;\s?(.*)$/))) {
+              out.push("<blockquote>" + inlineMarkdown(m[1]) + "</blockquote>");
+              continue;
+            }
+            if (/^\|/.test(line)) {
+              const rows = [line];
+              while (i + 1 < body.length && /^\|/.test(body[i + 1])) {
+                i += 1;
+                rows.push(body[i]);
+              }
+              out.push("<pre><code>" + rows.join("\n") + "</code></pre>");
+              continue;
+            }
+            out.push("<p>" + inlineMarkdown(line) + "</p>");
+          }
+          if (fence !== null) flushFence();
+          if (truncated)
+            out.push(
+              '<p class="truncated">truncated: showing the first ' +
+                MAX_RENDER_LINES +
+                " lines</p>",
+            );
+          return out.join("\n");
+        }
+
+        function relTaskPath(absPath) {
+          if (!absPath) return "";
+          const marker = absPath.indexOf("/tasks/");
+          return marker >= 0 ? absPath.slice(marker + 1) : "";
+        }
+
+        /** Human duration from wall-clock seconds; never invent a value when it is null. */
+        function formatDuration(totalSeconds) {
+          const secs = Math.max(0, Math.round(Number(totalSeconds) || 0));
+          const h = Math.floor(secs / 3600);
+          const m = Math.floor((secs % 3600) / 60);
+          if (h > 0) return h + "h " + m + "m";
+          if (m > 0) return m + "m";
+          return secs + "s";
+        }
+
+        function isStale(startedAt) {
+          if (!startedAt) return false;
+          const start = new Date(startedAt);
+          if (isNaN(start.getTime())) return false;
+          const now = new Date();
+          let businessDays = 0;
+          const current = new Date(start);
+          while (current < now) {
+            current.setDate(current.getDate() + 1);
+            const day = current.getDay();
+            if (day !== 0 && day !== 6) {
+              businessDays += 1;
+              if (businessDays >= 3) return true;
+            }
+          }
+          return false;
+        }
+
+        function openTaskModal(id, absPath) {
+          modalTaskId = id || "";
+          const params = new URLSearchParams();
+          const rel = relTaskPath(absPath);
+          if (rel) params.set("path", rel);
+          else if (id) params.set("id", id);
+          if (currentProject) params.set("project_root", currentProject);
+          elements.taskModalTitle.textContent = id ? "Task " + id : "Task";
+          elements.taskModalMeta.textContent = "Loading…";
+          elements.taskModalBody.innerHTML =
+            '<p class="text-muted small">Loading…</p>';
+          openDialog(elements.taskModal);
+          elements.taskModalClose.focus();
+          fetch(bust("/api/task?" + params.toString()), { cache: "no-cache" })
+            .then(async function (resp) {
+              if (resp.status === 401) {
+                // Not signed in (typical for a fresh ?task= link): show login and
+                // reopen this task automatically after a successful sign-in.
+                pendingTaskModalId = id || "";
+                showLoginModal();
+                elements.taskModalMeta.textContent = "Sign in required";
+                elements.taskModalBody.innerHTML =
+                  '<p class="text-muted small">Sign in, then the task opens automatically.</p>';
+                return;
+              }
+              const payload = await resp.json().catch(function () {
+                return {};
+              });
+              if (!resp.ok) {
+                elements.taskModalMeta.textContent = "Error " + resp.status;
+                elements.taskModalBody.innerHTML =
+                  '<p class="truncated">' +
+                  escapeHtml(payload.error || "request failed") +
+                  "</p>";
+                return;
+              }
+              elements.taskModalTitle.textContent =
+                payload.title || "Task " + (payload.id || "");
+              elements.taskModalMeta.textContent =
+                "#" +
+                (payload.id || "?") +
+                " · " +
+                (payload.lane || "unknown lane") +
+                " · " +
+                (relTaskPath(payload.path) || payload.path || "") +
+                (payload.elapsed_seconds != null
+                  ? " · lead time " + formatDuration(payload.elapsed_seconds)
+                  : "");
+              elements.taskModalBody.innerHTML = renderMarkdown(
+                payload.markdown || "",
+              );
+              elements.taskModalBody.scrollTop = 0;
+            })
+            .catch(function (err) {
+              elements.taskModalMeta.textContent = "Network error";
+              elements.taskModalBody.innerHTML =
+                '<p class="truncated">' + escapeHtml(err.message) + "</p>";
+            });
+        }
+
+        // Dialog focus management: keep Tab inside the open dialog and return focus
+        // to the control that opened it, so keyboard users are not stranded on the
+        // board behind the overlay.
+        let modalReturnFocus = null;
+
+        function trapDialogFocus(event, dialog) {
+          const focusable = dialog.querySelectorAll(
+            'button:not([disabled]), [href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])',
+          );
+          if (!focusable.length) return;
+          const first = focusable[0];
+          const last = focusable[focusable.length - 1];
+          if (event.shiftKey && document.activeElement === first) {
+            event.preventDefault();
+            last.focus();
+          } else if (!event.shiftKey && document.activeElement === last) {
+            event.preventDefault();
+            first.focus();
+          }
+        }
+
+        function openDialog(dialog) {
+          modalReturnFocus = document.activeElement;
+          dialog.classList.remove("hidden");
+        }
+
+        function closeDialog(dialog) {
+          dialog.classList.add("hidden");
+          if (modalReturnFocus && typeof modalReturnFocus.focus === "function")
+            modalReturnFocus.focus();
+          modalReturnFocus = null;
+        }
+
+        function closeTaskModal() {
+          closeDialog(elements.taskModal);
+        }
+
+        elements.lanesGrid.addEventListener("click", function (event) {
+          const row = event.target.closest(".task-row");
+          if (row) openTaskModal(row.dataset.id, row.dataset.path);
         });
-        elements.milestoneTree.appendChild(node);
-      });
-    }
-
-    // Timeline
-    const now = new Date();
-    elements.timeline.innerHTML = '';
-    ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].forEach(function (dn) {
-      const div = document.createElement('div');
-      div.className = 'cal-day head';
-      div.textContent = dn;
-      elements.timeline.appendChild(div);
-    });
-    const byDay = {};
-    (data.deadlines || []).forEach(function (t) {
-      (byDay[t.deadline] = byDay[t.deadline] || []).push(t);
-    });
-    for (let i = 0; i < 14; i++) {
-      const d = new Date();
-      d.setDate(now.getDate() + i);
-      const key = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
-      const due = byDay[key] || [];
-      const div = document.createElement('div');
-      div.className = 'cal-day' + (i === 0 ? ' today' : '') + (due.length ? ' due' : '');
-      const j = jalaliOf(d);
-      const jalaliDay = j ? j.jd : '';
-      const monthLabel = j && j.jd === 1 ? JALALI_MONTHS[j.jm - 1] : '';
-      div.innerHTML = '<div class="cal-primary">' + (jalaliDay || d.getDate()) + '</div>' +
-        '<div class="cal-secondary">' + d.getDate() + (j ? '' : ' (G)') + '</div>' +
-        (monthLabel ? '<div class="cal-secondary">' + monthLabel + '</div>' : '') +
-        (due.length ? '<div class="cal-secondary">•' + due.length + '</div>' : '');
-      div.title = (j ? formatJalali(d) + ' · ' : '') + localISO(d) + ' — ' +
-        (due.length ? due.map(function (t) { return t.title; }).join(', ') : 'no deadlines');
-      elements.timeline.appendChild(div);
-    }
-    return true;
-  }
-
-  function renderLanes(data) {
-    const lanes = data.lanes || {};
-    elements.lanesGrid.innerHTML = '';
-    const laneOrder = ['backlog', 'in-progress', 'qa', 'completed', 'archive'];
-    const laneLabels = { backlog: 'Backlog', 'in-progress': 'In Progress', qa: 'QA / Review', completed: 'Completed', archive: 'Archive' };
-    const needle = query.trim().toLowerCase();
-    laneOrder.forEach(function (lane) {
-      const all = lanes[lane] || [];
-      const scoped = mineOnly && currentUser ? all.filter(function (t) { return t.owner === currentUser; }) : all;
-      const items = needle ? scoped.filter(function (t) { return taskMatches(t, needle); }) : scoped;
-      const isArchive = lane === 'archive';
-      const collapsed = isArchive && !archiveOpen;
-      const chipClass = { backlog: 'text-bg-secondary', 'in-progress': 'text-bg-info', qa: 'text-bg-warning', completed: 'text-bg-success', archive: 'text-bg-secondary' }[lane];
-      // Badge is the lane total, independent of the search/Mine filter;
-      // only the rendered rows are filtered.
-      const header = '<span>' + laneLabels[lane] + ' <span class="badge ' + chipClass + '">' + all.length + '</span></span>' +
-        (isArchive ? '<button type="button" class="btn btn-sm btn-outline-secondary" id="archive-toggle" aria-expanded="' + (archiveOpen ? 'true' : 'false') + '">' + (archiveOpen ? 'Collapse' : 'Expand') + '</button>' : '');
-      const rows = items.length === 0
-        ? '<div class="text-muted small p-2">' + (needle ? 'No matches' : '—') + '</div>'
-        : items.map(function (t) {
-          return '<div class="task-row" role="button" tabindex="0" data-id="' + escapeHtml(t.id || t.name || '') + '" data-path="' + escapeHtml(t.path || '') + '">' +
-            '<span class="id">' + escapeHtml(t.id || t.name || 'task') + '</span> — ' + escapeHtml(t.title || 'untitled') +
-            (t.owner ? ' <span class="badge text-bg-secondary">' + escapeHtml(t.owner) + '</span>' : '') +
-            (t.blocked ? ' <span class="badge text-bg-danger">BLOCKED</span>' : '') +
-            (t.blocked && t.blocked_reason && t.blocked_reason !== 'none' ? ' <span class="text-muted small">' + escapeHtml(t.blocked_reason) + '</span>' : '') +
-            (t.swarm && t.swarm !== 'none' ? ' <span class="badge text-bg-warning">swarm: ' + escapeHtml(t.swarm) + '</span>' : '') +
-            (t.lane === 'in-progress' && t.started_at && isStale(t.started_at) ? ' <span class="badge text-bg-danger">STALE</span>' : '') +
-            (t.estimate_hours != null ? ' <span class="text-muted">' + escapeHtml(t.estimate_hours) + 'h</span>' : '') +
-            (t.elapsed_seconds != null ? ' <span class="text-muted mono">· lead time ' + formatDuration(t.elapsed_seconds) + '</span>' : '') +
-            '</div>';
-        }).join('');
-      const hint = isArchive && needle && items.length
-        ? '<div class="lane-hint mb-1">' + items.length + ' match(es) in Archive' + (collapsed ? ' — expand to view' : '') + '</div>'
-        : '';
-      const col = document.createElement('div');
-      col.className = 'col-12 col-md-6 col-xl';
-      col.innerHTML = '<div class="card lane-card h-100"><div class="card-header">' + header + '</div>' +
-        '<div class="card-body py-2">' + hint + '<div class="lane-list' + (collapsed ? ' hidden' : '') + '">' + rows + '</div></div></div>';
-      elements.lanesGrid.appendChild(col);
-    });
-    const toggle = document.getElementById('archive-toggle');
-    if (toggle) {
-      toggle.addEventListener('click', function () {
-        archiveOpen = !archiveOpen;
-        try { window.localStorage.setItem('planner-archive-open', archiveOpen ? '1' : '0'); } catch (e) { /* storage may be blocked */ }
-        if (lastData) renderLanes(lastData);
-      });
-    }
-  }
-
-  function taskMatches(task, needle) {
-    return ((task.id || '') + ' ' + (task.name || '') + ' ' + (task.title || '')).toLowerCase().indexOf(needle) !== -1;
-  }
-
-  // ---- Markdown renderer (self-contained) ----
-  const MAX_RENDER_LINES = 2000;
-
-  function inlineMarkdown(text) {
-    return text
-      .replace(/`([^`]+)`/g, '<code>$1</code>')
-      .replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>')
-      .replace(/(^|[^*])\*([^*]+)\*(?!\*)/g, '$1<i>$2</i>')
-      .replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, function (m, label, href) {
-        return (href.charAt(0) === '#' || href.charAt(0) === '/')
-          ? '<a href="' + href + '" target="_blank" rel="noopener">' + label + '</a>'
-          : label;
-      });
-  }
-
-  function renderMarkdown(source) {
-    const all = escapeHtml(source).split('\n');
-    const truncated = all.length > MAX_RENDER_LINES;
-    const body = truncated ? all.slice(0, MAX_RENDER_LINES) : all;
-    const out = [];
-    let fence = null;
-    let buffer = [];
-
-    function flushFence() {
-      if (!buffer.length) return;
-      const isDiff = fence === 'diff' || buffer.some(function (line) { return /^(\+|-{3}|\+{3}|@@)/.test(line); });
-      const html = buffer.map(function (line) {
-        if (!isDiff) return line;
-        if (/^@@/.test(line)) return '<span style="color:var(--gd-info)">' + line + '</span>';
-        if (/^\+/.test(line) && !/^\+\+\+/.test(line)) return '<span class="add">' + line + '</span>';
-        if (/^-/.test(line) && !/^---/.test(line)) return '<span class="del">' + line + '</span>';
-        return line;
-      }).join('\n');
-      out.push('<pre' + (isDiff ? ' class="diff"' : '') + '><code>' + html + '</code></pre>');
-      buffer = [];
-    }
-
-    for (let i = 0; i < body.length; i++) {
-      const line = body[i];
-      const fenceMatch = line.match(/^```([\w-]*)\s*$/);
-      if (fenceMatch) {
-        if (fence === null) { fence = fenceMatch[1] || ''; buffer = []; }
-        else { flushFence(); fence = null; }
-        continue;
-      }
-      if (fence !== null) { buffer.push(line); continue; }
-      if (!line.trim()) continue;
-      let m;
-      if ((m = line.match(/^(#{1,6})\s+(.*)$/))) {
-        out.push('<h' + m[1].length + '>' + inlineMarkdown(m[2]) + '</h' + m[1].length + '>');
-        continue;
-      }
-      if ((m = line.match(/^\s*[-*]\s+\[([ xX])\]\s+(.*)$/))) {
-        out.push('<div class="todo"><input type="checkbox" disabled' + (m[1].toLowerCase() === 'x' ? ' checked' : '') + '> ' + inlineMarkdown(m[2]) + '</div>');
-        continue;
-      }
-      if ((m = line.match(/^\s*[-*]\s+(.*)$/))) { out.push('<li>' + inlineMarkdown(m[1]) + '</li>'); continue; }
-      if ((m = line.match(/^&gt;\s?(.*)$/))) { out.push('<blockquote>' + inlineMarkdown(m[1]) + '</blockquote>'); continue; }
-      if (/^\|/.test(line)) {
-        const rows = [line];
-        while (i + 1 < body.length && /^\|/.test(body[i + 1])) { i += 1; rows.push(body[i]); }
-        out.push('<pre><code>' + rows.join('\n') + '</code></pre>');
-        continue;
-      }
-      out.push('<p>' + inlineMarkdown(line) + '</p>');
-    }
-    if (fence !== null) flushFence();
-    if (truncated) out.push('<p class="truncated">truncated: showing the first ' + MAX_RENDER_LINES + ' lines</p>');
-    return out.join('\n');
-  }
-
-  function relTaskPath(absPath) {
-    if (!absPath) return '';
-    const marker = absPath.indexOf('/tasks/');
-    return marker >= 0 ? absPath.slice(marker + 1) : '';
-  }
-
-  /** Human duration from wall-clock seconds; never invent a value when it is null. */
-  function formatDuration(totalSeconds) {
-    const secs = Math.max(0, Math.round(Number(totalSeconds) || 0));
-    const h = Math.floor(secs / 3600);
-    const m = Math.floor((secs % 3600) / 60);
-    if (h > 0) return h + 'h ' + m + 'm';
-    if (m > 0) return m + 'm';
-    return secs + 's';
-  }
-
-  function isStale(startedAt) {
-    if (!startedAt) return false;
-    const start = new Date(startedAt);
-    if (isNaN(start.getTime())) return false;
-    const now = new Date();
-    let businessDays = 0;
-    const current = new Date(start);
-    while (current < now) {
-      current.setDate(current.getDate() + 1);
-      const day = current.getDay();
-      if (day !== 0 && day !== 6) {
-        businessDays += 1;
-        if (businessDays >= 3) return true;
-      }
-    }
-    return false;
-  }
-
-  function openTaskModal(id, absPath) {
-    modalTaskId = id || '';
-    const params = new URLSearchParams();
-    const rel = relTaskPath(absPath);
-    if (rel) params.set('path', rel);
-    else if (id) params.set('id', id);
-    if (currentProject) params.set('project_root', currentProject);
-    elements.taskModalTitle.textContent = id ? 'Task ' + id : 'Task';
-    elements.taskModalMeta.textContent = 'Loading…';
-    elements.taskModalBody.innerHTML = '<p class="text-muted small">Loading…</p>';
-    openDialog(elements.taskModal);
-    elements.taskModalClose.focus();
-    fetch(bust('/api/task?' + params.toString()), { cache: 'no-cache' })
-      .then(async function (resp) {
-        if (resp.status === 401) {
-          // Not signed in (typical for a fresh ?task= link): show login and
-          // reopen this task automatically after a successful sign-in.
-          pendingTaskModalId = id || '';
-          showLoginModal();
-          elements.taskModalMeta.textContent = 'Sign in required';
-          elements.taskModalBody.innerHTML = '<p class="text-muted small">Sign in, then the task opens automatically.</p>';
-          return;
+        elements.lanesGrid.addEventListener("keydown", function (event) {
+          if (event.key !== "Enter" && event.key !== " ") return;
+          const row = event.target.closest(".task-row");
+          if (!row) return;
+          event.preventDefault();
+          openTaskModal(row.dataset.id, row.dataset.path);
+        });
+        elements.taskModalClose.addEventListener("click", closeTaskModal);
+        elements.taskModalLink.addEventListener("click", function () {
+          if (!modalTaskId) return;
+          const url =
+            window.location.origin +
+            window.location.pathname +
+            "?task=" +
+            encodeURIComponent(modalTaskId);
+          navigator.clipboard
+            .writeText(url)
+            .then(function () {
+              elements.taskModalLink.textContent = "Copied";
+              setTimeout(function () {
+                elements.taskModalLink.textContent = "Copy link";
+              }, 1500);
+            })
+            .catch(function () {
+              elements.taskModalLink.textContent = "Copy failed";
+            });
+        });
+        elements.taskModal.addEventListener("click", function (event) {
+          if (event.target === elements.taskModal) closeTaskModal();
+        });
+        document.addEventListener("keydown", function (event) {
+          const openDialog = !elements.taskModal.classList.contains("hidden")
+            ? elements.taskModal
+            : !auth.modal.classList.contains("hidden")
+              ? auth.modal
+              : null;
+          if (!openDialog) return;
+          if (event.key === "Escape") {
+            if (openDialog === elements.taskModal) closeTaskModal();
+            else hideLoginModal();
+            return;
+          }
+          if (event.key === "Tab") trapDialogFocus(event, openDialog);
+        });
+        elements.search.addEventListener("input", function () {
+          query = elements.search.value;
+          // Only the lanes change; rebuilding the whole board here used to collapse
+          // milestones and close an open project selector on every keystroke.
+          if (lastData) renderLanes(lastData);
+        });
+
+        const mineToggle = document.getElementById("mine-toggle");
+        if (mineToggle) {
+          mineToggle.addEventListener("click", function () {
+            mineOnly = !mineOnly;
+            mineToggle.setAttribute(
+              "aria-pressed",
+              mineOnly ? "true" : "false",
+            );
+            mineToggle.className =
+              "btn btn-sm " +
+              (mineOnly ? "btn-primary" : "btn-outline-secondary");
+            if (lastData) renderLanes(lastData);
+          });
         }
-        const payload = await resp.json().catch(function () { return {}; });
-        if (!resp.ok) {
-          elements.taskModalMeta.textContent = 'Error ' + resp.status;
-          elements.taskModalBody.innerHTML = '<p class="truncated">' + escapeHtml(payload.error || 'request failed') + '</p>';
-          return;
+
+        // ---- Plan cockpit ----
+        const WINDOW_LABELS = {
+          day: "Today",
+          week: "This week",
+          month: "This month",
+        };
+
+        function planUrl() {
+          const params = new URLSearchParams({ window: planWindow });
+          if (currentProject) params.set("project_root", currentProject);
+          return bust("/api/plan?" + params.toString());
         }
-        elements.taskModalTitle.textContent = payload.title || 'Task ' + (payload.id || '');
-        elements.taskModalMeta.textContent = '#' + (payload.id || '?') + ' · ' + (payload.lane || 'unknown lane') + ' · ' + (relTaskPath(payload.path) || payload.path || '') +
-          (payload.elapsed_seconds != null ? ' · lead time ' + formatDuration(payload.elapsed_seconds) : '');
-        elements.taskModalBody.innerHTML = renderMarkdown(payload.markdown || '');
-        elements.taskModalBody.scrollTop = 0;
-      })
-      .catch(function (err) {
-        elements.taskModalMeta.textContent = 'Network error';
-        elements.taskModalBody.innerHTML = '<p class="truncated">' + escapeHtml(err.message) + '</p>';
-      });
-  }
-
-  // Dialog focus management: keep Tab inside the open dialog and return focus
-  // to the control that opened it, so keyboard users are not stranded on the
-  // board behind the overlay.
-  let modalReturnFocus = null;
-
-  function trapDialogFocus(event, dialog) {
-    const focusable = dialog.querySelectorAll(
-      'button:not([disabled]), [href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'
-    );
-    if (!focusable.length) return;
-    const first = focusable[0];
-    const last = focusable[focusable.length - 1];
-    if (event.shiftKey && document.activeElement === first) {
-      event.preventDefault();
-      last.focus();
-    } else if (!event.shiftKey && document.activeElement === last) {
-      event.preventDefault();
-      first.focus();
-    }
-  }
-
-  function openDialog(dialog) {
-    modalReturnFocus = document.activeElement;
-    dialog.classList.remove('hidden');
-  }
-
-  function closeDialog(dialog) {
-    dialog.classList.add('hidden');
-    if (modalReturnFocus && typeof modalReturnFocus.focus === 'function') modalReturnFocus.focus();
-    modalReturnFocus = null;
-  }
-
-  function closeTaskModal() { closeDialog(elements.taskModal); }
-
-  elements.lanesGrid.addEventListener('click', function (event) {
-    const row = event.target.closest('.task-row');
-    if (row) openTaskModal(row.dataset.id, row.dataset.path);
-  });
-  elements.lanesGrid.addEventListener('keydown', function (event) {
-    if (event.key !== 'Enter' && event.key !== ' ') return;
-    const row = event.target.closest('.task-row');
-    if (!row) return;
-    event.preventDefault();
-    openTaskModal(row.dataset.id, row.dataset.path);
-  });
-  elements.taskModalClose.addEventListener('click', closeTaskModal);
-  elements.taskModalLink.addEventListener('click', function () {
-    if (!modalTaskId) return;
-    const url = window.location.origin + window.location.pathname + '?task=' + encodeURIComponent(modalTaskId);
-    navigator.clipboard.writeText(url).then(function () {
-      elements.taskModalLink.textContent = 'Copied';
-      setTimeout(function () { elements.taskModalLink.textContent = 'Copy link'; }, 1500);
-    }).catch(function () { elements.taskModalLink.textContent = 'Copy failed'; });
-  });
-  elements.taskModal.addEventListener('click', function (event) {
-    if (event.target === elements.taskModal) closeTaskModal();
-  });
-  document.addEventListener('keydown', function (event) {
-    const openDialog = !elements.taskModal.classList.contains('hidden')
-      ? elements.taskModal
-      : (!auth.modal.classList.contains('hidden') ? auth.modal : null);
-    if (!openDialog) return;
-    if (event.key === 'Escape') {
-      if (openDialog === elements.taskModal) closeTaskModal();
-      else hideLoginModal();
-      return;
-    }
-    if (event.key === 'Tab') trapDialogFocus(event, openDialog);
-  });
-  elements.search.addEventListener('input', function () {
-    query = elements.search.value;
-    // Only the lanes change; rebuilding the whole board here used to collapse
-    // milestones and close an open project selector on every keystroke.
-    if (lastData) renderLanes(lastData);
-  });
-
-  const mineToggle = document.getElementById('mine-toggle');
-  if (mineToggle) {
-    mineToggle.addEventListener('click', function () {
-      mineOnly = !mineOnly;
-      mineToggle.setAttribute('aria-pressed', mineOnly ? 'true' : 'false');
-      mineToggle.className = 'btn btn-sm ' + (mineOnly ? 'btn-primary' : 'btn-outline-secondary');
-      if (lastData) renderLanes(lastData);
-    });
-  }
-
-  // ---- Plan cockpit ----
-  const WINDOW_LABELS = { day: 'Today', week: 'This week', month: 'This month' };
-
-  function planUrl() {
-    const params = new URLSearchParams({ window: planWindow });
-    if (currentProject) params.set('project_root', currentProject);
-    return bust('/api/plan?' + params.toString());
-  }
-
-  async function fetchPlan() {
-    try {
-      const resp = await fetch(planUrl(), { cache: 'no-cache' });
-      if (!resp.ok) throw new Error('HTTP ' + resp.status);
-      renderPlan(await resp.json());
-    } catch (err) {
-      elements.planTitle.textContent = 'Plan unavailable';
-      elements.planTotals.textContent = '';
-    }
-  }
-
-  function laneChip(lane) {
-    const cls = { backlog: 'text-bg-secondary', 'in-progress': 'text-bg-info', qa: 'text-bg-warning', completed: 'text-bg-success' }[lane] || 'text-bg-secondary';
-    return '<span class="badge ' + cls + '">' + escapeHtml(lane || '?') + '</span>';
-  }
-
-  function planTaskRow(t) {
-    const committed = planCommitted[t.id];
-    const options = ['<option value="">—</option>'].concat(
-      planDays.map(function (d) {
-        const sel = committed === d ? ' selected' : '';
-        return '<option value="' + d + '"' + sel + '>' + d.slice(5) + '</option>';
-      })
-    ).join('');
-    return '<div class="d-flex align-items-center gap-2 border-bottom py-1">' +
-      '<div class="task-row flex-grow-1 border-0 py-0" role="button" tabindex="0" data-id="' + escapeHtml(t.id || '') + '" data-path="' + escapeHtml(t.path || '') + '">' +
-      laneChip(t.lane) + ' <span class="id">' + escapeHtml(t.id || '') + '</span> — ' + escapeHtml(t.title || '') +
-      (t.estimate_hours != null ? ' <span class="text-muted">' + escapeHtml(t.estimate_hours) + 'h</span>' : '') +
-      (committed ? ' <span class="badge text-bg-success">committed</span>' : '') + '</div>' +
-      '<select class="form-select form-select-sm" style="width:8.5rem" data-assign="' + escapeHtml(t.id || '') + '" aria-label="Set deadline for task ' + escapeHtml(t.id || '') + '">' + options + '</select>' +
-      '</div>';
-  }
-
-  function renderPlanChart(trend) {
-    if (!trend || !trend.length) { elements.planChart.innerHTML = ''; return; }
-    const max = Math.max(1, ...trend.map(function (d) { return d.open + d.in_progress + d.done; }));
-    const width = 100 / trend.length;
-    const bars = trend.map(function (d, i) {
-      const total = d.open + d.in_progress + d.done;
-      const h = total === 0 ? 1 : Math.round((total / max) * 46);
-      const x = i * width;
-      let y = 50;
-      const parts = [];
-      [['var(--gd-accent)', d.open], ['var(--gd-info)', d.in_progress], ['var(--gd-success)', d.done]].forEach(function (seg) {
-        const segH = total === 0 ? 0 : Math.round((seg[1] / total) * h);
-        if (segH > 0) { y -= segH; parts.push('<rect x="' + x + '" y="' + y + '" width="' + (width * 0.62) + '" height="' + segH + '" fill="' + seg[0] + '"></rect>'); }
-      });
-      return parts.join('');
-    }).join('');
-    elements.planChart.innerHTML = '<svg viewBox="0 0 100 54" width="100%" height="64" role="img" aria-label="14-day load">' +
-      '<line x1="0" y1="50" x2="100" y2="50" stroke="var(--gd-border)" stroke-width="0.4"></line>' + bars + '</svg>' +
-      '<div class="d-flex justify-content-between small text-muted mt-1"><span>' + trend[0].date.slice(5) + '</span><span>open / in progress / done</span><span>' + trend[trend.length - 1].date.slice(5) + '</span></div>';
-  }
-
-  function hoursUrl() {
-    const params = new URLSearchParams();
-    if (currentProject) params.set('project_root', currentProject);
-    const query = params.toString();
-    return bust('/api/hours' + (query ? '?' + query : ''));
-  }
-
-  async function fetchHours() {
-    if (!elements.hoursChart) return;
-    try {
-      const resp = await fetch(hoursUrl(), { cache: 'no-cache' });
-      if (!resp.ok) throw new Error('HTTP ' + resp.status);
-      renderHours(await resp.json());
-    } catch (err) {
-      elements.hoursChart.innerHTML = '<div class="small text-muted">Hours unavailable.</div>';
-    }
-  }
-
-  function renderHours(data) {
-    const days = data.days || [];
-    const weeks = data.weeks || [];
-    if (!days.length && !weeks.length) {
-      elements.hoursChart.innerHTML = '<div class="small text-muted">No stamped tasks yet.</div>';
-      return;
-    }
-    const max = Math.max(0.5, ...days.map(function (d) { return d.measured_hours || 0; }));
-    const width = 100 / Math.max(1, days.length);
-    const bars = days.map(function (d, i) {
-      const h = Math.round(((d.measured_hours || 0) / max) * 46);
-      if (h <= 0) return '';
-      const x = i * width;
-      return '<rect x="' + x + '" y="' + (50 - h) + '" width="' + (width * 0.62) + '" height="' + h + '" fill="var(--gd-accent)"><title>' +
-        d.date.slice(5) + ': ' + d.measured_hours + 'h · ' + d.done + ' done</title></rect>';
-    }).join('');
-    const weekLine = weeks.filter(function (w) { return (w.done || 0) > 0; }).map(function (w) {
-      return '<span class="mono">' + w.start.slice(5) + '→' + w.end.slice(5) + ' ' + w.measured_hours + 'h</span>';
-    }).join(' · ') || '<span class="text-muted">no finished tasks in range</span>';
-    elements.hoursChart.innerHTML = '<svg viewBox="0 0 100 54" width="100%" height="64" role="img" aria-label="Lead time, last 14 days">' +
-      '<line x1="0" y1="50" x2="100" y2="50" stroke="var(--gd-border)" stroke-width="0.4"></line>' + bars + '</svg>' +
-      '<div class="d-flex justify-content-between small text-muted mt-1"><span>' + (days.length ? days[0].date.slice(5) : '') + '</span><span>lead time h/day</span><span>' + (days.length ? days[days.length - 1].date.slice(5) : '') + '</span></div>' +
-      '<div class="small mt-1"><span class="text-muted">Weeks: </span>' + weekLine + '</div>';
-  }
-
-  function renderCFD(series) {
-    const el = elements.cfdChart;
-    if (!el) return;
-    if (!series || !series.length) { el.innerHTML = '<div class="small text-muted">No flow data available.</div>'; return; }
-    const lanes = ['backlog', 'in_progress', 'qa', 'completed', 'archive'];
-    const colors = { backlog: '#8C99AB', in_progress: '#7DD3FC', qa: '#FBBF24', completed: '#34D399', archive: '#5EEAD4' };
-    const width = 720, height = 240, pad = 32;
-    const innerW = width - pad * 2, innerH = height - pad * 2;
-    const cumulative = series.map(function (p) {
-      let t = 0; const v = {};
-      lanes.forEach(function (l) { t += Number(p[l] || 0); v[l] = t; });
-      return v;
-    });
-    const maxT = Math.max(1, ...cumulative.map(function (c) { return c[lanes[lanes.length - 1]]; }));
-    const xAt = function (i) { return series.length === 1 ? pad + innerW / 2 : pad + (i / (series.length - 1)) * innerW; };
-    const yAt = function (v) { return height - pad - (v / maxT) * innerH; };
-    let markup = '<svg viewBox="0 0 ' + width + ' ' + height + '" width="100%" height="240" role="img" aria-label="Cumulative flow diagram">' +
-      '<line x1="' + pad + '" y1="' + (height - pad) + '" x2="' + (width - pad) + '" y2="' + (height - pad) + '" stroke="var(--gd-border)" stroke-width="0.4"></line>' +
-      '<line x1="' + pad + '" y1="' + pad + '" x2="' + pad + '" y2="' + (height - pad) + '" stroke="var(--gd-border)" stroke-width="0.4"></line>';
-    for (let li = 0; li < lanes.length; li++) {
-      const lane = lanes[li];
-      const prev = li > 0 ? lanes[li - 1] : null;
-      const top = series.map(function (p, i) { return xAt(i) + ',' + yAt(cumulative[i][lane]); }).join(' ');
-      const bot = series.map(function (p, i) { return xAt(i) + ',' + yAt(prev ? cumulative[i][prev] : 0); }).reverse().join(' ');
-      markup += '<polygon points="' + top + ' ' + bot + '" fill="' + colors[lane] + '" fill-opacity="0.35" stroke="' + colors[lane] + '" stroke-width="1"></polygon>';
-    }
-    markup += '<text x="' + pad + '" y="' + (pad - 6) + '" fill="var(--gd-muted)" font-size="10">' + maxT + '</text>';
-    markup += '<text x="' + pad + '" y="' + (height - pad + 14) + '" fill="var(--gd-muted)" font-size="10">' + series[0].date.slice(5) + '</text>';
-    markup += '<text x="' + (width - pad) + '" y="' + (height - pad + 14) + '" fill="var(--gd-muted)" font-size="10" text-anchor="end">' + series[series.length - 1].date.slice(5) + '</text>';
-    lanes.forEach(function (lane, i) {
-      const x = width - pad + 6; const y = pad + i * 14;
-      markup += '<rect x="' + x + '" y="' + y + '" width="8" height="8" fill="' + colors[lane] + '" fill-opacity="0.6"></rect>';
-      markup += '<text x="' + (x + 12) + '" y="' + (y + 8) + '" fill="var(--gd-fg)" font-size="9">' + lane.replace('_', ' ') + '</text>';
-    });
-    markup += '</svg>';
-    el.innerHTML = markup;
-  }
-
-  async function loadCFD() {
-    try {
-      const res = await fetch(window.location.origin + '/api/cfd?days=30' + (currentProject ? '&project_root=' + encodeURIComponent(currentProject) : ''));
-      if (!res.ok) { elements.cfdChart.innerHTML = '<div class="small text-muted">CFD unavailable.</div>'; return; }
-      const data = await res.json();
-      renderCFD(data.series || []);
-    } catch (e) { elements.cfdChart.innerHTML = '<div class="small text-muted">CFD unavailable.</div>'; }
-  }
-
-  function renderControlChart(data) {
-    const el = elements.controlChart;
-    if (!el) return;
-    const points = data.points || [];
-    if (!points.length || data.average == null) {
-      el.innerHTML = '<div class="small text-muted">No completed tasks with a lead time.</div>';
-      return;
-    }
-    const width = 720, height = 260, pad = 40;
-    const innerW = width - pad * 2, innerH = height - pad * 2;
-    const maxHours = Math.max(1, data.p95 || 0, data.average, ...points.map(function (p) { return p.cycle_hours; }));
-    const xAt = function (i) { return points.length === 1 ? pad + innerW / 2 : pad + (i / (points.length - 1)) * innerW; };
-    const yAt = function (value) { return height - pad - (value / maxHours) * innerH; };
-    const lineAt = function (value, color, label) {
-      if (value == null) return '';
-      const y = yAt(value);
-      return '<line x1="' + pad + '" y1="' + y + '" x2="' + (width - pad) + '" y2="' + y + '" stroke="' + color + '" stroke-width="1.2" stroke-dasharray="4 4"></line>' +
-        '<text x="' + (width - pad + 4) + '" y="' + (y + 4) + '" fill="' + color + '" font-size="10">' + label + ' ' + value + 'h</text>';
-    };
-    let markup = '<svg viewBox="0 0 ' + width + ' ' + height + '" width="100%" height="260" role="img" aria-label="Control chart">' +
-      '<line x1="' + pad + '" y1="' + (height - pad) + '" x2="' + (width - pad) + '" y2="' + (height - pad) + '" stroke="var(--gd-border)" stroke-width="0.4"></line>' +
-      '<line x1="' + pad + '" y1="' + pad + '" x2="' + pad + '" y2="' + (height - pad) + '" stroke="var(--gd-border)" stroke-width="0.4"></line>';
-    points.forEach(function (point, index) {
-      markup += '<circle cx="' + xAt(index) + '" cy="' + yAt(point.cycle_hours) + '" r="3.5" fill="var(--gd-info)" fill-opacity="0.8"><title>' + escapeHtml(point.id || '') + ': ' + point.cycle_hours + 'h</title></circle>';
-    });
-    markup += lineAt(data.average, 'var(--gd-fg)', 'avg');
-    markup += lineAt(data.p50, 'var(--gd-success)', 'p50');
-    markup += lineAt(data.p85, 'var(--gd-warning)', 'p85');
-    markup += lineAt(data.p95, 'var(--gd-danger)', 'p95');
-    markup += '<text x="' + pad + '" y="' + (pad - 6) + '" fill="var(--gd-muted)" font-size="10">' + maxHours.toFixed(1) + 'h</text>';
-    markup += '</svg>';
-    el.innerHTML = markup;
-  }
-
-  async function loadControlChart() {
-    try {
-      const res = await fetch(window.location.origin + '/api/control-chart' + (currentProject ? '?project_root=' + encodeURIComponent(currentProject) : ''));
-      if (!res.ok) { elements.controlChart.innerHTML = '<div class="small text-muted">Control chart unavailable.</div>'; return; }
-      const data = await res.json();
-      renderControlChart(data);
-    } catch (e) { elements.controlChart.innerHTML = '<div class="small text-muted">Control chart unavailable.</div>'; }
-  }
-
-  function renderDeadlineRail(alerts) {
-    const groups = [['Overdue', alerts.overdue || [], 'var(--gd-danger)'], ['Today', alerts.today || [], 'var(--gd-warning)'], ['Next 3 days', alerts.soon || [], 'var(--gd-info)']];
-    const total = groups.reduce(function (sum, g) { return sum + g[1].length; }, 0);
-    if (total === 0) { elements.deadlineRail.innerHTML = '<div class="small text-muted">No deadlines in range.</div>'; return; }
-    elements.deadlineRail.innerHTML = groups.map(function (g) {
-      if (!g[1].length) return '';
-      return '<div class="mb-2"><div class="small fw-semibold" style="color:' + g[2] + '">' + g[0] + ' · ' + g[1].length + '</div>' +
-        g[1].slice(0, 5).map(planTaskRow).join('') + '</div>';
-    }).join('');
-  }
-
-  function renderPlan(data) {
-    const days = data.days || [];
-    planDays = days.map(function (d) { return d.date; });
-    planCommitted = (data.plan && data.plan.deadline_edits) || {};
-    const first = days.length ? days[0].date : '';
-    const last = days.length ? days[days.length - 1].date : '';
-    elements.planTitle.textContent = WINDOW_LABELS[data.window] + (first ? ' · ' + first.slice(5) + ' → ' + last.slice(5) : '');
-    const t = data.totals || {};
-    elements.planTotals.textContent = 'open ' + (t.open || 0) + ' · in-progress ' + (t.in_progress || 0) + ' · done ' + (t.done || 0) + ' · ' + (t.estimate_hours || 0) + 'h / ' + (t.capacity_hours || 0) + 'h';
-
-    let html = '';
-    if (data.window === 'day') {
-      const bucket = days[0] || { tasks: [] };
-      const open = bucket.tasks.filter(function (t) { return t.lane !== 'completed'; });
-      const done = bucket.tasks.filter(function (t) { return t.lane === 'completed'; });
-      html = (open.length ? '<div class="label mb-1">To do · ' + open.length + '</div>' + open.map(planTaskRow).join('') : '') +
-        (done.length ? '<div class="label mt-2 mb-1">Done · ' + done.length + '</div>' + done.map(planTaskRow).join('') : '') ||
-        '<div class="small text-muted">Nothing scheduled for today.</div>';
-    } else if (data.window === 'week') {
-      const w = (data.weeks || [])[0] || { remaining_hours: 0, estimate_hours: 0, capacity_hours: 0 };
-      const cap = w.capacity_hours || 0;
-      const estimate = w.estimate_hours || 0;
-      const remaining = w.remaining_hours == null ? cap - estimate : w.remaining_hours;
-      const over = Math.max(0, -remaining);
-      // A negative "left" value read as a bug rather than an overrun. Show
-      // zero remaining plus an explicit overrun and colour the bar as an alert.
-      const capLabel = over > 0
-        ? estimate + 'h of ' + cap + 'h · 0h left · ' + over + 'h over'
-        : estimate + 'h of ' + cap + 'h · ' + Math.max(0, remaining) + 'h left';
-      const barColor = over > 0 ? 'var(--gd-danger)' : 'var(--gd-accent)';
-      html = '<div class="d-flex justify-content-between small mb-2"><span class="text-muted">Capacity</span><span class="mono">' +
-        capLabel + '</span></div>' +
-        '<div class="progress mb-2" style="height:6px;background:var(--gd-raised)"><div class="progress-bar" style="width:' +
-        (cap > 0 ? Math.min(100, Math.round(estimate / cap * 100)) : (estimate > 0 ? 100 : 0)) + '%;background:' + barColor + '"></div></div>' +
-        days.map(function (d) {
-          return '<div class="d-flex justify-content-between align-items-center border-bottom py-1 small gap-2"><span>' + d.date.slice(5) + '</span>' +
-            '<span class="mono text-muted">' + d.open + ' open · ' + d.in_progress + ' wip · ' + d.done + ' done · ' + (d.estimate_hours || 0) + 'h</span>' +
-            '<input type="number" min="0" step="0.5" class="form-control form-control-sm" style="width:5.5rem" data-cap="' + d.date + '" value="' +
-            (((data.plan || {}).capacity_by_day || {})[d.date] ?? '') + '" aria-label="Capacity ' + d.date + '"></div>';
-        }).join('');
-    } else {
-      html = (data.weeks || []).map(function (w) {
-        return '<div class="d-flex justify-content-between border-bottom py-1 small"><span class="mono">' + w.label + '</span>' +
-          '<span class="mono text-muted">' + w.open + ' open · ' + w.done + ' done · ' + (w.estimate_hours || 0) + 'h</span></div>';
-      }).join('');
-    }
-    elements.planView.innerHTML = html;
-    renderPlanChart(data.trend);
-    renderDeadlineRail(data.alerts || {});
-
-    const rowHandler = function (event) {
-      const row = event.target.closest('.task-row');
-      if (row) openTaskModal(row.dataset.id, row.dataset.path);
-    };
-    elements.planView.onclick = rowHandler;
-    elements.deadlineRail.onclick = rowHandler;
-  }
-
-  document.querySelectorAll('[data-window]').forEach(function (btn) {
-    btn.addEventListener('click', function () {
-      planWindow = btn.dataset.window;
-      try { window.localStorage.setItem('planner-plan-window', planWindow); } catch (e) { /* storage blocked */ }
-      document.querySelectorAll('[data-window]').forEach(function (b) {
-        b.className = 'btn btn-sm ' + (b.dataset.window === planWindow ? 'btn-primary' : 'btn-outline-secondary');
-      });
-      fetchPlan();
-    });
-  });
-
-  function savePlan(approved) {
-    const deadline_edits = {};
-    document.querySelectorAll('[data-assign]').forEach(function (el) {
-      if (el.value) deadline_edits[el.dataset.assign] = el.value;
-    });
-    const capacity_by_day = {};
-    document.querySelectorAll('[data-cap]').forEach(function (el) {
-      if (el.value !== '') capacity_by_day[el.dataset.cap] = parseFloat(el.value);
-    });
-    fetch('/api/plan', {
-      method: 'POST',
-      headers: { 'Content-Type': 'application/json' },
-      // Carry the selected project so the server never falls back to its
-      // default root and silently writes this edit into another project.
-      body: JSON.stringify({ project_root: currentProject, deadline_edits: deadline_edits, capacity_by_day: capacity_by_day, approved: !!approved }),
-    }).then(function (resp) { return resp.json().then(function (body) { return { ok: resp.ok, body: body }; }); })
-      .then(function (res) {
-        elements.planTotals.textContent = res.ok ? (approved ? 'Plan approved' : 'Plan saved') : 'Save failed: ' + (res.body.error || 'error');
-        if (res.ok) fetchPlan();
-      })
-      .catch(function () { elements.planTotals.textContent = 'Save failed'; });
-  }
-
-  document.getElementById('plan-save').addEventListener('click', function () { savePlan(false); });
-  document.getElementById('plan-approve').addEventListener('click', function () { savePlan(true); });
-
-  elements.refreshBtn.addEventListener('click', function () {
-    elements.refreshBtn.textContent = '…';
-    fetchStatus().then(function () { elements.refreshBtn.textContent = 'Refresh'; });
-  });
-
-  elements.projectSelect.addEventListener('change', function () {
-    currentProject = elements.projectSelect.value;
-    clearBoard();
-    // Match refreshAll so no panel is left showing the previous project.
-    fetchStatus();
-    fetchPlan();
-    fetchHours();
-    loadCFD();
-    loadControlChart();
-  });
-
-  // ---- Auth ----
-  const auth = {
-    modal: document.getElementById('login-modal'),
-    err: document.getElementById('login-err'),
-    username: document.getElementById('login-username'),
-    password: document.getElementById('login-password'),
-    loginBtn: document.getElementById('login-btn'),
-    cancelBtn: document.getElementById('login-cancel'),
-    logoutBtn: document.getElementById('logout-btn'),
-    userBadge: document.getElementById('user-badge'),
-    userName: document.getElementById('user-name'),
-    userRole: document.getElementById('user-role'),
-    userAvatar: document.getElementById('user-avatar'),
-  };
-
-  function showLoginModal() {
-    openDialog(auth.modal);
-    auth.err.textContent = '';
-    auth.username.value = '';
-    auth.password.value = '';
-    auth.username.focus();
-  }
-  function hideLoginModal() { closeDialog(auth.modal); }
-
-  function showUserBadge(username, role) {
-    currentUser = username || '';
-    auth.userBadge.classList.remove('d-none');
-    auth.userBadge.classList.add('d-flex');
-    auth.logoutBtn.classList.remove('d-none');
-    auth.userName.textContent = username;
-    auth.userRole.textContent = role;
-    auth.userRole.className = 'badge ' + (role === 'admin' ? 'text-bg-info' : 'text-bg-secondary');
-    auth.userAvatar.textContent = (username || '?').charAt(0).toUpperCase();
-    // "Mine only" has no meaning without a signed-in user.
-    const toggle = document.getElementById('mine-toggle');
-    if (toggle) toggle.classList.remove('d-none');
-  }
-
-  function hideUserBadge() {
-    auth.userBadge.classList.add('d-none');
-    auth.userBadge.classList.remove('d-flex');
-    auth.logoutBtn.classList.add('d-none');
-    // Session expiry previously left currentUser set, so Mine only kept
-    // filtering by a user who was no longer signed in.
-    currentUser = '';
-    mineOnly = false;
-    const toggle = document.getElementById('mine-toggle');
-    if (toggle) {
-      toggle.classList.add('d-none');
-      toggle.setAttribute('aria-pressed', 'false');
-      toggle.className = 'btn btn-sm btn-outline-secondary d-none';
-    }
-    if (lastData) renderLanes(lastData);
-  }
-
-  async function login() {
-    auth.err.textContent = '';
-    auth.loginBtn.disabled = true;
-    auth.loginBtn.textContent = '…';
-    try {
-      const resp = await fetch('/api/login', {
-        method: 'POST',
-        headers: { 'Content-Type': 'application/json' },
-        body: JSON.stringify({ username: auth.username.value.trim(), password: auth.password.value }),
-      });
-      if (!resp.ok) {
-        let message = 'HTTP ' + resp.status;
-        try {
-          const errBody = await resp.json();
-          if (errBody && errBody.error) message = errBody.error;
-        } catch (e) { /* non-JSON error body */ }
-        auth.err.textContent = message;
-        return;
-      }
-      const data = await resp.json();
-      // Success is signalled by ``ok``; the session token stays in the
-      // HttpOnly cookie and is never exposed to page JavaScript.
-      if (data.ok) {
-        hideLoginModal();
-        showUserBadge(data.username, data.role);
-        currentProject = '';
-        refreshAll().then(function () {
-          if (pendingTaskModalId) {
-            const retryId = pendingTaskModalId;
-            pendingTaskModalId = '';
-            openTaskModal(retryId);
+
+        async function fetchPlan() {
+          try {
+            const resp = await fetch(planUrl(), { cache: "no-cache" });
+            if (!resp.ok) throw new Error("HTTP " + resp.status);
+            renderPlan(await resp.json());
+          } catch (err) {
+            elements.planTitle.textContent = "Plan unavailable";
+            elements.planTotals.textContent = "";
           }
+        }
+
+        function laneChip(lane) {
+          const cls =
+            {
+              backlog: "text-bg-secondary",
+              "in-progress": "text-bg-info",
+              qa: "text-bg-warning",
+              completed: "text-bg-success",
+            }[lane] || "text-bg-secondary";
+          return (
+            '<span class="badge ' +
+            cls +
+            '">' +
+            escapeHtml(lane || "?") +
+            "</span>"
+          );
+        }
+
+        function planTaskRow(t) {
+          const committed = planCommitted[t.id];
+          const options = ['<option value="">—</option>']
+            .concat(
+              planDays.map(function (d) {
+                const sel = committed === d ? " selected" : "";
+                return (
+                  '<option value="' +
+                  d +
+                  '"' +
+                  sel +
+                  ">" +
+                  d.slice(5) +
+                  "</option>"
+                );
+              }),
+            )
+            .join("");
+          return (
+            '<div class="d-flex align-items-center gap-2 border-bottom py-1">' +
+            '<div class="task-row flex-grow-1 border-0 py-0" role="button" tabindex="0" data-id="' +
+            escapeHtml(t.id || "") +
+            '" data-path="' +
+            escapeHtml(t.path || "") +
+            '">' +
+            laneChip(t.lane) +
+            ' <span class="id">' +
+            escapeHtml(t.id || "") +
+            "</span> — " +
+            escapeHtml(t.title || "") +
+            (t.estimate_hours != null
+              ? ' <span class="text-muted">' +
+                escapeHtml(t.estimate_hours) +
+                "h</span>"
+              : "") +
+            (committed
+              ? ' <span class="badge text-bg-success">committed</span>'
+              : "") +
+            "</div>" +
+            '<select class="form-select form-select-sm" style="width:8.5rem" data-assign="' +
+            escapeHtml(t.id || "") +
+            '" aria-label="Set deadline for task ' +
+            escapeHtml(t.id || "") +
+            '">' +
+            options +
+            "</select>" +
+            "</div>"
+          );
+        }
+
+        function renderPlanChart(trend) {
+          if (!trend || !trend.length) {
+            elements.planChart.innerHTML = "";
+            return;
+          }
+          const max = Math.max(
+            1,
+            ...trend.map(function (d) {
+              return d.open + d.in_progress + d.done;
+            }),
+          );
+          const width = 100 / trend.length;
+          const bars = trend
+            .map(function (d, i) {
+              const total = d.open + d.in_progress + d.done;
+              const h = total === 0 ? 1 : Math.round((total / max) * 46);
+              const x = i * width;
+              let y = 50;
+              const parts = [];
+              [
+                ["var(--gd-accent)", d.open],
+                ["var(--gd-info)", d.in_progress],
+                ["var(--gd-success)", d.done],
+              ].forEach(function (seg) {
+                const segH = total === 0 ? 0 : Math.round((seg[1] / total) * h);
+                if (segH > 0) {
+                  y -= segH;
+                  parts.push(
+                    '<rect x="' +
+                      x +
+                      '" y="' +
+                      y +
+                      '" width="' +
+                      width * 0.62 +
+                      '" height="' +
+                      segH +
+                      '" fill="' +
+                      seg[0] +
+                      '"></rect>',
+                  );
+                }
+              });
+              return parts.join("");
+            })
+            .join("");
+          elements.planChart.innerHTML =
+            '<svg viewBox="0 0 100 54" width="100%" height="64" role="img" aria-label="14-day load">' +
+            '<line x1="0" y1="50" x2="100" y2="50" stroke="var(--gd-border)" stroke-width="0.4"></line>' +
+            bars +
+            "</svg>" +
+            '<div class="d-flex justify-content-between small text-muted mt-1"><span>' +
+            trend[0].date.slice(5) +
+            "</span><span>open / in progress / done</span><span>" +
+            trend[trend.length - 1].date.slice(5) +
+            "</span></div>";
+        }
+
+        function hoursUrl() {
+          const params = new URLSearchParams();
+          if (currentProject) params.set("project_root", currentProject);
+          const query = params.toString();
+          return bust("/api/hours" + (query ? "?" + query : ""));
+        }
+
+        async function fetchHours() {
+          if (!elements.hoursChart) return;
+          try {
+            const resp = await fetch(hoursUrl(), { cache: "no-cache" });
+            if (!resp.ok) throw new Error("HTTP " + resp.status);
+            renderHours(await resp.json());
+          } catch (err) {
+            elements.hoursChart.innerHTML =
+              '<div class="small text-muted">Hours unavailable.</div>';
+          }
+        }
+
+        function renderHours(data) {
+          const days = data.days || [];
+          const weeks = data.weeks || [];
+          if (!days.length && !weeks.length) {
+            elements.hoursChart.innerHTML =
+              '<div class="small text-muted">No stamped tasks yet.</div>';
+            return;
+          }
+          const max = Math.max(
+            0.5,
+            ...days.map(function (d) {
+              return d.measured_hours || 0;
+            }),
+          );
+          const width = 100 / Math.max(1, days.length);
+          const bars = days
+            .map(function (d, i) {
+              const h = Math.round(((d.measured_hours || 0) / max) * 46);
+              if (h <= 0) return "";
+              const x = i * width;
+              return (
+                '<rect x="' +
+                x +
+                '" y="' +
+                (50 - h) +
+                '" width="' +
+                width * 0.62 +
+                '" height="' +
+                h +
+                '" fill="var(--gd-accent)"><title>' +
+                d.date.slice(5) +
+                ": " +
+                d.measured_hours +
+                "h · " +
+                d.done +
+                " done</title></rect>"
+              );
+            })
+            .join("");
+          const weekLine =
+            weeks
+              .filter(function (w) {
+                return (w.done || 0) > 0;
+              })
+              .map(function (w) {
+                return (
+                  '<span class="mono">' +
+                  w.start.slice(5) +
+                  "→" +
+                  w.end.slice(5) +
+                  " " +
+                  w.measured_hours +
+                  "h</span>"
+                );
+              })
+              .join(" · ") ||
+            '<span class="text-muted">no finished tasks in range</span>';
+          elements.hoursChart.innerHTML =
+            '<svg viewBox="0 0 100 54" width="100%" height="64" role="img" aria-label="Lead time, last 14 days">' +
+            '<line x1="0" y1="50" x2="100" y2="50" stroke="var(--gd-border)" stroke-width="0.4"></line>' +
+            bars +
+            "</svg>" +
+            '<div class="d-flex justify-content-between small text-muted mt-1"><span>' +
+            (days.length ? days[0].date.slice(5) : "") +
+            "</span><span>lead time h/day</span><span>" +
+            (days.length ? days[days.length - 1].date.slice(5) : "") +
+            "</span></div>" +
+            '<div class="small mt-1"><span class="text-muted">Weeks: </span>' +
+            weekLine +
+            "</div>";
+        }
+
+        function renderCFD(series) {
+          const el = elements.cfdChart;
+          if (!el) return;
+          if (!series || !series.length) {
+            el.innerHTML =
+              '<div class="small text-muted">No flow data available.</div>';
+            return;
+          }
+          const lanes = [
+            "backlog",
+            "in_progress",
+            "qa",
+            "completed",
+            "archive",
+          ];
+          const colors = {
+            backlog: "#8C99AB",
+            in_progress: "#7DD3FC",
+            qa: "#FBBF24",
+            completed: "#34D399",
+            archive: "#5EEAD4",
+          };
+          const width = 720,
+            height = 240,
+            pad = 32;
+          const innerW = width - pad * 2,
+            innerH = height - pad * 2;
+          const cumulative = series.map(function (p) {
+            let t = 0;
+            const v = {};
+            lanes.forEach(function (l) {
+              t += Number(p[l] || 0);
+              v[l] = t;
+            });
+            return v;
+          });
+          const maxT = Math.max(
+            1,
+            ...cumulative.map(function (c) {
+              return c[lanes[lanes.length - 1]];
+            }),
+          );
+          const xAt = function (i) {
+            return series.length === 1
+              ? pad + innerW / 2
+              : pad + (i / (series.length - 1)) * innerW;
+          };
+          const yAt = function (v) {
+            return height - pad - (v / maxT) * innerH;
+          };
+          let markup =
+            '<svg viewBox="0 0 ' +
+            width +
+            " " +
+            height +
+            '" width="100%" height="240" role="img" aria-label="Cumulative flow diagram">' +
+            '<line x1="' +
+            pad +
+            '" y1="' +
+            (height - pad) +
+            '" x2="' +
+            (width - pad) +
+            '" y2="' +
+            (height - pad) +
+            '" stroke="var(--gd-border)" stroke-width="0.4"></line>' +
+            '<line x1="' +
+            pad +
+            '" y1="' +
+            pad +
+            '" x2="' +
+            pad +
+            '" y2="' +
+            (height - pad) +
+            '" stroke="var(--gd-border)" stroke-width="0.4"></line>';
+          for (let li = 0; li < lanes.length; li++) {
+            const lane = lanes[li];
+            const prev = li > 0 ? lanes[li - 1] : null;
+            const top = series
+              .map(function (p, i) {
+                return xAt(i) + "," + yAt(cumulative[i][lane]);
+              })
+              .join(" ");
+            const bot = series
+              .map(function (p, i) {
+                return xAt(i) + "," + yAt(prev ? cumulative[i][prev] : 0);
+              })
+              .reverse()
+              .join(" ");
+            markup +=
+              '<polygon points="' +
+              top +
+              " " +
+              bot +
+              '" fill="' +
+              colors[lane] +
+              '" fill-opacity="0.35" stroke="' +
+              colors[lane] +
+              '" stroke-width="1"></polygon>';
+          }
+          markup +=
+            '<text x="' +
+            pad +
+            '" y="' +
+            (pad - 6) +
+            '" fill="var(--gd-muted)" font-size="10">' +
+            maxT +
+            "</text>";
+          markup +=
+            '<text x="' +
+            pad +
+            '" y="' +
+            (height - pad + 14) +
+            '" fill="var(--gd-muted)" font-size="10">' +
+            series[0].date.slice(5) +
+            "</text>";
+          markup +=
+            '<text x="' +
+            (width - pad) +
+            '" y="' +
+            (height - pad + 14) +
+            '" fill="var(--gd-muted)" font-size="10" text-anchor="end">' +
+            series[series.length - 1].date.slice(5) +
+            "</text>";
+          lanes.forEach(function (lane, i) {
+            const x = width - pad + 6;
+            const y = pad + i * 14;
+            markup +=
+              '<rect x="' +
+              x +
+              '" y="' +
+              y +
+              '" width="8" height="8" fill="' +
+              colors[lane] +
+              '" fill-opacity="0.6"></rect>';
+            markup +=
+              '<text x="' +
+              (x + 12) +
+              '" y="' +
+              (y + 8) +
+              '" fill="var(--gd-fg)" font-size="9">' +
+              lane.replace("_", " ") +
+              "</text>";
+          });
+          markup += "</svg>";
+          el.innerHTML = markup;
+        }
+
+        async function loadCFD() {
+          try {
+            const res = await fetch(
+              window.location.origin +
+                "/api/cfd?days=30" +
+                (currentProject
+                  ? "&project_root=" + encodeURIComponent(currentProject)
+                  : ""),
+            );
+            if (!res.ok) {
+              elements.cfdChart.innerHTML =
+                '<div class="small text-muted">CFD unavailable.</div>';
+              return;
+            }
+            const data = await res.json();
+            renderCFD(data.series || []);
+          } catch (e) {
+            elements.cfdChart.innerHTML =
+              '<div class="small text-muted">CFD unavailable.</div>';
+          }
+        }
+
+        function renderControlChart(data) {
+          const el = elements.controlChart;
+          if (!el) return;
+          const points = data.points || [];
+          if (!points.length || data.average == null) {
+            el.innerHTML =
+              '<div class="small text-muted">No completed tasks with a lead time.</div>';
+            return;
+          }
+          const width = 720,
+            height = 260,
+            pad = 40;
+          const innerW = width - pad * 2,
+            innerH = height - pad * 2;
+          const maxHours = Math.max(
+            1,
+            data.p95 || 0,
+            data.average,
+            ...points.map(function (p) {
+              return p.cycle_hours;
+            }),
+          );
+          const xAt = function (i) {
+            return points.length === 1
+              ? pad + innerW / 2
+              : pad + (i / (points.length - 1)) * innerW;
+          };
+          const yAt = function (value) {
+            return height - pad - (value / maxHours) * innerH;
+          };
+          const lineAt = function (value, color, label) {
+            if (value == null) return "";
+            const y = yAt(value);
+            return (
+              '<line x1="' +
+              pad +
+              '" y1="' +
+              y +
+              '" x2="' +
+              (width - pad) +
+              '" y2="' +
+              y +
+              '" stroke="' +
+              color +
+              '" stroke-width="1.2" stroke-dasharray="4 4"></line>' +
+              '<text x="' +
+              (width - pad + 4) +
+              '" y="' +
+              (y + 4) +
+              '" fill="' +
+              color +
+              '" font-size="10">' +
+              label +
+              " " +
+              value +
+              "h</text>"
+            );
+          };
+          let markup =
+            '<svg viewBox="0 0 ' +
+            width +
+            " " +
+            height +
+            '" width="100%" height="260" role="img" aria-label="Control chart">' +
+            '<line x1="' +
+            pad +
+            '" y1="' +
+            (height - pad) +
+            '" x2="' +
+            (width - pad) +
+            '" y2="' +
+            (height - pad) +
+            '" stroke="var(--gd-border)" stroke-width="0.4"></line>' +
+            '<line x1="' +
+            pad +
+            '" y1="' +
+            pad +
+            '" x2="' +
+            pad +
+            '" y2="' +
+            (height - pad) +
+            '" stroke="var(--gd-border)" stroke-width="0.4"></line>';
+          points.forEach(function (point, index) {
+            markup +=
+              '<circle cx="' +
+              xAt(index) +
+              '" cy="' +
+              yAt(point.cycle_hours) +
+              '" r="3.5" fill="var(--gd-info)" fill-opacity="0.8"><title>' +
+              escapeHtml(point.id || "") +
+              ": " +
+              point.cycle_hours +
+              "h</title></circle>";
+          });
+          markup += lineAt(data.average, "var(--gd-fg)", "avg");
+          markup += lineAt(data.p50, "var(--gd-success)", "p50");
+          markup += lineAt(data.p85, "var(--gd-warning)", "p85");
+          markup += lineAt(data.p95, "var(--gd-danger)", "p95");
+          markup +=
+            '<text x="' +
+            pad +
+            '" y="' +
+            (pad - 6) +
+            '" fill="var(--gd-muted)" font-size="10">' +
+            maxHours.toFixed(1) +
+            "h</text>";
+          markup += "</svg>";
+          el.innerHTML = markup;
+        }
+
+        async function loadControlChart() {
+          try {
+            const res = await fetch(
+              window.location.origin +
+                "/api/control-chart" +
+                (currentProject
+                  ? "?project_root=" + encodeURIComponent(currentProject)
+                  : ""),
+            );
+            if (!res.ok) {
+              elements.controlChart.innerHTML =
+                '<div class="small text-muted">Control chart unavailable.</div>';
+              return;
+            }
+            const data = await res.json();
+            renderControlChart(data);
+          } catch (e) {
+            elements.controlChart.innerHTML =
+              '<div class="small text-muted">Control chart unavailable.</div>';
+          }
+        }
+
+        function renderDeadlineRail(alerts) {
+          const groups = [
+            ["Overdue", alerts.overdue || [], "var(--gd-danger)"],
+            ["Today", alerts.today || [], "var(--gd-warning)"],
+            ["Next 3 days", alerts.soon || [], "var(--gd-info)"],
+          ];
+          const total = groups.reduce(function (sum, g) {
+            return sum + g[1].length;
+          }, 0);
+          if (total === 0) {
+            elements.deadlineRail.innerHTML =
+              '<div class="small text-muted">No deadlines in range.</div>';
+            return;
+          }
+          elements.deadlineRail.innerHTML = groups
+            .map(function (g) {
+              if (!g[1].length) return "";
+              return (
+                '<div class="mb-2"><div class="small fw-semibold" style="color:' +
+                g[2] +
+                '">' +
+                g[0] +
+                " · " +
+                g[1].length +
+                "</div>" +
+                g[1].slice(0, 5).map(planTaskRow).join("") +
+                "</div>"
+              );
+            })
+            .join("");
+        }
+
+        function renderPlan(data) {
+          const days = data.days || [];
+          planDays = days.map(function (d) {
+            return d.date;
+          });
+          planCommitted = (data.plan && data.plan.deadline_edits) || {};
+          const first = days.length ? days[0].date : "";
+          const last = days.length ? days[days.length - 1].date : "";
+          elements.planTitle.textContent =
+            WINDOW_LABELS[data.window] +
+            (first ? " · " + first.slice(5) + " → " + last.slice(5) : "");
+          const t = data.totals || {};
+          elements.planTotals.textContent =
+            "open " +
+            (t.open || 0) +
+            " · in-progress " +
+            (t.in_progress || 0) +
+            " · done " +
+            (t.done || 0) +
+            " · " +
+            (t.estimate_hours || 0) +
+            "h / " +
+            (t.capacity_hours || 0) +
+            "h";
+
+          let html = "";
+          if (data.window === "day") {
+            const bucket = days[0] || { tasks: [] };
+            const open = bucket.tasks.filter(function (t) {
+              return t.lane !== "completed";
+            });
+            const done = bucket.tasks.filter(function (t) {
+              return t.lane === "completed";
+            });
+            html =
+              (open.length
+                ? '<div class="label mb-1">To do · ' +
+                  open.length +
+                  "</div>" +
+                  open.map(planTaskRow).join("")
+                : "") +
+                (done.length
+                  ? '<div class="label mt-2 mb-1">Done · ' +
+                    done.length +
+                    "</div>" +
+                    done.map(planTaskRow).join("")
+                  : "") ||
+              '<div class="small text-muted">Nothing scheduled for today.</div>';
+          } else if (data.window === "week") {
+            const w = (data.weeks || [])[0] || {
+              remaining_hours: 0,
+              estimate_hours: 0,
+              capacity_hours: 0,
+            };
+            const cap = w.capacity_hours || 0;
+            const estimate = w.estimate_hours || 0;
+            const remaining =
+              w.remaining_hours == null ? cap - estimate : w.remaining_hours;
+            const over = Math.max(0, -remaining);
+            // A negative "left" value read as a bug rather than an overrun. Show
+            // zero remaining plus an explicit overrun and colour the bar as an alert.
+            const capLabel =
+              over > 0
+                ? estimate + "h of " + cap + "h · 0h left · " + over + "h over"
+                : estimate +
+                  "h of " +
+                  cap +
+                  "h · " +
+                  Math.max(0, remaining) +
+                  "h left";
+            const barColor = over > 0 ? "var(--gd-danger)" : "var(--gd-accent)";
+            html =
+              '<div class="d-flex justify-content-between small mb-2"><span class="text-muted">Capacity</span><span class="mono">' +
+              capLabel +
+              "</span></div>" +
+              '<div class="progress mb-2" style="height:6px;background:var(--gd-raised)"><div class="progress-bar" style="width:' +
+              (cap > 0
+                ? Math.min(100, Math.round((estimate / cap) * 100))
+                : estimate > 0
+                  ? 100
+                  : 0) +
+              "%;background:" +
+              barColor +
+              '"></div></div>' +
+              days
+                .map(function (d) {
+                  return (
+                    '<div class="d-flex justify-content-between align-items-center border-bottom py-1 small gap-2"><span>' +
+                    d.date.slice(5) +
+                    "</span>" +
+                    '<span class="mono text-muted">' +
+                    d.open +
+                    " open · " +
+                    d.in_progress +
+                    " wip · " +
+                    d.done +
+                    " done · " +
+                    (d.estimate_hours || 0) +
+                    "h</span>" +
+                    '<input type="number" min="0" step="0.5" class="form-control form-control-sm" style="width:5.5rem" data-cap="' +
+                    d.date +
+                    '" value="' +
+                    (((data.plan || {}).capacity_by_day || {})[d.date] ?? "") +
+                    '" aria-label="Capacity ' +
+                    d.date +
+                    '"></div>'
+                  );
+                })
+                .join("");
+          } else {
+            html = (data.weeks || [])
+              .map(function (w) {
+                return (
+                  '<div class="d-flex justify-content-between border-bottom py-1 small"><span class="mono">' +
+                  w.label +
+                  "</span>" +
+                  '<span class="mono text-muted">' +
+                  w.open +
+                  " open · " +
+                  w.done +
+                  " done · " +
+                  (w.estimate_hours || 0) +
+                  "h</span></div>"
+                );
+              })
+              .join("");
+          }
+          elements.planView.innerHTML = html;
+          renderPlanChart(data.trend);
+          renderDeadlineRail(data.alerts || {});
+
+          const rowHandler = function (event) {
+            const row = event.target.closest(".task-row");
+            if (row) openTaskModal(row.dataset.id, row.dataset.path);
+          };
+          elements.planView.onclick = rowHandler;
+          elements.deadlineRail.onclick = rowHandler;
+        }
+
+        document.querySelectorAll("[data-window]").forEach(function (btn) {
+          btn.addEventListener("click", function () {
+            planWindow = btn.dataset.window;
+            try {
+              window.localStorage.setItem("planner-plan-window", planWindow);
+            } catch (e) {
+              /* storage blocked */
+            }
+            document.querySelectorAll("[data-window]").forEach(function (b) {
+              b.className =
+                "btn btn-sm " +
+                (b.dataset.window === planWindow
+                  ? "btn-primary"
+                  : "btn-outline-secondary");
+            });
+            fetchPlan();
+          });
+        });
+
+        function savePlan(approved) {
+          const deadline_edits = {};
+          document.querySelectorAll("[data-assign]").forEach(function (el) {
+            if (el.value) deadline_edits[el.dataset.assign] = el.value;
+          });
+          const capacity_by_day = {};
+          document.querySelectorAll("[data-cap]").forEach(function (el) {
+            if (el.value !== "")
+              capacity_by_day[el.dataset.cap] = parseFloat(el.value);
+          });
+          fetch("/api/plan", {
+            method: "POST",
+            headers: { "Content-Type": "application/json" },
+            // Carry the selected project so the server never falls back to its
+            // default root and silently writes this edit into another project.
+            body: JSON.stringify({
+              project_root: currentProject,
+              deadline_edits: deadline_edits,
+              capacity_by_day: capacity_by_day,
+              approved: !!approved,
+            }),
+          })
+            .then(function (resp) {
+              return resp.json().then(function (body) {
+                return { ok: resp.ok, body: body };
+              });
+            })
+            .then(function (res) {
+              elements.planTotals.textContent = res.ok
+                ? approved
+                  ? "Plan approved"
+                  : "Plan saved"
+                : "Save failed: " + (res.body.error || "error");
+              if (res.ok) fetchPlan();
+            })
+            .catch(function () {
+              elements.planTotals.textContent = "Save failed";
+            });
+        }
+
+        document
+          .getElementById("plan-save")
+          .addEventListener("click", function () {
+            savePlan(false);
+          });
+        document
+          .getElementById("plan-approve")
+          .addEventListener("click", function () {
+            savePlan(true);
+          });
+
+        elements.refreshBtn.addEventListener("click", function () {
+          elements.refreshBtn.textContent = "…";
+          fetchStatus().then(function () {
+            elements.refreshBtn.textContent = "Refresh";
+          });
+        });
+
+        elements.projectSelect.addEventListener("change", function () {
+          currentProject = elements.projectSelect.value;
+          clearBoard();
+          // Match refreshAll so no panel is left showing the previous project.
+          fetchStatus();
+          fetchPlan();
+          fetchHours();
+          loadCFD();
+          loadControlChart();
+        });
+
+        // ---- Auth ----
+        const auth = {
+          modal: document.getElementById("login-modal"),
+          err: document.getElementById("login-err"),
+          username: document.getElementById("login-username"),
+          password: document.getElementById("login-password"),
+          loginBtn: document.getElementById("login-btn"),
+          cancelBtn: document.getElementById("login-cancel"),
+          logoutBtn: document.getElementById("logout-btn"),
+          userBadge: document.getElementById("user-badge"),
+          userName: document.getElementById("user-name"),
+          userRole: document.getElementById("user-role"),
+          userAvatar: document.getElementById("user-avatar"),
+        };
+
+        function showLoginModal() {
+          openDialog(auth.modal);
+          auth.err.textContent = "";
+          auth.username.value = "";
+          auth.password.value = "";
+          auth.username.focus();
+        }
+        function hideLoginModal() {
+          closeDialog(auth.modal);
+        }
+
+        function showUserBadge(username, role) {
+          currentUser = username || "";
+          auth.userBadge.classList.remove("d-none");
+          auth.userBadge.classList.add("d-flex");
+          auth.logoutBtn.classList.remove("d-none");
+          auth.userName.textContent = username;
+          auth.userRole.textContent = role;
+          auth.userRole.className =
+            "badge " +
+            (role === "admin" ? "text-bg-info" : "text-bg-secondary");
+          auth.userAvatar.textContent = (username || "?")
+            .charAt(0)
+            .toUpperCase();
+          // "Mine only" has no meaning without a signed-in user.
+          const toggle = document.getElementById("mine-toggle");
+          if (toggle) toggle.classList.remove("d-none");
+        }
+
+        function hideUserBadge() {
+          auth.userBadge.classList.add("d-none");
+          auth.userBadge.classList.remove("d-flex");
+          auth.logoutBtn.classList.add("d-none");
+          // Session expiry previously left currentUser set, so Mine only kept
+          // filtering by a user who was no longer signed in.
+          currentUser = "";
+          mineOnly = false;
+          const toggle = document.getElementById("mine-toggle");
+          if (toggle) {
+            toggle.classList.add("d-none");
+            toggle.setAttribute("aria-pressed", "false");
+            toggle.className = "btn btn-sm btn-outline-secondary d-none";
+          }
+          if (lastData) renderLanes(lastData);
+        }
+
+        async function login() {
+          auth.err.textContent = "";
+          auth.loginBtn.disabled = true;
+          auth.loginBtn.textContent = "…";
+          try {
+            const resp = await fetch("/api/login", {
+              method: "POST",
+              headers: { "Content-Type": "application/json" },
+              body: JSON.stringify({
+                username: auth.username.value.trim(),
+                password: auth.password.value,
+              }),
+            });
+            if (!resp.ok) {
+              let message = "HTTP " + resp.status;
+              try {
+                const errBody = await resp.json();
+                if (errBody && errBody.error) message = errBody.error;
+              } catch (e) {
+                /* non-JSON error body */
+              }
+              auth.err.textContent = message;
+              return;
+            }
+            const data = await resp.json();
+            // Success is signalled by ``ok``; the session token stays in the
+            // HttpOnly cookie and is never exposed to page JavaScript.
+            if (data.ok) {
+              hideLoginModal();
+              showUserBadge(data.username, data.role);
+              currentProject = "";
+              refreshAll().then(function () {
+                if (pendingTaskModalId) {
+                  const retryId = pendingTaskModalId;
+                  pendingTaskModalId = "";
+                  openTaskModal(retryId);
+                }
+              });
+            } else if (data.note === "auth disabled") {
+              hideLoginModal();
+              fetchStatus();
+            }
+          } catch (e) {
+            auth.err.textContent = "Network error: " + e.message;
+          } finally {
+            auth.loginBtn.disabled = false;
+            auth.loginBtn.textContent = "Sign in";
+          }
+        }
+
+        async function logout() {
+          try {
+            await fetch("/api/logout", { method: "POST" });
+          } catch (e) {
+            /* cookie clears server-side */
+          }
+          hideUserBadge();
+          window.location.reload();
+        }
+
+        const loginForm = document.getElementById("login-form");
+        if (loginForm)
+          loginForm.addEventListener("submit", function (event) {
+            event.preventDefault();
+            login();
+          });
+        auth.cancelBtn.addEventListener("click", hideLoginModal);
+        auth.logoutBtn.addEventListener("click", logout);
+
+        (async function checkAuth() {
+          try {
+            const resp = await fetch(bust("/api/me"));
+            if (resp.ok) {
+              const data = await resp.json();
+              if (data.authenticated)
+                showUserBadge(data.username, data.role || "viewer");
+            } else if (resp.status === 401) {
+              showLoginModal();
+            }
+          } catch (e) {
+            /* server unreachable: leave the board as is */
+          }
+        })();
+
+        // One refresh path for cold load and login. Previously login only fetched
+        // status and hours, leaving Plan, CFD and Control stuck at "unavailable"
+        // until the 60 s interval fired.
+        function refreshAll() {
+          return fetchStatus().then(function () {
+            fetchPlan();
+            fetchHours();
+            loadCFD();
+            loadControlChart();
+          });
+        }
+        refreshAll();
+        setInterval(fetchStatus, 30000);
+        setInterval(fetchPlan, 60000);
+        setInterval(fetchHours, 60000);
+        setInterval(loadCFD, 60000);
+        setInterval(loadControlChart, 60000);
+        document.querySelectorAll("[data-window]").forEach(function (b) {
+          b.className =
+            "btn btn-sm " +
+            (b.dataset.window === planWindow
+              ? "btn-primary"
+              : "btn-outline-secondary");
         });
-      } else if (data.note === 'auth disabled') {
-        hideLoginModal();
-        fetchStatus();
-      }
-    } catch (e) {
-      auth.err.textContent = 'Network error: ' + e.message;
-    } finally {
-      auth.loginBtn.disabled = false;
-      auth.loginBtn.textContent = 'Sign in';
-    }
-  }
-
-  async function logout() {
-    try { await fetch('/api/logout', { method: 'POST' }); } catch (e) { /* cookie clears server-side */ }
-    hideUserBadge();
-    window.location.reload();
-  }
-
-  const loginForm = document.getElementById('login-form');
-  if (loginForm) loginForm.addEventListener('submit', function (event) { event.preventDefault(); login(); });
-  auth.cancelBtn.addEventListener('click', hideLoginModal);
-  auth.logoutBtn.addEventListener('click', logout);
-
-  (async function checkAuth() {
-    try {
-      const resp = await fetch(bust('/api/me'));
-      if (resp.ok) {
-        const data = await resp.json();
-        if (data.authenticated) showUserBadge(data.username, data.role || 'viewer');
-      } else if (resp.status === 401) {
-        showLoginModal();
-      }
-    } catch (e) { /* server unreachable: leave the board as is */ }
-  })();
-
-  // One refresh path for cold load and login. Previously login only fetched
-  // status and hours, leaving Plan, CFD and Control stuck at "unavailable"
-  // until the 60 s interval fired.
-  function refreshAll() {
-    return fetchStatus().then(function () {
-      fetchPlan();
-      fetchHours();
-      loadCFD();
-      loadControlChart();
-    });
-  }
-  refreshAll();
-  setInterval(fetchStatus, 30000);
-  setInterval(fetchPlan, 60000);
-  setInterval(fetchHours, 60000);
-  setInterval(loadCFD, 60000);
-  setInterval(loadControlChart, 60000);
-  document.querySelectorAll('[data-window]').forEach(function (b) {
-    b.className = 'btn btn-sm ' + (b.dataset.window === planWindow ? 'btn-primary' : 'btn-outline-secondary');
-  });
-})();
-</script>
-<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js" integrity="sha384-YvpcrYf0tY3lHB60NNkmXc5s9fDVZLESaAA55NDzOxhy9GkcIdslK1eN7N6jIeHz" crossorigin="anonymous"></script>
-</body>
+      })();
+    </script>
+    <script
+      src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"
+      integrity="sha384-YvpcrYf0tY3lHB60NNkmXc5s9fDVZLESaAA55NDzOxhy9GkcIdslK1eN7N6jIeHz"
+      crossorigin="anonymous"
+    ></script>
+  </body>
 </html>
diff --git a/mcp-planner-server/static/vendor/bootstrap.min.css b/mcp-planner-server/static/vendor/bootstrap.min.css
deleted file mode 100644
index 3993414..0000000
Binary files a/mcp-planner-server/static/vendor/bootstrap.min.css and /dev/null differ
diff --git a/scripts/DECISIONS.md b/scripts/DECISIONS.md
index 3a16377..3e44a01 100644
--- a/scripts/DECISIONS.md
+++ b/scripts/DECISIONS.md
@@ -121,3 +121,10 @@
   - Keep `WEB_SHELL_SIDEBAR=0` as a direct-`ttyd` bypass (no proxy spawned, sidebar script omitted, distinct cache key).
 - **Consequences:** Detached session/window creation no longer triggers `(null):0: no current client`, multi-tab switching is isolated per browser tab, and window/pane navigation matches `Ctrl+b s` without dropping the live terminal stream. Zero third-party Python dependencies are required.
 - **Rollback:** Set `WEB_SHELL_SIDEBAR=0` in `~/.config/web-shell/env` and run `systemctl --user restart web-shell.service` (`KillMode=process`, tmux sessions survive), or revert the `scripts/web-shell*` changes.
+
+## [2026-12-19] ADR-017: Unified Dark/Light shell chrome with CDN-first Google Fonts, UTF-8 Persian/Arabic support, security headers, and TUI-safe focus mode
+
+- **Context:** Brain ACP Chat and web-shell had divergent typography, web-shell lacked Light mode, Focus Mode, and Persian/Arabic-safe UTF-8 handling, and the proxy emitted no baseline browser security headers. The UI needed one `DESIGN.md` source of truth without vendoring third-party frontend assets and without stealing TUI `Escape`.
+- **Decision:** Load Google Fonts v2 CDN (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) in both sidebar modes and use `"JetBrains Mono", "Vazirmatn", ui-monospace, ...` for xterm; enforce UTF-8 `LANG` before the first tmux call, run `tmux -u`, and propagate `tmux set-environment -g LANG`; add `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and `Referrer-Policy: no-referrer` to API/auth and proxied HTTP responses; add Light/Dark toggle (`Alt+Shift+L`) with persisted preference and live xterm theme update, plus Focus Mode (`Alt+Shift+F`) with a floating restore bar; `Escape` closes only the mobile drawer to preserve TUI behavior; keep the mobile bar and sidebar on `--gd-*` tokens with a live connection dot.
+- **Consequences:** Both surfaces share CDN-first typography and token parity; Persian/Arabic text survives tmux; browser responses carry baseline hardening headers; theme/focus state is per-browser local storage; no A1 auth or tmux lifecycle behavior changes.
+- **Rollback:** Revert the CDN/CSS/JS changes, restart `web-shell.service` (and brain-viewer if running), and clear cached `~/.cache/web-shell/index-*.html` by relaunch.
diff --git a/scripts/README.md b/scripts/README.md
index bedadb7..8e46571 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -9,10 +9,10 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 - `check_docs_sync.py` — Docs-sync gate: repo vs global `opencode.json` permission deny-set parity plus orphan-script scan.
 - `build_antigravity_plugin.py` — Unified 8-harness plugin builder (`HARNESS_REGISTRY`) generating all active Hands plugin/extension adapters from OpenCode sources: Antigravity (`harnesses/cognitive-lead-agy/`, splitting >23 KB `SKILL.md` bodies into `references/continued-*.md`), OpenCode baseline (`harnesses/cognitive-lead-opencode/`), Cursor (`harnesses/cognitive-lead-cursor/`, emitting both `cognitive-executor` and `cognitive-discovery` agents), Grok Build TUI (`harnesses/cognitive-lead-grok/`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`), plus syncing `zac_guard.py` into scaffolded future harnesses (`cognitive-lead-claude`, `cognitive-lead-codex`, `cognitive-lead-muse`). Supports `--target all|antigravity|opencode|cursor|grok|gemini|claude|codex|muse` and `--check` (with manifest uniqueness validation). It also emits the zero-tool `cognitive-brain` profiles from `system-prompt.manual.md` plus the OpenUI skill (OpenCode `brain-profile/`, Gemini `prompts/brain.md` and `settings.brain.json`, Claude `prompts/brain.md` and `launch-brain.sh`). `system-prompt.manual.md` itself stays untouched.
 - `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`). Interactive `agy`/`agy acp` and `grok`/`grok agent` inject `--agent cognitive-executor`. `oc-hands` is plain `opencode` (`default_agent` is `cognitive-executor`; OpenCode 2.4.5 rejects `--agent`). Other subcommands (`plugin`, `mcp`, `extensions`, `update`) pass through. `*-brain` launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) select the zero-tool Brain agent with no auto-approve flags.
-- `web-shell.sh` — Localhost-only web shell: launches `scripts/web-shell-proxy.py` fronting internal `ttyd` when `WEB_SHELL_SIDEBAR=1` (or execs `ttyd` directly when `WEB_SHELL_SIDEBAR=0`). Basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, origin check `-O`, URL-arg `-a` client-tag/fallback routing, client cap `-m`, cached `ttyd -I` index injecting PWA metadata plus the OSC 52 bridge, the sessions sidebar, and the mobile layer; `--tmux-attach` creates the target session race-free (exact-match `has-session -t "=${SESSION}"`), wires `allow-passthrough`/`set-clipboard`/`mouse`/`extended-keys` CSI u/`history-limit 50000`/idempotent `terminal-features`, unsets stale bare global `refresh-client -S` hooks, records optional `@clws_tty_<client_tag>`, opens the opt-in `pipe-pane` sink atomically through `if-shell -F`, then attaches with `exec tmux new-session -A -s "$SESSION"`; `--log-sink` rotates `0600` logs under a `0700` directory and prunes strictly session-scoped `^{session}-\d{8}T\d{6}Z-\d+\.log$` files. `rightClickSelectsWord=false` preserves TUI paste, and Zmodem/trzsz/Sixel stay binary-gated. See `docs/web-shell.md`.
-- `web-shell-proxy.py` — Stdlib-only `asyncio` loopback HTTP/WebSocket reverse proxy and `/api/tmux/*` control plane (`GET /api/tmux/tree`, `POST /api/tmux/{switch,new-session,new-window}`): constant-time Basic auth (`hmac.compare_digest`), strict `Origin`/CSRF (`403`), `application/json` (`415`), header/body bounds (`431`/`413`), regex input allowlists, raw bidirectional `/ws` tunnel stripping untrusted `?arg=`, per-tab `@clws_tty_<id>` client isolation (`409` if ambiguous), and clean `SIGTERM` child reap without touching tmux. See `docs/web-shell.md` and ADR-016.
+- `web-shell.sh` — Localhost-only web shell: launches `scripts/web-shell-proxy.py` fronting internal `ttyd` when `WEB_SHELL_SIDEBAR=1` (or execs `ttyd` directly when `WEB_SHELL_SIDEBAR=0`). Basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, origin check `-O`, URL-arg `-a` client-tag/fallback routing, client cap `-m`, cached `ttyd -I` index injecting PWA metadata plus Google Fonts v2 CDN head (both sidebar modes), the OSC 52 bridge, the sessions sidebar, and the mobile layer; UTF-8 `LANG` is enforced before the first tmux call with `tmux -u` and `set-environment -g LANG`; `--tmux-attach` creates the target session race-free (exact-match `has-session -t "=${SESSION}"`), wires `allow-passthrough`/`set-clipboard`/`mouse`/`extended-keys` CSI u/`history-limit 50000`/idempotent `terminal-features`, unsets stale bare global `refresh-client -S` hooks, records optional `@clws_tty_<client_tag>`, opens the opt-in `pipe-pane` sink atomically through `if-shell -F`, then attaches with `exec tmux new-session -A -s "$SESSION"`; `--log-sink` rotates `0600` logs under a `0700` directory and prunes strictly session-scoped `^{session}-\d{8}T\d{6}Z-\d+\.log$` files. `rightClickSelectsWord=false` preserves TUI paste, terminal font is JetBrains Mono stack, and Zmodem/trzsz/Sixel stay binary-gated. See `docs/web-shell.md`.
+- `web-shell-proxy.py` — Stdlib-only `asyncio` loopback HTTP/WebSocket reverse proxy and `/api/tmux/*` control plane (`GET /api/tmux/tree`, `POST /api/tmux/{switch,new-session,new-window}`): constant-time Basic auth (`hmac.compare_digest`), strict `Origin`/CSRF (`403`), `application/json` (`415`), header/body bounds (`431`/`413`), regex input allowlists, raw bidirectional `/ws` tunnel stripping untrusted `?arg=`, per-tab `@clws_tty_<id>` client isolation (`409` if ambiguous), baseline security headers on API/auth and proxied HTTP responses (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), and clean `SIGTERM` child reap without touching tmux. See `docs/web-shell.md` and ADR-016.
 - `web-shell-osc52.js` — Write-only OSC 52 clipboard bridge (Node-testable streaming parser + browser WebSocket shim, read queries blocked, 1 MiB cap, toast fallback); also owns the pure `handleTerminalKeyEvent` copy/paste and CSI-u Shift+Enter policy; embedded into the served page, never committed as minified HTML.
-- `web-shell-sidebar.js` — In-place `Ctrl+b s` tmux tree sidebar (Node-testable validators, `normalizeTreePayload`, `appendClientIdToWsUrl`, `DESIGN.md` Graphite Desk expandable `sessions -> windows -> panes` UI, `textContent`-only rendering, 260px desktop rail / mobile drawer, in-place switch/new-session/new-window, paste control). See `docs/web-shell.md` and ADR-016.
+- `web-shell-sidebar.js` — In-place `Ctrl+b s` tmux tree sidebar (Node-testable validators, `normalizeTreePayload`, `appendClientIdToWsUrl`, `DESIGN.md` Graphite Desk expandable `sessions -> windows -> panes` UI, `textContent`-only rendering, 260px desktop rail / mobile drawer, Light/Dark + Focus/Fullscreen controls, in-place switch/new-session/new-window, paste control). See `docs/web-shell.md` and ADR-016.
 - `web-shell-tmux-restore.sh` — Bounded tmux-resurrect boot restore wrapper (validated timeout, once-per-server guard, process-group spinner cleanup). See ADR-015.
 - `web-shell-mobile.js` — Coarse-pointer-only mobile layer (Node-testable auto-font rules + fixed touch-key table; phone font 12px/14px via `window.term`, 44px toolbar sending ttyd INPUT frames including `^R` copy-mode search, wake lock); injected after the OSC 52 bridge, desktops untouched. See `docs/web-shell.md` (On a phone) and ADR-008.
 - `web-shell.tmux.conf` — Canonical tmux persistence config, installed as `~/.config/tmux/tmux.conf`: `tmux-resurrect` + `tmux-continuum` settings with `if-shell`-guarded plugin sourcing and the bounded `run-shell -b` restore wrapper. See ADR-015.
diff --git a/scripts/web-shell-mobile.js b/scripts/web-shell-mobile.js
index a632b0d..9f7c812 100644
--- a/scripts/web-shell-mobile.js
+++ b/scripts/web-shell-mobile.js
@@ -307,10 +307,19 @@
         var element = term && term.element;
         var host = element && element.parentElement;
         if (host) {
-          host.style.height =
-            "calc(100dvh - " +
-            TOOLBAR_HEIGHT_PX +
-            "px - env(safe-area-inset-bottom, 0px))";
+          var focusMode = !!(
+            document.body &&
+            document.body.classList &&
+            document.body.classList.contains("clws-focus-mode")
+          );
+          if (focusMode) {
+            host.style.height = "100dvh";
+          } else {
+            host.style.height =
+              "calc(100dvh - " +
+              TOOLBAR_HEIGHT_PX +
+              "px - env(safe-area-inset-bottom, 0px))";
+          }
         }
         if (term && typeof term.fit === "function") {
           term.fit();
@@ -341,7 +350,7 @@
           "position:fixed;left:0;right:0;bottom:0;z-index:2147483646;" +
           "display:flex;gap:6px;overflow-x:auto;-webkit-overflow-scrolling:touch;" +
           "padding:6px;padding-bottom:calc(6px + env(safe-area-inset-bottom, 0px));" +
-          "background:#0b0e14;border-top:1px solid #263141";
+          "background:var(--gd-surface,#141a23);border-top:1px solid var(--gd-border,#263141)";

         KEY_SEQUENCES.forEach(function (keyDef) {
           var btn = document.createElement("button");
@@ -350,8 +359,8 @@
           btn.setAttribute("aria-label", keyDef.label + " key");
           btn.style.cssText =
             "flex:0 0 auto;min-width:44px;min-height:44px;padding:0 10px;" +
-            "border-radius:8px;border:1px solid #263141;background:#1b2430;" +
-            "color:#e6ebf2;font-family:system-ui,-apple-system,sans-serif;" +
+            "border-radius:8px;border:1px solid var(--gd-border,#263141);background:var(--gd-raised,#1b2430);" +
+            "color:var(--gd-text,#e6ebf2);font-family:var(--gd-sans,\"Inter\",\"Vazirmatn\",system-ui,-apple-system,sans-serif);" +
             "font-size:14px;cursor:pointer;touch-action:manipulation";
           // Preserve terminal focus on tap so xterm does not dismiss the virtual keyboard.
           btn.addEventListener("mousedown", function (event) {
diff --git a/scripts/web-shell-proxy.py b/scripts/web-shell-proxy.py
index 2fe3386..48028b3 100644
--- a/scripts/web-shell-proxy.py
+++ b/scripts/web-shell-proxy.py
@@ -114,7 +114,11 @@ def _host_and_port(raw_host: str, default_port: int) -> tuple[str, int] | None:
     if "/" in raw_host or "?" in raw_host or "#" in raw_host:
         return None
     parsed = urllib.parse.urlsplit(f"http://{raw_host}")
-    if not parsed.hostname or parsed.username is not None or parsed.password is not None:
+    if (
+        not parsed.hostname
+        or parsed.username is not None
+        or parsed.password is not None
+    ):
         return None
     try:
         port = parsed.port if parsed.port is not None else default_port
@@ -345,13 +349,21 @@ def _http_response_bytes(
     body: bytes,
     content_type: str = "application/json; charset=utf-8",
     extra_headers: list[tuple[str, str]] | None = None,
+    cache_control: str = "no-store",
 ) -> bytes:
-    """Serialize one complete HTTP/1.1 response with ``Connection: close``."""
+    """Serialize one complete HTTP/1.1 response with ``Connection: close``.
+
+    ``cache_control`` defaults to ``no-store`` for API/auth responses.
+    Baseline security headers are always included.
+    """
     reason = HTTP_REASON_PHRASES.get(status, "Error")
     headers = [
         ("Content-Type", content_type),
         ("Content-Length", str(len(body))),
-        ("Cache-Control", "no-store"),
+        ("Cache-Control", cache_control),
+        ("X-Content-Type-Options", "nosniff"),
+        ("X-Frame-Options", "DENY"),
+        ("Referrer-Policy", "no-referrer"),
         ("Connection", "close"),
     ]
     if extra_headers:
@@ -419,16 +431,16 @@ class WebShellProxy:
         auth = headers.get("authorization", "")
         return hmac.compare_digest(auth, self.expected_auth)

-    async def _send_and_close(
-        self, writer: asyncio.StreamWriter, raw: bytes
-    ) -> None:
+    async def _send_and_close(self, writer: asyncio.StreamWriter, raw: bytes) -> None:
         """Write one complete HTTP response and flush."""
         writer.write(raw)
         await writer.drain()

     async def _read_http_head(
         self, reader: asyncio.StreamReader
-    ) -> tuple[str, str, str, list[tuple[str, str]], dict[str, str], bytes] | str | None:
+    ) -> (
+        tuple[str, str, str, list[tuple[str, str]], dict[str, str], bytes] | str | None
+    ):
         """Read HTTP request line and headers with strict 16 KiB, timeout, and smuggling guards.

         Returns ``None`` on EOF/timeout, ``"too_large"`` on >16 KiB headers,
@@ -464,7 +476,11 @@ class WebShellProxy:
         if len(parts) != 3:
             return "bad_request"
         method, target, version = parts
-        if not method or not target.startswith("/") or not version.startswith("HTTP/1."):
+        if (
+            not method
+            or not target.startswith("/")
+            or not version.startswith("HTTP/1.")
+        ):
             return "bad_request"
         raw_headers: list[tuple[str, str]] = []
         lower_headers: dict[str, str] = {}
@@ -586,7 +602,9 @@ class WebShellProxy:
         if body_status != 200 or payload is None:
             await self._send_and_close(
                 writer,
-                _json_response(body_status, {"error": HTTP_REASON_PHRASES[body_status]}),
+                _json_response(
+                    body_status, {"error": HTTP_REASON_PHRASES[body_status]}
+                ),
             )
             return

@@ -651,7 +669,8 @@ class WebShellProxy:
             )
             if rc_w != 0 or out_w.strip() != session:
                 await self._send_and_close(
-                    writer, _json_response(404, {"error": "window not found in session"})
+                    writer,
+                    _json_response(404, {"error": "window not found in session"}),
                 )
                 return

@@ -701,9 +720,7 @@ class WebShellProxy:
                 )
                 return
         if pane_id is not None:
-            rc_sel_p, _op, err_sel_p = await _tmux_exec(
-                "select-pane", "-t", pane_id
-            )
+            rc_sel_p, _op, err_sel_p = await _tmux_exec("select-pane", "-t", pane_id)
             if rc_sel_p != 0:
                 await self._send_and_close(
                     writer,
@@ -717,7 +734,8 @@ class WebShellProxy:
         )
         if rc_sw != 0:
             await self._send_and_close(
-                writer, _json_response(500, {"error": f"switch failed: {err_sw.strip()}"})
+                writer,
+                _json_response(500, {"error": f"switch failed: {err_sw.strip()}"}),
             )
             return

@@ -744,7 +762,9 @@ class WebShellProxy:
             if rc_has != 0:
                 await self._send_and_close(
                     writer,
-                    _json_response(500, {"error": f"cannot create session: {err_new.strip()}"}),
+                    _json_response(
+                        500, {"error": f"cannot create session: {err_new.strip()}"}
+                    ),
                 )
                 return

@@ -791,7 +811,9 @@ class WebShellProxy:
         if rc_nw != 0:
             await self._send_and_close(
                 writer,
-                _json_response(500, {"error": f"cannot create window: {err_nw.strip()}"}),
+                _json_response(
+                    500, {"error": f"cannot create window: {err_nw.strip()}"}
+                ),
             )
             return

@@ -851,9 +873,7 @@ class WebShellProxy:
         # Strip untrusted ?arg= and forward only a validated clws_client tag as ?arg=.
         qs = urllib.parse.parse_qs(parsed_url.query)
         raw_cid = qs.get("clws_client", [None])[0]
-        validated_cid = (
-            raw_cid if (raw_cid and CLIENT_ID_RE.match(raw_cid)) else None
-        )
+        validated_cid = raw_cid if (raw_cid and CLIENT_ID_RE.match(raw_cid)) else None
         if validated_cid:
             upstream_target = f"/ws?arg={urllib.parse.quote(validated_cid, safe='')}"
         else:
@@ -902,9 +922,7 @@ class WebShellProxy:
                 remaining = self._active_client_ids.get(validated_cid, 1) - 1
                 if remaining <= 0:
                     self._active_client_ids.pop(validated_cid, None)
-                    await _tmux_exec(
-                        "set-option", "-gu", f"@clws_tty_{validated_cid}"
-                    )
+                    await _tmux_exec("set-option", "-gu", f"@clws_tty_{validated_cid}")
                 else:
                     self._active_client_ids[validated_cid] = remaining

@@ -916,7 +934,10 @@ class WebShellProxy:
         rest: bytes,
         writer: asyncio.StreamWriter,
     ) -> None:
-        """Forward a standard HTTP/1.1 request to internal ``ttyd`` with ``Connection: close``."""
+        """Forward a standard HTTP/1.1 request to internal ``ttyd`` with ``Connection: close``.
+
+        Security headers are injected into the proxied response head (never /ws).
+        """
         if self.upstream_port is None:
             await self._send_and_close(
                 writer, _json_response(502, {"error": "upstream unavailable"})
@@ -945,6 +966,50 @@ class WebShellProxy:
                 ("\r\n".join(lines) + "\r\n\r\n").encode("iso-8859-1") + rest
             )
             await up_writer.drain()
+
+            # Read upstream response head so we can inject baseline security headers.
+            buf = bytearray()
+            head_bytes = b""
+            while b"\r\n\r\n" not in buf:
+                try:
+                    chunk = await asyncio.wait_for(
+                        up_reader.read(4096), timeout=HTTP_READ_TIMEOUT_SEC
+                    )
+                except asyncio.TimeoutError:
+                    return
+                if not chunk:
+                    if buf:
+                        writer.write(bytes(buf))
+                        await writer.drain()
+                    return
+                buf.extend(chunk)
+                if len(buf) > MAX_HEADER_BYTES and b"\r\n\r\n" not in buf:
+                    # Fallback: stream as-is if head is unexpectedly large.
+                    writer.write(bytes(buf))
+                    await writer.drain()
+                    await self._pipe_stream(up_reader, writer)
+                    return
+            split_at = buf.index(b"\r\n\r\n")
+            head_bytes = bytes(buf[:split_at])
+            remainder = bytes(buf[split_at + 4 :])
+            head_text = head_bytes.decode("iso-8859-1")
+            head_lines = head_text.split("\r\n")
+            lower = {
+                line.split(":", 1)[0].strip().lower()
+                for line in head_lines[1:]
+                if ":" in line
+            }
+            for hk, hv in (
+                ("X-Content-Type-Options", "nosniff"),
+                ("X-Frame-Options", "DENY"),
+                ("Referrer-Policy", "no-referrer"),
+            ):
+                if hk.lower() not in lower:
+                    head_lines.append(f"{hk}: {hv}")
+            writer.write(
+                ("\r\n".join(head_lines) + "\r\n\r\n").encode("iso-8859-1") + remainder
+            )
+            await writer.drain()
             await self._pipe_stream(up_reader, writer)
         finally:
             self._active_writers.discard(up_writer)
@@ -1109,9 +1174,7 @@ async def _run(args: argparse.Namespace) -> int:
         tasks = {stop_wait}
         if child_wait is not None:
             tasks.add(child_wait)
-        done, pending = await asyncio.wait(
-            tasks, return_when=asyncio.FIRST_COMPLETED
-        )
+        done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
         for task in pending:
             task.cancel()
         await asyncio.gather(*pending, return_exceptions=True)
diff --git a/scripts/web-shell-sidebar.js b/scripts/web-shell-sidebar.js
index fc1a098..31de955 100644
--- a/scripts/web-shell-sidebar.js
+++ b/scripts/web-shell-sidebar.js
@@ -222,81 +222,136 @@
     };
   }

-  /** Graphite Desk tokens mirrored verbatim from DESIGN.md. */
-  var TOKENS = {
-    bg: "#0B0E14",
-    surface: "#141A23",
-    raised: "#1B2430",
-    border: "#263141",
-    text: "#E6EBF2",
-    muted: "#8C99AB",
-    accent: "#5EEAD4",
-    accentInk: "#04211D",
-    success: "#34D399",
-    warning: "#FBBF24",
-    danger: "#F87171",
+  /** Theme/focus persistence + terminal font (Google Fonts v2 CDN). */
+  var THEME_STORAGE_KEY = "web-shell-theme";
+  var FOCUS_STORAGE_KEY = "web-shell-focus-mode";
+  var TERMINAL_FONT_FAMILY = '"JetBrains Mono", "Vazirmatn", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace';
+  var XTERM_DARK_THEME = {
+    background: "#0B0E14",
+    foreground: "#E6EBF2",
+    cursor: "#5EEAD4",
+    cursorAccent: "#04211D",
+    selectionBackground: "#263141",
+    black: "#141A23",
+    red: "#F87171",
+    green: "#34D399",
+    yellow: "#FBBF24",
+    blue: "#7DD3FC",
+    magenta: "#C084FC",
+    cyan: "#5EEAD4",
+    white: "#E6EBF2",
+    brightBlack: "#8C99AB",
+    brightRed: "#FCA5A5",
+    brightGreen: "#86EFAC",
+    brightYellow: "#FDE047",
+    brightBlue: "#93C5FD",
+    brightMagenta: "#D8B4FE",
+    brightCyan: "#7DD3FC",
+    brightWhite: "#FFFFFF",
   };
+  // DESIGN.md Light xterm.js ANSI palette (WCAG AA).
+  var XTERM_LIGHT_THEME = {
+    background: "#F6F8FB",
+    foreground: "#111827",
+    cursor: "#0F766E",
+    cursorAccent: "#FFFFFF",
+    selectionBackground: "#CBD5E1",
+    black: "#111827",
+    red: "#B91C1C",
+    green: "#047857",
+    yellow: "#B45309",
+    blue: "#0369A1",
+    magenta: "#7E22CE",
+    cyan: "#0F766E",
+    white: "#4B5563",
+    brightBlack: "#64748B",
+    brightRed: "#DC2626",
+    brightGreen: "#059669",
+    brightYellow: "#92400E",
+    brightBlue: "#0284C7",
+    brightMagenta: "#9333EA",
+    brightCyan: "#0D9488",
+    brightWhite: "#1F2937",
+  };
+
+  /** Normalize theme value to "light" or "dark" (default dark). */
+  function normalizeTheme(raw) {
+    return raw === "light" ? "light" : "dark";
+  }

   /** Static stylesheet: Graphite Desk rail, expandable tree rows, drawer, and reduced motion. */
   var SIDEBAR_CSS = [
+    ":root,html[data-bs-theme=dark]{--gd-bg:#0B0E14;--gd-surface:#141A23;--gd-raised:#1B2430;--gd-border:#263141;--gd-text:#E6EBF2;--gd-muted:#8C99AB;--gd-accent:#5EEAD4;--gd-accent-hover:#86F2E2;--gd-accent-ink:#04211D;--gd-success:#34D399;--gd-warning:#FBBF24;--gd-danger:#F87171;--gd-info:#7DD3FC;--gd-sans:\"Inter\",\"Vazirmatn\",system-ui,-apple-system,sans-serif;--gd-mono:\"JetBrains Mono\",\"Vazirmatn\",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;}",
+    "html[data-bs-theme=light]{--gd-bg:#F6F8FB;--gd-surface:#FFFFFF;--gd-raised:#EEF2F7;--gd-border:#D0D8E2;--gd-text:#111827;--gd-muted:#4B5563;--gd-accent:#0F766E;--gd-accent-hover:#115E59;--gd-accent-ink:#FFFFFF;--gd-success:#047857;--gd-warning:#B45309;--gd-danger:#B91C1C;--gd-info:#0369A1;--gd-sans:\"Inter\",\"Vazirmatn\",system-ui,-apple-system,sans-serif;--gd-mono:\"JetBrains Mono\",\"Vazirmatn\",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;}",
+    "html,body,#terminal-container{background:var(--gd-bg,#0B0E14);color:var(--gd-text,#E6EBF2);}",
+    "body.clws-focus-mode #web-shell-sidebar,body.clws-focus-mode #web-shell-sidebar-open,body.clws-focus-mode #web-shell-mobile-bar{display:none!important}",
+    "#web-shell-focus-restore-bar{position:fixed;top:8px;right:12px;z-index:2147483647;display:none;gap:8px;align-items:center;padding:6px 10px;border-radius:999px;background:var(--gd-surface,#141A23);border:1px solid var(--gd-border,#263141);box-shadow:0 8px 24px rgba(4,7,12,0.35)}",
+    "#web-shell-focus-restore-bar button{min-height:32px;padding:6px 10px;border-radius:999px;background:var(--gd-raised,#1B2430);color:var(--gd-text,#E6EBF2);border:1px solid var(--gd-border,#263141);font:600 12px/1 \"Inter\",\"Vazirmatn\",system-ui,-apple-system,sans-serif;cursor:pointer}",
+    "#web-shell-focus-restore-bar button:hover{border-color:var(--gd-accent,#5EEAD4)}",
+    "body.clws-focus-mode #web-shell-focus-restore-bar{display:inline-flex}",
+    ".clws-controls{display:flex;gap:6px;flex-wrap:wrap}",
+    ".clws-controls button{flex:1;min-width:0}",
     "#web-shell-sidebar{position:fixed;top:0;left:0;bottom:0;width:260px;box-sizing:border-box;",
     "display:flex;flex-direction:column;gap:10px;padding:12px;",
     "padding-bottom:calc(12px + env(safe-area-inset-bottom,0px));overflow-y:auto;",
-    "background:" + TOKENS.surface + ";color:" + TOKENS.text + ";",
-    "border-right:1px solid " + TOKENS.border + ";font:13px/1.4 system-ui,-apple-system,sans-serif;",
+    "background:var(--gd-surface,#141A23);color:var(--gd-text,#E6EBF2);",
+    "border-right:1px solid var(--gd-border,#263141);font:13px/1.4 var(--gd-sans,\"Inter\",\"Vazirmatn\",system-ui,-apple-system,sans-serif);",
     "z-index:2147483647;transition:transform 160ms ease,visibility 160ms ease}",
     "body.clws-collapsed #web-shell-sidebar{transform:translateX(-100%);visibility:hidden;pointer-events:none}",
     "#web-shell-sidebar-open{position:fixed;top:8px;right:12px;z-index:2147483645;",
     "display:none;align-items:center;justify-content:center;min-width:32px;min-height:32px;",
-    "padding:6px 10px;border-radius:6px;background:" + TOKENS.raised + ";color:" + TOKENS.text + ";",
-    "border:1px solid " + TOKENS.border + ";font:600 12px/1 system-ui,-apple-system,sans-serif;cursor:pointer}",
-    "#web-shell-sidebar-open:hover{border-color:" + TOKENS.accent + "}",
-    "#web-shell-sidebar-open:focus-visible{outline:2px solid " + TOKENS.accent + ";outline-offset:2px}",
+    "padding:6px 10px;border-radius:6px;background:var(--gd-raised,#1B2430);color:var(--gd-text,#E6EBF2);",
+    "border:1px solid var(--gd-border,#263141);font:600 12px/1 system-ui,-apple-system,sans-serif;cursor:pointer}",
+    "#web-shell-sidebar-open:hover{border-color:var(--gd-accent,#5EEAD4)}",
+    "#web-shell-sidebar-open:focus-visible{outline:2px solid var(--gd-accent,#5EEAD4);outline-offset:2px}",
     "body.clws-collapsed #web-shell-sidebar-open,body.clws-drawer #web-shell-sidebar-open{display:inline-flex}",
     "body.clws-drawer #web-shell-sidebar-open{min-width:44px;min-height:44px}",
     "#web-shell-sidebar .clws-head{display:flex;align-items:center;justify-content:space-between;gap:8px}",
-    "#web-shell-sidebar .clws-title{font-weight:600;font-size:14px;color:" + TOKENS.text + "}",
-    "#web-shell-sidebar button{background:" + TOKENS.raised + ";color:" + TOKENS.text + ";",
-    "border:1px solid " + TOKENS.border + ";border-radius:6px;padding:6px 8px;min-height:32px;",
+    "#web-shell-sidebar .clws-title{font-weight:600;font-size:14px;color:var(--gd-text,#E6EBF2)}",
+    "#web-shell-sidebar .clws-title-wrap{display:inline-flex;align-items:center;gap:6px;min-width:0}",
+    "#web-shell-sidebar .clws-conn-dot{display:inline-block;width:8px;height:8px;border-radius:999px;flex:0 0 auto;background:var(--gd-success,#34D399)}",
+    "#web-shell-sidebar .clws-conn-dot[data-state=disconnected]{background:var(--gd-danger,#F87171)}",
+    "#web-shell-sidebar button{background:var(--gd-raised,#1B2430);color:var(--gd-text,#E6EBF2);",
+    "border:1px solid var(--gd-border,#263141);border-radius:6px;padding:6px 8px;min-height:32px;",
     "font:inherit;cursor:pointer;text-align:left}",
-    "#web-shell-sidebar button:hover{border-color:" + TOKENS.accent + "}",
-    "#web-shell-sidebar button:focus-visible{outline:2px solid " + TOKENS.accent + ";outline-offset:2px}",
-    "#web-shell-new-session-submit{background:" + TOKENS.accent + ";color:" + TOKENS.accentInk + ";",
-    "border-color:" + TOKENS.accent + ";font-weight:600;text-align:center}",
-    "#web-shell-sidebar-status{min-height:18px;color:" + TOKENS.muted + ";font-size:12px}",
-    "#web-shell-sidebar-status.clws-error{color:" + TOKENS.danger + ";",
-    "background:rgba(248,113,113,0.1);border:1px solid " + TOKENS.danger + ";border-radius:6px;padding:6px 8px}",
+    "#web-shell-sidebar button:hover{border-color:var(--gd-accent,#5EEAD4)}",
+    "#web-shell-sidebar button:focus-visible{outline:2px solid var(--gd-accent,#5EEAD4);outline-offset:2px}",
+    "#web-shell-new-session-submit{background:var(--gd-accent,#5EEAD4);color:var(--gd-accent-ink,#04211D);",
+    "border-color:var(--gd-accent,#5EEAD4);font-weight:600;text-align:center}",
+    "#web-shell-sidebar-status{min-height:18px;color:var(--gd-muted,#8C99AB);font-size:12px}",
+    "#web-shell-sidebar-status.clws-error{color:var(--gd-danger,#F87171);",
+    "background:rgba(248,113,113,0.1);border:1px solid var(--gd-danger,#F87171);border-radius:6px;padding:6px 8px}",
     "#web-shell-sidebar-list{display:flex;flex-direction:column;gap:6px}",
     "#web-shell-sidebar-list .clws-session-group{display:flex;flex-direction:column;gap:2px}",
     "#web-shell-sidebar-list .clws-session-header{display:flex;align-items:center;gap:4px;",
-    "min-height:40px;padding:2px;border-radius:6px;background:" + TOKENS.bg + ";",
+    "min-height:40px;padding:2px;border-radius:6px;background:var(--gd-bg,#0B0E14);",
     "border-left:2px solid transparent}",
-    "#web-shell-sidebar-list .clws-session-header[data-active=true]{background:" + TOKENS.raised + ";border-left:2px solid " + TOKENS.accent + "}",
+    "#web-shell-sidebar-list .clws-session-header[data-active=true]{background:var(--gd-raised,#1B2430);border-left:2px solid var(--gd-accent,#5EEAD4)}",
     "#web-shell-sidebar-list .clws-chevron{min-width:28px;min-height:32px;padding:0;text-align:center;",
-    "background:transparent;border-color:transparent;color:" + TOKENS.muted + "}",
+    "background:transparent;border-color:transparent;color:var(--gd-muted,#8C99AB)}",
     "#web-shell-sidebar-list .clws-session-btn{flex:1;min-width:0;display:flex;align-items:center;gap:6px;",
     "background:transparent;border-color:transparent;padding:4px 6px;min-height:36px}",
     "#web-shell-sidebar-list .clws-session-name{font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}",
-    "#web-shell-sidebar-list .clws-badge{color:" + TOKENS.muted + ";font:11px/1 ui-monospace,SFMono-Regular,Menlo,monospace;",
-    "background:" + TOKENS.raised + ";border:1px solid " + TOKENS.border + ";border-radius:4px;padding:2px 4px}",
+    "#web-shell-sidebar-list .clws-badge{color:var(--gd-muted,#8C99AB);font:11px/1 var(--gd-mono,\"JetBrains Mono\",\"Vazirmatn\",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace);",
+    "background:var(--gd-raised,#1B2430);border:1px solid var(--gd-border,#263141);border-radius:4px;padding:2px 4px}",
     "#web-shell-sidebar-list .clws-add-win{min-width:30px;min-height:32px;padding:0;text-align:center}",
     "#web-shell-sidebar-list .clws-windows{display:flex;flex-direction:column;gap:2px;padding-left:14px}",
     "#web-shell-sidebar-list .clws-window-btn,#web-shell-sidebar-list .clws-pane-btn{",
     "display:flex;align-items:center;justify-content:space-between;gap:6px;width:100%;box-sizing:border-box;",
-    "min-height:32px;padding:4px 8px;border-radius:6px;background:" + TOKENS.bg + ";",
-    "border:1px solid transparent;border-left:2px solid transparent;color:" + TOKENS.text + "}",
-    "#web-shell-sidebar-list .clws-window-btn:hover,#web-shell-sidebar-list .clws-pane-btn:hover{background:" + TOKENS.raised + "}",
-    "#web-shell-sidebar-list [aria-current=page]{background:" + TOKENS.raised + ";border-left:2px solid " + TOKENS.accent + "}",
-    "#web-shell-sidebar-list .clws-pane-btn{padding-left:20px;font-size:12px;color:" + TOKENS.muted + "}",
-    "#web-shell-sidebar-list .clws-pane-btn[aria-current=page]{color:" + TOKENS.text + "}",
-    "#web-shell-sidebar-list .clws-meta{color:" + TOKENS.muted + ";font:11px/1 ui-monospace,SFMono-Regular,Menlo,monospace}",
-    "#web-shell-sidebar-list .clws-mode{color:" + TOKENS.warning + ";background:rgba(251,191,36,0.1);",
-    "border:1px solid " + TOKENS.warning + ";border-radius:4px;padding:1px 4px;font:11px/1.2 ui-monospace,SFMono-Regular,Menlo,monospace}",
-    "#web-shell-sidebar-list .clws-healthy{color:" + TOKENS.success + "}",
+    "min-height:32px;padding:4px 8px;border-radius:6px;background:var(--gd-bg,#0B0E14);",
+    "border:1px solid transparent;border-left:2px solid transparent;color:var(--gd-text,#E6EBF2)}",
+    "#web-shell-sidebar-list .clws-window-btn:hover,#web-shell-sidebar-list .clws-pane-btn:hover{background:var(--gd-raised,#1B2430)}",
+    "#web-shell-sidebar-list [aria-current=page]{background:var(--gd-raised,#1B2430);border-left:2px solid var(--gd-accent,#5EEAD4)}",
+    "#web-shell-sidebar-list .clws-pane-btn{padding-left:20px;font-size:12px;color:var(--gd-muted,#8C99AB)}",
+    "#web-shell-sidebar-list .clws-pane-btn[aria-current=page]{color:var(--gd-text,#E6EBF2)}",
+    "#web-shell-sidebar-list .clws-meta{color:var(--gd-muted,#8C99AB);font:11px/1 var(--gd-mono,\"JetBrains Mono\",\"Vazirmatn\",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace)}",
+    "#web-shell-sidebar-list .clws-mode{color:var(--gd-warning,#FBBF24);background:rgba(251,191,36,0.1);",
+    "border:1px solid var(--gd-warning,#FBBF24);border-radius:4px;padding:1px 4px;font:11px/1.2 var(--gd-mono,\"JetBrains Mono\",\"Vazirmatn\",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace)}",
+    "#web-shell-sidebar-list .clws-healthy{color:var(--gd-success,#34D399)}",
     "#web-shell-sidebar form{display:flex;gap:6px}",
-    "#web-shell-sidebar input{flex:1;min-width:0;background:" + TOKENS.bg + ";color:" + TOKENS.text + ";",
-    "border:1px solid " + TOKENS.border + ";border-radius:6px;padding:8px;font:inherit}",
-    "#web-shell-sidebar input[aria-invalid=true]{border-color:" + TOKENS.danger + "}",
+    "#web-shell-sidebar input{flex:1;min-width:0;background:var(--gd-bg,#0B0E14);color:var(--gd-text,#E6EBF2);",
+    "border:1px solid var(--gd-border,#263141);border-radius:6px;padding:8px;font:inherit}",
+    "#web-shell-sidebar input[aria-invalid=true]{border-color:var(--gd-danger,#F87171)}",
     "#web-shell-sidebar-backdrop{position:fixed;inset:0;background:rgba(4,7,12,0.72);",
     "z-index:2147483646;display:none}",
     "body.clws-drawer #web-shell-sidebar{width:min(85vw,300px);transform:translateX(-100%);visibility:hidden;pointer-events:none}",
@@ -381,12 +436,115 @@
     var isDrawer = false;
     var desktopCollapsed = safeGetStorage(storage, STORAGE_KEY) === "1";
     var setTimeoutFn = scope.setTimeout || (win && win.setTimeout) || (typeof setTimeout === "function" ? setTimeout : null);
+    var currentTheme = "dark";
+    var focusMode = false;

     var rootEl = null;
     var listEl = null;
     var statusEl = null;
     var inputEl = null;
     var backdropEl = null;
+    var themeToggleBtn = null;
+    var focusToggleBtn = null;
+    var focusRestoreBar = null;
+    var exitFocusBtn = null;
+    var focusFullscreenBtn = null;
+    var termEl = null;
+
+    function getTerm() {
+      if (termEl) return termEl;
+      var t = win && win.term;
+      if (t) {
+        if (!t.options) t.options = {};
+        termEl = t;
+        return t;
+      }
+      return null;
+    }
+
+    function fitTerm() {
+      var t = getTerm();
+      if (t && typeof t.fit === "function") {
+        try { t.fit(); } catch (_err) {}
+      }
+    }
+
+    function applyTheme(theme, opts) {
+      currentTheme = normalizeTheme(theme);
+      var htmlEl = doc && doc.documentElement;
+      if (htmlEl && htmlEl.setAttribute) htmlEl.setAttribute("data-bs-theme", currentTheme);
+      var meta = doc && typeof doc.querySelector === "function" ? doc.querySelector('meta[name="theme-color"]') : null;
+      if (meta && meta.setAttribute) meta.setAttribute("content", currentTheme === "light" ? "#F6F8FB" : "#0B0E14");
+      if (themeToggleBtn) themeToggleBtn.textContent = currentTheme === "light" ? "Dark" : "Light";
+      if (!opts || opts.persist !== false) safeSetStorage(storage, THEME_STORAGE_KEY, currentTheme);
+      var t = getTerm();
+      if (t && t.options) {
+        try { t.options.theme = currentTheme === "light" ? XTERM_LIGHT_THEME : XTERM_DARK_THEME; } catch (_err) {}
+      }
+    }
+
+    function applyFocusMode(enabled, opts) {
+      focusMode = !!enabled;
+      if (doc && doc.body && doc.body.classList) {
+        if (focusMode) doc.body.classList.add("clws-focus-mode");
+        else doc.body.classList.remove("clws-focus-mode");
+      }
+      if (focusRestoreBar) focusRestoreBar.hidden = !focusMode;
+      if (focusToggleBtn) {
+        focusToggleBtn.textContent = focusMode ? "Exit focus" : "Focus";
+        focusToggleBtn.setAttribute("aria-pressed", focusMode ? "true" : "false");
+      }
+      if (!opts || opts.persist !== false) safeSetStorage(storage, FOCUS_STORAGE_KEY, focusMode ? "1" : "0");
+      applyLayout(!(opts && opts.skipFocus));
+    }
+
+    function toggleFullscreenMode() {
+      if (!doc) return;
+      var d = doc;
+      var el = d.documentElement || d.body;
+      var isFs = !!(d.fullscreenElement || d.webkitFullscreenElement);
+      if (isFs) {
+        var exit = d.exitFullscreen || d.webkitExitFullscreen;
+        if (exit) { try { exit.call(d); } catch (_err) {} }
+        return;
+      }
+      var req = el && (el.requestFullscreen || el.webkitRequestFullscreen);
+      if (req) {
+        try {
+          var p = req.call(el);
+          if (p && typeof p.then === "function") {
+            p.then(function () { applyFocusMode(true); }).catch(function () { applyFocusMode(true); });
+          } else {
+            applyFocusMode(true);
+          }
+          return;
+        } catch (_err) {
+          applyFocusMode(true);
+          return;
+        }
+      }
+      applyFocusMode(true);
+    }
+
+    function exitFocusAndFullscreen() {
+      if (doc) {
+        var d = doc;
+        var isFs = !!(d.fullscreenElement || d.webkitFullscreenElement);
+        if (isFs) {
+          var exit = d.exitFullscreen || d.webkitExitFullscreen;
+          if (exit) { try { exit.call(d); } catch (_err) {} }
+        }
+      }
+      applyFocusMode(false);
+    }
+
+    function handleFullscreenChange() {
+      if (focusFullscreenBtn && doc) {
+        var isFs = !!(doc.fullscreenElement || doc.webkitFullscreenElement);
+        focusFullscreenBtn.textContent = isFs ? "Exit FS" : "Fullscreen";
+      }
+      fitTerm();
+    }

     function detectDrawerMode() {
       if (win && typeof win.matchMedia === "function") {
@@ -425,19 +583,19 @@
         var hidden = isDrawer
           ? !(rootEl.classList && rootEl.classList.contains("clws-open"))
           : desktopCollapsed;
-        rootEl.setAttribute("aria-hidden", hidden ? "true" : "false");
+        rootEl.setAttribute("aria-hidden", (hidden || focusMode) ? "true" : "false");
       }
       var container = doc.getElementById("terminal-container");
       if (container && container.style) {
-        var shiftDesktop = !isDrawer && !desktopCollapsed;
+        var shiftDesktop = !focusMode && !isDrawer && !desktopCollapsed;
         container.style.marginLeft = shiftDesktop ? "260px" : "0px";
         container.style.width = shiftDesktop ? "calc(100% - 260px)" : "100%";
+        container.style.height = focusMode ? "100dvh" : "";
       }
-      if (win && win.term && typeof win.term.fit === "function") {
-        win.term.fit();
-      }
-      if (refocus && win && win.term && typeof win.term.focus === "function") {
-        win.term.focus();
+      fitTerm();
+      var t = getTerm();
+      if (refocus && t && typeof t.focus === "function") {
+        try { t.focus(); } catch (_err) {}
       }
     }

@@ -598,6 +756,12 @@
         listEl.removeChild(listEl.firstChild);
       }
       var hasError = wsDisconnected || !!apiError;
+      var connDotEl = doc && doc.getElementById ? doc.getElementById("web-shell-conn-dot") : null;
+      if (connDotEl) {
+        if (!connDotEl.dataset) connDotEl.dataset = {};
+        connDotEl.dataset.state = wsDisconnected ? "disconnected" : "connected";
+        connDotEl.title = wsDisconnected ? "Disconnected" : "Connected";
+      }
       if (statusEl.classList) {
         if (hasError) {
           statusEl.classList.add("clws-error");
@@ -885,16 +1049,65 @@

       var head = doc.createElement("div");
       head.className = "clws-head";
+      var titleWrap = doc.createElement("span");
+      titleWrap.className = "clws-title-wrap";
       var title = doc.createElement("span");
       title.className = "clws-title";
       title.textContent = "Sessions";
+      var connDot = doc.createElement("span");
+      connDot.id = "web-shell-conn-dot";
+      connDot.className = "clws-conn-dot";
+      connDot.setAttribute("aria-hidden", "true");
+      if (!connDot.dataset) connDot.dataset = {};
+      connDot.dataset.state = "connected";
+      titleWrap.appendChild(title);
+      titleWrap.appendChild(connDot);
       var collapseBtn = doc.createElement("button");
       collapseBtn.id = "web-shell-sidebar-collapse";
       collapseBtn.type = "button";
       collapseBtn.textContent = "Collapse";
-      head.appendChild(title);
+      collapseBtn.title = "Collapse sidebar";
+      head.appendChild(titleWrap);
       head.appendChild(collapseBtn);

+      // Compact controls: Focus / Fullscreen / Theme toggle (DESIGN.md unified shell chrome).
+      var controls = doc.createElement("div");
+      controls.className = "clws-controls";
+      focusToggleBtn = doc.createElement("button");
+      focusToggleBtn.id = "web-shell-focus-mode";
+      focusToggleBtn.type = "button";
+      focusToggleBtn.textContent = "Focus";
+      focusToggleBtn.setAttribute("aria-pressed", "false");
+      focusToggleBtn.title = "Focus mode (Alt+Shift+F)";
+      var fullscreenBtn = doc.createElement("button");
+      fullscreenBtn.id = "web-shell-fullscreen-toggle";
+      fullscreenBtn.type = "button";
+      fullscreenBtn.textContent = "Fullscreen";
+      fullscreenBtn.title = "Toggle fullscreen";
+      themeToggleBtn = doc.createElement("button");
+      themeToggleBtn.id = "web-shell-theme-toggle";
+      themeToggleBtn.type = "button";
+      themeToggleBtn.textContent = "Light";
+      themeToggleBtn.title = "Switch color theme (Alt+Shift+L)";
+      controls.appendChild(focusToggleBtn);
+      controls.appendChild(fullscreenBtn);
+      controls.appendChild(themeToggleBtn);
+
+      // Floating restore bar (always reachable in focus/fullscreen).
+      focusRestoreBar = doc.createElement("div");
+      focusRestoreBar.id = "web-shell-focus-restore-bar";
+      focusRestoreBar.hidden = true;
+      exitFocusBtn = doc.createElement("button");
+      exitFocusBtn.id = "web-shell-exit-focus";
+      exitFocusBtn.type = "button";
+      exitFocusBtn.textContent = "Show controls";
+      focusFullscreenBtn = doc.createElement("button");
+      focusFullscreenBtn.id = "web-shell-focus-fullscreen";
+      focusFullscreenBtn.type = "button";
+      focusFullscreenBtn.textContent = "Fullscreen";
+      focusRestoreBar.appendChild(exitFocusBtn);
+      focusRestoreBar.appendChild(focusFullscreenBtn);
+
       var openBtn = doc.createElement("button");
       openBtn.id = "web-shell-sidebar-open";
       openBtn.type = "button";
@@ -932,6 +1145,7 @@
       backdropEl.id = "web-shell-sidebar-backdrop";

       rootEl.appendChild(head);
+      rootEl.appendChild(controls);
       rootEl.appendChild(statusEl);
       rootEl.appendChild(listEl);
       rootEl.appendChild(form);
@@ -939,6 +1153,7 @@
       doc.body.appendChild(openBtn);
       doc.body.appendChild(rootEl);
       doc.body.appendChild(backdropEl);
+      doc.body.appendChild(focusRestoreBar);

       collapseBtn.addEventListener("click", function () {
         if (isDrawer) {
@@ -955,11 +1170,45 @@
         }
       });
       backdropEl.addEventListener("click", closeDrawer);
+      themeToggleBtn.addEventListener("click", function () {
+        applyTheme(currentTheme === "light" ? "dark" : "light");
+      });
+      focusToggleBtn.addEventListener("click", function () {
+        applyFocusMode(!focusMode);
+      });
+      fullscreenBtn.addEventListener("click", function () {
+        toggleFullscreenMode();
+      });
+      exitFocusBtn.addEventListener("click", function () {
+        exitFocusAndFullscreen();
+      });
+      focusFullscreenBtn.addEventListener("click", function () {
+        toggleFullscreenMode();
+      });
       doc.addEventListener("keydown", function (ev) {
-        if (ev && ev.key === "Escape") {
-          closeDrawer();
+        if (!ev) return;
+        var key = String(ev.key || "").toLowerCase();
+        if (ev.altKey && ev.shiftKey && !ev.ctrlKey && !ev.metaKey && key === "f") {
+          if (ev.preventDefault) ev.preventDefault();
+          applyFocusMode(!focusMode);
+          return;
+        }
+        if (ev.altKey && ev.shiftKey && !ev.ctrlKey && !ev.metaKey && key === "l") {
+          if (ev.preventDefault) ev.preventDefault();
+          applyTheme(currentTheme === "light" ? "dark" : "light");
+          return;
+        }
+        // Escape closes ONLY an open mobile drawer; never exit Focus Mode (TUI safety).
+        if (ev.key === "Escape") {
+          if (isDrawer && rootEl && rootEl.classList && rootEl.classList.contains("clws-open")) {
+            closeDrawer();
+          }
         }
       });
+      if (doc && typeof doc.addEventListener === "function") {
+        doc.addEventListener("fullscreenchange", handleFullscreenChange);
+        doc.addEventListener("webkitfullscreenchange", handleFullscreenChange);
+      }
       doc.addEventListener("visibilitychange", function () {
         if (doc.visibilityState === "visible") {
           refreshTree();
@@ -1006,6 +1255,15 @@
         }
       });

+      // Apply persisted theme/focus before first layout.
+      var preferredTheme = normalizeTheme(safeGetStorage(storage, THEME_STORAGE_KEY));
+      // Default to system preference when no stored theme exists.
+      if (!safeGetStorage(storage, THEME_STORAGE_KEY) && win && typeof win.matchMedia === "function") {
+        try { preferredTheme = win.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark"; } catch (_err) {}
+      }
+      applyTheme(preferredTheme, { persist: false });
+      var savedFocus = safeGetStorage(storage, FOCUS_STORAGE_KEY) === "1";
+      applyFocusMode(savedFocus, { persist: false, skipFocus: true });
       applyLayout(false);
       render();
       refreshTree();
@@ -1022,10 +1280,24 @@
     var layoutAppliedForTerm = false;
     var termPolls = 0;
     function waitForTerm() {
-      if (win && win.term && !layoutAppliedForTerm) {
+      var t = getTerm();
+      if (t && !layoutAppliedForTerm) {
         layoutAppliedForTerm = true;
         mountDom();
+        // Apply theme/font once term is ready (live update without reload).
+        applyTheme(currentTheme, { persist: false });
+        try { t.options.fontFamily = TERMINAL_FONT_FAMILY; } catch (_err) {}
         applyLayout(false);
+        // Re-apply font after Google Fonts finish loading so xterm measures glyphs correctly.
+        if (doc && doc.fonts && doc.fonts.ready && typeof doc.fonts.ready.then === "function") {
+          doc.fonts.ready.then(function () {
+            var t2 = getTerm();
+            if (t2 && t2.options) {
+              try { t2.options.fontFamily = TERMINAL_FONT_FAMILY; } catch (_err2) {}
+            }
+            fitTerm();
+          });
+        }
         return;
       }
       if (termPolls++ < 50 && typeof setTimeoutFn === "function") {
@@ -1063,6 +1335,12 @@
       get clientId() {
         return clientId;
       },
+      get focusMode() {
+        return focusMode;
+      },
+      get theme() {
+        return currentTheme;
+      },
       applyTree: applyTree,
       refreshTree: refreshTree,
       render: render,
@@ -1070,6 +1348,10 @@
       toggleCollapse: toggleCollapse,
       openDrawer: openDrawer,
       closeDrawer: closeDrawer,
+      applyTheme: applyTheme,
+      applyFocusMode: applyFocusMode,
+      toggleFullscreenMode: toggleFullscreenMode,
+      exitFocusAndFullscreen: exitFocusAndFullscreen,
       setFailed: function (value) {
         wsDisconnected = !!value;
         render();
@@ -1092,6 +1374,10 @@
       normalizeTreePayload: normalizeTreePayload,
       appendClientIdToWsUrl: appendClientIdToWsUrl,
       installSidebarLayer: installSidebarLayer,
+      XTERM_DARK_THEME: XTERM_DARK_THEME,
+      XTERM_LIGHT_THEME: XTERM_LIGHT_THEME,
+      TERMINAL_FONT_FAMILY: TERMINAL_FONT_FAMILY,
+      normalizeTheme: normalizeTheme,
     };
   } else {
     installSidebarLayer();
diff --git a/scripts/web-shell.sh b/scripts/web-shell.sh
index 47893f2..bd9c073 100755
--- a/scripts/web-shell.sh
+++ b/scripts/web-shell.sh
@@ -240,6 +240,10 @@ if [[ "${1:-}" == "--tmux-attach" ]]; then
 		echo "error: --tmux-attach accepts at most <default_session> <target_session|client_tag> (got $# arguments)" >&2
 		exit 2
 	fi
+	# Ensure UTF-8 locale before the first tmux invocation so even a cold tmux server boots in UTF-8.
+	if [[ ! "${LANG:-}" =~ [Uu][Tt][Ff]-?8 ]]; then
+		export LANG="C.UTF-8"
+	fi
 	DEFAULT_SESSION="${2:-web}"
 	ARG3="${3:-}"
 	CLIENT_TAG=""
@@ -267,7 +271,7 @@ if [[ "${1:-}" == "--tmux-attach" ]]; then
 		validate_int_range "WEB_SHELL_LOG_KEEP" "$LOG_KEEP" 1 100
 	fi

-	if ! CREATE_ERR="$(tmux new-session -d -s "$SESSION" 2>&1)"; then
+	if ! CREATE_ERR="$(tmux -u new-session -d -s "$SESSION" 2>&1)"; then
 		# A simultaneous client may have created exact session `=${SESSION}` first;
 		# exact matching keeps `web` from being satisfied by `web-mobile`.
 		if ! tmux has-session -t "=${SESSION}"; then
@@ -275,6 +279,8 @@ if [[ "${1:-}" == "--tmux-attach" ]]; then
 			exit 1
 		fi
 	fi
+	# Propagate UTF-8 locale to the server so newly opened windows/panes inherit it.
+	tmux set-environment -g LANG "$LANG"
 	tmux set-option -g allow-passthrough on
 	tmux set-option -t "=${SESSION}:" allow-passthrough on
 	tmux set-option -g set-clipboard on
@@ -317,7 +323,7 @@ if [[ "${1:-}" == "--tmux-attach" ]]; then
 		SINK_CMD="bash '${ESCAPED_SCRIPT}' --log-sink '${LOG_DIR}' '${SESSION}' '${LOG_MAX_BYTES}' '${LOG_KEEP}'"
 		tmux if-shell -F -t "=${SESSION}:" '#{==:#{pane_pipe},0}' "pipe-pane -t \"=${SESSION}:\" \"${SINK_CMD}\""
 	fi
-	exec tmux new-session -A -s "$SESSION"
+	exec tmux -u new-session -A -s "$SESSION"
 fi

 PORT="${WEB_SHELL_PORT:-7681}"
@@ -540,6 +546,12 @@ osc52_src = osc52_path.read_text(encoding="utf-8")
 mobile_src = mobile_path.read_text(encoding="utf-8")
 sidebar_src = sidebar_path.read_text(encoding="utf-8") if sidebar_enabled == "1" else ""
 pwa_head = _build_pwa_head()
+# Google Fonts v2 CDN (display=swap) for both sidebar and non-sidebar modes.
+fonts_head = (
+    '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
+    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
+    '<link id="web-shell-fonts" rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&family=Vazirmatn:wght@400;500;600;700&display=swap">'
+)

 injected_scripts = [
     ("web-shell-osc52.js", osc52_src),
@@ -552,9 +564,11 @@ for injected_name, injected_src in injected_scripts:
         raise SystemExit(f"error: {injected_name} must not contain a literal closing script tag")
 if re.search(r"</?script", pwa_head, re.IGNORECASE):
     raise SystemExit("error: generated PWA head must not contain script tags")
+if fonts_head and re.search(r"</?script", fonts_head, re.IGNORECASE):
+    raise SystemExit("error: generated fonts head must not contain script tags")

 cache_key = hashlib.sha256(
-    f"{ttyd_version}\n{pwa_head}\n{osc52_src}\n{sidebar_enabled}\n{sidebar_src}\n{mobile_src}".encode("utf-8")
+    f"{ttyd_version}\n{pwa_head}\n{fonts_head}\n{osc52_src}\n{sidebar_enabled}\n{sidebar_src}\n{mobile_src}".encode("utf-8")
 ).hexdigest()[:16]
 cache_dir.mkdir(parents=True, exist_ok=True)
 index_path = cache_dir / f"index-{cache_key}.html"
@@ -624,7 +638,8 @@ finally:

 inject_block = (
     f"{pwa_head}\n"
-    f'<script id="web-shell-osc52">\n{osc52_src}\n</script>\n'
+    + (f"{fonts_head}\n" if fonts_head else "")
+    + f'<script id="web-shell-osc52">\n{osc52_src}\n</script>\n'
     + (
         f'<script id="web-shell-sidebar">\n{sidebar_src}\n</script>\n'
         if sidebar_enabled == "1"
@@ -681,6 +696,7 @@ TTYD_ARGS+=(
 	-t "rendererType=${RENDERER}"
 	-t "cursorBlink=false"
 	-t "theme=${THEME_JSON}"
+	-t "fontFamily=\"JetBrains Mono\", \"Vazirmatn\", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
 )

 # Binary-gated A2/A3 options: never advertise a ttyd transfer/image handler that the host lacks.
diff --git a/tests/test_brain_viewer.py b/tests/test_brain_viewer.py
index 05f2763..f8bcf54 100644
--- a/tests/test_brain_viewer.py
+++ b/tests/test_brain_viewer.py
@@ -42,7 +42,9 @@ def _fast_viewer_pbkdf2(monkeypatch):

 def test_viewer_production_pbkdf2_iterations_pinned_at_600k():
     """Guard against accidental weakening of production PBKDF2 iterations in auth.py."""
-    spec = importlib.util.spec_from_file_location("_auth_prod_check", VIEWER_DIR / "auth.py")
+    spec = importlib.util.spec_from_file_location(
+        "_auth_prod_check", VIEWER_DIR / "auth.py"
+    )
     assert spec and spec.loader
     fresh_auth = importlib.util.module_from_spec(spec)
     spec.loader.exec_module(fresh_auth)
@@ -138,12 +140,16 @@ class _FakeAcpConn:
     async def initialize(self, **_kwargs):
         return s.InitializeResponse(
             protocol_version=1,
-            agent_info=s.Implementation(name="fake-agy", title="Fake Agy", version="1.0.0"),
+            agent_info=s.Implementation(
+                name="fake-agy", title="Fake Agy", version="1.0.0"
+            ),
         )

     async def new_session(self, cwd: str, mcp_servers: list):
         assert mcp_servers == []
-        return SimpleNamespace(session_id="acp-sess-1", config_options=self.config_options)
+        return SimpleNamespace(
+            session_id="acp-sess-1", config_options=self.config_options
+        )

     async def load_session(self, cwd: str, mcp_servers: list, session_id: str):
         assert mcp_servers == []
@@ -152,24 +158,34 @@ class _FakeAcpConn:
                 session_id,
                 s.AgentThoughtChunk(
                     session_update="agent_thought_chunk",
-                    content=s.TextContentBlock(type="text", text="Old replayed thought"),
+                    content=s.TextContentBlock(
+                        type="text", text="Old replayed thought"
+                    ),
                 ),
             )
             await self.client.session_update(
                 session_id,
                 s.AgentMessageChunk(
                     session_update="agent_message_chunk",
-                    content=s.TextContentBlock(type="text", text="Old replayed message"),
+                    content=s.TextContentBlock(
+                        type="text", text="Old replayed message"
+                    ),
                 ),
             )
-        return SimpleNamespace(session_id=session_id, config_options=self.config_options)
+        return SimpleNamespace(
+            session_id=session_id, config_options=self.config_options
+        )

     async def prompt(self, prompt: list, session_id: str):
         self.prompts.append((session_id, prompt))
         if self.raise_on_prompt is not None:
             raise self.raise_on_prompt
         idx = len(self.prompts) - 1
-        forced_stop = self.stop_reason_sequence[idx] if idx < len(self.stop_reason_sequence) else "end_turn"
+        forced_stop = (
+            self.stop_reason_sequence[idx]
+            if idx < len(self.stop_reason_sequence)
+            else "end_turn"
+        )
         is_prep = any(
             getattr(b, "type", None) == "text"
             and "Store the attached paste batch" in (getattr(b, "text", "") or "")
@@ -180,7 +196,9 @@ class _FakeAcpConn:
                 session_id,
                 s.AgentThoughtChunk(
                     session_update="agent_thought_chunk",
-                    content=s.TextContentBlock(type="text", text="Prep thought should be suppressed"),
+                    content=s.TextContentBlock(
+                        type="text", text="Prep thought should be suppressed"
+                    ),
                 ),
             )
             await self.client.session_update(
@@ -204,7 +222,7 @@ class _FakeAcpConn:
                 session_update="agent_message_chunk",
                 content=s.TextContentBlock(
                     type="text",
-                    text="```mermaid\nflowchart LR\nA-->B\n```\n\n```xml\n<hands_implementation_task id=\"1\"/>\n```",
+                    text='```mermaid\nflowchart LR\nA-->B\n```\n\n```xml\n<hands_implementation_task id="1"/>\n```',
                 ),
             ),
         )
@@ -218,7 +236,9 @@ class _FakeAcpConn:
             await self.gate.wait()
         return s.PromptResponse(
             stop_reason=forced_stop,
-            usage=s.Usage(input_tokens=100, output_tokens=50, thought_tokens=20, total_tokens=170),
+            usage=s.Usage(
+                input_tokens=100, output_tokens=50, thought_tokens=20, total_tokens=170
+            ),
         )

     async def set_config_option(self, config_id: str, session_id: str, value: str):
@@ -295,23 +315,38 @@ def test_happy_async_202_sse_lifecycle_and_config_switch(tmp_path):
         app, _users, fake_conns, _procs, _mods = _make_test_app(tmp_path)
         transport = httpx.ASGITransport(app=app)
         async with app.router.lifespan_context(app):
-            async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8110") as client:
-                login = await client.post("/api/login", json={"username": "admin", "password": "secret-pass"})
+            async with httpx.AsyncClient(
+                transport=transport, base_url="http://127.0.0.1:8110"
+            ) as client:
+                login = await client.post(
+                    "/api/login", json={"username": "admin", "password": "secret-pass"}
+                )
                 assert login.status_code == 200

                 harnesses = await client.get("/api/harnesses")
                 assert harnesses.status_code == 200
-                assert [h["id"] for h in harnesses.json()["harnesses"]] == ["agy", "opencode", "grok", "gemini"]
-
-                s1 = await client.post("/api/sessions", json={"harness": "agy", "title": "Tab 1"})
-                s2 = await client.post("/api/sessions", json={"harness": "opencode", "title": "Tab 2"})
+                assert [h["id"] for h in harnesses.json()["harnesses"]] == [
+                    "agy",
+                    "opencode",
+                    "grok",
+                    "gemini",
+                ]
+
+                s1 = await client.post(
+                    "/api/sessions", json={"harness": "agy", "title": "Tab 1"}
+                )
+                s2 = await client.post(
+                    "/api/sessions", json={"harness": "opencode", "title": "Tab 2"}
+                )
                 assert s1.status_code == 201
                 assert s2.status_code == 201
                 sid1 = s1.json()["session"]["session_id"]

                 q = app.state.hub.subscribe(sid1)
                 try:
-                    turn = await client.post(f"/api/sessions/{sid1}/prompt", json={"text": "Hello Brain"})
+                    turn = await client.post(
+                        f"/api/sessions/{sid1}/prompt", json={"text": "Hello Brain"}
+                    )
                     assert turn.status_code == 202
                     assert turn.json()["accepted"] is True

@@ -321,11 +356,20 @@ def test_happy_async_202_sse_lifecycle_and_config_switch(tmp_path):
                         events.append((ev_name, ev_data))
                         if ev_name == "done":
                             break
-                    assert [e[0] for e in events] == ["status", "thought", "chunk", "meta", "meta", "done"]
+                    assert [e[0] for e in events] == [
+                        "status",
+                        "thought",
+                        "chunk",
+                        "meta",
+                        "meta",
+                        "done",
+                    ]
                     done_payload = events[-1][1]
                     assert done_payload["message"]["role"] == "assistant"
                     assert "flowchart LR" in done_payload["message"]["content"]
-                    assert "Checking constraints..." in done_payload["message"]["thoughts"]
+                    assert (
+                        "Checking constraints..." in done_payload["message"]["thoughts"]
+                    )
                 finally:
                     app.state.hub.unsubscribe(q)

@@ -339,7 +383,9 @@ def test_happy_async_202_sse_lifecycle_and_config_switch(tmp_path):
                     json={"config_id": "model", "value": "claude-sonnet-4"},
                 )
                 assert cfg.status_code == 200
-                assert fake_conns[0].config_calls == [("acp-sess-1", "model", "claude-sonnet-4")]
+                assert fake_conns[0].config_calls == [
+                    ("acp-sess-1", "model", "claude-sonnet-4")
+                ]

                 cancel = await client.post(f"/api/sessions/{sid1}/cancel")
                 assert cancel.status_code == 200
@@ -356,17 +402,25 @@ def test_happy_async_202_sse_lifecycle_and_config_switch(tmp_path):

 def test_boundary_paste_utf8_thresholds_and_session_load_replay_suppression(tmp_path):
     async def _run():
-        app, _users, fake_conns, _procs, _mods = _make_test_app(tmp_path, replay_on_load=True)
+        app, _users, fake_conns, _procs, _mods = _make_test_app(
+            tmp_path, replay_on_load=True
+        )
         transport = httpx.ASGITransport(app=app)
         async with app.router.lifespan_context(app):
-            async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8110") as client:
-                await client.post("/api/login", json={"username": "admin", "password": "secret-pass"})
+            async with httpx.AsyncClient(
+                transport=transport, base_url="http://127.0.0.1:8110"
+            ) as client:
+                await client.post(
+                    "/api/login", json={"username": "admin", "password": "secret-pass"}
+                )
                 s1 = await client.post("/api/sessions", json={"harness": "agy"})
                 sid1 = s1.json()["session"]["session_id"]

                 # 4095 bytes stays inline.
                 q = app.state.hub.subscribe(sid1)
-                r1 = await client.post(f"/api/sessions/{sid1}/prompt", json={"text": "a" * 4095})
+                r1 = await client.post(
+                    f"/api/sessions/{sid1}/prompt", json={"text": "a" * 4095}
+                )
                 assert r1.status_code == 202
                 assert r1.json()["user_message"]["pastes"] == []
                 while (await asyncio.wait_for(q.get(), timeout=2.0))[0] != "done":
@@ -376,7 +430,9 @@ def test_boundary_paste_utf8_thresholds_and_session_load_replay_suppression(tmp_
                 multibyte = "\u0633" * 2048  # 2048 chars == 4096 UTF-8 bytes
                 assert len(multibyte) < 4096
                 assert len(multibyte.encode("utf-8")) == 4096
-                r2 = await client.post(f"/api/sessions/{sid1}/prompt", json={"text": multibyte})
+                r2 = await client.post(
+                    f"/api/sessions/{sid1}/prompt", json={"text": multibyte}
+                )
                 assert r2.status_code == 202
                 assert r2.json()["user_message"]["pastes"][0]["name"] == "Pasted file"
                 assert r2.json()["user_message"]["pastes"][0]["bytes"] == 4096
@@ -392,7 +448,9 @@ def test_boundary_paste_utf8_thresholds_and_session_load_replay_suppression(tmp_
                 )

                 # Empty/whitespace prompt returns 400.
-                empty = await client.post(f"/api/sessions/{sid1}/prompt", json={"text": "   \n  "})
+                empty = await client.post(
+                    f"/api/sessions/{sid1}/prompt", json={"text": "   \n  "}
+                )
                 assert empty.status_code == 400

                 # session/load replay suppresses historical chunks on SSE.
@@ -415,16 +473,24 @@ def test_negative_validation_fail_closed_envs_turn_error_and_sse_revocation(tmp_
         )
         transport = httpx.ASGITransport(app=app)
         async with app.router.lifespan_context(app):
-            async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8110") as client:
+            async with httpx.AsyncClient(
+                transport=transport, base_url="http://127.0.0.1:8110"
+            ) as client:
                 assert (await client.get("/api/sessions")).status_code == 401
                 for bad_json in ("[]", '"hello"', "null", "{bad"):
                     resp = await client.post(
-                        "/api/login", content=bad_json, headers={"Content-Type": "application/json"}
+                        "/api/login",
+                        content=bad_json,
+                        headers={"Content-Type": "application/json"},
                     )
                     assert resp.status_code == 400

-                await client.post("/api/login", json={"username": "admin", "password": "secret-pass"})
-                bad_harness = await client.post("/api/sessions", json={"harness": "unknown"})
+                await client.post(
+                    "/api/login", json={"username": "admin", "password": "secret-pass"}
+                )
+                bad_harness = await client.post(
+                    "/api/sessions", json={"harness": "unknown"}
+                )
                 assert bad_harness.status_code == 400

                 for path in (
@@ -437,7 +503,9 @@ def test_negative_validation_fail_closed_envs_turn_error_and_sse_revocation(tmp_
                         assert (await client.get(path)).status_code == 404
                         assert (await client.delete(path)).status_code == 404
                     else:
-                        assert (await client.post(path, json={"text": "x"})).status_code == 404
+                        assert (
+                            await client.post(path, json={"text": "x"})
+                        ).status_code == 404

                 s1 = await client.post("/api/sessions", json={"harness": "agy"})
                 sid1 = s1.json()["session"]["session_id"]
@@ -469,7 +537,10 @@ def test_negative_validation_fail_closed_envs_turn_error_and_sse_revocation(tmp_
                 try:
                     r = await client.post(
                         f"/api/sessions/{sid1}/prompt",
-                        json={"text": "hi", "pastes": [{"id": "p1", "text": "hello", "bytes": 999999}]},
+                        json={
+                            "text": "hi",
+                            "pastes": [{"id": "p1", "text": "hello", "bytes": 999999}],
+                        },
                     )
                     assert r.status_code == 202
                     assert r.json()["user_message"]["pastes"][0]["bytes"] == 5
@@ -486,7 +557,11 @@ def test_negative_validation_fail_closed_envs_turn_error_and_sse_revocation(tmp_
         # Fail-closed env builders when zero-tool profile/settings are missing.
         bridge_mod = mods["acp_bridge"]
         gemini_spec = next(h for h in bridge_mod.DEFAULT_HARNESSES if h.id == "gemini")
-        assert "-e" in gemini_spec.args and "none" in gemini_spec.args and "--acp" in gemini_spec.args
+        assert (
+            "-e" in gemini_spec.args
+            and "none" in gemini_spec.args
+            and "--acp" in gemini_spec.args
+        )
         empty_root = tmp_path / "empty_repo"
         empty_root.mkdir()
         fake_home = tmp_path / "empty_home"
@@ -508,7 +583,12 @@ def test_negative_validation_fail_closed_envs_turn_error_and_sse_revocation(tmp_
         # Disabling user revokes active SSE stream.
         app2, users2, _c, _p, _m = _make_test_app(tmp_path / "sse_revoke")
         with TestClient(app2, base_url="http://127.0.0.1:8110") as tc:
-            assert tc.post("/api/login", json={"username": "admin", "password": "secret-pass"}).status_code == 200
+            assert (
+                tc.post(
+                    "/api/login", json={"username": "admin", "password": "secret-pass"}
+                ).status_code
+                == 200
+            )
             data = json.loads(users2.read_text(encoding="utf-8"))
             data["users"][0]["enabled"] = False
             users2.write_text(json.dumps(data), encoding="utf-8")
@@ -518,7 +598,9 @@ def test_negative_validation_fail_closed_envs_turn_error_and_sse_revocation(tmp_
     asyncio.run(_run())


-def test_concurrency_in_flight_409_single_spawn_dead_recovery_and_cancel_on_delete(tmp_path):
+def test_concurrency_in_flight_409_single_spawn_dead_recovery_and_cancel_on_delete(
+    tmp_path,
+):
     async def _run():
         gate = asyncio.Event()
         entered = asyncio.Event()
@@ -527,8 +609,12 @@ def test_concurrency_in_flight_409_single_spawn_dead_recovery_and_cancel_on_dele
         )
         transport = httpx.ASGITransport(app=app)
         async with app.router.lifespan_context(app):
-            async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8110") as client:
-                await client.post("/api/login", json={"username": "admin", "password": "secret-pass"})
+            async with httpx.AsyncClient(
+                transport=transport, base_url="http://127.0.0.1:8110"
+            ) as client:
+                await client.post(
+                    "/api/login", json={"username": "admin", "password": "secret-pass"}
+                )

                 # Two concurrent open_session calls for the same id spawn only one subprocess.
                 await asyncio.gather(
@@ -540,7 +626,9 @@ def test_concurrency_in_flight_409_single_spawn_dead_recovery_and_cancel_on_dele
                 s1 = await client.post("/api/sessions", json={"harness": "agy"})
                 sid1 = s1.json()["session"]["session_id"]

-                r1 = await client.post(f"/api/sessions/{sid1}/prompt", json={"text": "Long turn"})
+                r1 = await client.post(
+                    f"/api/sessions/{sid1}/prompt", json={"text": "Long turn"}
+                )
                 assert r1.status_code == 202
                 await asyncio.wait_for(entered.wait(), timeout=2.0)

@@ -551,7 +639,9 @@ def test_concurrency_in_flight_409_single_spawn_dead_recovery_and_cancel_on_dele
                 assert "flowchart LR" in snap.json()["pending"]["reply"]
                 assert "Checking constraints..." in snap.json()["pending"]["thoughts"]

-                conflict = await client.post(f"/api/sessions/{sid1}/prompt", json={"text": "Overlap"})
+                conflict = await client.post(
+                    f"/api/sessions/{sid1}/prompt", json={"text": "Overlap"}
+                )
                 assert conflict.status_code == 409

                 # Deleting session while turn is blocked cancels cleanly without IntegrityError.
@@ -566,7 +656,9 @@ def test_concurrency_in_flight_409_single_spawn_dead_recovery_and_cancel_on_dele
                 fake_procs[-1].returncode = 1
                 q2 = app.state.hub.subscribe(sid2)
                 try:
-                    r2 = await client.post(f"/api/sessions/{sid2}/prompt", json={"text": "Recover"})
+                    r2 = await client.post(
+                        f"/api/sessions/{sid2}/prompt", json={"text": "Recover"}
+                    )
                     assert r2.status_code == 202
                     while (await asyncio.wait_for(q2.get(), timeout=2.0))[0] != "done":
                         pass
@@ -580,7 +672,9 @@ def test_concurrency_in_flight_409_single_spawn_dead_recovery_and_cancel_on_dele
 def test_acp_client_denies_all_permissions_and_filesystem_calls():
     mods = _load_viewer_modules()
     events = []
-    client = mods["acp_bridge"].BrainAcpClient(lambda name, data: events.append((name, data)))
+    client = mods["acp_bridge"].BrainAcpClient(
+        lambda name, data: events.append((name, data))
+    )

     async def _run():
         perm = await client.request_permission([], "s1", SimpleNamespace())
@@ -611,7 +705,7 @@ def test_large_paste_utf8_chunking_and_multi_resource_dispatch(tmp_path):
         assert all(len(c.encode("utf-8")) <= limit for c in ml_chunks)

         # 2. Single-line >130 KB multi-byte UTF-8 string (zero newlines) splits on valid UTF-8 boundaries.
-        single_line = ("\u0633\u0644\u0627\u0645\U0001f680" * 12000)
+        single_line = "\u0633\u0644\u0627\u0645\U0001f680" * 12000
         assert len(single_line.encode("utf-8")) > 130_000
         sl_chunks = bridge_mod._chunk_utf8_text(single_line, limit)
         assert len(sl_chunks) >= 3
@@ -622,8 +716,12 @@ def test_large_paste_utf8_chunking_and_multi_resource_dispatch(tmp_path):
         #    and single paste://<id> for <=64 KiB.
         transport = httpx.ASGITransport(app=app)
         async with app.router.lifespan_context(app):
-            async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8110") as client:
-                await client.post("/api/login", json={"username": "admin", "password": "secret-pass"})
+            async with httpx.AsyncClient(
+                transport=transport, base_url="http://127.0.0.1:8110"
+            ) as client:
+                await client.post(
+                    "/api/login", json={"username": "admin", "password": "secret-pass"}
+                )
                 s1 = await client.post("/api/sessions", json={"harness": "agy"})
                 sid1 = s1.json()["session"]["session_id"]

@@ -631,7 +729,10 @@ def test_large_paste_utf8_chunking_and_multi_resource_dispatch(tmp_path):
                 try:
                     r_big = await client.post(
                         f"/api/sessions/{sid1}/prompt",
-                        json={"text": "Check tail", "pastes": [{"id": "big1", "text": multiline}]},
+                        json={
+                            "text": "Check tail",
+                            "pastes": [{"id": "big1", "text": multiline}],
+                        },
                     )
                     assert r_big.status_code == 202
                     while (await asyncio.wait_for(q.get(), timeout=2.0))[0] != "done":
@@ -639,7 +740,10 @@ def test_large_paste_utf8_chunking_and_multi_resource_dispatch(tmp_path):

                     r_small = await client.post(
                         f"/api/sessions/{sid1}/prompt",
-                        json={"text": "Check small", "pastes": [{"id": "sm1", "text": "small-body"}]},
+                        json={
+                            "text": "Check small",
+                            "pastes": [{"id": "sm1", "text": "small-body"}],
+                        },
                     )
                     assert r_small.status_code == 202
                     while (await asyncio.wait_for(q.get(), timeout=2.0))[0] != "done":
@@ -655,12 +759,17 @@ def test_large_paste_utf8_chunking_and_multi_resource_dispatch(tmp_path):
             if getattr(b, "type", None) == "resource"
         ]
         assert len(big_res) == len(ml_chunks)
-        assert [r.uri for r in big_res] == [f"paste://big1#part{i}of{len(ml_chunks)}" for i in range(1, len(ml_chunks) + 1)]
+        assert [r.uri for r in big_res] == [
+            f"paste://big1#part{i}of{len(ml_chunks)}"
+            for i in range(1, len(ml_chunks) + 1)
+        ]
         assert "".join(r.text for r in big_res) == multiline
         assert "TAIL_SENTINEL_160KB_OK" in big_res[-1].text

         _, small_blocks = fake_conns[0].prompts[2]
-        small_res = [b.resource for b in small_blocks if getattr(b, "type", None) == "resource"]
+        small_res = [
+            b.resource for b in small_blocks if getattr(b, "type", None) == "resource"
+        ]
         assert len(small_res) == 1
         assert small_res[0].uri == "paste://sm1"
         assert small_res[0].text == "small-body"
@@ -668,7 +777,9 @@ def test_large_paste_utf8_chunking_and_multi_resource_dispatch(tmp_path):
     asyncio.run(_run())


-def test_strategy_c_multi_turn_ingestion_suppresses_ack_and_preserves_300kb_payload(tmp_path):
+def test_strategy_c_multi_turn_ingestion_suppresses_ack_and_preserves_300kb_payload(
+    tmp_path,
+):
     async def _run():
         app, _users, fake_conns, _procs, mods = _make_test_app(tmp_path)
         limit_turn = mods["acp_bridge"].MAX_SINGLE_TURN_PASTE_BYTES
@@ -677,8 +788,12 @@ def test_strategy_c_multi_turn_ingestion_suppresses_ack_and_preserves_300kb_payl

         transport = httpx.ASGITransport(app=app)
         async with app.router.lifespan_context(app):
-            async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8110") as client:
-                await client.post("/api/login", json={"username": "admin", "password": "secret-pass"})
+            async with httpx.AsyncClient(
+                transport=transport, base_url="http://127.0.0.1:8110"
+            ) as client:
+                await client.post(
+                    "/api/login", json={"username": "admin", "password": "secret-pass"}
+                )
                 s1 = await client.post("/api/sessions", json={"harness": "agy"})
                 sid1 = s1.json()["session"]["session_id"]

@@ -687,7 +802,10 @@ def test_strategy_c_multi_turn_ingestion_suppresses_ack_and_preserves_300kb_payl
                 try:
                     resp = await client.post(
                         f"/api/sessions/{sid1}/prompt",
-                        json={"text": "Analyze 300KB file", "pastes": [{"id": "big300", "text": payload}]},
+                        json={
+                            "text": "Analyze 300KB file",
+                            "pastes": [{"id": "big300", "text": payload}],
+                        },
                     )
                     assert resp.status_code == 202
                     while True:
@@ -702,7 +820,9 @@ def test_strategy_c_multi_turn_ingestion_suppresses_ack_and_preserves_300kb_payl
         assert len(fake_conns[0].prompts) == 3
         reconstructed = []
         for _acp_sid, blocks in fake_conns[0].prompts:
-            res_blocks = [b.resource for b in blocks if getattr(b, "type", None) == "resource"]
+            res_blocks = [
+                b.resource for b in blocks if getattr(b, "type", None) == "resource"
+            ]
             batch_bytes = sum(len(r.text.encode("utf-8")) for r in res_blocks)
             assert batch_bytes <= limit_turn
             reconstructed.extend(r.text for r in res_blocks)
@@ -713,7 +833,9 @@ def test_strategy_c_multi_turn_ingestion_suppresses_ack_and_preserves_300kb_payl
         assert any("batch 1/3" in m for m in status_msgs)
         assert any("batch 2/3" in m for m in status_msgs)
         assert not any(d.get("text") == "ACK" for n, d in events if n == "chunk")
-        assert not any("Prep thought" in d.get("text", "") for n, d in events if n == "thought")
+        assert not any(
+            "Prep thought" in d.get("text", "") for n, d in events if n == "thought"
+        )
         done_msg = events[-1][1]["message"]
         assert "ACK" not in done_msg["content"]
         assert "Prep thought" not in done_msg["thoughts"]
@@ -731,15 +853,22 @@ def test_strategy_c_cancel_mid_ingestion_aborts_cleanly(tmp_path):
         payload = ("row_0123456789abcdef_\n" * 14000) + "TAIL_SENTINEL_300KB_OK\n"
         transport = httpx.ASGITransport(app=app)
         async with app.router.lifespan_context(app):
-            async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8110") as client:
-                await client.post("/api/login", json={"username": "admin", "password": "secret-pass"})
+            async with httpx.AsyncClient(
+                transport=transport, base_url="http://127.0.0.1:8110"
+            ) as client:
+                await client.post(
+                    "/api/login", json={"username": "admin", "password": "secret-pass"}
+                )
                 s1 = await client.post("/api/sessions", json={"harness": "agy"})
                 sid1 = s1.json()["session"]["session_id"]
                 q = app.state.hub.subscribe(sid1)
                 try:
                     await client.post(
                         f"/api/sessions/{sid1}/prompt",
-                        json={"text": "Analyze", "pastes": [{"id": "c1", "text": payload}]},
+                        json={
+                            "text": "Analyze",
+                            "pastes": [{"id": "c1", "text": payload}],
+                        },
                     )
                     while True:
                         ev_name, ev_data = await asyncio.wait_for(q.get(), timeout=2.0)
@@ -758,13 +887,20 @@ def test_sse_stream_emits_retry_2000_hint(tmp_path):
         app, _users, _c, _p, _m = _make_test_app(tmp_path)
         transport = httpx.ASGITransport(app=app)
         async with app.router.lifespan_context(app):
-            async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8110") as client:
-                login = await client.post("/api/login", json={"username": "admin", "password": "secret-pass"})
+            async with httpx.AsyncClient(
+                transport=transport, base_url="http://127.0.0.1:8110"
+            ) as client:
+                login = await client.post(
+                    "/api/login", json={"username": "admin", "password": "secret-pass"}
+                )
                 assert login.status_code == 200
                 cookie = login.cookies["bv_session"]

             from starlette.requests import Request
-            route = next(r for r in app.routes if getattr(r, "path", None) == "/api/events")
+
+            route = next(
+                r for r in app.routes if getattr(r, "path", None) == "/api/events"
+            )
             scope = {
                 "type": "http",
                 "method": "GET",
@@ -791,7 +927,9 @@ def test_ui_uses_cdn_mermaid_sse_done_turn_error_and_optgroup():
     index_html = (STATIC / "index.html").read_text(encoding="utf-8")
     viewer_css = (STATIC / "viewer.css").read_text(encoding="utf-8")
     viewer_js = (STATIC / "viewer.js").read_text(encoding="utf-8")
-    assert "https://cdn.jsdelivr.net/npm/mermaid@12.4.1/dist/mermaid.min.js" in index_html
+    assert (
+        "https://cdn.jsdelivr.net/npm/mermaid@12.4.1/dist/mermaid.min.js" in index_html
+    )
     assert not (STATIC / "mermaid.min.js").exists()
     assert "mermaid.initialize" in viewer_js
     assert "mermaid.render" in viewer_js
@@ -813,43 +951,68 @@ def test_ui_uses_cdn_mermaid_sse_done_turn_error_and_optgroup():
     assert "btn-record-voice" in index_html and "btn-record-voice" in viewer_js
     assert "voice-tray" in index_html and "voice-tray" in viewer_js
     assert "btn-focus-mode" in index_html and "btn-focus-mode" in viewer_js
-    assert "btn-fullscreen-toggle" in index_html and "btn-fullscreen-toggle" in viewer_js
+    assert (
+        "btn-fullscreen-toggle" in index_html and "btn-fullscreen-toggle" in viewer_js
+    )
     assert "focus-restore-bar" in index_html and "focus-restore-bar" in viewer_js
     assert "btn-exit-focus" in index_html and "btn-exit-focus" in viewer_js
     assert "session-more-btn" in viewer_js
-    assert "selection-comment-popover" in index_html and "selection-comment-popover" in viewer_js
-    assert "btn-selection-comment" in index_html and "btn-selection-comment" in viewer_js
+    assert (
+        "selection-comment-popover" in index_html
+        and "selection-comment-popover" in viewer_js
+    )
+    assert (
+        "btn-selection-comment" in index_html and "btn-selection-comment" in viewer_js
+    )
     assert "review-comments-tray" in index_html and "review-comments-tray" in viewer_js
     assert "review-comments-list" in index_html and "review-comments-list" in viewer_js
-    assert "btn-clear-review-comments" in index_html and "btn-clear-review-comments" in viewer_js
-    assert "?v=12" in index_html
-    assert 'rel="preconnect" href="https://fonts.googleapis.com"' in index_html
-    assert 'rel="preconnect" href="https://fonts.gstatic.com" crossorigin' in index_html
+    assert (
+        "btn-clear-review-comments" in index_html
+        and "btn-clear-review-comments" in viewer_js
+    )
+    # CDN-first: Google Fonts v2 + jsDelivr Bootstrap 5.3.3 (SRI); no vendored frontend assets.
     assert "https://fonts.googleapis.com/css2?" in index_html
     assert "family=Inter:wght@400;500;600;700" in index_html
-    assert "family=JetBrains+Mono:wght@400;500;600" in index_html
+    assert "family=JetBrains+Mono:wght@400;500;600;700" in index_html
     assert "family=Vazirmatn:wght@400;500;600;700" in index_html
     assert "display=swap" in index_html
-    assert "/composer/theme.css?v=12" in index_html
-    assert "/static/viewer.css?v=12" in index_html
-    assert "/static/viewer.js?v=12" in index_html
+    assert (
+        "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css"
+        in index_html
+    )
+    assert 'integrity="sha384-' in index_html
+    assert 'crossorigin="anonymous"' in index_html
+    assert "vendor/bootstrap.min.css" not in index_html
+    assert "?v=13" in index_html
+    assert "/composer/theme.css?v=13" in index_html
+    assert "/static/viewer.css?v=13" in index_html
+    assert "/static/viewer.js?v=13" in index_html
     assert "width: 196px" in viewer_css
+    assert "width: 260px" in viewer_css
     assert "padding-top: 4.25rem" in viewer_css
     assert "Copy XML" in viewer_js

     node = shutil.which("node")
     assert node, "node required"
-    res = subprocess.run([node, "--check", str(STATIC / "viewer.js")], capture_output=True, text=True)
+    res = subprocess.run(
+        [node, "--check", str(STATIC / "viewer.js")], capture_output=True, text=True
+    )
     assert res.returncode == 0, res.stderr


-def test_persisted_config_reapplied_openui_pref_first_turn_only_and_meta_telemetry(tmp_path):
+def test_persisted_config_reapplied_openui_pref_first_turn_only_and_meta_telemetry(
+    tmp_path,
+):
     async def _run():
         app, _users, fake_conns, _procs, _mods = _make_test_app(tmp_path)
         transport = httpx.ASGITransport(app=app)
         async with app.router.lifespan_context(app):
-            async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8110") as client:
-                await client.post("/api/login", json={"username": "admin", "password": "secret-pass"})
+            async with httpx.AsyncClient(
+                transport=transport, base_url="http://127.0.0.1:8110"
+            ) as client:
+                await client.post(
+                    "/api/login", json={"username": "admin", "password": "secret-pass"}
+                )
                 s1 = await client.post("/api/sessions", json={"harness": "agy"})
                 assert s1.status_code == 201
                 sid1 = s1.json()["session"]["session_id"]
@@ -864,11 +1027,16 @@ def test_persisted_config_reapplied_openui_pref_first_turn_only_and_meta_telemet
                     json={"config_id": "variant", "value": "low"},
                 )
                 assert c1.status_code == 200 and c2.status_code == 200
-                assert c2.json()["session"]["selected_config"] == {"model": "claude-sonnet-4", "variant": "low"}
+                assert c2.json()["session"]["selected_config"] == {
+                    "model": "claude-sonnet-4",
+                    "variant": "low",
+                }

                 q = app.state.hub.subscribe(sid1)
                 try:
-                    await client.post(f"/api/sessions/{sid1}/prompt", json={"text": "First turn"})
+                    await client.post(
+                        f"/api/sessions/{sid1}/prompt", json={"text": "First turn"}
+                    )
                     seen_meta = False
                     while True:
                         ev_name, _ev_data = await asyncio.wait_for(q.get(), timeout=2.0)
@@ -878,35 +1046,57 @@ def test_persisted_config_reapplied_openui_pref_first_turn_only_and_meta_telemet
                             break
                     assert seen_meta is True

-                    await client.post(f"/api/sessions/{sid1}/prompt", json={"text": "Second turn"})
+                    await client.post(
+                        f"/api/sessions/{sid1}/prompt", json={"text": "Second turn"}
+                    )
                     while (await asyncio.wait_for(q.get(), timeout=2.0))[0] != "done":
                         pass
                 finally:
                     app.state.hub.unsubscribe(q)

-                turn1_texts = [b.text for b in fake_conns[0].prompts[0][1] if getattr(b, "type", None) == "text"]
-                turn2_texts = [b.text for b in fake_conns[0].prompts[1][1] if getattr(b, "type", None) == "text"]
+                turn1_texts = [
+                    b.text
+                    for b in fake_conns[0].prompts[0][1]
+                    if getattr(b, "type", None) == "text"
+                ]
+                turn2_texts = [
+                    b.text
+                    for b in fake_conns[0].prompts[1][1]
+                    if getattr(b, "type", None) == "text"
+                ]
                 assert any("root = Stack" in t for t in turn1_texts)
                 assert not any("Explicit Manager Request" in t for t in turn2_texts)
-                assert any("Brain ACP Chat: Manager explicitly requests OpenUI Lang" in t for t in turn2_texts)
+                assert any(
+                    "Brain ACP Chat: Manager explicitly requests OpenUI Lang" in t
+                    for t in turn2_texts
+                )

                 await app.state.acp_bridge.close_session(sid1)
                 q2 = app.state.hub.subscribe(sid1)
                 try:
-                    await client.post(f"/api/sessions/{sid1}/prompt", json={"text": "After restart"})
+                    await client.post(
+                        f"/api/sessions/{sid1}/prompt", json={"text": "After restart"}
+                    )
                     while (await asyncio.wait_for(q2.get(), timeout=2.0))[0] != "done":
                         pass
                 finally:
                     app.state.hub.unsubscribe(q2)

-                assert ("acp-sess-1", "model", "claude-sonnet-4") in fake_conns[1].config_calls
+                assert ("acp-sess-1", "model", "claude-sonnet-4") in fake_conns[
+                    1
+                ].config_calls
                 assert ("acp-sess-1", "variant", "low") in fake_conns[1].config_calls

                 state = await client.get(f"/api/sessions/{sid1}")
                 meta = state.json()["session"]["meta"]
                 assert meta["usage"]["used"] == 12000
                 assert meta["usage"]["size"] == 100000
-                assert meta["last_usage"].get("totalTokens", meta["last_usage"].get("total_tokens")) == 170
+                assert (
+                    meta["last_usage"].get(
+                        "totalTokens", meta["last_usage"].get("total_tokens")
+                    )
+                    == 170
+                )

     asyncio.run(_run())

@@ -941,7 +1131,11 @@ def test_sqlite_store_migrates_legacy_chat_sessions_idempotently(tmp_path):
         assert sess["meta"] == {}
         assert sess["pinned"] is False
         assert sess["archived"] is False
-        updated = store.update_chat_session("s1", selected_config={"model": "m1"}, meta={"usage": {"used": 5, "size": 10}})
+        updated = store.update_chat_session(
+            "s1",
+            selected_config={"model": "m1"},
+            meta={"usage": {"used": 5, "size": 10}},
+        )
         assert updated["selected_config"] == {"model": "m1"}
         assert updated["meta"] == {"usage": {"used": 5, "size": 10}}
     finally:
@@ -1094,7 +1288,9 @@ def test_node_viewer_js_thought_throttling_incremental_poll_and_theme_toggle():
       assert.strictEqual(docTheme, "dark");
     })().catch(err => { console.error(err); process.exit(1); });
     """
-    res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
+    res = subprocess.run(
+        [node, "-e", script], cwd=str(ROOT), capture_output=True, text=True
+    )
     assert res.returncode == 0, res.stderr + res.stdout


@@ -1102,7 +1298,9 @@ def test_stale_brain_viewer_references_cleaned():
     aliases = (ROOT / "scripts" / "shell-aliases.sh").read_text(encoding="utf-8")
     assert "prompts/brain.md" in aliases
     assert "prompts/brain-viewer.md" not in aliases
-    grok_cfg = (ROOT / "harnesses" / "cognitive-lead-grok" / "config.toml.template").read_text(encoding="utf-8")
+    grok_cfg = (
+        ROOT / "harnesses" / "cognitive-lead-grok" / "config.toml.template"
+    ).read_text(encoding="utf-8")
     assert "brain-viewer" not in grok_cfg


@@ -1137,14 +1335,18 @@ def test_acp_slash_commands_and_openui_bypass(tmp_path):
             self._on_update = on_update

         async def initialize(self, **_kw):
-            return SimpleNamespace(agent_info=SimpleNamespace(name="agy", version="1.0"))
+            return SimpleNamespace(
+                agent_info=SimpleNamespace(name="agy", version="1.0")
+            )

         async def new_session(self, **_kw):
             await self._on_update(
                 "acp-s1",
                 s.AvailableCommandsUpdate(
                     session_update="available_commands_update",
-                    available_commands=[s.AvailableCommand(name="usage", description="Quota")],
+                    available_commands=[
+                        s.AvailableCommand(name="usage", description="Quota")
+                    ],
                 ),
             )
             return SimpleNamespace(session_id="acp-s1", config_options=[], modes=None)
@@ -1172,7 +1374,9 @@ def test_acp_slash_commands_and_openui_bypass(tmp_path):
         )
         acp_sid, _cfg = await mgr.open_session("local-1", "agy")
         assert acp_sid == "acp-s1"
-        assert mgr.get_available_commands("local-1") == [{"name": "usage", "description": "Quota", "input_hint": ""}]
+        assert mgr.get_available_commands("local-1") == [
+            {"name": "usage", "description": "Quota", "input_hint": ""}
+        ]

         # Turn 1: full OpenUI preference prepended.
         await mgr.send_prompt("local-1", "agy", acp_sid, "Plan task X")
@@ -1196,7 +1400,9 @@ def test_acp_slash_commands_and_openui_bypass(tmp_path):

         # Boundary M5b: paste-only turn still receives ACP_CHAT_OPENUI_PREFERENCE.
         acp_sid3, _ = await mgr.open_session("local-3", "agy")
-        await mgr.send_prompt("local-3", "agy", acp_sid3, "", pastes=[{"id": "p1", "text": "hello"}])
+        await mgr.send_prompt(
+            "local-3", "agy", acp_sid3, "", pastes=[{"id": "p1", "text": "hello"}]
+        )
         assert ACP_CHAT_OPENUI_PREFERENCE in recorded_prompts[5][0]
         await mgr.shutdown()

@@ -1215,7 +1421,9 @@ def test_grok_brain_env_fail_closed_and_available(tmp_path, monkeypatch):
     grok_agent = fake_home / ".grok" / "agents" / "cognitive-brain.md"
     grok_agent.parent.mkdir(parents=True, exist_ok=True)
     grok_agent.write_text(
-        (ROOT / "harnesses" / "cognitive-lead-grok" / "agents" / "cognitive-brain.md").read_text(encoding="utf-8"),
+        (
+            ROOT / "harnesses" / "cognitive-lead-grok" / "agents" / "cognitive-brain.md"
+        ).read_text(encoding="utf-8"),
         encoding="utf-8",
     )

@@ -1252,7 +1460,14 @@ def test_store_and_patch_session_pin_archive_rename(tmp_path, monkeypatch):
             return "acp-1", []

         async def send_prompt(self, *_a, **_kw):
-            return {"acp_session_id": "acp-1", "reply": "ok", "thoughts": "", "stop_reason": "end_turn", "config_options": [], "meta": {}}
+            return {
+                "acp_session_id": "acp-1",
+                "reply": "ok",
+                "thoughts": "",
+                "stop_reason": "end_turn",
+                "config_options": [],
+                "meta": {},
+            }

         async def close_session(self, _sid):
             return None
@@ -1262,13 +1477,28 @@ def test_store_and_patch_session_pin_archive_rename(tmp_path, monkeypatch):

     app = create_app(db_path=db_file, users_path=users_file, bridge=_FakeBridge())
     with TestClient(app) as client:
-        assert client.post("/api/login", json={"username": "admin", "password": "secret-pass"}).status_code == 200
-        s1 = client.post("/api/sessions", json={"harness": "agy"}).json()["session"]["session_id"]
-        s2 = client.post("/api/sessions", json={"harness": "agy"}).json()["session"]["session_id"]
+        assert (
+            client.post(
+                "/api/login", json={"username": "admin", "password": "secret-pass"}
+            ).status_code
+            == 200
+        )
+        s1 = client.post("/api/sessions", json={"harness": "agy"}).json()["session"][
+            "session_id"
+        ]
+        s2 = client.post("/api/sessions", json={"harness": "agy"}).json()["session"][
+            "session_id"
+        ]

         # Pin s1 -> s1 sorts before newer s2 and updated_at stays unchanged.
-        before_updated = next(s["updated_at"] for s in client.get("/api/sessions").json()["sessions"] if s["session_id"] == s1)
-        patch_ok = client.patch(f"/api/sessions/{s1}", json={"pinned": True, "title": "Pinned Chat"})
+        before_updated = next(
+            s["updated_at"]
+            for s in client.get("/api/sessions").json()["sessions"]
+            if s["session_id"] == s1
+        )
+        patch_ok = client.patch(
+            f"/api/sessions/{s1}", json={"pinned": True, "title": "Pinned Chat"}
+        )
         assert patch_ok.status_code == 200
         assert patch_ok.json()["session"]["pinned"] is True
         assert patch_ok.json()["session"]["title"] == "Pinned Chat"
@@ -1283,24 +1513,43 @@ def test_store_and_patch_session_pin_archive_rename(tmp_path, monkeypatch):
         assert arch.json()["session"]["updated_at"] == before_updated

         # Negative cases: empty/too-long title, bad types, empty body -> 400; unknown -> 404.
-        assert client.patch(f"/api/sessions/{s1}", json={"title": "   "}).status_code == 400
-        assert client.patch(f"/api/sessions/{s1}", json={"title": "x" * 121}).status_code == 400
-        assert client.patch(f"/api/sessions/{s1}", json={"pinned": "true"}).status_code == 400
-        assert client.patch(f"/api/sessions/{s1}", json={"archived": 1}).status_code == 400
+        assert (
+            client.patch(f"/api/sessions/{s1}", json={"title": "   "}).status_code
+            == 400
+        )
+        assert (
+            client.patch(f"/api/sessions/{s1}", json={"title": "x" * 121}).status_code
+            == 400
+        )
+        assert (
+            client.patch(f"/api/sessions/{s1}", json={"pinned": "true"}).status_code
+            == 400
+        )
+        assert (
+            client.patch(f"/api/sessions/{s1}", json={"archived": 1}).status_code == 400
+        )
         assert client.patch(f"/api/sessions/{s1}", json={}).status_code == 400
-        assert client.patch("/api/sessions/missing-id", json={"pinned": True}).status_code == 404
+        assert (
+            client.patch("/api/sessions/missing-id", json={"pinned": True}).status_code
+            == 404
+        )

         # Unauthenticated PATCH returns 401 without triggering lifespan teardown.
         saved_cookie = client.cookies.get("bv_session")
         client.cookies.delete("bv_session")
         try:
-            assert client.patch(f"/api/sessions/{s1}", json={"pinned": True}).status_code == 401
+            assert (
+                client.patch(f"/api/sessions/{s1}", json={"pinned": True}).status_code
+                == 401
+            )
         finally:
             if saved_cookie is not None:
                 client.cookies.set("bv_session", saved_cookie)

         # Slash command must not overwrite default "agy chat" title.
-        resp = client.post(f"/api/sessions/{s2}/prompt", json={"text": "/usage", "pastes": []})
+        resp = client.post(
+            f"/api/sessions/{s2}/prompt", json={"text": "/usage", "pastes": []}
+        )
         assert resp.status_code == 202
         assert resp.json()["session"]["title"] == "agy chat"

@@ -1320,7 +1569,11 @@ def test_sse_stream_replays_cached_commands_on_connect(tmp_path):
             return None

         def get_available_commands(self, sid):
-            return [{"name": "usage", "description": "Quota", "input_hint": ""}] if sid == "s-cmd" else []
+            return (
+                [{"name": "usage", "description": "Quota", "input_hint": ""}]
+                if sid == "s-cmd"
+                else []
+            )

         def get_session_meta(self, _sid):
             return {}
@@ -1335,14 +1588,20 @@ def test_sse_stream_replays_cached_commands_on_connect(tmp_path):
         app = create_app(db_path=db_file, users_path=users_file, bridge=_FakeBridge())
         transport = httpx.ASGITransport(app=app)
         async with app.router.lifespan_context(app):
-            async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8110") as client:
-                login = await client.post("/api/login", json={"username": "admin", "password": "secret-pass"})
+            async with httpx.AsyncClient(
+                transport=transport, base_url="http://127.0.0.1:8110"
+            ) as client:
+                login = await client.post(
+                    "/api/login", json={"username": "admin", "password": "secret-pass"}
+                )
                 assert login.status_code == 200
                 cookie = login.cookies["bv_session"]

             from starlette.requests import Request

-            route = next(r for r in app.routes if getattr(r, "path", None) == "/api/events")
+            route = next(
+                r for r in app.routes if getattr(r, "path", None) == "/api/events"
+            )
             scope = {
                 "type": "http",
                 "method": "GET",
@@ -1634,7 +1893,9 @@ def test_segmenter_generic_code_fences_and_viewer_js_final_pass():
       assert.strictEqual(elements["btn-slash-cmds"].hidden, true, "logout hides slash button");
     })().catch(err => { console.error(err); process.exit(1); });
     """
-    res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
+    res = subprocess.run(
+        [node, "-e", script], cwd=str(ROOT), capture_output=True, text=True
+    )
     assert res.returncode == 0, res.stderr + res.stdout


@@ -1683,21 +1944,107 @@ def test_acp_media_attachments_capabilities_dispatch_and_validation(tmp_path):
     async def _run():
         transport = httpx.ASGITransport(app=app)
         async with app.router.lifespan_context(app):
-            async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8110") as client:
-                assert (await client.post("/api/login", json={"username": "admin", "password": "secret-pass"})).status_code == 200
+            async with httpx.AsyncClient(
+                transport=transport, base_url="http://127.0.0.1:8110"
+            ) as client:
+                assert (
+                    await client.post(
+                        "/api/login",
+                        json={"username": "admin", "password": "secret-pass"},
+                    )
+                ).status_code == 200
                 created = await client.post("/api/sessions", json={"harness": "agy"})
                 assert created.status_code == 201
                 sess = created.json()["session"]
-                assert sess["meta"]["prompt_capabilities"] == {"image": True, "audio": True}
+                assert sess["meta"]["prompt_capabilities"] == {
+                    "image": True,
+                    "audio": True,
+                }
                 sid = sess["session_id"]

                 # Negative: malformed attachments -> 400 (M3: bad bytes, mismatched MIME, invalid base64).
-                assert (await client.post(f"/api/sessions/{sid}/prompt", json={"text": "x", "attachments": "bad"})).status_code == 400
-                assert (await client.post(f"/api/sessions/{sid}/prompt", json={"text": "x", "attachments": [{"kind": "video", "mime_type": "video/mp4", "data_b64": b64_png}]})).status_code == 400
-                assert (await client.post(f"/api/sessions/{sid}/prompt", json={"text": "x", "attachments": [{"kind": "image", "mime_type": "image/png", "data_b64": ""}]})).status_code == 400
-                assert (await client.post(f"/api/sessions/{sid}/prompt", json={"text": "x", "attachments": [{"kind": "image", "mime_type": "image/png", "data_b64": b64_png, "bytes": "abc"}]})).status_code == 400
-                assert (await client.post(f"/api/sessions/{sid}/prompt", json={"text": "x", "attachments": [{"kind": "image", "mime_type": "text/html", "data_b64": b64_png}]})).status_code == 400
-                assert (await client.post(f"/api/sessions/{sid}/prompt", json={"text": "x", "attachments": [{"kind": "image", "mime_type": "image/png", "data_b64": "!!!not-base64!!!"}]})).status_code == 400
+                assert (
+                    await client.post(
+                        f"/api/sessions/{sid}/prompt",
+                        json={"text": "x", "attachments": "bad"},
+                    )
+                ).status_code == 400
+                assert (
+                    await client.post(
+                        f"/api/sessions/{sid}/prompt",
+                        json={
+                            "text": "x",
+                            "attachments": [
+                                {
+                                    "kind": "video",
+                                    "mime_type": "video/mp4",
+                                    "data_b64": b64_png,
+                                }
+                            ],
+                        },
+                    )
+                ).status_code == 400
+                assert (
+                    await client.post(
+                        f"/api/sessions/{sid}/prompt",
+                        json={
+                            "text": "x",
+                            "attachments": [
+                                {
+                                    "kind": "image",
+                                    "mime_type": "image/png",
+                                    "data_b64": "",
+                                }
+                            ],
+                        },
+                    )
+                ).status_code == 400
+                assert (
+                    await client.post(
+                        f"/api/sessions/{sid}/prompt",
+                        json={
+                            "text": "x",
+                            "attachments": [
+                                {
+                                    "kind": "image",
+                                    "mime_type": "image/png",
+                                    "data_b64": b64_png,
+                                    "bytes": "abc",
+                                }
+                            ],
+                        },
+                    )
+                ).status_code == 400
+                assert (
+                    await client.post(
+                        f"/api/sessions/{sid}/prompt",
+                        json={
+                            "text": "x",
+                            "attachments": [
+                                {
+                                    "kind": "image",
+                                    "mime_type": "text/html",
+                                    "data_b64": b64_png,
+                                }
+                            ],
+                        },
+                    )
+                ).status_code == 400
+                assert (
+                    await client.post(
+                        f"/api/sessions/{sid}/prompt",
+                        json={
+                            "text": "x",
+                            "attachments": [
+                                {
+                                    "kind": "image",
+                                    "mime_type": "image/png",
+                                    "data_b64": "!!!not-base64!!!",
+                                }
+                            ],
+                        },
+                    )
+                ).status_code == 400

                 # Happy: valid image + audio attachments dispatch image_block + audio_block,
                 # and spoofed bytes is overwritten by server-computed decoded byte length.
@@ -1709,8 +2056,20 @@ def test_acp_media_attachments_capabilities_dispatch_and_validation(tmp_path):
                             "text": "Describe image and audio",
                             "pastes": [],
                             "attachments": [
-                                {"kind": "image", "name": "shot.png", "mime_type": "image/png", "data_b64": b64_png, "bytes": 999999},
-                                {"kind": "audio", "name": "voice.wav", "mime_type": "audio/wav", "data_b64": b64_wav, "bytes": 12},
+                                {
+                                    "kind": "image",
+                                    "name": "shot.png",
+                                    "mime_type": "image/png",
+                                    "data_b64": b64_png,
+                                    "bytes": 999999,
+                                },
+                                {
+                                    "kind": "audio",
+                                    "name": "voice.wav",
+                                    "mime_type": "audio/wav",
+                                    "data_b64": b64_wav,
+                                    "bytes": 12,
+                                },
                             ],
                         },
                     )
@@ -1725,14 +2084,24 @@ def test_acp_media_attachments_capabilities_dispatch_and_validation(tmp_path):

     asyncio.run(_run())

-    assert any(getattr(b, "type", None) == "image" and getattr(b, "mime_type", None) == "image/png" for b in recorded_prompts[0])
-    assert any(getattr(b, "type", None) == "audio" and getattr(b, "mime_type", None) == "audio/wav" for b in recorded_prompts[0])
+    assert any(
+        getattr(b, "type", None) == "image"
+        and getattr(b, "mime_type", None) == "image/png"
+        for b in recorded_prompts[0]
+    )
+    assert any(
+        getattr(b, "type", None) == "audio"
+        and getattr(b, "mime_type", None) == "audio/wav"
+        for b in recorded_prompts[0]
+    )

     # Boundary: agent advertising image=False rejects image attachment via turn_error cleanly,
     # and non-Pydantic SimpleNamespace capabilities fallback works (M4b).
     caps_flag["image"] = False
     caps_flag["audio"] = False
-    mgr2 = AcpBridgeManager(tmp_path, publish_fn=lambda _e, _d: None, connector=_fake_connect)
+    mgr2 = AcpBridgeManager(
+        tmp_path, publish_fn=lambda _e, _d: None, connector=_fake_connect
+    )

     class _NsCapsConn(_FakeMediaConn):
         async def initialize(self, **_kw):
@@ -1746,7 +2115,9 @@ def test_acp_media_attachments_capabilities_dispatch_and_validation(tmp_path):
     async def _fake_ns_connect(_spec, _client, _cwd):
         return _NsCapsConn(), None, AsyncExitStack()

-    mgr3 = AcpBridgeManager(tmp_path, publish_fn=lambda _e, _d: None, connector=_fake_ns_connect)
+    mgr3 = AcpBridgeManager(
+        tmp_path, publish_fn=lambda _e, _d: None, connector=_fake_ns_connect
+    )

     async def _check_unsupported():
         acp_sid, _ = await mgr2.open_session("local-u", "agy")
@@ -1756,12 +2127,17 @@ def test_acp_media_attachments_capabilities_dispatch_and_validation(tmp_path):
                 "agy",
                 acp_sid,
                 "Check",
-                attachments=[{"kind": "image", "mime_type": "image/png", "data_b64": b64_png}],
+                attachments=[
+                    {"kind": "image", "mime_type": "image/png", "data_b64": b64_png}
+                ],
             )
         await mgr2.shutdown()

         await mgr3.open_session("local-ns", "agy")
-        assert mgr3.get_session_meta("local-ns")["prompt_capabilities"] == {"image": True, "audio": False}
+        assert mgr3.get_session_meta("local-ns")["prompt_capabilities"] == {
+            "image": True,
+            "audio": False,
+        }
         await mgr3.shutdown()

     asyncio.run(_check_unsupported())
@@ -1990,11 +2366,15 @@ def test_node_viewer_js_incremental_streaming_no_dom_rebuild_and_logout_paste_cl
       assert.strictEqual(elements["chat-input"].value, "", "logout clears composer input");
     })().catch(err => { console.error(err); process.exit(1); });
     """
-    res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
+    res = subprocess.run(
+        [node, "-e", script], cwd=str(ROOT), capture_output=True, text=True
+    )
     assert res.returncode == 0, res.stderr + res.stdout


-def test_sse_coalesces_chunk_thought_bursts_preserves_order_and_revokes_immediately(tmp_path):
+def test_sse_coalesces_chunk_thought_bursts_preserves_order_and_revokes_immediately(
+    tmp_path,
+):
     """Verify 50ms SSE coalescing preserves order and UserStore stat-cache invalidates on disable (M2)."""
     from starlette.requests import Request
     from server import create_app
@@ -2006,12 +2386,18 @@ def test_sse_coalesces_chunk_thought_bursts_preserves_order_and_revokes_immediat
         app = create_app(db_path=db_file, users_path=users_file)
         transport = httpx.ASGITransport(app=app)
         async with app.router.lifespan_context(app):
-            async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8110") as client:
-                login = await client.post("/api/login", json={"username": "admin", "password": "secret-pass"})
+            async with httpx.AsyncClient(
+                transport=transport, base_url="http://127.0.0.1:8110"
+            ) as client:
+                login = await client.post(
+                    "/api/login", json={"username": "admin", "password": "secret-pass"}
+                )
                 assert login.status_code == 200
                 cookie = login.cookies["bv_session"]

-            route = next(r for r in app.routes if getattr(r, "path", None) == "/api/events")
+            route = next(
+                r for r in app.routes if getattr(r, "path", None) == "/api/events"
+            )
             scope = {
                 "type": "http",
                 "method": "GET",
@@ -2023,14 +2409,26 @@ def test_sse_coalesces_chunk_thought_bursts_preserves_order_and_revokes_immediat
             resp = await route.endpoint(Request(scope))
             it = resp.body_iterator
             try:
-                assert await asyncio.wait_for(it.__anext__(), timeout=2.0) == "retry: 2000\n\n"
-                assert await asyncio.wait_for(it.__anext__(), timeout=2.0) == "event: ping\ndata: {}\n\n"
+                assert (
+                    await asyncio.wait_for(it.__anext__(), timeout=2.0)
+                    == "retry: 2000\n\n"
+                )
+                assert (
+                    await asyncio.wait_for(it.__anext__(), timeout=2.0)
+                    == "event: ping\ndata: {}\n\n"
+                )

                 for i in range(30):
-                    app.state.hub.publish("thought", {"session_id": "s-coal", "text": f"th{i}-"})
+                    app.state.hub.publish(
+                        "thought", {"session_id": "s-coal", "text": f"th{i}-"}
+                    )
                 for i in range(30):
-                    app.state.hub.publish("chunk", {"session_id": "s-coal", "text": f"ch{i}-"})
-                app.state.hub.publish("done", {"session_id": "s-coal", "message": {"message_id": "m1"}})
+                    app.state.hub.publish(
+                        "chunk", {"session_id": "s-coal", "text": f"ch{i}-"}
+                    )
+                app.state.hub.publish(
+                    "done", {"session_id": "s-coal", "message": {"message_id": "m1"}}
+                )

                 frames = []
                 while True:
@@ -2043,15 +2441,21 @@ def test_sse_coalesces_chunk_thought_bursts_preserves_order_and_revokes_immediat
                 chunk_frames = [f for f in frames if f.startswith("event: chunk\n")]
                 assert 0 < len(thought_frames) < 30
                 assert 0 < len(chunk_frames) < 30
-                thought_text = "".join(json.loads(f.split("data: ", 1)[1])["text"] for f in thought_frames)
-                chunk_text = "".join(json.loads(f.split("data: ", 1)[1])["text"] for f in chunk_frames)
+                thought_text = "".join(
+                    json.loads(f.split("data: ", 1)[1])["text"] for f in thought_frames
+                )
+                chunk_text = "".join(
+                    json.loads(f.split("data: ", 1)[1])["text"] for f in chunk_frames
+                )
                 assert thought_text == "".join(f"th{i}-" for i in range(30))
                 assert chunk_text == "".join(f"ch{i}-" for i in range(30))
                 assert frames[-1].startswith("event: done\n")

                 # Disable user in planner-users.json -> stat cache invalidates and stream closes cleanly.
                 _write_users(tmp_path, enabled=False)
-                app.state.hub.publish("chunk", {"session_id": "s-coal", "text": "after-revoke"})
+                app.state.hub.publish(
+                    "chunk", {"session_id": "s-coal", "text": "after-revoke"}
+                )
                 with pytest.raises(StopAsyncIteration):
                     await asyncio.wait_for(it.__anext__(), timeout=2.0)
             finally:
@@ -2071,53 +2475,86 @@ def test_windowed_message_pagination_store_and_http_matrix(tmp_path):
     async def _run():
         transport = httpx.ASGITransport(app=app)
         async with app.router.lifespan_context(app):
-            async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8110") as client:
+            async with httpx.AsyncClient(
+                transport=transport, base_url="http://127.0.0.1:8110"
+            ) as client:
                 # Unauthenticated /messages -> 401
-                assert (await client.get("/api/sessions/s-any/messages")).status_code == 401
+                assert (
+                    await client.get("/api/sessions/s-any/messages")
+                ).status_code == 401

-                assert (await client.post("/api/login", json={"username": "admin", "password": "secret-pass"})).status_code == 200
+                assert (
+                    await client.post(
+                        "/api/login",
+                        json={"username": "admin", "password": "secret-pass"},
+                    )
+                ).status_code == 200
                 sess = app.state.store.create_chat_session("agy", "Paged Chat")
                 sid = sess["session_id"]
                 for i in range(1, 56):
-                    app.state.store.append_message(sid, "user" if i % 2 else "assistant", f"msg-{i}")
+                    app.state.store.append_message(
+                        sid, "user" if i % 2 else "assistant", f"msg-{i}"
+                    )

                 # Unknown session -> 404
-                assert (await client.get("/api/sessions/missing/messages")).status_code == 404
+                assert (
+                    await client.get("/api/sessions/missing/messages")
+                ).status_code == 404

                 # Initial GET /api/sessions/{sid} returns latest 20 (36..55)
                 s_resp = await client.get(f"/api/sessions/{sid}")
                 assert s_resp.status_code == 200
                 s_data = s_resp.json()
-                assert [m["created_seq"] for m in s_data["messages"]] == list(range(36, 56))
+                assert [m["created_seq"] for m in s_data["messages"]] == list(
+                    range(36, 56)
+                )
                 assert s_data["has_more"] is True
                 assert s_data["oldest_seq"] == 36
                 assert s_data["total_messages"] == 55

                 # Older page 1: before_seq=36 -> 16..35
-                p1 = (await client.get(f"/api/sessions/{sid}/messages?before_seq=36&limit=20")).json()
+                p1 = (
+                    await client.get(
+                        f"/api/sessions/{sid}/messages?before_seq=36&limit=20"
+                    )
+                ).json()
                 assert [m["created_seq"] for m in p1["messages"]] == list(range(16, 36))
                 assert p1["has_more"] is True
                 assert p1["oldest_seq"] == 16

                 # Older page 2: before_seq=16 -> 1..15
-                p2 = (await client.get(f"/api/sessions/{sid}/messages?before_seq=16&limit=20")).json()
+                p2 = (
+                    await client.get(
+                        f"/api/sessions/{sid}/messages?before_seq=16&limit=20"
+                    )
+                ).json()
                 assert [m["created_seq"] for m in p2["messages"]] == list(range(1, 16))
                 assert p2["has_more"] is False
                 assert p2["oldest_seq"] == 1

                 # Older page 3: before_seq=1 -> []
-                p3 = (await client.get(f"/api/sessions/{sid}/messages?before_seq=1&limit=20")).json()
+                p3 = (
+                    await client.get(
+                        f"/api/sessions/{sid}/messages?before_seq=1&limit=20"
+                    )
+                ).json()
                 assert p3["messages"] == []
                 assert p3["has_more"] is False
                 assert p3["oldest_seq"] is None

                 # Delta after_seq=53 -> [54, 55]; after_seq=55 -> []
-                d1 = (await client.get(f"/api/sessions/{sid}?after_seq=53&limit=200")).json()
+                d1 = (
+                    await client.get(f"/api/sessions/{sid}?after_seq=53&limit=200")
+                ).json()
                 assert [m["created_seq"] for m in d1["messages"]] == [54, 55]
                 assert d1["total_messages"] == 55
-                d2 = (await client.get(f"/api/sessions/{sid}/messages?after_seq=53")).json()
+                d2 = (
+                    await client.get(f"/api/sessions/{sid}/messages?after_seq=53")
+                ).json()
                 assert [m["created_seq"] for m in d2["messages"]] == [54, 55]
-                d3 = (await client.get(f"/api/sessions/{sid}/messages?after_seq=55")).json()
+                d3 = (
+                    await client.get(f"/api/sessions/{sid}/messages?after_seq=55")
+                ).json()
                 assert d3["messages"] == []

                 # Negative/boundary validation -> 400 (including 64-bit overflow, huge ints, and underscores)
@@ -2133,8 +2570,12 @@ def test_windowed_message_pagination_store_and_http_matrix(tmp_path):
                     "after_seq=9223372036854775808",
                     "before_seq=999999999999999999999999999999",
                 ):
-                    assert (await client.get(f"/api/sessions/{sid}/messages?{bad_q}")).status_code == 400
-                    assert (await client.get(f"/api/sessions/{sid}?{bad_q}")).status_code == 400
+                    assert (
+                        await client.get(f"/api/sessions/{sid}/messages?{bad_q}")
+                    ).status_code == 400
+                    assert (
+                        await client.get(f"/api/sessions/{sid}?{bad_q}")
+                    ).status_code == 400

                 with pytest.raises(ValueError):
                     app.state.store.list_messages_page(sid, before_seq=1 << 63)
@@ -2436,7 +2877,9 @@ def test_node_viewer_js_windowed_history_scroll_anchor_lazy_mermaid_and_cleanup(
       assert(elements["feed-error-text"].textContent.toLowerCase().includes("audio"));
     })().catch(err => { console.error(err); process.exit(1); });
     """
-    res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
+    res = subprocess.run(
+        [node, "-e", script], cwd=str(ROOT), capture_output=True, text=True
+    )
     assert res.returncode == 0, res.stderr + res.stdout


@@ -2448,7 +2891,9 @@ def test_audio_transcoder_and_http_voice_matrix(tmp_path, monkeypatch):
     from server import create_app

     ffmpeg_bin = resolve_ffmpeg_bin()
-    assert ffmpeg_bin, "Host ffmpeg binary is required for happy-path real transcoding test"
+    assert ffmpeg_bin, (
+        "Host ffmpeg binary is required for happy-path real transcoding test"
+    )

     webm_path = tmp_path / "sample.webm"
     gen = subprocess.run(
@@ -2476,7 +2921,9 @@ def test_audio_transcoder_and_http_voice_matrix(tmp_path, monkeypatch):
     assert gen.returncode == 0, gen.stderr
     webm_bytes = webm_path.read_bytes()
     b64_webm = base64.b64encode(webm_bytes).decode("ascii")
-    b64_wav = base64.b64encode(b"RIFF\x24\x00\x00\x00WAVEfmt \x10\x00\x00\x00").decode("ascii")
+    b64_wav = base64.b64encode(b"RIFF\x24\x00\x00\x00WAVEfmt \x10\x00\x00\x00").decode(
+        "ascii"
+    )

     users_file = _write_users(tmp_path)
     db_file = tmp_path / "voice.sqlite"
@@ -2515,8 +2962,12 @@ def test_audio_transcoder_and_http_voice_matrix(tmp_path, monkeypatch):
     async def _run_http():
         transport = httpx.ASGITransport(app=app)
         async with app.router.lifespan_context(app):
-            async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8110") as client:
-                login_res = await client.post("/api/login", json={"username": "admin", "password": "secret-pass"})
+            async with httpx.AsyncClient(
+                transport=transport, base_url="http://127.0.0.1:8110"
+            ) as client:
+                login_res = await client.post(
+                    "/api/login", json={"username": "admin", "password": "secret-pass"}
+                )
                 assert login_res.status_code == 200
                 csp = login_res.headers.get("content-security-policy", "")
                 assert "media-src 'self' blob:" in csp
@@ -2605,7 +3056,9 @@ def test_audio_transcoder_and_http_voice_matrix(tmp_path, monkeypatch):
                 monkeypatch.delenv("BRAIN_VIEWER_AUDIO_FORMAT", raising=False)

                 # Negative: missing ffmpeg -> 503 without persisting DB message
-                before_msgs = (await client.get(f"/api/sessions/{sid}")).json()["messages"]
+                before_msgs = (await client.get(f"/api/sessions/{sid}")).json()[
+                    "messages"
+                ]
                 monkeypatch.setenv("BRAIN_VIEWER_FFMPEG", "/nonexistent/ffmpeg")
                 res_503 = await client.post(
                     f"/api/sessions/{sid}/prompt",
@@ -2623,12 +3076,16 @@ def test_audio_transcoder_and_http_voice_matrix(tmp_path, monkeypatch):
                     },
                 )
                 assert res_503.status_code == 503
-                after_msgs = (await client.get(f"/api/sessions/{sid}")).json()["messages"]
+                after_msgs = (await client.get(f"/api/sessions/{sid}")).json()[
+                    "messages"
+                ]
                 assert len(after_msgs) == len(before_msgs)
                 monkeypatch.delenv("BRAIN_VIEWER_FFMPEG", raising=False)

                 # Negative: corrupt WebM audio -> real FFmpeg fails -> 422 without persisting DB message or leaking bv-audio-* dirs
-                before_tmp = {p.name for p in Path(tempfile.gettempdir()).glob("bv-audio-*")}
+                before_tmp = {
+                    p.name for p in Path(tempfile.gettempdir()).glob("bv-audio-*")
+                }
                 res_422 = await client.post(
                     f"/api/sessions/{sid}/prompt",
                     json={
@@ -2638,16 +3095,22 @@ def test_audio_transcoder_and_http_voice_matrix(tmp_path, monkeypatch):
                                 "kind": "audio",
                                 "name": "corrupt.webm",
                                 "mime_type": "audio/webm",
-                                "data_b64": base64.b64encode(b"\x1a\x45\xdf\xa3not-valid-webm-body").decode("ascii"),
+                                "data_b64": base64.b64encode(
+                                    b"\x1a\x45\xdf\xa3not-valid-webm-body"
+                                ).decode("ascii"),
                                 "transcode": True,
                             }
                         ],
                     },
                 )
                 assert res_422.status_code == 422
-                after_tmp = {p.name for p in Path(tempfile.gettempdir()).glob("bv-audio-*")}
+                after_tmp = {
+                    p.name for p in Path(tempfile.gettempdir()).glob("bv-audio-*")
+                }
                 assert after_tmp == before_tmp
-                assert len((await client.get(f"/api/sessions/{sid}")).json()["messages"]) == len(before_msgs)
+                assert len(
+                    (await client.get(f"/api/sessions/{sid}")).json()["messages"]
+                ) == len(before_msgs)

                 # Security (V1): HLS #EXTM3U and ffconcat payloads rejected with 422 before spawning FFmpeg
                 spawned_on_playlist = False
@@ -2655,11 +3118,16 @@ def test_audio_transcoder_and_http_voice_matrix(tmp_path, monkeypatch):
                 async def _fail_if_spawned(*_a, **_kw):
                     nonlocal spawned_on_playlist
                     spawned_on_playlist = True
-                    raise AssertionError("FFmpeg must never spawn on playlist/unrecognized payloads")
+                    raise AssertionError(
+                        "FFmpeg must never spawn on playlist/unrecognized payloads"
+                    )

                 monkeypatch.setattr(asyncio, "create_subprocess_exec", _fail_if_spawned)
                 for bad_name, bad_payload in (
-                    ("evil.m3u8", b"#EXTM3U\n#EXTINF:1,\nhttp://169.254.169.254/latest\n"),
+                    (
+                        "evil.m3u8",
+                        b"#EXTM3U\n#EXTINF:1,\nhttp://169.254.169.254/latest\n",
+                    ),
                     ("evil.txt", b"ffconcat version 1.0\nfile '/etc/passwd'\n"),
                 ):
                     res_sec = await client.post(
@@ -2671,7 +3139,9 @@ def test_audio_transcoder_and_http_voice_matrix(tmp_path, monkeypatch):
                                     "kind": "audio",
                                     "name": bad_name,
                                     "mime_type": "audio/webm",
-                                    "data_b64": base64.b64encode(bad_payload).decode("ascii"),
+                                    "data_b64": base64.b64encode(bad_payload).decode(
+                                        "ascii"
+                                    ),
                                     "transcode": True,
                                 }
                             ],
@@ -2694,9 +3164,16 @@ def test_audio_transcoder_and_http_voice_matrix(tmp_path, monkeypatch):
                         base_url="http://127.0.0.1:8110",
                     ) as tiny_client:
                         assert (
-                            await tiny_client.post("/api/login", json={"username": "admin", "password": "secret-pass"})
+                            await tiny_client.post(
+                                "/api/login",
+                                json={"username": "admin", "password": "secret-pass"},
+                            )
                         ).status_code == 200
-                        tiny_sid = (await tiny_client.post("/api/sessions", json={"harness": "agy"})).json()["session"]["session_id"]
+                        tiny_sid = (
+                            await tiny_client.post(
+                                "/api/sessions", json={"harness": "agy"}
+                            )
+                        ).json()["session"]["session_id"]
                         res_413 = await tiny_client.post(
                             f"/api/sessions/{tiny_sid}/prompt",
                             json={
@@ -2713,19 +3190,32 @@ def test_audio_transcoder_and_http_voice_matrix(tmp_path, monkeypatch):
                             },
                         )
                         assert res_413.status_code == 413
-                        assert len((await tiny_client.get(f"/api/sessions/{tiny_sid}")).json()["messages"]) == 0
+                        assert (
+                            len(
+                                (
+                                    await tiny_client.get(f"/api/sessions/{tiny_sid}")
+                                ).json()["messages"]
+                            )
+                            == 0
+                        )

                 # Negative: session with prompt_capabilities.audio=False -> 400 without invoking FFmpeg
                 caps_flag["audio"] = False
-                no_aud_sid = (await client.post("/api/sessions", json={"harness": "agy"})).json()["session"]["session_id"]
+                no_aud_sid = (
+                    await client.post("/api/sessions", json={"harness": "agy"})
+                ).json()["session"]["session_id"]
                 called_ffmpeg = False

                 async def _fail_if_called(*_a, **_kw):
                     nonlocal called_ffmpeg
                     called_ffmpeg = True
-                    raise AssertionError("FFmpeg should not be invoked when audio capability is False")
+                    raise AssertionError(
+                        "FFmpeg should not be invoked when audio capability is False"
+                    )

-                monkeypatch.setattr(app.state.audio_transcoder, "transcode_attachment", _fail_if_called)
+                monkeypatch.setattr(
+                    app.state.audio_transcoder, "transcode_attachment", _fail_if_called
+                )
                 res_no_cap = await client.post(
                     f"/api/sessions/{no_aud_sid}/prompt",
                     json={
@@ -2757,7 +3247,15 @@ def test_audio_transcoder_and_http_voice_matrix(tmp_path, monkeypatch):
     # plus mocked argv (-t 200, -map 0:a:0), timeout -> 504 with clean temp dir, and Concurrency max_concurrency=1.
     async def _run_unit_matrix():
         t_pass = AudioTranscoder(ffmpeg_bin="/nonexistent/ffmpeg")
-        att = {"id": "a1", "kind": "audio", "name": "clip.wav", "mime_type": "audio/wav", "data_b64": b64_wav, "bytes": 24, "transcode": False}
+        att = {
+            "id": "a1",
+            "kind": "audio",
+            "name": "clip.wav",
+            "mime_type": "audio/wav",
+            "data_b64": b64_wav,
+            "bytes": 24,
+            "transcode": False,
+        }
         assert t_pass.needs_transcode(att) is False
         out_att = await t_pass.transcode_attachment(att)
         assert "transcode" not in out_att
@@ -2809,7 +3307,10 @@ def test_audio_transcoder_and_http_voice_matrix(tmp_path, monkeypatch):
         assert peak_active == 1
         cmd0 = captured_cmds[0]
         idx_i = cmd0.index("-i")
-        assert cmd0.index("-protocol_whitelist") < idx_i and cmd0[cmd0.index("-protocol_whitelist") + 1] == "file"
+        assert (
+            cmd0.index("-protocol_whitelist") < idx_i
+            and cmd0[cmd0.index("-protocol_whitelist") + 1] == "file"
+        )
         assert cmd0.index("-f") < idx_i and cmd0[cmd0.index("-f") + 1] == "matroska"
         assert "-t" in cmd0 and cmd0[cmd0.index("-t") + 1] == "200"
         assert "-map" in cmd0 and cmd0[cmd0.index("-map") + 1] == "0:a:0"
@@ -2823,7 +3324,9 @@ def test_audio_transcoder_and_http_voice_matrix(tmp_path, monkeypatch):
             return p

         monkeypatch.setattr(asyncio, "create_subprocess_exec", _fake_hang_exec)
-        before_hang_tmp = {p.name for p in Path(tempfile.gettempdir()).glob("bv-audio-*")}
+        before_hang_tmp = {
+            p.name for p in Path(tempfile.gettempdir()).glob("bv-audio-*")
+        }
         t_timeout = AudioTranscoder(ffmpeg_bin=ffmpeg_bin, timeout_seconds=0.1)
         try:
             await t_timeout.transcode_bytes(b"\x1a\x45\xdf\xa3" + b"abc")
@@ -2831,7 +3334,9 @@ def test_audio_transcoder_and_http_voice_matrix(tmp_path, monkeypatch):
         except AudioTranscodeError as exc:
             assert exc.status_code == 504
         assert hung_procs[0].killed is True
-        assert {p.name for p in Path(tempfile.gettempdir()).glob("bv-audio-*")} == before_hang_tmp
+        assert {
+            p.name for p in Path(tempfile.gettempdir()).glob("bv-audio-*")
+        } == before_hang_tmp

     asyncio.run(_run_unit_matrix())

@@ -3302,7 +3807,9 @@ def test_node_viewer_js_voice_recording_preview_delete_send_and_races():
       assert.strictEqual(trackStops, stopsBeforeLogout + 1, "logout stops active microphone track");
     })().catch(err => { console.error(err); process.exit(1); });
     """
-    res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
+    res = subprocess.run(
+        [node, "-e", script], cwd=str(ROOT), capture_output=True, text=True
+    )
     assert res.returncode == 0, res.stderr + res.stdout


@@ -3693,13 +4200,19 @@ def test_node_viewer_js_focus_fullscreen_and_swipe_actions():
       assert.strictEqual(docObj2.fullscreenElement, null, "pending fullscreen exits automatically after logout");
     })().catch(err => { console.error(err); process.exit(1); });
     """
-    res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
+    res = subprocess.run(
+        [node, "-e", script], cwd=str(ROOT), capture_output=True, text=True
+    )
     assert res.returncode == 0, res.stderr + res.stdout


-def test_default_db_path_prefers_brain_viewer_with_legacy_wal_fallback(tmp_path, monkeypatch, capsys):
+def test_default_db_path_prefers_brain_viewer_with_legacy_wal_fallback(
+    tmp_path, monkeypatch, capsys
+):
     """Verify _default_db_path() handles fresh, legacy WAL fallback, migrated, and env override paths."""
-    spec = importlib.util.spec_from_file_location("_bv_server_db_check", VIEWER_DIR / "server.py")
+    spec = importlib.util.spec_from_file_location(
+        "_bv_server_db_check", VIEWER_DIR / "server.py"
+    )
     assert spec and spec.loader
     server_mod = importlib.util.module_from_spec(spec)
     spec.loader.exec_module(server_mod)
@@ -4302,31 +4815,52 @@ def test_node_viewer_js_inline_selection_comments():
       assert.strictEqual(elements["selection-comment-popover"].hidden, true, "logout closes selection popover");
     })().catch(err => { console.error(err); process.exit(1); });
     """
-    res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
+    res = subprocess.run(
+        [node, "-e", script], cwd=str(ROOT), capture_output=True, text=True
+    )
     assert res.returncode == 0, res.stderr + res.stdout


-def test_google_fonts_csp_and_theme_tokens_light_dark(tmp_path):
-    """Verify Google Fonts CSP headers, DESIGN.md typography, and Dark/Light theme.css + viewer.css tokens."""
+def test_cdn_fonts_bootstrap_sri_csp_and_theme_tokens_light_dark(tmp_path):
+    """Verify CDN-first fonts/Bootstrap CSP contract and no vendored font routes."""
     app, _users, _fake_conns, _procs, _mods = _make_test_app(tmp_path)
     with TestClient(app) as client:
         resp = client.get("/api/health")
         assert resp.status_code == 200
         csp = resp.headers.get("content-security-policy", "")
-        assert "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com" in csp
+        assert (
+            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com"
+            in csp
+        )
         assert "font-src 'self' data: https://fonts.gstatic.com" in csp
         assert "script-src 'self' https://cdn.jsdelivr.net" in csp
         assert "connect-src 'self'" in csp
         assert "frame-ancestors 'none'" in csp

+        # Vendored/local font routes removed (CDN-first).
+        for name in (
+            "inter-latin-var.woff2",
+            "vazirmatn-arabic-var.woff2",
+            "jetbrains-mono-latin-var.woff2",
+        ):
+            assert client.get(f"/fonts/{name}").status_code == 404
+        assert client.get("/composer/vendor/bootstrap.min.css").status_code == 404
+
     design_md = (ROOT / "DESIGN.md").read_text(encoding="utf-8")
     for font_name in ("Inter", "Vazirmatn", "JetBrains Mono"):
         assert font_name in design_md
+    assert "Google Fonts v2 CDN" in design_md

-    theme_css = (ROOT / "tools" / "prompt-composer" / "theme.css").read_text(encoding="utf-8")
+    theme_css = (ROOT / "tools" / "prompt-composer" / "theme.css").read_text(
+        encoding="utf-8"
+    )
     assert "--gd-sans:" in theme_css
     assert "--gd-mono:" in theme_css
-    dark_block = theme_css.split('[data-bs-theme="dark"]', 1)[1].split('[data-bs-theme="light"]', 1)[0]
+    assert "/fonts/" not in theme_css
+    assert "@font-face" not in theme_css
+    dark_block = theme_css.split('[data-bs-theme="dark"]', 1)[1].split(
+        '[data-bs-theme="light"]', 1
+    )[0]
     light_block = theme_css.split('[data-bs-theme="light"]', 1)[1].split("}", 1)[0]
     for block in (dark_block, light_block):
         assert "--bs-body-font-family: var(--gd-sans);" in block
@@ -4336,3 +4870,292 @@ def test_google_fonts_csp_and_theme_tokens_light_dark(tmp_path):
     assert "--gd-font-mono" not in viewer_css
     assert "--gd-sans" in viewer_css
     assert "--gd-mono" in viewer_css
+    assert "width: 260px" in viewer_css
+    assert "2px solid transparent" in viewer_css
+    assert "rgba(4, 7, 12, 0.72)" in viewer_css
+
+
+def test_node_viewer_message_actions_sidebar_shortcuts_and_copy_failure():
+    """RTL detection, message actions, sidebar/shortcuts, clipboard failure, and streaming direction (real Node VM)."""
+    node = shutil.which("node")
+    assert node, "node binary required"
+    script = r"""
+    const fs = require("fs");
+    const vm = require("vm");
+    const assert = require("assert");
+
+    const elements = {};
+    function makeEl(id) {
+      const el = {
+        id, tagName: String(id || "").toUpperCase(), dir: "", open: false,
+        hidden: false, textContent: "", innerHTML: "", className: "", value: "",
+        checked: false, disabled: false, style: {}, dataset: {}, children: [], attrs: {}, listeners: {},
+        scrollTop: 0, scrollHeight: 100, clientHeight: 100, parentNode: null, isConnected: true,
+        classList: {
+          _set: new Set(),
+          _sync() { if (this._owner) this._owner.className = Array.from(this._set).join(" "); },
+          add(c) { this._set.add(c); this._sync(); },
+          remove(c) { this._set.delete(c); this._sync(); },
+          toggle(c, f) { if (f === undefined) { if (this._set.has(c)) { this._set.delete(c); this._sync(); return false; } this._set.add(c); this._sync(); return true; } if (f) this._set.add(c); else this._set.delete(c); this._sync(); return Boolean(f); },
+          contains(c) { return this._set.has(c); }
+        },
+        setAttribute(k, v) { this.attrs[k] = String(v); if (k === "dir") this.dir = String(v); },
+        getAttribute(k) { return this.attrs[k]; },
+        removeAttribute(k) { delete this.attrs[k]; if (k === "dir") this.dir = ""; },
+        appendChild(c) { c.parentNode = this; this.children.push(c); return c; },
+        insertBefore(c, ref) { c.parentNode = this; const idx = this.children.indexOf(ref); if (idx >= 0) this.children.splice(idx, 0, c); else this.children.push(c); return c; },
+        removeChild(c) { const idx = this.children.indexOf(c); if (idx >= 0) { this.children.splice(idx, 1); c.parentNode = null; } return c; },
+        replaceChild(n, o) { const idx = this.children.indexOf(o); if (idx >= 0) { this.children[idx] = n; n.parentNode = this; o.parentNode = null; } return o; },
+        replaceChildren() { this.children = []; },
+        addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); },
+        focus() { this.focused = true; elements.__active = this; },
+        blur() { this.focused = false; },
+        select() {},
+        contains(target) { if (target === this) return true; return this.children.some(c => c.contains && c.contains(target)); },
+        querySelector(sel) { return this.querySelectorAll(sel)[0] || null; },
+        querySelectorAll(sel) {
+          const out = [];
+          const q = [...this.children];
+          while (q.length) {
+            const cur = q.shift();
+            const classes = (cur.className || "").split(/\s+/);
+            if (sel === ".msg-meta" && classes.includes("msg-meta")) out.push(cur);
+            if (sel === ".msg-meta-left" && classes.includes("msg-meta-left")) out.push(cur);
+            if (sel === ".msg-body" && classes.includes("msg-body")) out.push(cur);
+            if (sel === ".msg-actions" && classes.includes("msg-actions")) out.push(cur);
+            if (sel === ".msg-time" && classes.includes("msg-time")) out.push(cur);
+            if (sel === ".copy-response-btn" && classes.includes("copy-response-btn")) out.push(cur);
+            if (sel === ".copy-all-btn" && classes.includes("copy-all-btn")) out.push(cur);
+            if (sel === ".toggle-fences-btn" && classes.includes("toggle-fences-btn")) out.push(cur);
+            if (sel === ".copy-prompt-btn" && classes.includes("copy-prompt-btn")) out.push(cur);
+            if (sel === ".reuse-prompt-btn" && classes.includes("reuse-prompt-btn")) out.push(cur);
+            if (sel === "details.fence-block" && cur.tagName === "DETAILS" && classes.includes("fence-block")) out.push(cur);
+            if (sel.includes('data-role="thoughts"') && cur.dataset && cur.dataset.role === "thoughts") out.push(cur);
+            if (sel.includes('data-role="status"') && cur.dataset && cur.dataset.role === "status") out.push(cur);
+            if (sel === "article.msg-card[data-message-id]" && classes.includes("msg-card") && cur.dataset.messageId) out.push(cur);
+            if (sel === ".mermaid-body" && classes.includes("mermaid-body")) out.push(cur);
+            if (sel === "pre" && cur.tagName === "PRE") out.push(cur);
+            if (sel === "pre.streaming-pre" && cur.tagName === "PRE" && (classes.includes("streaming-pre") || classes.includes("streaming-plain"))) out.push(cur);
+            if (cur.children) q.push(...cur.children);
+          }
+          return out;
+        },
+        click() { (this.listeners.click || []).forEach(fn => fn({ preventDefault() {}, stopPropagation() {} })); },
+      };
+      el.classList._owner = el;
+      return el;
+    }
+
+    for (const id of [
+      "login-view", "viewer-view", "login-form", "login-username", "login-password", "login-error",
+      "inbox-sidebar", "sidebar-backdrop", "btn-sidebar-toggle", "active-chat-title",
+      "session-search", "inbox-filters", "session-controls", "harness-select",
+      "btn-new-chat", "btn-empty-new-chat", "config-controls", "toggle-thoughts",
+      "conn-badge", "btn-theme-toggle", "btn-logout", "acp-meta-bar", "session-tabs",
+      "btn-focus-mode", "btn-fullscreen-toggle", "focus-restore-bar", "btn-exit-focus", "btn-focus-fullscreen",
+      "selection-comment-popover", "btn-selection-comment", "selection-comment-editor",
+      "selection-comment-location", "selection-comment-quote", "selection-comment-input",
+      "selection-comment-error", "btn-selection-comment-save", "btn-selection-comment-cancel",
+      "review-comments-tray", "review-comments-count", "btn-clear-review-comments", "review-comments-list",
+      "feed-viewport", "feed-loading", "feed-error", "feed-error-text", "btn-retry-load",
+      "waiting-state", "load-older-bar", "btn-load-older", "load-older-status",
+      "feed", "jump-latest", "composer-form", "voice-tray", "voice-rec-dot", "voice-status",
+      "voice-timer", "voice-preview-audio", "voice-meta", "btn-voice-stop", "btn-voice-cancel",
+      "btn-voice-delete", "btn-voice-send", "paste-chips", "media-file-input",
+      "btn-attach-media", "btn-record-voice", "slash-menu", "chat-input", "composer-size",
+      "btn-slash-cmds", "btn-send", "btn-cancel",
+    ]) elements[id] = makeEl(id);
+    elements["selection-comment-popover"].hidden = true;
+    elements["selection-comment-editor"].hidden = true;
+    elements["selection-comment-error"].hidden = true;
+    elements["review-comments-tray"].hidden = true;
+    elements["slash-menu"].hidden = true;
+
+    const esList = [];
+    class FakeEventSource {
+      constructor(url) { this.url = url; this.readyState = 1; this.listeners = {}; esList.push(this); }
+      addEventListener(n, fn) { (this.listeners[n] = this.listeners[n] || []).push(fn); }
+      close() { this.readyState = 2; }
+      emit(n, data) { (this.listeners[n] || []).forEach(fn => fn({ data: JSON.stringify(data) })); }
+    }
+
+    let docTheme = "dark";
+    const storage = {};
+    const copied = [];
+    let failClipboard = false;
+    const sessionStateResp = {
+      session: { session_id: "s1", harness: "agy", title: "T1", updated_at: Date.now(), config_options: [], meta: {} },
+      messages: [
+        { message_id: "m1", role: "user", content: "Please refactor this prompt", thoughts: "", pastes: [], created_at: "2026-12-19T10:05:00Z" },
+        { message_id: "m2", role: "assistant", content: "Hello world\n\n```python\nprint('hello')\n```\n\n```bash\necho hi\n```", thoughts: "", pastes: [], created_at: "2026-12-19T10:06:00Z" },
+        { message_id: "m3", role: "assistant", content: "سلام دنیا", thoughts: "", pastes: [], created_at: "2026-12-19T10:07:00Z" },
+      ],
+      in_flight: false,
+      pending: { reply: "", thoughts: "", status: "" },
+    };
+
+    const docListeners = {};
+    const sandbox = {
+      console, URL, Map, Set, Array, Number, String, JSON, Math, Error, Promise, Object, Date, setImmediate,
+      encodeURIComponent, AbortController: class { constructor(){ this.signal={}; } abort(){} },
+      EventSource: FakeEventSource,
+      setTimeout: (fn, ms) => (typeof ms === "number" && ms >= 1000 ? 1 : setTimeout(fn, 0)), clearTimeout: (id) => clearTimeout(id), setInterval: () => 1, clearInterval: () => {},
+      requestAnimationFrame: (fn) => setTimeout(fn, 0), cancelAnimationFrame: (id) => clearTimeout(id),
+      localStorage: { getItem: k => Object.prototype.hasOwnProperty.call(storage, k) ? storage[k] : null, setItem: (k, v) => { storage[k] = String(v); }, removeItem: (k) => { delete storage[k]; } },
+      matchMedia: () => ({ matches: false, addEventListener() {}, removeEventListener() {} }),
+      addEventListener() {},
+      navigator: { clipboard: { writeText: (t) => { if (failClipboard) return Promise.reject(new Error("denied")); copied.push(String(t)); return Promise.resolve(); } } },
+      document: {
+        hidden: false,
+        documentElement: { setAttribute(k, v) { if (k === "data-bs-theme") docTheme = v; }, getAttribute(k) { return k === "data-bs-theme" ? docTheme : null; } },
+        body: makeEl("body"),
+        getElementById: id => elements[id] || null,
+        createElement: tag => makeEl(tag),
+        addEventListener(ev, fn) { (docListeners[ev] = docListeners[ev] || []).push(fn); },
+        execCommand() { return false; },
+      },
+      mermaid: { initialize() {}, render() { return Promise.resolve({ svg: "<svg></svg>" }); } },
+      fetch(url) {
+        if (url === "/api/session") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ authenticated: true, username: "admin" })) });
+        if (url === "/api/harnesses") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ harnesses: [{ id: "agy", label: "Agy", available: true }] })) });
+        if (url === "/api/sessions") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ sessions: [sessionStateResp.session] })) });
+        if (url.startsWith("/api/sessions/s1")) return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify(sessionStateResp)) });
+        return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
+      },
+    };
+    sandbox.window = sandbox;
+    sandbox.globalThis = sandbox;
+    // Load the REAL markdown + segmenter modules, then viewer.js in the same VM context.
+    vm.runInNewContext(fs.readFileSync("brain-viewer/static/safe-markdown.js", "utf8"), sandbox);
+    vm.runInNewContext(fs.readFileSync("brain-viewer/static/segmenter.js", "utf8"), sandbox);
+    vm.runInNewContext(fs.readFileSync("brain-viewer/static/viewer.js", "utf8"), sandbox);
+
+    (async () => {
+      for (let i = 0; i < 12; i++) await new Promise(r => setImmediate(r));
+
+      const MD = sandbox.BrainViewerMarkdown;
+      // --- Direction detection (fenced code / inline backticks / URLs ignored) ---
+      assert.strictEqual(MD.detectTextDirection("سلام دنیا"), "rtl");
+      assert.strictEqual(MD.detectTextDirection("Hello world"), "ltr");
+      assert.strictEqual(MD.detectTextDirection("سلام\n```python\nprint('hello world foo bar baz qux')\n```"), "rtl");
+      assert.strictEqual(MD.detectTextDirection("آدرس https://example.com/very/long/english/path و `identifier_one_two`"), "rtl");
+      assert.strictEqual(MD.detectTextDirection("12345 !? 🚀"), "ltr");
+
+      // --- Markdown renders RTL prose and isolates LTR code ---
+      const rendered = MD.renderSafeMarkdown("سلام\n\n```js\nconst x = 1;\n```");
+      assert(/<p dir="rtl">/.test(rendered), "expected RTL paragraph: " + rendered);
+      assert(rendered.includes('<pre dir="ltr"><code dir="ltr">'), "expected LTR fence: " + rendered);
+
+      // --- Sanitizer keeps valid dir and drops invalid values ---
+      const sanitized = MD.sanitizeHtmlAllowlist('<p dir="evil">bad</p><p dir="rtl">سلام</p>');
+      assert(!sanitized.includes('dir="evil"'), "invalid dir survived: " + sanitized);
+      assert(sanitized.includes('dir="rtl"'), "valid dir dropped: " + sanitized);
+
+      // --- Rendered DOM cards ---
+      const cards = elements["feed"].querySelectorAll("article.msg-card[data-message-id]");
+      assert(cards.length >= 3, "expected rendered message cards, got " + cards.length);
+      const userCard = cards.find(c => c.dataset.messageId === "m1");
+      const asstCard = cards.find(c => c.dataset.messageId === "m2");
+      const rtlCard = cards.find(c => c.dataset.messageId === "m3");
+      assert(userCard && asstCard && rtlCard, "missing user/assistant/rtl cards");
+
+      const userTime = userCard.querySelector(".msg-time");
+      const asstTime = asstCard.querySelector(".msg-time");
+      assert(userTime && /\d{2}:\d{2}/.test(userTime.textContent), "user timestamp missing");
+      assert(asstTime && /\d{2}:\d{2}/.test(asstTime.textContent), "assistant timestamp missing");
+
+      // Assistant actions
+      const copyResp = asstCard.querySelector(".copy-response-btn");
+      const copyFences = asstCard.querySelector(".copy-all-btn");
+      const toggleFences = asstCard.querySelector(".toggle-fences-btn");
+      assert(copyResp, "copy response button missing");
+      assert(copyFences, "copy fences button missing");
+      assert(toggleFences, "toggle fences button missing");
+      copyResp.click();
+      await new Promise(r => setImmediate(r));
+      assert.strictEqual(copied[copied.length - 1], sessionStateResp.messages[1].content);
+      assert(elements["feed"].children.length > 0, "feed empty after copyResp");
+      copyFences.click();
+      await new Promise(r => setImmediate(r));
+      assert(elements["feed"].children.length > 0, "feed empty after copyFences");
+      assert(copied[copied.length - 1].includes("print('hello')"), "fences copy missing python body");
+      assert(copied[copied.length - 1].includes("echo hi"), "fences copy missing bash body");
+      const details = asstCard.querySelectorAll("details.fence-block");
+      assert(details.length >= 2, "expected fenced blocks");
+      assert(details.every(d => d.open === false), "fences should start collapsed");
+      toggleFences.click();
+      assert(details.every(d => d.open === true), "toggle should expand all fences");
+      toggleFences.click();
+      assert(details.every(d => d.open === false), "toggle should collapse all fences");
+      assert(elements["feed"].children.length > 0, "feed empty after toggle");
+
+      // User actions
+      const copyPrompt = userCard.querySelector(".copy-prompt-btn");
+      const reusePrompt = userCard.querySelector(".reuse-prompt-btn");
+      assert(copyPrompt && reusePrompt, "user copy/reuse buttons missing");
+      copyPrompt.click();
+      await new Promise(r => setImmediate(r));
+      assert.strictEqual(copied[copied.length - 1], sessionStateResp.messages[0].content);
+      elements["chat-input"].value = "";
+      reusePrompt.click();
+      assert.strictEqual(elements["chat-input"].value, sessionStateResp.messages[0].content);
+      assert(elements["feed"].children.length > 0, "feed empty after reuse");
+
+      // Clipboard failure feedback: both clipboard and execCommand fail -> "Copy failed".
+      failClipboard = true;
+      assert.doesNotThrow(() => copyResp.click());
+      for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r));
+      assert.strictEqual(copyResp.textContent, "Copy failed", "got: " + copyResp.textContent);
+
+      assert(elements["feed"].children.length > 0, "feed empty after clipboard");
+      // Sidebar toggle persists
+      elements["btn-sidebar-toggle"].click();
+      assert.strictEqual(storage["bv_sidebar_collapsed"], "true");
+
+      assert(elements["feed"].children.length > 0, "feed empty after clipboard/sidebar");
+      // Alt+Shift+L theme toggle persists
+      const keyFns = (docListeners["keydown"] || []);
+      keyFns.forEach(fn => fn({ key: "L", altKey: true, shiftKey: true, ctrlKey: false, metaKey: false, target: { tagName: "BODY" }, preventDefault() {} }));
+      assert.strictEqual(docTheme, "light");
+      assert.strictEqual(storage["bv_theme"], "light");
+
+      // Ctrl/Cmd+K focuses session search
+      elements["session-search"].focused = false;
+      keyFns.forEach(fn => fn({ key: "k", altKey: false, shiftKey: false, ctrlKey: true, metaKey: false, target: { tagName: "BODY" }, preventDefault() {} }));
+      assert.strictEqual(elements["session-search"].focused, true);
+
+      // Composer auto-RTL on input.
+      elements["chat-input"].listeners["input"].forEach(fn => fn({}));
+      elements["chat-input"].value = "سلام";
+      elements["chat-input"].listeners["input"].forEach(fn => fn({}));
+      assert.strictEqual(elements["chat-input"].dir, "rtl", "chat input should be RTL for Persian");
+      elements["chat-input"].value = "Hello";
+      elements["chat-input"].listeners["input"].forEach(fn => fn({}));
+      assert.strictEqual(elements["chat-input"].dir, "ltr", "chat input should be LTR for English");
+
+      // Streaming auto-RTL: the streaming pre gets dir BEFORE done arrives.
+      const es = esList[esList.length - 1];
+      assert(es, "expected EventSource instance");
+      assert(elements["feed"].children.length > 0, "feed empty after ctrl+k");
+      const _before = elements["feed"].children.length;
+      es.emit("chunk", { session_id: "s1", text: "سلام دنیا" });
+      const _after = elements["feed"].children.length;
+      for (let i = 0; i < 8; i++) await new Promise(r => setTimeout(r, 0));
+      const _later = elements["feed"].children.length;
+      assert(_before > 0 && _after >= _before && _later >= _before, "feed lost cards before=" + _before + " after=" + _after + " later=" + _later);
+      const streamCard = elements["feed"].children[elements["feed"].children.length - 1];
+      const streamPre = streamCard.querySelector("pre");
+      assert(streamPre, "streaming pre missing; feed=" + elements["feed"].children.map(c => c.className + "[" + (c.children || []).length + "]").join("|"));
+      assert.strictEqual(streamPre.dir, "rtl", "streaming pre should be RTL before done");
+      es.emit("done", { session_id: "s1", message: { message_id: "m4", role: "assistant", content: "Final response", created_at: "2026-12-19T10:08:00Z" } });
+      for (let i = 0; i < 4; i++) await new Promise(r => setTimeout(r, 0));
+      const finalCard = elements["feed"].children[elements["feed"].children.length - 1];
+      assert(finalCard.querySelector(".copy-response-btn"), "finalized card missing copy-response-btn");
+      console.log("VIEWER_ACTIONS_RTL_VM_OK");
+    })().catch(err => { console.error(err); process.exit(1); });
+    """
+    res = subprocess.run(
+        [node, "-e", script], cwd=str(ROOT), capture_output=True, text=True
+    )
+    assert res.returncode == 0, res.stderr + res.stdout
+    assert "VIEWER_ACTIONS_RTL_VM_OK" in res.stdout, res.stderr + res.stdout
diff --git a/tests/test_openui_skill.py b/tests/test_openui_skill.py
index bc7661a..2dfaade 100644
--- a/tests/test_openui_skill.py
+++ b/tests/test_openui_skill.py
@@ -100,9 +100,29 @@ def test_openui_preview_js_parser_and_xss_safe_renderer():
     assert "openui-preview.js" in composer_html
     assert "openui-input" in composer_html
     assert "openui-render-output" in composer_html
-    assert "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js" in composer_html
+    assert (
+        "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css"
+        in composer_html
+    )
+    assert (
+        'integrity="sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH"'
+        in composer_html
+    )
+    assert "https://fonts.googleapis.com/css2?" in composer_html
+    assert "Vazirmatn" in composer_html
+    assert "display=swap" in composer_html
+    assert "vendor/bootstrap.min.css" not in composer_html
+    assert (
+        "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"
+        in composer_html
+    )
     assert "vendor/bootstrap.bundle.min.js" not in composer_html
-    assert "sha384-YvpcrYf0tY3lHB60NNkmXc5s9fDVZLESaAA55NDzOxhy9GkcIdslK1eN7N6jIeHz" in composer_html
+    assert not (COMPOSER_HTML.parent / "vendor" / "bootstrap.min.css").exists()
+    assert not (COMPOSER_HTML.parent / "vendor" / "fonts").exists()
+    assert (
+        "sha384-YvpcrYf0tY3lHB60NNkmXc5s9fDVZLESaAA55NDzOxhy9GkcIdslK1eN7N6jIeHz"
+        in composer_html
+    )


 def test_openui_preview_js_handles_empty_malformed_and_non_numeric_inputs():
@@ -148,4 +168,7 @@ def test_openui_barchart_data_pct_and_composer_theme_binding():

     composer_html = COMPOSER_HTML.read_text(encoding="utf-8")
     assert 'onclick="toggleComposerTheme()"' not in composer_html
-    assert "getElementById('composer-theme-btn')" in composer_html
+    assert (
+        "getElementById('composer-theme-btn')" in composer_html
+        or 'getElementById("composer-theme-btn")' in composer_html
+    )
diff --git a/tests/test_planner_server.py b/tests/test_planner_server.py
index f4a2614..dcbb4d1 100644
--- a/tests/test_planner_server.py
+++ b/tests/test_planner_server.py
@@ -1736,14 +1736,36 @@ def test_dashboard_static_assets_serve_when_auth_disabled(open_client, tmp_path)


 def test_dashboard_third_party_scripts_use_pinned_cdn():
-    """Bootstrap and jalaali load from jsDelivr. The dashboard stores no copy."""
+    """Bootstrap CSS/JS, fonts, and jalaali load from pinned CDNs. The dashboard stores no copy."""
     html = (PLANNER_DIR / "static" / "index.html").read_text(encoding="utf-8")
-    assert "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js" in html
+    assert (
+        "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css"
+        in html
+    )
+    assert (
+        'integrity="sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH"'
+        in html
+    )
+    assert "https://fonts.googleapis.com/css2?" in html
+    assert "Vazirmatn" in html
+    assert "display=swap" in html
+    assert (
+        "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"
+        in html
+    )
     assert "https://cdn.jsdelivr.net/npm/jalaali-js@1.2.6/dist/jalaali.min.js" in html
-    assert "sha384-YvpcrYf0tY3lHB60NNkmXc5s9fDVZLESaAA55NDzOxhy9GkcIdslK1eN7N6jIeHz" in html
-    assert "sha384-OAaPC4+PqsOya3ym5TBoZjseLlGhwsfi+dL/97nM5kiMg4Ociurrspyn7biDiYx3" in html
+    assert (
+        "sha384-YvpcrYf0tY3lHB60NNkmXc5s9fDVZLESaAA55NDzOxhy9GkcIdslK1eN7N6jIeHz"
+        in html
+    )
+    assert (
+        "sha384-OAaPC4+PqsOya3ym5TBoZjseLlGhwsfi+dL/97nM5kiMg4Ociurrspyn7biDiYx3"
+        in html
+    )
+    assert "vendor/bootstrap.min.css" not in html
     assert "/static/vendor/bootstrap.bundle.min.js" not in html
     assert "/static/vendor/jalaali.min.js" not in html
+    assert not (PLANNER_DIR / "static" / "vendor" / "bootstrap.min.css").exists()
     assert not (PLANNER_DIR / "static" / "vendor" / "bootstrap.bundle.min.js").exists()
     assert not (PLANNER_DIR / "static" / "vendor" / "jalaali.min.js").exists()

diff --git a/tests/test_web_shell.py b/tests/test_web_shell.py
index d3ec906..a2a20a9 100644
--- a/tests/test_web_shell.py
+++ b/tests/test_web_shell.py
@@ -799,7 +799,7 @@ def test_launcher_argv_defaults_and_binary_gating_when_tools_absent(
     tmp_path: pathlib.Path,
 ) -> None:
     """Absent transfer/image tools keep their ttyd options off and print skip lines."""
-    argv, _html, res = _launch_with_stub(tmp_path)
+    argv, html, res = _launch_with_stub(tmp_path)
     t_opts = _client_options(argv)
     assert _option_value(argv, "-i") == "127.0.0.1"
     assert _option_value(argv, "-m") == "4"
@@ -812,6 +812,9 @@ def test_launcher_argv_defaults_and_binary_gating_when_tools_absent(
     assert "rightClickSelectsWord=false" in t_opts
     assert "rendererType=webgl" in t_opts
     assert "cursorBlink=false" in t_opts
+    assert any(
+        opt.startswith("fontFamily=") and "JetBrains Mono" in opt for opt in t_opts
+    )
     theme_opt = next(opt for opt in t_opts if opt.startswith("theme="))
     theme = json.loads(theme_opt[len("theme=") :])
     assert theme["background"] == "#0b0e14"
@@ -823,6 +826,18 @@ def test_launcher_argv_defaults_and_binary_gating_when_tools_absent(
     assert "skip: Zmodem" in res.stderr
     assert "skip: trzsz" in res.stderr
     assert "skip: Sixel" in res.stderr
+    # Google Fonts CDN injected (both sidebar modes).
+    assert 'id="web-shell-fonts"' in html
+    assert "fonts.googleapis.com/css2" in html
+    assert "Vazirmatn" in html
+    assert "JetBrains+Mono" in html
+    # Sidebar disabled: still injects Google Fonts CDN (M1), no local font files.
+    _argv2, html2, _res2 = _launch_with_stub(
+        tmp_path / "nosidebar", {"WEB_SHELL_SIDEBAR": "0"}
+    )
+    assert 'id="web-shell-fonts"' in html2
+    assert "fonts.googleapis.com" in html2
+    assert "/fonts/jetbrains-mono-latin-var.woff2" not in html2


 def test_launcher_argv_honors_overrides_and_present_tools(
@@ -862,7 +877,8 @@ def test_launcher_uses_atomic_new_session_attach() -> None:
     text = LAUNCHER.read_text(encoding="utf-8")
     attach_block = text[text.index('if [[ "${1:-}" == "--tmux-attach" ]]') :]
     assert 'has-session -t "=${SESSION}"' in attach_block
-    assert 'exec tmux new-session -A -s "$SESSION"' in attach_block
+    assert 'exec tmux -u new-session -A -s "$SESSION"' in attach_block
+    assert 'LANG="C.UTF-8"' in attach_block
     assert "attach-session" not in attach_block
     assert "list-sessions" not in attach_block

@@ -923,7 +939,7 @@ def test_cached_index_injects_pwa_metadata_and_icons(tmp_path: pathlib.Path) ->

     launcher = LAUNCHER.read_text(encoding="utf-8")
     assert (
-        "{ttyd_version}\\n{pwa_head}\\n{osc52_src}\\n{sidebar_enabled}\\n{sidebar_src}\\n{mobile_src}"
+        "{ttyd_version}\\n{pwa_head}\\n{fonts_head}\\n{osc52_src}\\n{sidebar_enabled}\\n{sidebar_src}\\n{mobile_src}"
         in launcher
     )
     assert 're.search(r"</?script", pwa_head' in launcher
@@ -1165,7 +1181,6 @@ def test_concurrent_tmux_attach_is_race_free_and_sets_session_options(
         _terminate(procs, masters)


-
 def test_log_sink_rotates_retains_and_restricts_modes(tmp_path: pathlib.Path) -> None:
     """The log sink keeps 0700/0600 modes, size-capped rotation, and the newest N files."""
     log_dir = tmp_path / "logs"
@@ -1252,7 +1267,6 @@ def test_pipe_pane_logging_is_opt_in_and_single_sink(tmp_path: pathlib.Path) ->
         _terminate(procs, masters)


-
 def test_launcher_rejects_log_dir_regular_file_and_secret_symlink(
     tmp_path: pathlib.Path,
 ) -> None:
@@ -1473,7 +1487,6 @@ def test_prefix_session_web_does_not_collide_with_web_mobile(
         _terminate(procs, masters)


-
 def test_concurrent_pipe_pane_attach_creates_single_log_sink(
     tmp_path: pathlib.Path,
 ) -> None:
@@ -1540,7 +1553,6 @@ def test_concurrent_pipe_pane_attach_creates_single_log_sink(
         _terminate(procs, masters)


-
 def _copy_restore_fixture(home: pathlib.Path) -> pathlib.Path:
     """Mirror the host layout under an isolated HOME: wrapper tree, tmux config, plugin symlink."""
     wrapper_dir = home / "cognitive-lead-hq" / "scripts"
@@ -1684,7 +1696,6 @@ def test_tmux_restore_wrapper_completes_under_attached_pty_without_hanging(
         _terminate(procs, masters)


-
 def test_tmux_restore_wrapper_timeout_kills_orphan_spinner_and_clears_status(
     tmp_path: pathlib.Path,
 ) -> None:
@@ -1757,6 +1768,33 @@ def test_sidebar_js_bans_innerhtml() -> None:
     assert ".innerHTML" not in text


+def test_tmux_attach_cold_server_forces_utf8_when_lang_is_c(
+    tmp_path: pathlib.Path,
+) -> None:
+    """A cold tmux server must boot UTF-8 even when LANG=C on attach (Persian/Arabic safety)."""
+    env = _isolated_tmux_env(tmp_path)
+    env["LANG"] = "C"
+    env.pop("LC_ALL", None)
+    env.pop("LC_CTYPE", None)
+    procs: list[subprocess.Popen[bytes]] = []
+    masters: list[int] = []
+    try:
+        proc, master = _spawn_attach(env, "utf8check")
+        procs.append(proc)
+        masters.append(master)
+        deadline = time.time() + 10
+        while time.time() < deadline:
+            if _tmux(env, "has-session", "-t", "=utf8check").returncode == 0:
+                break
+            time.sleep(0.1)
+        assert _tmux(env, "has-session", "-t", "=utf8check").returncode == 0
+        lang = _tmux(env, "show-environment", "-g", "LANG").stdout.strip()
+        assert lang in ("LANG=C.UTF-8", "LANG=UTF-8"), lang
+    finally:
+        _terminate(procs, masters)
+        _tmux(env, "kill-server")
+
+
 def test_sidebar_helpers_and_dom_runtime_node_matrix() -> None:
     """Tree sidebar helpers, XSS guards, and Graphite Desk Ctrl+b s UI behave in a fake DOM."""
     if not shutil.which("node"):
@@ -1776,8 +1814,17 @@ const {
   SESSION_NAME_RE, WINDOW_ID_RE, PANE_ID_RE, CLIENT_ID_RE,
   validateNewSessionName, validateWindowName, normalizeTreePayload,
   appendClientIdToWsUrl, installSidebarLayer,
+  XTERM_DARK_THEME, XTERM_LIGHT_THEME, TERMINAL_FONT_FAMILY, normalizeTheme,
 } = sandbox.module.exports;

+assert(Object.prototype.toString.call(XTERM_DARK_THEME) === "[object Object]");
+assert(Object.prototype.toString.call(XTERM_LIGHT_THEME) === "[object Object]");
+assert.strictEqual(typeof TERMINAL_FONT_FAMILY, "string");
+assert(TERMINAL_FONT_FAMILY.includes("JetBrains Mono"));
+assert.strictEqual(normalizeTheme("light"), "light");
+assert.strictEqual(normalizeTheme("dark"), "dark");
+assert.strictEqual(normalizeTheme("nope"), "dark");
+
 assert(Object.prototype.toString.call(SESSION_NAME_RE) === "[object RegExp]");
 assert(Object.prototype.toString.call(WINDOW_ID_RE) === "[object RegExp]");
 assert(Object.prototype.toString.call(PANE_ID_RE) === "[object RegExp]");
@@ -2069,7 +2116,7 @@ async function runDom() {
   assert.strictEqual(container.style.width, "calc(100% - 260px)");

   const css = doc.getElementById("web-shell-sidebar-style").textContent;
-  for (const token of ["#0B0E14", "#141A23", "#1B2430", "#263141", "#E6EBF2", "#8C99AB", "#5EEAD4", "#04211D", "#34D399", "#FBBF24", "#F87171", "260px", "min(85vw,300px)", "rgba(4,7,12,0.72)", "prefers-reduced-motion", "border-left:2px solid #5EEAD4", "min-height:44px", "min-height:40px", "min-height:32px"]) {
+  for (const token of ["260px", "min(85vw,300px)", "rgba(4,7,12,0.72)", "prefers-reduced-motion", "border-left:2px solid var(--gd-accent,#5EEAD4)", "min-height:44px", "min-height:40px", "min-height:32px"]) {
     assert(css.includes(token), "missing CSS token: " + token);
   }

@@ -2105,6 +2152,224 @@ runDom().catch((err) => { console.error(err); process.exit(1); });
     assert "SIDEBAR_TREE_MATRIX_OK" in res.stdout


+def test_sidebar_theme_focus_font_dom_node_matrix() -> None:
+    """Web shell theme/focus/fullscreen/font DOM behavior (DESIGN.md tokens, TUI-safe Escape)."""
+    if not shutil.which("node"):
+        pytest.skip("node not available")
+    node_script = r"""
+const vm = require("vm");
+const fs = require("fs");
+const assert = require("assert");
+
+function makeClassList(owner) {
+  const set = new Set();
+  return {
+    add(v) { set.add(v); },
+    remove(v) { set.delete(v); },
+    contains(v) { return set.has(v); },
+    toggle(v, force) {
+      const on = force === undefined ? !set.has(v) : Boolean(force);
+      if (on) set.add(v); else set.delete(v);
+      if (owner && owner.className !== undefined) owner.className = Array.from(set).join(" ");
+      return on;
+    },
+  };
+}
+function makeEl(tag) {
+  const attrs = {};
+  const listeners = {};
+  const children = [];
+  const el = {
+    tagName: String(tag || "").toUpperCase(),
+    id: "", className: "", textContent: "", type: "", value: "", hidden: false, disabled: false,
+    style: {}, dataset: {}, children,
+    classList: makeClassList(null),
+    setAttribute(k, v) { attrs[k] = String(v); if (k === "id") this.id = String(v); },
+    getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null; },
+    removeAttribute(k) { delete attrs[k]; },
+    appendChild(c) { children.push(c); c.parentNode = this; return c; },
+    removeChild(c) { const i = children.indexOf(c); if (i >= 0) children.splice(i, 1); },
+    addEventListener(ev, fn) { (listeners[ev] = listeners[ev] || []).push(fn); },
+    dispatch(ev, e) { (listeners[ev] || []).forEach(fn => fn(e || { preventDefault() {}, stopPropagation() {} })); },
+    querySelector() { return null; },
+    querySelectorAll() { return []; },
+    focus() { this.focused = true; },
+  };
+  el.classList = makeClassList(el);
+  return el;
+}
+
+const storage = {};
+const docListeners = {};
+const body = makeEl("body");
+const html = makeEl("html");
+const head = makeEl("head");
+const metaTheme = makeEl("meta");
+metaTheme.setAttribute("name", "theme-color");
+const term = { options: {}, cols: 80, rows: 24, fitCalls: 0, fit() { this.fitCalls++; }, focus() {} };
+const sandbox = {
+  module: { exports: {} }, exports: {}, console, Buffer, TextDecoder, Uint8Array,
+  setTimeout: (fn) => { if (typeof fn === "function") fn(); return 1; }, clearTimeout() {},
+  setInterval() { return 1; }, clearInterval() {},
+  window: {
+    innerWidth: 1200,
+    matchMedia: () => ({ matches: false, addEventListener() {}, removeEventListener() {} }),
+    term,
+    location: { reload() { sandbox.__reloaded = true; } },
+  },
+  document: {
+    readyState: "complete",
+    documentElement: html,
+    body,
+    head,
+    fonts: { ready: Promise.resolve() },
+    createElement: makeEl,
+    getElementById(id) {
+      const walk = (n) => {
+        if (!n) return null;
+        if (n.id === id) return n;
+        for (const c of (n.children || [])) { const r = walk(c); if (r) return r; }
+        return null;
+      };
+      return walk(body) || walk(head);
+    },
+    querySelector(sel) { if (sel === 'meta[name="theme-color"]') return metaTheme; return null; },
+    addEventListener(ev, fn) { (docListeners[ev] = docListeners[ev] || []).push(fn); },
+  },
+  localStorage: { getItem: (k) => Object.prototype.hasOwnProperty.call(storage, k) ? storage[k] : null, setItem: (k, v) => { storage[k] = String(v); } },
+  navigator: { clipboard: { writeText: async () => {} } },
+  WebSocket: function() { this.readyState = 0; this.send = () => {}; this.close = () => {}; },
+  fetch: async () => ({ ok: true, json: async () => ({ sessions: [] }), headers: { get() { return "application/json"; } } }),
+};
+sandbox.globalThis = sandbox;
+sandbox.window.WebSocket = sandbox.WebSocket;
+sandbox.window.document = sandbox.document;
+sandbox.window.localStorage = sandbox.localStorage;
+sandbox.window.navigator = sandbox.navigator;
+
+vm.createContext(sandbox);
+vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), sandbox);
+const api = sandbox.module.exports;
+const { installSidebarLayer, XTERM_LIGHT_THEME, XTERM_DARK_THEME } = api;
+
+// CSS/exports contract
+const src = fs.readFileSync(process.argv[1], "utf8");
+assert(src.includes("#F6F8FB"));
+assert(src.includes("#FFFFFF"));
+assert(src.includes("#EEF2F7"));
+assert(src.includes("#D0D8E2"));
+assert(src.includes("#111827"));
+assert(src.includes("#4B5563"));
+assert(src.includes("#0F766E"));
+assert(src.includes("#047857"));
+assert(src.includes("#B45309"));
+assert(src.includes("#B91C1C"));
+assert(src.includes("#0369A1"));
+assert(src.includes("var(--gd-accent,#5EEAD4)") || src.includes("var(--gd-accent, #5EEAD4)"));
+assert(src.includes("Inter"));
+assert(src.includes("Vazirmatn"));
+assert(src.includes("JetBrains Mono"));
+assert(src.includes("#web-shell-focus-restore-bar"));
+assert(src.includes("XTERM_LIGHT_THEME"));
+
+// Install and exercise DOM
+const ctrl = installSidebarLayer();
+
+// Sidebar CSS: connection dot rules present, no nested duplicate var(--gd-X,var(--gd-X,...)).
+const styleEl = sandbox.document.getElementById("web-shell-sidebar-style");
+assert(styleEl && typeof styleEl.textContent === "string");
+const css = styleEl.textContent;
+for (const needle of [".clws-title-wrap", ".clws-conn-dot", ".clws-conn-dot[data-state=disconnected]", "width:8px", "height:8px", "border-radius:999px"]) {
+  assert(css.includes(needle), "missing CSS: " + needle);
+}
+for (const dup of ["var(--gd-surface,var(--gd-", "var(--gd-text,var(--gd-", "var(--gd-muted,var(--gd-", "var(--gd-warning,var(--gd-"]) {
+  assert(!css.includes(dup), "nested duplicate: " + dup);
+}
+
+// Connection dot reflects WS failure state.
+const connDot = sandbox.document.getElementById("web-shell-conn-dot");
+assert(connDot, "conn dot missing");
+assert.strictEqual(connDot.dataset.state, "connected");
+assert(ctrl && typeof ctrl.setFailed === "function");
+ctrl.setFailed(true);
+assert.strictEqual(sandbox.document.getElementById("web-shell-conn-dot").dataset.state, "disconnected");
+ctrl.setFailed(false);
+assert.strictEqual(sandbox.document.getElementById("web-shell-conn-dot").dataset.state, "connected");
+
+// Theme toggle
+const themeBtn = sandbox.document.getElementById("web-shell-theme-toggle");
+const focusBtn = sandbox.document.getElementById("web-shell-focus-mode");
+const restoreBar = sandbox.document.getElementById("web-shell-focus-restore-bar");
+const exitFocus = sandbox.document.getElementById("web-shell-exit-focus");
+assert(themeBtn, "theme toggle missing");
+assert(focusBtn, "focus button missing");
+assert(restoreBar, "focus restore bar missing");
+assert(exitFocus, "exit focus missing");
+
+themeBtn.dispatch("click", { preventDefault() {}, stopPropagation() {} });
+assert.strictEqual(html.getAttribute("data-bs-theme"), "light");
+assert.strictEqual(storage["web-shell-theme"], "light");
+assert.strictEqual(metaTheme.getAttribute("content"), "#F6F8FB");
+assert.deepStrictEqual(term.options.theme, XTERM_LIGHT_THEME);
+
+themeBtn.dispatch("click", { preventDefault() {}, stopPropagation() {} });
+assert.strictEqual(html.getAttribute("data-bs-theme"), "dark");
+assert.strictEqual(storage["web-shell-theme"], "dark");
+assert.deepStrictEqual(term.options.theme, XTERM_DARK_THEME);
+
+// Alt+Shift+L toggles theme
+(docListeners["keydown"] || []).forEach(fn => fn({ key: "L", altKey: true, shiftKey: true, ctrlKey: false, metaKey: false, preventDefault() {}, target: { tagName: "BODY" } }));
+assert.strictEqual(html.getAttribute("data-bs-theme"), "light");
+
+// Focus mode + Alt+Shift+F
+focusBtn.dispatch("click", { preventDefault() {}, stopPropagation() {} });
+assert.strictEqual(body.classList.contains("clws-focus-mode"), true);
+assert.strictEqual(storage["web-shell-focus-mode"], "1");
+assert.strictEqual(restoreBar.hidden, false);
+assert.strictEqual(term.fitCalls > 0, true);
+
+(docListeners["keydown"] || []).forEach(fn => fn({ key: "F", altKey: true, shiftKey: true, ctrlKey: false, metaKey: false, preventDefault() {}, target: { tagName: "BODY" } }));
+assert.strictEqual(body.classList.contains("clws-focus-mode"), false);
+
+// Re-enter focus and ensure Escape does NOT exit focus (TUI safety)
+focusBtn.dispatch("click", { preventDefault() {}, stopPropagation() {} });
+assert.strictEqual(body.classList.contains("clws-focus-mode"), true);
+(docListeners["keydown"] || []).forEach(fn => fn({ key: "Escape", altKey: false, shiftKey: false, ctrlKey: false, metaKey: false, preventDefault() {}, target: { tagName: "BODY" } }));
+assert.strictEqual(body.classList.contains("clws-focus-mode"), true, "Escape must not exit focus mode");
+
+// Show controls exits focus
+exitFocus.dispatch("click", { preventDefault() {}, stopPropagation() {} });
+assert.strictEqual(body.classList.contains("clws-focus-mode"), false);
+
+// Fullscreen fallback: requestFullscreen missing -> CSS focus mode
+focusBtn.dispatch("click", { preventDefault() {}, stopPropagation() {} }); // enter focus
+const fsBtn = sandbox.document.getElementById("web-shell-focus-fullscreen");
+assert(fsBtn, "focus fullscreen button missing");
+fsBtn.dispatch("click", { preventDefault() {}, stopPropagation() {} });
+assert.strictEqual(body.classList.contains("clws-focus-mode"), true);
+
+// Fonts ready reapplies fontFamily and fit
+Promise.resolve().then(() => {
+  assert(String(term.options.fontFamily || "").includes("JetBrains Mono"));
+  console.log("SIDEBAR_THEME_FOCUS_FONT_OK");
+});
+"""
+    res = subprocess.run(
+        [
+            "node",
+            "-e",
+            node_script,
+            str(REPO_ROOT / "scripts" / "web-shell-sidebar.js"),
+        ],
+        capture_output=True,
+        text=True,
+        timeout=30,
+        check=False,
+    )
+    assert res.returncode == 0, f"stdout={res.stdout}\nstderr={res.stderr}"
+    assert "SIDEBAR_THEME_FOCUS_FONT_OK" in res.stdout
+
+
 def test_sidebar_toggle_changes_cache_key_and_omits_script(
     tmp_path: pathlib.Path,
 ) -> None:
@@ -2511,9 +2776,7 @@ def test_tmux_attach_url_arg_routes_to_target_and_registers_client_tag(
         assert tag not in names_after_tag, (
             f"client tag leaked as session: {names_after_tag}"
         )
-        tty_opt = _tmux(
-            env, "show-option", "-gqv", f"@clws_tty_{tag}"
-        ).stdout.strip()
+        tty_opt = _tmux(env, "show-option", "-gqv", f"@clws_tty_{tag}").stdout.strip()
         assert re.fullmatch(r"/dev/pts/[0-9]+", tty_opt), repr(tty_opt)

         proc, master = _spawn_attach(env, "web", ("work",))
@@ -2537,7 +2800,6 @@ def test_tmux_attach_url_arg_routes_to_target_and_registers_client_tag(
         _terminate(procs, masters)


-
 def test_tmux_tui_ergonomics_extended_keys_history_and_bash_enter(
     tmp_path: pathlib.Path,
 ) -> None:
@@ -2592,7 +2854,6 @@ def test_tmux_tui_ergonomics_extended_keys_history_and_bash_enter(
         _terminate(procs, masters)


-
 # ---------------------------------------------------------------------------
 # Task 491: Hook regression, stdlib loopback proxy, multi-tab in-place tree
 # ---------------------------------------------------------------------------
@@ -2653,9 +2914,9 @@ def _http_raw(
     return status, resp_headers, rest


-def _start_fake_upstream_ws_http() -> (
-    tuple[int, threading.Event, threading.Thread, list[str]]
-):
+def _start_fake_upstream_ws_http() -> tuple[
+    int, threading.Event, threading.Thread, list[str]
+]:
     """Start a minimal loopback HTTP + raw WebSocket echo upstream server."""
     srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
     srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
@@ -2759,6 +3020,19 @@ def test_creating_detached_session_and_window_never_triggers_no_current_client(
         _terminate(procs, masters)


+def test_mobile_uses_gd_tokens_and_focus_height() -> None:
+    """Mobile layer must follow DESIGN.md tokens and expand terminal in focus mode."""
+    src = MOBILE_JS.read_text(encoding="utf-8")
+    assert "var(--gd-surface" in src
+    assert "var(--gd-border" in src
+    assert "var(--gd-raised" in src
+    assert "var(--gd-text" in src
+    assert "var(--gd-sans" in src
+    # No hardcoded base colors without token fallback in the toolbar styles.
+    assert "#0b0e14" not in src.lower().replace("var(--gd-bg,#0b0e14)", "")
+    assert "clws-focus-mode" in src
+    assert "100dvh" in src
+

 def test_proxy_auth_origin_csrf_and_input_validation(
     tmp_path: pathlib.Path,
@@ -2798,11 +3072,17 @@ def test_proxy_auth_origin_csrf_and_input_validation(
         auth = _basic_auth(cred)
         origin = f"http://127.0.0.1:{proxy_port}"

+        def _assert_security_headers(hdrs: dict[str, str]) -> None:
+            assert hdrs.get("x-content-type-options") == "nosniff", hdrs
+            assert hdrs.get("x-frame-options") == "DENY", hdrs
+            assert hdrs.get("referrer-policy") == "no-referrer", hdrs
+
         for path in ("/", "/api/tmux/tree"):
             code, hdrs, _ = _http_raw(proxy_port, "GET", path)
             assert code == 401, (path, code)
             assert "www-authenticate" in hdrs
             assert hdrs.get("cache-control") == "no-store"
+            _assert_security_headers(hdrs)

         code, _, _ = _http_raw(
             proxy_port,
@@ -2812,15 +3092,17 @@ def test_proxy_auth_origin_csrf_and_input_validation(
         )
         assert code == 401

-        code, _, body = _http_raw(
+        code, hdrs, body = _http_raw(
             proxy_port, "GET", "/", headers={"Authorization": auth}
         )
         assert code == 200 and body == b"upstream-ok"
+        _assert_security_headers(hdrs)

         code, hdrs, body = _http_raw(
             proxy_port, "GET", "/api/tmux/tree", headers={"Authorization": auth}
         )
         assert code == 200
+        _assert_security_headers(hdrs)
         assert hdrs.get("cache-control") == "no-store"
         tree = json.loads(body.decode("utf-8"))
         assert any(s["name"] == "web" for s in tree["sessions"])
@@ -2894,6 +3176,9 @@ def test_proxy_auth_origin_csrf_and_input_validation(
             )
             assert code == expected, (path, payload, code)

+        # CDN-first (M1): no local vendored font files served from repo.
+        assert not (REPO_ROOT / "tools/prompt-composer/vendor/fonts").exists()
+
         code, _, _ = _http_raw(
             proxy_port,
             "GET",
@@ -2954,7 +3239,9 @@ def test_proxy_auth_origin_csrf_and_input_validation(
             if not tag_val:
                 break
             time.sleep(0.05)
-        assert tag_val == "", f"expected @clws_tty tag cleared on WS close, got {tag_val!r}"
+        assert tag_val == "", (
+            f"expected @clws_tty tag cleared on WS close, got {tag_val!r}"
+        )

         # T-M2: >16 KiB header block -> 431.
         code, _, _ = _http_raw(
@@ -3590,4 +3877,3 @@ def test_proxy_concurrent_api_requests_preserve_tab_isolation(
             check=False,
         )
         _terminate(procs, masters)
-
diff --git a/tools/prompt-composer/DECISIONS.md b/tools/prompt-composer/DECISIONS.md
index 0d1eac6..3698c5b 100644
--- a/tools/prompt-composer/DECISIONS.md
+++ b/tools/prompt-composer/DECISIONS.md
@@ -26,6 +26,6 @@
 ## [2026-12-16] ADR-004: Bootstrap JS loads from a pinned CDN

 - **Context:** ADR-003 keeps the OpenUI previewer local. The page also stored a downloaded `bootstrap.bundle.min.js`. The Manager asked every downloaded script to load from a CDN.
-- **Decision:** Bootstrap 5.3.3 JS loads from `https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js` with sha384 SRI. `bootstrap.min.css` stays in `vendor/`. `openui-preview.js` stays local.
+- **Decision:** Bootstrap 5.3.3 CSS/JS load from pinned jsDelivr CDN with sha384 SRI. Google Fonts load from Google Fonts v2 CDN (`display=swap`). No vendored third-party frontend assets. `openui-preview.js` stays local.
 - **Consequences:** The composer makes one script request to jsDelivr. OpenUI preview still makes no network call. A CDN miss leaves Bootstrap widgets unloaded while the stylesheet still paints.
 - **Rollback:** Restore `vendor/bootstrap.bundle.min.js` and the local script tag.
diff --git a/tools/prompt-composer/README.md b/tools/prompt-composer/README.md
index 521e091..27f4ac4 100644
--- a/tools/prompt-composer/README.md
+++ b/tools/prompt-composer/README.md
@@ -11,7 +11,7 @@ Standalone Graphite Desk web tool for composing a Brain↔Hands message and copy
 - `README.md` — This contract.
 - `DECISIONS.md` — Architectural decisions for the slice.
 - `theme.css` — Graphite Desk token adapter over the local Bootstrap stylesheet, including `.openui-*` preview styles.
-- `vendor/` — Local Bootstrap CSS only. Bootstrap JS loads from a pinned jsDelivr URL. No build step.
+- Bootstrap 5.3.3 CSS/JS and Google Fonts load from pinned CDNs (jsDelivr SRI + Google Fonts v2 `display=swap`). No vendored third-party frontend assets. No build step.

 ## Key Risks & Invariants

diff --git a/tools/prompt-composer/index.html b/tools/prompt-composer/index.html
index 0fd11d1..8923d3a 100644
--- a/tools/prompt-composer/index.html
+++ b/tools/prompt-composer/index.html
@@ -1,490 +1,841 @@
-<!DOCTYPE html>
+<!doctype html>
 <html lang="en" data-bs-theme="dark">
-<head>
-  <!--
+  <head>
+    <!--
     Prompt Composer — Cognitive Lead AI
     Standalone web tool that automates the Brain<->Hands copy-paste workflow.
-    Design: Graphite Desk (DESIGN.md). Styles: local Bootstrap CSS plus theme.css.
-    Bootstrap JS loads from a pinned jsDelivr URL. OpenUI preview stays local.
+    Design: Graphite Desk (DESIGN.md). Bootstrap 5.3.3 + Google Fonts load from pinned CDNs (SRI); theme.css stays local.
+    OpenUI preview stays local.
   -->
-  <meta charset="UTF-8">
-  <meta name="viewport" content="width=device-width, initial-scale=1.0">
-  <title>Prompt Composer — Cognitive Lead AI</title>
-  <link rel="stylesheet" href="vendor/bootstrap.min.css">
-  <link rel="stylesheet" href="theme.css">
-</head>
-<body>
-
-  <header class="border-bottom">
-    <div class="page page-wide d-flex align-items-center justify-content-between py-3">
-      <div>
-        <h1 class="h5 mb-0 fw-semibold">Prompt Composer</h1>
-        <p class="text-muted small mb-0">Automate the Brain ↔ Hands copy-paste workflow.</p>
-      </div>
-      <div class="d-flex align-items-center gap-2">
-        <button type="button" id="composer-theme-btn" class="btn btn-sm btn-outline-secondary" aria-label="Toggle color theme">Light</button>
-        <span class="badge text-bg-secondary">Cognitive Lead AI</span>
-      </div>
-    </div>
-  </header>
-
-  <main class="page page-wide">
-
-    <!-- Project tabs -->
-    <nav class="d-flex flex-column flex-sm-row justify-content-between align-items-sm-center gap-2 mb-4" aria-label="Project tabs">
-      <ul class="nav nav-tabs border-0 flex-nowrap overflow-auto w-100" id="tab-container"></ul>
-      <div class="d-flex gap-2 flex-shrink-0">
-        <button type="button" class="btn btn-sm btn-outline-secondary" onclick="createProject()">New</button>
-        <button type="button" class="btn btn-sm btn-outline-secondary" onclick="openManageModal()">Manage</button>
-      </div>
-    </nav>
-
-    <!-- 1. System instructions -->
-    <section class="card section-gap" aria-labelledby="system-instructions-heading">
-      <div class="card-header d-flex justify-content-between align-items-center">
-        <span id="system-instructions-heading">1 · System instructions</span>
+    <meta charset="UTF-8" />
+    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
+    <title>Prompt Composer — Cognitive Lead AI</title>
+    <link rel="preconnect" href="https://fonts.googleapis.com" />
+    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
+    <link
+      rel="stylesheet"
+      href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&family=Vazirmatn:wght@400;500;600;700&display=swap"
+    />
+    <link
+      rel="stylesheet"
+      href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css"
+      integrity="sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH"
+      crossorigin="anonymous"
+    />
+    <link rel="stylesheet" href="theme.css" />
+  </head>
+  <body>
+    <header class="border-bottom">
+      <div
+        class="page page-wide d-flex align-items-center justify-content-between py-3"
+      >
+        <div>
+          <h1 class="h5 mb-0 fw-semibold">Prompt Composer</h1>
+          <p class="text-muted small mb-0">
+            Automate the Brain ↔ Hands copy-paste workflow.
+          </p>
+        </div>
         <div class="d-flex align-items-center gap-2">
-          <select id="prompt-mode" class="form-select form-select-sm w-auto" aria-label="System prompt mode" onchange="onPromptModeChange()">
-            <option value="manual">Manual (AI Studio Courier)</option>
-            <option value="automatic">Automatic (Brain Bridge)</option>
-          </select>
-          <span id="fetch-status" class="text-muted fw-normal" style="text-transform:none;letter-spacing:0"></span>
+          <button
+            type="button"
+            id="composer-theme-btn"
+            class="btn btn-sm btn-outline-secondary"
+            aria-label="Toggle color theme"
+          >
+            Light
+          </button>
+          <span class="badge text-bg-secondary">Cognitive Lead AI</span>
         </div>
       </div>
-      <div class="card-body">
-        <div class="d-flex gap-2 mb-2">
-          <button type="button" class="btn btn-sm btn-primary" onclick="fetchSystemPrompt()">Fetch system prompt</button>
+    </header>
+
+    <main class="page page-wide">
+      <!-- Project tabs -->
+      <nav
+        class="d-flex flex-column flex-sm-row justify-content-between align-items-sm-center gap-2 mb-4"
+        aria-label="Project tabs"
+      >
+        <ul
+          class="nav nav-tabs border-0 flex-nowrap overflow-auto w-100"
+          id="tab-container"
+        ></ul>
+        <div class="d-flex gap-2 flex-shrink-0">
+          <button
+            type="button"
+            class="btn btn-sm btn-outline-secondary"
+            onclick="createProject()"
+          >
+            New
+          </button>
+          <button
+            type="button"
+            class="btn btn-sm btn-outline-secondary"
+            onclick="openManageModal()"
+          >
+            Manage
+          </button>
         </div>
-        <textarea id="system-prompt" rows="10" class="form-control form-control-sm" aria-label="System instructions"
-          placeholder="Loads from GitHub automatically. If the fetch fails, paste system-prompt.md here."></textarea>
-      </div>
-    </section>
-
-    <!-- 2. Manager message -->
-    <section class="card section-gap" aria-labelledby="manager-message-heading">
-      <div class="card-header" id="manager-message-heading">2 · Manager message</div>
-      <div class="card-body">
-        <p class="label mb-2">Preset commands</p>
-        <div class="d-flex flex-wrap gap-2 mb-3" role="group" aria-label="Preset commands">
-          <button type="button" class="chip" onclick="selectPreset('This is a new project. Start Phase 0.')">New project · Phase 0</button>
-          <button type="button" class="chip" onclick="selectPreset('This is an existing project. Start Phase 0.')">Existing project · Phase 0</button>
-          <button type="button" class="chip chip-info" onclick="selectPreset('Generate a <hands_discovery_task> for the task we are working on. Instruct the Hands to gather the necessary context: get and persist the project directory tree, read all Core SOP files (AGENTS.md, DESIGN.md, docs/architecture.md, docs/data_model.md, docs/conventions.md), extract vertical slice signatures for the relevant module, and compile everything into a single context report. Use the provided Project Tree as the target context when available. Do not proceed to implementation until the discovery context has been returned and reviewed.')">Task discovery</button>
-          <button type="button" class="chip chip-info" onclick="selectPreset('Load the code-search skill and collect context for the current task. Get the project directory tree, extract vertical slice signatures for the target module, and read all Core SOP files (AGENTS.md, DESIGN.md, docs/architecture.md, docs/data_model.md, docs/conventions.md). Compile everything into a single context report. Do NOT read the report yourself — return the file path to me.')">Collect context</button>
-          <button type="button" class="chip" onclick="selectPreset('A context report is provided in the Context Report section below. Please review it in full before generating any task or blueprint — it contains the authoritative project context gathered by the Hands.')">Context report review</button>
-          <button type="button" class="chip chip-success" onclick="selectPreset('Approved')">Approved</button>
-          <button type="button" class="chip chip-success" onclick="selectPreset('Approved for closure')">Approved for closure</button>
-          <button type="button" class="chip chip-warning" onclick="selectPreset('[QA Engineer], please perform adversarial testing.')">QA · adversarial testing</button>
-          <button type="button" class="chip chip-info" onclick="selectPreset('[Code Reviewer], please perform the final review.')">Code review · final</button>
-          <button type="button" class="chip chip-danger" onclick="selectPreset('Close task')">Close task</button>
-          <button type="button" class="chip" onclick="selectPreset('')">Custom</button>
+      </nav>
+
+      <!-- 1. System instructions -->
+      <section
+        class="card section-gap"
+        aria-labelledby="system-instructions-heading"
+      >
+        <div
+          class="card-header d-flex justify-content-between align-items-center"
+        >
+          <span id="system-instructions-heading">1 · System instructions</span>
+          <div class="d-flex align-items-center gap-2">
+            <select
+              id="prompt-mode"
+              class="form-select form-select-sm w-auto"
+              aria-label="System prompt mode"
+              onchange="onPromptModeChange()"
+            >
+              <option value="manual">Manual (AI Studio Courier)</option>
+              <option value="automatic">Automatic (Brain Bridge)</option>
+            </select>
+            <span
+              id="fetch-status"
+              class="text-muted fw-normal"
+              style="text-transform: none; letter-spacing: 0"
+            ></span>
+          </div>
+        </div>
+        <div class="card-body">
+          <div class="d-flex gap-2 mb-2">
+            <button
+              type="button"
+              class="btn btn-sm btn-primary"
+              onclick="fetchSystemPrompt()"
+            >
+              Fetch system prompt
+            </button>
+          </div>
+          <textarea
+            id="system-prompt"
+            rows="10"
+            class="form-control form-control-sm"
+            aria-label="System instructions"
+            placeholder="Loads from GitHub automatically. If the fetch fails, paste system-prompt.md here."
+          ></textarea>
+        </div>
+      </section>
+
+      <!-- 2. Manager message -->
+      <section
+        class="card section-gap"
+        aria-labelledby="manager-message-heading"
+      >
+        <div class="card-header" id="manager-message-heading">
+          2 · Manager message
+        </div>
+        <div class="card-body">
+          <p class="label mb-2">Preset commands</p>
+          <div
+            class="d-flex flex-wrap gap-2 mb-3"
+            role="group"
+            aria-label="Preset commands"
+          >
+            <button
+              type="button"
+              class="chip"
+              onclick="selectPreset('This is a new project. Start Phase 0.')"
+            >
+              New project · Phase 0
+            </button>
+            <button
+              type="button"
+              class="chip"
+              onclick="
+                selectPreset('This is an existing project. Start Phase 0.')
+              "
+            >
+              Existing project · Phase 0
+            </button>
+            <button
+              type="button"
+              class="chip chip-info"
+              onclick="
+                selectPreset(
+                  'Generate a <hands_discovery_task> for the task we are working on. Instruct the Hands to gather the necessary context: get and persist the project directory tree, read all Core SOP files (AGENTS.md, DESIGN.md, docs/architecture.md, docs/data_model.md, docs/conventions.md), extract vertical slice signatures for the relevant module, and compile everything into a single context report. Use the provided Project Tree as the target context when available. Do not proceed to implementation until the discovery context has been returned and reviewed.',
+                )
+              "
+            >
+              Task discovery
+            </button>
+            <button
+              type="button"
+              class="chip chip-info"
+              onclick="
+                selectPreset(
+                  'Load the code-search skill and collect context for the current task. Get the project directory tree, extract vertical slice signatures for the target module, and read all Core SOP files (AGENTS.md, DESIGN.md, docs/architecture.md, docs/data_model.md, docs/conventions.md). Compile everything into a single context report. Do NOT read the report yourself — return the file path to me.',
+                )
+              "
+            >
+              Collect context
+            </button>
+            <button
+              type="button"
+              class="chip"
+              onclick="
+                selectPreset(
+                  'A context report is provided in the Context Report section below. Please review it in full before generating any task or blueprint — it contains the authoritative project context gathered by the Hands.',
+                )
+              "
+            >
+              Context report review
+            </button>
+            <button
+              type="button"
+              class="chip chip-success"
+              onclick="selectPreset('Approved')"
+            >
+              Approved
+            </button>
+            <button
+              type="button"
+              class="chip chip-success"
+              onclick="selectPreset('Approved for closure')"
+            >
+              Approved for closure
+            </button>
+            <button
+              type="button"
+              class="chip chip-warning"
+              onclick="
+                selectPreset(
+                  '[QA Engineer], please perform adversarial testing.',
+                )
+              "
+            >
+              QA · adversarial testing
+            </button>
+            <button
+              type="button"
+              class="chip chip-info"
+              onclick="
+                selectPreset(
+                  '[Code Reviewer], please perform the final review.',
+                )
+              "
+            >
+              Code review · final
+            </button>
+            <button
+              type="button"
+              class="chip chip-danger"
+              onclick="selectPreset('Close task')"
+            >
+              Close task
+            </button>
+            <button type="button" class="chip" onclick="selectPreset('')">
+              Custom
+            </button>
+          </div>
+
+          <label for="manager-message" class="form-label">Command</label>
+          <textarea
+            id="manager-message"
+            rows="4"
+            class="form-control form-control-sm mb-3"
+            aria-label="Manager message"
+            placeholder="The selected preset appears here. For Custom, type your command."
+          ></textarea>
+
+          <label for="custom-notes" class="form-label"
+            >Custom notes (optional)</label
+          >
+          <textarea
+            id="custom-notes"
+            rows="3"
+            class="form-control form-control-sm"
+            aria-label="Custom notes"
+            placeholder="Extra instructions or context for the Orchestrator."
+          ></textarea>
+        </div>
+      </section>
+
+      <!-- 3. Project tree -->
+      <section class="card section-gap" aria-labelledby="project-tree-heading">
+        <div class="card-header d-flex justify-content-between">
+          <span id="project-tree-heading">3 · Project tree</span>
+          <span
+            class="text-muted fw-normal"
+            style="text-transform: none; letter-spacing: 0"
+            >optional</span
+          >
+        </div>
+        <div class="card-body">
+          <textarea
+            id="project-tree"
+            rows="8"
+            class="form-control form-control-sm"
+            aria-label="Project tree"
+            placeholder="Paste a directory tree or subtree. Included as a # Project Tree section when non-empty."
+          ></textarea>
+        </div>
+      </section>
+
+      <!-- 4. Context report -->
+      <section
+        class="card section-gap"
+        aria-labelledby="context-report-heading"
+      >
+        <div class="card-header d-flex justify-content-between">
+          <span id="context-report-heading">4 · Context report</span>
+          <span
+            class="text-muted fw-normal"
+            style="text-transform: none; letter-spacing: 0"
+            >optional</span
+          >
+        </div>
+        <div class="card-body">
+          <textarea
+            id="context-report"
+            rows="8"
+            class="form-control form-control-sm"
+            aria-label="Context report"
+            placeholder="Paste a context report. Included as a # Context Report section when non-empty."
+          ></textarea>
+        </div>
+      </section>
+
+      <!-- 5. Task file -->
+      <section class="card section-gap" aria-labelledby="task-file-heading">
+        <div class="card-header" id="task-file-heading">5 · Task file</div>
+        <div class="card-body">
+          <textarea
+            id="task-file"
+            rows="10"
+            class="form-control form-control-sm"
+            aria-label="Task file"
+            placeholder="Paste a task file, e.g. tasks/qa/XX-task-name.md."
+          ></textarea>
+        </div>
+      </section>
+
+      <!-- 6. Output -->
+      <section class="card section-gap" aria-labelledby="output-heading">
+        <div
+          class="card-header d-flex justify-content-between align-items-center"
+        >
+          <span id="output-heading">6 · Output</span>
+          <span
+            id="copy-status"
+            class="text-muted fw-normal"
+            style="text-transform: none; letter-spacing: 0"
+          ></span>
+        </div>
+        <div class="card-body">
+          <div class="d-flex gap-2 mb-3">
+            <button
+              type="button"
+              class="btn btn-sm btn-primary"
+              onclick="generateMarkdown()"
+            >
+              Generate markdown
+            </button>
+            <button
+              type="button"
+              class="btn btn-sm btn-outline-secondary"
+              onclick="copyToClipboard()"
+            >
+              Copy
+            </button>
+          </div>
+          <textarea
+            id="output"
+            rows="14"
+            readonly
+            class="form-control form-control-sm"
+            aria-label="Generated markdown"
+          ></textarea>
+        </div>
+      </section>
+
+      <!-- 7. OpenUI Lang Visual Preview -->
+      <section class="card section-gap" aria-labelledby="openui-heading">
+        <div
+          class="card-header d-flex justify-content-between align-items-center"
+        >
+          <span id="openui-heading">7 · OpenUI Lang Visual Preview</span>
+          <a
+            href="https://www.openui.com/debug"
+            target="_blank"
+            rel="noopener noreferrer"
+            class="small text-decoration-none"
+            >Open in OpenUI Debug (openui.com/debug)</a
+          >
+        </div>
+        <div class="card-body">
+          <div class="d-flex flex-wrap gap-2 mb-2">
+            <button
+              type="button"
+              class="btn btn-sm btn-primary"
+              onclick="renderOpenUIPreview()"
+            >
+              Render OpenUI
+            </button>
+            <button
+              type="button"
+              class="btn btn-sm btn-outline-secondary"
+              onclick="loadOpenUISample()"
+            >
+              Load Sample
+            </button>
+            <span
+              id="openui-status"
+              class="text-muted small align-self-center ms-2"
+            ></span>
+          </div>
+          <textarea
+            id="openui-input"
+            rows="8"
+            class="form-control form-control-sm mb-3"
+            aria-label="OpenUI Lang input"
+            placeholder="Paste an ```openui-lang ... ``` block here to preview offline with Graphite Desk tokens."
+          ></textarea>
+          <div id="openui-render-output" aria-live="polite"></div>
+        </div>
+      </section>
+    </main>
+
+    <footer class="page page-wide text-muted small pb-4">
+      Prompt Composer — Cognitive Lead AI HQ · ZAC-compliant (this tool makes no
+      commits)
+    </footer>
+
+    <!-- Manage projects -->
+    <dialog id="manage-modal" class="gd-dialog">
+      <div class="p-4">
+        <div class="d-flex justify-content-between align-items-center mb-3">
+          <h2 class="h6 mb-0">Manage projects</h2>
+          <button
+            type="button"
+            class="btn btn-sm btn-outline-secondary"
+            onclick="closeManageModal()"
+            aria-label="Close"
+          >
+            Cancel
+          </button>
+        </div>
+        <ul
+          id="modal-project-list"
+          class="list-unstyled mb-3"
+          style="max-height: 18rem; overflow-y: auto"
+        ></ul>
+        <div class="d-flex justify-content-end">
+          <button
+            type="button"
+            class="btn btn-sm btn-primary"
+            onclick="closeManageModal()"
+          >
+            Done
+          </button>
         </div>
+      </div>
+    </dialog>
+
+    <script
+      src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"
+      integrity="sha384-YvpcrYf0tY3lHB60NNkmXc5s9fDVZLESaAA55NDzOxhy9GkcIdslK1eN7N6jIeHz"
+      crossorigin="anonymous"
+    ></script>
+    <script src="openui-preview.js"></script>
+    <script>
+      /**
+       * Prompt Composer — Cognitive Lead AI
+       * Vanilla JavaScript, no external runtime dependency.
+       * Functions stay on the global scope because inline handlers call them.
+       */
+
+      const SYSTEM_PROMPT_URLS = {
+        manual:
+          "https://raw.githubusercontent.com/mokhtarabadi/cognitive-lead-hq/main/system-prompt.manual.md",
+        automatic:
+          "https://raw.githubusercontent.com/mokhtarabadi/cognitive-lead-hq/main/system-prompt.md",
+      };
+
+      /** @type {{ activeProject: string, projects: Record<string, Record<string, string>> }} */
+      let appState = { activeProject: "Default", projects: {} };
+      const STORAGE_KEY = "promptComposerState";
+      const TEXTAREA_IDS = [
+        "system-prompt",
+        "manager-message",
+        "custom-notes",
+        "project-tree",
+        "context-report",
+        "task-file",
+      ];

-        <label for="manager-message" class="form-label">Command</label>
-        <textarea id="manager-message" rows="4" class="form-control form-control-sm mb-3" aria-label="Manager message"
-          placeholder="The selected preset appears here. For Custom, type your command."></textarea>
+      function loadState() {
+        const saved = localStorage.getItem(STORAGE_KEY);
+        if (saved) {
+          try {
+            appState = JSON.parse(saved);
+          } catch (e) {
+            console.error("Failed to parse state", e);
+          }
+        }
+        if (!appState.projects || Object.keys(appState.projects).length === 0) {
+          appState.projects = { Default: getEmptyProjectState() };
+          appState.activeProject = "Default";
+        }
+        if (!appState.projects[appState.activeProject]) {
+          appState.activeProject = Object.keys(appState.projects)[0];
+        }
+      }

-        <label for="custom-notes" class="form-label">Custom notes (optional)</label>
-        <textarea id="custom-notes" rows="3" class="form-control form-control-sm" aria-label="Custom notes"
-          placeholder="Extra instructions or context for the Orchestrator."></textarea>
-      </div>
-    </section>
+      function saveState() {
+        try {
+          localStorage.setItem(STORAGE_KEY, JSON.stringify(appState));
+        } catch (e) {
+          console.error("localStorage quota exceeded", e);
+        }
+      }

-    <!-- 3. Project tree -->
-    <section class="card section-gap" aria-labelledby="project-tree-heading">
-      <div class="card-header d-flex justify-content-between">
-        <span id="project-tree-heading">3 · Project tree</span>
-        <span class="text-muted fw-normal" style="text-transform:none;letter-spacing:0">optional</span>
-      </div>
-      <div class="card-body">
-        <textarea id="project-tree" rows="8" class="form-control form-control-sm" aria-label="Project tree"
-          placeholder="Paste a directory tree or subtree. Included as a # Project Tree section when non-empty."></textarea>
-      </div>
-    </section>
+      function getEmptyProjectState() {
+        return {
+          "system-prompt": "",
+          "prompt-mode": "manual",
+          "manager-message": "",
+          "custom-notes": "",
+          "project-tree": "",
+          "context-report": "",
+          "task-file": "",
+        };
+      }

-    <!-- 4. Context report -->
-    <section class="card section-gap" aria-labelledby="context-report-heading">
-      <div class="card-header d-flex justify-content-between">
-        <span id="context-report-heading">4 · Context report</span>
-        <span class="text-muted fw-normal" style="text-transform:none;letter-spacing:0">optional</span>
-      </div>
-      <div class="card-body">
-        <textarea id="context-report" rows="8" class="form-control form-control-sm" aria-label="Context report"
-          placeholder="Paste a context report. Included as a # Context Report section when non-empty."></textarea>
-      </div>
-    </section>
-
-    <!-- 5. Task file -->
-    <section class="card section-gap" aria-labelledby="task-file-heading">
-      <div class="card-header" id="task-file-heading">5 · Task file</div>
-      <div class="card-body">
-        <textarea id="task-file" rows="10" class="form-control form-control-sm" aria-label="Task file"
-          placeholder="Paste a task file, e.g. tasks/qa/XX-task-name.md."></textarea>
-      </div>
-    </section>
+      function syncDOMToState() {
+        const proj = appState.projects[appState.activeProject];
+        TEXTAREA_IDS.forEach((id) => {
+          const el = document.getElementById(id);
+          if (el) proj[id] = el.value;
+        });
+        const modeSelect = document.getElementById("prompt-mode");
+        if (modeSelect) proj["prompt-mode"] = modeSelect.value || "manual";
+        saveState();
+      }

-    <!-- 6. Output -->
-    <section class="card section-gap" aria-labelledby="output-heading">
-      <div class="card-header d-flex justify-content-between align-items-center">
-        <span id="output-heading">6 · Output</span>
-        <span id="copy-status" class="text-muted fw-normal" style="text-transform:none;letter-spacing:0"></span>
-      </div>
-      <div class="card-body">
-        <div class="d-flex gap-2 mb-3">
-          <button type="button" class="btn btn-sm btn-primary" onclick="generateMarkdown()">Generate markdown</button>
-          <button type="button" class="btn btn-sm btn-outline-secondary" onclick="copyToClipboard()">Copy</button>
-        </div>
-        <textarea id="output" rows="14" readonly class="form-control form-control-sm" aria-label="Generated markdown"></textarea>
-      </div>
-    </section>
+      function syncStateToDOM() {
+        const proj = appState.projects[appState.activeProject];
+        TEXTAREA_IDS.forEach((id) => {
+          const el = document.getElementById(id);
+          if (el) el.value = proj[id] || "";
+        });
+        const modeSelect = document.getElementById("prompt-mode");
+        if (modeSelect) modeSelect.value = proj["prompt-mode"] || "manual";
+      }

-    <!-- 7. OpenUI Lang Visual Preview -->
-    <section class="card section-gap" aria-labelledby="openui-heading">
-      <div class="card-header d-flex justify-content-between align-items-center">
-        <span id="openui-heading">7 · OpenUI Lang Visual Preview</span>
-        <a href="https://www.openui.com/debug" target="_blank" rel="noopener noreferrer" class="small text-decoration-none">Open in OpenUI Debug (openui.com/debug)</a>
-      </div>
-      <div class="card-body">
-        <div class="d-flex flex-wrap gap-2 mb-2">
-          <button type="button" class="btn btn-sm btn-primary" onclick="renderOpenUIPreview()">Render OpenUI</button>
-          <button type="button" class="btn btn-sm btn-outline-secondary" onclick="loadOpenUISample()">Load Sample</button>
-          <span id="openui-status" class="text-muted small align-self-center ms-2"></span>
-        </div>
-        <textarea id="openui-input" rows="8" class="form-control form-control-sm mb-3" aria-label="OpenUI Lang input"
-          placeholder="Paste an ```openui-lang ... ``` block here to preview offline with Graphite Desk tokens."></textarea>
-        <div id="openui-render-output" aria-live="polite"></div>
-      </div>
-    </section>
+      function switchProject(name) {
+        syncDOMToState();
+        appState.activeProject = name;
+        syncStateToDOM();
+        renderTabs();
+      }

-  </main>
+      function createProject() {
+        const name = prompt("Enter new project name:")?.trim();
+        if (!name) return;
+        if (appState.projects[name]) {
+          alert("Project already exists!");
+          return;
+        }
+        syncDOMToState();
+        appState.projects[name] = getEmptyProjectState();
+        appState.activeProject = name;
+        syncStateToDOM();
+        saveState();
+        renderTabs();
+        renderManageList();
+      }

-  <footer class="page page-wide text-muted small pb-4">
-    Prompt Composer — Cognitive Lead AI HQ · ZAC-compliant (this tool makes no commits)
-  </footer>
+      function renameProject(oldName) {
+        const newName = prompt("Rename project to:", oldName)?.trim();
+        if (!newName || newName === oldName) return;
+        if (appState.projects[newName]) {
+          alert("Project name already exists!");
+          return;
+        }
+        appState.projects[newName] = appState.projects[oldName];
+        delete appState.projects[oldName];
+        if (appState.activeProject === oldName)
+          appState.activeProject = newName;
+        saveState();
+        renderTabs();
+        renderManageList();
+      }

-  <!-- Manage projects -->
-  <dialog id="manage-modal" class="gd-dialog">
-    <div class="p-4">
-      <div class="d-flex justify-content-between align-items-center mb-3">
-        <h2 class="h6 mb-0">Manage projects</h2>
-        <button type="button" class="btn btn-sm btn-outline-secondary" onclick="closeManageModal()" aria-label="Close">Cancel</button>
-      </div>
-      <ul id="modal-project-list" class="list-unstyled mb-3" style="max-height:18rem;overflow-y:auto"></ul>
-      <div class="d-flex justify-content-end">
-        <button type="button" class="btn btn-sm btn-primary" onclick="closeManageModal()">Done</button>
-      </div>
-    </div>
-  </dialog>
-
-  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js" integrity="sha384-YvpcrYf0tY3lHB60NNkmXc5s9fDVZLESaAA55NDzOxhy9GkcIdslK1eN7N6jIeHz" crossorigin="anonymous"></script>
-  <script src="openui-preview.js"></script>
-  <script>
-    /**
-     * Prompt Composer — Cognitive Lead AI
-     * Vanilla JavaScript, no external runtime dependency.
-     * Functions stay on the global scope because inline handlers call them.
-     */
-
-    const SYSTEM_PROMPT_URLS = {
-      manual: 'https://raw.githubusercontent.com/mokhtarabadi/cognitive-lead-hq/main/system-prompt.manual.md',
-      automatic: 'https://raw.githubusercontent.com/mokhtarabadi/cognitive-lead-hq/main/system-prompt.md',
-    };
-
-    /** @type {{ activeProject: string, projects: Record<string, Record<string, string>> }} */
-    let appState = { activeProject: 'Default', projects: {} };
-    const STORAGE_KEY = 'promptComposerState';
-    const TEXTAREA_IDS = ['system-prompt', 'manager-message', 'custom-notes', 'project-tree', 'context-report', 'task-file'];
-
-    function loadState() {
-      const saved = localStorage.getItem(STORAGE_KEY);
-      if (saved) {
-        try { appState = JSON.parse(saved); } catch (e) { console.error('Failed to parse state', e); }
+      function deleteProject(name) {
+        if (Object.keys(appState.projects).length <= 1) {
+          alert("Cannot delete the last project.");
+          return;
+        }
+        if (!confirm(`Delete "${name}"? All its data will be lost.`)) return;
+        delete appState.projects[name];
+        if (appState.activeProject === name) {
+          appState.activeProject = Object.keys(appState.projects)[0];
+          syncStateToDOM();
+        }
+        saveState();
+        renderTabs();
+        renderManageList();
       }
-      if (!appState.projects || Object.keys(appState.projects).length === 0) {
-        appState.projects = { 'Default': getEmptyProjectState() };
-        appState.activeProject = 'Default';
+
+      function renderTabs() {
+        const container = document.getElementById("tab-container");
+        container.innerHTML = "";
+        Object.keys(appState.projects).forEach((name) => {
+          const li = document.createElement("li");
+          li.className = "nav-item";
+          const btn = document.createElement("button");
+          btn.type = "button";
+          btn.className =
+            "nav-link" + (name === appState.activeProject ? " active" : "");
+          btn.textContent = name;
+          btn.setAttribute(
+            "aria-current",
+            name === appState.activeProject ? "page" : "false",
+          );
+          btn.onclick = () => switchProject(name);
+          li.appendChild(btn);
+          container.appendChild(li);
+        });
       }
-      if (!appState.projects[appState.activeProject]) {
-        appState.activeProject = Object.keys(appState.projects)[0];
+
+      function openManageModal() {
+        renderManageList();
+        document.getElementById("manage-modal").showModal();
       }
-    }
-
-    function saveState() {
-      try { localStorage.setItem(STORAGE_KEY, JSON.stringify(appState)); }
-      catch (e) { console.error('localStorage quota exceeded', e); }
-    }
-
-    function getEmptyProjectState() {
-      return { 'system-prompt': '', 'prompt-mode': 'manual', 'manager-message': '', 'custom-notes': '', 'project-tree': '', 'context-report': '', 'task-file': '' };
-    }
-
-    function syncDOMToState() {
-      const proj = appState.projects[appState.activeProject];
-      TEXTAREA_IDS.forEach(id => {
-        const el = document.getElementById(id);
-        if (el) proj[id] = el.value;
-      });
-      const modeSelect = document.getElementById('prompt-mode');
-      if (modeSelect) proj['prompt-mode'] = modeSelect.value || 'manual';
-      saveState();
-    }
-
-    function syncStateToDOM() {
-      const proj = appState.projects[appState.activeProject];
-      TEXTAREA_IDS.forEach(id => {
-        const el = document.getElementById(id);
-        if (el) el.value = proj[id] || '';
-      });
-      const modeSelect = document.getElementById('prompt-mode');
-      if (modeSelect) modeSelect.value = proj['prompt-mode'] || 'manual';
-    }
-
-    function switchProject(name) {
-      syncDOMToState();
-      appState.activeProject = name;
-      syncStateToDOM();
-      renderTabs();
-    }
-
-    function createProject() {
-      const name = prompt('Enter new project name:')?.trim();
-      if (!name) return;
-      if (appState.projects[name]) { alert('Project already exists!'); return; }
-      syncDOMToState();
-      appState.projects[name] = getEmptyProjectState();
-      appState.activeProject = name;
-      syncStateToDOM();
-      saveState();
-      renderTabs();
-      renderManageList();
-    }
-
-    function renameProject(oldName) {
-      const newName = prompt('Rename project to:', oldName)?.trim();
-      if (!newName || newName === oldName) return;
-      if (appState.projects[newName]) { alert('Project name already exists!'); return; }
-      appState.projects[newName] = appState.projects[oldName];
-      delete appState.projects[oldName];
-      if (appState.activeProject === oldName) appState.activeProject = newName;
-      saveState();
-      renderTabs();
-      renderManageList();
-    }
-
-    function deleteProject(name) {
-      if (Object.keys(appState.projects).length <= 1) { alert('Cannot delete the last project.'); return; }
-      if (!confirm(`Delete "${name}"? All its data will be lost.`)) return;
-      delete appState.projects[name];
-      if (appState.activeProject === name) {
-        appState.activeProject = Object.keys(appState.projects)[0];
-        syncStateToDOM();
+      function closeManageModal() {
+        document.getElementById("manage-modal").close();
       }
-      saveState();
-      renderTabs();
-      renderManageList();
-    }
-
-    function renderTabs() {
-      const container = document.getElementById('tab-container');
-      container.innerHTML = '';
-      Object.keys(appState.projects).forEach(name => {
-        const li = document.createElement('li');
-        li.className = 'nav-item';
-        const btn = document.createElement('button');
-        btn.type = 'button';
-        btn.className = 'nav-link' + (name === appState.activeProject ? ' active' : '');
-        btn.textContent = name;
-        btn.setAttribute('aria-current', name === appState.activeProject ? 'page' : 'false');
-        btn.onclick = () => switchProject(name);
-        li.appendChild(btn);
-        container.appendChild(li);
-      });
-    }
-
-    function openManageModal() { renderManageList(); document.getElementById('manage-modal').showModal(); }
-    function closeManageModal() { document.getElementById('manage-modal').close(); }
-
-    function renderManageList() {
-      const list = document.getElementById('modal-project-list');
-      list.innerHTML = '';
-      Object.keys(appState.projects).forEach(name => {
-        const li = document.createElement('li');
-        li.className = 'd-flex justify-content-between align-items-center gap-3 py-2 border-bottom';
-
-        const span = document.createElement('span');
-        span.className = 'text-truncate';
-        span.textContent = name + (name === appState.activeProject ? ' (active)' : '');
-
-        const actions = document.createElement('div');
-        actions.className = 'd-flex gap-2 flex-shrink-0';
-
-        const renameBtn = document.createElement('button');
-        renameBtn.type = 'button';
-        renameBtn.textContent = 'Rename';
-        renameBtn.className = 'btn btn-sm btn-outline-secondary';
-        renameBtn.onclick = () => renameProject(name);
-
-        const delBtn = document.createElement('button');
-        delBtn.type = 'button';
-        delBtn.textContent = 'Delete';
-        delBtn.className = 'btn btn-sm btn-outline-danger';
-        delBtn.disabled = Object.keys(appState.projects).length <= 1;
-        delBtn.onclick = () => deleteProject(name);
-
-        actions.appendChild(renameBtn);
-        actions.appendChild(delBtn);
-        li.appendChild(span);
-        li.appendChild(actions);
-        list.appendChild(li);
-      });
-    }
-
-    async function fetchSystemPrompt() {
-      const textarea = document.getElementById('system-prompt');
-      const status = document.getElementById('fetch-status');
-      const modeSelect = document.getElementById('prompt-mode');
-      const proj = appState.projects[appState.activeProject];
-      const mode = (modeSelect && modeSelect.value) || proj['prompt-mode'] || 'manual';
-      status.textContent = `Fetching ${mode}…`;
-      try {
-        const response = await fetch(SYSTEM_PROMPT_URLS[mode]);
-        if (!response.ok) throw new Error(`HTTP ${response.status}`);
-        const text = await response.text();
-        textarea.value = text;
-        proj['system-prompt'] = text;
-        status.textContent = `${mode} · ${(text.length / 1024).toFixed(1)} KB`;
-        saveState();
-      } catch (error) {
-        status.textContent = `Fetch failed (${error.message}) — paste manually.`;
+
+      function renderManageList() {
+        const list = document.getElementById("modal-project-list");
+        list.innerHTML = "";
+        Object.keys(appState.projects).forEach((name) => {
+          const li = document.createElement("li");
+          li.className =
+            "d-flex justify-content-between align-items-center gap-3 py-2 border-bottom";
+
+          const span = document.createElement("span");
+          span.className = "text-truncate";
+          span.textContent =
+            name + (name === appState.activeProject ? " (active)" : "");
+
+          const actions = document.createElement("div");
+          actions.className = "d-flex gap-2 flex-shrink-0";
+
+          const renameBtn = document.createElement("button");
+          renameBtn.type = "button";
+          renameBtn.textContent = "Rename";
+          renameBtn.className = "btn btn-sm btn-outline-secondary";
+          renameBtn.onclick = () => renameProject(name);
+
+          const delBtn = document.createElement("button");
+          delBtn.type = "button";
+          delBtn.textContent = "Delete";
+          delBtn.className = "btn btn-sm btn-outline-danger";
+          delBtn.disabled = Object.keys(appState.projects).length <= 1;
+          delBtn.onclick = () => deleteProject(name);
+
+          actions.appendChild(renameBtn);
+          actions.appendChild(delBtn);
+          li.appendChild(span);
+          li.appendChild(actions);
+          list.appendChild(li);
+        });
       }
-    }
-
-    function onPromptModeChange() {
-      syncDOMToState();
-      fetchSystemPrompt();
-    }
-
-    function selectPreset(command) {
-      const textarea = document.getElementById('manager-message');
-      textarea.value = command;
-      textarea.focus();
-      syncDOMToState();
-    }
-
-    function generateMarkdown() {
-      const systemPrompt = document.getElementById('system-prompt').value.trim();
-      const managerMessage = document.getElementById('manager-message').value.trim();
-      const customNotes = document.getElementById('custom-notes').value.trim();
-      const projectTree = document.getElementById('project-tree').value.trim();
-      const contextReport = document.getElementById('context-report').value.trim();
-      const taskFile = document.getElementById('task-file').value.trim();
-
-      let managerBlock = managerMessage;
-      if (customNotes) managerBlock = managerBlock ? `${managerBlock}\n\n${customNotes}` : customNotes;
-
-      const sections = [
-        '# System Instructions',
-        systemPrompt || '_No system prompt provided._',
-        '', '---', '',
-        '# Manager Message',
-        managerBlock || '_No manager message provided._',
-      ];

-      if (projectTree) sections.push('', '---', '', '# Project Tree', projectTree);
-      if (contextReport) sections.push('', '---', '', '# Context Report', contextReport);
-
-      sections.push('', '---', '', '# Task File', taskFile || '_No task file provided._');
-      document.getElementById('output').value = sections.join('\n');
-    }
-
-    async function copyToClipboard() {
-      const output = document.getElementById('output');
-      const status = document.getElementById('copy-status');
-      try {
-        await navigator.clipboard.writeText(output.value);
-        status.textContent = 'Copied';
-      } catch (error) {
-        output.focus();
-        output.select();
-        status.textContent = 'Clipboard unavailable — press Ctrl+C';
+      async function fetchSystemPrompt() {
+        const textarea = document.getElementById("system-prompt");
+        const status = document.getElementById("fetch-status");
+        const modeSelect = document.getElementById("prompt-mode");
+        const proj = appState.projects[appState.activeProject];
+        const mode =
+          (modeSelect && modeSelect.value) || proj["prompt-mode"] || "manual";
+        status.textContent = `Fetching ${mode}…`;
+        try {
+          const response = await fetch(SYSTEM_PROMPT_URLS[mode]);
+          if (!response.ok) throw new Error(`HTTP ${response.status}`);
+          const text = await response.text();
+          textarea.value = text;
+          proj["system-prompt"] = text;
+          status.textContent = `${mode} · ${(text.length / 1024).toFixed(1)} KB`;
+          saveState();
+        } catch (error) {
+          status.textContent = `Fetch failed (${error.message}) — paste manually.`;
+        }
       }
-      setTimeout(() => { status.textContent = ''; }, 3000);
-    }
-
-    const OPENUI_SAMPLE = [
-      '```openui-lang',
-      'root = Stack([hdr, kpis, tbl, chart, note, steps])',
-      'hdr = CardHeader("Q3 Platform Telemetry", "Verified across 5 Hands harnesses")',
-      'kpis = KeyValue([{label: "Active Daemons", value: "9 / 9"}, {label: "Suite Pass", value: "100%"}, {label: "Token Savings", value: "-52.8%"}])',
-      'tbl = Table([Col("Region", ["NA", "EU", "APAC"]), Col("Revenue ($K)", [420, 310, 180], "number"), Col("YoY (%)", [18.5, 14.2, 9.8], "number")])',
-      'chart = BarChart(["NA", "EU", "APAC"], [Series("Q3 Revenue ($K)", [420, 310, 180])])',
-      'note = Callout("success", "Zero-Autonomous-Commit Active", "All 5 CLI harnesses enforce ZAC git write denies.")',
-      'steps = Steps([{title: "ACP Daemons", markdown: "Zed ACP persistent daemons live", status: "done"}, {title: "5-Harness Autonomy", markdown: "All 5 adapters aligned", status: "done"}, {title: "OpenUI Previewer", markdown: "Zero-CDN Composer renderer ready", status: "current"}])',
-      '```'
-    ].join('\n');
-
-    function renderOpenUIPreview() {
-      const inputEl = document.getElementById('openui-input');
-      const outputEl = document.getElementById('openui-render-output');
-      const statusEl = document.getElementById('openui-status');
-      if (!inputEl || !outputEl || !window.OpenUIPreview) return;
-      const raw = inputEl.value.trim();
-      if (!raw) {
-        outputEl.innerHTML = '';
-        if (statusEl) statusEl.textContent = '';
-        return;
+
+      function onPromptModeChange() {
+        syncDOMToState();
+        fetchSystemPrompt();
       }
-      const parsed = window.OpenUIPreview.parseOpenUILang(raw);
-      outputEl.innerHTML = window.OpenUIPreview.renderOpenUIHtml(raw);
-      if (statusEl) {
-        statusEl.textContent = parsed.errors.length
-          ? `${parsed.statementCount} statements (${parsed.errors.length} warning)`
-          : `${parsed.statementCount} statements rendered`;
+
+      function selectPreset(command) {
+        const textarea = document.getElementById("manager-message");
+        textarea.value = command;
+        textarea.focus();
+        syncDOMToState();
       }
-    }
-
-    function loadOpenUISample() {
-      const inputEl = document.getElementById('openui-input');
-      if (!inputEl) return;
-      inputEl.value = OPENUI_SAMPLE;
-      renderOpenUIPreview();
-    }
-
-    document.addEventListener('DOMContentLoaded', () => {
-      loadState();
-      syncStateToDOM();
-      renderTabs();
-      TEXTAREA_IDS.forEach(id => {
-        const el = document.getElementById(id);
-        if (el) el.addEventListener('input', syncDOMToState);
-      });
-      const openuiInput = document.getElementById('openui-input');
-      if (openuiInput) openuiInput.addEventListener('input', renderOpenUIPreview);

-      function applyComposerTheme(theme) {
-        document.documentElement.setAttribute('data-bs-theme', theme);
-        const btn = document.getElementById('composer-theme-btn');
-        if (btn) btn.textContent = theme === 'light' ? 'Dark' : 'Light';
+      function generateMarkdown() {
+        const systemPrompt = document
+          .getElementById("system-prompt")
+          .value.trim();
+        const managerMessage = document
+          .getElementById("manager-message")
+          .value.trim();
+        const customNotes = document
+          .getElementById("custom-notes")
+          .value.trim();
+        const projectTree = document
+          .getElementById("project-tree")
+          .value.trim();
+        const contextReport = document
+          .getElementById("context-report")
+          .value.trim();
+        const taskFile = document.getElementById("task-file").value.trim();
+
+        let managerBlock = managerMessage;
+        if (customNotes)
+          managerBlock = managerBlock
+            ? `${managerBlock}\n\n${customNotes}`
+            : customNotes;
+
+        const sections = [
+          "# System Instructions",
+          systemPrompt || "_No system prompt provided._",
+          "",
+          "---",
+          "",
+          "# Manager Message",
+          managerBlock || "_No manager message provided._",
+        ];
+
+        if (projectTree)
+          sections.push("", "---", "", "# Project Tree", projectTree);
+        if (contextReport)
+          sections.push("", "---", "", "# Context Report", contextReport);
+
+        sections.push(
+          "",
+          "---",
+          "",
+          "# Task File",
+          taskFile || "_No task file provided._",
+        );
+        document.getElementById("output").value = sections.join("\n");
       }
-      function toggleComposerTheme() {
-        const cur = document.documentElement.getAttribute('data-bs-theme') === 'light' ? 'light' : 'dark';
-        const next = cur === 'light' ? 'dark' : 'light';
-        try { localStorage.setItem('gd_theme', next); } catch (e) {}
-        applyComposerTheme(next);
+
+      async function copyToClipboard() {
+        const output = document.getElementById("output");
+        const status = document.getElementById("copy-status");
+        try {
+          await navigator.clipboard.writeText(output.value);
+          status.textContent = "Copied";
+        } catch (error) {
+          output.focus();
+          output.select();
+          status.textContent = "Clipboard unavailable — press Ctrl+C";
+        }
+        setTimeout(() => {
+          status.textContent = "";
+        }, 3000);
       }
-      // Bind theme toggle via addEventListener (avoid global scope closure issue).
-      const themeBtn = document.getElementById('composer-theme-btn');
-      if (themeBtn) themeBtn.addEventListener('click', toggleComposerTheme);
-      window.toggleComposerTheme = toggleComposerTheme;
-      (function initComposerTheme() {
-        let saved = null;
-        try { saved = localStorage.getItem('gd_theme'); } catch (e) {}
-        if (!saved && window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches) {
-          saved = 'light';
+
+      const OPENUI_SAMPLE = [
+        "```openui-lang",
+        "root = Stack([hdr, kpis, tbl, chart, note, steps])",
+        'hdr = CardHeader("Q3 Platform Telemetry", "Verified across 5 Hands harnesses")',
+        'kpis = KeyValue([{label: "Active Daemons", value: "9 / 9"}, {label: "Suite Pass", value: "100%"}, {label: "Token Savings", value: "-52.8%"}])',
+        'tbl = Table([Col("Region", ["NA", "EU", "APAC"]), Col("Revenue ($K)", [420, 310, 180], "number"), Col("YoY (%)", [18.5, 14.2, 9.8], "number")])',
+        'chart = BarChart(["NA", "EU", "APAC"], [Series("Q3 Revenue ($K)", [420, 310, 180])])',
+        'note = Callout("success", "Zero-Autonomous-Commit Active", "All 5 CLI harnesses enforce ZAC git write denies.")',
+        'steps = Steps([{title: "ACP Daemons", markdown: "Zed ACP persistent daemons live", status: "done"}, {title: "5-Harness Autonomy", markdown: "All 5 adapters aligned", status: "done"}, {title: "OpenUI Previewer", markdown: "Zero-CDN Composer renderer ready", status: "current"}])',
+        "```",
+      ].join("\n");
+
+      function renderOpenUIPreview() {
+        const inputEl = document.getElementById("openui-input");
+        const outputEl = document.getElementById("openui-render-output");
+        const statusEl = document.getElementById("openui-status");
+        if (!inputEl || !outputEl || !window.OpenUIPreview) return;
+        const raw = inputEl.value.trim();
+        if (!raw) {
+          outputEl.innerHTML = "";
+          if (statusEl) statusEl.textContent = "";
+          return;
+        }
+        const parsed = window.OpenUIPreview.parseOpenUILang(raw);
+        outputEl.innerHTML = window.OpenUIPreview.renderOpenUIHtml(raw);
+        if (statusEl) {
+          statusEl.textContent = parsed.errors.length
+            ? `${parsed.statementCount} statements (${parsed.errors.length} warning)`
+            : `${parsed.statementCount} statements rendered`;
+        }
+      }
+
+      function loadOpenUISample() {
+        const inputEl = document.getElementById("openui-input");
+        if (!inputEl) return;
+        inputEl.value = OPENUI_SAMPLE;
+        renderOpenUIPreview();
+      }
+
+      document.addEventListener("DOMContentLoaded", () => {
+        loadState();
+        syncStateToDOM();
+        renderTabs();
+        TEXTAREA_IDS.forEach((id) => {
+          const el = document.getElementById(id);
+          if (el) el.addEventListener("input", syncDOMToState);
+        });
+        const openuiInput = document.getElementById("openui-input");
+        if (openuiInput)
+          openuiInput.addEventListener("input", renderOpenUIPreview);
+
+        function applyComposerTheme(theme) {
+          document.documentElement.setAttribute("data-bs-theme", theme);
+          const btn = document.getElementById("composer-theme-btn");
+          if (btn) btn.textContent = theme === "light" ? "Dark" : "Light";
         }
-        applyComposerTheme(saved === 'light' ? 'light' : 'dark');
-      })();
-      if (!appState.projects[appState.activeProject]['system-prompt']) fetchSystemPrompt();
-    });
-  </script>
-</body>
+        function toggleComposerTheme() {
+          const cur =
+            document.documentElement.getAttribute("data-bs-theme") === "light"
+              ? "light"
+              : "dark";
+          const next = cur === "light" ? "dark" : "light";
+          try {
+            localStorage.setItem("gd_theme", next);
+          } catch (e) {}
+          applyComposerTheme(next);
+        }
+        // Bind theme toggle via addEventListener (avoid global scope closure issue).
+        const themeBtn = document.getElementById("composer-theme-btn");
+        if (themeBtn) themeBtn.addEventListener("click", toggleComposerTheme);
+        window.toggleComposerTheme = toggleComposerTheme;
+        (function initComposerTheme() {
+          let saved = null;
+          try {
+            saved = localStorage.getItem("gd_theme");
+          } catch (e) {}
+          if (
+            !saved &&
+            window.matchMedia &&
+            window.matchMedia("(prefers-color-scheme: light)").matches
+          ) {
+            saved = "light";
+          }
+          applyComposerTheme(saved === "light" ? "light" : "dark");
+        })();
+        if (!appState.projects[appState.activeProject]["system-prompt"])
+          fetchSystemPrompt();
+      });
+    </script>
+  </body>
 </html>
diff --git a/tools/prompt-composer/theme.css b/tools/prompt-composer/theme.css
index b0d30ed..9850abf 100644
--- a/tools/prompt-composer/theme.css
+++ b/tools/prompt-composer/theme.css
@@ -1,5 +1,6 @@
 /* Graphite Desk theme for Bootstrap 5.3 — see DESIGN.md at the repo root.
-   Tokens are authoritative; Bootstrap variables are the adapter. */
+   Tokens are authoritative; Bootstrap variables are the adapter.
+   Fonts load via Google Fonts v2 CDN (display=swap); see DESIGN.md. */
 :root {
   --gd-bg: #0b0e14;
   --gd-surface: #141a23;
@@ -14,8 +15,11 @@
   --gd-warning: #fbbf24;
   --gd-danger: #f87171;
   --gd-info: #7dd3fc;
-  --gd-sans: "Inter", "Vazirmatn", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
-  --gd-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
+  --gd-sans:
+    "Inter", "Vazirmatn", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto,
+    sans-serif;
+  --gd-mono:
+    "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
   --bs-body-font-family: var(--gd-sans);
   --bs-body-font-size: 14px;
   --bs-font-monospace: var(--gd-mono);
@@ -95,9 +99,17 @@ body {
 }

 /* Layout */
-.page { max-width: 960px; margin: 0 auto; padding: 24px 24px 32px; }
-.page-wide { max-width: 1200px; }
-.section-gap { margin-bottom: 24px; }
+.page {
+  max-width: 960px;
+  margin: 0 auto;
+  padding: 24px 24px 32px;
+}
+.page-wide {
+  max-width: 1200px;
+}
+.section-gap {
+  margin-bottom: 24px;
+}
 .label {
   font-size: 11px;
   font-weight: 600;
@@ -127,8 +139,15 @@ body {
 }

 /* Buttons */
-.btn { border-radius: 6px; font-size: 13px; font-weight: 500; }
-.btn-sm { border-radius: 6px; font-size: 12px; }
+.btn {
+  border-radius: 6px;
+  font-size: 13px;
+  font-weight: 500;
+}
+.btn-sm {
+  border-radius: 6px;
+  font-size: 12px;
+}
 .btn-primary {
   --bs-btn-bg: var(--gd-accent);
   --bs-btn-border-color: var(--gd-accent);
@@ -165,33 +184,64 @@ body {
   padding: 3px 10px;
   line-height: 1.5;
 }
-.chip:hover { border-color: var(--gd-muted); }
-.chip[aria-pressed="true"] { border-color: var(--gd-accent); color: var(--gd-accent); }
-.chip-info { color: var(--gd-info); border-color: rgba(125, 211, 252, 0.45); }
-.chip-success { color: var(--gd-success); border-color: rgba(52, 211, 153, 0.45); }
-.chip-warning { color: var(--gd-warning); border-color: rgba(251, 191, 36, 0.45); }
-.chip-danger { color: var(--gd-danger); border-color: rgba(248, 113, 113, 0.45); }
+.chip:hover {
+  border-color: var(--gd-muted);
+}
+.chip[aria-pressed="true"] {
+  border-color: var(--gd-accent);
+  color: var(--gd-accent);
+}
+.chip-info {
+  color: var(--gd-info);
+  border-color: rgba(125, 211, 252, 0.45);
+}
+.chip-success {
+  color: var(--gd-success);
+  border-color: rgba(52, 211, 153, 0.45);
+}
+.chip-warning {
+  color: var(--gd-warning);
+  border-color: rgba(251, 191, 36, 0.45);
+}
+.chip-danger {
+  color: var(--gd-danger);
+  border-color: rgba(248, 113, 113, 0.45);
+}

 /* Forms */
-.form-control, .form-select {
+.form-control,
+.form-select {
   background: var(--gd-bg);
   border-color: var(--gd-border);
   color: var(--gd-text);
   border-radius: 6px;
   font-size: 13px;
 }
-.form-control:focus, .form-select:focus {
+.form-control:focus,
+.form-select:focus {
   background: var(--gd-bg);
   color: var(--gd-text);
   border-color: var(--gd-accent);
   box-shadow: 0 0 0 3px var(--bs-focus-ring-color);
 }
-.form-control::placeholder { color: var(--gd-muted); }
-textarea.form-control { font-family: var(--gd-mono); line-height: 1.5; }
-.form-label { font-size: 12px; color: var(--gd-muted); margin-bottom: 4px; }
+.form-control::placeholder {
+  color: var(--gd-muted);
+}
+textarea.form-control {
+  font-family: var(--gd-mono);
+  line-height: 1.5;
+}
+.form-label {
+  font-size: 12px;
+  color: var(--gd-muted);
+  margin-bottom: 4px;
+}

 /* Tabs */
-.nav-tabs { border-bottom: 1px solid var(--gd-border); gap: 4px; }
+.nav-tabs {
+  border-bottom: 1px solid var(--gd-border);
+  gap: 4px;
+}
 .nav-tabs .nav-link {
   border: 0;
   border-bottom: 2px solid transparent;
@@ -201,7 +251,10 @@ textarea.form-control { font-family: var(--gd-mono); line-height: 1.5; }
   padding: 6px 12px;
   border-radius: 6px 6px 0 0;
 }
-.nav-tabs .nav-link:hover { color: var(--gd-text); background: var(--gd-raised); }
+.nav-tabs .nav-link:hover {
+  color: var(--gd-text);
+  background: var(--gd-raised);
+}
 .nav-tabs .nav-link.active {
   color: var(--gd-text);
   background: transparent;
@@ -209,7 +262,12 @@ textarea.form-control { font-family: var(--gd-mono); line-height: 1.5; }
 }

 /* Badges */
-.badge { font-family: var(--gd-mono); font-size: 11px; border-radius: 4px; padding: 2px 6px; }
+.badge {
+  font-family: var(--gd-mono);
+  font-size: 11px;
+  border-radius: 4px;
+  padding: 2px 6px;
+}

 /* Dialog */
 dialog.gd-dialog {
@@ -221,11 +279,19 @@ dialog.gd-dialog {
   padding: 0;
   width: min(480px, 92vw);
 }
-dialog.gd-dialog::backdrop { background: rgba(4, 7, 12, 0.72); }
+dialog.gd-dialog::backdrop {
+  background: rgba(4, 7, 12, 0.72);
+}

-.mono { font-family: var(--gd-mono); }
-.text-muted { color: var(--gd-muted) !important; }
-a { color: var(--gd-accent); }
+.mono {
+  font-family: var(--gd-mono);
+}
+.text-muted {
+  color: var(--gd-muted) !important;
+}
+a {
+  color: var(--gd-accent);
+}

 /* OpenUI Lang Visual Previewer (Graphite Desk tokens, zero-CDN) */
 .openui-surface {
@@ -234,9 +300,18 @@ a { color: var(--gd-accent); }
   border-radius: 10px;
   padding: 16px;
 }
-.openui-stack { display: flex; gap: 14px; }
-.openui-stack-column { flex-direction: column; }
-.openui-stack-row { flex-direction: row; flex-wrap: wrap; align-items: stretch; }
+.openui-stack {
+  display: flex;
+  gap: 14px;
+}
+.openui-stack-column {
+  flex-direction: column;
+}
+.openui-stack-row {
+  flex-direction: row;
+  flex-wrap: wrap;
+  align-items: stretch;
+}
 .openui-card {
   background: var(--gd-surface);
   border: 1px solid var(--gd-border);
@@ -246,12 +321,34 @@ a { color: var(--gd-accent); }
   flex-direction: column;
   gap: 12px;
 }
-.openui-card-header { border-bottom: 1px solid var(--gd-border); padding-bottom: 8px; }
-.openui-title { font-size: 15px; font-weight: 600; color: var(--gd-text); }
-.openui-subtitle { font-size: 12px; color: var(--gd-muted); margin-top: 2px; }
-.openui-text { margin: 0; color: var(--gd-text); font-size: 13px; line-height: 1.5; }
-.openui-text-small { font-size: 12px; color: var(--gd-muted); }
-.openui-text-large-heavy { font-size: 15px; font-weight: 600; }
+.openui-card-header {
+  border-bottom: 1px solid var(--gd-border);
+  padding-bottom: 8px;
+}
+.openui-title {
+  font-size: 15px;
+  font-weight: 600;
+  color: var(--gd-text);
+}
+.openui-subtitle {
+  font-size: 12px;
+  color: var(--gd-muted);
+  margin-top: 2px;
+}
+.openui-text {
+  margin: 0;
+  color: var(--gd-text);
+  font-size: 13px;
+  line-height: 1.5;
+}
+.openui-text-small {
+  font-size: 12px;
+  color: var(--gd-muted);
+}
+.openui-text-large-heavy {
+  font-size: 15px;
+  font-weight: 600;
+}
 .openui-kv-grid {
   display: grid;
   grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
@@ -263,7 +360,12 @@ a { color: var(--gd-accent); }
   border-radius: 6px;
   padding: 10px 12px;
 }
-.openui-kv-val { font-size: 16px; font-weight: 600; color: var(--gd-accent); margin-top: 2px; }
+.openui-kv-val {
+  font-size: 16px;
+  font-weight: 600;
+  color: var(--gd-accent);
+  margin-top: 2px;
+}
 .openui-table {
   color: var(--gd-text);
   border-color: var(--gd-border);
@@ -276,7 +378,10 @@ a { color: var(--gd-accent); }
   border-bottom-color: var(--gd-border);
   background: var(--gd-surface);
 }
-.openui-table td { border-color: var(--gd-border); vertical-align: middle; }
+.openui-table td {
+  border-color: var(--gd-border);
+  vertical-align: middle;
+}
 .openui-chart {
   background: var(--gd-surface);
   border: 1px solid var(--gd-border);
@@ -290,24 +395,70 @@ a { color: var(--gd-accent); }
   gap: 10px;
   margin-bottom: 6px;
 }
-.openui-bar-row:last-child { margin-bottom: 0; }
-.openui-bar-label { font-size: 12px; color: var(--gd-muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
-.openui-bar-track { background: var(--gd-raised); border-radius: 4px; height: 10px; overflow: hidden; }
-.openui-bar-fill { background: var(--gd-accent); height: 100%; border-radius: 4px; }
-.openui-bar-val { font-size: 12px; color: var(--gd-text); text-align: right; }
+.openui-bar-row:last-child {
+  margin-bottom: 0;
+}
+.openui-bar-label {
+  font-size: 12px;
+  color: var(--gd-muted);
+  overflow: hidden;
+  text-overflow: ellipsis;
+  white-space: nowrap;
+}
+.openui-bar-track {
+  background: var(--gd-raised);
+  border-radius: 4px;
+  height: 10px;
+  overflow: hidden;
+}
+.openui-bar-fill {
+  background: var(--gd-accent);
+  height: 100%;
+  border-radius: 4px;
+}
+.openui-bar-val {
+  font-size: 12px;
+  color: var(--gd-text);
+  text-align: right;
+}
 .openui-callout {
   border-radius: 8px;
   padding: 10px 14px;
   border: 1px solid var(--gd-border);
   font-size: 13px;
 }
-.openui-callout-info { background: rgba(125, 211, 252, 0.10); border-color: rgba(125, 211, 252, 0.45); color: var(--gd-info); }
-.openui-callout-success { background: rgba(52, 211, 153, 0.10); border-color: rgba(52, 211, 153, 0.45); color: var(--gd-success); }
-.openui-callout-warning { background: rgba(251, 191, 36, 0.10); border-color: rgba(251, 191, 36, 0.45); color: var(--gd-warning); }
-.openui-callout-danger { background: rgba(248, 113, 113, 0.10); border-color: rgba(248, 113, 113, 0.45); color: var(--gd-danger); }
-.openui-callout-title { font-weight: 600; margin-bottom: 2px; }
-.openui-callout-body { color: var(--gd-text); }
-.openui-steps { display: flex; flex-direction: column; gap: 8px; }
+.openui-callout-info {
+  background: rgba(125, 211, 252, 0.1);
+  border-color: rgba(125, 211, 252, 0.45);
+  color: var(--gd-info);
+}
+.openui-callout-success {
+  background: rgba(52, 211, 153, 0.1);
+  border-color: rgba(52, 211, 153, 0.45);
+  color: var(--gd-success);
+}
+.openui-callout-warning {
+  background: rgba(251, 191, 36, 0.1);
+  border-color: rgba(251, 191, 36, 0.45);
+  color: var(--gd-warning);
+}
+.openui-callout-danger {
+  background: rgba(248, 113, 113, 0.1);
+  border-color: rgba(248, 113, 113, 0.45);
+  color: var(--gd-danger);
+}
+.openui-callout-title {
+  font-weight: 600;
+  margin-bottom: 2px;
+}
+.openui-callout-body {
+  color: var(--gd-text);
+}
+.openui-steps {
+  display: flex;
+  flex-direction: column;
+  gap: 8px;
+}
 .openui-step {
   display: flex;
   align-items: flex-start;
@@ -323,13 +474,34 @@ a { color: var(--gd-accent); }
   border-radius: 8px;
   padding: 12px 14px;
 }
-.openui-tabs { display: flex; flex-direction: column; gap: 10px; }
+.openui-tabs {
+  display: flex;
+  flex-direction: column;
+  gap: 10px;
+}
 .openui-tab-section {
   background: var(--gd-surface);
   border: 1px solid var(--gd-border);
   border-radius: 8px;
   padding: 12px;
 }
-.openui-sources { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 4px; }
-.openui-code { background: var(--gd-surface); border: 1px solid var(--gd-border); border-radius: 6px; padding: 10px; font-size: 12px; margin: 0; }
-.openui-generic { border: 1px dashed var(--gd-border); border-radius: 6px; padding: 8px 10px; font-size: 12.5px; }
+.openui-sources {
+  display: flex;
+  flex-wrap: wrap;
+  gap: 6px;
+  margin-top: 4px;
+}
+.openui-code {
+  background: var(--gd-surface);
+  border: 1px solid var(--gd-border);
+  border-radius: 6px;
+  padding: 10px;
+  font-size: 12px;
+  margin: 0;
+}
+.openui-generic {
+  border: 1px dashed var(--gd-border);
+  border-radius: 6px;
+  padding: 8px 10px;
+  font-size: 12.5px;
+}
diff --git a/tools/prompt-composer/vendor/bootstrap.min.css b/tools/prompt-composer/vendor/bootstrap.min.css
deleted file mode 100644
index 3993414..0000000
Binary files a/tools/prompt-composer/vendor/bootstrap.min.css and /dev/null differ
```
<!-- END_GIT_DIFF -->

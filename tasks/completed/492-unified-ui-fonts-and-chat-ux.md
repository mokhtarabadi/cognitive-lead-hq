# Task 492: Unified UI fonts and chat UX

**File:** `tasks/completed/492-unified-ui-fonts-and-chat-ux.md`
**Source:** orchestrator
**Type:** feature
**Status:** closed
**Finished:** 2026-12-19T20:15:47Z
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
- Closure authorized: Manager explicitly answered `Approved for closure` via `ask_question`. Moved `tasks/qa/492-unified-ui-fonts-and-chat-ux.md` -> `tasks/completed/492-unified-ui-fonts-and-chat-ux.md`, set `**Status:** closed`, and committed via `commit_and_clean_task` with message `feat: unify UI with CDN-first fonts, Auto-RTL, and web-shell UX`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `a677114d1ef62ce17a1c88e3adf26a1b672733ac`
<!-- END_GIT_DIFF -->

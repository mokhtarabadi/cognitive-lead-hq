# Task 540: Brain Viewer Right Toolbar, Focus Mode, and Wide Chat Layout

**File:** `tasks/completed/540-brain-viewer-right-toolbar-focus-mode-and-wide-chat.md`
**Source:** manager
**Type:** improvement
**Status:** closed
**Finished:** 2026-12-29T14:26:29Z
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
- **Closure full-suite command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q`
- **Closure full-suite actual:** `905 passed, 176 warnings in 159.02s (0:02:39)`
- **Closure full-suite exit code:** `0`
- **Closure syntax:** `node --check brain-viewer/static/viewer.js` exit `0`
- **Closure docs sync:** `python3 scripts/check_docs_sync.py` printed `docs-sync: OK`, exit `0`
- **Closure offline smoke:** `python3 scripts/smoke_test_setup.py --offline` printed `Summary: 48/48 passed`, exit `0`
- **Closure stack skip:** repo root `/home/mohammad/cognitive-lead-hq`; markers `pyproject.toml, package.json`; matched stack skills empty; reason Step 8 task-closure workflow with zero application code edits.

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

### Step 8 Closure Verdicts & PO Approval (2026-12-29T14:21:01Z)

- QA Round 2 verdict: `VERDICT: QA_PASSED` (Round 1 defects `B1`–`B3` verified fixed with RED-to-GREEN coverage across `50 passed` viewer tests, `node --check`, `docs-sync: OK`, and ephemeral headless Chromium `browser-qa` at `1440x900`, `800x900`, and `390x844`).
- Final Code Review verdict: `APPROVED` -> `PO_REVIEW_PENDING` (zero blockers, zero should-fix; non-blocking `[NIT]` notes only).
- Manager PO closure approval: `"Approved for closure"` at `2026-12-29T14:21:01Z` (`2026-12-29T15:21:01+01:00`), confirmed in both Brain ACP Chat and Hands chat outside closure XML.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `9c2ef458439324cc1c77cbae9f52cad830446cf1`
<!-- END_GIT_DIFF -->

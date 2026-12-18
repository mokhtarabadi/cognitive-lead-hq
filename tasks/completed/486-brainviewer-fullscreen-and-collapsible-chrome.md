# Task 486: BrainViewer Fullscreen Toggle and Collapsible Surrounding Chrome

**File:** `tasks/completed/486-brainviewer-fullscreen-and-collapsible-chrome.md`
**Source:** telegram
**Type:** feature
**Status:** closed
**Finished:** 2026-12-18T07:20:25Z
**Submitted:** 2026-12-18T07:07:57Z
**Started:** 2026-12-18T07:03:07Z
**Estimate:** 3h
**Deadline:** 2026-12-19

## Source Context

## Goal

Add a fullscreen/focus toggle to the BrainViewer panel and allow surrounding UI chrome (top header options, sidebar, meta bar) to collapse so the user can focus exclusively on the chat pane.

## Original Message (Persian)

```text
باید یه کلید اضافه کنم به پنل BrainViewer که وقتی بزنم فول اسکرین بشه.
همین‌طور، یعنی اون آیتم‌های دور صفحه، مثلاً مثل آپشن‌های بالا اینا، قابلیت بسته شدن داشته باشن، بسته بشن، فوکوس بشه فقط روی صفحه چت.
#task
```

## English Translation

I need to add a button to the BrainViewer panel so that when I click it, it goes fullscreen. Also, the items around the screen—for example, the top options and similar controls—should be collapsible so they can be closed and the focus stays solely on the chat pane.

## Refactored Prompt

```xml
<role>
You are a Senior Frontend & UI/UX Engineer specializing in accessible, responsive web interfaces for the BrainViewer ACP Chat panel (`mcp-brain-viewer/static/`).
</role>

<system_context>
Scope: code. You are modifying the BrainViewer web UI (`mcp-brain-viewer/static/index.html`, `mcp-brain-viewer/static/viewer.css`, `mcp-brain-viewer/static/viewer.js`) and its test suite (`tests/test_brain_viewer.py`). The backend is an aiohttp/Starlette ACP chat server (`mcp-brain-viewer/server.py`) serving static assets with `no-store` cache headers.
</system_context>

<agentic_reasoning>
Before editing any file, keep private analysis internal and emit a <justification> block with four fields (decision, evidence, corrections, next) covering:
1. Layout state transitions between normal, collapsed-chrome (focus mode), and browser Fullscreen API (plus graceful fallback when Fullscreen API is unavailable or blocked).
2. Keyboard and pointer accessibility (e.g., `aria-expanded`, `aria-pressed`, Escape/restore path so the user is never trapped without a visible restore button).
3. CSS grid/flex containment so `#feed-viewport` and `#composer-form` expand cleanly when `#inbox-sidebar`, `.app-header` controls, and `#acp-meta-bar` are collapsed.
4. Grounding all DOM IDs and CSS selectors against `mcp-brain-viewer/static/index.html` and `viewer.css`.
</agentic_reasoning>

<constraints>
- You MUST preserve existing header/sidebar functionality when not in focus/fullscreen mode.
- You MUST provide a persistent, clearly reachable restore/exit button when top options and sidebar are collapsed.
- You MUST NOT break mobile/desktop sidebar toggle behavior (`#btn-sidebar-toggle`) or existing keyboard shortcuts in `viewer.js`.
- You MUST update `mcp-brain-viewer/README.md` / `DECISIONS.md` if UI state contracts change, and add regression coverage in `tests/test_brain_viewer.py`.
- You MUST NOT emit placeholder code or assume DOM selectors without verifying them in `index.html` and `viewer.js`.
</constraints>

<output_format>
Provide the minimal implementation diff across `mcp-brain-viewer/static/*` and `tests/test_brain_viewer.py`, followed by a verification checklist containing the exact `rtk test` command, exit code, and modified file list.
</output_format>
```

## Relevant Code Context

- `mcp-brain-viewer/static/index.html` (L25-82): `#viewer-view` houses `#inbox-sidebar` (L26-52), `.chat-stage` (L55), `.app-header` with `#btn-sidebar-toggle`, `#session-controls`, `#conn-badge`, `.header-actions` (`#btn-theme-toggle`, `#btn-logout`) (L56-81), and `#acp-meta-bar` (L82).
- `mcp-brain-viewer/static/index.html` (L84-128): `#feed-viewport` and `#composer-form` form the core chat pane.
- `mcp-brain-viewer/static/viewer.css` & `mcp-brain-viewer/static/viewer.js`: control layout sizing, sidebar visibility, and header button event handlers.
- `tests/test_brain_viewer.py`: frontend/backend test suite for BrainViewer.

## AI Analysis & Opinion

- **Root Cause / Gap:** BrainViewer currently exposes `#btn-sidebar-toggle` (hidden on wide viewports) for the inbox sidebar, but lacks a dedicated focus/fullscreen toggle and has no mechanism to collapse `.app-header` options (`#session-controls`, `#acp-meta-bar`, `.header-actions`) to maximize chat viewport space.
- **Recommended Fix:**
  1. Add a fullscreen/focus toggle button in `.header-actions` (e.g., `#btn-fullscreen-toggle`) and a compact floating/corner restore button (visible only when chrome is collapsed) so the user can always exit focus mode.
  2. Support both browser Fullscreen API (`document.documentElement.requestFullscreen()` / `document.exitFullscreen()` with `fullscreenchange` sync) and a CSS focus-mode class (e.g., `.focus-mode` / `.chrome-collapsed`) that collapses `#inbox-sidebar`, `#acp-meta-bar`, and secondary `.app-header` options while keeping `#feed-viewport` + `#composer-form` full-height.
  3. Optionally persist focus/collapsed preference in `localStorage` if appropriate, while ensuring `Escape` or the restore button cleanly restores chrome.
- **Files to Change:** `mcp-brain-viewer/static/index.html`, `mcp-brain-viewer/static/viewer.css`, `mcp-brain-viewer/static/viewer.js`, `tests/test_brain_viewer.py`.
- **Risks:** Users could feel trapped if the restore control is hidden alongside `.app-header`; keeping a dedicated floating exit/expand pill visible in focus mode mitigates this. Also ensure Fullscreen API rejection in headless/sandboxed browsers falls back cleanly to CSS focus mode.

## Local TODOs

- [x] Initial codebase exploration (`mcp-brain-viewer/static/viewer.css`, `viewer.js`, `index.html`)
- [x] Design and implement fullscreen + collapsible chrome toggle and restore control
- [x] Add unit/DOM tests in `tests/test_brain_viewer.py`
- [x] Verify functionality and run test suite

## Phase 1: Task Claiming, TDD Red Tests, Markup & `DESIGN.md` Styles

- [x] **Step 1:** Claim Task 486 and record the approved selection reference.
- [x] **Step 2:** (TDD — Red First) Add `test_node_viewer_js_focus_fullscreen_and_swipe_actions()` to `tests/test_brain_viewer.py` and extend `test_ui_uses_cdn_mermaid_sse_done_turn_error_and_optgroup()`.
- [x] **Step 3:** Update `mcp-brain-viewer/static/index.html` and `mcp-brain-viewer/static/viewer.css`.

## Phase 2: Focus Mode, Fullscreen API + Fallback, Swipe + `⋯` Row Actions & Escape Chain

- [x] **Step 4:** Implement Focus Mode, Browser Fullscreen API with graceful CSS fallback, and floating restore pill in `mcp-brain-viewer/static/viewer.js`.
- [x] **Step 5:** Implement single-open swipe-to-reveal + `⋯` sidebar row actions, outside-click close, and unified `Escape` priority chain in `mcp-brain-viewer/static/viewer.js`.

## Phase 3: Verification, Living & Project Docs & QA Transition

- [x] **Step 6:** Run full test verification (`node --check` + `rtk test ... pytest tests/test_brain_viewer.py`) and record evidence.
- [x] **Step 7:** Update Living Folder Docs & Project Docs (`mcp-brain-viewer/README.md`, `mcp-brain-viewer/DECISIONS.md`, `docs/brain-viewer.md`).
- [x] **Step 8:** Update `CHANGELOG.md` via Parse-Then-Append.
- [x] **Step 9:** Finalize Execution Log, check AC/DoD boxes, run `lint_task_file`, check staged diff, and call `custom_context_qa_transition`.

## Acceptance Criteria

- [x] BrainViewer provides a visible button to enter/exit fullscreen mode (`requestFullscreen` with graceful CSS fallback).
- [x] Surrounding chrome items (top header options, meta bar, and sidebar) can be collapsed so only the chat feed and composer remain in focus, with a clear, always-accessible control to restore them.
- [x] Existing sidebar toggle, theme toggle, session controls, and composer interactions continue working without regressions, verified by `tests/test_brain_viewer.py`.

## Verification Evidence

- **Syntax check:** `node --check mcp-brain-viewer/static/viewer.js` -> exit code `0`
- **Test command:** `rtk test /home/mohammad/.local/bin/uv run --with 'agent-client-protocol>=0.6,<1.0' --with 'starlette>=0.40' --with 'uvicorn>=0.30' --with 'pytest' --with 'httpx' pytest tests/test_brain_viewer.py`
- **Expected result:** All BrainViewer tests pass with exit code 0.
- **Actual result:** `29 passed, 1 warning in 3.98s` (all 29 BrainViewer tests including QA Round 1 V1-V5 regression assertions pass).
- **Exit code:** `0`

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Collapsing `.app-header` could hide essential controls without an obvious way back, or CSS height calculations could clip `#composer-form`.
- **Rollback plan:** Revert changes to `mcp-brain-viewer/static/index.html`, `viewer.css`, `viewer.js`, and `tests/test_brain_viewer.py`.

---

## Execution Log & Reasoning

Brainstorm: required — cross-disciplinary design ambiguity across UI/UX focus-mode chrome hierarchy, touch-swipe vs desktop-keyboard sidebar actions, Fullscreen API fallback, and state persistence. Selected path O1 (Focus Mode + Browser Fullscreen with CSS fallback + floating `#focus-restore-bar` + swipe-to-reveal and overflow sidebar actions + compact responsive header) decided by T1-T4; O2 rejected for dropping in-tab focus and touch swipe, O3 rejected for `DESIGN.md` flat-shell conflict.

### Implementation Summary

- **Markup (`mcp-brain-viewer/static/index.html`):** Added `#btn-focus-mode` and `#btn-fullscreen-toggle` in `.header-actions`, added floating `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`) outside `.app-header` inside `#viewer-view`, and bumped static asset cache-busters from `?v=9` to `?v=10`.
- **Styles (`mcp-brain-viewer/static/viewer.css`):** Replaced `.session-tab-row` / `.session-tab-actions` with clipped swipeable row containers (`touch-action: pan-y`) and `.session-more-btn` (`⋯`) using `--gd-*` tokens; added `.chat-workspace.focus-mode` (collapsing `.inbox-sidebar`, `.app-header`, `.acp-meta-bar` and expanding `.feed`/`.composer-box` to `980px`), `.focus-restore-bar`, `.header-btn.is-active`, compact responsive header rules (`<= 859px`, `<= 640px`), and `44px` coarse-pointer touch targets.
- **Behavior (`mcp-brain-viewer/static/viewer.js`):** Implemented `applyFocusMode`, `toggleFullscreenMode` (with `webkit*` prefix support and graceful CSS fallback on API absence/rejection), `exitFocusAndFullscreen`, `handleFullscreenChange`, `bv_focus_mode` persistence across authenticated sessions (with clean teardown on logout), `findSessionRowEl`, `setOpenActionSession` (single-open exclusivity, `aria-expanded`/`aria-hidden`, `tabIndex` management, and DOM index preservation for existing tests), horizontal touch-swipe open/close with vertical-scroll guard (`|dx| > |dy| * 1.2`), outside-click dismissal, `Alt+Shift+F` shortcut, and prioritized `Escape` unwind (`#slash-menu` -> open row actions -> mobile drawer -> Focus Mode).
- **Tests & Docs:** Added 4-category Node VM test `test_node_viewer_js_focus_fullscreen_and_swipe_actions` and extended `test_ui_uses_cdn_mermaid_sse_done_turn_error_and_optgroup` in `tests/test_brain_viewer.py` (`29 passed`); updated `mcp-brain-viewer/README.md`, `mcp-brain-viewer/DECISIONS.md` (`ADR-011`), `docs/brain-viewer.md`, and `CHANGELOG.md`.

### QA Round 1 Hotfix

- [x] **Step 1 (TDD Red — V5 + V1-V4 Oracles):** Extend `test_ui_uses_cdn_mermaid_sse_done_turn_error_and_optgroup` and `test_node_viewer_js_focus_fullscreen_and_swipe_actions` in `tests/test_brain_viewer.py` and confirm TDD Red failure.
- [x] **Step 2 (Fix V1, V2, V3 in `mcp-brain-viewer/static/viewer.js`):** Guard `toggleFullscreenMode`/`handleFullscreenChange` on `!authenticated`, disarm 2-click delete and reset `tabIndex` in `setOpenActionSession`, call `setOpenActionSession(null)` on `renameBtn` click, clear `suppressClickTimer` on `showLogin`, and harden `touchstart`/`touchend` against multi-touch and `INPUT` targets.
- [x] **Step 3 (Fix V4 in `mcp-brain-viewer/static/viewer.css`):** Widen desktop/coarse `.session-tab-actions` and `translateX` offsets (`116px`/`-120px` and `196px`/`-200px`), and set coarse-pointer `.chat-workspace.focus-mode .feed-viewport { padding-top: 4.25rem; }`.
- [x] **Step 4 (Verify Green & Update Task 486):** Run `node --check` and full `rtk test ... pytest tests/test_brain_viewer.py`, record Verification Evidence, lint task file, and re-stage via `custom_context_stage_and_inject_diff`.

Applied V1-V5 fixes:
- **V1:** `renameBtn` click now calls `setOpenActionSession(null)` so hidden action buttons reliably reset `tabIndex = -1` and `aria-hidden = "true"`.
- **V2:** `toggleFullscreenMode` and `handleFullscreenChange` now fail closed when `!authenticated` (and exit fullscreen automatically if `requestFullscreen()` resolves after logout).
- **V3:** `setOpenActionSession` disarms any armed 2-click delete timer and restores `delBtn` in place without rebuilding DOM; `showLogin` clears `suppressClickTimer` and `swipeGesture`; `touchstart` rejects multi-touch and `INPUT` targets.
- **V4:** Widened `.session-tab-actions` / `translateX` offsets (`116px`/`-120px` desktop, `196px`/`-200px` coarse) and increased coarse-pointer `.chat-workspace.focus-mode .feed-viewport` `padding-top` to `4.25rem`.
- **V5:** Added regression coverage in `tests/test_brain_viewer.py` for V1-V4 plus missing Fullscreen API fallback, `Alt+Shift+F`, outside click, and RTL swipe.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `4096557a53b90aa9c92bf5a19ac51fede824e9d1`
<!-- END_GIT_DIFF -->

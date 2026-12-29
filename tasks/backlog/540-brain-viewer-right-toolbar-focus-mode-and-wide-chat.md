# Task 540: Brain Viewer Right Toolbar, Focus Mode, and Wide Chat Layout

**File:** `tasks/backlog/540-brain-viewer-right-toolbar-focus-mode-and-wide-chat.md`
**Source:** manager
**Type:** improvement
**Status:** backlog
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

- [ ] Read `brain-viewer/` static HTML/CSS/JS and `DESIGN.md` tokens
- [ ] Move top toolbar controls into a responsive collapsible right-hand rail
- [ ] Add/verify reading focus mode toggle (`Alt+Shift+F` and button control)
- [ ] Widen chat/Markdown column and trim excessive outer padding while keeping readability
- [ ] Verify desktop and mobile layouts, console cleanliness, and a11y via `browser-qa`

## Acceptance Criteria

- [ ] Top toolbar lives in a responsive collapsible right-hand rail on desktop and collapses cleanly on narrow/mobile viewports.
- [ ] Focus/reading mode hides chrome cleanly with a reachable restore control.
- [ ] Chat/Markdown render column uses wider viewport width with reduced outer padding while preserving readable contrast and RTL/LTR BiDi isolation.
- [ ] All interactive targets satisfy WCAG 2.2 AA (`>=24x24px`, `44px` coarse touch) using `DESIGN.md` semantic tokens only.
- [ ] `browser-qa` headless Chromium verification shows zero console errors and clean responsive snapshots across desktop and mobile widths.

## Verification Evidence

- **Test command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_brain_viewer.py -q`
- **Expected result:** `brain-viewer` unit tests pass and `browser-qa` desktop/mobile verification confirms clean layout with zero console errors.
- **Actual result:** _(To be filled during execution)_
- **Exit code:** _(To be filled during execution)_

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [ ] Build/Test/Lint pass with exit code 0
- [ ] `lint_task_file` passes on the active task file
- [ ] `CHANGELOG.md` updated via Parse-Then-Append
- [ ] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Moving toolbar controls could break existing DOM IDs, keyboard shortcuts, mobile drawer behavior, or focus visibility.
- **Rollback plan:** Revert the `brain-viewer` HTML/CSS/JS edits and bump static asset cache version back.

---

## Execution Log & Reasoning

_(Seeded into backlog during Task 538. Scheduled after Task 539 so deleted relay controls are not restyled.)_

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->

_(Git diff will be automatically injected here by the MCP tool. Do not edit this block manually)_

<!-- END_GIT_DIFF -->

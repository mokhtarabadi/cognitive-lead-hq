# Task 485: Windowed brain chat history, lazy Mermaid, dead-code cleanup, and Grok config cleanup

**File:** `tasks/completed/485-brain-chat-windowed-history-and-cleanup.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-17T18:47:27Z
**Submitted:** 2026-12-17T18:35:36Z
**Started:** 2026-12-17T18:30:55Z
**Estimate:** 2h
**Deadline:** 2026-12-18

## Source Context

## Goal

Add cursor-paginated windowed message history (`20` messages default, `#load-older-bar` scroll-anchored prepend, `after_seq` delta reconciliation), defer collapsed Mermaid rendering until `<details>` expand, remove dead streaming/Mermaid helpers in `viewer.js`, sync `mediaInputEl.accept` + inline attachment error feedback, and remove the stale `[mcp_servers.brain-viewer]` block from `~/.grok/config.toml`.

## Manager's Notes

Approved Task 485 plan. Manager explicitly authorized removing lines 121-124 (`[mcp_servers.brain-viewer]`) from `/home/mohammad/.grok/config.toml` alongside Task 485. Keep `system-prompt.md`, `system-prompt.manual.md`, `mcp-brain-bridge/`, and production `PBKDF2_ITERATIONS = 600_000` untouched.

## Local TODOs

- [x] Step 1: Create, schedule & claim Task 485 + clean stale Grok config block
- [x] Step 2: Add failing TDD tests in `tests/test_brain_viewer.py`
- [x] Step 3: Implement `ViewerStore.list_messages_page` in `mcp-brain-viewer/store.py`
- [x] Step 4: Wire pagination endpoints & strict validation in `mcp-brain-viewer/server.py`
- [x] Step 5: Update `mcp-brain-viewer/static/index.html` and `mcp-brain-viewer/static/viewer.css`
- [x] Step 6: Implement windowed history, lazy Mermaid, scroll anchoring & cleanup in `mcp-brain-viewer/static/viewer.js`
- [x] Step 7: Update `mcp-brain-viewer/README.md`, `mcp-brain-viewer/DECISIONS.md` (`ADR-009`), and `CHANGELOG.md`

## Acceptance Criteria

- [x] `AC1`: `ViewerStore.list_messages_page` returns chronological pages using `idx_chat_messages_session_seq` with `limit` (`1..200`, default `20`), `before_seq` (`>= 1`), `after_seq` (`>= 0`), `has_more`, `oldest_seq`, and `total_messages`, rejecting invalid or conflicting parameters.
- [x] `AC2`: `GET /api/sessions/{session_id}` defaults to the latest `20` messages with `has_more`, `oldest_seq`, and `total_messages` plus optional `limit`/`after_seq`, and `GET /api/sessions/{session_id}/messages` serves cursor pagination (`before_seq`, `after_seq`, `limit`) with strict `401`/`404`/`400` enforcement.
- [x] `AC3`: `viewer.js`, `viewer.css`, and `index.html` render only the latest `20` messages on session open, provide `#load-older-bar` (`#btn-load-older`) with 4-state UI (`DESIGN.md` `--gd-*` tokens, `min-height: 32px`), prepend older pages with scroll-position anchoring (click or upward scroll `<= 80px` from top) guarded by `loadingOlder` + `selectSeq`, reconcile incrementally via `?after_seq=` without wiping loaded older messages, apply `content-visibility: auto` to `.msg-card`, and bump asset query strings to `?v=8`.
- [x] `AC4`: Mermaid diagrams inside collapsed `<details class="fence-block">` elements defer `window.mermaid.render` until opened (`toggle` event), and `applyTheme` re-renders only currently open Mermaid diagrams while marking closed ones stale.
- [x] `AC5`: Unused `STREAM_PLAIN_THRESHOLD`, `renderMermaid`, and `renderStreamingBody` are removed from `viewer.js`, `restoreUnsentDraft` calls `resetStreamingState()`, `mediaInputEl.accept` syncs dynamically to `promptCapabilities`, and unsupported/oversized media attachments surface an inline error instead of failing silently.
- [x] `AC6`: Stale `[mcp_servers.brain-viewer]` block removed from `/home/mohammad/.grok/config.toml` (TOML valid, zero `brain-viewer` matches), Living Folder Docs (`mcp-brain-viewer/README.md`, `DECISIONS.md` ADR-009, `CHANGELOG.md`) updated, and all regression tests pass.

## Verification Evidence

- **Test command:** rtk test ./mcp-brain-bridge/.venv/bin/pytest tests/test_brain_viewer.py tests/test_brain_harness_agents.py tests/test_openui_skill.py tests/test_planner_server.py tests/test_prompt_sync.py -q --tb=short
- **Expected result:** all tests pass with exit code 0
- **Actual result:** `rtk test` reported `264 passed, 1 warning in 9.48s`, exit 0. `python3 -m py_compile mcp-brain-viewer/store.py mcp-brain-viewer/server.py` exited 0. `node --check mcp-brain-viewer/static/viewer.js` exited 0. `git diff HEAD -- system-prompt.md system-prompt.manual.md mcp-brain-bridge/` is 0 bytes.
- **Exit code:** 0

Strict tooling skip: repo root `/home/mohammad/cognitive-lead-hq`. Marker scan: Starlette/Python + vanilla JS (`mcp-brain-viewer/`), no framework stack skill match. Gate: `py_compile`, `node --check`, `rtk test` pytest, `lint_task_file`.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Cursor pagination or delta `?after_seq=` reconciliation could skip or duplicate messages if `created_seq` tracking drifts, or lazy Mermaid could stay unrendered on open.
- **Rollback plan:** Revert the Task 485 changes in `mcp-brain-viewer/{store.py,server.py,static/}` and restore `[mcp_servers.brain-viewer]` in `~/.grok/config.toml` if needed.

## Execution Log & Reasoning

- Task 485 created in `tasks/backlog/` (2026-12-17).
- Scheduled (`485:2h:2026-12-18`) and claimed via Planner MCP into `tasks/in-progress/485-brain-chat-windowed-history-and-cleanup.md`.
- Removed stale `[mcp_servers.brain-viewer]` block from `/home/mohammad/.grok/config.toml` (`grok_toml_ok`).
- TDD: added `test_windowed_message_pagination_store_and_http_matrix` and `test_node_viewer_js_windowed_history_scroll_anchor_lazy_mermaid_and_cleanup` in `tests/test_brain_viewer.py` (verified RED before implementation, GREEN after).
- Implemented `ViewerStore.list_messages_page` in `mcp-brain-viewer/store.py` and `GET /api/sessions/{id}[/messages]` cursor pagination in `mcp-brain-viewer/server.py`.
- Updated `mcp-brain-viewer/static/{index.html,viewer.css,viewer.js}` (`?v=8`, `#load-older-bar`, scroll-anchored prepend, `?after_seq=` delta reconcile, `content-visibility: auto`, lazy Mermaid on `<details>` expand, dead-code removal, `mediaInputEl.accept`, inline media errors).
- Updated `mcp-brain-viewer/README.md`, `mcp-brain-viewer/DECISIONS.md` (`ADR-009`), and `CHANGELOG.md`; full suite passed (`264 passed, 1 warning in 8.46s`).
- QA hotfix (2026-12-17): added `MAX_SQLITE_INT = (1 << 63) - 1` cursor bounds in `mcp-brain-viewer/store.py` (`list_messages_page`) and `mcp-brain-viewer/server.py` (`_parse_int_query` rejecting underscores/whitespace + `max_val=MAX_SQLITE_INT`), and strengthened `D1`/`D2` regression oracles in `tests/test_brain_viewer.py` (64-bit overflow, HTTP 500 error & Retry, delta dedup, real cross-tab race discard, and `queueMediaFile` inline error; `264 passed, 1 warning in 9.48s`).
- QA Engineer: VERDICT: QA_PASSED (D1 64-bit SQLite bounds and D2 race/retry/dedup/media-error oracles verified, 264 passed in 9.48s).
- Code Reviewer: APPROVED / PO_REVIEW_PENDING (0 blockers, 0 should-fix, 1 optional NIT).
- Manager: Approved for closure (2026-12-17).

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `335683715f7583a4cc635106e18c232be59ab866`
<!-- END_GIT_DIFF -->

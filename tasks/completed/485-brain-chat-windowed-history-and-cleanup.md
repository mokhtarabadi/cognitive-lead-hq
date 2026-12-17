# Task 485: Windowed brain chat history, lazy Mermaid, dead-code cleanup, and Grok config cleanup

**File:** `tasks/qa/485-brain-chat-windowed-history-and-cleanup.md`
**Source:** manager
**Type:** feature
**Status:** in-progress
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

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index b948482..472f80b 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- **Task 485 — Windowed brain chat history, lazy Mermaid, dead-code cleanup, and Grok config cleanup (2026-12-17):** added `ViewerStore.list_messages_page` (`limit` 1..200 default `20`, `before_seq`, `after_seq`) in `mcp-brain-viewer/store.py` and `GET /api/sessions/{id}/messages` + windowed `GET /api/sessions/{id}` in `mcp-brain-viewer/server.py`. Updated `mcp-brain-viewer/static/` (`index.html?v=8`, `viewer.css`, `viewer.js`) with `#load-older-bar` scroll-anchored older-page prepends, `?after_seq=` delta reconciliation, `.msg-card` `content-visibility: auto`, lazy Mermaid rendering on `<details>` `toggle` expand (with open-only theme re-renders), dead-code removal (`STREAM_PLAIN_THRESHOLD`, `renderStreamingBody`, `renderMermaid`), `restoreUnsentDraft` `resetStreamingState()`, dynamic `mediaInputEl.accept` + inline attachment errors, and cleaned stale `[mcp_servers.brain-viewer]` from `~/.grok/config.toml`.
+
 - **Task 484 — ACP Brain chat and removal of the viewer MCP (2026-12-16):** replaced the `mcp-brain-viewer` MCP server (`render_output`, `viewer_status`, `/mcp`) and project feeds with a loopback ACP JSON-RPC chat bridge (`mcp-brain-viewer/acp_bridge.py`, `agent-client-protocol`) spawning zero-tool `cognitive-brain` subprocesses (`agy acp --agent cognitive-brain --stdio`, fail-closed `opencode acp`, fail-closed `gemini -e none --acp`, fail-closed `grok --no-auto-update --agent cognitive-brain --no-subagents agent stdio`) with `mcp_servers=[]`, per-session `selected_config` persistence + reopen re-application, real ACP `UsageUpdate`/`PromptResponse.usage`/`agent_info`/`prompt_capabilities` telemetry (`meta`), `AvailableCommandsUpdate` slash-command capture (`commands`), ACP `image_block`/`audio_block` attachment dispatch, ACP-chat-only `ACP_CHAT_OPENUI_PREFERENCE` + compact follow-up `ACP_CHAT_OPENUI_REMINDER` (bypassed on `/` slash commands), dead-process recovery, `session/load` replay suppression, `> 64 KiB` UTF-8-safe paste chunking, Strategy C multi-turn ingestion for `> 128 KiB` pastes (`suppress_turn` + `status` events), and strict permission denial. Made `POST /api/sessions/{id}/prompt` asynchronous (`202 Accepted` + SSE `retry: 2000`, `10s` ping, immediate `commands` replay, `meta`, `done`/`turn_error` + `409` overlap guard + `attachments` validation + slash-command auto-title guard) so turns over 100s survive Cloudflare proxy timeouts, and added `PATCH /api/sessions/{id}` (`title`, `pinned`, `archived`). Built a responsive two-pane chat inbox UI (`mcp-brain-viewer/static/`) with WCAG AA Dark/Light theme switching (`DESIGN.md` + `theme.css`), `#acp-meta-bar` telemetry, O(1) hidden thought length tracking (`streamingThoughtLen`) + adaptive `requestAnimationFrame` (`120–450ms`) + `24 KiB` plain-text streaming & `8 KiB` live thought tail-capping (preventing browser "Page Unresponsive" freezes), incremental `reconcileSessionState` polling, `AbortController` timeouts, 3s reconnect polling, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, cleared only on `202`), smart auto-scroll, `>= 4 KB` UTF-8 paste chips (`resource` blocks), media attach (`#btn-attach-media` + clipboard file paste), `agent_thought_chunk` toggle, model/variant `config_options` pickers, inbox `All`/`Pinned`/`Archived` filters + pin/inline-rename/archive/2-click delete, slash-command popover (`#slash-menu`, `#btn-slash-cmds`, zero-arg `/usage` spacing fix), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration (`openui-preview.js`), Prompt Composer `toggleComposerTheme` closure fix, and Mermaid 12.4.1 from pinned jsDelivr CDN with SRI. Removed the headless Brain pipe from `agents/cognitive-executor.md`, `brain-viewer` MCP wiring from `scripts/build_antigravity_plugin.py` (while generating zero-tool `cognitive-brain` / `prompts/brain.md` across all 8 harnesses including Cursor without `CURSOR_BANNER`, Codex, and Muse), and stale `brain-viewer`/`render_output` references across scripts, harnesses, and docs, regenerating all 8 harnesses. `system-prompt.md`, `system-prompt.manual.md`, and `mcp-brain-bridge/` stay byte-identical, and production `600_000` PBKDF2 iterations remain untouched and regression-pinned.

 ### Added
diff --git a/mcp-brain-viewer/DECISIONS.md b/mcp-brain-viewer/DECISIONS.md
index 571a69a..c48e2a7 100644
--- a/mcp-brain-viewer/DECISIONS.md
+++ b/mcp-brain-viewer/DECISIONS.md
@@ -54,3 +54,10 @@
 - **Decision:** Always stream live chunks via `Text.appendData` into one cached `<pre class="streaming-plain">` and track a rolling `STREAM_THOUGHT_TAIL_CHARS` buffer (`viewer.js`), rendering full Markdown/OpenUI/Mermaid once on `done`; coalesce rapid `chunk`/`thought` bursts over 50ms (`<= 4096` chars) in `server.py` with one `_current_user` check per yielded frame; cache `UserStore.load()` by `(st_mtime_ns, st_ctime_ns, st_size, st_ino)` in `auth.py`; make `ViewerStore.get_session()` read-only on active hits in `store.py`; extract `_validate_attachments` in `server.py`; and inspect `hasattr(..., "model_dump")` before `_dump_obj` in `acp_bridge.py`.
 - **Consequences:** Streaming stays O(delta) with zero main-thread DOM thrash, SSE revocation remains immediate on file change without per-frame JSON/SQLite write overhead, and malformed media payloads fail with `400`.
 - **Rollback:** Revert `auth.py`, `store.py`, `acp_bridge.py`, `server.py`, and `viewer.js` changes and bump `index.html` asset query version.
+
+## [2026-12-17] ADR-009: Windowed Message History, Lazy Mermaid Expansion, and Dead-Code Cleanup
+
+- **Context:** Opening long Brain ACP Chat sessions loaded and rendered the entire `chat_messages` history at once, eager Mermaid rendering inside default-collapsed `<details>` blocks wasted main-thread work, and `viewer.js` carried dead helpers (`STREAM_PLAIN_THRESHOLD`, `renderStreamingBody`, `renderMermaid`).
+- **Decision:** Add `ViewerStore.list_messages_page` over `idx_chat_messages_session_seq` (`limit` 1..200 default `20`, `before_seq`, `after_seq`), wire `GET /api/sessions/{id}` to return the latest `20` messages + `has_more`/`oldest_seq`/`total_messages` and expose `GET /api/sessions/{id}/messages`, render `#load-older-bar` with scroll-anchored prepends (click or upward scroll `<= 80px`), reconcile deltas via `?after_seq=` without wiping loaded older messages, apply `content-visibility: auto` to `.msg-card`, defer `mermaid.render` until `<details>` `toggle` open (and re-render only open diagrams on theme switch), remove unused `STREAM_PLAIN_THRESHOLD`/`renderStreamingBody`/`renderMermaid`, sync `mediaInputEl.accept` + inline attachment error feedback, and bump assets to `?v=8`.
+- **Consequences:** Session opens stay O(20) regardless of total history length, collapsed Mermaid blocks cost zero render work until expanded, and reconnects never discard scrolled history.
+- **Rollback:** Revert `store.py`, `server.py`, `index.html`, `viewer.css`, and `viewer.js` changes to restore full-history loading.
diff --git a/mcp-brain-viewer/README.md b/mcp-brain-viewer/README.md
index dce4c42..f7e2270 100644
--- a/mcp-brain-viewer/README.md
+++ b/mcp-brain-viewer/README.md
@@ -4,13 +4,13 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero

 ## Files

-- `server.py` — Authenticated Starlette HTTP + SSE server on `127.0.0.1:8110`: PBKDF2 login against `planner-users.json`, `/api/harnesses`, `/api/sessions` CRUD + `PATCH /api/sessions/{id}` (rename/pin/archive) + `commands` surfacing, async `202 Accepted` `/api/sessions/{id}/prompt` (with `409` overlap guard, strict `_validate_attachments` image/audio MIME+base64+server-byte validation, slash-command auto-title guard, and `in_flight`/`pending` snapshot including `status` on `GET /api/sessions/{id}`), `/api/sessions/{id}/config`, `/api/sessions/{id}/cancel`, and `/api/events` SSE (`retry: 2000`, `10s` ping heartbeat, immediate `commands` replay, 50ms `chunk`/`thought` burst coalescing up to `4096` chars with strict non-chunk ordering, single `_current_user` check per yielded frame, `status`, `commands`, `chunk`, `thought`, `config`, `done`, `turn_error`). Pure-ASGI security headers (`script-src 'self' https://cdn.jsdelivr.net`, HSTS on effective HTTPS); `Cache-Control: no-store` on HTML/static assets; loopback bind guard in `main()`.
+- `server.py` — Authenticated Starlette HTTP + SSE server on `127.0.0.1:8110`: PBKDF2 login against `planner-users.json`, `/api/harnesses`, `/api/sessions` CRUD + `PATCH /api/sessions/{id}` (rename/pin/archive) + `GET /api/sessions/{id}` (default `20` latest messages with `has_more`/`oldest_seq`/`total_messages` + optional `limit`/`before_seq`/`after_seq`) + `GET /api/sessions/{id}/messages` cursor pagination + `commands` surfacing, async `202 Accepted` `/api/sessions/{id}/prompt` (with `409` overlap guard, strict `_validate_attachments` image/audio MIME+base64+server-byte validation, slash-command auto-title guard, and `in_flight`/`pending` snapshot including `status`), `/api/sessions/{id}/config`, `/api/sessions/{id}/cancel`, and `/api/events` SSE (`retry: 2000`, `10s` ping heartbeat, immediate `commands` replay, 50ms `chunk`/`thought` burst coalescing up to `4096` chars with strict non-chunk ordering, single `_current_user` check per yielded frame, `status`, `commands`, `chunk`, `thought`, `config`, `done`, `turn_error`). Pure-ASGI security headers (`script-src 'self' https://cdn.jsdelivr.net`, HSTS on effective HTTPS); `Cache-Control: no-store` on HTML/static assets; loopback bind guard in `main()`.
 - `acp_bridge.py` — Official `agent-client-protocol` stdio client (`AcpBridgeManager`, `BrainAcpClient`) that fails closed when `opencode`, `gemini`, or `grok` zero-tool profiles are missing, denies all tool/permission/file/terminal requests, passes `mcp_servers=[]`, re-applies per-session `selected_config` (`model`, `thought_level`, etc.) on reopen, injects `ACP_CHAT_OPENUI_PREFERENCE` on the first non-slash turn and compact `ACP_CHAT_OPENUI_REMINDER` on follow-ups (bypassed on `/` slash commands), captures `AvailableCommandsUpdate` slash commands, `prompt_capabilities` (`image`, `audio`, including non-Pydantic fallback), and real `agent_info` / `UsageUpdate` / `PromptResponse.usage` / `CurrentModeUpdate` telemetry (`meta`), dispatches `acp.image_block`/`acp.audio_block` when advertised, recovers dead subprocesses, suppresses `session/load` replay and Strategy C preparatory ACK chunks (`suppress_turn`), forwards `AgentMessageChunk`, `AgentThoughtChunk`, `ConfigOptionUpdate`, `commands`, `meta`, and `status` progress events, attaches `>= 4 KB` pastes as ACP `resource` blocks, splits `> 64 KiB` pastes via `_chunk_utf8_text`, and packs `> 128 KiB` payloads across preparatory Strategy C turns (`MAX_SINGLE_TURN_PASTE_BYTES`).
-- `store.py` — SQLite WAL store for `chat_sessions` (including `selected_config_json`, `meta_json`, `pinned`, `archived` with idempotent `_migrate_schema()`), `chat_messages` (with paste chip metadata), and auth `sessions` (with read-only `get_session` opening a write transaction only when evicting an expired row).
+- `store.py` — SQLite WAL store for `chat_sessions` (including `selected_config_json`, `meta_json`, `pinned`, `archived` with idempotent `_migrate_schema()`), `chat_messages` (with paste chip metadata and `list_messages_page` cursor pagination over `idx_chat_messages_session_seq`), and auth `sessions` (with read-only `get_session` opening a write transaction only when evicting an expired row).
 - `hub.py` — In-memory async pub/sub fan-out to connected SSE clients scoped by `session_id`.
 - `auth.py` — PBKDF2-HMAC-SHA256 (`600_000` iterations) login aligned with `mcp-planner-server/manage_users.py`, `UserStore` with `(st_mtime_ns, st_ctime_ns, st_size, st_ino)` stat-keyed caching + `threading.Lock` for immediate revocation without re-parsing JSON on every SSE frame, and a sliding login rate limiter.
 - `clock.py` — Injectable UTC clock (`Clock`, `SystemClock`, `FixedClock`).
-- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`) with WCAG AA Light/Dark theme toggle (`bv_theme` + Mermaid re-render), `#acp-meta-bar` telemetry strip, O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI/Mermaid rendered once on `done`), incremental `reconcileSessionState`, `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl`, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + pin/inline-rename/archive/2-click delete, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + clipboard file paste), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.
+- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `?v=8`) with WCAG AA Light/Dark theme toggle (`bv_theme` + open-only Mermaid re-render), `#acp-meta-bar` telemetry strip, windowed message history (`MESSAGE_PAGE_SIZE = 20`, `#load-older-bar` scroll-anchored prepend on click or upward scroll `<= 80px`, `after_seq` delta reconciliation, `.msg-card` `content-visibility: auto`), lazy Mermaid rendering on `<details>` expand (`toggle`), O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI rendered once on `done`), `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl`, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + pin/inline-rename/archive/2-click delete, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + dynamic `mediaInputEl.accept` + inline validation errors + clipboard file paste), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.

 ## Key Risks & Invariants

diff --git a/mcp-brain-viewer/server.py b/mcp-brain-viewer/server.py
index 743ff69..af4019c 100644
--- a/mcp-brain-viewer/server.py
+++ b/mcp-brain-viewer/server.py
@@ -45,6 +45,9 @@ MAX_ATTACHMENTS = 4
 MAX_ATTACHMENT_B64_CHARS = 14_000_000
 SSE_COALESCE_WINDOW_S = 0.05
 SSE_COALESCE_MAX_CHARS = 4096
+DEFAULT_MESSAGE_PAGE_SIZE = 20
+MAX_MESSAGE_PAGE_SIZE = 200
+MAX_SQLITE_INT = (1 << 63) - 1
 _STATIC_ALLOWLIST = {"viewer.js", "viewer.css", "safe-markdown.js", "segmenter.js"}
 _COMPOSER_ALLOWLIST = {"theme.css", "openui-preview.js", "vendor/bootstrap.min.css"}
 _CSP = (
@@ -110,6 +113,27 @@ def _validate_pastes(raw_pastes: object) -> list[dict] | None:
     return out


+def _parse_int_query(
+    raw: str | None,
+    *,
+    name: str,
+    min_val: int,
+    max_val: int | None = None,
+) -> tuple[int | None, str | None]:
+    """Parse an optional strictly-integer query parameter and enforce bounds."""
+    if raw is None or raw == "":
+        return None, None
+    if any(ch == "_" or ch.isspace() for ch in raw):
+        return None, f"invalid {name}"
+    try:
+        val = int(raw)
+    except ValueError:
+        return None, f"invalid {name}"
+    if val < min_val or (max_val is not None and val > max_val):
+        return None, f"invalid {name}"
+    return val, None
+
+
 def _validate_attachments(raw_attachments: object) -> list[dict[str, Any]] | None:
     """Validate optional image/audio attachments, MIME prefixes, base64 integrity, and compute server-side bytes."""
     if raw_attachments is None:
@@ -367,6 +391,38 @@ def create_app(
         sess = store.get_chat_session(sid)
         if sess is None:
             return JSONResponse({"error": "not found"}, status_code=404)
+        limit, err = _parse_int_query(
+            request.query_params.get("limit"),
+            name="limit",
+            min_val=1,
+            max_val=MAX_MESSAGE_PAGE_SIZE,
+        )
+        if err:
+            return JSONResponse({"error": err}, status_code=400)
+        before_seq, err = _parse_int_query(
+            request.query_params.get("before_seq"),
+            name="before_seq",
+            min_val=1,
+            max_val=MAX_SQLITE_INT,
+        )
+        if err:
+            return JSONResponse({"error": err}, status_code=400)
+        after_seq, err = _parse_int_query(
+            request.query_params.get("after_seq"),
+            name="after_seq",
+            min_val=0,
+            max_val=MAX_SQLITE_INT,
+        )
+        if err:
+            return JSONResponse({"error": err}, status_code=400)
+        if before_seq is not None and after_seq is not None:
+            return JSONResponse({"error": "before_seq and after_seq cannot be combined"}, status_code=400)
+        page = store.list_messages_page(
+            sid,
+            limit=limit if limit is not None else DEFAULT_MESSAGE_PAGE_SIZE,
+            before_seq=before_seq,
+            after_seq=after_seq,
+        )
         live_meta = acp_bridge.get_session_meta(sid)
         live_cmds = acp_bridge.get_available_commands(sid)
         if live_meta or live_cmds:
@@ -380,13 +436,57 @@ def create_app(
         return JSONResponse(
             {
                 "session": sess,
-                "messages": store.list_messages(sid),
+                "messages": page["messages"],
+                "has_more": page["has_more"],
+                "oldest_seq": page["oldest_seq"],
+                "total_messages": page["total_messages"],
                 "commands": commands,
                 "in_flight": in_flight,
                 "pending": pending,
             }
         )

+    async def list_session_messages(request: Request) -> JSONResponse:
+        """Serve paginated historical or delta messages for one authenticated session."""
+        if not _current_user(request):
+            return JSONResponse({"error": "unauthorized"}, status_code=401)
+        sid = str(request.path_params.get("session_id") or "")
+        if store.get_chat_session(sid) is None:
+            return JSONResponse({"error": "not found"}, status_code=404)
+        limit, err = _parse_int_query(
+            request.query_params.get("limit"),
+            name="limit",
+            min_val=1,
+            max_val=MAX_MESSAGE_PAGE_SIZE,
+        )
+        if err:
+            return JSONResponse({"error": err}, status_code=400)
+        before_seq, err = _parse_int_query(
+            request.query_params.get("before_seq"),
+            name="before_seq",
+            min_val=1,
+            max_val=MAX_SQLITE_INT,
+        )
+        if err:
+            return JSONResponse({"error": err}, status_code=400)
+        after_seq, err = _parse_int_query(
+            request.query_params.get("after_seq"),
+            name="after_seq",
+            min_val=0,
+            max_val=MAX_SQLITE_INT,
+        )
+        if err:
+            return JSONResponse({"error": err}, status_code=400)
+        if before_seq is not None and after_seq is not None:
+            return JSONResponse({"error": "before_seq and after_seq cannot be combined"}, status_code=400)
+        page = store.list_messages_page(
+            sid,
+            limit=limit if limit is not None else DEFAULT_MESSAGE_PAGE_SIZE,
+            before_seq=before_seq,
+            after_seq=after_seq,
+        )
+        return JSONResponse(page)
+
     async def patch_session(request: Request) -> JSONResponse:
         """Update session title, pinned flag, or archived flag with strict validation."""
         if not _current_user(request):
@@ -718,6 +818,7 @@ def create_app(
             Route("/api/sessions", list_sessions, methods=["GET"]),
             Route("/api/sessions", create_session, methods=["POST"]),
             Route("/api/sessions/{session_id}", get_session, methods=["GET"]),
+            Route("/api/sessions/{session_id}/messages", list_session_messages, methods=["GET"]),
             Route("/api/sessions/{session_id}", patch_session, methods=["PATCH"]),
             Route("/api/sessions/{session_id}", delete_session, methods=["DELETE"]),
             Route("/api/sessions/{session_id}/prompt", send_prompt, methods=["POST"]),
diff --git a/mcp-brain-viewer/static/index.html b/mcp-brain-viewer/static/index.html
index 239729a..d543ce5 100644
--- a/mcp-brain-viewer/static/index.html
+++ b/mcp-brain-viewer/static/index.html
@@ -6,7 +6,7 @@
     <title>Brain ACP Chat</title>
     <link rel="stylesheet" href="/composer/vendor/bootstrap.min.css" />
     <link rel="stylesheet" href="/composer/theme.css" />
-    <link rel="stylesheet" href="/static/viewer.css?v=7" />
+    <link rel="stylesheet" href="/static/viewer.css?v=8" />
   </head>
   <body>
     <main class="app-root">
@@ -92,6 +92,12 @@
               <p>Start a new ACP Brain chat tab to talk directly to a zero-tool Brain.</p>
               <button type="button" id="btn-empty-new-chat" class="btn btn-sm btn-primary">+ Start New Chat</button>
             </div>
+            <div id="load-older-bar" class="load-older-bar" aria-live="polite" hidden>
+              <button type="button" id="btn-load-older" class="btn btn-sm header-btn load-older-btn">
+                Load older messages
+              </button>
+              <span id="load-older-status" class="load-older-status" hidden></span>
+            </div>
             <div id="feed" class="feed"></div>
             <button type="button" id="jump-latest" class="jump-latest" hidden>Jump to latest ↓</button>
           </div>
@@ -124,14 +130,14 @@
       </section>
     </main>

-    <script src="/composer/openui-preview.js?v=7"></script>
-    <script src="/static/safe-markdown.js?v=7"></script>
-    <script src="/static/segmenter.js?v=7"></script>
+    <script src="/composer/openui-preview.js?v=8"></script>
+    <script src="/static/safe-markdown.js?v=8"></script>
+    <script src="/static/segmenter.js?v=8"></script>
     <script
       src="https://cdn.jsdelivr.net/npm/mermaid@12.4.1/dist/mermaid.min.js"
       integrity="sha384-z0cuOi4jvuyyFKlaE/uufTDT1IuX+FasUgwIYWcQpTQbzihEruzZs4waB7YMxREO"
       crossorigin="anonymous"
     ></script>
-    <script src="/static/viewer.js?v=7"></script>
+    <script src="/static/viewer.js?v=8"></script>
   </body>
 </html>
diff --git a/mcp-brain-viewer/static/viewer.css b/mcp-brain-viewer/static/viewer.css
index e5a50e3..1e0a105 100644
--- a/mcp-brain-viewer/static/viewer.css
+++ b/mcp-brain-viewer/static/viewer.css
@@ -420,6 +420,8 @@ a:focus-visible {
   background: var(--gd-surface, #141a23);
   border: 1px solid var(--gd-border, #263141);
   border-radius: 0.5rem;
+  contain-intrinsic-size: auto 180px;
+  content-visibility: auto;
   padding: 0.9rem 1rem;
 }

@@ -867,3 +869,37 @@ a:focus-visible {
   text-overflow: ellipsis;
   white-space: nowrap;
 }
+
+.load-older-bar {
+  align-items: center;
+  display: flex;
+  flex-direction: column;
+  gap: 0.35rem;
+  margin: 0 auto 0.75rem;
+  max-width: 880px;
+}
+
+.load-older-btn {
+  background: var(--gd-surface, #141a23);
+  border: 1px solid var(--gd-border, #263141);
+  border-radius: 999px;
+  color: var(--gd-text, #e6ebf2);
+  font-size: 0.8rem;
+  min-height: 32px;
+  padding: 0.25rem 0.9rem;
+}
+
+.load-older-btn:disabled {
+  color: var(--gd-muted, #8c99ab);
+  cursor: wait;
+  opacity: 0.75;
+}
+
+.load-older-status {
+  color: var(--gd-muted, #8c99ab);
+  font-size: 0.78rem;
+}
+
+.load-older-status.is-error {
+  color: var(--gd-danger, #f87171);
+}
diff --git a/mcp-brain-viewer/static/viewer.js b/mcp-brain-viewer/static/viewer.js
index 537e8d2..712f09e 100644
--- a/mcp-brain-viewer/static/viewer.js
+++ b/mcp-brain-viewer/static/viewer.js
@@ -6,7 +6,7 @@
   var PASTE_THRESHOLD_BYTES = 4096;
   var FETCH_TIMEOUT_MS = 25000;
   var MAX_DRAFT_BYTES = 262144;
-  var STREAM_PLAIN_THRESHOLD = 24576;
+  var MESSAGE_PAGE_SIZE = 20;
   var STREAM_THOUGHT_TAIL_CHARS = 8192;
   var THOUGHT_STORAGE_KEY = "bv_show_thoughts";
   var ACTIVE_SESSION_KEY = "bv_active_session";
@@ -45,6 +45,9 @@
   var feedErrorTextEl = document.getElementById("feed-error-text");
   var btnRetryLoadEl = document.getElementById("btn-retry-load");
   var waitingEl = document.getElementById("waiting-state");
+  var loadOlderBarEl = document.getElementById("load-older-bar");
+  var btnLoadOlderEl = document.getElementById("btn-load-older");
+  var loadOlderStatusEl = document.getElementById("load-older-status");
   var feedEl = document.getElementById("feed");
   var jumpLatestEl = document.getElementById("jump-latest");

@@ -99,6 +102,13 @@
   var slashSelectedIndex = -1;
   var confirmDeleteId = null;
   var confirmDeleteTimer = null;
+  var oldestLoadedSeq = null;
+  var latestLoadedSeq = null;
+  var hasMoreOlder = false;
+  var totalMessages = 0;
+  var loadingOlder = false;
+  var olderLoadError = "";
+  var lastScrollTop = 0;

   function safeGet(key) {
     try {
@@ -276,6 +286,55 @@
     }
   }

+  function renderLoadOlderBar() {
+    if (!loadOlderBarEl) return;
+    if (!authenticated || !activeSessionId || (!hasMoreOlder && !olderLoadError)) {
+      loadOlderBarEl.hidden = true;
+      return;
+    }
+    loadOlderBarEl.hidden = false;
+    if (btnLoadOlderEl) {
+      btnLoadOlderEl.disabled = loadingOlder;
+      btnLoadOlderEl.setAttribute("aria-busy", loadingOlder ? "true" : "false");
+      if (olderLoadError) {
+        btnLoadOlderEl.textContent = "Retry loading older messages";
+      } else if (loadingOlder) {
+        btnLoadOlderEl.textContent = "Loading older messages...";
+      } else {
+        btnLoadOlderEl.textContent = "Load older messages";
+      }
+    }
+    if (loadOlderStatusEl) {
+      if (olderLoadError) {
+        loadOlderStatusEl.textContent = olderLoadError;
+        loadOlderStatusEl.classList.add("is-error");
+        loadOlderStatusEl.hidden = false;
+      } else {
+        loadOlderStatusEl.textContent = "";
+        loadOlderStatusEl.classList.remove("is-error");
+        loadOlderStatusEl.hidden = true;
+      }
+    }
+  }
+
+  function resetHistoryWindow() {
+    oldestLoadedSeq = null;
+    latestLoadedSeq = null;
+    hasMoreOlder = false;
+    totalMessages = 0;
+    loadingOlder = false;
+    olderLoadError = "";
+    lastScrollTop = 0;
+    renderLoadOlderBar();
+  }
+
+  function recordMessageSeq(msg) {
+    if (!msg || typeof msg.created_seq !== "number") return;
+    var seq = msg.created_seq;
+    if (oldestLoadedSeq === null || seq < oldestLoadedSeq) oldestLoadedSeq = seq;
+    if (latestLoadedSeq === null || seq > latestLoadedSeq) latestLoadedSeq = seq;
+  }
+
   function applyTheme(theme) {
     currentTheme = theme === "light" ? "light" : "dark";
     if (document.documentElement && typeof document.documentElement.setAttribute === "function") {
@@ -288,7 +347,14 @@
       var diagrams = feedEl.querySelectorAll(".mermaid-body");
       diagrams.forEach(function (host) {
         var raw = host.dataset && host.dataset.rawMermaid;
-        if (raw) renderMermaidIntoHost(host, raw);
+        if (!raw) return;
+        var details = typeof host.closest === "function" ? host.closest("details.fence-block") : null;
+        if (!details || details.open) {
+          renderMermaidIntoHost(host, raw);
+        } else {
+          // Mark closed diagrams stale so they re-render with the new theme on next expand.
+          host.dataset.renderedTheme = "";
+        }
       });
     }
   }
@@ -302,6 +368,12 @@
     if (btnAttachMediaEl) {
       btnAttachMediaEl.hidden = !(promptCapabilities.image || promptCapabilities.audio);
     }
+    if (mediaInputEl) {
+      var accepts = [];
+      if (promptCapabilities.image) accepts.push("image/*");
+      if (promptCapabilities.audio) accepts.push("audio/*");
+      mediaInputEl.accept = accepts.join(",");
+    }
   }

   function renderSessionMeta(meta) {
@@ -409,6 +481,7 @@
     closeSse();
     setBusy(false);
     resetStreamingState();
+    resetHistoryWindow();
     lastRenderedConfigJson = "";
     inFlightSessions = Object.create(null);
     pendingPastes = [];
@@ -520,6 +593,7 @@
       details.appendChild(pre);
     }
     parent.appendChild(details);
+    return details;
   }

   function appendSourceBlock(parent, raw, label) {
@@ -546,9 +620,11 @@
     host.replaceChildren();
     if (!host.dataset) host.dataset = {};
     host.dataset.rawMermaid = raw;
+    host.dataset.renderedTheme = currentTheme;
     var token = String(++renderToken);
     host.dataset.token = token;
     if (!ensureMermaid()) {
+      host.dataset.renderedTheme = "";
       appendSourceBlock(host, raw, "Copy Mermaid");
       return;
     }
@@ -557,6 +633,7 @@
     try {
       pending = window.mermaid.render(id, raw);
     } catch (err) {
+      host.dataset.renderedTheme = "";
       appendSourceBlock(host, raw, "Copy Mermaid");
       return;
     }
@@ -565,6 +642,7 @@
         if (!host.isConnected || host.dataset.token !== token) return;
         var svg = result && result.svg ? String(result.svg) : "";
         if (!svg) {
+          host.dataset.renderedTheme = "";
           appendSourceBlock(host, raw, "Copy Mermaid");
           return;
         }
@@ -572,17 +650,11 @@
       })
       .catch(function () {
         if (!host.isConnected || host.dataset.token !== token) return;
+        host.dataset.renderedTheme = "";
         appendSourceBlock(host, raw, "Copy Mermaid");
       });
   }

-  function renderMermaid(seg, bodyEl) {
-    var host = document.createElement("div");
-    host.className = "mermaid-body";
-    bodyEl.appendChild(host);
-    renderMermaidIntoHost(host, seg.raw);
-  }
-
   function renderSegmentList(content, bodyEl, deferMermaid) {
     bodyEl.replaceChildren();
     var segments = window.BrainViewerSegmenter.segmentBrainOutput(content);
@@ -625,8 +697,17 @@
         } else {
           var mbox = document.createElement("div");
           mbox.className = "mermaid-body";
-          buildFenceBlock(bodyEl, seg.raw, "Copy Mermaid", "mermaid", mbox);
-          renderMermaidIntoHost(mbox, seg.raw);
+          mbox.dataset.rawMermaid = seg.raw;
+          mbox.dataset.renderedTheme = "";
+          var mDetails = buildFenceBlock(bodyEl, seg.raw, "Copy Mermaid", "mermaid", mbox);
+          // Defer Mermaid SVG rendering until the collapsed <details> block is opened.
+          if (mDetails && typeof mDetails.addEventListener === "function") {
+            mDetails.addEventListener("toggle", function () {
+              if (mDetails.open && mbox.dataset.renderedTheme !== currentTheme) {
+                renderMermaidIntoHost(mbox, seg.raw);
+              }
+            });
+          }
         }
       } else if (seg.type === "code") {
         var langLabel = seg.lang || "text";
@@ -641,24 +722,6 @@
     renderSegmentList(content, bodyEl, false);
   }

-  function renderStreamingBody(content, bodyEl) {
-    var raw = String(content || "");
-    // Prevent main-thread "Page Unresponsive" freezes by avoiding full O(N) Markdown/OpenUI
-    // re-parsing on large streaming replies until the final `done` frame arrives.
-    if (raw.length > STREAM_PLAIN_THRESHOLD) {
-      var pre = bodyEl.firstElementChild;
-      if (!pre || !pre.classList || !pre.classList.contains("streaming-plain")) {
-        bodyEl.replaceChildren();
-        pre = document.createElement("pre");
-        pre.className = "streaming-plain";
-        bodyEl.appendChild(pre);
-      }
-      pre.textContent = raw;
-      return;
-    }
-    renderSegmentList(raw, bodyEl, true);
-  }
-
   function scheduleStreamRender() {
     if (streamRenderTimer !== null || streamRenderRaf !== null) return;
     var totalLen = streamingReply.length + streamingThoughtLen;
@@ -726,6 +789,7 @@
     var card = document.createElement("article");
     card.className = "msg-card " + (msg.role === "user" ? "msg-user" : "msg-assistant");
     if (msg.message_id) card.dataset.messageId = msg.message_id;
+    if (typeof msg.created_seq === "number") card.dataset.createdSeq = String(msg.created_seq);

     var meta = document.createElement("div");
     meta.className = "msg-meta";
@@ -1043,6 +1107,7 @@
           closeSse();
           clearStreamTimer();
           resetStreamingState();
+          resetHistoryWindow();
           lastRenderedConfigJson = "";
           setBusy(false);
           feedEl.replaceChildren();
@@ -1352,11 +1417,17 @@
     feedEl.replaceChildren();
     clearStreamTimer();
     resetStreamingState();
+    resetHistoryWindow();
     var msgs = data.messages || [];
+    hasMoreOlder = Boolean(data.has_more);
+    if (typeof data.oldest_seq === "number") oldestLoadedSeq = data.oldest_seq;
+    totalMessages = typeof data.total_messages === "number" ? data.total_messages : msgs.length;
     waitingEl.hidden = msgs.length > 0 || Boolean(data.in_flight);
     msgs.forEach(function (m) {
+      recordMessageSeq(m);
       feedEl.appendChild(buildMessageCard(m));
     });
+    renderLoadOlderBar();
     if (data.in_flight) {
       var pending = data.pending || {};
       mountStreamingCard(pending.reply || "", pending.thoughts || "", pending.status || "");
@@ -1364,9 +1435,75 @@
       setBusy(false);
     }
     maybeScrollToBottom(true);
+    if (feedViewportEl) lastScrollTop = feedViewportEl.scrollTop || 0;
   }

-  function reconcileSessionState(data) {
+  function loadOlderMessages() {
+    if (!authenticated || !activeSessionId || !hasMoreOlder || loadingOlder || oldestLoadedSeq === null) {
+      return Promise.resolve();
+    }
+    var targetSid = activeSessionId;
+    var reqSeq = selectSeq;
+    var cursor = oldestLoadedSeq;
+    loadingOlder = true;
+    olderLoadError = "";
+    renderLoadOlderBar();
+    var url =
+      "/api/sessions/" +
+      encodeURIComponent(targetSid) +
+      "/messages?before_seq=" +
+      encodeURIComponent(cursor) +
+      "&limit=" +
+      MESSAGE_PAGE_SIZE;
+    return fetchWithTimeout(url, { credentials: "same-origin" })
+      .then(parseJsonResponse)
+      .then(function (res) {
+        if (reqSeq !== selectSeq || activeSessionId !== targetSid) return;
+        loadingOlder = false;
+        if (!res || !res.ok || !res.data || !Array.isArray(res.data.messages)) {
+          olderLoadError = (res && res.data && res.data.error) || "Could not load older messages.";
+          renderLoadOlderBar();
+          return;
+        }
+        var older = res.data.messages;
+        var prevHeight = feedViewportEl ? feedViewportEl.scrollHeight : 0;
+        var prevTop = feedViewportEl ? feedViewportEl.scrollTop : 0;
+        var anchor = feedEl.firstChild || (feedEl.children && feedEl.children[0]) || null;
+        older.forEach(function (m) {
+          recordMessageSeq(m);
+          var existing = m.message_id
+            ? feedEl.querySelector('article.msg-card[data-message-id="' + m.message_id + '"]')
+            : null;
+          if (!existing) {
+            feedEl.insertBefore(buildMessageCard(m), anchor);
+          }
+        });
+        if (feedViewportEl) {
+          var heightDelta = feedViewportEl.scrollHeight - prevHeight;
+          if (heightDelta > 0) {
+            feedViewportEl.scrollTop = prevTop + heightDelta;
+            lastScrollTop = feedViewportEl.scrollTop;
+          }
+        }
+        hasMoreOlder = Boolean(res.data.has_more);
+        if (typeof res.data.oldest_seq === "number") {
+          oldestLoadedSeq = res.data.oldest_seq;
+        }
+        if (typeof res.data.total_messages === "number") {
+          totalMessages = res.data.total_messages;
+        }
+        olderLoadError = "";
+        renderLoadOlderBar();
+      })
+      .catch(function () {
+        if (reqSeq !== selectSeq || activeSessionId !== targetSid) return;
+        loadingOlder = false;
+        olderLoadError = "Network error loading older messages.";
+        renderLoadOlderBar();
+      });
+  }
+
+  function reconcileSessionState(data, isDelta) {
     var sid = data.session.session_id;
     var prevInFlight = Boolean(inFlightSessions[sid]);
     var nextInFlight = Boolean(data.in_flight);
@@ -1392,34 +1529,65 @@
     renderSessionMeta(data.session.meta);

     var msgs = data.messages || [];
-    var mounted = Array.from(feedEl.querySelectorAll("article.msg-card[data-message-id]"));
-    if (mounted.length > msgs.length) {
-      renderSessionState(data);
-      return;
-    }
-    for (var i = 0; i < mounted.length; i++) {
-      if (mounted[i].dataset.messageId !== msgs[i].message_id) {
+    if (typeof data.total_messages === "number") {
+      totalMessages = data.total_messages;
+    }
+    if (isDelta) {
+      // Delta reconciliation (?after_seq=...) appends only new messages and never wipes loaded history.
+      waitingEl.hidden = msgs.length > 0 || nextInFlight || feedEl.children.length > 0;
+      if (msgs.length) {
+        var wasNearDelta = isNearBottom();
+        msgs.forEach(function (m, idx) {
+          recordMessageSeq(m);
+          var existing = m.message_id
+            ? feedEl.querySelector('article.msg-card[data-message-id="' + m.message_id + '"]')
+            : null;
+          if (existing) return;
+          var card = buildMessageCard(m);
+          if (!nextInFlight && m.role === "assistant" && idx === msgs.length - 1 && streamingCard && streamingCard.parentNode === feedEl) {
+            feedEl.replaceChild(card, streamingCard);
+            streamingCard = null;
+          } else if (streamingCard && streamingCard.parentNode === feedEl) {
+            feedEl.insertBefore(card, streamingCard);
+          } else {
+            feedEl.appendChild(card);
+          }
+        });
+        maybeScrollToBottom(wasNearDelta);
+      }
+      renderLoadOlderBar();
+    } else {
+      var mounted = Array.from(feedEl.querySelectorAll("article.msg-card[data-message-id]"));
+      if (mounted.length > msgs.length) {
         renderSessionState(data);
         return;
       }
-    }
+      for (var i = 0; i < mounted.length; i++) {
+        if (mounted[i].dataset.messageId !== msgs[i].message_id) {
+          renderSessionState(data);
+          return;
+        }
+      }

-    waitingEl.hidden = msgs.length > 0 || nextInFlight;
-    if (msgs.length > mounted.length) {
-      var wasNear = isNearBottom();
-      for (var j = mounted.length; j < msgs.length; j++) {
-        var m = msgs[j];
-        var card = buildMessageCard(m);
-        if (!nextInFlight && m.role === "assistant" && j === msgs.length - 1 && streamingCard && streamingCard.parentNode === feedEl) {
-          feedEl.replaceChild(card, streamingCard);
-          streamingCard = null;
-        } else if (streamingCard && streamingCard.parentNode === feedEl) {
-          feedEl.insertBefore(card, streamingCard);
-        } else {
-          feedEl.appendChild(card);
+      waitingEl.hidden = msgs.length > 0 || nextInFlight;
+      if (msgs.length > mounted.length) {
+        var wasNear = isNearBottom();
+        for (var j = mounted.length; j < msgs.length; j++) {
+          var m = msgs[j];
+          recordMessageSeq(m);
+          var card = buildMessageCard(m);
+          if (!nextInFlight && m.role === "assistant" && j === msgs.length - 1 && streamingCard && streamingCard.parentNode === feedEl) {
+            feedEl.replaceChild(card, streamingCard);
+            streamingCard = null;
+          } else if (streamingCard && streamingCard.parentNode === feedEl) {
+            feedEl.insertBefore(card, streamingCard);
+          } else {
+            feedEl.appendChild(card);
+          }
         }
+        maybeScrollToBottom(wasNear);
       }
-      maybeScrollToBottom(wasNear);
+      renderLoadOlderBar();
     }

     if (nextInFlight) {
@@ -1467,12 +1635,17 @@

   function reconcileActiveSession(sessionId) {
     var reqSeq = selectSeq;
-    return fetchWithTimeout("/api/sessions/" + encodeURIComponent(sessionId), { credentials: "same-origin" })
+    var isDelta = latestLoadedSeq !== null;
+    var url =
+      "/api/sessions/" +
+      encodeURIComponent(sessionId) +
+      (isDelta ? "?after_seq=" + encodeURIComponent(latestLoadedSeq) + "&limit=200" : "");
+    return fetchWithTimeout(url, { credentials: "same-origin" })
       .then(parseJsonResponse)
       .then(function (res) {
         if (!res || reqSeq !== selectSeq || activeSessionId !== sessionId) return;
         if (!res.ok || !res.data.session) return;
-        reconcileSessionState(res.data);
+        reconcileSessionState(res.data, isDelta);
       })
       .catch(function () {});
   }
@@ -1562,6 +1735,8 @@
       setBusy(false);
       inFlightSessions[activeSessionId] = false;
       if (data.message) {
+        recordMessageSeq(data.message);
+        totalMessages = Math.max(totalMessages + 1, feedEl.children.length);
         var finalCard = buildMessageCard(data.message);
         if (streamingCard && streamingCard.parentNode === feedEl) {
           feedEl.replaceChild(finalCard, streamingCard);
@@ -1571,6 +1746,7 @@
             : null;
           if (!exists) feedEl.appendChild(finalCard);
         }
+        renderLoadOlderBar();
       }
       resetStreamingState();
       if (data.session) {
@@ -1624,6 +1800,7 @@
     clearStreamTimer();
     stopReconnectPoll();
     resetStreamingState();
+    resetHistoryWindow();
     lastRenderedConfigJson = "";
     setBusy(false);
     renderTabs();
@@ -1756,6 +1933,7 @@
         closeSse();
         clearStreamTimer();
         resetStreamingState();
+        resetHistoryWindow();
         lastRenderedConfigJson = "";
         setBusy(false);
         feedEl.replaceChildren();
@@ -1817,7 +1995,7 @@
       renderTabs();
       if (userCard.parentNode === feedEl) feedEl.removeChild(userCard);
       if (streamingCard && streamingCard.parentNode === feedEl) feedEl.removeChild(streamingCard);
-      streamingCard = null;
+      resetStreamingState();
       if (!chatInputEl.value && !pendingPastes.length && !pendingAttachments.length) {
         chatInputEl.value = originalDraft;
         pendingPastes = originalPastes.slice();
@@ -1845,8 +2023,16 @@
         }
         // Only clear saved draft after the server accepts the prompt (202 Accepted).
         clearDraft(targetSessionId);
-        if (res.data.user_message && res.data.user_message.message_id) {
-          userCard.dataset.messageId = res.data.user_message.message_id;
+        if (res.data.user_message) {
+          recordMessageSeq(res.data.user_message);
+          totalMessages = Math.max(totalMessages + 1, feedEl.children.length);
+          if (res.data.user_message.message_id) {
+            userCard.dataset.messageId = res.data.user_message.message_id;
+          }
+          if (typeof res.data.user_message.created_seq === "number") {
+            userCard.dataset.createdSeq = String(res.data.user_message.created_seq);
+          }
+          renderLoadOlderBar();
         }
         if (res.data.session) {
           sessions = sessions.map(function (s) {
@@ -1871,14 +2057,36 @@
     }
   });

+  function showMediaError(msg) {
+    if (!feedErrorEl || !feedErrorTextEl) return;
+    feedErrorEl.hidden = false;
+    feedErrorTextEl.textContent = msg;
+  }
+
   function queueMediaFile(file) {
     if (!file || typeof FileReader === "undefined") return;
     var mime = String(file.type || "");
     var kind = mime.indexOf("image/") === 0 ? "image" : (mime.indexOf("audio/") === 0 ? "audio" : "");
-    if (!kind) return;
-    if (kind === "image" && !promptCapabilities.image) return;
-    if (kind === "audio" && !promptCapabilities.audio) return;
-    if (pendingAttachments.length >= 4 || file.size > 10 * 1024 * 1024) return;
+    if (!kind) {
+      showMediaError("Unsupported file type; select an image or audio file.");
+      return;
+    }
+    if (kind === "image" && !promptCapabilities.image) {
+      showMediaError("Active ACP model does not support image attachments.");
+      return;
+    }
+    if (kind === "audio" && !promptCapabilities.audio) {
+      showMediaError("Active ACP model does not support audio attachments.");
+      return;
+    }
+    if (pendingAttachments.length >= 4) {
+      showMediaError("Maximum of 4 media attachments per prompt.");
+      return;
+    }
+    if (file.size > 10 * 1024 * 1024) {
+      showMediaError("Media attachment exceeds the 10 MB size limit.");
+      return;
+    }
     var reader = new FileReader();
     reader.onload = function () {
       var res = String(reader.result || "");
@@ -2038,12 +2246,23 @@
     }
   });

+  if (btnLoadOlderEl) {
+    btnLoadOlderEl.addEventListener("click", function () {
+      loadOlderMessages();
+    });
+  }
+
   if (feedViewportEl) {
     feedViewportEl.addEventListener("scroll", function () {
+      var curTop = feedViewportEl.scrollTop || 0;
       userPinnedToBottom = isNearBottom();
       if (userPinnedToBottom && jumpLatestEl) {
         jumpLatestEl.hidden = true;
       }
+      if (curTop < lastScrollTop && curTop <= 80 && hasMoreOlder && !loadingOlder && !olderLoadError) {
+        loadOlderMessages();
+      }
+      lastScrollTop = curTop;
     }, { passive: true });
   }

diff --git a/mcp-brain-viewer/store.py b/mcp-brain-viewer/store.py
index 988ff76..bca7ecf 100644
--- a/mcp-brain-viewer/store.py
+++ b/mcp-brain-viewer/store.py
@@ -12,6 +12,8 @@ from typing import Any

 from clock import Clock, SystemClock

+MAX_SQLITE_INT = (1 << 63) - 1
+
 _SCHEMA = """
 PRAGMA journal_mode = WAL;
 PRAGMA synchronous = NORMAL;
@@ -291,6 +293,113 @@ class ViewerStore:
             ).fetchall()
         return [self._row_to_message(r) for r in rows]

+    def list_messages_page(
+        self,
+        session_id: str,
+        *,
+        limit: int = 20,
+        before_seq: int | None = None,
+        after_seq: int | None = None,
+    ) -> dict[str, Any]:
+        """Return a bounded chronological message page and pagination metadata.
+
+        Uses the composite index (session_id, created_seq) so initial loads, older-page
+        fetches, and delta reconnect reconciles avoid scanning the full session history.
+
+        Args:
+            session_id: Target chat session identifier.
+            limit: Page size in [1, 200].
+            before_seq: Optional exclusive upper cursor (created_seq < before_seq).
+            after_seq: Optional exclusive lower cursor (created_seq > after_seq).
+
+        Returns:
+            Dict containing chronological `messages`, `has_more`, `oldest_seq`, and `total_messages`.
+
+        Raises:
+            ValueError: Invalid bounds or both `before_seq` and `after_seq` supplied together.
+        """
+        if before_seq is not None and after_seq is not None:
+            raise ValueError("before_seq and after_seq cannot be combined")
+        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1 or limit > 200:
+            raise ValueError("limit must be between 1 and 200")
+        if before_seq is not None and (
+            isinstance(before_seq, bool) or not isinstance(before_seq, int) or before_seq < 1 or before_seq > MAX_SQLITE_INT
+        ):
+            raise ValueError("before_seq must be between 1 and 2^63-1")
+        if after_seq is not None and (
+            isinstance(after_seq, bool) or not isinstance(after_seq, int) or after_seq < 0 or after_seq > MAX_SQLITE_INT
+        ):
+            raise ValueError("after_seq must be between 0 and 2^63-1")
+
+        with self._lock:
+            total = int(
+                self._conn.execute(
+                    "SELECT COUNT(*) FROM chat_messages WHERE session_id = ?",
+                    (session_id,),
+                ).fetchone()[0]
+            )
+            if after_seq is not None:
+                # Delta fetch for reconnect/visibility reconciliation in ascending order.
+                rows = self._conn.execute(
+                    """
+                    SELECT * FROM chat_messages
+                    WHERE session_id = ? AND created_seq > ?
+                    ORDER BY created_seq ASC
+                    LIMIT ?
+                    """,
+                    (session_id, after_seq, limit + 1),
+                ).fetchall()
+                has_more_after = len(rows) > limit
+                messages = [self._row_to_message(r) for r in rows[:limit]]
+                has_older = (
+                    bool(
+                        self._conn.execute(
+                            "SELECT 1 FROM chat_messages WHERE session_id = ? AND created_seq <= ? LIMIT 1",
+                            (session_id, after_seq),
+                        ).fetchone()
+                    )
+                    if after_seq > 0
+                    else False
+                )
+                return {
+                    "messages": messages,
+                    "has_more": has_older,
+                    "has_more_after": has_more_after,
+                    "oldest_seq": messages[0]["created_seq"] if messages else None,
+                    "total_messages": total,
+                }
+
+            # Fetch limit + 1 newest rows to determine has_more without a second range scan.
+            if before_seq is not None:
+                rows = self._conn.execute(
+                    """
+                    SELECT * FROM chat_messages
+                    WHERE session_id = ? AND created_seq < ?
+                    ORDER BY created_seq DESC
+                    LIMIT ?
+                    """,
+                    (session_id, before_seq, limit + 1),
+                ).fetchall()
+            else:
+                rows = self._conn.execute(
+                    """
+                    SELECT * FROM chat_messages
+                    WHERE session_id = ?
+                    ORDER BY created_seq DESC
+                    LIMIT ?
+                    """,
+                    (session_id, limit + 1),
+                ).fetchall()
+
+            has_more = len(rows) > limit
+            messages = [self._row_to_message(r) for r in reversed(rows[:limit])]
+            return {
+                "messages": messages,
+                "has_more": has_more,
+                "oldest_seq": messages[0]["created_seq"] if messages else None,
+                "total_messages": total,
+            }
+
     def create_session(self, token_hash: str, username: str, ttl_seconds: int) -> None:
         now = self._clock.now_epoch_ms()
         expires = now + int(ttl_seconds) * 1000
diff --git a/tests/test_brain_viewer.py b/tests/test_brain_viewer.py
index dd0c6bf..a10cbcc 100644
--- a/tests/test_brain_viewer.py
+++ b/tests/test_brain_viewer.py
@@ -2032,3 +2032,383 @@ def test_sse_coalesces_chunk_thought_bursts_preserves_order_and_revokes_immediat
                 await it.aclose()

     asyncio.run(_run())
+
+
+def test_windowed_message_pagination_store_and_http_matrix(tmp_path):
+    """Verify ViewerStore.list_messages_page and GET /api/sessions/{id}[/messages] pagination & bounds."""
+    from server import create_app
+
+    users_file = _write_users(tmp_path)
+    db_file = tmp_path / "paged.sqlite"
+    app = create_app(db_path=db_file, users_path=users_file)
+
+    async def _run():
+        transport = httpx.ASGITransport(app=app)
+        async with app.router.lifespan_context(app):
+            async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8110") as client:
+                # Unauthenticated /messages -> 401
+                assert (await client.get("/api/sessions/s-any/messages")).status_code == 401
+
+                assert (await client.post("/api/login", json={"username": "admin", "password": "secret-pass"})).status_code == 200
+                sess = app.state.store.create_chat_session("agy", "Paged Chat")
+                sid = sess["session_id"]
+                for i in range(1, 56):
+                    app.state.store.append_message(sid, "user" if i % 2 else "assistant", f"msg-{i}")
+
+                # Unknown session -> 404
+                assert (await client.get("/api/sessions/missing/messages")).status_code == 404
+
+                # Initial GET /api/sessions/{sid} returns latest 20 (36..55)
+                s_resp = await client.get(f"/api/sessions/{sid}")
+                assert s_resp.status_code == 200
+                s_data = s_resp.json()
+                assert [m["created_seq"] for m in s_data["messages"]] == list(range(36, 56))
+                assert s_data["has_more"] is True
+                assert s_data["oldest_seq"] == 36
+                assert s_data["total_messages"] == 55
+
+                # Older page 1: before_seq=36 -> 16..35
+                p1 = (await client.get(f"/api/sessions/{sid}/messages?before_seq=36&limit=20")).json()
+                assert [m["created_seq"] for m in p1["messages"]] == list(range(16, 36))
+                assert p1["has_more"] is True
+                assert p1["oldest_seq"] == 16
+
+                # Older page 2: before_seq=16 -> 1..15
+                p2 = (await client.get(f"/api/sessions/{sid}/messages?before_seq=16&limit=20")).json()
+                assert [m["created_seq"] for m in p2["messages"]] == list(range(1, 16))
+                assert p2["has_more"] is False
+                assert p2["oldest_seq"] == 1
+
+                # Older page 3: before_seq=1 -> []
+                p3 = (await client.get(f"/api/sessions/{sid}/messages?before_seq=1&limit=20")).json()
+                assert p3["messages"] == []
+                assert p3["has_more"] is False
+                assert p3["oldest_seq"] is None
+
+                # Delta after_seq=53 -> [54, 55]; after_seq=55 -> []
+                d1 = (await client.get(f"/api/sessions/{sid}?after_seq=53&limit=200")).json()
+                assert [m["created_seq"] for m in d1["messages"]] == [54, 55]
+                assert d1["total_messages"] == 55
+                d2 = (await client.get(f"/api/sessions/{sid}/messages?after_seq=53")).json()
+                assert [m["created_seq"] for m in d2["messages"]] == [54, 55]
+                d3 = (await client.get(f"/api/sessions/{sid}/messages?after_seq=55")).json()
+                assert d3["messages"] == []
+
+                # Negative/boundary validation -> 400 (including 64-bit overflow, huge ints, and underscores)
+                for bad_q in (
+                    "limit=0",
+                    "limit=201",
+                    "limit=abc",
+                    "limit=1_0",
+                    "before_seq=0",
+                    "after_seq=-1",
+                    "before_seq=10&after_seq=5",
+                    "before_seq=9223372036854775808",
+                    "after_seq=9223372036854775808",
+                    "before_seq=999999999999999999999999999999",
+                ):
+                    assert (await client.get(f"/api/sessions/{sid}/messages?{bad_q}")).status_code == 400
+                    assert (await client.get(f"/api/sessions/{sid}?{bad_q}")).status_code == 400
+
+                with pytest.raises(ValueError):
+                    app.state.store.list_messages_page(sid, before_seq=1 << 63)
+                with pytest.raises(ValueError):
+                    app.state.store.list_messages_page(sid, after_seq=1 << 63)
+
+    asyncio.run(_run())
+
+
+def test_node_viewer_js_windowed_history_scroll_anchor_lazy_mermaid_and_cleanup():
+    """Verify windowed history, scroll-anchored prepend, lazy Mermaid, and dead-code removal in viewer.js."""
+    node = shutil.which("node")
+    if not node:
+        pytest.skip("node not installed")
+
+    script = r"""
+    const assert = require("assert");
+    const fs = require("fs");
+    const vm = require("vm");
+
+    const viewerSrc = fs.readFileSync("mcp-brain-viewer/static/viewer.js", "utf8");
+    assert(!viewerSrc.includes("STREAM_PLAIN_THRESHOLD"), "STREAM_PLAIN_THRESHOLD must be removed");
+    assert(!viewerSrc.includes("function renderStreamingBody"), "renderStreamingBody must be removed");
+    assert(!viewerSrc.includes("function renderMermaid("), "renderMermaid must be removed");
+
+    function makeEl(tag, id) {
+      const el = {
+        tagName: tag.toUpperCase(),
+        id: id || "",
+        className: "",
+        hidden: false,
+        disabled: false,
+        checked: false,
+        open: false,
+        value: "",
+        accept: "",
+        _textContent: "",
+        _innerHTML: "",
+        children: [],
+        dataset: {},
+        style: {},
+        listeners: {},
+        parentNode: null,
+        scrollTop: 0,
+        clientHeight: 400,
+        classList: {
+          _set: new Set(),
+          add(c) { this._set.add(c); },
+          remove(c) { this._set.delete(c); },
+          toggle(c, force) {
+            if (force === undefined) { if (this._set.has(c)) this._set.delete(c); else this._set.add(c); }
+            else if (force) this._set.add(c); else this._set.delete(c);
+          },
+          contains(c) { return this._set.has(c); },
+        },
+        setAttribute(k, v) { if (k.startsWith("data-")) this.dataset[k.slice(5)] = String(v); },
+        addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); },
+        click() { (this.listeners.click || []).forEach(fn => fn({ stopPropagation() {}, preventDefault() {}, target: this })); },
+        dispatchToggle(nextOpen) {
+          this.open = Boolean(nextOpen);
+          (this.listeners.toggle || []).forEach(fn => fn({ target: this }));
+        },
+        appendChild(ch) { ch.parentNode = this; this.children.push(ch); return ch; },
+        insertBefore(ch, ref) {
+          ch.parentNode = this;
+          const idx = ref ? this.children.indexOf(ref) : -1;
+          if (idx >= 0) this.children.splice(idx, 0, ch);
+          else this.children.push(ch);
+          return ch;
+        },
+        removeChild(ch) { this.children = this.children.filter(x => x !== ch); ch.parentNode = null; },
+        replaceChild(n, o) { const i = this.children.indexOf(o); if (i >= 0) { this.children[i] = n; n.parentNode = this; } },
+        replaceChildren(...args) { this.children = []; args.forEach(a => this.appendChild(a)); },
+        contains(target) { return target === this || this.children.some(c => c.contains && c.contains(target)); },
+        closest(sel) {
+          let cur = this;
+          while (cur) {
+            if (sel === "details.fence-block" && cur.tagName === "DETAILS" && cur.className.includes("fence-block")) return cur;
+            cur = cur.parentNode;
+          }
+          return null;
+        },
+        querySelector(sel) { return this.querySelectorAll(sel)[0] || null; },
+        querySelectorAll(sel) {
+          const out = [];
+          const walk = node => {
+            if (!node || !node.children) return;
+            for (const c of node.children) {
+              if (!c.tagName) continue;
+              let match = false;
+              if (sel === ".mermaid-body" && c.className.includes("mermaid-body")) match = true;
+              if (sel === "details.fence-block" && c.tagName === "DETAILS" && c.className.includes("fence-block")) match = true;
+              if (sel === "article.msg-card[data-message-id]" && c.tagName === "ARTICLE" && c.dataset.messageId) match = true;
+              const idMatch = /^article\.msg-card\[data-message-id="([^"]+)"\]$/.exec(sel);
+              if (idMatch && c.tagName === "ARTICLE" && c.dataset.messageId === idMatch[1]) match = true;
+              if (sel === '.stream-status[data-role="status"]' && c.dataset.role === "status") match = true;
+              if (sel === '.thought-block[data-role="thoughts"]' && c.dataset.role === "thoughts") match = true;
+              if (sel === ".msg-body" && c.className.includes("msg-body")) match = true;
+              if (match) out.push(c);
+              walk(c);
+            }
+          };
+          walk(this);
+          return out;
+        },
+        focus() {},
+      };
+      Object.defineProperty(el, "firstChild", { get() { return el.children[0] || null; } });
+      Object.defineProperty(el, "isConnected", { get() { return true; } });
+      Object.defineProperty(el, "scrollHeight", {
+        get() {
+          if (el.id === "feed-viewport") return elements["feed"].children.length * 100;
+          return el.children.length * 100;
+        },
+      });
+      Object.defineProperty(el, "textContent", {
+        get() { return el._textContent; },
+        set(v) { el._textContent = String(v); },
+      });
+      Object.defineProperty(el, "innerHTML", {
+        get() { return el._innerHTML; },
+        set(v) { el._innerHTML = String(v); },
+      });
+      return el;
+    }
+
+    const ids = [
+      "login-view","viewer-view","login-form","login-username","login-password","login-error",
+      "inbox-sidebar","sidebar-backdrop","btn-sidebar-toggle","active-chat-title","session-search",
+      "inbox-filters","session-controls","harness-select","btn-new-chat","btn-empty-new-chat",
+      "config-controls","toggle-thoughts","conn-badge","btn-theme-toggle","btn-logout","acp-meta-bar",
+      "session-tabs","feed-viewport","feed-loading","feed-error","feed-error-text","btn-retry-load",
+      "waiting-state","load-older-bar","btn-load-older","load-older-status","feed","jump-latest",
+      "composer-form","paste-chips","media-file-input","slash-menu","chat-input","composer-size",
+      "btn-attach-media","btn-slash-cmds","btn-send","btn-cancel"
+    ];
+    const elements = {};
+    ids.forEach(id => { elements[id] = makeEl("div", id); });
+    const storage = {};
+    const fetchLog = [];
+    const esList = [];
+    let mermaidRenderCalls = 0;
+    let resolveOlderFetch = null;
+    let failOlderOnce = true;
+
+    class FakeFileReader {
+      readAsDataURL() {
+        this.result = "data:image/png;base64,AA==";
+        if (this.onload) this.onload();
+      }
+    }
+
+    class FakeEventSource {
+      constructor(url) { this.url = url; this.readyState = 1; this.listeners = {}; esList.push(this); }
+      addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); }
+      emit(ev, data) { (this.listeners[ev] || []).forEach(fn => fn({ data: JSON.stringify(data) })); }
+      close() { this.readyState = 2; }
+    }
+
+    const makeMsg = i => ({
+      message_id: "m" + i,
+      created_seq: i,
+      role: i % 2 ? "user" : "assistant",
+      content: i === 40 ? '```mermaid\ngraph TD\nA-->B\n```' : "msg " + i,
+      thoughts: "",
+    });
+    const s1 = { session_id: "s1", harness: "agy", title: "S1", updated_at: "2026-12-17T00:00:02Z", config_options: [], meta: { prompt_capabilities: { image: true, audio: false } }, pinned: false, archived: false };
+    const s2 = { session_id: "s2", harness: "agy", title: "S2", updated_at: "2026-12-17T00:00:01Z", config_options: [], meta: {}, pinned: false, archived: false };
+
+    const sandbox = {
+      console, URL, Map, Set, Array, Number, String, JSON, Math, Error, Promise, Object, Date,
+      isFinite, encodeURIComponent, AbortController: class { constructor(){ this.signal={}; } abort(){} },
+      EventSource: FakeEventSource,
+      setTimeout: () => 1, clearTimeout: () => {}, setInterval: () => 1, clearInterval: () => {},
+      localStorage: { getItem: k => (k in storage ? storage[k] : null), setItem: (k, v) => { storage[k] = String(v); }, removeItem: k => { delete storage[k]; } },
+      addEventListener() {},
+      navigator: {},
+      document: {
+        hidden: false,
+        documentElement: { setAttribute() {} },
+        getElementById: id => elements[id] || null,
+        createElement: tag => makeEl(tag),
+        createTextNode: t => ({ isTextNode: true, data: String(t || ""), appendData(s) { this.data += s; } }),
+        addEventListener() {},
+      },
+      mermaid: {
+        initialize() {},
+        render() { mermaidRenderCalls++; return Promise.resolve({ svg: "<svg></svg>" }); },
+      },
+      FileReader: FakeFileReader,
+      OpenUIPreview: require("./tools/prompt-composer/openui-preview.js"),
+      BrainViewerSegmenter: require("./mcp-brain-viewer/static/segmenter.js"),
+      BrainViewerMarkdown: require("./mcp-brain-viewer/static/safe-markdown.js"),
+      fetch(url) {
+        fetchLog.push(url);
+        if (url === "/api/session") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
+        if (url === "/api/harnesses") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ harnesses: [{ id: "agy", label: "Agy", available: true }] })) });
+        if (url === "/api/sessions") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ sessions: [s1, s2] })) });
+        if (url === "/api/sessions/s1") {
+          const msgs = Array.from({ length: 20 }, (_, idx) => makeMsg(21 + idx));
+          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session: s1, commands: [], messages: msgs, has_more: true, oldest_seq: 21, total_messages: 40, in_flight: false, pending: null })) });
+        }
+        if (url === "/api/sessions/s1/messages?before_seq=21&limit=20") {
+          if (failOlderOnce) {
+            failOlderOnce = false;
+            return Promise.resolve({ ok: false, status: 500, text: () => Promise.resolve(JSON.stringify({ error: "db busy" })) });
+          }
+          const older = Array.from({ length: 20 }, (_, idx) => makeMsg(1 + idx));
+          return new Promise(resolve => {
+            resolveOlderFetch = () => resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ messages: older, has_more: false, oldest_seq: 1, total_messages: 40 })) });
+            if (!sandbox.__holdOlder) resolveOlderFetch();
+          });
+        }
+        if (url === "/api/sessions/s1?after_seq=40&limit=200") {
+          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session: s1, commands: [], messages: [makeMsg(40), makeMsg(41)], has_more: false, oldest_seq: 1, total_messages: 41, in_flight: false, pending: null })) });
+        }
+        if (url === "/api/sessions/s2") {
+          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session: s2, commands: [], messages: [makeMsg(101)], has_more: false, oldest_seq: 101, total_messages: 1, in_flight: false, pending: null })) });
+        }
+        return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
+      },
+    };
+    sandbox.window = sandbox;
+    sandbox.globalThis = sandbox;
+    vm.runInNewContext(viewerSrc, sandbox);
+
+    (async () => {
+      await new Promise(r => setImmediate(r));
+      // (a) Initial render: 20 cards, load-older-bar visible, lazy Mermaid (0 calls while collapsed), mediaInputEl.accept="image/*".
+      assert.strictEqual(elements["feed"].children.length, 20);
+      assert.strictEqual(elements["load-older-bar"].hidden, false);
+      assert.strictEqual(mermaidRenderCalls, 0);
+      assert.strictEqual(elements["media-file-input"].accept, "image/*");
+
+      // (b) Expand Mermaid <details> -> 1; theme -> light -> 2; close & theme -> dark -> stays 2; reopen -> 3.
+      const mDetails = elements["feed"].children[19].querySelector("details.fence-block");
+      mDetails.dispatchToggle(true);
+      await new Promise(r => setImmediate(r));
+      assert.strictEqual(mermaidRenderCalls, 1);
+      elements["btn-theme-toggle"].click();
+      await new Promise(r => setImmediate(r));
+      assert.strictEqual(mermaidRenderCalls, 2);
+      mDetails.dispatchToggle(false);
+      elements["btn-theme-toggle"].click();
+      await new Promise(r => setImmediate(r));
+      assert.strictEqual(mermaidRenderCalls, 2);
+      mDetails.dispatchToggle(true);
+      await new Promise(r => setImmediate(r));
+      assert.strictEqual(mermaidRenderCalls, 3);
+
+      // (c) Older-page HTTP 500 error & Retry -> then load older messages -> prepends 1..20, preserves scroll anchor, hides bar, delta dedup appends only m41.
+      elements["feed-viewport"].scrollTop = 120;
+      elements["btn-load-older"].click();
+      await new Promise(r => setImmediate(r));
+      assert.strictEqual(elements["feed"].children.length, 20, "500 keeps mounted cards");
+      assert.strictEqual(elements["load-older-status"].hidden, false);
+      assert.strictEqual(elements["load-older-status"].classList.contains("is-error"), true);
+      assert(elements["btn-load-older"].textContent.includes("Retry"), "button offers Retry on error");
+
+      elements["btn-load-older"].click();
+      await new Promise(r => setImmediate(r));
+      assert.strictEqual(elements["load-older-status"].hidden, true);
+      assert.strictEqual(elements["feed"].children.length, 40);
+      assert.strictEqual(elements["feed"].children[0].dataset.messageId, "m1");
+      assert.strictEqual(elements["feed"].children[19].dataset.messageId, "m20");
+      assert.strictEqual(elements["feed"].children[20].dataset.messageId, "m21");
+      assert.strictEqual(elements["feed-viewport"].scrollTop, 120 + 2000);
+      assert.strictEqual(elements["load-older-bar"].hidden, true);
+
+      if (esList[0].onerror) esList[0].onerror();
+      if (esList[0].onopen) esList[0].onopen();
+      await new Promise(r => setImmediate(r));
+      assert(fetchLog.includes("/api/sessions/s1?after_seq=40&limit=200"), "delta reconcile used after_seq=40");
+      assert.strictEqual(elements["feed"].children.length, 41, "delta dedup skips duplicate m40 and appends only m41");
+
+      // (d) Real cross-tab race guard: start unresolved older fetch on s1, switch to s2, then resolve s1 fetch -> s2 stays intact.
+      elements["session-tabs"].children[0].children[0].children[0].click();
+      await new Promise(r => setImmediate(r));
+      assert.strictEqual(elements["feed"].children.length, 20);
+      sandbox.__holdOlder = true;
+      resolveOlderFetch = null;
+      elements["btn-load-older"].click();
+      assert.strictEqual(typeof resolveOlderFetch, "function", "s1 older fetch is in-flight");
+      elements["session-tabs"].children[1].children[0].children[0].click();
+      await new Promise(r => setImmediate(r));
+      assert.strictEqual(elements["feed"].children.length, 1);
+      assert.strictEqual(elements["feed"].children[0].dataset.messageId, "m101");
+      resolveOlderFetch();
+      await new Promise(r => setImmediate(r));
+      assert.strictEqual(elements["feed"].children.length, 1, "stale s1 older response discarded after tab switch");
+      assert.strictEqual(elements["feed"].children[0].dataset.messageId, "m101");
+
+      // (e) AC5: queueMediaFile surfaces inline error when audio is unsupported on s1.
+      elements["session-tabs"].children[0].children[0].children[0].click();
+      await new Promise(r => setImmediate(r));
+      elements["media-file-input"].files = [{ name: "clip.wav", type: "audio/wav", size: 100 }];
+      (elements["media-file-input"].listeners.change || []).forEach(fn => fn());
+      assert.strictEqual(elements["feed-error"].hidden, false);
+      assert(elements["feed-error-text"].textContent.toLowerCase().includes("audio"));
+    })().catch(err => { console.error(err); process.exit(1); });
+    """
+    res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
+    assert res.returncode == 0, res.stderr + res.stdout
```
<!-- END_GIT_DIFF -->

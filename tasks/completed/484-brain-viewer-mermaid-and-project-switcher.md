# Task 484: ACP Brain chat and removal of the viewer MCP

**File:** `tasks/completed/484-brain-viewer-mermaid-and-project-switcher.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-17T18:04:50Z
**Submitted:** 2026-12-16T15:08:47Z
**Started:** 2026-12-16T14:44:44Z

## Source Context

## Goal

Replace the Brain Viewer MCP with a session-based ACP chat on the existing page. The Manager talks to a zero-tool Brain, copies XML fences by hand, and keeps Hands on manual mode unless the automatic LLM MCP mode is explicitly selected.

## Manager's Notes

Voice note, corrected and translated. Typos fixed: استورینگ to storming, sarfshield and serfshield to surfshield, فنس to fence, هنز to Hands, تی ماکس to tmux, EMCP to MCP. Clarity 4. Assumption A1: the earlier Mermaid, Projects, and CDN work in this file is superseded. Assumption A2: "see the code" means a toggle for ACP `agent_thought_chunk` text, plus a model and variant picker. Assumption A3: the browser cannot speak ACP stdio, so a loopback bridge stays, and that bridge is not an MCP tool server.

The Manager is the only courier. The Brain generates XML. The Manager copies it into Hands. Delete the executor headless pipe that launches `command agy --agent cognitive-brain` and calls `render_output`. Delete the Brain Viewer MCP server from the repo and from the host. Keep the existing login password. Keep the CLI Brain launchers for tmux. Add an ACP Brain the page can attach to, for every harness that already has a zero-tool Brain. Sessions are tabs. Projects and a file manager are out. Long pastes render as a pasted-file chip with an id, while the full text is sent to the Brain as an ACP resource block. Any new JavaScript comes from a CDN. No downloaded JavaScript.

Brainstorm: required. The change is a UI, a protocol boundary, and a hard-to-reverse delete. Manual mode blocks `brain_turn`, so this file holds the local plan until the Manager approves it. No product code is deleted before that approval.

## Local TODOs

- [x] Record the amended scope and the ACP plan
- [x] Manager approves the plan
- [x] Remove the Brain Viewer MCP and the executor headless pipe
- [x] Serve an ACP chat bridge on the existing page and password
- [x] Render Markdown, OpenUI, Mermaid, and copyable XML fences
- [x] Add session tabs, model and variant selection, and the thought toggle
- [x] Wire the ACP Brain launch for every harness that already ships a zero-tool Brain

## Phase 1: Backend ACP Slash Commands, Always-On OpenUI, Grok ACP, Inbox Schema/PATCH, and 8-Harness Uniformity

- [x] Step 1: Add ACP slash-command capture, stronger ACP-chat OpenUI preference/reminder, and Grok zero-tool ACP harness in `mcp-brain-viewer/acp_bridge.py`
- [x] Step 2: Add `pinned`, `archived`, and `touch_updated` support in `mcp-brain-viewer/store.py`
- [x] Step 3: Add `PATCH /api/sessions/{session_id}`, surface `commands`, and guard slash-command auto-titling in `mcp-brain-viewer/server.py`
- [x] Step 4: Unify all 8 harnesses in `scripts/build_antigravity_plugin.py` and regenerate `harnesses/`

## Phase 2: Frontend Slash Menu, Universal Collapsible/Copyable Fences, BarChart Hydration, Inbox Actions, Drafts, and Pass 4 Fixes

- [x] Step 5: Add `data-pct` on `.openui-bar-fill` in `tools/prompt-composer/openui-preview.js` and fix `toggleComposerTheme` in `tools/prompt-composer/index.html`
- [x] Step 6: Extract generic fenced `code` blocks in `mcp-brain-viewer/static/segmenter.js`
- [x] Step 7: Add `#inbox-filters`, `#slash-menu`, `#btn-slash-cmds`, and `--gd-*` styles in `mcp-brain-viewer/static/index.html` and `viewer.css`
- [x] Step 8: Implement O(1) thought counter, clipboard fallback, `BarChart` hydration, universal collapsible/copyable fences + `Copy all fences`, slash-command popover, inbox pin/archive/rename/delete, and `localStorage` drafts in `mcp-brain-viewer/static/viewer.js`

## Phase 3: Living Folder Docs, 4-Category Tests, Live Zero-Tool Audit, and QA Transition

- [x] Step 9: Update `mcp-brain-viewer/README.md`, `mcp-brain-viewer/DECISIONS.md`, `docs/brain-viewer.md`, and `CHANGELOG.md`
- [x] Step 10: Expand `tests/test_brain_viewer.py`, `tests/test_brain_harness_agents.py`, and `tests/test_openui_skill.py` with 4-category tests
- [x] Step 11: Run read-only live zero-tool + `/usage` + OpenUI probe against `agy` and verify protected files
- [x] Step 12: Run `lint_task_file` and `custom_context_qa_transition`

## Acceptance Criteria

- [x] `mcp-brain-viewer` no longer exposes MCP tools, and the host unit no longer serves `/mcp`
- [x] `agents/cognitive-executor.md` no longer tells Hands to pipe a headless Brain turn or to call `render_output`
- [x] The signed-in page is a chat with an input box, Enter to send, and more than one session tab
- [x] Replies render Markdown, OpenUI, and Mermaid, and XML fences can be copied
- [x] A long paste shows as a pasted file with an id, and the ACP `session/prompt` still carries the full text
- [x] The Brain process is the existing zero-tool `cognitive-brain` agent. The page can switch model and variant when the agent advertises them, and can hide or show thought text
- [x] Default mode stays manual. Automatic mode remains only the existing LLM MCP path
- [x] `system-prompt.md`, `system-prompt.manual.md`, and `mcp-brain-bridge/` stay byte-identical

## Verification Evidence

- **Test command:** rtk test ./mcp-brain-bridge/.venv/bin/pytest tests/test_brain_viewer.py tests/test_brain_harness_agents.py tests/test_openui_skill.py tests/test_planner_server.py tests/test_prompt_sync.py -q --tb=short
- **Expected result:** all viewer, harness, OpenUI, planner, and prompt-sync tests pass with exit code 0
- **Actual result:** `rtk test` reported `262 passed, 1 warning in 9.61s`, exit 0 (including M1-M4 regressions: O(delta) `appendData` streaming, 50ms SSE coalescing + stat-cache revocation, strict `_validate_attachments`, and non-Pydantic `prompt_capabilities` fallback). `python3 -m py_compile mcp-brain-viewer/auth.py mcp-brain-viewer/store.py mcp-brain-viewer/acp_bridge.py mcp-brain-viewer/server.py mcp-brain-viewer/hub.py` exited 0. `node --check` passed on `mcp-brain-viewer/static/viewer.js`, `mcp-brain-viewer/static/segmenter.js`, and `mcp-brain-viewer/static/safe-markdown.js`. `python3 scripts/build_antigravity_plugin.py --check` reported `in sync (243 generated files, 8 harnesses)`, exit 0. `git diff HEAD -- system-prompt.md system-prompt.manual.md mcp-brain-bridge/` is 0 bytes.
- **Exit code:** 0

Strict tooling skip: repo root `/home/mohammad/cognitive-lead-hq`. Marker scan: no `build.gradle.kts`, no `pyproject.toml`, no `nest-cli.json`, no `vite.config.*`, no `nuxt.config.*`, no `package.json` stack match for Next, Expo, or `src/ports/`. Matched skills: none. Reason: HQ prompt and Python MCP repo has no stack skill in the registry, so the gate is this pytest run plus `lint_task_file`.

> Verification runner rule: `pytest tests/test_brain_viewer.py tests/test_brain_harness_agents.py -q --tb=line` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Deleting the viewer MCP drops the live card feed on port 8110. A wrong ACP child could still expose tools. A large resource block can exceed an agent prompt limit.
- **Rollback plan:** Restore `mcp-brain-viewer/` and the executor headless section from git, reinstall the user unit, and restart it.

## Proposed Plan

The plan is waiting for approval. Product files stay as they are until then.

1. Delete the MCP surface in `mcp-brain-viewer/server.py` (`render_output`, `viewer_status`, `/mcp`) and remove the user unit's MCP process. Keep the login that reads `planner-users.json`.
2. Replace the page with a chat. The bridge speaks ACP JSON-RPC to a stdio child. It is not an MCP server. The child is `agy acp --agent cognitive-brain`, the Grok equivalent, or `opencode acp` on the isolated brain profile. Those agents already set `tools: []`.
3. Map the browser to ACP. `session/new` opens a tab. `session/list` plus `session/load` or `session/resume` restores one. `session/prompt` sends the turn. `agent_message_chunk` is the reply. `agent_thought_chunk` is hidden unless the toggle is on. `session/set_config_option` sets model and variant when the agent sends `config_option_update`.
4. A paste at or above 4 KB becomes a chip labeled `Pasted file` plus an id. The prompt also includes one `resource` block whose `text` is the full paste, per the ACP prompt-turn example.
5. Render Markdown, OpenUI, and Mermaid 12.4.1 from the pinned jsDelivr URL. XML fences stay visible and copyable. No new JavaScript file is committed.
6. Delete the headless section in `agents/cognitive-executor.md` around the `render_output` requirement, then regenerate harnesses. CLI launchers (`agy-brain`, `grok-brain`, `oc-brain`) stay for tmux. Hands ACP daemons stay on `cognitive-executor`.
7. Leave Cursor, Codex, and Muse out of the ACP Brain list. They have no zero-tool Brain agent today. Antigravity, Grok, OpenCode, Gemini, and Claude already do.

---

## Execution Log & Reasoning

Amendment 2026-12-16: the Manager replaced the Mermaid and project-switcher goal with an ACP chat. The previous CDN and renderer work is history in the log below. No product file was edited for this amendment. The plan is unapproved. Brainstorm is required and is recorded locally because manual mode blocks `brain_turn`.

Manager approved the ACP Brain chat plan ("Approved", 2026-12-16). Executing in Manual Mode with autopilot locked. Host CLI probe confirmed ACP support for `agy acp --agent cognitive-brain --stdio`, `opencode acp`, and `gemini --acp`; `grok` and `claude` have no `--acp` flag on this host. Installed `agent-client-protocol==0.12.1` for the loopback ACP bridge and pytest.

Implementation summary:
- Removed FastMCP (`/mcp`, `render_output`, `viewer_status`) from `mcp-brain-viewer/server.py` and updated `services/mcp-brain-viewer.service`.
- Added `mcp-brain-viewer/acp_bridge.py` (`AcpBridgeManager`, `BrainAcpClient`) using `agent-client-protocol` over stdio with `mcp_servers=[]` and strict `DeniedOutcome` permission rejection.
- Updated `mcp-brain-viewer/store.py`, `hub.py`, and `static/` (`index.html`, `viewer.css`, `viewer.js`) for multi-tab ACP sessions, model/variant `config_options`, `agent_thought_chunk` toggle, `>= 4 KB` paste chips sent as ACP `resource` blocks, OpenUI preview, Mermaid 12.4.1 via pinned jsDelivr CDN with SRI, and copyable XML fences.
- Removed the headless Brain pipe from `agents/cognitive-executor.md` and `brain-viewer` MCP wiring from `scripts/build_antigravity_plugin.py`, then regenerated all 8 harnesses (`238` files in sync).
- Updated `tests/test_brain_viewer.py`, `tests/test_brain_harness_agents.py`, `mcp-brain-viewer/README.md`, `mcp-brain-viewer/DECISIONS.md` (ADR-004), `docs/brain-viewer.md`, and `CHANGELOG.md`.

Closure (2026-12-17):
- QA Engineer: VERDICT: QA_PASSED (all V1-V4 fixes and M1-M4 regression tests verified, 262 passed in 9.61s).
- Code Reviewer: APPROVED / PO_REVIEW_PENDING (0 blockers, 0 should-fix, 2 non-blocking NITs).
- Manager: Approved for Closure (2026-12-17).

O(delta) streaming, 50ms SSE coalescing, stat-cached auth & attachment hardening pass (2026-12-17):
- `mcp-brain-viewer/auth.py`: added `(st_mtime_ns, st_ctime_ns, st_size, st_ino)` stat-keyed caching + `threading.Lock` in `UserStore.load()` (keeping `PBKDF2_ITERATIONS = 600_000` untouched).
- `mcp-brain-viewer/store.py`: updated `ViewerStore.get_session()` to run `SELECT` under `self._lock` only and open `with self._conn:` only when deleting an expired row.
- `mcp-brain-viewer/acp_bridge.py`: fixed non-Pydantic `prompt_capabilities` fallback (`hasattr(..., "model_dump")` before `_dump_obj`).
- `mcp-brain-viewer/server.py`: added `_validate_attachments` (`image/`/`audio/` MIME prefix, strict `base64.b64decode(..., validate=True)`, server-computed `bytes`) and 50ms SSE `chunk`/`thought` coalescing (`<= 4096` chars, strict ordering, single `_current_user` check per yielded frame).
- `mcp-brain-viewer/static/viewer.js` & `index.html` (`?v=7`): refactored live streaming to O(delta) `Text.appendData` into one cached `<pre class="streaming-plain">` + `streamingThoughtTail` rolling buffer + passive `userPinnedToBottom` scroll tracking + `resetStreamingState()` + `showLogin()` paste/input clear.
- `tests/test_brain_viewer.py`: added M1–M4 regressions (`262 passed, 1 warning in 9.61s`); updated `mcp-brain-viewer/README.md` and `mcp-brain-viewer/DECISIONS.md` (`ADR-008`).
- Binding Fallback Rule skip: root `/home/mohammad/cognitive-lead-hq`, marker scan found no framework stack match (Starlette/Python + vanilla JS), matched stack skills = none.

QA hotfix & test-suite speedup completion (2026-12-17):
- Fixed F1 (`test_store_and_patch_session_pin_archive_rename` cookie pop/restore instead of nested `TestClient` lifespan teardown) and F2 (`test_sse_stream_replays_cached_commands_on_connect` direct ASGI `route.endpoint` + `it.aclose()`).
- Added test-only `TEST_PBKDF2_ITERATIONS = 1_000` fixtures in `tests/test_brain_viewer.py` and `tests/test_planner_server.py` with `test_viewer_production_pbkdf2_iterations_pinned_at_600k` and `test_planner_production_pbkdf2_iterations_pinned_at_600k` guarding production `600_000` defaults (suite runtime dropped from ~73s to 10.23s).
- Extended `test_segmenter_generic_code_fences_and_viewer_js_final_pass` (malicious `data-pct` stripping, `/plan` vs `/usage` spacing, 4-backtick inner fence wrapping, `{text, pastes}` draft isolation + `500`/`202`, inline rename + pin/archive `PATCH`, logout cleanup) and added `test_acp_media_attachments_capabilities_dispatch_and_validation` (also fixing `_dump_obj` nested `agent_capabilities` extraction in `acp_bridge.py`).
- Updated `mcp-brain-viewer/README.md`, `mcp-brain-viewer/DECISIONS.md` (`ADR-007`), and `CHANGELOG.md`.

QA hotfix & test-suite bug report (2026-12-17):
- Implemented QA hotfix Steps 1–4 (`scripts/build_antigravity_plugin.py`, `mcp-brain-viewer/acp_bridge.py`, `mcp-brain-viewer/server.py`, `mcp-brain-viewer/static/safe-markdown.js`, `mcp-brain-viewer/static/index.html`, `mcp-brain-viewer/static/viewer.css`, `mcp-brain-viewer/static/viewer.js`), plus Manager requests:
  1. **Page Unresponsive fix:** replaced 60ms `setTimeout` re-parsing with adaptive `requestAnimationFrame` scheduling (`120–450ms`), plain `<pre class="streaming-plain">` rendering above `STREAM_PLAIN_THRESHOLD = 24576` during streaming (full Markdown/OpenUI/Mermaid rendered once on `done`), and `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping.
  2. **Default-collapsed fences:** removed `details.open = true` in `buildFenceBlock()` so all fenced blocks start collapsed in chat.
  3. **ACP Image & Audio support:** captured `prompt_capabilities` (`image`, `audio`) from `InitializeResponse` in `acp_bridge.py`, added `attachments` validation in `server.py` (`POST /api/sessions/{id}/prompt`), `acp.image_block`/`acp.audio_block` dispatch in `acp_bridge.py`, and `#btn-attach-media` / `#media-file-input` + clipboard file paste in `index.html`/`viewer.js`.
- **Test suite bugs found in `tests/test_brain_viewer.py` (halted per Manager order for Brain plan):**
  1. `test_store_and_patch_session_pin_archive_rename` (lines 1241–1246): nesting `with TestClient(app) as unauth:` inside `with TestClient(app) as client:` runs `app`'s lifespan teardown (`store.close()`) when `unauth` exits, causing `sqlite3.ProgrammingError: Cannot operate on a closed database.` on the subsequent `client.post(...)`. Fix: run the unauthenticated check on its own `TestClient` outside the outer `with` block (or before `client` closes).
  2. `test_sse_stream_replays_cached_commands_on_connect` (lines 1279–1294): `httpx.ASGITransport(app=app)` with `async with client.stream("GET", "/api/events?session_id=s-cmd")` hangs on stream exit after `break` because `sse_events` loops on `asyncio.wait_for(queue.get(), timeout=10.0)` and `ASGITransport` waits for the ASGI response task to terminate. Fix: test `/api/events` via `route.endpoint(Request(scope))` + `resp.body_iterator` + `await resp.body_iterator.aclose()` (matching the existing fast SSE test pattern at lines 740–750).

ACP slash commands, Grok ACP, inbox actions, universal fences & 8-harness uniformity pass (2026-12-17):
- Backend: captured `AvailableCommandsUpdate` in `mcp-brain-viewer/acp_bridge.py`, added `ACP_CHAT_OPENUI_PREFERENCE` + compact `ACP_CHAT_OPENUI_REMINDER` (bypassed on `/` slash commands), and added fail-closed `_grok_brain_env` + `grok` (`--no-subagents agent stdio`). Added `pinned`/`archived`/`touch_updated` in `mcp-brain-viewer/store.py` and `PATCH /api/sessions/{session_id}` + `commands` surfacing + slash-command auto-title guard in `mcp-brain-viewer/server.py`.
- Harnesses: updated `scripts/build_antigravity_plugin.py` so Cursor (`agents/cognitive-brain.md` with `readonly: true`), Codex, and Muse (`prompts/brain.md`, `prompts/system-prompt.manual.md`) ship zero-tool Brain artifacts (`243 generated files, 8 harnesses`).
- Frontend & Composer: added `data-pct` on `.openui-bar-fill` in `tools/prompt-composer/openui-preview.js`, fixed `toggleComposerTheme` in `tools/prompt-composer/index.html`, extracted generic fenced `code` blocks in `mcp-brain-viewer/static/segmenter.js`, added `#inbox-filters`, `#slash-menu`, `#btn-slash-cmds` in `index.html`/`viewer.css`, and implemented O(1) `streamingThoughtLen`, clipboard fallback, `BarChart` `data-pct` hydration, universal `<details class="fence-block" open>` + `Copy all fences`, slash-command popover, inbox pin/archive/rename/2-click delete, and `bv_draft:<id>` drafts in `viewer.js`.
- Manager host sync/restart commands (not run by Hands per workspace boundary):
  1. `mkdir -p ~/.grok/agents && cp harnesses/cognitive-lead-grok/agents/cognitive-brain.md ~/.grok/agents/cognitive-brain.md`
  2. `cp -r harnesses/cognitive-lead-opencode/brain-profile/. ~/.config/opencode-brain/`
  3. `cp harnesses/cognitive-lead-cursor/agents/cognitive-brain.md ~/.cursor/agents/cognitive-brain.md`
  4. `systemctl --user restart mcp-brain-viewer.service`

Hardening & async dispatch pass (2026-12-16):
- Hardened `mcp-brain-viewer/acp_bridge.py`: fail-closed zero-tool `_opencode_brain_env` and `_gemini_brain_env` (`-e none --acp`, `GEMINI_SYSTEM_MD`, `GEMINI_CLI_SYSTEM_SETTINGS_PATH`, `GEMINI_FORCE_FILE_STORAGE=true`), `_open_locks` single-spawn lock, `_is_alive` dead-process eviction/recovery, `session/load` replay chunk suppression, `early_config` capture, `get_in_flight_snapshot`, and resilient `cancel_turn`.
- Made `POST /api/sessions/{id}/prompt` asynchronous (`202 Accepted` + background task + `409` overlap guard + `turn_error` SSE event) in `mcp-brain-viewer/server.py`, added `_read_json_object` and `_validate_pastes`, and computed authoritative paste UTF-8 byte length in `mcp-brain-viewer/store.py`.
- Updated `mcp-brain-viewer/static/viewer.js` for SSE `done`/`turn_error` finalization, `202` sends, `hadDisconnect` reconnect reconciliation, `selectSeq` stale-fetch guards, 60ms throttled live streaming (deferring `mermaid.render` until `done`), and `<optgroup>` config pickers.
- Added 4-category test matrix in `tests/test_brain_viewer.py` (`152 passed, 1 warning`, exit 0) and synced `docs/antigravity.md`, `agents/DECISIONS.md`, `docs/DECISIONS.md`, `mcp-brain-viewer/README.md`, `mcp-brain-viewer/DECISIONS.md`, and `CHANGELOG.md`.

Large-paste chunking & login 401 fix pass (2026-12-16):
- Empirical live `agy acp` 160 KB probe confirmed Strategy A (3 `<= 64 KiB` `resource_block`s in 1 `session/prompt`) delivers 162,024 bytes with zero truncation (`WINNER=A`, echoed `'TAIL_SENTINEL_160KB_OK'`).
- Added `MAX_RESOURCE_CHUNK_BYTES = 64 * 1024` and `_chunk_utf8_text` in `mcp-brain-viewer/acp_bridge.py`, splitting `> 64 KiB` pastes into ordered `paste://<id>#part{i}of{n}` `resource_block`s while keeping `<= 64 KiB` pastes as a single `paste://<id>` block.
- Fixed login `401` regression (`parseJsonResponse(resp, { ignoreAuthRedirect: true })` + `.catch()`), `mountStreamingCard` duplicate `renderSegments`, and `sendMessage` active-session guards in `mcp-brain-viewer/static/viewer.js`.
- Added `test_large_paste_utf8_chunking_and_multi_resource_dispatch` and `ignoreAuthRedirect` assertion in `tests/test_brain_viewer.py` (`153 passed, 1 warning`, exit 0); removed duplicate superseded ADR-004 in `mcp-brain-viewer/DECISIONS.md` and updated `mcp-brain-viewer/README.md` and `CHANGELOG.md`.

Strategy C ingestion, SSE resilience & two-pane inbox UI pass (2026-12-16):
- Implemented `MAX_SINGLE_TURN_PASTE_BYTES = 128 * 1024`, `_build_paste_batches`, `suppress_turn` isolation, and live `status` progress events in `mcp-brain-viewer/acp_bridge.py`; verified live against `agy acp` with `308,024` bytes (`LIVE_REPLY: 'TAIL_SENTINEL_300KB_OK'`).
- Updated `mcp-brain-viewer/server.py` SSE stream with `retry: 2000` and `10.0s` ping heartbeat.
- Upgraded `mcp-brain-viewer/static/` (`index.html`, `viewer.css`, `viewer.js`) into a responsive two-pane chat inbox using `--gd-*` tokens, `AbortController` fetch timeouts, 3s reconnect polling, `online`/`visibilitychange` recovery, zero-lost-draft restore, and smart auto-scroll + `Jump to latest`.
- Added Strategy C, cancel-mid-ingestion, and fast `body_iterator` SSE `retry: 2000` tests in `tests/test_brain_viewer.py` (`156 passed, 1 warning`, exit 0) and synced `mcp-brain-viewer/README.md`, `mcp-brain-viewer/DECISIONS.md`, and `CHANGELOG.md`.

ACP telemetry, config persistence, Light/Dark theme, viewer.js hang fixes & stale-ref cleanup pass (2026-12-16):
- Added `selected_config_json` and `meta_json` columns with idempotent `_migrate_schema()` in `mcp-brain-viewer/store.py`.
- Added `ACP_CHAT_OPENUI_PREFERENCE` (first turn of live ACP session only, never touching `system-prompt.md`/`system-prompt.manual.md`/`*-brain` harnesses), per-session `selected_config` re-application on reopen, and real `agent_info`/`UsageUpdate`/`PromptResponse.usage`/`CurrentModeUpdate` telemetry (`meta`) in `mcp-brain-viewer/acp_bridge.py` and `mcp-brain-viewer/server.py`.
- Added WCAG AA Light/Dark theme tokens in `DESIGN.md`, `tools/prompt-composer/theme.css`, `tools/prompt-composer/index.html`, and `mcp-brain-viewer/static/` (`index.html`, `viewer.css`, `viewer.js`), plus `#acp-meta-bar` telemetry, mobile responsive rules, zero-DOM-work hidden thought buffering, and incremental `reconcileSessionState` polling (eliminating both browser hangs).
- Cleaned up all 7 stale `brain-viewer` / `render_output` references (`scripts/shell-aliases.sh`, `harnesses/cognitive-lead-grok/config.toml.template`, `.prettierignore`, `scripts/format-guard.sh`, `agents/README.md`, `scripts/README.md`, `scripts/DECISIONS.md`, `services/README.md`) and added 6 deterministic test suites in `tests/test_brain_viewer.py` (`250 passed, 1 warning`, exit 0).

Assumption A1: manual mode stays on. The headless `command agy` path is the Brain call. No `brain_turn`.

Assumption A2: Mermaid 12.4.1 from the official `dist/mermaid.min.js` build. Three global-object polyfills are rewritten to `globalThis`.

Brainstorm: not required. The change is a viewer renderer plus a header label. It does not change stored message shape or auth.

Autopilot locked for this task in manual mode.

The screenshot card painted OpenUI and left the mermaid fence as source because `viewer.js` sent every non-OpenUI segment through the Copy path. The project control was one pill named `default` in the action cluster, with no visible Projects label.

Mermaid 12.4.1 `dist/mermaid.min.js` is vendored at `mcp-brain-viewer/static/mermaid.min.js`. Three `Function("return this")()` polyfills were rewritten to `globalThis`. `script-src` stays `'self'` with no `unsafe-eval`. Inline styles are allowed so the SVG can paint. `mermaid.render` uses `securityLevel: "strict"` and `theme: "dark"`. A thrown or empty result falls back to escaped source plus Copy. Hands XML stays on that fallback.

The signed-in header now has a Projects row. `showViewer` reveals it. Each button reads `slug · count`. Logout hides the row.

Contract audit: `scripts/build_antigravity_plugin.py` `_brain_viewer_prompt_body` already appends `<brain_viewer_output_contract>` and the OpenUI skill body (`root = Stack`) onto every prompt-only Brain. `tests/test_brain_harness_agents.py` now asserts both markers. The executor headless section tells the Hands to call `command agy --agent cognitive-brain` with stream-json stdin and to require `render_output`. That sentence now says the viewer draws mermaid fences. Harnesses were regenerated from that source. `system-prompt.md`, `system-prompt.manual.md`, and `mcp-brain-bridge/` were not edited.

Node could not execute `mermaid.render` here. The bundle load stops at `window.addEventListener` because this host has no browser DOM. The browser path is the script tag plus `mermaid.render`.

Brainstorm: not required. The stored message shape and auth are unchanged.

Follow-up amendment: downloaded third-party JavaScript is removed. The audit found four files: `mcp-brain-viewer/static/mermaid.min.js`, both `bootstrap.bundle.min.js` copies, and `mcp-planner-server/static/vendor/jalaali.min.js`. Each page now loads the matching pinned jsDelivr URL with sha384 SRI. Bootstrap CSS stays in `vendor/`. OpenUI preview stays `openui-preview.js`. Assumption A3 records that scope. The installed planner copy under `~/.config/opencode/mcp-planner-server/static/` received the same `index.html`, and those two script files were removed there. Both services were restarted.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `9e524bf1445f9f9d1fce4689beac103406805df9`
<!-- END_GIT_DIFF -->

# Task 527: Fix relay double delivery and long turn keepalive

**File:** `tasks/qa/527-fix-relay-double-delivery-and-long-turn-keepalive.md`
**Source:** manager
**Type:** bug
**Status:** in-progress
**Submitted:** 2026-12-28T05:04:15Z
**Started:** 2026-12-28T04:54:27Z
**Estimate:** 1.0h

## Goal

Eliminate live Brain ACP Chat Relay hangs and double-delivery by making Bearer `POST /api/sessions/{sid}/relay/export` default to inbox-only (`deliver_tmux=False`), making `/relay/export` idempotent per `(session_id, message_id)` without double-counting `auto_hotfix_rounds`, adding a 15-second periodic `GET /turns/{turn_id}` poll during continuous SSE streaming in `mcp-brain-bridge/relay_v2.py`, and wrapping the FastMCP `brain_turn` tool in an async keepalive heartbeat while keeping synchronous `server.brain_turn` intact.

## Manager's Notes

Approved relay blueprint. Bearer export must not paste a second Hands pointer while `brain_turn` is still waiting. Cookie export stays on tmux delivery. Repeat export of the same assistant message reuses the existing handoff. Long relay turns need a stream poll and an MCP keepalive so a silent wait cannot outlive the client idle window.

## Local TODOs

- [x] File and claim completed; inspect export, handoff store, relay wait, and FastMCP Context semantics
- [x] Add six RED-first regression tests and confirm they fail for the missing behavior
- [x] Make Bearer export inbox-only and idempotent per session and message
- [x] Add the 15-second streaming turn poll and async `brain_turn` keepalive
- [x] Run the targeted 85-test suite and sync living docs

## Acceptance Criteria

- [x] Bearer `POST /api/sessions/{sid}/relay/export` defaults `deliver_tmux=False`, writes the `0600` inbox handoff file, returns `delivery_mode="inbox"`, `tmux_delivered=False`, and performs zero tmux subprocess calls; non-boolean `deliver_tmux` returns HTTP `400`.
- [x] Cookie (browser UI) `POST /api/sessions/{sid}/relay/export` defaults `deliver_tmux=True` and delivers to tmux as before.
- [x] Repeat `POST /api/sessions/{sid}/relay/export` on the same `(session_id, message_id)` with an existing inbox file on disk reuses the existing `handoff_id` (`reused=True`), creates zero duplicate `hoff_*.xml` files, and does not double-increment `auto_hotfix_rounds`.
- [x] `RelayV2Client.export_handoff` sends `deliver_tmux=False`, and `RelayV2Client.wait_for_turn` re-polls `GET /turns/{turn_id}` every `SSE_STREAM_POLL_INTERVAL_S` (`15.0s`) even during continuous `chunk`/`thought` SSE frames without `ping` and invokes optional `on_progress`.
- [x] FastMCP exposes async `brain_turn` (with `ctx` hidden from client `inputSchema`) running `asyncio.to_thread` plus a 15-second fail-soft keepalive heartbeat that cleans up unconditionally in `finally:`, while synchronous `server.brain_turn` retains its exact signature and behavior.
- [x] All 6 new RED-first regression tests and the full targeted 85-test suite pass with exit code `0`, `py_compile` exits `0`, and living docs (`brain-viewer/{README,DECISIONS}.md`, `mcp-brain-bridge/{README,DECISIONS}.md`, `CHANGELOG.md`) are updated.

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_relay_v2.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_viewer.py
- **Expected result:** RED first on the six new tests, then GREEN with 85 passed and exit code 0
- **Actual result:** RED filter exited 1 with 6 failed and 28 deselected. Raw `--tb=short` rerun confirmed Bearer default `assert 'tmux' == 'inbox'`, cookie default `KeyError: 'reused'`, reuse minted a second handoff id, both wait tests raised `TypeError` for missing `on_progress`, and the registered tool `is_async` was False. After implementation, the first GREEN run exited 1 because the auto-loop test re-exported one hotfix message and expected a fourth `409`; that test now appends distinct hotfix messages. Final GREEN after living-doc updates: `85 passed, 1 warning in 26.08s`.
- **Exit code:** RED `1`; `py_compile` `0`; final GREEN `0`
- **QA Round 1 hotfix RED:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_relay_v2.py -k "sends_deliver_tmux_false or async_keepalive_preserves_sync"` exited `1`. Raw rerun failed `assert tool.description == bridge.brain_turn.__doc__` because the MCP tool advertised the wrapper docstring. The progress test passed once the wait invoked the fail-soft callback.
- **QA Round 1 hotfix compile:** `python3 -m py_compile mcp-brain-bridge/server.py tests/test_brain_relay_v2.py` exited `0`
- **QA Round 1 hotfix GREEN:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_relay_v2.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_viewer.py` exited `0` with `85 passed, 1 warning in 21.00s`
- **RED command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer_relay_delivery.py tests/test_brain_relay_v2.py -k "bearer_defaults_inbox_only or cookie_defaults_to_tmux or reuses_existing_handoff or repolls_during_continuous_chunk or sends_deliver_tmux_false or async_keepalive_preserves_sync"`
- **Compile command:** `python3 -m py_compile brain-viewer/store.py brain-viewer/server.py mcp-brain-bridge/relay_v2.py mcp-brain-bridge/server.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_relay_v2.py` exited `0`
- **Stack-skill skip:** repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `brain-viewer/pyproject.toml, mcp-brain-bridge/pyproject.toml`; matched stack skills list empty; reason phrase `Starlette and FastMCP Python services have no exact stack skill (neither python-fastapi nor flask-python applies)`. Gate used was the targeted `rtk test` suite plus `lint_task_file`.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** A Bearer inbox-only default could hide a delivery failure, or a reused handoff could skip a needed tmux paste when the caller explicitly asks for delivery.
- **Rollback plan:** Revert `brain-viewer/server.py`, `brain-viewer/store.py`, `mcp-brain-bridge/relay_v2.py`, `mcp-brain-bridge/server.py`, the new tests, and the living-doc updates. No database schema migration is required.

---

## Execution Log & Reasoning

- Step 1 already completed before this continuation: both backlog files were filed and linted on 2026-12-27. `schedule_tasks` left the recorded estimates unchanged. On 2026-12-28 quota was `0/10`, and `claim_next` moved this task to `tasks/in-progress/`. The File header still pointed at backlog, so only that header was corrected. The follow-up dedup task stayed in `tasks/backlog/` and was not claimed.
- Step 2 confirmed live contracts before the remaining edits. `get_turn` returns `(data, err)` and the terminal status lives at `data["turn"]["status"]`. Live terminal values are `done`, `cancelled`, and `error`. `InboxFileDelivery.deliver` replaces an existing inbox file. `SafeTmuxPointerDelivery` skips tmux when `hands_target.driver` is not `tmux`. Synchronous `brain_turn` returns `dict[str, Any]`.
- FastMCP inspection on 2026-12-28 exited 0. `Context.report_progress(progress, total=None, message=None)` returns immediately when `progressToken` is absent. `Context.info(message, **extra)` calls `log("info", message, **extra)`, and `log` emits `send_log_message`. The keepalive helper therefore uses `ctx.info` when no progress token is present.
- Assumption A1: the approved wait case that says `completed` means the live terminal status `done`.
- Assumption A2: XML samples that return `str` or read a flat `status` field were adapted to the live dict return and `get_turn` tuple.
- Assumption A3: idempotent reuse means repeating one hotfix message no longer increments `auto_hotfix_rounds`. The existing auto-loop test now appends a distinct hotfix message for each counted export and still asserts the fourth fresh export returns `409`.
- `brain-viewer/store.py` added `find_relay_handoff_for_message`, using the same lock and `dict(row)` conversion as `get_relay_handoff`.
- `brain-viewer/server.py` `export_relay` validates optional boolean `deliver_tmux`, defaults Bearer callers to inbox-only, runs provenance before reuse, and reuses the newest non-failed handoff when its inbox file still exists. Fresh responses include `reused: false`. Inbox-only fresh delivery passes `hands_target={"driver":"inbox"}`.
- `mcp-brain-bridge/relay_v2.py` added `SSE_STREAM_POLL_INTERVAL_S = 15.0`, posts `deliver_tmux=False`, re-polls during continuous non-terminal SSE frames, and treats `on_progress` as fail-soft. `run_relay_turn` forwards that callback into `wait_for_turn`.
- `mcp-brain-bridge/server.py` keeps undecorated synchronous `brain_turn`, moves the body to `_brain_turn_impl`, and registers async `_brain_turn_mcp` as tool `brain_turn`. The wrapper runs the turn in `asyncio.to_thread`, emits a 15-second keepalive, and cancels that task in `finally`. `ctx` is keyword-only and absent from the tool schema.
- Living docs: `brain-viewer` ADR-027 and `mcp-brain-bridge` ADR-024. CHANGELOG Unreleased `### Fixed` received one Parse-Then-Append entry. `.opencode/cognitive-mode.json` was left unstaged.
- QA Round 1 Hotfix: V1 was a dead-code oracle. The export/progress test now keeps the first turn poll `running`, yields one `ping`, and asserts the failing `on_progress` callback ran at least once. V2 restored the public `brain_turn` docstring on the FastMCP tool via `description=brain_turn.__doc__`. V3 changed the keepalive fallback guard from `hasattr(ctx, "log")` to `hasattr(ctx, "info")`, and the keepalive test now covers `meta=None` info calls, a present `progressToken` progress calls, and an info-only context with no `log` method. No living-doc change was required because these fixes restore the already documented contracts.
- QA Round 2: `brain_turn` recovered from `tasks/.sessions/3e3b5aaa-8c66-47f2-ae79-94bdba4b5bc0_2baf907e/brain_outputs/turn_324b39c213bf_1f31509bbb6a45ada575151176457310.json` returned `VERDICT: QA_PASSED`. Round 1 findings V1, V2, and V3 were verified closed. Ack of `hoff_042c07a717b3` was `ack_ok` with diff hash `b068de48520654c23e47cbde39fae528`. Relay protocol chains Code Reviewer next.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 0a227b2..4b79e3c 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,7 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- Fixed relay double-delivery and long-turn hangs (Task 527): Bearer `POST /api/sessions/{sid}/relay/export` now defaults to inbox-only and reuses an existing `(session_id, message_id)` handoff without double-counting `auto_hotfix_rounds`, `relay_v2` re-polls a live turn every 15s during continuous SSE chunks and posts `deliver_tmux=false`, and the async MCP `brain_turn` wrapper emits a 15-second keepalive while synchronous `server.brain_turn` stays unchanged.
 - Fixed `mcp-planner-server` `claim_next` to atomically sync `**File:**` to `tasks/in-progress/<name>.md` and `**Status:**` (`open`/`backlog`) to `in-progress` alongside write-once `**Started:**` stamping, preserving planner metadata and rolling back the lane move on write failure.
 - Hardened `mcp-context-server` `qa_transition` to pre-validate `modified_files` (preserving tracked deletions, refusing untracked `.gitignore` paths, and accepting already-staged deletions without a second `git add`) and strip/remap the active pre-move task path before any `git mv`, preventing partial-move staging failures.

diff --git a/brain-viewer/DECISIONS.md b/brain-viewer/DECISIONS.md
index af64861..587f452 100644
--- a/brain-viewer/DECISIONS.md
+++ b/brain-viewer/DECISIONS.md
@@ -1,5 +1,14 @@
 # Decisions: mcp-brain-viewer

+## [2026-12-28] ADR-027: Bearer inbox-only relay export and idempotent handoff reuse
+
+- **Context:** Bearer `/relay/export` always delivered through the session Hands target, so a waiting `brain_turn` could paste a second Hands pointer. A retry of the same assistant message also minted a new `hoff_*.xml` and incremented `auto_hotfix_rounds` again.
+- **Decision:** Optional boolean `deliver_tmux` defaults to `False` for Bearer callers and `True` otherwise. A non-boolean value returns HTTP `400`. After provenance succeeds, export reuses the newest non-failed handoff for that `(session_id, message_id)` when its inbox file still exists, returns `reused: true`, and skips a second hotfix-round increment. Inbox-only reuse returns `delivery_mode="inbox"`. An explicit `deliver_tmux=true` re-delivers the same handoff id.
+- **Consequences:** The relay client can export without a second tmux paste. Auto-loop tests must use distinct hotfix messages, because repeating one message no longer burns the round cap. Cookie UI export still defaults to tmux delivery.
+- **Rollback:** Remove `find_relay_handoff_for_message` and restore the previous always-deliver export path.
+
+<!-- provenance: tasks/in-progress/527-fix-relay-double-delivery-and-long-turn-keepalive.md -->
+
 ## [2026-12-27] ADR-026: Split blocked closure XML from the authorized closure boundary

 - **Context:** `verify_export_provenance` treated every preceding `HANDS_CLOSURE` as a task boundary. A premature closure export that returned `409` then hid the active `PO_REVIEW_PENDING`, so a later Manager `Approved for closure` could not unlock the legitimate closure XML.
diff --git a/brain-viewer/README.md b/brain-viewer/README.md
index 109d50d..5f81533 100644
--- a/brain-viewer/README.md
+++ b/brain-viewer/README.md
@@ -4,10 +4,10 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero

 ## Files

-- `server.py` — Authenticated Starlette HTTP + SSE server on `127.0.0.1:8110`: PBKDF2 login against `planner-users.json`, WAL-safe `_default_db_path()` (`BRAIN_VIEWER_DB_PATH` -> `~/.local/state/brain-viewer/acp-chat.sqlite` -> legacy `~/.local/state/mcp-brain-viewer/acp-chat.sqlite` fallback), `/api/harnesses`, `/api/sessions` CRUD + `PATCH /api/sessions/{id}` (rename/pin/archive plus `project_root` / `project_slug` / `relay_mode` / `hands_target` / `force_rebind` binding) + `GET /api/sessions/{id}` (default `20` latest messages with `has_more`/`oldest_seq`/`total_messages` + optional `limit`/`before_seq`/`after_seq`) + `GET /api/sessions/{id}/messages` cursor pagination + `commands` surfacing, async `202 Accepted` `/api/sessions/{id}/prompt` (returns `turn_id`, persists `sender`/`gate_state`/`xml_count`, with `409` overlap guard, strict `_validate_attachments` using `normalize_media_mime` for codec-parameterized audio MIME types + base64 + server-byte validation + `transcode` bool flag, capability fast-fail before transcoding/persistence, pre-persist FFmpeg audio normalization via `audio.py`, slash-command auto-title guard, and `in_flight`/`pending` snapshot including `status`), `/api/sessions/{id}/config`, `/api/sessions/{id}/cancel`, and `/api/events` SSE (`retry: 2000`, `10s` ping heartbeat, immediate `commands` replay, 50ms `chunk`/`thought` burst coalescing up to `4096` chars with strict non-chunk ordering, per-frame `_require_auth` check (cookie or loopback Bearer with `read` scope), `status`, `commands`, `chunk`, `thought`, `config`, `done`, `turn_error`, `relay_gate`, `relay_state`, `relay_handoff`, `relay_handoff_acked`). `GET /api/sessions/{id}` and `GET /api/sessions/{id}/relay` return `active_handoff`, the newest unacked `delivered` or `exported` handoff, or `null` after ack. Open SSE streams race the hub queue against `shutdown_event` and exit as soon as lifespan sets that event, then Uvicorn stops with `timeout_graceful_shutdown=5`. API v2 adds cookie-only `/api/tokens` (`GET`/`POST`/`DELETE`, `X-Requested-With: brain-viewer`), `GET /api/projects`, `GET /api/projects/resolve`, `GET /api/sessions/{id}/turns/{turn_id}`, `GET /api/sessions/{id}/messages/{message_id}`, `GET /api/sessions/{id}/relay`, `POST /api/sessions/{id}/relay/export`, `POST /api/sessions/{id}/relay/ack`, `POST /api/sessions/{id}/relay/pause`, and `POST /api/sessions/{id}/relay/resume`. Pause blocks Bearer export with `409` and suppresses Manager-turn auto-delivery. Auto mode caps hotfix exports at 3 rounds. Three identical trailing `diff_hash` values on ack trip a spin pause. Approved Manager turns in `assisted` or `auto` auto-deliver eligible Hands XML. Opt-in Telegram gate pings use `BRAIN_VIEWER_TELEGRAM_BOT_TOKEN`, `BRAIN_VIEWER_TELEGRAM_CHAT_ID`, and optional `BRAIN_VIEWER_TELEGRAM_THREAD_ID`. Cookie-authenticated `POST`/`PATCH`/`DELETE` routes enforce same-origin CSRF (`Origin`/`Sec-Fetch-Site`); token and relay mutations also require `X-Requested-With: brain-viewer`. Bearer tokens are loopback-direct only and reject forwarded proxy headers with `403`. CLI `--create-token <label>` mints a `bv_tok_` token (`--token-scopes`, `--token-user`, `--out-file`) and exits without starting Uvicorn. Pure-ASGI security headers (`script-src 'self' https://cdn.jsdelivr.net`, `style-src 'self' 'unsafe-inline' https://fonts.googleapis.com`, `font-src 'self' data: https://fonts.gstatic.com`, `media-src 'self' blob:`, `worker-src 'self'`, HSTS on effective HTTPS); zero-cache `GET /sw.js` with `Service-Worker-Allowed: /`; `Cache-Control: no-store` on HTML/static assets; loopback bind guard in `main()`.
+- `server.py` — Authenticated Starlette HTTP + SSE server on `127.0.0.1:8110`: PBKDF2 login against `planner-users.json`, WAL-safe `_default_db_path()` (`BRAIN_VIEWER_DB_PATH` -> `~/.local/state/brain-viewer/acp-chat.sqlite` -> legacy `~/.local/state/mcp-brain-viewer/acp-chat.sqlite` fallback), `/api/harnesses`, `/api/sessions` CRUD + `PATCH /api/sessions/{id}` (rename/pin/archive plus `project_root` / `project_slug` / `relay_mode` / `hands_target` / `force_rebind` binding) + `GET /api/sessions/{id}` (default `20` latest messages with `has_more`/`oldest_seq`/`total_messages` + optional `limit`/`before_seq`/`after_seq`) + `GET /api/sessions/{id}/messages` cursor pagination + `commands` surfacing, async `202 Accepted` `/api/sessions/{id}/prompt` (returns `turn_id`, persists `sender`/`gate_state`/`xml_count`, with `409` overlap guard, strict `_validate_attachments` using `normalize_media_mime` for codec-parameterized audio MIME types + base64 + server-byte validation + `transcode` bool flag, capability fast-fail before transcoding/persistence, pre-persist FFmpeg audio normalization via `audio.py`, slash-command auto-title guard, and `in_flight`/`pending` snapshot including `status`), `/api/sessions/{id}/config`, `/api/sessions/{id}/cancel`, and `/api/events` SSE (`retry: 2000`, `10s` ping heartbeat, immediate `commands` replay, 50ms `chunk`/`thought` burst coalescing up to `4096` chars with strict non-chunk ordering, per-frame `_require_auth` check (cookie or loopback Bearer with `read` scope), `status`, `commands`, `chunk`, `thought`, `config`, `done`, `turn_error`, `relay_gate`, `relay_state`, `relay_handoff`, `relay_handoff_acked`). `GET /api/sessions/{id}` and `GET /api/sessions/{id}/relay` return `active_handoff`, the newest unacked `delivered` or `exported` handoff, or `null` after ack. Open SSE streams race the hub queue against `shutdown_event` and exit as soon as lifespan sets that event, then Uvicorn stops with `timeout_graceful_shutdown=5`. API v2 adds cookie-only `/api/tokens` (`GET`/`POST`/`DELETE`, `X-Requested-With: brain-viewer`), `GET /api/projects`, `GET /api/projects/resolve`, `GET /api/sessions/{id}/turns/{turn_id}`, `GET /api/sessions/{id}/messages/{message_id}`, `GET /api/sessions/{id}/relay`, `POST /api/sessions/{id}/relay/export`, `POST /api/sessions/{id}/relay/ack`, `POST /api/sessions/{id}/relay/pause`, and `POST /api/sessions/{id}/relay/resume`. `POST /api/sessions/{id}/relay/export` accepts optional boolean `deliver_tmux`: Bearer callers default to `False` (inbox-only, zero tmux calls), cookie callers default to `True` and keep tmux delivery, and a non-boolean value returns HTTP `400`. A repeat export of the same `(session_id, message_id)` reuses the existing handoff when its inbox file is still present (`reused: true`) and does not mint a second `hoff_*.xml` or increment `auto_hotfix_rounds` again. Pause blocks Bearer export with `409` and suppresses Manager-turn auto-delivery. Auto mode caps hotfix exports at 3 rounds. Three identical trailing `diff_hash` values on ack trip a spin pause. Approved Manager turns in `assisted` or `auto` auto-deliver eligible Hands XML. Opt-in Telegram gate pings use `BRAIN_VIEWER_TELEGRAM_BOT_TOKEN`, `BRAIN_VIEWER_TELEGRAM_CHAT_ID`, and optional `BRAIN_VIEWER_TELEGRAM_THREAD_ID`. Cookie-authenticated `POST`/`PATCH`/`DELETE` routes enforce same-origin CSRF (`Origin`/`Sec-Fetch-Site`); token and relay mutations also require `X-Requested-With: brain-viewer`. Bearer tokens are loopback-direct only and reject forwarded proxy headers with `403`. CLI `--create-token <label>` mints a `bv_tok_` token (`--token-scopes`, `--token-user`, `--out-file`) and exits without starting Uvicorn. Pure-ASGI security headers (`script-src 'self' https://cdn.jsdelivr.net`, `style-src 'self' 'unsafe-inline' https://fonts.googleapis.com`, `font-src 'self' data: https://fonts.gstatic.com`, `media-src 'self' blob:`, `worker-src 'self'`, HSTS on effective HTTPS); zero-cache `GET /sw.js` with `Service-Worker-Allowed: /`; `Cache-Control: no-store` on HTML/static assets; loopback bind guard in `main()`.
 - `audio.py` — Bounded async FFmpeg audio normalization (`AudioTranscoder`, `AudioTranscodeError`, `normalize_media_mime`, `detect_audio_demuxer`, `resolve_ffmpeg_bin`): converts browser `MediaRecorder` captures (`audio/webm;codecs=opus`, `audio/ogg;codecs=opus`, `audio/mp4`) and non-canonical audio containers into canonical `audio/wav` (24 kHz mono PCM16, or `BRAIN_VIEWER_AUDIO_FORMAT=mp3` for 192 kbps MP3) with fixed argv (no `shell=True`), `-protocol_whitelist file` + magic-byte demuxer allowlisting before `-i`, `-map 0:a:0 -vn -sn -dn -t 200` anti-bomb cap, `15s` timeout + SIGKILL, bounded `asyncio.Semaphore(2)`, `10 MiB` / `10.5 MB` size bounds, private `TemporaryDirectory` cleanup, and canonical pass-through when `transcode=False`.
 - `acp_bridge.py` — Official `agent-client-protocol` stdio client (`AcpBridgeManager`, `BrainAcpClient`) that fails closed when `opencode`, `gemini`, or `grok` zero-tool profiles are missing, uses `session_cwd_builder` so the Grok session cwd is `brain-profile` and sets `GROK_CURSOR_MCPS_ENABLED`, `GROK_CURSOR_RULES_ENABLED`, `GROK_CURSOR_SKILLS_ENABLED`, and `GROK_CURSOR_AGENTS_ENABLED` to `0`, denies all tool/permission/file/terminal requests, passes `mcp_servers=[]`, re-applies per-session `selected_config` (`model`, `thought_level`, etc.) on reopen, injects `ACP_CHAT_OPENUI_PREFERENCE` on the first non-slash turn and compact `ACP_CHAT_OPENUI_REMINDER` on follow-ups (bypassed on `/` slash commands), prepends `ACP_CHAT_RELAY_AUTO_DIRECTIVE` for `assisted` and `auto` non-slash prompts (Option O1 runtime injection; omitted for `manual`, slash commands, and text that already contains the directive), captures `AvailableCommandsUpdate` slash commands, `prompt_capabilities` (`image`, `audio`, including non-Pydantic fallback), and real `agent_info` / `UsageUpdate` / `PromptResponse.usage` / `CurrentModeUpdate` telemetry (`meta`), dispatches `acp.image_block`/`acp.audio_block` when advertised, recovers dead subprocesses, suppresses `session/load` replay and Strategy C preparatory ACK chunks (`suppress_turn`), forwards `AgentMessageChunk`, `AgentThoughtChunk`, `ConfigOptionUpdate`, `commands`, `meta`, and `status` progress events, attaches `>= 4 KB` pastes as ACP `resource` blocks, splits `> 64 KiB` pastes via `_chunk_utf8_text`, and packs `> 128 KiB` payloads across preparatory Strategy C turns (`MAX_SINGLE_TURN_PASTE_BYTES`).
-- `store.py` — SQLite WAL store for `chat_sessions` (including `selected_config_json`, `meta_json`, `pinned`, `archived`, schema-v2 `project_root` / `project_slug` / `relay_mode` / `hands_target_json`, schema-v3 `relay_paused` / `relay_pause_reason` / `auto_hotfix_rounds` / `last_diff_hashes_json`, and 1-to-1 active `project_root` via `idx_chat_sessions_active_project_root`, with idempotent `_migrate_schema()`), `chat_messages` (with paste chip metadata, `sender` / `gate_state` / `xml_count`, and `list_messages_page` cursor pagination over `idx_chat_messages_session_seq`), auth `sessions` (with read-only `get_session` opening a write transaction only when evicting an expired row), `api_tokens` (hashed Bearer tokens, scopes, throttled `last_used_at`, revoke), `relay_turns`, and `relay_handoffs` (`get_active_relay_handoff` returns the newest unacked delivered or exported row). Binding a second active session to the same `project_root` raises `ProjectBindingConflictError` unless `force_rebind=True`.
+- `store.py` — SQLite WAL store for `chat_sessions` (including `selected_config_json`, `meta_json`, `pinned`, `archived`, schema-v2 `project_root` / `project_slug` / `relay_mode` / `hands_target_json`, schema-v3 `relay_paused` / `relay_pause_reason` / `auto_hotfix_rounds` / `last_diff_hashes_json`, and 1-to-1 active `project_root` via `idx_chat_sessions_active_project_root`, with idempotent `_migrate_schema()`), `chat_messages` (with paste chip metadata, `sender` / `gate_state` / `xml_count`, and `list_messages_page` cursor pagination over `idx_chat_messages_session_seq`), auth `sessions` (with read-only `get_session` opening a write transaction only when evicting an expired row), `api_tokens` (hashed Bearer tokens, scopes, throttled `last_used_at`, revoke), `relay_turns`, and `relay_handoffs` (`get_active_relay_handoff` returns the newest unacked delivered or exported row; `find_relay_handoff_for_message` returns the newest non-failed handoff for one session message). Binding a second active session to the same `project_root` raises `ProjectBindingConflictError` unless `force_rebind=True`.
 - `hub.py` — In-memory async pub/sub fan-out to connected SSE clients scoped by `session_id`.
 - `auth.py` — PBKDF2-HMAC-SHA256 (`600_000` iterations) login aligned with `mcp-planner-server/manage_users.py`, `UserStore` with `(st_mtime_ns, st_ctime_ns, st_size, st_ino)` stat-keyed caching + `threading.Lock` for immediate revocation without re-parsing JSON on every SSE frame, a sliding login rate limiter, loopback Bearer helpers (`TOKEN_PREFIX` `bv_tok_`, `mint_api_token`, `extract_bearer_token`, `is_loopback_direct_request`), and same-origin CSRF helper `check_same_origin_request`.
 - `gate_classifier.py` — Pure stdlib CommonMark-aware Hands XML extractor (`hands_discovery_task`, `hands_implementation_task`, `hands_combined_task`), exact English approval-literal guards (`approved` for plans; `Approved for closure` / `Close task` for closure), and deterministic assistant-message gate classification. Closure classification is fail-closed and clause-aware via `_is_closure_task_xml`: a negated closure-tool mention or a `fail closed` scan of `tasks/completed/` stays implementation XML, while any affirmative closure-tool call, or a non-negated completed path plus an explicit closed-status directive, stays closure.
diff --git a/brain-viewer/server.py b/brain-viewer/server.py
index 4786fc6..6a65e75 100644
--- a/brain-viewer/server.py
+++ b/brain-viewer/server.py
@@ -1757,6 +1757,22 @@ def create_app(
         body = await _read_json_object(request, allow_empty=True)
         if body is None:
             return JSONResponse({"error": "invalid json"}, status_code=400)
+        raw_deliver_tmux = body.get("deliver_tmux")
+        if raw_deliver_tmux is None:
+            # Bearer callers already receive the handoff in the HTTP response.
+            # Default those exports to inbox-only so brain_turn does not paste
+            # a second Hands pointer while it is still waiting.
+            principal_kind = (
+                principal.get("kind", "") if isinstance(principal, dict) else ""
+            )
+            deliver_tmux = principal_kind != "bearer"
+        elif isinstance(raw_deliver_tmux, bool):
+            deliver_tmux = raw_deliver_tmux
+        else:
+            return JSONResponse(
+                {"error": "deliver_tmux must be a boolean"},
+                status_code=400,
+            )
         messages = store.list_messages(sid)
         message_id = str(body.get("message_id") or "").strip()
         target = None
@@ -1780,6 +1796,74 @@ def create_app(
         if not ok:
             return JSONResponse({"error": reason}, status_code=409)
         xml_text = "\n\n".join(block["xml"] for block in classification["xml_blocks"])
+        # Provenance stays ahead of reuse so a blocked message cannot be replayed
+        # just because an earlier handoff row still exists.
+        existing = store.find_relay_handoff_for_message(sid, str(target["message_id"]))
+        existing_inbox_path: Path | None = None
+        if existing and existing.get("inbox_path"):
+            try:
+                candidate = Path(str(existing["inbox_path"])).resolve()
+                inbox_root = (
+                    Path(str(sess["project_root"])).resolve() / "tasks" / ".relay" / "inbox"
+                ).resolve()
+                candidate.relative_to(inbox_root)
+                if candidate.is_file():
+                    existing_inbox_path = candidate
+            except (OSError, ValueError):
+                existing_inbox_path = None
+        if existing is not None and existing_inbox_path is not None:
+            project_root = Path(str(sess["project_root"])).resolve()
+            inbox_relpath = existing_inbox_path.relative_to(project_root).as_posix()
+            trigger_text = f"Execute relay handoff {inbox_relpath}"
+            if not deliver_tmux:
+                return JSONResponse(
+                    {
+                        "ok": True,
+                        "handoff": existing,
+                        "inbox_relpath": inbox_relpath,
+                        "trigger_text": trigger_text,
+                        "delivery_mode": "inbox",
+                        "tmux_delivered": False,
+                        "tmux_target": "",
+                        "tmux_warning": "",
+                        "spawned": False,
+                        "reused": True,
+                    }
+                )
+            # Re-deliver the same handoff id. InboxFileDelivery replaces the
+            # existing 0600 file and does not mint a second hoff_*.xml.
+            try:
+                delivered = await asyncio.to_thread(
+                    delivery.deliver,
+                    project_root=project_root,
+                    handoff_id=str(existing["handoff_id"]),
+                    xml_text=xml_text,
+                    metadata={
+                        "session_id": sid,
+                        "message_id": target["message_id"],
+                        "kind": classification.get("kind"),
+                        "hands_target": sess.get("hands_target") or {},
+                        "project_slug": sess.get("project_slug") or "",
+                    },
+                )
+            except PermissionError as exc:
+                return JSONResponse({"error": str(exc)}, status_code=403)
+            except ValueError as exc:
+                return JSONResponse({"error": str(exc)}, status_code=400)
+            return JSONResponse(
+                {
+                    "ok": True,
+                    "handoff": existing,
+                    "inbox_relpath": delivered.get("inbox_relpath") or inbox_relpath,
+                    "trigger_text": delivered.get("trigger_text") or trigger_text,
+                    "delivery_mode": delivered.get("delivery_mode") or "inbox",
+                    "tmux_delivered": bool(delivered.get("tmux_delivered")),
+                    "tmux_target": delivered.get("tmux_target") or "",
+                    "tmux_warning": delivered.get("tmux_warning") or "",
+                    "spawned": bool(delivered.get("spawned")),
+                    "reused": True,
+                }
+            )
         if classification.get("kind") == "HANDS_HOTFIX" and sess.get("relay_mode") == "auto":
             fingerprint = hashlib.sha256(xml_text.encode("utf-8")).hexdigest()[:16]
             loop_res = store.record_hotfix_round(sid, fingerprint)
@@ -1807,6 +1891,11 @@ def create_app(
                     status_code=409,
                 )
         handoff_id = f"hoff_{uuid.uuid4().hex[:12]}"
+        # Inbox-only exports override the session Hands target so SafeTmuxPointerDelivery
+        # writes the 0600 file and skips tmux. Injected test ports still see the call.
+        delivery_target = (
+            {"driver": "inbox"} if not deliver_tmux else (sess.get("hands_target") or {})
+        )
         try:
             delivered = await asyncio.to_thread(
                 delivery.deliver,
@@ -1817,7 +1906,7 @@ def create_app(
                     "session_id": sid,
                     "message_id": target["message_id"],
                     "kind": classification.get("kind"),
-                    "hands_target": sess.get("hands_target") or {},
+                    "hands_target": delivery_target,
                     "project_slug": sess.get("project_slug") or "",
                 },
             )
@@ -1847,6 +1936,7 @@ def create_app(
                 "tmux_target": delivered.get("tmux_target") or "",
                 "tmux_warning": delivered.get("tmux_warning") or "",
                 "spawned": bool(delivered.get("spawned")),
+                "reused": False,
             }
         )

diff --git a/brain-viewer/store.py b/brain-viewer/store.py
index 9de74a5..bdc8ab6 100644
--- a/brain-viewer/store.py
+++ b/brain-viewer/store.py
@@ -1228,6 +1228,30 @@ class ViewerStore:
             ).fetchone()
         return dict(row) if row else None

+    def find_relay_handoff_for_message(
+        self, session_id: str, message_id: str
+    ) -> dict[str, Any] | None:
+        """Return the newest non-failed relay handoff for one session message.
+
+        ``POST /api/sessions/{sid}/relay/export`` uses this lookup so a retry of
+        the same ``(session_id, message_id)`` reuses the existing ``hoff_*.xml``
+        instead of minting a second handoff or incrementing ``auto_hotfix_rounds``
+        again. Rows with ``status = 'failed'`` are ignored so a failed write does
+        not block a clean retry. Returns ``None`` when no matching row exists.
+        """
+        with self._lock:
+            row = self._conn.execute(
+                """
+                SELECT * FROM relay_handoffs
+                WHERE session_id = ? AND message_id = ? AND status != 'failed'
+                ORDER BY created_at DESC, rowid DESC
+                LIMIT 1
+                """,
+                (session_id, message_id),
+            ).fetchone()
+        # Same dict(row) conversion as get_relay_handoff; no separate row helper exists.
+        return dict(row) if row is not None else None
+
     def ack_relay_handoff(
         self, handoff_id: str, *, status: str, error: str = ""
     ) -> dict[str, Any] | None:
diff --git a/mcp-brain-bridge/DECISIONS.md b/mcp-brain-bridge/DECISIONS.md
index d4b8c9c..421a485 100644
--- a/mcp-brain-bridge/DECISIONS.md
+++ b/mcp-brain-bridge/DECISIONS.md
@@ -1,5 +1,14 @@
 # Architectural Decisions: mcp-brain-bridge

+## [2026-12-28] ADR-024: Streaming turn poll and async brain_turn keepalive
+
+- **Context:** A continuous SSE chunk stream could finish a Brain turn without a `ping` or `done` frame, so `wait_for_turn` kept reading until the idle window expired. A long synchronous MCP `brain_turn` could also sit silent past the client idle timeout. Bearer export that also pasted a tmux pointer doubled Hands delivery while the caller was still waiting.
+- **Decision:** Re-poll `GET /turns/{turn_id}` every `SSE_STREAM_POLL_INTERVAL_S` (`15.0`) during non-terminal SSE frames, and post `deliver_tmux=False` from `RelayV2Client.export_handoff`. Keep synchronous `server.brain_turn` unchanged. Register an async FastMCP `brain_turn` wrapper that runs the turn in `asyncio.to_thread` and emits a 15-second fail-soft keepalive, cancelling that task in `finally`.
+- **Consequences:** A finished turn is observed during a chunk-only stream. MCP clients receive progress or log keepalives without a second tool. Sync unit tests still call `server.brain_turn` directly.
+- **Rollback:** Restore the previous wait loop, export payload, and decorated synchronous `brain_turn`.
+
+<!-- provenance: tasks/in-progress/527-fix-relay-double-delivery-and-long-turn-keepalive.md -->
+
 ## [2026-12-27] ADR-023: Retire legacy LiteLLM automatic Brain transport and lock bridge to manual | relay

 - **Context:** The surviving runtime is Brain ACP Chat Relay. Keeping the automatic provider transport, JEV routing, JSONL transcripts, and LiteLLM dependency left a second `brain_turn` path after relay cutover.
diff --git a/mcp-brain-bridge/README.md b/mcp-brain-bridge/README.md
index b91cf02..517d815 100644
--- a/mcp-brain-bridge/README.md
+++ b/mcp-brain-bridge/README.md
@@ -6,7 +6,7 @@ Brain Bridge MCP daemon: single-tool (`brain_turn`) path for planning, QA, and r

 ## Files

-- `server.py` — MCP daemon entrypoint exposing `brain_turn` (only automation path). Public parameters stay unchanged. `relay` dispatches to `relay_v2.py`; every other resolved mode returns `MODE_LOCKED_MANUAL`.
+- `server.py` — MCP daemon entrypoint exposing `brain_turn` (only automation path). Public parameters stay unchanged. Synchronous `server.brain_turn` remains a plain function. FastMCP registers an async `brain_turn` wrapper that runs the turn in `asyncio.to_thread` and emits a fail-soft keepalive every `MCP_KEEPALIVE_INTERVAL_S` (`15.0`) while the call is in flight. `ctx` stays hidden from the tool input schema. `relay` dispatches to `relay_v2.py`; every other resolved mode returns `MODE_LOCKED_MANUAL`.
 - `parse_brain_output.py` — Shared deterministic Hands helper for inspecting and validating one persisted artifact without executing its XML.
 - `capability.py` — Capability preflight mapping required tools to AVAILABLE/UNAVAILABLE. Surviving tests still import this module.
 - `preflight.py` — Request validation (project_root must hold `tasks/`, memory binding) and cognitive-mode resolution (`manual`, `relay`; retired `automatic` fails closed to `manual`).
@@ -39,7 +39,7 @@ Retired with the automatic provider path: `jev_adapter.py`, `jev_live.py`, `loop
 - `BRAIN_VIEWER_URL` defaults to `http://127.0.0.1:8110`. Only loopback hosts (`127.0.0.1`, `localhost`, `::1`) are accepted. Non-loopback URLs, embedded credentials, queries, and fragments fail closed as `RELAY_NON_LOOPBACK_URL`.
 - Bearer token precedence is `BRAIN_VIEWER_TOKEN`, then `BRAIN_VIEWER_TOKEN_FILE`, then `~/.config/opencode/brain-viewer-relay.token`. The file must be a non-symlink with mode `0600`. Mint with `uv run python brain-viewer/server.py --create-token brain-bridge-v2 --token-scopes read,chat,relay --out-file <path>`.
 - `BRAIN_RELAY_TIMEOUT_S` defaults to `900`. `BRAIN_RELAY_MAX_PROMPT_CHARS` defaults to `400000`. The owned HTTP client sets `trust_env=False` so ambient proxies cannot intercept loopback traffic.
-- The client resolves the bound session, submits the prompt with `sender=hands`, waits on `GET /api/events?session_id=...`, and falls back to `GET /api/sessions/{sid}/turns/{turn_id}` after a fast turn, a post-subscribe race, or an SSE drop. Timeout returns `RELAY_TIMEOUT` and does not call `/cancel`.
+- The client resolves the bound session, submits the prompt with `sender=hands`, waits on `GET /api/events?session_id=...`, and falls back to `GET /api/sessions/{sid}/turns/{turn_id}` after a fast turn, a post-subscribe race, or an SSE drop. Continuous `chunk` or `thought` frames also re-poll the turn every `SSE_STREAM_POLL_INTERVAL_S` (`15.0`) even when the stream never emits `ping`. `RelayV2Client.export_handoff` posts `deliver_tmux=False` so Bearer export stays inbox-only. Timeout returns `RELAY_TIMEOUT` and does not call `/cancel`.
 - `/relay/export` provenance: `HANDS_DISCOVERY` and `HANDS_HOTFIX` may export from a `sender="hands"` turn. `HANDS_IMPLEMENTATION` and `HANDS_CLOSURE` export only when the assistant XML directly follows the Manager approval turn in Brain ACP Chat. A later `sender="hands"` prompt does not unlock that gate. Unapproved export withholds `xml_blocks`, returns `REPORT` with `RELAY_APPROVAL_REQUIRED`, and still persists the raw reply. Paused or capped export `409` responses return `RELAY_PAUSED` instead.
 - `relay["hands_action"]` is `execute_handoff` when executable XML is returned, `idle_wait_for_brain_chat` when `gate_required` is true, and `idle` otherwise. Human-gate, paused, and export-refusal outputs end with an instruction to stop, go idle, and not invoke the shell question tool. Human-gate text keeps the raw Brain reply and does not add withheld-XML wording.
 - Follow-up turns that echo `Handoff-ID: <handoff_id>` on the raw caller prompt post `/relay/ack` before `/prompt`. The ack carries the staged 32-hex `diff_hash` when `include_diff` produced a non-empty diff. A spin or pause ack returns `RELAY_PAUSED` and never submits the prompt. Ack `404` and transport errors stay fail-soft in `ack_warning`, with the Bearer token redacted.
diff --git a/mcp-brain-bridge/relay_v2.py b/mcp-brain-bridge/relay_v2.py
index b115a65..7535df8 100644
--- a/mcp-brain-bridge/relay_v2.py
+++ b/mcp-brain-bridge/relay_v2.py
@@ -33,6 +33,7 @@ DEFAULT_RELAY_TIMEOUT_S = 900.0
 DEFAULT_RELAY_MAX_PROMPT_CHARS = 400_000
 LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})
 SSE_READ_TIMEOUT_CAP_S = 25.0
+SSE_STREAM_POLL_INTERVAL_S = 15.0
 POLL_BACKOFF_INITIAL_S = 0.5
 POLL_BACKOFF_MAX_S = 2.0
 TERMINAL_TURN_STATUSES = frozenset({"done", "cancelled", "error"})
@@ -642,23 +643,52 @@ class RelayV2Client:
         return data, None

     def wait_for_turn(
-        self, session_id: str, turn_id: str
+        self,
+        session_id: str,
+        turn_id: str,
+        *,
+        on_progress: Optional[Callable[[int, str], None]] = None,
     ) -> tuple[Optional[dict[str, Any]], Optional[tuple[str, str]]]:
         """Wait for ``turn_id`` to reach a terminal status via SSE + poll fallback.

         Eliminates fast-turn races by checking ``GET /turns/{turn_id}`` both
         before opening SSE and immediately upon receiving the first post-subscribe
-        SSE frame (``event: ping``). Any SSE disconnect degrades seamlessly to
-        bounded exponential polling up to ``config.timeout_s``.
+        SSE frame. Continuous ``chunk`` or ``thought`` frames also re-poll every
+        ``SSE_STREAM_POLL_INTERVAL_S`` so a finished turn is not missed when the
+        stream never emits ``ping`` or ``done``. Any SSE disconnect degrades
+        seamlessly to bounded exponential polling up to ``config.timeout_s``.
+        ``on_progress`` is optional and fail-soft: a callback error never aborts
+        the wait.
         """
         deadline = self._monotonic() + self.config.timeout_s
+        progress_ticks = 0
+
+        def _notify_progress(stage: str) -> None:
+            """Record one wait tick and ignore callback failures."""
+            nonlocal progress_ticks
+            progress_ticks += 1
+            if on_progress is None:
+                return
+            try:
+                on_progress(progress_ticks, stage)
+            except Exception:
+                # Progress sinks must not cancel an otherwise healthy Brain wait.
+                pass
+
+        def _turn_is_terminal(snap: Optional[dict[str, Any]]) -> bool:
+            """Return True when the persisted turn status is done, cancelled, or error."""
+            if not snap:
+                return False
+            status = str((snap.get("turn") or {}).get("status") or "")
+            return status in TERMINAL_TURN_STATUSES

         # Fast-turn check before opening an SSE stream.
         initial, init_err = self.get_turn(session_id, turn_id)
+        last_poll_at = self._monotonic()
         if init_err is not None:
             if init_err[0] in {"RELAY_AUTH_FAILED", "RELAY_FORBIDDEN", "RELAY_NOT_FOUND"}:
                 return None, init_err
-        elif initial and str((initial.get("turn") or {}).get("status") or "") in TERMINAL_TURN_STATUSES:
+        elif _turn_is_terminal(initial):
             return initial, None

         backoff = POLL_BACKOFF_INITIAL_S
@@ -698,19 +728,40 @@ class RelayV2Client:
                             # ping heartbeat so a silent cancel is never missed.
                             if (not checked_post_subscribe) or event_name == "ping":
                                 checked_post_subscribe = True
+                                if event_name == "ping":
+                                    _notify_progress("waiting_ping")
                                 snap, snap_err = self.get_turn(session_id, turn_id)
+                                last_poll_at = self._monotonic()
                                 if snap_err is not None and snap_err[0] in {
                                     "RELAY_AUTH_FAILED",
                                     "RELAY_FORBIDDEN",
                                     "RELAY_NOT_FOUND",
                                 }:
                                     return None, snap_err
-                                if (
-                                    snap
-                                    and str((snap.get("turn") or {}).get("status") or "")
-                                    in TERMINAL_TURN_STATUSES
-                                ):
+                                if _turn_is_terminal(snap):
                                     return snap, None
+                            elif event_name == "status":
+                                _notify_progress("status")
+
+                            # Continuous chunk/thought streams can outlive a finished
+                            # turn without a ping. Re-poll on the stream interval.
+                            if event_name not in {"done", "turn_error"}:
+                                now = self._monotonic()
+                                if (now - last_poll_at) >= SSE_STREAM_POLL_INTERVAL_S:
+                                    last_poll_at = now
+                                    _notify_progress("streaming_poll")
+                                    polled_stream, stream_err = self.get_turn(
+                                        session_id, turn_id
+                                    )
+                                    last_poll_at = self._monotonic()
+                                    if stream_err is not None and stream_err[0] in {
+                                        "RELAY_AUTH_FAILED",
+                                        "RELAY_FORBIDDEN",
+                                        "RELAY_NOT_FOUND",
+                                    }:
+                                        return None, stream_err
+                                    if _turn_is_terminal(polled_stream):
+                                        return polled_stream, None

                             if event_name in {"done", "turn_error"}:
                                 try:
@@ -723,14 +774,13 @@ class RelayV2Client:
                 # Mid-stream drop or read timeout falls through to authoritative poll.
                 pass

+            _notify_progress("polling")
             polled, poll_err = self.get_turn(session_id, turn_id)
+            last_poll_at = self._monotonic()
             if poll_err is not None:
                 if poll_err[0] in {"RELAY_AUTH_FAILED", "RELAY_FORBIDDEN", "RELAY_NOT_FOUND"}:
                     return None, poll_err
-            elif (
-                polled
-                and str((polled.get("turn") or {}).get("status") or "") in TERMINAL_TURN_STATUSES
-            ):
+            elif _turn_is_terminal(polled):
                 return polled, None

             remaining_after = deadline - self._monotonic()
@@ -756,13 +806,26 @@ class RelayV2Client:
         )

     def export_handoff(
-        self, session_id: str, message_id: str
+        self,
+        session_id: str,
+        message_id: str,
+        *,
+        deliver_tmux: bool = False,
     ) -> tuple[Optional[dict[str, Any]], Optional[tuple[str, str]]]:
-        """Request server-side provenance verification and inbox export for XML."""
+        """Export a provenanced relay handoff without tmux double-delivery by default.
+
+        Bearer callers already receive the handoff in this HTTP response, so
+        ``deliver_tmux`` defaults to ``False``. The live return shape stays the
+        existing ``(payload, error)`` tuple.
+        """
+        payload = {
+            "message_id": message_id,
+            "deliver_tmux": bool(deliver_tmux),
+        }
         try:
             resp = self._client.post(
                 f"/api/sessions/{session_id}/relay/export",
-                json={"message_id": message_id},
+                json=payload,
                 headers=self._auth_headers(explicit=True),
             )
         except httpx.HTTPError as exc:
@@ -920,6 +983,7 @@ def run_relay_turn(
     monotonic_fn: Callable[[], float] = time.monotonic,
     sleep_fn: Callable[[float], None] = time.sleep,
     gmtime_fn: Callable[..., Any] = time.gmtime,
+    on_progress: Optional[Callable[[int, str], None]] = None,
 ) -> dict[str, Any]:
     """Execute one clean-room brain_turn v2 round-trip over brain-viewer API v2.

@@ -1099,7 +1163,9 @@ def run_relay_turn(
         base_relay_meta["turn_id"] = turn_id
         base_relay_meta["user_message_id"] = user_message_id

-        turn_data, wait_err = client.wait_for_turn(session_id, turn_id)
+        turn_data, wait_err = client.wait_for_turn(
+            session_id, turn_id, on_progress=on_progress
+        )
         if wait_err is not None or not turn_data:
             code, msg = wait_err or ("RELAY_TIMEOUT", "Turn did not complete")
             if code == "RELAY_TIMEOUT":
diff --git a/mcp-brain-bridge/server.py b/mcp-brain-bridge/server.py
index 8469df8..ad8040e 100644
--- a/mcp-brain-bridge/server.py
+++ b/mcp-brain-bridge/server.py
@@ -19,6 +19,7 @@ and ``parse_brain_output.py`` reuses this module's XML extractor.

 from __future__ import annotations

+import asyncio
 import hashlib
 import os
 import re
@@ -30,9 +31,9 @@ import time
 import unicodedata
 import uuid
 from pathlib import Path, PurePosixPath
-from typing import Any, Optional
+from typing import Any, Callable, Optional

-from mcp.server.fastmcp import FastMCP
+from mcp.server.fastmcp import Context, FastMCP

 # Shared env loader lives in mcp-common. Prefer the installed package;
 # fall back to the sibling source tree so plain `uv run <path>` and
@@ -120,6 +121,10 @@ except ImportError:

 mcp = FastMCP("BrainBridge", host="127.0.0.1", port=8105)

+# Streamable HTTP clients can idle out while a relay turn is still running.
+# The async MCP wrapper emits one keepalive at this interval.
+MCP_KEEPALIVE_INTERVAL_S: float = 15.0
+
 # XML blocks the Brain may emit. Hands executes these; everything else
 # is conversation. Kept as plain names (no angle brackets) for the regex.
 # ``hotfix`` added per Task 215: the Code Reviewer emits hotfix instruction
@@ -1888,8 +1893,7 @@ def _path_candidates(paths: object, project_root: Optional[str] = None) -> list[
     return out


-@mcp.tool()
-def brain_turn(
+def _brain_turn_impl(
     user_prompt: str,
     task_id: Optional[str] = None,
     system_prompt_path: Optional[str] = None,
@@ -1902,6 +1906,7 @@ def brain_turn(
     stage: Optional[str] = None,
     kanban_path: Optional[str] = None,
     required_tools: Optional[list[str]] = None,
+    _on_progress: Optional[Callable[[int, str], None]] = None,
 ) -> dict[str, Any]:
     """Send one Brain turn.

@@ -2026,6 +2031,7 @@ def brain_turn(
             qa_like_fn=_qa_like_prompt,
             persist_fn=persist_brain_turn_output,
             shape_fn=_shape_oversized_result,
+            on_progress=_on_progress,
         )
     retired_note = ""
     if _mode_source == "deprecated:automatic->manual":
@@ -2064,6 +2070,214 @@ def brain_turn(
     }


+def brain_turn(
+    user_prompt: str,
+    task_id: Optional[str] = None,
+    system_prompt_path: Optional[str] = None,
+    include_bundle: bool = True,
+    include_diff: bool = False,
+    context_paths: Optional[list[str]] = None,
+    project_root: Optional[str] = None,
+    risk_tier: Optional[str] = None,
+    session_id: Optional[str] = None,
+    stage: Optional[str] = None,
+    kanban_path: Optional[str] = None,
+    required_tools: Optional[list[str]] = None,
+) -> dict[str, Any]:
+    """Send one Brain turn.
+
+    Args:
+        user_prompt: Built by the Hands from its current machine state
+            (instruction + task file content + prior answers).
+        task_id: The BARE task number (digits only, e.g. "215") — never
+            a slug, never a suffixed variant like "215qa", "215rev",
+            or "215plan". When given, the task file is resolved for the
+            task attach and the diff attach (see ``include_bundle`` /
+            ``include_diff``). Non-numeric input is rejected before
+            anything runs. Omit for one-off turns with no memory.
+        system_prompt_path: Optional override; default is the global
+            install copy of system-prompt.md.
+        include_bundle: When True (default), prepend the small-file
+            context bundle unless the prompt already carries its marker,
+            plus the task file's working content (Goal/Notes/TODOs/AC/
+            evidence/log minus the Factual Git Diff block, with a
+            quoted-paths follow-up) whenever task_id resolves to a file.
+            Pass False for tiny calls. The system prompt is untouched.
+        include_diff: When True, append the task file's changed hunks
+            (Factual Git Diff content, verbatim, capped) whenever
+            task_id resolves to a file that carries a diff block.
+            Stands alone: honored even on lean turns with
+            include_bundle=False (the EMPTY_OUTPUT_RETRY shape) — the
+            old bundle gate silently dropped QA diffs on every lean
+            retry. When True but nothing attaches, a stderr reason
+            says why (unresolvable file vs empty diff block).
+            QA and reviewer turns MUST pass True — the Brain judges
+            the actual changes, never a summary. Fail-safe: when the
+            flag is False but the prompt reads like a QA/reviewer turn
+            ("qa engineer", "code reviewer", "adversarial"), the hunks
+            still auto-attach with a stderr warning.
+        context_paths: Optional workspace file paths to inject server-side
+            (e.g. context/tree/signature reports). Each path resolves
+            under the workspace root with the read suffix allowlist;
+            per-file cap plus total budget apply, problems become explicit
+            unavailable labels. Default off. Small pulls stay inline.
+        project_root: Optional project dir holding ``tasks/``. Its
+            ``tasks/.sessions/`` stores this turn's history (per-project
+            sessions), and its ``tasks/`` lanes resolve the task file
+            for the task attach and the diff attach. An EXPLICIT root
+            must hold ``tasks/`` — otherwise preflight raises instead of
+            silently falling back to the workspace root (that silent
+            substitution failed whole sagas as "unavailable"). When
+            omitted the resolver tries ``BRAIN_PROJECT_ROOT`` /
+            ``BRAIN_WORKSPACE_ROOT`` / cwd walk-up; exhaustion raises
+            with ``project_root=`` as the remedy. One-off turns (no
+            task_id, no session_id) need no root.
+        risk_tier: Optional explicit risk tier for model routing
+            (``T0``/``T1``/``T2`` per ``docs/conventions.md``). Only
+            takes effect when ``BRAIN_RISK_ROUTING_ENABLED`` is set;
+            missing or invalid values fail safe to the current model.
+            Default None (unrouted, today's behavior).
+        session_id: Optional session key (e.g. "cando-828") — the
+            PRIMARY history key (session-first). Pass it alongside
+            ``task_id`` so one thread spans every task in the work
+            session; pass it alone for taskless turns. When omitted, the
+            bridge auto-detects ambient ``OPENCODE_SESSION_ID`` from the
+            environment (explicit wins); with neither explicit nor
+            ambient session id, a lone ``task_id`` falls back to the
+            task-keyed transcript for backward compatibility. Omit both
+            (and unset the env var) for one-off turns with no memory.
+        stage: Optional turn stage, one of plan / implement / qa /
+            review / closure / brainstorm. Unknown stages are rejected so
+            a typo can never run as an unscoped turn.
+        kanban_path: Optional task-file path under
+            ``<project_root>/tasks/`` (e.g. "tasks/qa/257-x.md").
+            Paths escaping the tasks/ lanes are rejected.
+        required_tools: Optional list of tool names the turn's stage
+            requires (e.g. ["default.question"]). Shape is validated
+            before mode dispatch.
+
+    Returns:
+        {"status": "XML_EXTRACTED"|"REPORT", "xml_blocks": [...],
+         "output": <full text>, "model": <model id>}.
+        Hands rule: take ``xml_blocks`` when non-empty, else ``output``.
+        Questions for the admin travel inside ``output`` — relay them to
+        the Manager and feed the answer back as the next ``user_prompt``
+        (with the same ``task_id`` so history continues).
+        ``relay`` forwards the turn to the Brain ACP Chat relay.
+        ``manual`` and retired ``automatic`` return ``MODE_LOCKED_MANUAL``.
+    """
+    # Synchronous callers and unit tests keep the original public function.
+    return _brain_turn_impl(
+        user_prompt,
+        task_id=task_id,
+        system_prompt_path=system_prompt_path,
+        include_bundle=include_bundle,
+        include_diff=include_diff,
+        context_paths=context_paths,
+        project_root=project_root,
+        risk_tier=risk_tier,
+        session_id=session_id,
+        stage=stage,
+        kanban_path=kanban_path,
+        required_tools=required_tools,
+    )
+
+
+async def _emit_mcp_keepalive(
+    ctx: Context,
+    tick: int,
+    stage: str,
+    elapsed_s: int,
+) -> None:
+    """Send one fail-soft MCP Streamable HTTP keepalive during a long relay turn.
+
+    Uses ``ctx.report_progress`` when the client provided a ``progressToken``.
+    When that token is absent, ``report_progress`` returns immediately, so this
+    helper falls back to ``ctx.info`` and keeps the idle stream alive.
+    Transport errors are swallowed so a keepalive failure cannot abort the turn.
+    """
+    message = f"Brain relay turn active ({stage}, {elapsed_s}s)"
+    try:
+        req_ctx = getattr(ctx, "request_context", None)
+        meta = getattr(req_ctx, "meta", None) if req_ctx is not None else None
+        has_token = getattr(meta, "progressToken", None) is not None
+        # The fallback calls ctx.info, so the guard must check for info rather than log.
+        if has_token or not hasattr(ctx, "info"):
+            await ctx.report_progress(progress=float(tick), total=None, message=message)
+        else:
+            # Installed FastMCP Context.info emits a Streamable HTTP log notification.
+            await ctx.info(message)
+    except Exception:
+        # Fail-soft: keepalive transport errors must never abort a running Brain turn.
+        pass
+
+
+@mcp.tool(name="brain_turn", description=brain_turn.__doc__)
+async def _brain_turn_mcp(
+    user_prompt: str,
+    task_id: Optional[str] = None,
+    system_prompt_path: Optional[str] = None,
+    include_bundle: bool = True,
+    include_diff: bool = False,
+    context_paths: Optional[list[str]] = None,
+    project_root: Optional[str] = None,
+    risk_tier: Optional[str] = None,
+    session_id: Optional[str] = None,
+    stage: Optional[str] = None,
+    kanban_path: Optional[str] = None,
+    required_tools: Optional[list[str]] = None,
+    *,
+    ctx: Context,
+) -> dict[str, Any]:
+    """Run ``brain_turn`` off the event loop and emit a keepalive while it waits.
+
+    ``ctx`` is injected by FastMCP and stays hidden from the client input schema.
+    The keepalive task is always cancelled in ``finally`` so a finished or failed
+    turn leaves no pending heartbeat behind.
+    """
+    stage_state = {"stage": "submitting"}
+
+    def _track_stage(_ticks: int, stage_name: str) -> None:
+        """Remember the latest relay wait stage for the keepalive message."""
+        stage_state["stage"] = stage_name
+
+    async def _keepalive_loop() -> None:
+        """Sleep, then emit keepalives until the wrapper cancels this task."""
+        tick = 0
+        started = asyncio.get_running_loop().time()
+        while True:
+            await asyncio.sleep(MCP_KEEPALIVE_INTERVAL_S)
+            tick += 1
+            elapsed_s = max(1, int(asyncio.get_running_loop().time() - started))
+            await _emit_mcp_keepalive(ctx, tick, stage_state["stage"], elapsed_s)
+
+    keepalive_task = asyncio.create_task(_keepalive_loop())
+    try:
+        # The Brain turn is synchronous and may block for many minutes.
+        return await asyncio.to_thread(
+            _brain_turn_impl,
+            user_prompt,
+            task_id=task_id,
+            system_prompt_path=system_prompt_path,
+            include_bundle=include_bundle,
+            include_diff=include_diff,
+            context_paths=context_paths,
+            project_root=project_root,
+            risk_tier=risk_tier,
+            session_id=session_id,
+            stage=stage,
+            kanban_path=kanban_path,
+            required_tools=required_tools,
+            _on_progress=_track_stage,
+        )
+    finally:
+        keepalive_task.cancel()
+        try:
+            await keepalive_task
+        except asyncio.CancelledError:
+            pass
+
+
 if __name__ == "__main__":
     _transport = os.environ.get("MCP_TRANSPORT", "streamable-http")
     # Singleton default (Task 279 V3): all callers consume these servers as
diff --git a/tests/test_brain_relay_v2.py b/tests/test_brain_relay_v2.py
index b5c1a10..27a9eba 100644
--- a/tests/test_brain_relay_v2.py
+++ b/tests/test_brain_relay_v2.py
@@ -1700,3 +1700,265 @@ def test_brain_bridge_server_runs_without_litellm_and_fails_closed_for_automatic
         else:
             assert result["output"] == f"relay:{root}"
             assert result["mode"] == "relay"
+
+
+def test_wait_for_turn_repolls_during_continuous_chunk_stream_without_ping(tmp_path):
+    """Continuous chunk frames must re-poll the turn after the stream poll interval."""
+    clock = _Clock()
+    state = {"polls": 0, "stream_ended": False}
+    progress: list[tuple[int, str]] = []
+
+    class _ChunkStream(httpx.SyncByteStream):
+        def __iter__(self):
+            # Keep the SSE body open with chunk frames only: no ping and no done.
+            while clock.now < 40.0 and state["polls"] < 3:
+                clock.now += 1.0
+                yield b'event: chunk\ndata: {"text":"tok"}\n\n'
+            state["stream_ended"] = True
+
+    def handler(request: httpx.Request) -> httpx.Response:
+        if "/turns/" in request.url.path:
+            state["polls"] += 1
+            if state["polls"] < 3:
+                return _json_response(200, _turn_payload("running"))
+            # Live terminal status is "done"; the approved case means this completed turn.
+            return _json_response(200, _turn_payload("done", "stream poll finished"))
+        if request.url.path == "/api/events":
+            return httpx.Response(
+                200,
+                stream=_ChunkStream(),
+                headers={"content-type": "text/event-stream"},
+            )
+        return _json_response(500, {"error": "unexpected"})
+
+    transport = httpx.MockTransport(handler)
+    http_client = httpx.Client(transport=transport, base_url="http://127.0.0.1:8110")
+    try:
+        client = relay_v2.RelayV2Client(
+            _config(timeout_s=50.0),
+            http_client=http_client,
+            monotonic_fn=clock.monotonic,
+            sleep_fn=clock.sleep,
+        )
+        turn, err = client.wait_for_turn(
+            "sess_1",
+            "turn_1",
+            on_progress=lambda ticks, stage: progress.append((ticks, stage)),
+        )
+    finally:
+        http_client.close()
+
+    assert err is None, err
+    assert turn is not None
+    assert turn["turn"]["status"] == "done"
+    assert state["stream_ended"] is False
+    assert clock.now >= relay_v2.SSE_STREAM_POLL_INTERVAL_S
+    assert progress
+    _ = tmp_path
+
+
+def test_export_handoff_sends_deliver_tmux_false_and_wait_invokes_progress(tmp_path):
+    """Export posts deliver_tmux false, and a failing progress callback stays fail-soft."""
+    seen: dict[str, dict] = {}
+    polls = {"count": 0}
+
+    def handler(request: httpx.Request) -> httpx.Response:
+        if request.url.path.endswith("/relay/export"):
+            seen["body"] = json.loads(request.content.decode("utf-8"))
+            return _json_response(
+                200,
+                {
+                    "ok": True,
+                    "handoff": {"handoff_id": "hoff_export"},
+                    "inbox_relpath": "tasks/.relay/inbox/hoff_export.xml",
+                    "trigger_text": "Execute relay handoff tasks/.relay/inbox/hoff_export.xml",
+                },
+            )
+        if "/turns/" in request.url.path:
+            # First poll stays running so the wait reaches a ping and invokes progress.
+            polls["count"] += 1
+            if polls["count"] == 1:
+                return _json_response(200, _turn_payload("running"))
+            return _json_response(200, _turn_payload("done", "finished after progress"))
+        if request.url.path == "/api/events":
+            return httpx.Response(
+                200,
+                text="event: ping\ndata: {}\n\n",
+                headers={"content-type": "text/event-stream"},
+            )
+        return _json_response(500, {"error": "unexpected"})
+
+    transport = httpx.MockTransport(handler)
+    http_client = httpx.Client(transport=transport, base_url="http://127.0.0.1:8110")
+    boom_calls: list[tuple[int, str]] = []
+
+    def _boom(ticks: int, stage: str) -> None:
+        boom_calls.append((ticks, stage))
+        raise RuntimeError("progress sink failed")
+
+    try:
+        client = relay_v2.RelayV2Client(_config(), http_client=http_client)
+        exported, export_err = client.export_handoff("sess_1", "msg_9")
+        turn, wait_err = client.wait_for_turn("sess_1", "turn_1", on_progress=_boom)
+    finally:
+        http_client.close()
+
+    assert export_err is None, export_err
+    assert exported is not None and exported["ok"] is True
+    assert seen["body"]["message_id"] == "msg_9"
+    assert seen["body"]["deliver_tmux"] is False
+    assert wait_err is None, wait_err
+    assert turn is not None
+    assert turn["turn"]["status"] == "done"
+    assert len(boom_calls) >= 1
+    _ = tmp_path
+
+
+def test_brain_turn_mcp_async_keepalive_preserves_sync_and_cleans_up_on_error(monkeypatch):
+    """Async MCP brain_turn keeps the sync function and always cancels its keepalive task."""
+    import asyncio
+    import inspect
+    from types import SimpleNamespace
+
+    assert inspect.iscoroutinefunction(bridge.brain_turn) is False
+    tool = bridge.mcp._tool_manager.get_tool("brain_turn")
+    assert tool is not None
+    assert tool.is_async is True
+    properties = (tool.parameters or {}).get("properties") or {}
+    assert "ctx" not in properties
+    assert tool.description == bridge.brain_turn.__doc__
+    assert "BARE task number" in (tool.description or "")
+
+    class _FakeContext:
+        """Minimal FastMCP Context stand-in that records keepalive notifications."""
+
+        def __init__(self, *, fail: bool = False) -> None:
+            self.fail = fail
+            self.calls: list[tuple] = []
+            self.request_context = SimpleNamespace(meta=None)
+
+        async def report_progress(self, progress, total=None, message=None):
+            self.calls.append(("progress", progress, message))
+            if self.fail:
+                raise RuntimeError("disconnected")
+
+        async def log(self, level, message, *, logger_name=None):
+            self.calls.append(("log", level, message, logger_name))
+            if self.fail:
+                raise RuntimeError("disconnected")
+
+        async def info(self, message, **_extra):
+            self.calls.append(("info", message))
+            if self.fail:
+                raise RuntimeError("disconnected")
+
+    monkeypatch.setattr(bridge, "MCP_KEEPALIVE_INTERVAL_S", 0.02)
+
+    def _slow_ok(*_args, **_kwargs):
+        time.sleep(0.07)
+        return "ok"
+
+    monkeypatch.setattr(bridge, "_brain_turn_impl", _slow_ok)
+    ok_ctx = _FakeContext()
+
+    async def _invoke_ok():
+        result = await tool.fn(
+            "keepalive",
+            include_bundle=False,
+            ctx=ok_ctx,
+        )
+        pending = [
+            task
+            for task in asyncio.all_tasks()
+            if task is not asyncio.current_task() and not task.done()
+        ]
+        return result, pending
+
+    ok_result, ok_pending = asyncio.run(_invoke_ok())
+    assert ok_result == "ok"
+    assert len(ok_ctx.calls) >= 2
+    assert all(call[0] == "info" for call in ok_ctx.calls)
+    assert ok_pending == []
+
+    def _boom(*_args, **_kwargs):
+        raise RuntimeError("boom")
+
+    monkeypatch.setattr(bridge, "_brain_turn_impl", _boom)
+    fail_ctx = _FakeContext(fail=True)
+
+    async def _invoke_boom():
+        with pytest.raises(RuntimeError, match="boom"):
+            await tool.fn("keepalive-error", include_bundle=False, ctx=fail_ctx)
+        pending = [
+            task
+            for task in asyncio.all_tasks()
+            if task is not asyncio.current_task() and not task.done()
+        ]
+        return pending
+
+    boom_pending = asyncio.run(_invoke_boom())
+    assert boom_pending == []
+
+    monkeypatch.setattr(bridge, "_brain_turn_impl", _slow_ok)
+    soft_ctx = _FakeContext(fail=True)
+
+    async def _invoke_soft():
+        result = await tool.fn("keepalive-soft", include_bundle=False, ctx=soft_ctx)
+        pending = [
+            task
+            for task in asyncio.all_tasks()
+            if task is not asyncio.current_task() and not task.done()
+        ]
+        return result, pending
+
+    soft_result, soft_pending = asyncio.run(_invoke_soft())
+    assert soft_result == "ok"
+    assert soft_pending == []
+
+    token_ctx = _FakeContext()
+    token_ctx.request_context = SimpleNamespace(meta=SimpleNamespace(progressToken="tok-1"))
+
+    async def _invoke_token():
+        result = await tool.fn("keepalive-token", include_bundle=False, ctx=token_ctx)
+        pending = [
+            task
+            for task in asyncio.all_tasks()
+            if task is not asyncio.current_task() and not task.done()
+        ]
+        return result, pending
+
+    token_result, token_pending = asyncio.run(_invoke_token())
+    assert token_result == "ok"
+    assert len(token_ctx.calls) >= 2
+    assert all(call[0] == "progress" for call in token_ctx.calls)
+    assert token_pending == []
+
+    class _InfoOnlyContext:
+        """Keepalive stand-in with info and report_progress, but no log method."""
+
+        def __init__(self) -> None:
+            self.calls: list[tuple] = []
+            self.request_context = SimpleNamespace(meta=None)
+
+        async def report_progress(self, progress, total=None, message=None):
+            self.calls.append(("progress", progress, message))
+
+        async def info(self, message, **_extra):
+            self.calls.append(("info", message))
+
+    info_ctx = _InfoOnlyContext()
+
+    async def _invoke_info_only():
+        result = await tool.fn("keepalive-info", include_bundle=False, ctx=info_ctx)
+        pending = [
+            task
+            for task in asyncio.all_tasks()
+            if task is not asyncio.current_task() and not task.done()
+        ]
+        return result, pending
+
+    info_result, info_pending = asyncio.run(_invoke_info_only())
+    assert info_result == "ok"
+    assert len(info_ctx.calls) >= 2
+    assert all(call[0] == "info" for call in info_ctx.calls)
+    assert info_pending == []
diff --git a/tests/test_brain_viewer_relay_delivery.py b/tests/test_brain_viewer_relay_delivery.py
index 04a2e72..3172cc9 100644
--- a/tests/test_brain_viewer_relay_delivery.py
+++ b/tests/test_brain_viewer_relay_delivery.py
@@ -752,19 +752,26 @@ def test_server_pause_resume_spin_guard_autodelivery_and_telegram(tmp_path: Path
         assert resumed.status_code == 200, resumed.text
         assert resumed.json()["session"]["relay_paused"] is False

-        hotfix = store.append_message(
-            sid, "assistant", HOTFIX_XML, sender="system", gate_state="HANDS_HOTFIX", xml_count=1
-        )
+        # Idempotent export reuses one message, so the auto cap needs distinct
+        # hotfix messages. Three fresh exports stay inside the allowed rounds.
+        hotfix = None
         for _round in range(3):
+            hotfix = store.append_message(
+                sid, "assistant", HOTFIX_XML, sender="system", gate_state="HANDS_HOTFIX", xml_count=1
+            )
             ok = client.post(
                 f"/api/sessions/{sid}/relay/export",
                 json={"message_id": hotfix["message_id"]},
                 headers=bearer,
             )
             assert ok.status_code == 200, ok.text
+        assert hotfix is not None
+        capped = store.append_message(
+            sid, "assistant", HOTFIX_XML, sender="system", gate_state="HANDS_HOTFIX", xml_count=1
+        )
         fourth = client.post(
             f"/api/sessions/{sid}/relay/export",
-            json={"message_id": hotfix["message_id"]},
+            json={"message_id": capped["message_id"]},
             headers=bearer,
         )
         assert fourth.status_code == 409
@@ -1992,3 +1999,214 @@ def test_closure_autodelivers_after_prior_blocked_hands_closure(
             and assistant["message_id"] in rec.getMessage()
         ]
         assert blocked_logs == []
+
+
+def _tmux_relay_export_app(tmp_path: Path, name: str):
+    """Build a bound-ready viewer app whose tmux runner is the in-memory fake."""
+    import test_brain_viewer as viewer_tests
+    from tmux_delivery import SafeTmuxPointerDelivery
+
+    project = _project(tmp_path, name)
+    tmux = FakeTmux()
+    tmux.panes = [_pane(project, session="cog", window="hands")]
+    mods = viewer_tests._load_viewer_modules()
+    users_dir = tmp_path / f"{name}-users"
+    users_dir.mkdir(parents=True, exist_ok=True)
+    users_path = viewer_tests._write_users(users_dir)
+    from acp_bridge import AcpBridgeManager
+    from hub import ViewerHub
+
+    async def fake_connector(_spec, client, _cwd):
+        conn = viewer_tests._FakeAcpConn(client)
+        proc = type("P", (), {"returncode": None})()
+        from contextlib import AsyncExitStack
+
+        return conn, proc, AsyncExitStack()
+
+    hub = ViewerHub()
+    bridge = AcpBridgeManager(workspace_root=ROOT, publish_fn=hub.publish, connector=fake_connector)
+    app = mods["server"].create_app(
+        db_path=tmp_path / f"{name}.sqlite",
+        users_path=users_path,
+        workspace_root=ROOT,
+        bridge=bridge,
+        delivery_port=SafeTmuxPointerDelivery(
+            tmux_runner=tmux, which_fn=lambda _name: "/usr/bin/opencode"
+        ),
+        telegram_notifier=FakeNotifier(),
+    )
+    return app, project, tmux
+
+
+def _bind_tmux_session(client: TestClient, project: Path, *, relay_mode: str = "assisted") -> str:
+    """Create one session bound to ``project`` with a verified tmux Hands target."""
+    created = client.post("/api/sessions", json={"harness": "agy", "title": "Export"})
+    assert created.status_code == 201, created.text
+    sid = created.json()["session"]["session_id"]
+    bound = client.patch(
+        f"/api/sessions/{sid}",
+        json={
+            "project_root": str(project),
+            "relay_mode": relay_mode,
+            "hands_target": {
+                "driver": "tmux",
+                "tmux_session": "cog",
+                "tmux_window": "hands",
+                "hands_cli": "oc-hands",
+                "auto_spawn": False,
+                "telegram_ping": False,
+            },
+        },
+    )
+    assert bound.status_code == 200, bound.text
+    return sid
+
+
+def _mint_relay_bearer(client: TestClient) -> dict[str, str]:
+    """Mint a loopback Bearer token that may call relay export."""
+    token_resp = client.post(
+        "/api/tokens",
+        json={"label": "relay-export", "scopes": ["read", "chat", "relay"]},
+        headers={"X-Requested-With": "brain-viewer"},
+    )
+    assert token_resp.status_code == 201, token_resp.text
+    token = token_resp.json()["token"]
+    return {"Authorization": f"Bearer {token}", "X-Requested-With": "brain-viewer"}
+
+
+def _append_exportable_hotfix(store, sid: str) -> dict:
+    """Store one QA-rejected hotfix assistant message that Bearer export may send."""
+    return store.append_message(
+        sid,
+        "assistant",
+        HOTFIX_XML,
+        sender="system",
+        gate_state="HANDS_HOTFIX",
+        xml_count=1,
+    )
+
+
+def test_export_relay_bearer_defaults_inbox_only_without_tmux_and_rejects_non_bool(
+    tmp_path: Path,
+) -> None:
+    """Bearer export defaults to inbox-only and rejects a non-boolean deliver_tmux."""
+    import test_brain_viewer as viewer_tests
+
+    app, project, tmux = _tmux_relay_export_app(tmp_path, "bearer-inbox")
+    header = {"X-Requested-With": "brain-viewer"}
+    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
+        viewer_tests._login_cookie(client)
+        sid = _bind_tmux_session(client, project, relay_mode="auto")
+        bearer = _mint_relay_bearer(client)
+        hotfix = _append_exportable_hotfix(app.state.store, sid)
+
+        exported = client.post(
+            f"/api/sessions/{sid}/relay/export",
+            json={},
+            headers=bearer,
+        )
+        assert exported.status_code == 200, exported.text
+        payload = exported.json()
+        assert payload["delivery_mode"] == "inbox"
+        assert payload["tmux_delivered"] is False
+        assert payload["reused"] is False
+        assert tmux.calls == []
+        inbox = Path(payload["handoff"]["inbox_path"])
+        assert inbox.is_file()
+        assert inbox.stat().st_mode & 0o777 == 0o600
+
+        as_string = client.post(
+            f"/api/sessions/{sid}/relay/export",
+            json={"message_id": hotfix["message_id"], "deliver_tmux": "false"},
+            headers=bearer,
+        )
+        assert as_string.status_code == 400, as_string.text
+        as_int = client.post(
+            f"/api/sessions/{sid}/relay/export",
+            json={"message_id": hotfix["message_id"], "deliver_tmux": 1},
+            headers=bearer,
+        )
+        assert as_int.status_code == 400, as_int.text
+        _ = header
+
+
+def test_export_relay_cookie_defaults_to_tmux_delivery(tmp_path: Path) -> None:
+    """Cookie export keeps the previous tmux delivery default."""
+    import test_brain_viewer as viewer_tests
+
+    app, project, tmux = _tmux_relay_export_app(tmp_path, "cookie-tmux")
+    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
+        viewer_tests._login_cookie(client)
+        sid = _bind_tmux_session(client, project, relay_mode="assisted")
+        _append_exportable_hotfix(app.state.store, sid)
+        exported = client.post(
+            f"/api/sessions/{sid}/relay/export",
+            json={},
+            headers={"X-Requested-With": "brain-viewer"},
+        )
+        assert exported.status_code == 200, exported.text
+        payload = exported.json()
+        assert payload["delivery_mode"] == "tmux"
+        assert payload["tmux_delivered"] is True
+        assert payload["reused"] is False
+        paste_calls = [call for call in tmux.calls if call and call[0] == "paste-buffer"]
+        assert len(paste_calls) == 1
+
+
+def test_export_relay_reuses_existing_handoff_without_duplicate_file_or_double_round(
+    tmp_path: Path,
+) -> None:
+    """Repeat export of one hotfix message reuses the handoff and does not recount rounds."""
+    import test_brain_viewer as viewer_tests
+
+    app, project, tmux = _tmux_relay_export_app(tmp_path, "reuse-export")
+    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
+        viewer_tests._login_cookie(client)
+        sid = _bind_tmux_session(client, project, relay_mode="auto")
+        bearer = _mint_relay_bearer(client)
+        hotfix = _append_exportable_hotfix(app.state.store, sid)
+        msg_id = hotfix["message_id"]
+
+        first = client.post(
+            f"/api/sessions/{sid}/relay/export",
+            json={"message_id": msg_id},
+            headers=bearer,
+        )
+        assert first.status_code == 200, first.text
+        handoff_id_1 = first.json()["handoff"]["handoff_id"]
+        inbox_path_1 = Path(first.json()["handoff"]["inbox_path"])
+        rounds_1 = client.get(f"/api/sessions/{sid}/relay").json()["auto_hotfix_rounds"]
+        inbox_dir = project / "tasks" / ".relay" / "inbox"
+        hoff_count_1 = len(list(inbox_dir.glob("hoff_*.xml")))
+        assert inbox_path_1.is_file()
+        assert hoff_count_1 == 1
+
+        second = client.post(
+            f"/api/sessions/{sid}/relay/export",
+            json={"message_id": msg_id},
+            headers=bearer,
+        )
+        assert second.status_code == 200, second.text
+        second_payload = second.json()
+        assert second_payload["handoff"]["handoff_id"] == handoff_id_1
+        assert second_payload["reused"] is True
+        assert second_payload["delivery_mode"] == "inbox"
+        assert second_payload["tmux_delivered"] is False
+        assert len(list(inbox_dir.glob("hoff_*.xml"))) == 1
+        rounds_2 = client.get(f"/api/sessions/{sid}/relay").json()["auto_hotfix_rounds"]
+        assert rounds_2 == rounds_1
+
+        third = client.post(
+            f"/api/sessions/{sid}/relay/export",
+            json={"message_id": msg_id, "deliver_tmux": True},
+            headers=bearer,
+        )
+        assert third.status_code == 200, third.text
+        third_payload = third.json()
+        assert third_payload["handoff"]["handoff_id"] == handoff_id_1
+        assert third_payload["reused"] is True
+        assert third_payload["tmux_delivered"] is True
+        assert len(list(inbox_dir.glob("hoff_*.xml"))) == 1
+        rounds_3 = client.get(f"/api/sessions/{sid}/relay").json()["auto_hotfix_rounds"]
+        assert rounds_3 == rounds_1
+        assert any(call and call[0] == "paste-buffer" for call in tmux.calls)
```
<!-- END_GIT_DIFF -->

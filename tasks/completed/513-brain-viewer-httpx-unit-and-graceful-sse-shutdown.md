# Task 513: Fix brain-viewer systemd httpx dependency and graceful SSE shutdown

**File:** `tasks/qa/513-brain-viewer-httpx-unit-and-graceful-sse-shutdown.md`
**Source:** manager
**Type:** bug
**Status:** in-progress
**Submitted:** 2026-12-27T12:46:37Z
**Started:** 2026-12-27T12:43:08Z
**Estimate:** 1.5h
**Deadline:** 2026-12-27

## Goal

Add missing `--with 'httpx>=0.27'` and `TimeoutStopSec=10` to `services/brain-viewer.service`, update `docs/brain-viewer.md` launch flags and remove legacy `2>/dev/null`, wake and close open `/api/events` SSE streams immediately via `shutdown_event` + `timeout_graceful_shutdown=5` in `brain-viewer/server.py`, and add offline regression tests for dependency parity, fast SSE shutdown, and `cogntive:agent` tmux delivery.

## Manager's Notes

Brainstorm: not required — single-domain bug fix (missing httpx dependency and SSE shutdown hang in brain-viewer) with verified root causes and high reversibility; selected Option O1 over O2 (TimeoutStopSec-only would still SIGKILL before lifespan cleanup).

Stack-skill skip: root: /home/mohammad/cognitive-lead-hq; markers scanned: brain-viewer/server.py, services/brain-viewer.service, docs/brain-viewer.md, tests/test_brain_viewer_relay_delivery.py; matched stack skills: none; reason: Starlette/Uvicorn loopback service unit and SSE shutdown bug fix with no FastAPI/Flask/frontend framework migration.

Do not call `brain_turn`, do not run `git add`, `git commit`, `git checkout`, or `git push`, and do not restart systemd services or edit files outside `/home/mohammad/cognitive-lead-hq`. Do not edit `prompts/`, `system-prompt*.md`, `agents/`, `skill-templates/`, `mcp-context-server/`, `mcp-brain-bridge/`, `brain-viewer/tmux_delivery.py`, or `.opencode/cognitive-mode.json`.

## Local TODOs

- [x] Step 1: Create, schedule, and claim this task file
- [x] Step 2: Write failing offline regression tests first
- [x] Step 3: Add httpx and TimeoutStopSec to the user unit
- [x] Step 4: Wake and close SSE streams on shutdown
- [x] Step 5: Update operator docs launch flags and cutover snippet
- [x] Step 6: Update living folder docs and CHANGELOG
- [x] Step 7: Run verification gates, lint, and QA transition

## Acceptance Criteria

- [x] `services/brain-viewer.service` ExecStart includes `--with 'httpx>=0.27'` and the unit sets `TimeoutStopSec=10`
- [x] `docs/brain-viewer.md` launch command includes `--with 'httpx>=0.27'` and the cutover snippet uses `set -euo pipefail` with zero `2>/dev/null`
- [x] `brain-viewer/server.py` exposes `app.state.shutdown_event`, exits open `/api/events` streams when that event is set, and passes `timeout_graceful_shutdown=5` to Uvicorn
- [x] Offline tests cover third-party dependency parity, prompt SSE shutdown with zero remaining hub subscribers, and `cogntive:agent` tmux pointer delivery
- [x] `brain-viewer/README.md`, `brain-viewer/DECISIONS.md`, `tests/README.md`, `tests/DECISIONS.md`, and `CHANGELOG.md` record the dependency and graceful SSE stop contract

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer_relay_delivery.py tests/test_brain_viewer.py tests/test_brain_relay_v2.py
- **Expected result:** All selected suites pass with exit code 0 after the unit, docs, and SSE shutdown fixes.
- **Actual result:** GREEN. `rtk test` reported `64 passed, 1 warning in 20.34s`. Collect-only confirmed `64 tests collected`. `python3 -m py_compile brain-viewer/server.py` exited 0. `python3 scripts/check_docs_sync.py` printed `docs-sync: OK` and exited 0. `git diff --cached --name-only` was empty before QA transition.
- **Exit code:** 0

### RED run

- **Test command:** `mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer_relay_delivery.py -k "service_unit_and_docs or shutdown_event or cogntive_agent"`
- **Expected result:** Unit/docs and shutdown tests fail before the unit, docs, and server edits.
- **Actual result:** `FF.` with the two failures above. The tmux pane test passed because delivery already allowlists pane command `agent`.
- **Exit code:** 1

### GREEN gates

- **Compile:** `python3 -m py_compile brain-viewer/server.py` — exit 0
- **Test command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer_relay_delivery.py tests/test_brain_viewer.py tests/test_brain_relay_v2.py`
- **Expected result:** 64 collected tests pass with exit code 0
- **Actual result:** `64 passed, 1 warning in 20.34s`
- **Exit code:** 0
- **Docs sync:** `python3 scripts/check_docs_sync.py` — `docs-sync: OK`, exit 0
- **Index check:** `git diff --cached --name-only` — empty, exit 0
- **Stack-skill skip:** root `/home/mohammad/cognitive-lead-hq`; markers scanned `brain-viewer/server.py`, `services/brain-viewer.service`, `docs/brain-viewer.md`, `tests/test_brain_viewer_relay_delivery.py`; matched stack skills none; reason Starlette/Uvicorn loopback service bug fix with no FastAPI/Flask/frontend framework migration. Base gate is `rtk test` plus `lint_task_file`.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Incomplete SSE wake-up can still hang Uvicorn shutdown until systemd SIGKILLs the process, and a missed `--with httpx` keeps the user unit crash-looping after restart.
- **Rollback plan:** Revert `services/brain-viewer.service`, `brain-viewer/server.py`, `docs/brain-viewer.md`, the new tests, and the living-doc updates. Host drop-in cleanup stays outside this repo task.

---

## Execution Log & Reasoning

- Validation: AGENTS.md and referenced specs exist. Memory search for brain-viewer shutdown/httpx returned no shards. Mode is manual. No rule violation.
- Step 1: Created the backlog file, `schedule_tasks` wrote Estimate `1.5h` and Deadline `2026-12-27`, and `claim_next` moved the file to `tasks/in-progress/`.
- Assumption A1: `claim_next` left `**File:**` on the backlog path and `**Status:** backlog`, so both headers were corrected by hand to the in-progress path and `in-progress`.
- Pre-edit impact: scoped graph rebuild was complete. `sse_events` and `lifespan` are contained only by `brain-viewer/server.py`. `app.state.hub` is already assigned after Starlette construction.
- Step 2 RED: appended the three offline tests. Unit/docs and shutdown tests failed for the missing `httpx` flag and missing `shutdown_event`.
- Assumption A2: stock `httpx.ASGITransport` buffers the full SSE body until the generator ends, so the shutdown test arms `shutdown_event` after the hub subscriber appears, then asserts the completed body contains the initial `retry` and `ping` frames inside 1.5s.
- Steps 3-5: Unit ExecStart now includes `--with 'httpx>=0.27'` and `TimeoutStopSec=10`. `sse_events` races `queue.get()` against `shutdown_event.wait()`, cancels unfinished wait tasks, and unsubscribes in `finally`. Lifespan clears the event on entry and sets it as the first `finally` line. Uvicorn uses `timeout_graceful_shutdown=5`. Docs launch flags include `httpx`, and the cutover snippet uses DSP guards with zero `2>/dev/null`.
- Step 6: Updated `brain-viewer/{README,DECISIONS}.md` (ADR-022), `docs/README.md`, `tests/{README,DECISIONS}.md` (ADR-014), and `CHANGELOG.md` under `## [Unreleased]` `### Fixed`.
- Step 7: Compile, `rtk test` suite, and docs-sync all exited 0. Index was empty before QA transition.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 6cdc6be..d1feb68 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -28,6 +28,10 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 - **Task 510 — Prompt and executor upgrades (`v9.105.0`) (2026-12-27):** grounded Phase 1.5 brainstorming now emits the winning Step 3 Markdown Blueprint in the same turn, Step 0.7 and `prompt-refactor` normalize voice-to-text disfluencies, backtracking, and canonical technical tokens, every executor copy enforces always-English replies plus standalone approval-literal bypass, and bounded semantic emoji plus an OpenUI Visual Composition Playbook replace the blanket prose ban while approval and machine-channel guards stay strict. Regenerated both system prompts, 8 stage artifacts, and all 8 harness bundles.

+### Fixed
+
+- **Task 513 — Brain viewer httpx unit dependency and graceful SSE shutdown (2026-12-27):** `services/brain-viewer.service` and `docs/brain-viewer.md` now pass `--with 'httpx>=0.27'`. The user unit sets `TimeoutStopSec=10`. Open `/api/events` streams wake on `shutdown_event` and Uvicorn stops with `timeout_graceful_shutdown=5`. The offline cutover snippet uses `set -euo pipefail` and `systemctl --user is-active --quiet` / `is-enabled --quiet` guards. Offline tests cover launch-dependency parity, prompt SSE unsubscribe, and `cogntive:agent` tmux pointer delivery.
+
 ## [9.104.2] - 2026-12-25

 ### Added
diff --git a/brain-viewer/DECISIONS.md b/brain-viewer/DECISIONS.md
index c4b9dc5..dd6fad5 100644
--- a/brain-viewer/DECISIONS.md
+++ b/brain-viewer/DECISIONS.md
@@ -1,5 +1,14 @@
 # Decisions: mcp-brain-viewer

+## [2026-12-27] ADR-022: httpx launch dependency and graceful SSE shutdown
+
+- **Context:** `telegram_notifier.py` imports `httpx`, but the user unit and operator launch command omitted that package, so a restart crash-looped on import. Open `/api/events` streams also blocked on a 10-second ping wait, so systemd reached its default stop timeout and SIGKILLed the process before lifespan cleanup.
+- **Decision:** Add `--with 'httpx>=0.27'` to `services/brain-viewer.service` and `docs/brain-viewer.md`. Set `TimeoutStopSec=10` on the unit and `timeout_graceful_shutdown=5` on Uvicorn. Create `shutdown_event` in `create_app`, expose it on `app.state`, wake every SSE waiter from the first line of lifespan `finally`, and race `queue.get()` against that event so streams unsubscribe without waiting for the ping timeout.
+- **Consequences:** A restarted viewer can import Telegram delivery. Stop exits open SSE streams promptly and stays inside the 10-second unit budget. Offline tests pin dependency parity, prompt SSE unsubscribe, and `cogntive:agent` tmux pointer delivery.
+- **Rollback:** Revert the unit, server shutdown path, operator docs, and the new regression tests.
+
+<!-- provenance: tasks/in-progress/513-brain-viewer-httpx-unit-and-graceful-sse-shutdown.md -->
+
 ## [2026-12-27] ADR-021: SafeTmuxPointerDelivery, Auto-Loop Pause/Spin Guard, and Least-Privilege Telegram Gate Alerts

 - **Context:** ADR-020 left Hands XML in a `0600` inbox file and required the operator to paste the trigger pointer. Auto relay loops could keep exporting hotfix XML, and Human-Gate turns had no opt-in operator ping outside the browser.
diff --git a/brain-viewer/README.md b/brain-viewer/README.md
index 45e58db..dafb7fa 100644
--- a/brain-viewer/README.md
+++ b/brain-viewer/README.md
@@ -4,7 +4,7 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero

 ## Files

-- `server.py` — Authenticated Starlette HTTP + SSE server on `127.0.0.1:8110`: PBKDF2 login against `planner-users.json`, WAL-safe `_default_db_path()` (`BRAIN_VIEWER_DB_PATH` -> `~/.local/state/brain-viewer/acp-chat.sqlite` -> legacy `~/.local/state/mcp-brain-viewer/acp-chat.sqlite` fallback), `/api/harnesses`, `/api/sessions` CRUD + `PATCH /api/sessions/{id}` (rename/pin/archive plus `project_root` / `project_slug` / `relay_mode` / `hands_target` / `force_rebind` binding) + `GET /api/sessions/{id}` (default `20` latest messages with `has_more`/`oldest_seq`/`total_messages` + optional `limit`/`before_seq`/`after_seq`) + `GET /api/sessions/{id}/messages` cursor pagination + `commands` surfacing, async `202 Accepted` `/api/sessions/{id}/prompt` (returns `turn_id`, persists `sender`/`gate_state`/`xml_count`, with `409` overlap guard, strict `_validate_attachments` using `normalize_media_mime` for codec-parameterized audio MIME types + base64 + server-byte validation + `transcode` bool flag, capability fast-fail before transcoding/persistence, pre-persist FFmpeg audio normalization via `audio.py`, slash-command auto-title guard, and `in_flight`/`pending` snapshot including `status`), `/api/sessions/{id}/config`, `/api/sessions/{id}/cancel`, and `/api/events` SSE (`retry: 2000`, `10s` ping heartbeat, immediate `commands` replay, 50ms `chunk`/`thought` burst coalescing up to `4096` chars with strict non-chunk ordering, per-frame `_require_auth` check (cookie or loopback Bearer with `read` scope), `status`, `commands`, `chunk`, `thought`, `config`, `done`, `turn_error`, `relay_gate`, `relay_state`, `relay_handoff`). API v2 adds cookie-only `/api/tokens` (`GET`/`POST`/`DELETE`, `X-Requested-With: brain-viewer`), `GET /api/projects`, `GET /api/projects/resolve`, `GET /api/sessions/{id}/turns/{turn_id}`, `GET /api/sessions/{id}/messages/{message_id}`, `GET /api/sessions/{id}/relay`, `POST /api/sessions/{id}/relay/export`, `POST /api/sessions/{id}/relay/ack`, `POST /api/sessions/{id}/relay/pause`, and `POST /api/sessions/{id}/relay/resume`. Pause blocks Bearer export with `409` and suppresses Manager-turn auto-delivery. Auto mode caps hotfix exports at 3 rounds. Three identical trailing `diff_hash` values on ack trip a spin pause. Approved Manager turns in `assisted` or `auto` auto-deliver eligible Hands XML. Opt-in Telegram gate pings use `BRAIN_VIEWER_TELEGRAM_BOT_TOKEN`, `BRAIN_VIEWER_TELEGRAM_CHAT_ID`, and optional `BRAIN_VIEWER_TELEGRAM_THREAD_ID`. Cookie-authenticated `POST`/`PATCH`/`DELETE` routes enforce same-origin CSRF (`Origin`/`Sec-Fetch-Site`); token and relay mutations also require `X-Requested-With: brain-viewer`. Bearer tokens are loopback-direct only and reject forwarded proxy headers with `403`. CLI `--create-token <label>` mints a `bv_tok_` token (`--token-scopes`, `--token-user`, `--out-file`) and exits without starting Uvicorn. Pure-ASGI security headers (`script-src 'self' https://cdn.jsdelivr.net`, `style-src 'self' 'unsafe-inline' https://fonts.googleapis.com`, `font-src 'self' data: https://fonts.gstatic.com`, `media-src 'self' blob:`, `worker-src 'self'`, HSTS on effective HTTPS); zero-cache `GET /sw.js` with `Service-Worker-Allowed: /`; `Cache-Control: no-store` on HTML/static assets; loopback bind guard in `main()`.
+- `server.py` — Authenticated Starlette HTTP + SSE server on `127.0.0.1:8110`: PBKDF2 login against `planner-users.json`, WAL-safe `_default_db_path()` (`BRAIN_VIEWER_DB_PATH` -> `~/.local/state/brain-viewer/acp-chat.sqlite` -> legacy `~/.local/state/mcp-brain-viewer/acp-chat.sqlite` fallback), `/api/harnesses`, `/api/sessions` CRUD + `PATCH /api/sessions/{id}` (rename/pin/archive plus `project_root` / `project_slug` / `relay_mode` / `hands_target` / `force_rebind` binding) + `GET /api/sessions/{id}` (default `20` latest messages with `has_more`/`oldest_seq`/`total_messages` + optional `limit`/`before_seq`/`after_seq`) + `GET /api/sessions/{id}/messages` cursor pagination + `commands` surfacing, async `202 Accepted` `/api/sessions/{id}/prompt` (returns `turn_id`, persists `sender`/`gate_state`/`xml_count`, with `409` overlap guard, strict `_validate_attachments` using `normalize_media_mime` for codec-parameterized audio MIME types + base64 + server-byte validation + `transcode` bool flag, capability fast-fail before transcoding/persistence, pre-persist FFmpeg audio normalization via `audio.py`, slash-command auto-title guard, and `in_flight`/`pending` snapshot including `status`), `/api/sessions/{id}/config`, `/api/sessions/{id}/cancel`, and `/api/events` SSE (`retry: 2000`, `10s` ping heartbeat, immediate `commands` replay, 50ms `chunk`/`thought` burst coalescing up to `4096` chars with strict non-chunk ordering, per-frame `_require_auth` check (cookie or loopback Bearer with `read` scope), `status`, `commands`, `chunk`, `thought`, `config`, `done`, `turn_error`, `relay_gate`, `relay_state`, `relay_handoff`). Open SSE streams race the hub queue against `shutdown_event` and exit as soon as lifespan sets that event, then Uvicorn stops with `timeout_graceful_shutdown=5`. API v2 adds cookie-only `/api/tokens` (`GET`/`POST`/`DELETE`, `X-Requested-With: brain-viewer`), `GET /api/projects`, `GET /api/projects/resolve`, `GET /api/sessions/{id}/turns/{turn_id}`, `GET /api/sessions/{id}/messages/{message_id}`, `GET /api/sessions/{id}/relay`, `POST /api/sessions/{id}/relay/export`, `POST /api/sessions/{id}/relay/ack`, `POST /api/sessions/{id}/relay/pause`, and `POST /api/sessions/{id}/relay/resume`. Pause blocks Bearer export with `409` and suppresses Manager-turn auto-delivery. Auto mode caps hotfix exports at 3 rounds. Three identical trailing `diff_hash` values on ack trip a spin pause. Approved Manager turns in `assisted` or `auto` auto-deliver eligible Hands XML. Opt-in Telegram gate pings use `BRAIN_VIEWER_TELEGRAM_BOT_TOKEN`, `BRAIN_VIEWER_TELEGRAM_CHAT_ID`, and optional `BRAIN_VIEWER_TELEGRAM_THREAD_ID`. Cookie-authenticated `POST`/`PATCH`/`DELETE` routes enforce same-origin CSRF (`Origin`/`Sec-Fetch-Site`); token and relay mutations also require `X-Requested-With: brain-viewer`. Bearer tokens are loopback-direct only and reject forwarded proxy headers with `403`. CLI `--create-token <label>` mints a `bv_tok_` token (`--token-scopes`, `--token-user`, `--out-file`) and exits without starting Uvicorn. Pure-ASGI security headers (`script-src 'self' https://cdn.jsdelivr.net`, `style-src 'self' 'unsafe-inline' https://fonts.googleapis.com`, `font-src 'self' data: https://fonts.gstatic.com`, `media-src 'self' blob:`, `worker-src 'self'`, HSTS on effective HTTPS); zero-cache `GET /sw.js` with `Service-Worker-Allowed: /`; `Cache-Control: no-store` on HTML/static assets; loopback bind guard in `main()`.
 - `audio.py` — Bounded async FFmpeg audio normalization (`AudioTranscoder`, `AudioTranscodeError`, `normalize_media_mime`, `detect_audio_demuxer`, `resolve_ffmpeg_bin`): converts browser `MediaRecorder` captures (`audio/webm;codecs=opus`, `audio/ogg;codecs=opus`, `audio/mp4`) and non-canonical audio containers into canonical `audio/wav` (24 kHz mono PCM16, or `BRAIN_VIEWER_AUDIO_FORMAT=mp3` for 192 kbps MP3) with fixed argv (no `shell=True`), `-protocol_whitelist file` + magic-byte demuxer allowlisting before `-i`, `-map 0:a:0 -vn -sn -dn -t 200` anti-bomb cap, `15s` timeout + SIGKILL, bounded `asyncio.Semaphore(2)`, `10 MiB` / `10.5 MB` size bounds, private `TemporaryDirectory` cleanup, and canonical pass-through when `transcode=False`.
 - `acp_bridge.py` — Official `agent-client-protocol` stdio client (`AcpBridgeManager`, `BrainAcpClient`) that fails closed when `opencode`, `gemini`, or `grok` zero-tool profiles are missing, uses `session_cwd_builder` so the Grok session cwd is `brain-profile` and sets `GROK_CURSOR_MCPS_ENABLED`, `GROK_CURSOR_RULES_ENABLED`, `GROK_CURSOR_SKILLS_ENABLED`, and `GROK_CURSOR_AGENTS_ENABLED` to `0`, denies all tool/permission/file/terminal requests, passes `mcp_servers=[]`, re-applies per-session `selected_config` (`model`, `thought_level`, etc.) on reopen, injects `ACP_CHAT_OPENUI_PREFERENCE` on the first non-slash turn and compact `ACP_CHAT_OPENUI_REMINDER` on follow-ups (bypassed on `/` slash commands), captures `AvailableCommandsUpdate` slash commands, `prompt_capabilities` (`image`, `audio`, including non-Pydantic fallback), and real `agent_info` / `UsageUpdate` / `PromptResponse.usage` / `CurrentModeUpdate` telemetry (`meta`), dispatches `acp.image_block`/`acp.audio_block` when advertised, recovers dead subprocesses, suppresses `session/load` replay and Strategy C preparatory ACK chunks (`suppress_turn`), forwards `AgentMessageChunk`, `AgentThoughtChunk`, `ConfigOptionUpdate`, `commands`, `meta`, and `status` progress events, attaches `>= 4 KB` pastes as ACP `resource` blocks, splits `> 64 KiB` pastes via `_chunk_utf8_text`, and packs `> 128 KiB` payloads across preparatory Strategy C turns (`MAX_SINGLE_TURN_PASTE_BYTES`).
 - `store.py` — SQLite WAL store for `chat_sessions` (including `selected_config_json`, `meta_json`, `pinned`, `archived`, schema-v2 `project_root` / `project_slug` / `relay_mode` / `hands_target_json`, schema-v3 `relay_paused` / `relay_pause_reason` / `auto_hotfix_rounds` / `last_diff_hashes_json`, and 1-to-1 active `project_root` via `idx_chat_sessions_active_project_root`, with idempotent `_migrate_schema()`), `chat_messages` (with paste chip metadata, `sender` / `gate_state` / `xml_count`, and `list_messages_page` cursor pagination over `idx_chat_messages_session_seq`), auth `sessions` (with read-only `get_session` opening a write transaction only when evicting an expired row), `api_tokens` (hashed Bearer tokens, scopes, throttled `last_used_at`, revoke), `relay_turns`, and `relay_handoffs`. Binding a second active session to the same `project_root` raises `ProjectBindingConflictError` unless `force_rebind=True`.
@@ -23,6 +23,7 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero
 - **Auth fails closed:** Missing `planner-users.json` or `auth_enabled: false` rejects every login, and disabling a user revokes live cookies, Bearer tokens whose `created_by` is inactive, and SSE streams immediately. Cookie mutations require same-origin CSRF. Loopback Bearer tokens fail closed on forwarded proxy headers, missing scopes, and revocation. Implementation and closure XML export fail closed without the exact Manager approval literals.
 - **Relay inbox isolation:** `tasks/.relay/` is gitignored. Inbox writes refuse symlink path components, stay under the bound `project_root`, and never auto-execute Hands XML from the chat UI. tmux delivery pastes only the one-line inbox pointer after pane verification, and degrades to `inbox_fallback` instead of typing raw XML.
 - **No MCP surface:** `/mcp` returns `404`. Automated Brain turns exist only via `brain_turn` when `COGNITIVE_MODE=automatic`.
+- **Launch dependencies and stop budget:** `uv run` and `services/brain-viewer.service` must pass `--with 'httpx>=0.27'` because `telegram_notifier.py` imports `httpx`. The user unit sets `TimeoutStopSec=10` so systemd waits for the graceful SSE stop instead of the default stop timeout.

 ## UI Notes

diff --git a/brain-viewer/server.py b/brain-viewer/server.py
index 9cfa61e..635192f 100644
--- a/brain-viewer/server.py
+++ b/brain-viewer/server.py
@@ -331,6 +331,8 @@ def create_app(
     notifier = telegram_notifier or BotApiTelegramNotifier(clock=live_clock)
     active_turns: dict[str, asyncio.Task] = {}
     bg_tasks: set[asyncio.Task] = set()
+    # Lifespan sets this event so open SSE streams exit before Uvicorn's stop timeout.
+    shutdown_event = asyncio.Event()

     def _publish_relay_state(sess: dict[str, Any] | None) -> None:
         """Publish the current pause and loop fields for one session."""
@@ -1387,6 +1389,7 @@ def create_app(
         return JSONResponse({"ok": True, "cancelled": cancelled})

     async def sse_events(request: Request) -> StreamingResponse | JSONResponse:
+        """Stream authenticated SSE events until logout, revoke, or process shutdown."""
         _principal, auth_err = _require_auth(request, scope="read")
         if auth_err is not None:
             payload = {"error": "unauthorized"}
@@ -1403,6 +1406,7 @@ def create_app(
         queue = hub.subscribe(session_filter)

         async def stream():
+            """Yield SSE frames and return as soon as shutdown_event is set."""
             pending_item: tuple[str, dict] | None = None
             try:
                 yield "retry: 2000\n\n"
@@ -1418,21 +1422,38 @@ def create_app(
                             f"data: {json.dumps({'session_id': session_filter, 'commands': initial_cmds})}\n\n"
                         )
                 loop = asyncio.get_running_loop()
-                while True:
+                while not shutdown_event.is_set():
                     if pending_item is not None:
                         event_name, payload = pending_item
                         pending_item = None
                     else:
+                        # Race the hub queue against process shutdown so an idle
+                        # stream does not sit on the 10s ping timeout during stop.
+                        queue_task = asyncio.create_task(queue.get())
+                        shutdown_task = asyncio.create_task(shutdown_event.wait())
+                        done: set[asyncio.Task] = set()
                         try:
-                            event_name, payload = await asyncio.wait_for(
-                                queue.get(), timeout=10.0
+                            done, _pending = await asyncio.wait(
+                                {queue_task, shutdown_task},
+                                timeout=10.0,
+                                return_when=asyncio.FIRST_COMPLETED,
                             )
-                        except asyncio.TimeoutError:
+                        finally:
+                            for task in (queue_task, shutdown_task):
+                                if not task.done():
+                                    task.cancel()
+                            await asyncio.gather(
+                                queue_task, shutdown_task, return_exceptions=True
+                            )
+                        if shutdown_event.is_set():
+                            break
+                        if queue_task not in done:
                             live, live_err = _require_auth(request, scope="read")
                             if live_err is not None or live is None:
                                 break
                             yield "event: ping\ndata: {}\n\n"
                             continue
+                        event_name, payload = queue_task.result()

                     # Coalesce rapid same-session chunk/thought bursts within 50ms so high-rate
                     # token streams do not flood the event loop or browser main thread.
@@ -1441,7 +1462,10 @@ def create_app(
                         merged_len = len(merged_parts[0])
                         target_sid = payload.get("session_id")
                         deadline = loop.time() + SSE_COALESCE_WINDOW_S
-                        while merged_len < SSE_COALESCE_MAX_CHARS:
+                        while (
+                            merged_len < SSE_COALESCE_MAX_CHARS
+                            and not shutdown_event.is_set()
+                        ):
                             remaining = deadline - loop.time()
                             if remaining <= 0:
                                 break
@@ -1846,9 +1870,13 @@ def create_app(

     @asynccontextmanager
     async def lifespan(_app: Starlette):
+        """Start a clean shutdown event and wake SSE streams before teardown."""
+        shutdown_event.clear()
         try:
             yield
         finally:
+            # Wake every open /api/events stream before cancelling turns or closing the store.
+            shutdown_event.set()
             tasks = list(active_turns.values()) + list(bg_tasks)
             for task in tasks:
                 task.cancel()
@@ -1920,6 +1948,7 @@ def create_app(
     )
     app.state.store = store
     app.state.hub = hub
+    app.state.shutdown_event = shutdown_event
     app.state.acp_bridge = acp_bridge
     app.state.user_store = user_store
     app.state.active_turns = active_turns
@@ -2035,7 +2064,13 @@ def main() -> None:
         users_path=args.users_path,
         secure_cookies=args.secure_cookies,
     )
-    uvicorn.run(app, host=args.host, port=args.port, log_level="info")
+    uvicorn.run(
+        app,
+        host=args.host,
+        port=args.port,
+        log_level="info",
+        timeout_graceful_shutdown=5,
+    )


 if __name__ == "__main__":
diff --git a/docs/README.md b/docs/README.md
index f46f6a2..4f10ca8 100644
--- a/docs/README.md
+++ b/docs/README.md
@@ -9,7 +9,7 @@ Human-readable spec hub for conventions, architecture-adjacent guides, service t
 - `conventions.md` — Syntax, naming, file boundaries, and automation patterns (bound spec).
 - `architecture.md` — Repository topology for Manual, Automatic, and Relay modes and the prompt assembly pipeline.
 - `data_model.md` — Kanban task file schema, session transcripts, brain outputs, goal state, and memory shards.
-- `brain-viewer.md` — Brain ACP Chat (`brain-viewer/`) operator guide (auth, CDN-first fonts, Auto-RTL prose, voice recording + FFmpeg, Focus/Fullscreen, inline commenting).
+- `brain-viewer.md` — Brain ACP Chat (`brain-viewer/`) operator guide (auth, `httpx` launch flag, graceful SSE stop, CDN-first fonts, Auto-RTL prose, voice recording + FFmpeg, Focus/Fullscreen, inline commenting).
 - `code-server.md` — Browser IDE (`code-server`) setup, `systemd --user` unit, SSH/Cloudflare tunnel, and side-by-side Hands workflow.
 - `antigravity.md` — Antigravity as a Hands: plugin contents, native replacements for OpenCode plugins, install steps.
 - `cursor.md` — Cursor / Grok Build as a Hands: plugin bundle, `~/.cursor/` global setup, permissions, `grok` migration path.
diff --git a/docs/brain-viewer.md b/docs/brain-viewer.md
index 454c976..4e0d346 100644
--- a/docs/brain-viewer.md
+++ b/docs/brain-viewer.md
@@ -5,7 +5,7 @@
 ## Run

 ```bash
-uv run --with 'agent-client-protocol>=0.6,<1.0' --with 'starlette>=0.40' --with 'uvicorn>=0.30' python brain-viewer/server.py --host 127.0.0.1 --port 8110 --secure-cookies
+uv run --with 'agent-client-protocol>=0.6,<1.0' --with 'httpx>=0.27' --with 'starlette>=0.40' --with 'uvicorn>=0.30' python brain-viewer/server.py --host 127.0.0.1 --port 8110 --secure-cookies
 ```

 Production runs via `services/brain-viewer.service` (user unit). Canonical state lives at `~/.local/state/brain-viewer/acp-chat.sqlite`. When only the legacy `~/.local/state/mcp-brain-viewer/acp-chat.sqlite` exists, `_default_db_path()` falls back to it automatically without dropping uncheckpointed WAL history.
@@ -13,8 +13,13 @@ Production runs via `services/brain-viewer.service` (user unit). Canonical state
 Offline host cutover for existing installations:

 ```bash
-systemctl --user stop mcp-brain-viewer.service 2>/dev/null || true
-systemctl --user disable mcp-brain-viewer.service 2>/dev/null || true
+set -euo pipefail
+if systemctl --user is-active --quiet mcp-brain-viewer.service; then
+  systemctl --user stop mcp-brain-viewer.service
+fi
+if systemctl --user is-enabled --quiet mcp-brain-viewer.service; then
+  systemctl --user disable mcp-brain-viewer.service
+fi
 rm -f ~/.config/systemd/user/mcp-brain-viewer.service
 mkdir -p ~/.local/state
 mv ~/.local/state/mcp-brain-viewer ~/.local/state/brain-viewer
diff --git a/services/brain-viewer.service b/services/brain-viewer.service
index 72d80b0..ca0b429 100644
--- a/services/brain-viewer.service
+++ b/services/brain-viewer.service
@@ -7,9 +7,10 @@ Wants=network-online.target
 Type=simple
 WorkingDirectory=%h/cognitive-lead-hq
 Environment=PATH=%h/.local/bin:%h/.opencode/bin:%h/.nvm/versions/node/v26.13.1/bin:/usr/local/bin:/usr/bin:/bin
-ExecStart=%h/.local/bin/uv run --with 'agent-client-protocol>=0.6,<1.0' --with 'starlette>=0.40' --with 'uvicorn>=0.30' python brain-viewer/server.py --host 127.0.0.1 --port 8110 --secure-cookies
+ExecStart=%h/.local/bin/uv run --with 'agent-client-protocol>=0.6,<1.0' --with 'httpx>=0.27' --with 'starlette>=0.40' --with 'uvicorn>=0.30' python brain-viewer/server.py --host 127.0.0.1 --port 8110 --secure-cookies
 Restart=on-failure
 RestartSec=3
+TimeoutStopSec=10

 [Install]
 WantedBy=default.target
diff --git a/tests/DECISIONS.md b/tests/DECISIONS.md
index 385a8c8..3ae8727 100644
--- a/tests/DECISIONS.md
+++ b/tests/DECISIONS.md
@@ -104,3 +104,12 @@
 - **Rollback:** Remove the new sensor suite and contract assertions, then restore the previous version pins and 16-tool registry.

 <!-- provenance: tasks/in-progress/512-passive-friction-sensor-and-hq-exporter.md -->
+
+## [2026-12-27] ADR-014: Pin brain-viewer launch-dependency parity and prompt SSE shutdown
+
+- **Context:** The Brain ACP Chat user unit could omit a third-party import such as `httpx`, and open `/api/events` streams could ignore process shutdown until the ping timeout.
+- **Decision:** Add offline tests in `tests/test_brain_viewer_relay_delivery.py` that AST-scan `brain-viewer/*.py` imports against the unit `ExecStart` and docs `uv run` flags, require `TimeoutStopSec=10` and `timeout_graceful_shutdown=5`, reject `2>/dev/null` in the operator guide, assert an open SSE stream finishes within 1.5s after `shutdown_event` with zero hub subscribers, and accept the live `cogntive:agent` tmux pane.
+- **Consequences:** A missing launch dependency, a shutdown hang, or a refused Cursor Hands pane fails offline.
+- **Rollback:** Remove the three regression tests and restore the previous unit, server, and docs launch lines.
+
+<!-- provenance: tasks/in-progress/513-brain-viewer-httpx-unit-and-graceful-sse-shutdown.md -->
diff --git a/tests/README.md b/tests/README.md
index 0a894cd..7c21401 100644
--- a/tests/README.md
+++ b/tests/README.md
@@ -16,6 +16,7 @@ Offline-only verification suite for the HQ platform: Brain Bridge turns, capabil
 - `test_executor_recovery_gate.py` — Pins mandatory recovery for omitted, truncated, and Brain-pointered output.
 - `test_brain_orchestration_skill.py` — Pins Brain participants, seats, stages, gates, and portable authority wording.
 - `test_brain_relay_v2.py` — Clean-room relay client: loopback guards, export provenance, `RELAY_PAUSED` split, and `Handoff-ID:` ack spin guard.
+- `test_brain_viewer_relay_delivery.py` — Safe tmux pointer delivery, pause/spin guards, Telegram gates, AST launch-dependency parity, prompt SSE shutdown, and `cogntive:agent` pane acceptance.
 - `test_stage_prompts.py` — Stage routing, runtime freshness fallback, assembler freshness gate, and release ordering.
 - `test_session_lifecycle.py` / `test_loop_guard.py` — Session ledger lifecycle and spin-guard hashing.
 - `test_mcp_servers.py` / `test_skill_registry.py` / `test_input_validation_pipeline.py` — Server contracts, registry, input pipeline.
diff --git a/tests/test_brain_viewer_relay_delivery.py b/tests/test_brain_viewer_relay_delivery.py
index cf7b557..0faa37f 100644
--- a/tests/test_brain_viewer_relay_delivery.py
+++ b/tests/test_brain_viewer_relay_delivery.py
@@ -1379,3 +1379,151 @@ def test_node_viewer_js_v19_pause_driver_window_and_sse() -> None:
     res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
     assert res.returncode == 0, res.stderr + res.stdout
     assert "VIEWER_V19_OK" in res.stdout
+
+
+def test_brain_viewer_service_unit_and_docs_cover_all_third_party_imports() -> None:
+    """Fail if the user unit or operator docs omit a third-party launch dependency."""
+    import ast
+
+    viewer_files = sorted(VIEWER_DIR.glob("*.py"))
+    local_stems = {path.stem for path in viewer_files}
+    imported_roots: set[str] = set()
+    for path in viewer_files:
+        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
+        for node in tree.body:
+            if isinstance(node, ast.Import):
+                for alias in node.names:
+                    imported_roots.add(alias.name.split(".", 1)[0])
+            elif isinstance(node, ast.ImportFrom) and node.module:
+                imported_roots.add(node.module.split(".", 1)[0])
+
+    third_party = sorted(
+        name
+        for name in imported_roots
+        if name not in sys.stdlib_module_names and name not in local_stems
+    )
+    dist_map = {
+        "acp": "agent-client-protocol",
+        "httpx": "httpx",
+        "starlette": "starlette",
+        "uvicorn": "uvicorn",
+    }
+    unmapped = [name for name in third_party if name not in dist_map]
+    assert not unmapped, f"unmapped third-party imports: {unmapped}"
+    required = [dist_map[name] for name in third_party]
+
+    unit_text = (ROOT / "services" / "brain-viewer.service").read_text(encoding="utf-8")
+    docs_text = (ROOT / "docs" / "brain-viewer.md").read_text(encoding="utf-8")
+    exec_start = next(
+        line for line in unit_text.splitlines() if line.startswith("ExecStart=")
+    )
+    uv_run = next(line for line in docs_text.splitlines() if line.startswith("uv run "))
+    for pkg in required:
+        needle = f"--with '{pkg}"
+        assert needle in exec_start, f"{pkg} missing from unit ExecStart"
+        assert needle in uv_run, f"{pkg} missing from docs uv run command"
+
+    assert "TimeoutStopSec=10" in unit_text
+    server_text = (VIEWER_DIR / "server.py").read_text(encoding="utf-8")
+    assert "timeout_graceful_shutdown=5" in server_text
+    assert "2>/dev/null" not in docs_text
+
+
+def test_sse_events_exits_promptly_and_unsubscribes_on_shutdown_event(
+    tmp_path: Path,
+) -> None:
+    """Open SSE streams must finish within 1.5s after shutdown_event is set."""
+    import httpx
+    import test_brain_viewer as viewer_tests
+
+    viewer_tests._load_viewer_modules()
+    users_path = viewer_tests._write_users(tmp_path)
+    from server import create_app
+
+    app = create_app(db_path=tmp_path / "chat.sqlite", users_path=users_path)
+    assert isinstance(app.state.shutdown_event, asyncio.Event)
+
+    async def _run() -> None:
+        transport = httpx.ASGITransport(app=app)
+        async with app.router.lifespan_context(app):
+            async with httpx.AsyncClient(
+                transport=transport, base_url="http://127.0.0.1:8110"
+            ) as client:
+                login = await client.post(
+                    "/api/login",
+                    json={"username": "admin", "password": "secret-pass"},
+                )
+                assert login.status_code == 200, login.text
+                created = await client.post(
+                    "/api/tokens",
+                    json={"label": "sse-read", "scopes": ["read"]},
+                    headers={"X-Requested-With": "brain-viewer"},
+                )
+                assert created.status_code == 201, created.text
+                token = created.json()["token"]
+
+                async def _consume() -> str:
+                    chunks: list[str] = []
+                    async with client.stream(
+                        "GET",
+                        "/api/events",
+                        headers={"Authorization": f"Bearer {token}"},
+                    ) as response:
+                        assert response.status_code == 200, response.text
+                        async for piece in response.aiter_text():
+                            chunks.append(piece)
+                    return "".join(chunks)
+
+                # httpx ASGITransport buffers the body until the generator ends,
+                # so the initial frames cannot be read before shutdown is armed.
+                consume_task = asyncio.create_task(_consume())
+                deadline = asyncio.get_running_loop().time() + 1.0
+                while app.state.hub.subscriber_count() < 1:
+                    if consume_task.done():
+                        await consume_task
+                        raise AssertionError("SSE stream ended before subscribe")
+                    if asyncio.get_running_loop().time() > deadline:
+                        consume_task.cancel()
+                        raise AssertionError("SSE stream did not subscribe")
+                    await asyncio.sleep(0)
+                app.state.shutdown_event.set()
+                body = await asyncio.wait_for(consume_task, timeout=1.5)
+                assert "retry: 2000" in body
+                assert "event: ping" in body
+                assert app.state.hub.subscriber_count() == 0
+
+    asyncio.run(_run())
+
+
+def test_safe_tmux_pointer_delivery_accepts_cogntive_agent_pane(tmp_path: Path) -> None:
+    """Live Cursor Hands topology cogntive:agent must accept a one-line pointer."""
+    from tmux_delivery import SafeTmuxPointerDelivery
+
+    root = _project(tmp_path)
+    tmux = FakeTmux()
+    tmux.panes = [
+        {
+            "session": "cogntive",
+            "window": "agent",
+            "pane_id": "%3",
+            "command": "agent",
+            "cwd": str(root.resolve()),
+        }
+    ]
+    adapter = SafeTmuxPointerDelivery(
+        tmux_runner=tmux, which_fn=lambda _name: "/usr/bin/cursor-agent"
+    )
+    delivered = _deliver(
+        adapter,
+        root,
+        tmux_session="cogntive",
+        tmux_window="agent",
+        hands_cli="cursor-hands",
+        auto_spawn=False,
+    )
+    assert delivered["delivery_mode"] == "tmux"
+    assert delivered["tmux_delivered"] is True
+    assert delivered["tmux_target"] == "cogntive:agent (%3)"
+    joined = " ".join(" ".join(call) for call in tmux.calls)
+    assert "<hands_implementation_task>" not in joined
+    assert IMPL_XML not in joined
```
<!-- END_GIT_DIFF -->

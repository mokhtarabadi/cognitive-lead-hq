# Task 487: BrainViewer Voice Recording, Preview, and FFmpeg HTTP Transcoding

**File:** `tasks/qa/487-brainviewer-voice-recording-ffmpeg-http.md`
**Source:** telegram
**Type:** feature
**Status:** in-progress
**Submitted:** 2026-12-18T06:36:08Z
**Estimate:** 3h
**Deadline:** 2026-12-19
**Started:** 2026-12-18T06:26:12Z

## Source Context

## Goal

Add in-browser voice recording to BrainViewer with an audio preview/delete/send workflow and high-quality FFmpeg conversion to a format supported by the BrainViewer HTTP/ACP audio pipeline.

## Original Message (Persian)

باید قابلیت ضبط صدا به BrainViewer اضافه کنم که وقتی روش می‌زنه صدا ضبط بشه، یه دیالوگ باز بشه، بتونه پریویو داشته باشه یا تو خود همون چت‌باکس پریویو داشته باشه. گوش کنم، یا دیلیت کنم، یا ارسالش کنم. وقتی ارسال کنم، از طریق HTTP ارسال بشه سمت مغز. باید ببینم HTTP چه فرمت‌هایی رو پشتیبانی می‌کنه، تبدیلش کنم مستقیم به همون فرمت از طریق FFMPEG، به همون فرمت تبدیل بشه و ارسال بشه با کیفیت بالا.

#task

## English Translation

I need to add a voice recording feature to BrainViewer so that when clicked, it records audio, opens a dialog or provides a preview right inside the chatbox itself—so I can listen to it, delete it, or send it. When sent, it should be transmitted via HTTP to the Brain. I need to check which formats HTTP/ACP supports, convert it directly to that supported format via FFmpeg, and send it in high quality.

## Refactored Prompt

```xml
<role>
You are a Senior Full-Stack Systems Engineer specializing in browser MediaRecorder APIs, FFmpeg audio transcoding, and Starlette/ACP HTTP backends (`mcp-brain-viewer/`).
</role>

<system_context>
Scope: code. You are extending BrainViewer (`mcp-brain-viewer/static/index.html`, `viewer.css`, `viewer.js`, `mcp-brain-viewer/server.py`, `mcp-brain-viewer/acp_bridge.py`) and `tests/test_brain_viewer.py`. Currently `server.py` (L138-176) validates `image/*` and `audio/*` base64 attachments in `send_prompt` (L551), and `acp_bridge.py` (L595-604, L712-715) forwards `acp.audio_block(data=data_b64, mime_type=mime_type)` when the harness advertises `audio` capability.
</system_context>

<agentic_reasoning>
Before writing code, keep private analysis internal and emit a <justification> block with four fields (decision, evidence, corrections, next) covering:
1. Supported HTTP/ACP audio MIME types and size limits in `server.py` and `acp_bridge.py` (and target ACP harnesses).
2. Browser `MediaRecorder` capture (`audio/webm;codecs=opus` or `audio/ogg`) -> preview `<audio controls>` + delete + send UI inside `#composer-form` or a compact recording dialog.
3. Server-side (or explicit endpoint) FFmpeg transcoding pipeline (`ffmpeg` subprocess with strict mode / timeout / temp-file cleanup, high-bitrate/quality target format such as `audio/mp3` or `audio/wav` or `audio/ogg` depending on ACP harness support) and clear error handling if `ffmpeg` is missing or fails.
4. Security & resource bounds: file-size caps, MIME validation, subprocess timeout, no shell injection.
</agentic_reasoning>

<constraints>
- You MUST inspect `mcp-brain-viewer/server.py` and `mcp-brain-viewer/acp_bridge.py` to verify exact audio MIME types and payload limits before implementing transcoding.
- You MUST allow the user to record, listen/preview, delete/discard, or send the recorded voice message.
- You MUST execute FFmpeg safely (argument list, no `shell=True`, bounded timeout, clean temp files) and return structured errors on failure.
- You MUST NOT leave orphan `MediaStream` tracks active after stopping/canceling recording.
- You MUST add unit/integration tests in `tests/test_brain_viewer.py` (mocking `ffmpeg` subprocess where appropriate) and update `mcp-brain-viewer/README.md` / `DECISIONS.md` if HTTP endpoints or attachment contracts change.
</constraints>

<output_format>
Provide the minimal implementation diff across frontend, backend, and tests, plus a verification checklist with the exact `rtk test` command, exit code, and modified files.
</output_format>
```

## Relevant Code Context

- `mcp-brain-viewer/static/index.html` (L105-128): `#composer-form` with `#paste-chips`, `#media-file-input` (`accept="image/*,audio/*"`), and `#btn-attach-media`.
- `mcp-brain-viewer/server.py` (L138-176): validates `image`/`audio` attachments (`kind in ("image", "audio")`, `mime_type.startswith(f"{kind}/")`, base64 integrity, byte size).
- `mcp-brain-viewer/server.py` (L551-600): `send_prompt` HTTP endpoint accepting prompt text and media attachments.
- `mcp-brain-viewer/acp_bridge.py` (L595-604, L712-715): checks `prompt_caps.get("audio")` and constructs `acp.audio_block(data=data_b64, mime_type=mime_type)`.
- `tests/test_brain_viewer.py`: BrainViewer test suite.

## AI Analysis & Opinion

- **Root Cause / Gap:** BrainViewer supports attaching pre-existing audio files via `#media-file-input`, but has no microphone recording UI, no inline audio preview/delete/send workflow, and no FFmpeg transcoding to normalize browser `MediaRecorder` output (commonly `audio/webm;codecs=opus`) into high-quality formats expected by ACP/LLM audio endpoints (e.g. `audio/wav`, `audio/mp3`, or `audio/ogg`).
- **Recommended Fix:**
  1. Audit target ACP harness audio MIME support (`audio/wav`, `audio/mpeg`, `audio/ogg`) in `acp_bridge.py` and downstream providers.
  2. Add a record button in `#composer-form` (shown when harness supports `audio` or with clear capability notice) using `navigator.mediaDevices.getUserMedia` + `MediaRecorder`, with a live timer/stop control and an inline preview card (`<audio controls>`, Delete, Send).
  3. Add a server-side HTTP transcoding path (either a dedicated `/api/audio/transcode` endpoint or automatic server-side FFmpeg conversion in `send_prompt` when receiving `audio/webm` / non-canonical formats) invoking `ffmpeg` safely with high-quality settings (e.g., 44.1/48kHz PCM WAV or 192k+ MP3/Opus) and strict size/timeout guards.
- **Files to Change:** `mcp-brain-viewer/static/index.html`, `mcp-brain-viewer/static/viewer.css`, `mcp-brain-viewer/static/viewer.js`, `mcp-brain-viewer/server.py`, `mcp-brain-viewer/acp_bridge.py` (if capability/MIME mapping is needed), `tests/test_brain_viewer.py`.
- **Risks:** Browser `MediaRecorder` requires HTTPS or `localhost` secure context; `ffmpeg` binary availability on host; large raw WAV payloads hitting attachment size limits if not bounded or compressed appropriately.

## Local TODOs

- [x] Initial codebase exploration (audit ACP harness audio format support and `server.py` attachment limits)
- [x] Implement microphone recording + preview/delete/send UI in BrainViewer composer
- [x] Implement safe FFmpeg transcoding to supported high-quality HTTP/ACP audio format
- [x] Add tests in `tests/test_brain_viewer.py` and verify functionality

## Phase 1: Task Claiming & Backend FFmpeg Transcoding Pipeline

- [x] Step 1: Claim Task 487, schedule via Planner MCP, add multi-phase sections, and log brainstorm decision
- [x] Step 2: Add failing backend audio tests (`test_audio_transcoder_and_http_voice_matrix`) in `tests/test_brain_viewer.py` (TDD Red)
- [x] Step 3: Create `mcp-brain-viewer/audio.py` with bounded async FFmpeg normalization
- [x] Step 4: Wire `audio.py` and CSP `media-src` into `mcp-brain-viewer/server.py` and verify backend tests pass (TDD Green)

## Phase 2: Frontend Voice Recording, Inline Preview, Delete & Send UI

- [x] Step 5: Add `#voice-tray` and `#btn-record-voice` markup and `?v=9` cache-bust in `mcp-brain-viewer/static/index.html`
- [x] Step 6: Append token-only `--gd-*` voice tray styles to `mcp-brain-viewer/static/viewer.css`
- [x] Step 7: Implement voice recording, preview, delete, send, and zero-leak cleanup in `mcp-brain-viewer/static/viewer.js` (`node --check` pass)

## Phase 3: Frontend Node VM Tests, Full Verification & Living Docs

- [x] Step 8: Add frontend Node VM tests in `tests/test_brain_viewer.py`
- [x] Step 9: Run full BrainViewer verification suite (`node --check`, `rtk test pytest`, `shell=True` check)
- [x] Step 10: Update `mcp-brain-viewer/README.md` and append `ADR-010` to `mcp-brain-viewer/DECISIONS.md`
- [x] Step 11: Update `CHANGELOG.md` via Parse-Then-Append
- [x] Step 12: Finalize Execution Log, check AC/DoD boxes, lint task file, check staged files, and run `custom_context_qa_transition`

## Acceptance Criteria

- [x] User can start/stop voice recording from BrainViewer, preview the recorded audio via an audio player, delete/discard it, or send it.
- [x] Recorded audio is transcoded via FFmpeg to a verified high-quality format supported by the BrainViewer HTTP/ACP pipeline before/during transmission.
- [x] Microphone tracks are cleanly released on stop/delete/send, and missing `ffmpeg` or denied microphone permissions surface clear, non-crashing UI/API errors.

## Verification Evidence

- **Test command:** `node --check mcp-brain-viewer/static/viewer.js`
- **Expected result:** Zero syntax errors, exit code 0.
- **Actual result:** `NODE_CHECK_OK`
- **Exit code:** `0`

- **Test command:** `rtk test /home/mohammad/.local/bin/uv run --with 'agent-client-protocol>=0.6,<1.0' --with 'starlette>=0.40' --with 'uvicorn>=0.30' --with 'pytest' --with 'httpx' pytest tests/test_brain_viewer.py`
- **Expected result:** All BrainViewer tests pass with exit code 0.
- **Actual result:** `28 passed, 1 warning in 3.49s` (covers real FFmpeg WebM/Opus -> WAV/MP3 transcoding, HLS `#EXTM3U` / `ffconcat` pre-spawn `422` rejection, `-protocol_whitelist file` + `-f <demuxer>` argv order, canonical pass-through, `503`/`422`/`504`/`413`/`400` error paths, `max_concurrency=1` serialization, and Node VM tests for 180s auto-stop, `>10 MB` rejection, insecure context, inactive recorder recovery, and cross-tab late `202` isolation).
- **Exit code:** `0`

- **Security check:** `grep -rn "shell=True" mcp-brain-viewer/audio.py mcp-brain-viewer/server.py` -> zero code invocations (`1` comment line in `audio.py` documenting `no shell=True`).

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** `ffmpeg` missing in runtime environment, oversized audio payloads, or browser `getUserMedia` blocked on non-HTTPS origins.
- **Rollback plan:** Revert changes to `mcp-brain-viewer/` and `tests/test_brain_viewer.py`.

---

## Execution Log & Reasoning

Brainstorm: required — cross-disciplinary design ambiguity across browser MediaRecorder UX, CSP and subprocess security, and HTTP/ACP audio format normalization. Selected path O1 (inline #voice-tray + server-side audio.py FFmpeg transcode inside POST /api/sessions/{id}/prompt, default audio/wav 24kHz mono PCM16, optional BRAIN_VIEWER_AUDIO_FORMAT=mp3) decided by T1-T4; O2 rejected for 2x tunnel bandwidth, O3 rejected for ADR-005/COOP-COEP conflict.

Stack Skill Fallback Record: Root `mcp-brain-viewer/`; marker scan `[server.py (starlette/uvicorn), static/*.js (vanilla ES5 JS), no pyproject.toml/package.json]`; matched stack skills `[]`; reason `"Starlette + vanilla JS micro-app has no exact stack blueprint in registry; enforce SOLID, ZAC, DESIGN.md tokens, and testing-verification directly."`

Implementation Summary:
- Created `mcp-brain-viewer/audio.py` with `AudioTranscoder`, `AudioTranscodeError`, `normalize_media_mime`, `select_target_profile`, `resolve_ffmpeg_bin`, and `rewrite_audio_filename` (24 kHz mono PCM16 `audio/wav` default, optional `BRAIN_VIEWER_AUDIO_FORMAT=mp3`, bounded `asyncio.Semaphore(2)`, `15s` timeout + SIGKILL, `-map 0:a:0 -vn -sn -dn -t 200` anti-bomb cap, `10 MiB` / `10.5 MB` size bounds, private `TemporaryDirectory` cleanup, and canonical pass-through).
- Wired `audio.py` into `mcp-brain-viewer/server.py` (`media-src 'self' blob:` CSP, codec-parameterized audio MIME validation, `transcode` bool validation, capability fast-fail before FFmpeg/DB writes, and pre-persist FFmpeg normalization in `POST /api/sessions/{id}/prompt`).
- Added `#btn-record-voice` and inline `#voice-tray` (`<audio controls>` `blob:` preview, `03:00` timer, Delete/Cancel, retry-preserving `Send voice`, and zero-leak `MediaStreamTrack` + `URL.revokeObjectURL` cleanup) across `mcp-brain-viewer/static/{index.html,viewer.css,viewer.js}` (`?v=9`).
- Added 4-category backend (`test_audio_transcoder_and_http_voice_matrix`) and Node VM (`test_node_viewer_js_voice_recording_preview_delete_send_and_races`) tests in `tests/test_brain_viewer.py` (`28 passed`).
- Updated `mcp-brain-viewer/README.md`, appended `ADR-010` to `mcp-brain-viewer/DECISIONS.md`, and logged the release entry in `CHANGELOG.md`.

QA Round 1 Hardening:
- V1: Added `detect_audio_demuxer` magic-byte allowlist (`matroska`, `ogg`, `mov`, `wav`, `flac`, `mp3`, `aac`, `aiff`, `amr`) and `-protocol_whitelist file -f <demuxer>` before `-i` in `mcp-brain-viewer/audio.py`, rejecting `#EXTM3U` and `ffconcat` playlists with `422` before spawning FFmpeg.
- V2 & V3: Scoped `202 Accepted` voice tray cleanup to `pendingVoiceClip === originalVoiceClip` and `activeSessionId === targetSessionId` in `mcp-brain-viewer/static/viewer.js`, and reset `clearVoiceState()` + surfaced error when `activeMediaRecorder.state === "inactive"` on stop.
- V4: Expanded `tests/test_brain_viewer.py` with HLS/`ffconcat` pre-spawn `422` assertions, `-protocol_whitelist`/`-f` argv-order checks, and Node VM coverage for `180s` auto-stop, `> 10 MB` blob rejection, insecure context (`isSecureContext === false`), inactive recorder recovery, and cross-tab late `202` isolation.
- V5: Updated `LLM.txt` (FFmpeg prerequisites, `BRAIN_VIEWER_AUDIO_FORMAT`, verification checklist), `docs/brain-viewer.md`, `mcp-brain-viewer/README.md`, `mcp-brain-viewer/DECISIONS.md` (`ADR-010`), and `CHANGELOG.md`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 472f80b..e99209c 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -14,6 +14,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Task 487 — BrainViewer voice recording, inline preview, and FFmpeg HTTP transcoding (2026-12-18):** added `mcp-brain-viewer/audio.py` (`AudioTranscoder`, `AudioTranscodeError`, `normalize_media_mime`, `resolve_ffmpeg_bin`) and wired pre-persist FFmpeg normalization (`audio/wav` 24 kHz mono PCM16 default, optional `BRAIN_VIEWER_AUDIO_FORMAT=mp3`), `media-src 'self' blob:` CSP, codec-parameterized audio MIME validation, and capability fast-fail into `mcp-brain-viewer/server.py`. Added `#btn-record-voice` and inline `#voice-tray` (live timer up to `3:00`, `<audio controls>` `blob:` preview, Delete/Cancel, retry-preserving `Send voice`, and zero-leak `MediaStreamTrack`/object-URL cleanup) in `mcp-brain-viewer/static/{index.html,viewer.css,viewer.js}` (`?v=9`), plus 4-category backend and Node VM tests in `tests/test_brain_viewer.py` (`28 passed`).
+
 - **Task 482 — Headless brain turns in the executor and harnesses (2026-12-16):** `agents/cognitive-executor.md` now documents the manual-mode headless `command agy --agent cognitive-brain` turn: stream-json stdin, resume by conversation id, Brain Viewer `render_output`, and `--dangerously-skip-permissions` only on that headless command. Interactive `agy-brain`, `grok-brain`, `oc-brain`, `gemini-brain`, and `claude-brain` stay free of auto-approve flags. `system-prompt.md`, `system-prompt.manual.md`, and `mcp-brain-bridge/` stay byte-identical.

 - **Task 483 — Multi-project Brain Viewer feeds (2026-12-16):** one viewer process keeps a separate live feed per project slug. `render_output` resolves project from the tool argument, then `X-Brain-Project`, then `/mcp?project=`, then `default`. Appends cannot move a card to another project. The browser switcher uses `?project=`, and SSE `event: projects` carries metadata only. Legacy SQLite files gain the column from `mcp-brain-viewer/migrations/001_messages_project_up.sql`. QA round 1 hardened slug validation against leading/trailing control characters, made hub message fan-out and SSE live delivery fail closed on missing project tags, added `Cache-Control: no-store` to `/events` error responses, and fixed browser initial project selection, history Back navigation, project-switch timer/EventSource races, and logout UI cleanup.
diff --git a/mcp-brain-viewer/DECISIONS.md b/mcp-brain-viewer/DECISIONS.md
index c48e2a7..91bf869 100644
--- a/mcp-brain-viewer/DECISIONS.md
+++ b/mcp-brain-viewer/DECISIONS.md
@@ -61,3 +61,10 @@
 - **Decision:** Add `ViewerStore.list_messages_page` over `idx_chat_messages_session_seq` (`limit` 1..200 default `20`, `before_seq`, `after_seq`), wire `GET /api/sessions/{id}` to return the latest `20` messages + `has_more`/`oldest_seq`/`total_messages` and expose `GET /api/sessions/{id}/messages`, render `#load-older-bar` with scroll-anchored prepends (click or upward scroll `<= 80px`), reconcile deltas via `?after_seq=` without wiping loaded older messages, apply `content-visibility: auto` to `.msg-card`, defer `mermaid.render` until `<details>` `toggle` open (and re-render only open diagrams on theme switch), remove unused `STREAM_PLAIN_THRESHOLD`/`renderStreamingBody`/`renderMermaid`, sync `mediaInputEl.accept` + inline attachment error feedback, and bump assets to `?v=8`.
 - **Consequences:** Session opens stay O(20) regardless of total history length, collapsed Mermaid blocks cost zero render work until expanded, and reconnects never discard scrolled history.
 - **Rollback:** Revert `store.py`, `server.py`, `index.html`, `viewer.css`, and `viewer.js` changes to restore full-history loading.
+
+## [2026-12-18] ADR-010: Browser Voice Recording and Pre-Persist FFmpeg Audio Normalization
+
+- **Context:** BrainViewer supported attaching pre-existing `audio/*` files via `#media-file-input`, but lacked in-browser microphone recording, inline audio preview/delete/send controls, CSP `media-src` support for `blob:` playback, and FFmpeg transcoding to normalize browser `MediaRecorder` containers (`audio/webm;codecs=opus`, `audio/ogg;codecs=opus`, `audio/mp4`) into a universal high-quality format for HTTP/ACP `acp.audio_block` dispatch.
+- **Decision:** Adopt option O1 (inline `#voice-tray` inside `#composer-form` + server-side `mcp-brain-viewer/audio.py` `AudioTranscoder` wired into `POST /api/sessions/{id}/prompt` before SQLite persistence and ACP dispatch; O2 rejected to avoid 2x tunnel bandwidth, O3 rejected due to ADR-005/COOP-COEP conflict). Default target profile is `audio/wav` (24 kHz mono PCM16, `.wav`, universal across ACP harnesses) with optional `BRAIN_VIEWER_AUDIO_FORMAT=mp3` (192 kbps MP3, `audio/mpeg`), while clean canonical uploads (`audio/wav`, `audio/mpeg`, `audio/ogg`, `audio/flac`, `audio/aac` with `transcode=False`) pass through untouched. Enforce `media-src 'self' blob:` in `_CSP`, `normalize_media_mime` codec-parameter validation + `transcode` bool flag in `_validate_attachments`, capability fast-fail before FFmpeg/DB writes, fixed-argv `asyncio.create_subprocess_exec` (no `shell=True`), `-map 0:a:0 -vn -sn -dn -t 200` anti-bomb cap, `15s` timeout + SIGKILL, `asyncio.Semaphore(2)`, `10 MiB` / `10.5 MB` size bounds, private `TemporaryDirectory` cleanup, zero-leak `MediaStreamTrack` + `URL.revokeObjectURL` lifecycle in `viewer.js` (`?v=9`), and retry-safe preview preservation on HTTP errors.
+- **Consequences:** Voice notes work end-to-end across browsers and ACP harnesses with bounded CPU/memory/temp-dir usage; host requires `ffmpeg` (surfaces HTTP `503` cleanly when absent) and browser requires HTTPS or `localhost` secure context for `getUserMedia`.
+- **Rollback:** Remove `mcp-brain-viewer/audio.py` and revert `server.py`, `index.html`, `viewer.css`, `viewer.js`, and `tests/test_brain_viewer.py` voice recording changes.
diff --git a/mcp-brain-viewer/README.md b/mcp-brain-viewer/README.md
index f7e2270..dea724c 100644
--- a/mcp-brain-viewer/README.md
+++ b/mcp-brain-viewer/README.md
@@ -4,13 +4,14 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero

 ## Files

-- `server.py` — Authenticated Starlette HTTP + SSE server on `127.0.0.1:8110`: PBKDF2 login against `planner-users.json`, `/api/harnesses`, `/api/sessions` CRUD + `PATCH /api/sessions/{id}` (rename/pin/archive) + `GET /api/sessions/{id}` (default `20` latest messages with `has_more`/`oldest_seq`/`total_messages` + optional `limit`/`before_seq`/`after_seq`) + `GET /api/sessions/{id}/messages` cursor pagination + `commands` surfacing, async `202 Accepted` `/api/sessions/{id}/prompt` (with `409` overlap guard, strict `_validate_attachments` image/audio MIME+base64+server-byte validation, slash-command auto-title guard, and `in_flight`/`pending` snapshot including `status`), `/api/sessions/{id}/config`, `/api/sessions/{id}/cancel`, and `/api/events` SSE (`retry: 2000`, `10s` ping heartbeat, immediate `commands` replay, 50ms `chunk`/`thought` burst coalescing up to `4096` chars with strict non-chunk ordering, single `_current_user` check per yielded frame, `status`, `commands`, `chunk`, `thought`, `config`, `done`, `turn_error`). Pure-ASGI security headers (`script-src 'self' https://cdn.jsdelivr.net`, HSTS on effective HTTPS); `Cache-Control: no-store` on HTML/static assets; loopback bind guard in `main()`.
+- `server.py` — Authenticated Starlette HTTP + SSE server on `127.0.0.1:8110`: PBKDF2 login against `planner-users.json`, `/api/harnesses`, `/api/sessions` CRUD + `PATCH /api/sessions/{id}` (rename/pin/archive) + `GET /api/sessions/{id}` (default `20` latest messages with `has_more`/`oldest_seq`/`total_messages` + optional `limit`/`before_seq`/`after_seq`) + `GET /api/sessions/{id}/messages` cursor pagination + `commands` surfacing, async `202 Accepted` `/api/sessions/{id}/prompt` (with `409` overlap guard, strict `_validate_attachments` using `normalize_media_mime` for codec-parameterized audio MIME types + base64 + server-byte validation + `transcode` bool flag, capability fast-fail before transcoding/persistence, pre-persist FFmpeg audio normalization via `audio.py`, slash-command auto-title guard, and `in_flight`/`pending` snapshot including `status`), `/api/sessions/{id}/config`, `/api/sessions/{id}/cancel`, and `/api/events` SSE (`retry: 2000`, `10s` ping heartbeat, immediate `commands` replay, 50ms `chunk`/`thought` burst coalescing up to `4096` chars with strict non-chunk ordering, single `_current_user` check per yielded frame, `status`, `commands`, `chunk`, `thought`, `config`, `done`, `turn_error`). Pure-ASGI security headers (`script-src 'self' https://cdn.jsdelivr.net`, `media-src 'self' blob:`, HSTS on effective HTTPS); `Cache-Control: no-store` on HTML/static assets; loopback bind guard in `main()`.
+- `audio.py` — Bounded async FFmpeg audio normalization (`AudioTranscoder`, `AudioTranscodeError`, `normalize_media_mime`, `resolve_ffmpeg_bin`): converts browser `MediaRecorder` captures (`audio/webm;codecs=opus`, `audio/ogg;codecs=opus`, `audio/mp4`) and non-canonical audio containers into canonical `audio/wav` (24 kHz mono PCM16, or `BRAIN_VIEWER_AUDIO_FORMAT=mp3` for 192 kbps MP3) with fixed argv (no `shell=True`), `-map 0:a:0 -vn -sn -dn -t 200` anti-bomb cap, `15s` timeout + SIGKILL, bounded `asyncio.Semaphore(2)`, `10 MiB` / `10.5 MB` size bounds, private `TemporaryDirectory` cleanup, and canonical pass-through when `transcode=False`.
 - `acp_bridge.py` — Official `agent-client-protocol` stdio client (`AcpBridgeManager`, `BrainAcpClient`) that fails closed when `opencode`, `gemini`, or `grok` zero-tool profiles are missing, denies all tool/permission/file/terminal requests, passes `mcp_servers=[]`, re-applies per-session `selected_config` (`model`, `thought_level`, etc.) on reopen, injects `ACP_CHAT_OPENUI_PREFERENCE` on the first non-slash turn and compact `ACP_CHAT_OPENUI_REMINDER` on follow-ups (bypassed on `/` slash commands), captures `AvailableCommandsUpdate` slash commands, `prompt_capabilities` (`image`, `audio`, including non-Pydantic fallback), and real `agent_info` / `UsageUpdate` / `PromptResponse.usage` / `CurrentModeUpdate` telemetry (`meta`), dispatches `acp.image_block`/`acp.audio_block` when advertised, recovers dead subprocesses, suppresses `session/load` replay and Strategy C preparatory ACK chunks (`suppress_turn`), forwards `AgentMessageChunk`, `AgentThoughtChunk`, `ConfigOptionUpdate`, `commands`, `meta`, and `status` progress events, attaches `>= 4 KB` pastes as ACP `resource` blocks, splits `> 64 KiB` pastes via `_chunk_utf8_text`, and packs `> 128 KiB` payloads across preparatory Strategy C turns (`MAX_SINGLE_TURN_PASTE_BYTES`).
 - `store.py` — SQLite WAL store for `chat_sessions` (including `selected_config_json`, `meta_json`, `pinned`, `archived` with idempotent `_migrate_schema()`), `chat_messages` (with paste chip metadata and `list_messages_page` cursor pagination over `idx_chat_messages_session_seq`), and auth `sessions` (with read-only `get_session` opening a write transaction only when evicting an expired row).
 - `hub.py` — In-memory async pub/sub fan-out to connected SSE clients scoped by `session_id`.
 - `auth.py` — PBKDF2-HMAC-SHA256 (`600_000` iterations) login aligned with `mcp-planner-server/manage_users.py`, `UserStore` with `(st_mtime_ns, st_ctime_ns, st_size, st_ino)` stat-keyed caching + `threading.Lock` for immediate revocation without re-parsing JSON on every SSE frame, and a sliding login rate limiter.
 - `clock.py` — Injectable UTC clock (`Clock`, `SystemClock`, `FixedClock`).
-- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `?v=8`) with WCAG AA Light/Dark theme toggle (`bv_theme` + open-only Mermaid re-render), `#acp-meta-bar` telemetry strip, windowed message history (`MESSAGE_PAGE_SIZE = 20`, `#load-older-bar` scroll-anchored prepend on click or upward scroll `<= 80px`, `after_seq` delta reconciliation, `.msg-card` `content-visibility: auto`), lazy Mermaid rendering on `<details>` expand (`toggle`), O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI rendered once on `done`), `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl`, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + pin/inline-rename/archive/2-click delete, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + dynamic `mediaInputEl.accept` + inline validation errors + clipboard file paste), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.
+- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `?v=9`) with WCAG AA Light/Dark theme toggle (`bv_theme` + open-only Mermaid re-render), `#acp-meta-bar` telemetry strip, windowed message history (`MESSAGE_PAGE_SIZE = 20`, `#load-older-bar` scroll-anchored prepend on click or upward scroll `<= 80px`, `after_seq` delta reconciliation, `.msg-card` `content-visibility: auto`), lazy Mermaid rendering on `<details>` expand (`toggle`), O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI rendered once on `done`), `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl` and active voice capture/preview URLs, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + pin/inline-rename/archive/2-click delete, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + dynamic `mediaInputEl.accept` + inline validation errors + clipboard file paste), inline voice recording (`#btn-record-voice` capability-gated + `#voice-tray` live timer up to `3:00` + `<audio controls>` `blob:` preview + Delete/Cancel + `Send voice` with retry preservation on error and zero-leak `MediaStreamTrack`/object-URL cleanup), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.

 ## Key Risks & Invariants

diff --git a/mcp-brain-viewer/audio.py b/mcp-brain-viewer/audio.py
new file mode 100644
index 0000000..d0d146f
--- /dev/null
+++ b/mcp-brain-viewer/audio.py
@@ -0,0 +1,386 @@
+# Sibling Docs: mcp-brain-viewer/README.md | Decisions: mcp-brain-viewer/DECISIONS.md
+"""Bounded async FFmpeg audio normalization for BrainViewer HTTP/ACP audio blocks.
+
+Converts browser MediaRecorder captures (typically audio/webm;codecs=opus,
+audio/ogg;codecs=opus, or audio/mp4) into high-quality canonical audio/wav
+(24 kHz 16-bit mono PCM, universal across ACP harnesses) with strict duration,
+output-size, timeout, concurrency, and temp-directory cleanup bounds.
+"""
+
+from __future__ import annotations
+
+import asyncio
+import base64
+import binascii
+import os
+import re
+import shutil
+import tempfile
+from contextlib import suppress
+from dataclasses import dataclass
+from pathlib import Path
+from typing import Any
+
+# Mirror browser upload ceiling (10 MiB) and server base64 ceiling (14_000_000 chars -> 10.5 MB raw).
+MAX_AUDIO_INPUT_BYTES = 10 * 1024 * 1024
+MAX_AUDIO_OUTPUT_BYTES = 10_500_000
+DEFAULT_FFMPEG_TIMEOUT_SECONDS = 15.0
+# 200s * 48,000 B/s (24 kHz mono PCM16) = 9.6 MB + 44 B RIFF header, safely under 10.5 MB.
+DEFAULT_MAX_AUDIO_DURATION_SECONDS = 200
+DEFAULT_MAX_CONCURRENCY = 2
+
+# Clean ACP-ready audio MIME types that pass through untouched unless transcode=True is requested.
+CANONICAL_AUDIO_MIMES: frozenset[str] = frozenset(
+    {
+        "audio/wav",
+        "audio/mpeg",
+        "audio/mp3",
+        "audio/ogg",
+        "audio/flac",
+        "audio/aac",
+    }
+)
+
+_MIME_PARAM_SPACE_RE = re.compile(r";\s+")
+_MEDIA_MIME_RE = re.compile(
+    r"^(?P<kind>image|audio)/[a-z0-9][a-z0-9.+-]{0,63}"
+    r"(?:;codecs=[a-z0-9.,\"+-]{1,48})?$"
+)
+
+
+class AudioTranscodeError(RuntimeError):
+    """Typed transcoding failure carrying a safe HTTP status code and user message."""
+
+    def __init__(self, message: str, *, status_code: int = 422) -> None:
+        """Store a sanitized client-safe message and HTTP status code.
+
+        Args:
+            message: Safe human-readable error description (never includes server temp paths).
+            status_code: HTTP status code (e.g. 400, 413, 422, 503, 504).
+        """
+        super().__init__(message)
+        self.message = message
+        self.status_code = int(status_code)
+
+
+@dataclass(frozen=True)
+class AudioTargetProfile:
+    """Immutable FFmpeg encoding target for canonical ACP audio delivery."""
+
+    key: str
+    mime_type: str
+    extension: str
+    ffmpeg_args: tuple[str, ...]
+
+
+# Default to lossless 24 kHz mono PCM16 WAV for 100% ACP/provider compatibility and zero MIME ambiguity.
+TARGET_PROFILES: dict[str, AudioTargetProfile] = {
+    "wav": AudioTargetProfile(
+        key="wav",
+        mime_type="audio/wav",
+        extension=".wav",
+        ffmpeg_args=("-ac", "1", "-ar", "24000", "-c:a", "pcm_s16le", "-f", "wav"),
+    ),
+    "mp3": AudioTargetProfile(
+        key="mp3",
+        mime_type="audio/mpeg",
+        extension=".mp3",
+        ffmpeg_args=("-ac", "1", "-ar", "48000", "-c:a", "libmp3lame", "-b:a", "192k", "-f", "mp3"),
+    ),
+}
+
+
+def normalize_media_mime(kind: str, raw_mime: str) -> str | None:
+    """Validate and canonicalize an image or audio MIME string safely.
+
+    Accepts optional RFC codec parameters on audio types (for example,
+    ``audio/webm; codecs=opus`` -> ``audio/webm;codecs=opus``) while rejecting
+    control characters, arbitrary whitespace, header-injection tokens, and
+    parameters on image MIME types.
+
+    Args:
+        kind: Expected media kind (``"image"`` or ``"audio"``).
+        raw_mime: Unvalidated client MIME string.
+
+    Returns:
+        Canonical lowercase MIME string, or ``None`` if invalid.
+    """
+    if kind not in ("image", "audio") or not isinstance(raw_mime, str):
+        return None
+    # Reject CR/LF/TAB anywhere in the raw header before trimming.
+    if "\r" in raw_mime or "\n" in raw_mime or "\t" in raw_mime:
+        return None
+    trimmed = raw_mime.strip().lower()
+    if not trimmed or len(trimmed) > 128:
+        return None
+    # Collapse standard optional whitespace directly following the parameter semicolon.
+    candidate = _MIME_PARAM_SPACE_RE.sub(";", trimmed)
+    if any(ch.isspace() for ch in candidate):
+        return None
+    # Only audio MIME types may carry a codec parameter (e.g. MediaRecorder output).
+    if kind == "image" and ";" in candidate:
+        return None
+    match = _MEDIA_MIME_RE.match(candidate)
+    if match is None or match.group("kind") != kind:
+        return None
+    return candidate
+
+
+def select_target_profile(requested: str | None = None) -> AudioTargetProfile:
+    """Resolve the FFmpeg target profile honoring the blank-means-unset env convention.
+
+    Args:
+        requested: Explicit profile key (``"wav"`` or ``"mp3"``), or ``None`` to inspect
+            ``BRAIN_VIEWER_AUDIO_FORMAT`` and default to ``"wav"``.
+
+    Returns:
+        Frozen ``AudioTargetProfile`` instance.
+
+    Raises:
+        ValueError: If a non-empty target format key is unsupported.
+    """
+    raw_choice = requested if (requested is not None and requested.strip()) else os.environ.get("BRAIN_VIEWER_AUDIO_FORMAT")
+    key = (raw_choice or "").strip().lower() or "wav"
+    profile = TARGET_PROFILES.get(key)
+    if profile is None:
+        raise ValueError(f"Unsupported BRAIN_VIEWER_AUDIO_FORMAT: {key!r}; expected one of {sorted(TARGET_PROFILES)}")
+    return profile
+
+
+def resolve_ffmpeg_bin(explicit_bin: str | None = None) -> str | None:
+    """Locate an executable ``ffmpeg`` binary across env override, PATH, and standard user dirs.
+
+    Matches ``acp_bridge._resolve_command`` so systemd services with minimal PATH still
+    locate ``~/.local/bin/ffmpeg``. When an explicit path or ``BRAIN_VIEWER_FFMPEG`` is set,
+    this function fails closed if that path is missing or non-executable.
+
+    Args:
+        explicit_bin: Optional explicit executable path override.
+
+    Returns:
+        Absolute/resolved executable path string, or ``None`` if unavailable.
+    """
+    override = (explicit_bin if explicit_bin is not None else os.environ.get("BRAIN_VIEWER_FFMPEG") or "").strip()
+    if override:
+        override_path = Path(override)
+        if override_path.is_file() and os.access(override_path, os.X_OK):
+            return str(override_path)
+        return None
+
+    found = shutil.which("ffmpeg")
+    if found:
+        return found
+
+    candidates = (
+        Path.home() / ".local" / "bin" / "ffmpeg",
+        Path("/usr/local/bin/ffmpeg"),
+        Path("/usr/bin/ffmpeg"),
+    )
+    for path in candidates:
+        if path.is_file() and os.access(path, os.X_OK):
+            return str(path)
+    return None
+
+
+def rewrite_audio_filename(name: str, extension: str) -> str:
+    """Strip any directory components and replace the audio filename suffix safely.
+
+    Args:
+        name: Client-supplied display filename.
+        extension: Target file extension including leading dot (e.g. ``".wav"``).
+
+    Returns:
+        Sanitized basename ending with ``extension``.
+    """
+    base = Path(str(name or "voice")).name.strip() or "voice"
+    stem = Path(base).stem.strip() or "voice"
+    ext = extension if extension.startswith(".") else f".{extension}"
+    return f"{stem}{ext}"
+
+
+class AudioTranscoder:
+    """Concurrency-bounded async FFmpeg transcoder for BrainViewer audio attachments."""
+
+    def __init__(
+        self,
+        *,
+        ffmpeg_bin: str | None = None,
+        target_format: str | None = None,
+        max_concurrency: int = DEFAULT_MAX_CONCURRENCY,
+        timeout_seconds: float = DEFAULT_FFMPEG_TIMEOUT_SECONDS,
+        max_duration_seconds: int = DEFAULT_MAX_AUDIO_DURATION_SECONDS,
+        max_input_bytes: int = MAX_AUDIO_INPUT_BYTES,
+        max_output_bytes: int = MAX_AUDIO_OUTPUT_BYTES,
+    ) -> None:
+        """Configure FFmpeg execution limits and target encoding profile.
+
+        Args:
+            ffmpeg_bin: Optional explicit path to ``ffmpeg`` (``None`` checks env/PATH/user bin).
+            target_format: Optional target format override (``"wav"`` or ``"mp3"``).
+            max_concurrency: Maximum simultaneous FFmpeg subprocesses per event loop.
+            timeout_seconds: Hard wall-clock timeout per FFmpeg subprocess before SIGKILL.
+            max_duration_seconds: Hard ``-t`` output cap blocking audio decompression bombs.
+            max_input_bytes: Maximum accepted decoded input payload size in bytes.
+            max_output_bytes: Maximum accepted transcoded output payload size in bytes.
+        """
+        self._ffmpeg_bin = ffmpeg_bin
+        self._target_format = target_format
+        self._max_concurrency = max(1, int(max_concurrency))
+        self._timeout_seconds = max(0.1, float(timeout_seconds))
+        self._max_duration_seconds = max(1, int(max_duration_seconds))
+        self._max_input_bytes = max(1, int(max_input_bytes))
+        self._max_output_bytes = max(1, int(max_output_bytes))
+        self._sem_loop: asyncio.AbstractEventLoop | None = None
+        self._semaphore: asyncio.Semaphore | None = None
+
+    def _get_semaphore(self) -> asyncio.Semaphore:
+        """Return an asyncio.Semaphore bound to the active running event loop."""
+        loop = asyncio.get_running_loop()
+        if self._semaphore is None or self._sem_loop is not loop:
+            self._sem_loop = loop
+            self._semaphore = asyncio.Semaphore(self._max_concurrency)
+        return self._semaphore
+
+    def needs_transcode(self, att: dict[str, Any]) -> bool:
+        """Return True when an audio attachment requires FFmpeg normalization.
+
+        Browser voice recordings explicitly set ``transcode: True``. Uploaded files
+        with non-canonical container/codec MIME types (such as ``audio/webm``,
+        ``audio/webm;codecs=opus``, or ``audio/mp4``) also require transcoding.
+        Clean canonical audio uploads (e.g. ``audio/wav`` without ``transcode=True``)
+        pass through untouched.
+        """
+        if str(att.get("kind") or "").lower() != "audio":
+            return False
+        if att.get("transcode") is True:
+            return True
+        mime_type = str(att.get("mime_type") or "").strip().lower()
+        return mime_type not in CANONICAL_AUDIO_MIMES
+
+    async def transcode_bytes(self, raw_bytes: bytes) -> tuple[bytes, AudioTargetProfile]:
+        """Transcode raw audio bytes into the configured high-quality ACP target format.
+
+        Uses seekable temp files inside a private TemporaryDirectory so container
+        probing (WebM/MP4) and RIFF/WAVE header lengths are always exact, with
+        deterministic cleanup across success, failure, timeout, and cancellation.
+
+        Args:
+            raw_bytes: Decoded source audio bytes.
+
+        Returns:
+            Tuple of ``(transcoded_bytes, target_profile)``.
+
+        Raises:
+            AudioTranscodeError: On empty/oversized input, missing FFmpeg (503),
+                timeout (504), decode/encode failure (422), or oversized output (413).
+        """
+        if not raw_bytes:
+            raise AudioTranscodeError("Empty audio attachment.", status_code=400)
+        if len(raw_bytes) > self._max_input_bytes:
+            raise AudioTranscodeError("Audio attachment exceeds the 10 MB size limit.", status_code=413)
+
+        try:
+            profile = select_target_profile(self._target_format)
+        except ValueError as exc:
+            raise AudioTranscodeError(str(exc), status_code=500) from exc
+
+        ffmpeg_path = resolve_ffmpeg_bin(self._ffmpeg_bin)
+        if ffmpeg_path is None:
+            raise AudioTranscodeError("FFmpeg is not installed on the server host.", status_code=503)
+
+        async with self._get_semaphore():
+            with tempfile.TemporaryDirectory(prefix="bv-audio-") as tmp_dir:
+                in_path = Path(tmp_dir) / "input.bin"
+                out_path = Path(tmp_dir) / f"output{profile.extension}"
+                in_path.write_bytes(raw_bytes)
+
+                # Fixed argv list (no shell=True), strip non-audio tracks, cap duration to block audio bombs.
+                cmd = [
+                    ffmpeg_path,
+                    "-nostdin",
+                    "-hide_banner",
+                    "-loglevel",
+                    "error",
+                    "-y",
+                    "-i",
+                    str(in_path),
+                    "-map",
+                    "0:a:0",
+                    "-vn",
+                    "-sn",
+                    "-dn",
+                    "-t",
+                    str(self._max_duration_seconds),
+                    *profile.ffmpeg_args,
+                    str(out_path),
+                ]
+
+                try:
+                    proc = await asyncio.create_subprocess_exec(
+                        *cmd,
+                        stdin=asyncio.subprocess.DEVNULL,
+                        stdout=asyncio.subprocess.PIPE,
+                        stderr=asyncio.subprocess.PIPE,
+                    )
+                except (FileNotFoundError, PermissionError, OSError) as exc:
+                    raise AudioTranscodeError("FFmpeg executable could not be started.", status_code=503) from exc
+
+                try:
+                    _stdout, _stderr = await asyncio.wait_for(
+                        proc.communicate(),
+                        timeout=self._timeout_seconds,
+                    )
+                except asyncio.TimeoutError as exc:
+                    # Kill and reap before TemporaryDirectory cleans up temp files.
+                    with suppress(ProcessLookupError):
+                        proc.kill()
+                    await proc.wait()
+                    raise AudioTranscodeError("Audio transcoding timed out.", status_code=504) from exc
+                except asyncio.CancelledError:
+                    with suppress(ProcessLookupError):
+                        proc.kill()
+                    await proc.wait()
+                    raise
+
+                if proc.returncode != 0:
+                    raise AudioTranscodeError("Could not decode or transcode audio attachment.", status_code=422)
+                if not out_path.is_file():
+                    raise AudioTranscodeError("FFmpeg produced no audio output.", status_code=422)
+
+                out_size = out_path.stat().st_size
+                if out_size <= 0:
+                    raise AudioTranscodeError("FFmpeg produced empty audio output.", status_code=422)
+                if out_size > self._max_output_bytes:
+                    raise AudioTranscodeError(
+                        "Transcoded audio exceeds the 10 MB limit. Record a shorter clip.",
+                        status_code=413,
+                    )
+                return out_path.read_bytes(), profile
+
+    async def transcode_attachment(self, att: dict[str, Any]) -> dict[str, Any]:
+        """Normalize one validated attachment dict via FFmpeg and strip internal flags.
+
+        Args:
+            att: Attachment dict produced by ``server._validate_attachments``.
+
+        Returns:
+            Clean attachment dict ready for SQLite chip persistence and ACP dispatch.
+        """
+        if not self.needs_transcode(att):
+            return {k: v for k, v in att.items() if k != "transcode"}
+
+        try:
+            raw_bytes = base64.b64decode(str(att.get("data_b64") or ""), validate=True)
+        except (binascii.Error, ValueError) as exc:
+            raise AudioTranscodeError("Invalid base64 audio payload.", status_code=400) from exc
+
+        out_bytes, profile = await self.transcode_bytes(raw_bytes)
+        out_b64 = base64.b64encode(out_bytes).decode("ascii")
+        return {
+            "id": str(att.get("id") or ""),
+            "kind": "audio",
+            "name": rewrite_audio_filename(str(att.get("name") or "voice"), profile.extension),
+            "mime_type": profile.mime_type,
+            "data_b64": out_b64,
+            "bytes": len(out_bytes),
+        }
diff --git a/mcp-brain-viewer/server.py b/mcp-brain-viewer/server.py
index af4019c..10885e5 100644
--- a/mcp-brain-viewer/server.py
+++ b/mcp-brain-viewer/server.py
@@ -33,6 +33,7 @@ from starlette.responses import FileResponse, JSONResponse, StreamingResponse
 from starlette.routing import Route

 from acp_bridge import AcpBridgeManager, _extract_selected_config
+from audio import AudioTranscodeError, AudioTranscoder, normalize_media_mime
 from auth import LoginRateLimiter, UserStore, hash_session_token
 from clock import Clock, SystemClock
 from hub import ViewerHub
@@ -55,6 +56,7 @@ _CSP = (
     "script-src 'self' https://cdn.jsdelivr.net; "
     "style-src 'self' 'unsafe-inline'; "
     "img-src 'self' data:; "
+    "media-src 'self' blob:; "
     "font-src 'self' data:; "
     "connect-src 'self'; "
     "base-uri 'none'; "
@@ -150,11 +152,14 @@ def _validate_attachments(raw_attachments: object) -> list[dict[str, Any]] | Non
         if not isinstance(raw_kind, str) or not isinstance(raw_mime, str) or not isinstance(raw_b64, str):
             return None
         kind = raw_kind.strip().lower()
-        mime_type = raw_mime.strip().lower()
+        mime_type = normalize_media_mime(kind, raw_mime)
         data_b64 = raw_b64.strip()
         if kind not in ("image", "audio"):
             return None
-        if not mime_type.startswith(f"{kind}/") or len(mime_type) > 128 or any(ch.isspace() for ch in mime_type):
+        if mime_type is None:
+            return None
+        raw_transcode = item.get("transcode", False)
+        if not isinstance(raw_transcode, bool):
             return None
         if not data_b64 or len(data_b64) > MAX_ATTACHMENT_B64_CHARS:
             return None
@@ -176,6 +181,7 @@ def _validate_attachments(raw_attachments: object) -> list[dict[str, Any]] | Non
                 "mime_type": mime_type,
                 "data_b64": data_b64,
                 "bytes": len(decoded),
+                "transcode": raw_transcode,
             }
         )
     return out
@@ -235,6 +241,7 @@ def create_app(
     secure_cookies: bool = False,
     workspace_root: Path | None = None,
     bridge: AcpBridgeManager | None = None,
+    audio_transcoder: AudioTranscoder | None = None,
 ) -> Starlette:
     """Build the Starlette ACP Brain chat application."""
     live_clock = clock or SystemClock()
@@ -244,6 +251,7 @@ def create_app(
     hub = ViewerHub()
     repo_root = (workspace_root or _REPO_ROOT).resolve()
     acp_bridge = bridge or AcpBridgeManager(workspace_root=repo_root, publish_fn=hub.publish)
+    transcoder = audio_transcoder or AudioTranscoder()
     active_turns: dict[str, asyncio.Task] = {}

     def _current_user(request: Request) -> str | None:
@@ -592,6 +600,34 @@ def create_app(
         if not user_text.strip() and not pastes and not attachments:
             return JSONResponse({"error": "empty prompt"}, status_code=400)

+        # Fast-fail before transcoding or DB persistence when session capabilities explicitly forbid media.
+        live_meta = acp_bridge.get_session_meta(sid)
+        merged_meta = {**(sess.get("meta") or {}), **live_meta}
+        known_caps = merged_meta.get("prompt_capabilities")
+        if isinstance(known_caps, dict):
+            if any(a["kind"] == "audio" for a in attachments) and known_caps.get("audio") is False:
+                return JSONResponse(
+                    {"error": "Active ACP harness does not support audio attachments."},
+                    status_code=400,
+                )
+            if any(a["kind"] == "image" for a in attachments) and known_caps.get("image") is False:
+                return JSONResponse(
+                    {"error": "Active ACP harness does not support image attachments."},
+                    status_code=400,
+                )
+
+        # Normalize browser recordings and non-canonical audio containers via FFmpeg before persisting.
+        normalized_attachments: list[dict[str, Any]] = []
+        for att in attachments:
+            if att["kind"] == "audio" and transcoder.needs_transcode(att):
+                try:
+                    normalized_attachments.append(await transcoder.transcode_attachment(att))
+                except AudioTranscodeError as exc:
+                    return JSONResponse({"error": exc.message}, status_code=exc.status_code)
+            else:
+                normalized_attachments.append({k: v for k, v in att.items() if k != "transcode"})
+        attachments = normalized_attachments
+
         stored_chips = list(pastes) + [
             {"id": a["id"], "name": f"[{a['kind']}] {a['name']}", "bytes": a["bytes"], "preview": a["mime_type"]}
             for a in attachments
@@ -833,6 +869,7 @@ def create_app(
     app.state.acp_bridge = acp_bridge
     app.state.user_store = user_store
     app.state.active_turns = active_turns
+    app.state.audio_transcoder = transcoder
     app.add_middleware(_SecurityHeadersMiddleware)
     return app

diff --git a/mcp-brain-viewer/static/index.html b/mcp-brain-viewer/static/index.html
index d543ce5..9924d83 100644
--- a/mcp-brain-viewer/static/index.html
+++ b/mcp-brain-viewer/static/index.html
@@ -6,7 +6,7 @@
     <title>Brain ACP Chat</title>
     <link rel="stylesheet" href="/composer/vendor/bootstrap.min.css" />
     <link rel="stylesheet" href="/composer/theme.css" />
-    <link rel="stylesheet" href="/static/viewer.css?v=8" />
+    <link rel="stylesheet" href="/static/viewer.css?v=9" />
   </head>
   <body>
     <main class="app-root">
@@ -103,6 +103,21 @@
           </div>

           <form id="composer-form" class="composer-box">
+            <div id="voice-tray" class="voice-tray" hidden>
+              <div class="voice-tray-main">
+                <span id="voice-rec-dot" class="voice-rec-dot" aria-hidden="true" hidden></span>
+                <span id="voice-status" class="voice-status" aria-live="polite"></span>
+                <span id="voice-timer" class="voice-timer" hidden>00:00 / 03:00</span>
+                <audio id="voice-preview-audio" class="voice-preview-audio" controls preload="metadata" hidden></audio>
+                <span id="voice-meta" class="voice-meta" hidden></span>
+              </div>
+              <div class="voice-tray-actions">
+                <button type="button" id="btn-voice-stop" class="btn btn-sm btn-primary" hidden>Stop</button>
+                <button type="button" id="btn-voice-cancel" class="btn btn-sm header-btn" hidden>Cancel</button>
+                <button type="button" id="btn-voice-delete" class="btn btn-sm header-btn voice-delete-btn" hidden>Delete</button>
+                <button type="button" id="btn-voice-send" class="btn btn-sm btn-primary" hidden>Send voice</button>
+              </div>
+            </div>
             <div id="paste-chips" class="paste-chips" hidden></div>
             <input type="file" id="media-file-input" accept="image/*,audio/*" multiple hidden />
             <div id="slash-menu" class="slash-menu" role="listbox" aria-label="Slash commands" hidden></div>
@@ -120,6 +135,16 @@
               <span id="composer-size" class="composer-size"></span>
               <div class="composer-buttons">
                 <button type="button" id="btn-attach-media" class="btn btn-sm header-btn" title="Attach image or audio" hidden>+ Media</button>
+                <button
+                  type="button"
+                  id="btn-record-voice"
+                  class="btn btn-sm header-btn voice-record-btn"
+                  title="Record voice message"
+                  aria-label="Record voice message"
+                  hidden
+                >
+                  Voice
+                </button>
                 <button type="button" id="btn-slash-cmds" class="btn btn-sm header-btn" title="ACP Slash Commands" hidden>/</button>
                 <button type="button" id="btn-cancel" class="btn btn-sm header-btn" hidden>Stop</button>
                 <button type="submit" id="btn-send" class="btn btn-sm btn-primary">Send</button>
@@ -130,14 +155,14 @@
       </section>
     </main>

-    <script src="/composer/openui-preview.js?v=8"></script>
-    <script src="/static/safe-markdown.js?v=8"></script>
-    <script src="/static/segmenter.js?v=8"></script>
+    <script src="/composer/openui-preview.js?v=9"></script>
+    <script src="/static/safe-markdown.js?v=9"></script>
+    <script src="/static/segmenter.js?v=9"></script>
     <script
       src="https://cdn.jsdelivr.net/npm/mermaid@12.4.1/dist/mermaid.min.js"
       integrity="sha384-z0cuOi4jvuyyFKlaE/uufTDT1IuX+FasUgwIYWcQpTQbzihEruzZs4waB7YMxREO"
       crossorigin="anonymous"
     ></script>
-    <script src="/static/viewer.js?v=8"></script>
+    <script src="/static/viewer.js?v=9"></script>
   </body>
 </html>
diff --git a/mcp-brain-viewer/static/viewer.css b/mcp-brain-viewer/static/viewer.css
index 1e0a105..504bbba 100644
--- a/mcp-brain-viewer/static/viewer.css
+++ b/mcp-brain-viewer/static/viewer.css
@@ -903,3 +903,89 @@ a:focus-visible {
 .load-older-status.is-error {
   color: var(--gd-danger, #f87171);
 }
+
+.voice-tray {
+  align-items: center;
+  background: var(--gd-raised, #1b2430);
+  border: 1px solid var(--gd-border, #263141);
+  border-radius: 0.5rem;
+  display: flex;
+  flex-wrap: wrap;
+  gap: 0.5rem;
+  justify-content: space-between;
+  margin-bottom: 0.45rem;
+  padding: 0.45rem 0.65rem;
+}
+
+.voice-tray.is-recording {
+  background: var(--gd-surface, #141a23);
+  border-color: var(--gd-danger, #f87171);
+}
+
+.voice-tray-main {
+  align-items: center;
+  display: flex;
+  flex: 1 1 220px;
+  flex-wrap: wrap;
+  gap: 0.5rem;
+  min-width: 0;
+}
+
+.voice-tray-actions {
+  align-items: center;
+  display: flex;
+  flex-shrink: 0;
+  gap: 0.4rem;
+}
+
+.voice-rec-dot {
+  animation: bv-pulse 1.1s ease-in-out infinite;
+  background: var(--gd-danger, #f87171);
+  border-radius: 50%;
+  display: inline-block;
+  flex-shrink: 0;
+  height: 9px;
+  width: 9px;
+}
+
+.voice-status {
+  color: var(--gd-text, #e6ebf2);
+  font-size: 0.82rem;
+  font-weight: 500;
+}
+
+.voice-timer,
+.voice-meta {
+  color: var(--gd-muted, #8c99ab);
+  font-family: var(--gd-font-mono, monospace);
+  font-size: 0.78rem;
+  font-variant-numeric: tabular-nums;
+}
+
+.voice-preview-audio {
+  flex: 1 1 200px;
+  height: 32px;
+  max-width: 360px;
+  min-width: 160px;
+}
+
+.voice-delete-btn:hover,
+.voice-record-btn.is-active {
+  border-color: var(--gd-danger, #f87171);
+  color: var(--gd-danger, #f87171);
+}
+
+@media (max-width: 520px) {
+  .voice-preview-audio {
+    max-width: 100%;
+    width: 100%;
+  }
+}
+
+@media (pointer: coarse) {
+  .voice-tray-actions button,
+  .voice-record-btn {
+    min-height: 44px;
+    min-width: 44px;
+  }
+}
diff --git a/mcp-brain-viewer/static/viewer.js b/mcp-brain-viewer/static/viewer.js
index 712f09e..a500cdb 100644
--- a/mcp-brain-viewer/static/viewer.js
+++ b/mcp-brain-viewer/static/viewer.js
@@ -8,6 +8,9 @@
   var MAX_DRAFT_BYTES = 262144;
   var MESSAGE_PAGE_SIZE = 20;
   var STREAM_THOUGHT_TAIL_CHARS = 8192;
+  var MAX_VOICE_SECONDS = 180;
+  var MAX_MEDIA_BYTES = 10 * 1024 * 1024;
+  var VOICE_MIME_CANDIDATES = ["audio/webm;codecs=opus", "audio/ogg;codecs=opus", "audio/webm", "audio/mp4"];
   var THOUGHT_STORAGE_KEY = "bv_show_thoughts";
   var ACTIVE_SESSION_KEY = "bv_active_session";
   var THEME_STORAGE_KEY = "bv_theme";
@@ -52,9 +55,20 @@
   var jumpLatestEl = document.getElementById("jump-latest");

   var composerFormEl = document.getElementById("composer-form");
+  var voiceTrayEl = document.getElementById("voice-tray");
+  var voiceRecDotEl = document.getElementById("voice-rec-dot");
+  var voiceStatusEl = document.getElementById("voice-status");
+  var voiceTimerEl = document.getElementById("voice-timer");
+  var voicePreviewAudioEl = document.getElementById("voice-preview-audio");
+  var voiceMetaEl = document.getElementById("voice-meta");
+  var btnVoiceStopEl = document.getElementById("btn-voice-stop");
+  var btnVoiceCancelEl = document.getElementById("btn-voice-cancel");
+  var btnVoiceDeleteEl = document.getElementById("btn-voice-delete");
+  var btnVoiceSendEl = document.getElementById("btn-voice-send");
   var pasteChipsEl = document.getElementById("paste-chips");
   var mediaInputEl = document.getElementById("media-file-input");
   var btnAttachMediaEl = document.getElementById("btn-attach-media");
+  var btnRecordVoiceEl = document.getElementById("btn-record-voice");
   var slashMenuEl = document.getElementById("slash-menu");
   var chatInputEl = document.getElementById("chat-input");
   var composerSizeEl = document.getElementById("composer-size");
@@ -109,6 +123,17 @@
   var loadingOlder = false;
   var olderLoadError = "";
   var lastScrollTop = 0;
+  var voiceState = "idle";
+  var voiceCaptureToken = 0;
+  var activeVoiceStream = null;
+  var activeMediaRecorder = null;
+  var voiceChunks = [];
+  var voiceMimeType = "";
+  var voiceStartedAt = 0;
+  var voiceElapsedSec = 0;
+  var voiceTimerInterval = null;
+  var voiceAutoStopped = false;
+  var pendingVoiceClip = null;

   function safeGet(key) {
     try {
@@ -235,8 +260,12 @@
   }

   function setBusy(busy) {
-    btnSendEl.disabled = busy;
+    var voiceBlocking = voiceState === "requesting" || voiceState === "recording" || voiceState === "sending";
+    btnSendEl.disabled = Boolean(busy) || voiceBlocking;
     btnCancelEl.hidden = !busy;
+    if (btnVoiceSendEl) {
+      btnVoiceSendEl.disabled = Boolean(busy) || voiceState !== "preview";
+    }
   }

   function isMobileViewport() {
@@ -368,6 +397,12 @@
     if (btnAttachMediaEl) {
       btnAttachMediaEl.hidden = !(promptCapabilities.image || promptCapabilities.audio);
     }
+    if (btnRecordVoiceEl) {
+      btnRecordVoiceEl.hidden = !promptCapabilities.audio;
+    }
+    if (!promptCapabilities.audio && voiceState !== "idle") {
+      clearVoiceState();
+    }
     if (mediaInputEl) {
       var accepts = [];
       if (promptCapabilities.image) accepts.push("image/*");
@@ -479,6 +514,7 @@
   function showLogin() {
     authenticated = false;
     closeSse();
+    clearVoiceState();
     setBusy(false);
     resetStreamingState();
     resetHistoryWindow();
@@ -1792,6 +1828,7 @@
     if (activeSessionId !== sessionId) {
       saveDraft(activeSessionId);
       pendingAttachments = [];
+      clearVoiceState();
     }
     var reqSeq = ++selectSeq;
     activeSessionId = sessionId;
@@ -1948,12 +1985,25 @@
   }

   function sendMessage() {
-    if (btnSendEl.disabled || creatingSession) return;
+    if (
+      btnSendEl.disabled ||
+      creatingSession ||
+      voiceState === "requesting" ||
+      voiceState === "recording" ||
+      voiceState === "sending"
+    ) {
+      return;
+    }
     var originalDraft = chatInputEl.value;
     var originalPastes = pendingPastes.slice();
     var originalAttachments = pendingAttachments.slice();
+    var originalVoiceClip = pendingVoiceClip;
     var text = originalDraft;
-    if (!text.trim() && !originalPastes.length && !originalAttachments.length) return;
+    if (!text.trim() && !originalPastes.length && !originalAttachments.length && !originalVoiceClip) return;
+    if (originalVoiceClip && originalAttachments.length + 1 > 4) {
+      showMediaError("Maximum of 4 media attachments per prompt.");
+      return;
+    }
     if (!activeSessionId) {
       createSession().then(function () {
         if (activeSessionId) sendMessage();
@@ -1962,88 +2012,141 @@
     }
     var targetSessionId = activeSessionId;
     var pastes = originalPastes.slice();
-    var attachments = originalAttachments.slice();
+    var baseAttachments = originalAttachments.slice();
     if (utf8Bytes(text) >= PASTE_THRESHOLD_BYTES) {
       var pid = nextPasteId();
       pastes.push({ id: pid, name: "Pasted file", bytes: utf8Bytes(text), text: text });
       text = "See attached pasted file (" + pid + ").";
     }
-    chatInputEl.value = "";
-    hideSlashMenu();
-    pendingPastes = [];
-    pendingAttachments = [];
-    autoResizeInput();
-    renderPasteChips();
-    waitingEl.hidden = true;
-    feedErrorEl.hidden = true;

-    var userChips = pastes.concat(
-      attachments.map(function (a) {
-        return { id: a.id, name: "[" + a.kind + "] " + a.name, bytes: a.bytes };
-      })
-    );
-    var userCard = buildMessageCard({ role: "user", content: text, pastes: userChips });
-    feedEl.appendChild(userCard);
-    inFlightSessions[targetSessionId] = true;
-    mountStreamingCard("", "", "");
+    function dispatchPrompt(attachments) {
+      chatInputEl.value = "";
+      hideSlashMenu();
+      pendingPastes = [];
+      pendingAttachments = [];
+      autoResizeInput();
+      renderPasteChips();
+      waitingEl.hidden = true;
+      feedErrorEl.hidden = true;

-    function restoreUnsentDraft(errMsg) {
-      if (activeSessionId !== targetSessionId) return;
-      clearStreamTimer();
-      setBusy(false);
-      inFlightSessions[targetSessionId] = false;
-      renderTabs();
-      if (userCard.parentNode === feedEl) feedEl.removeChild(userCard);
-      if (streamingCard && streamingCard.parentNode === feedEl) feedEl.removeChild(streamingCard);
-      resetStreamingState();
-      if (!chatInputEl.value && !pendingPastes.length && !pendingAttachments.length) {
-        chatInputEl.value = originalDraft;
-        pendingPastes = originalPastes.slice();
-        pendingAttachments = originalAttachments.slice();
-        autoResizeInput();
-        saveDraft(targetSessionId);
-        renderPasteChips();
-      }
-      feedErrorEl.hidden = false;
-      feedErrorTextEl.textContent = errMsg;
-    }
+      var userChips = pastes.concat(
+        attachments.map(function (a) {
+          return { id: a.id, name: "[" + a.kind + "] " + a.name, bytes: a.bytes };
+        })
+      );
+      var userCard = buildMessageCard({ role: "user", content: text, pastes: userChips });
+      feedEl.appendChild(userCard);
+      inFlightSessions[targetSessionId] = true;
+      mountStreamingCard("", "", "");

-    fetchWithTimeout("/api/sessions/" + encodeURIComponent(targetSessionId) + "/prompt", {
-      method: "POST",
-      credentials: "same-origin",
-      headers: { "Content-Type": "application/json" },
-      body: JSON.stringify({ text: text, pastes: pastes, attachments: attachments }),
-    })
-      .then(parseJsonResponse)
-      .then(function (res) {
-        if (!res) return;
-        if (!res.ok || res.data.error) {
-          restoreUnsentDraft(res.data.error || "Request failed");
-          return;
+      function restoreUnsentDraft(errMsg) {
+        if (activeSessionId !== targetSessionId) return;
+        clearStreamTimer();
+        setBusy(false);
+        inFlightSessions[targetSessionId] = false;
+        renderTabs();
+        if (userCard.parentNode === feedEl) feedEl.removeChild(userCard);
+        if (streamingCard && streamingCard.parentNode === feedEl) feedEl.removeChild(streamingCard);
+        resetStreamingState();
+        if (!chatInputEl.value && !pendingPastes.length && !pendingAttachments.length) {
+          chatInputEl.value = originalDraft;
+          pendingPastes = originalPastes.slice();
+          pendingAttachments = originalAttachments.slice();
+          autoResizeInput();
+          saveDraft(targetSessionId);
+          renderPasteChips();
+        }
+        if (originalVoiceClip) {
+          pendingVoiceClip = originalVoiceClip;
+          voiceState = "preview";
+          renderVoiceTray("Send failed. Listen, delete, or retry.");
         }
-        // Only clear saved draft after the server accepts the prompt (202 Accepted).
-        clearDraft(targetSessionId);
-        if (res.data.user_message) {
-          recordMessageSeq(res.data.user_message);
-          totalMessages = Math.max(totalMessages + 1, feedEl.children.length);
-          if (res.data.user_message.message_id) {
-            userCard.dataset.messageId = res.data.user_message.message_id;
+        feedErrorEl.hidden = false;
+        feedErrorTextEl.textContent = errMsg;
+      }
+
+      fetchWithTimeout("/api/sessions/" + encodeURIComponent(targetSessionId) + "/prompt", {
+        method: "POST",
+        credentials: "same-origin",
+        headers: { "Content-Type": "application/json" },
+        body: JSON.stringify({ text: text, pastes: pastes, attachments: attachments }),
+      })
+        .then(parseJsonResponse)
+        .then(function (res) {
+          if (!res) return;
+          if (!res.ok || res.data.error) {
+            restoreUnsentDraft(res.data.error || "Request failed");
+            return;
           }
-          if (typeof res.data.user_message.created_seq === "number") {
-            userCard.dataset.createdSeq = String(res.data.user_message.created_seq);
+          // Only clear saved draft and revoke voice preview URL after 202 Accepted.
+          clearDraft(targetSessionId);
+          if (originalVoiceClip) {
+            revokeVoiceClipUrl(originalVoiceClip);
+            if (pendingVoiceClip === originalVoiceClip) pendingVoiceClip = null;
+            if (voicePreviewAudioEl) {
+              voicePreviewAudioEl.src = "";
+              if (typeof voicePreviewAudioEl.removeAttribute === "function") {
+                voicePreviewAudioEl.removeAttribute("src");
+              }
+            }
+            voiceState = "idle";
+            renderVoiceTray();
           }
-          renderLoadOlderBar();
-        }
-        if (res.data.session) {
-          sessions = sessions.map(function (s) {
-            return s.session_id === res.data.session.session_id ? res.data.session : s;
+          if (res.data.user_message) {
+            recordMessageSeq(res.data.user_message);
+            totalMessages = Math.max(totalMessages + 1, feedEl.children.length);
+            if (Array.isArray(res.data.user_message.pastes) && res.data.user_message.pastes.length && userCard.parentNode === feedEl) {
+              var refreshedCard = buildMessageCard(res.data.user_message);
+              feedEl.replaceChild(refreshedCard, userCard);
+              userCard = refreshedCard;
+            }
+            if (res.data.user_message.message_id) {
+              userCard.dataset.messageId = res.data.user_message.message_id;
+            }
+            if (typeof res.data.user_message.created_seq === "number") {
+              userCard.dataset.createdSeq = String(res.data.user_message.created_seq);
+            }
+            renderLoadOlderBar();
+          }
+          if (res.data.session) {
+            sessions = sessions.map(function (s) {
+              return s.session_id === res.data.session.session_id ? res.data.session : s;
+            });
+            renderTabs();
+          }
+        })
+        .catch(function () {
+          restoreUnsentDraft("Network error sending prompt. Your draft was restored.");
+        });
+    }
+
+    if (originalVoiceClip) {
+      voiceState = "sending";
+      renderVoiceTray("Converting & sending voice...");
+      readBlobAsBase64(originalVoiceClip.blob)
+        .then(function (b64) {
+          if (!authenticated || activeSessionId !== targetSessionId) return;
+          baseAttachments.push({
+            id: originalVoiceClip.id,
+            kind: "audio",
+            name: originalVoiceClip.name,
+            mime_type: originalVoiceClip.mime_type,
+            data_b64: b64,
+            bytes: originalVoiceClip.bytes,
+            transcode: true,
           });
-          renderTabs();
-        }
-      })
-      .catch(function () {
-        restoreUnsentDraft("Network error sending prompt. Your draft was restored.");
-      });
+          dispatchPrompt(baseAttachments);
+        })
+        .catch(function () {
+          if (!authenticated || activeSessionId !== targetSessionId) return;
+          voiceState = "preview";
+          renderVoiceTray();
+          showMediaError("Could not read recorded audio.");
+        });
+      return;
+    }
+
+    dispatchPrompt(baseAttachments);
   }

   chatInputEl.addEventListener("input", function () {
@@ -2105,6 +2208,440 @@
     reader.readAsDataURL(file);
   }

+  /** Format elapsed seconds as MM:SS for the voice recorder timer and preview chip. */
+  function formatVoiceDuration(totalSeconds) {
+    var sec = Math.max(0, Math.floor(Number(totalSeconds) || 0));
+    var mins = Math.floor(sec / 60);
+    var rem = sec % 60;
+    return (mins < 10 ? "0" : "") + mins + ":" + (rem < 10 ? "0" : "") + rem;
+  }
+
+  /** Normalize browser MediaRecorder MIME strings by removing whitespace after semicolons. */
+  function normalizeClientAudioMime(rawMime) {
+    var cleaned = String(rawMime || "").trim().toLowerCase().replace(/;\s+/g, ";");
+    return cleaned.indexOf("audio/") === 0 ? cleaned : "audio/webm";
+  }
+
+  /** Map a normalized audio MIME type to a clean source filename extension. */
+  function extensionForAudioMime(mime) {
+    var m = String(mime || "").toLowerCase();
+    if (m.indexOf("audio/ogg") === 0) return ".ogg";
+    if (m.indexOf("audio/mp4") === 0 || m.indexOf("audio/x-m4a") === 0) return ".m4a";
+    if (m.indexOf("audio/wav") === 0) return ".wav";
+    if (m.indexOf("audio/mpeg") === 0 || m.indexOf("audio/mp3") === 0) return ".mp3";
+    return ".webm";
+  }
+
+  /** Stop the 1-second recording elapsed timer if active. */
+  function stopVoiceTimer() {
+    if (voiceTimerInterval !== null) {
+      clearInterval(voiceTimerInterval);
+      voiceTimerInterval = null;
+    }
+  }
+
+  /** Stop every MediaStreamTrack on the given or active microphone stream so no hardware mic leaks. */
+  function stopVoiceTracks(stream) {
+    var target = stream || activeVoiceStream;
+    if (target && typeof target.getTracks === "function") {
+      try {
+        target.getTracks().forEach(function (track) {
+          if (track && typeof track.stop === "function") track.stop();
+        });
+      } catch (err) {
+        // Ignore browser track teardown errors.
+      }
+    }
+    if (!stream || stream === activeVoiceStream) {
+      activeVoiceStream = null;
+    }
+  }
+
+  /** Revoke an object URL attached to a preview clip to prevent memory leaks. */
+  function revokeVoiceClipUrl(clip) {
+    if (!clip || !clip.url) return;
+    if (typeof URL !== "undefined" && typeof URL.revokeObjectURL === "function") {
+      try {
+        URL.revokeObjectURL(clip.url);
+      } catch (err) {
+        // Ignore revoke errors.
+      }
+    }
+    clip.url = "";
+  }
+
+  /** Synchronize the inline #voice-tray UI and composer buttons with voiceState. */
+  function renderVoiceTray(statusOverride) {
+    var sessionBusy = Boolean(activeSessionId && inFlightSessions[activeSessionId]);
+    if (btnRecordVoiceEl) {
+      btnRecordVoiceEl.classList.toggle("is-active", voiceState === "recording" || voiceState === "requesting");
+      btnRecordVoiceEl.disabled = voiceState === "requesting" || voiceState === "recording" || voiceState === "sending";
+    }
+    setBusy(sessionBusy);
+    if (!voiceTrayEl) return;
+
+    if (voiceState === "idle") {
+      voiceTrayEl.hidden = true;
+      voiceTrayEl.classList.remove("is-recording");
+      voiceTrayEl.classList.remove("is-preview");
+      if (voiceRecDotEl) voiceRecDotEl.hidden = true;
+      if (voiceStatusEl) voiceStatusEl.textContent = "";
+      if (voiceTimerEl) voiceTimerEl.hidden = true;
+      if (voicePreviewAudioEl) voicePreviewAudioEl.hidden = true;
+      if (voiceMetaEl) voiceMetaEl.hidden = true;
+      if (btnVoiceStopEl) btnVoiceStopEl.hidden = true;
+      if (btnVoiceCancelEl) btnVoiceCancelEl.hidden = true;
+      if (btnVoiceDeleteEl) btnVoiceDeleteEl.hidden = true;
+      if (btnVoiceSendEl) btnVoiceSendEl.hidden = true;
+      return;
+    }
+
+    voiceTrayEl.hidden = false;
+    var isRec = voiceState === "recording";
+    var isReq = voiceState === "requesting";
+    var isPrev = voiceState === "preview";
+    var isSend = voiceState === "sending";
+    voiceTrayEl.classList.toggle("is-recording", isRec || isReq);
+    voiceTrayEl.classList.toggle("is-preview", isPrev || isSend);
+
+    if (voiceRecDotEl) voiceRecDotEl.hidden = !isRec;
+    if (voiceStatusEl) {
+      if (statusOverride) {
+        voiceStatusEl.textContent = statusOverride;
+      } else if (isReq) {
+        voiceStatusEl.textContent = "Requesting microphone...";
+      } else if (isRec) {
+        voiceStatusEl.textContent = "Recording voice...";
+      } else if (isSend) {
+        voiceStatusEl.textContent = "Converting & sending voice...";
+      } else {
+        voiceStatusEl.textContent = "Voice ready";
+      }
+    }
+    if (voiceTimerEl) {
+      voiceTimerEl.hidden = !isRec;
+      if (isRec) {
+        voiceTimerEl.textContent = formatVoiceDuration(voiceElapsedSec) + " / " + formatVoiceDuration(MAX_VOICE_SECONDS);
+      }
+    }
+    if (voicePreviewAudioEl) {
+      voicePreviewAudioEl.hidden = !(isPrev || isSend) || !pendingVoiceClip;
+      if ((isPrev || isSend) && pendingVoiceClip && pendingVoiceClip.url && voicePreviewAudioEl.src !== pendingVoiceClip.url) {
+        voicePreviewAudioEl.src = pendingVoiceClip.url;
+      }
+    }
+    if (voiceMetaEl) {
+      voiceMetaEl.hidden = !(isPrev || isSend) || !pendingVoiceClip;
+      if ((isPrev || isSend) && pendingVoiceClip) {
+        voiceMetaEl.textContent = formatVoiceDuration(pendingVoiceClip.durationSec) + " · " + formatBytes(pendingVoiceClip.bytes);
+      }
+    }
+    if (btnVoiceStopEl) {
+      btnVoiceStopEl.hidden = !isRec;
+      btnVoiceStopEl.disabled = !isRec;
+    }
+    if (btnVoiceCancelEl) {
+      btnVoiceCancelEl.hidden = !(isRec || isReq);
+      btnVoiceCancelEl.disabled = false;
+    }
+    if (btnVoiceDeleteEl) {
+      btnVoiceDeleteEl.hidden = !(isPrev || isSend);
+      btnVoiceDeleteEl.disabled = isSend;
+    }
+    if (btnVoiceSendEl) {
+      btnVoiceSendEl.hidden = !(isPrev || isSend);
+      btnVoiceSendEl.disabled = isSend || sessionBusy;
+    }
+  }
+
+  /** Stop any active capture, release all MediaStream tracks, and optionally discard preview audio. */
+  function clearVoiceState(opts) {
+    voiceCaptureToken += 1;
+    stopVoiceTimer();
+    voiceAutoStopped = false;
+
+    if (activeMediaRecorder) {
+      var rec = activeMediaRecorder;
+      activeMediaRecorder = null;
+      rec.ondataavailable = null;
+      rec.onstop = null;
+      rec.onerror = null;
+      try {
+        if (rec.state && rec.state !== "inactive" && typeof rec.stop === "function") {
+          rec.stop();
+        }
+      } catch (err) {
+        // Ignore recorder teardown errors.
+      }
+    }
+    stopVoiceTracks();
+    voiceChunks = [];
+
+    if (!(opts && opts.keepPreview) && pendingVoiceClip) {
+      if (voicePreviewAudioEl) {
+        try {
+          if (typeof voicePreviewAudioEl.pause === "function") voicePreviewAudioEl.pause();
+        } catch (err) {
+          // Ignore media pause errors.
+        }
+        voicePreviewAudioEl.src = "";
+        if (typeof voicePreviewAudioEl.removeAttribute === "function") {
+          voicePreviewAudioEl.removeAttribute("src");
+        }
+      }
+      revokeVoiceClipUrl(pendingVoiceClip);
+      pendingVoiceClip = null;
+    }
+
+    voiceState = opts && opts.keepPreview && pendingVoiceClip ? "preview" : "idle";
+    renderVoiceTray();
+  }
+
+  /** Select the best supported MediaRecorder audio MIME type for the current browser. */
+  function pickVoiceMimeType() {
+    if (typeof MediaRecorder === "undefined" || typeof MediaRecorder.isTypeSupported !== "function") {
+      return "";
+    }
+    for (var i = 0; i < VOICE_MIME_CANDIDATES.length; i++) {
+      if (MediaRecorder.isTypeSupported(VOICE_MIME_CANDIDATES[i])) {
+        return VOICE_MIME_CANDIDATES[i];
+      }
+    }
+    return "";
+  }
+
+  /** Stop an active voice recording and transition to the inline preview state via onstop. */
+  function stopVoiceRecording(autoStopped) {
+    if (voiceState !== "recording" || !activeMediaRecorder) return;
+    voiceAutoStopped = Boolean(autoStopped);
+    stopVoiceTimer();
+    try {
+      if (activeMediaRecorder.state !== "inactive") {
+        activeMediaRecorder.stop();
+      } else {
+        stopVoiceTracks();
+      }
+    } catch (err) {
+      clearVoiceState();
+      showMediaError("Could not finish voice recording.");
+    }
+  }
+
+  /** Request microphone permission and start recording a voice note in the composer. */
+  function startVoiceRecording() {
+    if (!promptCapabilities.audio) {
+      showMediaError("Active ACP model does not support audio attachments.");
+      return;
+    }
+    if (voiceState === "requesting" || voiceState === "recording" || voiceState === "sending") {
+      return;
+    }
+    if (pendingAttachments.length >= 4) {
+      showMediaError("Maximum of 4 media attachments per prompt.");
+      return;
+    }
+    var hasGetUserMedia = Boolean(
+      navigator &&
+      navigator.mediaDevices &&
+      typeof navigator.mediaDevices.getUserMedia === "function"
+    );
+    if (!hasGetUserMedia || typeof MediaRecorder === "undefined") {
+      if (window.isSecureContext === false) {
+        showMediaError("Voice recording requires HTTPS or localhost.");
+      } else {
+        showMediaError("Voice recording is not supported in this browser.");
+      }
+      return;
+    }
+
+    clearVoiceState();
+    var token = ++voiceCaptureToken;
+    voiceState = "requesting";
+    if (feedErrorEl) feedErrorEl.hidden = true;
+    renderVoiceTray();
+
+    navigator.mediaDevices
+      .getUserMedia({
+        audio: {
+          echoCancellation: true,
+          noiseSuppression: true,
+          autoGainControl: true,
+        },
+      })
+      .then(function (stream) {
+        // Guard against cancel, logout, or session switch while permission prompt was open.
+        if (token !== voiceCaptureToken || !authenticated || !promptCapabilities.audio) {
+          stopVoiceTracks(stream);
+          return;
+        }
+        activeVoiceStream = stream;
+        voiceMimeType = pickVoiceMimeType();
+        var recorder;
+        try {
+          var recOpts = { audioBitsPerSecond: 128000 };
+          if (voiceMimeType) recOpts.mimeType = voiceMimeType;
+          recorder = new MediaRecorder(stream, recOpts);
+        } catch (err) {
+          try {
+            recorder = new MediaRecorder(stream);
+          } catch (fallbackErr) {
+            clearVoiceState();
+            showMediaError("Could not initialize browser audio recorder.");
+            return;
+          }
+        }
+
+        voiceChunks = [];
+        voiceStartedAt = Date.now();
+        voiceElapsedSec = 0;
+        voiceAutoStopped = false;
+        activeMediaRecorder = recorder;
+
+        recorder.ondataavailable = function (evt) {
+          if (token !== voiceCaptureToken) return;
+          if (evt && evt.data && evt.data.size > 0) {
+            voiceChunks.push(evt.data);
+          }
+        };
+
+        recorder.onerror = function () {
+          if (token !== voiceCaptureToken) return;
+          clearVoiceState();
+          showMediaError("Voice recording failed. Check your microphone and try again.");
+        };
+
+        recorder.onstop = function () {
+          stopVoiceTimer();
+          stopVoiceTracks(stream);
+          activeMediaRecorder = null;
+          if (token !== voiceCaptureToken) {
+            voiceChunks = [];
+            return;
+          }
+          var firstType = voiceChunks[0] && voiceChunks[0].type ? voiceChunks[0].type : "";
+          var finalMime = normalizeClientAudioMime((recorder && recorder.mimeType) || voiceMimeType || firstType);
+          var blob = new Blob(voiceChunks, { type: finalMime });
+          voiceChunks = [];
+
+          if (!blob.size) {
+            voiceState = "idle";
+            renderVoiceTray();
+            showMediaError("Recorded audio was empty. Check your microphone and try again.");
+            return;
+          }
+          if (blob.size > MAX_MEDIA_BYTES) {
+            voiceState = "idle";
+            renderVoiceTray();
+            showMediaError("Recorded audio exceeds the 10 MB size limit. Record a shorter clip.");
+            return;
+          }
+
+          var previewUrl =
+            typeof URL !== "undefined" && typeof URL.createObjectURL === "function"
+              ? URL.createObjectURL(blob)
+              : "";
+          var durationSec = Math.max(1, voiceElapsedSec || Math.round((Date.now() - voiceStartedAt) / 1000));
+          var ts = Date.now().toString(36);
+          pendingVoiceClip = {
+            id: "audio-" + ts + "-" + (++pasteCounter),
+            blob: blob,
+            url: previewUrl,
+            mime_type: finalMime,
+            bytes: blob.size,
+            durationSec: durationSec,
+            name: "voice-" + ts + extensionForAudioMime(finalMime),
+          };
+          voiceState = "preview";
+          renderVoiceTray(
+            voiceAutoStopped
+              ? "Max recording length reached (3:00). Listen, delete, or send."
+              : "Voice recording ready. Listen, delete, or send."
+          );
+        };
+
+        voiceState = "recording";
+        renderVoiceTray();
+        recorder.start(250);
+        voiceTimerInterval = setInterval(function () {
+          if (token !== voiceCaptureToken || voiceState !== "recording") {
+            stopVoiceTimer();
+            return;
+          }
+          voiceElapsedSec = Math.floor((Date.now() - voiceStartedAt) / 1000);
+          if (voiceTimerEl) {
+            voiceTimerEl.textContent = formatVoiceDuration(voiceElapsedSec) + " / " + formatVoiceDuration(MAX_VOICE_SECONDS);
+          }
+          if (voiceElapsedSec >= MAX_VOICE_SECONDS) {
+            stopVoiceRecording(true);
+          }
+        }, 1000);
+      })
+      .catch(function (err) {
+        if (token !== voiceCaptureToken) return;
+        clearVoiceState();
+        var errName = err && err.name ? String(err.name) : "";
+        if (errName === "NotAllowedError" || errName === "PermissionDeniedError") {
+          showMediaError("Microphone permission denied. Allow microphone access in browser settings and retry.");
+        } else if (errName === "NotFoundError" || errName === "DevicesNotFoundError") {
+          showMediaError("No microphone device was found.");
+        } else if (errName === "NotReadableError") {
+          showMediaError("Microphone is busy or unavailable in another application.");
+        } else {
+          showMediaError("Could not access microphone: " + ((err && err.message) || "unknown error"));
+        }
+      });
+  }
+
+  /** Encode a Blob to base64 using FileReader so it matches the HTTP attachment schema. */
+  function readBlobAsBase64(blob) {
+    return new Promise(function (resolve, reject) {
+      if (typeof FileReader === "undefined") {
+        reject(new Error("FileReader unavailable"));
+        return;
+      }
+      var reader = new FileReader();
+      reader.onload = function () {
+        var res = String(reader.result || "");
+        var idx = res.indexOf(",");
+        if (idx === -1) {
+          reject(new Error("Invalid audio data URL"));
+          return;
+        }
+        resolve(res.slice(idx + 1));
+      };
+      reader.onerror = function () {
+        reject(new Error("Could not read recorded audio"));
+      };
+      reader.readAsDataURL(blob);
+    });
+  }
+
+  if (btnRecordVoiceEl) {
+    btnRecordVoiceEl.addEventListener("click", function () {
+      startVoiceRecording();
+    });
+  }
+  if (btnVoiceStopEl) {
+    btnVoiceStopEl.addEventListener("click", function () {
+      stopVoiceRecording(false);
+    });
+  }
+  if (btnVoiceCancelEl) {
+    btnVoiceCancelEl.addEventListener("click", function () {
+      clearVoiceState();
+    });
+  }
+  if (btnVoiceDeleteEl) {
+    btnVoiceDeleteEl.addEventListener("click", function () {
+      clearVoiceState();
+    });
+  }
+  if (btnVoiceSendEl) {
+    btnVoiceSendEl.addEventListener("click", function () {
+      sendMessage();
+    });
+  }
+
   if (btnAttachMediaEl && mediaInputEl) {
     btnAttachMediaEl.addEventListener("click", function () {
       mediaInputEl.click();
@@ -2117,6 +2654,7 @@

   window.addEventListener("beforeunload", function () {
     saveDraft(activeSessionId);
+    clearVoiceState();
   });

   chatInputEl.addEventListener("paste", function (evt) {
diff --git a/tests/test_brain_viewer.py b/tests/test_brain_viewer.py
index a10cbcc..0e82548 100644
--- a/tests/test_brain_viewer.py
+++ b/tests/test_brain_viewer.py
@@ -51,7 +51,7 @@ def test_viewer_production_pbkdf2_iterations_pinned_at_600k():

 def _load_viewer_modules():
     mods = {}
-    for name in ("clock", "auth", "hub", "store", "acp_bridge", "server"):
+    for name in ("clock", "auth", "hub", "store", "audio", "acp_bridge", "server"):
         spec = importlib.util.spec_from_file_location(name, VIEWER_DIR / f"{name}.py")
         assert spec and spec.loader
         mod = importlib.util.module_from_spec(spec)
@@ -809,6 +809,8 @@ def test_ui_uses_cdn_mermaid_sse_done_turn_error_and_optgroup():
     assert 'role="tablist"' in index_html
     assert 'id="toggle-thoughts"' in index_html
     assert 'id="paste-chips"' in index_html
+    assert "btn-record-voice" in index_html and "btn-record-voice" in viewer_js
+    assert "voice-tray" in index_html and "voice-tray" in viewer_js
     assert "Copy XML" in viewer_js

     node = shutil.which("node")
@@ -2412,3 +2414,724 @@ def test_node_viewer_js_windowed_history_scroll_anchor_lazy_mermaid_and_cleanup(
     """
     res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
     assert res.returncode == 0, res.stderr + res.stdout
+
+
+def test_audio_transcoder_and_http_voice_matrix(tmp_path, monkeypatch):
+    """Verify AudioTranscoder and HTTP voice transcoding across Happy, Boundary, Negative, and Concurrency."""
+    import base64
+    import tempfile
+    from audio import AudioTranscodeError, AudioTranscoder, resolve_ffmpeg_bin
+    from server import create_app
+
+    ffmpeg_bin = resolve_ffmpeg_bin()
+    assert ffmpeg_bin, "Host ffmpeg binary is required for happy-path real transcoding test"
+
+    webm_path = tmp_path / "sample.webm"
+    gen = subprocess.run(
+        [
+            ffmpeg_bin,
+            "-nostdin",
+            "-hide_banner",
+            "-loglevel",
+            "error",
+            "-y",
+            "-f",
+            "lavfi",
+            "-i",
+            "sine=frequency=440:duration=0.5",
+            "-c:a",
+            "libopus",
+            "-f",
+            "webm",
+            str(webm_path),
+        ],
+        capture_output=True,
+        text=True,
+        check=False,
+    )
+    assert gen.returncode == 0, gen.stderr
+    webm_bytes = webm_path.read_bytes()
+    b64_webm = base64.b64encode(webm_bytes).decode("ascii")
+    b64_wav = base64.b64encode(b"RIFF\x24\x00\x00\x00WAVEfmt \x10\x00\x00\x00").decode("ascii")
+
+    users_file = _write_users(tmp_path)
+    db_file = tmp_path / "voice.sqlite"
+    recorded_prompts: list[list[object]] = []
+    caps_flag = {"image": True, "audio": True}
+
+    class _FakeVoiceConn:
+        async def initialize(self, **_kw):
+            return SimpleNamespace(
+                agent_info=SimpleNamespace(name="agy", version="1.0"),
+                agent_capabilities=s.AgentCapabilities(
+                    prompt_capabilities=s.PromptCapabilities(
+                        image=caps_flag["image"],
+                        audio=caps_flag["audio"],
+                    )
+                ),
+            )
+
+        async def new_session(self, **_kw):
+            return SimpleNamespace(session_id="acp-v1", config_options=[], modes=None)
+
+        async def prompt(self, *, prompt, session_id):
+            recorded_prompts.append(list(prompt))
+            return SimpleNamespace(stop_reason="end_turn", usage=None)
+
+        async def cancel(self, **_kw):
+            return None
+
+    async def _fake_connect(_spec, _client, _cwd):
+        return _FakeVoiceConn(), None, AsyncExitStack()
+
+    # 1. Happy (real FFmpeg + HTTP end-to-end + CSP media-src) & Boundary (canonical pass-through, non-bool transcode, 413)
+    app = create_app(db_path=db_file, users_path=users_file)
+    app.state.acp_bridge._connector = _fake_connect
+
+    async def _run_http():
+        transport = httpx.ASGITransport(app=app)
+        async with app.router.lifespan_context(app):
+            async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8110") as client:
+                login_res = await client.post("/api/login", json={"username": "admin", "password": "secret-pass"})
+                assert login_res.status_code == 200
+                csp = login_res.headers.get("content-security-policy", "")
+                assert "media-src 'self' blob:" in csp
+
+                created = await client.post("/api/sessions", json={"harness": "agy"})
+                assert created.status_code == 201
+                sid = created.json()["session"]["session_id"]
+
+                # Happy: webm/opus with transcode=True -> audio/wav (.wav)
+                q = app.state.hub.subscribe(sid)
+                try:
+                    ok = await client.post(
+                        f"/api/sessions/{sid}/prompt",
+                        json={
+                            "text": "",
+                            "pastes": [],
+                            "attachments": [
+                                {
+                                    "id": "v1",
+                                    "kind": "audio",
+                                    "name": "voice-1.webm",
+                                    "mime_type": "audio/webm; codecs=opus",
+                                    "data_b64": b64_webm,
+                                    "bytes": len(webm_bytes),
+                                    "transcode": True,
+                                }
+                            ],
+                        },
+                    )
+                    assert ok.status_code == 202, ok.text
+                    chips = ok.json()["user_message"]["pastes"]
+                    assert chips[0]["name"].endswith(".wav")
+                    assert chips[0]["bytes"] > 44
+                    assert chips[0]["preview"] == "audio/wav"
+                    while (await asyncio.wait_for(q.get(), timeout=2.0))[0] != "done":
+                        pass
+                finally:
+                    app.state.hub.unsubscribe(q)
+
+                # Boundary: non-boolean transcode -> 400
+                bad_flag = await client.post(
+                    f"/api/sessions/{sid}/prompt",
+                    json={
+                        "text": "",
+                        "attachments": [
+                            {
+                                "kind": "audio",
+                                "name": "v.wav",
+                                "mime_type": "audio/wav",
+                                "data_b64": b64_wav,
+                                "transcode": "yes",
+                            }
+                        ],
+                    },
+                )
+                assert bad_flag.status_code == 400
+
+                # Boundary: BRAIN_VIEWER_AUDIO_FORMAT=mp3 -> audio/mpeg (.mp3)
+                monkeypatch.setenv("BRAIN_VIEWER_AUDIO_FORMAT", "mp3")
+                q2 = app.state.hub.subscribe(sid)
+                try:
+                    ok_mp3 = await client.post(
+                        f"/api/sessions/{sid}/prompt",
+                        json={
+                            "text": "",
+                            "attachments": [
+                                {
+                                    "id": "v2",
+                                    "kind": "audio",
+                                    "name": "voice-2.webm",
+                                    "mime_type": "audio/webm;codecs=opus",
+                                    "data_b64": b64_webm,
+                                    "transcode": True,
+                                }
+                            ],
+                        },
+                    )
+                    assert ok_mp3.status_code == 202, ok_mp3.text
+                    mp3_chips = ok_mp3.json()["user_message"]["pastes"]
+                    assert mp3_chips[0]["name"].endswith(".mp3")
+                    assert mp3_chips[0]["preview"] == "audio/mpeg"
+                    while (await asyncio.wait_for(q2.get(), timeout=2.0))[0] != "done":
+                        pass
+                finally:
+                    app.state.hub.unsubscribe(q2)
+                monkeypatch.delenv("BRAIN_VIEWER_AUDIO_FORMAT", raising=False)
+
+                # Negative: missing ffmpeg -> 503 without persisting DB message
+                before_msgs = (await client.get(f"/api/sessions/{sid}")).json()["messages"]
+                monkeypatch.setenv("BRAIN_VIEWER_FFMPEG", "/nonexistent/ffmpeg")
+                res_503 = await client.post(
+                    f"/api/sessions/{sid}/prompt",
+                    json={
+                        "text": "",
+                        "attachments": [
+                            {
+                                "kind": "audio",
+                                "name": "v3.webm",
+                                "mime_type": "audio/webm",
+                                "data_b64": b64_webm,
+                                "transcode": True,
+                            }
+                        ],
+                    },
+                )
+                assert res_503.status_code == 503
+                after_msgs = (await client.get(f"/api/sessions/{sid}")).json()["messages"]
+                assert len(after_msgs) == len(before_msgs)
+                monkeypatch.delenv("BRAIN_VIEWER_FFMPEG", raising=False)
+
+                # Negative: corrupt audio -> 422 without persisting DB message or leaking bv-audio-* dirs
+                before_tmp = {p.name for p in Path(tempfile.gettempdir()).glob("bv-audio-*")}
+                res_422 = await client.post(
+                    f"/api/sessions/{sid}/prompt",
+                    json={
+                        "text": "",
+                        "attachments": [
+                            {
+                                "kind": "audio",
+                                "name": "corrupt.webm",
+                                "mime_type": "audio/webm",
+                                "data_b64": base64.b64encode(b"not-valid-audio-bytes").decode("ascii"),
+                                "transcode": True,
+                            }
+                        ],
+                    },
+                )
+                assert res_422.status_code == 422
+                after_tmp = {p.name for p in Path(tempfile.gettempdir()).glob("bv-audio-*")}
+                assert after_tmp == before_tmp
+                assert len((await client.get(f"/api/sessions/{sid}")).json()["messages"]) == len(before_msgs)
+
+                # Boundary: oversized transcoded output -> 413 without DB message
+                tiny_app = create_app(
+                    db_path=tmp_path / "tiny.sqlite",
+                    users_path=users_file,
+                    audio_transcoder=AudioTranscoder(max_output_bytes=16),
+                )
+                tiny_app.state.acp_bridge._connector = _fake_connect
+                async with tiny_app.router.lifespan_context(tiny_app):
+                    async with httpx.AsyncClient(
+                        transport=httpx.ASGITransport(app=tiny_app),
+                        base_url="http://127.0.0.1:8110",
+                    ) as tiny_client:
+                        assert (
+                            await tiny_client.post("/api/login", json={"username": "admin", "password": "secret-pass"})
+                        ).status_code == 200
+                        tiny_sid = (await tiny_client.post("/api/sessions", json={"harness": "agy"})).json()["session"]["session_id"]
+                        res_413 = await tiny_client.post(
+                            f"/api/sessions/{tiny_sid}/prompt",
+                            json={
+                                "text": "",
+                                "attachments": [
+                                    {
+                                        "kind": "audio",
+                                        "name": "v4.webm",
+                                        "mime_type": "audio/webm",
+                                        "data_b64": b64_webm,
+                                        "transcode": True,
+                                    }
+                                ],
+                            },
+                        )
+                        assert res_413.status_code == 413
+                        assert len((await tiny_client.get(f"/api/sessions/{tiny_sid}")).json()["messages"]) == 0
+
+                # Negative: session with prompt_capabilities.audio=False -> 400 without invoking FFmpeg
+                caps_flag["audio"] = False
+                no_aud_sid = (await client.post("/api/sessions", json={"harness": "agy"})).json()["session"]["session_id"]
+                called_ffmpeg = False
+
+                async def _fail_if_called(*_a, **_kw):
+                    nonlocal called_ffmpeg
+                    called_ffmpeg = True
+                    raise AssertionError("FFmpeg should not be invoked when audio capability is False")
+
+                monkeypatch.setattr(app.state.audio_transcoder, "transcode_attachment", _fail_if_called)
+                res_no_cap = await client.post(
+                    f"/api/sessions/{no_aud_sid}/prompt",
+                    json={
+                        "text": "",
+                        "attachments": [
+                            {
+                                "kind": "audio",
+                                "name": "v5.webm",
+                                "mime_type": "audio/webm",
+                                "data_b64": b64_webm,
+                                "transcode": True,
+                            }
+                        ],
+                    },
+                )
+                assert res_no_cap.status_code == 400
+                assert called_ffmpeg is False
+
+    asyncio.run(_run_http())
+
+    # Verify dispatched ACP audio_block from Happy path
+    wav_blocks = [b for b in recorded_prompts[0] if getattr(b, "type", None) == "audio"]
+    assert len(wav_blocks) == 1
+    assert wav_blocks[0].mime_type == "audio/wav"
+    decoded_wav = base64.b64decode(wav_blocks[0].data)
+    assert decoded_wav.startswith(b"RIFF") and b"WAVE" in decoded_wav[:16]
+
+    # Boundary: canonical audio/wav with transcode=False passes through without invoking FFmpeg,
+    # plus mocked argv (-t 200, -map 0:a:0), timeout -> 504 with clean temp dir, and Concurrency max_concurrency=1.
+    async def _run_unit_matrix():
+        t_pass = AudioTranscoder(ffmpeg_bin="/nonexistent/ffmpeg")
+        att = {"id": "a1", "kind": "audio", "name": "clip.wav", "mime_type": "audio/wav", "data_b64": b64_wav, "bytes": 24, "transcode": False}
+        assert t_pass.needs_transcode(att) is False
+        out_att = await t_pass.transcode_attachment(att)
+        assert "transcode" not in out_att
+        assert out_att["mime_type"] == "audio/wav"
+
+        captured_cmds: list[list[str]] = []
+        active = 0
+        peak_active = 0
+
+        class _FakeProc:
+            def __init__(self, cmd, *, hang=False):
+                self.cmd = cmd
+                self.hang = hang
+                self.returncode = 0
+                self.killed = False
+
+            async def communicate(self):
+                nonlocal active, peak_active
+                active += 1
+                peak_active = max(peak_active, active)
+                try:
+                    if self.hang:
+                        await asyncio.sleep(5)
+                        return b"", b""
+                    await asyncio.sleep(0.03)
+                    Path(self.cmd[-1]).write_bytes(b"RIFF\x24\x00\x00\x00WAVEfmt ")
+                    return b"", b""
+                finally:
+                    active -= 1
+
+            def kill(self):
+                self.killed = True
+                self.returncode = -9
+
+            async def wait(self):
+                return self.returncode
+
+        async def _fake_exec(*cmd, **_kw):
+            captured_cmds.append(list(cmd))
+            return _FakeProc(cmd, hang=False)
+
+        monkeypatch.setattr(asyncio, "create_subprocess_exec", _fake_exec)
+        t_conc = AudioTranscoder(ffmpeg_bin=ffmpeg_bin, max_concurrency=1)
+        res1, res2 = await asyncio.gather(t_conc.transcode_bytes(b"abc"), t_conc.transcode_bytes(b"def"))
+        assert res1[0].startswith(b"RIFF") and res2[0].startswith(b"RIFF")
+        assert peak_active == 1
+        assert "-t" in captured_cmds[0] and captured_cmds[0][captured_cmds[0].index("-t") + 1] == "200"
+        assert "-map" in captured_cmds[0] and captured_cmds[0][captured_cmds[0].index("-map") + 1] == "0:a:0"
+
+        # Negative: FFmpeg timeout -> 504 + kills proc + cleans temp dir
+        hung_procs: list[_FakeProc] = []
+
+        async def _fake_hang_exec(*cmd, **_kw):
+            p = _FakeProc(cmd, hang=True)
+            hung_procs.append(p)
+            return p
+
+        monkeypatch.setattr(asyncio, "create_subprocess_exec", _fake_hang_exec)
+        before_hang_tmp = {p.name for p in Path(tempfile.gettempdir()).glob("bv-audio-*")}
+        t_timeout = AudioTranscoder(ffmpeg_bin=ffmpeg_bin, timeout_seconds=0.1)
+        try:
+            await t_timeout.transcode_bytes(b"abc")
+            raise AssertionError("Expected AudioTranscodeError on timeout")
+        except AudioTranscodeError as exc:
+            assert exc.status_code == 504
+        assert hung_procs[0].killed is True
+        assert {p.name for p in Path(tempfile.gettempdir()).glob("bv-audio-*")} == before_hang_tmp
+
+    asyncio.run(_run_unit_matrix())
+
+
+def test_node_viewer_js_voice_recording_preview_delete_send_and_races():
+    """Verify viewer.js voice recording, preview, delete, send, errors, and track/URL cleanup via Node VM."""
+    node = shutil.which("node")
+    assert node, "node required"
+    script = r"""
+    const fs = require("fs");
+    const vm = require("vm");
+    const assert = require("assert");
+
+    function makeEl(id) {
+      const classes = new Set();
+      const listeners = {};
+      const el = {
+        id: id || "",
+        hidden: false,
+        disabled: false,
+        value: "",
+        src: "",
+        textContent: "",
+        innerHTML: "",
+        scrollHeight: 20,
+        scrollTop: 0,
+        clientHeight: 200,
+        children: [],
+        dataset: {},
+        style: {},
+        listeners,
+        classList: {
+          add: c => classes.add(c),
+          remove: c => classes.delete(c),
+          toggle: (c, f) => (f === undefined ? (classes.has(c) ? classes.delete(c) : classes.add(c)) : (f ? classes.add(c) : classes.delete(c))),
+          contains: c => classes.has(c),
+        },
+        appendChild: c => { c.parentNode = el; el.children.push(c); return c; },
+        insertBefore: (c, ref) => { c.parentNode = el; const i = ref ? el.children.indexOf(ref) : -1; if (i >= 0) el.children.splice(i, 0, c); else el.children.push(c); return c; },
+        replaceChild: (n, o) => { const i = el.children.indexOf(o); if (i !== -1) { el.children[i] = n; n.parentNode = el; o.parentNode = null; } return o; },
+        removeChild: c => { const i = el.children.indexOf(c); if (i !== -1) { el.children.splice(i, 1); c.parentNode = null; } return c; },
+        replaceChildren: (...nodes) => { el.children = []; nodes.forEach(n => el.appendChild(n)); },
+        addEventListener: (ev, fn) => { (listeners[ev] = listeners[ev] || []).push(fn); },
+        setAttribute: () => {},
+        removeAttribute: attr => { if (attr === "src") el.src = ""; },
+        querySelector: () => null,
+        querySelectorAll: () => [],
+        contains: () => false,
+        scrollIntoView: () => {},
+        focus: () => {},
+        pause: () => {},
+        click: () => { (listeners.click || []).forEach(fn => fn({ preventDefault: () => {} })); },
+      };
+      return el;
+    }
+
+    const elements = {};
+    [
+      "login-view", "viewer-view", "login-form", "login-username", "login-password", "login-error",
+      "inbox-sidebar", "sidebar-backdrop", "btn-sidebar-toggle", "active-chat-title",
+      "session-search", "inbox-filters", "session-controls", "harness-select",
+      "btn-new-chat", "btn-empty-new-chat", "config-controls", "toggle-thoughts",
+      "conn-badge", "btn-theme-toggle", "btn-logout", "acp-meta-bar", "session-tabs",
+      "feed-viewport", "feed-loading", "feed-error", "feed-error-text", "btn-retry-load",
+      "waiting-state", "load-older-bar", "btn-load-older", "load-older-status",
+      "feed", "jump-latest", "composer-form", "voice-tray", "voice-rec-dot", "voice-status",
+      "voice-timer", "voice-preview-audio", "voice-meta", "btn-voice-stop", "btn-voice-cancel",
+      "btn-voice-delete", "btn-voice-send", "paste-chips", "media-file-input",
+      "btn-attach-media", "btn-record-voice", "slash-menu", "chat-input", "composer-size",
+      "btn-slash-cmds", "btn-send", "btn-cancel"
+    ].forEach(id => { elements[id] = makeEl(id); });
+    elements["voice-tray"].hidden = true;
+    elements["btn-record-voice"].hidden = true;
+    elements["btn-attach-media"].hidden = true;
+
+    let trackStops = 0;
+    let nextStreamMode = "ok";
+    let pendingGUMResolve = null;
+    let holdGUM = false;
+    let recorderInstances = [];
+    let createdUrls = [];
+    let revokedUrls = [];
+    let promptBodies = [];
+    let nextPromptFail503 = false;
+    let emptyNextChunk = false;
+
+    const sessionsData = [
+      {
+        session_id: "s1",
+        harness: "agy",
+        title: "Audio Chat",
+        in_flight: false,
+        pinned: false,
+        archived: false,
+        meta: { prompt_capabilities: { image: false, audio: true } },
+        selected_config: {},
+      },
+      {
+        session_id: "s2",
+        harness: "agy",
+        title: "No Audio Chat",
+        in_flight: false,
+        pinned: false,
+        archived: false,
+        meta: { prompt_capabilities: { image: false, audio: false } },
+        selected_config: {},
+      },
+    ];
+
+    class FakeMediaRecorder {
+      constructor(stream, opts) {
+        this.stream = stream;
+        this.mimeType = (opts && opts.mimeType) || "audio/webm;codecs=opus";
+        this.state = "inactive";
+        this.ondataavailable = null;
+        this.onstop = null;
+        this.onerror = null;
+        recorderInstances.push(this);
+      }
+      start() {
+        this.state = "recording";
+        if (this.ondataavailable) {
+          this.ondataavailable({
+            data: { size: emptyNextChunk ? 0 : 128, type: this.mimeType },
+          });
+        }
+      }
+      stop() {
+        this.state = "inactive";
+        if (this.onstop) this.onstop();
+      }
+    }
+    FakeMediaRecorder.isTypeSupported = m => m === "audio/webm;codecs=opus";
+
+    class FakeBlob {
+      constructor(parts, opts) {
+        this.parts = parts || [];
+        this.type = (opts && opts.type) || "";
+        this.size = this.parts.reduce((acc, p) => acc + (p && p.size ? p.size : 0), 0);
+      }
+    }
+
+    class FakeFileReader {
+      readAsDataURL() {
+        this.result = "data:audio/webm;base64,T1BVU0RBVEE=";
+        if (this.onload) this.onload();
+      }
+    }
+
+    let intervals = [];
+    const sandbox = {
+      console,
+      Blob: FakeBlob,
+      FileReader: FakeFileReader,
+      MediaRecorder: FakeMediaRecorder,
+      URL: {
+        createObjectURL: () => {
+          const u = "blob:http://127.0.0.1:8110/voice-" + (createdUrls.length + 1);
+          createdUrls.push(u);
+          return u;
+        },
+        revokeObjectURL: u => {
+          revokedUrls.push(u);
+        },
+      },
+      navigator: {
+        mediaDevices: {
+          getUserMedia: () => {
+            if (holdGUM) {
+              return new Promise(resolve => { pendingGUMResolve = resolve; });
+            }
+            if (nextStreamMode === "denied") {
+              const err = new Error("Permission denied");
+              err.name = "NotAllowedError";
+              return Promise.reject(err);
+            }
+            return Promise.resolve({
+              getTracks: () => [{ stop: () => { trackStops += 1; } }],
+            });
+          },
+        },
+      },
+      document: {
+        documentElement: { setAttribute: () => {}, removeAttribute: () => {} },
+        hidden: false,
+        getElementById: id => elements[id] || makeEl(id),
+        createElement: tag => makeEl(tag),
+        createTextNode: text => ({ textContent: text, appendData: () => {} }),
+        addEventListener: () => {},
+      },
+      window: {
+        isSecureContext: true,
+        innerWidth: 1200,
+        addEventListener: () => {},
+        localStorage: { getItem: () => null, setItem: () => {}, removeItem: () => {} },
+      },
+      AbortController: class { abort() {} },
+      EventSource: class { close() {} },
+      TextEncoder: global.TextEncoder,
+      BrainViewerSegmenter: { segmentBrainOutput: c => [{ type: "markdown", raw: c }] },
+      BrainViewerMarkdown: { renderSafeMarkdown: c => c, sanitizeHtmlAllowlist: c => c },
+      fetch: (url, opts) => {
+        if (url === "/api/me") {
+          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ authenticated: true, username: "admin" })) });
+        }
+        if (url === "/api/harnesses") {
+          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ harnesses: [{ id: "agy", label: "agy" }] })) });
+        }
+        if (url === "/api/sessions") {
+          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ sessions: sessionsData })) });
+        }
+        if (url.startsWith("/api/sessions/s1") && (!opts || !opts.method || opts.method === "GET")) {
+          return Promise.resolve({
+            ok: true,
+            status: 200,
+            text: () => Promise.resolve(JSON.stringify({
+              session: sessionsData[0],
+              messages: [],
+              has_more: false,
+              oldest_seq: null,
+              total_messages: 0,
+            })),
+          });
+        }
+        if (url.startsWith("/api/sessions/s2") && (!opts || !opts.method || opts.method === "GET")) {
+          return Promise.resolve({
+            ok: true,
+            status: 200,
+            text: () => Promise.resolve(JSON.stringify({
+              session: sessionsData[1],
+              messages: [],
+              has_more: false,
+              oldest_seq: null,
+              total_messages: 0,
+            })),
+          });
+        }
+        if (url === "/api/sessions/s1/prompt" && opts && opts.method === "POST") {
+          const parsed = JSON.parse(opts.body);
+          promptBodies.push(parsed);
+          if (nextPromptFail503) {
+            nextPromptFail503 = false;
+            return Promise.resolve({
+              ok: false,
+              status: 503,
+              text: () => Promise.resolve(JSON.stringify({ error: "FFmpeg is not installed on the server host." })),
+            });
+          }
+          return Promise.resolve({
+            ok: true,
+            status: 202,
+            text: () => Promise.resolve(JSON.stringify({
+              accepted: true,
+              session: sessionsData[0],
+              user_message: {
+                message_id: "m-voice-1",
+                created_seq: 1,
+                role: "user",
+                content: "",
+                pastes: [{ id: "audio-1", name: "[audio] voice-1.wav", bytes: 24044, preview: "audio/wav" }],
+              },
+            })),
+          });
+        }
+        return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
+      },
+      setTimeout: fn => { fn(); return 1; },
+      clearTimeout: () => {},
+      setInterval: fn => { intervals.push(fn); return intervals.length; },
+      clearInterval: () => {},
+      requestAnimationFrame: fn => { fn(); return 1; },
+      cancelAnimationFrame: () => {},
+    };
+    sandbox.window.localStorage = sandbox.window.localStorage;
+    sandbox.window.BrainViewerSegmenter = sandbox.BrainViewerSegmenter;
+    sandbox.window.BrainViewerMarkdown = sandbox.BrainViewerMarkdown;
+    sandbox.globalThis = sandbox;
+    vm.runInNewContext(fs.readFileSync("mcp-brain-viewer/static/viewer.js", "utf8"), sandbox);
+
+    (async () => {
+      await new Promise(r => setImmediate(r));
+      await new Promise(r => setImmediate(r));
+
+      // Happy: audio=true reveals #btn-record-voice; record -> stop -> preview -> delete -> re-record -> send
+      assert.strictEqual(elements["btn-record-voice"].hidden, false, "record button visible on audio-capable session");
+      elements["btn-record-voice"].click();
+      await new Promise(r => setImmediate(r));
+      assert.strictEqual(elements["voice-tray"].hidden, false);
+      assert.strictEqual(elements["btn-voice-stop"].hidden, false);
+      assert.strictEqual(elements["btn-send"].disabled, true, "Send disabled while recording");
+
+      elements["btn-voice-stop"].click();
+      assert.strictEqual(trackStops, 1, "microphone track stopped on stop");
+      assert.strictEqual(elements["voice-preview-audio"].hidden, false);
+      assert.strictEqual(elements["voice-preview-audio"].src, createdUrls[0]);
+      assert.strictEqual(elements["btn-voice-delete"].hidden, false);
+      assert.strictEqual(elements["btn-voice-send"].hidden, false);
+
+      // Delete revokes blob URL and hides tray
+      elements["btn-voice-delete"].click();
+      assert(revokedUrls.includes(createdUrls[0]), "delete revokes preview blob URL");
+      assert.strictEqual(elements["voice-tray"].hidden, true);
+
+      // Re-record -> Boundary: 503 preserves preview blob URL -> retry -> 202 sends transcode=true & revokes URL
+      elements["btn-record-voice"].click();
+      await new Promise(r => setImmediate(r));
+      elements["btn-voice-stop"].click();
+      const clip2Url = createdUrls[1];
+      nextPromptFail503 = true;
+      elements["btn-voice-send"].click();
+      for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r));
+      assert.strictEqual(elements["feed-error"].hidden, false, "503 shows error");
+      assert(elements["feed-error-text"].textContent.includes("FFmpeg"), "expected 503 FFmpeg msg, got: " + elements["feed-error-text"].textContent + " | promptBodies=" + promptBodies.length);
+      assert.strictEqual(elements["voice-preview-audio"].hidden, false, "503 restores preview tray");
+      assert.strictEqual(revokedUrls.includes(clip2Url), false, "503 does not revoke preview URL");
+
+      elements["btn-voice-send"].click();
+      for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r));
+      assert.strictEqual(promptBodies[1].attachments[0].transcode, true);
+      assert.strictEqual(promptBodies[1].attachments[0].mime_type, "audio/webm;codecs=opus");
+      assert(revokedUrls.includes(clip2Url), "202 revokes preview blob URL");
+      assert.strictEqual(elements["voice-tray"].hidden, true);
+
+      // Negative: denied permission -> #feed-error + hidden tray
+      nextStreamMode = "denied";
+      elements["btn-record-voice"].click();
+      await new Promise(r => setImmediate(r));
+      assert.strictEqual(elements["feed-error"].hidden, false);
+      assert(elements["feed-error-text"].textContent.toLowerCase().includes("permission"));
+      assert.strictEqual(elements["voice-tray"].hidden, true);
+      nextStreamMode = "ok";
+
+      // Negative: 0-byte recording -> error, no preview
+      emptyNextChunk = true;
+      elements["btn-record-voice"].click();
+      await new Promise(r => setImmediate(r));
+      elements["btn-voice-stop"].click();
+      assert.strictEqual(elements["feed-error"].hidden, false);
+      assert.strictEqual(elements["voice-tray"].hidden, true);
+      emptyNextChunk = false;
+
+      // Concurrency/Race: switch tab while getUserMedia() is pending -> late resolve immediately stops track
+      holdGUM = true;
+      elements["btn-record-voice"].click();
+      elements["session-tabs"].children[1].children[0].children[0].click();
+      await new Promise(r => setImmediate(r));
+      assert.strictEqual(elements["btn-record-voice"].hidden, true, "s2 audio=false hides record button");
+      const stopsBefore = trackStops;
+      pendingGUMResolve({ getTracks: () => [{ stop: () => { trackStops += 1; } }] });
+      await new Promise(r => setImmediate(r));
+      assert.strictEqual(trackStops, stopsBefore + 1, "late getUserMedia stream stopped immediately after tab switch");
+      holdGUM = false;
+
+      // Concurrency/Race: logout while recording stops active track
+      elements["session-tabs"].children[0].children[0].children[0].click();
+      for (let i = 0; i < 4; i++) await new Promise(r => setImmediate(r));
+      elements["btn-record-voice"].click();
+      await new Promise(r => setImmediate(r));
+      const stopsBeforeLogout = trackStops;
+      elements["btn-logout"].click();
+      for (let i = 0; i < 4; i++) await new Promise(r => setImmediate(r));
+      assert.strictEqual(trackStops, stopsBeforeLogout + 1, "logout stops active microphone track");
+    })().catch(err => { console.error(err); process.exit(1); });
+    """
+    res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
+    assert res.returncode == 0, res.stderr + res.stdout
```
<!-- END_GIT_DIFF -->

# Task 487: BrainViewer Voice Recording, Preview, and FFmpeg HTTP Transcoding

**File:** `tasks/completed/487-brainviewer-voice-recording-ffmpeg-http.md`
**Source:** telegram
**Type:** feature
**Status:** closed
**Finished:** 2026-12-18T06:49:50Z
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
**Factual Git Diff:** Stored in Commit Hash: `0b1ac0a14f45836cbb7a313a7c86f888df737aa0`
<!-- END_GIT_DIFF -->

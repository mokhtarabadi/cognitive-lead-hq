# Brain ACP Chat Operator Guide

`mcp-brain-viewer` serves the loopback ACP Brain chat bridge and authenticated multi-tab web UI on `127.0.0.1:8110` (replaces the removed Brain Viewer MCP server).

## Run

```bash
uv run --with 'agent-client-protocol>=0.6,<1.0' --with 'starlette>=0.40' --with 'uvicorn>=0.30' python mcp-brain-viewer/server.py --host 127.0.0.1 --port 8110 --secure-cookies
```

Production runs via `services/mcp-brain-viewer.service` (user unit). State lives at `~/.local/state/mcp-brain-viewer/acp-chat.sqlite`.

## Auth & Security

- Login reuses `~/.config/opencode/planner-users.json` (PBKDF2). Missing file or `auth_enabled: false` fails closed with `401`.
- Disabling a user revokes active cookies and SSE streams immediately.
- Zero-tool Brain isolation: `acp_bridge.py` spawns only zero-tool `cognitive-brain` profiles (`agy`, `opencode`, `gemini`, `grok`) with `mcp_servers=[]` and denies all ACP permission/filesystem/terminal requests. `cursor-agent acp` remains excluded until it supports server-side tool disabling.

## Voice Recording & FFmpeg Transcoding

- **Browser capture (`#btn-record-voice`, `#voice-tray`):** Shown on sessions whose ACP harness advertises `prompt_capabilities.audio = true`. Requires HTTPS or `localhost` secure context (`navigator.mediaDevices.getUserMedia` + `MediaRecorder`), enforces a `3:00` (`180s`) clip ceiling and `10 MiB` cap, provides an inline `<audio controls>` `blob:` preview (`media-src 'self' blob:` CSP) with Delete/Cancel and retry-preserving `Send voice`, and releases `MediaStreamTrack`s and object URLs on stop, delete, tab switch, logout, and `202 Accepted`.
- **Server normalization (`mcp-brain-viewer/audio.py`):** `POST /api/sessions/{id}/prompt` validates `audio/*` MIME codec parameters (`normalize_media_mime`), fast-fails when `prompt_capabilities.audio` is `false`, passes clean canonical uploads (`audio/wav`, `audio/mpeg`, `audio/ogg`, `audio/flac`, `audio/aac` with `transcode=False`) through untouched, and normalizes browser recordings via FFmpeg to `audio/wav` (24 kHz mono PCM16, default) or `audio/mpeg` (192 kbps MP3 when `BRAIN_VIEWER_AUDIO_FORMAT=mp3`).
- **Hardening & errors:** Uses `asyncio.create_subprocess_exec` (no `shell=True`) with `-protocol_whitelist file` and magic-byte container demuxer allowlisting (`detect_audio_demuxer`) before `-i`, `-map 0:a:0 -vn -sn -dn -t 200` anti-bomb cap, `15s` timeout + `SIGKILL`, `asyncio.Semaphore(2)`, and `TemporaryDirectory` cleanup. Override binary path with `BRAIN_VIEWER_FFMPEG`. Surfaces HTTP `503` (missing FFmpeg), `422` (unrecognized/corrupt audio), `504` (timeout), and `413` (`> 10.5 MB` output).

## Focus Mode, Fullscreen & Sidebar Actions

- **Focus Mode (`#btn-focus-mode`, `Alt+Shift+F`):** Collapses `#inbox-sidebar`, `.app-header`, and `#acp-meta-bar` via `.chat-workspace.focus-mode`, expands `.feed` and `.composer-box` to `980px`, persists the preference in `localStorage` (`bv_focus_mode`), and keeps the floating `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`) pinned at the top-end corner so controls are always reachable.
- **Browser Fullscreen (`#btn-fullscreen-toggle`):** Pairs `.focus-mode` with `document.documentElement.requestFullscreen()` and syncs on `fullscreenchange`. If the Fullscreen API is unavailable or rejected, it falls back cleanly to CSS Focus Mode without throwing.
- **Escape & Shortcuts:** `Alt+Shift+F` toggles Focus Mode while authenticated; `Escape` unwinds strictly in order: inline rename -> `#slash-menu` -> open sidebar row actions -> mobile sidebar drawer -> Focus Mode + Browser Fullscreen.
- **Swipe-to-Reveal & `⋯` Row Actions:** Each sidebar session row exposes a `⋯` (`.session-more-btn`) toggle and supports horizontal touch swipe-left (open) / swipe-right (close) with a vertical-scroll guard (`|dx| > |dy| * 1.2`) and single-open exclusivity.

## Edge Routing

`brain.surfshield.org` proxies to `127.0.0.1:8110`. `/mcp` is removed (`404`).

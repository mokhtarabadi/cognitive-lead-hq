# Decisions: mcp-brain-viewer

## [2026-12-16] ADR-001: Single-process SSE viewer with loopback-only MCP

- **Context:** The Brain Review Workbench (Tasks 478-480) combined a chat UI, CLI runner spawning, saved-history import, and a resume websocket in one 8110 process. The Manager needs only the read-only rendering half: prompt-only `*-brain` agents push finished output and the browser shows it live.
- **Decision:** One process on `127.0.0.1:8110` serves FastMCP at `/mcp` (tools `render_output`, `viewer_status`) and the viewer HTTP/SSE routes. `/mcp` sits behind a pure-ASGI guard that rejects non-loopback peers and any proxy-forwarding header with 403, so the public tunnel can never reach MCP tools. Live updates use SSE with `Last-Event-ID` / `?since_seq=` catch-up replay plus a 3-second poll fallback in the browser. Auth reuses `planner-users.json` (PBKDF2) with immediate revocation via `UserStore.is_user_active`. Vetted dependency-free modules (clock, auth, safe-markdown, segmenter) were salvaged from the workbench before deletion.
- **Consequences:** Terminal `*-brain` agents keep only `brain-viewer` MCP tools and zero filesystem/bash tools. A slow or dropped browser never blocks writes (bounded hub queues, WAL store). Deleting the workbench removes runner spawning, import, and comment surfaces entirely.
- **Rollback:** Restore the workbench from git history and its user unit, disable `mcp-brain-viewer.service`, and revert the harness contract wiring in `scripts/build_antigravity_plugin.py` plus a harness regeneration.

## [2026-12-16] ADR-002: Named SSE ping and immediate stream revocation

- **Context:** SSE comment heartbeats (`: ping`) never reach a browser `EventSource`, so an idle viewer never left "Connecting..." and the 35s watchdog reconnected forever. A session checked only at connect also kept streaming after logout or disable. Stray WebSocket upgrades on the MCP mount answered with an HTTP body and crashed the ASGI protocol.
- **Decision:** `/api/events` emits `event: ping` on connect and on each heartbeat, and re-checks the live session before every replay row, heartbeat, and live push. The MCP guard closes every WebSocket with code 1008 and forwards only non-HTTP scopes such as lifespan. Each harness contract names its own launcher (`agy-brain`, `grok-brain`, `oc-brain`, `gemini-brain`, `claude-brain`).
- **Consequences:** The browser marks the stream live on `onopen` and on `ping`. Logout and a disabled user end the stream before the next frame. Generated `harnesses/*/prompts/brain-viewer.md` stays in both formatter exclusion lists.
- **Rollback:** Restore comment heartbeats, the single connect-time session check, and the `<harness-name>` placeholder, then regenerate the harnesses.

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

## Edge Routing

`brain.surfshield.org` proxies to `127.0.0.1:8110`. `/mcp` is removed (`404`).

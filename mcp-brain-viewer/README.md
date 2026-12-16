# Slice: mcp-brain-viewer

Loopback Streamable HTTP MCP server plus bare live web viewer for prompt-only Brain output. Terminal `*-brain` agents call `render_output` / `viewer_status`; the Manager reads rendered Markdown, OpenUI, Mermaid, and Hands XML cards in the browser. Nothing here spawns a CLI, reads the filesystem for prompts, or accepts remote MCP traffic.

## Files

- `server.py` — FastMCP (`brain-viewer`) mounted at `/mcp` behind a loopback-only ASGI guard, plus zero-input HTTP routes: viewer shell, `/api/health`, PBKDF2 login against `planner-users.json`, `/api/messages`, and `/api/events` SSE with `Last-Event-ID` catch-up. Pure-ASGI security headers (CSP, HSTS on effective HTTPS); loopback bind guard in `main()`.
- `store.py` — Single-table SQLite WAL ring store: monotonic `event_seq`, chunked append preserving `created_seq`, 512 KiB payload ceiling, bounded retention, auth sessions.
- `hub.py` — In-memory async pub/sub fan-out to connected SSE viewers with bounded per-client queues.
- `auth.py` — PBKDF2-HMAC-SHA256 login aligned with `mcp-planner-server/manage_users.py`, plus `UserStore.is_user_active` session revocation and a sliding login rate limiter. Salvaged from the removed workbench.
- `clock.py` — Injectable UTC clock (`Clock`, `SystemClock`, `FixedClock`). Salvaged from the removed workbench.
- `static/` — Zero-CDN viewer shell (`index.html`, `viewer.css`, `viewer.js`): SSE-first live feed with poll fallback and 35-second zombie watchdog. `safe-markdown.js` (escape-first Markdown + HTML allowlist) and `segmenter.js` (Markdown/OpenUI/Mermaid/Hands-XML splitter) are salvaged, dependency-free ports.

## Key Risks & Invariants

- `/mcp` is loopback-only: any non-loopback peer or any proxy-forwarding header (`X-Forwarded-*`, `CF-*`, `X-Real-IP`, `Forwarded`) gets `403 {"error": "forbidden"}`. The public tunnel route can serve the viewer shell and `/api/*` but never reaches MCP tools.
- Auth fails closed: a missing `planner-users.json` or `auth_enabled: false` rejects every login, and disabling a user revokes live cookies immediately via `is_user_active`.
- The viewer has zero prompt input, zero runner spawning, and zero comment storage. It only renders what `*-brain` agents push through `render_output`.
- Port `8110` is reused from the removed workbench; the service unit is `services/mcp-brain-viewer.service`.

# Slice: mcp-brain-viewer

Loopback Streamable HTTP MCP server plus bare live web viewer for prompt-only Brain output. Terminal `*-brain` agents call `render_output` / `viewer_status`; the Manager reads rendered Markdown, OpenUI, Mermaid, and Hands XML cards in the browser. Nothing here spawns a CLI, reads the filesystem for prompts, or accepts remote MCP traffic.

## Files

- `server.py` — FastMCP (`brain-viewer`) mounted at `/mcp` behind a loopback-only ASGI guard, plus zero-input HTTP routes: viewer shell, `/api/health`, PBKDF2 login against `planner-users.json`, `/api/projects`, `/api/messages?project=`, and `/api/events` SSE (also mounted at `/events`) with `Last-Event-ID` / `since_seq` / `after_seq` catch-up. Pure-ASGI security headers (CSP, HSTS on effective HTTPS); loopback bind guard in `main()`.
- `store.py` — Single-table SQLite WAL ring store: monotonic global `event_seq`, per-project feeds, chunked append preserving `created_seq` and the owning project, 512 KiB payload ceiling, bounded retention, auth sessions. Legacy files pick up the `project` column from `migrations/001_messages_project_up.sql`.
- `hub.py` — In-memory async pub/sub fan-out to connected SSE viewers with bounded per-client queues.
- `auth.py` — PBKDF2-HMAC-SHA256 login aligned with `mcp-planner-server/manage_users.py`, plus `UserStore.is_user_active` session revocation and a sliding login rate limiter. Salvaged from the removed workbench.
- `clock.py` — Injectable UTC clock (`Clock`, `SystemClock`, `FixedClock`). Salvaged from the removed workbench.
- `static/` — Zero-CDN viewer shell (`index.html`, `viewer.css`, `viewer.js`): SSE-first live feed with poll fallback and 35-second zombie watchdog. `safe-markdown.js` (escape-first Markdown + HTML allowlist) and `segmenter.js` (Markdown/OpenUI/Mermaid/Hands-XML splitter) are salvaged, dependency-free ports.

## Key Risks & Invariants

- `/mcp` is loopback-only: any non-loopback peer or any proxy-forwarding header (`X-Forwarded-*`, `CF-*`, `X-Real-IP`, `Forwarded`) gets `403 {"error": "forbidden"}`. The public tunnel route can serve the viewer shell and `/api/*` but never reaches MCP tools.
- Auth fails closed: a missing `planner-users.json` or `auth_enabled: false` rejects every login, and disabling a user revokes live cookies immediately via `is_user_active`.
- The viewer has zero prompt input, zero runner spawning, and zero comment storage. It only renders what `*-brain` agents push through `render_output`.
- Project identity is a slug matching `^[a-z0-9][a-z0-9._-]{0,63}$` after trim and lowercase. `render_output` precedence is the `project` argument, then header `X-Brain-Project`, then `/mcp?project=`, then `default`. An append with no hint stays on the card's project. A different project is rejected and the row is unchanged.
- `GET /api/projects` lists metadata (`project`, `message_count`, `latest_event_seq`, `latest_title`, `latest_updated_at`). `GET /api/messages?project=<slug>` and `GET /api/events?project=<slug>` (alias `GET /events`) return only that feed. A write also emits `event: projects` to every open stream with those metadata fields and no message body. A revoked `planner-users.json` session closes the stream before the next message, project summary, or ping. The browser stores `?project=` and drops a frame whose project does not match the open feed. Mermaid segments stay escaped source.
- Port `8110` is reused from the removed workbench; the service unit is `services/mcp-brain-viewer.service`.

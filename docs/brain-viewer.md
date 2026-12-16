# Brain Viewer Operator Guide

`mcp-brain-viewer` replaces the removed Brain Review Workbench (Tasks 478-480). One loopback process on `127.0.0.1:8110` serves two surfaces:

- **MCP at `/mcp`** — `render_output` and `viewer_status` tools for terminal `*-brain` agents. Loopback-only: any non-loopback peer or proxy-forwarding header (`X-Forwarded-*`, `CF-*`, `X-Real-IP`, `Forwarded`) receives `403 {"error": "forbidden"}`.
- **Web viewer at `/`** — authenticated live feed. SSE (`/api/events`) replays missed messages via `Last-Event-ID` / `?since_seq=` and streams new pushes; the browser falls back to 3-second polling when SSE fails twice. Cards render Markdown, OpenUI, Mermaid, and verbatim Hands XML (copy button) through an escape-first allowlist.

## Run

```bash
uv run --with 'mcp[cli]>=1.0,<2.0' python mcp-brain-viewer/server.py --host 127.0.0.1 --port 8110 --secure-cookies
```

Production runs via `services/mcp-brain-viewer.service` (user unit). State lives at `~/.local/state/mcp-brain-viewer/viewer.sqlite` (override `--db-path`).

## Auth

Login reuses `~/.config/opencode/planner-users.json` (PBKDF2, same file as the Planner). A missing file or `auth_enabled: false` fails closed with 401. Session cookies are `HttpOnly`, `SameSite=Lax`, and `Secure` on effective HTTPS (direct or first forwarded hop). Disabling a user in the users file revokes live cookies immediately. Login is rate-limited (5 failures per 5 minutes per IP+user, then `429`).

## Edge routing

`brain.surfshield.org` reaches this process through the existing tunnel/Caddy route to `127.0.0.1:8110`. `/` and `/api/*` work publicly behind login; `/mcp` always returns 403 from the public edge because tunnel requests carry forwarding headers. No `/mcp` ingress rule change is required.

## Harness wiring

Each `*-brain` profile registers only the `brain-viewer` MCP server (`http://127.0.0.1:8110/mcp`) and carries the `<brain_viewer_output_contract>`: substantive replies go through `render_output`, terminal replies stay a 2-3 line confirmation, and any tool failure falls back to printing the full response in the terminal. See `mcp-brain-viewer/DECISIONS.md` ADR-001.

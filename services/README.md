# Slice: services

## Duties

OS service singletons for MCP daemons: systemd units plus launchd plists and Windows singleton template. Guarantees one loopback-only instance per daemon.

## Files

- `mcp-context.service` / `mcp-brain.service` / `mcp-lint.service` / `mcp-memory.service` — systemd units (streamable HTTP, loopback only).
- `mcp-planner.service` — Planner singleton on `127.0.0.1:8108`: the capacity-aware, QA-gated planning layer over `tasks/` Markdown, serving the MCP endpoint at `/mcp` and the standalone dashboard at `/` plus `/api/status`. Reads `PLANNER_PROJECT_ROOT` (default: nearest ancestor of the working directory holding `tasks/`); `PLANNER_PROJECTS` feeds the dashboard's project switcher. Needs no credentials.
- `mcp-browser.service` — Browser QA singleton on `127.0.0.1:8109`: loopback Streamable HTTP wrapper around pinned Microsoft `@playwright/mcp@0.0.88` (`--headless --isolated`, `MemoryMax=1536M`, `TasksMax=256`, `TZ=UTC`, zero secrets) for local web UI verification, separate from `blowsh` (`:8107`). See `mcp-browser-server/README.md`.
- `brain-viewer.service` — Brain ACP Chat singleton on `127.0.0.1:8110`: loopback ACP stdio bridge (`acp_bridge.py`, zero-tool `cognitive-brain` subprocesses) plus the authenticated two-pane chat UI, `/api/sessions`, and `/api/events` SSE. FastMCP and `/mcp` are removed (`/mcp` returns `404`). See `docs/brain-viewer.md`.
- `code-server.service` — Browser VS Code IDE on `127.0.0.1:8080` (optional): loopback `code-server` paired with the integrated right-side terminal for Hands launchers (`agy-hands`, `oc-hands`, `grok-hands`). See `docs/code-server.md`.
- `mcp-telegram.service` — Telegram sync service unit.
- `web-shell.service` — Browser web shell: `ttyd` + `tmux` on `127.0.0.1:7681` with an OSC 52 clipboard bridge. Credentials live in `~/.config/web-shell/env` (`EnvironmentFile`, mode 0600, zero secrets in the unit); `KillMode=process` keeps tmux sessions alive across restarts. See `docs/web-shell.md`.
- `zen-bridge.service` — not an MCP daemon: the optional loopback gateway sidecar on `127.0.0.1:8081` (retired from the Brain `brain_turn` path; Brain turns use loopback Brain ACP Chat relay). Reads the single global `.env` and launches through the venv built by `uv`.
- `acp-opencode.service` / `acp-agy.service` / `acp-grok.service` / `acp-cursor.service` / `acp-gemini.service` — Persistent ACP daemons (not MCP): each keeps one CLI agent child alive behind a `0600` Unix socket under `$XDG_RUNTIME_DIR/cognitive-lead-acp/` so Zed Remote SSH disconnects never kill sessions. `ExecStart` runs `%h/.config/opencode/scripts/acp-hands.sh serve <cli>` with `KillMode=mixed` and `TimeoutStopSec=15`; zero secrets in unit files. See `scripts/acp_daemon.py` and ADR-004/ADR-005.
- `launchd/ai.cognitivelead.mcp-*.plist` — macOS launchd singletons mirroring the systemd units.
- `windows/mcp-singleton-template.xml` — Windows singleton template.

## Key Risks & Invariants

- Singleton invariant: exactly one instance per daemon; duplicates cause port/state conflicts.
- Bind loopback only; never expose MCP HTTP to the network.
- Unit `ExecStart` paths must track the deployed checkout layout (`%h/.config/opencode/...`).

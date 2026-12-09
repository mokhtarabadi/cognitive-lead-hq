# Architectural Decisions: services

## [2026-10-06] ADR-001: Initial Slice Baseline

- **Context:** Baseline documentation initialized via init-folder-docs.
- **Decision:** Adopting Living Folder Docs standard for this component.
- **Consequences:** All future structural or contract changes must be recorded here.
- **Rollback:** N/A (baseline adoption).

## [2026-10-23] ADR-002: the loopback gateway bridge is provisioned from this slice

- **Context:** The Brain's provider hop (`127.0.0.1:8081`) was owned by the
  `code-server` homelab repo while its only consumer lived here, so every
  behavioural change landed in a repo that did not own the need.
- **Decision:** `zen-bridge.service` (renamed from `zen-proxy.service` on
  2026-11-27) ships here next to the MCP units, points
  `ExecStart` at `~/.config/opencode/zen-bridge/.venv/bin/python`, and reads
  the single global `~/.config/opencode/.env`. It stays out of the `mcp-*`
  naming because it speaks the OpenAI API, not MCP.
- **Consequences:** One provisioning pass installs every loopback service;
  the Brain's provider and its consumer share a repo and an `.env`.

- **Rollback:** Restore the unit from the `code-server` history and re-point
  the path; no other service depends on it.

## [2026-12-09] ADR-003: web-shell.service keeps secrets out of the unit and tmux alive across restarts

- **Context:** The web shell needs a basic-auth credential to serve `ttyd`, but unit files are world-readable in the repo and visible via `systemctl show`. Credential rotation must not kill running agents in `tmux`.
- **Decision:** `services/web-shell.service` reads `EnvironmentFile=%h/.config/web-shell/env` (directory `0700`, file `0600`, created at install, never committed) and sets `KillMode=process` so restarts replace only the `ttyd` process while the `tmux` server and its sessions survive.
- **Consequences:** Install step must create the env file (documented in `docs/web-shell.md`); a missing file fails the unit fast instead of serving an open shell.
- **Rollback:** Remove the unit and the env file; fall back to manual `bash scripts/web-shell.sh` launch.

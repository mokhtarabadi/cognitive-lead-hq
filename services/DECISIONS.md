# Architectural Decisions: services

## [2026-12-29] ADR-007: Retire `mcp-brain.service` and `ai.cognitivelead.mcp-brain.plist`

- **Context:** Automatic `brain_turn`, `mcp-brain-bridge`, and `relay_v2` are retired in favor of a single clean manual Brain ACP Chat workflow (`O1`).
- **Decision:** Delete `services/mcp-brain.service` and `services/launchd/ai.cognitivelead.mcp-brain.plist`, drop `brain-viewer.service` `--with 'httpx>=0.27'` if unused after removing `telegram_notifier.py`, and keep historical ADR-006 untouched.
- **Consequences:** 7 loopback MCP singletons remain (`8101-8103`, `8106-8109`). Port `8105` joins `8104` as retired.
- **Rollback:** Restore both unit files from git history and re-enable `mcp-brain.service`.

## [2026-12-29] ADR-006: Pin `WorkingDirectory` on `mcp-brain.service` and drop hardcoded NVM Node path in `brain-viewer.service`

- **Context:** `services/mcp-brain.service` lacked `WorkingDirectory=`, causing `Path.cwd()` lookups to resolve against `%h`. `services/brain-viewer.service` pinned `%h/.nvm/versions/node/v26.13.1/bin`, breaking `node`-wrapped CLIs on NVM Node upgrades.
- **Decision:** Set `WorkingDirectory=%h/.config/opencode/mcp-brain-bridge` on `mcp-brain.service` and strip the version-pinned NVM segment from `brain-viewer.service` `Environment=PATH`.
- **Consequences:** Bridge `.env` and cwd lookups resolve deterministically, and `brain-viewer.service` survives Node upgrades.
- **Rollback:** Remove `WorkingDirectory=` from `services/mcp-brain.service` and restore the NVM bin path in `services/brain-viewer.service`.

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

## [2026-12-12] ADR-004: Persistent ACP daemon user units with ZAC-preserving agy flags

- **Context:** Zed Remote SSH disconnects kill per-connection ACP subprocesses, so each CLI needs a long-lived daemon behind a user-private Unix socket (`scripts/acp_daemon.py`). For Antigravity the obvious launch flag `--dangerously-skip-permissions` would silently disable the `git add/checkout/commit/push` deny rules in `~/.gemini/antigravity-cli/settings.json` that preserve Zero-Autonomous-Commit inside ACP sessions; live probes proved `agy acp --agent cognitive-executor` answers `initialize` cleanly without it.
- **Decision:** Ship `acp-opencode.service`, `acp-agy.service`, and `acp-grok.service` as `systemd --user` units with `%h/`-pathed `ExecStart` (`%h/.config/opencode/scripts/acp-hands.sh serve <cli>`), `Restart=always`, and zero secrets. The wrapper serves `agy` as `agy acp --agent cognitive-executor` and only appends `--dangerously-skip-permissions` when `ACP_AGY_SKIP_PERMISSIONS=1` is explicitly set; `grok` is served with `--always-approve --no-auto-update` so the ZAC-gated tool flow stays non-interactive while background updates cannot corrupt stdout JSON-RPC.
- **Consequences:** The three units install with the same one-pass provisioning as the MCP singletons; sockets stay `0600` inside a `0700` runtime dir, so unattended session persistence costs no network exposure. Antigravity permission prompts inside Zed resolve through the settings.json allow/ask/deny rules instead of a blanket skip. The units are inert until deployed and enabled in the later global-sync wave step.
- **Rollback:** Remove the three `acp-*.service` repo files (and their installed copies when deployed); Zed launches each CLI directly over stdio again and sessions die on SSH disconnect.

## [2026-12-18] ADR-005: `KillMode=mixed` and `TimeoutStopSec=15` for ACP Daemon Units

- **Context:** Systemd's default `KillMode=control-group` and `TimeoutStopSec=90s` caused `systemctl --user stop` on `acp-agy.service` and `acp-grok.service` to hang for 90 seconds before sending `SIGKILL`, marking stopped units as `failed`.
- **Decision:** Set `KillMode=mixed` and `TimeoutStopSec=15` across all five `services/acp-{opencode,agy,grok,cursor,gemini}.service` units so systemd sends `SIGTERM` to the main `acp_daemon.py` process (allowing its process-group teardown to run cleanly) and caps stop escalation at 15 seconds.
- **Consequences:** `systemctl --user stop` and `restart` complete within seconds without 90-second hangs, and any lingering cgroup processes are cleaned up at 15 seconds.
- **Rollback:** Remove `KillMode=mixed` and `TimeoutStopSec=15` from `services/acp-*.service` and reload systemd.

## [2026-12-19] ADR-006: `mcp-browser.service` loopback singleton with memory and task caps

- **Context:** Agents need a shared headless Chromium MCP server on `127.0.0.1:8109/mcp` for local UI verification without spawning per-session browsers or breaching `blowsh`'s (`:8107`) public-web SSRF boundary.
- **Decision:** Ship `services/mcp-browser.service` invoking `%h/.config/opencode/mcp-browser-server/run-browser-mcp.sh` with `TZ=UTC`, `MCP_BROWSER_HOST=127.0.0.1`, `MCP_BROWSER_PORT=8109`, `Restart=always`, `MemoryMax=1536M`, `TasksMax=256`, and zero secrets.
- **Consequences:** One bounded singleton serves all 8 harnesses; host provisioning and Chromium binary installation run separately after Task 494 closure.
- **Rollback:** Remove `services/mcp-browser.service` (and installed copy if deployed) and reload systemd user units.

# Architectural Decisions: mcp-browser-server

## [2026-12-19] ADR-001: Pin `@playwright/mcp@0.0.88` on loopback Streamable HTTP `:8109`

- **Context:** Agents need interactive headless Chromium verification (accessibility-tree snapshots, console errors, network status/headers, media/theme emulation, and optional screenshots) for local web UIs (`brain-viewer`, `web-shell`, `mcp-planner`, and downstream apps). `blowsh` (`:8107`) is strictly read-only public-web search/crawl behind SSRF guards and cannot reach host `127.0.0.1` or perform interactive UI assertions.
- **Decision:** Adopt Option O1 — pinned Microsoft `@playwright/mcp@0.0.88` (`node_modules/.bin/playwright-mcp`) wrapped by DSP launcher `run-browser-mcp.sh` and `services/mcp-browser.service` on `http://127.0.0.1:8109/mcp` with `--headless --isolated`, `MemoryMax=1536M`, and `TasksMax=256`. Rejected alternatives:
  - **O2 (`pinchtab`):** Go HTTP server with strong defaults, but its MCP bridge (`pinchtab-mcp`) is `stdio` rather than native Streamable HTTP.
  - **O3 (`chrome-devtools-mcp`):** `stdio`-only default requiring a custom HTTP proxy wrapper.
  - **O4 (`lightpanda` / `agent-browser`):** Lightpanda lacks full Chromium CSS layout, Canvas/WebGL, and screenshot fidelity; `agent-browser` is CLI-first `stdio`.
  - **Retired `@josuegalre/openchamber-server-browser`:** Coupled to removed OpenChamber UI; stays purged.
- **Tradeoffs:**
  - `T1`: Active Chromium RAM (~200–500 MB) bounded via systemd `MemoryMax=1536M` and `TasksMax=256`.
  - `T2`: Host provisioning (`~/.config/`, Chromium binary download, systemd enable/start) deferred to an explicit post-closure operator pass; workspace install skips browser download (`PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1`) while still verifying live MCP `initialize` + `tools/list`.
  - `T3`: Local UI QA (`:8109`) remains strictly isolated from public-internet `blowsh` (`:8107`).
- **Consequences:** All 8 harnesses gain one shared loopback Streamable HTTP `browser` MCP server with zero per-agent browser spawn overhead and exact `tools/list` parity verified in `tests/test_browser_mcp.py`.
- **Rollback:** Revert the Task 494 changes across `mcp-browser-server/`, `services/mcp-browser.service`, `skill-templates/browser-qa/`, `agents/cognitive-executor.md`, `opencode.json`, `harnesses/`, `scripts/build_antigravity_plugin.py`, and `prompts/fragments/`, then remove untracked `mcp-browser-server/node_modules/`.

## [2026-12-20] ADR-002: Headless Linux Portability via Validated Launcher Env Vars and Env-Only Drop-In

- **Context:** On headless Ubuntu/AppArmor hosts, Chromium may require `--no-sandbox` and an explicit `--executable-path` pointing at Playwright's `chrome-headless-shell`, and non-interactive `systemd --user` units often lack `nvm`'s `node` directory on `PATH`. Using a systemd `ExecStart=` override to invoke `playwright-mcp` directly bypasses `run-browser-mcp.sh` and drops loopback binding and flag-injection validation.
- **Decision:** Keep `services/mcp-browser.service` portable and untouched (`ExecStart=.../run-browser-mcp.sh`). Add three strictly validated optional environment variables to `mcp-browser-server/run-browser-mcp.sh`: `MCP_BROWSER_NO_SANDBOX` (`0` or `1`), `MCP_BROWSER_EXECUTABLE_PATH` (clean absolute executable path without traversal/whitespace/leading `-`), and `MCP_BROWSER_NODE_DIR` (clean absolute directory containing executable `node`), plus an automatic version-sorted `~/.nvm/versions/node/*/bin` `PATH` fallback when `node` is missing. Configure host-specific overrides strictly via `Environment=` lines in `~/.config/systemd/user/mcp-browser.service.d/override.conf`.
- **Consequences:** All host deployments keep uniform loopback, DSP, and flag-injection enforcement while supporting AppArmor/headless Linux and `nvm`-managed Node installs without hardcoding user paths in the repo unit file.
- **Rollback:** Revert `mcp-browser-server/run-browser-mcp.sh` and restore the previous `override.conf`, then run `systemctl --user daemon-reload && systemctl --user restart mcp-browser.service`.

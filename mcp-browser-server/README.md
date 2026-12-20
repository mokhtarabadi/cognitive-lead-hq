# Slice: mcp-browser-server

## Duties

Loopback Streamable HTTP wrapper around pinned Microsoft `@playwright/mcp@0.0.88` (`http://127.0.0.1:8109/mcp`) for headless Chromium UI verification, YAML accessibility-tree snapshots, console/network assertions, and optional visual screenshots against local web applications.

Stays strictly separate from `blowsh` (`http://127.0.0.1:8107/mcp`), which handles public-internet search, fetch, and crawl behind SSRF guards.

## Files

- `package.json` — Pins `@playwright/mcp` to `0.0.88` (`node_modules/.bin/playwright-mcp`, `engines.node >=20` in upstream package).
- `.gitignore` — Excludes `node_modules/`, `package-lock.json`, `.npm-cache/`, `output/`, and `*.log`.
- `run-browser-mcp.sh` — Defensive-Shell-Protocol launcher (`set -euo pipefail`, zero `2>/dev/null`), enforcing loopback host (`127.0.0.1`/`::1`), unprivileged port bounds (`1024..65535`), strict override validation, and `--dry-run`.
- `README.md` — This file.
- `DECISIONS.md` — Architectural decision records (`ADR-001`, `ADR-002`).

## Verified CLI Flags & Environment Contract

Verified directly against `mcp-browser-server/node_modules/.bin/playwright-mcp --help` (`@playwright/mcp@0.0.88`, server `Playwright 1.67.0-alpha-2026-12-17`, MCP protocol `2025-03-26`):

| Env var | Launcher flag | Default | Notes |
| --- | --- | --- | --- |
| `MCP_BROWSER_HOST` | `--host` | `127.0.0.1` | Strictly `127.0.0.1` or `::1`; anything else exits `2`. |
| `MCP_BROWSER_PORT` | `--port` | `8109` | Strictly `1024..65535` without leading zero. |
| *(always on)* | `--headless` | enabled | Runs Chromium headless. |
| *(always on)* | `--isolated` | enabled | Ephemeral in-memory browser profile; nothing persisted to disk. |
| `MCP_BROWSER_ALLOWED_HOSTS` | `--allowed-hosts` | *(omitted)* | Optional comma-separated explicit `host[:port]` list (rejects wildcard `*`, leading `-`, empty items). Omitted by default because upstream matches `Host` including port when overridden, whereas the built-in default safely permits `localhost`, loopback IPs, and `--host`. |
| `MCP_BROWSER_ALLOWED_ORIGINS` | `--allowed-origins` | *(omitted)* | Optional semicolon-separated explicit `http://` or `https://` origins (rejects `file://`, leading `-`, empty segments, whitespace, shell metacharacters). |
| `MCP_BROWSER_VIEWPORT` | `--viewport-size` | *(omitted)* | Optional `WxH` pixels (e.g. `1280x800`). |
| `MCP_BROWSER_NO_SANDBOX` | `--no-sandbox` | `0` | Strictly `0` or `1`; set `1` on headless Linux / AppArmor hosts where Chromium's user-namespace sandbox is blocked. |
| `MCP_BROWSER_EXECUTABLE_PATH` | `--executable-path` | *(omitted)* | Optional clean absolute path to an executable browser binary (e.g. Playwright `chrome-headless-shell`). Rejects traversal, whitespace, leading `-`, and shell metacharacters (exit `2`); missing/non-executable exits `1`. |
| `MCP_BROWSER_NODE_DIR` | *(prepended to `PATH`)* | *(auto `nvm` fallback)* | Optional clean absolute directory containing an executable `node` binary. When unset and `node` is absent from `PATH`, the launcher automatically picks the highest executable `~/.nvm/versions/node/*/bin` without sourcing `nvm.sh`. |
| `MCP_BROWSER_BIN` | *(argv[0])* | `node_modules/.bin/playwright-mcp` | Optional explicit executable override. |

## Verified MCP Tool Catalog (`tools/list`, 25 tools)

Every tool below was captured live from `POST http://127.0.0.1:<port>/mcp` (`tools/list`) on `@playwright/mcp@0.0.88`:

### Navigation & Lifecycle
- `browser_navigate` (req: `url`) — Navigate to a URL.
- `browser_navigate_back` — Go back in history.
- `browser_tabs` (req: `action`; props: `action`, `index`, `url`, `isolatedContext`) — List, create, close, or select tabs.
- `browser_wait_for` (props: `time`, `text`, `textGone`) — Wait for text/time condition.
- `browser_close` — Close the browser and all open tabs.

### Inspection & Diagnostics
- `browser_snapshot` (props: `target`, `filename`, `depth`, `boxes`) — Capture YAML accessibility tree snapshot (preferred over screenshots).
- `browser_find` (props: `text`, `regex`, `maxResults`, `filename`) — Search current accessibility snapshot cheaply by text or regex.
- `browser_console_messages` (req: `level`; props: `level`, `all`, `filename`) — Return console messages from page and service workers.
- `browser_network_requests` (req: `static`; props: `static`, `filter`, `all`, `filename`) — List up to 1000 recent network requests.
- `browser_network_request` (req: `index`; props: `index`, `part`, `filename`) — Inspect headers/body of one numbered request.
- `browser_take_screenshot` (req: `scale`; props: `element`, `target`, `type`, `filename`, `fullPage`, `scale`, `omitBackground`) — Capture PNG/JPEG screenshot.

### Interaction & Emulation
- `browser_click` (req: `target`; props: `element`, `target`, `doubleClick`, `button`, `modifiers`) — Click an element.
- `browser_type` (req: `target`, `text`; props: `element`, `target`, `text`, `submit`, `slowly`) — Type into editable element.
- `browser_fill_form` (req: `fields`) — Fill multiple form fields.
- `browser_select_option` (req: `target`, `values`) — Select dropdown option(s).
- `browser_hover` (req: `target`) — Hover over element.
- `browser_drag` (req: `startTarget`, `endTarget`) — Drag and drop between elements.
- `browser_press_key` (req: `key`) — Press a keyboard key.
- `browser_handle_dialog` (req: `accept`; props: `accept`, `promptText`) — Handle alert/confirm/prompt dialog.
- `browser_file_upload` (props: `paths`) — Upload file(s).
- `browser_drop` (req: `target`; props: `element`, `target`, `paths`, `data`) — Drop files or MIME data onto element.
- `browser_resize` (req: `width`, `height`) — Resize browser viewport.
- `browser_emulate_media` (props: `colorScheme`, `reducedMotion`, `forcedColors`, `contrast`, `media`) — Emulate CSS media features (light/dark, contrast, reduced motion).

### Evaluation (Use With Caution)
- `browser_evaluate` (req: `function`; props: `element`, `target`, `function`, `filename`, `format`) — Evaluate JS expression on page/element.
- `browser_run_code_unsafe` (props: `code`, `filename`) — **RCE-equivalent** arbitrary JS inside the Playwright server process. Avoid during standard local UI QA.

## Security & Isolation

- Loopback-only (`127.0.0.1` or `::1`), zero auth on loopback, consistent with all sibling MCP singletons.
- `--headless` and `--isolated` prevent disk profile leaks and cross-run cookie contamination.
- `services/mcp-browser.service` bounds Chromium via `MemoryMax=1536M` and `TasksMax=256`.
- Local-only UI QA (`:8109`) never shares runtime or cookies with `blowsh` (`:8107`).
- Never store credentials in the unit file or commit `node_modules/`.
- `@playwright/mcp@0.0.88` ships no CLI flag to remove `browser_run_code_unsafe`, so defense-in-depth denies it at the harness permission layer (`opencode.json`, `harnesses/cognitive-lead-opencode/opencode.json.template`, `harnesses/cognitive-lead-agy/settings.json.template`, `harnesses/cognitive-lead-cursor/cli-config.permissions.json`, `harnesses/cognitive-lead-gemini/gemini-extension.json`, and `harnesses/cognitive-lead-gemini/policies/zac.toml`).

## Key Risks & Invariants

- Do not pass `--allowed-hosts localhost,127.0.0.1` without ports — `@playwright/mcp@0.0.88` rejects `Host: 127.0.0.1:<port>` with HTTP `403`. Rely on the built-in default or pass explicit `host:port` entries.
- Always call `browser_close` after QA runs so the shared singleton does not accumulate idle tabs.

## Host Provisioning (Post-Closure Operator Runbook)

1. Sync `mcp-browser-server/` and `services/mcp-browser.service` to `~/.config/opencode/` and `~/.config/systemd/user/`.
2. Install packages (`npm install --no-package-lock`) and Chromium (`npx playwright install chromium`).
3. Verify `bash ~/.config/opencode/mcp-browser-server/run-browser-mcp.sh --dry-run`.
4. Enable and start: `systemctl --user daemon-reload && systemctl --user enable --now mcp-browser.service`.

### Headless Linux / AppArmor Systemd Drop-In (Env-Only)

Never override `ExecStart=` to call `playwright-mcp` directly (that bypasses loopback, flag-injection, and path validation in `run-browser-mcp.sh`). Instead, add an env-only drop-in at `~/.config/systemd/user/mcp-browser.service.d/override.conf`:

```ini
[Service]
Environment=MCP_BROWSER_NODE_DIR=/path/to/node/bin
Environment=MCP_BROWSER_NO_SANDBOX=1
Environment=MCP_BROWSER_EXECUTABLE_PATH=/path/to/chrome-headless-shell
```

`MCP_BROWSER_NODE_DIR` is optional when `node` is on `PATH` or installed under `~/.nvm/versions/node/*/bin`. After creating or editing the drop-in, run `systemctl --user daemon-reload && systemctl --user restart mcp-browser.service`.

---
tags: [architecture, mcp, browser, playwright, security]
---

# Headless Browser MCP Server Policy (`mcp-browser-server`, :8109)

Local web UI verification uses pinned Microsoft `@playwright/mcp@0.0.88` (`engines.node >=20`, binary `node_modules/.bin/playwright-mcp`) wrapped by `mcp-browser-server/run-browser-mcp.sh` and `services/mcp-browser.service` on loopback Streamable HTTP `http://127.0.0.1:8109/mcp` (`--headless --isolated`, `MemoryMax=1536M`, `TasksMax=256`, `TZ=UTC`, zero secrets).

- **Boundary:** strictly separate from `blowsh` (`http://127.0.0.1:8107/mcp`), which handles SSRF-guarded public internet search/fetch/crawl.
- **Host header quirk:** omit `--allowed-hosts` by default because `@playwright/mcp@0.0.88` matches `Host` including port when overridden and rejects `127.0.0.1:<port>` with HTTP `403`, whereas the built-in default safely allows `localhost`, loopback IPs, and `--host`.
- **Launcher validation:** `HOSTS_RE` requires explicit comma-separated `host[:port]` (rejects wildcard `*`, leading `-`, empty items); `ORIGIN_RE` requires explicit semicolon-separated `http://` or `https://` origins (rejects `file://`, leading `-`, empty segments, whitespace, shell metacharacters).
- **RCE-equivalent tool guard:** upstream ships no CLI flag to remove `browser_run_code_unsafe`, so defense-in-depth denies it at the harness permission layer (`opencode.json`, `opencode.json.template`, `agy/settings.json.template`, `cursor/cli-config.permissions.json`, `gemini-extension.json`, `policies/zac.toml`).
- **Git hygiene:** `mcp-browser-server/node_modules/`, `package-lock.json`, and `.npm-cache/` stay gitignored and are never staged.
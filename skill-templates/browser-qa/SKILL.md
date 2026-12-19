---
name: browser-qa
description: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, http://127.0.0.1:8109/mcp) — YAML accessibility snapshots, console/network assertions, media emulation, and responsive checks for local web apps.
---

# Browser QA & Local Web UI Verification

Use the `browser` MCP server (`http://127.0.0.1:8109/mcp`, pinned Microsoft `@playwright/mcp@0.0.88`, `--headless --isolated`) to verify interactive local web UIs (`127.0.0.1` / `localhost`). Prefer structured YAML accessibility snapshots (`browser_snapshot`) and targeted snapshot searches (`browser_find`) over pixel screenshots for fast, deterministic assertions.

## `browser-qa` vs `blowsh`

| Need | Server & Endpoint | Skill |
| --- | --- | --- |
| Interactive local web UI QA (`127.0.0.1` / `localhost`), clicks, forms, console, network, theme/RTL, screenshots | `browser` (`http://127.0.0.1:8109/mcp`) | `browser-qa` |
| Public-internet web search, JS-rendered fetch, docs crawl, link extraction (SSRF-guarded) | `blowsh` (`http://127.0.0.1:8107/mcp`) | `blowsh` |

## Cross-Harness Naming

| Harness | MCP Server / Tool Prefix |
| --- | --- |
| OpenCode | `tools.browser.*` (Code Mode) / `browser_*` |
| Antigravity | `cognitive-lead_browser` (`call_mcp_tool`) |
| Cursor | `Mcp(browser:*)` |
| Grok | `browser` |
| Gemini CLI | `mcp_browser_*` |

## Verified Tool Reference (`@playwright/mcp@0.0.88`, `tools/list`)

All tool names and required arguments below come verbatim from the live `@playwright/mcp@0.0.88` server:

### Navigation & Lifecycle
- `browser_navigate` (req: `url`) — Open a local URL.
- `browser_navigate_back` — Go back in history.
- `browser_tabs` (req: `action`; opt: `index`, `url`, `isolatedContext`) — List, create, close, or select tabs.
- `browser_wait_for` (opt: `time`, `text`, `textGone`) — Wait for text to appear/disappear or time to elapse.
- `browser_close` — Close the browser and all open tabs. **Always run after finishing QA.**

### Inspection & Diagnostics
- `browser_snapshot` (opt: `target`, `filename`, `depth`, `boxes`) — Capture YAML accessibility tree snapshot (default way to inspect page state and obtain `target` element refs).
- `browser_find` (opt: `text`, `regex`, `maxResults`, `filename`) — Search the current accessibility snapshot cheaply without dumping the entire tree.
- `browser_console_messages` (req: `level`; opt: `all`, `filename`) — Collect console messages (`error`, `warning`, `info`, `debug`) from page and service workers.
- `browser_network_requests` (req: `static`; opt: `filter`, `all`, `filename`) — List up to 1000 recent network requests since load.
- `browser_network_request` (req: `index`; opt: `part`, `filename`) — Inspect headers/body of one request by number from `browser_network_requests`.
- `browser_take_screenshot` (req: `scale`; opt: `element`, `target`, `type`, `filename`, `fullPage`, `omitBackground`) — Capture a screenshot only when visual/CSS/Canvas/layout verification is needed.

### Interaction & Emulation
- `browser_click` (req: `target`; opt: `element`, `doubleClick`, `button`, `modifiers`) — Click an element.
- `browser_type` (req: `target`, `text`; opt: `element`, `submit`, `slowly`) — Type into an editable field.
- `browser_fill_form` (req: `fields`) — Fill multiple fields in one call.
- `browser_select_option` (req: `target`, `values`) — Select option(s) in a dropdown.
- `browser_hover` (req: `target`) — Hover over an element.
- `browser_drag` (req: `startTarget`, `endTarget`) — Drag and drop between elements.
- `browser_press_key` (req: `key`) — Press a keyboard key.
- `browser_handle_dialog` (req: `accept`; opt: `promptText`) — Accept/dismiss alert, confirm, or prompt dialogs.
- `browser_file_upload` (opt: `paths`) — Upload local file(s).
- `browser_drop` (req: `target`; opt: `element`, `paths`, `data`) — Drop files or MIME data onto an element.
- `browser_resize` (req: `width`, `height`) — Resize viewport (e.g. `1280x800` desktop, `390x844` mobile).
- `browser_emulate_media` (opt: `colorScheme`, `reducedMotion`, `forcedColors`, `contrast`, `media`) — Toggle dark/light theme, contrast, or reduced motion.

### Evaluation (Avoid Unless Required)
- `browser_evaluate` (req: `function`; opt: `element`, `target`, `filename`, `format`) — Run a small JS assertion on page/element (e.g. `dir` attribute or computed CSS variable).
- `browser_run_code_unsafe` (opt: `code`, `filename`) — **RCE-equivalent** arbitrary JS inside the Playwright server process. Do NOT use during standard local UI QA.

## Snapshot-First Local QA Playbook

1. **Navigate:** Call `browser_navigate` with the local target URL (`http://127.0.0.1:<port>/...`).
2. **Snapshot first:** Call `browser_snapshot` (or `browser_find` on large pages) to read semantic roles, text, and `target` element references.
3. **Interact deterministically:** Drive buttons, inputs, and forms using exact `target` values from the latest snapshot. Re-snapshot after state changes or route transitions.
4. **Assert runtime health:** Call `browser_console_messages(level="error")` and `browser_network_requests(static=false)` (drilling into failures with `browser_network_request`) as mandatory verification evidence.
5. **Check responsive & theme states:** Use `browser_resize` (desktop + mobile) and `browser_emulate_media(colorScheme="dark"|"light")`. Take `browser_take_screenshot(scale=...)` only when visual CSS/Canvas/RTL layout proof is needed.
6. **Clean up:** Always call `browser_close` when finished so the shared singleton stays lean.

## Security & ZAC Rules

- Never type real production credentials, API keys, or secrets into browser forms.
- Never spawn unmanaged background Chromium instances outside the `mcp-browser.service` singleton.
- Never use `browser_run_code_unsafe` unless explicitly authorized for a controlled test.
- Keep Zero-Autonomous-Commit (ZAC): verification artifacts stay untracked or cleaned up, never committed with `git add`/`git commit`.

## Error → Action

| Symptom | Cause | Action |
| --- | --- | --- |
| Connection refused on `127.0.0.1:8109/mcp` | `mcp-browser.service` not started or not provisioned | Report plainly to the Manager; do not silently skip UI verification or start ad-hoc global services |
| Browser executable missing | Host Playwright Chromium not yet installed | Report the missing Chromium binary (`npx playwright install chromium` is operator-gated) |
| Element `target` not found / stale | DOM changed after previous snapshot | Run `browser_snapshot` or `browser_find` again and retry once with the fresh `target` |
| HTTP `403` from `:8109/mcp` | Explicit `--allowed-hosts` mismatch with port | Check `MCP_BROWSER_ALLOWED_HOSTS` in `mcp-browser-server/README.md` (omit by default) |
| Timeout on local dev server | Target app not listening or slow startup | Verify local target port/service status once before retrying |

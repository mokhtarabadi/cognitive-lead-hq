---
tags: [workflows, opencode, codemode, mcp]
---

# Code Mode policy (OpenCode v2, 2026-10-29)

Per-server flag: `mcp.servers.<name>.codemode` (default true = tools behind `execute`).

Policy in force (2026-11-06, extended for `browser`): EVERY server runs in Code Mode (`codemode: true`, the default). All 8 servers — `custom_context`, `project_memory`, `lint`, `brain`, `planner`, `blowsh`, `telegram`, and `browser` — are `execute` wrappers so no MCP tool schemas enter the system prompt. Cost accepted by explicit Manager order: one `execute` hop per call.

Apply by editing `~/.config/opencode/opencode.json` after a timestamped backup, then validating with `python3 -c "import json;json.load(open(...))"`. The flag is host-level: the singleton services do not change, and an OpenCode/session restart applies it. Do NOT use this flag to hide individual tools — per-tool denies such as `browser_run_code_unsafe` belong to `permission` on the normalized `<server>_<tool>` name.

Docs: `docs/services.md` (policy table), `docs/setup.md`, `README.md`, `LLM.txt` install block.
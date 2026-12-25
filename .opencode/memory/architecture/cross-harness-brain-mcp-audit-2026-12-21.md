---
tags: [architecture, harnesses, mcp, brain, acp]
---

# Cross-harness Brain MCP isolation

Durable isolation facts for prompt-only Brain launches. Stale CLI version numbers and expired quota countdowns are not retained.

- Grok: Brain isolation uses `brain-profile` plus `session_cwd_builder` plus `GROK_CURSOR_{MCPS,RULES,SKILLS,AGENTS}_ENABLED=0`.
- OpenCode: Brain runs from an isolated `brain-profile`.
- Gemini: `mcp.allowed: []` denies all MCP servers. `mcp.excluded` matches literal names, not globs. `tools.mcp` does not exist.
- Claude: launch with `--strict-mcp-config --tools "" --setting-sources "" --system-prompt-file`.
- Muse: MCP servers do not start without `--trust-workspace`.
- Antigravity: Brain isolation uses `excludeDefaultComponents` and `tools: []`.

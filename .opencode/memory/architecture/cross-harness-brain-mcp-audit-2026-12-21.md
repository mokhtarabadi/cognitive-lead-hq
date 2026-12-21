---
tags: [architecture, harnesses, mcp, brain, acp, audit]
---

# Cross-harness Brain MCP audit (2026-12-21)

Factual note compiled from the global-sync-and-harness-mcp-audit discovery, CLI version checks, official docs fetches, and live AcpBridgeManager probes.

- Grok 1.0.116: 0/8 HQ user MCP servers via brain-profile plus session_cwd_builder plus plural GROK_CURSOR_{MCPS,RULES,SKILLS,AGENTS}_ENABLED=0. The tasks server (10 tools) and declared built-ins remain, denied by BrainAcpClient.
- OpenCode v2.4.5: live AcpBridgeManager probe returned "MCP servers connected: none. Client tools available: none." OPENCODE_CONFIG_DIR and OPENCODE_DISABLE_PROJECT_CONFIG were not found in fetched V2 docs.
- Antigravity 1.6.1: live probe quota-blocked (~43h11m reset on 2026-12-21, message "Individual quota reached"). inheritMcp is documented on /docs/build-plugins/; excludeDefaultComponents and tools: [] on /docs/subagents/. No ACP doc page was found and disallowedTools is not documented.
- Gemini CLI 0.73.0: live ACP probe failed (individual Code Assist client deprecated; migrate to Antigravity unless GOOGLE_CLOUD_PROJECT or GOOGLE_CLOUD_PROJECT_ID is set). tools.mcp does not exist in current docs; use mcp.allowed, mcp.excluded, mcpServers.<name>.excludeTools.
- Claude Code (missing locally): --strict-mcp-config, --tools "", --setting-sources "", --system-prompt-file are confirmed in the official CLI reference.
- Muse Code (missing locally): official muse acp docs confirm MCP servers from settings do not start unless --trust-workspace is passed.

Refresh 2026-12-21: Gemini 0.73.0 local package proof - mcp.allowed is read as settings.merged.mcp?.allowed and checked with !== undefined, so an empty array denies every MCP server; mcp.excluded matches literal names, not globs. tools.mcp does not exist. The Antigravity 1.6.1 live ACP probe remained quota-blocked (about 42h52m reset), so the 1.5.30 declaration findings stay the last verified evidence.
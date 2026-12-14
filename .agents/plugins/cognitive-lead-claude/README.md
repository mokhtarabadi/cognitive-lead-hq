# Cognitive Lead Claude Code Plugin (`cognitive-lead-claude`)

Scaffolded plugin and ACP integration bundle for running Anthropic Claude Code (`claude`) as a Cognitive Lead Hands.

## Official CLI & ACP Specification

- **Manifest:** `.claude-plugin/plugin.json` (`"name": "cognitive-lead-claude"`).
- **MCP Servers:** `.mcp.json` pointing to the 7 loopback HTTP MCP singletons (`127.0.0.1:8101-8103, 8105-8108`).
- **ZAC Guard:** `hooks/hooks.json` `PreToolUse` hook on `Bash` invoking `scripts/zac_guard_claude.py` (backed by `scripts/zac_guard.py`).
- **CLI Entrypoint:** `claude --plugin-dir .agents/plugins/cognitive-lead-claude`
- **Official ACP Adapter:** `@agentclientprotocol/claude-agent-acp` (`npm install -g @agentclientprotocol/claude-agent-acp`), wired in `scripts/acp-hands.sh serve claude`.

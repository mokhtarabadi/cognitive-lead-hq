# Cognitive Lead OpenAI Codex Plugin (`cognitive-lead-codex`)

Scaffolded plugin and ACP integration bundle for running OpenAI Codex CLI (`codex`) as a Cognitive Lead Hands.

## Official CLI & ACP Specification

- **Manifest:** `plugin.json` (`"name": "cognitive-lead-codex"`).
- **Config Template:** `config.toml.template` (merge into `~/.codex/config.toml` for the 7 loopback MCP servers).
- **Root Rules:** Reads `AGENTS.md` natively from the workspace root.
- **Official ACP Adapter:** `@agentclientprotocol/codex-acp` (replaces deprecated `@zed-industries/codex-acp`; install via `npm install -g @agentclientprotocol/codex-acp`), wired in `scripts/acp-hands.sh serve codex`.

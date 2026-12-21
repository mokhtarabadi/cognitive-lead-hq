# Cognitive Lead OpenAI Codex Plugin (`cognitive-lead-codex`)

Scaffolded plugin and ACP integration bundle for running OpenAI Codex CLI (`codex`) as a Cognitive Lead Hands.

## Official CLI & ACP Specification

- **Manifest:** `plugin.json` (`"name": "cognitive-lead-codex"`).
- **Config Template:** `config.toml.template` (merge into `~/.codex/config.toml` for the 8 loopback MCP servers (`127.0.0.1:8101-8103, 8105-8109`)).
- **Root Rules:** Reads `AGENTS.md` natively from the workspace root.
- **Official ACP Adapter:** `@agentclientprotocol/codex-acp` (replaces deprecated `@zed-industries/codex-acp`; install via `npm install -g @agentclientprotocol/codex-acp`), wired in `scripts/acp-hands.sh serve codex`.

## Prompt-only Brain agent (excluded)

No Brain agent is generated into this bundle. A Codex custom agent file carries additive developer instructions only; it cannot replace the built-in instructions (the session-level replacement key exists but is not an agent-file field and is officially discouraged), it inherits the parent session permissions, provider, and MCP servers without override, and no supported configuration guarantees an empty effective tool list — the built-in file-patching tool cannot be reliably disabled, and resource-handler tools can appear even with zero configured MCP servers. Those limits fail both prompt-only requirements, so the bundle ships Hands scaffolding only.

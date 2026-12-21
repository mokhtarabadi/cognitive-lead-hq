# Cognitive Lead Muse Code Plugin (`cognitive-lead-muse`)

Scaffolded plugin and ACP integration bundle for running Muse Code (`muse`) as a Cognitive Lead Hands.

## Official CLI & ACP Specification

- **Manifest:** `plugin.json` (`"name": "cognitive-lead-muse"`).
- **MCP Servers:** `mcp.json` pointing to the 8 loopback HTTP MCP singletons (`127.0.0.1:8101-8103, 8105-8109`).
- **ACP Adapter:** `muse-code-acp`, wired in `scripts/acp-hands.sh serve muse`.

## Prompt-only Brain agent (excluded)

No Brain agent is generated into this bundle. Muse custom agents are subagents spawned by the lead session, which keeps its own system prompt and toolset. The documented prompt setting appends text after the built-in system prompt instead of replacing it, and the prompt-surface switches cannot turn off the five protected system blocks (workspace root, permission mode, sandbox, capability policy, and code-mode profile). A host-protocol lead exists (`--preset empty` plus a developer-role `developerPrompt` at session start), but it is not a documented primary-session system-prompt replacement, so Muse stays excluded until that path is officially verified.

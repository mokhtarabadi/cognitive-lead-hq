# Cognitive Lead Muse Code Plugin (`cognitive-lead-muse`)

Scaffolded plugin and ACP integration bundle for running Muse Code (`muse`) as a Cognitive Lead Hands.

## Official CLI & ACP Specification

- **Manifest:** `plugin.json` (`"name": "cognitive-lead-muse"`).
- **MCP Servers:** `mcp.json` pointing to the 7 loopback HTTP MCP singletons (`127.0.0.1:8101-8103, 8105-8108`).
- **ACP Adapter:** `muse-code-acp`, wired in `scripts/acp-hands.sh serve muse`.

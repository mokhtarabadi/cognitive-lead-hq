# Antigravity as a Hands

Antigravity (`agy` CLI, App, IDE) can run as a Hands for this platform. The integration is the plugin `.agents/plugins/cognitive-lead/`. It is additive: no OpenCode file changes (`opencode.json`, `agents/*.md`, `.opencode/*`, global OpenCode config).

Docs checked 2026-12-09: `antigravity.google/docs/{mcp,plugins,build-plugins,hooks,rules,subagents,cli/using,cli/modes}.md`.

## What works

| Need                           | Antigravity mechanism                                                                      | Status                                                      |
| ------------------------------ | ------------------------------------------------------------------------------------------ | ----------------------------------------------------------- |
| MCP servers                    | Plugin `mcp_config.json`, Streamable HTTP via `serverUrl`                                  | All seven daemons answer an MCP `initialize` on `127.0.0.1` |
| Custom agents                  | Plugin `agents/*.md` (`cognitive-executor` main, `cognitive-discovery` read-only subagent) | `agy plugin validate --strict` passes                       |
| Git deny list (ZAC)            | `PreToolUse` hook `scripts/zac_guard.py`                                                   | Denies add, commit, checkout, push; allows `git mv`         |
| Protocol and tool-name mapping | Plugin rule `rules/antigravity-hands.md` (always on)                                       | Loaded with the plugin                                      |
| Root rules                     | `AGENTS.md` is read natively                                                               | Already active                                              |

Code Mode (`execute` as `tools.<server>.<tool>`) is OpenCode-specific. Antigravity calls MCP tools with `call_mcp_tool` (lazy-loaded by default; mark hot tools `eager` in `mcp_config.json` if needed).

Agent frontmatter note: the `tools` allowlist covers built-in tools only (and defaults to empty when omitted or switched via `/agents`). Listing `call_mcp_tool`, `list_resources`, or `read_resource` there makes the session fail with "tool not found in registry" because MCP tools are injected automatically. The executor therefore explicitly allowlists Antigravity's built-in execution tools (`read_file`, `write_file`, `edit_file`, `run_command`, `search_web`, `invoke_subagent`, `manage_subagents`, `define_subagent`, `send_message`, `manage_task`, `schedule`, `ask_question`, `update_steps`); the read-only discovery agent allowlists `read_file` and `search_web`.

Headless runs (`agy -p`) cannot prompt for the `mcp` permission and auto-deny it. Test interactively, or add an `mcp(...)` allow rule under `permissions.allow` in Antigravity settings.

## OpenCode plugins versus native Antigravity features

| OpenCode plugin        | Antigravity equivalent                          | Action                                                         |
| ---------------------- | ----------------------------------------------- | -------------------------------------------------------------- |
| Smart Compact          | Native `/compact`                               | Not ported. Durable state stays in the task file.              |
| Goal plugin            | Native `/goal` and the `update_steps` checklist | Not ported. Evidence-gated completion stays an HQ Kanban rule. |
| todolist (`todowrite`) | Native `update_steps` live checklist            | Not ported.                                                    |

Gap to know: the Goal plugin's evidence gate (it executes recorded test commands before completing) has no native twin. In Antigravity the gate is the task file's Verification Evidence plus QA.

## Install

```bash
python3 scripts/build_antigravity_plugin.py --check
agy plugin validate --strict .agents/plugins/cognitive-lead
agy plugin install .agents/plugins/cognitive-lead
agy --agent cognitive-executor
```

Start the MCP daemons first (see `services.md`).

### Global permissions (no `--dangerously-skip-permissions` needed)

Add `"agentMode": "auto"` (to persist Auto mode and suppress the unconfigured-default notice introduced in `v1.5.7+`) and the default permission rules to `~/.gemini/antigravity-cli/settings.json` (see `LLM.txt` §7.11):

- **Allow:** all non-destructive `cognitive-lead_*` MCP tools (`context/*`, `lint/*`, `brain/*`, `web/*`, `telegram/*`, `planner/*`, and `memory/{list_namespaces,search_memory,read_memory,store_memory,rebuild_memory_index}`), plus `read_file(/tmp)` and `write_file(/tmp)`.
- **Ask:** `mcp(cognitive-lead_memory/delete_memory)` and `command(rm -rf)`.
- **Deny:** `command(git add)`, `command(git checkout)`, `command(git commit)`, `command(git push)` (defense in depth alongside `zac-guard`).

### Regenerating after OpenCode edits

The plugin's `agents/*.md` and `skills/*/` are generated from `agents/*.md` and `skill-templates/*/` by `scripts/build_antigravity_plugin.py`. Oversized `SKILL.md` files (>23 KB) are split into `SKILL.md` + `references/continued-*.md` so every byte stays readable under Antigravity's 24 KB body limit. After editing any OpenCode agent or skill template, run:

```bash
python3 scripts/build_antigravity_plugin.py
agy plugin install .agents/plugins/cognitive-lead
```

## Out of scope

Unofficial OAuth bridges (`opencode-antigravity-auth`, Antigravity proxies) are not used. Antigravity's terms forbid using its OAuth tokens in third-party software, and sharing or pooling entitlements across users.

## Next targets

The goal is one repo that installs into OpenCode, Antigravity, Grok Build, and Cursor. Antigravity plugins can coexist with `.cursor-plugin/` and `.claude-plugin/` manifests, so Cursor can reuse the same skills, agents, and rules later. Grok Build is not documented here yet.

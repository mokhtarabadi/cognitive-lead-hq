---
trigger: always_on
description: Tool-name translation between the OpenCode Hands contract and Antigravity
---

# Antigravity Hands translation

The HQ protocol is written for OpenCode. When running in Antigravity, keep every protocol rule and map the tooling as follows.

| OpenCode contract says                                                     | In Antigravity do this                                                                                                                                                                                                                                        |
| -------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Route MCP calls through `execute` as `tools.<server>.<tool>` (Code Mode)   | Call `call_mcp_tool` with `ServerName`, `ToolName`, `Arguments`. `ServerName` is `cognitive-lead_<server>` (the plugin namespace), where `<server>` is one of `context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`. Always pass `project_root`. |
| `custom_context_*`, `project_memory_*`, `lint_*`, `brain_turn`, `blowsh_*` | Same tool names, on the server listed above (`custom_context_x` is `context` / `x`, `search_memory` is `memory` / `search_memory`).                                                                                                                           |
| `todowrite` / todolist plugin                                              | Native `update_steps` checklist. No plugin needed.                                                                                                                                                                                                            |
| Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`)                 | Native `/goal` (Manager lane) and `update_steps` for the step list. The Kanban task file stays the source of truth.                                                                                                                                           |
| Smart Compact `compact_context`, `/magic-*`                                | Native `/compact`. The agent cannot run slash commands, so ask the Manager once, or rely on the task file for state.                                                                                                                                          |
| `question` tool                                                            | `ask_question`                                                                                                                                                                                                                                                |
| `subagent` with `explore` / `general` / `cognitive-discovery`              | `invoke_subagent` with `cognitive-discovery` (read-only) or `self`.                                                                                                                                                                                           |
| OpenCode permission layer (git deny list)                                  | The `zac-guard` PreToolUse hook in this plugin.                                                                                                                                                                                                               |
| Skills in `.opencode/skills/`                                              | Skills in the installed `cognitive-lead` plugin and `skill-templates/*/SKILL.md`. Read the matching `SKILL.md` before implementing.                                                                                                                           |

Never copy secrets from `~/.config/opencode/opencode.json` into any repository file. Bridge keys stay in the MCP server environment.

The cognitive mode in `.opencode/cognitive-mode.json` still decides Manual or Relay (legacy automatic fails closed to manual) behaviour. In Manual Mode `brain_turn` returns `MODE_LOCKED_MANUAL`; that is expected, not a failure.

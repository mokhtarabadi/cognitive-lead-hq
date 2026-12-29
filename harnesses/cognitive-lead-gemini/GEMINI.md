# Gemini CLI (`gemini`) Hands translation

The HQ protocol (`AGENTS.md` and `agents/cognitive-executor.md`) is written for OpenCode. When running in Gemini CLI (`gemini`), keep every protocol rule and map the tooling as follows. Read `AGENTS.md` and `agents/cognitive-executor.md` (or activate `/skills` → `cognitive-executor`) before executing tasks.

| OpenCode contract says                                                     | In Gemini CLI (`gemini`) do this                                                                                                                                    |
| -------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Route MCP calls through `execute` as `tools.<server>.<tool>` (Code Mode)   | Call the registered MCP tools (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`; matched as `mcp_<server>_<tool>`). Always pass `project_root`.   |
| `custom_context_*`, `project_memory_*`, `lint_*`, `brain_turn`, `blowsh_*` | Same tool names on those servers (`custom_context_x` is server `context` / `x`, `search_memory` is `memory` / `search_memory`, `blowsh_x` is `web` / `x`).          |
| `todowrite` / todolist plugin                                              | Built-in `write_todos` tool (`Ctrl+T` to toggle checklist).                                                                                                         |
| Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`)                 | Track long-running objectives and Verification Evidence directly in the active `tasks/` Kanban file plus `write_todos` (no built-in `/goal` command in Gemini CLI). |
| Smart Compact (`compact_context`, `/magic-*`)                              | Built-in `/compress` and `model.compressionThreshold`. Keep durable state in the active task file.                                                                  |
| `question` tool                                                            | Ask the Manager directly in chat.                                                                                                                                   |
| `subagent` with `explore` / `general` / `cognitive-discovery`              | Built-in `@cognitive-discovery` (read-only), `@codebase_investigator`, or `@generalist`.                                                                            |
| OpenCode permission layer (git deny list)                                  | `BeforeTool` hook `zac_guard_gemini.py`, `excludeTools`, and Policy Engine `policies/zac.toml`.                                                                     |
| Skills in `.opencode/skills/`                                              | Extension `skills/` only (keep `~/.gemini/skills/` and `~/.agents/skills/` absent to avoid duplicate skill conflicts).                                              |

Never copy secrets from `~/.config/opencode/opencode.json` into any repository file. Bridge keys stay in the MCP server environment.

The cognitive mode in `.opencode/cognitive-mode.json` (plus `COGNITIVE_MODE` env override on `mcp-brain`) still decides Manual or Relay (legacy automatic fails closed to manual) behaviour. In Manual Mode `brain_turn` returns `MODE_LOCKED_MANUAL`; that is expected, not a failure.

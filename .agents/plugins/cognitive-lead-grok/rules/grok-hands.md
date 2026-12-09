# Grok Build Terminal UI (`grok`) Hands translation

The HQ protocol (`AGENTS.md` and `agents/cognitive-executor.md`) is written for OpenCode. When running in Grok Build Terminal UI (`grok`), keep every protocol rule and map the tooling as follows. Read `AGENTS.md` and `agents/cognitive-executor.md` (or invoke `/cognitive-executor`) before executing tasks.

| OpenCode contract says | In Grok Build TUI (`grok`) do this |
| --- | --- |
| Route MCP calls through `execute` as `tools.<server>.<tool>` (Code Mode) | Call MCP tools namespaced as `<server>__<tool>` (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`). Always pass `project_root`. |
| `custom_context_*`, `project_memory_*`, `lint_*`, `brain_turn`, `blowsh_*` | Same tool names under those servers (`context__<tool>`, `memory__<tool>`, `lint__<tool>`, `brain__brain_turn`, `web__<tool>`). |
| `todowrite` / todolist plugin | Built-in `TodoWrite` tool. No plugin needed. |
| Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`) | Built-in `/goal <objective>` (`CreateGoal`). The Kanban task file stays the source of truth for Verification Evidence and QA. |
| Smart Compact (`compact_context`, `/magic-*`) | Built-in `/compact` and `[session] auto_compact_threshold_percent`. Keep durable state in the active task file. |
| `question` tool | Built-in question/prompt interaction. |
| `subagent` with `explore` / `general` / `cognitive-discovery` | Built-in subagent delegation (`cognitive-discovery`, `explore`, `general-purpose`). |
| `openchamber_render` / OpenUI output | Not available; reply in plain Markdown. |
| OpenCode permission layer (git deny list) | `PreToolUse` hook `zac_guard_grok.py` plus `[permission]` deny rules in `~/.grok/config.toml`. |
| Skills in `.opencode/skills/` | Skills in `~/.grok/skills/` and `.grok/skills/` (keep `~/.agents/skills/` absent while OpenCode runs on the same machine). |

Never copy secrets from `~/.config/opencode/opencode.json` into any repository file. Bridge keys stay in the MCP server environment.

The cognitive mode in `.opencode/cognitive-mode.json` (plus `COGNITIVE_MODE` env override on `mcp-brain`) still decides Manual or Automatic behaviour. In Manual Mode `brain_turn` returns `MODE_LOCKED_MANUAL`; that is expected, not a failure.

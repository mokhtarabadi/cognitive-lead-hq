# Grok Build TUI delta

The unified `grok` / `agent` binary loads `cursor-hands.mdc` from `.cursor/rules/` when Cursor rule compatibility is on. This file is only the TUI delta. It does not repeat that table.

- Call MCP tools as `<server>__<tool>` (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`) and pass `project_root`.
- Git deny on this binary is the `PreToolUse` hook `~/.grok/hooks/zac_guard_grok.py` plus `[permission]` (`[[permission.rules]]`) deny rules in `~/.grok/config.toml`.
- `beforeShellExecution` in `~/.cursor/hooks.json` does not run on this binary. Leave `[features] cursor_hook_entries` off.
- Skills live in `~/.grok/skills/` and `.grok/skills/`. Keep `~/.agents/skills/` absent while OpenCode runs on the same machine.

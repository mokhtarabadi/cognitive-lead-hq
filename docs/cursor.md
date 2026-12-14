# Cursor and Grok Build as a Hands

Cursor (`agent` CLI and Desktop/IDE, unified under Grok Build) can run as a third Hands for this platform alongside OpenCode and Antigravity. No OpenCode or Antigravity file is modified.

Docs checked 2026-12-08: `cursor.com/docs/{plugins,subagents,cli/mcp,cli/using,mcp,hooks,rules,skills,cli/reference/permissions,cli/reference/configuration,reference/plugins}.md`.

## What works

| Need                                  | Cursor mechanism                                                                                                                                                                                                                                                                                       | Status                                                                  |
| ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------- |
| MCP servers                           | `~/.cursor/mcp.json` and plugin `mcp.json`, Streamable HTTP via `url`                                                                                                                                                                                                                                  | `agent mcp list` reports all 7 daemons `ready`                          |
| Skills (25 HQ + `cognitive-executor`) | `~/.cursor/skills/` (global) and plugin `skills/` (unsplit, no 24 KB limit)                                                                                                                                                                                                                            | Loaded on demand or via `/<skill-name>` (and Custom Mode `Alt+Enter`)   |
| Read-only subagent                    | `.cursor/agents/cognitive-discovery.md` (`readonly: true`, `model: inherit`)                                                                                                                                                                                                                           | Tested live in `agent -p`                                               |
| Git deny list (ZAC)                   | Agents Window and standalone `cursor-agent`: `beforeShellExecution` (`zac_guard_cursor.py`) + `~/.cursor/cli-config.json` `deny`. Unified `grok` / `agent`: `PreToolUse` `zac_guard_grok.py` + `[permission]` deny rules. `beforeShellExecution` in `~/.cursor/hooks.json` does not run on that binary | Denies `git add/commit/checkout/push`; allows `git mv` and `git status` |
| Protocol and tool-name mapping        | Always-on rule `cursor-hands.mdc`                                                                                                                                                                                                                                                                      | Loaded from `.cursor/rules/` or `--plugin-dir`                          |
| Root rules                            | `AGENTS.md` is read natively                                                                                                                                                                                                                                                                           | Already active                                                          |

Important surface note: On unified hosts where `~/.local/bin/agent` is symlinked to `~/.grok/bin/agent`, invoke Cursor explicitly via `cursor-agent` (the persistent ACP unit `services/acp-cursor.service` runs `cursor-agent acp` via `scripts/acp-hands.sh serve cursor`). The Cursor plugin manifest `.agents/plugins/cognitive-lead-cursor/.cursor-plugin/plugin.json` uses the unique name `"cognitive-lead-cursor"` and ships both `agents/cognitive-executor.md` and `agents/cognitive-discovery.md` alongside `skills/cognitive-executor/SKILL.md`. Keep the Cognitive Executor contract active via `cursor-hands.mdc` (`alwaysApply: true`), `AGENTS.md`, `agents/cognitive-executor.md`, or by attaching `/cognitive-executor` as a Custom Mode (`Alt+Enter`). Also keep `~/.agents/skills/` absent so OpenCode keeps its single writable global skill root (`~/.config/opencode/skills/`); global Cursor skills live in `~/.cursor/skills/`.

## OpenCode plugins versus native Cursor features

| OpenCode plugin        | Cursor / Grok Build equivalent     | Action                                                          |
| ---------------------- | ---------------------------------- | --------------------------------------------------------------- |
| Smart Compact          | Native `/compact` and auto-compact | Not ported. Keep durable state in the task file.                |
| Goal plugin            | Built-in `/goal` (`CreateGoal`)    | Not ported. Verification Evidence and QA stay in the task file. |
| todolist (`todowrite`) | Built-in `TodoWrite`               | Not ported.                                                     |

## Install and run

### Option A — Global install (works in any project)

Sync `~/.cursor/` from `.agents/plugins/cognitive-lead-cursor/` (see `LLM.txt` §7.12):

```bash
python3 scripts/build_antigravity_plugin.py --check
mkdir -p ~/.cursor/hooks ~/.cursor/skills ~/.cursor/agents ~/.cursor/rules
cp .agents/plugins/cognitive-lead-cursor/mcp.json ~/.cursor/mcp.json
cp .agents/plugins/cognitive-lead-cursor/hooks/hooks.home.json ~/.cursor/hooks.json
cp .agents/plugins/cognitive-lead-cursor/scripts/zac_guard*.py ~/.cursor/hooks/
chmod +x ~/.cursor/hooks/zac_guard*.py
cp -r .agents/plugins/cognitive-lead-cursor/skills/* ~/.cursor/skills/
cp .agents/plugins/cognitive-lead-cursor/agents/cognitive-discovery.md ~/.cursor/agents/
cp .agents/plugins/cognitive-lead-cursor/agents/cognitive-executor.md ~/.cursor/agents/
cp .agents/plugins/cognitive-lead-cursor/rules/cursor-hands.mdc ~/.cursor/rules/
```

`~/.cursor/hooks.json` runs with cwd `~/.cursor`, so Option A copies `hooks/hooks.home.json`. `hooks/hooks.json` keeps `python3 ./scripts/zac_guard_cursor.py` for `--plugin-dir`.

Configure `~/.cursor/cli-config.json` from `.agents/plugins/cognitive-lead-cursor/cli-config.permissions.json` (`"approvalMode": "allowlist"`, preserving auth/model cache fields) with colon-syntax `Mcp(server:tool)` allow rules (`Mcp(context:*)`, `Mcp(lint:*)`, `Mcp(brain:*)`, `Mcp(web:*)`, `Mcp(telegram:*)`, `Mcp(planner:*)`, non-destructive `Mcp(memory:...)`), `Read(**)`, `Write(**)`, `Write(/tmp/**)`, `Shell(*)`, and `deny` rules for `Shell(git add)`, `Shell(git add *)`, `Shell(git checkout)`, `Shell(git checkout *)`, `Shell(git commit)`, `Shell(git commit *)`, `Shell(git push)`, `Shell(git push *)`, and `Shell(rm -rf *)`. Then run:

```bash
agent --approve-mcps
```

### Option B — Local plugin bundle (portable per session)

```bash
agent --plugin-dir /path/to/cognitive-lead-hq/.agents/plugins/cognitive-lead-cursor --approve-mcps
```

Start the 7 MCP daemons first (see `services.md`).

## Easy migration to `grok` Terminal UI

When switching to the `grok` CLI binary (`grok`), `~/.cursor/mcp.json` already loads automatically (compatibility scanners `GROK_CURSOR_*_ENABLED` default on). To complete migration:

1. Copy `~/.cursor/skills/*` into `~/.grok/skills/` (never use `~/.agents/skills/` while OpenCode runs on the same machine).
2. Add a PascalCase `PreToolUse` hook under `~/.grok/hooks/` calling the same `check_git_command` helper in `zac_guard.py`. Keep `cursor-hands.mdc` as the shared table. `grok` 2.0.15 loads that `.mdc` file. `grok-hands.md` stays a short TUI delta and must not repeat the table.

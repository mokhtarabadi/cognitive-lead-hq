# Cognitive Lead plugin for Cursor (Grok Build-ready)

Runs Cursor (`agent` CLI and Desktop/IDE) as a Hands for the Cognitive Lead AI HQ. It is additive: it changes nothing OpenCode or Antigravity loads.

## What it bundles

- `mcp.json`: the HQ MCP daemons on `127.0.0.1` (`context` 8102, `memory` 8103, `lint` 8101, `brain` 8105, `web` 8107, `telegram` 8106, `planner` 8108, `browser` 8109). Start them first; see `docs/services.md`.
- `skills/cognitive-executor/SKILL.md`: full Cognitive Executor contract as a user-invocable skill (`/cognitive-executor`) and Custom Mode (`Alt+Enter`).
- `agents/cognitive-discovery.md`: read-only `cognitive-discovery` subagent.
- `skills/`: all 27 HQ skills (unsplit) plus `cognitive-executor`.
- `hooks/hooks.json` (`./scripts/zac_guard_cursor.py`, for `--plugin-dir`) and `hooks/hooks.home.json` (`./hooks/zac_guard_cursor.py`, copied to `~/.cursor/hooks.json`) plus `scripts/zac_guard_cursor.py`: `beforeShellExecution` ZAC hook denying `git add`, `commit`, `checkout`, and `push` while allowing `git mv`.
- `rules/cursor-hands.mdc`: always-on tool-mapping rule.

## Run

```bash
agent --plugin-dir /home/mohammad/cognitive-lead-hq/harnesses/cognitive-lead-cursor --approve-mcps
```

Or install globally into `~/.cursor/` (`mcp.json`, `hooks.json`, `hooks/`, `skills/`, `cli-config.json` permissions) as documented in `docs/cursor.md` and `LLM.txt` §7.12 so bare `agent` works in any project. Keep `~/.local/bin/cursor-agent` on the standalone Cursor CLI; a unified Grok install must not overwrite that name.

## Not ported on purpose

Smart Compact, the Goal plugin, and the todolist plugin are OpenCode-only. Cursor has built-in `/compact`, `/goal` (`CreateGoal`), and `TodoWrite`. See `docs/cursor.md`.

# Cognitive Lead plugin for Antigravity

Runs Antigravity as a Hands for the Cognitive Lead AI HQ. It is additive: it changes nothing OpenCode loads.

## What it bundles

- `mcp_config.json`: the HQ MCP daemons on `127.0.0.1` (8101 lint, 8102 context, 8103 memory, 8105 brain, 8106 telegram, 8107 web, 8108 planner, 8109 browser). Start them first; see `docs/services.md`.
- `agents/` (3 agents): `agents/cognitive-executor.md` (main Hands agent; select with `agy --agent cognitive-executor`), `agents/cognitive-discovery.md` (read-only context-gathering subagent), and `agents/cognitive-brain.md` (prompt-only Brain agent).
- `skills/*/` (27 bundled HQ skills generated from `skill-templates/`; 10 oversized >23 KB skills split into `SKILL.md` + `references/continued-1.md`).
- `hooks.json` + `scripts/zac_guard.py`: denies `git add`, `commit`, `checkout`, `push` (Zero-Autonomous-Commit).
- `rules/antigravity-hands.md`: maps OpenCode tool names to Antigravity ones.
- `settings.json.template`: reference `~/.gemini/antigravity-cli/settings.json` permissions (`agentMode`, `usageIndicators`, `allow`, `ask`, `deny`).

## Install

```bash
agy plugin validate --strict harnesses/cognitive-lead-agy
agy plugin install harnesses/cognitive-lead-agy
agy plugin list
```

Inside this repo the canonical plugin bundle lives under `harnesses/cognitive-lead-agy/`.

## Not ported on purpose

Smart Compact, the Goal plugin, and the todolist plugin are OpenCode-only. Antigravity has native `/compact`, `/goal`, and the `update_steps` checklist. See `docs/antigravity.md`.

---
tags: [workflows, dependencies, systemd, opencode]
---

# Upstream Upgrade Dependency Sync (Manager standing rule 2026-10-15, extended 2026-11-13)

After EVERY upstream git-pull upgrade of a deployed server (telegram-mcp, HQ MCP singletons), sync the venv dependencies BEFORE restarting the service.

Procedure: 1) `systemctl --user stop <service>` to halt crash loops. 2) Diff new imports against the venv or run `uv sync --frozen` in each server dir. 3) Verify every declared import resolves. 4) Start the service and confirm NRestarts=0 plus a clean port response. Never run telegram's own pytest suite (live-network tests hang).

## Full Refresh Chain

1. **Binaries** — `curl -fsSL https://opencode.ai/v2/install | bash` (OpenCode V2).
2. **Server sources + venv deps** — copy `mcp-*/`, `mcp-common/`, `zen-bridge/`, `scripts/`, `services/`, then run `uv sync --frozen` in each `.venv` server dir.
3. **Skills** — `cp -r skill-templates/* ~/.config/opencode/skills/` then `rm -f ~/.config/opencode/skills/{DECISIONS.md,README.md}`; expect 27 skill directories (including browser-qa) and no stray `.md` at the skills root.
4. **Agents** — copy `agents/cognitive-{executor,discovery}.md` to `~/.config/opencode/agents/` (2 files only).
5. **Prompts** — run `python3 scripts/prompt-build/assemble_system_prompt.py` (automatic, `--mode manual`, `--stages`, `--check`) and copy `system-prompt.md`, `system-prompt.manual.md`, and `build/stage-prompts/system-prompt.*.md` into `~/.config/opencode/`.
6. **Plugins & Harnesses** — purge `~/.cache/opencode/npm/git-opencode-*-plugin-*` and sync `harnesses/cognitive-lead-{agy,cursor,grok,gemini}/`.
7. **Restart & Drift Audit** — `systemctl --user daemon-reload`, restart MCP singletons and non-self `acp-*` units, and verify zero diff with `diff -rq`. Keep `~/.agents/skills/` absent.

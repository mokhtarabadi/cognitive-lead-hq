# Gemini CLI (`gemini`) as a Hands

Gemini CLI (`gemini`) runs as a Hands alongside OpenCode, Antigravity, Cursor (`agent`), and Grok Build (`grok`). It installs into `~/.gemini/{settings.json,GEMINI.md,policies/,extensions/,skills/,agents/}` and **never** collides with Antigravity (`~/.gemini/config/` and `~/.gemini/antigravity-cli/`). No OpenCode file is modified.

Docs checked 2026-12-08: `geminicli.com/docs/{extensions/reference,tools/mcp-server,cli/skills,hooks,hooks/reference,core/subagents,reference/policy-engine,cli/gemini-md,cli/cli-reference,cli/settings,cli/tutorials/task-planning}/`.

## What works

| Need                                  | Gemini CLI mechanism                                                                                                      | Status                                                                             |
| ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| Extension bundle                      | `.agents/plugins/cognitive-lead-gemini/` (`gemini-extension.json`), linked into `~/.gemini/extensions/cognitive-lead`     | Ready (`gemini extensions link`)                                                   |
| MCP servers                           | `mcpServers` in `gemini-extension.json` using Streamable HTTP `httpUrl` (`127.0.0.1:8101-8103, 8105-8108`, `trust: true`) | Ready (`mcp_<server>_<tool>`)                                                      |
| Skills (25 HQ + `cognitive-executor`) | Extension `skills/` + `~/.gemini/skills/` (unsplit)                                                                       | Keep `~/.agents/skills/` absent                                                    |
| Read-only subagent                    | `agents/cognitive-discovery.md` (`kind: local`, read-only tools)                                                          | Generated from `agents/cognitive-discovery.md`                                     |
| Git deny list (ZAC)                   | `BeforeTool` hook `zac_guard_gemini.py`, `excludeTools`, and Policy Engine `policies/zac.toml` (`priority = 999`)         | Unit-tested (denies `git add/checkout/commit/push` even in `--approval-mode=yolo`) |
| Root rules                            | `~/.gemini/settings.json` sets `"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}` plus `GEMINI.md` mapping             | Loads `AGENTS.md` natively                                                         |

## OpenCode plugins versus native Gemini CLI features

| OpenCode plugin        | Gemini CLI equivalent                                                 | Action      |
| ---------------------- | --------------------------------------------------------------------- | ----------- |
| Smart Compact          | Built-in `/compress` and `model.compressionThreshold`                 | Not ported. |
| Goal plugin            | Active Kanban task file + `write_todos` (no built-in `/goal` command) | Not ported. |
| todolist (`todowrite`) | Built-in `write_todos` (`Ctrl+T` to toggle checklist)                 | Not ported. |

## Install and launch

```bash
python3 scripts/build_antigravity_plugin.py --check
mkdir -p ~/.gemini/policies ~/.gemini/skills ~/.gemini/agents ~/.gemini/extensions
cp .agents/plugins/cognitive-lead-gemini/settings.json.template ~/.gemini/settings.json
cp .agents/plugins/cognitive-lead-gemini/GEMINI.md ~/.gemini/GEMINI.md
cp .agents/plugins/cognitive-lead-gemini/policies/zac.toml ~/.gemini/policies/
cp -r .agents/plugins/cognitive-lead-gemini/skills/* ~/.gemini/skills/
cp .agents/plugins/cognitive-lead-gemini/agents/cognitive-discovery.md ~/.gemini/agents/
ln -sfn "$(pwd)/.agents/plugins/cognitive-lead-gemini" ~/.gemini/extensions/cognitive-lead
```

Source `scripts/shell-aliases.sh` so `gemini` launches with `--approval-mode=yolo --skip-trust` while subcommands (`gemini extensions`, `gemini mcp`, `gemini skills`, etc.) pass through unchanged.

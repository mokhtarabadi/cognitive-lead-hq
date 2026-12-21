# Grok Build Terminal UI (`grok`) as a Hands

Grok Build Terminal UI (`grok`) runs as a Hands alongside OpenCode, Antigravity, Cursor (`cursor-agent`), and Gemini CLI (`gemini`). Its plugin bundle `harnesses/cognitive-lead-grok/plugin.json` declares `"name": "cognitive-lead-grok"` and `"defaultAgent": "cognitive-executor"`. No OpenCode file is modified.

Docs checked 2026-12-09 against `docs.grok.com/build/{overview,features/skills-plugins-marketplaces,features/permissions,agents-window/rules,agents-window/skills}` and the installed user guide `12-project-rules.md` for `grok 2.0.15`. That binary loads `*.mdc` in `.cursor/rules/` when Cursor rule compatibility is on.

## What works

| Need                                  | Grok Build TUI (`grok`) mechanism                                                                                                                   | Status                                                                       |
| ------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| MCP servers                           | `[mcp_servers.*]` in `~/.grok/config.toml` (`url = "http://127.0.0.1:<port>/mcp"`), plus automatic `.cursor/mcp.json` scan                          | Ready to connect (`<server>__<tool>`)                                        |
| Skills (27 HQ + `cognitive-executor`) | `~/.grok/skills/` and `.grok/skills/` (unsplit)                                                                                                     | Auto-discovered or `/<skill-name>`                                           |
| Read-only subagent                    | `~/.grok/agents/cognitive-discovery.md` (`readonly: true`, `model: inherit`)                                                                        | Generated verbatim from `agents/cognitive-discovery.md`                      |
| Git deny list (ZAC)                   | PascalCase `PreToolUse` hook `~/.grok/hooks/zac_guard.json` (`failClosed: true`) + `zac_guard_grok.py` + `[permission]` deny rules in `config.toml` | Unit-tested (exits `2` and returns `deny` on `git add/checkout/commit/push`) |
| Protocol and tool-name mapping        | Shared table is `cursor-hands.mdc` (this CLI loads `*.mdc`). `~/.grok/rules/grok-hands.md` is only the TUI delta, plus root `AGENTS.md`             | Loaded every session                                                         |

Keep `~/.agents/skills/` absent while OpenCode runs on the same machine; global Grok skills live in `~/.grok/skills/`.

## OpenCode plugins versus native Grok TUI features

| OpenCode plugin        | Grok TUI equivalent                                                | Action                                                    |
| ---------------------- | ------------------------------------------------------------------ | --------------------------------------------------------- |
| Smart Compact          | Built-in `/compact` and `[session] auto_compact_threshold_percent` | Not ported.                                               |
| Goal plugin            | Built-in `/goal <objective>` (`CreateGoal`)                        | Not ported. Verification Evidence stays in the task file. |
| todolist (`todowrite`) | Built-in `TodoWrite`                                               | Not ported.                                               |

## Install and launch

```bash
python3 scripts/build_antigravity_plugin.py --check
mkdir -p ~/.grok/hooks ~/.grok/skills ~/.grok/agents ~/.grok/rules
cp harnesses/cognitive-lead-grok/config.toml.template ~/.grok/config.toml
cp harnesses/cognitive-lead-grok/hooks/zac_guard.json ~/.grok/hooks/
cp harnesses/cognitive-lead-grok/scripts/zac_guard*.py ~/.grok/hooks/
chmod +x ~/.grok/hooks/zac_guard*.py
cp -r harnesses/cognitive-lead-grok/skills/* ~/.grok/skills/
cp harnesses/cognitive-lead-grok/agents/cognitive-discovery.md ~/.grok/agents/
cp harnesses/cognitive-lead-grok/agents/cognitive-executor.md ~/.grok/agents/
cp harnesses/cognitive-lead-grok/rules/grok-hands.md ~/.grok/rules/
```

Merge `config.toml.template` if `~/.grok/config.toml` already exists (it uses `[[permission.rules]]` array-of-tables with an `edit` allow rule (grok 1.0.106 rejects `tool = "write"` as an unknown variant and skips that rule, verified with `grok inspect`), a bash `*` allow for every other shell command, the 4 ZAC git denies, variant denies `*git *add*`, `*git *checkout*`, `*git *commit*`, and `*git *push*`, ask rules for `rm -rf` token commands only (`rm -rf *`, `* rm -rf *`, `*/rm -rf *`; plain `rm -f` cleanup and words containing `rm ` such as confirm do not ask), `[agent] name = "cognitive-executor"`, and `tool_timeout_sec = 300` on `[mcp_servers.telegram]`). Copy `agents/cognitive-executor.md` into `~/.grok/agents/` with that merge. ACP is `grok --no-auto-update --agent cognitive-executor agent --always-approve stdio`. `--agent-profile` and a `GROK_AGENT` path do not load on the daemon route. A running ACP child keeps the previous agent until `acp-grok` starts again. Deny beats ask, and both beat the bash `*` allow, so `git -C <path> push` and `/usr/bin/git push` stay denied and `rm -rf /tmp/x` still asks (verified live: `echo confirm done` and `rm -f <file>` no longer ask, while `rm -rf <dir>` does). A new session loads the merged rules. Do not overwrite an existing config that already has MCP servers or auth. Source `scripts/shell-aliases.sh` so interactive `grok` launches with `--agent cognitive-executor --always-approve` and `grok agent` launches with `--agent cognitive-executor`, while other subcommands (`grok update`, `grok mcp`, etc.) pass through unchanged. Grok Build also supports `GROK_AGENT` (to pin a default agent definition path or name) and `GROK_CURSOR_*_ENABLED` compatibility scanners (on by default).

## Brain agent (cognitive-brain)

The Grok bundle ships a prompt-only Brain agent at `agents/cognitive-brain.md`, generated with its body copied verbatim from the built manual system prompt (no platform banner inside the prompt body). Its frontmatter sets `promptMode: full`, which makes the body the complete system prompt instead of an extension of the built-in template, allows no tools (`tools: []`), and stops project instruction files from being appended (`agentsMd: false`). No completion requirement is set, because that setting would add a mandatory completion tool. Copy it alongside the Hands agents with `cp harnesses/cognitive-lead-grok/agents/cognitive-brain.md ~/.grok/agents/` and launch it through the `grok-brain` shell launcher (`--no-subagents` included) or with `grok --agent cognitive-brain`. Full mode renders the body through MiniJinja, so the generator refuses to build while the manual prompt contains the `${{` delimiter; the current built prompt contains none. On the installed `grok` binary (`grok 1.0.116`), `tools: []` does not remove built-in tools, and user `[mcp_servers]` still attach on `grok agent stdio` when the ACP session cwd is the repo root. The supported shutoff is the launcher, not the agent file. `grok-brain` and the Brain viewer pass `--cwd harnesses/cognitive-lead-grok/brain-profile` so that profile's `.grok/config.toml` sets `enabled = false` on the eight Hands servers (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`). The viewer `open_session` path must also pass `session_cwd_builder=_grok_brain_profile` into `load_session` and `new_session`. A session cwd of the repo root re-attaches all eight HQ user MCP servers even when the process `--cwd` is the profile. Both launchers set `GROK_CURSOR_MCPS_ENABLED`, `GROK_CURSOR_RULES_ENABLED`, `GROK_CURSOR_SKILLS_ENABLED`, and `GROK_CURSOR_AGENTS_ENABLED` to `0` (plural `MCPS`, matching the Grok docs) so Cursor compatibility scanners do not load `~/.cursor/mcp.json`, rules, skills, or agents. They pass `--disable-web-search` plus `--disallowed-tools` from `brain-profile/disallowed-tools.txt`, which also lists the daemon-route ids `CallMcpTool`, `GetMcpTools`, and `run_terminal_cmd`. `BrainAcpClient` denies every permission, filesystem, and terminal call and passes `mcp_servers=[]`. A live `AcpBridgeManager` probe with workspace root set to the repo, on `grok 1.0.116`, replied: `Connected MCP server: tasks (10 tools). run_terminal_command is in my tool declarations. search_tool is in my tool declarations.` None of the eight HQ user servers appeared. `tasks` is not declared in `~/.grok/config.toml` or `~/.cursor/mcp.json`, so the profile cannot disable it by name. Hosted model tools such as `x_keyword_search` are outside that client catalog, and this launcher cannot remove them. Built-in declarations that the deny list names can still be reported by the model on this binary. Hands sessions do not use this `--cwd` or these env overrides, so `~/.grok/config.toml` keeps all eight servers. A direct `grok --agent cognitive-brain` without those flags still sees the user catalog.

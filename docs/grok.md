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

The Grok bundle ships a prompt-only Brain agent at `agents/cognitive-brain.md`, generated with its body copied verbatim from the built manual system prompt (no platform banner inside the prompt body). Its frontmatter sets `promptMode: full`, which makes the body the complete system prompt instead of an extension of the built-in template, allows no tools (`tools: []`), and stops project instruction files from being appended (`agentsMd: false`). No completion requirement is set, because that setting would add a mandatory completion tool. Copy it alongside the Hands agents with `cp harnesses/cognitive-lead-grok/agents/cognitive-brain.md ~/.grok/agents/` and launch it through the `grok-brain` shell launcher (`--no-subagents` included) or with `grok --agent cognitive-brain`. Full mode renders the body through MiniJinja, so the generator refuses to build while the manual prompt contains the `${{` delimiter; the current built prompt contains none. The empty tool list governs built-in tools; MCP servers configured in the user Grok config are a separate surface, so audit the discovered configuration with `grok inspect` on any host where MCP servers are configured.

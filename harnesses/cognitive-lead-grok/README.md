# Cognitive Lead adapter for Grok Build Terminal UI (`grok`)

Ready-to-install adapter bundle for `grok` (the Grok Build Terminal UI binary). It is additive and leaves OpenCode, Antigravity, and Cursor untouched.

## What it bundles

- `config.toml.template`: `~/.grok/config.toml` snippet with all 8 singleton MCP servers (`127.0.0.1:8101-8103, 8105-8109`), `[ui] permission_mode = "always-approve"`, `[permission]` Git write denies, `tool = "mcp"` deny on `browser__browser_run_code_unsafe` and ask on `memory__delete_memory`, and `[compat.cursor] hooks = false` (the Cursor hook file stays for the Cursor CLI; the live Grok guard is `zac_guard_grok.py`).
- `brain-profile/`: cwd for interactive `grok-brain`. Its `.grok/config.toml` disables those 8 servers, and `disallowed-tools.txt` is the 23-ID `--disallowed-tools` list. Hands launches do not use this directory. On `grok 2.0.31`, `brain-viewer` excludes Grok fail-closed because `agent stdio` cannot select `cognitive-brain`.
- `hooks/zac_guard.json` + `scripts/zac_guard_grok.py`: PascalCase `PreToolUse` hook (`failClosed: true`) reusing `check_git_command` from `zac_guard.py`.
- `rules/grok-hands.md`: short TUI delta. `grok` 2.0.31 also loads `cursor-hands.mdc`, so this file does not repeat that table.
- Generated `agents/cognitive-discovery.md`, `agents/cognitive-executor.md` (primary agent), `agents/cognitive-brain.md` (zero-tool Brain agent), `skills/cognitive-executor/SKILL.md`, and all 27 unsplit skills.

## Install

```bash
mkdir -p ~/.grok/hooks ~/.grok/skills ~/.grok/agents ~/.grok/rules
cp harnesses/cognitive-lead-grok/hooks/zac_guard.json ~/.grok/hooks/
cp harnesses/cognitive-lead-grok/scripts/zac_guard*.py ~/.grok/hooks/
chmod +x ~/.grok/hooks/zac_guard*.py
cp -r harnesses/cognitive-lead-grok/skills/* ~/.grok/skills/
cp harnesses/cognitive-lead-grok/agents/cognitive-discovery.md ~/.grok/agents/
cp harnesses/cognitive-lead-grok/agents/cognitive-executor.md ~/.grok/agents/
cp harnesses/cognitive-lead-grok/agents/cognitive-brain.md ~/.grok/agents/
cp harnesses/cognitive-lead-grok/rules/grok-hands.md ~/.grok/rules/
# Optional Brain profile: copy harnesses/cognitive-lead-grok/brain-profile/ for isolated grok-brain runs.
```

Merge `config.toml.template` into `~/.grok/config.toml`, then run `grok --always-approve` (or use the `grok` wrapper in `scripts/shell-aliases.sh`). Keep `[features] cursor_hook_entries` off and the paired `[compat.cursor] hooks = false` set, so `grok inspect` does not report the Cursor-only hook as a load error.

# Cognitive Lead extension for Gemini CLI (`gemini`)

Ready-to-install Gemini CLI extension (`gemini-extension.json`). Does not collide with Antigravity (`~/.gemini/config/`, `~/.gemini/antigravity-cli/`) or modify OpenCode.

## What it bundles

- `gemini-extension.json`: 7 singleton MCP servers over Streamable HTTP `httpUrl` (`127.0.0.1:8101-8103, 8105-8108`), `contextFileName: "GEMINI.md"`, and `excludeTools` for `git add/checkout/commit/push`.
- `hooks/hooks.json` + `scripts/zac_guard_gemini.py`: `BeforeTool` hook for `run_shell_command` reusing `check_git_command` from `zac_guard.py`.
- `policies/zac.toml`: Gemini Policy Engine TOML rules denying Git writes (`priority = 999`) and allowing non-destructive HQ MCP tools (`priority = 100`).
- `GEMINI.md`: tool-mapping table and pointer to `AGENTS.md` + `agents/cognitive-executor.md`.
- Generated `agents/cognitive-discovery.md` (`kind: local`, read-only tools), `skills/cognitive-executor/SKILL.md`, and all 25 unsplit skills.

## Install

```bash
gemini extensions validate .agents/plugins/cognitive-lead-gemini
gemini extensions link .agents/plugins/cognitive-lead-gemini
mkdir -p ~/.gemini/policies
cp .agents/plugins/cognitive-lead-gemini/policies/zac.toml ~/.gemini/policies/
```

Merge `settings.json.template` into `~/.gemini/settings.json` so `AGENTS.md` and `GEMINI.md` load natively, then run `gemini --approval-mode=yolo --skip-trust` (or use the `gemini` wrapper in `scripts/shell-aliases.sh`).

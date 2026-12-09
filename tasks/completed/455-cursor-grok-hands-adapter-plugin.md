# Task 455: Five-harness Hands adapters (Cursor, Grok Build, Gemini CLI) and bash launchers

**File:** `tasks/completed/455-cursor-grok-hands-adapter-plugin.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-09T05:51:36Z
**Submitted:** 2026-12-08T21:29:00Z

## Source Context

## Goal

Port the Cognitive Lead AI HQ Hands adapter to Cursor (`agent`), Grok Build Terminal UI (`grok`), and Gemini CLI (`gemini`) alongside OpenCode (`opencode`) and Antigravity (`agy`), plus sourceable bash launcher wrappers (`scripts/shell-aliases.sh`) with default agent and auto-approve permissions, without modifying any OpenCode file.

## Manager's Notes

- Original request (Persian), translated and approved in autopilot mode: Cursor and Grok Build are unified (`agent` CLI already installed and authenticated); port the same structure we built for Antigravity onto Cursor (`mcp.json`, `beforeShellExecution` ZAC hook, `cognitive-discovery` subagent, `cognitive-executor` skill/Custom Mode, always-on tool-mapping rule, 25 unsplit skills, default allow/deny permissions in `~/.cursor/cli-config.json`), keep `~/.agents/skills/` absent per the OpenCode single-global-skill-root invariant (use `~/.cursor/skills/` instead), and document the easy migration path to `grok` TUI.
- OpenCode's `smart-compact`, `opencode-goal-plugin`, and `opencode-todolist` map to Cursor's built-in `/compact`, `/goal` (`CreateGoal`), and `TodoWrite`.

## Local TODOs

- [x] Research Grok Build TUI (`cursor.com/docs/cli/*`), Cursor (`agent`), Antigravity (`agy`), and Gemini CLI (`geminicli.com/docs/*`) official documentation
- [x] Write RED tests for Grok `PreToolUse`, Gemini `BeforeTool`, multi-target builder, and bash launcher wrappers (`tests/test_grok_gemini_adapters.py`)
- [x] Add `.agents/plugins/cognitive-lead-grok/` (`config.toml.template`, `hooks/zac_guard.json`, `zac_guard_grok.py`, `rules/grok-hands.md`) and `.agents/plugins/cognitive-lead-gemini/` (`gemini-extension.json`, `hooks/hooks.json`, `zac_guard_gemini.py`, `policies/zac.toml`, `GEMINI.md`, `settings.json.template`) reusing `check_git_command`
- [x] Extend `scripts/build_antigravity_plugin.py` (`--target all|antigravity|cursor|grok|gemini`, `--check`, 175 generated files) and add `scripts/shell-aliases.sh` (sourced by `~/.bash_aliases`)
- [x] Stage global installs into `~/.cursor/`, `~/.grok/`, and `~/.gemini/` while keeping `~/.agents/skills/` absent and Antigravity's `~/.gemini/{config,antigravity-cli}` untouched
- [x] Update `AGENTS.md`, `docs/conventions.md`, `docs/{cursor,grok,gemini-cli,README,DECISIONS}.md` (ADR-015 & ADR-016), `README.md`, `LLM.txt`, `scripts/README.md`, `CHANGELOG.md`, and `workflows/global-install-upgrade` memory
- [x] Verify all 5 harnesses: OpenCode (`debug config` = 7 MCPs, 25 skills), Antigravity (`agy plugin validate --strict` + wrapper smoke test), Cursor (`agent mcp list` + wrapper smoke test), Grok/Gemini adapters + bash wrappers (`159 passed`), and `check_docs_sync.py`

## Acceptance Criteria

- [x] `agy plugin validate --strict .agents/plugins/cognitive-lead` passes alongside Cursor, Grok, and Gemini adapters
- [x] `python3 scripts/build_antigravity_plugin.py --check` reports all 4 generated targets in sync (175 generated files)
- [x] `zac_guard.py`, `zac_guard_cursor.py`, `zac_guard_grok.py`, and `zac_guard_gemini.py` share `check_git_command` and pass all 36 ZAC/adapter tests
- [x] Global `~/.cursor/`, `~/.grok/`, and `~/.gemini/` installs leave `~/.agents/skills/` absent and OpenCode untouched (`opencode debug config` 7 MCPs, 25 global skills)
- [x] `scripts/shell-aliases.sh` (sourced via `~/.bash_aliases`) injects default agent/auto-approve flags while passing subcommands (`plugin`, `mcp`, `extensions`, `update`, etc.) untouched, verified live with `agy` and `agent`
- [x] No OpenCode-facing runtime/config file is modified

## Verification Evidence

- **Test command:** rtk test uv run --with pytest pytest tests/test_antigravity_zac_guard.py tests/test_cursor_zac_guard.py -q
- **Expected result:** all ZAC guard and plugin builder tests pass with exit code 0
- **Actual result:** RED first (`6 failed` in `tests/test_grok_gemini_adapters.py`), GREEN after implementation (`36 passed in 0.68s` across `test_antigravity_zac_guard.py` + `test_cursor_zac_guard.py` + `test_grok_gemini_adapters.py`; full targeted gate suite `159 passed in 6.26s` including `test_tool_catalog_truth.py`, `test_skill_registry.py`, `test_versioning_skill_portability.py`, `test_prompt_sync.py`). `python3 scripts/build_antigravity_plugin.py --check` -> `plugin (all): in sync (175 generated files)`. `agy plugin validate --strict .agents/plugins/cognitive-lead` -> `Validation passed`. `python3 scripts/check_docs_sync.py` -> `docs-sync: OK`. OpenCode: `opencode debug config` resolves 7 loopback MCPs, `~/.config/opencode/skills/` has 25 dirs, zero OpenCode files modified in `git diff`. Live bash wrapper tests (`source ~/.bash_aliases`): `agy plugin list`, `agent mcp list` (7 `ready`), `opencode --version` (`opencode v2.4.5`), `agent -p` (with injected `--force --approve-mcps --trust`), and `agy -p` (with injected `--agent cognitive-executor --dangerously-skip-permissions`) all succeeded; `~/.agents/skills` does not exist.
- **Exit code:** 0

> Verification runner rule: `uv run --with pytest pytest tests/test_antigravity_zac_guard.py tests/test_cursor_zac_guard.py -q` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Editing `~/.cursor/cli-config.json` could drop auth/model cache keys if overwritten blindly; creating `~/.agents/skills/` would break OpenCode/OpenChamber's single-root invariant.
- **Rollback plan:** Restore `~/.cursor/cli-config.json.bak`, delete `~/.cursor/{mcp.json,hooks.json,hooks,skills}` and `.agents/plugins/cognitive-lead/.cursor*` + `docs/cursor.md`, revert doc edits and restore `plugin.json` to plugin root.

---

## Execution Log & Reasoning

- Added `.agents/plugins/cognitive-lead-cursor/` (`.cursor-plugin/plugin.json`, `mcp.json` using `url`, `hooks/hooks.json` using `beforeShellExecution` + `failClosed: true`, `scripts/zac_guard_cursor.py` sharing `check_git_command` from `zac_guard.py`, `rules/cursor-hands.mdc`, `README.md`, generated `agents/cognitive-discovery.md`, `skills/cognitive-executor/SKILL.md`, and all 25 unsplit skills) plus `.cursor/{agents,rules}/` for bare `agent` discovery in-repo.
- Kept `.agents/plugins/cognitive-lead/` pure for Antigravity instead of co-locating `.cursor-plugin/` inside it, because Antigravity's `--strict` validator rejects non-Antigravity manifests/configs (`mcp.json`, `hooks/hooks.json`) with warnings.
- Extended `scripts/build_antigravity_plugin.py` (`--target all|antigravity|cursor`, `--check`) to generate both plugins from the single OpenCode source (`agents/*.md`, `skill-templates/*/`).
- Installed globally into `~/.cursor/` (`mcp.json`, `hooks.json`, `hooks/zac_guard*.py`, 26 skill dirs in `~/.cursor/skills/`, `agents/cognitive-discovery.md`, `rules/cursor-hands.mdc`, and colon-syntax `Mcp(server:tool)` allow + Git write deny rules in `~/.cursor/cli-config.json`, backed up first). Kept `~/.agents/skills/` absent per OpenCode's single-global-skill-root invariant.
- Updated `AGENTS.md`, `docs/conventions.md`, `agents/README.md`, `skill-templates/README.md`, `scripts/README.md`, `docs/cursor.md`, `docs/README.md`, `docs/DECISIONS.md` (ADR-015), `README.md`, `LLM.txt` (§1/§7.12/§10), `CHANGELOG.md`, and `.opencode/memory/workflows/global-install-upgrade.md`.
- Folded Grok Build TUI (`.agents/plugins/cognitive-lead-grok/`), Gemini CLI (`.agents/plugins/cognitive-lead-gemini/`), and five-harness bash launcher wrappers (`scripts/shell-aliases.sh` + `~/.bash_aliases`) into Task 455.
- Extended `scripts/build_antigravity_plugin.py` to support `--target all|antigravity|cursor|grok|gemini` (175 generated files verified by `--check`), while keeping `check_git_command` in `zac_guard.py` single-sourced across all 4 guard scripts.
- Installed globally into `~/.cursor/`, `~/.grok/`, and `~/.gemini/` (extension linked + `policies/zac.toml` + `settings.json`) with zero collision against Antigravity (`~/.gemini/config/`, `~/.gemini/antigravity-cli/`) and keeping `~/.agents/skills/` absent per OpenCode's single-global-skill-root rule.
- Verified all 5 harnesses (`opencode`, `agy`, `agent`, `grok` & `gemini` adapters/tests) and live bash wrapper runs (`agy`, `agent`, `opencode`), with 159 pytest gates passing and zero OpenCode files modified.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `ad4c839c6cb7e4e423d6ca87c3c929941f36577a`
<!-- END_GIT_DIFF -->

# Task 458: Multi-harness adapter fixes (Antigravity executor tools, logo, agentMode, Gemini trust cleanup) and full verification

**File:** `tasks/completed/458-multi-harness-adapter-fixes-and-verification.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-09T11:46:28Z
**Submitted:** 2026-12-09T11:30:43Z

## Source Context

## Goal

Fix the Antigravity `cognitive-executor` agent tool-surface regression when selected via `/agents` (`F1`), persist `agentMode` in `~/.gemini/antigravity-cli/settings.json` to clear the unconfigured-default notice (`F2`), add a bundled SVG logo to `.agents/plugins/cognitive-lead/plugin.json` (`F3`), remove the ignored `"trust": true` entries from `.agents/plugins/cognitive-lead-gemini/gemini-extension.json` (`F5`), rebuild and reinstall all global targets, and run full multi-harness verification without touching Task 457's files.

## Manager's Notes

- Manager requested a new task to apply all findings (`F1`–`F5`) from the live multi-harness verification and fresh `blowsh` docs audit.
- Strict parallel-session isolation: Task 457 (`tasks/qa/457-web-shell-ttyd-tmux.md`) is currently staged in `tasks/qa/` by another session. Do NOT touch, unstage, or alter any of its files (`docs/web-shell.md`, `docs/services.md`, `scripts/web-shell*`, `services/*`, `scripts/README.md`, `scripts/DECISIONS.md`, `tests/test_web_shell.py`, `tasks/qa/457-web-shell-ttyd-tmux.md`).
- Keep OpenCode untouched and `~/.agents/skills/` absent.
- Keep `COGNITIVE_MODE=automatic` override on `mcp-brain.service`.

## Local TODOs

- [x] Add explicit built-in `tools:` allowlist to `EXECUTOR_FRONTMATTER` and drop undocumented `inheritMcp`/`inheritCustomizations` in `scripts/build_antigravity_plugin.py` (`F1` / `Y3`)
- [x] Add `assets/logo.svg` and `"logo": "assets/logo.svg"` in `.agents/plugins/cognitive-lead/plugin.json` (`F3` / `Y4`)
- [x] Remove ignored `"trust": true` keys from `.agents/plugins/cognitive-lead-gemini/gemini-extension.json` (`F5` / `Y2`)
- [x] Persist `"agentMode": "auto"` in `~/.gemini/antigravity-cli/settings.json` (`F2`) and note `agentMode` / `GROK_AGENT` in `docs/antigravity.md` and `docs/grok.md` (`F2`, `F4`)
- [x] Add regression tests in `tests/test_antigravity_zac_guard.py` and `tests/test_grok_gemini_adapters.py` pinning the `cognitive-executor` `tools:` allowlist, plugin logo, and Gemini manifest `trust` absence
- [x] Rebuild all plugin targets (`python3 scripts/build_antigravity_plugin.py`), verify `--check` and `agy plugin validate --strict .agents/plugins/cognitive-lead` with zero warnings, and reinstall global targets
- [x] Run full verification: pytest adapter/ZAC suites, `check_docs_sync.py`, prettier check, live `agy --agent cognitive-executor -p` check, OpenCode parity, and `~/.agents/skills/` absence
- [x] Update `CHANGELOG.md` and Execution Log without modifying Task 457's staged lines

## Acceptance Criteria

- [x] `.agents/plugins/cognitive-lead/agents/cognitive-executor.md` explicitly lists Antigravity's built-in tools (`read_file`, `write_file`, `edit_file`, `run_command`, `search_web`, `invoke_subagent`, `manage_subagents`, `define_subagent`, `send_message`, `manage_task`, `schedule`, `ask_question`, `update_steps`) and drops undocumented `inheritMcp`/`inheritCustomizations`
- [x] `.agents/plugins/cognitive-lead/plugin.json` references `"logo": "assets/logo.svg"` and `agy plugin validate --strict .agents/plugins/cognitive-lead` passes with zero warnings
- [x] `.agents/plugins/cognitive-lead-gemini/gemini-extension.json` contains no `"trust"` keys
- [x] `~/.gemini/antigravity-cli/settings.json` sets `"agentMode": "auto"` and global Antigravity plugin is reinstalled with the updated `cognitive-executor.md`
- [x] `python3 scripts/build_antigravity_plugin.py --check` reports all targets in sync
- [x] Regression tests in `tests/test_antigravity_zac_guard.py`, `tests/test_cursor_zac_guard.py`, and `tests/test_grok_gemini_adapters.py` pass with exit code 0
- [x] `python3 scripts/check_docs_sync.py` reports `docs-sync: OK`
- [x] `~/.agents/skills/` stays absent, OpenCode stays untouched, and Task 457's files remain untouched

## Verification Evidence

- **Test command:** `python3 scripts/build_antigravity_plugin.py --check && agy plugin validate --strict .agents/plugins/cognitive-lead && uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette --with pathspec --with httpx python -m pytest tests/test_antigravity_zac_guard.py tests/test_cursor_zac_guard.py tests/test_grok_gemini_adapters.py -q && python3 scripts/check_docs_sync.py && npx --no-install prettier --check docs/antigravity.md docs/grok.md`
- **Expected result:** all targets in sync (175 files), strict plugin validation passes with zero warnings, 38 adapter/ZAC tests pass, `docs-sync: OK`, Prettier clean, live `agy --agent cognitive-executor -p` confirms all 5 core tools (`run_command`, `edit_file`, `write_file`, `call_mcp_tool`, `update_steps`), `gemini mcp list` clean, `grok inspect --json` shows 1 hook and 7 MCP servers
- **Actual result:** `plugin (all): in sync (175 generated files)`; `✔ Validation passed` (zero warnings, installed to `/home/mohammad/.gemini/config/plugins/cognitive-lead`); `38 passed in 1.26s`; `docs-sync: OK`; `All matched files use Prettier code style!`; live `agy --agent cognitive-executor -p` replied `Yes, all five are declared: run_command, edit_file, write_file, call_mcp_tool, and update_steps.` (exit 0); `gemini mcp list` clean (7 extension servers, 0 warnings); `grok inspect --json` reports `hooks: 1`, `mcpServers: 7`; `~/.agents/skills/` absent; `~/.config/opencode/skills` count 25
- **Exit code:** 0

## Definition of Done

- [x] All acceptance criteria checked with fresh command evidence
- [x] Global Antigravity plugin reinstalled and verified
- [x] `CHANGELOG.md` updated and `lint_task_file` passes
- [x] Task transitioned to `tasks/qa/` with factual diff injected

## Risk & Rollback

- **Risk:** Listing an invalid tool name in `cognitive-executor.md` `tools:` can cause Antigravity CLI to reject or hang the agent; mitigated by using only documented tool names from `antigravity.google/docs/hooks.md#supported-tools` and verifying with `agy plugin validate --strict` plus a live `agy --agent cognitive-executor -p` smoke run.
- **Rollback:** Revert `scripts/build_antigravity_plugin.py`, `.agents/plugins/cognitive-lead/plugin.json`, `.agents/plugins/cognitive-lead/assets/logo.svg`, `.agents/plugins/cognitive-lead-gemini/gemini-extension.json`, and re-run `python3 scripts/build_antigravity_plugin.py` + `agy plugin install .agents/plugins/cognitive-lead`.

## Execution Log & Reasoning

- **2026-12-09:** Root-caused the Antigravity `/agents` tool-loss bug (`F1` / `Y3`): omitting `tools:` in `cognitive-executor.md` caused Antigravity CLI `1.5.27` to expose only read/MCP tools when selected via `/agents`. Updated `scripts/build_antigravity_plugin.py` to emit the documented built-in `tools:` allowlist and drop undocumented `inheritMcp`/`inheritCustomizations`. Added `.agents/plugins/cognitive-lead/assets/logo.svg` + `"logo": "assets/logo.svg"` (`F3` / `Y4`), removed unsupported `"trust": true` from `.agents/plugins/cognitive-lead-gemini/gemini-extension.json` (`F5` / `Y2`), persisted `"agentMode": "auto"` in `~/.gemini/antigravity-cli/settings.json` (`F2`), and synced `docs/antigravity.md` and `docs/grok.md` (`F2`, `F4`). Rebuilt all 175 generated files, reinstalled the global Antigravity plugin, and verified live `agy --agent cognitive-executor -p` declares `run_command`, `edit_file`, `write_file`, `call_mcp_tool`, and `update_steps` (exit 0).
- **Parallel-session isolation:** Task 457 finished and committed in parallel without any file collision; `git status --short` contains only Task 458's 11 modified/new files.
- **Closure:** Manager replied `"approved for closure"` after verifying `cognitive-executor` live in the resumed session.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `19c35146bcf52e5672198ca24a3a8341f8c6c718`
<!-- END_GIT_DIFF -->

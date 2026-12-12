# Task 468: Five-Harness Full Autonomy & Adapter Parity Fixes

**File:** `tasks/completed/468-five-harness-full-autonomy-and-adapter-fixes.md`
**Source:** orchestrator
**Type:** improvement
**Status:** closed
**Finished:** 2026-12-12T18:56:09Z
**Submitted:** 2026-12-12T18:38:49Z
**Started:** 2026-12-12T18:33:44Z
**Estimate:** 3h
**Deadline:** 2026-12-13
**Depends on:** [467]
**Milestone:** none

## Goal

Achieve 100% non-interactive XML task execution across all five Hands harnesses (OpenCode, Antigravity, Grok Build, Cursor, and Gemini CLI) while preserving ZAC git write denies and fixing audit findings A1–A5.

## Blueprint Reference

Approved Path B wave (Task 468: 5-harness 100% autonomy & adapter parity fixes).

## Manager's Notes

100% non-interactive XML task execution across OpenCode, Antigravity, Grok Build, Cursor, and Gemini CLI while preserving ZAC git write denies; fix all 5 audit findings A1–A5:
- A1: Antigravity `settings.json.template` (`agentMode: "auto"`, `usageIndicators`, `permissions`), 300s Telegram MCP timeout, and `antigravity-hands.md` skill path fix.
- A2: Cursor `cli-config.permissions.json` (`approvalMode: "allowlist"`, `permissions.allow`, `permissions.deny`).
- A3: Grok `config.toml.template` `[[permission.rules]]` array-of-tables with `write`/`edit` allow rules + 300s Telegram MCP timeout.
- A4: Gemini CLI `settings.json.template` (`defaultApprovalMode: "auto_edit"` schema-valid enum with CLI `--approval-mode=yolo`, `security.folderTrust.enabled: false`).
- A5: OpenCode `external_directory` allow rules for HQ global harness config areas (`agents/cognitive-executor.md` and `opencode.json`).
Global harness configs synced and `acp-{opencode,agy,grok}.service` restarted as Manager-authorized actions.

## Local TODOs

- [x] Step 1: Create and claim Task 468
- [x] Step 2: Write failing RED regression tests in `tests/test_antigravity_zac_guard.py`, `tests/test_cursor_zac_guard.py`, and `tests/test_grok_gemini_adapters.py`
- [x] Step 3: Fix A1 — Antigravity `agy` full autonomy template, 300s Telegram timeout, and `antigravity-hands.md`
- [x] Step 4: Fix A2 & A5 — Cursor permissions template and OpenCode `external_directory` HQ global dirs
- [x] Step 5: Fix A3 & A4 — Grok `[[permission.rules]]` & 300s timeout + Gemini CLI `yolo` & `folderTrust`
- [x] Step 6: Rebuild multi-harness generated files and update Living Folder Docs + `CHANGELOG.md`
- [x] Step 7: Sync all 5 global harness configs, restart `acp-{opencode,agy,grok}.service`, and run GREEN verification gates
- [x] Step 8: Complete documentation & `CHANGELOG.md` verification
- [x] Step 9: Finalize task file, lint, and transition to QA

## Acceptance Criteria

- [x] `.agents/plugins/cognitive-lead/settings.json.template` exists with `agentMode: "auto"`, `usageIndicators`, `permissions.allow` (core tools + 7 MCP patterns), and `permissions.deny` (4 ZAC git write commands)
- [x] `.agents/plugins/cognitive-lead/mcp_config.json` sets `mcpServers.telegram.timeoutSeconds == 300` and `rules/antigravity-hands.md` no longer references `.agents/skills/`
- [x] `.agents/plugins/cognitive-lead-cursor/cli-config.permissions.json` exists with `approvalMode: "allowlist"`, `permissions.allow`, and `permissions.deny`
- [x] `agents/cognitive-executor.md` and `opencode.json` allow `external_directory` access to `*/.config/opencode/**`, `*/.config/zed/**`, `*/.config/systemd/user/**`, `*/.cursor/**`, `*/.grok/**`, and `*/.gemini/**` while keeping `*` as `ask`
- [x] `.agents/plugins/cognitive-lead-grok/config.toml.template` uses `[[permission.rules]]` array-of-tables with `write` and `edit` allow rules and `tool_timeout_sec = 300` for Telegram
- [x] `.agents/plugins/cognitive-lead-gemini/settings.json.template` sets `general.defaultApprovalMode == "auto_edit"` and `security.folderTrust.enabled == false`
- [x] All 5 global harness configs synced, `acp-{opencode,agy,grok}.service` restarted, `gemini mcp list` shows all 7 MCPs enabled, and all pytest + docs/build/prettier/diff checks pass
- [x] `docs/antigravity.md`, `docs/cursor.md`, `docs/grok.md`, `docs/gemini-cli.md`, `agents/DECISIONS.md`, `docs/DECISIONS.md`, and `CHANGELOG.md` updated

## Verification Evidence

- **RED gate command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_antigravity_zac_guard.py tests/test_cursor_zac_guard.py tests/test_grok_gemini_adapters.py -q`
- **RED expected result:** 3 new regression tests fail before production edits (exit code 1)
- **RED actual result:** 3 failed, 40 passed in 0.89s (`test_antigravity_autonomy_template_and_telegram_timeout`, `test_cursor_autonomy_permissions_template_and_opencode_external_dirs`, `test_grok_and_gemini_autonomy_templates_and_timeouts`)
- **RED exit code:** 1
- **Test command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_antigravity_zac_guard.py tests/test_cursor_zac_guard.py tests/test_grok_gemini_adapters.py tests/test_agent_tool_gate.py tests/test_prompt_sync.py tests/test_zed_acp.py -q`
- **Expected result:** All tests pass with exit code 0
- **Actual result:** `139 passed in 5.25s`
- **Exit code:** 0
- **Additional gates:**
  - `python3 scripts/build_antigravity_plugin.py && python3 scripts/build_antigravity_plugin.py --check && agy plugin validate --strict .agents/plugins/cognitive-lead` → `175 generated files` in sync, `✔ Validation passed`, exit 0
  - `systemctl --user restart acp-opencode.service acp-agy.service acp-grok.service && ~/.config/opencode/scripts/acp-hands.sh status` → `opencode: RUNNING`, `agy: RUNNING`, `grok: RUNNING`, exit 0
  - `timeout 15 gemini mcp list 2>&1` (post-hotfix) → zero `Invalid configuration` warnings, all 7 MCP servers (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`) `Connected`, exit 0
  - `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_grok_gemini_adapters.py tests/test_antigravity_zac_guard.py tests/test_cursor_zac_guard.py -q` (post-hotfix) → `43 passed in 0.54s`, exit 0
  - `npx prettier --write docs/gemini-cli.md docs/DECISIONS.md CHANGELOG.md && git diff --check` → exit 0
  - `python3 scripts/check_docs_sync.py` → `docs-sync: OK`, exit 0
  - `npx prettier --write` (on `.md`/`.json` files; `.template` extensions skipped by prettier) + `git diff --check` → exit 0

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Overly permissive global harness settings or malformed TOML/JSON templates could break tool execution or weaken ZAC git write denies.
- **Rollback plan:** Revert modified repo templates/docs via git checkout of individual hunks (by Manager) and restore previous global harness config backups.

---

## Execution Log & Reasoning

Implemented all five audit fixes (A1–A5) for non-interactive XML execution across OpenCode, Antigravity, Cursor, Grok Build, and Gemini CLI while preserving ZAC git write denies:

- **A1 (Antigravity):** Added `.agents/plugins/cognitive-lead/settings.json.template` (`agentMode: "auto"`, `usageIndicators`, built-in + 7 MCP allow rules, 4 ZAC git denies), raised `telegram.timeoutSeconds` to `300` in `.agents/plugins/cognitive-lead/mcp_config.json`, and updated `.agents/plugins/cognitive-lead/rules/antigravity-hands.md` to reference the installed `cognitive-lead` plugin instead of `.agents/skills/`.
- **A2 (Cursor):** Added `.agents/plugins/cognitive-lead-cursor/cli-config.permissions.json` (`approvalMode: "allowlist"`, `Read(**)`, `Write(**)`, `Shell(*)`, 7 MCP allows, ZAC + `rm -rf` denies).
- **A3 (Grok Build):** Converted `.agents/plugins/cognitive-lead-grok/config.toml.template` to `[[permission.rules]]` array-of-tables with `write` and `edit` allow rules alongside the 4 ZAC git denies, raised `[mcp_servers.telegram]` `tool_timeout_sec` to `300`, and updated `grok-hands.md` / `cursor-hands.mdc` rule descriptions.
- **A4 (Gemini CLI):** Updated `.agents/plugins/cognitive-lead-gemini/settings.json.template` to set `general.defaultApprovalMode: "auto_edit"` (schema-valid enum; CLI launches still use `--approval-mode=yolo` via `scripts/shell-aliases.sh`), `security.folderTrust.enabled: false`, and `security.auth` `oauth-personal`.
- **A5 (OpenCode):** Expanded `external_directory` allow rules in `agents/cognitive-executor.md` and `opencode.json` to include `*/.config/opencode/**`, `*/.config/zed/**`, `*/.config/systemd/user/**`, `*/.cursor/**`, `*/.grok/**`, and `*/.gemini/**` while keeping `*` as `ask`.
- **Docs, Tests & Global Sync:** Added RED-then-GREEN regression tests in `tests/test_antigravity_zac_guard.py`, `tests/test_cursor_zac_guard.py`, and `tests/test_grok_gemini_adapters.py` (3 RED failed -> 139 GREEN passed), rebuilt 175 plugin files, updated `docs/{antigravity,cursor,grok,gemini-cli}.md`, `agents/DECISIONS.md`, `docs/DECISIONS.md` (ADR-020), and `CHANGELOG.md`, synced all 5 global harness configs, and restarted `acp-{opencode,agy,grok}.service`.

- **QA Hotfix (V1/M1):** Updated `general.defaultApprovalMode` from `"yolo"` to schema-valid `"auto_edit"` in `.agents/plugins/cognitive-lead-gemini/settings.json.template`, `tests/test_grok_gemini_adapters.py`, `docs/gemini-cli.md`, `docs/DECISIONS.md`, `CHANGELOG.md`, and live `~/.gemini/settings.json` (while CLI launches still pass `--approval-mode=yolo` via `scripts/shell-aliases.sh`). Re-verified `timeout 15 gemini mcp list 2>&1` with zero `Invalid configuration` errors and all 7 MCPs `Connected`, plus `43 passed in 0.54s` on the adapter/ZAC pytest suite.
- Closure (2026-12-12): Manager approved closure with exact literal "Approved for closure" after Code Reviewer PO_REVIEW_PENDING; moved to tasks/completed/ and committed atomically via custom_context_commit_and_clean_task.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `b52b6763241dc43e12f6a3a689cca6de848fb53c`
<!-- END_GIT_DIFF -->

# Task 541: Final Host Global Sync and Drift Audit

**File:** `tasks/qa/541-final-host-global-sync-and-drift-audit.md`
**Source:** manager
**Type:** chore
**Status:** in-progress
**Submitted:** 2026-12-29T14:35:34Z
**Started:** 2026-12-29T14:33:11Z
**Estimate:** 1h
**Deadline:** 2027-01-01
**Depends on:** [540]

## Goal

Execute final `LLM.txt` Path B host global sync and full drift audit after Tasks 538–540 complete, retiring `mcp-brain.service` cleanly, syncing all 7 MCPs/scripts/prompts/8 harnesses, and verifying zero repo-vs-host drift.

## Manager's Notes

- Explicit T2 host approval is required before mutating live host configs or systemd units.
- Back up live user configs at mode `0600` before editing; print zero secret values.
- Keep ZAC deny/ask rules and hooks intact across all harnesses.
- Never restart session-hosting `brain-viewer.service` mid-turn (Manager restarts manually post-closure).

## Local TODOs

- [x] Confirm explicit Manager T2 approval before host sync
- [x] Back up live user configs at `0600`
- [x] Retire `mcp-brain.service` cleanly and sync all 7 MCPs, scripts, prompts, and 8 harnesses
- [x] Run full drift audit (`smoke_test_setup.py --json`, `check_docs_sync.py`, `build_antigravity_plugin.py --check`)

## Acceptance Criteria

- [x] `mcp-brain.service` is stopped, disabled, and removed cleanly from active host configuration.
- [x] All 7 MCP servers, scripts, prompts, and 8 harness global installs match repository sources with zero drift.
- [x] ZAC rules/hooks stay enforced across all harnesses and zero secrets are printed.
- [x] `brain-viewer.service` is not restarted mid-turn; Manager receives manual restart note if needed.
- [x] `smoke_test_setup.py --json`, `check_docs_sync.py`, and `build_antigravity_plugin.py --check` exit 0.

## Verification Evidence

- **Backup directory (`0700`):** `/home/mohammad/.local/state/cognitive-lead-backups/task-541-20261229T143316Z` (6 target files backed up at mode `0600`: `claude-brain-launch-brain.sh`, `opencode-brain-agents-cognitive-brain.md`, `opencode-brain-dot-opencode-cognitive-brain.md`, `opencode-shell-strategy.md`, `orphan-web-shell-proxy.py`, `orphan-web-shell-reconnect.js`).
- **Sync & orphan removal (`H1`–`H5`):** `diff -q` exit `0` for `opencode-shell-strategy.md`, both `cognitive-brain.md` copies under `~/.config/opencode-brain/`, and `launch-brain.sh` (`-x` verified); stale orphan copies `~/.config/opencode/scripts/web-shell-proxy.py` and `web-shell-reconnect.js` removed (`test ! -e` exit `0`).
- **Restarted non-session systemd units (all `active`, `NRestarts=0`):** `zen-bridge.service` (`MainPID=3072931`), `mcp-lint.service` (`MainPID=3072984`), `mcp-context.service` (`MainPID=3072977`), `mcp-memory.service` (`MainPID=3072981`), `mcp-planner.service` (`MainPID=3072979`), `mcp-browser.service` (`MainPID=3072941`), `mcp-telegram.service` (`MainPID=3072993`).
- **Protected session-hosting daemons (untouched; exact pre-restart `MainPID` and `NRestarts=0` preserved):** `brain-viewer.service` (`MainPID=2963355`), `web-shell.service` (`MainPID=1290`), `code-server.service` (`MainPID=1269`), `acp-agy.service` (`MainPID=2899201`), `acp-opencode.service` (`MainPID=2899202`), `acp-grok.service` (`MainPID=2899334`), `acp-gemini.service` (`MainPID=2899698`), `acp-cursor.service` (`MainPID=2899258`).
- **U8 drift, retired-artifact absence, skill/agent counts, and health endpoints:** `U8_AUDIT_PASS` (`27` OpenCode skills, `2` OpenCode agents, `28` Cursor skills, `28` Grok skills; all 9 retired/orphan paths absent; `8081=200`, `8108=200`, `8110=200`), exit `0`.
- **Host ZAC boolean checks (zero secrets printed):** `agy` (`browser_deny=True`, `browser_allow=True`), `cursor` (`browser_allow=True`, `browser_deny=True`), `grok` (`cursor_hooks_false=True`, `cursor_entries_false=True`, `browser_deny=True`, `memory_ask=True`, `stale_brain_viewer=False`).
- **Test command:** `rtk test python3 scripts/smoke_test_setup.py --json`
- **Expected result:** Zero failures and zero repo-vs-host drift across all 7 MCPs, harnesses, scripts, and prompts.
- **Actual result:** `ok: True`, `results: len=94 ok=94 fail=0` (`SMOKE_JSON_EXIT=0`).
- **Exit code:** `0`
- **Repo sync checks:** `python3 scripts/check_docs_sync.py` -> `docs-sync: OK` (exit `0`); `python3 scripts/build_antigravity_plugin.py --check` -> `plugin (all): in sync (248 generated files, 8 harnesses)` (exit `0`); `python3 scripts/prompt-build/assemble_system_prompt.py --check` -> `check: system-prompt.md is current` (exit `0`).
- **Targeted pytest suite:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_prompt_sync.py tests/test_zed_acp.py tests/test_setup_smoke.py -q` -> `129 passed in 15.12s`, exit `0`.
- **Strict Tooling Gate skip record:** repo root `/home/mohammad/cognitive-lead-hq`, marker scan list `pyproject.toml, package.json`, matched stack skills empty, reason phrase T2 host operational sync and Markdown memory/changelog chore with no application code changes.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Global sync overwrites live user settings, credentials, or breaks an active CLI/daemon session.
- **Rollback plan:** Restore modified host configs from the `0600` backups created before sync and re-enable any disabled unit if needed.

---

## Execution Log & Reasoning

- **Brainstorm:** not required — Task 541 follows the canonical `LLM.txt` Path B runbook with deterministic SHA-256 drift evidence (4 drifted host files, 2 orphan copies, 1 stale memory shard) and explicit T2 session-daemon exclusions.
- **Authorization:** Selected path `Option O1` under explicit Manager T2 `"Approved"` granted at `2026-12-29T14:31:47Z` (`2026-12-29T15:31:47+01:00`).
- **Pre-sync baseline:** `mcp-brain.service` already retired (`LoadState=not-found`), 16 retired paths already absent, all 15 systemd unit files and 7 MCP server dirs already byte-identical to repo `HEAD` (`3836e26`).
- **Actions executed:**
  1. Scheduled/claimed Task 541 via Planner MCP (`claim_next`).
  2. Created mode `0700` backup dir `/home/mohammad/.local/state/cognitive-lead-backups/task-541-20261229T143316Z` with mode `0600` backups of all 6 target host files.
  3. Synced `H1`–`H4` (`~/.config/opencode/opencode-shell-strategy.md`, both `~/.config/opencode-brain/` `cognitive-brain.md` copies, and executable `~/.config/claude-brain/scripts/launch-brain.sh`) and removed `H5` stale orphan copies (`~/.config/opencode/scripts/web-shell-proxy.py` and `web-shell-reconnect.js`).
  4. Updated `.opencode/memory/workflows/global-install-upgrade.md` (`R1`) to `7` MCPs (`8101`-`8103`, `8106`-`8109`), `15` systemd units, removed stale `mcp-brain.service` / `brain_turn` instructions (retaining the explicit "keep absent" note for retired artifacts), ran `rebuild_memory_index` (`28 memories indexed`; `index.md` unchanged), and updated `CHANGELOG.md` via Parse-Then-Append.
  5. Reloaded systemd user daemon and restarted ONLY the 7 non-session units (`zen-bridge`, `mcp-lint`, `mcp-context`, `mcp-memory`, `mcp-planner`, `mcp-browser`, `mcp-telegram`) to `active` / `NRestarts=0`. Verified all 8 protected session daemons kept their exact pre-restart `MainPID` and `NRestarts=0`.
  6. Verified `U8` drift/health checks, `smoke_test_setup.py --json` (`94/94`), `check_docs_sync.py`, `build_antigravity_plugin.py --check`, `assemble_system_prompt.py --check`, and targeted pytest (`129 passed in 15.12s`).
- **Manual Manager note:** `brain-viewer.service` (`MainPID=2963355`) was intentionally not restarted mid-turn. After closure, the Manager may run `systemctl --user restart brain-viewer.service` manually if desired.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/.opencode/memory/workflows/global-install-upgrade.md b/.opencode/memory/workflows/global-install-upgrade.md
index 35fcac5..9997b99 100644
--- a/.opencode/memory/workflows/global-install-upgrade.md
+++ b/.opencode/memory/workflows/global-install-upgrade.md
@@ -8,18 +8,18 @@ Role split: `LLM.txt` Path A handles fresh installs. `LLM.txt` Path B (`## Globa

 The shipped Brain prompt is one unified `system-prompt.md` at `v10.0.2`. Dual prompts and the eight retired stage prompt files are gone.

-1. Repo-to-Global Split. Repo `opencode.json` has permissions only. Global `~/.config/opencode/opencode.json` has 8 `type: "remote"` loopback URLs on `8101`-`8103` and `8105`-`8109`. `browser_run_code_unsafe` stays denied.
+1. Repo-to-Global Split. Repo `opencode.json` has permissions only. Global `~/.config/opencode/opencode.json` has 7 `type: "remote"` loopback URLs on `8101`-`8103` and `8106`-`8109`. `browser_run_code_unsafe` stays denied.

-2. OpenCode (`~/.config/opencode/`). Sync all MCP servers, `mcp-common`, `mcp-planner-server` (`+ static/`), `mcp-browser-server` (`npm install --no-package-lock && npx playwright install chromium`), `zen-bridge`, and `scripts/`. Keep 27 skills: prune retired directories and remove `README.md`/`DECISIONS.md`. Keep 2 agents (`cognitive-executor.md`, `cognitive-discovery.md`). Sync only unified `system-prompt.md`. Prune `system-prompt.manual.md` and `build/stage-prompts/`. Also prune `~/.config/claude-brain/prompts/system-prompt.manual.md`. Remove the four retired LiteLLM files `jev_adapter.py`, `jev_live.py`, `loop_guard.py`, and `session_ledger.py`, then verify `LITELLM_ABSENT`. Run `uv sync --frozen` before restart. Keep `~/.agents/skills/` absent.
+2. OpenCode (`~/.config/opencode/`). Sync all MCP servers, `mcp-common`, `mcp-planner-server` (`+ static/`), `mcp-browser-server` (`npm install --no-package-lock && npx playwright install chromium`), `zen-bridge`, and `scripts/`. Keep 27 skills: prune retired directories and remove `README.md`/`DECISIONS.md`. Keep 2 agents (`cognitive-executor.md`, `cognitive-discovery.md`). Sync only unified `system-prompt.md`. Prune `system-prompt.manual.md` and `build/stage-prompts/`. Also prune `~/.config/claude-brain/prompts/system-prompt.manual.md`. Keep retired `mcp-brain-bridge`, `brain-viewer-relay.token`, `mcp-brain.service`, and `~/.agents/skills/` absent. Run `uv sync --frozen` before restart.

-3. Antigravity. Run `build_antigravity_plugin.py --check`, `agy plugin validate --strict`, and `agy plugin install` (27 skills, 3 agents, 8 MCPs). Preserve `settings.json`.
+3. Antigravity. Run `build_antigravity_plugin.py --check`, `agy plugin validate --strict`, and `agy plugin install` (27 skills, 3 agents, 7 MCPs). Preserve `settings.json`.

 4. Cursor (`~/.cursor/`) and Grok (`~/.grok/`). Prune retired skills and sync 28 skills, hooks, agents, and rules. Preserve `~/.cursor/cli-config.json` and `~/.grok/config.toml`, including `[compat.cursor] hooks = false`.

 5. Gemini CLI. Sync `GEMINI.md`. Keep the extension link `~/.gemini/extensions/cognitive-lead-gemini` (28 skills). Remove duplicate `~/.gemini/{skills,agents,policies/zac.toml}`.

-6. Systemd. 16 units under `services/`, including `mcp-browser`, `acp-*`, `zen-bridge`, `brain-viewer`, `web-shell`, and `code-server`. Sync units, `daemon-reload`, and restart in order. After the restart block, wait `sleep 2` before the `:8081`, `:8108`, and `:8110` health checks. Never restart the self ACP daemon or OpenCode mid-turn. Verify with `diff -rq` and `is-active`.
+6. Systemd. 15 units under `services/`, including `mcp-browser`, `acp-*`, `zen-bridge`, `brain-viewer`, `web-shell`, and `code-server`. Sync units, `daemon-reload`, and restart in order. After the restart block, wait `sleep 2` before the `:8081`, `:8108`, and `:8110` health checks. Never restart the self ACP daemon or OpenCode mid-turn. Verify with `diff -rq` and `is-active`.

 7. Prompt-only Brain profiles. Sync `~/.config/opencode-brain/`, `~/.config/claude-brain/` (`chmod +x launch-brain.sh`), `~/.config/claude-brain/prompts/brain.md`, `~/.config/grok-brain/`, `~/.grok/agents/cognitive-brain.md`, and `~/.cursor/agents/cognitive-brain.md`. Never copy `cognitive-brain.md` into `~/.config/opencode/agents/`.

-Hands boundary: by default Hands runs repo preflight and read-only drift verification. With explicit Manager T2 approval (Approved on a global-sync plan), Hands may execute Path B host-dir file sync, dependency sync, plugin install, unit sync, and non-session daemon restarts while preserving all live credentials/configs and ZAC; mcp-brain.service, brain-viewer.service, web-shell.service, code-server.service, self-ACP/OpenCode restarts, and OS reboot still execute from the Manager's host shell, never mid-`brain_turn`.
+Hands boundary: by default Hands runs repo preflight and read-only drift verification. With explicit Manager T2 approval (Approved on a global-sync plan), Hands may execute Path B host-dir file sync, dependency sync, plugin install, unit sync, and non-session daemon restarts while preserving all live credentials/configs and ZAC; brain-viewer.service, web-shell.service, code-server.service, self-ACP/OpenCode restarts, and OS reboot still execute from the Manager's host shell, never mid-turn.
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 03af432..22ae7c0 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -13,6 +13,7 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Changed

+- Completed final `LLM.txt` Path B host global sync and drift audit under explicit Manager T2 approval (`Option O1`): backed up 6 target files at mode `0600` (`0700` dir), synced the 4 drifted host files (`~/.config/opencode/opencode-shell-strategy.md`, both `~/.config/opencode-brain/` `cognitive-brain.md` copies, and executable `~/.config/claude-brain/scripts/launch-brain.sh`), removed 2 stale orphan `web-shell*` copies from `~/.config/opencode/scripts/`, restarted only the 7 non-session systemd user units (`zen-bridge`, `mcp-lint`, `mcp-context`, `mcp-memory`, `mcp-planner`, `mcp-browser`, `mcp-telegram`) to `NRestarts=0` while keeping `brain-viewer.service` and all 7 other protected session daemons untouched, and aligned `.opencode/memory/workflows/global-install-upgrade.md` to `7` MCPs and `15` units with retired `mcp-brain.service` / `8105` / `brain_turn` references removed (Task 541).
 - Simplified the unified platform to one direct supervised workflow across `system-prompt.md`, `prompts/`, `agents/`, `AGENTS.md`, `skill-templates/`, `LLM.txt`, `docs/`, and all 8 regenerated `harnesses/` bundles (reducing HQ MCP servers from `8` to `7`, retiring port `8105` alongside `8104`, and replacing `check_relay_hygiene` with `check_retired_relay_absent` in `scripts/smoke_test_setup.py`). Kept `brain-viewer` SQLite compatibility by retaining additive legacy columns/tables untouched on open (zero `DROP TABLE`/`DROP COLUMN`) while removing all relay keys from API responses, removed unused `--with 'httpx>=0.27'` from `services/brain-viewer.service` and `docs/brain-viewer.md`, and executed Manager-approved T2 host leftover cleanup and sync without restarting `brain-viewer.service` (Task 539).
 - Enabled per-project relay mode for `cognitive-lead-hq` and folded the full setup/harness/ACP/docs/smoke-test audit fixes: removed the `AGENTS.md` manual-only `override.conf` rule, set `.opencode/cognitive-mode.json` to `"mode": "relay"`, updated `test_cognitive_mode_config_is_manual_by_default`, fixed the live `acp-grok.service` crash-loop by dropping `--agent` from `scripts/acp-hands.sh` (verified `ActiveState=active`, `NRestarts=0` after 12,118 restarts), added fail-closed `_agy_brain_env` and explicit `cursor` exclusion test in `brain-viewer/acp_bridge.py`, fixed `services/brain-viewer.service` NVM pin and `services/mcp-brain.service` `WorkingDirectory`, resolved multi-project attachment labels against explicit `project_root` in `mcp-brain-bridge/server.py`, updated `capability.py` (`browser_`, 11 planner tools, 3 missing stages), fixed `web`/`blowsh` 960s timeouts across harnesses, upgraded OpenCode template to V2 `mcp.servers`, added `[features] cursor_hook_entries = false` to Grok template, added `--disallowedTools "mcp__*"` to Claude Brain launcher, fixed symlinked Gemini extension lookup in `scripts/shell-aliases.sh`, removed stale `automatic` and `~/.gemini/skills/` references, regenerated all 8 harnesses, synced `LLM.txt`/docs/`DECISIONS.md`, extended `scripts/check_docs_sync.py` to scan `.sh`/`.service`, added `scripts/smoke_test_setup.py` + `tests/test_setup_smoke.py`, and executed Manager-approved T2 global sync (Task 532).
 - Strictly separated Manual Mode from Relay Mode in `agents/cognitive-executor.md` and `agents/README.md`: inbox handoff pointers (`tasks/.relay/inbox/*.xml`) apply only when Relay Mode is explicitly enabled via `.opencode/cognitive-mode.json` (`"mode": "relay"`) or `COGNITIVE_MODE=relay`, and never override `manual` mode. Regenerated all 8 harness bundles, synced global installs, switched global `mcp-brain.service` override and all local projects (`apex`, `hesab-ketab`, alongside existing `manual` HQ, `dumble`, and `vpn-split-exit`) to `manual`, and cleaned stale `.relay/inbox/*.xml` runtime artifacts (Task 531).
```
<!-- END_GIT_DIFF -->

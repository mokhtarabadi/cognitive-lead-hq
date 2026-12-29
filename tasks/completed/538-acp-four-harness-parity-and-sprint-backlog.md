# Task 538: 4-Harness ACP Parity Remediation, Grok Hook Smoke Guard, Idle Daemon Refresh, and Sprint Backlog Seeding

**File:** `tasks/qa/538-acp-four-harness-parity-and-sprint-backlog.md`
**Source:** manager
**Type:** bug
**Status:** in-progress
**Submitted:** 2026-12-29T11:59:08Z
**Started:** 2026-12-29T11:55:59Z
**Estimate:** 1.5h
**Deadline:** 2026-12-29

## Goal

Close the verified 4-harness ACP parity gaps by adding `install.grok_hooks` drift detection to `scripts/smoke_test_setup.py`, syncing legacy `~/.grok/scripts/zac_guard_grok.py` with a `0600` backup, refreshing the 4 idle `acp-*` user daemons without touching `brain-viewer.service`, aligning `docs/zed-acp.md` versions, and seeding sprint backlog cards `539`–`542`.

## Manager's Notes

- Audit reference: `context-reports/acp-four-harness-audit.md` (no content read here per discovery-report guardrail).
- Hard safety boundaries:
  - Never restart `brain-viewer.service` (baseline `MainPID=1268`, active Brain ACP Chat host), `web-shell.service`, or any `mcp-*` unit.
  - Only restart `acp-opencode.service`, `acp-agy.service`, `acp-cursor.service`, and `acp-grok.service` after verifying `client_connected == False` and `sessions == []` on all four via `scripts/acp_daemon.py status <name> --json`.
  - Back up `~/.grok/scripts/zac_guard_grok.py` at mode `0600` before syncing if it exists; print zero secret values.
  - Zero raw `git add`, `git checkout`, `git commit`, or `git push`; stage only via `custom_context_qa_transition`.
- Stack-skill skip record: repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `build.gradle.kts, pyproject.toml, package.json, vite.config.*, nuxt.config.*, nest-cli.json, prisma/schema.prisma`; matched skills empty; reason phrase HQ platform Python smoke checks, systemd user service verification, and Markdown docs/backlog cards with no application stack blueprint.

## Local TODOs

- [x] Record baseline systemd PIDs for `brain-viewer.service` and the 4 `acp-*` units
- [x] Create, schedule (`1.5h`, `2026-12-29`), and claim Task 538 into `tasks/in-progress/`
- [x] Add RED-first `test_check_host_clis_validates_live_grok_hooks_and_stale_scripts_copy` in `tests/test_setup_smoke.py` and confirm RED
- [x] Implement `_check_grok_hooks_install` / `install.grok_hooks` in `scripts/smoke_test_setup.py`
- [x] Update `docs/zed-acp.md`, living folder docs (`scripts/`, `docs/`, `tests/`), and `CHANGELOG.md`
- [x] Seed sprint backlog cards `539`–`542`, schedule dependencies via Planner MCP, and lint all four backlog files
- [x] Execute T2 sync of `~/.grok/scripts/zac_guard_grok.py` and guarded refresh of the 4 idle `acp-*` daemons
- [x] Run GREEN verification suite, smoke check, docs sync, plugin check, lint, and transition to `tasks/qa/`

## Acceptance Criteria

- [x] `test_check_host_clis_validates_live_grok_hooks_and_stale_scripts_copy` fails RED before implementation (`KeyError: 'install.grok_hooks'`) and passes GREEN after implementation covering all 8 cases.
- [x] `scripts/smoke_test_setup.py` exposes `_check_grok_hooks_install` and emits `install.grok_hooks` validating `hooks/zac_guard.json`, executable `hooks/zac_guard_grok.py`, and any legacy `scripts/zac_guard_grok.py`.
- [x] `docs/zed-acp.md` fixes the spacing typo on line 125 and updates OpenCode `v2.4.5` -> `v2.6.7` and Antigravity `1.6.1` -> `1.6.5`.
- [x] Living folder docs (`scripts/README.md`, `scripts/DECISIONS.md` ADR-033, `docs/DECISIONS.md` ADR-038, `tests/README.md`, `tests/DECISIONS.md` ADR-028) and `CHANGELOG.md` (`### Fixed`) are updated.
- [x] Backlog cards `539`, `540`, `541`, and `542` exist in `tasks/backlog/`, are scheduled with estimates/deadlines/dependencies via `schedule_tasks`, and pass `lint_task_file`.
- [x] `~/.grok/scripts/zac_guard_grok.py` (backed up at `0600` if present) matches `harnesses/cognitive-lead-grok/scripts/zac_guard_grok.py` (and `zac_guard.py` if present).
- [x] All 4 `acp-*` daemons pass pre-restart idle check, restart cleanly with `NRestarts=0`, fresh PIDs/timestamps, `child_alive=true`, and `dropped_events=0`, while `brain-viewer.service` remains unchanged (`MainPID=1268`).
- [x] All targeted pytest tests, `smoke_test_setup.py --json`, `check_docs_sync.py`, and `build_antigravity_plugin.py --check` exit 0.

## Verification Evidence

- **Test command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_setup_smoke.py tests/test_zed_acp.py tests/test_grok_gemini_adapters.py -q`
- **Expected result:** RED check fails with `KeyError: 'install.grok_hooks'`; GREEN suite, `smoke_test_setup.py --json`, `check_docs_sync.py`, and `build_antigravity_plugin.py --check` exit 0; 4 idle `acp-*` daemons refreshed with `NRestarts=0` and `brain-viewer.service` unchanged at `MainPID=1268`.
- **Actual result:**
  - RED check (`rtk test ... -k test_check_host_clis_validates_live_grok_hooks_and_stale_scripts_copy -q`): `1 failed, 26 deselected in 0.30s` (exit code 1); raw rerun confirmed `KeyError: 'install.grok_hooks'`.
  - Syntax check (`python3 -m py_compile scripts/smoke_test_setup.py`): exit code 0.
  - GREEN targeted pytest (`rtk test uv run ... tests/test_setup_smoke.py tests/test_zed_acp.py tests/test_grok_gemini_adapters.py -q`): `59 passed in 15.00s` (exit code 0).
  - `python3 scripts/smoke_test_setup.py --json`: `"ok": true`, including `"install.grok_hooks": json_ok=True, hook_py_ok=True, hook_exec=True, legacy_scripts_ok=True` (exit code 0).
  - `python3 scripts/check_docs_sync.py`: `docs-sync: OK` (exit code 0).
  - `python3 scripts/build_antigravity_plugin.py --check`: `plugin (all): in sync (248 generated files, 8 harnesses)` (exit code 0).
  - Backlog card lints (`lint_task_file` on `539`–`542`): all 4 passed.
  - Pre-restart idle check: all 4 (`opencode`, `agy`, `cursor`, `grok`) reported `child_alive=True connected=False sessions=0`.
  - Post-restart systemd & ACP status: `brain-viewer.service` unchanged (`MainPID=1268`, `ActiveEnterTimestamp=Mon 2026-12-28 15:45:01 CET`, `NRestarts=0`); `acp-opencode` (`MainPID=2725984`, `NRestarts=0`, `child_alive=true`, `dropped_events=0`), `acp-agy` (`MainPID=2725910`, `NRestarts=0`, `child_alive=true`, `dropped_events=0`), `acp-cursor` (`MainPID=2725797`, `NRestarts=0`, `child_alive=true`, `dropped_events=0`), `acp-grok` (`MainPID=2725780`, `NRestarts=0`, `child_alive=true`, `dropped_events=0`).
- **Exit code:** 0

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Restarting an `acp-*` daemon while a client is attached would interrupt an active session; stale legacy `~/.grok/scripts/zac_guard_grok.py` could shadow the updated hook; a broken smoke check could fail host verification falsely.
- **Rollback plan:** Revert `scripts/smoke_test_setup.py`, `tests/test_setup_smoke.py`, `docs/zed-acp.md`, living docs, `CHANGELOG.md`, and remove backlog cards `539`–`542`; restore `~/.grok/scripts/zac_guard_grok.py` from `~/.grok/scripts/zac_guard_grok.py.bak-task538` if backed up.

---

## Execution Log & Reasoning

Brainstorm: not required — this task resolves narrow, verified ACP parity findings, adds a single smoke guard, refreshes idle daemons, and seeds pre-decided backlog cards.

### Baseline Systemd State (pre-restart)

- `brain-viewer.service`: `ActiveState=active`, `MainPID=1268`, `NRestarts=0`, `ActiveEnterTimestamp=Mon 2026-12-28 15:45:01 CET`
- `acp-opencode.service`: `ActiveState=active`, `MainPID=2387595`, `NRestarts=1`, `ActiveEnterTimestamp=Tue 2026-12-29 10:14:22 CET`
- `acp-agy.service`: `ActiveState=active`, `MainPID=2387451`, `NRestarts=1`, `ActiveEnterTimestamp=Tue 2026-12-29 10:14:18 CET`
- `acp-cursor.service`: `ActiveState=active`, `MainPID=2387107`, `NRestarts=1`, `ActiveEnterTimestamp=Tue 2026-12-29 10:14:10 CET`
- `acp-grok.service`: `ActiveState=active`, `MainPID=2387633`, `NRestarts=1`, `ActiveEnterTimestamp=Tue 2026-12-29 10:14:23 CET`

### Changes & Decisions

- Added 8-case RED-first test `test_check_host_clis_validates_live_grok_hooks_and_stale_scripts_copy` in `tests/test_setup_smoke.py` and implemented `_check_grok_hooks_install` / `install.grok_hooks` in `scripts/smoke_test_setup.py`.
- Fixed `docs/zed-acp.md` spacing typo (line 125) and updated versions (OpenCode `v2.6.7`, Antigravity `1.6.5`).
- Updated sibling living docs (`scripts/README.md`, `scripts/DECISIONS.md` ADR-033, `docs/DECISIONS.md` ADR-038, `tests/README.md`, `tests/DECISIONS.md` ADR-028) and `CHANGELOG.md` (`### Fixed`).
- Seeded sprint backlog cards `539`–`542`, scheduled via `schedule_tasks`, and linted all four.
- Assumption A1: `mcp-planner-server/server.py` `schedule_tasks` splits `assignments` on `,` naively (`line 833`), preventing bracketed multi-dependency strings like `[538,539,540]` in one call. Used transitive single dependencies (`539 -> [538]`, `540 -> [539]`, `541 -> [540]`, `542 -> [541]`) via `schedule_tasks` to obey the rule against hand-editing `**Depends on:**`.
- Synced `~/.grok/scripts/zac_guard_grok.py` (with `0600` backup `zac_guard_grok.py.bak-task538`) and `~/.grok/scripts/zac_guard.py`, verified byte equality via `cmp -s`, confirmed all 4 `acp-*` daemons idle, restarted only those 4 daemons, and verified fresh PIDs, `NRestarts=0`, `child_alive=true`, `dropped_events=0`, and unchanged `brain-viewer.service` (`MainPID=1268`).

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index f54c889..34a2d37 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -19,6 +19,7 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- Added `install.grok_hooks` (`_check_grok_hooks_install`) to `scripts/smoke_test_setup.py` validating `~/.grok/hooks/zac_guard.json`, executable `~/.grok/hooks/zac_guard_grok.py`, and any legacy `~/.grok/scripts/zac_guard_grok.py` copy for `run_terminal_command`/`run_terminal_cmd`, pinned by an 8-case RED-first regression test in `tests/test_setup_smoke.py`; fixed the `docs/zed-acp.md` spacing typo and aligned OpenCode (`v2.6.7`) and Antigravity (`1.6.5`) versions; synced legacy `~/.grok/scripts/zac_guard_grok.py` with a `0600` backup; refreshed the 4 idle `acp-*` daemons while keeping `brain-viewer.service` untouched; and seeded sprint backlog cards `539`–`542` via Planner MCP (Task 538).
 - Excluded Grok from Brain ACP fail-closed on `grok 2.0.31 [unified]` after a live identity probe showed no-`--agent` `agent stdio` boots `cognitive-executor`; removed `grok` from `DEFAULT_HARNESSES`, made `_grok_brain_args` refuse launch, popped `GROK_AGENT` in `_grok_brain_env`, replaced the drifted deny list with 23 zero-warning IDs, added `tool = "mcp"` deny/ask rules for `browser__browser_run_code_unsafe` and `memory__delete_memory`, aligned stale Grok docs, and synced the live deny list plus config rules with a `0600` backup and zero daemon restarts (Task 537).
 - Fixed `grok` / `grok-hands` launch blocker on `grok 2.0.31 [unified]` by removing `--agent` injection from `scripts/shell-aliases.sh` (relying on `~/.grok/config.toml` `[agent] name = "cognitive-executor"`), deduplicating `--always-approve`, and passing `agent`, `agent-host`, and `leader` subcommands through untouched; closed the P1 ZAC hook bypass by adding `run_terminal_command` and `run_terminal_cmd` to `harnesses/cognitive-lead-grok/scripts/zac_guard_grok.py` and `harnesses/cognitive-lead-grok/hooks/zac_guard.json`; added `repo.shell_aliases_grok_no_agent` and `install.grok_config` to `scripts/smoke_test_setup.py`; aligned `harnesses/cognitive-lead-grok/plugin.json` (`27+1 skills`), `HARNESS_REGISTRY["grok"]`, `docs/grok.md`, and `LLM.txt` §7.15/§10; synced `~/.config/opencode/scripts/shell-aliases.sh`, `~/.grok/hooks/zac_guard.{json,_grok.py}`, and live `~/.grok/config.toml` `[mcp_servers.web].tool_timeout_sec = 960` (backup `config.toml.bak-task536`, zero daemon restarts); and added RED-first regression tests in `tests/test_grok_gemini_adapters.py` and `tests/test_setup_smoke.py` (Task 536).
 - Hardened interactive `agy()` / `agy-hands` in `scripts/shell-aliases.sh` to omit `--dangerously-skip-permissions` by default (keeping `~/.gemini/antigravity-cli/settings.json` ZAC deny/ask rules active unless `AGY_SKIP_PERMISSIONS=1` is explicitly set) and pass `login`, `logout`, and `usage` through untouched; added `repo.shell_aliases_agy_zac` to `scripts/smoke_test_setup.py`; updated `docs/antigravity.md` to `agy 1.6.5` with the 2026-12-29 single-turn probe and `~/.gemini/GEMINI.md` coexistence note; synced `LLM.txt` §7.11/§7.15/§10 with `harnesses/cognitive-lead-agy/settings.json.template`; updated `harnesses/cognitive-lead-agy/README.md` to list all 3 agents and 27 skills; added regression tests across `tests/test_antigravity_zac_guard.py`, `tests/test_setup_smoke.py`, `tests/test_grok_gemini_adapters.py`, and `tests/test_brain_harness_agents.py`; synced `~/.config/opencode/scripts/shell-aliases.sh`; and removed retired `brain-viewer` / `cognitive-lead_brain-viewer` directories from `~/.gemini/antigravity-cli/mcp/` (Task 534).
diff --git a/docs/DECISIONS.md b/docs/DECISIONS.md
index cc6a815..27f4575 100644
--- a/docs/DECISIONS.md
+++ b/docs/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: docs

+## [2026-12-29] ADR-038: Align `docs/zed-acp.md` live versions and 4-harness ACP refresh
+
+- **Context:** `docs/zed-acp.md` had a missing-space typo on line 125 and listed older installed versions for OpenCode (`v2.4.5`) and Antigravity (`1.6.1`).
+- **Decision:** Fix the spacing typo and update OpenCode to `v2.6.7` and Antigravity to `1.6.5` in `docs/zed-acp.md` alongside the guarded refresh of the 4 idle `acp-*` daemons.
+- **Consequences:** Operator ACP docs match the installed CLI versions without altering the active `brain-viewer.service` host.
+- **Rollback:** Revert the three line updates in `docs/zed-acp.md`.
+
 ## [2026-12-29] ADR-037: Document Grok `2.0.31` Brain ACP exclusion and MCP permission parity

 - **Context:** Stale docs still claimed `grok` injects `--agent`, cited `1.0.116` / `2.0.15`, and described Brain viewer Grok ACP as launchable. The live identity probe showed no-`--agent` ACP boots Hands identity.
diff --git a/docs/zed-acp.md b/docs/zed-acp.md
index b4abc25..f03b269 100644
--- a/docs/zed-acp.md
+++ b/docs/zed-acp.md
@@ -122,7 +122,7 @@ Expected output shows `RUNNING` for `opencode`, `agy`, `grok`, `cursor`, and `ge
    - While you are offline, the `acp-*.service` daemon keeps the CLI child running until the task finishes and stages its diff into `tasks/qa/`.
    - When you reopen Zed and reconnect SSH: if the Agent Panel shows the upstream `#60213` disconnected banner (`Server exited` or `send failed`), run **`workspace: reload`** (`Cmd+Shift+P` / `Ctrl+Shift+P`) or open a new external agent thread and import/load the previous session from Thread History (`session/load` replays any offline updates).
    - You can also run `acp-status` in Zed's integrated terminal or inspect `tasks/in-progress/` and `tasks/qa/` directly in Zed's file tree.
-5. **Integrated Terminal + `tmux` Complement:** For interactive TUI commands or watching live test logs alongside the Agent Panel, open Zed's integrated terminal (`Ctrl+\``) and run `tmux new -As hands`with`scripts/shell-aliases.sh` (`oc-hands`, `agy-hands`, `grok-hands`, `acp-status`).
+5. **Integrated Terminal + `tmux` Complement:** For interactive TUI commands or watching live test logs alongside the Agent Panel, open Zed's integrated terminal (`Ctrl+\``) and run `tmux new -As hands` with `scripts/shell-aliases.sh` (`oc-hands`, `agy-hands`, `grok-hands`, `acp-status`).

 ## 5. Troubleshooting & Rollback

@@ -141,8 +141,8 @@ Verified 2026-12-21 on this host. "Prompt-only" means the Brain agent receives t
 | Harness     | Version             | Isolation mechanism                                                                                                                                                                                 | Evidence status                                                                                                                                                                                                           |
 | ----------- | ------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
 | Grok Build  | 2.0.31 [unified]    | Interactive `grok-brain` stays supported with `--agent cognitive-brain`, profile `--cwd`, the 23-ID deny list, and `GROK_CURSOR_*_ENABLED=0`. `brain-viewer` excludes `grok` fail-closed alongside `cursor` because `agent stdio` rejects `--agent` and ignores project `[agent]` overrides. | Interactive launcher remains the supported Brain path. Brain ACP must not boot Grok until agent selection works on the background service.                                                                                 |
-| OpenCode    | v2.4.5              | Brain profile with `default_agent: cognitive-brain`.                                                                                                                                                | Live ACP probe replied: "MCP servers connected: none. Client tools available: none." `OPENCODE_CONFIG_DIR` and `OPENCODE_DISABLE_PROJECT_CONFIG` were not found in the fetched V2 docs, so their status stays unverified. |
-| Antigravity | 1.6.1               | Agent frontmatter `tools: []`, `inheritMcp: false`, `inheritCustomizations: false`, `commandExecutionPolicy: "off"`, `excludeDefaultComponents: true`.                                              | Live probe quota-blocked on 2026-12-21; declaration-level enforcement was last verified on 1.5.30 as an upstream gap.                                                                                                     |
+| OpenCode    | v2.6.7              | Brain profile with `default_agent: cognitive-brain`.                                                                                                                                                | Live ACP probe replied: "MCP servers connected: none. Client tools available: none." `OPENCODE_CONFIG_DIR` and `OPENCODE_DISABLE_PROJECT_CONFIG` were not found in the fetched V2 docs, so their status stays unverified. |
+| Antigravity | 1.6.5               | Agent frontmatter `tools: []`, `inheritMcp: false`, `inheritCustomizations: false`, `commandExecutionPolicy: "off"`, `excludeDefaultComponents: true`.                                              | Live probe quota-blocked on 2026-12-21; declaration-level enforcement was last verified on 1.5.30 as an upstream gap.                                                                                                     |
 | Gemini CLI  | 0.73.0              | `-e none`, `GEMINI_CLI_SYSTEM_SETTINGS_PATH=settings.brain.json` with `tools.core: []` and `mcp.allowed: []`.                                                                                       | The local 0.73.0 package proves an empty `mcp.allowed` denies all servers; ACP rejects individual Code Assist logins unless `GOOGLE_CLOUD_PROJECT` or `GOOGLE_CLOUD_PROJECT_ID` is set.                                   |
 | Claude Code | not installed local | `--strict-mcp-config`, `--tools ""`, `--setting-sources ""`, `--system-prompt-file`.                                                                                                                | Verified in the official CLI reference.                                                                                                                                                                                   |
 | Codex       | not installed local | Adapter `@agentclientprotocol/codex-acp`.                                                                                                                                                           | Adapter confirmed; zero-MCP flags unverified.                                                                                                                                                                             |
diff --git a/scripts/DECISIONS.md b/scripts/DECISIONS.md
index 1bcb2fa..f98c727 100644
--- a/scripts/DECISIONS.md
+++ b/scripts/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: scripts

+## [2026-12-29] ADR-033: Add `install.grok_hooks` stale legacy `~/.grok/scripts/` drift detection
+
+- **Context:** `scripts/smoke_test_setup.py` validated `~/.grok/config.toml` via `install.grok_config` but did not verify installed `~/.grok/hooks/zac_guard.{json,_grok.py}` or detect stale legacy `~/.grok/scripts/zac_guard_grok.py` copies missing `run_terminal_command`/`run_terminal_cmd`.
+- **Decision:** Add `_check_grok_hooks_install(grok_dir)` returning `install.grok_hooks` and invoke it in `check_host_clis_and_installs()` whenever `~/.grok/hooks` or `~/.grok/config.toml` is present.
+- **Consequences:** Missing matcher tokens, malformed JSON, non-executable or stale `hooks/zac_guard_grok.py`, and stale or non-executable legacy `scripts/zac_guard_grok.py` copies fail setup smoke closed.
+- **Rollback:** Remove `_check_grok_hooks_install` and its call site in `check_host_clis_and_installs()`.
+
 ## [2026-12-29] ADR-032: Require Grok `tool = "mcp"` safety rules in smoke checks

 - **Context:** `grok 2.0.31` skips bare MCP tool names in `permission.rules`. Cross-harness parity needs `tool = "mcp"` deny on `browser__browser_run_code_unsafe` and ask on `memory__delete_memory`.
diff --git a/scripts/README.md b/scripts/README.md
index c59f69d..8b1abb5 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -7,7 +7,7 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 ## Files

 - `check_docs_sync.py` — Docs-sync gate: repo vs global `opencode.json` permission deny-set parity plus orphan-script scan (scans `.md`, `.json`, `.py`, `.toml`, `.txt`, `.js`, `.sh`, `.service`).
-- `smoke_test_setup.py` — Unified offline + live setup smoke test suite (`--offline`, `--with-pytest`, `--json`) covering repo mode config, all 8 harness bundles, `repo.shell_aliases_agy_zac` (verifying interactive `agy()` omits default `--dangerously-skip-permissions` unless `AGY_SKIP_PERMISSIONS=1` and passes `login`/`logout`/`usage` through), `repo.shell_aliases_grok_no_agent` (verifying `grok()` omits `--agent` injection and passes `agent-host`/`leader` through), `install.grok_config` (verifying live `~/.grok/config.toml` `agent.name`, Cursor hook disables, `web.tool_timeout_sec >= 960`, absent `brain-viewer`, and `tool = "mcp"` deny/ask rules for `browser__browser_run_code_unsafe` and `memory__delete_memory`), systemd/launchd/Windows units, live systemd crash-loop detection, loopback ports, relay token hygiene, active CLIs, Cursor CLI identity (rejects a Grok-shadowed `cursor-agent` on realpath before `--version`, case-insensitively, and requires the identity guard to be invoked in the `cursor)` arm), and ACP dry-run wrappers.
+- `smoke_test_setup.py` — Unified offline + live setup smoke test suite (`--offline`, `--with-pytest`, `--json`) covering repo mode config, all 8 harness bundles, `repo.shell_aliases_agy_zac` (verifying interactive `agy()` omits default `--dangerously-skip-permissions` unless `AGY_SKIP_PERMISSIONS=1` and passes `login`/`logout`/`usage` through), `repo.shell_aliases_grok_no_agent` (verifying `grok()` omits `--agent` injection and passes `agent-host`/`leader` through), `install.grok_config` (verifying live `~/.grok/config.toml` `agent.name`, Cursor hook disables, `web.tool_timeout_sec >= 960`, absent `brain-viewer`, and `tool = "mcp"` deny/ask rules for `browser__browser_run_code_unsafe` and `memory__delete_memory`), `install.grok_hooks` (verifying `~/.grok/hooks/zac_guard.json` matcher, executable `~/.grok/hooks/zac_guard_grok.py`, and any legacy `~/.grok/scripts/zac_guard_grok.py` copy for `run_terminal_command`/`run_terminal_cmd`), systemd/launchd/Windows units, live systemd crash-loop detection, loopback ports, relay token hygiene, active CLIs, Cursor CLI identity (rejects a Grok-shadowed `cursor-agent` on realpath before `--version`, case-insensitively, and requires the identity guard to be invoked in the `cursor)` arm), and ACP dry-run wrappers.
 - `build_antigravity_plugin.py` — Unified 8-harness plugin builder (`HARNESS_REGISTRY`) generating all active Hands plugin/extension adapters from OpenCode sources: Antigravity (`harnesses/cognitive-lead-agy/`, splitting >23 KB `SKILL.md` bodies into `references/continued-*.md`), OpenCode baseline (`harnesses/cognitive-lead-opencode/`), Cursor (`harnesses/cognitive-lead-cursor/`, emitting both `cognitive-executor` and `cognitive-discovery` agents), Grok Build TUI (`harnesses/cognitive-lead-grok/`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`), plus syncing `zac_guard.py` into scaffolded future harnesses (`cognitive-lead-claude`, `cognitive-lead-codex`, `cognitive-lead-muse`). Supports `--target all|antigravity|opencode|cursor|grok|gemini|claude|codex|muse` and `--check` (with manifest uniqueness validation). It also emits the zero-tool `cognitive-brain` profiles from `system-prompt.md` plus the OpenUI skill (OpenCode `brain-profile/`, Gemini `prompts/brain.md` and `settings.brain.json`, Claude `prompts/brain.md` and `launch-brain.sh`). Harness prompt copies are written as `prompts/system-prompt.md`.
 - `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`). Interactive `agy`/`agy acp` injects `--agent cognitive-executor`; interactive `agy` omits `--dangerously-skip-permissions` by default so `~/.gemini/antigravity-cli/settings.json` ZAC deny/ask rules stay enforced (set `AGY_SKIP_PERMISSIONS=1` only for explicit opt-in) and passes `login`, `logout`, and `usage` through untouched. Interactive `grok`/`grok-hands` omits `--agent` injection (Grok `2.0.31 [unified]` rejects `--agent` on its background service and reads `[agent] name = "cognitive-executor"` from `~/.grok/config.toml`), deduplicates `--always-approve`, and passes `grok agent`, `agent-host`, `leader`, `mcp`, `login`, `logout`, `update`, and `inspect` through untouched. `oc-hands` wraps plain `opencode` via `_cl_run` so `CL_DRY_RUN=1` works uniformly (`default_agent` is `cognitive-executor`; OpenCode rejects `--agent`). Other subcommands (`plugin`, `mcp`, `extensions`, `update`) pass through. `*-brain` launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) select the zero-tool Brain agent with no auto-approve flags. `grok-brain` also sets `--cwd` to `harnesses/cognitive-lead-grok/brain-profile` and `--disallowed-tools` from that profile, because `tools: []` does not drop the Grok catalog. `brain-viewer` excludes Grok fail-closed on `2.0.31` because ACP cannot select `cognitive-brain`.
 - `web-shell.sh` — Localhost-only web shell: launches `scripts/web-shell-proxy.py` fronting internal `ttyd` when `WEB_SHELL_SIDEBAR=1` (or execs `ttyd` directly when `WEB_SHELL_SIDEBAR=0`). Basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, origin check `-O`, URL-arg `-a` client-tag/fallback routing, client cap `-m`, cached `ttyd -I` index injecting PWA metadata plus Google Fonts v2 CDN head (both sidebar modes), the OSC 52 bridge, the RTL font-sync and reading drawer (`web-shell-rtl.js`), the sessions sidebar, the mobile layer, the file-link layer, the notification layer, and the two-tier auto-reconnect engine (`web-shell-reconnect.js`); UTF-8 `LANG` is enforced before the first tmux call with `tmux -u` and `set-environment -g LANG`; `--tmux-attach` creates the target session race-free (exact-match `has-session -t "=${SESSION}"`), wires `allow-passthrough`/`set-clipboard`/`mouse`/`extended-keys` CSI u/`history-limit 50000`/idempotent `terminal-features` including `xterm*:hyperlinks`, unsets stale bare global `refresh-client -S` hooks, records optional `@clws_tty_<client_tag>`, opens the opt-in `pipe-pane` sink atomically through `if-shell -F`, then attaches with `exec tmux new-session -A -s "$SESSION"`; `--log-sink` rotates `0600` logs under a `0700` directory and prunes strictly session-scoped `^{session}-\d{8}T\d{6}Z-\d+\.log$` files. `rightClickSelectsWord=false` preserves TUI paste, default renderer is `dom`, the terminal font stack is JetBrains Mono plus Vazirmatn after `web-shell-rtl.js` restores the ttyd-truncated `fontFamily`, and Zmodem/trzsz/Sixel stay binary-gated. See `docs/web-shell.md` and ADR-026.
diff --git a/scripts/smoke_test_setup.py b/scripts/smoke_test_setup.py
index 43a04c1..bd84ccf 100755
--- a/scripts/smoke_test_setup.py
+++ b/scripts/smoke_test_setup.py
@@ -754,9 +754,72 @@ def check_host_clis_and_installs(
             )
         except Exception as exc:
             results.append(CheckResult("install.grok_config", False, str(exc)))
+    grok_dir = home_dir / ".grok"
+    if (grok_dir / "hooks").is_dir() or grok_cfg_path.is_file():
+        results.append(_check_grok_hooks_install(grok_dir))
     return results


+def _check_grok_hooks_install(grok_dir: Path) -> CheckResult:
+    """Verify installed Grok ZAC hooks cover run_terminal_command/run_terminal_cmd without legacy drift.
+
+    Checks `~/.grok/hooks/zac_guard.json` matcher, executable `~/.grok/hooks/zac_guard_grok.py`,
+    and any legacy `~/.grok/scripts/zac_guard_grok.py` copy so stale 4-tool shadows fail closed.
+    """
+    required_tools = ("run_terminal_command", "run_terminal_cmd")
+    hooks_json_path = grok_dir / "hooks" / "zac_guard.json"
+    hooks_py_path = grok_dir / "hooks" / "zac_guard_grok.py"
+    legacy_py_path = grok_dir / "scripts" / "zac_guard_grok.py"
+
+    json_ok = False
+    if hooks_json_path.is_file():
+        try:
+            parsed = json.loads(hooks_json_path.read_text(encoding="utf-8"))
+            pre_hooks = (
+                parsed.get("hooks", {}).get("PreToolUse")
+                if isinstance(parsed, dict) and isinstance(parsed.get("hooks"), dict)
+                else None
+            )
+            if isinstance(pre_hooks, list):
+                for entry in pre_hooks:
+                    matcher = entry.get("matcher") if isinstance(entry, dict) else None
+                    if isinstance(matcher, str):
+                        tokens = set(matcher.split("|"))
+                        if all(tok in tokens for tok in required_tools):
+                            json_ok = True
+                            break
+        except Exception:
+            json_ok = False
+
+    hook_py_ok = False
+    hook_exec = False
+    if hooks_py_path.is_file():
+        hook_exec = os.access(hooks_py_path, os.X_OK)
+        try:
+            hook_text = hooks_py_path.read_text(encoding="utf-8")
+            hook_py_ok = all(tok in hook_text for tok in required_tools)
+        except OSError:
+            hook_py_ok = False
+
+    legacy_scripts_ok = True
+    if legacy_py_path.exists():
+        legacy_scripts_ok = False
+        if legacy_py_path.is_file() and os.access(legacy_py_path, os.X_OK):
+            try:
+                legacy_text = legacy_py_path.read_text(encoding="utf-8")
+                legacy_scripts_ok = all(tok in legacy_text for tok in required_tools)
+            except OSError:
+                legacy_scripts_ok = False
+
+    ok = json_ok and hook_py_ok and hook_exec and legacy_scripts_ok
+    return CheckResult(
+        "install.grok_hooks",
+        ok,
+        f"json_ok={json_ok}, hook_py_ok={hook_py_ok}, "
+        f"hook_exec={hook_exec}, legacy_scripts_ok={legacy_scripts_ok}",
+    )
+
+
 def check_brain_viewer_unit_path(
     repo_root: Path = REPO_ROOT,
     *,
diff --git a/tests/DECISIONS.md b/tests/DECISIONS.md
index 1446941..61a9a8a 100644
--- a/tests/DECISIONS.md
+++ b/tests/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: tests

+## [2026-12-29] ADR-028: Pin `install.grok_hooks` live hook and legacy `scripts/` drift checks
+
+- **Context:** Nothing tested `scripts/smoke_test_setup.py` for malformed or incomplete `~/.grok/hooks/zac_guard.json`, non-executable or stale `~/.grok/hooks/zac_guard_grok.py`, or stale legacy `~/.grok/scripts/zac_guard_grok.py` copies.
+- **Decision:** Add `test_check_host_clis_validates_live_grok_hooks_and_stale_scripts_copy` in `tests/test_setup_smoke.py` covering all 8 deterministic cases across `hooks/` and optional legacy `scripts/`.
+- **Consequences:** Any regression that weakens `install.grok_hooks` or skips legacy `scripts/` shadow detection fails the test suite.
+- **Rollback:** Remove `test_check_host_clis_validates_live_grok_hooks_and_stale_scripts_copy` from `tests/test_setup_smoke.py`.
+
 ## [2026-12-29] ADR-027: Pin Grok Brain ACP exclusion, 23-ID deny list, docs contract, and MCP smoke policy

 - **Context:** Brain viewer tests still expected `grok` in `DEFAULT_HARNESSES`, the deny list still named unmatched tool IDs, and smoke checks did not require `tool = "mcp"` safety rules.
diff --git a/tests/README.md b/tests/README.md
index 88e0cdf..12696e9 100644
--- a/tests/README.md
+++ b/tests/README.md
@@ -28,6 +28,7 @@ Offline-only verification suite for the HQ platform: Brain Bridge relay and fail
 - `test_setup_smoke.py` (Task 535 additions) — `test_shell_aliases_oc_hands_supports_dry_run_and_passes_args_under_set_u`, `test_opencode_plugin_manifest_and_config_parity`, and `test_llm_txt_opencode_permissions_and_brain_timeout_parity` pin the OpenCode launcher dry-run/argument parity, plugin manifest/config/template parity, and LLM.txt OpenCode permission/timeout parity.
 - `test_grok_gemini_adapters.py` & `test_setup_smoke.py` (Task 536 additions) — `test_shell_aliases_grok_omits_agent_dedups_always_approve_and_passes_daemon_subcmds`, `test_grok_zac_guard_blocks_run_terminal_command_and_run_terminal_cmd`, `test_grok_plugin_manifest_and_registry_match_live_contract`, `test_check_repo_configs_validates_grok_shell_alias_no_agent_and_passthrough`, and `test_check_host_clis_validates_live_grok_config_invariants` pin the Grok `2.0.31` no-`--agent` launcher, ZAC shell-tool deny coverage, manifest/registry counts, and live config smoke invariants.
 - `test_brain_harness_agents.py` & `test_setup_smoke.py` — `test_grok_brain_profile_disables_all_template_mcp_servers`, `test_grok_docs_web_shell_and_zed_acp_match_live_contract`, and `test_check_harness_invariants_requires_grok_mcp_policy` pin the 23-ID deny list, live Grok docs contract, and `tool = "mcp"` smoke policy.
+- `test_setup_smoke.py` — `test_check_host_clis_validates_live_grok_hooks_and_stale_scripts_copy` pins `install.grok_hooks` validation for `run_terminal_command`/`run_terminal_cmd` across `hooks/` and any legacy `scripts/` copy.

 ## Canonical collecting runner

diff --git a/tests/test_setup_smoke.py b/tests/test_setup_smoke.py
index 8085bac..ed49467 100644
--- a/tests/test_setup_smoke.py
+++ b/tests/test_setup_smoke.py
@@ -954,3 +954,93 @@ def test_check_harness_invariants_requires_grok_mcp_policy(tmp_path):
     fake_results = {r.name: r for r in mod.check_harnesses(fake_repo)}
     assert not fake_results["harness.grok.invariants"].ok
     assert fake_results["harness.grok.invariants"].detail == "cursor_hook_entries/agent/timeout/mcp_policy"
+
+
+def test_check_host_clis_validates_live_grok_hooks_and_stale_scripts_copy(tmp_path):
+    """install.grok_hooks must verify run_terminal_command/run_terminal_cmd in hooks/ and any legacy scripts/ copy."""
+    mod = _load_smoke_module()
+    home = tmp_path / "home"
+    grok_dir = home / ".grok"
+    hooks_dir = grok_dir / "hooks"
+    hooks_dir.mkdir(parents=True)
+    fake_run = lambda argv, **_kwargs: subprocess.CompletedProcess(argv, 0, stdout="ok", stderr="")
+
+    valid_json = json.dumps(
+        {
+            "hooks": {
+                "PreToolUse": [
+                    {
+                        "matcher": "Bash|bash|shell|run_command|run_shell_command|run_terminal_command|run_terminal_cmd",
+                        "hooks": [{"type": "command", "command": "python3 ~/.grok/hooks/zac_guard_grok.py"}],
+                    }
+                ]
+            }
+        }
+    )
+    valid_py = (
+        '#!/usr/bin/env python3\n'
+        '_SHELL_TOOLS = {"bash", "shell", "run_command", "run_shell_command", '
+        '"run_terminal_command", "run_terminal_cmd"}\n'
+    )
+    stale_py = '#!/usr/bin/env python3\n_SHELL_TOOLS = {"bash", "shell", "run_command", "run_shell_command"}\n'
+
+    def _run():
+        return {
+            r.name: r
+            for r in mod.check_host_clis_and_installs(
+                REPO, home=home, which_fn=lambda _: None, run_cmd=fake_run
+            )
+        }["install.grok_hooks"]
+
+    # 1. Valid hooks/ with no legacy scripts/ dir passes.
+    (hooks_dir / "zac_guard.json").write_text(valid_json, encoding="utf-8")
+    hook_py = hooks_dir / "zac_guard_grok.py"
+    hook_py.write_text(valid_py, encoding="utf-8")
+    hook_py.chmod(0o755)
+    res_ok = _run()
+    assert res_ok.ok, res_ok.detail
+
+    # 2. Missing run_terminal_cmd in zac_guard.json fails with json_ok=False.
+    (hooks_dir / "zac_guard.json").write_text(
+        valid_json.replace("|run_terminal_cmd", ""), encoding="utf-8"
+    )
+    res_bad_json = _run()
+    assert not res_bad_json.ok and "json_ok=False" in res_bad_json.detail
+
+    # 3. Malformed JSON in zac_guard.json fails with json_ok=False.
+    (hooks_dir / "zac_guard.json").write_text("{broken json", encoding="utf-8")
+    res_malformed = _run()
+    assert not res_malformed.ok and "json_ok=False" in res_malformed.detail
+    (hooks_dir / "zac_guard.json").write_text(valid_json, encoding="utf-8")
+
+    # 4. Non-executable hooks/zac_guard_grok.py fails with hook_exec=False.
+    hook_py.chmod(0o644)
+    res_noexec = _run()
+    assert not res_noexec.ok and "hook_exec=False" in res_noexec.detail
+    hook_py.chmod(0o755)
+
+    # 5. Stale hooks/zac_guard_grok.py fails with hook_py_ok=False.
+    hook_py.write_text(stale_py, encoding="utf-8")
+    res_stale_hook = _run()
+    assert not res_stale_hook.ok and "hook_py_ok=False" in res_stale_hook.detail
+    hook_py.write_text(valid_py, encoding="utf-8")
+
+    # 6. Stale legacy ~/.grok/scripts/zac_guard_grok.py fails with legacy_scripts_ok=False.
+    scripts_dir = grok_dir / "scripts"
+    scripts_dir.mkdir(parents=True)
+    legacy_py = scripts_dir / "zac_guard_grok.py"
+    legacy_py.write_text(stale_py, encoding="utf-8")
+    legacy_py.chmod(0o755)
+    res_stale_legacy = _run()
+    assert not res_stale_legacy.ok and "legacy_scripts_ok=False" in res_stale_legacy.detail
+
+    # 7. Non-executable legacy ~/.grok/scripts/zac_guard_grok.py fails with legacy_scripts_ok=False.
+    legacy_py.write_text(valid_py, encoding="utf-8")
+    legacy_py.chmod(0o644)
+    res_noexec_legacy = _run()
+    assert not res_noexec_legacy.ok and "legacy_scripts_ok=False" in res_noexec_legacy.detail
+
+    # 8. Synced executable legacy ~/.grok/scripts/zac_guard_grok.py passes.
+    legacy_py.chmod(0o755)
+    res_synced = _run()
+    assert res_synced.ok, res_synced.detail
```
<!-- END_GIT_DIFF -->

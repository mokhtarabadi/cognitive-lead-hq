# Task 538: 4-Harness ACP Parity Remediation, Grok Hook Smoke Guard, Idle Daemon Refresh, and Sprint Backlog Seeding

**File:** `tasks/completed/538-acp-four-harness-parity-and-sprint-backlog.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-29T12:08:51Z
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
- **Full-suite closure gate:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q` — `1068 passed, 176 warnings in 203.12s (0:03:23)`, exit code `0`.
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
- **Closure verdicts & approval:** QA Engineer verdict: `QA_PASSED` (Round 1). Code Reviewer verdict: `APPROVED` / `PO_REVIEW_PENDING` (0 blockers, 0 should-fix, 0 nits). Manager PO closure approval: `Approved for closure` at `2026-12-29T12:01:46Z`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `6f88f59e3d20aaf5cd1cc44bc41bc3bedf5f1b30`
<!-- END_GIT_DIFF -->

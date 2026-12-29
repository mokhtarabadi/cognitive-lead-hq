# Task 536: Fix Grok Hands Launch Blocker and ZAC Guard Coverage

**File:** `tasks/completed/536-fix-grok-hands-launch-and-zac-guard.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-29T10:49:20Z
**Submitted:** 2026-12-29T10:28:03Z
**Started:** 2026-12-29T10:24:30Z
**Estimate:** 2h
**Deadline:** 2026-12-29

## Source Context

### Variant C: Manager (`**Source:** manager`)

## Goal

Restore `grok` / `grok-hands` launchability on `grok 2.0.31 [unified]` by removing `--agent` injection from `scripts/shell-aliases.sh`, close the `run_terminal_command`/`run_terminal_cmd` ZAC hook bypass in `zac_guard_grok.py` and `zac_guard.json`, sync live `~/.grok/config.toml` `mcp_servers.web.tool_timeout_sec` to `960`, add smoke regressions, and align Grok manifest/registry/docs.

## Manager's Notes

- Grounded in `context-reports/grok-hands-launch-and-audit.md` (read-only triage on `grok 2.0.31 (6601fc1d2a9d, public 1.0.122) [unified]`).
- In scope for this task: `F1` (`shell-aliases.sh` `--agent` injection + `agent-host`/`leader` passthrough), `F3` (`zac_guard_grok.py` + `zac_guard.json` missing `run_terminal_command`/`run_terminal_cmd`), `F5` (live `~/.grok/config.toml` `mcp_servers.web.tool_timeout_sec` `60 -> 960` + `install.grok_config` smoke guard), `F8` (stale `--agent` strings in `HARNESS_REGISTRY["grok"]`, `docs/grok.md`, `LLM.txt`), and `F9` (`plugin.json` `25+1 skills -> 27+1 skills`).
- Explicitly deferred to Task 537: `F2` (`grok-brain()` + `brain-viewer/acp_bridge.py`), `F4` (`[compat.cursor]` isolation beyond hooks), `F6` (`agent-host` background service startup timeout), and `F7` (`disallowed-tools.txt` drift on Grok 2.0.31).
- Manager approved T2 host sync of `~/.config/opencode/scripts/shell-aliases.sh`, `~/.grok/hooks/zac_guard.json`, `~/.grok/hooks/zac_guard_grok.py`, and surgical `[mcp_servers.web] tool_timeout_sec = 960` update in `~/.grok/config.toml` (with `0600` backup `~/.grok/config.toml.bak-task536`).
- Zero daemon restarts (`acp-grok`, `acp-agy`, `acp-cursor`, `acp-opencode` PIDs must stay unchanged). Never print secrets from `~/.grok/config.toml` or `.env`.

## Brainstorming Reference

- **Selected Option:** `O1` — Minimal Grok Hands Launch & ZAC Guard Fix (split `grok-brain` / `brain-viewer` / `[compat.cursor]` / `agent-host` startup / `disallowed-tools.txt` into Task 537).
- **Tradeoffs:**
  - `T1`: Unblocks interactive `grok`/`grok-hands` and closes the P1 ZAC shell-tool bypass immediately without destabilizing `brain-viewer` or other harnesses.
  - `T2`: Keeps diff scoped, reviewable, and zero-restart while running two read-only diagnostic probes to ground Task 537.
  - `T3`: Leaves `grok-brain` / `brain-viewer` (`F2`), Cursor compat rules (`F4`), `agent-host` startup (`F6`), and `disallowed-tools.txt` (`F7`) explicitly tracked for follow-up instead of hiding partial fixes.
- **Why `O2`/`O3` lost:** `O2` bundled `brain-viewer` and `compat.cursor` changes with Hands launch/ZAC hardening (wider blast radius and mixed risk); `O3` deferred the P1 ZAC bypass or attempted daemon restarts out of scope.

## Local TODOs

- [x] Step 1: Create, schedule, and claim Task 536; run pre-edit test scans and read living docs
- [x] Step 2: Add/update RED regression tests in `tests/test_grok_gemini_adapters.py` and `tests/test_setup_smoke.py`
- [x] Step 3: Run RED pytest pass and confirm failures before editing production files
- [x] Step 4: Update `grok()` in `scripts/shell-aliases.sh` to drop `--agent` injection and pass `agent-host`/`leader` through
- [x] Step 5: Close `run_terminal_command`/`run_terminal_cmd` ZAC bypass and add `repo.shell_aliases_grok_no_agent` + `install.grok_config` smoke checks
- [x] Step 6: Align `plugin.json`, `build_antigravity_plugin.py`, `docs/grok.md`, and `LLM.txt`
- [x] Step 7: Execute approved T2 host sync (zero daemon restarts) and run read-only Task 537 diagnostic probes
- [x] Step 8: Update living folder docs + `CHANGELOG.md`, run verification gates, check boxes, lint, and transition to QA
- [x] QA Hotfix #1 Step 1–2: Add full 7-tool matcher check, `repo.shell_aliases_grok_no_agent` negative cases, and `install.grok_config` boundary/type/finite checks; confirm RED on `timeout_inf_non_finite`; add `math.isfinite` and non-`bool` guards in `scripts/smoke_test_setup.py`
- [x] QA Hotfix #1 Step 3: Re-run `py_compile`, `rtk test` pytest suite, `smoke_test_setup.py --json`, `check_docs_sync.py`, `build_antigravity_plugin.py --check`, and daemon PID check; lint and refresh staged diff

## Acceptance Criteria

- [x] `scripts/shell-aliases.sh` `grok()` and `grok-hands` omit `--agent` injection, avoid duplicating `--always-approve`, and pass `agent`, `agent-host`, and `leader` subcommands through untouched
- [x] `harnesses/cognitive-lead-grok/scripts/zac_guard_grok.py` and `harnesses/cognitive-lead-grok/hooks/zac_guard.json` deny `git add`, `git commit`, `git checkout`, `git push`, and `git -C /tmp push` (exit code 2) for `run_terminal_command` and `run_terminal_cmd`, while allowing `git status` and `git mv` (exit code 0)
- [x] `scripts/smoke_test_setup.py` enforces `repo.shell_aliases_grok_no_agent` and `install.grok_config`, and `smoke_test_setup.py --json` reports all checks passing (`ok: true`)
- [x] `harnesses/cognitive-lead-grok/plugin.json` reports `27+1 skills`, and `HARNESS_REGISTRY["grok"]`, `docs/grok.md`, and `LLM.txt` match the no-`--agent` Grok 2.0.31 contract
- [x] Live host copies (`~/.config/opencode/scripts/shell-aliases.sh`, `~/.grok/hooks/zac_guard.json`, `~/.grok/hooks/zac_guard_grok.py`) match repo byte-for-byte, and `~/.grok/config.toml` has `[mcp_servers.web].tool_timeout_sec = 960` (with `0600` backup `~/.grok/config.toml.bak-task536` and all auth/models preserved)
- [x] Zero systemd daemons restarted (`acp-grok`, `acp-agy`, `acp-cursor`, `acp-opencode` PIDs unchanged)
- [x] Living folder docs (`scripts/README.md`, `scripts/DECISIONS.md`, `docs/DECISIONS.md`, `tests/README.md`, `tests/DECISIONS.md`) and `CHANGELOG.md` updated

## Verification Evidence

- **Test command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_setup_smoke.py tests/test_zed_acp.py tests/test_grok_gemini_adapters.py tests/test_brain_harness_agents.py -q`
- **Expected result:** All tests pass with exit code 0 after GREEN fixes (following confirmed RED failures); `build_antigravity_plugin.py --check`, `check_docs_sync.py`, and `smoke_test_setup.py --json` all exit 0; live `zac_guard_grok.py` denies `run_terminal_command` and `run_terminal_cmd` with exit code 2.
- **Actual result:**
  - **RED pass:** `6 failed, 69 passed in 14.38s` (`EXIT=1`) — failed on all 6 new/updated Grok contract tests before production edits.
  - **First GREEN pass:** `1 failed, 74 passed in 16.46s` (`EXIT=1`) — only `test_shell_aliases_grok_omits_agent_dedups_always_approve_and_passes_daemon_subcmds` failed because bash parses aliases before executing `source` on the same line and does not expand aliases after a leading `VAR=val` assignment; updated test to use newlines and `export CL_DRY_RUN=1`.
  - **Final GREEN pass:** `75 passed in 15.37s` (`PYTEST_EXIT=0`).
  - **Syntax & parity:** `bash -n scripts/shell-aliases.sh` -> OK; `cmp -s` OK for `~/.config/opencode/scripts/shell-aliases.sh`, `~/.grok/hooks/zac_guard.json`, `~/.grok/hooks/zac_guard_grok.py`.
  - **Live ZAC deny probes:** `run_terminal_command` `git push origin main` -> `decision: "deny"`, `rc=2`; `run_terminal_cmd` `git -C /tmp commit -m x` -> `decision: "deny"`, `rc=2`.
  - **Live config sync:** `~/.grok/config.toml.bak-task536` (`-rw-------`, `0600`); `~/.grok/config.toml` updated to `mcp_servers.web.tool_timeout_sec = 960` preserving all 10 top-level keys (`['agent', 'cli', 'compat', 'features', 'marketplace', 'mcp_servers', 'models', 'permission', 'session', 'ui']`), zero secrets printed.
  - **Build & docs gates:** `python3 scripts/build_antigravity_plugin.py --check` -> `plugin (all): in sync (248 generated files, 8 harnesses)` (`EXIT=0`); `python3 scripts/check_docs_sync.py` -> `docs-sync: OK` (`EXIT=0`).
  - **Smoke suite:** `python3 scripts/smoke_test_setup.py --json` -> `overall_ok=True`, `total=95`, `failed=0` (`repo.shell_aliases_grok_no_agent` and `install.grok_config` both `ok=True`).
  - **Daemon PIDs unchanged:** `acp-grok.service` `2387633`, `acp-agy.service` `2387451`, `acp-cursor.service` `2387107`, `acp-opencode.service` `2387595` (identical before and after).
  - **QA Rejection #1 Hotfix RED pass:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_setup_smoke.py -k test_check_host_clis_validates_live_grok_config_invariants -q` -> `1 failed, 24 deselected in 0.26s` (`EXIT=1`), failing specifically on `timeout_inf_non_finite` (`web_timeout=inf`).
  - **QA Rejection #1 Hotfix GREEN pass:** `python3 -m py_compile scripts/smoke_test_setup.py` -> `EXIT=0`; `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_setup_smoke.py tests/test_zed_acp.py tests/test_grok_gemini_adapters.py tests/test_brain_harness_agents.py -q` -> `75 passed in 15.06s` (`PYTEST_EXIT=0`); `smoke_test_setup.py --json` -> `overall_ok=True`, `total=95`, `failed=0` (`SMOKE_EXIT=0`); `check_docs_sync.py` -> `docs-sync: OK` (`EXIT=0`); `build_antigravity_plugin.py --check` -> `plugin (all): in sync (248 generated files, 8 harnesses)` (`EXIT=0`); daemon PIDs still `2387633`, `2387451`, `2387107`, `2387595`.
  - **Full-suite closure gate:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q` -> `1065 passed, 176 warnings in 186.56s (0:03:06)`, exit code `0`. Daemon PIDs confirmed unchanged (`acp-grok`: `2387633`, `acp-agy`: `2387451`, `acp-cursor`: `2387107`, `acp-opencode`: `2387595`).
- **Exit code:** `0`

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Removing `--agent` from `grok()` relies on `~/.grok/config.toml` `[agent] name = "cognitive-executor"`; if a user lacks that key, Grok starts with its default agent. Adding `install.grok_config` in `smoke_test_setup.py` catches drift immediately.
- **Rollback plan:** Restore repo files via checkout/revert and restore `~/.grok/config.toml` from `~/.grok/config.toml.bak-task536` (mode `0600`), then re-sync `~/.config/opencode/scripts/shell-aliases.sh` and `~/.grok/hooks/`.

---

## Execution Log & Reasoning

- **Root cause & scope:** Implemented approved Blueprint `O1` (`D1`-`D5`) to fix the `grok` / `grok-hands` `--agent` launch blocker on `grok 2.0.31 [unified]` and close the `run_terminal_command` / `run_terminal_cmd` ZAC hook bypass without touching `brain-viewer/acp_bridge.py`, `grok-brain()`, `brain-profile/`, `rules/grok-hands.md`, or `[compat.cursor]` (deferred to follow-up).
- **Changes applied:**
  - `scripts/shell-aliases.sh`: Removed `--agent` injection from `grok()`, deduplicated `--always-approve`, and added `agent-host`/`leader` to the passthrough case arm alongside `mcp`/`login`/`logout`/`update`/`inspect`.
  - `harnesses/cognitive-lead-grok/scripts/zac_guard_grok.py` & `hooks/zac_guard.json`: Added `run_terminal_command` and `run_terminal_cmd` to `_SHELL_TOOLS` and the `PreToolUse` matcher.
  - `scripts/smoke_test_setup.py`: Added `repo.shell_aliases_grok_no_agent` in `check_repo_configs()` and `install.grok_config` in `check_host_clis_and_installs()`.
  - `harnesses/cognitive-lead-grok/plugin.json`: Updated `25+1 skills` to `27+1 skills`.
  - `scripts/build_antigravity_plugin.py`: Updated `HARNESS_REGISTRY["grok"]` `cli_entrypoint` and `acp_entrypoint` to omit `--agent`.
  - `docs/grok.md` & `LLM.txt`: Aligned Grok `2.0.31 [unified]` launch, ZAC shell-tool coverage, and `shell-aliases.sh` descriptions.
  - `tests/test_grok_gemini_adapters.py` & `tests/test_setup_smoke.py`: Added/updated RED-first regression coverage (adjusted bash alias parse-time ordering in `test_shell_aliases_grok_omits_agent_dedups_always_approve_and_passes_daemon_subcmds` with newlines and `export CL_DRY_RUN=1`).
  - Living folder docs (`scripts/README.md`, `scripts/DECISIONS.md` ADR-031, `docs/DECISIONS.md` ADR-036, `tests/README.md`, `tests/DECISIONS.md` ADR-026) and `CHANGELOG.md` updated cleanly (after fixing an accidental multi-match on `### Fixed` in `CHANGELOG.md` via revert + uniquely anchored edit).
- **T2 host sync (zero daemon restarts):** Synced `~/.config/opencode/scripts/shell-aliases.sh`, `~/.grok/hooks/zac_guard.json`, `~/.grok/hooks/zac_guard_grok.py`, backed up `~/.grok/config.toml` to `~/.grok/config.toml.bak-task536` (`0600`), and updated only `[mcp_servers.web].tool_timeout_sec` to `960`.
- **Read-only follow-up diagnostic probes (for next Grok Brain/agent-host task):**
  - `grok --cwd <tmp-with-[agent]-cognitive-brain> inspect`: reported `Version: 2.0.31 [unified]`, `Project trusted: no`, `Project Instructions (2)` (still loaded `~/.grok/rules/grok-hands.md` and `~/.cursor/rules/cursor-hands.mdc [cursor]`), `Permissions: 17 loaded, 0 skipped` from `~/.grok/config.toml`, `Skills (53)`.
  - `grok agent-host --help`: exposes `run` ("Run the daemon in the foreground until Ctrl-C or SIGTERM") and `status` ("Probe the daemon socket and report its state"), plus `--leader-socket <PATH>`.
- **QA Rejection #1 Hotfix:** Added `import math` and `not isinstance(web_timeout, bool)` + `math.isfinite(web_timeout)` guards to `install.grok_config` in `scripts/smoke_test_setup.py` after confirming RED failure on TOML `tool_timeout_sec = inf`. Expanded `test_grok_zac_guard_blocks_run_terminal_command_and_run_terminal_cmd` to assert all 7 matcher entries, added `Case 1b` (non-`cognitive-executor` `_cl_run --agent`) and `Case 2b` (missing `grok()`) to `test_check_repo_configs_validates_grok_shell_alias_no_agent_and_passthrough`, and replaced `test_check_host_clis_validates_live_grok_config_invariants` with 9 negative/boundary cases (`60`, `959`, `inf`, `true`, stale `brain-viewer`, wrong `agent.name`, `cursor_hooks`, `cursor_hook_entries`, malformed TOML) plus the valid baseline.
- **Binding fallback skip record:** repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `build.gradle.kts, pyproject.toml, package.json, vite.config.*, nuxt.config.*, nest-cli.json, prisma/schema.prisma`; matched stack skills list empty; reason phrase HQ platform Bash/Python scripts, hooks, and documentation with no application stack blueprint.
- **Closure verdicts & approval:** QA Engineer verdict: `QA_PASSED` (Round 2, following QA Rejection #1 hotfix). Code Reviewer verdict: `APPROVED` / `PO_REVIEW_PENDING` (0 blockers, 0 should-fix, 0 nits). Manager PO closure approval: `Approved for closure` at `2026-12-29T10:44:15Z`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `9ebddf4c595fc6d00640d012b358fbe629becf95`
<!-- END_GIT_DIFF -->

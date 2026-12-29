# Task 532: Allow per-project relay mode in HQ and fold setup/harness/ACP/docs/smoke audit fixes

**File:** `tasks/completed/532-per-project-relay-mode-rule.md`
**Source:** manager
**Type:** chore
**Status:** closed
**Finished:** 2026-12-29T06:45:06Z
**Estimate:** 4h
**Deadline:** 2026-12-29
**Submitted:** 2026-12-29T05:09:21Z
**Started:** 2026-12-29T05:09:14Z

## Source Context

### Variant C: Manager (`**Source:** manager`)

## Goal

Remove the HQ-only rule requiring `.opencode/cognitive-mode.json` to stay committed at `"manual"` with a global `mcp-brain.service.d/override.conf`, enable `"mode": "relay"` locally for HQ, and fold the complete read-only audit findings (Lanes A–D) into Task 532: fix the live `acp-grok.service` crash-loop, harden Brain ACP isolation and systemd units, fix multi-project bridge attachment labels and capability catalog, sync all 8 harnesses and docs, add `scripts/smoke_test_setup.py` + `tests/test_setup_smoke.py`, and execute the Manager-approved T2 global sync (without restarting session-hosting daemons).

## Manager's Notes

- Manager approved Phase 1.5 brainstorming selection `O1` (fold audit fixes into Task 532, chosen over `O2`/`O3` under tradeoffs `T1`–`T3`).
- Manager already removed global `Environment="COGNITIVE_MODE=manual"` from `~/.config/systemd/user/mcp-brain.service.d/override.conf` and restarted `mcp-brain.service`.
- Manager explicitly requested updating `dumble/AGENTS.md` (tracked outside this repo; no task file created for `dumble`).
- Manager explicitly approved T2 global sync and safe restart of `acp-grok.service` only.

## Phase 1: Live Fix, Brain ACP Isolation, Systemd Units & Bridge

- [x] Fix `scripts/acp-hands.sh` `grok)` case (remove `--agent cognitive-executor`) and update tests (`B-F0`)
- [x] Keep `cursor` excluded from `brain-viewer/acp_bridge.py` `DEFAULT_HARNESSES` with explicit comment + test (`B-F1`)
- [x] Add fail-closed `_agy_brain_env` guard to `brain-viewer/acp_bridge.py` + test (`B-F2`)
- [x] Remove hardcoded NVM Node version path from `services/brain-viewer.service` (`B-F3`)
- [x] Add `WorkingDirectory=%h/.config/opencode/mcp-brain-bridge` to `services/mcp-brain.service` (`B-F4`)
- [x] Resolve multi-project attachment labels against explicit `project_root` in `mcp-brain-bridge/server.py` + test (`B-F5`)
- [x] Add `browser_`, 11 planner tools, and `sprint`/`planner`/`brainstorm` stages to `mcp-brain-bridge/capability.py` (`B-F6`)
- [x] Document `system_prompt_path` and `risk_tier` as ignored legacy kwargs in `mcp-brain-bridge/server.py` (`B-F7`)

## Phase 2: Harness Configs, Skill Sources, Generator & Shell Aliases

- [x] Update `web`/`blowsh` timeouts to `960s`/`960000ms` across `agy`, `grok`, `gemini`, and `opencode` (`A-F2`)
- [x] Upgrade `harnesses/cognitive-lead-opencode/opencode.json.template` to V2 `mcp.servers` schema (`A-F3`)
- [x] Add `[features] cursor_hook_entries = false` to `harnesses/cognitive-lead-grok/config.toml.template` (`A-F4`)
- [x] Update stale `Manual or Automatic` wording in `agy`, `cursor`, `gemini` rules (`A-F5`)
- [x] Remove forbidden `~/.gemini/skills/` references from `GEMINI.md` and `build_antigravity_plugin.py` (`A-F6`)
- [x] Add `--disallowedTools "mcp__*"` to `CLAUDE_LAUNCH_BRAIN_SH` (`A-F7`)
- [x] Allow symlinked `~/.gemini/extensions/cognitive-lead-gemini` in `scripts/shell-aliases.sh` `gemini-brain()` (`A-F8`)
- [x] Update harness READMEs and `build_antigravity_plugin.py` docstring (`25` -> `27`, `8109 browser`, paths) (`A-F9`)
- [x] Update `skill-templates/code-search/SKILL.md` (`C-F4`) and `skill-templates/brain-orchestration/SKILL.md` (`C-F9`)
- [x] Regenerate and validate all 8 harnesses (`build_antigravity_plugin.py`, `--check`, `agy plugin validate --strict`)

## Phase 3: Docs & Living Folder Docs Sync

- [x] Update `LLM.txt` relay-mode cutover (`A-F1`/`C-F1`) and U3 web-shell checklist (`A-F10`)
- [x] Update `docs/zed-acp.md`, `brain-viewer/README.md` (`C-F2`), `docs/conventions.md` (`C-F3`), `README.md` (`19 tools`, `C-F5`), `docs/services.md` (`C-F7`), `docs/setup.md` (`C-F8`), `agents/README.md`, `services/README.md`, `tests/README.md` (`C-F10`)
- [x] Append dated ADRs to `scripts/DECISIONS.md`, `services/DECISIONS.md`, `mcp-brain-bridge/DECISIONS.md`, and `brain-viewer/DECISIONS.md`

## Phase 4: Unified Smoke Suite & Coverage

- [x] Create `scripts/smoke_test_setup.py` (stdlib-only, injectable runners, `--offline`, `--with-pytest`, `--json`)
- [x] Create `tests/test_setup_smoke.py` (`D-G3`, `D-G4`, `D-G6`)
- [x] Extend `scripts/check_docs_sync.py` `TEXT_SUFFIXES` with `.sh` and `.service` (`D-G5`)
- [x] Document `smoke_test_setup.py` in `scripts/README.md` and `tests/test_setup_smoke.py` in `tests/README.md`

## Phase 5: Manager-Approved T2 Safe Global Sync & Live Verification

- [x] Sync `scripts/`, systemd user units, `mcp-brain-bridge/{server,capability}.py`, `agy plugin install`, OpenCode/Cursor/Grok/Gemini global installs (without `~/.gemini/skills/` or touching `override.conf`/secrets)
- [x] Restart `acp-grok.service` only (`ActiveState=active`, `SubState=running`, `NRestarts=0`)
- [x] Run live `python3 scripts/smoke_test_setup.py` (`85/85 passed`, exit `0`)

## QA Hotfix Round 1

- [x] V1: Restrict `_agy_brain_env` zero-tool verification to YAML frontmatter (`_extract_yaml_frontmatter`) + spoofing negative test
- [x] V2: Harden `scripts/smoke_test_setup.py` (`try/except` in `check_harnesses`, `sub == "running"` in `check_systemd_units`, symlink-first + comment-aware `check_relay_hygiene`, `os.X_OK` check, `check_brain_viewer_unit_path`)
- [x] V3: Resolve `node` and `gemini` under `services/brain-viewer.service`'s stripped PATH via non-version-pinned symlinks `~/.local/bin/{node,gemini}` (verified all 5 binaries resolve under `env -i PATH=...`)
- [x] V4: Finish omitted doc updates in `LLM.txt`, `docs/setup.md`, `docs/brain-bridge.md`, `docs/antigravity.md`, and `docs/cursor.md`
- [x] V5: Add negative/boundary tests in `tests/test_brain_capability.py`, `tests/test_brain_diff_attach.py`, and `tests/test_setup_smoke.py`

## Local TODOs

- [x] Audit `skill-templates/governance/templates/audit.md` and sibling home projects' `AGENTS.md` files
- [x] Reopen Task 532 to `tasks/in-progress/` and load policy memories
- [x] Complete Phases 1–5
- [x] Update `CHANGELOG.md` via Parse-Then-Append
- [x] Record full `pytest` verification evidence and finalize QA transition

## Acceptance Criteria

- [x] `AGENTS.md` allows each project to select `"manual"` or `"relay"` in its own `.opencode/cognitive-mode.json` without requiring a global `override.conf`
- [x] `.opencode/cognitive-mode.json` is set to `"mode": "relay"`
- [x] `tests/test_prompt_sync.py` accepts `"manual"` or `"relay"` as valid committed values
- [x] Live `acp-grok.service` crash-loop is fixed (`ActiveState=active`, `SubState=running`, `NRestarts=0`, zero `--agent` errors)
- [x] Brain ACP isolation (`_agy_brain_env`, `cursor` exclusion) and systemd units (`WorkingDirectory`, no NVM pin) pass tests
- [x] Multi-project bridge labels resolve against explicit `project_root` and `capability.py` includes `browser_`, planner tools, and missing stages
- [x] All 8 harnesses regenerated and validated (`248` files, `--check` and `agy plugin validate --strict` green)
- [x] `python3 scripts/smoke_test_setup.py` passes live (`85/85`, exit `0`)
- [x] Full pytest suite (`tests/` + `mcp-lint-server/tests/`) passes with exit code `0`

## Verification Evidence

- **Test command:** `python3 scripts/smoke_test_setup.py`
- **Expected result:** All offline and live host checks pass with exit code `0`
- **Actual result:** `Summary: 90/90 passed` (all 15 systemd units `ActiveState=active SubState=running NRestarts=0 Result=success`, all 9 loopback ports listening, relay token `0o600`, all 5 `unit_path.brain_viewer.*` checks passing under stripped systemd `PATH`, all 5 active CLIs & ACP dry-runs green, `check_docs_sync.py`, `build_antigravity_plugin.py --check`, `assemble_system_prompt.py --check`, `bash -n`)
- **Exit code:** `0`

- **Test command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/ mcp-lint-server/tests/ -q`
- **Expected result:** All tests pass with exit code `0`
- **Actual result:** `1041 passed, 175 warnings in 250.91s (0:04:10)` (fresh full run after all QA Hotfix Round 1 edits V1–V5)
- **Exit code:** `0`

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Switching HQ's committed `.opencode/cognitive-mode.json` to `"relay"` enables `brain_turn` relay calls whenever `COGNITIVE_MODE` is unset globally; host sync updated `mcp-brain-bridge` and systemd unit files on disk without restarting session-hosting daemons.
- **Rollback plan:** Revert Task 532 files in git, re-run `scripts/build_antigravity_plugin.py`, and re-sync host units/scripts if rollback is desired.

---

## Execution Log & Reasoning

- Loaded required memories: `architecture/cross-harness-brain-mcp-audit-2026-12-21`, `opencode_config/opencode-v2-policy`, `workflows/codemode-policy`, `workflows/global-install-upgrade`.
- Scheduled Task 532 via Planner MCP (`4h`, `2026-12-29`).
- Fixed `acp-grok.service` crash-loop (12,118 restarts) by removing `--agent cognitive-executor` from `scripts/acp-hands.sh` `grok)` arm; restarted ONLY `acp-grok.service` after global sync and verified `ActiveState=active SubState=running NRestarts=0 Result=success`.
- Note for Manager after Task 532 closure: `mcp-brain.service` and `brain-viewer.service` unit/code files were synced to disk but intentionally NOT restarted mid-turn. Restart them from the host shell after closure to pick up `WorkingDirectory=`, the dynamic Node PATH, `server.py` multi-project label fix, and `capability.py` updates.
- Caught and fixed two real issues found by our new `scripts/smoke_test_setup.py` on its first run: (1) `GEMINI.md` negation phrase matched naive substring check, updated check to verify `Extension \`skills/\` only` and absence of `Extension skills +`; (2) `services/windows/mcp-singleton-template.xml` declares `UTF-16` on a UTF-8 file for Windows `schtasks` compatibility, normalized during ElementTree parse without breaking the template header.
- Verified `skill-templates/governance/templates/audit.md` line 12 already ignores `.opencode/cognitive-mode.json` as deliberate agent tooling.
- Updated `dumble/AGENTS.md` directly per Manager request (no task file created for `dumble`).
- Unstaged stale pre-reopen `tasks/qa/532-per-project-relay-mode-rule.md` index entry via `unstage_files`.
- QA Hotfix Round 1 (`hoff_4e22b8a5cd31`) proof for V3 stripped PATH: before symlinks, `env -i HOME="$HOME" PATH="$HOME/.local/bin:$HOME/.opencode/bin:/usr/local/bin:/usr/bin:/bin"` reported `gemini=MISSING`, `node=MISSING`; after creating non-version-pinned symlinks `~/.local/bin/{node,gemini}` pointing to the installed NVM binaries, all 5 resolved (`opencode`, `agy`, `grok`, `gemini`, `node`).
- QA Verdict: QA_PASSED (Round 2, Brain turn turn_d82254faf4ae, 90/90 live smoke, 1041/1041 full pytest).
- Code Review Verdict: APPROVED / PO_REVIEW_PENDING (0 blockers, 0 should-fix, 3 non-blocking NITs).
- Manager Closure Approval: "Approved for closure" received in Brain ACP Chat at 2026-12-29T06:27:04Z.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `de8b404ec61dc11d22924f3e9d07fdbcd12bb6d1`
<!-- END_GIT_DIFF -->

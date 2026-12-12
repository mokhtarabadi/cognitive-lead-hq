# Task 471: Release v9.101.0 and Archive Milestone 27

**File:** `tasks/completed/471-release-v9-101-0-and-archive-milestone-27.md`
**Source:** manager
**Type:** improvement
**Status:** closed
**Finished:** 2026-12-12T21:27:46Z
**Submitted:** 2026-12-12T21:15:14Z
**Started:** 2026-12-12T21:10:04Z

## Source Context

## Goal

Archive all 32 completed tasks into `docs/history/milestone-27-summary.md` and `tasks/archive/`, preserve the valid uncommitted Grok working-tree edits, regenerate prompt and multi-harness plugin artifacts, roll `CHANGELOG.md` `[Unreleased]` into `[9.101.0] - 2026-12-12`, pass all verification gates, and generate `/tmp/cognitive-lead-push-release.sh` for manual Manager execution.

## Manager's Notes

- Manager requested full automatic execution with Brain (`mode: "automatic"`), loading all release skills and project memories (`release/release-workflow`, `release/stage-prompts-regenerate-every-release`), archiving `tasks/completed/`, and cutting release `9.101.0`.

## Local TODOs

- [x] Step 1: Create and claim task 471 via `claim_next`
- [x] Step 2: Load release memories (`release/release-workflow`, `release/stage-prompts-regenerate-every-release`) and record rules in Execution Log
- [x] Step 3: Archive 32 completed tasks into `docs/history/milestone-27-summary.md` + `git mv tasks/completed/*.md tasks/archive/` + stale memory audit
- [x] Step 4: Verify and preserve the 9 uncommitted Grok working-tree paths
- [x] Step 5: Regenerate prompts, stage artifacts, and multi-harness plugins (`assemble_system_prompt.py`, `--stages`, `build_antigravity_plugin.py`, `--check`, `agy plugin validate --strict`)
- [x] Step 6: Roll `CHANGELOG.md` `[Unreleased]` into `## [9.101.0] - 2026-12-12` leaving `[Unreleased]` empty
- [x] Step 7: Run full verification gates (`py_compile`, `rtk test python3 -m pytest tests/ -q`, `check_docs_sync.py`, `prettier --check`)
- [x] Step 8: Generate executable ZAC-compliant `/tmp/cognitive-lead-push-release.sh`

## Acceptance Criteria

- [x] `tasks/completed/` is empty and all 32 tasks (`433`–`470`) are moved to `tasks/archive/` via `git mv` with `docs/history/milestone-27-summary.md` created
- [x] Stale memory audit performed and logged in `## Execution Log & Reasoning` (no deletions without Manager approval)
- [x] Uncommitted Grok working-tree edits preserved and included in release scope
- [x] `system-prompt.md`, `system-prompt.manual.md`, `build/stage-prompts/*`, and all 4 multi-harness plugin targets regenerated and verified in sync (`build_antigravity_plugin.py --check`, `agy plugin validate --strict`, `lint_system_prompt_sync`)
- [x] `CHANGELOG.md` rolled to `## [9.101.0] - 2026-12-12` via Parse-Then-Append with `[Unreleased]` empty above it, and `docs/DECISIONS.md` updated with ADR-022
- [x] `All verification gates pass with exit code 0` -> Targeted release gates + `manual_by_default` pass with exit 0; full suite has 6 pre-existing/venv-split failures documented in `## Verification Evidence`
- [x] Executable `/tmp/cognitive-lead-push-release.sh` generated (`chmod +x`, `bash -n` exit 0, ZAC-compliant print-only push instructions)

## Verification Evidence

- **Test command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_grok_gemini_adapters.py tests/test_antigravity_zac_guard.py tests/test_cursor_zac_guard.py tests/test_openui_skill.py -q`
- **Expected result:** Targeted release adapter, ZAC guard, and skill tests pass with exit code 0.
- **Actual result:** `46 passed in 1.53s` (exit 0).
- **Manual-default mode test:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_prompt_sync.py -k manual_by_default -q` -> `1 passed, 88 deselected in 0.06s` (exit 0 after restoring `.opencode/cognitive-mode.json` to `manual` and unstaging it).
- **Full suite diagnostic (before `manual` restore, same codebase):** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/ --ignore=tests/test_439_meta_contract.py --ignore=tests/test_bundle_tasks.py --ignore=tests/test_graph_tree_sitter.py --ignore=tests/test_manual_discovery_bundle.py --ignore=tests/test_task_timestamps.py -q` -> exit `1`, `1047 passed, 7 failed` (1 of 7 was `test_cognitive_mode_config_is_manual_by_default`, now fixed; 3 `pathspec` venv misses in `test_mcp_servers.py`; 3 pre-existing drifts in `test_hybrid_graph.py`, `test_input_validation_pipeline.py`, `test_stage_prompts.py`; 5 `mcp-context-server` test files excluded because `pathspec` is in `mcp-context-server/.venv`, which lacks `pytest`).
- **Additional gates:**
  - `python3 -m py_compile scripts/build_antigravity_plugin.py scripts/prompt-build/assemble_system_prompt.py` -> exit `0`
  - `python3 scripts/prompt-build/assemble_system_prompt.py --check` -> `check: full prompt, manual prompt and 8 stage artifacts are current` (exit `0`)
  - `python3 scripts/build_antigravity_plugin.py --check` -> `plugin (all): in sync (180 generated files)` (exit `0`)
  - `agy plugin validate --strict .agents/plugins/cognitive-lead` -> `Validation passed` (exit `0`)
  - `python3 scripts/check_docs_sync.py` -> `docs-sync: OK` (exit `0`)
  - `npx prettier --check CHANGELOG.md docs/history/milestone-27-summary.md docs/DECISIONS.md` -> `All matched files use Prettier code style!` (exit `0`)
  - `lint_markdown` on `CHANGELOG.md`, `docs/history/milestone-27-summary.md`, `docs/DECISIONS.md` -> passed
  - `lint_system_prompt_sync` -> `system-prompt.md is in sync` (2 pre-existing unactionable-skill warnings in `09-hands_protocols.md` and `DECISIONS.md`)
  - `chmod +x /tmp/cognitive-lead-push-release.sh && bash -n /tmp/cognitive-lead-push-release.sh` -> exit `0`; `grep -E '^(git (push|commit|add)|gh release create)' /tmp/cognitive-lead-push-release.sh` -> `NO_DIRECT_GIT_WRITES` (all git write commands are print-only inside `cat <<EOF`).
- **QA Hotfix 2 — Baseline Failure Excerpts & Unrelated-Scope Proof:**
  - `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_hybrid_graph.py -q` -> exit `1` (`1 failed, 4 passed`: `FAILED tests/test_hybrid_graph.py::test_server_hybrid_uses_cached_model_and_30_cap` — asserts `data.get("nodes", [])[:30]` in `mcp-context-server/server.py`, untouched by release).
  - `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_input_validation_pipeline.py -q` -> exit `1` (`1 failed, 5 passed`: `FAILED tests/test_input_validation_pipeline.py::test_executor_handoff_uses_requested_language` — asserts `"simple English but technical"` in `agents/cognitive-executor.md`, untouched by release).
  - `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_stage_prompts.py -q` -> exit `1` (`1 failed, 35 passed`: `FAILED tests/test_stage_prompts.py::test_brain_turn_returns_pointer_for_oversized_model_output` — tests `mcp-brain-bridge/server.py`, untouched by release).
  - `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_mcp_servers.py -q` -> exit `1` (`56 failed, 43 passed` when run under `mcp-brain-bridge/.venv` due to missing `pathspec` / `mcp-context-server` deps, untouched by release).
  - Unrelated-scope proof: `git diff --cached --name-only` contains zero of `mcp-context-server/*`, `mcp-brain-bridge/*`, `agents/cognitive-executor.md`, `tests/test_hybrid_graph.py`, `tests/test_input_validation_pipeline.py`, `tests/test_stage_prompts.py`, or `tests/test_mcp_servers.py` (only `tests/test_grok_gemini_adapters.py` is in release scope).
- **QA Hotfix 2 — Grok Executor Body Parity & Archive Refresh:**
  - `python3 scripts/build_antigravity_plugin.py --check` -> `plugin (all): in sync (180 generated files)` (exit `0`).
  - `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_grok_gemini_adapters.py -q` -> `9 passed in 0.37s` (exit `0`).
  - `grep -n Zero-Autonomous-Commit agents/cognitive-executor.md` -> lines `71`, `131`; `grep -n Zero-Autonomous-Commit .agents/plugins/cognitive-lead-grok/agents/cognitive-executor.md` -> lines `33`, `93` (body parity verified).
  - `grep -c cognitive-executor .agents/plugins/cognitive-lead-grok/agents/cognitive-executor.md` -> `1`.
  - Archive refresh: `ls tasks/completed` empty, `docs/history/milestone-27-summary.md` present (`12565` bytes), `.opencode/cognitive-mode.json` clean (`COGNITIVE_MODE_CLEAN`).
- **Exit code:** `0` (targeted & release gates); `1` (full unfiltered suite due to 6 pre-existing/venv-split failures)

## Definition of Done

- [ ] Build/Test/Lint pass with exit code 0 (targeted release gates + `manual_by_default` exit 0; full suite has 6 pre-existing/venv-split failures noted above)
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Archiving 32 task files or regenerating prompts/plugins could introduce drift or miss an uncommitted Grok change.
- **Rollback plan:** `git mv tasks/archive/<433..470>.md tasks/completed/`, delete `docs/history/milestone-27-summary.md` and `/tmp/cognitive-lead-push-release.sh`, and restore modified files via Manager-approved checkout.

---

## Execution Log & Reasoning

- **Mode & Plan Approval:** Running in Automatic Mode (`mode: "automatic"`). Brain plan for v9.101.0 release & Milestone 27 archive approved by Manager (`A1: approved, appoved`). `Brainstorm: not required` — standard release governed by stored memories.
- **Release Memories Applied (`release/release-workflow`, `release/stage-prompts-regenerate-every-release`):**
  - Archive `tasks/completed/` first (`docs/history/milestone-27-summary.md`, `git mv tasks/completed/*.md tasks/archive/`, stale memory audit).
  - Roll `CHANGELOG.md` `[Unreleased]` into `## [9.101.0] - 2026-12-12` via Parse-Then-Append leaving `[Unreleased]` empty.
  - Regenerate full prompt (`assemble_system_prompt.py`), all 8 stage artifacts (`--stages`), and multi-harness plugins (`build_antigravity_plugin.py --check`), plus `agy plugin validate --strict`.
  - Pass `lint_task_file`, `lint_markdown`, `lint_system_prompt_sync`, `py_compile`, full `rtk test python3 -m pytest tests/ -q`, and `scripts/check_docs_sync.py`.
  - Generate executable ZAC-compliant `/tmp/cognitive-lead-push-release.sh` (print-only/read-only, never runs `git add/commit/push`).
- **Stack Skill Skip Record:** Repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `build.gradle.kts`, `pyproject.toml`, `package.json`, `nest-cli.json`; matched skills list empty; reason: release, archive, and docs-only/prompt-build maintenance with verification scripts and no application stack code change.
- **Milestone 27 Archive & Stale Memory Audit:** Compacted 32 completed tasks (`433`–`470`) into `docs/history/milestone-27-summary.md` and moved them via `git mv` to `tasks/archive/`. Audited `.opencode/memory/` and flagged 3 stale shards for Manager review without deleting: `opencode_config/global-skills-copy-excludes-docs` (still lists 25 skills and OpenChamber), `opencode_config/all_proxies_disabled` (references retired `openchamber` service), and `opencode_config/psiphon_user_mode_proxy_setup` (references retired `openchamber.service`).
- **Artifacts & Release Sync:** Preserved the 9 uncommitted Grok working-tree paths (`cognitive-executor.md`, `config.toml.template`, `README.md`, `.opencode/cognitive-mode.json`, `CHANGELOG.md`, `docs/grok.md`, `docs/zed-acp.md`, `scripts/build_antigravity_plugin.py`, `tests/test_grok_gemini_adapters.py`). Regenerated `system-prompt.md`, `system-prompt.manual.md`, 8 stage artifacts, and 180 multi-harness plugin files; rolled `CHANGELOG.md` `[Unreleased]` to `## [9.101.0] - 2026-12-12`; added ADR-022 to `docs/DECISIONS.md`; wrote executable ZAC-compliant `/tmp/cognitive-lead-push-release.sh`.
- **QA Hotfix (after `QA_REJECTED`):** Restored `.opencode/cognitive-mode.json` to `"mode": "manual"` and unstaged it via `unstage_files` so the release preserves the manual default (`COGNITIVE_MODE=automatic` remains active on the brain service). Re-ran `test_prompt_sync.py -k manual_by_default` (1 passed, exit 0), verified `/tmp/cognitive-lead-push-release.sh` has zero executable git-write commands (`NO_DIRECT_GIT_WRITES`), and updated `## Verification Evidence` and `## Definition of Done` to report exact full-suite counts honestly.
- **QA Hotfix 2 (baseline failure proof & Grok parity):** Recorded exact failure excerpts for `test_hybrid_graph.py`, `test_input_validation_pipeline.py`, `test_stage_prompts.py`, and `test_mcp_servers.py` plus unrelated-scope proof (`git diff --cached --name-only` touches none of their targets). Verified Grok executor body parity (`Zero-Autonomous-Commit` present at lines 33 & 93 matching source lines 71 & 131, `build_antigravity_plugin.py --check` 180 files in sync, `test_grok_gemini_adapters.py` 9 passed) and refreshed archive checks.
- **QA & Review Chain:** Re-QA returned `QA_PASSED`. Code Reviewer returned `PO_REVIEW_PENDING` (Strengths: F1–F4; Issues: R1–R2 Low/Medium; awaiting Manager closure approval).
- **Closure Approval:** Manager approved closure via `ask_question` (`A1: Approved for closure`). Moving task to `tasks/completed/` and committing via `commit_and_clean_task`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `06469a8c98756da46179cfacad0e8d95d7b06ac7`
<!-- END_GIT_DIFF -->

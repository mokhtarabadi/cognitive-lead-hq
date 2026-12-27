# Task 520: Final cleanup, CWD-safe assembler, and v10.0.0 release prep

**File:** `tasks/completed/520-final-cleanup-cwd-upgrade-workflow-and-v10-release.md`
**Source:** manager
**Type:** chore
**Status:** closed
**Finished:** 2026-12-27T19:57:01Z
**Submitted:** 2026-12-27T19:49:04Z
**Started:** 2026-12-27T19:34:57Z
**Estimate:** 2.0h
**Deadline:** 2026-12-27

## Goal

Finish the v10.0.0 cleanup: make prompt assembly CWD-independent, retire leftover manual-prompt references, refresh stale upgrade memory, archive completed tasks 504-519, and prepare the release without tagging or pushing.

## Manager's Notes

Brainstorm: not required — cleanup, memory refresh, and archive-on-release follow existing release and upgrade specs.
Option O1 selected: one multi-phase task covers CWD fixes, five memory shards, archive, changelog promotion, and the Manager push script.
`system-prompt.md` stays at 10.0.0. Do not edit `prompts/fragments/`.
Hands must not run `git tag`, `git push`, `gh release create`, or service restarts. The push script is generated only.

## Local TODOs

- [x] Create, schedule, and claim this task
- [x] Add RED-first regression tests
- [x] Anchor assembler defaults to the repository root
- [x] Clean leftover manual-prompt and credential references
- [x] Refresh the five stale memory shards
- [x] Archive completed tasks and promote the changelog
- [x] Generate the Manager push script without executing it
- [x] Run release verification gates

## Phase 1: CWD-safe assembler and living-reference cleanup

### Local TODOs

- [x] Inspect assembler, bridge, generator, LLM.txt, and sibling docs
- [x] Add failing tests for CWD-independent `--check`, unified prompt loading, and LLM.txt upgrade wording
- [x] Anchor assembler defaults to `REPO_ROOT`
- [x] Replace leftover `system-prompt.manual.md` references and rebuild harnesses
- [x] Harden LLM.txt Path A and Path B upgrade checks

## Phase 2: Memory workflow refresh

### Local TODOs

- [x] Update the five approved memory shards through `store_memory`
- [x] Confirm stale active claims are gone and leave zen-bridge ownership memory untouched

## Phase 3: Archive and release prep

### Local TODOs

- [x] Compact completed tasks 504-519 into the next milestone summary
- [x] Move those task files to `tasks/archive/` and update only their File headers
- [x] Promote CHANGELOG to `## [10.0.0] - 2026-12-27` with an empty Unreleased section
- [x] Write `/tmp/cognitive-lead-push-release.sh` and validate it with `bash -n`

## Phase 4: Verification

### Local TODOs

- [x] Run the release gates from the repository root and from `/tmp`
- [x] Confirm hard scope exclusions have zero diff
- [x] Record evidence and check acceptance boxes

## Acceptance Criteria

- [x] Assembler `--check` exits 0 from `/tmp` and prints `check: system-prompt.md is current`
- [x] `brain-viewer/acp_bridge.py` loads `system-prompt.md` and contains no `system-prompt.manual.md`
- [x] Harness READMEs for OpenCode and Claude cite `system-prompt.md`
- [x] Executor and architecture prose no longer say `instead of the direct provider bridge`
- [x] LLM.txt Path A no longer tells users to configure legacy Brain API credentials for the bridge
- [x] LLM.txt Path B prunes the Claude manual twin, waits before health checks, and verifies LiteLLM absence
- [x] The five approved memory shards describe the unified prompt and relay upgrade
- [x] `tasks/completed/` has no task Markdown files and milestone 29 summary exists
- [x] CHANGELOG has empty `## [Unreleased]` above `## [10.0.0] - 2026-12-27`
- [x] `/tmp/cognitive-lead-push-release.sh` passes `bash -n` and was not executed
- [x] `system-prompt.md` remains `<system_version>10.0.0</system_version>`

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_prompt_sync.py tests/test_brain_viewer.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_harness_agents.py tests/test_zed_acp.py tests/test_stage_prompts.py
- **Expected result:** RED exit 1 before the source fix, then GREEN exit 0 on the targeted suite and collecting-interpreter release gates
- **Actual result:** RED failed for the CWD assembler, manual-prompt bridge reference, and LLM.txt upgrade checks. GREEN targeted suite reported `210 passed, 1 warning in 27.13s`. Collecting-interpreter full suite reported `964 passed, 176 warnings in 163.16s`.
- **Exit code:** 0

Stack-skill skip: root `/home/mohammad/cognitive-lead-hq`; markers scanned: `scripts/prompt-build/assemble_system_prompt.py`, `scripts/build_antigravity_plugin.py`, `brain-viewer/acp_bridge.py`, `prompts/fragments/`, `tests/`; matched stack skills: none; reason: this chore updates Markdown docs, memory shards, pure-Python assembler defaults, and offline pytest suites without React, Vue, Next.js, FastAPI, or mobile frameworks.

### RED

- Command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q -k "test_assembler_check_runs_from_outside_repo_cwd or test_acp_bridge_references_unified_system_prompt_only"`
- Result: `Interrupted: 5 errors during collection`, `885 deselected, 1 warning, 5 errors in 7.24s`
- Exit code: 2
- Diagnostic rerun: `mcp-brain-bridge/.venv/bin/python -m pytest -q -k "test_assembler_check_runs_from_outside_repo_cwd or test_acp_bridge_references_unified_system_prompt_only" tests/test_prompt_sync.py tests/test_brain_viewer.py`
- Diagnostic result: `FAILED tests/test_prompt_sync.py::test_assembler_check_runs_from_outside_repo_cwd` with `FileNotFoundError: prompts/manifest.txt`; `FAILED tests/test_brain_viewer.py::test_acp_bridge_references_unified_system_prompt_only` because `system-prompt.manual.md` was still present; `2 failed, 155 deselected, 1 warning in 2.04s`
- Diagnostic exit code: 1
- Command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_zed_acp.py::test_llm_txt_global_upgrade_workflow_shell_safety`
- Result: `FAILED tests/test_zed_acp.py::test_llm_txt_global_upgrade_workflow_shell_safety`; `1 failed in 0.56s`
- Exit code: 1
- Diagnostic rerun: `mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_zed_acp.py::test_llm_txt_global_upgrade_workflow_shell_safety`
- Diagnostic result: U5 lacked the Claude twin prune; exit 1

### GREEN gates

- Command: `python3 -m py_compile scripts/prompt-build/assemble_system_prompt.py scripts/build_antigravity_plugin.py brain-viewer/acp_bridge.py`
- Result: no output
- Exit code: 0
- Command: `bash -n /tmp/cognitive-lead-push-release.sh`
- Result: no output
- Exit code: 0
- Command: `(cd /tmp && python3 /home/mohammad/cognitive-lead-hq/scripts/prompt-build/assemble_system_prompt.py --check)`
- Result: `check: system-prompt.md is current`
- Exit code: 0
- Command: `(cd /tmp && python3 /home/mohammad/cognitive-lead-hq/scripts/build_antigravity_plugin.py --check)`
- Result: `plugin (all): in sync (248 generated files, 8 harnesses)`
- Exit code: 0
- Command: `(cd /tmp && python3 /home/mohammad/cognitive-lead-hq/scripts/check_docs_sync.py)`
- Result: `docs-sync: OK`
- Exit code: 0
- Command: `python3 scripts/check_docs_sync.py`
- Result: `docs-sync: OK`
- Exit code: 0
- Command: `agy plugin validate --strict harnesses/cognitive-lead-agy`
- Result: `skills 27 · agents 3 · rules 1 · hooks 1 · mcpServers 8`; `Validation passed`
- Exit code: 0
- Command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_prompt_sync.py tests/test_brain_viewer.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_harness_agents.py tests/test_zed_acp.py tests/test_stage_prompts.py`
- Result: `210 passed, 1 warning in 27.13s`
- Exit code: 0
- Command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/ --ignore=tests/test_hybrid_graph.py --ignore=tests/test_context_server.py --ignore=tests/test_context_graph.py --ignore=tests/test_context_graph_mcp.py --ignore=tests/test_context_bundle.py --ignore=tests/test_context_server_paths.py`
- Result: `Interrupted: 5 errors during collection`; `1 warning, 5 errors in 4.62s`; RTK recall `2c23deafb43d2f2e`
- Exit code: 2
- Diagnostic rerun: `mcp-brain-bridge/.venv/bin/python -m pytest -q tests/ --ignore=tests/test_hybrid_graph.py --ignore=tests/test_context_server.py --ignore=tests/test_context_graph.py --ignore=tests/test_context_graph_mcp.py --ignore=tests/test_context_bundle.py --ignore=tests/test_context_server_paths.py --collect-only`
- Diagnostic result: `871 tests collected, 5 errors in 4.13s`. Collection failed in `tests/test_439_meta_contract.py`, `tests/test_bundle_tasks.py`, `tests/test_graph_tree_sitter.py`, `tests/test_manual_discovery_bundle.py`, and `tests/test_task_timestamps.py` with `ModuleNotFoundError: No module named 'pathspec'`. `mcp-context-server/.venv` imports `pathspec 1.1.1`; `mcp-brain-bridge/.venv` does not. This interpreter split is pre-existing and unchanged by this task.
- Diagnostic exit code: 2
- Collecting-interpreter full suite: `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q --ignore=tests/test_hybrid_graph.py --ignore=tests/test_context_server.py --ignore=tests/test_context_graph.py --ignore=tests/test_context_graph_mcp.py --ignore=tests/test_context_bundle.py --ignore=tests/test_context_server_paths.py`
- Result: `964 passed, 176 warnings in 163.16s (0:02:43)`
- Exit code: 0
- Command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_hybrid_graph.py`
- Result: `11 passed in 1.62s`
- Exit code: 0
- Command: `rtk test mcp-context-server/.venv/bin/python -m pytest -q tests/test_friction_sensor.py tests/test_context_server.py tests/test_context_graph.py tests/test_context_graph_mcp.py tests/test_context_bundle.py tests/test_context_server_paths.py`
- Result: only `tests/test_friction_sensor.py` exists. Missing filenames skipped: `tests/test_context_server.py`, `tests/test_context_graph.py`, `tests/test_context_graph_mcp.py`, `tests/test_context_bundle.py`, `tests/test_context_server_paths.py`. Prescribed interpreter failed with `No module named pytest`.
- Exit code: 1
- Working friction gates: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_friction_sensor.py` reported `9 passed in 9.88s`, exit 0. `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_friction_sensor.py` reported `9 passed in 7.42s`, exit 0.
- Exclusion audit: `git diff -- prompts/fragments system-prompt.md mcp-brain-bridge zen-bridge docs/zen-bridge.md scripts/release-9.66.0.sh .opencode/cognitive-mode.json .opencode/memory/architecture/zen-bridge-ownership.md` empty, exit 0. Cached exclusion diff empty, exit 0. `grep -rnE "system-prompt\.manual|direct provider bridge" brain-viewer/acp_bridge.py agents/cognitive-executor.md docs/architecture.md harnesses/cognitive-lead-opencode/README.md harnesses/cognitive-lead-claude/README.md` returned zero matches.
- `lint_system_prompt_sync`: prompt in sync, plus the pre-existing warning `DECISIONS.md` line 101 unactionable `prompt-refactor` reference. Fragments were not edited.
- `lint_markdown` passed for `CHANGELOG.md`, `docs/history/milestone-29-summary.md`, `scripts/README.md`, `docs/architecture.md`, `scripts/DECISIONS.md`, `tests/DECISIONS.md`, `LLM.txt`, `agents/cognitive-executor.md`, both harness READMEs, and the five updated memory shards.
- `system-prompt.md` still starts `<system_version>10.0.0</system_version>`. `.opencode/cognitive-mode.json` remains `manual`. `git tag -l v10.0.0` printed nothing. The push script was not executed.

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded
- [x] Hard scope exclusions remain unmodified
- [x] No tag, push, or service restart was performed

## Risk & Rollback

- **Risk:** Archive moves or prompt-path edits can break lint, tests, or Brain prompt loading.
- **Rollback plan:** Revert the uncommitted worktree changes and move archived task files back to `tasks/completed/` before any release script is run.

## Execution Log & Reasoning

Relay handoff `hoff_e40beeb30a1a` implemented the approved cleanup. Assembler defaults now resolve from `REPO_ROOT`, so `--check` succeeds from `/tmp`. `brain-viewer/acp_bridge.py` loads unified `system-prompt.md`. OpenCode and Claude harness READMEs were edited directly because the builder has no README templates. Executor and architecture prose dropped the residual direct-provider phrase. `LLM.txt` Path A now names relay credentials, and Path B prunes the Claude twin, waits `sleep 2`, and checks LiteLLM absence. Five memory shards were refreshed through `store_memory`. Completed tasks 504-519 moved to `tasks/archive/` after only their File headers changed, and `docs/history/milestone-29-summary.md` records Milestone 29. `CHANGELOG.md` now has an empty Unreleased section above `## [10.0.0] - 2026-12-27`. `/tmp/cognitive-lead-push-release.sh` was generated and syntax-checked, then left unexecuted.

Assumption A1: `scripts/build_antigravity_plugin.py` has no README templates for the OpenCode and Claude bundles, so those living READMEs were edited by hand and the later `--check` still passed.
Assumption A2: the prescribed full-suite interpreter cannot import `pathspec`. The collecting interpreter used by the prior release gates is `uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1`, and that suite passed with the same ignores named by the handoff.
Assumption A3: `mcp-context-server/.venv` has no pytest, so the prescribed friction command cannot run there. The same friction file passed under the bridge venv and under the context-server uv project.
Assumption A4: `docs/history/README.md` is absent, so the milestone summary was written without an index update.
Assumption A5: `brain-viewer/README.md` did not name the retired manual prompt, so it was left unchanged.

Q1: Should the release bash phase name the collecting interpreter for the full suite, since the bridge venv still fails collection on five context-server modules?

The first `qa_transition` moved the task file and then failed staging because the listed in-progress path no longer existed. Recovery used `stage_and_inject_diff` on the QA path with the remaining modified files. No commit, tag, push, or service restart was performed.

### Closure audit

- QA Verdict: VERDICT: QA_PASSED (zero vulnerabilities, all 4 test-matrix categories passed, 3/3 `/tmp` CWD checks exit 0, 964 full collecting-interpreter tests + 11 isolated `tests/test_hybrid_graph.py` = 975 passed, 9 friction tests passed under both venvs, `/tmp/cognitive-lead-push-release.sh` syntax-checked and unexecuted).
- Code Review Verdict: PO_REVIEW_PENDING (zero blockers, zero should-fix issues, 2 non-blocking cosmetic `[NIT]` items).
- Manager Closure Approval: Approved for closure (recorded in Brain ACP Chat at `2026-12-27T19:55:20Z`, delivered via provenance-locked Relay closure inbox pointer).
- Full-suite closure gate: recorded GREEN (964 + 11 = 975 passed, exit 0) with zero repository code edits after QA_PASSED.
- Staged index audit: 46 paths, which is the 45 approved implementation paths plus the QA task file. Zero excluded paths. No stray file was unstaged.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `dce2d05857ea3d7befd24731e4f56049d36099f1`
<!-- END_GIT_DIFF -->

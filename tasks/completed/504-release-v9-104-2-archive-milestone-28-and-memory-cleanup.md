# Task 504: Release v9.104.2, Milestone 28 archive, and memory cleanup

**File:** `tasks/completed/504-release-v9-104-2-archive-milestone-28-and-memory-cleanup.md`
**Source:** manager
**Type:** chore
**Status:** closed
**Finished:** 2026-12-25T10:22:20Z
**Submitted:** 2026-12-25T08:03:14Z
**Started:** 2026-12-25T07:48:33Z
**Estimate:** 3h
**Deadline:** 2026-12-25

## Goal

Release `v9.104.2` by archiving Milestone 28, consolidating project memory from 42 shards to 31, rolling `CHANGELOG.md` `[Unreleased]` into the release header, and generating the Manager push script.

## Manager's Notes

- Approved Option `O1`: release `v9.104.2`. `Brainstorm: not required` — the approved plan is a single release chore with no cross-disciplinary design choice.
- `system-prompt.md`, `system-prompt.manual.md`, `prompts/fragments/`, `AGENTS.md`, and `harnesses/` stay unchanged under Option `O1`. Prompt version remains `9.104.2`.
- Stack-skill skip note: root `/home/mohammad/cognitive-lead-hq`; markers scanned: `pyproject.toml`, `package.json`, `skill-templates/`; matched stack skills: none; reason: Task 504 performs release engineering, Milestone 28 task archiving, Markdown changelog consolidation, git-tracked project-memory cleanup, and bash push-script generation with no application framework code changes.
- Memory plan `42 -> 31`: delete 9 obsolete shards, merge 4 shards into 2 canonical keys, refresh 10 active shards, rebuild `index.md`.
- Hands never runs `git add`, `git commit`, `git tag`, `git push`, or `gh release create`, and never executes `/tmp/cognitive-lead-push-release.sh`.
- Manual mode: do not call `brain_turn`.

## Local TODOs

## Phase 1: `.opencode/memory/` Cleanup (`42 -> 31` Shards)

- [x] Step 1.1: Scan tests and docs for references to shards scheduled for deletion or rename.
- [x] Step 1.2: Delete the 9 approved obsolete memory shards via `delete_memory`.
- [x] Step 1.3: Merge 4 shards into `opencode_config/opencode-v2-policy` and `release/release-workflow`.
- [x] Step 1.4: Refresh the 10 active shards in place.
- [x] Step 1.5: Rebuild the memory index and verify exactly 31 shards with no deleted-key mentions.

## Phase 2: Archive-on-Release — Milestone 28

- [x] Step 2.1: Extract Title, Type, Source, and Goal from the 33 completed tasks and verify Source Distribution totals 33.
- [x] Step 2.2: Write `docs/history/milestone-28-summary.md` in the Milestone 27 layout.
- [x] Step 2.3: `git mv` all 33 completed task files to `tasks/archive/` and update each `**File:**` header.
- [x] Step 2.4: Prepend a dated ADR for release `v9.104.2`, Milestone 28, and memory consolidation.

## Phase 3: `CHANGELOG.md` Consolidation and Push Script

- [x] Step 3.1: Roll `[Unreleased]` into `## [9.104.2] - 2026-12-25`, merge duplicate `### Fixed` sections, and leave `[Unreleased]` empty.
- [x] Step 3.2: Write executable `/tmp/cognitive-lead-push-release.sh` and validate with `bash -n`. Never execute it.

## Phase 4: Verification, Staging, and QA Transition

- [x] Step 4.1: Run every verification command and record evidence.
- [x] Step 4.2: Check Acceptance Criteria and Definition of Done from recorded evidence.
- [x] Step 4.3: Build the modified-files list and pass `lint_task_file`.
- [x] Step 4.4: Call `custom_context_qa_transition` and confirm a clean Task 504 worktree.

## Phase 5: LLM.txt Global Upgrade Workflow, README.md Cleanup, and V1 Memory Sync

- [x] Step 5.1: Inspect test assertions pinning `LLM.txt`, `README.md`, and the upgrade memory shards, and record every pinned substring and ordering rule.
- [x] Step 5.2: Rewrite `LLM.txt` into the dual-entry Fresh Install and Global Upgrade structure without dropping test-pinned strings or section anchors.
- [x] Step 5.3: Clean `README.md` Quick Start, workspace table, structure counts, and documentation links.
- [x] Step 5.4: Restore `workflows/global-install-upgrade`, rebuild the 31-shard index, and sync the changelog bullet plus ADR-029.
- [x] Step 5.5: Run Phase 5 verification gates, update this task file, and restage the factual diff while the file stays in `tasks/qa/`.
- [x] QA Round 1 hotfix: fix V1–V5 in LLM.txt Global Upgrade Workflow and add regression test

## Acceptance Criteria

- [x] `.opencode/memory/` contains exactly 31 shard files and `index.md` lists exactly 31 rows with zero deleted keys.
- [x] All 33 completed tasks `471`–`503` are archived and summarized in `docs/history/milestone-28-summary.md`.
- [x] `tasks/completed/` contains zero markdown task files.
- [x] `CHANGELOG.md` has an empty `## [Unreleased]` and one `## [9.104.2] - 2026-12-25` with single `### Added`, `### Changed`, and `### Fixed` sections.
- [x] `system-prompt.md` version remains unchanged at `9.104.2`.
- [x] Executable `/tmp/cognitive-lead-push-release.sh` exists, passes `bash -n`, and was not executed by Hands.
- [x] Full verification gates pass, including prompt sync, harness check, docs sync, and the pytest suite.
- [x] Task file moves to `tasks/qa/` through `custom_context_qa_transition` with the factual diff injected.
- [x] `LLM.txt` routes Fresh Install through sections `## 1.` to `## 10.` and Global Upgrade through `## Global Upgrade Workflow (Existing Installs)`, while keeping every test-pinned provisioning string.
- [x] `README.md` presents both one-prompt triggers and keeps the `test_zed_acp.py` and `test_openui_skill.py` needles.
- [x] `workflows/global-install-upgrade` points executable commands at `LLM.txt` Path B, and the memory index still lists 31 shards.
- [x] The Task 504 `CHANGELOG.md` Changed bullet and ADR-029 record the folded `LLM.txt` and `README.md` cleanup.
- [x] Phase 5 verification gates pass, including the docs gate, targeted pytest, and the isolation-clean suite.

## Verification Evidence

Stack-skill skip: root `/home/mohammad/cognitive-lead-hq`; markers scanned: `pyproject.toml`, `package.json`, `skill-templates/`; matched stack skills: none; reason: Task 504 performs release engineering, Milestone 28 task archiving, Markdown changelog consolidation, git-tracked project-memory cleanup, and bash push-script generation with no application framework code changes. Base gate is the repo `rtk test` suite plus lint checks.

- **Memory shard count:** `find .opencode/memory -name "*.md" ! -name "index.md" | wc -l` -> `31`, exit `0`
- **Completed lane count:** `find tasks/completed -maxdepth 1 -name "*.md" | wc -l` -> `0`, exit `0`
- **Index rows:** Python count of data rows in `.opencode/memory/index.md` -> `31`; deleted-key scan -> `NO_DELETED_KEYS_IN_INDEX`
- **Changelog gate:** prescribed Python assert script -> `CHANGELOG_RELEASE_OK`, exit `0`
- **Prompt check:** `python3 scripts/prompt-build/assemble_system_prompt.py --check` -> `check: full prompt, manual prompt and 8 stage artifacts are current`, exit `0`
- **Harness check:** `python3 scripts/build_antigravity_plugin.py --check` -> `plugin (all): in sync (248 generated files, 8 harnesses)`, exit `0`
- **Plugin validate:** `agy plugin validate --strict harnesses/cognitive-lead-agy` -> `Validation passed` (`skills 27`, `agents 3`, `rules 1`, `hooks 1`, `mcpServers 8`), exit `0`
- **Syntax compile:** `python3 -m py_compile scripts/prompt-build/assemble_system_prompt.py scripts/prompt-build/split_system_prompt.py mcp-lint-server/server.py` -> exit `0`
- **Push script:** `bash -n /tmp/cognitive-lead-push-release.sh && test -x /tmp/cognitive-lead-push-release.sh && ! grep -q "2>/dev/null" /tmp/cognitive-lead-push-release.sh && echo PUSH_SCRIPT_OK` -> `PUSH_SCRIPT_OK`, exit `0`. Script was not executed.
- **Docs sync:** `python3 scripts/check_docs_sync.py` -> `docs-sync: OK`, exit `0`
- **Prompt version:** `<system_version>9.104.2</system_version>` in `prompts/fragments/01-system_version.md`, `system-prompt.md`, and `system-prompt.manual.md`
- **Archive recount:** 33 files `471`–`503` in `tasks/archive/`; sources `manager 28`, `telegram 3`, `orchestrator 2`

### Pytest

- **Test command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/ -q`
- **Expected result:** exit code 0
- **Actual result:** `Interrupted: 5 errors during collection` (`pathspec` missing in the brain-bridge venv). RTK recall id `139fdc7f7201c7c7`.
- **Exit code:** `2`
- **Raw diagnostic rerun:** `mcp-brain-bridge/.venv/bin/python -m pytest tests/ -q --tb=line` -> same 5 collection errors (`test_439_meta_contract.py`, `test_bundle_tasks.py`, `test_graph_tree_sitter.py`, `test_manual_discovery_bundle.py`, `test_task_timestamps.py`), `ModuleNotFoundError: No module named 'pathspec'`, exit `2`. Not a deleted-memory reference.

- **Fallback subset command:** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_graph_tree_sitter.py tests/test_hybrid_graph.py tests/test_mcp_servers.py tests/test_439_meta_contract.py -q`
- **Fallback subset result:** `159 passed, 168 warnings in 27.10s`, exit `0`

- **Context split command:** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_439_meta_contract.py tests/test_bundle_tasks.py tests/test_graph_tree_sitter.py tests/test_manual_discovery_bundle.py tests/test_task_timestamps.py tests/test_hybrid_graph.py tests/test_mcp_servers.py -q`
- **Context split result:** `204 passed, 168 warnings in 22.48s`, exit `0`

- **Single-process full suite command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q`
- **Single-process full suite result:** `8 failed, 1357 passed, 170 warnings in 143.47s`, exit `1`. Failures are the pre-existing `server` module collision in `tests/test_hybrid_graph.py` (6) and `tests/test_jev_live.py` (2). Recall id `c7a08f29a767ad09`. Unrelated to memory cleanup.

- **Isolation commands:**
  - `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q --ignore=tests/test_hybrid_graph.py --ignore=tests/test_jev_live.py` -> `1332 passed, 170 warnings in 136.15s`, exit `0`
  - `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_hybrid_graph.py -q` -> `11 passed in 4.13s`, exit `0`
  - `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_jev_live.py -q` -> `22 passed in 0.81s`, exit `0`
- **Coverage total:** `1332 + 11 + 22 = 1365`, matching `1357 passed + 8 failed` from the single-process run. Every collected test passed outside the known `server` import collision.

### MCP lint

- `lint_markdown` `CHANGELOG.md` -> `CHANGELOG.md passed Markdown linting.`
- `lint_markdown` `docs/history/milestone-28-summary.md` -> passed
- `lint_markdown` `docs/DECISIONS.md` -> passed
- `lint_system_prompt_sync` -> `system-prompt.md is in sync`, with 2 pre-existing unactionable-skill warnings (`09-hands_protocols.md` line 196, `DECISIONS.md` line 94). Prompt fragments were not edited.
- `lint_task_file` `tasks/in-progress/504-release-v9-104-2-archive-milestone-28-and-memory-cleanup.md` -> `passed Task File linting.`

> Verification runner rule: the first verification run MUST use the `rtk test` prefix. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

### Phase 5 verification

- **Memory shard count:** `find .opencode/memory -name "*.md" ! -name "index.md" | wc -l` -> `31`, exit `0`
- **Completed lane count:** `find tasks/completed -maxdepth 1 -name "*.md" | wc -l` -> `0`, exit `0`
- **Phase 5 docs gate:** prescribed Python assert script -> `PHASE5_DOCS_OK`, exit `0`
- **Prompt check:** `python3 scripts/prompt-build/assemble_system_prompt.py --check` -> `check: full prompt, manual prompt and 8 stage artifacts are current`, exit `0`
- **Harness check:** `python3 scripts/build_antigravity_plugin.py --check` -> `plugin (all): in sync (248 generated files, 8 harnesses)`, exit `0`
- **Plugin validate:** `agy plugin validate --strict harnesses/cognitive-lead-agy` -> `Validation passed` (`skills 27`, `agents 3`, `rules 1`, `hooks 1`, `mcpServers 8`), exit `0`
- **Docs sync:** `python3 scripts/check_docs_sync.py` -> `docs-sync: OK`, exit `0`
- **Push script:** `bash -n /tmp/cognitive-lead-push-release.sh && test -x /tmp/cognitive-lead-push-release.sh && ! grep -q "2>/dev/null" /tmp/cognitive-lead-push-release.sh && echo PUSH_SCRIPT_OK` -> `PUSH_SCRIPT_OK`, exit `0`. Script was not executed.
- **Targeted pytest:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_browser_mcp.py tests/test_zed_acp.py tests/test_prompt_sync.py tests/test_openui_skill.py tests/test_mcp_servers.py -q` -> `254 passed, 22 warnings in 31.53s`, exit `0`
- **Isolation suite:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q --ignore=tests/test_hybrid_graph.py --ignore=tests/test_jev_live.py` -> `1332 passed, 170 warnings in 163.08s`, exit `0`
- **Hybrid graph isolation:** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_hybrid_graph.py -q` -> `11 passed in 5.54s`, exit `0`
- **Jev live isolation:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_jev_live.py -q` -> `22 passed in 1.55s`, exit `0`
- **Markdown lint:** `lint_markdown` on `README.md`, `CHANGELOG.md`, and `docs/DECISIONS.md` -> each passed.
- **Prompt sync lint:** `lint_system_prompt_sync` -> `system-prompt.md is in sync`, with the same 2 pre-existing unactionable-skill warnings. Prompt fragments were not edited.
- **Prettier:** `npx prettier --write README.md CHANGELOG.md docs/DECISIONS.md` -> exit `0`. `CHANGELOG.md` and `docs/DECISIONS.md` were unchanged.
- **Task lint:** `lint_task_file` on `tasks/qa/504-release-v9-104-2-archive-milestone-28-and-memory-cleanup.md` -> passed.
- **Staging:** `custom_context_stage_and_inject_diff` staged `LLM.txt`, `README.md`, `.opencode/memory/workflows/global-install-upgrade.md`, `.opencode/memory/index.md`, `CHANGELOG.md`, `docs/DECISIONS.md`, and the QA task file. The four already-staged Task 504 files were whole-file restaged. No foreign file was present.
- **Hygiene before the final checkbox restage:** `git status --short` showed every Task 504 path staged. The only unstaged path was the QA task file after diff injection. `git diff --cached --name-only` included `LLM.txt` and `README.md`.
- **Final hygiene:** `git status --short` showed every Task 504 path staged with a clean worktree column, and `git diff --cached --name-only` listed only Task 504 paths, including `LLM.txt` and `README.md`. No untracked files. `lint_task_file` passed after the final checkbox update.

### QA Round 1 hotfix verification

- **RED (before editing `LLM.txt`):** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_zed_acp.py -k test_llm_txt_global_upgrade_workflow_shell_safety -q` -> `1 failed, 8 deselected in 0.37s`, exit `1` (recall id `59f9b45d0f3def15`).
- **Diagnostic note:** Initial post-edit targeted run hit `AssertionError: Block 0 missing strict mode` because `text.split("## Global Upgrade Workflow (Existing Installs)", 1)` matched the inline backtick reference on line 10 of `LLM.txt` instead of the heading at line 1013. Updated the test splits in `tests/test_zed_acp.py` to anchor on `"\n## Global Upgrade Workflow (Existing Installs)\n"` and `"\n## Agent Prompts\n"`.
- **GREEN (targeted):** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_zed_acp.py tests/test_browser_mcp.py tests/test_prompt_sync.py -q` -> `151 passed in 11.76s`, exit `0`.
- **Isolation suite:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q --ignore=tests/test_hybrid_graph.py --ignore=tests/test_jev_live.py` -> `1333 passed, 170 warnings in 137.66s (0:02:17)`, exit `0`.
- **Hybrid graph isolation:** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_hybrid_graph.py -q` -> `11 passed in 4.18s`, exit `0`.
- **Jev live isolation:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_jev_live.py -q` -> `22 passed in 1.53s`, exit `0`.
- **Coverage total:** `1333 + 11 + 22 = 1366` (1 new test added over Phase 5's `1365`).
- **Docs sync:** `python3 scripts/check_docs_sync.py` -> `docs-sync: OK`, exit `0`.
- **Prompt check:** `python3 scripts/prompt-build/assemble_system_prompt.py --check` -> `check: full prompt, manual prompt and 8 stage artifacts are current`, exit `0`.
- **Harness check:** `python3 scripts/build_antigravity_plugin.py --check` -> `plugin (all): in sync (248 generated files, 8 harnesses)`, exit `0`.

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded
- [x] Memory index rebuilt and shard count verified at 31
- [x] Milestone 28 summary written and completed tasks moved to `tasks/archive/`
- [x] Push script generated and syntax-checked without execution
- [x] Phase 5 `LLM.txt`, `README.md`, memory, changelog, and ADR updates verified
- [x] Phase 5 factual diff restaged while the task file stays in `tasks/qa/`

## Risk & Rollback

- **Risk:** Deleting a memory shard that a test or doc still names, or archiving a completed task before the milestone summary is complete.
- **Rollback plan:** Restore deleted shards and unreleased changelog text from git, move archived tasks back to `tasks/completed/`, and delete `docs/history/milestone-28-summary.md` plus `/tmp/cognitive-lead-push-release.sh`.

---

## Execution Log & Reasoning

Manual mode. `brain_turn` was not called. Hands did not run `git add`, `git commit`, `git tag`, `git push`, or `gh release create`, and did not execute `/tmp/cognitive-lead-push-release.sh`.

Assumption A1: Planner `schedule_tasks` live schema uses `assignments`, not the XML name `specs`. Called `assignments="504:3h:2026-12-25"`.
Assumption A2: Memory write tool is `store_memory` with `overwrite=true`, not `save_memory`.
Assumption A3: Live `prompts/fragments/personas/*.md` count is 7, not the XML note of 8 files. Memory refresh recorded 7.
Assumption A4: `claim_next` moved the file but left `**File:**` and `**Status:**` stale. Both headers were corrected to the in-progress path and `in-progress`.
Assumption A5: The prescribed brain-bridge full suite cannot import `pathspec`. Collecting interpreter is `uv run --offline --project mcp-context-server --with pytest`, plus `agent-client-protocol==0.12.1` so `tests/test_brain_viewer.py` imports.
Assumption A6: Single-process full suite still hits the known `server` module collision in `test_hybrid_graph.py` and `test_jev_live.py`. Those modules pass in isolation, and the remainder of the suite passed with both files ignored. No test named a deleted memory key, so no test edit was required.

Phase 1: Step 1.1 grep of `tests/`, `docs/`, `AGENTS.md`, and `LLM.txt` found historical `.opencode/memory` mentions only, and no pin of a deleted or renamed key. Deleted 9 obsolete shards, merged `plugin_policy_magic_compact_2026_10_02` plus `opencode_openchamber_versions_2026_11_02` into `opencode_config/opencode-v2-policy`, merged `stage-prompts-regenerate-every-release` into `release/release-workflow`, refreshed 10 active shards, and rebuilt the index. Shard count is 31.

Phase 2: Source distribution of the 33 completed tasks was manager 28, telegram 3, orchestrator 2. Wrote `docs/history/milestone-28-summary.md`, `git mv` archived `471`–`503`, and updated each `**File:**` header. Prepended `docs/DECISIONS.md` ADR-029. `tasks/completed/` markdown count is 0.

Phase 3: Rolled `[Unreleased]` into `## [9.104.2] - 2026-12-25`, merged the duplicate `### Fixed` sections, prepended the release changelog entry, and left `[Unreleased]` empty. `system-prompt.md` stayed at `9.104.2`. Wrote executable `/tmp/cognitive-lead-push-release.sh` and validated it with `bash -n`.

Phase 4: Release gates exited 0. Pytest evidence is recorded above, including the prescribed collection failure and the split coverage that passed every test. QA transition remains the last step. `custom_context_qa_transition` moved the file to `tasks/qa/` and updated `**File:**`, then staging failed because the listed `tasks/completed/` paths no longer exist after the already-staged renames. `**Status:**` was set to `qa`. Staging and diff injection continue through `custom_context_stage_and_inject_diff` with existing paths only.

Phase 5 Step 5.1 test-pin audit (`grep -rn "LLM\\.txt\\|README\\.md\\|global-install-upgrade\\|upstream-upgrade-dep-sync" tests/`):

- `tests/test_browser_mcp.py` `test_llm_txt_provisions_browser_server_before_starting_service_and_cursor_doc_lists_8`: first `mcp-browser-server`, first `npm install --no-package-lock`, and first `for s in lint context memory brain telegram planner browser; do` must all exist, and both earlier indexes must be less than the enable-loop index. The enable-loop string must not appear before the §7.5 browser copy and npm install. Later repeats in the upgrade runbook are safe because `str.find` uses the first match.
- `tests/test_zed_acp.py` `test_zed_acp_docs_and_llm_txt_sync`: `LLM.txt` must contain `acp-hands.sh`, `acp-opencode`, `acp-agy`, `acp-grok`, and `.config/zed/settings.json`.
- `tests/test_zed_acp.py` `test_final_repo_audit_single_source_and_lifecycle_docs`: `README.md` must contain `harnesses/`, `system-prompt.manual.md`, `acp-opencode`, `acp-agy`, `acp-grok`, `acp-cursor`, `acp-gemini`, `27`, `28`, `manual`, `automatic`, `LLM.txt`, `project-memory`, and `workflows/global-install-upgrade`.
- `tests/test_openui_skill.py`: `README.md` must contain the literal `` `openui` ``.
- `tests/test_tool_catalog_truth.py` scans root `README.md` for phantom tool tokens (`apply_patch`, `` `bash` tool ``, `@explore`, `@general`, `view_file`, `multiedit`, `str_replace_editor`, `create_file`, `openchamber_*`). Those tokens must stay absent.
- `tests/test_prompt_sync.py` matched only `tools/prompt-composer/README.md`, not a root `README.md` or `LLM.txt` contract.
- No test pins the body of `workflows/global-install-upgrade` or `workflows/upstream-upgrade-dep-sync`. `upstream-upgrade-dep-sync` still says the full refresh chain lives in `workflows/global-install-upgrade`. The restored shard will point executable commands at `LLM.txt` Path B and keep the standing invariants.

Assumption A7: `store_memory` live schema has no `tags` argument. Tags are written in the shard frontmatter, and `overwrite=true` replaces the existing key.

Phase 5: Rewrote `LLM.txt` into Path A fresh install and Path B global upgrade. Replaced the stale section 1 refresh chain, added telegram `codemode`, Cursor browser MCP allow and deny, Grok brain-profile sync, and OpenCode V2 wording. Added the 8-step upgrade runbook and a second agent prompt. Cleaned `README.md` Quick Start, workspace rows, structure counts, and documentation links. Restored `workflows/global-install-upgrade` through `store_memory` and rebuilt the index at 31 shards. Updated the Task 504 changelog bullet and ADR-029. No test file was edited. `AGENTS.md`, prompt fragments, system prompts, and `harnesses/` were not edited.

QA Round 1 hotfix: Fixed `V1`–`V5` in `LLM.txt` (`§5` and `U2` copy `zen-bridge/uv.lock` before `uv sync --frozen`; `U1` runs `assemble_system_prompt.py --stages` before `--check`; `U4` skips `system-prompt.manual.md` in an explicit `stale_prompt` loop; `U4`/`U5` guard all three `skill_dir` loops with `[ -d "$skill_dir" ] || continue`; `CLONED_TMP` `/tmp/cognitive-lead-hq` cleanup moved from `U6` to the end of `U8` after all diffs and health checks; `U7` and `U8` gate `mcp-telegram` on `mcp-telegram-server/main.py` and `U8` gates `:8110/api/health` on `is-active --quiet brain-viewer.service`). Added `test_llm_txt_global_upgrade_workflow_shell_safety` in `tests/test_zed_acp.py`, verified RED-then-GREEN, and anchored its heading split on newline boundaries so it matches the actual section heading rather than the inline reference at line 10. Task stays in `tasks/qa/`. No other files changed.

### Closure Approvals & Verdicts

- `2026-12-25T09:46:40+01:00` — External Brain `[QA Engineer]` Round 2: `VERDICT: QA_PASSED` (`V1`–`V5` verified closed; `1366` pytest cases green, `docs-sync: OK`, `bash -n` and live `U4` temp-dir test verified).
- `2026-12-25T09:47:31+01:00` — External Brain `[Code Reviewer]` Final Review: `PO_REVIEW_PENDING` (`0` blockers, `0` should-fix, `0` nits).
- `2026-12-25T09:49:41+01:00` — Manager PO Closure Approval: `Approved for closure`.
- `2026-12-25T11:21:39+01:00` — Manager standalone Hands-chat closure confirmation: `Approved for closure`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `8ecdb6e23ba552dc30683132dbd5cadd4d970af6`
<!-- END_GIT_DIFF -->

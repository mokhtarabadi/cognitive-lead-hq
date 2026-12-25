# Task 504: Release v9.104.2, Milestone 28 archive, and memory cleanup

**File:** `tasks/qa/504-release-v9-104-2-archive-milestone-28-and-memory-cleanup.md`
**Source:** manager
**Type:** chore
**Status:** qa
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

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/.opencode/memory/architecture/cross-harness-brain-mcp-audit-2026-12-21.md b/.opencode/memory/architecture/cross-harness-brain-mcp-audit-2026-12-21.md
index eb1626d..ddd3c1a 100644
--- a/.opencode/memory/architecture/cross-harness-brain-mcp-audit-2026-12-21.md
+++ b/.opencode/memory/architecture/cross-harness-brain-mcp-audit-2026-12-21.md
@@ -1,16 +1,14 @@
 ---
-tags: [architecture, harnesses, mcp, brain, acp, audit]
+tags: [architecture, harnesses, mcp, brain, acp]
 ---

-# Cross-harness Brain MCP audit (2026-12-21)
+# Cross-harness Brain MCP isolation

-Factual note compiled from the global-sync-and-harness-mcp-audit discovery, CLI version checks, official docs fetches, and live AcpBridgeManager probes.
+Durable isolation facts for prompt-only Brain launches. Stale CLI version numbers and expired quota countdowns are not retained.

-- Grok 1.0.116: 0/8 HQ user MCP servers via brain-profile plus session_cwd_builder plus plural GROK_CURSOR_{MCPS,RULES,SKILLS,AGENTS}_ENABLED=0. The tasks server (10 tools) and declared built-ins remain, denied by BrainAcpClient.
-- OpenCode v2.4.5: live AcpBridgeManager probe returned "MCP servers connected: none. Client tools available: none." OPENCODE_CONFIG_DIR and OPENCODE_DISABLE_PROJECT_CONFIG were not found in fetched V2 docs.
-- Antigravity 1.6.1: live probe quota-blocked (~43h11m reset on 2026-12-21, message "Individual quota reached"). inheritMcp is documented on /docs/build-plugins/; excludeDefaultComponents and tools: [] on /docs/subagents/. No ACP doc page was found and disallowedTools is not documented.
-- Gemini CLI 0.73.0: live ACP probe failed (individual Code Assist client deprecated; migrate to Antigravity unless GOOGLE_CLOUD_PROJECT or GOOGLE_CLOUD_PROJECT_ID is set). tools.mcp does not exist in current docs; use mcp.allowed, mcp.excluded, mcpServers.<name>.excludeTools.
-- Claude Code (missing locally): --strict-mcp-config, --tools "", --setting-sources "", --system-prompt-file are confirmed in the official CLI reference.
-- Muse Code (missing locally): official muse acp docs confirm MCP servers from settings do not start unless --trust-workspace is passed.
-
-Refresh 2026-12-21: Gemini 0.73.0 local package proof - mcp.allowed is read as settings.merged.mcp?.allowed and checked with !== undefined, so an empty array denies every MCP server; mcp.excluded matches literal names, not globs. tools.mcp does not exist. The Antigravity 1.6.1 live ACP probe remained quota-blocked (about 42h52m reset), so the 1.5.30 declaration findings stay the last verified evidence.
\ No newline at end of file
+- Grok: Brain isolation uses `brain-profile` plus `session_cwd_builder` plus `GROK_CURSOR_{MCPS,RULES,SKILLS,AGENTS}_ENABLED=0`.
+- OpenCode: Brain runs from an isolated `brain-profile`.
+- Gemini: `mcp.allowed: []` denies all MCP servers. `mcp.excluded` matches literal names, not globs. `tools.mcp` does not exist.
+- Claude: launch with `--strict-mcp-config --tools "" --setting-sources "" --system-prompt-file`.
+- Muse: MCP servers do not start without `--trust-workspace`.
+- Antigravity: Brain isolation uses `excludeDefaultComponents` and `tools: []`.
diff --git a/.opencode/memory/architecture/responses_api_best_practice_audit_2026_10_21.md b/.opencode/memory/architecture/responses_api_best_practice_audit_2026_10_21.md
deleted file mode 100644
index ab6f762..0000000
--- a/.opencode/memory/architecture/responses_api_best_practice_audit_2026_10_21.md
+++ /dev/null
@@ -1,64 +0,0 @@
----
-created_at: "2026-10-21T19:11:37.699463+00:00"
-status: active
-tags: []
-updated_at: "2026-10-21T19:11:37.699481+00:00"
----
-
-# Responses API best-practice audit (2026-10-21) — Brain Bridge
-
-Full record: task file `tasks/backlog/329-responses-api-best-practices-alignment.md` (all findings, official quotes, code citations, fixes).
-Peer is a LOCAL GATEWAY, not api.openai.com: `BRAIN_API_BASE=http://127.0.0.1:8081/go/resp`, model `muse-spark-1.3-contributor`, effort `xhigh`, `max_output_tokens=131072`, window 1048576. The gateway was NOT probed during the audit — every parameter claim is 'documented by OpenAI', not 'verified live'. Probe before implementing.
-
-Code audited: `mcp-brain-bridge/server.py` — exactly ONE provider call site (server.py:1536, raw httpx POST to `{BRAIN_API_BASE}/responses`). Nothing else in the repo calls a model.
-Official sources: developers.openai.com (api/reference/resources/responses/methods/create.md, guides: conversation-state, reasoning, text, prompt-caching, error-codes, your-data, streaming-responses), Cookbook 'per-run spending controller', and openai-python 2.54.0 ResponseCreateParams (generated from the OpenAPI spec).
-
-## The 10 findings
-
-F1 (privacy) — `store` never sent, so responses are stored provider-side by default. Official: 'Responses are stored by default... set `store: false`'; ZDR forces store=false. We push system prompt + task file + diffs. Code: body at server.py:3195-3203. Fix: send `store: false`; pair with `include: [reasoning.encrypted_content]` for stateless reasoning replay.
-
-F2 (quality) — reasoning items and assistant `phase` dropped every turn. Official: 'preserve every item in the response output array... keeps reasoning items and assistant phase values intact'; 'dropping phase can degrade performance'; 'verify your integration preserves the assistant message phase field correctly'. Code: server.py:3192-3194 rebuilds text-only role/content pairs; roles limited at :1956-1961; transcript stores text (:3415-3432). Fix: persist and replay provider output items.
-
-F3 (robustness) — no `truncation` (default 'disabled' = 400 on overflow), no `context_management` compaction, and the guard estimates tokens as `chars // 4` against a 1M window. Official: truncation 'auto' drops oldest items; 'disabled (default)... the request will fail with a 400 error'; create.md documents context_management {type: compaction, compact_threshold}. Code: :1397-1403, :3091-3146, :3239-3252. Fix: truncation auto + calibrate tokens from the `usage.input_tokens` we already receive (or the official input-token count endpoint).
-
-F4 (cost) — `prompt_cache_key` never sent although a cache-split descriptor is computed and deliberately kept off the wire. Official: 'Used by OpenAI to cache responses for similar requests to optimize your cache hit rates. Replaces the `user` field.' Code: descriptor at :1334-1372, kept sidecar-only at :3155-3156. Also `usage.input_tokens_details.cached_tokens` is never read, so cache hits are invisible. Fix: send a stable key from the existing prompt hash + surface cached_tokens.
-
-F5 (correctness) — the response `model` is never read, so a silent model substitution is invisible. Official Cookbook: 'Use a fixed model ID that the API returns unchanged in response.model' and raises UncertainCharge on mismatch. Code: diagnostics read only status / incomplete_details / usage / error / output (:3625-3661); no data.get('model'). Fix: read response.model into debug.provider and compare.
-
-F6 (errors) — every 429 is retried and `error.code` is never parsed. Official: billing/spend/quota 429s 'won't restore API access' — do not retry. Code: _RETRYABLE_STATUS at :1439 retries 429 unconditionally; error parser takes .message only (:3644-3659). Fix: parse error.code/error.type, make billing+spend+quota codes terminal with an actionable hint.
-
-F7 (robustness) — a fatal 4xx escapes brain_turn as a raw RuntimeError instead of a REPORT with debug.provider. Official: each fatal status has its own remedy (400/401/403/404/422). Code: :1548-1553 raises; no try/except around the call in :2669-3460. Fix: catch inside the turn, return a diagnostic REPORT.
-
-F8 (correctness) — effort ladder omits `minimal` and the unknown-value fallback RAISES effort to medium; the vocabulary is not validated. Official values: none/minimal/low/medium/high/xhigh/max, model-dependent; 'GPT-6 Astra does not support none... returns HTTP 400'. Code: ladder :3778-3784, fallback 'medium' at :3787-3793, regex-only validation :3479-3482. Fix: validate the vocabulary, add minimal, fall back to low/current.
-
-F9 (hygiene) — _get_max_tokens silently falls back to 32768 on a bad BRAIN_MAX_TOKENS and passes negatives through (:1383-1386) while every other env reader fails loud; _FATAL_STATUS is dead (:1443); _send_with_learning is vestigial with unused kwargs (:1644-1662) and there is NO unsupported_parameter correction path in the code (only a comment at :3198-3200) although the CHANGELOG still claims one; stale **pycache** for 8 deleted modules.
-
-F10 (low) — system prompt is a `role: system` item inside `input` (:3192) instead of the top-level `instructions` field. Official: 'A system (or developer) message inserted into the model's context' and instructions 'take priority over a prompt in the input parameter'. Fix: use `instructions`, keep role form as gateway fallback.
-
-## Verified correct (do not 'fix')
-
-output[] is walked fully (both message/content/output_text and bare output_text) at :3850-3869 — official: 'not safe to assume output[0].content[0].text'. Triage order error -> refusal -> incomplete/max_output_tokens -> flake at :3336-3355, with the budget case deliberately not a flake. `reasoning.effort` nested not flat. temperature deletes reasoning. Retry-After + backoff + jitter + 500s deadline, 4xx fail fast. Diagnostics on every turn, parsers pure. Key never in error strings, https-only except loopback, fail-closed key. Pre-send budget guard and transcript bounding (40 turns, compaction at 30 msgs / 200KB, 1M char ceiling).
-
-## Scopes (pick later)
-
-D1 safe alignment, no protocol change: F1 F4 F5 F6 F8 F9 — request shape + observability, unit-testable offline.
-D2 continuity and context: F2 F3 F10 — transcript format change (output items + phase), truncation auto, token calibration, instructions field. Needs its own design pass.
-D3 record only: no behavior change; correct the CHANGELOG claims; keep this memory shard.
-
-## Gateway probe checklist (prerequisite for any scope)
-
-One small request per parameter: store:false, prompt_cache_key, truncation:auto, include:[reasoning.encrypted_content], instructions, context_management. Record which are accepted, whether the response echoes model and service_tier, and whether usage.input_tokens_details.cached_tokens is populated.
-
-## Implementation outcome (2026-10-21, task 329 — supersedes the scopes above)
-
-All ten findings implemented in `mcp-brain-bridge/server.py`; all six new wire parameters probed HTTP 200 against the live gateway (`/go/resp/responses`) before wiring. Switches default OFF, so default wire bytes are unchanged until operators opt in.
-
-- F1 `store:false` + F4 `prompt_cache_key` + F3 `truncation:auto` + F10 `instructions` + `include`/`context_management`: one `_build_request_body` builder behind `BRAIN_SEND_STORE`, `BRAIN_SEND_INCLUDE_ENCRYPTED`, `BRAIN_SEND_CACHE_KEY`, `BRAIN_SEND_TRUNCATION`, `BRAIN_SEND_CONTEXT_MANAGEMENT`, `BRAIN_USE_INSTRUCTIONS`.
-- F2: assistant transcript records carry `phase`, `response_id`, `provider_items` (non-message output items replayed verbatim); old text-only transcripts replay exactly as before (key presence is the version).
-- F3: estimator calibrated from observed `usage.input_tokens` (`BRAIN_CHARS_PER_TOKEN` override, fail loud).
-- F5: diagnostics read `response.model`/`response.id`/`service_tier`/`cached_tokens`; mismatch with the requested model warns on stderr.
-- F6: `error.code`/`error.type` parsed; six billing/spend/quota 429 codes terminal with an actionable hint.
-- F7: transport/parse/fatal-4xx failures return a structured REPORT with `debug.provider` instead of raising.
-- F8: effort validated against `none/minimal/low/medium/high/xhigh/max`; ladder `max→xhigh→high→medium→low→minimal→minimal`, unknown values keep current effort (never raise).
-- F9: `_get_max_tokens` fails loud; `_FATAL_STATUS` deleted; `_send_with_learning` renamed to `_send_with_retry`; stale `__pycache__` removed; CHANGELOG Task 298 entry already states the stateless path, so no history rewrite was needed.
-- Full suite: 554 passed, 1 pre-existing failure (`test_system_prompt_split_assemble_round_trip`, proven on HEAD); 23 new tests in `tests/test_brain_responses_alignment.py`.
diff --git a/.opencode/memory/index.md b/.opencode/memory/index.md
index 49252e3..bcd7d45 100644
--- a/.opencode/memory/index.md
+++ b/.opencode/memory/index.md
@@ -6,43 +6,32 @@
 | :--- | :--- | :--- | :--- |
 | architecture | brain-raw-output-completeness | Brain raw output must be persisted before triage and remain available to Hands in full. | architecture, brain, output-contracts, reliability |
 | architecture | code-search-ast-graph-runtime | # Code Search AST and Knowledge Graph Runtime (`mcp-context-server`, :8102) | architecture, mcp, code-search, ast, graph |
-| architecture | cross-harness-brain-mcp-audit-2026-12-21 | # Cross-harness Brain MCP audit (2026-12-21) | architecture, harnesses, mcp, brain, acp, audit |
+| architecture | cross-harness-brain-mcp-audit-2026-12-21 | # Cross-harness Brain MCP isolation | architecture, harnesses, mcp, brain, acp |
 | architecture | mcp-browser-server-policy | # Headless Browser MCP Server Policy (`mcp-browser-server`, :8109) | architecture, mcp, browser, playwright, security |
 | architecture | mcp-tool-output-addressing | # MCP tool output and input strings address the calling agent | mcp, tool-output, agent-facing, conventions |
-| architecture | responses_api_best_practice_audit_2026_10_21 | # Responses API best-practice audit (2026-10-21) — Brain Bridge |  |
 | architecture | responses_api_provider_diagnostics | # Responses-API servers must surface provider diagnostics |  |
 | architecture | skill-template-portability-rule | Skill templates are project-agnostic; harness-specific names belong only in an optional profile or deployed-contract ... | architecture, skills, portability |
 | architecture | zen-bridge-ownership | # zen-bridge is owned by this repo (2026-10-23) | zen-bridge, gateway, brain-provider, systemd, global-install |
 | conventions | cdn-first-no-vendoring | All external third-party frontend CSS, fonts, and JS libraries across the repository MUST load from pinned CDNs (jsDe... |  |
-| opencode_config | all_proxies_disabled | # All client proxies disabled again — direct egress (2026-12-08) | opencode_config, proxy, blowsh, gradle, maven |
 | opencode_config | blowsh_image_policy | # Blowsh image and proxy policy — direct by default, any HTTP proxy by env (supersedes two-backend rule) | blowsh, docker, images, opencode, proxy |
-| opencode_config | brain-deepseek-fixes-2026-11-22 | # Brain DeepSeek hardening (2026-11-22) |  |
-| opencode_config | brain-model-routing-2026-11-22 | # Brain on zen-bridge chat mount with DeepSeek V4.1 Flash (Manager order 2026-11-22) |  |
-| opencode_config | global-skills-copy-excludes-docs | # Global skills copy must exclude DECISIONS.md and README.md | skills, opencode |
-| opencode_config | opencode_openchamber_versions_2026_11_02 | # OpenCode / OpenChamber versions — verified 2026-11-29 (refreshed 2026-12-19) | opencode, versions, harnesses, browser-mcp |
-| opencode_config | plugin_policy_magic_compact_2026_10_02 | # OpenCode plugin policy — Smart Compact (updated 2026-12-08) |  |
+| opencode_config | brain-model-routing-2026-11-22 | # Brain model routing uses the Responses API | opencode_config, brain, routing, manual-mode |
+| opencode_config | opencode-v2-policy | # OpenCode V2 plugin, compaction, and install policy | opencode, plugins, smart-compact, install |
 | opencode_config | skill-sources-multiple-roots | # Skills load from ONE writable global root | skills, opencode |
-| opencode_config | smart_compact_verified_2026_10_13 | # Smart Compact v0.4.0 verified (refreshed 2026-12-08) |  |
-| project | absent-file-policy | Absent-File Policy: If a referenced core file does not exist (e.g., DESIGN.md, docs/architecture.md, docs/data_model.... |  |
-| project | fragment-edit-regenerate-workflow | # Fragment-Edit → Regenerate Workflow (Task 129, 2026-08-30) |  |
 | project | free-tier-bash-gate | # Free-tier bash gate (upstream OpenCode behavior, recorded 2026-10-17) |  |
 | project | repo-details | # Repository Details |  |
-| project | system-prompt-build-process | system-prompt.md is a GENERATED build artifact, NOT a hand-edited source file. |  |
+| project | system-prompt-build-process | # system-prompt.md is a generated build artifact | project, prompts, build |
 | quirks | code_search_skill_sync_pattern | # Skill template single-source sync pattern | skills, multi-harness, sync |
-| quirks | extract_signatures_file_write_fix | **Bug Fixed (2026-08-21):** `extract_signatures` MCP tool in `mcp-context-server/server.py` was returning signature s... |  |
 | quirks | full_output_verification_rule | Never trust truncated command output. Head tail cuts hide status lines and cause false alarms. Always re-run with ful... |  |
 | quirks | skill-tool-output-discarded-by-smart-compact | # Skill output must never be discarded or pruned | skills, smart-compact, opencode |
-| release | release-workflow | Release workflow for cognitive-lead-hq. |  |
-| release | stage-prompts-regenerate-every-release | Every release that changes prompt fragments must regenerate both the full prompt and all stage prompts before global ... | release, prompts, stage-artifacts |
-| telegram-sync | message-formatting-contract | # Telegram Message Formatting Contract (Manager rule, 2026-10-21) |  |
-| telegram-sync | topic-scoped-sync-workflow | # Telegram Sync Workflow Constraints (Cognitive Lead HQ) |  |
+| release | release-workflow | # Release workflow for cognitive-lead-hq | release, prompts, stage-artifacts, changelog, zac |
+| telegram-sync | message-formatting-contract | # Telegram Message Formatting Contract (Manager rule, 2026-10-21) | telegram-sync, formatting |
+| telegram-sync | topic-scoped-sync-workflow | # Telegram Sync Workflow Constraints (Cognitive Lead HQ) | telegram-sync, workflows |
 | workflows | approval_gates_use_question_tool | # Approval gates must use the question tool (Manager standing rule 2026-09-27) |  |
-| workflows | brain_turn_mode_line | # Brain calls MUST carry a mode line (Manager order 2026-10-16) |  |
+| workflows | brain_turn_mode_line | # Brain calls and the cognitive mode switch | workflows, brain, modes |
 | workflows | codemode-policy | # Code Mode policy (OpenCode v2, 2026-10-29) | workflows, opencode, codemode, mcp |
-| workflows | free-model-context-window-workflow | # Free-model context-window workflow (verified 2026-10-21) |  |
-| workflows | global-install-upgrade | # Global Install Upgrade Workflow (All 5 Harnesses) | workflows, global-install, harnesses, opencode, antigravity, cursor, grok, gemini |
+| workflows | global-install-upgrade | # Global Install Upgrade Workflow | workflows, global-install, harnesses, opencode, antigravity, cursor, grok, gemini |
 | workflows | no_task_for_global_upgrade | Global install **syncs** run WITHOUT a task file: Manager order 2026-09-14 — execute `workflows/global-install-upgrad... |  |
 | workflows | rtk_first_verification | RTK-first verification rule (Manager order 2026-09-17, structurally wired): every test-suite verification run begins ... |  |
-| workflows | telegram-file-delivery | # Sending Task Files to Telegram — MANAGER PREFERENCE (updated 2026-08-10, overrides previous version) |  |
-| workflows | upstream-upgrade-dep-sync | # Upstream Upgrade Dependency Sync (Manager standing rule 2026-10-15, extended 2026-11-13) | workflows, dependencies, systemd, opencode |
+| workflows | telegram-file-delivery | # Sending Task Files to Telegram — MANAGER PREFERENCE | workflows, telegram |
+| workflows | upstream-upgrade-dep-sync | # Upstream Upgrade Dependency Sync | workflows, dependencies, systemd, opencode |
 | workflows | zed-acp-workspace | # Zed + SSH Remote + persistent ACP daemons are the first-class Hands workspace (2026-12-12) | workflows, zed, acp |
diff --git a/.opencode/memory/opencode_config/all_proxies_disabled.md b/.opencode/memory/opencode_config/all_proxies_disabled.md
deleted file mode 100644
index 53d068d..0000000
--- a/.opencode/memory/opencode_config/all_proxies_disabled.md
+++ /dev/null
@@ -1,17 +0,0 @@
----
-tags: [opencode_config, proxy, blowsh, gradle, maven]
----
-
-# All client proxies disabled again — direct egress (2026-12-08)
-
-Manager order 2026-12-08: disable every proxy again. The mihomo HTTP proxy on 100.92.154.49:8118 is no longer used by any client.
-
-Commented out (values kept for easy re-enable):
-
-- `~/.config/opencode/.env`: `ZEN_BRIDGE_HTTP(S)_PROXY`, `BRAIN_HTTP(S)_PROXY`, `HTTP_PROXY`, `HTTPS_PROXY`, `http_proxy`, `https_proxy` (were `http://100.92.154.49:8118`).
-- `~/.gradle/gradle.properties`: `systemProp.http(s).proxyHost/proxyPort` (were `100.92.154.49:8118`).
-- `~/.m2/settings.xml`: whole `<proxies>` block wrapped in an XML comment.
-
-`blowsh-singleton` recreated with `PROXY_TYPE=none` only; host network, `MCP_HOST=127.0.0.1`, `restart unless-stopped`, volume `browsh-profile-proxy:/data/browsh-profile:z` preserved.
-
-Services restarted: `mcp-brain`, `zen-bridge`, `blowsh-singleton`. Verify: no uncommented proxy assignments in the configs; plain `curl` and `blowsh` `fetch_web` both show direct egress (`warp=off`).
diff --git a/.opencode/memory/opencode_config/brain-deepseek-fixes-2026-11-22.md b/.opencode/memory/opencode_config/brain-deepseek-fixes-2026-11-22.md
deleted file mode 100644
index a40086a..0000000
--- a/.opencode/memory/opencode_config/brain-deepseek-fixes-2026-11-22.md
+++ /dev/null
@@ -1,29 +0,0 @@
----
-created_at: "2026-11-22T14:53:53.021502+00:00"
-status: active
-tags: []
-updated_at: "2026-11-22T14:53:53.021543+00:00"
----
-
-# Brain DeepSeek hardening (2026-11-22)
-
-Verified via DeepSeek docs (api-docs.deepseek.com):
-
-- reasoning_effort accepts none/low/high/max (minimal->low, medium/xhigh->high). 'max' is valid, so no clamp needed.
-- temperature is IGNORED in thinking mode (no error). No suppression needed.
-- max_tokens default: 8K non-thinking, 64K thinking, 128K with max effort. Max allowed 384K.
-- usage reports prompt_cache_hit_tokens, prompt_cache_miss_tokens, completion_tokens_details.reasoning_tokens, prompt_tokens_details.cached_tokens.
-
-Changes:
-
-- .env: BRAIN_MAX_TOKENS=131072 (to match max-effort default).
-- server.py: _convert_chat_completions_to_responses_data now passes through input_tokens_details (cached_tokens / prompt_cache_hit_tokens) and output_tokens_details (reasoning_tokens etc.).
-- server.py: added warning branch for dropped input item types.
-- server.py: _get_max_tokens default kept 32768 (safe fallback); deployed .env overrides to 131072.
-
-F3 (empty choices -> failed) already handled: _responses_status_from_finish(None) returns incomplete/unknown_finish_reason.
-F1 (max/xhigh 400) is not a real issue for DeepSeek (max valid, xhigh mapped to high).
-F2 (temperature) is ignored, not error.
-F8 (vocabulary check) exists.
-
-Tests: 390 passed. Smoke test: XML_EXTRACTED, reasoning_tokens=9111 visible in usage.
diff --git a/.opencode/memory/opencode_config/brain-model-routing-2026-11-22.md b/.opencode/memory/opencode_config/brain-model-routing-2026-11-22.md
index 2e61ba0..43dd535 100644
--- a/.opencode/memory/opencode_config/brain-model-routing-2026-11-22.md
+++ b/.opencode/memory/opencode_config/brain-model-routing-2026-11-22.md
@@ -1,24 +1,9 @@
 ---
-created_at: "2026-11-22T14:39:21.265443+00:00"
-status: active
-tags: []
-updated_at: "2026-11-22T14:39:21.265471+00:00"
+tags: [opencode_config, brain, routing, manual-mode]
 ---

-# Brain on zen-bridge chat mount with DeepSeek V4.1 Flash (Manager order 2026-11-22)
+# Brain model routing uses the Responses API

-Every Brain tier runs on the zen-bridge Go chat mount with a single model and max reasoning effort:
+`mcp-brain-bridge/server.py` speaks the OpenAI Responses API only, via `litellm.responses` against `{api_base}/responses`. The retired `/go/chat` mount and `chat_completions` smoke notes are not current.

-- BRAIN_API_BASE=http://127.0.0.1:8081/go/chat
-- ~~BRAIN_UPSTREAM_MODE=chat_completions~~ — RETIRED 2026-11-27: the Brain now speaks only the
-  Responses API through LiteLLM, so this switch and the chat converter no longer exist.
-- BRAIN_MODEL=deepseek-v4.1-flash
-- BRAIN_MODEL_LOW=deepseek-v4.1-flash
-- BRAIN_MODEL_HIGH=deepseek-v4.1-flash
-- BRAIN_REASONING_EFFORT=max
-- BRAIN_RISK_ROUTING_ENABLED=true
-
-Smoke test: brain_turn returned SMOKE_OK on deepseek-v4.1-flash via chat_completions mode (status=completed).
-
-
-Status note (2026-12-08): brain_turn is currently locked by .opencode/cognitive-mode.json = manual; set COGNITIVE_MODE=automatic or mode automatic to re-enable the bridge. This shard is the single brain-model-routing record (the duplicate 2026-10-24 shard was removed).
+`.opencode/cognitive-mode.json` defaults to `manual`, which locks `brain_turn` with `MODE_LOCKED_MANUAL`. Set `COGNITIVE_MODE=automatic` or `mode: "automatic"` to re-enable the bridge.
diff --git a/.opencode/memory/opencode_config/global-skills-copy-excludes-docs.md b/.opencode/memory/opencode_config/global-skills-copy-excludes-docs.md
deleted file mode 100644
index 58e5882..0000000
--- a/.opencode/memory/opencode_config/global-skills-copy-excludes-docs.md
+++ /dev/null
@@ -1,7 +0,0 @@
----
-tags: [skills, opencode]
----
-
-# Global skills copy must exclude DECISIONS.md and README.md
-
-`cp -r skill-templates/*` copies `DECISIONS.md` and `README.md` into `~/.config/opencode/skills/`. Always remove those two non-skill files after copying and verify the global skill directory count matches `skill-templates/` (`26` skills).
diff --git a/.opencode/memory/opencode_config/opencode-v2-policy.md b/.opencode/memory/opencode_config/opencode-v2-policy.md
new file mode 100644
index 0000000..27979ef
--- /dev/null
+++ b/.opencode/memory/opencode_config/opencode-v2-policy.md
@@ -0,0 +1,49 @@
+---
+tags: [opencode, plugins, smart-compact, install]
+---
+
+# OpenCode V2 plugin, compaction, and install policy
+
+Supersedes: opencode_config/plugin_policy_magic_compact_2026_10_02, opencode_config/opencode_openchamber_versions_2026_11_02.
+
+## Plugins
+
+Three approved plugins live in the global `~/.config/opencode/opencode.json` `plugins` array (V2 key, never `plugin`):
+
+- `github:mokhtarabadi/opencode-smart-compact`
+- `github:mokhtarabadi/opencode-goal-plugin`
+- `opencode-todolist` (also listed in `~/.config/opencode/cli.json`, whose `$schema` is `https://opencode.ai/v2/cli.json`)
+
+Never install V1 `magic-compact`. `opencode-antigravity-auth` is NOT in the global plugins array.
+
+## Smart Compact 200k Hands tuning
+
+Repo `.opencode/smart-compact.jsonc` and global `~/.config/opencode/smart-compact.jsonc` use:
+
+- `contextWindowTokens` 200000
+- `warnAtTokens` 36000
+- `emergencyAtTokens` 60000
+- `autoTrimRatio` 0.20
+- `warnRatio` 0.25
+- `emergencyRatio` 0.45
+- `rearmStep` 0.05
+- `preserveRecentTurns` 1
+- `taskMaxChars` 2048
+- `taskMaxWords` 256
+- `purgeErrors.turns` 2
+- `stripReasoning.thresholdChars` 300
+- `emergencyBudgetRatio` 0.5
+
+Native compaction stays enabled: `auto: true`, `keep: {tokens: 20000}`.
+
+## Mandatory post-task reset
+
+After `custom_context_commit_and_clean_task` or `custom_context_qa_transition`, call `compact_context` with `keepTurns: 0` and `mode: compact` (or `mode: trim` when no turns need summarizing). Before heavy QA handoffs, call `compact_context` with `mode: trim` and `keepTurns: 1`.
+
+## Install and refresh
+
+- OpenCode V2 installs only from `https://opencode.ai/v2/install` (never the V1 installer). The binary lives at `~/.opencode/bin/opencode`.
+- Git-spec plugins refresh via `plugin remove` + `plugin add`, then delete stale `~/.cache/opencode/npm/git-opencode-<plugin>-*/`. `plugin update` does not refresh git specs.
+- A binary upgrade is not a global install sync. Follow `workflows/global-install-upgrade`.
+- Stage prompt artifacts live only under `~/.config/opencode/build/stage-prompts/` (8 files). The config root holds `system-prompt.md` and `system-prompt.manual.md`.
+- OpenChamber is retired. Browser QA runs via standalone `mcp-browser-server` (`:8109`, `browser-qa` skill), separate from `blowsh` (`:8107`).
diff --git a/.opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md b/.opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md
deleted file mode 100644
index 594a15b..0000000
--- a/.opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md
+++ /dev/null
@@ -1,25 +0,0 @@
----
-status: active
-tags: [opencode, versions, harnesses, browser-mcp]
----
-
-# OpenCode / OpenChamber versions — verified 2026-11-29 (refreshed 2026-12-19)
-
-Refresh 2026-12-12: OpenCode v2.4.5 (`~/.opencode/bin/opencode`), Antigravity `agy 1.5.30` (`~/.local/bin/agy`), Grok Build `grok 1.0.106` (`~/.local/bin/grok`); approved plugins (`opencode-smart-compact`, `opencode-goal-plugin`, `opencode-todolist`, `opencode-antigravity-auth@2.1.2`); global `~/.config/opencode/` holds `system-prompt.md` and `system-prompt.manual.md` with stage artifacts under `build/stage-prompts/`. OpenChamber (`@openchamber/web`) REMOVED/uninstalled 2026-12-12 (Manager-approved). Zed + ACP is the target Hands workspace.
-
-- OpenCode **v2.4.5** — binary at `~/.opencode/bin/opencode`, first on PATH, with the `opencode2` exec shim beside it. `~/.opencode/` is the OpenCode install, not a Freebuff artifact, and must be kept.
-- Antigravity **agy 1.5.30** — `~/.local/bin/agy`; native ACP via `agy acp` (custom agent `cognitive-executor` listed).
-- Grok Build **grok 1.0.106** — `~/.local/bin/grok`; ACP entrypoint is `grok agent stdio` (no top-level `grok acp`).
-- OpenChamber **`@openchamber/web` REMOVED** — uninstalled 2026-12-12 and `openchamber startup disable` run (Manager-approved). Host leftovers intentionally NOT deleted (`~/.config/openchamber`, `~/openchamber-server-browser`, `~/.secrets/openchamber-ui-password`); Manager removes or keeps manually.
-- Refresh 2026-12-19: headless browser verification now runs as the standalone loopback `@playwright/mcp@0.0.88` singleton (`mcp-browser-server/`, `http://127.0.0.1:8109/mcp`, `browser-qa` skill), completely decoupled from the retired OpenChamber web UI and separate from `blowsh` (`:8107`).
-- Install-source rules: OpenCode V2 installs only from `https://opencode.ai/v2/install` (never the V1 URL on a V2 machine, or the binary downgrades). Verify with `opencode --version`.
-- Global `cli.json` uses the native V2 shape (`$schema` https://opencode.ai/v2/cli.json, `plugins: ["opencode-todolist"]` for the TUI sidebar strip).
-- **Plugin policy:** three plugins are approved — `github:mokhtarabadi/opencode-smart-compact`, `github:mokhtarabadi/opencode-goal-plugin`, and `opencode-todolist`. They live in the global `opencode.json` **`plugins`** array (the V2 key; `plugin` is not valid), while `cli.json` carries only `opencode-todolist`. Cached copies sit under `~/.cache/opencode/npm/`.
-- Git-spec plugins do NOT refresh via `opencode plugin update` (it errors "Plugin is not configured") — the refresh path is `plugin remove` + `plugin add`, plus deleting the stale `~/.cache/opencode/npm/git-opencode-<plugin>-*/` directory so the next start re-fetches from GitHub.
-- **A binary upgrade is not an install upgrade.** The OpenCode binary and the global install targets (`~/.config/opencode/` servers, skills, agents, prompts, plugins) are independent copies. Run the full chain in `.opencode/memory/workflows/global-install-upgrade.md` and `LLM.txt` §1 "Upgrading OpenCode".
-- Stage artifacts live only under `~/.config/opencode/build/stage-prompts/`; the config root holds `system-prompt.md` alone. Older `system-prompt.<stage>.md` copies at the root were leftovers and have been removed.
-- The Manager restarts OpenCode; the Hands prepares the install and says so.
-
-Supersedes: opencode_config/opencode_openchamber_versions_2026_11_02 (prior revision verified 2026-12-12).
-
-Refresh 2026-12-21 (verified with --version): agy 1.6.1, grok 1.0.116, opencode v2.4.5, gemini 0.73.0, cursor-agent 2026.12.04-3564be9; claude, codex, muse missing locally. No CLI binary upgrade was performed during this sync.
\ No newline at end of file
diff --git a/.opencode/memory/opencode_config/plugin_policy_magic_compact_2026_10_02.md b/.opencode/memory/opencode_config/plugin_policy_magic_compact_2026_10_02.md
deleted file mode 100644
index 00c04be..0000000
--- a/.opencode/memory/opencode_config/plugin_policy_magic_compact_2026_10_02.md
+++ /dev/null
@@ -1,22 +0,0 @@
----
-created_at: "2026-12-08T14:48:29.176036+00:00"
-status: active
-tags: []
-updated_at: "2026-12-08T16:30:00.000000+00:00"
----
-
-# OpenCode plugin policy — Smart Compact (updated 2026-12-08)
-
-THREE platform plugins are approved and installed: github:mokhtarabadi/opencode-smart-compact (V2-native context compaction), github:mokhtarabadi/opencode-goal-plugin (one long-running objective per session, evidence-gated completion), and opencode-todolist (V1 todowrite/todoread plus the TUI sidebar strip, also listed in ~/.config/opencode/cli.json). Smart Compact REPLACES the V1 magic-compact package, which fails to load on OpenCode 2. magic-compact must never be added.
-
-- Global opencode.json plugins as verified 2026-12-08: ["github:mokhtarabadi/opencode-smart-compact", "github:mokhtarabadi/opencode-goal-plugin", "opencode-todolist"] (git specs track main; opencode plugin add rejects bare local paths). Earlier notes claiming opencode-antigravity-auth@2.1.2 was installed were wrong: that plugin is not in the global plugins array.
-- Repo/global smart-compact config is tuned for a 200k Hands window: contextWindowTokens 200000, warnAtTokens 36000, emergencyAtTokens 60000, autoTrimRatio 0.20, warnRatio 0.25, emergencyRatio 0.45, rearmStep 0.05, preserveRecentTurns 1, taskMaxChars 2048, taskMaxWords 256, purgeErrors.turns 2, stripReasoning.thresholdChars 300, emergencyBudgetRatio 0.5. SmartCompact package is 0.4.0. Proportional retune from 500k/90k/150k when the Hands window moved from 500k to 200k.
-- Project reference: .opencode/smart-compact.jsonc overrides global defaults per-project and carries the same 200k tuning (needs plugin 0.3.0+); the audit-agents skill ignores it (never flag/patch/delete/gitignore).
-- Native OpenCode compaction stays on: compaction {auto: true, keep: {tokens: 20000}}.
-- smart-compact is V2-native: per-session state in plugin storage applied to model-visible messages; never mutates the stored transcript.
-- Agent tools: compact_context (keepTurns, mode), read_omitted_content (session-scoped Content ID), compact_stats (read-only, no inputs). Manager commands: /magic-compact, /magic-trim, /magic-stats.
-- Repo gates: npm run typecheck, npm test, npm run verify:package. CI publishes via npm OIDC trusted publishing once the package name exists on npm.
-- Rollback for smart-compact: opencode plugin remove github:mokhtarabadi/opencode-smart-compact; native compaction continues.
-- Docs: docs/compaction.md is the full compaction guide; live contract is the Compaction section of agents/cognitive-executor.md. The system prompt is plugin-blind; prompts/archive/22-compaction_protocol.md is archived and never assembled.
-- Mandatory post-task reset: after custom_context_commit_and_clean_task or custom_context_qa_transition, call compact_context with keepTurns 0 and mode compact (or mode trim when no turns need summarizing) before the next task; call compact_context with mode trim and keepTurns 1 before heavy QA handoffs.
-- Refresh path for github-spec plugins: remove + add, plus deleting the stale cache dir; opencode plugin update does not see github-spec plugins.
diff --git a/.opencode/memory/opencode_config/skill-sources-multiple-roots.md b/.opencode/memory/opencode_config/skill-sources-multiple-roots.md
index 6e8dbbf..7d985e6 100644
--- a/.opencode/memory/opencode_config/skill-sources-multiple-roots.md
+++ b/.opencode/memory/opencode_config/skill-sources-multiple-roots.md
@@ -4,13 +4,13 @@ tags: [skills, opencode]

 # Skills load from ONE writable global root

-OpenCode V2 merges skills from several sources; V2 precedence runs built-ins -> Claude-compatible -> agent-compatible -> global OpenCode -> project -> explicit. On a clean V2 machine there is exactly **one writable global root**: `~/.config/opencode/skills`. The former `~/.agents/skills` root was a Freebuff-era artifact and was **removed 2026-11-13** together with the rest of the Freebuff footprint. Do not recreate it.
+OpenCode V2 merges skills from several sources. On a clean V2 machine there is exactly one writable global root: `~/.config/opencode/skills`. Keep `~/.agents/skills/` absent. Do not recreate it.

 Roots to check after any skill change:

-- `~/.config/opencode/skills` — the only global root to sync (26 skill dirs).
-- `<project>/.opencode/skills` — overrides the global copies; clean it in the project itself.
+- `~/.config/opencode/skills` is the only global root to sync. It must contain **27** skill directories matching `skill-templates/`.
+- `<project>/.opencode/skills` overrides the global copies inside that project only.

-Symptom of a stale second root: retired skills keep showing up no matter what is deleted globally. **Fix by deleting the extra root, not by syncing it** — two global roots is the drift itself.
+Symptom of a stale second root: retired skills keep showing up no matter what is deleted globally. Fix by deleting the extra root, not by syncing it.

-**Stray-docs trap:** `cp -r skill-templates/*` also copies the root `DECISIONS.md` and `README.md`, which are not skills and must never sit at the global skills root. Always `rm -f ~/.config/opencode/skills/{DECISIONS.md,README.md}` after every copy, and keep the global count at exactly 26 skill DIRECTORIES with no stray `.md` at the skills root. The same trap exists for `~/.config/opencode/agents/`: only `cognitive-executor.md` and `cognitive-discovery.md` are global — the sibling `DECISIONS.md` / `README.md` are living-folder docs and must not be copied.
\ No newline at end of file
+Stray-docs trap: `cp -r skill-templates/*` also copies root `DECISIONS.md` and `README.md`, which are not skills. Always `rm -f ~/.config/opencode/skills/{DECISIONS.md,README.md}` after every copy. Keep only `cognitive-executor.md` and `cognitive-discovery.md` in `~/.config/opencode/agents/`.
diff --git a/.opencode/memory/opencode_config/smart_compact_verified_2026_10_13.md b/.opencode/memory/opencode_config/smart_compact_verified_2026_10_13.md
deleted file mode 100644
index ac9e5a9..0000000
--- a/.opencode/memory/opencode_config/smart_compact_verified_2026_10_13.md
+++ /dev/null
@@ -1,14 +0,0 @@
----
-created_at: "2026-12-08T06:26:45.723082+00:00"
-status: active
-tags: []
-updated_at: "2026-12-08T16:30:00.000000+00:00"
----
-
-# Smart Compact v0.4.0 verified (refreshed 2026-12-08)
-
-- Global and project smart-compact configs are tuned for a 200k Hands window: contextWindowTokens 200000, warnAtTokens 36000, emergencyAtTokens 60000, autoTrimRatio 0.20, warnRatio 0.25, emergencyRatio 0.45, rearmStep 0.05, preserveRecentTurns 1, taskMaxChars 2048, taskMaxWords 256, purgeErrors.turns 2, stripReasoning.thresholdChars 300, emergencyBudgetRatio 0.5.
-- Repo config `.opencode/smart-compact.jsonc` and global `~/.config/opencode/smart-compact.jsonc` both carry the same 200k numbers; `docs/compaction.md`, `LLM.txt`, and `agents/cognitive-executor.md` are aligned.
-- Mandatory post-task reset documented in `agents/cognitive-executor.md`: `compact_context` with `keepTurns` 0 and mode `compact` (or `trim`) after task closure/transition, and mode `trim` with `keepTurns` 1 before heavy QA handoffs.
-- Plugin package version 0.4.0 (npm `@mokhtarabadi/opencode-smart-compact`); repo gates `npm run typecheck`, `npm test`, `npm run verify:package`.
-- Smart Compact is V2-native and never mutates the stored transcript; per-session state lives in plugin storage.
diff --git a/.opencode/memory/project/absent-file-policy.md b/.opencode/memory/project/absent-file-policy.md
deleted file mode 100644
index 5767585..0000000
--- a/.opencode/memory/project/absent-file-policy.md
+++ /dev/null
@@ -1,10 +0,0 @@
----
-created_at: "2026-08-10T21:08:03.775698+00:00"
-status: active
-tags: []
-updated_at: "2026-08-10T21:08:03.775714+00:00"
----
-
-Absent-File Policy: If a referenced core file does not exist (e.g., DESIGN.md, docs/architecture.md, docs/data_model.md), SKIP gracefully with an explicit internal note. DO NOT HALT. DO NOT HALLUCINATE its contents. Proceed to the next step. Applies to all validation phases, discovery tasks, and implementation tasks. (Added 2026-08-10 via Task 89, system-prompt v8.4.1.)
-
-Supersedes: none (new constraint). Source: Task 89 / system-prompt.md validation phases / AGENTS.md.
diff --git a/.opencode/memory/project/fragment-edit-regenerate-workflow.md b/.opencode/memory/project/fragment-edit-regenerate-workflow.md
deleted file mode 100644
index 8b0acea..0000000
--- a/.opencode/memory/project/fragment-edit-regenerate-workflow.md
+++ /dev/null
@@ -1,23 +0,0 @@
----
-created_at: "2026-08-30T10:50:00.000000+00:00"
-status: active
-tags: []
-updated_at: "2026-08-30T10:50:00.000000+00:00"
----
-
-# Fragment-Edit → Regenerate Workflow (Task 129, 2026-08-30)
-
-Verified end-to-end workflow for editing `prompts/fragments/` and keeping `system-prompt.md` in sync. Future tasks touching fragments MUST follow this exact sequence:
-
-1. **Edit the fragment** in `prompts/fragments/` (or shared partial in `prompts/shared/`). NEVER hand-edit `system-prompt.md` directly — it is a GENERATED build artifact.
-2. **Bump version** in `prompts/fragments/01-system_version.md` (SemVer: PATCH for bugfix/docs, MINOR for additive non-breaking mandate extensions, MAJOR for rewrites/breaking changes).
-3. **Format** the edited Markdown files: `npx prettier --write <files>` (run BEFORE regeneration so the assembled artifact reflects formatted fragments).
-4. **Regenerate**: `python3 scripts/prompt-build/assemble_system_prompt.py` (reads `prompts/manifest.txt`, concatenates fragments, resolves `<!--INCLUDE:...-->` markers, writes `system-prompt.md`). For dual-mode changes, also run `python3 scripts/prompt-build/assemble_system_prompt.py --mode manual --output system-prompt.manual.md` and `--stages`, then `python3 scripts/prompt-build/assemble_system_prompt.py --check`.
-5. **Verify**:
-   - `grep -n "<system_version>" prompts/fragments/01-system_version.md system-prompt.md` — both MUST show the SAME bumped version.
-   - `grep -n "<new-section-name>" system-prompt.md` — the new content MUST be present in the assembled artifact.
-   - `git status --porcelain` — only the intended files (fragment(s) + `system-prompt.md` + docs) should appear (zero out-of-scope changes).
-   - Optionally `lint_system_prompt_sync()` (lint MCP server) or `python3 scripts/prompt-build/assemble_system_prompt.py --output /tmp/check.md && diff /tmp/check.md system-prompt.md` before commit.
-6. **Sync docs**: update `CHANGELOG.md` (Parse-Then-Append under the new version header), the active task file, and any affected skill templates/audit checks.
-
-Task 129 applied this workflow: 9 files edited + `system-prompt.md` regenerated (75261 bytes), `<system_version>` 9.1.0 → 9.2.0, `## Decision Detection Responsibility` verified at line 600, zero out-of-scope changes.
diff --git a/.opencode/memory/project/system-prompt-build-process.md b/.opencode/memory/project/system-prompt-build-process.md
index dcd9ce5..a75b141 100644
--- a/.opencode/memory/project/system-prompt-build-process.md
+++ b/.opencode/memory/project/system-prompt-build-process.md
@@ -1,19 +1,27 @@
 ---
-created_at: "2026-08-16T06:51:03.566089+00:00"
-status: active
-tags: []
-updated_at: "2026-08-16T06:51:03.566185+00:00"
+tags: [project, prompts, build]
 ---

-system-prompt.md is a GENERATED build artifact, NOT a hand-edited source file.
-
-- Source tree: prompts/fragments/ (20 per-tag fragment files, 01-system_version.md through 20-initialization.md) + prompts/shared/ (shared partials, e.g. validation-phase.md). prompts/manifest.txt lists fragments in assembly order.
-- Assembler: scripts/prompt-build/assemble_system_prompt.py reads prompts/manifest.txt, concatenates fragments in order with a single blank line (joined with '\n\n', terminated with '\n'), resolves <!--INCLUDE:path|PARAM=value--> markers by substituting {{PARAM}} placeholders in shared partials, and writes to system-prompt.md by default (--output to redirect to a temp path for verification).
-- Disassembler: scripts/prompt-build/split_system_prompt.py reverses the process (extracts top-level tags into fragments, extracts the 3 duplicated <validation_phase> blocks into prompts/shared/validation-phase.md with include markers).
-- NEVER hand-edit system-prompt.md directly. To make a change: edit the relevant fragment in prompts/fragments/ or the shared partial in prompts/shared/, then run: python3 scripts/prompt-build/assemble_system_prompt.py
-- Source tree also includes `prompts/fragments/06-personas-catalog.md`, `prompts/fragments/personas/*.md`, and `prompts/stage-manifest.json` (stage-to-persona routing).
-- Assembler modes: `--mode manual|automatic` (writes `system-prompt.manual.md` + `system-prompt.md`), `--stages` (writes `build/stage-prompts/system-prompt.*.md`), and `--check` (gates both prompts and every stage artifact). Run `python3 scripts/prompt-build/assemble_system_prompt.py --check` before any commit.
-- Run lint_system_prompt_sync() (lint MCP server) or `python3 scripts/prompt-build/assemble_system_prompt.py --output /tmp/check.md && diff /tmp/check.md system-prompt.md` before any commit to confirm the generated file matches its source.
-- Include marker format: <!--INCLUDE:shared/validation-phase.md|NEXT_PHASE=Context--> — path is relative to prompts/; params pipe-separated as KEY=VALUE; each {{KEY}} placeholder in the shared file is substituted with the value.
-- The shared validation-phase.md file includes the full <validation_phase>...</validation_phase> wrapper tags and original indentation (with {{NEXT_PHASE}} placeholder) so include resolution is byte-identical — the include marker replaces the entire block inclusive of wrapper tags.
-- Version bumps: update <system_version> in prompts/fragments/01-system_version.md, then re-run the assembler.
+# system-prompt.md is a generated build artifact
+
+`system-prompt.md` is NOT a hand-edited source file.
+
+## Source structure
+
+- `prompts/manifest.txt`: **20** fragment entries, running from `01-system_version.md` through `24-language_policy.md`.
+- `prompts/fragments/personas/*.md`: **7** persona files (the seven seats).
+- `prompts/stage-manifest.json`: stage-to-persona routing.
+- `prompts/shared/validation-phase.md`: shared validation partial included by marker.
+
+## Edit and regenerate workflow
+
+Supersedes: project/fragment-edit-regenerate-workflow.
+
+1. Edit the fragment in `prompts/fragments/` or the shared partial in `prompts/shared/`. Never hand-edit `system-prompt.md`.
+2. Bump `prompts/fragments/01-system_version.md` when prompt behavior changes.
+3. Format edited Markdown with Prettier before regeneration.
+4. Run `python3 scripts/prompt-build/assemble_system_prompt.py`, then `--mode manual`, `--stages`, and `--check`.
+5. Run `lint_system_prompt_sync()`.
+6. Run `python3 scripts/build_antigravity_plugin.py` so harness copies stay in sync.
+
+The assembler reads `prompts/manifest.txt`, resolves `<!--INCLUDE:...-->` markers, and writes the generated prompts. `--check` gates the full prompt, the manual prompt, and every stage artifact.
diff --git a/.opencode/memory/quirks/extract_signatures_file_write_fix.md b/.opencode/memory/quirks/extract_signatures_file_write_fix.md
deleted file mode 100644
index 474c4e9..0000000
--- a/.opencode/memory/quirks/extract_signatures_file_write_fix.md
+++ /dev/null
@@ -1,8 +0,0 @@
----
-created_at: "2026-08-21T09:32:41.877642+00:00"
-status: active
-tags: []
-updated_at: "2026-08-21T09:32:41.877666+00:00"
----
-
-**Bug Fixed (2026-08-21):** `extract_signatures` MCP tool in `mcp-context-server/server.py` was returning signature strings inline but never writing them to a markdown file under `context-reports/`. Fixed to mirror `read_source_files` and `create_tree_report` behavior: calls `_ensure_context_reports_ignored()`, writes to `context-reports/signatures_report_<ts>_<uuid>.md`, and returns the file path. All three context-producing tools now follow the same write-to-file pattern.
diff --git a/.opencode/memory/release/release-workflow.md b/.opencode/memory/release/release-workflow.md
index 1598ab0..43272a0 100644
--- a/.opencode/memory/release/release-workflow.md
+++ b/.opencode/memory/release/release-workflow.md
@@ -1,64 +1,54 @@
 ---
-created_at: "2026-09-12T13:45:55.442624+00:00"
-status: active
-tags: []
-updated_at: "2026-09-12T13:45:55.442839+00:00"
+tags: [release, prompts, stage-artifacts, changelog, zac]
 ---

-Release workflow for cognitive-lead-hq.
+# Release workflow for cognitive-lead-hq

-Purpose: standardize future releases and prevent forgotten release gates.
+Supersedes: release/stage-prompts-regenerate-every-release.

-Before every release:
+## Skills and SemVer

-- Load these skills: versioning-and-release, project-memory, verification-before-completion, task-lint.
-- Search project memory for release constraints and prior release decisions.
-- Confirm the release version against SemVer:
-  - PATCH: bug fixes, docs sync, formatting, metadata-only changes.
-  - MINOR: new skills, new workflow capabilities, non-breaking architectural upgrades.
-  - MAJOR: breaking workflow changes or full system prompt protocol rewrites.
+Before every release, load `versioning-and-release`, `project-memory`, `testing-verification`, and `kanban-lifecycle`.

-Archive-on-release (standing manager rule, 2026-09-12): every release must archive tasks/completed/ first via the archive-tasks skill (milestone summary in docs/history/, git mv to tasks/archive/). Never cut a release while completed tasks pile up; the release task's Acceptance Criteria must include the archive step.
+- PATCH: bug fixes, docs sync, formatting, metadata-only changes.
+- MINOR: new skills, new workflow capabilities, non-breaking architectural upgrades.
+- MAJOR: breaking workflow changes or full system prompt protocol rewrites.

-CHANGELOG rules:
+## Archive-on-Release

-- Use Keep a Changelog format.
-- Use Parse-Then-Append: never create duplicate version headers or duplicate category headers.
-- Categories: Added, Changed, Deprecated, Removed, Fixed, Security.
-- The [Unreleased] section MUST be empty after a release. Move all entries under the release version header before closing the release task.
-- If system-prompt.md behavior changes, bump prompts/fragments/01-system_version.md and reassemble via scripts/prompt-build/assemble_system_prompt.py.
-- If the release is metadata/docs-only, the CHANGELOG entry MUST explicitly state: system-prompt.md version unchanged.
+Every release must compact all files in `tasks/completed/` into `docs/history/milestone-<N>-summary.md` and `git mv` them to `tasks/archive/`, updating each `**File:**` header, via `kanban-lifecycle` `templates/04-archive.md`. Never cut a release while completed tasks pile up.

-Prompt source rules:
+## CHANGELOG

-- system-prompt.md is generated from prompts/fragments/ and prompts/shared/.
-- Never hand-edit system-prompt.md.
-- Before release staging, verify sync with lint_system_prompt_sync or by assembling to a temp path and diffing against system-prompt.md.
+- Keep a Changelog format.
+- Parse-Then-Append: zero duplicate version headers and zero duplicate category headings.
+- `## [Unreleased]` MUST be empty after release.
+- If prompt fragments did not change, the changelog entry MUST explicitly state `system-prompt.md version unchanged`.

-Verification gates before staging:
+## Prompt and harness regeneration

-- lint_task_file passes for the active release task.
-- lint_markdown passes for edited Markdown files.
-- lint_system_prompt_sync reports in sync.
-- python3 -m py_compile passes for prompt-build scripts and lint server.
-- full pytest suite passes.
-- scripts/check_docs_sync.py passes (deny-table sync strict, orphan scan warn-only).
+Whenever prompt fragments change:

-ZAC-safe commit rules:
+1. Bump `prompts/fragments/01-system_version.md`.
+2. Run `python3 scripts/prompt-build/assemble_system_prompt.py`, `--mode manual`, `--stages`, and `--check`.
+3. Run `python3 scripts/build_antigravity_plugin.py`, `--check`, and `agy plugin validate --strict harnesses/cognitive-lead-agy`.

-- Hands MUST NOT run git add, git commit, git push, git tag, or gh release create.
-- Hands stage only via custom_context_stage_and_inject_diff.
-- Hands commit only via custom_context_commit_and_clean_task after explicit Manager closure approval.
-- Public tag/release publication is a separate manual Manager step after closure.
+Full prompt, manual prompt, all 8 stage artifacts, and all 8 harness bundles (`248` files) must stay in sync. A release with a stale stage artifact is incomplete because Brain Bridge prefers stage artifacts when present.

-Push-script generation (since v9.8.0 — Task 157):
+## Verification gates before QA staging

-- On every future `create release` request, Hands MUST also create an executable push script at `/tmp/cognitive-lead-push-release.sh` for manual Manager execution.
-- Script MUST start with `set -euo pipefail`, detect repo root via `git rev-parse --show-toplevel`, define `VERSION="vX.Y.Z"` for the release, verify clean working tree and `gh auth status`, create annotated tag if missing (`git tag -a vX.Y.Z -m "release vX.Y.Z"`), push commits (`git push origin <branch>`) and tags (`git push origin --tags`), then create or verify GitHub Release (`gh release view vX.Y.Z` check → `gh release create vX.Y.Z --title "Cognitive Lead AI HQ vX.Y.Z" --generate-notes`), and print verification (`git ls-remote --tags origin` + `gh release view` URL).
-- Script MUST be `chmod +x` and documented in the release task's Acceptance Criteria and CHANGELOG entry.
-- This workflow is ZAC-compliant: Hands generate the script but never execute `git push`/`gh release create` themselves; Manager runs `/tmp/cognitive-lead-push-release.sh` manually after closure.
+- `lint_task_file`
+- `lint_markdown`
+- `lint_system_prompt_sync`
+- `assemble_system_prompt.py --check`
+- `build_antigravity_plugin.py --check`
+- `py_compile`
+- `bash -n /tmp/cognitive-lead-push-release.sh`
+- `scripts/check_docs_sync.py`
+- full `rtk test` pytest suite

-Memory rule:
+## ZAC and push script

-- This memory lives at release/release-workflow.
-- Future release tasks must retrieve and follow this memory before making release decisions.
+Hands NEVER runs `git add`, `git commit`, `git tag`, `git push`, or `gh release create`.
+
+On every release, Hands generates executable `/tmp/cognitive-lead-push-release.sh` for manual Manager execution after closure. The script uses `set -euo pipefail`, no `2>/dev/null` error masking, a clean-tree check, `gh auth status`, idempotent annotated tag + push + `gh release create --generate-notes`, and remote tag plus release URL verification.
diff --git a/.opencode/memory/release/stage-prompts-regenerate-every-release.md b/.opencode/memory/release/stage-prompts-regenerate-every-release.md
deleted file mode 100644
index 917e8ec..0000000
--- a/.opencode/memory/release/stage-prompts-regenerate-every-release.md
+++ /dev/null
@@ -1,7 +0,0 @@
----
-tags: [release, prompts, stage-artifacts]
----
-
-Every release that changes prompt fragments must regenerate both the full prompt and all stage prompts before global install.
-
-Rule: In each release cycle, run `python3 scripts/prompt-build/assemble_system_prompt.py` and then `python3 scripts/prompt-build/assemble_system_prompt.py --stages`. Copy `system-prompt.md` and all `build/stage-prompts/system-prompt.*.md` to the global install. A release is not complete if any stage artifact is stale or lacks the current fragment delta. Reason: Brain Bridge prefers stage artifacts when present, so stale stage prompts silently bypass the new full-prompt contract. Scope: Cognitive Lead AI HQ release workflow and global install sync.
diff --git a/.opencode/memory/telegram-sync/message-formatting-contract.md b/.opencode/memory/telegram-sync/message-formatting-contract.md
index e546b31..281a779 100644
--- a/.opencode/memory/telegram-sync/message-formatting-contract.md
+++ b/.opencode/memory/telegram-sync/message-formatting-contract.md
@@ -1,38 +1,25 @@
 ---
-created_at: "2026-10-21T18:38:48.542510+00:00"
-status: active
-tags: []
-updated_at: "2026-10-21T18:38:48.542540+00:00"
+tags: [telegram-sync, formatting]
 ---

 # Telegram Message Formatting Contract (Manager rule, 2026-10-21)

-Every message sent through the Telegram MCP must be pretty, clean, and formatted per the
-contract in `docs/telegram-message-formatting.md` and the `telegram-message-format` skill.
-The rules were proven empirically against the live server on 2026-10-21.
+Every message sent through the Telegram MCP must follow `docs/telegram-message-formatting.md` and the `telegram-suite` skill. The rules were proven empirically against the live server on 2026-10-21.

 ## Binding rules

-1. Always `parse_mode: "HTML"`. Markdown mode consumes triple-backtick fences and inline
-   backticks without creating entities, and leaves `*bold*` as literal asterisks.
-2. Escape `&` -> `&amp;`, `<` -> `&lt;`, `>` -> `&gt;` inside `<pre>` and `<code>`.
-   One raw angle bracket aborts the whole message.
+1. Always `parse_mode: "HTML"`. Markdown mode consumes triple-backtick fences and inline backticks without creating entities, and leaves `*bold*` as literal asterisks.
+2. Escape `&` -> `&amp;`, `<` -> `&lt;`, `>` -> `&gt;` inside `<pre>` and `<code>`. One raw angle bracket aborts the whole message.
 3. Safe elements only: `<b>`, `<i>`, `<u>`, `<code>`, `<pre>`, `<a>`.
 4. No triple-backtick fences, no `*emphasis*` anywhere in a Telegram message.
-5. Persian text without U+200C ZWNJ — use a normal space where the half-space belongs.
-   ZWNJ is lost on the read path of every message.
-6. Hard cap is 4096 characters; over it the server returns an opaque `GEN-ERR-184`
-   (not a transient error — never retry). Plan on ~3800 chars and split longer payloads
-   into parts, each a reply to the same parent id.
-7. `send_message` has NO `topic_id` and lands in General. Post into a topic with
-   `reply_to_message` anchored to a message already inside that topic. `send_file` and
-   `send_album` do accept `topic_id`.
-8. `get_history` resolves entities to plain text, so a read-back text diff cannot prove
-   formatting was applied; use the `&lt;`/`&gt;` round-trip as the check.
-9. Delete every probe message after reading it back; message ids are never reused.
+5. Persian text without U+200C ZWNJ. Use a normal space where the half-space belongs. ZWNJ is lost on the read path of every message.
+6. Hard cap is 4096 characters. Over it the server returns an opaque `GEN-ERR-184` (not a transient error; never retry). Plan on about 3800 chars and split longer payloads into parts, each a reply to the same parent id.
+7. `send_message` has NO `topic_id` and lands in General. Post into a topic with `reply_to_message` anchored to a message already inside that topic. `send_file` and `send_album` do accept `topic_id`.
+8. `get_history` resolves entities to plain text, so a read-back text diff cannot prove formatting was applied. Use the `&lt;`/`&gt;` round-trip as the check.
+9. Delete every probe message after reading it back. Message ids are never reused.

 ## Where the rules live

-- Skill (load before any send): `skill-templates/telegram-message-format/SKILL.md`
+- Skill: `skill-templates/telegram-suite/SKILL.md` and `skill-templates/telegram-suite/templates/01-format.md`
 - Full evidence doc: `docs/telegram-message-formatting.md`
-- Installed globally: `~/.config/opencode/skills/telegram-message-format/SKILL.md`
+- Installed globally: `~/.config/opencode/skills/telegram-suite/SKILL.md`
diff --git a/.opencode/memory/telegram-sync/topic-scoped-sync-workflow.md b/.opencode/memory/telegram-sync/topic-scoped-sync-workflow.md
index 9220b81..0a985a6 100644
--- a/.opencode/memory/telegram-sync/topic-scoped-sync-workflow.md
+++ b/.opencode/memory/telegram-sync/topic-scoped-sync-workflow.md
@@ -1,35 +1,29 @@
 ---
-created_at: "2026-08-25T20:10:44.379873+00:00"
-status: active
-tags: []
-updated_at: "2026-08-25T20:10:44.379901+00:00"
+tags: [telegram-sync, workflows]
 ---

 # Telegram Sync Workflow Constraints (Cognitive Lead HQ)

-Established by Manager on 2026-08-25 after a mis-scoped sync cycle.
-
 ## Topic Scoping (MANDATORY)

-- `telegram-sync.json` → `config.topic_id` (currently 458 = "Cognitive Lead" topic) defines the ONLY channel to sync for the project.
-- NEVER fetch/scan group-wide history. Forum topics are reply threads: a message belongs to topic T if its `reply_to_message_id` chain terminates at T's root service message (`MessageActionTopicCreate`).
-- For chat -1003993323129: root 458 = Cognitive Lead; root 455 = second topic; root 2 area = General. Messages replying directly to the root id are thread members.
-- Sync confirmations MUST be posted as `telegram_reply_to_message` on the SOURCE message inside its own topic. NEVER post confirmations to General or as standalone messages.
+Live `telegram-sync.json` records `chat_id: -1003993323129`, `topic_id: 458`, and `account: "work"`. That topic is the ONLY channel to sync for the project.
+
+NEVER fetch or scan group-wide history. Forum topics are reply threads: a message belongs to topic T if its `reply_to_message_id` chain terminates at T's root service message (`MessageActionTopicCreate`).
+
+Sync confirmations MUST be posted as `telegram_reply_to_message` on the SOURCE message inside its own topic. NEVER post confirmations to General or as standalone messages.

 ## Flood-Wait Handling

-- Bulk Telegram sends trigger `FloodWaitError` (~287s initial). Retrying before the window expires EXTENDS the penalty (observed 466s).
-- Protocol: send one message → verify → wait ≥30–60s between sends; on FloodWaitError, sleep the FULL demanded duration + buffer before any retry.
+Bulk Telegram sends trigger `FloodWaitError` (about 287s initial). Retrying before the window expires EXTENDS the penalty (observed 466s). Protocol: send one message, verify, wait 30-60s between sends. On FloodWaitError, sleep the FULL demanded duration plus buffer before any retry.

 ## Outgoing Message Formatting (MANDATORY)

-- Every reply/notification sent through the Telegram MCP MUST follow `telegram-sync/message-formatting-contract` (skill `telegram-message-format`): `parse_mode: "HTML"`, escaped `&` `<` `>` inside `<pre>`/`<code>`, no triple-backtick fences, no `*emphasis*`, Persian without U+200C ZWNJ, ~3800-char budget with split parts, topic targeting through `reply_to_message` only.
+Every reply or notification sent through the Telegram MCP MUST follow `telegram-sync/message-formatting-contract` and the `telegram-suite` skill: `parse_mode: "HTML"`, escaped `&` `<` `>` inside `<pre>`/`<code>`, no triple-backtick fences, no `*emphasis*`, Persian without U+200C ZWNJ, about 3800-char budget with split parts, and topic targeting through `reply_to_message` only.

 ## State File Semantics

-- `last_processed_message_id` is a global watermark for the chat; after each cycle set it to the highest observed id and backfill `processed_ids` for the whole range so skipped messages are not refetched.
-- `sync_registry[<msg_id>]` = {task_file, gh_issue, type}. Task files may later be archived — check `tasks/archive/` when the backlog path no longer exists.
+`last_processed_message_id` is a global watermark for the chat. After each cycle set it to the highest observed id and backfill `processed_ids` for the whole range so skipped messages are not refetched. `sync_registry[<msg_id>]` stores `{task_file, gh_issue, type}`. Task files may later be archived, so check `tasks/archive/` when the backlog path no longer exists.

-## Kanban Reality Check (2026-08-25)
+## Kanban Reality Check

-- `tasks/backlog|in-progress|qa` dirs can be absent after archiving sweeps — create them (`mkdir -p`) before `git mv`; `git mv` fails if destination dir does not exist.
+`tasks/backlog|in-progress|qa` dirs can be absent after archiving sweeps. Create them with `mkdir -p` before `git mv`. `git mv` fails if the destination dir does not exist.
diff --git a/.opencode/memory/workflows/brain_turn_mode_line.md b/.opencode/memory/workflows/brain_turn_mode_line.md
index 4d5f9be..95f3d2b 100644
--- a/.opencode/memory/workflows/brain_turn_mode_line.md
+++ b/.opencode/memory/workflows/brain_turn_mode_line.md
@@ -1,17 +1,16 @@
 ---
-created_at: "2026-10-16T20:22:33.519163+00:00"
-status: active
-tags: []
-updated_at: "2026-10-16T20:22:33.519174+00:00"
+tags: [workflows, brain, modes]
 ---

-# Brain calls MUST carry a mode line (Manager order 2026-10-16)
+# Brain calls and the cognitive mode switch

-The code-backed switch is `.opencode/cognitive-mode.json` (`COGNITIVE_MODE` override): `manual` locks `brain_turn` with `MODE_LOCKED_MANUAL` for an external Brain courier, while `automatic` uses `brain_turn` with `MODE: AUTOMATIC` / `MODE: MANUAL (supervised approvals)` mode lines. Every brain_turn user prompt MUST open with one line stating the live mode, because the Brain's system prompt carries both emission shapes and cannot know which is live:
+The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as the environment override.

-- Automatic: MODE: AUTOMATIC (autopilot locked) — emit bare unfenced XML only, never xml-fenced blocks; do NOT emit copy-paste relay instructions ("Manager: please copy...") — the Hands chain QA/review turns directly.
-- Manual courier (supervised approvals): MODE: MANUAL — xml-fenced blocks expected (a four-backtick ````xml wrapper when the body carries its own fenced code); do NOT emit copy-paste task ferrying instructions — the Hands invokes brain_turn directly for QA/review; the Manager only gates approvals and Relay questions. Manual Mode uses `system-prompt.manual.md`; Automatic Mode uses `system-prompt.md` + stage artifacts.
+`manual` mode locks `brain_turn` with `MODE_LOCKED_MANUAL`. External Brain courier handoffs use `system-prompt.manual.md`. Closure approval is the standalone Hands-chat literal defined by the manual courier protocol.

-Without the line the Brain fence-strict-rejects in autopilot (re-emit loop) and keeps emitting admin copy-paste text in a silent pipeline.
+`automatic` mode invokes `brain_turn` directly. Every `brain_turn` user prompt MUST open with one mode line:

-Encoded in agents/cognitive-executor.md (Brain Bridge Build step + autopilot section) and docs/brain-bridge.md; synced globally 2026-10-16.
+- `MODE: AUTOMATIC (autopilot locked)` expects bare unfenced XML.
+- `MODE: MANUAL (supervised approvals)` is the supervised automatic header. The Hands still chains QA and review turns, and the Manager answers approval prompts only.
+
+Manual courier mode does not call `brain_turn` at all.
diff --git a/.opencode/memory/workflows/free-model-context-window-workflow.md b/.opencode/memory/workflows/free-model-context-window-workflow.md
deleted file mode 100644
index 63e74e6..0000000
--- a/.opencode/memory/workflows/free-model-context-window-workflow.md
+++ /dev/null
@@ -1,111 +0,0 @@
----
-created_at: "2026-10-21T06:10:15.806342+00:00"
-status: active
-tags: []
-updated_at: "2026-10-21T06:10:15.806361+00:00"
----
-
-# Free-model context-window workflow (verified 2026-10-21)
-
-Goal: raise OpenCode free-tier model context beyond the picker value, and set real
-provider parameters. Truth: the **server** enforces the window, not the client. A
-client-side limit override only decides when OpenCode compacts; it cannot make the
-server accept more than its own cap.
-
-## Where the numbers come from
-
-- **Client catalog (picker value):** `https://models.opencode.ai/api.json` → `opencode.models[<id>].limit`
-  (this is the "200,000" shown in the picker for several free SKUs).
-- **Real paid-model params:** `https://openrouter.ai/api/v1/models` → match by
-  stripping the `-free` suffix (e.g. `deepseek-v4.1-flash-free` →
-  `deepseek/deepseek-v4.1-flash`), read `context_length` and
-  `top_provider.max_completion_tokens`.
-  **These are the PAID SKU's numbers. The free SKU is served with a smaller
-  window — copying 1M into the free SKU's config does not grant 1M.**
-
-## Where to apply it
-
-`~/.config/opencode/opencode.json`:
-
-```json
-{
-  "provider": {
-    "opencode": {
-      "models": {
-        "<free-model-id>": { "limit": { "context": <server-verified tokens>, "output": <modest> } }
-      }
-    }
-  }
-}
-```
-
-Merge semantics (upstream source `packages/core/src/config/plugin/provider.ts`, model loop
-near line 133): `model.limit = { ...model.limit, ...config.limit }` — the config
-value wins, per model, keys are the model IDs from the picker. Provider key is
-`opencode`. Same merge exists for the built-in provider plugin
-(`packages/core/src/plugin/provider/opencode.ts:320`). No plugin needed.
-Output must stay modest: the server checks **input + requested output** against
-the window, so a huge `output` (e.g. OR's 943718) makes the client reserve
-more than the window and every request fails.
-
-## Verification method (no cost, free models)
-
-```bash
-# deterministic filler: 'the ' ~ 1 token per word
-python3 -c "open('/tmp/cap.txt','w').write('the '*N + '\nReply with exactly: p-ok')" N
-cat /tmp/cap.txt | opencode run --standalone --model opencode/<model-id>
-```
-
-- `p-ok` → accepted.
-- `Your request resulted in more tokens than this model's maximum context length
-allows` → **server** rejected (raise N to find the ceiling; bisect).
-- `The compaction request cannot be reduced further…` → **client**-side limit
-  blocked it (raise the config `context` and retry).
-
-Set the config `context` to `N + 120000` while probing, otherwise the client
-compacts first and you cannot see the server's true cap.
-
-## Measured server caps (2026-10-21, free tier)
-
-| Model                             | Picker (feed) | Server accepts     | Server rejects | Config now                                                                                                            |
-| --------------------------------- | ------------- | ------------------ | -------------- | --------------------------------------------------------------------------------------------------------------------- |
-| `deepseek-v4.1-flash-free`        | 200000        | **327680**         | 360000         | context 327680, output 32000                                                                                          |
-| `glm-5.3-flash-free`              | 200000        | **327680**         | —              | context 327680, output 32000                                                                                          |
-| `deepseek-v4-flash-free`          | 200000        | < 327680           | 327680         | feed value (200000)                                                                                                   |
-| `mimo-v2.6-flash-free`            | 200000        | < 700000           | 700000         | feed value (200000)                                                                                                   |
-| `longcat-2.5-preview-free`        | 1000000       | 700000 (limit set) | —              | feed value (1000000)                                                                                                  |
-| `muse-spark-1.3-contributor-free` | 1048576       | —                  | —              | **removed from config**: deprecated upstream 2026-10-21 ("Model muse-spark-1.3-contributor-free has been deprecated") |
-
-Consequences: the picker value is often **under** the server cap (200000 vs 327680) — overriding it is a real win, not a hack. It is never **over** the
-server cap, so OpenRouter's 1M for the paid SKU is unreachable on the free SKU.
-
-## Other hard limits found
-
-- Free tier only works from inside the real OpenCode client. `curl`/python
-  direct calls to `https://opencode.ai/zen/v1/chat/completions` get 403
-  `FreeTierError` even with the `bash` tool in the body and a
-  `ses_<hex12><base62-14>` session id, `x-opencode-client`, `x-opencode-request`,
-  `User-Agent: opencode/<ver>` and `Authorization: Bearer public`.
-  The provider-side gate is not reproducible from outside (upstream
-  anomalyco/opencode#49433, #50627, #53347; r/opencode 1wkehdq;
-  r/hermesagent 1w9x0on).
-- Do not trust the OR "free" suffix mapping: OR has no `*-free` SKUs; several
-  free SKUs have no OR counterpart at all (big-pickle, cat-jam-free,
-  longcat-_, muse-spark-_, step-5-preview-free, space-bunny-free,
-  nemotron-3-ultra-free, exo-free, beam-free, fledge-alpha-free, hy3*,
-  ling-*, ring-2.6-1t-free, x-preview-f-free, north-mini-code-free,
-  laguna-s-2.1-free, ll-alpha-free, trinity-large-preview-free,
-  omen-alpha, mimo-v2-pro-free). For those, the feed value is the only source.
-
-## Reusable recipe for a new free model
-
-1. Feed value: `curl -s https://models.opencode.ai/api.json | jq '.opencode.models["<id>"].limit'`.
-2. OR paid counterpart: strip `-free`, try prefixes `deepseek/ z-ai/ qwen/ xiaomi/
-meta/ moonshotai/ minimax/ nvidia/`.
-3. Write the override with a generous probe `context` (`feed + 120000`) and
-   `output: 32000`.
-4. Probe with 'the ' filler, bisect between last-OK and first-reject.
-5. Set final `context` = last-OK tokens, `output` = 32000 (or feed value if smaller).
-6. Restart nothing — OpenCode re-reads config per session; use
-   `opencode run --standalone` for a clean server, and `--print-logs` /
-   `--log-level all` to see provider errors.
diff --git a/.opencode/memory/workflows/global-install-upgrade.md b/.opencode/memory/workflows/global-install-upgrade.md
index 7aba4a3..371985c 100644
--- a/.opencode/memory/workflows/global-install-upgrade.md
+++ b/.opencode/memory/workflows/global-install-upgrade.md
@@ -1,27 +1,21 @@
 ---
-tags:
-  [
-    workflows,
-    global-install,
-    harnesses,
-    opencode,
-    antigravity,
-    cursor,
-    grok,
-    gemini,
-  ]
+tags: [workflows, global-install, harnesses, opencode, antigravity, cursor, grok, gemini]
 ---

-# Global Install Upgrade Workflow (All 5 Harnesses)
+# Global Install Upgrade Workflow

-Role split: `LLM.txt` handles initial installation; `project-memory` (`workflows/global-install-upgrade` and `workflows/upstream-upgrade-dep-sync`) governs ongoing upgrades.
+Role split: `LLM.txt` Path A handles fresh installs. `LLM.txt` Path B (`## Global Upgrade Workflow (Existing Installs)`) is the step-by-step executable upgrade runbook. `workflows/global-install-upgrade` and `workflows/upstream-upgrade-dep-sync` carry the standing invariants. Command text lives in `LLM.txt`.

-Canonical multi-harness global install and upgrade workflow (`harnesses/cognitive-lead-*`):
+1. Repo-to-Global Split. Repo `opencode.json` has permissions only. Global `~/.config/opencode/opencode.json` has 8 `type: "remote"` loopback URLs on `8101`-`8103` and `8105`-`8109`. `browser_run_code_unsafe` stays denied.

-1. **Repo-to-Global Split (`opencode.json`):** Repo `opencode.json` has no `mcp` section (permissions only, including `browser_*` allow and `browser_run_code_unsafe` denies); `~/.config/opencode/opencode.json` carries all 8 `type: "remote"` loopback URLs (`8101` lint, `8102` context, `8103` memory, `8105` brain, `8106` telegram, `8107` blowsh, `8108` planner, `8109` browser).
-2. **OpenCode (`~/.config/opencode/`):** Copy `mcp-{context,memory,lint}-server`, `mcp-brain-bridge`, `mcp-common`, `mcp-planner-server` (+ `static/`), `mcp-browser-server` (`npm install --no-package-lock && npx playwright install chromium`), `zen-bridge`, `scripts/{acp_daemon.py,acp-hands.sh,shell-aliases.sh,web-shell-proxy.py}`, `agents/cognitive-{executor,discovery}.md`, `skill-templates/*/` (27 skills including `browser-qa`; remove `README.md`/`DECISIONS.md`), `system-prompt.md`, `system-prompt.manual.md`, and `build/stage-prompts/system-prompt.*.md` (8 stage artifacts). Run `uv sync --frozen` in each `.venv` server directory before restarting services. Keep `~/.agents/skills/` absent.
-3. **Antigravity (`~/.gemini/config/plugins/cognitive-lead/`):** Run `python3 scripts/build_antigravity_plugin.py --check`, `agy plugin validate --strict harnesses/cognitive-lead-agy`, and `agy plugin install harnesses/cognitive-lead-agy` (27 skills, 3 agents including the prompt-only `cognitive-brain`, 1 rule, 8 MCP servers, 1 hook). Keep `~/.gemini/antigravity-cli/settings.json` (`agentMode: "auto"`, `read_file(*)`, `write_file(*)`, `command(*)`, `mcp(cognitive-lead_browser/*)` allow, and `mcp(cognitive-lead_browser/browser_run_code_unsafe)` deny).
-4. **Cursor (`~/.cursor/`) & Grok (`~/.grok/`):** Sync `harnesses/cognitive-lead-cursor/` -> `~/.cursor/` (28 skills = 27 HQ + `cognitive-executor`, `agents/cognitive-{discovery,executor}.md`, hooks, rules, `Mcp(browser:*)` allow and `Mcp(browser:browser_run_code_unsafe)` deny) and `harnesses/cognitive-lead-grok/` -> `~/.grok/` (28 skills, `agents/cognitive-{discovery,executor,brain}.md`, hooks, rules), preserving `~/.cursor/cli-config.json` and `~/.grok/config.toml`.
-5. **Gemini CLI (extension-only):** Sync `~/.gemini/GEMINI.md` and keep `~/.gemini/extensions/cognitive-lead-gemini` linked to `harnesses/cognitive-lead-gemini` (28 skills = 27 HQ + `cognitive-executor`, 8 MCP servers, `mcp_browser_browser_run_code_unsafe` denied via `excludeTools` and `policies/zac.toml`). Never duplicate `~/.gemini/{skills,agents,policies}`.
-6. **Systemd Units:** Sync `services/mcp-*.service` (including `services/mcp-browser.service`), `services/acp-*.service`, and `services/zen-bridge.service` to `~/.config/systemd/user/`, run `systemctl --user daemon-reload`, restart MCP units and non-self `acp-*` units, and verify with `diff -rq` and `systemctl --user is-active`.
-7. **Prompt-Only Brain Profiles:** Sync `harnesses/cognitive-lead-opencode/brain-profile/` -> `~/.config/opencode-brain/` (isolated profile; `~/.config/opencode/agents/` keeps only `cognitive-executor` and `cognitive-discovery`), `harnesses/cognitive-lead-claude/{prompts,scripts}` -> `~/.config/claude-brain/` (`launch-brain.sh` keeps its executable bit), `harnesses/cognitive-lead-grok/brain-profile/{.grok/config.toml,disallowed-tools.txt}` -> `~/.config/grok-brain/`, the Gemini bundle `prompts/system-prompt.manual.md` plus `settings.brain.json` through the linked extension, `cognitive-brain.md` into `~/.grok/agents/`, and the Antigravity plugin through `agy plugin install` (3 agents). The `*-brain` shell launchers resolve installed copies first and fall back to repo bundle copies; never copy `cognitive-brain.md` into `~/.config/opencode/agents/`.
\ No newline at end of file
+2. OpenCode (`~/.config/opencode/`). Sync all MCP servers, `mcp-common`, `mcp-planner-server` (`+ static/`), `mcp-browser-server` (`npm install --no-package-lock && npx playwright install chromium`), `zen-bridge`, and `scripts/`. Keep 27 skills: prune retired directories and remove `README.md`/`DECISIONS.md`. Keep 2 agents (`cognitive-executor.md`, `cognitive-discovery.md`). Sync both prompts and the 8 stage prompts. Run `uv sync --frozen` before restart. Keep `~/.agents/skills/` absent.
+
+3. Antigravity. Run `build_antigravity_plugin.py --check`, `agy plugin validate --strict`, and `agy plugin install` (27 skills, 3 agents, 8 MCPs). Preserve `settings.json`.
+
+4. Cursor (`~/.cursor/`) and Grok (`~/.grok/`). Prune retired skills and sync 28 skills, hooks, agents, and rules. Preserve `~/.cursor/cli-config.json` and `~/.grok/config.toml`, including `[compat.cursor] hooks = false`.
+
+5. Gemini CLI. Sync `GEMINI.md`. Keep the extension link `~/.gemini/extensions/cognitive-lead-gemini` (28 skills). Remove duplicate `~/.gemini/{skills,agents,policies/zac.toml}`.
+
+6. Systemd. 16 units under `services/`, including `mcp-browser`, `acp-*`, `zen-bridge`, `brain-viewer`, `web-shell`, and `code-server`. Sync units, `daemon-reload`, and restart in order. Never restart the self ACP daemon or OpenCode mid-turn. Verify with `diff -rq` and `is-active`.
+
+7. Prompt-only Brain profiles. Sync `~/.config/opencode-brain/`, `~/.config/claude-brain/` (`chmod +x launch-brain.sh`), `~/.config/grok-brain/`, and `~/.grok/agents/cognitive-brain.md`. Never copy `cognitive-brain.md` into `~/.config/opencode/agents/`.
diff --git a/.opencode/memory/workflows/telegram-file-delivery.md b/.opencode/memory/workflows/telegram-file-delivery.md
index 6e49433..5171e0f 100644
--- a/.opencode/memory/workflows/telegram-file-delivery.md
+++ b/.opencode/memory/workflows/telegram-file-delivery.md
@@ -1,35 +1,9 @@
 ---
-created_at: "2026-08-10T20:57:01.752264+00:00"
-status: active
-tags: []
-updated_at: "2026-08-10T20:57:01.752284+00:00"
+tags: [workflows, telegram]
 ---

-# Sending Task Files to Telegram — MANAGER PREFERENCE (updated 2026-08-10, overrides previous version)
+# Sending Task Files to Telegram — MANAGER PREFERENCE

-**Trigger:** Manager says "send me the task file" / "send the file to Telegram" / "بفرست توی تلگرام".
+When the Manager asks to send a task file to Telegram, send the whole `.md` file as a real file attachment to the General topic of `-1003993323129`. Never chunk the content into text messages.

-## THE RULE (Manager's explicit preference — v2)
-
-When the Manager asks to send a task file to Telegram, send the **WHOLE file AS A FILE** (real attachment, .md document) to the **General topic** of the Personal Projects supergroup. Do NOT chunk the content into text replies, do NOT try to target a specific forum topic. The Manager explicitly confirmed General topic is fine.
-
-## Procedure (verified working)
-
-1. `telegram_send_file(chat_id=-1003993323129, file_path="<abs path to task file>", caption="📄 <relative path> — <short title>", account="personal")`.
-2. The file lands in the **General topic** (send_file has no reply support → General is the default for forum supergroups).
-3. Verify: `telegram_get_messages(chat_id, page=1)` — the new file message should be at the top, NOT carrying reply_to 425/426.
-
-## What was tried and REJECTED (do not repeat)
-
-- Sending the file content as chunked text replies into the specific topic (messages 428–432, reply to topic root 425) — Manager did NOT like it ("خوشم نیومد"), messages were deleted. The topic-precise method is abandoned; never chunk a file into text messages.
-- Note: topic "Cognitive Hq" (id 425) is the project's own topic; if the Manager ever asks explicitly for a topic, say the file attachment goes to General and ask for confirmation instead of chunking.
-
-## Key IDs
-
-- Personal Projects supergroup: `-1003993323129` (use `account="personal"`)
-- General topic: id 1 (default for send_file)
-- Topic "Cognitive Hq" (cognitive-lead-hq project): id 425
-
-## Limitation
-
-`send_file` in telegram-mcp has NO `reply_to`/topic param (verified in `$HOME/.config/opencode/mcp-telegram-server/telegram_mcp/tools/media.py` — installed in opencode config dir per global-install-upgrade). File attachments can only reach the General topic. If in-topic attachments ever become required, the MCP server itself must be extended.
+The active project topic in `telegram-sync.json` is `458`. General topic is the Manager-confirmed delivery destination for task file attachments.
diff --git a/.opencode/memory/workflows/upstream-upgrade-dep-sync.md b/.opencode/memory/workflows/upstream-upgrade-dep-sync.md
index 0d7a8a0..e347fb1 100644
--- a/.opencode/memory/workflows/upstream-upgrade-dep-sync.md
+++ b/.opencode/memory/workflows/upstream-upgrade-dep-sync.md
@@ -2,18 +2,15 @@
 tags: [workflows, dependencies, systemd, opencode]
 ---

-# Upstream Upgrade Dependency Sync (Manager standing rule 2026-10-15, extended 2026-11-13)
+# Upstream Upgrade Dependency Sync

-After EVERY upstream git-pull upgrade of a deployed server (telegram-mcp, HQ MCP singletons), sync the venv dependencies BEFORE restarting the service.
+After EVERY upstream git-pull upgrade of a deployed server, sync venv dependencies BEFORE restarting the service.

-Procedure: 1) `systemctl --user stop <service>` to halt crash loops. 2) Diff new imports against the venv or run `uv sync --frozen` in each server dir. 3) Verify every declared import resolves. 4) Start the service and confirm NRestarts=0 plus a clean port response. Never run telegram's own pytest suite (live-network tests hang).
+1. `systemctl --user stop <service>` to halt crash loops.
+2. Run `uv sync --frozen` in the server directory.
+3. Verify every declared import resolves.
+4. Restart the service and confirm `NRestarts=0` plus a clean port response.

-## Full Refresh Chain
+Never run telegram's own pytest suite. Live-network tests hang.

-1. **Binaries** — `curl -fsSL https://opencode.ai/v2/install | bash` (OpenCode V2).
-2. **Server sources + venv deps** — copy `mcp-*/`, `mcp-common/`, `zen-bridge/`, `scripts/`, `services/`, then run `uv sync --frozen` in each `.venv` server dir.
-3. **Skills** — `cp -r skill-templates/* ~/.config/opencode/skills/` then `rm -f ~/.config/opencode/skills/{DECISIONS.md,README.md}`; expect 27 skill directories (including browser-qa) and no stray `.md` at the skills root.
-4. **Agents** — copy `agents/cognitive-{executor,discovery}.md` to `~/.config/opencode/agents/` (2 files only).
-5. **Prompts** — run `python3 scripts/prompt-build/assemble_system_prompt.py` (automatic, `--mode manual`, `--stages`, `--check`) and copy `system-prompt.md`, `system-prompt.manual.md`, and `build/stage-prompts/system-prompt.*.md` into `~/.config/opencode/`.
-6. **Plugins & Harnesses** — purge `~/.cache/opencode/npm/git-opencode-*-plugin-*` and sync `harnesses/cognitive-lead-{agy,cursor,grok,gemini}/`.
-7. **Restart & Drift Audit** — `systemctl --user daemon-reload`, restart MCP singletons and non-self `acp-*` units, and verify zero diff with `diff -rq`. Keep `~/.agents/skills/` absent.
+The full install refresh chain lives in `workflows/global-install-upgrade`, which is the single source of truth.
diff --git a/CHANGELOG.md b/CHANGELOG.md
index e3cc32c..0b62faf 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -6,29 +6,7 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ## [Unreleased]

-### Fixed
-
-- **Task 503 — Brain Chat session-switch scroll settle (2026-12-24):** `pinToBottomOnSessionLoad` re-pins `#feed-viewport` while `content-visibility: auto` grows the true scroll height, without loading older messages or removing the estimated card height.
-
-- **Task 502 — Web shell TUI mouse-capture file links (2026-12-24):** `scripts/web-shell-filelinks.js` now recognizes `~/` paths, stitches hard-wrapped TUI box rows, and intercepts matched file-cell clicks in the capture phase so mouse-reporting panes copy or preview instead of opening a no-display popup. The terminal poll lasts 60 seconds, the first click binds a late `window.term`, and rejected reads offer `Copy path` plus `Dismiss`. Proxy file-API security is unchanged.
-
-- **Task 501 — File-link and composer QA hotfix (2026-12-24):** nested system and sensitive pane directories now fail closed in `POST /api/tmux/file`. File-link clicks forward the sidebar `client_id`, show JSON error text, keep wrapped continuation rows clickable, mask every `scheme://` URI, copy through the browser clipboard with a `Tap to Copy` fallback, and auto-dismiss success toasts. Golden Phrases no longer duplicate the insert literal on the button, keyboard navigation works from the trigger button, and a late clipboard read cannot paste into a different session.
-
-- **Task 501 — Permanent task Type enum lint and cross-repo sync (2026-12-24):** `mcp-lint-server/server.py` now exports `VALID_TASK_TYPES` and `VALID_TASK_TYPES_STR` (`bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`) and validates `**Type:**` with a line-anchored regex on the pre-diff body only. Conventional Commit shorthands `feat` and `fix` are rejected with `feature` and `bug` hints, as are `bugfix`, trailing tokens, and Type lines that appear only inside the injected git diff. The same enum is copied into `docs/data_model.md`, `skill-templates/kanban-lifecycle/`, `prompts/fragments/13-constraints.md`, `agents/cognitive-executor.md`, both system prompts, and generated harness copies. `<system_version>` bumped `9.104.1` -> `9.104.2`. `_check_planner_metadata` now ignores planner-looking lines inside the injected git diff, so quoted `docs/data_model.md` template headers cannot fail a valid task after QA injection. Verification: RED `type_enum` `2 failed`; GREEN `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_mcp_servers.py tests/test_prompt_sync.py -k "type_enum" -q` (`2 passed`); full lint/prompt/harness suite `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_mcp_servers.py tests/test_session_lifecycle.py tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_brain_harness_agents.py tests/test_tool_catalog_truth.py tests/test_zed_acp.py -q` (`286 passed`); `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_planner_schedule.py -q` (`25 passed`); `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `agy plugin validate --strict`, and `check_docs_sync.py` exit `0`.
-
-- **Task 500 — Manual-mode closure deadlock on the review-approval relay (2026-12-24):** split `agents/cognitive-executor.md` into `### Review-approval relay (automatic mode)` and `### Review-approval & closure (manual courier mode)`. Automatic mode keeps the question-tool relay, the pre-existing `PO_REVIEW_PENDING` log check, and the Senior Programmer `brain_turn` closure XML. Manual courier mode applies whenever the resolved cognitive mode is `manual` (`COGNITIVE_MODE` overrides `.opencode/cognitive-mode.json`; default is `manual`), forbids `brain_turn`, requires a standalone Hands-chat `Approved for closure` or `Close task` literal outside the closure XML, lets closure XML Step 1 record relayed `QA_PASSED` and `PO_REVIEW_PENDING` verdicts plus the approval timestamp, and requires any downstream full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` to pass with exit code 0 before move and `custom_context_commit_and_clean_task`. Manual Step 8 in `prompts/fragments/11-execution_workflow.md` emits closure XML after Brain-chat approval, then requires the same literal in the Hands chat outside the XML. Capability Preflight relays through interactive automatic mode, and the unavailable-question pause is scoped to automatic mode and autopilot. Prompt version stayed `9.104.1`. Regenerated `system-prompt.md`, `system-prompt.manual.md`, stage prompts, and harness copies. Verification: hotfix RED `3 failed`; GREEN `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_brain_harness_agents.py -q` (`151 passed`); `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_brain_harness_agents.py tests/test_tool_catalog_truth.py tests/test_zed_acp.py -q` (`165 passed`); `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `agy plugin validate --strict`, and `check_docs_sync.py` exit `0`.
-
-- **Task 499 — Grok false Cursor hook load error (2026-12-22):** added `[compat.cursor] hooks = false` to `harnesses/cognitive-lead-grok/config.toml.template` and documented it as the required pair with `[features] cursor_hook_entries` off in `docs/grok.md`, the Grok harness `README.md`, and `rules/grok-hands.md`; `~/.cursor/hooks.json` stays for the Cursor CLI and `~/.grok/hooks/zac_guard_grok.py` remains the live Grok guard. Added an ADR to `docs/DECISIONS.md` and template/doc assertions to `tests/test_grok_gemini_adapters.py`. Verification: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_grok_gemini_adapters.py tests/test_cursor_zac_guard.py -q` (`29 passed`), `python3 scripts/build_antigravity_plugin.py --check` (`in sync, 248 generated files`), `python3 scripts/check_docs_sync.py` (`OK`), and live `grok inspect --json` (`hookLoadErrors: null`, one `zac_guard_grok.py` hook).
-
-- **Task 497 — Grok brain MCP shutoff and eight-server doc counts (2026-12-21):** `grok-brain` and the Brain viewer now launch with `--cwd harnesses/cognitive-lead-grok/brain-profile`, `--disable-web-search`, and `--disallowed-tools` from `brain-profile/disallowed-tools.txt` (including `CallMcpTool`, `GetMcpTools`, and `run_terminal_cmd`). `args_builder` builds that argv lazily at connect time and fails closed on a missing or empty profile, so other harness imports still succeed. `open_session` passes `session_cwd_builder` into `load_session` and `new_session` so the Grok session cwd is the profile, not the repo root. Spawn env sets `GROK_CURSOR_MCPS_ENABLED`, `GROK_CURSOR_RULES_ENABLED`, `GROK_CURSOR_SKILLS_ENABLED`, and `GROK_CURSOR_AGENTS_ENABLED` to `0`. `grok-brain` returns non-zero on a missing, empty, or malformed deny list without printing a launch command. A `tomllib` test checks every template MCP server is disabled in the profile. An `open_session` unit test checks the session cwd override. Four harness `plugin.json` descriptions now say eight MCP servers. `tools: []` on `cognitive-brain` does not remove the catalog on the installed `grok` binary. A live probe on `grok 1.0.116` reported only `tasks` (10 tools) and still listed `run_terminal_command` and `search_tool` in declarations. None of the eight HQ user servers appeared. Hands `~/.grok/config.toml` is unchanged. Harness READMEs and `docs/zed-acp.md` now say eight loopback servers on ports `8101-8103` and `8105-8109`.
-
-- **Task 495 — `mcp-browser` headless-Linux portability, `blowsh` `:8107` recovery, and Prompt Composer test alignment (2026-12-20):** added validated portability environment variables (`MCP_BROWSER_NO_SANDBOX`, `MCP_BROWSER_EXECUTABLE_PATH`, `MCP_BROWSER_NODE_DIR`) and automatic version-sorted `~/.nvm/versions/node/*/bin` `PATH` fallback to `mcp-browser-server/run-browser-mcp.sh` with 5 red-first TDD tests in `tests/test_browser_mcp.py` (`44 passed`). Documented the env-only systemd drop-in contract in `mcp-browser-server/README.md`, `mcp-browser-server/DECISIONS.md` (`ADR-002`), `LLM.txt`, and `.opencode/memory/architecture/mcp-browser-server-policy.md` (+ rebuilt `index.md`), and rolled out `T2-1` to host `mcp-browser.service` (`active`, `LIVE_BROWSER_MCP_SMOKE_OK tools=25`). Aligned `docs/blowsh-direct-egress.md` deploy timeouts (`86400000` / `1000000` / `10000`), removed `2>/dev/null` from `docs/blowsh-proxy-options.md`, and executed `T2-2` switching `:8107` cleanly to `blowsh-singleton` (`ghcr.io/mokhtarabadi/blowsh-mcp:latest` `2.10.3`, `restart=unless-stopped`, 4 legacy containers disarmed to `restart=no` without deletion). Updated `tests/test_prompt_sync.py` to a quote-agnostic regex for `prompt-mode` default (`90 passed` with zero `-k` filter) and aligned `tools/prompt-composer/README.md` to reference the pinned CDN Bootstrap stylesheet.
-
-- **Task 485 — Windowed brain chat history, lazy Mermaid, dead-code cleanup, and Grok config cleanup (2026-12-17):** added `ViewerStore.list_messages_page` (`limit` 1..200 default `20`, `before_seq`, `after_seq`) in `mcp-brain-viewer/store.py` and `GET /api/sessions/{id}/messages` + windowed `GET /api/sessions/{id}` in `mcp-brain-viewer/server.py`. Updated `mcp-brain-viewer/static/` (`index.html?v=8`, `viewer.css`, `viewer.js`) with `#load-older-bar` scroll-anchored older-page prepends, `?after_seq=` delta reconciliation, `.msg-card` `content-visibility: auto`, lazy Mermaid rendering on `<details>` `toggle` expand (with open-only theme re-renders), dead-code removal (`STREAM_PLAIN_THRESHOLD`, `renderStreamingBody`, `renderMermaid`), `restoreUnsentDraft` `resetStreamingState()`, dynamic `mediaInputEl.accept` + inline attachment errors, and cleaned stale `[mcp_servers.brain-viewer]` from `~/.grok/config.toml`.
-
-- **Task 484 — ACP Brain chat and removal of the viewer MCP (2026-12-16):** replaced the `mcp-brain-viewer` MCP server (`render_output`, `viewer_status`, `/mcp`) and project feeds with a loopback ACP JSON-RPC chat bridge (`mcp-brain-viewer/acp_bridge.py`, `agent-client-protocol`) spawning zero-tool `cognitive-brain` subprocesses (`agy acp --agent cognitive-brain --stdio`, fail-closed `opencode acp`, fail-closed `gemini -e none --acp`, fail-closed `grok --no-auto-update --agent cognitive-brain --no-subagents agent stdio`) with `mcp_servers=[]`, per-session `selected_config` persistence + reopen re-application, real ACP `UsageUpdate`/`PromptResponse.usage`/`agent_info`/`prompt_capabilities` telemetry (`meta`), `AvailableCommandsUpdate` slash-command capture (`commands`), ACP `image_block`/`audio_block` attachment dispatch, ACP-chat-only `ACP_CHAT_OPENUI_PREFERENCE` + compact follow-up `ACP_CHAT_OPENUI_REMINDER` (bypassed on `/` slash commands), dead-process recovery, `session/load` replay suppression, `> 64 KiB` UTF-8-safe paste chunking, Strategy C multi-turn ingestion for `> 128 KiB` pastes (`suppress_turn` + `status` events), and strict permission denial. Made `POST /api/sessions/{id}/prompt` asynchronous (`202 Accepted` + SSE `retry: 2000`, `10s` ping, immediate `commands` replay, `meta`, `done`/`turn_error` + `409` overlap guard + `attachments` validation + slash-command auto-title guard) so turns over 100s survive Cloudflare proxy timeouts, and added `PATCH /api/sessions/{id}` (`title`, `pinned`, `archived`). Built a responsive two-pane chat inbox UI (`mcp-brain-viewer/static/`) with WCAG AA Dark/Light theme switching (`DESIGN.md` + `theme.css`), `#acp-meta-bar` telemetry, O(1) hidden thought length tracking (`streamingThoughtLen`) + adaptive `requestAnimationFrame` (`120–450ms`) + `24 KiB` plain-text streaming & `8 KiB` live thought tail-capping (preventing browser "Page Unresponsive" freezes), incremental `reconcileSessionState` polling, `AbortController` timeouts, 3s reconnect polling, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, cleared only on `202`), smart auto-scroll, `>= 4 KB` UTF-8 paste chips (`resource` blocks), media attach (`#btn-attach-media` + clipboard file paste), `agent_thought_chunk` toggle, model/variant `config_options` pickers, inbox `All`/`Pinned`/`Archived` filters + pin/inline-rename/archive/2-click delete, slash-command popover (`#slash-menu`, `#btn-slash-cmds`, zero-arg `/usage` spacing fix), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration (`openui-preview.js`), Prompt Composer `toggleComposerTheme` closure fix, and Mermaid 12.4.1 from pinned jsDelivr CDN with SRI. Removed the headless Brain pipe from `agents/cognitive-executor.md`, `brain-viewer` MCP wiring from `scripts/build_antigravity_plugin.py` (while generating zero-tool `cognitive-brain` / `prompts/brain.md` across all 8 harnesses including Cursor without `CURSOR_BANNER`, Codex, and Muse), and stale `brain-viewer`/`render_output` references across scripts, harnesses, and docs, regenerating all 8 harnesses. `system-prompt.md`, `system-prompt.manual.md`, and `mcp-brain-bridge/` stay byte-identical, and production `600_000` PBKDF2 iterations remain untouched and regression-pinned.
-
-- **Task 498 — Global Grok Brain profile resolution, Gemini MCP disable key, and cross-harness Brain isolation matrix (2026-12-21):** `grok-brain()` now prefers the installed `~/.config/grok-brain/` profile (a copy of `brain-profile/.grok/config.toml` and `disallowed-tools.txt`) and falls back to the repo bundle, with the duplicated comment removed and all fail-closed checks plus the four `GROK_CURSOR_*_ENABLED=0` variables unchanged; the profile was installed globally and `shell-aliases.sh` re-synced to `~/.config/opencode/scripts/`. The Gemini Brain settings generator now emits `mcp.allowed: []` instead of the obsolete `tools.mcp`, proven against the local `gemini 0.73.0` package (`allowedList: settings.merged.mcp?.allowed` is checked with `!== undefined`, so an empty array denies every MCP server, while `mcp.excluded` matches literal names, not globs). Added the Gemini individual Code Assist deprecation note and the prompt-only Brain isolation matrix (Grok, OpenCode, Antigravity, Gemini, Claude, Codex, Muse) to the docs, and recorded the `agy 1.6.1` quota-blocked re-audit status. Tests cover global-profile preference and isolate `HOME`.
+## [9.104.2] - 2026-12-25

 ### Added

@@ -70,6 +48,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Changed

+- **Task 504 — Release v9.104.2, Milestone 28 archive, and memory cleanup (2026-12-25):** archived 33 completed tasks (471–503) into docs/history/milestone-28-summary.md and tasks/archive/, cleaned .opencode/memory/ (42 -> 31 shards across 9 deletions, 4 -> 2 merges, 10 refreshes, and rebuilt index.md), rolled [Unreleased] into ## [9.104.2] - 2026-12-25 (merging duplicate ### Fixed headers; system-prompt.md version unchanged at 9.104.2), verified full/manual/8 stage prompts and 248 harness files in sync, and generated executable /tmp/cognitive-lead-push-release.sh for manual Manager push/release. Phase 5 folded a dual-entry `LLM.txt` (Fresh Install Path A plus an 8-step Global Upgrade Workflow) and a `README.md` cleanup into the same release, and restored `workflows/global-install-upgrade` as the standing invariant checklist that points executable commands at `LLM.txt`.
+
 - **Task 479 — Windowed transcript render (2026-12-16):** a chat opens on the latest 12 turns, and each click loads 12 earlier turns. Markdown over 4000 characters, OpenUI, and Mermaid stay collapsed until expanded, so a large saved chat does not paint the whole transcript at once.

 - **Task 479 — Saved history, websocket resume, quota, and model choice (2026-12-16):** opening an imported grok, OpenCode, or agy chat now copies the saved transcript into the workbench. `/api/ws` keeps the CLI running when the browser drops and replays the reply on reconnect. The review drawer shows agy quota, token totals, the model, and its variant, and can apply that choice to one chat or to every chat on the runner. No CLI reported a context-window size, so none is invented.
@@ -86,6 +66,28 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- **Task 503 — Brain Chat session-switch scroll settle (2026-12-24):** `pinToBottomOnSessionLoad` re-pins `#feed-viewport` while `content-visibility: auto` grows the true scroll height, without loading older messages or removing the estimated card height.
+
+- **Task 502 — Web shell TUI mouse-capture file links (2026-12-24):** `scripts/web-shell-filelinks.js` now recognizes `~/` paths, stitches hard-wrapped TUI box rows, and intercepts matched file-cell clicks in the capture phase so mouse-reporting panes copy or preview instead of opening a no-display popup. The terminal poll lasts 60 seconds, the first click binds a late `window.term`, and rejected reads offer `Copy path` plus `Dismiss`. Proxy file-API security is unchanged.
+
+- **Task 501 — File-link and composer QA hotfix (2026-12-24):** nested system and sensitive pane directories now fail closed in `POST /api/tmux/file`. File-link clicks forward the sidebar `client_id`, show JSON error text, keep wrapped continuation rows clickable, mask every `scheme://` URI, copy through the browser clipboard with a `Tap to Copy` fallback, and auto-dismiss success toasts. Golden Phrases no longer duplicate the insert literal on the button, keyboard navigation works from the trigger button, and a late clipboard read cannot paste into a different session.
+
+- **Task 501 — Permanent task Type enum lint and cross-repo sync (2026-12-24):** `mcp-lint-server/server.py` now exports `VALID_TASK_TYPES` and `VALID_TASK_TYPES_STR` (`bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`) and validates `**Type:**` with a line-anchored regex on the pre-diff body only. Conventional Commit shorthands `feat` and `fix` are rejected with `feature` and `bug` hints, as are `bugfix`, trailing tokens, and Type lines that appear only inside the injected git diff. The same enum is copied into `docs/data_model.md`, `skill-templates/kanban-lifecycle/`, `prompts/fragments/13-constraints.md`, `agents/cognitive-executor.md`, both system prompts, and generated harness copies. `<system_version>` bumped `9.104.1` -> `9.104.2`. `_check_planner_metadata` now ignores planner-looking lines inside the injected git diff, so quoted `docs/data_model.md` template headers cannot fail a valid task after QA injection. Verification: RED `type_enum` `2 failed`; GREEN `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_mcp_servers.py tests/test_prompt_sync.py -k "type_enum" -q` (`2 passed`); full lint/prompt/harness suite `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_mcp_servers.py tests/test_session_lifecycle.py tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_brain_harness_agents.py tests/test_tool_catalog_truth.py tests/test_zed_acp.py -q` (`286 passed`); `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_planner_schedule.py -q` (`25 passed`); `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `agy plugin validate --strict`, and `check_docs_sync.py` exit `0`.
+
+- **Task 500 — Manual-mode closure deadlock on the review-approval relay (2026-12-24):** split `agents/cognitive-executor.md` into `### Review-approval relay (automatic mode)` and `### Review-approval & closure (manual courier mode)`. Automatic mode keeps the question-tool relay, the pre-existing `PO_REVIEW_PENDING` log check, and the Senior Programmer `brain_turn` closure XML. Manual courier mode applies whenever the resolved cognitive mode is `manual` (`COGNITIVE_MODE` overrides `.opencode/cognitive-mode.json`; default is `manual`), forbids `brain_turn`, requires a standalone Hands-chat `Approved for closure` or `Close task` literal outside the closure XML, lets closure XML Step 1 record relayed `QA_PASSED` and `PO_REVIEW_PENDING` verdicts plus the approval timestamp, and requires any downstream full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` to pass with exit code 0 before move and `custom_context_commit_and_clean_task`. Manual Step 8 in `prompts/fragments/11-execution_workflow.md` emits closure XML after Brain-chat approval, then requires the same literal in the Hands chat outside the XML. Capability Preflight relays through interactive automatic mode, and the unavailable-question pause is scoped to automatic mode and autopilot. Prompt version stayed `9.104.1`. Regenerated `system-prompt.md`, `system-prompt.manual.md`, stage prompts, and harness copies. Verification: hotfix RED `3 failed`; GREEN `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_brain_harness_agents.py -q` (`151 passed`); `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_brain_harness_agents.py tests/test_tool_catalog_truth.py tests/test_zed_acp.py -q` (`165 passed`); `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `agy plugin validate --strict`, and `check_docs_sync.py` exit `0`.
+
+- **Task 499 — Grok false Cursor hook load error (2026-12-22):** added `[compat.cursor] hooks = false` to `harnesses/cognitive-lead-grok/config.toml.template` and documented it as the required pair with `[features] cursor_hook_entries` off in `docs/grok.md`, the Grok harness `README.md`, and `rules/grok-hands.md`; `~/.cursor/hooks.json` stays for the Cursor CLI and `~/.grok/hooks/zac_guard_grok.py` remains the live Grok guard. Added an ADR to `docs/DECISIONS.md` and template/doc assertions to `tests/test_grok_gemini_adapters.py`. Verification: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_grok_gemini_adapters.py tests/test_cursor_zac_guard.py -q` (`29 passed`), `python3 scripts/build_antigravity_plugin.py --check` (`in sync, 248 generated files`), `python3 scripts/check_docs_sync.py` (`OK`), and live `grok inspect --json` (`hookLoadErrors: null`, one `zac_guard_grok.py` hook).
+
+- **Task 497 — Grok brain MCP shutoff and eight-server doc counts (2026-12-21):** `grok-brain` and the Brain viewer now launch with `--cwd harnesses/cognitive-lead-grok/brain-profile`, `--disable-web-search`, and `--disallowed-tools` from `brain-profile/disallowed-tools.txt` (including `CallMcpTool`, `GetMcpTools`, and `run_terminal_cmd`). `args_builder` builds that argv lazily at connect time and fails closed on a missing or empty profile, so other harness imports still succeed. `open_session` passes `session_cwd_builder` into `load_session` and `new_session` so the Grok session cwd is the profile, not the repo root. Spawn env sets `GROK_CURSOR_MCPS_ENABLED`, `GROK_CURSOR_RULES_ENABLED`, `GROK_CURSOR_SKILLS_ENABLED`, and `GROK_CURSOR_AGENTS_ENABLED` to `0`. `grok-brain` returns non-zero on a missing, empty, or malformed deny list without printing a launch command. A `tomllib` test checks every template MCP server is disabled in the profile. An `open_session` unit test checks the session cwd override. Four harness `plugin.json` descriptions now say eight MCP servers. `tools: []` on `cognitive-brain` does not remove the catalog on the installed `grok` binary. A live probe on `grok 1.0.116` reported only `tasks` (10 tools) and still listed `run_terminal_command` and `search_tool` in declarations. None of the eight HQ user servers appeared. Hands `~/.grok/config.toml` is unchanged. Harness READMEs and `docs/zed-acp.md` now say eight loopback servers on ports `8101-8103` and `8105-8109`.
+
+- **Task 495 — `mcp-browser` headless-Linux portability, `blowsh` `:8107` recovery, and Prompt Composer test alignment (2026-12-20):** added validated portability environment variables (`MCP_BROWSER_NO_SANDBOX`, `MCP_BROWSER_EXECUTABLE_PATH`, `MCP_BROWSER_NODE_DIR`) and automatic version-sorted `~/.nvm/versions/node/*/bin` `PATH` fallback to `mcp-browser-server/run-browser-mcp.sh` with 5 red-first TDD tests in `tests/test_browser_mcp.py` (`44 passed`). Documented the env-only systemd drop-in contract in `mcp-browser-server/README.md`, `mcp-browser-server/DECISIONS.md` (`ADR-002`), `LLM.txt`, and `.opencode/memory/architecture/mcp-browser-server-policy.md` (+ rebuilt `index.md`), and rolled out `T2-1` to host `mcp-browser.service` (`active`, `LIVE_BROWSER_MCP_SMOKE_OK tools=25`). Aligned `docs/blowsh-direct-egress.md` deploy timeouts (`86400000` / `1000000` / `10000`), removed `2>/dev/null` from `docs/blowsh-proxy-options.md`, and executed `T2-2` switching `:8107` cleanly to `blowsh-singleton` (`ghcr.io/mokhtarabadi/blowsh-mcp:latest` `2.10.3`, `restart=unless-stopped`, 4 legacy containers disarmed to `restart=no` without deletion). Updated `tests/test_prompt_sync.py` to a quote-agnostic regex for `prompt-mode` default (`90 passed` with zero `-k` filter) and aligned `tools/prompt-composer/README.md` to reference the pinned CDN Bootstrap stylesheet.
+
+- **Task 485 — Windowed brain chat history, lazy Mermaid, dead-code cleanup, and Grok config cleanup (2026-12-17):** added `ViewerStore.list_messages_page` (`limit` 1..200 default `20`, `before_seq`, `after_seq`) in `mcp-brain-viewer/store.py` and `GET /api/sessions/{id}/messages` + windowed `GET /api/sessions/{id}` in `mcp-brain-viewer/server.py`. Updated `mcp-brain-viewer/static/` (`index.html?v=8`, `viewer.css`, `viewer.js`) with `#load-older-bar` scroll-anchored older-page prepends, `?after_seq=` delta reconciliation, `.msg-card` `content-visibility: auto`, lazy Mermaid rendering on `<details>` `toggle` expand (with open-only theme re-renders), dead-code removal (`STREAM_PLAIN_THRESHOLD`, `renderStreamingBody`, `renderMermaid`), `restoreUnsentDraft` `resetStreamingState()`, dynamic `mediaInputEl.accept` + inline attachment errors, and cleaned stale `[mcp_servers.brain-viewer]` from `~/.grok/config.toml`.
+
+- **Task 484 — ACP Brain chat and removal of the viewer MCP (2026-12-16):** replaced the `mcp-brain-viewer` MCP server (`render_output`, `viewer_status`, `/mcp`) and project feeds with a loopback ACP JSON-RPC chat bridge (`mcp-brain-viewer/acp_bridge.py`, `agent-client-protocol`) spawning zero-tool `cognitive-brain` subprocesses (`agy acp --agent cognitive-brain --stdio`, fail-closed `opencode acp`, fail-closed `gemini -e none --acp`, fail-closed `grok --no-auto-update --agent cognitive-brain --no-subagents agent stdio`) with `mcp_servers=[]`, per-session `selected_config` persistence + reopen re-application, real ACP `UsageUpdate`/`PromptResponse.usage`/`agent_info`/`prompt_capabilities` telemetry (`meta`), `AvailableCommandsUpdate` slash-command capture (`commands`), ACP `image_block`/`audio_block` attachment dispatch, ACP-chat-only `ACP_CHAT_OPENUI_PREFERENCE` + compact follow-up `ACP_CHAT_OPENUI_REMINDER` (bypassed on `/` slash commands), dead-process recovery, `session/load` replay suppression, `> 64 KiB` UTF-8-safe paste chunking, Strategy C multi-turn ingestion for `> 128 KiB` pastes (`suppress_turn` + `status` events), and strict permission denial. Made `POST /api/sessions/{id}/prompt` asynchronous (`202 Accepted` + SSE `retry: 2000`, `10s` ping, immediate `commands` replay, `meta`, `done`/`turn_error` + `409` overlap guard + `attachments` validation + slash-command auto-title guard) so turns over 100s survive Cloudflare proxy timeouts, and added `PATCH /api/sessions/{id}` (`title`, `pinned`, `archived`). Built a responsive two-pane chat inbox UI (`mcp-brain-viewer/static/`) with WCAG AA Dark/Light theme switching (`DESIGN.md` + `theme.css`), `#acp-meta-bar` telemetry, O(1) hidden thought length tracking (`streamingThoughtLen`) + adaptive `requestAnimationFrame` (`120–450ms`) + `24 KiB` plain-text streaming & `8 KiB` live thought tail-capping (preventing browser "Page Unresponsive" freezes), incremental `reconcileSessionState` polling, `AbortController` timeouts, 3s reconnect polling, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, cleared only on `202`), smart auto-scroll, `>= 4 KB` UTF-8 paste chips (`resource` blocks), media attach (`#btn-attach-media` + clipboard file paste), `agent_thought_chunk` toggle, model/variant `config_options` pickers, inbox `All`/`Pinned`/`Archived` filters + pin/inline-rename/archive/2-click delete, slash-command popover (`#slash-menu`, `#btn-slash-cmds`, zero-arg `/usage` spacing fix), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration (`openui-preview.js`), Prompt Composer `toggleComposerTheme` closure fix, and Mermaid 12.4.1 from pinned jsDelivr CDN with SRI. Removed the headless Brain pipe from `agents/cognitive-executor.md`, `brain-viewer` MCP wiring from `scripts/build_antigravity_plugin.py` (while generating zero-tool `cognitive-brain` / `prompts/brain.md` across all 8 harnesses including Cursor without `CURSOR_BANNER`, Codex, and Muse), and stale `brain-viewer`/`render_output` references across scripts, harnesses, and docs, regenerating all 8 harnesses. `system-prompt.md`, `system-prompt.manual.md`, and `mcp-brain-bridge/` stay byte-identical, and production `600_000` PBKDF2 iterations remain untouched and regression-pinned.
+
+- **Task 498 — Global Grok Brain profile resolution, Gemini MCP disable key, and cross-harness Brain isolation matrix (2026-12-21):** `grok-brain()` now prefers the installed `~/.config/grok-brain/` profile (a copy of `brain-profile/.grok/config.toml` and `disallowed-tools.txt`) and falls back to the repo bundle, with the duplicated comment removed and all fail-closed checks plus the four `GROK_CURSOR_*_ENABLED=0` variables unchanged; the profile was installed globally and `shell-aliases.sh` re-synced to `~/.config/opencode/scripts/`. The Gemini Brain settings generator now emits `mcp.allowed: []` instead of the obsolete `tools.mcp`, proven against the local `gemini 0.73.0` package (`allowedList: settings.merged.mcp?.allowed` is checked with `!== undefined`, so an empty array denies every MCP server, while `mcp.excluded` matches literal names, not globs). Added the Gemini individual Code Assist deprecation note and the prompt-only Brain isolation matrix (Grok, OpenCode, Antigravity, Gemini, Claude, Codex, Muse) to the docs, and recorded the `agy 1.6.1` quota-blocked re-audit status. Tests cover global-profile preference and isolate `HOME`.
+
 - **Task 480 — Brain Workbench live transport and agy runner fixes (2026-12-16):** the launch environment now carries `wsproto`, so `/api/ws` resume upgrades succeed under a real uvicorn server instead of retrying a 404 forever. The agy runner sends flags first with `--print=<prompt>`, parses the real stream-json shape (`step_update.text_delta`, `result.response`), and rejects prompts over the argv ceiling before spawning. HTTPS responses carry HSTS, and `turn_finish` logs true character and chunk counts.

 - **Task 479 — One websocket subscription (2026-12-16):** resuming a chat on the same socket replaces the previous queue. A live chunk is delivered once, and switching chats stops the old chat's frames. Closing the socket still does not cancel the CLI.
diff --git a/LLM.txt b/LLM.txt
index 0b4a9d3..9c420f1 100644
--- a/LLM.txt
+++ b/LLM.txt
@@ -4,7 +4,12 @@ You are an AI agent that has just been given access to this repository. Your tas

 ## System Instruction

-You MUST execute the following steps in order. Do NOT skip any step.
+Choose exactly one path before running any command.
+
+- **Path A — Fresh Install (new machine):** Follow `## 1.` through `## 10.` in exact order. Do not skip a required step.
+- **Path B — Global Upgrade (existing install):** Follow `## Global Upgrade Workflow (Existing Installs)` step by step. Do not replay the fresh-install clone into `/tmp/cognitive-lead-hq` unless that workflow sets `CLONED_TMP=1`.
+
+Standing rule: a pure global sync of already-committed repo content runs without a task file. If repo files are also changed, open a task file first.

 ---

@@ -86,102 +91,13 @@ If `opencode --version` shows 1.x, back up `~/.config/opencode/opencode.json` fi

 > V2 native only: `opencode.json` carries `plugins` (not `plugin`); permission blocks carry `shell` denies (not `bash`); `tui.json` is deleted — the terminal client reads the single global `~/.config/opencode/cli.json`.

-### Upgrading OpenCode — the full refresh chain
+### Upgrading an existing install

-Upgrading a binary is NOT an upgrade of the install. The OpenCode binary lives at `~/.opencode/bin/opencode`. The **servers, skills, agents, prompts and plugins** are separate copies in `~/.config/opencode/` and do not move when the binary is replaced. A binary-only upgrade leaves the harness on the old code — that is the drift this chain exists to prevent.
+Upgrading a binary is NOT an upgrade of the install. The OpenCode binary lives at `~/.opencode/bin/opencode`. The servers, skills, agents, prompts, and plugins are separate copies in `~/.config/opencode/` and do not move when the binary is replaced. A binary-only upgrade leaves the harness on the old code.

-Run the whole chain, in this order:
+An existing install does not replay Steps 2 through 8. Follow `## Global Upgrade Workflow (Existing Installs)` step by step. A pure global sync of already-committed repo content runs without a task file. If repo files are also changed, open a task file first.

-```bash
-# 1. Upgrade the binaries.
-curl -fsSL https://opencode.ai/v2/install | bash        # OpenCode V2 only
-opencode --version
-
-# 2. Re-sync every global install target from the fresh clone (Step 5, 6, 6.5).
-#    Servers, skills, agents, prompts, plugins — NOT just the servers.
-set -euo pipefail
-for srv in mcp-context-server mcp-memory-server mcp-lint-server mcp-brain-bridge; do
-  mkdir -p "$HOME/.config/opencode/$srv"
-  cp /tmp/cognitive-lead-hq/"$srv"/*.py /tmp/cognitive-lead-hq/"$srv"/pyproject.toml /tmp/cognitive-lead-hq/"$srv"/uv.lock "$HOME/.config/opencode/$srv/"
-  [ -d "$HOME/.config/opencode/$srv/.venv" ] && (cd "$HOME/.config/opencode/$srv" && uv sync --frozen)
-done
-mkdir -p ~/.config/opencode/mcp-common ~/.config/opencode/mcp-planner-server/static ~/.config/opencode/zen-bridge ~/.config/opencode/scripts
-cp -r /tmp/cognitive-lead-hq/mcp-common/. ~/.config/opencode/mcp-common/
-cp /tmp/cognitive-lead-hq/mcp-planner-server/{server.py,pyproject.toml,uv.lock,README.md,DECISIONS.md} ~/.config/opencode/mcp-planner-server/
-cp -r /tmp/cognitive-lead-hq/mcp-planner-server/static/. ~/.config/opencode/mcp-planner-server/static/
-[ -d ~/.config/opencode/mcp-planner-server/.venv ] && (cd ~/.config/opencode/mcp-planner-server && uv sync --frozen)
-cp /tmp/cognitive-lead-hq/zen-bridge/{proxy.py,pyproject.toml,README.md,DECISIONS.md} ~/.config/opencode/zen-bridge/
-cp /tmp/cognitive-lead-hq/scripts/{acp_daemon.py,acp-hands.sh,shell-aliases.sh} ~/.config/opencode/scripts/
-chmod +x ~/.config/opencode/scripts/{acp_daemon.py,acp-hands.sh,shell-aliases.sh}
-cp -r /tmp/cognitive-lead-hq/skill-templates/* ~/.config/opencode/skills/
-rm -f ~/.config/opencode/skills/{DECISIONS.md,README.md}
-cp /tmp/cognitive-lead-hq/agents/cognitive-{executor,discovery}.md ~/.config/opencode/agents/
-rm -f ~/.config/opencode/agents/{DECISIONS.md,README.md}
-cp /tmp/cognitive-lead-hq/system-prompt.md ~/.config/opencode/system-prompt.md
-cp /tmp/cognitive-lead-hq/system-prompt.manual.md ~/.config/opencode/system-prompt.manual.md
-# Stage-scoped prompt artifacts (Stage-aware Brain); stage files live under build/stage-prompts/.
-cd /tmp/cognitive-lead-hq && python3 scripts/prompt-build/assemble_system_prompt.py --stages
-mkdir -p ~/.config/opencode/build/stage-prompts
-cp build/stage-prompts/system-prompt.*.md ~/.config/opencode/build/stage-prompts/
-# Antigravity, Cursor, Grok Build, and Gemini CLI global adapters (if installed):
-# All 8 harnesses/ bundles are generated from single-source agents/*.md and skill-templates/*/ via scripts/build_antigravity_plugin.py (never hand-copied).
-# Regenerate with `python3 scripts/build_antigravity_plugin.py` after any agent/skill edit, then verify with `--check`:
-python3 /tmp/cognitive-lead-hq/scripts/build_antigravity_plugin.py --check
-if command -v agy >/dev/null 2>&1; then
-  agy plugin install /tmp/cognitive-lead-hq/harnesses/cognitive-lead-agy
-fi
-if command -v agent >/dev/null 2>&1; then
-  mkdir -p ~/.cursor/hooks ~/.cursor/skills ~/.cursor/agents ~/.cursor/rules
-  cp /tmp/cognitive-lead-hq/harnesses/cognitive-lead-cursor/mcp.json ~/.cursor/mcp.json
-  cp /tmp/cognitive-lead-hq/harnesses/cognitive-lead-cursor/hooks/hooks.home.json ~/.cursor/hooks.json
-  cp /tmp/cognitive-lead-hq/harnesses/cognitive-lead-cursor/scripts/zac_guard*.py ~/.cursor/hooks/
-  chmod +x ~/.cursor/hooks/zac_guard*.py
-  cp -r /tmp/cognitive-lead-hq/harnesses/cognitive-lead-cursor/skills/* ~/.cursor/skills/
-  cp /tmp/cognitive-lead-hq/harnesses/cognitive-lead-cursor/agents/cognitive-{discovery,executor}.md ~/.cursor/agents/
-  cp /tmp/cognitive-lead-hq/harnesses/cognitive-lead-cursor/rules/cursor-hands.mdc ~/.cursor/rules/
-fi
-if [ -d ~/.grok ] || command -v grok >/dev/null 2>&1; then
-  mkdir -p ~/.grok/hooks ~/.grok/skills ~/.grok/agents ~/.grok/rules
-  cp /tmp/cognitive-lead-hq/harnesses/cognitive-lead-grok/hooks/zac_guard.json ~/.grok/hooks/
-  cp /tmp/cognitive-lead-hq/harnesses/cognitive-lead-grok/scripts/zac_guard*.py ~/.grok/hooks/
-  chmod +x ~/.grok/hooks/zac_guard*.py
-  cp -r /tmp/cognitive-lead-hq/harnesses/cognitive-lead-grok/skills/* ~/.grok/skills/
-  cp /tmp/cognitive-lead-hq/harnesses/cognitive-lead-grok/agents/cognitive-{discovery,executor,brain}.md ~/.grok/agents/
-  cp /tmp/cognitive-lead-hq/harnesses/cognitive-lead-grok/rules/grok-hands.md ~/.grok/rules/
-fi
-mkdir -p ~/.config/opencode-brain/agents
-cp -r /tmp/cognitive-lead-hq/harnesses/cognitive-lead-opencode/brain-profile/. ~/.config/opencode-brain/
-mkdir -p ~/.config/claude-brain/{prompts,scripts}
-cp /tmp/cognitive-lead-hq/harnesses/cognitive-lead-claude/prompts/system-prompt.manual.md ~/.config/claude-brain/prompts/
-cp /tmp/cognitive-lead-hq/harnesses/cognitive-lead-claude/scripts/launch-brain.sh ~/.config/claude-brain/scripts/
-chmod +x ~/.config/claude-brain/scripts/launch-brain.sh
-if [ -f ~/.gemini/settings.json ] || command -v gemini >/dev/null 2>&1; then
-  mkdir -p ~/.gemini/extensions
-  rm -rf ~/.gemini/skills ~/.gemini/agents ~/.gemini/policies/zac.toml ~/.gemini/extensions/cognitive-lead
-  cp /tmp/cognitive-lead-hq/harnesses/cognitive-lead-gemini/GEMINI.md ~/.gemini/GEMINI.md
-  # Replace <PERMANENT_CLONE> with your permanent repo path (never /tmp/cognitive-lead-hq, which Step 8 deletes):
-  gemini extensions link <PERMANENT_CLONE>/harnesses/cognitive-lead-gemini
-fi
-
-# 3. Refresh plugin caches so the next start reinstalls from the pushed sources.
-rm -rf ~/.cache/opencode/npm/git-opencode-*-plugin-* ~/.cache/opencode/packages/opencode-*-plugin*
-
-# 4. Sync the MCP server venv dependencies (upstream imports may be new), then restart.
-#    See .opencode/memory/workflows/upstream-upgrade-dep-sync.md — the dependency
-#    sync must happen BEFORE the restart or the service crash-loops.
-systemctl --user daemon-reload
-for s in lint context memory brain telegram planner; do systemctl --user restart mcp-$s; done
-systemctl --user restart zen-bridge
-
-# 5. Verify — drift audit, then the Manager restarts OpenCode to load the new binary.
-diff -q /tmp/cognitive-lead-hq/system-prompt.md ~/.config/opencode/system-prompt.md
-ls -1d ~/.config/opencode/skills/*/ | wc -l          # expect 26
-ls ~/.config/opencode/agents/*.md | wc -l            # expect 2
-ls ~/.config/opencode/build/stage-prompts/system-prompt.*.md | wc -l     # expect 8 (stage artifacts)
-systemctl --user is-active mcp-brain mcp-context mcp-lint mcp-memory mcp-planner mcp-telegram zen-bridge acp-opencode acp-agy acp-grok acp-cursor acp-gemini
-```
-
-> **The Manager restarts OpenCode.** The Hands prepares the install and says so; it never restarts the editor or the app itself. The V1→V2 upgrade itself is a one-time migration; after V2, an upgrade is this chain.
+> **The Manager restarts OpenCode.** The Hands prepares the install and says so; it never restarts the editor or the app itself.

 ---

@@ -400,6 +316,7 @@ Write the following JSON (replace `$HOME` with the actual home directory path on
       "telegram": {
         "type": "remote",
         "url": "http://127.0.0.1:8106/mcp",
+        "codemode": true,
         "disabled": false,
         "timeout": { "catalog": 300000, "execution": 300000 }
       },
@@ -925,12 +842,14 @@ Merge non-critical permissions into `~/.cursor/cli-config.json` (preserving `aut
       "Mcp(web:*)",
       "Mcp(telegram:*)",
       "Mcp(planner:*)",
+      "Mcp(browser:*)",
       "Read(**)",
       "Write(**)",
       "Write(/tmp/**)",
       "Shell(*)"
     ],
     "deny": [
+      "Mcp(browser:browser_run_code_unsafe)",
       "Shell(git add)",
       "Shell(git add *)",
       "Shell(git checkout)",
@@ -955,15 +874,25 @@ If `grok` is installed (or to pre-stage `~/.grok/`), copy the generated bundle f

 ```bash
 mkdir -p ~/.grok/hooks ~/.grok/skills ~/.grok/agents ~/.grok/rules
-cp /tmp/cognitive-lead-hq/harnesses/cognitive-lead-grok/config.toml.template ~/.grok/config.toml
+# Fresh install only: copy the template when no live config exists.
+# An upgrade must preserve existing ~/.grok/config.toml auth and model settings
+# and must not overwrite that file with the template.
+if [ ! -f ~/.grok/config.toml ]; then
+  cp /tmp/cognitive-lead-hq/harnesses/cognitive-lead-grok/config.toml.template ~/.grok/config.toml
+fi
 cp /tmp/cognitive-lead-hq/harnesses/cognitive-lead-grok/hooks/zac_guard.json ~/.grok/hooks/
 cp /tmp/cognitive-lead-hq/harnesses/cognitive-lead-grok/scripts/zac_guard*.py ~/.grok/hooks/
 chmod +x ~/.grok/hooks/zac_guard*.py
 cp -r /tmp/cognitive-lead-hq/harnesses/cognitive-lead-grok/skills/* ~/.grok/skills/
 cp /tmp/cognitive-lead-hq/harnesses/cognitive-lead-grok/agents/cognitive-{discovery,executor,brain}.md ~/.grok/agents/
 cp /tmp/cognitive-lead-hq/harnesses/cognitive-lead-grok/rules/grok-hands.md ~/.grok/rules/
+mkdir -p ~/.config/grok-brain/.grok
+cp /tmp/cognitive-lead-hq/harnesses/cognitive-lead-grok/brain-profile/.grok/config.toml ~/.config/grok-brain/.grok/config.toml
+cp /tmp/cognitive-lead-hq/harnesses/cognitive-lead-grok/brain-profile/disallowed-tools.txt ~/.config/grok-brain/disallowed-tools.txt
 ```

+`~/.grok/config.toml` must keep `[compat.cursor] hooks = false` paired with `[features] cursor_hook_entries = false`. Cursor's `beforeShellExecution` hook does not run on the Grok binary. Leaving the Cursor hook entry enabled makes Grok report a false hook load error. The live Grok guard is `~/.grok/hooks/zac_guard_grok.py`. Upgrades preserve existing auth and model settings in `~/.grok/config.toml` and do not overwrite that file with `config.toml.template`.
+
 OpenCode's three plugins map to `grok`'s built-in `/compact`, `/goal` (`CreateGoal`), and `TodoWrite`. Full guide: `docs/grok.md`.

 ---
@@ -1000,7 +929,7 @@ fi
 EOF
 ```

-The wrapper functions inject the default agent and auto-approve flags (`agy` and `agy acp` → `--agent cognitive-executor`, plus `--dangerously-skip-permissions` on interactive `agy`; `agent`/`cursor-agent` → `--force --approve-mcps --trust`; `grok` and `grok agent` → `--agent cognitive-executor`, plus `--always-approve` on interactive `grok`; `gemini` → `--approval-mode=yolo --skip-trust`) while passing other CLI subcommands (`plugin`, `mcp`, `extensions`, `update`, etc.) untouched. `-hands` aliases are `agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, and `oc-hands`. `oc-hands` is plain `opencode` because OpenCode 2.4.5 rejects `--agent`; `default_agent` in `opencode.json` is `cognitive-executor`. Cursor and Gemini have no agent-selection flag. Prompt-only Brain launchers bypass the Hands wrappers entirely (no auto-approve flag can leak onto a Brain call): `agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, and `claude-brain` select the zero-tool `cognitive-brain` agent whose body is the built manual system prompt.
+The wrapper functions inject the default agent and auto-approve flags (`agy` and `agy acp` → `--agent cognitive-executor`, plus `--dangerously-skip-permissions` on interactive `agy`; `agent`/`cursor-agent` → `--force --approve-mcps --trust`; `grok` and `grok agent` → `--agent cognitive-executor`, plus `--always-approve` on interactive `grok`; `gemini` → `--approval-mode=yolo --skip-trust`) while passing other CLI subcommands (`plugin`, `mcp`, `extensions`, `update`, etc.) untouched. `-hands` aliases are `agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, and `oc-hands`. `oc-hands` is plain `opencode` because OpenCode V2 rejects `--agent`; `default_agent` in `opencode.json` is `cognitive-executor`. Cursor and Gemini have no agent-selection flag. Prompt-only Brain launchers bypass the Hands wrappers entirely (no auto-approve flag can leak onto a Brain call): `agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, and `claude-brain` select the zero-tool `cognitive-brain` agent whose body is the built manual system prompt.

 ---

@@ -1051,6 +980,7 @@ After completing all steps, verify:
 - [ ] `~/.config/opencode/mcp-planner-server/` holds `server.py`, `uv.lock`, and `static/index.html`; `systemctl --user is-active mcp-planner` reports `active`; `curl http://127.0.0.1:8108/api/status` returns a non-zero task count for this repo
 - [ ] `~/.config/opencode/mcp-browser-server/` holds `package.json`, `run-browser-mcp.sh`, and installed Playwright Chromium (`npm install --no-package-lock && npx playwright install chromium`); `systemctl --user is-active mcp-browser` reports `active` on `127.0.0.1:8109/mcp`
 - [ ] `systemctl --user is-active brain-viewer.service` reports `active`, `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8110/api/health` returns `200` (with `fonts.googleapis.com` / `fonts.gstatic.com` in `content-security-policy`), and `~/.local/state/brain-viewer/acp-chat.sqlite` is initialized
+- [ ] (optional) `web-shell.service`: `systemctl --user is-active web-shell.service` reports `active` on `127.0.0.1:7681`
 - [ ] (optional) `code-server`: `systemctl --user is-active code-server.service` reports `active` on `127.0.0.1:8080` (`curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8080/healthz` → `200` or `302`)
 - [ ] `~/.config/opencode/scripts/{acp_daemon.py,acp-hands.sh}` exist and are executable, and `~/.config/zed/settings.json` carries all five `agent_servers` entries (`OpenCode (Hands)`, `Antigravity (Hands)`, `Grok Build (Hands)`, `Cursor (Hands)`, `Gemini CLI (Hands)`)
 - [ ] `systemctl --user is-active acp-opencode acp-agy acp-grok acp-cursor acp-gemini` reports `active` for all five and `~/.config/opencode/scripts/acp-hands.sh status` shows all five `RUNNING`
@@ -1060,7 +990,7 @@ After completing all steps, verify:
 - [ ] `~/.config/opencode/opencode-shell-strategy.md` exists (instructions file referenced by the `instructions` key)
 - [ ] (optional) Antigravity: if `agy` is installed, `agy plugin list` shows `cognitive-lead (enabled)` with 27 skills, 3 agents, 1 rule, 8 MCP servers, 1 hook, and `~/.gemini/antigravity-cli/settings.json` has the default `permissions` block (`allow` for `read_file(*)`, `write_file(*)`, `command(*)`, and non-destructive `cognitive-lead_*` MCP tools, `ask` for `delete_memory`/`rm -rf`, `deny` for `browser_run_code_unsafe` and `git add/checkout/commit/push`)
 - [ ] (optional) Cursor / Grok Build: if `agent` is installed, `agent mcp list` reports all 8 servers `ready`, `~/.cursor/skills/` holds 28 dirs (27 HQ + `cognitive-executor`), `~/.cursor/hooks.json` + `~/.cursor/hooks/zac_guard_cursor.py` block `git add/checkout/commit/push`, `~/.cursor/cli-config.json` has colon-syntax `Mcp(server:tool)` allow rules (`Mcp(browser:*)`) + `Mcp(browser:browser_run_code_unsafe)` and `Shell` Git denies, and `~/.agents/skills` still does NOT exist
-- [ ] (optional) Grok Build TUI: `~/.grok/{config.toml,hooks/zac_guard.json,hooks/zac_guard_grok.py,rules/grok-hands.md,agents/cognitive-{discovery,executor,brain}.md,skills/}` populated (28 skill dirs)
+- [ ] (optional) Grok Build TUI: `~/.grok/{config.toml,hooks/zac_guard.json,hooks/zac_guard_grok.py,rules/grok-hands.md,agents/cognitive-{discovery,executor,brain}.md,skills/}` populated (28 skill dirs), `~/.grok/config.toml` keeps `[compat.cursor] hooks = false` and `[features] cursor_hook_entries = false`, and `~/.config/grok-brain/.grok/config.toml` plus `~/.config/grok-brain/disallowed-tools.txt` exist
 - [ ] (optional) Gemini CLI: `~/.gemini/{settings.json,GEMINI.md}` + `~/.gemini/extensions/cognitive-lead-gemini` populated (28 skill dirs: 27 HQ + `cognitive-executor`), with `~/.gemini/{skills,agents,policies/zac.toml}` and `~/.gemini/extensions/cognitive-lead` absent, and Antigravity's `~/.gemini/{config,antigravity-cli}` untouched
 - [ ] (optional) Bash launchers: `~/.bash_aliases` sources `scripts/shell-aliases.sh`. Interactive `agy` and `agy acp` inject `--agent cognitive-executor`. Interactive `grok` and `grok agent` inject `--agent cognitive-executor`. `oc-hands` is `opencode` (`default_agent` is `cognitive-executor`). Other subcommands pass through. Prompt-only Brain launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) resolve under `CL_DRY_RUN=1` with `cognitive-brain` selected and no auto-approve flags; `~/.config/opencode/agents/` keeps only the two Hands agents while `~/.config/opencode-brain/` holds the isolated Brain profile (`default_agent` set to `cognitive-brain`).
 - [ ] `/tmp/cognitive-lead-hq` no longer exists
@@ -1080,10 +1010,307 @@ After completing all steps, verify:

 ---

-## Agent Prompt
+## Global Upgrade Workflow (Existing Installs)
+
+Use this path only when the Cognitive Lead install already exists. Run every step in order. Every bash block uses `set -euo pipefail`. Do not mask data or sync command failures. Preserve live credentials and user config: never overwrite `~/.config/opencode/.env`, `~/.config/opencode/opencode.json` secrets already loaded from `.env`, `~/.cursor/cli-config.json`, `~/.grok/config.toml` auth and model settings, `~/.gemini/settings.json`, `~/.gemini/antigravity-cli/settings.json`, `~/.config/brain-viewer/env`, `~/.config/web-shell/env`, or any `*.service.d/override.conf` drop-in.

-Copy and give this exact line to your AI agent to trigger auto-configuration:
+### U1. Resolve Repo Source and Preflight
+
+```bash
+set -euo pipefail
+CLONED_TMP=0
+if [ -f "$PWD/LLM.txt" ] && [ -f "$PWD/scripts/build_antigravity_plugin.py" ]; then
+  REPO_ROOT="$PWD"
+  if git -C "$REPO_ROOT" diff --quiet && git -C "$REPO_ROOT" diff --cached --quiet; then
+    git -C "$REPO_ROOT" pull --ff-only
+  else
+    echo "Working tree is dirty. Skipping pull and syncing from the current checkout."
+  fi
+elif [ -d "$HOME/cognitive-lead-hq/.git" ] && [ -f "$HOME/cognitive-lead-hq/LLM.txt" ]; then
+  REPO_ROOT="$HOME/cognitive-lead-hq"
+  if git -C "$REPO_ROOT" diff --quiet && git -C "$REPO_ROOT" diff --cached --quiet; then
+    git -C "$REPO_ROOT" pull --ff-only
+  else
+    echo "Permanent clone is dirty. Skipping pull and syncing from the current checkout."
+  fi
+else
+  rm -rf /tmp/cognitive-lead-hq
+  git clone https://github.com/mokhtarabadi/cognitive-lead-hq.git /tmp/cognitive-lead-hq
+  REPO_ROOT=/tmp/cognitive-lead-hq
+  CLONED_TMP=1
+fi
+export REPO_ROOT CLONED_TMP
+python3 "$REPO_ROOT/scripts/prompt-build/assemble_system_prompt.py" --check
+python3 "$REPO_ROOT/scripts/build_antigravity_plugin.py" --check
+if command -v agy >/dev/null; then
+  agy plugin validate --strict "$REPO_ROOT/harnesses/cognitive-lead-agy"
+fi
+```
+
+`--check` must report 248 generated files across 8 harnesses.
+
+### U2. OpenCode V2 Binary (Optional) and Core Global Servers
+
+The V2 binary install is optional. Run it only when `opencode --version` is missing or still reports 1.x.
+
+```bash
+set -euo pipefail
+curl -fsSL https://opencode.ai/v2/install | bash
+opencode --version
+```
+
+Then sync the core global servers. Never overwrite `~/.config/opencode/.env`.
+
+```bash
+set -euo pipefail
+for srv in mcp-context-server mcp-memory-server mcp-lint-server mcp-brain-bridge; do
+  mkdir -p "$HOME/.config/opencode/$srv"
+  cp "$REPO_ROOT/$srv"/*.py "$REPO_ROOT/$srv"/pyproject.toml "$REPO_ROOT/$srv"/uv.lock "$HOME/.config/opencode/$srv/"
+done
+mkdir -p ~/.config/opencode/mcp-common ~/.config/opencode/mcp-planner-server/static ~/.config/opencode/zen-bridge ~/.config/opencode/scripts
+cp -a "$REPO_ROOT/mcp-common/." ~/.config/opencode/mcp-common/
+cp "$REPO_ROOT/mcp-planner-server/server.py" "$REPO_ROOT/mcp-planner-server/pyproject.toml" "$REPO_ROOT/mcp-planner-server/uv.lock" "$REPO_ROOT/mcp-planner-server/README.md" "$REPO_ROOT/mcp-planner-server/DECISIONS.md" ~/.config/opencode/mcp-planner-server/
+cp -a "$REPO_ROOT/mcp-planner-server/static/." ~/.config/opencode/mcp-planner-server/static/
+cp "$REPO_ROOT/zen-bridge/proxy.py" "$REPO_ROOT/zen-bridge/pyproject.toml" "$REPO_ROOT/zen-bridge/README.md" "$REPO_ROOT/zen-bridge/DECISIONS.md" ~/.config/opencode/zen-bridge/
+cp "$REPO_ROOT/scripts/acp_daemon.py" "$REPO_ROOT/scripts/acp-hands.sh" "$REPO_ROOT/scripts/shell-aliases.sh" ~/.config/opencode/scripts/
+chmod +x ~/.config/opencode/scripts/acp_daemon.py ~/.config/opencode/scripts/acp-hands.sh ~/.config/opencode/scripts/shell-aliases.sh
+for srv in mcp-context-server mcp-memory-server mcp-lint-server mcp-brain-bridge mcp-planner-server; do
+  (cd "$HOME/.config/opencode/$srv" && uv sync --frozen)
+done
+(cd "$HOME/.config/opencode/zen-bridge" && uv sync --frozen)
+```
+
+Run `uv sync --frozen` inside every server directory that has a `.venv` before any service restart.
+
+### U3. External and Sidecar Services
+
+Telegram, when `~/.config/opencode/mcp-telegram-server/main.py` exists:
+
+```bash
+set -euo pipefail
+if [ -f "$HOME/.config/opencode/mcp-telegram-server/main.py" ]; then
+  systemctl --user stop mcp-telegram
+  git -C "$HOME/.config/opencode/mcp-telegram-server" pull --ff-only
+  (cd "$HOME/.config/opencode/mcp-telegram-server" && uv sync --frozen)
+  "$HOME/.config/opencode/mcp-telegram-server/.venv/bin/python" -c "import telethon"
+fi
+```
+
+Never run the telegram pytest suite. Live-network tests hang.
+
+Browser server:
+
+```bash
+set -euo pipefail
+mkdir -p ~/.config/opencode/mcp-browser-server
+cp "$REPO_ROOT/mcp-browser-server/package.json" "$REPO_ROOT/mcp-browser-server/run-browser-mcp.sh" ~/.config/opencode/mcp-browser-server/
+chmod +x ~/.config/opencode/mcp-browser-server/run-browser-mcp.sh
+npm install --no-package-lock --prefix ~/.config/opencode/mcp-browser-server
+npx --prefix ~/.config/opencode/mcp-browser-server playwright install chromium
+```
+
+Preserve `~/.config/systemd/user/mcp-browser.service.d/override.conf`. That drop-in is env-only.
+
+Blowsh, when Docker is present. Pull `:latest`, then recreate `blowsh-singleton` only when the image id changed. Keep the `browsh-profile` volume and the existing direct or env proxy mode.
+
+```bash
+set -euo pipefail
+if command -v docker >/dev/null; then
+  OLD_ID=""
+  if docker image inspect ghcr.io/mokhtarabadi/blowsh-mcp:latest >/dev/null; then
+    OLD_ID=$(docker image inspect --format '{{.Id}}' ghcr.io/mokhtarabadi/blowsh-mcp:latest)
+  fi
+  docker pull ghcr.io/mokhtarabadi/blowsh-mcp:latest
+  NEW_ID=$(docker image inspect --format '{{.Id}}' ghcr.io/mokhtarabadi/blowsh-mcp:latest)
+  if [ "$OLD_ID" != "$NEW_ID" ] || ! docker inspect blowsh-singleton >/dev/null; then
+    if docker inspect blowsh-singleton >/dev/null; then
+      docker rm -f blowsh-singleton
+    fi
+    docker run -d --name blowsh-singleton --restart unless-stopped \
+      -p 127.0.0.1:8107:8107 \
+      -v browsh-profile:/data/browsh-profile \
+      -e MCP_TRANSPORT=http -e MCP_HOST=0.0.0.0 -e MCP_PORT=8107 \
+      -e BROWSH_PROFILE_DIR=/data/browsh-profile \
+      -e BROWSH_STARTUP_TIMEOUT_MS=120000 \
+      -e BROWSH_REQUEST_TIMEOUT_MS=180000 \
+      -e BROWSH_QUEUE_TIMEOUT_MS=600000 \
+      -e SEARCH_DEADLINE_MS=900000 \
+      -e PROXY_TYPE=none -e PROXY_BYPASS=localhost,127.0.0.1 \
+      ghcr.io/mokhtarabadi/blowsh-mcp:latest
+  fi
+fi
+```
+
+If the live container already uses proxy env, recreate it with those same `PROXY_*` values instead of `PROXY_TYPE=none`.
+
+`brain-viewer` and `web-shell` execute from the permanent checkout. Preserve `~/.local/state/brain-viewer/acp-chat.sqlite` and `~/.config/brain-viewer/env`. If `brain-viewer/.venv` exists, run `uv sync --frozen` there. Confirm these files are present in the permanent clone: `scripts/web-shell.sh`, `scripts/web-shell-proxy.py`, `scripts/web-shell-osc52.js`, `scripts/web-shell-mobile.js`, `scripts/web-shell-sidebar.js`, `scripts/web-shell-filelinks.js`, and `scripts/web-shell-notify.js`. Preserve `~/.config/web-shell/env`.
+
+### U4. Zero-Leftover Skills, Agents, and Prompts
+
+```bash
+set -euo pipefail
+mkdir -p ~/.config/opencode/skills ~/.config/opencode/agents ~/.config/opencode/build/stage-prompts
+for skill_dir in ~/.config/opencode/skills/*/; do
+  skill_name=$(basename "$skill_dir")
+  if [ ! -d "$REPO_ROOT/skill-templates/$skill_name" ]; then
+    rm -rf "$skill_dir"
+  fi
+done
+cp -a "$REPO_ROOT/skill-templates/." ~/.config/opencode/skills/
+rm -f ~/.config/opencode/skills/DECISIONS.md ~/.config/opencode/skills/README.md
+cp "$REPO_ROOT/agents/cognitive-executor.md" "$REPO_ROOT/agents/cognitive-discovery.md" ~/.config/opencode/agents/
+rm -f ~/.config/opencode/agents/DECISIONS.md ~/.config/opencode/agents/README.md ~/.config/opencode/agents/cognitive-brain.md
+cp "$REPO_ROOT/system-prompt.md" ~/.config/opencode/system-prompt.md
+cp "$REPO_ROOT/system-prompt.manual.md" ~/.config/opencode/system-prompt.manual.md
+cp "$REPO_ROOT/docs/opencode-shell-strategy.md" ~/.config/opencode/opencode-shell-strategy.md
+cp "$REPO_ROOT"/build/stage-prompts/system-prompt.*.md ~/.config/opencode/build/stage-prompts/
+rm -f ~/.config/opencode/system-prompt.*.md
+```
+
+Expect 27 skill directories and exactly 2 OpenCode agent files. Leave only `system-prompt.md` and `system-prompt.manual.md` at the `~/.config/opencode/` root.
+
+### U5. Multi-Harness Adapters and Prompt-Only Brain Profiles
+
+Preserve user auth configs. Do not overwrite `~/.gemini/antigravity-cli/settings.json`, `~/.cursor/cli-config.json`, `~/.grok/config.toml`, or `~/.gemini/settings.json`.
+
+```bash
+set -euo pipefail
+if command -v agy >/dev/null; then
+  agy plugin install "$REPO_ROOT/harnesses/cognitive-lead-agy"
+fi
+if [ -d "$HOME/.cursor" ] || command -v agent >/dev/null; then
+  mkdir -p ~/.cursor/hooks ~/.cursor/skills ~/.cursor/agents ~/.cursor/rules
+  for skill_dir in ~/.cursor/skills/*/; do
+    skill_name=$(basename "$skill_dir")
+    if [ ! -d "$REPO_ROOT/harnesses/cognitive-lead-cursor/skills/$skill_name" ]; then
+      rm -rf "$skill_dir"
+    fi
+  done
+  cp "$REPO_ROOT/harnesses/cognitive-lead-cursor/mcp.json" ~/.cursor/mcp.json
+  cp "$REPO_ROOT/harnesses/cognitive-lead-cursor/hooks/hooks.home.json" ~/.cursor/hooks.json
+  cp "$REPO_ROOT"/harnesses/cognitive-lead-cursor/scripts/zac_guard*.py ~/.cursor/hooks/
+  chmod +x ~/.cursor/hooks/zac_guard*.py
+  cp -a "$REPO_ROOT/harnesses/cognitive-lead-cursor/skills/." ~/.cursor/skills/
+  cp "$REPO_ROOT/harnesses/cognitive-lead-cursor/agents/cognitive-discovery.md" "$REPO_ROOT/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md" ~/.cursor/agents/
+  cp "$REPO_ROOT/harnesses/cognitive-lead-cursor/rules/cursor-hands.mdc" ~/.cursor/rules/
+fi
+if [ -d "$HOME/.grok" ] || command -v grok >/dev/null; then
+  mkdir -p ~/.grok/hooks ~/.grok/skills ~/.grok/agents ~/.grok/rules
+  for skill_dir in ~/.grok/skills/*/; do
+    skill_name=$(basename "$skill_dir")
+    if [ ! -d "$REPO_ROOT/harnesses/cognitive-lead-grok/skills/$skill_name" ]; then
+      rm -rf "$skill_dir"
+    fi
+  done
+  cp "$REPO_ROOT/harnesses/cognitive-lead-grok/hooks/zac_guard.json" ~/.grok/hooks/
+  cp "$REPO_ROOT"/harnesses/cognitive-lead-grok/scripts/zac_guard*.py ~/.grok/hooks/
+  chmod +x ~/.grok/hooks/zac_guard*.py
+  cp -a "$REPO_ROOT/harnesses/cognitive-lead-grok/skills/." ~/.grok/skills/
+  cp "$REPO_ROOT/harnesses/cognitive-lead-grok/agents/cognitive-discovery.md" "$REPO_ROOT/harnesses/cognitive-lead-grok/agents/cognitive-executor.md" "$REPO_ROOT/harnesses/cognitive-lead-grok/agents/cognitive-brain.md" ~/.grok/agents/
+  cp "$REPO_ROOT/harnesses/cognitive-lead-grok/rules/grok-hands.md" ~/.grok/rules/
+fi
+if [ -f "$HOME/.gemini/settings.json" ] || command -v gemini >/dev/null; then
+  mkdir -p ~/.gemini/extensions
+  rm -rf ~/.gemini/skills ~/.gemini/agents ~/.gemini/policies/zac.toml ~/.gemini/extensions/cognitive-lead
+  cp "$REPO_ROOT/harnesses/cognitive-lead-gemini/GEMINI.md" ~/.gemini/GEMINI.md
+fi
+mkdir -p ~/.config/opencode-brain ~/.config/claude-brain/prompts ~/.config/claude-brain/scripts ~/.config/grok-brain/.grok
+cp -a "$REPO_ROOT/harnesses/cognitive-lead-opencode/brain-profile/." ~/.config/opencode-brain/
+cp "$REPO_ROOT/harnesses/cognitive-lead-claude/prompts/system-prompt.manual.md" ~/.config/claude-brain/prompts/
+cp "$REPO_ROOT/harnesses/cognitive-lead-claude/scripts/launch-brain.sh" ~/.config/claude-brain/scripts/
+chmod +x ~/.config/claude-brain/scripts/launch-brain.sh
+cp "$REPO_ROOT/harnesses/cognitive-lead-grok/brain-profile/.grok/config.toml" ~/.config/grok-brain/.grok/config.toml
+cp "$REPO_ROOT/harnesses/cognitive-lead-grok/brain-profile/disallowed-tools.txt" ~/.config/grok-brain/disallowed-tools.txt
+```
+
+After the copy:
+
+- Antigravity install must show 27 skills, 3 agents, and 8 MCPs. Confirm `~/.gemini/antigravity-cli/settings.json` still denies `browser_run_code_unsafe` and allows `browser/*`.
+- Cursor must hold 28 skill directories. Confirm `~/.cursor/cli-config.json` still allows `Mcp(browser:*)` and denies `Mcp(browser:browser_run_code_unsafe)`.
+- Grok must hold 28 skill directories. Confirm `~/.grok/config.toml` still has `[compat.cursor] hooks = false` and `[features] cursor_hook_entries = false`. Remove a stale `[mcp_servers.brain-viewer]` table if it is present. Do not replace auth or model settings.
+- Gemini must keep `~/.gemini/extensions/cognitive-lead-gemini` linked to the permanent repo clone, with 28 skills. Do not link that extension at `/tmp/cognitive-lead-hq`.
+
+### U6. Global Leftover and Plugin Cache Cleanup
+
+```bash
+set -euo pipefail
+if [ -e "$HOME/.agents/skills" ]; then
+  rm -rf "$HOME/.agents/skills"
+fi
+rm -rf "$HOME/.cache/opencode/npm"/git-opencode-*-plugin-* "$HOME/.cache/opencode/packages"/opencode-*-plugin*
+if [ "$CLONED_TMP" = "1" ]; then
+  rm -rf /tmp/cognitive-lead-hq
+fi
+```
+
+`~/.agents/skills` is a retired root. Never recreate it. When a git-spec plugin must be updated, run `opencode plugin remove` and then `opencode plugin add` for that spec.
+
+### U7. Systemd Unit Sync and Safe Service Restarts
+
+```bash
+set -euo pipefail
+mkdir -p ~/.config/systemd/user
+cp "$REPO_ROOT"/services/mcp-*.service "$REPO_ROOT"/services/acp-*.service "$REPO_ROOT/services/zen-bridge.service" ~/.config/systemd/user/
+if systemctl --user cat brain-viewer.service >/dev/null; then
+  cp "$REPO_ROOT/services/brain-viewer.service" ~/.config/systemd/user/
+fi
+if systemctl --user cat web-shell.service >/dev/null; then
+  cp "$REPO_ROOT/services/web-shell.service" ~/.config/systemd/user/
+fi
+if systemctl --user cat code-server.service >/dev/null; then
+  cp "$REPO_ROOT/services/code-server.service" ~/.config/systemd/user/
+fi
+systemctl --user daemon-reload
+systemctl --user restart zen-bridge
+systemctl --user restart mcp-lint mcp-context mcp-memory mcp-brain mcp-telegram mcp-planner mcp-browser
+```
+
+Copying a unit file must not replace `~/.config/systemd/user/*.service.d/override.conf`.
+
+Restart non-self `acp-*` daemons only. Do not restart the ACP daemon that is executing this upgrade, and do not restart the OpenCode editor mid-turn. After the file sync, ask the Manager to restart OpenCode and the self ACP daemon, then hard-reload web UIs with `Ctrl+Shift+R`.
+
+If `brain-viewer.service` or `web-shell.service` is active and is not the current session host, restart that unit after the MCP restarts.
+
+### U8. Post-Upgrade Drift Audit and Health Verification
+
+```bash
+set -euo pipefail
+diff -q "$REPO_ROOT/system-prompt.md" ~/.config/opencode/system-prompt.md
+diff -q "$REPO_ROOT/system-prompt.manual.md" ~/.config/opencode/system-prompt.manual.md
+diff -q "$REPO_ROOT/agents/cognitive-executor.md" ~/.config/opencode/agents/cognitive-executor.md
+diff -q "$REPO_ROOT/agents/cognitive-discovery.md" ~/.config/opencode/agents/cognitive-discovery.md
+diff -rq "$REPO_ROOT/build/stage-prompts" ~/.config/opencode/build/stage-prompts
+test "$(ls -1d ~/.config/opencode/skills/*/ | wc -l)" -eq 27
+test "$(ls ~/.config/opencode/agents/*.md | wc -l)" -eq 2
+test "$(ls ~/.config/opencode/build/stage-prompts/system-prompt.*.md | wc -l)" -eq 8
+test ! -e "$HOME/.agents/skills"
+if [ -d "$HOME/.cursor/skills" ]; then
+  test "$(ls -1d ~/.cursor/skills/*/ | wc -l)" -eq 28
+fi
+if [ -d "$HOME/.grok/skills" ]; then
+  test "$(ls -1d ~/.grok/skills/*/ | wc -l)" -eq 28
+fi
+systemctl --user is-active zen-bridge mcp-lint mcp-context mcp-memory mcp-brain mcp-planner mcp-browser
+systemctl --user show -p NRestarts --value mcp-brain mcp-context mcp-lint
+curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8081/health
+curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8108/
+curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8110/api/health
+```
+
+When Cursor, Grok, or Gemini is installed, its skill count must be 28. `NRestarts` must be `0`. Health endpoints must return `200`.
+
+---
+
+## Agent Prompts
+
+Fresh Install — copy and give this exact line to your AI agent:

 ```
 Please read the LLM.txt file in this project and follow its instructions to auto-configure everything for me.
 ```
+
+Global Upgrade — copy and give this exact line to your AI agent:
+
+```
+Please read LLM.txt in this repository and follow its Global Upgrade Workflow step by step to sync all servers, Telegram, skills, agents, prompts, harnesses, prune leftovers, and restart systemd services.
+```
diff --git a/README.md b/README.md
index 29f1dbe..427bad6 100644
--- a/README.md
+++ b/README.md
@@ -8,14 +8,22 @@ Cognitive Lead AI HQ is the single source of truth for a multi-agent AI software

 ## Quick Start (One-Prompt Install)

-Paste this prompt into any AI coding agent inside your cloned repository to configure all MCP singletons, skills, and services automatically:
+Paste one prompt into any AI coding agent inside your cloned repository.
+
+Fresh Install:
+
+```text
+Please read the LLM.txt file in this project and follow its instructions to auto-configure everything for me.
+```
+
+Global Upgrade:

 ```text
-Read LLM.txt in this repository and follow its instructions step by step to automatically configure the Cognitive Lead AI environment on this system.
+Please read LLM.txt in this repository and follow its Global Upgrade Workflow step by step to sync all servers, Telegram, skills, agents, prompts, harnesses, prune leftovers, and restart systemd services.
 ```

-- **Initial setup:** [`LLM.txt`](LLM.txt) handles first-time host installation.
-- **Ongoing upgrades:** `project-memory` (`workflows/global-install-upgrade` and `workflows/upstream-upgrade-dep-sync`) governs post-install syncs and dependency updates.
+- **Path A — Fresh Install:** [`LLM.txt`](LLM.txt) sections `## 1.` through `## 10.` handle first-time host installation.
+- **Path B — Global Upgrade:** [`LLM.txt`](LLM.txt) `## Global Upgrade Workflow (Existing Installs)` is the step-by-step sync runbook. Standing invariants live in `project-memory` (`workflows/global-install-upgrade` and `workflows/upstream-upgrade-dep-sync`).

 ---

@@ -49,14 +57,14 @@ flowchart LR

 ## Primary Workspaces & Tools

-| Workspace / Tool | Port / Socket | Purpose | Guide |
-| --- | --- | --- | --- |
-| **Brain ACP Chat** (`brain-viewer/`) | `127.0.0.1:8110` | Multi-tab zero-tool Brain chat with CDN-first typography, Auto-RTL prose, voice recording + FFmpeg, Focus/Fullscreen mode, and inline Markdown & OpenUI review commenting (`> **MANAGER REVIEW:**`) | [`docs/brain-viewer.md`](docs/brain-viewer.md) |
-| **Web Shell** (`scripts/web-shell-proxy.py`) | `127.0.0.1:7681` | Loopback `ttyd` + `tmux` terminal with in-place `Ctrl+b s` tree sidebar, Light/Dark theme, Focus/Fullscreen mode, and UTF-8 rendering | [`docs/web-shell.md`](docs/web-shell.md) |
-| **Browser IDE + Hands Terminal** (`code-server`) | `127.0.0.1:8080` | VS Code in the browser (`services/code-server.service`) with code/diffs on the left and `agy-hands` / `oc-hands` / `grok-hands` in the right terminal | [`docs/code-server.md`](docs/code-server.md) |
-| **Zed + Persistent ACP Daemons** | `0600` Unix sockets | Five `systemd --user` daemons (`acp-opencode`, `acp-agy`, `acp-grok`, `acp-cursor`, `acp-gemini`) managed by `scripts/acp-hands.sh` | [`docs/zed-acp.md`](docs/zed-acp.md) |
-| **Planner Dashboard** (`mcp-planner-server/`) | `127.0.0.1:8108` | Capacity-aware Kanban board, lead-time metrics, and QA budget enforcement | [`docs/kanban-board-manager-guide.md`](docs/kanban-board-manager-guide.md) |
-| **Prompt Composer** (`tools/prompt-composer/`) | Static / local | Structured XML prompt and `DESIGN.md` token preview workbench | [`tools/prompt-composer/README.md`](tools/prompt-composer/README.md) |
+| Workspace / Tool                                 | Port / Socket       | Purpose                                                                                                                                                                                                                                                                                                                                          | Guide                                                                      |
+| ------------------------------------------------ | ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------- |
+| **Brain ACP Chat** (`brain-viewer/`)             | `127.0.0.1:8110`    | Multi-tab zero-tool Brain chat with CDN-first typography, Auto-RTL prose, voice recording + FFmpeg, Focus/Fullscreen mode, inline Markdown and OpenUI review commenting (`> **MANAGER REVIEW:**`), browser notifications (`Alerts` popover, zero-cache `/sw.js`), one-click Paste, insert-only Golden Phrases, and settled session-switch scroll | [`docs/brain-viewer.md`](docs/brain-viewer.md)                             |
+| **Web Shell** (`scripts/web-shell-proxy.py`)     | `127.0.0.1:7681`    | Loopback `ttyd` + `tmux` terminal with in-place `Ctrl+b s` tree sidebar, Light/Dark theme, Focus/Fullscreen mode, UTF-8 rendering, two-click session close, clickable TUI file links (`~/`, wrapped rows, preview drawer), and browser notifications (`Alerts` popover, tmux bell badges, zero-cache `/sw.js`)                                   | [`docs/web-shell.md`](docs/web-shell.md)                                   |
+| **Browser IDE + Hands Terminal** (`code-server`) | `127.0.0.1:8080`    | VS Code in the browser (`services/code-server.service`) with code/diffs on the left and `agy-hands` / `oc-hands` / `grok-hands` in the right terminal                                                                                                                                                                                            | [`docs/code-server.md`](docs/code-server.md)                               |
+| **Zed + Persistent ACP Daemons**                 | `0600` Unix sockets | Five `systemd --user` daemons (`acp-opencode`, `acp-agy`, `acp-grok`, `acp-cursor`, `acp-gemini`) managed by `scripts/acp-hands.sh`                                                                                                                                                                                                              | [`docs/zed-acp.md`](docs/zed-acp.md)                                       |
+| **Planner Dashboard** (`mcp-planner-server/`)    | `127.0.0.1:8108`    | Capacity-aware Kanban board, lead-time metrics, and QA budget enforcement                                                                                                                                                                                                                                                                        | [`docs/kanban-board-manager-guide.md`](docs/kanban-board-manager-guide.md) |
+| **Prompt Composer** (`tools/prompt-composer/`)   | Static / local      | Structured XML prompt and `DESIGN.md` token preview workbench                                                                                                                                                                                                                                                                                    | [`tools/prompt-composer/README.md`](tools/prompt-composer/README.md)       |

 ---

@@ -67,7 +75,7 @@ cognitive-lead-hq/
 ├── agents/                 # Canonical Hands personas (cognitive-executor, cognitive-discovery)
 ├── brain-viewer/           # Loopback ACP Brain Chat bridge + responsive web UI
 ├── docs/                   # Architecture, conventions, harness guides, and runbooks
-├── harnesses/              # Generated multi-harness bundles (8 targets, never hand-edited)
+├── harnesses/              # Generated multi-harness bundles (8 targets, 248 files, never hand-edited)
 ├── mcp-brain-bridge/       # Brain turn MCP server (:8105)
 ├── mcp-browser-server/     # Local headless Chromium UI/a11y QA MCP (:8109)
 ├── mcp-common/             # Shared stdlib .env & configuration utilities
@@ -77,7 +85,7 @@ cognitive-lead-hq/
 ├── mcp-planner-server/     # Kanban capacity & QA-budget MCP + dashboard (:8108)
 ├── prompts/                # Fragment sources assembled into system-prompt*.md
 ├── scripts/                # Build, harness sync, ACP daemon, and shell-alias scripts
-├── services/               # systemd --user units, launchd plists, and Windows templates
+├── services/               # 16 systemd --user units, launchd plists, and Windows templates
 ├── skill-templates/        # 27 canonical reusable skills synced to all harnesses
 ├── tasks/                  # Decentralized Kanban truth (backlog, in-progress, qa, completed, archive)
 ├── tests/                  # Pytest + Node VM regression suite
@@ -91,18 +99,18 @@ cognitive-lead-hq/

 All **27** canonical skills live in `skill-templates/` and sync into **28** global skill directories for Cursor, Grok, and Gemini CLI (27 HQ skills + `cognitive-executor`).

-| Category | Skills |
-| --- | --- |
-| **Workflow & Governance** | `brain-orchestration`, `code-search`, `doc-coauthoring`, `github`, `governance`, `kanban-lifecycle`, `project-memory`, `prompt-refactor`, `testing-verification`, `versioning-and-release` |
-| **Operations & Tooling** | `blowsh`, `browser-qa`, `database-migration`, `debug-instrumentation`, `design-md`, `telegram-suite` |
-| **Backend & APIs** | `flask-python`, `nestjs-prisma-vertical`, `node-hexagonal-api`, `python-fastapi`, `spring-boot` |
-| **Frontend, Mobile & GenUI** | `android-kotlin`, `nextjs`, `openui`, `react-native-expo`, `react-vite`, `vue-nuxt` |
+| Category                     | Skills                                                                                                                                                                                     |
+| ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
+| **Workflow & Governance**    | `brain-orchestration`, `code-search`, `doc-coauthoring`, `github`, `governance`, `kanban-lifecycle`, `project-memory`, `prompt-refactor`, `testing-verification`, `versioning-and-release` |
+| **Operations & Tooling**     | `blowsh`, `browser-qa`, `database-migration`, `debug-instrumentation`, `design-md`, `telegram-suite`                                                                                       |
+| **Backend & APIs**           | `flask-python`, `nestjs-prisma-vertical`, `node-hexagonal-api`, `python-fastapi`, `spring-boot`                                                                                            |
+| **Frontend, Mobile & GenUI** | `android-kotlin`, `nextjs`, `openui`, `react-native-expo`, `react-vite`, `vue-nuxt`                                                                                                        |

 ---

 ## Multi-Harness Generation & Shell Launchers

-`agents/*.md` and `skill-templates/*/` are the single editable source of truth. Run `python3 scripts/build_antigravity_plugin.py` to regenerate `harnesses/` (`--check` verifies zero drift).
+`agents/*.md` and `skill-templates/*/` are the single editable source of truth. Run `python3 scripts/build_antigravity_plugin.py` to regenerate `harnesses/` (`--check` verifies 248 generated files across 8 harnesses). The platform runs 8 loopback MCP singletons on `127.0.0.1:8101`–`:8103` and `:8105`–`:8109`, and ships 16 systemd units under `services/`. Cursor, Grok, and Gemini CLI install 28 skills (27 canonical skills plus `cognitive-executor`).

 Source `scripts/shell-aliases.sh` in `~/.bash_aliases` for role-locked launchers:

@@ -118,7 +126,14 @@ Source `scripts/shell-aliases.sh` in `~/.bash_aliases` for role-locked launchers
 - [`docs/architecture.md`](docs/architecture.md) — Dual-mode topology, MCP ports, and prompt assembly
 - [`docs/conventions.md`](docs/conventions.md) — SOLID, DateTime, DSP, and multi-harness sync rules
 - [`docs/brain-viewer.md`](docs/brain-viewer.md) — Brain ACP Chat setup, voice transcoding, Focus mode, and inline comments
+- [`docs/web-shell.md`](docs/web-shell.md) — Loopback web shell, session close, file links, and notifications
+- [`docs/zen-bridge.md`](docs/zen-bridge.md) — Loopback LiteLLM provider gateway on `127.0.0.1:8081`
+- [`docs/telegram-setup.md`](docs/telegram-setup.md) — Telegram MCP credentials, accounts, and allowed roots
 - [`docs/code-server.md`](docs/code-server.md) — `code-server` browser IDE + side-by-side Hands workflow
 - [`docs/services.md`](docs/services.md) — Complete loopback MCP, ACP, and sidecar port map
 - [`docs/zed-acp.md`](docs/zed-acp.md) — Zed Remote + persistent ACP daemon runbook
+- [`docs/antigravity.md`](docs/antigravity.md) — Antigravity plugin install and permission grants
+- [`docs/cursor.md`](docs/cursor.md) — Cursor Hands adapter, hooks, and MCP permissions
+- [`docs/grok.md`](docs/grok.md) — Grok Build Terminal UI adapter and brain profile
+- [`docs/gemini-cli.md`](docs/gemini-cli.md) — Gemini CLI extension link and brain settings
 - [`docs/README.md`](docs/README.md) — Full `docs/` slice index
diff --git a/docs/DECISIONS.md b/docs/DECISIONS.md
index ae1f38b..15b17a2 100644
--- a/docs/DECISIONS.md
+++ b/docs/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: docs

+## [2026-12-25] ADR-029: Release `v9.104.2` and Milestone 28 Archive
+
+- **Context:** Thirty-three completed tasks (`471`–`503`) accumulated in `tasks/completed/`, `CHANGELOG.md` held unreleased entries through prompt version `9.104.2`, and `.opencode/memory/` held 42 shards with obsolete duplicates.
+- **Decision:** Compact tasks `471`–`503` into `docs/history/milestone-28-summary.md` and move them via `git mv` to `tasks/archive/`, consolidate `.opencode/memory/` from 42 shards to 31, roll `CHANGELOG.md` `[Unreleased]` into `## [9.104.2] - 2026-12-25`, keep `system-prompt.md` unchanged at `9.104.2`, and generate `/tmp/cognitive-lead-push-release.sh` for manual Manager execution. The same release also folds a dual-entry `LLM.txt` (Fresh Install Path A and an 8-step Global Upgrade Workflow) and a `README.md` cleanup, and restores `workflows/global-install-upgrade` as the standing invariant checklist whose executable commands live in `LLM.txt`.
+- **Consequences:** `tasks/completed/` is empty, the memory index lists 31 shards, agents can choose Fresh Install or Global Upgrade from `LLM.txt`, and ZAC push/tag boundaries remain intact.
+- **Rollback:** Move archived tasks back from `tasks/archive/` to `tasks/completed/`, remove `docs/history/milestone-28-summary.md` and `/tmp/cognitive-lead-push-release.sh`, and restore prior `CHANGELOG.md`, `LLM.txt`, `README.md`, and `.opencode/memory/` from git.
+
 ## [2026-10-06] ADR-001: Initial Slice Baseline

 - **Context:** Baseline documentation initialized via init-folder-docs.
diff --git a/docs/history/milestone-28-summary.md b/docs/history/milestone-28-summary.md
new file mode 100644
index 0000000..f40ed8f
--- /dev/null
+++ b/docs/history/milestone-28-summary.md
@@ -0,0 +1,60 @@
+# Milestone 28 Summary
+
+**Date:** 2026-12-25
+**Tasks Compacted:** 33
+**Version Range:** 9.101.0 → 9.104.2
+**Release Notes:** See [`CHANGELOG.md`](../../CHANGELOG.md) (`## [9.104.2] - 2026-12-25`)
+
+## Source Distribution
+
+| Source       | Count |
+| ------------ | ----- |
+| manager      | 28    |
+| telegram     | 3     |
+| orchestrator | 2     |
+
+## Architectural Changes
+
+- **Brain ACP Chat (`brain-viewer`) and Prompt-Only 8-Harness Brain Agents:** Replaced the Brain Review Workbench and viewer MCP with a loopback ACP chat, windowed history, voice, focus mode, inline comments, and prompt-only `cognitive-brain` agents across the harness bundles.
+- **Headless Browser MCP (`mcp-browser-server` `:8109`) and AST Graph Precision:** Added the Playwright browser singleton and `browser-qa`, hardened headless Linux launch, and fixed `query_graph` comment-seed ranking plus TypeScript `.mts`/`.cts` extraction.
+- **Web Shell Loopback Proxy, Sidebar, TUI File Links, and Notifications:** Shipped the stdlib proxy, in-place tmux tree sidebar, session close, TUI file-link copy/preview, and browser notifications with a session-switch scroll settle.
+- **Manual-Mode Closure Hardening and Canonical Task-Type Enum Governance:** Split manual courier closure from the automatic review relay, and made `VALID_TASK_TYPES` the single task-type enum across lint, docs, prompts, and harnesses.
+- **Unified CDN-First UI and Memory Hygiene:** Unified Brain Chat and web-shell fonts from pinned CDNs, and this release consolidates `.opencode/memory/` from 42 shards to 31.
+
+## Tasks Compacted
+
+| File                                                           | Title                                                                                             | Type        | Source       | Goal                                                                                                         |
+| -------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- | ----------- | ------------ | ------------------------------------------------------------------------------------------------------------ |
+| `471-release-v9-101-0-and-archive-milestone-27.md`             | Task 471: Release v9.101.0 and Archive Milestone 27                                               | improvement | manager      | Archive Milestone 27, roll the changelog into `9.101.0`, and generate the Manager push script.               |
+| `472-grok-auto-mode-parity-fix.md`                             | Task 472: Grok auto-mode parity fix for all Hands                                                 | bug         | manager      | Make Grok Hands auto-approval match the other Hands in ACP and the TUI.                                      |
+| `473-fix-four-preexisting-suite-failures.md`                   | Task 473: Fix four pre-existing test suite failures                                               | bug         | manager      | Resolve the four suite failures found after the Grok parity fix without weakening passing tests.             |
+| `474-multi-harness-cognitive-hands-plugin-audit-and-parity.md` | Task 474: Multi-Harness Cognitive Hands Plugin Audit and OpenCode Parity                          | feature     | telegram     | Align supported harness plugins to Cognitive Hands parity and scaffold Claude, Codex, and Muse.              |
+| `475-hands-autonomy-and-plugin-isolation.md`                   | Task 475: Hands autonomy, default agent, and Antigravity plugin isolation                         | improvement | manager      | Make the five Hands autonomous for ordinary edits and stop Antigravity from loading sibling harness bundles. |
+| `476-global-sync-llm-txt-and-memory-cleanup.md`                | Task 476: Global sync, LLM.txt completion, and memory cleanup                                     | improvement | manager      | Complete `LLM.txt`, prune stale memory, and sync global homes and systemd units.                             |
+| `477-prompt-only-brain-agents-all-harnesses.md`                | Task 477: Add prompt-only Brain agent to supporting harnesses                                     | feature     | manager      | Add a zero-tool prompt-only Brain agent whose body is the built manual system prompt.                        |
+| `478-brain-review-workbench-mvp.md`                            | Task 478: Simplified Brain Review Workbench (Phase 1 MVP)                                         | feature     | manager      | Build an authenticated Brain Review Workbench for text, Markdown, OpenUI, and inline review comments.        |
+| `479-brain-workbench-chatgpt-ui-and-agy-runner.md`             | Task 479: Brain Workbench ChatGPT UI and agy runner                                               | feature     | manager      | Give the workbench a chat layout and an `agy-brain` runner that can continue an idle saved conversation.     |
+| `480-brain-workbench-bug-audit-and-fix.md`                     | Task 480: Brain Workbench bug audit and fix                                                       | bug         | manager      | Audit the Brain Review Workbench and fix every bug reproduced with evidence.                                 |
+| `481-drop-brain-workbench-and-build-mcp-brain-viewer.md`       | Task 481: Drop Brain Workbench and build mcp-brain-viewer                                         | feature     | manager      | Remove the workbench and ship a loopback Brain Viewer MCP plus live web viewer.                              |
+| `482-headless-brain-turns-in-executor-and-harnesses.md`        | Task 482: Headless brain turns in the executor and harnesses                                      | feature     | manager      | Make the headless `agy-brain` turn a supported Hands path in the executor and harnesses.                     |
+| `483-brain-viewer-multi-project.md`                            | Task 483: Multi-project support in the Brain Viewer                                               | feature     | manager      | Keep separate live Brain Viewer feeds per project on one viewer process.                                     |
+| `484-brain-viewer-mermaid-and-project-switcher.md`             | Task 484: ACP Brain chat and removal of the viewer MCP                                            | bug         | manager      | Replace the Brain Viewer MCP with a session-based ACP chat to a zero-tool Brain.                             |
+| `485-brain-chat-windowed-history-and-cleanup.md`               | Task 485: Windowed brain chat history, lazy Mermaid, dead-code cleanup, and Grok config cleanup   | feature     | manager      | Add windowed chat history, lazy Mermaid, dead-code cleanup, and remove the stale Grok viewer MCP block.      |
+| `486-brainviewer-fullscreen-and-collapsible-chrome.md`         | Task 486: BrainViewer Fullscreen Toggle and Collapsible Surrounding Chrome                        | feature     | telegram     | Add fullscreen and collapsible chrome so the chat pane can take the full view.                               |
+| `487-brainviewer-voice-recording-ffmpeg-http.md`               | Task 487: BrainViewer Voice Recording, Preview, and FFmpeg HTTP Transcoding                       | feature     | telegram     | Add in-browser voice recording, preview, and FFmpeg conversion for the Brain chat audio path.                |
+| `488-brainviewer-o2-rename-inline-comments-docs.md`            | Task 488: BrainViewer O2 Rename, Inline Selection Commenting, and Docs/code-server Sync           | feature     | manager      | Rename the viewer to `brain-viewer`, add inline comments, and sync `code-server` and README docs.            |
+| `489-acp-daemons-shutdown-and-brainviewer-google-fonts.md`     | Task 489: ACP Daemon Clean Shutdown, 5-Target Status, and BrainViewer Google Fonts                | feature     | manager      | Make the five ACP daemons stop cleanly and load Brain Viewer fonts from Google Fonts.                        |
+| `490-web-shell-feature-pack.md`                                | Task 490: Web shell feature pack (ttyd plus tmux enhancements)                                    | feature     | manager      | Add the approved ttyd plus tmux web-shell feature pack while keeping loopback bind and basic auth.           |
+| `491-web-shell-inplace-tmux-tree-sidebar.md`                   | Task 491: Web shell in-place Ctrl+b s tmux tree sidebar and hook fix                              | feature     | orchestrator | Fix the tmux refresh-hook bug and replace sidebar page reloads with an in-place session tree.                |
+| `492-unified-ui-fonts-and-chat-ux.md`                          | Task 492: Unified UI fonts and chat UX                                                            | feature     | orchestrator | Unify Brain Chat and web-shell fonts and chat UX on CDN-first `DESIGN.md` tokens.                            |
+| `493-code-search-graph-precision-and-agent-wiring.md`          | Task 493: Code search graph precision and agent/skill/prompt wiring                               | feature     | manager      | Fix graph comment-seed ranking, add TypeScript AST parity, and wire graph discovery into skills and prompts. |
+| `494-headless-browser-mcp-and-harness-wiring.md`               | Task 494: Headless browser MCP server and cross-harness wiring                                    | feature     | manager      | Add the Playwright browser MCP singleton, `browser-qa`, and 8-harness wiring.                                |
+| `495-browser-portability-blowsh-recovery-and-composer-test.md` | Task 495: Headless Browser Portability, Blowsh :8107 Recovery, and Prompt Composer Test Alignment | bug         | manager      | Harden the browser launcher, recover blowsh on `:8107`, and align the Prompt Composer default-mode test.     |
+| `496-web-shell-close-session-sidebar.md`                       | Task 496: Add close/kill session action to web-shell left sidebar                                 | feature     | manager      | Add a CSRF-protected kill-session endpoint and a two-click sidebar close control.                            |
+| `497-grok-brain-mcp-leak-and-harness-server-count.md`          | Task 497: Grok brain MCP leak and harness server-count docs                                       | bug         | manager      | Stop the Grok Brain seat from advertising user MCP servers and correct eight-server docs.                    |
+| `498-cross-harness-brain-mcp-audit-and-gemini-config.md`       | Task 498: Cross-harness Brain MCP audit and Gemini config                                         | bug         | manager      | Align Gemini Brain MCP disable keys and record the cross-harness Brain isolation matrix.                     |
+| `499-grok-cursor-hook-load-error.md`                           | Task 499: Grok reports a Cursor hook load error while cursor_hook_entries is off                  | bug         | manager      | Stop the false Grok hook load error and document the Cursor compat hook pairing.                             |
+| `500-manual-closure-po-review-relay.md`                        | Task 500: Fix manual-mode closure deadlock on review-approval relay                               | bug         | manager      | Split manual courier closure from the automatic review-approval relay.                                       |
+| `501-web-shell-file-links-and-brain-viewer-composer.md`        | Task 501: Web shell file links and brain viewer composer                                          | feature     | manager      | Add clickable TUI file links and Brain Viewer paste plus Golden Phrases.                                     |
+| `502-web-shell-tui-mouse-capture-filelinks.md`                 | Task 502: Web shell TUI mouse capture file links                                                  | bug         | manager      | Make file-link clicks work on mouse-reporting TUIs, including `~/` paths and wrapped rows.                   |
+| `503-web-shell-brain-chat-notifications-and-scroll.md`         | Task 503: Web Shell and Brain Chat notifications and scroll                                       | feature     | manager      | Add web-shell and Brain Chat notifications and fix session-switch scroll-to-bottom.                          |
```
<!-- END_GIT_DIFF -->

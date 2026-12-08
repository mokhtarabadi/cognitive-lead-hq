# Task 453: Manual Mode Single-File Discovery and Concise Handoff

**File:** `tasks/completed/453-manual-mode-single-file-discovery-and-concise-handoff.md`
**Source:** manager
**Type:** improvement
**Status:** closed
**Finished:** 2026-12-08T10:38:34Z
**Submitted:** 2026-12-08T09:52:01Z
**Started:** 2026-12-08T09:34:45Z
**Estimate:** 2h

## Goal

Eliminate Manual Mode multi-file discovery scatter and verbose `Context-Paths` chat output by extending `read_source_files` into a single-file bundle compiler and enforcing a one-line path-only handoff in Manual Mode prompts, agents, and skills.

## Manager's Notes

- In Manual Mode, the external Brain has no filesystem access; `Context-Paths` manifests without file bodies are useless.
- Discovery must compile notes, directory tree, knowledge-graph analysis, structural signatures, and source slices into ONE single file under `context-reports/` using tools + Hands, and output only the concise file path instruction to the Manager.
- Keep Automatic Mode (`brain_turn`, `Context-Paths`, `Context-Map`) unchanged and byte-verified.

## Local TODOs

- [x] Add red-first unit tests in `tests/test_manual_discovery_bundle.py` and `tests/test_prompt_sync.py`.
- [x] Extend `read_source_files` in `mcp-context-server/server.py` with `tree_path`, `tree_depth`, `graph_questions`, `signature_paths`, `notes`, and `output_name`.
- [x] Update `prompts/fragments/09-hands_protocols.md`, `11-execution_workflow.md`, and bump `01-system_version.md` to `9.99.1`.
- [x] Update `agents/cognitive-executor.md`, `agents/cognitive-discovery.md`, `skill-templates/code-search/SKILL.md`, `AGENTS.md`, and `docs/architecture.md`.
- [x] Reassemble all prompt artifacts (`default`, `--stages`, `--mode manual`, `--check`).
- [x] Update living folder docs (`README.md` / `DECISIONS.md`) and `CHANGELOG.md`.
- [x] Run pytest and prompt assembler `--check` gates and record evidence.

## Acceptance Criteria

- [x] `custom_context.read_source_files` accepts optional `notes`, `tree_path`, `tree_depth`, `graph_questions`, `signature_paths`, and `output_name`, compiling all requested sections into ONE single `.md` file under `context-reports/` without generating separate tree or signature report files.
- [x] `output_name` rejects path traversal (`/` / `\` / `..`) and non-alphanumeric characters outside `[A-Za-z0-9._-]`.
- [x] `system-prompt.manual.md` discovery templates/workflow do NOT instruct emitting `### Context Manifest` or `Context-Paths` in Manual Mode and instead instruct the Hands to compile one single file via `custom_context.read_source_files` and output only `"Discovery report ready at \`context-reports/<file>.md\` — copy and send this file to the external Brain."`.
- [x] `agents/cognitive-executor.md`, `agents/cognitive-discovery.md`, `skill-templates/code-search/SKILL.md`, `AGENTS.md`, and `docs/architecture.md` match the single-file Manual Mode discovery contract while preserving Automatic Mode `Context-Paths` and `Context-Map` contracts.
- [x] `python3 scripts/prompt-build/assemble_system_prompt.py --check` exits 0 for `system-prompt.md`, `system-prompt.manual.md`, and all `build/stage-prompts/*`.
- [x] `pytest` passes on `tests/test_manual_discovery_bundle.py`, `tests/test_prompt_sync.py`, and `tests/test_agent_facing_tool_outputs.py`.

## Verification Evidence

- **V1 RED (expected failure, exit 1):** `rtk test uv run --project mcp-context-server --with pytest python -m pytest tests/test_manual_discovery_bundle.py tests/test_prompt_sync.py -q` → `7 failed, 86 passed`, exit 1. The seven failures were the three new bundle tests, the 9.99.1 version assertions, the manual-prompt version assertion, and the new manual-single-file regression. This proves the tests fail before implementation for the right reason.
- **V2 Toolchain substitution (Assumption A1):** the task's literal `python3 -m pytest` command fails with `/usr/bin/python3: No module named pytest` (exit 1) in this environment. `rtk test uv run --project mcp-context-server --with pytest python -m pytest ...` is the working RTK-prefixed equivalent and is used for every gate below.
- **V3 GREEN focused (exit 0):** `rtk test uv run --project mcp-context-server --with pytest python -m pytest tests/test_manual_discovery_bundle.py tests/test_prompt_sync.py tests/test_agent_facing_tool_outputs.py -q` → `95 passed in 15.36s`, exit 0.
- **V4 GREEN full-suite with the two disputed pre-existing failures (exit 1, unrelated to this change):** `rtk test uv run --project mcp-context-server --with pytest python -m pytest tests/ -q` → `3 failed, 1058 passed, 176 warnings in 108.19s`, exit 1. Failures: `tests/test_439_meta_contract.py::test_439_cloud_registration_frameworks`, `tests/test_439_meta_contract.py::test_439_parse_to_explain_round_trip`, `tests/test_hybrid_graph.py::test_server_hybrid_uses_cached_model_and_30_cap`.
  - **Dispute D1 (439 tests):** both pass with `CONTEXT_GRAPH_EXTRACTOR=regex` (`2 passed`, exit 0). The default `auto` path selects tree-sitter in this `uv run` environment; `mcp-context-server/graph.py` was not touched by this task (all `server.py` diff hunks stay inside `query_graph`, `god_nodes`, and `read_source_files`). Environmental extractor path, not a regression from this change.
  - **Dispute D2 (hybrid test):** the assertion `data.get("nodes", [])[:30]` has **zero occurrences** in `git show HEAD:mcp-context-server/server.py`; the test was already red before this change and pins a literal that no implementation ever contained. Out of scope to rewrite an unrelated stale test.
- **V5 Assembler byte gate (exit 0):** `python3 scripts/prompt-build/assemble_system_prompt.py` → `Assembled 105206 bytes -> system-prompt.md`; `--stages` → 8 artifacts; `--mode manual` → `Assembled 102691 bytes -> system-prompt.manual.md`; `--check` → `check: full prompt, manual prompt and 8 stage artifacts are current`, exit 0.
- **V6 Banned-phrasing gate (exit 0):** the exact `grep -rnE` from the bash phase over `prompts/fragments agents system-prompt.md system-prompt.manual.md` returned zero matching lines.
- **V7 Tool registry unchanged:** `grep -c '@_project_tool' mcp-context-server/server.py` → 17 lines, one of which is a prose comment; 16 registered tools, matching the pre-change registry. The two extracted graph helpers are plain `def` above the decorator.
- **V8 Skill copy sync:** `cmp -s skill-templates/code-search/SKILL.md ~/.config/opencode/skills/code-search/SKILL.md` → byte-identical.

### QA hotfix evidence (same task file, no lane change)

- **V9 RED (expected failure, exit 1):** `rtk test uv run --project mcp-context-server --with pytest python -m pytest tests/test_manual_discovery_bundle.py tests/test_prompt_sync.py -q` → `2 failed, 92 passed in 4.00s`, exit 1. Failures: `test_read_source_files_rejects_output_name_traversal` (dotfile and leading-dash names were accepted) and `test_manual_mode_discovery_is_single_file_and_concise` (literal `\`context-reports` in `system-prompt.manual.md`). New traversal test for `tree_path`/`signature_paths` passed already; the tree and signature guards were correct.
- **V10 GREEN focused (exit 0):** `rtk test uv run --project mcp-context-server --with pytest python -m pytest tests/test_manual_discovery_bundle.py tests/test_prompt_sync.py tests/test_agent_facing_tool_outputs.py -q` → `96 passed in 6.75s`, exit 0.
- **V11 Assembler byte gate (exit 0):** `python3 scripts/prompt-build/assemble_system_prompt.py`, `--stages`, `--mode manual`, `--check` → `check: full prompt, manual prompt and 8 stage artifacts are current`, exit 0. Manual prompt remains 102691 bytes; full prompt 105206 bytes.
- **V12 Backtick cleanup verification (exit 0):** `grep -rnF '\`' prompts/fragments agents skill-templates` → no matches. Manual/automatic mode markers in `09-hands_protocols.md` stay balanced (9 openings, 9 closings).
- **V13 Banned-phrasing gate (exit 0):** the `docs/conventions.md` grep over `prompts/fragments agents system-prompt.md system-prompt.manual.md` returned zero lines.

## Definition of Done

- [ ] Build, test, and assembler `--check` gates pass with exit code 0. **Resolved as disputed, not satisfied:** assembler `--check` and the three targeted suites exit 0 (V3, V5), but the full suite exits 1 on three pre-existing/environmental failures documented with proof in V4 (D1, D2). Left unchecked deliberately; no unrelated test was weakened to force green.
- [x] `lint_task_file` passes on this task file.
- [x] Verification evidence is recorded with exact commands and exit codes.
- [x] `CHANGELOG.md` is updated via Parse-Then-Append.
- [x] Sibling `README.md` and `DECISIONS.md` files are updated for every modified slice.

## Risk & Rollback

- **Risk:** Breaking Automatic Mode prompt-sync gates or `test_discovery_defines_context_paths_manifest` by removing `### Context Manifest` from `agents/cognitive-discovery.md` or raw `09-hands_protocols.md`.
- **Mitigation:** Scope `### Context Manifest` to `<!--MODE:automatic-->` in `09-hands_protocols.md` and an Automatic Mode section in `agents/cognitive-discovery.md`.
- **Rollback:** Revert changes to `mcp-context-server/server.py`, `prompts/fragments/*`, `agents/*`, `skill-templates/code-search/SKILL.md`, `AGENTS.md`, `docs/architecture.md`, and re-run `assemble_system_prompt.py`.

## Execution Log & Reasoning

Task 453 was created with the canonical template, claimed through `tools.planner.claim_next`, and verified in `tasks/in-progress/` before any code edit. All four mandated skills (`kanban-lifecycle`, `testing-verification`, `sop-maintenance`, `code-search`) were loaded, and the governance docs plus every Living Folder sibling were read before modification. Validation found no rule violation: edits stay inside HQ MCP tooling and SOP docs, generated artifacts are regenerated from fragments, and ZAC is preserved.

**Design decision D3:** `read_source_files` now assembles sections in a fixed order — Discovery Notes, Directory Tree, Knowledge Graph Analysis, Structural Signatures, Source Files — so a manual courier gets one self-contained file. `output_name` is validated before any filesystem work, so a traversal attempt cannot leave a partial report. The existing agent-addressed return string, tool count, and `#L` range semantics are unchanged, which keeps `tests/test_agent_facing_tool_outputs.py` and ADR-015/019 green.

**Design decision D4:** graph sections reuse two new plain helpers extracted verbatim from `query_graph` and `god_nodes`. When no persisted graph exists, graph data is built in memory and deliberately *not* persisted, so the bundle creates exactly one file. `_build_graph_data` returns `meta`, while `_graph_coverage_line` reads the persisted `graph` envelope key; the in-memory result is normalized into that shape so the coverage line stays honest instead of printing "Coverage: unknown".

**Assumption A1:** the task's literal `python3 -m pytest` command has no pytest module in this environment. Recorded in V2; used `rtk test uv run --project mcp-context-server --with pytest python -m pytest ...` as the RTK-prefixed equivalent for every gate.

**Assumption A2:** the task's line-number anchors were mildly stale (helper extraction points shifted after edits). Anchors were relocated by symbol name, not by raw line number, and each target was verified with `grep` before editing.

**Assumption A3:** the new test imports the context server with `importlib.util.spec_from_file_location` under a unique module name rather than plain `import server`. The repo's other MCP suites use this pattern, and a plain import resolves to a different `server.py` during the full-suite run (`AttributeError: module 'server' has no attribute 'read_source_files'`). Test bodies and assertions are unchanged.

**Assumption A4:** the ADR added to `prompts/fragments/DECISIONS.md` describes the manual/automatic MODE blocks in prose without embedding literal mode-tag syntax, because `test_unified_brain_turn_topology` scans every fragment Markdown file for balanced tags.

**Assumption A5:** the `code-search` skill has two copies (`skill-templates/code-search/SKILL.md` source of truth and the global OpenCode copy). The template was edited first, then copied to the global path and byte-verified per the standing memory quirk, although the task file did not name the second copy.

**Documentation sync:** `mcp-context-server/README.md` + ADR-020, `agents/README.md` + ADR, `agents/DECISIONS.md` + ADR, `prompts/fragments/DECISIONS.md` + ADR-019, `AGENTS.md`, `docs/architecture.md`, and `CHANGELOG.md` were updated. Version bumped 9.99.0 → 9.99.1 with all prompt artifacts regenerated and byte-gated.

**Residuals handed to QA:** D1 and D2 in V4 are pre-existing/environmental full-suite failures, not regressions from this change. No unrelated test was deleted or weakened to force a green run.

**QA hotfix D5:** `output_name` validation now requires a leading alphanumeric character (`[A-Za-z0-9][A-Za-z0-9._-]*`). The old character class accepted `.`, `.md`, and `-leading.md`, which would write hidden or option-like report filenames. The three negative inputs were added to the existing traversal test before the fix; RED then GREEN is recorded in V9 and V10. The tree and signature traversal guards were already correct and are now pinned by `test_read_source_files_blocks_tree_and_signature_traversal`.

**QA hotfix D6:** signature candidates from a directory are sorted case-insensitively before the 200-file cap, so a bundle's Structural Signatures section is deterministic across filesystems. The only other ordering risk, `files_to_process`, was already sorted.

**QA hotfix D7:** the one-line handoff is now a double-backtick inline span containing a literal single-backtick path. The earlier escaped-backtick form rendered as `\`context-reports` in the shipped manual prompt and leaked backslashes to the external Brain. Fixed in fragments `09` and `11`, `agents/README.md`, and the ADR in `prompts/fragments/DECISIONS.md`; agent specs already used the clean form. All prompt artifacts were regenerated and byte-gated in V11.

The hotfix stayed in `tasks/qa/`; no Kanban transition, no commit, and no test was weakened. Staging is re-injected via `custom_context.stage_and_inject_diff` against the current qa path.

External Brain verdicts: QA Engineer issued QA_PASSED (CITE: mcp-context-server/server.py:812,971; prompts/fragments/09-hands_protocols.md:31; prompts/fragments/11-execution_workflow.md:16; tests/test_manual_discovery_bundle.py:66; tests/test_prompt_sync.py:1381). Code Reviewer issued PO_REVIEW_PENDING (0 issues).

Manager closure approval (verbatim answer): "Approved for closure".

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `e807f14de35855c60413876a93833f06e9b457fd`
<!-- END_GIT_DIFF -->

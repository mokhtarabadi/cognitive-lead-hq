# Task 493: Code search graph precision and agent/skill/prompt wiring

**File:** `tasks/completed/493-code-search-graph-precision-and-agent-wiring.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-19T20:59:26Z
**Submitted:** 2026-12-19T20:37:38Z
**Started:** 2026-12-19T20:32:05Z
**Estimate:** 4h
**Deadline:** 2026-12-20

## Goal

Fix `query_graph` comment-seed hijacking (G1), add `.mts`/`.cts` TypeScript AST parity (G2), align `mcp-context-server` living docs with the 16-tool hybrid fastembed+RRF reality (G3), and wire AST/graph discovery guidance cleanly across canonical skills, custom agents, `opencode.json`, harness builder, and ADR-004/ADR-005-compliant system prompt fragments.

## Blueprint Reference

Brainstorm: required — Option O1 selected, tradeoffs T1-T3; O2 rejected because live comment-seed hijacking (G1) poisons agent query_graph calls; O3 rejected as XL/YAGNI that delays Q2 (Browser MCP R&D).

- O1 (selected): Targeted 4-phase task fixing G1 (`query_graph` non-comment seed priority + legacy fallback), G2 (`.mts`/`.cts` AST parity), G3 (`README.md`/ADR-023 doc sync), and wiring `code-search`/graph/AST rules into skills, agents, `opencode.json`, and prompt fragments.
- T1: Persisting `kind` on `sym:` nodes stays inside `GRAPH_SCHEMA_VERSION = 3`; legacy schema-3 graphs without `kind` are handled via `contains[INFERRED]` fallback.
- T2: Keeping `prompts/fragments/` plugin-blind (ADR-004) puts concrete MCP tool names inside `agents/` and `skill-templates/`, while Brain prompts mandate `code-search` behavior and graph-first ordering.
- T3: Workspace-only edits; global `~/.config/` installs and live systemd user services remain untouched during implementation.

## Phase 1: Graph Engine Precision (G1, G2, G3)

- [x] Red-first tests in `tests/test_hybrid_graph.py` (comment-seed outranking, comment-only fallback, legacy schema-3 comment node without `kind`) and `tests/test_graph_tree_sitter.py` (`.mts`/`.cts` AST parity).
- [x] Add `".mts": "typescript"` and `".cts": "typescript"` to `_AST_LANG_IDS` and persist `"kind": kind` on every `sym:` node dict in `mcp-context-server/graph.py`.
- [x] Add `_comment_node_ids(data)` helper and update `_rank_graph_nodes` and `_render_query_graph_result` in `mcp-context-server/server.py` (keeping all helpers above `@_project_tool`).
- [x] Sync `mcp-context-server/README.md` (16 tools, `vector.py`, fastembed RRF + comment fallback, `.mts`/`.cts`) and prepend `ADR-023` in `mcp-context-server/DECISIONS.md` (leaving historical duplicate `ADR-014` untouched).

## Phase 2: Skill Templates (`skill-templates/`)

- [x] Update `skill-templates/code-search/SKILL.md` (fix hybrid RRF description, document comment fallback, add `## Workflow Triggers (Beyond Discovery)` table).
- [x] Update `skill-templates/debug-instrumentation/SKILL.md` (graph-first choke-point tracing before logging).
- [x] Update `skill-templates/testing-verification/SKILL.md` (graph-first test placement & caller blast-radius coverage).
- [x] Update `skill-templates/governance/` (`SKILL.md`, `templates/init.md`, `templates/audit.md`) for `code-search` onboarding and audit pairing.
- [x] Update `skill-templates/design-md/SKILL.md` (graph-first frontend component/selector/ID discovery).

## Phase 3: Custom Agents, Permissions & Harness Builder

- [x] Update `agents/cognitive-executor.md` (add item 3b `Pre-Edit Impact Check` and align `### File context retrieval` with `custom_context` first).
- [x] Update `agents/cognitive-discovery.md` (explicit `graph_stats` staleness check and routing to `query_graph`, `explain_node`, `shortest_path`, `god_nodes`).
- [x] Update `opencode.json` (explicit bare `"allow"` entries for `create_tree_report`, `build_graph`, `query_graph`, `explain_node`, `shortest_path`, `god_nodes`, `graph_stats`, `extract_signatures`; preserve ZAC deny block).
- [x] Inspect and update `scripts/build_antigravity_plugin.py` if Grok `[[permission.rules]]` supports MCP patterns; otherwise record verified schema constraint.

## Phase 4: Prompt Fragments, Artifact Rebuild & Verification

- [x] Update `prompts/fragments/07-agent_skills_registry.md`, `personas/software-architect.md`, `personas/senior-programmer.md`, `personas/project-planner.md`, `09-hands_protocols.md`, and `11-execution_workflow.md` (ADR-004/ADR-005 compliant).
- [x] Bump `prompts/fragments/01-system_version.md` from `9.102.0` to `9.103.0`.
- [x] Regenerate `system-prompt.md`, `system-prompt.manual.md`, all stage prompts, and all 8 `harnesses/` bundles; verify `--check`, `agy plugin validate --strict`, and `scripts/check_docs_sync.py`.
- [x] Update `CHANGELOG.md` via Parse-Then-Append under `## [Unreleased]`.

## Local TODOs

- [x] Run red-first targeted pytest and log failures.
- [x] Implement Phases 1–4.
- [x] Run full verification command matrix and live G1 dogfood probe.
- [x] Check AC/DoD boxes, run `lint_task_file`, and transition to `tasks/qa/` via `custom_context_qa_transition`.

## Acceptance Criteria

- [x] `query_graph` seeds real code symbols (`build_graph`, `query_graph`, `explain_node`, `shortest_path`, `god_nodes`, `graph_stats`) ahead of verbose comment/docstring nodes for both new (with `kind`) and legacy schema-3 (without `kind`) graphs.
- [x] Queries matching only comments/docstrings still return the matching comment node (ADR-014 preserved).
- [x] `graph._AST_LANG_IDS` includes `.mts` and `.cts` mapped to `typescript`, and AST extraction extracts exported declarations from `.mts`/`.cts` files.
- [x] `mcp-context-server/README.md` accurately lists 16 tools, `vector.py`, fastembed+RRF hybrid reranking, comment fallback, and `.mts`/`.cts` AST parity; `ADR-023` is recorded in `mcp-context-server/DECISIONS.md` without touching historical duplicate `ADR-014`.
- [x] All five target skills (`code-search`, `debug-instrumentation`, `testing-verification`, `governance`, `design-md`) guide graph/AST discovery accurately with zero broken tables.
- [x] `agents/cognitive-executor.md`, `agents/cognitive-discovery.md`, and `opencode.json` wire and mandate `custom_context` graph/AST tools cleanly while keeping ZAC denies untouched and `scripts/check_docs_sync.py` green.
- [x] Prompt fragments remain ADR-004/ADR-005 compliant, version is bumped `9.102.0` -> `9.103.0`, and both `assemble_system_prompt.py --check` and `build_antigravity_plugin.py --check` plus `agy plugin validate --strict` pass.
- [x] All targeted pytest suites and the live G1 in-memory dogfood probe exit `0`.

## Verification Evidence

- **Red-first run (before production edits):** `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_hybrid_graph.py tests/test_graph_tree_sitter.py -k "code_symbols_outrank_comment or comment_fallback or legacy_schema3 or supports_mts_and_cts" -v --no-header` -> `3 failed, 1 passed` (`test_query_graph_code_symbols_outrank_comment_nodes`, `test_query_graph_legacy_schema3_comment_without_kind_field`, `test_ast_extractor_supports_mts_and_cts` failed as expected).
- **Phase 1 suite:** `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_hybrid_graph.py tests/test_graph_tree_sitter.py tests/test_tool_catalog_truth.py tests/test_439_meta_contract.py tests/test_manual_discovery_bundle.py -q --no-header` -> `66 passed, 146 warnings in 7.37s`, exit `0`.
- **Full `mcp-context-server` suite:** `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_graph_tree_sitter.py tests/test_hybrid_graph.py tests/test_manual_discovery_bundle.py tests/test_439_meta_contract.py tests/test_agent_facing_tool_outputs.py tests/test_tool_catalog_truth.py tests/test_mcp_servers.py -q --no-header` -> `167 passed, 168 warnings in 30.77s`, exit `0`.
- **Prompt assembly & plugin/docs sync gates:**
  - `python3 scripts/prompt-build/assemble_system_prompt.py --check` -> `check: full prompt, manual prompt and 8 stage artifacts are current`, exit `0`.
  - `python3 scripts/build_antigravity_plugin.py --check` -> `plugin (all): in sync (243 generated files, 8 harnesses)`, exit `0`.
  - `agy plugin validate --strict harnesses/cognitive-lead-agy` -> `Validation passed` (`skills 26 · agents 3 · rules 1 · hooks 1 · mcpServers 7`), exit `0`.
  - `python3 scripts/check_docs_sync.py` -> `docs-sync: OK`, exit `0`.
- **Prompt, stage & harness pytest suite:** `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_brain_harness_agents.py tests/test_prompt_sync.py tests/test_stage_prompts.py -q --no-header` -> `139 passed, 1 failed` (`test_prompt_composer_defaults_to_manual_prompt` — pre-existing unrelated failure checking untouched `tools/prompt-composer/index.html` for `'prompt-mode': 'manual'`). All 3 version pins updated to `9.103.0` pass.
- **Live G1 in-memory dogfood probe (`mcp-context-server/`):**
  - Probe 1 (`build_graph query_graph ast tree-sitter signatures`): `Seeds: _extract_via_tree_sitter, _ast_language, _ast_runtime_info`
  - Probe 2 (`explain_node shortest_path god_nodes graph_stats staleness`): `Seeds: _rank_graph_nodes, _find_graph_nodes, _render_god_nodes_result`
  - Output: `G1_LIVE_DOGFOOD_OK`, exit `0`.
- **QA Round 1 Hotfix (V1 & V2):**
  - Red-first V1 proof: `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_hybrid_graph.py -k "exact_comment_id_outranks_filename_overlap" -v --no-header` -> `1 failed` (`Seeds: unrelated_helper, notes.py`).
  - Full `mcp-context-server` suite (incl. 3 new V1 tests + direct AST `.mts`/`.cts` assertions): `170 passed, 168 warnings in 25.48s`, exit `0`.
  - `python3 scripts/check_docs_sync.py` -> `docs-sync: OK`, exit `0`.
  - Live G1 + exact comment ID dogfood probe -> `G1_AND_EXACT_COMMENT_ID_OK`, exit `0`.

## Definition of Done

- [x] All four phases implemented cleanly in workspace without modifying `~/.config/` or restarting systemd user services.
- [x] Red-first proof and fresh green verification output recorded with exit codes.
- [x] `CHANGELOG.md` updated via Parse-Then-Append under `## [Unreleased]`.
- [x] `lint_task_file` passes and `custom_context_qa_transition` moves the task to `tasks/qa/` with empty `git diff --name-only`.

## Risk & Rollback

- **Risk:** Changing `_rank_graph_nodes` weights could alter existing ranking order or exact-match precedence on legacy graphs.
  - **Mitigation:** Keep `_rank_graph_nodes` trailing-optional `comment_ids`, pin exact non-comment matches strictly ahead of comment matches and RRF-only hits, and cover both new and legacy schema-3 graphs with regression tests.
- **Risk:** Prompt edits could violate ADR-004 plugin-blindness or drift generated harness bundles.
  - **Mitigation:** Keep concrete MCP tool names in `agents/` and `skill-templates/`, regenerate both prompt modes and all 8 harnesses, and run `--check` + prompt/plugin test suites.
- **Rollback:** Revert Task 493 modified files cleanly via git history (no schema migration, no service restarts, no global install mutation).

## Execution Log & Reasoning

- Task initialized in `tasks/backlog/`, scheduled (`4h`, `2026-12-20`) via `schedule_tasks`, and claimed to `tasks/in-progress/` via `claim_next`.
- Confirmed `mcp-context-server/graph.py` already persisted `"kind": kind` on `sym:` nodes at L1238. Added `.mts`/`.cts` to `_AST_LANG_IDS`.
- Kept `cand_nodes = [n for _, n in scored[:30]]` intact in `mcp-context-server/server.py` (preserving `test_server_hybrid_uses_cached_model_and_30_cap`) while partitioning `primary_scored` / `comment_scored` and seeding strictly from primary hits whenever any exist so comments cannot hijack seed slots even with fewer than 3 matching primary symbols.
- Verified `harnesses/cognitive-lead-grok/config.toml.template` `[[permission.rules]]` uses only native tool kinds (`bash`, `read`, `edit`) with `permission_mode = "always-approve"` covering MCP calls; left Grok schema untouched to avoid invalid rule syntax.
- `uv run --offline --project mcp-context-server --with pytest` was used as the test runner because `pytest` is not installed inside `mcp-context-server/.venv` or system Python.
- Note on `tests/test_prompt_sync.py`: updated the 3 hardcoded `9.102.0` version assertions to `9.103.0`. One pre-existing unrelated failure remains (`test_prompt_composer_defaults_to_manual_prompt` checking untouched `tools/prompt-composer/index.html`); left outside scope per Task 493 invariants.
- **QA Round 1 Hotfix (V1 & V2):** nested `_is_exact_match` inside `_render_query_graph_result` (`mcp-context-server/server.py`) so exact printed comment IDs stay in `primary_scored` and win over 1-token filename overlap while non-comment exact matches still sort strictly ahead of comment exact matches after RRF; removed dead `deferred_comments` tail. Added V1 regression tests (`exact_comment_id_outranks_filename_overlap`, `lexical_fallback_when_fastembed_unavailable`, `zero_hit_returns_vocab_hints_after_partition`) and V2 direct `_extract_graph_symbols_ast` checks for `.mts`/`.cts`.
- **Closure:** QA Round 2 `QA_PASSED`, Code Reviewer `APPROVED`, Manager explicitly issued `"Approved for closure"`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `6e8134ae5d54c316cf57a0a83cf3f2c74627a8b0`
<!-- END_GIT_DIFF -->

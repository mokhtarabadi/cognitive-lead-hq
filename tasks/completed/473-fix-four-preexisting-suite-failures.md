# Task 473: Fix four pre-existing test suite failures

**File:** `tasks/completed/473-fix-four-preexisting-suite-failures.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-14T07:03:17Z
**Submitted:** 2026-12-14T06:45:06Z
**Started:** 2026-12-14T06:40:11Z
**Estimate:** 1h
**Deadline:** 2026-12-14

## Source Context

### Variant C: Manager (`**Source:** manager`)

## Goal

Make the full repository test suite pass by resolving the four failures observed during the post-closure smoke run of the grok auto-mode parity fix (task 472), without changing behavior that the passing tests protect.

## Manager's Notes

- Manager asked for a follow-up task in the backlog for the four failures, then session finish. No source fixes in this creation step.

## Local TODOs

- [x] Reproduce each failure individually and capture the exact assertion output
- [x] Classify each failure as a code defect or a stale test expectation, with evidence
- [x] Fix the Rust fn and package-private Java method extraction, or correct the tests if extraction is intentionally out of scope
- [x] Fix the hybrid graph node-cap assertion (server source text check)
- [x] Fix the executor handoff language assertion (expected phrase wording)
- [x] Rerun the targeted tests, then the full suite through the recorded `rtk test` command

## Acceptance Criteria

- [x] `tests/test_graph_tree_sitter.py::test_ast_java_record_and_rust_fn` passes
- [x] `tests/test_graph_tree_sitter.py::test_hotfix_package_private_java_method` passes
- [x] `tests/test_hybrid_graph.py::test_server_hybrid_uses_cached_model_and_30_cap` passes
- [x] `tests/test_input_validation_pipeline.py::test_executor_handoff_uses_requested_language` passes
- [x] Full suite exits 0 through the recorded `rtk test` command with zero failures
- [x] Any stale-expectation correction is justified in the Execution Log with the governing spec or source cited

## Verification Evidence

- **Test command (targeted):** `rtk test uv run --with pytest --with pathspec --with pyyaml --with mcp==1.30.0 python -m pytest tests/test_graph_tree_sitter.py tests/test_hybrid_graph.py tests/test_input_validation_pipeline.py tests/test_stage_prompts.py -q`
- **Actual result (targeted):** `71 passed, 146 warnings in 8.43s` (exit code `0`)
- **Test command (full suite):** `rtk test uv run --with pytest --with pathspec --with pyyaml --with mcp==1.30.0 python -m pytest tests/ -q`
- **Expected result:** all tests pass with exit code 0
- **Actual result:** `1148 passed, 169 warnings in 97.56s` (zero failures)
- **Exit code:** `0`

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append if behavior or expectations changed
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Wrong classification could mask a real graph-extraction defect (Rust fns, package-private Java methods) behind a relaxed test, or break the 30-node hybrid cap contract while chasing a text assertion.
- **Rollback plan:** Revert only the files changed for the failing item under diagnosis; keep each item's change separate so a regression in one does not block the others.

---

## Execution Log & Reasoning

- **D1 (`mcp-context-server/graph.py` regex fallback):** In environments without `tree_sitter` (such as the `uv run` test environment), `graph.py` uses regex fallback extraction. Extended `_GRAPH_SYMBOL_RE` for Rust `fn`/`pub(...)`, added `record` to `_GRAPH_TYPE_RE`, added `_GRAPH_JAVA_PKG_METHOD_RE`, and inspected inline `{ ... }` bodies on `.java` type lines in `_extract_graph_symbols_regex`. Updated `mcp-context-server/README.md` and appended ADR-021 to `mcp-context-server/DECISIONS.md`. Both `test_ast_java_record_and_rust_fn` and `test_hotfix_package_private_java_method` now pass.
- **D2 (`tests/test_hybrid_graph.py::test_server_hybrid_uses_cached_model_and_30_cap`):** Stale test expectation. Per `mcp-context-server/DECISIONS.md:126` (ADR-017) and `mcp-context-server/server.py:398-400`, zero-hit arbitrary node sampling (`data.get("nodes", [])[:30]`) was intentionally removed in favor of `cand_nodes = [n for _, n in scored[:30]]`. Updated the test assertion to pin `cand_nodes = [n for _, n in scored[:30]]` and assert `data.get("nodes", [])[:30]` stays absent.
- **D3 (`tests/test_input_validation_pipeline.py::test_executor_handoff_uses_requested_language`):** Stale test expectation. Per `agents/cognitive-executor.md:253` and `prompts/fragments/24-language_policy.md`, the Output Contract now uses `simple, technical English` rather than `simple English but technical`. Updated the assertion to accept either phrasing while keeping all semantic always-English checks intact.
- **QA Hotfix (F1 — `tests/test_stage_prompts.py::test_brain_turn_returns_pointer_for_oversized_model_output`):** `mcp-brain-bridge/server.py:706-709` requires `project_root` to contain a `tasks/` directory for `persist_brain_turn_output` to write the artifact and return a non-empty `output_address`; without it, `_shape_oversized_result` (`server.py:3215`) skips stubbing when `not address`. Updated the test to pass `project_root=str(proj)` with `(proj / "tasks").mkdir(...)` and resolve relative `output_address` against `proj`.
- **QA Hotfix (F2 — `tests/test_graph_tree_sitter.py::test_regex_mode_java_record_rust_fn_and_pkg_method`):** Added explicit `CONTEXT_GRAPH_EXTRACTOR=regex` positive and negative unit test verifying Rust `pub fn` / `pub(crate) async fn`, Java `record`, and package-private/inline Java methods while asserting control keywords (`if`, `return`, `throw`, `else`) are excluded.
- **Full-suite verification:** Targeted suite (`71 passed in 8.43s`) and full suite (`1148 passed, 169 warnings in 97.56s`) both exited `0`.
- **Modified Files:** `mcp-context-server/graph.py`, `mcp-context-server/README.md`, `mcp-context-server/DECISIONS.md`, `tests/test_graph_tree_sitter.py`, `tests/test_hybrid_graph.py`, `tests/test_input_validation_pipeline.py`, `tests/test_stage_prompts.py`, `CHANGELOG.md`.
- **Closure Approval:** Manager replied "Approved for closure" on 2026-12-14.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `cbbd0563f49c607b5efc8e1ccad4cf8c7aad101d`
<!-- END_GIT_DIFF -->

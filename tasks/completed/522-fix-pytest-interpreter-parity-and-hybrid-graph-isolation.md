# Task 522: Fix pytest interpreter parity and hybrid graph isolation

**File:** `tasks/completed/522-fix-pytest-interpreter-parity-and-hybrid-graph-isolation.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-28T05:45:38Z
**Submitted:** 2026-12-28T05:40:00Z
**Started:** 2026-12-28T05:33:46Z
**Estimate:** 1.0h

## Goal

Isolate `sys.modules["server"]` loading in `tests/test_hybrid_graph.py` so it never collides with `brain-viewer/server.py` during full-suite pytest runs, and align or document one canonical collecting pytest runner across `AGENTS.md` and `tests/README.md`, resolving the `pathspec` interpreter split between `mcp-brain-bridge/.venv` and `mcp-context-server`.

## Manager's Notes

Evidence citations:

- `tasks/archive/515-full-auto-relay-chaining-ui-feedback-and-test-parity.md:98`
- `tasks/archive/518-retire-legacy-litellm-brain-runtime.md:64-65,102`
- `tasks/completed/520-final-cleanup-cwd-upgrade-workflow-and-v10-release.md:136,145,172-177`

`mcp-brain-bridge/.venv` has pytest and lacks `pathspec`. `mcp-context-server/.venv` has `pathspec` and lacks pytest. Full-suite collection on the bridge venv fails on five context-server modules. A collecting interpreter can still hit `tests/test_hybrid_graph.py` `server` module collisions. The prescribed friction command on the context-server venv failed because that venv has no pytest.

## Local TODOs

- [x] Reproduce the `pathspec` collection split and the hybrid-graph `server` collision
- [x] Add RED-first isolation coverage for `tests/test_hybrid_graph.py`
- [x] Isolate `sys.modules["server"]` loading in `tests/test_hybrid_graph.py`
- [x] Document one canonical collecting pytest runner in `AGENTS.md` and `tests/README.md`
- [x] Run the full `tests/` suite with that runner and record evidence

## Acceptance Criteria

- [x] A single-command full `tests/` pytest run exits `0`
- [x] The full-suite command uses zero `--ignore` flags
- [x] `tests/test_hybrid_graph.py` has zero `server` module collisions with `brain-viewer/server.py`
- [x] `AGENTS.md` and `tests/README.md` name the same canonical collecting pytest runner
- [x] The `pathspec` interpreter split is resolved or explicitly pinned by that canonical runner

## Verification Evidence

- **Test command:** rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q
- **Expected result:** Full suite exits 0 with no collection errors and no hybrid-graph `server` collisions
- **Actual result:** 997 passed, 176 warnings in 177.04s. Zero `--ignore` flags. Viewer-then-hybrid pair passed 65. Hybrid-then-mcp-servers pair passed 114. Bridge-venv collect-only of the five previously failing modules collected 93 tests.
- **Exit code:** 0

RED, before the isolation patch:

- Command: `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_hybrid_graph.py -k "ignores_foreign_sys_modules_server or preserves_real_pathspec or abi_pathspec_fallback"`
- RTK result: exit 1, `3 failed, 11 deselected in 0.46s`
- Raw diagnostic rerun, required because RTK collapsed the failure text: exit 1
  - foreign `sys.modules["server"]` made `_load_context_modules()` return `/fake/brain-viewer/server.py`
  - comment-extractor left `sys.modules["pathspec"]` as a `MagicMock`
  - `tests/conftest.py` did not exist

GREEN gates:

- `python3 -m py_compile tests/conftest.py tests/test_hybrid_graph.py` exit 0
- `python3 -m py_compile tests/conftest.py tests/test_hybrid_graph.py tests/test_prompt_sync.py` exit 0
- `rtk test mcp-brain-bridge/.venv/bin/python -m pytest --collect-only -q tests/test_task_timestamps.py tests/test_439_meta_contract.py tests/test_bundle_tasks.py tests/test_graph_tree_sitter.py tests/test_manual_discovery_bundle.py` exit 0, `93 tests collected in 2.23s`
- `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_hybrid_graph.py tests/test_mcp_servers.py` exit 0, `114 passed, 22 warnings in 17.96s`
- `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q tests/test_brain_viewer.py tests/test_hybrid_graph.py` exit 0, `65 passed, 2 warnings in 19.14s`
- `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q` exit 0, `997 passed, 176 warnings in 177.04s`
- `wc -c AGENTS.md` = 19648, under the 32768 discovery ceiling
- Stack-skill skip: repo root `/home/mohammad/cognitive-lead-hq`; markers `mcp-context-server/pyproject.toml`, `mcp-brain-bridge/pyproject.toml`; matched stack skills empty; reason `Test-suite isolation and runner documentation change with no matching stack skill`. Base gate is the canonical `rtk test` suite.
- `lint_task_file` on `tasks/in-progress/522-fix-pytest-interpreter-parity-and-hybrid-graph-isolation.md` passed.

Closure gate:

- `AGENTS.md` and `docs/conventions.md` name no mandatory full-suite closure test command. No suite command was invented.
- `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q tests/test_hybrid_graph.py tests/test_mcp_servers.py tests/test_brain_viewer.py tests/test_prompt_sync.py` exit 0, `271 passed, 24 warnings in 31.91s`
- `rtk test mcp-brain-bridge/.venv/bin/python -m pytest --collect-only -q tests/test_task_timestamps.py tests/test_439_meta_contract.py tests/test_bundle_tasks.py tests/test_graph_tree_sitter.py tests/test_manual_discovery_bundle.py` exit 0, `93 tests collected in 2.26s`
- Stack-skill skip: repo root `/home/mohammad/cognitive-lead-hq`; markers `mcp-context-server/pyproject.toml`, `mcp-brain-bridge/pyproject.toml`; matched stack skills empty; reason `Closure-only turn on test harness and runner docs with no matching stack skill`.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Changing the collecting interpreter or `server` import path can hide real collection failures or break hybrid-graph tests.
- **Rollback plan:** Revert the hybrid-graph isolation patch and restore the previous runner documentation.

---

## Execution Log & Reasoning

- Claimed the task with Planner `claim_next`. Live planner left `**File:**` on the backlog path, so only that header was corrected to the in-progress path. `**Status:**` was already `in-progress` and `**Started:**` was left untouched.
- Assumption A1: the live `mcp-context.service` still runs the pre-523 `qa_transition`, so the in-progress task path stays out of `modified_files`.
- Inspection: `AGENTS.md` had no pytest runner line and was 19387 bytes before the edit. `test_cognitive_mode_config_is_manual_by_default` read only the worktree JSON and did not call `resolve_cognitive_mode`. `tests/test_prompt_sync.py` and `tests/test_tool_catalog_truth.py` mention `AGENTS.md` by content, not by line number. `tests/DECISIONS.md` latest ADR was ADR-021.
- RED tests were appended first. All three failed for the missing behaviors, then the harness was fixed.
- `tests/test_hybrid_graph.py` now loads context-server modules under unique `importlib` names, appends the context-server directory, and stubs `pathspec` only when `find_spec` returns `None`. The foreign-server regression resets `_CONTEXT_MODULES_CACHE` before reload.
- `tests/conftest.py` appends only `mcp-context-server/.venv/lib/pythonX.Y/site-packages` when `pathspec` is absent. Bridge Python is 3.13.18 and that site-packages directory exists.
- `test_cognitive_mode_config_is_manual_by_default` now reads `git show :.opencode/cognitive-mode.json` when `.git` exists. The index blob is still `"mode": "manual"`. The unstaged worktree file was not edited.
- `AGENTS.md` and `tests/README.md` now name the same canonical runner. `AGENTS.md` is 19648 bytes. `tests/DECISIONS.md` gained ADR-022. `CHANGELOG.md` gained one Unreleased Fixed bullet.
- `.opencode/cognitive-mode.json` and `tasks/backlog/*` were not edited or staged. Production runtime under the MCP servers was not edited.
- QA Round 1: VERDICT: QA_PASSED (zero defects; all 4 test-matrix categories passed).
- Code Review: PO_REVIEW_PENDING (zero `[BLOCKER]` or `[SHOULD FIX]` findings; technical approval granted).
- Manager Closure Approval: "Approved for closure" received in Brain ACP Chat at 2026-12-28T05:43:42Z (2026-12-28T06:43:42+01:00).

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `02dd8e318ae9645f0a2aa53a438a0275672acd6a`
<!-- END_GIT_DIFF -->

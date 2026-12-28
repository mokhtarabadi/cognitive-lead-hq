# Task 529: Harden relay handoff continuation, pytest isolation, and doc sync

**File:** `tasks/completed/529-harden-relay-handoff-continuation-pytest-isolation-and-doc-sync.md`
**Source:** manager
**Type:** improvement
**Status:** closed
**Submitted:** 2026-12-28T09:13:43Z
**Finished:** 2026-12-28T10:27:02Z
**Started:** 2026-12-28T09:02:44Z
**Deadline:** 2026-12-28
**Estimate:** 1.0h

## Goal

Codify Relay `execute_handoff` continuation, isolate lint-server tests from `sys.modules["server"]`, document the canonical closure pytest gate, and sync stale mobile auto-font comments and docs to the live 14px/15px defaults.

## Manager's Notes

Approved implementation handoff `hoff_77ffbf6b5235`. Do not edit `.opencode/cognitive-mode.json`, `scripts/web-shell.sh` icon link, or `mcp-context-server/friction_sensor.py`. Do not push, restart host daemons, or install harnesses globally. Regenerate `system-prompt.md` and all harness bundles only through the assembler and `scripts/build_antigravity_plugin.py --target all`. Brainstorm: not required — every confirmed defect has a single low-risk, reversible fix grounded directly in `context-reports/sprint-final-meta-discovery.md`.

## Local TODOs

- [x] Create, schedule, and claim this task
- [x] Inspect edit anchors before writing tests or code
- [x] Add RED regression tests in `tests/test_prompt_sync.py`
- [x] Track A: Relay continuation prose, `v10.0.1` bump, prompt and harness rebuild
- [x] Track B: unique-module lint test load and `docs/conventions.md` closure gate
- [x] Track C: mobile auto-font comment and `docs/web-shell.md` parity
- [x] Living-folder ADRs, changelog, and GREEN verification gates

## Acceptance Criteria

- [x] `execute_handoff` continuation is documented in `agents/cognitive-executor.md`, `prompts/fragments/09-hands_protocols.md`, `prompts/fragments/11-execution_workflow.md`, and assembled `system-prompt.md`, and the unconditional discovery STOP sentence is gone
- [x] `<system_version>` and `AGENTS.md` overview are `10.0.1`, and prompt plus harness `--check` gates exit 0
- [x] Loading `mcp-lint-server/tests/test_deleted_skill_refs.py` does not bind `sys.modules["server"]` to the lint server
- [x] Canonical `pytest tests/` and bare repo-root `pytest -q` both exit 0
- [x] `docs/conventions.md` names the canonical closure command `python -m pytest tests/ -q`
- [x] `scripts/web-shell-mobile.js` and `docs/web-shell.md` state 14px portrait and 15px landscape
- [x] `lint_task_file` passes on the active task file

## Verification Evidence

- **Test command:** rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_prompt_sync.py -k "execute_handoff_continuation or do_not_poison_sys_modules_server"
- **Expected result:** RED exit 1 before fixes; GREEN suites and sync checks exit 0 after edits
- **Actual result:** RED `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_prompt_sync.py -k "execute_handoff_continuation or do_not_poison_sys_modules_server"` failed with `2 failed, 106 deselected in 5.38s`. Raw diagnostic rerun exited 1 with the same two failures: `execute_handoff` absent from the executor, and the lint-test probe left `server` in `sys.modules`. After edits, `python3 -m py_compile mcp-lint-server/tests/test_deleted_skill_refs.py` exited 0. `node --check scripts/web-shell-mobile.js` exited 0. `python3 scripts/prompt-build/assemble_system_prompt.py --check` exited 0 with `check: system-prompt.md is current`. `python3 scripts/build_antigravity_plugin.py --target all --check` exited 0 with `plugin (all): in sync (248 generated files, 8 harnesses)`. `python3 scripts/check_docs_sync.py` exited 0 with `docs-sync: OK`. `agy plugin validate --strict harnesses/cognitive-lead-agy` exited 0. `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_prompt_sync.py mcp-lint-server/tests` exited 0 with `113 passed in 5.14s`. `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest mcp-lint-server/tests -q` exited 0 with `5 passed in 0.72s`. Canonical `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q` exited 0 with `1019 passed, 176 warnings in 202.96s`. Bare repo-root `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q` exited 0 with `1024 passed, 176 warnings in 184.15s`. `lint_task_file` passed on the active task file. QA Round 1 hotfix RED `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_prompt_sync.py -k "execute_handoff_continuation or do_not_poison_sys_modules_server"` exited 1 with `1 failed, 1 passed, 106 deselected in 3.32s`. Raw diagnostic rerun exited 1 because `python -m pytest tests/ -q` was still present in `prompts/fragments/11-execution_workflow.md`. After the fragment fix and rebuild, `grep -n "python -m pytest" prompts/fragments/11-execution_workflow.md` exited 1, `grep -n "execute_handoff" prompts/fragments/11-execution_workflow.md` exited 0 on Step 1 and Step 9, and `grep -n "python -m pytest" system-prompt.md` exited 1. `python3 -m py_compile tests/test_prompt_sync.py mcp-lint-server/tests/test_deleted_skill_refs.py` exited 0. Assemble `--check`, harness `--check`, docs sync, and `agy plugin validate --strict` all exited 0. Focused suite `113 passed in 3.67s`. Pin suite `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q tests/test_prompt_sync.py tests/test_zed_acp.py mcp-lint-server/tests` exited 0 with `123 passed in 9.49s`. Canonical suite re-run exited 0 with `1019 passed, 176 warnings in 167.18s`. Bare repo-root suite re-run exited 0 with `1024 passed, 176 warnings in 161.29s`. Closure canonical `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q` exited 0 with `1019 passed, 176 warnings in 211.04s`. Closure bare repo-root `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q` exited 0 with `1024 passed, 176 warnings in 186.40s`. Closure `python3 scripts/prompt-build/assemble_system_prompt.py --check` exited 0 with `check: system-prompt.md is current`. Closure `python3 scripts/build_antigravity_plugin.py --target all --check` exited 0 with `plugin (all): in sync (248 generated files, 8 harnesses)`. Closure `python3 scripts/check_docs_sync.py` exited 0 with `docs-sync: OK`.
- **Exit code:** 0
- **Stack-skill skip:** repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `build.gradle.kts, pyproject.toml, package.json`; matched stack skills list empty; reason phrase: prompt Markdown, Python pytest, and vanilla JS comment sync have no matching framework blueprint in the registry.

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Version pins in existing tests and `LLM.txt` still cite `10.0.0`, and a missed rebuild leaves harness `--check` red.
- **Rollback plan:** Revert the feature commit and regenerate the prompt and harnesses from the reverted sources.

---

## Execution Log & Reasoning

- Brainstorm: not required — every confirmed defect has a single low-risk, reversible fix grounded directly in context-reports/sprint-final-meta-discovery.md.
- Assumption A1: live Planner `schedule_tasks` accepts `assignments`, not the handoff name `specs`. The same `529:1.0h:2026-12-28` value was passed as `assignments`.
- Assumption A2: `claim_next` updated `**Status:**` and stamped `**Started:**`, but left `**File:**` on the backlog path. Only that File line was normalized to the in-progress path.
- Step 1 verify: `test -f tasks/in-progress/529-harden-relay-handoff-continuation-pytest-isolation-and-doc-sync.md` exited 0.
- Step 2 anchors: `prompts/fragments/01-system_version.md` is `10.0.0`. `tests/test_prompt_sync.py` pins `10.0.0` at lines 59, 502, 831, 1694, 1810, and 1811. `tests/test_zed_acp.py:969` and `LLM.txt:955` also pin `10.0.0`. `mcp-lint-server/server.py` imports only stdlib and `mcp`, so unique-module loading does not need `sys.path[0]`. `docs/conventions.md` has no closure-test section. Next ADR numbers are `prompts/DECISIONS.md` ADR-008 and `mcp-lint-server/DECISIONS.md` ADR-008. Mobile code already returns `PORTRAIT_FONT_SIZE = 14` and `LANDSCAPE_FONT_SIZE = 15`; the JSDoc at line 136 and `docs/web-shell.md:130` still say 12/14.
- Step 3 RED: `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_prompt_sync.py -k "execute_handoff_continuation or do_not_poison_sys_modules_server"` exited 1 with `2 failed, 106 deselected in 5.38s`.
- Step 4 Track A: documented Relay `hands_action: "execute_handoff"` continuation, bumped the shipped prompt to `10.0.1`, and regenerated `system-prompt.md` plus all 8 harness bundles. Existing `10.0.0` pins in `tests/test_prompt_sync.py`, `tests/test_zed_acp.py`, `LLM.txt`, and `prompts/README.md` were updated so the version bump could pass.
- Step 5 Track B: lint tests now load `mcp_lint_server_under_test`. `docs/conventions.md` names the canonical closure command.
- Step 6 Track C: mobile JSDoc and `docs/web-shell.md` now state 14px portrait and 15px landscape.
- Step 7 GREEN: syntax, assemble `--check`, harness `--check`, docs sync, and `agy plugin validate --strict` all exited 0. Focused prompt-sync plus lint suite `113 passed`. Lint suite `5 passed`. Canonical suite `1019 passed, 176 warnings in 202.96s`. Bare repo-root suite `1024 passed, 176 warnings in 184.15s`. All GREEN commands exited 0.
- Assumption A3: version-pin companion files were updated because the ordered `10.0.1` bump would otherwise fail the GREEN suite.
- Left untouched: `.opencode/cognitive-mode.json`, `scripts/web-shell.sh:622`, `scripts/web-shell-proxy.py`, and `mcp-context-server/friction_sensor.py`. No global harness install, no push, and no host-daemon restart.
- QA Round 1: `QA_REJECTED` on V1 and V2. V1 reproduced: `prompts/fragments/11-execution_workflow.md:47` and `system-prompt.md:553` hardcoded `python -m pytest tests/ -q` in the global prompt. V2 reproduced as a test-boundary gap: the regression tests did not forbid that leakage, did not require the full `uv run` closure command, and did not invoke the lint archive-path case before the isolation assertions.
- QA Round 1 hotfix RED: tightened tests failed with `1 failed, 1 passed, 106 deselected in 3.32s` because the leaked pytest sentence was still in the workflow fragment.
- QA Round 1 hotfix GREEN: removed only that leaked sentence, regenerated `system-prompt.md` and all 8 harness bundles, and re-ran the ordered gates plus the canonical and bare suites. Focused suite `113 passed`. Pin suite `123 passed`. Canonical suite `1019 passed`. Bare suite `1024 passed`. All GREEN commands exited 0.
- QA Round 2: `QA_PASSED`. Relay `hands_action` was `idle`, so Hands stopped and did not chain Code Reviewer.
- Manager ordered Hands to keep the brain turn. Code Reviewer returned technical `APPROVED` and `PO_REVIEW_PENDING`. Relay `hands_action` is `idle_wait_for_brain_chat`, gate `PO closure approval required`. The non-blocking nit about `mcp-lint-server/DECISIONS.md` ADR order does not require a fix. The task stays in `tasks/qa/`.
- QA Round 2 verdict: VERDICT: QA_PASSED (V1 and V2 closed; citations: prompts/fragments/11-execution_workflow.md:9, prompts/fragments/11-execution_workflow.md:52, mcp-lint-server/tests/test_deleted_skill_refs.py:10, tests/test_prompt_sync.py:1896, tests/test_prompt_sync.py:1922).
- Code Reviewer verdict: APPROVED -> PO_REVIEW_PENDING (0 blockers, 0 should-fix, 1 non-blocking nit at mcp-lint-server/DECISIONS.md:3).
- Manager closure approval: explicit "Approved for closure" received in Brain ACP Chat at 2026-12-28T10:18:40Z (2026-12-28T11:18:40+01:00).
- Closure gates: canonical suite `1019 passed, 176 warnings in 211.04s` exit 0. Bare repo-root suite `1024 passed, 176 warnings in 186.40s` exit 0. Assemble `--check`, harness `--check`, and docs sync all exited 0. Index hygiene confirmed `.opencode/cognitive-mode.json` unstaged and forbidden paths unstaged.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `f3d3b48e9b3a634907de968201fb91dbb8635deb`
<!-- END_GIT_DIFF -->

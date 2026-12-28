# Task 530: Relay rule-violation handoff and T2 global sync boundary

**File:** `tasks/completed/530-relay-rule-violation-handoff-and-t2-global-sync-boundary.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-28T12:09:32Z
**Submitted:** 2026-12-28T11:53:15Z
**Started:** 2026-12-28T11:47:59Z
**Estimate:** 1.0h
**Deadline:** 2026-12-28

## Goal

Forward Relay rule-violation halts through `brain_turn`, and gate Hands T2 global sync on explicit Manager approval.

## Manager's Notes

Implement approved Option O1 inside the repository only. No writes outside the workspace, no host service restarts, no global installs, and no raw git add, commit, checkout, or push. Leave `.opencode/cognitive-mode.json`, `scripts/web-shell.sh`, `scripts/web-shell-proxy.py`, and `mcp-context-server/friction_sensor.py` untouched and unstaged.

## Local TODOs

- [x] Create, schedule, and claim this task
- [x] Add failing regression tests and confirm RED
- [x] Forward Relay rule-violation warnings through `brain_turn`
- [x] Gate T2 global sync and add U5 brain prompt copies
- [x] Bump the prompt to `10.0.2`, sync docs, and rebuild generated artifacts
- [x] Run GREEN gates, lint the task file, and move it to QA

## Acceptance Criteria

- [x] Relay validation text forwards `RULE VIOLATION WARNING` through `brain_turn(include_diff=False, context_paths=[])` and then follows `hands_action`
- [x] Manual Courier validation still outputs the warning to the Manager
- [x] Workspace Security keeps the outside-workspace ban and adds the Manager-approved T2 global-sync exception
- [x] Edit Tool Discipline still requires native tools for repository edits and allows documented Path B deploy commands only during an approved T2 upgrade
- [x] `LLM.txt` U5 copies Cursor and Claude brain prompts, and the Hands boundary allows approved T2 Path B work while session-hosting restarts stay on the Manager host shell
- [x] Shipped prompt version is `10.0.2`, harness bundles are regenerated, and the canonical pytest suite exits 0
- [x] Forbidden files stay untouched and unstaged

## Verification Evidence

- **Test command:** rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q
- **Expected result:** RED exits 1 with 2 failed before source edits; GREEN canonical suite exits 0
- **Actual result:** RED `2 failed, 117 deselected in 1.06s`. GREEN gates: `py_compile` exit 0; `assemble_system_prompt.py --check` reported `system-prompt.md is current`; plugin `--check` reported `in sync (248 generated files, 8 harnesses)`; `docs-sync: OK`; `agy plugin validate --strict` passed. Focused suite `119 passed in 11.31s`. Canonical suite `1020 passed, 176 warnings in 183.32s`.
- **Exit code:** 0
- **Closure gates:** `python3 scripts/prompt-build/assemble_system_prompt.py --check` exit 0 (`system-prompt.md is current`). `python3 scripts/build_antigravity_plugin.py --target all --check` exit 0 (`in sync (248 generated files, 8 harnesses)`). `python3 scripts/check_docs_sync.py` exit 0 (`docs-sync: OK`). `agy plugin validate --strict harnesses/cognitive-lead-agy` exit 0. Canonical `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q` reported `1020 passed, 176 warnings in 167.48s`, exit 0. Ordered bare command `rtk test pytest -q` exited 127 because `pytest` is not on PATH; raw rerun also exited 127. Repo-root collection `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q` reported `1025 passed, 176 warnings in 160.99s`, exit 0.
- **Closure exit code:** 0 for every runnable closure gate. The missing PATH `pytest` binary was not installed.

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** A vague T2 carve-out could authorize host writes without Manager approval, or a prompt edit could drop an existing pinned substring.
- **Rollback plan:** Revert the feature commit and regenerate `system-prompt.md` plus the harness bundles.

---

## Execution Log & Reasoning

Brainstorm: not required — both contract gaps are grounded in context-reports/relay-rule-violation-and-sync-discovery.md with a single reversible fix path.

Assumption A1: Global harness reinstall stays deferred because this handoff forbids writes outside the workspace. Repo rebuild of `system-prompt.md` and `harnesses/` is in scope.

RED: `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q tests/test_prompt_sync.py tests/test_zed_acp.py -k "relay_rule_violation_warning_forwards or llm_txt_synced_for_v9_106_0"` exited 1 with `2 failed, 117 deselected in 1.06s`. Raw rerun exited 1. The new prompt test failed because `brain_turn(include_diff=False, context_paths=[])` was absent from `prompts/shared/validation-phase.md`. The LLM sync test failed because `10.0.2` was absent from `LLM.txt`.

Track A: Relay validation text now halts the violating step and forwards the warning through `brain_turn`. Manual Courier still reports the warning to the Manager. The executor keeps the existing skill-file cross-check and the no-bash-before-validation sentence.

Track B and C: Workspace Security keeps the outside-workspace ban and adds the Manager-approved T2 exception. Edit Tool Discipline still requires native tools for repository edits and allows documented Path B deploy commands only during an approved T2 upgrade. U5 now copies the Cursor and Claude brain prompts. The Hands boundary allows approved Path B work and still leaves session-hosting restarts and reboot on the Manager host shell.

Track D: shipped version is `10.0.2`. `system-prompt.md` and 248 harness files were regenerated. Living folder docs for agents and conventions record the contract change.

GREEN: `python3 -m py_compile tests/test_prompt_sync.py tests/test_zed_acp.py` exit 0. `python3 scripts/prompt-build/assemble_system_prompt.py --check` exit 0. `python3 scripts/build_antigravity_plugin.py --target all --check` exit 0. `python3 scripts/check_docs_sync.py` exit 0. `agy plugin validate --strict harnesses/cognitive-lead-agy` exit 0. Focused `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q tests/test_prompt_sync.py tests/test_zed_acp.py` reported `119 passed in 11.31s`, exit 0. Canonical `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q` reported `1020 passed, 176 warnings in 183.32s`, exit 0.

Hygiene: `.opencode/cognitive-mode.json` remains the only pre-existing unstaged local override. `scripts/web-shell.sh`, `scripts/web-shell-proxy.py`, and `mcp-context-server/friction_sensor.py` are untouched. No host install, restart, or push ran.

Stack-skill skip: repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `build.gradle.kts, pyproject.toml, package.json`; matched stack skills list empty; reason phrase: prompt Markdown, agent contract, LLM.txt runbook, and Python pytest changes have no matching stack blueprint in the registry.

### Closure audit

- QA Round 1 verdict: `VERDICT: QA_PASSED` at `2026-12-28T11:56:58Z`. Relay `hands_action` was `idle`, so Hands did not chain the Code Reviewer.
- Code Reviewer status: `PO_REVIEW_PENDING` at `2026-12-28T11:58:08Z`. Technical approval with 0 blockers, 0 should-fix issues, and 0 nits. The Manager requested the review in Brain ACP Chat at `2026-12-28T11:57:38Z`.
- Manager closure approval: explicit `"Approved for closure"` received in Brain ACP Chat at `2026-12-28T11:58:13Z`.
- Step 1 verification: `grep -n "PO_REVIEW_PENDING"` returned 10 lines, not 1, because the injected factual diff repeats the human-gate rule. The closure audit line above is the recorded verdict.
- Closure gates: assemble `--check`, harness `--check`, docs sync, and `agy plugin validate --strict` exited 0. Canonical suite `1020 passed, 176 warnings in 167.48s`, exit 0. `rtk test pytest -q` exited 127 because `pytest` is not on PATH; the raw rerun also exited 127. Repo-root `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q` reported `1025 passed, 176 warnings in 160.99s`, exit 0.
- Assumption A2: the ordered bare `pytest` binary is absent, so the repo-root uv suite is the runnable collection that includes `mcp-lint-server/tests`. No package was installed.
- Assumption A3: `**Finished:**` was not hand-written. `agents/cognitive-executor.md` requires that stamp to be written by `commit_and_clean_task`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `b4d2cc40514bdc985cfe77ad24474e197a526fcf`
<!-- END_GIT_DIFF -->

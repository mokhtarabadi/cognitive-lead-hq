# Task 512: Passive friction sensor, retrospective digest, and Manager-gated HQ exporter (v9.106.0)

**File:** `tasks/completed/512-passive-friction-sensor-and-hq-exporter.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-27T11:16:03Z
**Submitted:** 2026-12-27T11:03:59Z
**Started:** 2026-12-27T10:52:12Z
**Estimate:** 4h
**Deadline:** 2026-12-28

## Goal

Implement stdlib-only `mcp-context-server/friction_sensor.py`, expose 3 `@_project_tool` tools on `CustomContext` (`record_friction_event`, `build_retrospective_digest`, `export_hq_sensor_issue`), wire fail-soft passive friction hooks in `qa_transition`, `commit_and_clean_task`, and `mcp-brain-bridge/relay_v2.py`, bump `<system_version>` from `9.105.0` to `9.106.0` and record it in `CHANGELOG.md` before prompt rebuild, align `prompts/fragments/21-self_improvement_protocol.md`, `agents/cognitive-executor.md`, `skill-templates/kanban-lifecycle/templates/04-archive.md`, and `LLM.txt`, rebuild prompts and all 8 harnesses, and verify with 4-category offline TDD tests.

## Manager's Notes

Brainstorm: required — selected Option O1 (T1–T4); O2 lost because CLI lacked passive lifecycle hooks and added 28th-skill churn across 8 harnesses; O3 lost because a 10th daemon and viewer SQLite coupling broke manual/automatic repos.

Stack-skill skip: root: /home/mohammad/cognitive-lead-hq; markers scanned: mcp-context-server/pyproject.toml, mcp-brain-bridge/pyproject.toml, prompts/fragments/, agents/, skill-templates/, tests/; matched stack skills: none; reason: pure-stdlib Python MCP module, passive hooks, prompt/executor updates, and offline pytest suites with no web/mobile/backend framework code.

Hard scope exclusions:
- Never call `brain_turn`.
- Never run `git add`, `git commit`, `git checkout`, or `git push`.
- Never run a live `gh issue create` or `gh issue list` against GitHub during implementation or tests; all `gh` calls in tests MUST use an injected offline `GhRunner` fake.
- Never edit `brain-viewer/`, `scripts/web-shell*`, live `~/.config/opencode/`, or systemd service units.
- Keep `.opencode/cognitive-mode.json` `"mode": "manual"` and `## Manager-Facing Concision Contract` byte-identical.
- Single-governed HQ slug law: never write the governed HQ repository slug inside `mcp-context-server/`, `mcp-brain-bridge/`, `agents/`, or `skill-templates/`.
- Executor forbidden-token law: never write `"brain-viewer"`, `"render_output"`, `"Headless External Brain Turns (Manual Mode CLI Path)"`, or the task number in `agents/cognitive-executor.md` or any generated harness copy.

## Local TODOs

### Phase 1: TDD Red Tests + Core friction_sensor.py

- [x] Step 2: Write failing offline test suite `tests/test_friction_sensor.py` covering Happy, Boundary, Negative, and Concurrency / Passive Integration, then record RED.
- [x] Step 3: Implement `mcp-context-server/friction_sensor.py` and verify GREEN.

### Phase 2: Register 3 MCP Tools & Wire Fail-Soft Passive Hooks

- [x] Step 4: Wire `mcp-context-server/server.py` tools and fail-soft hooks in `qa_transition` and `commit_and_clean_task`.
- [x] Step 5: Wire fail-soft passive relay friction hook in `mcp-brain-bridge/relay_v2.py`.
- [x] Step 6: Update MCP tool registry pin and add passive-hook tests, then verify GREEN.

### Phase 3: Version Bump, Protocol, Executor, Archive, LLM.txt, and Rebuild

- [x] Step 7: Bump `<system_version>` to `9.106.0`, update `CHANGELOG.md`, and align `prompts/fragments/21-self_improvement_protocol.md` before prompt rebuild.
- [x] Step 8: Update `agents/cognitive-executor.md` and `skill-templates/kanban-lifecycle/templates/04-archive.md`.
- [x] Step 9: Update `LLM.txt` version citation and U3/U8 parity for `friction_sensor.py`.
- [x] Step 10: Rebuild system prompts and all 8 harnesses after the version bump and changelog update.

### Phase 4: Contract Tests, Living Folder Docs, and QA Transition

- [x] Step 11: Update version pins and add prompt-sync / `LLM.txt` contract tests.
- [x] Step 12: Update living folder docs in every touched component directory.
- [x] Step 13: Run the full verification suite, lint the task file, and transition to QA.

### Phase 5: QA Round 1 Hotfix

- [x] QA Round 1 Hotfix (F1-F3): inspect `build/stage-prompts/` tracking, tighten `_REPO_SLUG_RE`, add the missing offline test oracles, re-verify, and re-inject the staged diff.

## Acceptance Criteria

- [x] Stdlib-only `mcp-context-server/friction_sensor.py` records, redacts, fingerprints, and stores friction events under `tasks/.sessions/friction-sensors.jsonl` with mode `0o600` and symlink refusal.
- [x] `build_retrospective_digest` aggregates passive events, completed-task scans above the git-diff marker, and changelog signals, caps findings at 7, and reports rolling export-cap status.
- [x] `export_hq_sensor_issue` fails closed without a valid `hq_repo` or `CL_HQ_REPO`, requires `file:line` evidence, Manager approval, duplicate confirmation, workspace `--body-file`, and enforces 2-per-retro and rolling 7-day UTC caps. Tests never call live GitHub.
- [x] Three `@_project_tool` tools are registered on `CustomContext`, and fail-soft hooks record `rework_bounce`, pre-diff task-log friction, and relay pause/timeout/ack-warning events without breaking QA, closure, or relay turns.
- [x] `<system_version>` is `9.106.0`, `CHANGELOG.md` records the bump before prompt rebuild, fragment 21 keeps the single governed HQ slug copy and workspace `--body-file`, executor and archive template stay free of forbidden tokens, and prompts plus all 8 harnesses are rebuilt.
- [x] Offline 4-category tests, MCP/relay suites, prompt-sync, stage, harness, skill-registry, and LLM.txt suites pass, living docs are synced, and `lint_task_file` plus `lint_system_prompt_sync` pass.

## Verification Evidence

- **Test command:** rtk test uv run --with pytest --with httpx --with fastmcp pytest -q tests/test_friction_sensor.py
- **Expected result:** RED before `friction_sensor.py` exists, GREEN after implementation
- **Actual result (RED):** `rtk test uv run --with pytest --with httpx --with fastmcp pytest -q tests/test_friction_sensor.py` exited 2. Raw diagnostic rerun exited 2: collection failed with `ModuleNotFoundError: No module named 'friction_sensor'`.
- **Exit code (RED):** 2
- **Test command (GREEN core):** `rtk test uv run --with pytest --with httpx --with fastmcp pytest -q tests/test_friction_sensor.py`
- **Expected result (GREEN core):** 8 passed after implementation and hook tests
- **Actual result (GREEN core):** `8 passed` with the XML uv pins plus `mcp[cli]<2` and `pathspec`. Exit code 0.
- **Exit code (GREEN core):** 0
- **Test command (Phase 2 MCP):** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_friction_sensor.py tests/test_mcp_servers.py`
- **Expected result (Phase 2 MCP):** friction plus MCP suites green, including the 19-tool registry pin
- **Actual result (Phase 2 MCP):** `108 passed, 22 warnings in 27.20s`. Exit code 0.
- **Exit code (Phase 2 MCP):** 0
- **Test command (Phase 2 relay):** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_relay_v2.py`
- **Expected result (Phase 2 relay):** relay suite green, including passive friction logging
- **Actual result (Phase 2 relay):** `11 passed, 1 warning in 10.79s`. Exit code 0. The XML uv command failed only `test_relay_v2_live_brain_viewer_integration_and_concurrency` because that environment lacks `acp`; the bridge venv run is the valid relay gate.
- **Exit code (Phase 2 relay):** 0
- **Compile:** `python3 -m py_compile mcp-context-server/friction_sensor.py mcp-context-server/server.py mcp-brain-bridge/relay_v2.py` exited 0.
- **Prompt check:** `python3 scripts/prompt-build/assemble_system_prompt.py --check` exited 0. Full prompt, manual prompt, and 8 stage artifacts are current.
- **Plugin check:** `python3 scripts/build_antigravity_plugin.py --check` exited 0. In sync, 248 generated files, 8 harnesses.
- **Docs sync:** `python3 scripts/check_docs_sync.py` exited 0. `docs-sync: OK`.
- **Staged index before QA:** `git diff --cached --name-only` printed no files.
- **Test command (XML bash suite):** `rtk test uv run --with pytest --with httpx --with fastmcp pytest -q tests/test_friction_sensor.py tests/test_mcp_servers.py tests/test_brain_relay_v2.py tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_brain_harness_agents.py tests/test_skill_registry.py tests/test_zed_acp.py`
- **Expected result (XML bash suite):** all listed suites collect and pass
- **Actual result (XML bash suite):** RTK exit 2. Raw diagnostic rerun exited 2: collection failed for `tests/test_brain_relay_v2.py` and `tests/test_stage_prompts.py` with `ModuleNotFoundError: No module named 'mcp.server.fastmcp'` because unpinned `fastmcp` resolved mcp 2.x.
- **Exit code (XML bash suite):** 2
- **Test command (context-project gate):** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_friction_sensor.py tests/test_mcp_servers.py tests/test_prompt_sync.py tests/test_skill_registry.py tests/test_zed_acp.py tests/test_brain_harness_agents.py`
- **Expected result (context-project gate):** friction, MCP, prompt-sync, skill-registry, LLM.txt, and harness agent suites pass
- **Actual result (context-project gate):** `263 passed, 22 warnings in 42.17s`. Exit code 0.
- **Exit code (context-project gate):** 0
- **Test command (bridge-venv gate):** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_relay_v2.py tests/test_stage_prompts.py`
- **Expected result (bridge-venv gate):** relay and stage suites pass, including `acp`-backed live viewer coverage
- **Actual result (bridge-venv gate):** `47 passed, 1 warning in 12.51s`. Exit code 0.
- **Exit code (bridge-venv gate):** 0
- **Task lint:** `lint_task_file` passed on `tasks/in-progress/512-passive-friction-sensor-and-hq-exporter.md`.
- **Prompt lint:** `lint_system_prompt_sync` reported `system-prompt.md is in sync` plus two pre-existing advisory warnings on untouched Brain-owned fragments.
- **Stack-skill skip:** root: `/home/mohammad/cognitive-lead-hq`; markers scanned: `mcp-context-server/pyproject.toml`, `mcp-brain-bridge/pyproject.toml`, `prompts/fragments/`, `agents/`, `skill-templates/`, `tests/`; matched stack skills: none; reason: pure-stdlib Python MCP module, passive hooks, prompt/executor updates, and offline pytest suites with no web/mobile/backend framework code.
- **QA Round 1 F1 git status:** `git status --short build/stage-prompts` printed no lines. Exit code 0.
- **QA Round 1 F1 git ls-files:** `git ls-files build/stage-prompts` printed no lines. Exit code 0. `git check-ignore -v build/stage-prompts` reported `.gitignore:43:build/`. The 8 on-disk files under `build/stage-prompts/` are gitignored and untracked, so none are staged.
- **QA Round 1 compile:** `python3 -m py_compile mcp-context-server/friction_sensor.py mcp-context-server/server.py mcp-brain-bridge/relay_v2.py` exited 0.
- **QA Round 1 prompt check:** `python3 scripts/prompt-build/assemble_system_prompt.py --check` exited 0. Full prompt, manual prompt, and 8 stage artifacts are current.
- **QA Round 1 plugin check:** `python3 scripts/build_antigravity_plugin.py --check` exited 0. In sync, 248 generated files, 8 harnesses.
- **QA Round 1 docs sync:** `python3 scripts/check_docs_sync.py` exited 0. `docs-sync: OK`.
- **QA Round 1 test command (context-project gate):** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_friction_sensor.py tests/test_mcp_servers.py tests/test_prompt_sync.py tests/test_skill_registry.py tests/test_zed_acp.py tests/test_brain_harness_agents.py`
- **QA Round 1 expected result (context-project gate):** friction, MCP, prompt-sync, skill-registry, LLM.txt, and harness agent suites pass, including the new wrapper and slug oracles
- **QA Round 1 actual result (context-project gate):** `264 passed, 22 warnings in 49.44s`. Exit code 0.
- **QA Round 1 exit code (context-project gate):** 0
- **QA Round 1 test command (bridge-venv gate):** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_relay_v2.py tests/test_stage_prompts.py`
- **QA Round 1 expected result (bridge-venv gate):** relay and stage suites pass
- **QA Round 1 actual result (bridge-venv gate):** `47 passed, 1 warning in 14.19s`. Exit code 0.
- **QA Round 1 exit code (bridge-venv gate):** 0
- **QA Round 1 stack-skill skip:** root: `/home/mohammad/cognitive-lead-hq`; markers scanned: `mcp-context-server/pyproject.toml`, `mcp-brain-bridge/pyproject.toml`, `prompts/fragments/`, `agents/`, `skill-templates/`, `tests/`; matched stack skills: none; reason: hotfix touches a stdlib slug regex and offline pytest oracles only.
- **QA Round 1 task lint:** `lint_task_file` passed on `tasks/qa/512-passive-friction-sensor-and-hq-exporter.md`.
- **QA Round 1 prompt lint:** `lint_system_prompt_sync` reported `system-prompt.md is in sync` plus two pre-existing advisory warnings on untouched Brain-owned fragments.

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** A sensor write or relay hook could interrupt QA transition, task closure, or a relay turn if fail-soft wrapping is incomplete. Export could leak secrets or call live GitHub if redaction, `--body-file`, or the injected `GhRunner` is bypassed. Rebuilding prompts before the version bump would violate the system-version rule.
- **Rollback plan:** Revert the uncommitted worktree changes for the new module, hooks, protocol, executor, archive template, `LLM.txt`, changelog, version fragment, rebuilt prompts, and harness copies. Delete `tasks/.sessions/friction-sensors.jsonl` and `tasks/.sessions/hq-sensor-exports.jsonl` if they were written during local tests. No live GitHub issue should exist because tests use an offline runner.

## Execution Log & Reasoning

Assumption A1: `schedule_tasks` takes `assignments`, not `schedule`, so the planner call uses `512:4h:2026-12-28`.
Validation: `AGENTS.md`, `DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`, and `docs/conventions.md` were read. `.opencode/cognitive-mode.json` is `manual`. Cognitive mode stays manual. The corrected XML requires the `9.105.0` to `9.106.0` bump before prompt rebuild, so the earlier version-rule halt no longer applies. No rule violation found. Skills loaded: `kanban-lifecycle`, `testing-verification`, `github`, `governance`, `versioning-and-release`, `code-search`, `project-memory`, `sop-maintenance`. Memory search found no friction-sensor shard. Portability and agent-facing MCP output memories apply.
Assumption A2: XML uv pins omit `pathspec` and `mcp[cli]<2`, and the combined MCP+relay command cannot import `acp`. Evidence records the XML command result, then the project MCP interpreter and the brain-bridge venv as the passing gates.
Phase 1-2: RED failed with `ModuleNotFoundError: No module named 'friction_sensor'`. GREEN implemented stdlib `friction_sensor.py`, registered three agent-facing tools, and wired fail-soft hooks. First QA submission does not record `rework_bounce`; a resubmission does. Commit scan ignores diff-only verdicts. Relay hook never raises.
Phase 3: bumped `<system_version>` to `9.106.0`, recorded the bump in `CHANGELOG.md` before rebuild, aligned fragment 21 to workspace `--body-file` and the passive log, added the executor retrospective trigger without forbidden tokens, added archive Step 6b, updated `LLM.txt` to `9.106.0` with the U8 `friction_sensor.py` drift check, then regenerated both system prompts, 8 stage artifacts, and all 8 harnesses.
Phase 4: updated live version pins, added the sensor contract test, synced living folder docs, and recorded the XML uv collection failure plus the passing context-project and bridge-venv gates. U3 copies `mcp-context-server/*.py` wholesale, so `friction_sensor.py` is included without a U3 file-list edit. `.opencode/cognitive-mode.json` remains `manual`. The Manager-Facing Concision Contract stayed byte-identical.
QA Round 1 Hotfix (F1-F3): validation re-read `AGENTS.md` and the referenced specs. `.opencode/cognitive-mode.json` remains `manual`. Skills loaded for this hotfix: `testing-verification`, `kanban-lifecycle`, `cognitive-executor`, `project-memory`, `sop-maintenance`. No rule violation. The task stays in `tasks/qa/`; `qa_transition` and `claim_next` were not called.
F1: `git status --short build/stage-prompts` and `git ls-files build/stage-prompts` both printed no paths. `git check-ignore -v build/stage-prompts` proved `.gitignore:43:build/` ignores the directory. The 8 stage prompt files exist on disk and remain gitignored and untracked, so Step 5 stages only the hotfix source and test files plus the task file. No documentation edit was required.
F2: `_REPO_SLUG_RE` now requires an alphanumeric first character on both owner and repo, rejecting flag-like and dot-prefixed slugs while still accepting `owner/env-target`.
F3: the export gate test now asserts `--help/repo` and `.hidden/repo` return `INVALID_PAYLOAD` / `HQ_REPO_REQUIRED` without calling the offline runner, and that empty `hq_repo` resolves `CL_HQ_REPO=owner/env-target` to `DRY_RUN_READY`. A new wrapper test loads `server.py` and invokes the three MCP tools end to end. Record redacts `supersecret999`, the digest includes the wrapper finding, and empty `hq_repo` returns `[INVALID_PAYLOAD] (HQ_REPO_REQUIRED)` without live `gh`.
Assumption A3: the hotfix documentation phase allows no extra living-doc edits unless F1 requires a note, so README and DECISIONS stay unchanged. The slug tighten is recorded here only.
Fresh gates: compile, prompt check, plugin check, and docs sync exited 0. Context-project suite `264 passed`. Bridge-venv suite `47 passed`.
Closure audit: standalone Manager literal `Approved for closure` arrived outside the closure XML. External Brain QA Round 2 verdict: `VERDICT: QA_PASSED`. External Brain Code Reviewer verdict: `PO_REVIEW_PENDING` (2 non-blocking nits). Manager closure approval literal: `"Approved for closure"` recorded at `2026-12-27T11:14:23Z`.
Closure test-gate check: `AGENTS.md` and `docs/conventions.md` name no full-suite closure test command, so none was invented or run. `docs/conventions.md` still requires PO closure approval. Latest recorded green gates remain the QA Round 1 hotfix evidence, which matches the closure XML counts: `264` context-project tests, `47` bridge-venv tests, `py_compile`, `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, and `check_docs_sync.py` `docs-sync: OK`. `git diff --name-only` printed no unstaged tracked files, so source files were unchanged after that staging. `git diff --cached --name-only` listed only this task's staged files. `.opencode/cognitive-mode.json` remains `manual`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `8c17e3ec665f1585921db2a50451b602dc2ae937`
<!-- END_GIT_DIFF -->

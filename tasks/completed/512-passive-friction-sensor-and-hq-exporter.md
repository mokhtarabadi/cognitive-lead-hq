# Task 512: Passive friction sensor, retrospective digest, and Manager-gated HQ exporter (v9.106.0)

**File:** `tasks/qa/512-passive-friction-sensor-and-hq-exporter.md`
**Source:** manager
**Type:** feature
**Status:** in-progress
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

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index d753151..6cdc6be 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Task 512 — Passive friction sensor, retrospective digest, and Manager-gated HQ exporter (`v9.106.0`) (2026-12-27):** added stdlib-only `mcp-context-server/friction_sensor.py`, three `CustomContext` tools (`record_friction_event`, `build_retrospective_digest`, `export_hq_sensor_issue`), fail-soft hooks in `qa_transition`, `commit_and_clean_task`, and `relay_v2.py`, plus workspace `--body-file` export under `tasks/.sessions/`. Bumped `<system_version>` from `9.105.0` to `9.106.0` before prompt rebuild.
+
 - **Task 509 — Safe tmux pointer delivery, auto-loop pause, and Telegram gate pings (2026-12-27):** Brain ACP Chat `?v=19` writes Hands XML to the `0600` inbox first, then pastes only a verified one-line pointer when `driver="tmux"`. Unsafe panes fall back to inbox. Auto mode caps hotfix rounds at 3, three identical `diff_hash` values trip a spin pause, and Pause/Resume is the operator kill switch. Opt-in Bot API Telegram pings stay HTML-escaped, cooldown-throttled, and free of prompts or diffs.

 - **Task 508 — Clean-room brain_turn v2 relay client (2026-12-27):** added cognitive mode `relay` and `mcp-brain-bridge/relay_v2.py`, a loopback-only client for brain-viewer API v2. Relay turns authenticate with a `0600` Bearer token, wait on `/api/events?session_id=...` with turn-poll fallback, and return executable Hands XML only after provenance-gated `/relay/export`. Discovery and hotfix XML may export from a Hands turn. Implementation and closure XML export only directly after the Manager approval turn; a later Hands prompt stays `RELAY_APPROVAL_REQUIRED`. The live viewer gate and `.opencode/cognitive-mode.json` `manual` default were left unchanged.
@@ -20,6 +22,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Changed

+- **Task 512 — Self-improvement protocol, executor retrospective trigger, archive opt-in digest, and LLM.txt `9.106.0` (2026-12-27):** fragment 21 now cites `tasks/.sessions/friction-sensors.jsonl`, `build_retrospective_digest`, rolling export caps, and workspace `--body-file`. The executor presents the read-only digest on `reflect`, `self-improve`, or `run retrospective` and never exports without Manager approval. `LLM.txt` cites `9.106.0` and the U8 drift check includes `friction_sensor.py`. Regenerated both system prompts, 8 stage artifacts, and all 8 harness bundles.
+
 - **Task 511 — Tri-mode relay execution loop, agents/skills, and LLM.txt sync (2026-12-27):** `relay_v2.py` now classifies paused or capped export `409` responses as `RELAY_PAUSED` and posts `/relay/ack` with a staged `diff_hash` when a follow-up prompt echoes `Handoff-ID:`. Spin or pause acks halt before `/prompt`. Executor, discovery, portable skills, `AGENTS.md`, architecture, and bridge docs describe `manual`, `automatic`, and `relay`. `LLM.txt` cites `9.105.0` and records relay token minting plus cutover checks. HQ `.opencode/cognitive-mode.json` stays `manual`. Harness bundles were regenerated.

 - **Task 510 — Prompt and executor upgrades (`v9.105.0`) (2026-12-27):** grounded Phase 1.5 brainstorming now emits the winning Step 3 Markdown Blueprint in the same turn, Step 0.7 and `prompt-refactor` normalize voice-to-text disfluencies, backtracking, and canonical technical tokens, every executor copy enforces always-English replies plus standalone approval-literal bypass, and bounded semantic emoji plus an OpenUI Visual Composition Playbook replace the blanket prose ban while approval and machine-channel guards stay strict. Regenerated both system prompts, 8 stage artifacts, and all 8 harness bundles.
diff --git a/LLM.txt b/LLM.txt
index 2b46c69..73c9c36 100644
--- a/LLM.txt
+++ b/LLM.txt
@@ -949,7 +949,7 @@ rm -rf /tmp/cognitive-lead-hq

 ## 9. Customize the Manager Profile

-Copies of `system-prompt.md` and `system-prompt.manual.md` have been saved to `~/.config/opencode/` for your convenience. Manual Mode (`.opencode/cognitive-mode.json` `manual`, the default) uses the manual artifact; `automatic` or `relay` (`COGNITIVE_MODE=automatic|relay`) re-enables the Brain Bridge. The current `AGENTS.md` / `<system_version>` `9.105.0` design keeps the operational framework (personas, workflows, constraints, Clarification Halt, Goal-Oriented Tasks, Parallel Agent Execution) in the system prompt while project-specific Manager configuration lives in your project's `AGENTS.md` file.
+Copies of `system-prompt.md` and `system-prompt.manual.md` have been saved to `~/.config/opencode/` for your convenience. Manual Mode (`.opencode/cognitive-mode.json` `manual`, the default) uses the manual artifact; `automatic` or `relay` (`COGNITIVE_MODE=automatic|relay`) re-enables the Brain Bridge. The current `AGENTS.md` / `<system_version>` `9.106.0` design keeps the operational framework (personas, workflows, constraints, Clarification Halt, Goal-Oriented Tasks, Parallel Agent Execution) in the system prompt while project-specific Manager configuration lives in your project's `AGENTS.md` file.

 **Instruction for AI:** If you are setting this up for a new user, advise them to add a `## Manager Notes` section to their project's `AGENTS.md` with their identity, background, technical skills, and leadership goals. The system prompt handles HOW the AI works; the project's AGENTS.md handles WHO it works for.

@@ -1296,6 +1296,7 @@ diff -q "$REPO_ROOT/system-prompt.manual.md" ~/.config/opencode/system-prompt.ma
 diff -q "$REPO_ROOT/agents/cognitive-executor.md" ~/.config/opencode/agents/cognitive-executor.md
 diff -q "$REPO_ROOT/agents/cognitive-discovery.md" ~/.config/opencode/agents/cognitive-discovery.md
 diff -q "$REPO_ROOT/mcp-brain-bridge/relay_v2.py" ~/.config/opencode/mcp-brain-bridge/relay_v2.py
+diff -q "$REPO_ROOT/mcp-context-server/friction_sensor.py" ~/.config/opencode/mcp-context-server/friction_sensor.py
 diff -rq "$REPO_ROOT/build/stage-prompts" ~/.config/opencode/build/stage-prompts
 test "$(ls -1d ~/.config/opencode/skills/*/ | wc -l)" -eq 27
 test "$(ls ~/.config/opencode/agents/*.md | wc -l)" -eq 2
diff --git a/agents/DECISIONS.md b/agents/DECISIONS.md
index 717b65e..5971d9a 100644
--- a/agents/DECISIONS.md
+++ b/agents/DECISIONS.md
@@ -1,3 +1,14 @@
+## Retrospective Digest Trigger Without Autonomous Export
+
+Date: 2026-12-27
+Status: accepted
+Context: Self-improvement previously depended on manual evidence scanning, and an executor that exported HQ issues without a Manager gate could file unapproved findings.
+Decision: On `reflect`, `self-improve`, or `run retrospective`, the executor calls `build_retrospective_digest` with `project_root`, presents the read-only digest, and never calls `export_hq_sensor_issue` with `dry_run=False` until the Manager approves that finding row and confirms the duplicate check. The target repository slug is passed at runtime and is never hardcoded in `agents/cognitive-executor.md`.
+Consequences: Every generated executor copy routes retrospective requests through the digest tool and keeps export behind an explicit Manager gate.
+Rollback: Remove the retrospective trigger bullet from `agents/cognitive-executor.md` and regenerate harness copies.
+
+<!-- provenance: tasks/in-progress/512-passive-friction-sensor-and-hq-exporter.md -->
+
 ## Always-English Hard Gate and Bounded Semantic Status Icons

 Date: 2026-12-27
diff --git a/agents/README.md b/agents/README.md
index 23219b4..64dcdff 100644
--- a/agents/README.md
+++ b/agents/README.md
@@ -21,6 +21,7 @@ Defines the two OpenCode agent personas for the Cognitive Lead HQ: primary execu
 - Manager-facing output contract: plain, technical English Markdown (flat bullets/tables for 3+ parallel items); OpenChamber and OpenUI are retired.
 - Always-English hard gate: the executor thinks, logs, and replies only in simple technical English, never mirrors non-English input, and loads `prompt-refactor` first for non-English, mixed-language, voice-dictated, or raw informal direct messages. Standalone English approval literals bypass that gate unmodified. This contract ships in every generated harness executor copy.
 - Tri-mode relay protocol: in `relay` mode the executor reads provenance-locked inbox pointers under `tasks/.relay/inbox/`, prepends `Handoff-ID:` on follow-up `brain_turn` calls, and stops on `RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, or `HUMAN_GATE_REQUIRED`. Agent prose names Brain ACP Chat and never couples to the viewer package name.
+- Retrospective trigger: on `reflect`, `self-improve`, or `run retrospective`, the executor calls `build_retrospective_digest`, presents the read-only digest, and never exports an HQ issue with `dry_run=False` until the Manager approves that finding row and confirms the duplicate check. The target repository slug is passed at runtime and never hardcoded in the executor.
 - Bounded semantic status icons: Manager-facing Markdown may use at most one restrained status icon per heading or status badge. Machine channels, verdicts, XML, commits, and code stay plain text. Approval gates still reject emoji-only replies.
 - No runtime code here; changes are prompt-contract changes with system-wide effect.
 - Omitted-output recovery is mandatory: important Smart Compact, Code Mode, and Brain pointer losses use distinct bounded routes before the executor acts.
diff --git a/agents/cognitive-executor.md b/agents/cognitive-executor.md
index 828ab9d..c85e253 100644
--- a/agents/cognitive-executor.md
+++ b/agents/cognitive-executor.md
@@ -63,6 +63,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **Nothing actionable**: say so in one line instead of inventing work.
 - **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
+- **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

 ## Core Protocol (Non-Negotiable)

diff --git a/harnesses/cognitive-lead-agy/agents/cognitive-brain.md b/harnesses/cognitive-lead-agy/agents/cognitive-brain.md
index 0cd3f6b..471785d 100644
--- a/harnesses/cognitive-lead-agy/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-agy/agents/cognitive-brain.md
@@ -11,7 +11,7 @@ commandExecutionPolicy: "off"
 excludeDefaultComponents: true
 ---

-<system_version>9.105.0</system_version>
+<system_version>9.106.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -747,6 +747,7 @@ Upon activation, the Orchestrator scans the current session window:
 1. **Recent Completed Tasks:** The last 5–7 closed tasks in `tasks/completed/*.md` (or the scope of the active goal).
 2. **Changelog History:** Recent entries in `CHANGELOG.md` to identify fix/revert cycles.
 3. **Execution Friction:** Past task execution logs, adversarial QA rejections, or repeated Manager clarification halts.
+4. **Passive Friction Log:** Read-only signals in `tasks/.sessions/friction-sensors.jsonl`, plus the opt-in `custom_context` `build_retrospective_digest` tool. This scan still runs ONLY when the Manager issues `reflect`, `self-improve`, or `run retrospective`.

 Every observation MUST be grounded in a verifiable file artifact (`tasks/completed/XXX.md:line` or `CHANGELOG.md:entry`). Speculative or unsubstantiated generalizations are strictly forbidden.

@@ -779,7 +780,7 @@ The one and only HQ repository slug is `mokhtarabadi/cognitive-lead-hq`. It live

 ### Export Gate (downstream Manager approval required)

-A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 export per 7 days per project, enforced against the local export log below.
+A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 exporting retrospective batch per rolling 7-day UTC window per project, enforced against `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Issue Template (required fields, no bare reports)

@@ -790,8 +791,9 @@ Title: `[sensor:{downstream-project}] {fingerprint} {short finding}`. Body MUST
 1. Build a fingerprint from `file:line` + finding hash.
 2. Search open HQ issues first: `gh issue list --repo mokhtarabadi/cognitive-lead-hq --state open --search "{fingerprint}" --json number,title` (downstream Hands loads the `github` skill for `gh` calls). Note: `--search` is token-based with index delay, so a no-match is provisional — the downstream Manager confirms no duplicate exists before create.
 3. Open match found → skip creation, link the existing issue in the local report.
-4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file /tmp/hq-sensor-issue.md` (`--body-file` only, never inline `--body`, per `docs/conventions.md`).
+4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file tasks/.sessions/.tmp-hq-sensor-<fingerprint>.md` (`--body-file` only, never inline `--body`; workspace-local temp file inside the current workspace per `docs/conventions.md`, removed after command completion).
 5. Log every create AND skip locally with timestamp (append-only export log).
+6. `export_hq_sensor_issue` automates dry-run preview, open-issue dedup, rate caps, Manager approval plus duplicate confirmation gates, workspace `--body-file` cleanup, and append-only logging to `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Auth Boundary (read-only HQ access)

diff --git a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
index d574b7c..7010880 100644
--- a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
@@ -44,6 +44,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **Nothing actionable**: say so in one line instead of inventing work.
 - **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
+- **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

 ## Core Protocol (Non-Negotiable)

diff --git a/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/templates/04-archive.md b/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/templates/04-archive.md
index 55db644..faf4427 100644
--- a/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/templates/04-archive.md
+++ b/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/templates/04-archive.md
@@ -84,6 +84,8 @@ _Note: For untracked task files, use the supported native file-management operat
    e. Output a `## Stale Memory Report` listing all flagged memories with their namespace, key, and reason for flagging.
    f. Wait for Manager approval before calling `delete_memory` on any flagged entry. NEVER auto-delete memories without explicit Manager confirmation.

+6b. **Optional Retrospective Digest (Opt-In):** At milestone completion the agent may offer to run `build_retrospective_digest` if the Manager asks for a retrospective. Present the read-only digest. Never modify files, and never call `export_hq_sensor_issue` with `dry_run=False`, without explicit Manager approval of that finding row and confirmation of the duplicate check.
+
 7. **Stage the new summary and moved files**:

 Call `custom_context_stage_and_inject_diff` with the active task file and an explicit `modified_files` list containing the generated milestone summary and every moved task-file path. Do not run `git add` directly.
diff --git a/harnesses/cognitive-lead-claude/prompts/brain.md b/harnesses/cognitive-lead-claude/prompts/brain.md
index bf47a51..7c6d85d 100644
--- a/harnesses/cognitive-lead-claude/prompts/brain.md
+++ b/harnesses/cognitive-lead-claude/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>9.105.0</system_version>
+<system_version>9.106.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -734,6 +734,7 @@ Upon activation, the Orchestrator scans the current session window:
 1. **Recent Completed Tasks:** The last 5–7 closed tasks in `tasks/completed/*.md` (or the scope of the active goal).
 2. **Changelog History:** Recent entries in `CHANGELOG.md` to identify fix/revert cycles.
 3. **Execution Friction:** Past task execution logs, adversarial QA rejections, or repeated Manager clarification halts.
+4. **Passive Friction Log:** Read-only signals in `tasks/.sessions/friction-sensors.jsonl`, plus the opt-in `custom_context` `build_retrospective_digest` tool. This scan still runs ONLY when the Manager issues `reflect`, `self-improve`, or `run retrospective`.

 Every observation MUST be grounded in a verifiable file artifact (`tasks/completed/XXX.md:line` or `CHANGELOG.md:entry`). Speculative or unsubstantiated generalizations are strictly forbidden.

@@ -766,7 +767,7 @@ The one and only HQ repository slug is `mokhtarabadi/cognitive-lead-hq`. It live

 ### Export Gate (downstream Manager approval required)

-A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 export per 7 days per project, enforced against the local export log below.
+A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 exporting retrospective batch per rolling 7-day UTC window per project, enforced against `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Issue Template (required fields, no bare reports)

@@ -777,8 +778,9 @@ Title: `[sensor:{downstream-project}] {fingerprint} {short finding}`. Body MUST
 1. Build a fingerprint from `file:line` + finding hash.
 2. Search open HQ issues first: `gh issue list --repo mokhtarabadi/cognitive-lead-hq --state open --search "{fingerprint}" --json number,title` (downstream Hands loads the `github` skill for `gh` calls). Note: `--search` is token-based with index delay, so a no-match is provisional — the downstream Manager confirms no duplicate exists before create.
 3. Open match found → skip creation, link the existing issue in the local report.
-4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file /tmp/hq-sensor-issue.md` (`--body-file` only, never inline `--body`, per `docs/conventions.md`).
+4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file tasks/.sessions/.tmp-hq-sensor-<fingerprint>.md` (`--body-file` only, never inline `--body`; workspace-local temp file inside the current workspace per `docs/conventions.md`, removed after command completion).
 5. Log every create AND skip locally with timestamp (append-only export log).
+6. `export_hq_sensor_issue` automates dry-run preview, open-issue dedup, rate caps, Manager approval plus duplicate confirmation gates, workspace `--body-file` cleanup, and append-only logging to `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Auth Boundary (read-only HQ access)

diff --git a/harnesses/cognitive-lead-claude/prompts/system-prompt.manual.md b/harnesses/cognitive-lead-claude/prompts/system-prompt.manual.md
index 14e735a..c6fd0b9 100644
--- a/harnesses/cognitive-lead-claude/prompts/system-prompt.manual.md
+++ b/harnesses/cognitive-lead-claude/prompts/system-prompt.manual.md
@@ -1,4 +1,4 @@
-<system_version>9.105.0</system_version>
+<system_version>9.106.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -734,6 +734,7 @@ Upon activation, the Orchestrator scans the current session window:
 1. **Recent Completed Tasks:** The last 5–7 closed tasks in `tasks/completed/*.md` (or the scope of the active goal).
 2. **Changelog History:** Recent entries in `CHANGELOG.md` to identify fix/revert cycles.
 3. **Execution Friction:** Past task execution logs, adversarial QA rejections, or repeated Manager clarification halts.
+4. **Passive Friction Log:** Read-only signals in `tasks/.sessions/friction-sensors.jsonl`, plus the opt-in `custom_context` `build_retrospective_digest` tool. This scan still runs ONLY when the Manager issues `reflect`, `self-improve`, or `run retrospective`.

 Every observation MUST be grounded in a verifiable file artifact (`tasks/completed/XXX.md:line` or `CHANGELOG.md:entry`). Speculative or unsubstantiated generalizations are strictly forbidden.

@@ -766,7 +767,7 @@ The one and only HQ repository slug is `mokhtarabadi/cognitive-lead-hq`. It live

 ### Export Gate (downstream Manager approval required)

-A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 export per 7 days per project, enforced against the local export log below.
+A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 exporting retrospective batch per rolling 7-day UTC window per project, enforced against `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Issue Template (required fields, no bare reports)

@@ -777,8 +778,9 @@ Title: `[sensor:{downstream-project}] {fingerprint} {short finding}`. Body MUST
 1. Build a fingerprint from `file:line` + finding hash.
 2. Search open HQ issues first: `gh issue list --repo mokhtarabadi/cognitive-lead-hq --state open --search "{fingerprint}" --json number,title` (downstream Hands loads the `github` skill for `gh` calls). Note: `--search` is token-based with index delay, so a no-match is provisional — the downstream Manager confirms no duplicate exists before create.
 3. Open match found → skip creation, link the existing issue in the local report.
-4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file /tmp/hq-sensor-issue.md` (`--body-file` only, never inline `--body`, per `docs/conventions.md`).
+4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file tasks/.sessions/.tmp-hq-sensor-<fingerprint>.md` (`--body-file` only, never inline `--body`; workspace-local temp file inside the current workspace per `docs/conventions.md`, removed after command completion).
 5. Log every create AND skip locally with timestamp (append-only export log).
+6. `export_hq_sensor_issue` automates dry-run preview, open-issue dedup, rate caps, Manager approval plus duplicate confirmation gates, workspace `--body-file` cleanup, and append-only logging to `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Auth Boundary (read-only HQ access)

diff --git a/harnesses/cognitive-lead-codex/prompts/brain.md b/harnesses/cognitive-lead-codex/prompts/brain.md
index bf47a51..7c6d85d 100644
--- a/harnesses/cognitive-lead-codex/prompts/brain.md
+++ b/harnesses/cognitive-lead-codex/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>9.105.0</system_version>
+<system_version>9.106.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -734,6 +734,7 @@ Upon activation, the Orchestrator scans the current session window:
 1. **Recent Completed Tasks:** The last 5–7 closed tasks in `tasks/completed/*.md` (or the scope of the active goal).
 2. **Changelog History:** Recent entries in `CHANGELOG.md` to identify fix/revert cycles.
 3. **Execution Friction:** Past task execution logs, adversarial QA rejections, or repeated Manager clarification halts.
+4. **Passive Friction Log:** Read-only signals in `tasks/.sessions/friction-sensors.jsonl`, plus the opt-in `custom_context` `build_retrospective_digest` tool. This scan still runs ONLY when the Manager issues `reflect`, `self-improve`, or `run retrospective`.

 Every observation MUST be grounded in a verifiable file artifact (`tasks/completed/XXX.md:line` or `CHANGELOG.md:entry`). Speculative or unsubstantiated generalizations are strictly forbidden.

@@ -766,7 +767,7 @@ The one and only HQ repository slug is `mokhtarabadi/cognitive-lead-hq`. It live

 ### Export Gate (downstream Manager approval required)

-A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 export per 7 days per project, enforced against the local export log below.
+A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 exporting retrospective batch per rolling 7-day UTC window per project, enforced against `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Issue Template (required fields, no bare reports)

@@ -777,8 +778,9 @@ Title: `[sensor:{downstream-project}] {fingerprint} {short finding}`. Body MUST
 1. Build a fingerprint from `file:line` + finding hash.
 2. Search open HQ issues first: `gh issue list --repo mokhtarabadi/cognitive-lead-hq --state open --search "{fingerprint}" --json number,title` (downstream Hands loads the `github` skill for `gh` calls). Note: `--search` is token-based with index delay, so a no-match is provisional — the downstream Manager confirms no duplicate exists before create.
 3. Open match found → skip creation, link the existing issue in the local report.
-4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file /tmp/hq-sensor-issue.md` (`--body-file` only, never inline `--body`, per `docs/conventions.md`).
+4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file tasks/.sessions/.tmp-hq-sensor-<fingerprint>.md` (`--body-file` only, never inline `--body`; workspace-local temp file inside the current workspace per `docs/conventions.md`, removed after command completion).
 5. Log every create AND skip locally with timestamp (append-only export log).
+6. `export_hq_sensor_issue` automates dry-run preview, open-issue dedup, rate caps, Manager approval plus duplicate confirmation gates, workspace `--body-file` cleanup, and append-only logging to `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Auth Boundary (read-only HQ access)

diff --git a/harnesses/cognitive-lead-codex/prompts/system-prompt.manual.md b/harnesses/cognitive-lead-codex/prompts/system-prompt.manual.md
index 14e735a..c6fd0b9 100644
--- a/harnesses/cognitive-lead-codex/prompts/system-prompt.manual.md
+++ b/harnesses/cognitive-lead-codex/prompts/system-prompt.manual.md
@@ -1,4 +1,4 @@
-<system_version>9.105.0</system_version>
+<system_version>9.106.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -734,6 +734,7 @@ Upon activation, the Orchestrator scans the current session window:
 1. **Recent Completed Tasks:** The last 5–7 closed tasks in `tasks/completed/*.md` (or the scope of the active goal).
 2. **Changelog History:** Recent entries in `CHANGELOG.md` to identify fix/revert cycles.
 3. **Execution Friction:** Past task execution logs, adversarial QA rejections, or repeated Manager clarification halts.
+4. **Passive Friction Log:** Read-only signals in `tasks/.sessions/friction-sensors.jsonl`, plus the opt-in `custom_context` `build_retrospective_digest` tool. This scan still runs ONLY when the Manager issues `reflect`, `self-improve`, or `run retrospective`.

 Every observation MUST be grounded in a verifiable file artifact (`tasks/completed/XXX.md:line` or `CHANGELOG.md:entry`). Speculative or unsubstantiated generalizations are strictly forbidden.

@@ -766,7 +767,7 @@ The one and only HQ repository slug is `mokhtarabadi/cognitive-lead-hq`. It live

 ### Export Gate (downstream Manager approval required)

-A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 export per 7 days per project, enforced against the local export log below.
+A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 exporting retrospective batch per rolling 7-day UTC window per project, enforced against `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Issue Template (required fields, no bare reports)

@@ -777,8 +778,9 @@ Title: `[sensor:{downstream-project}] {fingerprint} {short finding}`. Body MUST
 1. Build a fingerprint from `file:line` + finding hash.
 2. Search open HQ issues first: `gh issue list --repo mokhtarabadi/cognitive-lead-hq --state open --search "{fingerprint}" --json number,title` (downstream Hands loads the `github` skill for `gh` calls). Note: `--search` is token-based with index delay, so a no-match is provisional — the downstream Manager confirms no duplicate exists before create.
 3. Open match found → skip creation, link the existing issue in the local report.
-4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file /tmp/hq-sensor-issue.md` (`--body-file` only, never inline `--body`, per `docs/conventions.md`).
+4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file tasks/.sessions/.tmp-hq-sensor-<fingerprint>.md` (`--body-file` only, never inline `--body`; workspace-local temp file inside the current workspace per `docs/conventions.md`, removed after command completion).
 5. Log every create AND skip locally with timestamp (append-only export log).
+6. `export_hq_sensor_issue` automates dry-run preview, open-issue dedup, rate caps, Manager approval plus duplicate confirmation gates, workspace `--body-file` cleanup, and append-only logging to `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Auth Boundary (read-only HQ access)

diff --git a/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md b/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md
index 27be358..2f1a027 100644
--- a/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md
@@ -5,7 +5,7 @@ model: inherit
 readonly: true
 ---

-<system_version>9.105.0</system_version>
+<system_version>9.106.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -741,6 +741,7 @@ Upon activation, the Orchestrator scans the current session window:
 1. **Recent Completed Tasks:** The last 5–7 closed tasks in `tasks/completed/*.md` (or the scope of the active goal).
 2. **Changelog History:** Recent entries in `CHANGELOG.md` to identify fix/revert cycles.
 3. **Execution Friction:** Past task execution logs, adversarial QA rejections, or repeated Manager clarification halts.
+4. **Passive Friction Log:** Read-only signals in `tasks/.sessions/friction-sensors.jsonl`, plus the opt-in `custom_context` `build_retrospective_digest` tool. This scan still runs ONLY when the Manager issues `reflect`, `self-improve`, or `run retrospective`.

 Every observation MUST be grounded in a verifiable file artifact (`tasks/completed/XXX.md:line` or `CHANGELOG.md:entry`). Speculative or unsubstantiated generalizations are strictly forbidden.

@@ -773,7 +774,7 @@ The one and only HQ repository slug is `mokhtarabadi/cognitive-lead-hq`. It live

 ### Export Gate (downstream Manager approval required)

-A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 export per 7 days per project, enforced against the local export log below.
+A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 exporting retrospective batch per rolling 7-day UTC window per project, enforced against `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Issue Template (required fields, no bare reports)

@@ -784,8 +785,9 @@ Title: `[sensor:{downstream-project}] {fingerprint} {short finding}`. Body MUST
 1. Build a fingerprint from `file:line` + finding hash.
 2. Search open HQ issues first: `gh issue list --repo mokhtarabadi/cognitive-lead-hq --state open --search "{fingerprint}" --json number,title` (downstream Hands loads the `github` skill for `gh` calls). Note: `--search` is token-based with index delay, so a no-match is provisional — the downstream Manager confirms no duplicate exists before create.
 3. Open match found → skip creation, link the existing issue in the local report.
-4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file /tmp/hq-sensor-issue.md` (`--body-file` only, never inline `--body`, per `docs/conventions.md`).
+4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file tasks/.sessions/.tmp-hq-sensor-<fingerprint>.md` (`--body-file` only, never inline `--body`; workspace-local temp file inside the current workspace per `docs/conventions.md`, removed after command completion).
 5. Log every create AND skip locally with timestamp (append-only export log).
+6. `export_hq_sensor_issue` automates dry-run preview, open-issue dedup, rate caps, Manager approval plus duplicate confirmation gates, workspace `--body-file` cleanup, and append-only logging to `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Auth Boundary (read-only HQ access)

diff --git a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
index 570d275..dba2416 100644
--- a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
@@ -28,6 +28,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **Nothing actionable**: say so in one line instead of inventing work.
 - **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
+- **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

 ## Core Protocol (Non-Negotiable)

diff --git a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
index 71e8ac7..c0f183b 100644
--- a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
@@ -28,6 +28,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **Nothing actionable**: say so in one line instead of inventing work.
 - **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
+- **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

 ## Core Protocol (Non-Negotiable)

diff --git a/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/templates/04-archive.md b/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/templates/04-archive.md
index 55db644..faf4427 100644
--- a/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/templates/04-archive.md
+++ b/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/templates/04-archive.md
@@ -84,6 +84,8 @@ _Note: For untracked task files, use the supported native file-management operat
    e. Output a `## Stale Memory Report` listing all flagged memories with their namespace, key, and reason for flagging.
    f. Wait for Manager approval before calling `delete_memory` on any flagged entry. NEVER auto-delete memories without explicit Manager confirmation.

+6b. **Optional Retrospective Digest (Opt-In):** At milestone completion the agent may offer to run `build_retrospective_digest` if the Manager asks for a retrospective. Present the read-only digest. Never modify files, and never call `export_hq_sensor_issue` with `dry_run=False`, without explicit Manager approval of that finding row and confirmation of the duplicate check.
+
 7. **Stage the new summary and moved files**:

 Call `custom_context_stage_and_inject_diff` with the active task file and an explicit `modified_files` list containing the generated milestone summary and every moved task-file path. Do not run `git add` directly.
diff --git a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
index e673c9b..092c97d 100644
--- a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
@@ -26,6 +26,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **Nothing actionable**: say so in one line instead of inventing work.
 - **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
+- **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

 ## Core Protocol (Non-Negotiable)

diff --git a/harnesses/cognitive-lead-gemini/prompts/brain.md b/harnesses/cognitive-lead-gemini/prompts/brain.md
index bf47a51..7c6d85d 100644
--- a/harnesses/cognitive-lead-gemini/prompts/brain.md
+++ b/harnesses/cognitive-lead-gemini/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>9.105.0</system_version>
+<system_version>9.106.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -734,6 +734,7 @@ Upon activation, the Orchestrator scans the current session window:
 1. **Recent Completed Tasks:** The last 5–7 closed tasks in `tasks/completed/*.md` (or the scope of the active goal).
 2. **Changelog History:** Recent entries in `CHANGELOG.md` to identify fix/revert cycles.
 3. **Execution Friction:** Past task execution logs, adversarial QA rejections, or repeated Manager clarification halts.
+4. **Passive Friction Log:** Read-only signals in `tasks/.sessions/friction-sensors.jsonl`, plus the opt-in `custom_context` `build_retrospective_digest` tool. This scan still runs ONLY when the Manager issues `reflect`, `self-improve`, or `run retrospective`.

 Every observation MUST be grounded in a verifiable file artifact (`tasks/completed/XXX.md:line` or `CHANGELOG.md:entry`). Speculative or unsubstantiated generalizations are strictly forbidden.

@@ -766,7 +767,7 @@ The one and only HQ repository slug is `mokhtarabadi/cognitive-lead-hq`. It live

 ### Export Gate (downstream Manager approval required)

-A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 export per 7 days per project, enforced against the local export log below.
+A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 exporting retrospective batch per rolling 7-day UTC window per project, enforced against `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Issue Template (required fields, no bare reports)

@@ -777,8 +778,9 @@ Title: `[sensor:{downstream-project}] {fingerprint} {short finding}`. Body MUST
 1. Build a fingerprint from `file:line` + finding hash.
 2. Search open HQ issues first: `gh issue list --repo mokhtarabadi/cognitive-lead-hq --state open --search "{fingerprint}" --json number,title` (downstream Hands loads the `github` skill for `gh` calls). Note: `--search` is token-based with index delay, so a no-match is provisional — the downstream Manager confirms no duplicate exists before create.
 3. Open match found → skip creation, link the existing issue in the local report.
-4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file /tmp/hq-sensor-issue.md` (`--body-file` only, never inline `--body`, per `docs/conventions.md`).
+4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file tasks/.sessions/.tmp-hq-sensor-<fingerprint>.md` (`--body-file` only, never inline `--body`; workspace-local temp file inside the current workspace per `docs/conventions.md`, removed after command completion).
 5. Log every create AND skip locally with timestamp (append-only export log).
+6. `export_hq_sensor_issue` automates dry-run preview, open-issue dedup, rate caps, Manager approval plus duplicate confirmation gates, workspace `--body-file` cleanup, and append-only logging to `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Auth Boundary (read-only HQ access)

diff --git a/harnesses/cognitive-lead-gemini/prompts/system-prompt.manual.md b/harnesses/cognitive-lead-gemini/prompts/system-prompt.manual.md
index 14e735a..c6fd0b9 100644
--- a/harnesses/cognitive-lead-gemini/prompts/system-prompt.manual.md
+++ b/harnesses/cognitive-lead-gemini/prompts/system-prompt.manual.md
@@ -1,4 +1,4 @@
-<system_version>9.105.0</system_version>
+<system_version>9.106.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -734,6 +734,7 @@ Upon activation, the Orchestrator scans the current session window:
 1. **Recent Completed Tasks:** The last 5–7 closed tasks in `tasks/completed/*.md` (or the scope of the active goal).
 2. **Changelog History:** Recent entries in `CHANGELOG.md` to identify fix/revert cycles.
 3. **Execution Friction:** Past task execution logs, adversarial QA rejections, or repeated Manager clarification halts.
+4. **Passive Friction Log:** Read-only signals in `tasks/.sessions/friction-sensors.jsonl`, plus the opt-in `custom_context` `build_retrospective_digest` tool. This scan still runs ONLY when the Manager issues `reflect`, `self-improve`, or `run retrospective`.

 Every observation MUST be grounded in a verifiable file artifact (`tasks/completed/XXX.md:line` or `CHANGELOG.md:entry`). Speculative or unsubstantiated generalizations are strictly forbidden.

@@ -766,7 +767,7 @@ The one and only HQ repository slug is `mokhtarabadi/cognitive-lead-hq`. It live

 ### Export Gate (downstream Manager approval required)

-A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 export per 7 days per project, enforced against the local export log below.
+A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 exporting retrospective batch per rolling 7-day UTC window per project, enforced against `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Issue Template (required fields, no bare reports)

@@ -777,8 +778,9 @@ Title: `[sensor:{downstream-project}] {fingerprint} {short finding}`. Body MUST
 1. Build a fingerprint from `file:line` + finding hash.
 2. Search open HQ issues first: `gh issue list --repo mokhtarabadi/cognitive-lead-hq --state open --search "{fingerprint}" --json number,title` (downstream Hands loads the `github` skill for `gh` calls). Note: `--search` is token-based with index delay, so a no-match is provisional — the downstream Manager confirms no duplicate exists before create.
 3. Open match found → skip creation, link the existing issue in the local report.
-4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file /tmp/hq-sensor-issue.md` (`--body-file` only, never inline `--body`, per `docs/conventions.md`).
+4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file tasks/.sessions/.tmp-hq-sensor-<fingerprint>.md` (`--body-file` only, never inline `--body`; workspace-local temp file inside the current workspace per `docs/conventions.md`, removed after command completion).
 5. Log every create AND skip locally with timestamp (append-only export log).
+6. `export_hq_sensor_issue` automates dry-run preview, open-issue dedup, rate caps, Manager approval plus duplicate confirmation gates, workspace `--body-file` cleanup, and append-only logging to `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Auth Boundary (read-only HQ access)

diff --git a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
index fe1591d..c3f3e2f 100644
--- a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
@@ -24,6 +24,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **Nothing actionable**: say so in one line instead of inventing work.
 - **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
+- **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

 ## Core Protocol (Non-Negotiable)

diff --git a/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/templates/04-archive.md b/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/templates/04-archive.md
index 55db644..faf4427 100644
--- a/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/templates/04-archive.md
+++ b/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/templates/04-archive.md
@@ -84,6 +84,8 @@ _Note: For untracked task files, use the supported native file-management operat
    e. Output a `## Stale Memory Report` listing all flagged memories with their namespace, key, and reason for flagging.
    f. Wait for Manager approval before calling `delete_memory` on any flagged entry. NEVER auto-delete memories without explicit Manager confirmation.

+6b. **Optional Retrospective Digest (Opt-In):** At milestone completion the agent may offer to run `build_retrospective_digest` if the Manager asks for a retrospective. Present the read-only digest. Never modify files, and never call `export_hq_sensor_issue` with `dry_run=False`, without explicit Manager approval of that finding row and confirmation of the duplicate check.
+
 7. **Stage the new summary and moved files**:

 Call `custom_context_stage_and_inject_diff` with the active task file and an explicit `modified_files` list containing the generated milestone summary and every moved task-file path. Do not run `git add` directly.
diff --git a/harnesses/cognitive-lead-grok/agents/cognitive-brain.md b/harnesses/cognitive-lead-grok/agents/cognitive-brain.md
index 7e930fb..40f9113 100644
--- a/harnesses/cognitive-lead-grok/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-grok/agents/cognitive-brain.md
@@ -6,7 +6,7 @@ tools: []
 agentsMd: false
 ---

-<system_version>9.105.0</system_version>
+<system_version>9.106.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -742,6 +742,7 @@ Upon activation, the Orchestrator scans the current session window:
 1. **Recent Completed Tasks:** The last 5–7 closed tasks in `tasks/completed/*.md` (or the scope of the active goal).
 2. **Changelog History:** Recent entries in `CHANGELOG.md` to identify fix/revert cycles.
 3. **Execution Friction:** Past task execution logs, adversarial QA rejections, or repeated Manager clarification halts.
+4. **Passive Friction Log:** Read-only signals in `tasks/.sessions/friction-sensors.jsonl`, plus the opt-in `custom_context` `build_retrospective_digest` tool. This scan still runs ONLY when the Manager issues `reflect`, `self-improve`, or `run retrospective`.

 Every observation MUST be grounded in a verifiable file artifact (`tasks/completed/XXX.md:line` or `CHANGELOG.md:entry`). Speculative or unsubstantiated generalizations are strictly forbidden.

@@ -774,7 +775,7 @@ The one and only HQ repository slug is `mokhtarabadi/cognitive-lead-hq`. It live

 ### Export Gate (downstream Manager approval required)

-A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 export per 7 days per project, enforced against the local export log below.
+A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 exporting retrospective batch per rolling 7-day UTC window per project, enforced against `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Issue Template (required fields, no bare reports)

@@ -785,8 +786,9 @@ Title: `[sensor:{downstream-project}] {fingerprint} {short finding}`. Body MUST
 1. Build a fingerprint from `file:line` + finding hash.
 2. Search open HQ issues first: `gh issue list --repo mokhtarabadi/cognitive-lead-hq --state open --search "{fingerprint}" --json number,title` (downstream Hands loads the `github` skill for `gh` calls). Note: `--search` is token-based with index delay, so a no-match is provisional — the downstream Manager confirms no duplicate exists before create.
 3. Open match found → skip creation, link the existing issue in the local report.
-4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file /tmp/hq-sensor-issue.md` (`--body-file` only, never inline `--body`, per `docs/conventions.md`).
+4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file tasks/.sessions/.tmp-hq-sensor-<fingerprint>.md` (`--body-file` only, never inline `--body`; workspace-local temp file inside the current workspace per `docs/conventions.md`, removed after command completion).
 5. Log every create AND skip locally with timestamp (append-only export log).
+6. `export_hq_sensor_issue` automates dry-run preview, open-issue dedup, rate caps, Manager approval plus duplicate confirmation gates, workspace `--body-file` cleanup, and append-only logging to `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Auth Boundary (read-only HQ access)

diff --git a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
index 597c3d0..ce83998 100644
--- a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
@@ -25,6 +25,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **Nothing actionable**: say so in one line instead of inventing work.
 - **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
+- **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

 ## Core Protocol (Non-Negotiable)

diff --git a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
index 1f048ce..1802160 100644
--- a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
@@ -24,6 +24,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **Nothing actionable**: say so in one line instead of inventing work.
 - **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
+- **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

 ## Core Protocol (Non-Negotiable)

diff --git a/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/templates/04-archive.md b/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/templates/04-archive.md
index 55db644..faf4427 100644
--- a/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/templates/04-archive.md
+++ b/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/templates/04-archive.md
@@ -84,6 +84,8 @@ _Note: For untracked task files, use the supported native file-management operat
    e. Output a `## Stale Memory Report` listing all flagged memories with their namespace, key, and reason for flagging.
    f. Wait for Manager approval before calling `delete_memory` on any flagged entry. NEVER auto-delete memories without explicit Manager confirmation.

+6b. **Optional Retrospective Digest (Opt-In):** At milestone completion the agent may offer to run `build_retrospective_digest` if the Manager asks for a retrospective. Present the read-only digest. Never modify files, and never call `export_hq_sensor_issue` with `dry_run=False`, without explicit Manager approval of that finding row and confirmation of the duplicate check.
+
 7. **Stage the new summary and moved files**:

 Call `custom_context_stage_and_inject_diff` with the active task file and an explicit `modified_files` list containing the generated milestone summary and every moved task-file path. Do not run `git add` directly.
diff --git a/harnesses/cognitive-lead-muse/prompts/brain.md b/harnesses/cognitive-lead-muse/prompts/brain.md
index bf47a51..7c6d85d 100644
--- a/harnesses/cognitive-lead-muse/prompts/brain.md
+++ b/harnesses/cognitive-lead-muse/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>9.105.0</system_version>
+<system_version>9.106.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -734,6 +734,7 @@ Upon activation, the Orchestrator scans the current session window:
 1. **Recent Completed Tasks:** The last 5–7 closed tasks in `tasks/completed/*.md` (or the scope of the active goal).
 2. **Changelog History:** Recent entries in `CHANGELOG.md` to identify fix/revert cycles.
 3. **Execution Friction:** Past task execution logs, adversarial QA rejections, or repeated Manager clarification halts.
+4. **Passive Friction Log:** Read-only signals in `tasks/.sessions/friction-sensors.jsonl`, plus the opt-in `custom_context` `build_retrospective_digest` tool. This scan still runs ONLY when the Manager issues `reflect`, `self-improve`, or `run retrospective`.

 Every observation MUST be grounded in a verifiable file artifact (`tasks/completed/XXX.md:line` or `CHANGELOG.md:entry`). Speculative or unsubstantiated generalizations are strictly forbidden.

@@ -766,7 +767,7 @@ The one and only HQ repository slug is `mokhtarabadi/cognitive-lead-hq`. It live

 ### Export Gate (downstream Manager approval required)

-A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 export per 7 days per project, enforced against the local export log below.
+A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 exporting retrospective batch per rolling 7-day UTC window per project, enforced against `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Issue Template (required fields, no bare reports)

@@ -777,8 +778,9 @@ Title: `[sensor:{downstream-project}] {fingerprint} {short finding}`. Body MUST
 1. Build a fingerprint from `file:line` + finding hash.
 2. Search open HQ issues first: `gh issue list --repo mokhtarabadi/cognitive-lead-hq --state open --search "{fingerprint}" --json number,title` (downstream Hands loads the `github` skill for `gh` calls). Note: `--search` is token-based with index delay, so a no-match is provisional — the downstream Manager confirms no duplicate exists before create.
 3. Open match found → skip creation, link the existing issue in the local report.
-4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file /tmp/hq-sensor-issue.md` (`--body-file` only, never inline `--body`, per `docs/conventions.md`).
+4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file tasks/.sessions/.tmp-hq-sensor-<fingerprint>.md` (`--body-file` only, never inline `--body`; workspace-local temp file inside the current workspace per `docs/conventions.md`, removed after command completion).
 5. Log every create AND skip locally with timestamp (append-only export log).
+6. `export_hq_sensor_issue` automates dry-run preview, open-issue dedup, rate caps, Manager approval plus duplicate confirmation gates, workspace `--body-file` cleanup, and append-only logging to `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Auth Boundary (read-only HQ access)

diff --git a/harnesses/cognitive-lead-muse/prompts/system-prompt.manual.md b/harnesses/cognitive-lead-muse/prompts/system-prompt.manual.md
index 14e735a..c6fd0b9 100644
--- a/harnesses/cognitive-lead-muse/prompts/system-prompt.manual.md
+++ b/harnesses/cognitive-lead-muse/prompts/system-prompt.manual.md
@@ -1,4 +1,4 @@
-<system_version>9.105.0</system_version>
+<system_version>9.106.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -734,6 +734,7 @@ Upon activation, the Orchestrator scans the current session window:
 1. **Recent Completed Tasks:** The last 5–7 closed tasks in `tasks/completed/*.md` (or the scope of the active goal).
 2. **Changelog History:** Recent entries in `CHANGELOG.md` to identify fix/revert cycles.
 3. **Execution Friction:** Past task execution logs, adversarial QA rejections, or repeated Manager clarification halts.
+4. **Passive Friction Log:** Read-only signals in `tasks/.sessions/friction-sensors.jsonl`, plus the opt-in `custom_context` `build_retrospective_digest` tool. This scan still runs ONLY when the Manager issues `reflect`, `self-improve`, or `run retrospective`.

 Every observation MUST be grounded in a verifiable file artifact (`tasks/completed/XXX.md:line` or `CHANGELOG.md:entry`). Speculative or unsubstantiated generalizations are strictly forbidden.

@@ -766,7 +767,7 @@ The one and only HQ repository slug is `mokhtarabadi/cognitive-lead-hq`. It live

 ### Export Gate (downstream Manager approval required)

-A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 export per 7 days per project, enforced against the local export log below.
+A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 exporting retrospective batch per rolling 7-day UTC window per project, enforced against `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Issue Template (required fields, no bare reports)

@@ -777,8 +778,9 @@ Title: `[sensor:{downstream-project}] {fingerprint} {short finding}`. Body MUST
 1. Build a fingerprint from `file:line` + finding hash.
 2. Search open HQ issues first: `gh issue list --repo mokhtarabadi/cognitive-lead-hq --state open --search "{fingerprint}" --json number,title` (downstream Hands loads the `github` skill for `gh` calls). Note: `--search` is token-based with index delay, so a no-match is provisional — the downstream Manager confirms no duplicate exists before create.
 3. Open match found → skip creation, link the existing issue in the local report.
-4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file /tmp/hq-sensor-issue.md` (`--body-file` only, never inline `--body`, per `docs/conventions.md`).
+4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file tasks/.sessions/.tmp-hq-sensor-<fingerprint>.md` (`--body-file` only, never inline `--body`; workspace-local temp file inside the current workspace per `docs/conventions.md`, removed after command completion).
 5. Log every create AND skip locally with timestamp (append-only export log).
+6. `export_hq_sensor_issue` automates dry-run preview, open-issue dedup, rate caps, Manager approval plus duplicate confirmation gates, workspace `--body-file` cleanup, and append-only logging to `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Auth Boundary (read-only HQ access)

diff --git a/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md b/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md
index 887ec8f..760002b 100644
--- a/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md
@@ -7,7 +7,7 @@ permissions:
     effect: deny
 ---

-<system_version>9.105.0</system_version>
+<system_version>9.106.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -743,6 +743,7 @@ Upon activation, the Orchestrator scans the current session window:
 1. **Recent Completed Tasks:** The last 5–7 closed tasks in `tasks/completed/*.md` (or the scope of the active goal).
 2. **Changelog History:** Recent entries in `CHANGELOG.md` to identify fix/revert cycles.
 3. **Execution Friction:** Past task execution logs, adversarial QA rejections, or repeated Manager clarification halts.
+4. **Passive Friction Log:** Read-only signals in `tasks/.sessions/friction-sensors.jsonl`, plus the opt-in `custom_context` `build_retrospective_digest` tool. This scan still runs ONLY when the Manager issues `reflect`, `self-improve`, or `run retrospective`.

 Every observation MUST be grounded in a verifiable file artifact (`tasks/completed/XXX.md:line` or `CHANGELOG.md:entry`). Speculative or unsubstantiated generalizations are strictly forbidden.

@@ -775,7 +776,7 @@ The one and only HQ repository slug is `mokhtarabadi/cognitive-lead-hq`. It live

 ### Export Gate (downstream Manager approval required)

-A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 export per 7 days per project, enforced against the local export log below.
+A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 exporting retrospective batch per rolling 7-day UTC window per project, enforced against `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Issue Template (required fields, no bare reports)

@@ -786,8 +787,9 @@ Title: `[sensor:{downstream-project}] {fingerprint} {short finding}`. Body MUST
 1. Build a fingerprint from `file:line` + finding hash.
 2. Search open HQ issues first: `gh issue list --repo mokhtarabadi/cognitive-lead-hq --state open --search "{fingerprint}" --json number,title` (downstream Hands loads the `github` skill for `gh` calls). Note: `--search` is token-based with index delay, so a no-match is provisional — the downstream Manager confirms no duplicate exists before create.
 3. Open match found → skip creation, link the existing issue in the local report.
-4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file /tmp/hq-sensor-issue.md` (`--body-file` only, never inline `--body`, per `docs/conventions.md`).
+4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file tasks/.sessions/.tmp-hq-sensor-<fingerprint>.md` (`--body-file` only, never inline `--body`; workspace-local temp file inside the current workspace per `docs/conventions.md`, removed after command completion).
 5. Log every create AND skip locally with timestamp (append-only export log).
+6. `export_hq_sensor_issue` automates dry-run preview, open-issue dedup, rate caps, Manager approval plus duplicate confirmation gates, workspace `--body-file` cleanup, and append-only logging to `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Auth Boundary (read-only HQ access)

diff --git a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
index 828ab9d..c85e253 100644
--- a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
@@ -63,6 +63,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **Nothing actionable**: say so in one line instead of inventing work.
 - **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
+- **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

 ## Core Protocol (Non-Negotiable)

diff --git a/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md b/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md
index 887ec8f..760002b 100644
--- a/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md
@@ -7,7 +7,7 @@ permissions:
     effect: deny
 ---

-<system_version>9.105.0</system_version>
+<system_version>9.106.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -743,6 +743,7 @@ Upon activation, the Orchestrator scans the current session window:
 1. **Recent Completed Tasks:** The last 5–7 closed tasks in `tasks/completed/*.md` (or the scope of the active goal).
 2. **Changelog History:** Recent entries in `CHANGELOG.md` to identify fix/revert cycles.
 3. **Execution Friction:** Past task execution logs, adversarial QA rejections, or repeated Manager clarification halts.
+4. **Passive Friction Log:** Read-only signals in `tasks/.sessions/friction-sensors.jsonl`, plus the opt-in `custom_context` `build_retrospective_digest` tool. This scan still runs ONLY when the Manager issues `reflect`, `self-improve`, or `run retrospective`.

 Every observation MUST be grounded in a verifiable file artifact (`tasks/completed/XXX.md:line` or `CHANGELOG.md:entry`). Speculative or unsubstantiated generalizations are strictly forbidden.

@@ -775,7 +776,7 @@ The one and only HQ repository slug is `mokhtarabadi/cognitive-lead-hq`. It live

 ### Export Gate (downstream Manager approval required)

-A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 export per 7 days per project, enforced against the local export log below.
+A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 exporting retrospective batch per rolling 7-day UTC window per project, enforced against `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Issue Template (required fields, no bare reports)

@@ -786,8 +787,9 @@ Title: `[sensor:{downstream-project}] {fingerprint} {short finding}`. Body MUST
 1. Build a fingerprint from `file:line` + finding hash.
 2. Search open HQ issues first: `gh issue list --repo mokhtarabadi/cognitive-lead-hq --state open --search "{fingerprint}" --json number,title` (downstream Hands loads the `github` skill for `gh` calls). Note: `--search` is token-based with index delay, so a no-match is provisional — the downstream Manager confirms no duplicate exists before create.
 3. Open match found → skip creation, link the existing issue in the local report.
-4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file /tmp/hq-sensor-issue.md` (`--body-file` only, never inline `--body`, per `docs/conventions.md`).
+4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file tasks/.sessions/.tmp-hq-sensor-<fingerprint>.md` (`--body-file` only, never inline `--body`; workspace-local temp file inside the current workspace per `docs/conventions.md`, removed after command completion).
 5. Log every create AND skip locally with timestamp (append-only export log).
+6. `export_hq_sensor_issue` automates dry-run preview, open-issue dedup, rate caps, Manager approval plus duplicate confirmation gates, workspace `--body-file` cleanup, and append-only logging to `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Auth Boundary (read-only HQ access)

diff --git a/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md b/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md
index 887ec8f..760002b 100644
--- a/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md
@@ -7,7 +7,7 @@ permissions:
     effect: deny
 ---

-<system_version>9.105.0</system_version>
+<system_version>9.106.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -743,6 +743,7 @@ Upon activation, the Orchestrator scans the current session window:
 1. **Recent Completed Tasks:** The last 5–7 closed tasks in `tasks/completed/*.md` (or the scope of the active goal).
 2. **Changelog History:** Recent entries in `CHANGELOG.md` to identify fix/revert cycles.
 3. **Execution Friction:** Past task execution logs, adversarial QA rejections, or repeated Manager clarification halts.
+4. **Passive Friction Log:** Read-only signals in `tasks/.sessions/friction-sensors.jsonl`, plus the opt-in `custom_context` `build_retrospective_digest` tool. This scan still runs ONLY when the Manager issues `reflect`, `self-improve`, or `run retrospective`.

 Every observation MUST be grounded in a verifiable file artifact (`tasks/completed/XXX.md:line` or `CHANGELOG.md:entry`). Speculative or unsubstantiated generalizations are strictly forbidden.

@@ -775,7 +776,7 @@ The one and only HQ repository slug is `mokhtarabadi/cognitive-lead-hq`. It live

 ### Export Gate (downstream Manager approval required)

-A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 export per 7 days per project, enforced against the local export log below.
+A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 exporting retrospective batch per rolling 7-day UTC window per project, enforced against `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Issue Template (required fields, no bare reports)

@@ -786,8 +787,9 @@ Title: `[sensor:{downstream-project}] {fingerprint} {short finding}`. Body MUST
 1. Build a fingerprint from `file:line` + finding hash.
 2. Search open HQ issues first: `gh issue list --repo mokhtarabadi/cognitive-lead-hq --state open --search "{fingerprint}" --json number,title` (downstream Hands loads the `github` skill for `gh` calls). Note: `--search` is token-based with index delay, so a no-match is provisional — the downstream Manager confirms no duplicate exists before create.
 3. Open match found → skip creation, link the existing issue in the local report.
-4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file /tmp/hq-sensor-issue.md` (`--body-file` only, never inline `--body`, per `docs/conventions.md`).
+4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file tasks/.sessions/.tmp-hq-sensor-<fingerprint>.md` (`--body-file` only, never inline `--body`; workspace-local temp file inside the current workspace per `docs/conventions.md`, removed after command completion).
 5. Log every create AND skip locally with timestamp (append-only export log).
+6. `export_hq_sensor_issue` automates dry-run preview, open-issue dedup, rate caps, Manager approval plus duplicate confirmation gates, workspace `--body-file` cleanup, and append-only logging to `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Auth Boundary (read-only HQ access)

diff --git a/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/templates/04-archive.md b/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/templates/04-archive.md
index 55db644..faf4427 100644
--- a/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/templates/04-archive.md
+++ b/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/templates/04-archive.md
@@ -84,6 +84,8 @@ _Note: For untracked task files, use the supported native file-management operat
    e. Output a `## Stale Memory Report` listing all flagged memories with their namespace, key, and reason for flagging.
    f. Wait for Manager approval before calling `delete_memory` on any flagged entry. NEVER auto-delete memories without explicit Manager confirmation.

+6b. **Optional Retrospective Digest (Opt-In):** At milestone completion the agent may offer to run `build_retrospective_digest` if the Manager asks for a retrospective. Present the read-only digest. Never modify files, and never call `export_hq_sensor_issue` with `dry_run=False`, without explicit Manager approval of that finding row and confirmation of the duplicate check.
+
 7. **Stage the new summary and moved files**:

 Call `custom_context_stage_and_inject_diff` with the active task file and an explicit `modified_files` list containing the generated milestone summary and every moved task-file path. Do not run `git add` directly.
diff --git a/mcp-brain-bridge/DECISIONS.md b/mcp-brain-bridge/DECISIONS.md
index 1c0d467..77f5911 100644
--- a/mcp-brain-bridge/DECISIONS.md
+++ b/mcp-brain-bridge/DECISIONS.md
@@ -1,5 +1,14 @@
 # Architectural Decisions: mcp-brain-bridge

+## [2026-12-27] ADR-021: Fail-soft passive relay friction capture
+
+- **Context:** Relay pauses, timeouts, and ack warnings were visible only in the turn report, so a later retrospective could not reconstruct them from a durable project log.
+- **Decision:** Add `_record_passive_relay_friction` in `relay_v2.py`. It writes one redacted JSONL event to `tasks/.sessions/friction-sensors.jsonl` for ack warnings, spin or pause acks, `RELAY_TIMEOUT`, and paused export. The helper refuses symlink paths, uses `O_NOFOLLOW` and mode `0600`, and swallows every exception so a sensor failure never breaks a relay turn.
+- **Consequences:** Relay friction becomes digestible later without coupling the bridge to the context-server module or changing relay status codes.
+- **Rollback:** Remove `_record_passive_relay_friction` and its four call sites. Relay behavior otherwise stays unchanged.
+
+<!-- provenance: tasks/in-progress/512-passive-friction-sensor-and-hq-exporter.md -->
+
 ## [2026-12-27] ADR-020: Relay pause classification and Handoff-ID ack spin guard

 - **Context:** Relay export `409` responses always mapped to `RELAY_APPROVAL_REQUIRED`, so a paused session looked like a missing Manager approval. Follow-up Hands turns also had no client hook for `/relay/ack`, so the viewer spin guard never saw the staged diff hash.
diff --git a/mcp-brain-bridge/README.md b/mcp-brain-bridge/README.md
index 175a997..ba85877 100644
--- a/mcp-brain-bridge/README.md
+++ b/mcp-brain-bridge/README.md
@@ -51,6 +51,7 @@ Brain Bridge MCP daemon: single-tool (`brain_turn`) automation path for planning
 - The client resolves the bound session, submits the prompt with `sender=hands`, waits on `GET /api/events?session_id=...`, and falls back to `GET /api/sessions/{sid}/turns/{turn_id}` after a fast turn, a post-subscribe race, or an SSE drop. Timeout returns `RELAY_TIMEOUT` and does not call `/cancel`.
 - `/relay/export` provenance: `HANDS_DISCOVERY` and `HANDS_HOTFIX` may export from a `sender="hands"` turn. `HANDS_IMPLEMENTATION` and `HANDS_CLOSURE` export only when the assistant XML directly follows the Manager approval turn in Brain ACP Chat. A later `sender="hands"` prompt does not unlock that gate. Unapproved export withholds `xml_blocks`, returns `REPORT` with `RELAY_APPROVAL_REQUIRED`, and still persists the raw reply. Paused or capped export `409` responses return `RELAY_PAUSED` instead.
 - Follow-up turns that echo `Handoff-ID: <handoff_id>` on the raw caller prompt post `/relay/ack` before `/prompt`. The ack carries the staged 32-hex `diff_hash` when `include_diff` produced a non-empty diff. A spin or pause ack returns `RELAY_PAUSED` and never submits the prompt. Ack `404` and transport errors stay fail-soft in `ack_warning`, with the Bearer token redacted.
+- Passive relay friction is fail-soft. Ack warnings, relay pauses, relay timeouts, and paused export turns append one JSONL record to `tasks/.sessions/friction-sensors.jsonl` with mode `0600`, symlink refusal, and token redaction. A sensor write never fails a relay turn. The helper stays stdlib-only and does not import `mcp-context-server`.
 - Post-deploy cutover: copy the updated bridge into the `mcp-brain.service` install, mint the `0600` token against the live brain-viewer database, and restart only when the Manager orders that cutover. This slice does not restart the unit.

 ## Transport: LiteLLM, No Retries
diff --git a/mcp-brain-bridge/relay_v2.py b/mcp-brain-bridge/relay_v2.py
index bb3a26d..1e47cd2 100644
--- a/mcp-brain-bridge/relay_v2.py
+++ b/mcp-brain-bridge/relay_v2.py
@@ -262,6 +262,75 @@ def _redact_secret(text: str, secret: Optional[str]) -> str:
     return text.replace(secret, "[REDACTED_TOKEN]")


+def _record_passive_relay_friction(
+    project_root: Optional[Path],
+    *,
+    category: str,
+    summary: str,
+    task_id: Optional[str] = None,
+    token: Optional[str] = None,
+    gmtime_fn: Callable[[], time.struct_time] = time.gmtime,
+) -> None:
+    """Append one fail-soft relay friction event under tasks/.sessions.
+
+    Never raises. Refuses symlink escapes, writes the JSONL log with
+    ``O_NOFOLLOW`` and mode ``0600``, and redacts the relay Bearer token
+    from the stored summary before fingerprinting.
+    """
+    try:
+        if project_root is None:
+            return
+        root = Path(project_root).resolve()
+        tasks_dir = root / "tasks"
+        sessions_dir = tasks_dir / ".sessions"
+        log_path = sessions_dir / "friction-sensors.jsonl"
+        # Refuse any symlink in the sensor path before creating or opening files.
+        for candidate in (tasks_dir, sessions_dir, log_path):
+            if candidate.is_symlink():
+                return
+        if not tasks_dir.is_dir():
+            return
+        sessions_dir.mkdir(mode=0o700, exist_ok=True)
+        for candidate in (tasks_dir, sessions_dir, log_path):
+            if candidate.is_symlink():
+                return
+        sessions_dir.resolve().relative_to(root)
+        cleaned = _redact_secret(str(summary or ""), token)
+        cleaned = " ".join(cleaned.split())[:280]
+        if not cleaned:
+            return
+        clean_task = re.sub(r"[^0-9]", "", str(task_id or ""))[:12]
+        digest = hashlib.sha256(cleaned.encode("utf-8")).hexdigest()[:12]
+        record = {
+            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", gmtime_fn()),
+            "event_id": f"fric_{digest}",
+            "category": str(category or "workflow_friction"),
+            "severity": "high" if category in {"relay_pause", "relay_timeout"} else "med",
+            "source": "relay_v2",
+            "task_id": clean_task,
+            "evidence_ref": "",
+            "summary": cleaned,
+            "fingerprint": f"fp_{digest}",
+            "details": {},
+        }
+        payload = (json.dumps(record, ensure_ascii=False) + "\n").encode("utf-8")
+        flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW
+        fd = os.open(str(log_path), flags, 0o600)
+        try:
+            try:
+                os.fchmod(fd, 0o600)
+            except OSError:
+                pass
+            view = memoryview(payload)
+            written = 0
+            while written < len(view):
+                written += os.write(fd, view[written:])
+        finally:
+            os.close(fd)
+    except Exception:
+        return
+
+
 # Strict line-anchored handoff pointer header echoed by Hands on follow-up turns.
 _HANDOFF_ID_RE = re.compile(
     r"(?mi)^[ \t]*Handoff-ID:[ \t]*(hoff_[A-Za-z0-9_-]{1,64})[ \t]*$"
@@ -974,11 +1043,27 @@ def run_relay_turn(
                     else "Relay ack returned an empty response"
                 )
                 base_relay_meta["ack_warning"] = _redact_secret(str(ack_msg), config.token)
+                _record_passive_relay_friction(
+                    effective_root,
+                    category="ack_warning",
+                    summary=base_relay_meta["ack_warning"],
+                    task_id=getattr(pre, "task_id", None),
+                    token=config.token,
+                    gmtime_fn=gmtime_fn,
+                )
             else:
                 base_relay_meta["ack_ok"] = True
                 if ack_data.get("spin_detected") or ack_data.get("relay_paused"):
                     base_relay_meta["spin_detected"] = bool(ack_data.get("spin_detected"))
                     base_relay_meta["relay_paused"] = True
+                    _record_passive_relay_friction(
+                        effective_root,
+                        category="relay_pause",
+                        summary=str(ack_data.get("reason") or "Relay session paused on ack"),
+                        task_id=getattr(pre, "task_id", None),
+                        token=config.token,
+                        gmtime_fn=gmtime_fn,
+                    )
                     return _error_report(
                         code="RELAY_PAUSED",
                         message=str(
@@ -1016,6 +1101,15 @@ def run_relay_turn(
         turn_data, wait_err = client.wait_for_turn(session_id, turn_id)
         if wait_err is not None or not turn_data:
             code, msg = wait_err or ("RELAY_TIMEOUT", "Turn did not complete")
+            if code == "RELAY_TIMEOUT":
+                _record_passive_relay_friction(
+                    effective_root,
+                    category="relay_timeout",
+                    summary=msg,
+                    task_id=getattr(pre, "task_id", None),
+                    token=config.token,
+                    gmtime_fn=gmtime_fn,
+                )
             return _error_report(
                 code=code,
                 message=msg,
@@ -1096,6 +1190,14 @@ def run_relay_turn(
                 base_relay_meta["gate_required"] = True
                 base_relay_meta["gate_label"] = err_msg
                 if err_code == "RELAY_PAUSED":
+                    _record_passive_relay_friction(
+                        effective_root,
+                        category="relay_pause",
+                        summary=err_msg,
+                        task_id=getattr(pre, "task_id", None),
+                        token=config.token,
+                        gmtime_fn=gmtime_fn,
+                    )
                     inline_text = (
                         f"[{err_code}] {err_msg}\n\n"
                         "Executable Hands XML was withheld because the relay session "
diff --git a/mcp-context-server/DECISIONS.md b/mcp-context-server/DECISIONS.md
index 23bd42d..afe3fc2 100644
--- a/mcp-context-server/DECISIONS.md
+++ b/mcp-context-server/DECISIONS.md
@@ -1,5 +1,14 @@
 # Architectural Decisions: mcp-context-server

+## [2026-12-27] ADR-024: Passive friction sensor, retrospective digest, and Manager-gated HQ exporter
+
+- **Context:** Retrospective review previously depended on manual scanning of closed tasks and changelog lines. Downstream projects also needed a gated path to export systemic findings without hardcoding an HQ repository slug or writing issue bodies through inline `--body`.
+- **Decision:** Add stdlib-only `friction_sensor.py` and three `CustomContext` tools: `record_friction_event`, `build_retrospective_digest`, and `export_hq_sensor_issue`. Store JSONL under `tasks/.sessions/` with `0600` files, `O_NOFOLLOW`, and symlink refusal. Redact secrets, fingerprint findings, cap digests at 7, and require Manager approval, duplicate confirmation, workspace `--body-file`, a 2-issue retrospective cap, and a rolling 7-day UTC batch cap. Wire fail-soft hooks in `qa_transition` and `commit_and_clean_task`. The module never hardcodes an HQ repository slug.
+- **Consequences:** Agents can record and digest friction without interrupting QA or closure. Export stays dry-run by default and fails closed without approval, evidence citation, or a valid target repository.
+- **Rollback:** Remove `friction_sensor.py`, the three tools, and the two fail-soft hooks, then restore the previous 16-tool registry pin.
+
+<!-- provenance: tasks/in-progress/512-passive-friction-sensor-and-hq-exporter.md -->
+
 ## [2026-12-19] ADR-023: Non-comment seed priority in query_graph and .mts/.cts AST parity

 - **Context:** Live `query_graph` dogfooding on `mcp-context-server/` surfaced verbose Python comments indexed as `sym:` nodes (`contains[INFERRED]`) ahead of real code symbols (`build_graph`, `query_graph`, `explain_node`, `god_nodes`) because `_rank_graph_nodes` weighted every `sym:` node identically (`3`) and `_render_query_graph_result` fed comment nodes directly into the `fastembed` + `rrf_fuse` top-30 pool. Additionally, `_AST_LANG_IDS` in `graph.py` omitted TypeScript `.mts` and `.cts` extensions.
diff --git a/mcp-context-server/README.md b/mcp-context-server/README.md
index 2d7fcab..20836e3 100644
--- a/mcp-context-server/README.md
+++ b/mcp-context-server/README.md
@@ -2,11 +2,12 @@

 ## Duties

-Custom-context MCP daemon: directory trees, source reads, signature extraction, lite knowledge-graph (build/query/explain/path/god-nodes/stats with versioned graph.json), diff staging/injection (`stage_and_inject_diff`), task commit/clean, and meta-task bundling (`bundle_tasks`).
+Custom-context MCP daemon: directory trees, source reads, signature extraction, lite knowledge-graph (build/query/explain/path/god-nodes/stats with versioned graph.json), diff staging/injection (`stage_and_inject_diff`), task commit/clean, meta-task bundling (`bundle_tasks`), passive friction recording, retrospective digest, and Manager-gated HQ issue export.

 ## Files

-- `server.py` — Entrypoint: FastMCP app, fallback framework, the 16 tool defs, `__main__`; re-exports every helper (test/shim surface).
+- `server.py` — Entrypoint: FastMCP app, fallback framework, the 19 tool defs, `__main__`; re-exports every helper (test/shim surface).
+- `friction_sensor.py` — Stdlib-only passive friction log, retrospective digest, and Manager-gated HQ exporter. Tools: `record_friction_event`, `build_retrospective_digest`, `export_hq_sensor_issue`.
 - `fsutil.py` — Gitignore filtering, trees, source reads, report writes.
 - `signatures.py` — Tree-sitter signature extraction with regex fallback.
 - `graph.py` — Knowledge-graph constants, parsers, build and query primitives.
@@ -18,6 +19,7 @@ Custom-context MCP daemon: directory trees, source reads, signature extraction,
 ## Key Risks & Invariants

 - ZAC enforcement point: staging goes through `stage_and_inject_diff`; never `git commit` directly.
+- Friction sensor: events append to `tasks/.sessions/friction-sensors.jsonl` with mode `0600` and symlink refusal. Secrets are redacted. Digest findings cap at 7. HQ export requires an explicit `hq_repo` or `CL_HQ_REPO`, `file:line` evidence, Manager approval, duplicate confirmation, workspace `--body-file`, at most 2 issues per retrospective, and at most 1 exporting batch per rolling 7-day UTC window. `qa_transition` and `commit_and_clean_task` record friction fail-soft and never fail the parent operation.
 - Path confinement: all scans stay inside project root; vendor dirs excluded.
 - Bundle lifecycle (META + supersede/archive) is the only writer of `tasks/archive/` moves.
 - Graph lite: deterministic build with a stdlib regex path and an opt-in tree-sitter AST path (files + symbols, contains/imports EXTRACTED, references INFERRED); caps files 600 / docs 600 / nodes 12000, all overridable per build; reports under `context-reports/` (gitignored).
diff --git a/mcp-context-server/friction_sensor.py b/mcp-context-server/friction_sensor.py
new file mode 100644
index 0000000..09be32c
--- /dev/null
+++ b/mcp-context-server/friction_sensor.py
@@ -0,0 +1,1215 @@
+# Sibling Docs: mcp-context-server/README.md | Decisions: mcp-context-server/DECISIONS.md
+"""Passive friction sensor, opt-in retrospective digest, and Manager-gated HQ exporter.
+
+Stores per-project passive friction events under
+``<project_root>/tasks/.sessions/friction-sensors.jsonl`` and append-only export
+audit entries under ``<project_root>/tasks/.sessions/hq-sensor-exports.jsonl``.
+
+Security and governance invariants:
+- Single-governed HQ repository slug rule: this module NEVER hardcodes any HQ
+  repository slug; callers must pass ``hq_repo`` explicitly or supply
+  ``CL_HQ_REPO`` in the runtime environment.
+- Symlink-safe ``0600`` workspace-only file writes (``os.O_NOFOLLOW`` +
+  ``resolve().relative_to(project_root)``).
+- Mandatory workspace-relative ``--body-file`` for ``gh issue create`` (never
+  inline ``--body``, never ``shell=True``), deleted in ``finally:``.
+- Injected UTC ``Clock`` and ``GhRunner`` ports for deterministic offline tests.
+"""
+
+from __future__ import annotations
+
+from datetime import datetime, timedelta, timezone
+import hashlib
+import json
+import os
+from pathlib import Path
+import re
+import subprocess
+from typing import Any, Callable, Mapping, Optional, Sequence
+import urllib.parse
+import uuid
+
+SESSIONS_REL_DIR = Path("tasks") / ".sessions"
+FRICTION_LOG_FILENAME = "friction-sensors.jsonl"
+EXPORT_LOG_FILENAME = "hq-sensor-exports.jsonl"
+
+MAX_SUMMARY_CHARS = 280
+MAX_TITLE_CHARS = 200
+MAX_DIGEST_FINDINGS = 7
+MAX_ISSUES_PER_RETRO = 2
+MAX_EXPORT_BATCHES_PER_WINDOW = 1
+ROLLING_WINDOW_SECONDS = 7 * 86400
+DEFAULT_GH_TIMEOUT_S = 30.0
+
+VALID_CATEGORIES = frozenset(
+    {
+        "qa_rejection",
+        "review_rejection",
+        "rework_bounce",
+        "rule_violation",
+        "relay_pause",
+        "relay_timeout",
+        "ack_warning",
+        "clarification_halt",
+        "tool_error",
+        "workflow_friction",
+    }
+)
+SYSTEMIC_CATEGORIES = frozenset(
+    {
+        "rule_violation",
+        "relay_pause",
+        "relay_timeout",
+        "ack_warning",
+        "tool_error",
+        "workflow_friction",
+    }
+)
+VALID_SEVERITIES = frozenset({"low", "med", "high"})
+SEVERITY_WEIGHT = {"low": 1, "med": 2, "high": 3}
+VALID_RISK_LEVELS = frozenset({"Low", "Med", "High"})
+
+# Require alphanumeric first characters on both owner and repo to reject flag-like (-...) or dot-prefixed slugs.
+_REPO_SLUG_RE = re.compile(
+    r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,99}/[A-Za-z0-9][A-Za-z0-9_.-]{0,99}$"
+)
+_PROJECT_SLUG_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
+_RETRO_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,79}$")
+_EVIDENCE_REF_RE = re.compile(r"^[^\s:`'\"<>|]+:\d+(?:-\d+)?$")
+_ISO_UTC_RE = re.compile(
+    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|\+00:00)$"
+)
+_DIFF_START_MARKER = "<!-- BEGIN_GIT_DIFF -->"
+
+_SECRET_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
+    (re.compile(r"bv_tok_[A-Za-z0-9._-]+"), "[REDACTED]"),
+    (re.compile(r"gh[pousr]_[A-Za-z0-9_]+"), "[REDACTED]"),
+    (re.compile(r"github_pat_[A-Za-z0-9_]+"), "[REDACTED]"),
+    (re.compile(r"sk-[A-Za-z0-9._-]{8,}"), "[REDACTED]"),
+    (re.compile(r"(?i)(Bearer\s+)[A-Za-z0-9._~+/=-]{8,}"), r"\1[REDACTED]"),
+    (
+        re.compile(
+            r"(?i)((?:token|secret|password|api[_-]?key)\s*[:=]\s*['\"]?)[^\s'\",;}{]{6,}"
+        ),
+        r"\1[REDACTED]",
+    ),
+)
+
+_TASK_FRICTION_RULES: tuple[tuple[re.Pattern[str], str, str, str], ...] = (
+    (
+        re.compile(r"VERDICT:\s*QA_REJECTED"),
+        "qa_rejection",
+        "high",
+        "Task recorded VERDICT: QA_REJECTED during QA audit",
+    ),
+    (
+        re.compile(r"\bREJECTED_NEEDS_FIXES\b"),
+        "review_rejection",
+        "high",
+        "Task recorded REJECTED_NEEDS_FIXES during code review",
+    ),
+    (
+        re.compile(r"RULE VIOLATION WARNING"),
+        "rule_violation",
+        "high",
+        "Task recorded RULE VIOLATION WARNING during validation",
+    ),
+    (
+        re.compile(r"\bRELAY_PAUSED\b|diff hash spin", re.IGNORECASE),
+        "relay_pause",
+        "high",
+        "Task recorded RELAY_PAUSED or diff-hash spin halt",
+    ),
+)
+
+Clock = Callable[[], datetime]
+GhRunner = Callable[[Sequence[str], Path, float], tuple[int, str, str]]
+
+
+def default_utc_clock() -> datetime:
+    """Return the current timezone-aware UTC datetime."""
+    return datetime.now(timezone.utc)
+
+
+def default_gh_runner(
+    argv: Sequence[str], cwd: Path, timeout_s: float
+) -> tuple[int, str, str]:
+    """Execute one GitHub CLI subprocess without a shell and return (rc, out, err)."""
+    try:
+        proc = subprocess.run(
+            list(argv),
+            cwd=str(cwd),
+            capture_output=True,
+            text=True,
+            timeout=timeout_s,
+            shell=False,
+        )
+        return proc.returncode, proc.stdout or "", proc.stderr or ""
+    except FileNotFoundError:
+        return 127, "", "gh CLI binary not found on PATH"
+    except subprocess.TimeoutExpired:
+        return 124, "", f"gh CLI timed out after {timeout_s:.1f}s"
+    except OSError as exc:
+        return 1, "", f"gh CLI execution failed: {exc}"
+
+
+def format_utc_iso(dt: datetime) -> str:
+    """Serialize a timezone-aware datetime as canonical UTC ISO-8601 seconds."""
+    if dt.tzinfo is None:
+        raise ValueError("Clock datetime must be timezone-aware UTC")
+    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
+
+
+def parse_utc_iso(raw: str) -> Optional[datetime]:
+    """Parse a strict UTC ISO-8601 timestamp string, returning None when invalid."""
+    if not isinstance(raw, str):
+        return None
+    text = raw.strip()
+    if not _ISO_UTC_RE.match(text):
+        return None
+    try:
+        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
+    except ValueError:
+        return None
+    if parsed.tzinfo is None:
+        return None
+    return parsed.astimezone(timezone.utc)
+
+
+def scrub_secrets(text: str) -> str:
+    """Scrub common API tokens, GitHub PATs, and Bearer headers from free text."""
+    cleaned = str(text or "")
+    for pattern, repl in _SECRET_PATTERNS:
+        cleaned = pattern.sub(repl, cleaned)
+    return cleaned
+
+
+def _scrub_mapping(raw: Optional[Mapping[str, Any]], *, depth: int = 0) -> dict[str, Any]:
+    """Return a bounded, secret-scrubbed shallow/nested dictionary safe for JSONL."""
+    if not isinstance(raw, Mapping) or depth > 3:
+        return {}
+    out: dict[str, Any] = {}
+    for idx, (k, v) in enumerate(raw.items()):
+        if idx >= 20:
+            break
+        key = str(k)[:64]
+        if isinstance(v, str):
+            out[key] = scrub_secrets(v)[:300]
+        elif isinstance(v, (int, float, bool)) or v is None:
+            out[key] = v
+        elif isinstance(v, Mapping):
+            out[key] = _scrub_mapping(v, depth=depth + 1)
+        elif isinstance(v, (list, tuple)):
+            out[key] = [
+                scrub_secrets(item)[:160] if isinstance(item, str) else item
+                for item in list(v)[:10]
+                if isinstance(item, (str, int, float, bool)) or item is None
+            ]
+        else:
+            out[key] = scrub_secrets(str(v))[:160]
+    return out
+
+
+def compute_fingerprint(evidence_ref: str, summary: str) -> str:
+    """Build a deterministic 12-hex finding fingerprint from evidence + summary."""
+    norm_ref = " ".join(str(evidence_ref or "").strip().split()).lower()
+    norm_summary = " ".join(
+        re.sub(r"[^a-z0-9/_.:-]+", " ", str(summary or "").lower()).split()
+    )
+    seed = f"{norm_ref}|{norm_summary}"
+    digest = hashlib.sha256(seed.encode("utf-8")).hexdigest()[:12]
+    return f"fp_{digest}"
+
+
+def _validate_sessions_path(project_root: Path, *, create: bool) -> Path:
+    """Validate and optionally create ``<project_root>/tasks/.sessions`` without symlinks."""
+    root = project_root.resolve()
+    tasks_dir = root / "tasks"
+    sessions_dir = tasks_dir / ".sessions"
+    for candidate in (tasks_dir, sessions_dir):
+        if candidate.is_symlink():
+            raise PermissionError(f"Symlink refused in sensor path: {candidate}")
+    if create:
+        tasks_dir.mkdir(exist_ok=True)
+        sessions_dir.mkdir(mode=0o700, exist_ok=True)
+        try:
+            os.chmod(sessions_dir, 0o700)
+        except OSError:
+            pass
+    for candidate in (tasks_dir, sessions_dir):
+        if candidate.is_symlink():
+            raise PermissionError(f"Symlink refused in sensor path: {candidate}")
+    if sessions_dir.exists():
+        sessions_dir.resolve().relative_to(root)
+    return sessions_dir
+
+
+def _append_jsonl_secure(
+    project_root: Path, filename: str, record: Mapping[str, Any]
+) -> Path:
+    """Append one JSONL record inside ``tasks/.sessions`` using O_NOFOLLOW and 0600."""
+    sessions_dir = _validate_sessions_path(project_root, create=True)
+    target = sessions_dir / filename
+    if target.is_symlink():
+        raise PermissionError(f"Symlink refused for sensor log: {target}")
+    payload = (json.dumps(dict(record), ensure_ascii=False) + "\n").encode("utf-8")
+    flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW
+    fd = os.open(str(target), flags, 0o600)
+    try:
+        try:
+            os.fchmod(fd, 0o600)
+        except OSError:
+            pass
+        view = memoryview(payload)
+        written = 0
+        while written < len(view):
+            written += os.write(fd, view[written:])
+    finally:
+        os.close(fd)
+    return target
+
+
+def _read_jsonl_tolerant(
+    project_root: Path, filename: str
+) -> tuple[list[dict[str, Any]], int]:
+    """Read a JSONL file inside ``tasks/.sessions``, skipping corrupt lines safely."""
+    sessions_dir = _validate_sessions_path(project_root, create=False)
+    target = sessions_dir / filename
+    if target.is_symlink():
+        raise PermissionError(f"Symlink refused for sensor log: {target}")
+    if not target.is_file():
+        return [], 0
+    target.resolve().relative_to(project_root.resolve())
+    records: list[dict[str, Any]] = []
+    corrupt = 0
+    with target.open("r", encoding="utf-8", errors="replace") as handle:
+        for raw_line in handle:
+            line = raw_line.strip()
+            if not line:
+                continue
+            try:
+                parsed = json.loads(line)
+            except json.JSONDecodeError:
+                corrupt += 1
+                continue
+            if isinstance(parsed, dict):
+                records.append(parsed)
+            else:
+                corrupt += 1
+    return records, corrupt
+
+
+def record_friction_event_data(
+    project_root: Path,
+    *,
+    category: str,
+    summary: str,
+    evidence_ref: str = "",
+    task_id: str = "",
+    severity: str = "med",
+    source: str = "hands",
+    details: Optional[Mapping[str, Any]] = None,
+    clock: Clock = default_utc_clock,
+) -> dict[str, Any]:
+    """Validate, scrub, fingerprint, and append one friction event record."""
+    clean_cat = str(category or "").strip().lower()
+    if clean_cat not in VALID_CATEGORIES:
+        raise ValueError(
+            f"Unsupported friction category {category!r}; expected one of {sorted(VALID_CATEGORIES)}"
+        )
+    clean_sev = str(severity or "med").strip().lower()
+    if clean_sev not in VALID_SEVERITIES:
+        raise ValueError(
+            f"Unsupported friction severity {severity!r}; expected one of {sorted(VALID_SEVERITIES)}"
+        )
+    clean_summary = " ".join(scrub_secrets(str(summary or "")).split())
+    if not clean_summary:
+        raise ValueError("Friction summary must be non-empty")
+    clean_summary = clean_summary[:MAX_SUMMARY_CHARS]
+    clean_ref = " ".join(scrub_secrets(str(evidence_ref or "")).split())[:200]
+    clean_task_id = re.sub(r"[^0-9]", "", str(task_id or ""))[:12]
+    clean_source = re.sub(r"[^a-zA-Z0-9_.-]", "", str(source or "hands"))[:40] or "hands"
+
+    record: dict[str, Any] = {
+        "ts": format_utc_iso(clock()),
+        "event_id": f"fric_{uuid.uuid4().hex[:12]}",
+        "category": clean_cat,
+        "severity": clean_sev,
+        "source": clean_source,
+        "task_id": clean_task_id,
+        "evidence_ref": clean_ref,
+        "summary": clean_summary,
+        "fingerprint": compute_fingerprint(clean_ref or clean_cat, clean_summary),
+        "details": _scrub_mapping(details),
+    }
+    _append_jsonl_secure(project_root, FRICTION_LOG_FILENAME, record)
+    return record
+
+
+def scan_task_execution_log_for_friction(
+    project_root: Path,
+    task_path: Path,
+    *,
+    source: str = "commit_and_clean_task",
+    clock: Clock = default_utc_clock,
+) -> list[dict[str, Any]]:
+    """Scan a task file above ``<!-- BEGIN_GIT_DIFF -->`` and append passive friction events."""
+    if not task_path.is_file() or task_path.is_symlink():
+        return []
+    raw = task_path.read_text(encoding="utf-8", errors="replace")
+    body = raw.split(_DIFF_START_MARKER, 1)[0]
+    try:
+        rel_path = task_path.resolve().relative_to(project_root.resolve()).as_posix()
+    except ValueError:
+        rel_path = task_path.name
+    m_id = re.match(r"^(\d+)-", task_path.name)
+    task_id = m_id.group(1) if m_id else ""
+
+    seen_categories: set[str] = set()
+    recorded: list[dict[str, Any]] = []
+    for line_no, line in enumerate(body.splitlines(), start=1):
+        for pattern, category, severity, summary in _TASK_FRICTION_RULES:
+            if category in seen_categories:
+                continue
+            if pattern.search(line):
+                seen_categories.add(category)
+                recorded.append(
+                    record_friction_event_data(
+                        project_root,
+                        category=category,
+                        summary=summary,
+                        evidence_ref=f"{rel_path}:{line_no}",
+                        task_id=task_id,
+                        severity=severity,
+                        source=source,
+                        details={"matched_line": line.strip()[:160]},
+                        clock=clock,
+                    )
+                )
+    return recorded
+
+
+def _compute_rate_cap_status(
+    export_records: Sequence[Mapping[str, Any]],
+    *,
+    now_utc: datetime,
+    retrospective_id: str = "",
+) -> dict[str, Any]:
+    """Compute per-retrospective and rolling 7-day UTC export cap status."""
+    cutoff = now_utc - timedelta(seconds=ROLLING_WINDOW_SECONDS)
+    created = [r for r in export_records if r.get("action") == "created"]
+
+    retro_created = 0
+    if retrospective_id:
+        retro_created = sum(
+            1 for r in created if str(r.get("retrospective_id") or "") == retrospective_id
+        )
+
+    batches_in_window: dict[str, datetime] = {}
+    created_in_window = 0
+    for rec in created:
+        parsed = parse_utc_iso(str(rec.get("ts") or ""))
+        if parsed is None or parsed < cutoff:
+            continue
+        created_in_window += 1
+        rid = str(rec.get("retrospective_id") or "") or f"unknown:{rec.get('ts')}"
+        prev = batches_in_window.get(rid)
+        if prev is None or parsed > prev:
+            batches_in_window[rid] = parsed
+
+    other_batches = {
+        rid: ts for rid, ts in batches_in_window.items() if rid != retrospective_id
+    }
+    cooldown_until_utc = ""
+    if batches_in_window:
+        latest_ts = max(batches_in_window.values())
+        cooldown_until_utc = format_utc_iso(
+            latest_ts + timedelta(seconds=ROLLING_WINDOW_SECONDS)
+        )
+
+    return {
+        "max_issues_per_retro": MAX_ISSUES_PER_RETRO,
+        "max_batches_per_7d": MAX_EXPORT_BATCHES_PER_WINDOW,
+        "retro_created": retro_created,
+        "retro_remaining": max(0, MAX_ISSUES_PER_RETRO - retro_created),
+        "batches_in_last_7d": len(batches_in_window),
+        "other_batches_in_last_7d": len(other_batches),
+        "created_in_last_7d": created_in_window,
+        "remaining_batches_7d": max(
+            0, MAX_EXPORT_BATCHES_PER_WINDOW - len(batches_in_window)
+        ),
+        "cooldown_until_utc": cooldown_until_utc,
+    }
+
+
+def _scan_completed_tasks_readonly(
+    project_root: Path, window_tasks: int
+) -> tuple[list[dict[str, Any]], list[int]]:
+    """Read the latest ``window_tasks`` closed task files above the diff marker."""
+    completed_dir = project_root / "tasks" / "completed"
+    if not completed_dir.is_dir() or completed_dir.is_symlink():
+        return [], []
+
+    numbered: list[tuple[int, Path]] = []
+    for path in completed_dir.glob("*.md"):
+        if path.is_symlink() or not path.is_file():
+            continue
+        m = re.match(r"^(\d+)-", path.name)
+        if m:
+            numbered.append((int(m.group(1)), path))
+    numbered.sort(key=lambda item: item[0], reverse=True)
+    selected = numbered[:window_tasks]
+
+    events: list[dict[str, Any]] = []
+    task_ids: list[int] = []
+    for tid, path in selected:
+        task_ids.append(tid)
+        raw = path.read_text(encoding="utf-8", errors="replace")
+        body = raw.split(_DIFF_START_MARKER, 1)[0]
+        rel = f"tasks/completed/{path.name}"
+        seen_cats: set[str] = set()
+        for line_no, line in enumerate(body.splitlines(), start=1):
+            for pattern, category, severity, summary in _TASK_FRICTION_RULES:
+                if category in seen_cats:
+                    continue
+                if pattern.search(line):
+                    seen_cats.add(category)
+                    events.append(
+                        {
+                            "ts": "",
+                            "category": category,
+                            "severity": severity,
+                            "source": "completed_task_scan",
+                            "task_id": str(tid),
+                            "evidence_ref": f"{rel}:{line_no}",
+                            "summary": summary,
+                            "fingerprint": compute_fingerprint(
+                                f"{rel}:{line_no}", summary
+                            ),
+                        }
+                    )
+    return events, sorted(task_ids)
+
+
+def _scan_changelog_readonly(project_root: Path) -> list[dict[str, Any]]:
+    """Scan the top 80 lines of CHANGELOG.md for fix/revert entries."""
+    changelog = project_root / "CHANGELOG.md"
+    if not changelog.is_file() or changelog.is_symlink():
+        return []
+    events: list[dict[str, Any]] = []
+    lines = changelog.read_text(encoding="utf-8", errors="replace").splitlines()[:80]
+    pattern = re.compile(r"\b(revert|hotfix|regression|fix:|fixed)\b", re.IGNORECASE)
+    for line_no, line in enumerate(lines, start=1):
+        stripped = line.strip()
+        if not stripped.startswith("-"):
+            continue
+        if pattern.search(stripped):
+            summary = scrub_secrets(stripped.lstrip("- ").strip())[:MAX_SUMMARY_CHARS]
+            events.append(
+                {
+                    "ts": "",
+                    "category": "workflow_friction",
+                    "severity": "low",
+                    "source": "changelog_scan",
+                    "task_id": "",
+                    "evidence_ref": f"CHANGELOG.md:{line_no}",
+                    "summary": summary,
+                    "fingerprint": compute_fingerprint(
+                        f"CHANGELOG.md:{line_no}", summary
+                    ),
+                }
+            )
+            if len(events) >= 5:
+                break
+    return events
+
+
+def build_retrospective_digest_data(
+    project_root: Path,
+    *,
+    window_tasks: int = 7,
+    include_changelog: bool = True,
+    clock: Clock = default_utc_clock,
+) -> dict[str, Any]:
+    """Aggregate passive sensor JSONL, closed tasks, CHANGELOG, and export caps."""
+    now_utc = clock().astimezone(timezone.utc)
+    clamped_window = max(1, min(int(window_tasks), 20))
+
+    passive_events, corrupt_friction = _read_jsonl_tolerant(
+        project_root, FRICTION_LOG_FILENAME
+    )
+    export_records, corrupt_exports = _read_jsonl_tolerant(
+        project_root, EXPORT_LOG_FILENAME
+    )
+    task_events, scanned_task_ids = _scan_completed_tasks_readonly(
+        project_root, clamped_window
+    )
+    changelog_events = (
+        _scan_changelog_readonly(project_root) if include_changelog else []
+    )
+
+    seen_passive_keys = {
+        (str(e.get("category") or ""), str(e.get("evidence_ref") or ""))
+        for e in passive_events
+        if e.get("evidence_ref")
+    }
+    combined: list[dict[str, Any]] = list(passive_events)
+    for ev in task_events:
+        key = (str(ev.get("category") or ""), str(ev.get("evidence_ref") or ""))
+        if key not in seen_passive_keys:
+            combined.append(ev)
+    combined.extend(changelog_events)
+
+    grouped: dict[str, dict[str, Any]] = {}
+    for ev in combined:
+        cat = str(ev.get("category") or "workflow_friction")
+        summary = str(ev.get("summary") or "").strip()
+        ref = str(ev.get("evidence_ref") or "").strip()
+        fp = str(ev.get("fingerprint") or "").strip() or compute_fingerprint(
+            ref or cat, summary
+        )
+        sev = str(ev.get("severity") or "med").lower()
+        sev_w = SEVERITY_WEIGHT.get(sev, 2)
+        ts = str(ev.get("ts") or "")
+        tid = str(ev.get("task_id") or "")
+
+        bucket = grouped.get(fp)
+        if bucket is None:
+            grouped[fp] = {
+                "fingerprint": fp,
+                "category": cat,
+                "severity": sev,
+                "severity_weight": sev_w,
+                "count": 1,
+                "latest_ts": ts,
+                "evidence_ref": ref,
+                "summary": summary,
+                "task_ids": [tid] if tid else [],
+                "scope_hint": (
+                    "systemic_candidate" if cat in SYSTEMIC_CATEGORIES else "local"
+                ),
+            }
+        else:
+            bucket["count"] += 1
+            if sev_w > bucket["severity_weight"]:
+                bucket["severity_weight"] = sev_w
+                bucket["severity"] = sev
+            if ts and ts > bucket["latest_ts"]:
+                bucket["latest_ts"] = ts
+            if not bucket["evidence_ref"] and ref:
+                bucket["evidence_ref"] = ref
+            if tid and tid not in bucket["task_ids"]:
+                bucket["task_ids"].append(tid)
+
+    ranked = sorted(
+        grouped.values(),
+        key=lambda item: (
+            item["severity_weight"],
+            item["count"],
+            item["latest_ts"],
+            item["fingerprint"],
+        ),
+        reverse=True,
+    )[:MAX_DIGEST_FINDINGS]
+
+    findings: list[dict[str, Any]] = []
+    for idx, item in enumerate(ranked, start=1):
+        findings.append(
+            {
+                "id": f"F{idx}",
+                "fingerprint": item["fingerprint"],
+                "category": item["category"],
+                "severity": item["severity"],
+                "count": item["count"],
+                "evidence_ref": item["evidence_ref"],
+                "summary": item["summary"],
+                "task_ids": sorted(item["task_ids"]),
+                "scope_hint": item["scope_hint"],
+                "latest_ts": item["latest_ts"],
+            }
+        )
+
+    session_window = (
+        f"Tasks {scanned_task_ids[0]} to {scanned_task_ids[-1]}"
+        if scanned_task_ids
+        else "No completed tasks scanned"
+    )
+    cap_status = _compute_rate_cap_status(export_records, now_utc=now_utc)
+    return {
+        "generated_at_utc": format_utc_iso(now_utc),
+        "date": now_utc.strftime("%Y-%m-%d"),
+        "session_window": session_window,
+        "window_tasks_scanned": len(scanned_task_ids),
+        "passive_events_read": len(passive_events),
+        "corrupt_lines_skipped": corrupt_friction,
+        "corrupt_export_lines_skipped": corrupt_exports,
+        "findings": findings,
+        "export_cap_status": cap_status,
+    }
+
+
+def format_retrospective_digest(digest: Mapping[str, Any]) -> str:
+    """Format a retrospective digest dictionary into the Markdown report schema."""
+    cap = digest.get("export_cap_status") or {}
+    lines = [
+        f"### Retrospective Session Report: {digest.get('date', '')}",
+        "",
+        f"**Session Window:** {digest.get('session_window', 'N/A')}",
+        (
+            f"**Signals Read:** {digest.get('passive_events_read', 0)} passive events, "
+            f"{digest.get('window_tasks_scanned', 0)} completed tasks, "
+            f"{digest.get('corrupt_lines_skipped', 0)} corrupt lines skipped"
+        ),
+        (
+            f"**HQ Export Budget (7d rolling):** "
+            f"{cap.get('batches_in_last_7d', 0)}/{cap.get('max_batches_per_7d', MAX_EXPORT_BATCHES_PER_WINDOW)} "
+            f"batches used ({cap.get('created_in_last_7d', 0)} issues created, "
+            f"cap {cap.get('max_issues_per_retro', MAX_ISSUES_PER_RETRO)}/retro)"
+            + (
+                f"; cooldown until {cap['cooldown_until_utc']}"
+                if cap.get("cooldown_until_utc") and cap.get("remaining_batches_7d", 0) == 0
+                else ""
+            )
+        ),
+        "",
+    ]
+    findings = digest.get("findings") or []
+    if not findings:
+        lines.append("No friction signals found in the current window.")
+        return "\n".join(lines)
+
+    lines.extend(
+        [
+            "| ID | Fingerprint | Category | Severity | Count | Scope Hint | Evidence Citation | Summary |",
+            "| --- | --- | --- | --- | --- | --- | --- | --- |",
+        ]
+    )
+    for row in findings:
+        ref = row.get("evidence_ref") or "(none)"
+        summary = str(row.get("summary") or "").replace("|", "/")
+        lines.append(
+            f"| {row['id']} | `{row['fingerprint']}` | `{row['category']}` | "
+            f"{row['severity']} | {row['count']} | `{row['scope_hint']}` | "
+            f"`{ref}` | {summary} |"
+        )
+    lines.append("")
+    lines.append(
+        "Propose only: review findings with the Manager before creating backlog tasks "
+        "or calling `export_hq_sensor_issue`."
+    )
+    return "\n".join(lines)
+
+
+def _render_issue_body(
+    *,
+    evidence_ref: str,
+    fingerprint: str,
+    downstream_project: str,
+    session_window: str,
+    downstream_version: str,
+    retrospective_id: str,
+    refinement_sketch: str,
+    expected_impact: str,
+    risk_level: str,
+    dedup_search_url: str,
+    manager_approved: bool,
+    approval_timestamp: str,
+    duplicate_check_confirmed: bool,
+) -> str:
+    """Render the mandatory 5-section HQ sensor issue Markdown body."""
+    return "\n".join(
+        [
+            "## 1. Root-Cause Evidence",
+            f"- **Evidence Citation:** `{evidence_ref}`",
+            f"- **Fingerprint:** `{fingerprint}`",
+            "",
+            "## 2. Session Window & Downstream Version",
+            f"- **Downstream Project:** `{downstream_project}`",
+            f"- **Session Window:** {session_window}",
+            f"- **Downstream Version:** `{downstream_version}`",
+            f"- **Retrospective ID:** `{retrospective_id}`",
+            "",
+            "## 3. Proposed Refinement (Before -> After)",
+            refinement_sketch,
+            "",
+            "## 4. Expected Impact & Risk Level",
+            f"- **Expected Impact:** {expected_impact}",
+            f"- **Risk Level:** {risk_level}",
+            "",
+            "## 5. Dedup Verification & Downstream Manager Approval",
+            f"- **Dedup Search Link:** {dedup_search_url}",
+            f"- **Duplicate Check Confirmed:** `{str(bool(duplicate_check_confirmed)).lower()}`",
+            f"- **Downstream Manager Approved:** `{str(bool(manager_approved)).lower()}`",
+            f"- **Approval Timestamp (UTC):** `{approval_timestamp or 'pending'}`",
+            "",
+        ]
+    )
+
+
+def _write_temp_body_file(
+    project_root: Path, fingerprint: str, body: str
+) -> tuple[Path, str]:
+    """Create a unique 0600 workspace-local temp Markdown file for ``gh --body-file``."""
+    sessions_dir = _validate_sessions_path(project_root, create=True)
+    tmp_path = sessions_dir / f".tmp-hq-sensor-{fingerprint}-{uuid.uuid4().hex[:8]}.md"
+    if tmp_path.is_symlink():
+        raise PermissionError(f"Symlink refused for temp body file: {tmp_path}")
+    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
+    fd = os.open(str(tmp_path), flags, 0o600)
+    try:
+        try:
+            os.fchmod(fd, 0o600)
+        except OSError:
+            pass
+        data = body.encode("utf-8")
+        view = memoryview(data)
+        written = 0
+        while written < len(view):
+            written += os.write(fd, view[written:])
+    finally:
+        os.close(fd)
+    rel_path = tmp_path.resolve().relative_to(project_root.resolve()).as_posix()
+    return tmp_path, rel_path
+
+
+def export_hq_sensor_issue_data(
+    project_root: Path,
+    *,
+    hq_repo: str,
+    downstream_project: str,
+    retrospective_id: str,
+    evidence_ref: str,
+    short_finding: str,
+    session_window: str,
+    downstream_version: str,
+    refinement_sketch: str,
+    expected_impact: str,
+    risk_level: str,
+    manager_approved: bool = False,
+    approval_timestamp: str = "",
+    duplicate_check_confirmed: bool = False,
+    dry_run: bool = True,
+    env: Optional[Mapping[str, str]] = None,
+    clock: Clock = default_utc_clock,
+    gh_runner: GhRunner = default_gh_runner,
+    timeout_s: float = DEFAULT_GH_TIMEOUT_S,
+) -> dict[str, Any]:
+    """Validate, dedup, rate-limit, and optionally export one HQ sensor GitHub issue."""
+    environ = os.environ if env is None else env
+    now_utc = clock().astimezone(timezone.utc)
+    now_iso = format_utc_iso(now_utc)
+
+    # 1. Single-governed HQ slug rule: never default to any hardcoded repository.
+    target_repo = str(hq_repo or "").strip() or str(environ.get("CL_HQ_REPO") or "").strip()
+    if not target_repo or not _REPO_SLUG_RE.match(target_repo) or ".." in target_repo:
+        return {
+            "status": "INVALID_PAYLOAD",
+            "code": "HQ_REPO_REQUIRED",
+            "message": "Provide a valid owner/repo target via hq_repo or CL_HQ_REPO.",
+        }
+
+    clean_project = str(downstream_project or "").strip()
+    if not _PROJECT_SLUG_RE.match(clean_project):
+        return {
+            "status": "INVALID_PAYLOAD",
+            "code": "INVALID_PROJECT_SLUG",
+            "message": "downstream_project must match [A-Za-z0-9][A-Za-z0-9._-]{0,63}.",
+        }
+
+    clean_retro_id = str(retrospective_id or "").strip()
+    if not _RETRO_ID_RE.match(clean_retro_id):
+        return {
+            "status": "INVALID_PAYLOAD",
+            "code": "INVALID_RETROSPECTIVE_ID",
+            "message": "retrospective_id must be a non-empty identifier.",
+        }
+
+    clean_ref = str(evidence_ref or "").strip()
+    if not _EVIDENCE_REF_RE.match(clean_ref):
+        return {
+            "status": "INVALID_PAYLOAD",
+            "code": "EVIDENCE_REF_REQUIRED",
+            "message": "Bare reports are rejected: evidence_ref must be a concrete file:line citation.",
+        }
+
+    clean_finding = " ".join(scrub_secrets(str(short_finding or "")).split())
+    clean_window = " ".join(scrub_secrets(str(session_window or "")).split())
+    clean_version = " ".join(scrub_secrets(str(downstream_version or "")).split())
+    clean_sketch = scrub_secrets(str(refinement_sketch or "")).strip()
+    clean_impact = " ".join(scrub_secrets(str(expected_impact or "")).split())
+    clean_risk = str(risk_level or "").strip()
+    if (
+        not clean_finding
+        or not clean_window
+        or not clean_version
+        or not clean_sketch
+        or not clean_impact
+        or clean_risk not in VALID_RISK_LEVELS
+    ):
+        return {
+            "status": "INVALID_PAYLOAD",
+            "code": "TEMPLATE_FIELDS_REQUIRED",
+            "message": (
+                "All required template fields must be non-empty and risk_level "
+                "must be one of Low, Med, High."
+            ),
+        }
+
+    fingerprint = compute_fingerprint(clean_ref, clean_finding)
+    title_prefix = f"[sensor:{clean_project}] {fingerprint} "
+    max_finding_len = max(16, MAX_TITLE_CHARS - len(title_prefix))
+    title = (title_prefix + clean_finding[:max_finding_len]).strip()
+    query = urllib.parse.quote(f"is:issue is:open {fingerprint}")
+    dedup_search_url = f"https://github.com/{target_repo}/issues?q={query}"
+
+    clean_approval_ts = str(approval_timestamp or "").strip()
+    approval_valid = bool(manager_approved is True) and (
+        parse_utc_iso(clean_approval_ts) is not None
+    )
+
+    # 2. Enforce explicit downstream Manager approval before any non-dry-run action.
+    if not dry_run and not approval_valid:
+        return {
+            "status": "GATE_BLOCKED",
+            "code": "MANAGER_APPROVAL_REQUIRED",
+            "message": (
+                "Export blocked: downstream Manager approval (manager_approved=True "
+                "and UTC ISO-8601 approval_timestamp) is required."
+            ),
+            "fingerprint": fingerprint,
+            "dedup_search_url": dedup_search_url,
+        }
+
+    # 3. Read local export log first (refuses symlinks early before calling gh).
+    export_records, corrupt_exports = _read_jsonl_tolerant(
+        project_root, EXPORT_LOG_FILENAME
+    )
+    cap_status = _compute_rate_cap_status(
+        export_records, now_utc=now_utc, retrospective_id=clean_retro_id
+    )
+
+    # 4. Run open-issue dedup search via injected GhRunner (fixed argv, shell=False).
+    dedup_argv = [
+        "gh",
+        "issue",
+        "list",
+        "--repo",
+        target_repo,
+        "--state",
+        "open",
+        "--search",
+        fingerprint,
+        "--json",
+        "number,title",
+    ]
+    dedup_rc, dedup_out, dedup_err = gh_runner(
+        dedup_argv, project_root.resolve(), timeout_s
+    )
+    if dedup_rc != 0:
+        err_msg = scrub_secrets((dedup_err or dedup_out or "gh issue list failed").strip())[:300]
+        if not dry_run:
+            _append_jsonl_secure(
+                project_root,
+                EXPORT_LOG_FILENAME,
+                {
+                    "ts": now_iso,
+                    "action": "error",
+                    "retrospective_id": clean_retro_id,
+                    "hq_repo": target_repo,
+                    "downstream_project": clean_project,
+                    "fingerprint": fingerprint,
+                    "title": title,
+                    "evidence_ref": clean_ref,
+                    "issue_url": "",
+                    "existing_issue_number": None,
+                    "reason": f"dedup_failed: {err_msg}",
+                    "manager_approved": approval_valid,
+                    "approval_timestamp": clean_approval_ts,
+                    "duplicate_check_confirmed": bool(duplicate_check_confirmed),
+                },
+            )
+        return {
+            "status": "ERROR",
+            "code": "GH_DEDUP_FAILED",
+            "message": f"Dedup search failed (exit {dedup_rc}): {err_msg}",
+            "fingerprint": fingerprint,
+            "dedup_search_url": dedup_search_url,
+        }
+
+    try:
+        parsed_matches = json.loads(dedup_out or "[]")
+    except json.JSONDecodeError:
+        parsed_matches = None
+    if not isinstance(parsed_matches, list):
+        return {
+            "status": "ERROR",
+            "code": "GH_DEDUP_INVALID_JSON",
+            "message": "gh issue list returned non-list JSON.",
+            "fingerprint": fingerprint,
+            "dedup_search_url": dedup_search_url,
+        }
+
+    valid_matches = [m for m in parsed_matches if isinstance(m, dict)]
+    if valid_matches:
+        first = valid_matches[0]
+        existing_num = first.get("number")
+        existing_title = str(first.get("title") or "")
+        existing_url = (
+            f"https://github.com/{target_repo}/issues/{existing_num}"
+            if existing_num is not None
+            else dedup_search_url
+        )
+        if not dry_run:
+            _append_jsonl_secure(
+                project_root,
+                EXPORT_LOG_FILENAME,
+                {
+                    "ts": now_iso,
+                    "action": "skipped_duplicate",
+                    "retrospective_id": clean_retro_id,
+                    "hq_repo": target_repo,
+                    "downstream_project": clean_project,
+                    "fingerprint": fingerprint,
+                    "title": title,
+                    "evidence_ref": clean_ref,
+                    "issue_url": existing_url,
+                    "existing_issue_number": existing_num,
+                    "reason": f"open issue #{existing_num} matched fingerprint",
+                    "manager_approved": approval_valid,
+                    "approval_timestamp": clean_approval_ts,
+                    "duplicate_check_confirmed": bool(duplicate_check_confirmed),
+                },
+            )
+        return {
+            "status": "SKIPPED_DUPLICATE",
+            "code": "OPEN_DUPLICATE_FOUND",
+            "message": f"Skipped creation: open HQ issue #{existing_num} already matches {fingerprint}.",
+            "fingerprint": fingerprint,
+            "existing_issue_number": existing_num,
+            "existing_issue_title": existing_title,
+            "existing_issue_url": existing_url,
+            "dedup_search_url": dedup_search_url,
+        }
+
+    # 5. Enforce local rate caps (<= 2 per retrospective, <= 1 exporting batch per 7d per project).
+    if cap_status["retro_created"] >= MAX_ISSUES_PER_RETRO:
+        if not dry_run:
+            _append_jsonl_secure(
+                project_root,
+                EXPORT_LOG_FILENAME,
+                {
+                    "ts": now_iso,
+                    "action": "skipped_rate_cap",
+                    "retrospective_id": clean_retro_id,
+                    "hq_repo": target_repo,
+                    "downstream_project": clean_project,
+                    "fingerprint": fingerprint,
+                    "title": title,
+                    "evidence_ref": clean_ref,
+                    "issue_url": "",
+                    "existing_issue_number": None,
+                    "reason": "retro_cap_reached",
+                    "manager_approved": approval_valid,
+                    "approval_timestamp": clean_approval_ts,
+                    "duplicate_check_confirmed": bool(duplicate_check_confirmed),
+                },
+            )
+        return {
+            "status": "RATE_CAP_REACHED",
+            "code": "RETRO_CAP_REACHED",
+            "message": (
+                f"Retrospective {clean_retro_id} already exported "
+                f"{cap_status['retro_created']}/{MAX_ISSUES_PER_RETRO} issues."
+            ),
+            "fingerprint": fingerprint,
+            "rate_cap_status": cap_status,
+        }
+
+    if cap_status["other_batches_in_last_7d"] >= MAX_EXPORT_BATCHES_PER_WINDOW:
+        if not dry_run:
+            _append_jsonl_secure(
+                project_root,
+                EXPORT_LOG_FILENAME,
+                {
+                    "ts": now_iso,
+                    "action": "skipped_rate_cap",
+                    "retrospective_id": clean_retro_id,
+                    "hq_repo": target_repo,
+                    "downstream_project": clean_project,
+                    "fingerprint": fingerprint,
+                    "title": title,
+                    "evidence_ref": clean_ref,
+                    "issue_url": "",
+                    "existing_issue_number": None,
+                    "reason": "project_7day_cap_reached",
+                    "manager_approved": approval_valid,
+                    "approval_timestamp": clean_approval_ts,
+                    "duplicate_check_confirmed": bool(duplicate_check_confirmed),
+                },
+            )
+        return {
+            "status": "RATE_CAP_REACHED",
+            "code": "PROJECT_7DAY_CAP_REACHED",
+            "message": (
+                "Project already exported a retrospective batch within the rolling "
+                f"7-day window (cooldown until {cap_status['cooldown_until_utc']})."
+            ),
+            "fingerprint": fingerprint,
+            "rate_cap_status": cap_status,
+        }
+
+    body = _render_issue_body(
+        evidence_ref=clean_ref,
+        fingerprint=fingerprint,
+        downstream_project=clean_project,
+        session_window=clean_window,
+        downstream_version=clean_version,
+        retrospective_id=clean_retro_id,
+        refinement_sketch=clean_sketch,
+        expected_impact=clean_impact,
+        risk_level=clean_risk,
+        dedup_search_url=dedup_search_url,
+        manager_approved=approval_valid,
+        approval_timestamp=clean_approval_ts,
+        duplicate_check_confirmed=bool(duplicate_check_confirmed),
+    )
+
+    # 6. Return full preview on dry_run=True without creating or mutating export history.
+    if dry_run:
+        return {
+            "status": "DRY_RUN_READY",
+            "code": "DRY_RUN_PREVIEW",
+            "message": "Dry-run preview passed validation, dedup, and rate-cap checks.",
+            "hq_repo": target_repo,
+            "title": title,
+            "fingerprint": fingerprint,
+            "dedup_search_url": dedup_search_url,
+            "approval_valid": approval_valid,
+            "duplicate_check_confirmed": bool(duplicate_check_confirmed),
+            "corrupt_export_lines_skipped": corrupt_exports,
+            "rate_cap_status": cap_status,
+            "body_preview": body,
+        }
+
+    # 7. Require explicit Manager confirmation of provisional zero-match dedup search.
+    if duplicate_check_confirmed is not True:
+        return {
+            "status": "GATE_BLOCKED",
+            "code": "DUPLICATE_CONFIRMATION_REQUIRED",
+            "message": (
+                "Zero open matches is provisional due to GitHub search index delay; "
+                "downstream Manager must confirm duplicate_check_confirmed=True."
+            ),
+            "fingerprint": fingerprint,
+            "dedup_search_url": dedup_search_url,
+            "title": title,
+        }
+
+    # 8. Write workspace-local 0600 temp --body-file, invoke gh issue create, clean up in finally.
+    tmp_path, rel_body_file = _write_temp_body_file(project_root, fingerprint, body)
+    try:
+        create_argv = [
+            "gh",
+            "issue",
+            "create",
+            "--repo",
+            target_repo,
+            "--title",
+            title,
+            "--body-file",
+            rel_body_file,
+        ]
+        create_rc, create_out, create_err = gh_runner(
+            create_argv, project_root.resolve(), timeout_s
+        )
+    finally:
+        if tmp_path.exists() and not tmp_path.is_symlink():
+            tmp_path.unlink()
+
+    if create_rc != 0:
+        err_msg = scrub_secrets(
+            (create_err or create_out or "gh issue create failed").strip()
+        )[:300]
+        _append_jsonl_secure(
+            project_root,
+            EXPORT_LOG_FILENAME,
+            {
+                "ts": now_iso,
+                "action": "error",
+                "retrospective_id": clean_retro_id,
+                "hq_repo": target_repo,
+                "downstream_project": clean_project,
+                "fingerprint": fingerprint,
+                "title": title,
+                "evidence_ref": clean_ref,
+                "issue_url": "",
+                "existing_issue_number": None,
+                "reason": f"create_failed: {err_msg}",
+                "manager_approved": True,
+                "approval_timestamp": clean_approval_ts,
+                "duplicate_check_confirmed": True,
+            },
+        )
+        return {
+            "status": "ERROR",
+            "code": "GH_CREATE_FAILED",
+            "message": f"gh issue create failed (exit {create_rc}): {err_msg}",
+            "fingerprint": fingerprint,
+            "title": title,
+        }
+
+    url_match = re.search(r"https://github\.com/\S+", create_out or "")
+    issue_url = url_match.group(0) if url_match else (create_out or "").strip()
+    _append_jsonl_secure(
+        project_root,
+        EXPORT_LOG_FILENAME,
+        {
+            "ts": now_iso,
+            "action": "created",
+            "retrospective_id": clean_retro_id,
+            "hq_repo": target_repo,
+            "downstream_project": clean_project,
+            "fingerprint": fingerprint,
+            "title": title,
+            "evidence_ref": clean_ref,
+            "issue_url": issue_url,
+            "existing_issue_number": None,
+            "reason": "created",
+            "manager_approved": True,
+            "approval_timestamp": clean_approval_ts,
+            "duplicate_check_confirmed": True,
+        },
+    )
+    return {
+        "status": "CREATED",
+        "code": "ISSUE_CREATED",
+        "message": f"Created HQ sensor issue: {issue_url}",
+        "hq_repo": target_repo,
+        "title": title,
+        "fingerprint": fingerprint,
+        "issue_url": issue_url,
+        "dedup_search_url": dedup_search_url,
+    }
+
+
+def format_export_result(result: Mapping[str, Any]) -> str:
+    """Render a deterministic string response for the MCP tool caller."""
+    status = str(result.get("status") or "ERROR")
+    code = str(result.get("code") or "")
+    message = str(result.get("message") or "")
+    lines = [f"[{status}] ({code}) {message}"]
+    if result.get("fingerprint"):
+        lines.append(f"Fingerprint: `{result['fingerprint']}`")
+    if result.get("title"):
+        lines.append(f"Title: `{result['title']}`")
+    if result.get("issue_url"):
+        lines.append(f"Issue URL: {result['issue_url']}")
+    if result.get("existing_issue_url"):
+        lines.append(f"Existing Issue: {result['existing_issue_url']}")
+    if result.get("dedup_search_url"):
+        lines.append(f"Dedup Search: {result['dedup_search_url']}")
+    if result.get("body_preview"):
+        lines.append("")
+        lines.append("--- Body Preview ---")
+        lines.append(str(result["body_preview"]))
+    return "\n".join(lines)
diff --git a/mcp-context-server/server.py b/mcp-context-server/server.py
index b0aec5f..165f4f2 100755
--- a/mcp-context-server/server.py
+++ b/mcp-context-server/server.py
@@ -169,6 +169,7 @@ from gitops import (
 from bundle import (
     _build_meta_content,
 )
+import friction_sensor


 mcp = FastMCP("CustomContext", host="127.0.0.1", port=8102)
@@ -1799,6 +1800,10 @@ def qa_transition(
                 recovered = backfill_started_from_git(workspace_root, dest)
                 if recovered:
                     stamp_task_header(dest, "Started", recovered)
+            # Capture a prior QA submission before the write-once stamp runs.
+            already_submitted = bool(
+                re.search(r"^\s*\*\*Submitted:\*\*", new_content_header, re.MULTILINE)
+            )
             stamp_task_header(dest, "Submitted")
         except Exception as e:
             return f"❌ Error writing header update to {dest}: {e}"
@@ -1849,6 +1854,22 @@ def qa_transition(
             dest.write_text(new_content_final, encoding="utf-8")
         except Exception as e:
             return f"❌ Error writing diff injection to {dest}: {e}"
+        # Fail-soft passive sensor: a re-entry into QA must never fail the transition.
+        if already_submitted:
+            try:
+                tid_match = re.match(r"^(\d+)-", task_name)
+                tid = tid_match.group(1) if tid_match else ""
+                friction_sensor.record_friction_event_data(
+                    workspace_root,
+                    category="rework_bounce",
+                    summary=f"Task {tid} re-entered QA after prior submission",
+                    evidence_ref=f"{expected_header}:1",
+                    task_id=tid,
+                    severity="med",
+                    source="qa_transition",
+                )
+            except Exception:
+                pass
         # Re-stage the task file after injection so final QA state is staged (header + diff)
         try:
             subprocess.run(
@@ -1962,6 +1983,14 @@ def commit_and_clean_task(
         )
         commit_hash = hash_proc.stdout.strip()

+        # Passive friction scan is fail-soft and must run before the raw diff is replaced.
+        try:
+            friction_sensor.scan_task_execution_log_for_friction(
+                Path(repo), path, source="commit_and_clean_task"
+            )
+        except Exception:
+            pass
+
         # 3. Read task file and replace raw diff with the hash reference
         if path.is_file():
             with open(path, "r", encoding="utf-8") as f:
@@ -2008,6 +2037,100 @@ def commit_and_clean_task(
         return f"❌ Error: {str(e)}"


+@_project_tool
+def record_friction_event(
+    category: str,
+    summary: str,
+    evidence_ref: str = "",
+    task_id: str = "",
+    severity: str = "med",
+    source: str = "hands",
+    details: dict | None = None,
+    project_root: str | None = None,
+) -> str:
+    """Record one scrubbed friction event under tasks/.sessions for the calling agent."""
+    try:
+        root = _explicit_project_root(project_root, "record_friction_event")
+        record = friction_sensor.record_friction_event_data(
+            root,
+            category=category,
+            summary=summary,
+            evidence_ref=evidence_ref,
+            task_id=task_id,
+            severity=severity,
+            source=source,
+            details=details,
+        )
+        return (
+            f"Recorded friction event {record['event_id']} "
+            f"with fingerprint {record['fingerprint']} at {record['ts']}."
+        )
+    except Exception as exc:
+        return f"Error recording friction event: {exc}"
+
+
+@_project_tool
+def build_retrospective_digest(
+    window_tasks: int = 7,
+    include_changelog: bool = True,
+    project_root: str | None = None,
+) -> str:
+    """Build a read-only retrospective digest for the calling agent. Does not modify prompts."""
+    try:
+        root = _explicit_project_root(project_root, "build_retrospective_digest")
+        digest = friction_sensor.build_retrospective_digest_data(
+            root,
+            window_tasks=window_tasks,
+            include_changelog=include_changelog,
+        )
+        return friction_sensor.format_retrospective_digest(digest)
+    except Exception as exc:
+        return f"Error building retrospective digest: {exc}"
+
+
+@_project_tool
+def export_hq_sensor_issue(
+    hq_repo: str = "",
+    downstream_project: str = "",
+    retrospective_id: str = "",
+    evidence_ref: str = "",
+    short_finding: str = "",
+    session_window: str = "",
+    downstream_version: str = "",
+    refinement_sketch: str = "",
+    expected_impact: str = "",
+    risk_level: str = "Med",
+    manager_approved: bool = False,
+    approval_timestamp: str = "",
+    duplicate_check_confirmed: bool = False,
+    dry_run: bool = True,
+    project_root: str | None = None,
+) -> str:
+    """Preview or export one Manager-gated HQ sensor issue. Defaults to dry_run."""
+    try:
+        root = _explicit_project_root(project_root, "export_hq_sensor_issue")
+        result = friction_sensor.export_hq_sensor_issue_data(
+            root,
+            hq_repo=hq_repo,
+            downstream_project=downstream_project,
+            retrospective_id=retrospective_id,
+            evidence_ref=evidence_ref,
+            short_finding=short_finding,
+            session_window=session_window,
+            downstream_version=downstream_version,
+            refinement_sketch=refinement_sketch,
+            expected_impact=expected_impact,
+            risk_level=risk_level,
+            manager_approved=manager_approved,
+            approval_timestamp=approval_timestamp,
+            duplicate_check_confirmed=duplicate_check_confirmed,
+            dry_run=dry_run,
+        )
+        return friction_sensor.format_export_result(result)
+    except Exception as exc:
+        return f"Error exporting HQ sensor issue: {exc}"
+
+
 # --- bundle_tasks helpers (module-level so tests can import them directly;
 # the bundle_tasks MCP tool below calls these globals; logic is verbatim from
 # the retired scripts/bundle-tasks.py, self-contained since Task 110/155) ---
diff --git a/prompts/DECISIONS.md b/prompts/DECISIONS.md
index 97cfd55..7e76746 100644
--- a/prompts/DECISIONS.md
+++ b/prompts/DECISIONS.md
@@ -38,3 +38,12 @@
 - **Rollback:** Restore the previous fragment, executor, skill, and conventions sources, regenerate prompts and harnesses at `9.104.2`, and re-run the sync checks.

 <!-- provenance: tasks/in-progress/510-prompt-and-executor-upgrades-v9-105-0.md -->
+
+## [2026-12-27] ADR-006: Passive friction scan and workspace HQ export (`v9.106.0`)
+
+- **Context:** The self-improvement protocol scanned closed tasks and changelog lines only, and the HQ export recipe wrote `--body-file` under `/tmp`.
+- **Decision:** Bump `<system_version>` to `9.106.0`. Add the passive friction log and opt-in `build_retrospective_digest` to the evidence scan, keep the single governed HQ slug in fragment 21, state the 2-per-retrospective and rolling 7-day UTC caps against `tasks/.sessions/hq-sensor-exports.jsonl`, and replace the `/tmp` body file with a workspace path under `tasks/.sessions/`. `export_hq_sensor_issue` automates dry-run, dedup, caps, approval gates, and cleanup.
+- **Consequences:** Retrospectives can use durable sensor signals, and HQ export stays inside the workspace with Manager gates intact.
+- **Rollback:** Restore fragment 21 and `01-system_version.md` to `9.105.0`, then regenerate prompts and harnesses.
+
+<!-- provenance: tasks/in-progress/512-passive-friction-sensor-and-hq-exporter.md -->
diff --git a/prompts/README.md b/prompts/README.md
index e0e0e7b..064fe50 100644
--- a/prompts/README.md
+++ b/prompts/README.md
@@ -152,9 +152,9 @@ assembler to a temp path and compares the result to the committed
 `system-prompt.md`. Run it before any commit to confirm the fragments (the
 true source of truth) and the generated file are in sync.

-## Current Prompt Contract (`v9.105.0`)
+## Current Prompt Contract (`v9.106.0`)

-Shipped `<system_version>` is `9.105.0`. Grounded Phase 1.5 brainstorming emits the winning option's Step 3 Markdown Blueprint in the same turn, then pauses once at Step 4. If codebase context is absent, the Brain still halts for Discovery first.
+Shipped `<system_version>` is `9.106.0`. Grounded Phase 1.5 brainstorming emits the winning option's Step 3 Markdown Blueprint in the same turn, then pauses once at Step 4. If codebase context is absent, the Brain still halts for Discovery first. Self-improvement scans may also read `tasks/.sessions/friction-sensors.jsonl` and call `build_retrospective_digest` after an explicit retrospective trigger.

 Step 0.7 voice-to-text normalization strips fillers, hesitations, and false starts, resolves mid-sentence backtracking, and restores canonical English technical tokens in backticks before translation. Non-English, mixed-language, and voice-dictated input stays always-English and loads `prompt-refactor`, except standalone English approval literals.

diff --git a/prompts/fragments/01-system_version.md b/prompts/fragments/01-system_version.md
index 3d13dbe..0ce9481 100644
--- a/prompts/fragments/01-system_version.md
+++ b/prompts/fragments/01-system_version.md
@@ -1 +1 @@
-<system_version>9.105.0</system_version>
+<system_version>9.106.0</system_version>
diff --git a/prompts/fragments/21-self_improvement_protocol.md b/prompts/fragments/21-self_improvement_protocol.md
index fba3ce4..9c8b45b 100644
--- a/prompts/fragments/21-self_improvement_protocol.md
+++ b/prompts/fragments/21-self_improvement_protocol.md
@@ -23,6 +23,7 @@ Upon activation, the Orchestrator scans the current session window:
 1. **Recent Completed Tasks:** The last 5–7 closed tasks in `tasks/completed/*.md` (or the scope of the active goal).
 2. **Changelog History:** Recent entries in `CHANGELOG.md` to identify fix/revert cycles.
 3. **Execution Friction:** Past task execution logs, adversarial QA rejections, or repeated Manager clarification halts.
+4. **Passive Friction Log:** Read-only signals in `tasks/.sessions/friction-sensors.jsonl`, plus the opt-in `custom_context` `build_retrospective_digest` tool. This scan still runs ONLY when the Manager issues `reflect`, `self-improve`, or `run retrospective`.

 Every observation MUST be grounded in a verifiable file artifact (`tasks/completed/XXX.md:line` or `CHANGELOG.md:entry`). Speculative or unsubstantiated generalizations are strictly forbidden.

@@ -55,7 +56,7 @@ The one and only HQ repository slug is `mokhtarabadi/cognitive-lead-hq`. It live

 ### Export Gate (downstream Manager approval required)

-A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 export per 7 days per project, enforced against the local export log below.
+A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 exporting retrospective batch per rolling 7-day UTC window per project, enforced against `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Issue Template (required fields, no bare reports)

@@ -66,8 +67,9 @@ Title: `[sensor:{downstream-project}] {fingerprint} {short finding}`. Body MUST
 1. Build a fingerprint from `file:line` + finding hash.
 2. Search open HQ issues first: `gh issue list --repo mokhtarabadi/cognitive-lead-hq --state open --search "{fingerprint}" --json number,title` (downstream Hands loads the `github` skill for `gh` calls). Note: `--search` is token-based with index delay, so a no-match is provisional — the downstream Manager confirms no duplicate exists before create.
 3. Open match found → skip creation, link the existing issue in the local report.
-4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file /tmp/hq-sensor-issue.md` (`--body-file` only, never inline `--body`, per `docs/conventions.md`).
+4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file tasks/.sessions/.tmp-hq-sensor-<fingerprint>.md` (`--body-file` only, never inline `--body`; workspace-local temp file inside the current workspace per `docs/conventions.md`, removed after command completion).
 5. Log every create AND skip locally with timestamp (append-only export log).
+6. `export_hq_sensor_issue` automates dry-run preview, open-issue dedup, rate caps, Manager approval plus duplicate confirmation gates, workspace `--body-file` cleanup, and append-only logging to `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Auth Boundary (read-only HQ access)

diff --git a/skill-templates/DECISIONS.md b/skill-templates/DECISIONS.md
index ef1247b..5e3c60a 100644
--- a/skill-templates/DECISIONS.md
+++ b/skill-templates/DECISIONS.md
@@ -97,3 +97,12 @@
 - **Rollback:** Restore the dual-mode sentences and the previous `find ... | grep` ID command, then rebuild harness skill copies.

 <!-- provenance: tasks/in-progress/511-tri-mode-relay-executor-skills-and-llm-txt-sync.md -->
+
+## [2026-12-27] ADR-013: Opt-in retrospective digest in the archive template
+
+- **Context:** Milestone archive runs had no portable reminder that a retrospective digest exists, and an unguarded export would violate Manager approval.
+- **Decision:** After Memory Validation, archive Step 6b may offer `build_retrospective_digest` only if the Manager asks for a retrospective. The template never modifies files or calls `export_hq_sensor_issue` with `dry_run=False` without explicit Manager approval. No HQ repository slug and no harness literals are added. The skill count stays 27.
+- **Consequences:** Downstream archive runs can surface a read-only digest without creating a 28th skill or filing issues autonomously.
+- **Rollback:** Remove Step 6b from `skill-templates/kanban-lifecycle/templates/04-archive.md` and rebuild harness skill copies.
+
+<!-- provenance: tasks/in-progress/512-passive-friction-sensor-and-hq-exporter.md -->
diff --git a/skill-templates/README.md b/skill-templates/README.md
index e3bfa7a..a51de1d 100644
--- a/skill-templates/README.md
+++ b/skill-templates/README.md
@@ -17,6 +17,7 @@ Project-agnostic skill template catalog: source of truth copied into `.opencode/
 - Portable-core split is test-enforced for versioning and Brain orchestration: harness identifiers and HQ repository paths belong only in the labeled optional profile or deployed-contract wording.
 - Tri-mode awareness: `code-search`, task generation, the governance audit, and `brain-orchestration` branch on `.opencode/cognitive-mode.json`. Manual mode returns a saved report path and fenced QA/review prompts to the Manager; automatic or relay mode feeds `brain_turn(context_paths=[...])`. Manual-mode locks stay intact.
 - Kanban ID discovery uses basename-anchored `find ... -exec basename {} \;` so directory names cannot mint false numeric IDs.
+- Archive template Step 6b may offer `build_retrospective_digest` only when the Manager asks for a retrospective, and never exports an HQ issue without explicit Manager approval. The portable catalog stays at 27 skills.
 - `prompt-refactor` emits a private-deliberation `<justification>` block and never the banned reasoning-extraction tag.
 - `prompt-refactor` also normalizes voice-to-text and mixed-language input before translation: strip disfluencies, resolve backtracking, restore canonical English technical tokens, stay always-English, and keep HQ repository paths out of the portable template. Standalone English approval literals bypass refactoring unmodified.
 - `openui` stays under the 23,000-byte Antigravity ceiling, keeps the HQ Chat Boundary, and documents a Visual Composition Playbook for on-demand chat previews only.
diff --git a/skill-templates/kanban-lifecycle/templates/04-archive.md b/skill-templates/kanban-lifecycle/templates/04-archive.md
index 55db644..faf4427 100644
--- a/skill-templates/kanban-lifecycle/templates/04-archive.md
+++ b/skill-templates/kanban-lifecycle/templates/04-archive.md
@@ -84,6 +84,8 @@ _Note: For untracked task files, use the supported native file-management operat
    e. Output a `## Stale Memory Report` listing all flagged memories with their namespace, key, and reason for flagging.
    f. Wait for Manager approval before calling `delete_memory` on any flagged entry. NEVER auto-delete memories without explicit Manager confirmation.

+6b. **Optional Retrospective Digest (Opt-In):** At milestone completion the agent may offer to run `build_retrospective_digest` if the Manager asks for a retrospective. Present the read-only digest. Never modify files, and never call `export_hq_sensor_issue` with `dry_run=False`, without explicit Manager approval of that finding row and confirmation of the duplicate check.
+
 7. **Stage the new summary and moved files**:

 Call `custom_context_stage_and_inject_diff` with the active task file and an explicit `modified_files` list containing the generated milestone summary and every moved task-file path. Do not run `git add` directly.
diff --git a/system-prompt.manual.md b/system-prompt.manual.md
index 14e735a..c6fd0b9 100644
--- a/system-prompt.manual.md
+++ b/system-prompt.manual.md
@@ -1,4 +1,4 @@
-<system_version>9.105.0</system_version>
+<system_version>9.106.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -734,6 +734,7 @@ Upon activation, the Orchestrator scans the current session window:
 1. **Recent Completed Tasks:** The last 5–7 closed tasks in `tasks/completed/*.md` (or the scope of the active goal).
 2. **Changelog History:** Recent entries in `CHANGELOG.md` to identify fix/revert cycles.
 3. **Execution Friction:** Past task execution logs, adversarial QA rejections, or repeated Manager clarification halts.
+4. **Passive Friction Log:** Read-only signals in `tasks/.sessions/friction-sensors.jsonl`, plus the opt-in `custom_context` `build_retrospective_digest` tool. This scan still runs ONLY when the Manager issues `reflect`, `self-improve`, or `run retrospective`.

 Every observation MUST be grounded in a verifiable file artifact (`tasks/completed/XXX.md:line` or `CHANGELOG.md:entry`). Speculative or unsubstantiated generalizations are strictly forbidden.

@@ -766,7 +767,7 @@ The one and only HQ repository slug is `mokhtarabadi/cognitive-lead-hq`. It live

 ### Export Gate (downstream Manager approval required)

-A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 export per 7 days per project, enforced against the local export log below.
+A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 exporting retrospective batch per rolling 7-day UTC window per project, enforced against `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Issue Template (required fields, no bare reports)

@@ -777,8 +778,9 @@ Title: `[sensor:{downstream-project}] {fingerprint} {short finding}`. Body MUST
 1. Build a fingerprint from `file:line` + finding hash.
 2. Search open HQ issues first: `gh issue list --repo mokhtarabadi/cognitive-lead-hq --state open --search "{fingerprint}" --json number,title` (downstream Hands loads the `github` skill for `gh` calls). Note: `--search` is token-based with index delay, so a no-match is provisional — the downstream Manager confirms no duplicate exists before create.
 3. Open match found → skip creation, link the existing issue in the local report.
-4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file /tmp/hq-sensor-issue.md` (`--body-file` only, never inline `--body`, per `docs/conventions.md`).
+4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file tasks/.sessions/.tmp-hq-sensor-<fingerprint>.md` (`--body-file` only, never inline `--body`; workspace-local temp file inside the current workspace per `docs/conventions.md`, removed after command completion).
 5. Log every create AND skip locally with timestamp (append-only export log).
+6. `export_hq_sensor_issue` automates dry-run preview, open-issue dedup, rate caps, Manager approval plus duplicate confirmation gates, workspace `--body-file` cleanup, and append-only logging to `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Auth Boundary (read-only HQ access)

diff --git a/system-prompt.md b/system-prompt.md
index fd05ec9..741b7ed 100644
--- a/system-prompt.md
+++ b/system-prompt.md
@@ -1,4 +1,4 @@
-<system_version>9.105.0</system_version>
+<system_version>9.106.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -755,6 +755,7 @@ Upon activation, the Orchestrator scans the current session window:
 1. **Recent Completed Tasks:** The last 5–7 closed tasks in `tasks/completed/*.md` (or the scope of the active goal).
 2. **Changelog History:** Recent entries in `CHANGELOG.md` to identify fix/revert cycles.
 3. **Execution Friction:** Past task execution logs, adversarial QA rejections, or repeated Manager clarification halts.
+4. **Passive Friction Log:** Read-only signals in `tasks/.sessions/friction-sensors.jsonl`, plus the opt-in `custom_context` `build_retrospective_digest` tool. This scan still runs ONLY when the Manager issues `reflect`, `self-improve`, or `run retrospective`.

 Every observation MUST be grounded in a verifiable file artifact (`tasks/completed/XXX.md:line` or `CHANGELOG.md:entry`). Speculative or unsubstantiated generalizations are strictly forbidden.

@@ -787,7 +788,7 @@ The one and only HQ repository slug is `mokhtarabadi/cognitive-lead-hq`. It live

 ### Export Gate (downstream Manager approval required)

-A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 export per 7 days per project, enforced against the local export log below.
+A finding becomes an HQ issue ONLY after the downstream Manager approves that finding row. Auto-file without a gate is spam and is forbidden. Caps: at most 2 exported issues per retrospective, at most 1 exporting retrospective batch per rolling 7-day UTC window per project, enforced against `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Issue Template (required fields, no bare reports)

@@ -798,8 +799,9 @@ Title: `[sensor:{downstream-project}] {fingerprint} {short finding}`. Body MUST
 1. Build a fingerprint from `file:line` + finding hash.
 2. Search open HQ issues first: `gh issue list --repo mokhtarabadi/cognitive-lead-hq --state open --search "{fingerprint}" --json number,title` (downstream Hands loads the `github` skill for `gh` calls). Note: `--search` is token-based with index delay, so a no-match is provisional — the downstream Manager confirms no duplicate exists before create.
 3. Open match found → skip creation, link the existing issue in the local report.
-4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file /tmp/hq-sensor-issue.md` (`--body-file` only, never inline `--body`, per `docs/conventions.md`).
+4. No match → check the rate cap in the local export log → create with `gh issue create --repo mokhtarabadi/cognitive-lead-hq --title "{title}" --body-file tasks/.sessions/.tmp-hq-sensor-<fingerprint>.md` (`--body-file` only, never inline `--body`; workspace-local temp file inside the current workspace per `docs/conventions.md`, removed after command completion).
 5. Log every create AND skip locally with timestamp (append-only export log).
+6. `export_hq_sensor_issue` automates dry-run preview, open-issue dedup, rate caps, Manager approval plus duplicate confirmation gates, workspace `--body-file` cleanup, and append-only logging to `tasks/.sessions/hq-sensor-exports.jsonl`.

 ### Auth Boundary (read-only HQ access)

diff --git a/tests/DECISIONS.md b/tests/DECISIONS.md
index 450f66a..385a8c8 100644
--- a/tests/DECISIONS.md
+++ b/tests/DECISIONS.md
@@ -95,3 +95,12 @@
 - **Rollback:** Remove the new test functions and restore the previous dual-mode assertions.

 <!-- provenance: tasks/in-progress/511-tri-mode-relay-executor-skills-and-llm-txt-sync.md -->
+
+## [2026-12-27] ADR-013: Pin friction sensor, 19-tool registry, and 9.106.0 version contracts
+
+- **Context:** The new sensor, digest, and export tools plus the version bump could drift from prompt fragments, executor copies, and the install runbook without a blocking offline gate.
+- **Decision:** Add `tests/test_friction_sensor.py` for the 4-category sensor matrix and fail-soft hooks. Pin the CustomContext registry at 19 tools. Update live version assertions to `9.106.0`. Add a prompt-sync contract for friction logs, digest/export tools, workspace `--body-file`, and forbidden executor tokens. Keep the single-governed HQ slug scan outside fragment 21.
+- **Consequences:** A regression that leaks the HQ slug into consumer modules, restores `/tmp` body files, or ships a stale version pin fails offline.
+- **Rollback:** Remove the new sensor suite and contract assertions, then restore the previous version pins and 16-tool registry.
+
+<!-- provenance: tasks/in-progress/512-passive-friction-sensor-and-hq-exporter.md -->
diff --git a/tests/README.md b/tests/README.md
index d8105bb..0a894cd 100644
--- a/tests/README.md
+++ b/tests/README.md
@@ -19,6 +19,7 @@ Offline-only verification suite for the HQ platform: Brain Bridge turns, capabil
 - `test_stage_prompts.py` — Stage routing, runtime freshness fallback, assembler freshness gate, and release ordering.
 - `test_session_lifecycle.py` / `test_loop_guard.py` — Session ledger lifecycle and spin-guard hashing.
 - `test_mcp_servers.py` / `test_skill_registry.py` / `test_input_validation_pipeline.py` — Server contracts, registry, input pipeline.
+- `test_friction_sensor.py` — Offline friction recording, digest aggregation, Manager-gated export, and fail-soft QA/commit/relay hooks.
 - `test_litellm_double.py` — the shared offline LiteLLM double every Brain suite scripts through.
 - `golden/` — Golden fixtures for deterministic comparisons.

@@ -31,7 +32,7 @@ Offline tests must own every path they write. Use the pytest `tmp_path` fixture
 - Offline only: live LLM HTTP paths are never touched in tests.
 - Prompt-sync tests are blocking gates; a drifted `system-prompt.md` must fail.
 - Prompt-sync also pins same-turn brainstorm Blueprint continuity, voice-normalization portability, always-English executor copies, and the bounded semantic emoji policy.
-- Prompt-sync and the LLM.txt suite pin tri-mode relay wording, the `9.105.0` install citation, and relay cutover checks.
+- Prompt-sync and the LLM.txt suite pin tri-mode relay wording, the `9.106.0` install citation, relay cutover checks, the 19-tool registry, and the single-governed HQ slug guard.
 - The retired OpenChamber render surface is pinned by absence: prompt-sync and tool-catalog tests fail if any `openchamber_*` tool name or the old render contract returns to a live prompt, agent, or docs surface.
 - Golden files are versioned truth; update them only with the behavior change that justifies the diff.
 - The zen-bridge suite replaces the upstream with a fake response object, so it never spends gateway quota.
diff --git a/tests/test_friction_sensor.py b/tests/test_friction_sensor.py
new file mode 100644
index 0000000..2b52859
--- /dev/null
+++ b/tests/test_friction_sensor.py
@@ -0,0 +1,935 @@
+"""Offline tests for the passive friction sensor, digest, and HQ exporter."""
+
+from __future__ import annotations
+
+import json
+import os
+import stat
+import sys
+from datetime import datetime, timedelta, timezone
+from pathlib import Path
+
+import pytest
+
+REPO_ROOT = Path(__file__).resolve().parents[1]
+sys.path.insert(0, str(REPO_ROOT / "mcp-context-server"))
+
+import friction_sensor as fs  # noqa: E402
+
+
+SECRETS = (
+    "bv_tok_secret123456",
+    "ghp_abcdefghijklmnopqrstuvwxyz123456",
+    "Bearer supersecrettoken999",
+)
+FIXED_TS = datetime(2026, 12, 27, 10, 0, 0, tzinfo=timezone.utc)
+APPROVAL_TS = "2026-12-27T10:00:00Z"
+
+
+class _Clock:
+    """Injectable UTC clock for deterministic sensor tests."""
+
+    def __init__(self, when: datetime) -> None:
+        self.when = when
+
+    def __call__(self) -> datetime:
+        return self.when
+
+    def advance(self, **delta: float) -> None:
+        self.when = self.when + timedelta(**delta)
+
+
+class _GhRunner:
+    """Offline GitHub CLI fake that records argv and inspects --body-file."""
+
+    def __init__(
+        self,
+        *,
+        list_payload: str = "[]",
+        list_rc: int = 0,
+        create_rc: int = 0,
+        create_out: str = "https://github.com/owner/target/issues/7\n",
+        create_err: str = "",
+    ) -> None:
+        self.calls: list[tuple[list[str], Path, float]] = []
+        self.list_payload = list_payload
+        self.list_rc = list_rc
+        self.create_rc = create_rc
+        self.create_out = create_out
+        self.create_err = create_err
+        self.body_text = ""
+        self.body_mode = 0
+        self.body_rel = ""
+
+    def __call__(self, argv, cwd: Path, timeout: float) -> tuple[int, str, str]:
+        args = list(argv)
+        self.calls.append((args, Path(cwd), timeout))
+        if args[:3] == ["gh", "issue", "list"]:
+            return self.list_rc, self.list_payload, ""
+        if args[:3] == ["gh", "issue", "create"]:
+            rel = args[args.index("--body-file") + 1]
+            body_path = Path(cwd) / rel
+            self.body_rel = rel
+            self.body_text = body_path.read_text(encoding="utf-8")
+            self.body_mode = stat.S_IMODE(body_path.stat().st_mode)
+            return self.create_rc, self.create_out, self.create_err
+        raise AssertionError(f"unexpected gh argv: {args}")
+
+    def create_calls(self) -> list[list[str]]:
+        return [call[0] for call in self.calls if call[0][:3] == ["gh", "issue", "create"]]
+
+
+def _export_kwargs(**overrides):
+    payload = {
+        "hq_repo": "owner/target",
+        "downstream_project": "demo-app",
+        "retrospective_id": "retro_1",
+        "evidence_ref": "tasks/completed/1-demo.md:12",
+        "short_finding": "QA rejection recurred during audit",
+        "session_window": "Tasks 1 to 2",
+        "downstream_version": "1.0.0",
+        "refinement_sketch": "Before: silent bounce. After: record rework.",
+        "expected_impact": "Fewer repeated QA bounces",
+        "risk_level": "Med",
+        "manager_approved": True,
+        "approval_timestamp": APPROVAL_TS,
+        "duplicate_check_confirmed": True,
+        "dry_run": False,
+        "env": {},
+    }
+    payload.update(overrides)
+    return payload
+
+
+def test_record_friction_event_happy_redaction_and_permissions(tmp_path: Path) -> None:
+    clock = _Clock(FIXED_TS)
+    long_summary = (
+        "Relay paused with "
+        + " ".join(SECRETS)
+        + " "
+        + ("x" * 400)
+    )
+    record = fs.record_friction_event_data(
+        tmp_path,
+        category="relay_pause",
+        summary=long_summary,
+        evidence_ref="tasks/completed/1-demo.md:4",
+        task_id="1",
+        severity="high",
+        source="hands",
+        details={"note": SECRETS[0]},
+        clock=clock,
+    )
+    log_path = tmp_path / "tasks" / ".sessions" / "friction-sensors.jsonl"
+    assert log_path.is_file()
+    assert stat.S_IMODE(log_path.stat().st_mode) == 0o600
+    assert record["ts"] == "2026-12-27T10:00:00Z"
+    assert record["fingerprint"].startswith("fp_")
+    assert len(record["fingerprint"]) == 15
+    int(record["fingerprint"][3:], 16)
+    assert len(record["summary"]) <= 280
+    stored = log_path.read_text(encoding="utf-8")
+    for secret in ("bv_tok_secret123456", "ghp_abcdefghijklmnopqrstuvwxyz123456", "supersecrettoken999"):
+        assert secret not in stored
+        assert secret not in record["summary"]
+    assert "[REDACTED]" in stored
+
+
+def test_record_friction_event_rejects_invalid_inputs_and_symlink_escape(tmp_path: Path) -> None:
+    with pytest.raises(ValueError):
+        fs.record_friction_event_data(tmp_path, category="not-a-category", summary="ok")
+    with pytest.raises(ValueError):
+        fs.record_friction_event_data(
+            tmp_path, category="tool_error", summary="ok", severity="critical"
+        )
+    with pytest.raises(ValueError):
+        fs.record_friction_event_data(tmp_path, category="tool_error", summary="   ")
+
+    outside = tmp_path / "outside"
+    outside.mkdir()
+    sessions_link_root = tmp_path / "link-sessions"
+    (sessions_link_root / "tasks").mkdir(parents=True)
+    os.symlink(outside, sessions_link_root / "tasks" / ".sessions")
+    with pytest.raises(PermissionError):
+        fs.record_friction_event_data(
+            sessions_link_root, category="tool_error", summary="should not write"
+        )
+    assert list(outside.iterdir()) == []
+
+    file_link_root = tmp_path / "link-file"
+    sessions = file_link_root / "tasks" / ".sessions"
+    sessions.mkdir(parents=True)
+    escaped = outside / "escaped.jsonl"
+    os.symlink(escaped, sessions / "friction-sensors.jsonl")
+    with pytest.raises(PermissionError):
+        fs.record_friction_event_data(
+            file_link_root, category="tool_error", summary="should not write"
+        )
+    assert not escaped.exists()
+
+
+def test_build_retrospective_digest_aggregates_caps_7_and_skips_corrupt_lines(
+    tmp_path: Path,
+) -> None:
+    sessions = tmp_path / "tasks" / ".sessions"
+    sessions.mkdir(parents=True)
+    lines = []
+    categories = [
+        "qa_rejection",
+        "review_rejection",
+        "rework_bounce",
+        "rule_violation",
+        "relay_pause",
+        "relay_timeout",
+        "ack_warning",
+        "clarification_halt",
+        "tool_error",
+    ]
+    for index, category in enumerate(categories, start=1):
+        lines.append(
+            json.dumps(
+                {
+                    "ts": f"2026-12-27T10:0{index}:00Z",
+                    "category": category,
+                    "severity": "high" if index < 4 else "med",
+                    "source": "hands",
+                    "task_id": str(index),
+                    "evidence_ref": f"tasks/completed/{index}-demo.md:{index}",
+                    "summary": f"Distinct friction group {index}",
+                    "fingerprint": f"fp_{index:012x}"[-15:],
+                }
+            )
+        )
+    lines.insert(3, "{not-json")
+    (sessions / "friction-sensors.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
+
+    completed = tmp_path / "tasks" / "completed"
+    completed.mkdir(parents=True)
+    (completed / "21-pre-diff.md").write_text(
+        "# Task 21\n\nVERDICT: QA_REJECTED\n\n<!-- BEGIN_GIT_DIFF -->\nclean\n<!-- END_GIT_DIFF -->\n",
+        encoding="utf-8",
+    )
+    (completed / "22-diff-only.md").write_text(
+        "# Task 22\n\nNo rejection above the marker.\n\n<!-- BEGIN_GIT_DIFF -->\nVERDICT: QA_REJECTED\n<!-- END_GIT_DIFF -->\n",
+        encoding="utf-8",
+    )
+    (tmp_path / "CHANGELOG.md").write_text(
+        "# Changelog\n\n- fix: repaired a repeated workflow bounce\n",
+        encoding="utf-8",
+    )
+
+    digest = fs.build_retrospective_digest_data(
+        tmp_path, window_tasks=7, include_changelog=True, clock=_Clock(FIXED_TS)
+    )
+    assert digest["corrupt_lines_skipped"] == 1
+    assert len(digest["findings"]) <= 7
+    cited = [
+        row
+        for row in digest["findings"]
+        if row["evidence_ref"] == "tasks/completed/21-pre-diff.md:3"
+    ]
+    assert cited, digest["findings"]
+    assert all(
+        row["evidence_ref"] != "tasks/completed/22-diff-only.md:7" for row in digest["findings"]
+    )
+    assert all("22-diff-only" not in row["evidence_ref"] for row in digest["findings"])
+    hints = {row["scope_hint"] for row in digest["findings"]}
+    assert "systemic_candidate" in hints
+    assert "local" in hints
+    cap = digest["export_cap_status"]
+    assert cap["batches_in_last_7d"] == 0
+    assert cap["remaining_batches_7d"] == 1
+    assert cap["max_issues_per_retro"] == 2
+
+
+def test_export_hq_sensor_issue_gates_dedup_caps_and_workspace_body_file(
+    tmp_path: Path,
+) -> None:
+    clock = _Clock(FIXED_TS)
+    source = (REPO_ROOT / "mcp-context-server" / "friction_sensor.py").read_text(encoding="utf-8")
+    governed = "mokhtarabadi/" + "cognitive-lead-hq"
+    assert governed not in source
+
+    missing = fs.export_hq_sensor_issue_data(
+        tmp_path, **_export_kwargs(hq_repo="", dry_run=False), clock=clock, gh_runner=_GhRunner()
+    )
+    assert missing["code"] == "HQ_REPO_REQUIRED"
+    flag_runner = _GhRunner()
+    flag_like = fs.export_hq_sensor_issue_data(
+        tmp_path,
+        **_export_kwargs(hq_repo="--help/repo", dry_run=False),
+        clock=clock,
+        gh_runner=flag_runner,
+    )
+    assert flag_like["status"] == "INVALID_PAYLOAD"
+    assert flag_like["code"] == "HQ_REPO_REQUIRED"
+    assert flag_runner.calls == []
+    hidden_runner = _GhRunner()
+    hidden = fs.export_hq_sensor_issue_data(
+        tmp_path,
+        **_export_kwargs(hq_repo=".hidden/repo", dry_run=False),
+        clock=clock,
+        gh_runner=hidden_runner,
+    )
+    assert hidden["status"] == "INVALID_PAYLOAD"
+    assert hidden["code"] == "HQ_REPO_REQUIRED"
+    assert hidden_runner.calls == []
+    env_runner = _GhRunner()
+    env_dry = fs.export_hq_sensor_issue_data(
+        tmp_path,
+        **_export_kwargs(
+            hq_repo="",
+            dry_run=True,
+            manager_approved=False,
+            duplicate_check_confirmed=False,
+            env={"CL_HQ_REPO": "owner/env-target"},
+        ),
+        clock=clock,
+        gh_runner=env_runner,
+    )
+    assert env_dry["hq_repo"] == "owner/env-target"
+    assert env_dry["status"] == "DRY_RUN_READY"
+    assert env_runner.create_calls() == []
+    traversal_runner = _GhRunner()
+    traversal = fs.export_hq_sensor_issue_data(
+        tmp_path,
+        **_export_kwargs(hq_repo="../bad/repo", dry_run=False),
+        clock=clock,
+        gh_runner=traversal_runner,
+    )
+    assert traversal["status"] == "INVALID_PAYLOAD"
+    assert traversal_runner.calls == []
+
+    bare_runner = _GhRunner()
+    bare = fs.export_hq_sensor_issue_data(
+        tmp_path,
+        **_export_kwargs(evidence_ref="no-line-number"),
+        clock=clock,
+        gh_runner=bare_runner,
+    )
+    assert bare["code"] == "INVALID_PAYLOAD" or bare["status"] == "INVALID_PAYLOAD"
+    empty_sketch = fs.export_hq_sensor_issue_data(
+        tmp_path,
+        **_export_kwargs(refinement_sketch=""),
+        clock=clock,
+        gh_runner=bare_runner,
+    )
+    assert empty_sketch["status"] == "INVALID_PAYLOAD"
+    bad_risk = fs.export_hq_sensor_issue_data(
+        tmp_path,
+        **_export_kwargs(risk_level="Critical"),
+        clock=clock,
+        gh_runner=bare_runner,
+    )
+    assert bad_risk["status"] == "INVALID_PAYLOAD"
+    assert bare_runner.calls == []
+
+    unapproved_runner = _GhRunner()
+    unapproved = fs.export_hq_sensor_issue_data(
+        tmp_path,
+        **_export_kwargs(manager_approved=False, approval_timestamp="", dry_run=False),
+        clock=clock,
+        gh_runner=unapproved_runner,
+    )
+    assert unapproved["code"] == "MANAGER_APPROVAL_REQUIRED"
+    assert unapproved_runner.create_calls() == []
+
+    dry_runner = _GhRunner()
+    dry = fs.export_hq_sensor_issue_data(
+        tmp_path,
+        **_export_kwargs(dry_run=True, manager_approved=False, duplicate_check_confirmed=False),
+        clock=clock,
+        gh_runner=dry_runner,
+    )
+    assert dry["status"] == "DRY_RUN_READY"
+    assert dry["title"].startswith("[sensor:demo-app] fp_")
+    assert "github.com/owner/target/issues?q=" in dry["dedup_search_url"]
+    for heading in (
+        "## 1. Root-Cause Evidence",
+        "## 2. Session Window & Downstream Version",
+        "## 3. Proposed Refinement (Before -> After)",
+        "## 4. Expected Impact & Risk Level",
+        "## 5. Dedup Verification & Downstream Manager Approval",
+    ):
+        assert heading in dry["body_preview"]
+    assert dry_runner.calls[0][0] == [
+        "gh",
+        "issue",
+        "list",
+        "--repo",
+        "owner/target",
+        "--state",
+        "open",
+        "--search",
+        dry["fingerprint"],
+        "--json",
+        "number,title",
+    ]
+    assert dry_runner.create_calls() == []
+    export_log = tmp_path / "tasks" / ".sessions" / "hq-sensor-exports.jsonl"
+    assert not export_log.exists()
+
+    fingerprint = dry["fingerprint"]
+    dup_runner = _GhRunner(
+        list_payload=json.dumps(
+            [{"number": 42, "title": f"[sensor:demo-app] {fingerprint} finding"}]
+        )
+    )
+    duplicate = fs.export_hq_sensor_issue_data(
+        tmp_path, **_export_kwargs(dry_run=False), clock=clock, gh_runner=dup_runner
+    )
+    assert duplicate["status"] == "SKIPPED_DUPLICATE"
+    assert dup_runner.create_calls() == []
+    logged = json.loads(export_log.read_text(encoding="utf-8").splitlines()[-1])
+    assert logged["action"] == "skipped_duplicate"
+    assert logged["existing_issue_number"] == 42
+
+    confirm_runner = _GhRunner()
+    unconfirmed = fs.export_hq_sensor_issue_data(
+        tmp_path,
+        **_export_kwargs(duplicate_check_confirmed=False, dry_run=False),
+        clock=clock,
+        gh_runner=confirm_runner,
+    )
+    assert unconfirmed["code"] == "DUPLICATE_CONFIRMATION_REQUIRED"
+    assert confirm_runner.create_calls() == []
+
+    create_runner = _GhRunner()
+    created = fs.export_hq_sensor_issue_data(
+        tmp_path,
+        **_export_kwargs(
+            evidence_ref="tasks/completed/3-demo.md:8",
+            short_finding="First approved sensor finding",
+        ),
+        clock=clock,
+        gh_runner=create_runner,
+    )
+    assert created["status"] == "CREATED"
+    create_argv = create_runner.create_calls()[0]
+    assert "--body" not in create_argv
+    assert "--body-file" in create_argv
+    assert create_runner.body_rel.startswith("tasks/.sessions/")
+    assert create_runner.body_mode == 0o600
+    assert "## 1. Root-Cause Evidence" in create_runner.body_text
+    assert "## 5. Dedup Verification & Downstream Manager Approval" in create_runner.body_text
+    assert not (tmp_path / create_runner.body_rel).exists()
+    created_log = json.loads(export_log.read_text(encoding="utf-8").splitlines()[-1])
+    assert created_log["action"] == "created"
+    assert created_log["issue_url"].startswith("https://github.com/")
+
+    second_runner = _GhRunner(create_out="https://github.com/owner/target/issues/8\n")
+    second = fs.export_hq_sensor_issue_data(
+        tmp_path,
+        **_export_kwargs(
+            evidence_ref="tasks/completed/4-demo.md:9",
+            short_finding="Second approved sensor finding",
+        ),
+        clock=clock,
+        gh_runner=second_runner,
+    )
+    assert second["status"] == "CREATED"
+    third_runner = _GhRunner()
+    third = fs.export_hq_sensor_issue_data(
+        tmp_path,
+        **_export_kwargs(
+            evidence_ref="tasks/completed/5-demo.md:10",
+            short_finding="Third approved sensor finding",
+        ),
+        clock=clock,
+        gh_runner=third_runner,
+    )
+    assert third["code"] == "RETRO_CAP_REACHED"
+    assert third_runner.create_calls() == []
+    cap_log = json.loads(export_log.read_text(encoding="utf-8").splitlines()[-1])
+    assert cap_log["action"] == "skipped_rate_cap"
+
+    clock.advance(days=6, hours=23, minutes=59)
+    window_runner = _GhRunner()
+    blocked = fs.export_hq_sensor_issue_data(
+        tmp_path,
+        **_export_kwargs(
+            retrospective_id="retro_2",
+            evidence_ref="tasks/completed/6-demo.md:11",
+            short_finding="Next retrospective finding",
+        ),
+        clock=clock,
+        gh_runner=window_runner,
+    )
+    assert blocked["code"] == "PROJECT_7DAY_CAP_REACHED"
+    assert window_runner.create_calls() == []
+    window_log = json.loads(export_log.read_text(encoding="utf-8").splitlines()[-1])
+    assert window_log["action"] == "skipped_rate_cap"
+
+    clock.advance(minutes=2)
+    open_runner = _GhRunner(create_out="https://github.com/owner/target/issues/9\n")
+    opened = fs.export_hq_sensor_issue_data(
+        tmp_path,
+        **_export_kwargs(
+            retrospective_id="retro_2",
+            evidence_ref="tasks/completed/6-demo.md:11",
+            short_finding="Next retrospective finding",
+        ),
+        clock=clock,
+        gh_runner=open_runner,
+    )
+    assert opened["status"] == "CREATED"
+
+    fail_runner = _GhRunner(
+        create_rc=1,
+        create_out="",
+        create_err="create failed ghp_abcdefghijklmnopqrstuvwxyz123456",
+    )
+    failed = fs.export_hq_sensor_issue_data(
+        tmp_path,
+        **_export_kwargs(
+            retrospective_id="retro_2",
+            evidence_ref="tasks/completed/7-demo.md:12",
+            short_finding="Create failure finding",
+        ),
+        clock=clock,
+        gh_runner=fail_runner,
+    )
+    assert failed["code"] == "GH_CREATE_FAILED"
+    assert fail_runner.body_rel
+    assert not (tmp_path / fail_runner.body_rel).exists()
+    error_log = export_log.read_text(encoding="utf-8")
+    assert "ghp_abcdefghijklmnopqrstuvwxyz123456" not in error_log
+    assert '"action": "error"' in error_log or '"action":"error"' in error_log
+
+
+def test_single_governed_copy_of_hq_slug_outside_fragment_21() -> None:
+    governed = "mokhtarabadi/" + "cognitive-lead-hq"
+    roots = [
+        REPO_ROOT / "mcp-context-server",
+        REPO_ROOT / "mcp-brain-bridge",
+        REPO_ROOT / "agents",
+        REPO_ROOT / "skill-templates",
+    ]
+    hits: list[str] = []
+    for root in roots:
+        for path in root.rglob("*"):
+            if path.suffix not in {".py", ".md"} or not path.is_file():
+                continue
+            text = path.read_text(encoding="utf-8", errors="replace")
+            if governed in text:
+                hits.append(str(path.relative_to(REPO_ROOT)))
+    assert hits == []
+    fragment = (REPO_ROOT / "prompts" / "fragments" / "21-self_improvement_protocol.md").read_text(
+        encoding="utf-8"
+    )
+    assert governed in fragment
+
+
+def _git_repo(root: Path) -> None:
+    import subprocess
+
+    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
+    subprocess.run(["git", "config", "user.name", "Test"], cwd=root, check=True)
+    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=root, check=True)
+
+
+def _load_context_server():
+    import importlib
+
+    server_path = REPO_ROOT / "mcp-context-server" / "server.py"
+    spec = importlib.util.spec_from_file_location("context_server_friction", server_path)
+    mod = importlib.util.module_from_spec(spec)
+    spec.loader.exec_module(mod)
+    return mod
+
+
+def _task_body(task_id: str, extra: str = "", submitted: str = "") -> str:
+    submitted_line = f"**Submitted:** {submitted}\n" if submitted else ""
+    return (
+        f"# Task {task_id}: Demo\n\n"
+        f"**File:** `tasks/in-progress/{task_id}-demo.md`\n"
+        f"**Status:** in-progress\n"
+        f"{submitted_line}\n"
+        f"{extra}\n"
+        "## Factual Git Diff\n\n"
+        "<!-- BEGIN_GIT_DIFF -->\npending\n<!-- END_GIT_DIFF -->\n"
+    )
+
+
+def test_qa_transition_records_rework_bounce_only_on_resubmission(tmp_path: Path) -> None:
+    import subprocess
+
+    mod = _load_context_server()
+    _git_repo(tmp_path)
+    (tmp_path / "feature.py").write_text("x = 1\n", encoding="utf-8")
+    task = tmp_path / "tasks" / "in-progress" / "41-demo.md"
+    task.parent.mkdir(parents=True)
+    task.write_text(_task_body("41"), encoding="utf-8")
+    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
+    subprocess.run(["git", "commit", "-qm", "chore: seed"], cwd=tmp_path, check=True)
+
+    first = mod.qa_transition(
+        "tasks/in-progress/41-demo.md",
+        modified_files=["feature.py"],
+        project_root=str(tmp_path),
+    )
+    assert "QA transition complete" in first, first
+    log_path = tmp_path / "tasks" / ".sessions" / "friction-sensors.jsonl"
+    if log_path.exists():
+        assert "rework_bounce" not in log_path.read_text(encoding="utf-8")
+
+    qa_file = tmp_path / "tasks" / "qa" / "41-demo.md"
+    moved = tmp_path / "tasks" / "in-progress" / "41-demo.md"
+    qa_file.replace(moved)
+    text = moved.read_text(encoding="utf-8").replace(
+        "**File:** `tasks/qa/41-demo.md`",
+        "**File:** `tasks/in-progress/41-demo.md`",
+    )
+    moved.write_text(text, encoding="utf-8")
+    (tmp_path / "feature.py").write_text("x = 2\n", encoding="utf-8")
+
+    second = mod.qa_transition(
+        "tasks/in-progress/41-demo.md",
+        modified_files=["feature.py"],
+        project_root=str(tmp_path),
+    )
+    assert "QA transition complete" in second, second
+    stored = log_path.read_text(encoding="utf-8")
+    assert "rework_bounce" in stored
+    assert "re-entered QA after prior submission" in stored
+
+
+def test_commit_and_clean_task_scans_pre_diff_friction_and_fails_soft(
+    tmp_path: Path,
+) -> None:
+    import subprocess
+
+    mod = _load_context_server()
+    _git_repo(tmp_path)
+    (tmp_path / "feature.py").write_text("x = 1\n", encoding="utf-8")
+    task = tmp_path / "tasks" / "completed" / "42-demo.md"
+    task.parent.mkdir(parents=True)
+    task.write_text(
+        "# Task 42: Demo\n\nVERDICT: QA_REJECTED\n\n"
+        "<!-- BEGIN_GIT_DIFF -->\nclean\n<!-- END_GIT_DIFF -->\n",
+        encoding="utf-8",
+    )
+    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
+    result = mod.commit_and_clean_task(
+        str(task), "fix: record passive friction", project_root=str(tmp_path)
+    )
+    assert "Success" in result, result
+    stored = (tmp_path / "tasks" / ".sessions" / "friction-sensors.jsonl").read_text(
+        encoding="utf-8"
+    )
+    assert "qa_rejection" in stored
+    assert "tasks/completed/42-demo.md:" in stored
+
+    diff_root = tmp_path / "diff-only"
+    diff_root.mkdir()
+    _git_repo(diff_root)
+    (diff_root / "feature.py").write_text("x = 1\n", encoding="utf-8")
+    diff_task = diff_root / "tasks" / "completed" / "43-demo.md"
+    diff_task.parent.mkdir(parents=True)
+    diff_task.write_text(
+        "# Task 43: Demo\n\nNo rejection above the marker.\n\n"
+        "<!-- BEGIN_GIT_DIFF -->\nVERDICT: QA_REJECTED\n<!-- END_GIT_DIFF -->\n",
+        encoding="utf-8",
+    )
+    subprocess.run(["git", "add", "-A"], cwd=diff_root, check=True)
+    diff_result = mod.commit_and_clean_task(
+        str(diff_task), "fix: ignore diff mention", project_root=str(diff_root)
+    )
+    assert "Success" in diff_result, diff_result
+    diff_log = diff_root / "tasks" / ".sessions" / "friction-sensors.jsonl"
+    if diff_log.exists():
+        assert "qa_rejection" not in diff_log.read_text(encoding="utf-8")
+
+    soft_root = tmp_path / "symlink-soft"
+    soft_root.mkdir()
+    _git_repo(soft_root)
+    (soft_root / "feature.py").write_text("x = 1\n", encoding="utf-8")
+    soft_task = soft_root / "tasks" / "completed" / "44-demo.md"
+    soft_task.parent.mkdir(parents=True)
+    soft_task.write_text(
+        "# Task 44: Demo\n\nVERDICT: QA_REJECTED\n\n"
+        "<!-- BEGIN_GIT_DIFF -->\nclean\n<!-- END_GIT_DIFF -->\n",
+        encoding="utf-8",
+    )
+    outside = soft_root / "outside"
+    outside.mkdir()
+    os.symlink(outside, soft_root / "tasks" / ".sessions")
+    subprocess.run(["git", "add", "-A"], cwd=soft_root, check=True)
+    soft_result = mod.commit_and_clean_task(
+        str(soft_task), "fix: fail soft sensor", project_root=str(soft_root)
+    )
+    assert "Success" in soft_result, soft_result
+    assert list(outside.iterdir()) == []
+
+
+def test_relay_passive_friction_logging_and_fail_soft(tmp_path: Path) -> None:
+    import httpx
+
+    bridge_dir = REPO_ROOT / "mcp-brain-bridge"
+    if str(bridge_dir) not in sys.path:
+        sys.path.insert(0, str(bridge_dir))
+    import relay_v2
+
+    token = "bv_tok_test_secret_value_512"
+
+    def run_turn(root: Path, handler, user_prompt: str, timeout_s: float = 5.0):
+        (root / "tasks").mkdir(parents=True, exist_ok=True)
+        client = httpx.Client(
+            transport=httpx.MockTransport(handler), base_url="http://127.0.0.1:8110"
+        )
+        try:
+            return relay_v2.run_relay_turn(
+                user_prompt=user_prompt,
+                pre=type("Pre", (), {"project_root": root, "task_id": "45", "history_key": "relay"})(),
+                requested_root=str(root),
+                mode_source="test",
+                include_bundle=False,
+                include_diff=False,
+                context_paths=None,
+                stage=None,
+                task_candidate_fn=lambda *a, **k: None,
+                diff_candidate_fn=lambda *a, **k: None,
+                path_candidates_fn=lambda *a, **k: [],
+                qa_like_fn=lambda _prompt: False,
+                persist_fn=lambda *a, **k: None,
+                shape_fn=lambda _result: None,
+                env={
+                    "BRAIN_VIEWER_URL": "http://127.0.0.1:8110",
+                    "BRAIN_VIEWER_TOKEN": token,
+                    "BRAIN_RELAY_TIMEOUT_S": str(timeout_s),
+                },
+                http_client=client,
+                monotonic_fn=lambda: 0.0,
+                sleep_fn=lambda _seconds: None,
+            )
+        finally:
+            client.close()
+
+    def json_response(status: int, payload: dict):
+        return httpx.Response(status, json=payload)
+
+    def resolve_ok(request):
+        if request.url.path == "/api/projects/resolve":
+            return json_response(
+                200,
+                {
+                    "session": {"session_id": "sess_1", "harness": "agy"},
+                    "relay_status": {"in_flight": False},
+                },
+            )
+        return None
+
+    spin_root = tmp_path / "spin"
+    spin_root.mkdir()
+
+    def spin_handler(request):
+        resolved = resolve_ok(request)
+        if resolved is not None:
+            return resolved
+        if request.url.path.endswith("/relay/ack"):
+            return json_response(
+                200,
+                {
+                    "ok": True,
+                    "spin_detected": True,
+                    "relay_paused": True,
+                    "reason": "3 identical diffs",
+                },
+            )
+        return json_response(500, {"error": "unexpected"})
+
+    spun = run_turn(spin_root, spin_handler, "Handoff-ID: hoff_spin\nQA follow-up")
+    assert spun["diagnostics"]["code"] == "RELAY_PAUSED"
+    spin_log = (spin_root / "tasks" / ".sessions" / "friction-sensors.jsonl").read_text(
+        encoding="utf-8"
+    )
+    assert "relay_pause" in spin_log
+
+    warn_root = tmp_path / "warn"
+    warn_root.mkdir()
+
+    def warn_handler(request):
+        resolved = resolve_ok(request)
+        if resolved is not None:
+            return resolved
+        if request.url.path.endswith("/relay/ack"):
+            return json_response(404, {"error": f"unknown handoff Bearer {token}"})
+        if request.url.path.endswith("/prompt"):
+            return json_response(
+                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
+            )
+        if "/turns/" in request.url.path:
+            return json_response(
+                200,
+                {
+                    "turn": {"status": "done", "turn_id": "turn_1"},
+                    "assistant_message": {
+                        "message_id": "msg_1",
+                        "content": "fail soft after 404",
+                        "role": "assistant",
+                    },
+                    "classification": {"kind": "CONVERSATION", "gate_required": False},
+                    "xml_blocks": [],
+                },
+            )
+        return json_response(500, {"error": "unexpected"})
+
+    warned = run_turn(warn_root, warn_handler, "Handoff-ID: hoff_missing\nQA follow-up")
+    assert warned["relay"]["ack_warning"]
+    warn_log = (warn_root / "tasks" / ".sessions" / "friction-sensors.jsonl").read_text(
+        encoding="utf-8"
+    )
+    assert "ack_warning" in warn_log
+    assert token not in warn_log
+
+    timeout_root = tmp_path / "timeout"
+    timeout_root.mkdir()
+    ticks = {"now": 0.0}
+
+    def timeout_handler(request):
+        resolved = resolve_ok(request)
+        if resolved is not None:
+            return resolved
+        if request.url.path.endswith("/prompt"):
+            return json_response(
+                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
+            )
+        if "/turns/" in request.url.path:
+            return json_response(200, {"turn": {"status": "running", "turn_id": "turn_1"}})
+        if request.url.path == "/api/events":
+            raise httpx.ReadError("still running")
+        return json_response(500, {"error": "unexpected"})
+
+    (timeout_root / "tasks").mkdir()
+    client = httpx.Client(
+        transport=httpx.MockTransport(timeout_handler), base_url="http://127.0.0.1:8110"
+    )
+    try:
+        timed = relay_v2.run_relay_turn(
+            user_prompt="relay discover",
+            pre=type("Pre", (), {"project_root": timeout_root, "task_id": "45", "history_key": "relay"})(),
+            requested_root=str(timeout_root),
+            mode_source="test",
+            include_bundle=False,
+            include_diff=False,
+            context_paths=None,
+            stage=None,
+            task_candidate_fn=lambda *a, **k: None,
+            diff_candidate_fn=lambda *a, **k: None,
+            path_candidates_fn=lambda *a, **k: [],
+            qa_like_fn=lambda _prompt: False,
+            persist_fn=lambda *a, **k: None,
+            shape_fn=lambda _result: None,
+            env={
+                "BRAIN_VIEWER_URL": "http://127.0.0.1:8110",
+                "BRAIN_VIEWER_TOKEN": token,
+                "BRAIN_RELAY_TIMEOUT_S": "1.0",
+            },
+            http_client=client,
+            monotonic_fn=lambda: ticks["now"],
+            sleep_fn=lambda seconds: ticks.__setitem__("now", ticks["now"] + float(seconds) + 2.0),
+        )
+    finally:
+        client.close()
+    assert timed["diagnostics"]["code"] == "RELAY_TIMEOUT"
+    timeout_log = (
+        timeout_root / "tasks" / ".sessions" / "friction-sensors.jsonl"
+    ).read_text(encoding="utf-8")
+    assert "relay_timeout" in timeout_log
+
+    pause_root = tmp_path / "export-pause"
+    pause_root.mkdir()
+    impl = (
+        "<hands_implementation_task>\n"
+        "<execution_phase>wire</execution_phase>\n"
+        "</hands_implementation_task>"
+    )
+
+    def pause_handler(request):
+        resolved = resolve_ok(request)
+        if resolved is not None:
+            return resolved
+        if request.url.path.endswith("/prompt"):
+            return json_response(
+                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
+            )
+        if "/turns/" in request.url.path:
+            return json_response(
+                200,
+                {
+                    "turn": {"status": "done", "turn_id": "turn_1"},
+                    "assistant_message": {
+                        "message_id": "msg_1",
+                        "content": impl,
+                        "role": "assistant",
+                    },
+                    "classification": {
+                        "kind": "HANDS_IMPLEMENTATION",
+                        "gate_required": True,
+                    },
+                    "xml_blocks": [{"tag": "hands", "xml": impl}],
+                },
+            )
+        if request.url.path.endswith("/relay/export"):
+            return json_response(409, {"error": "relay is paused: operator hold"})
+        return json_response(500, {"error": "unexpected"})
+
+    paused = run_turn(pause_root, pause_handler, "implement")
+    assert paused["diagnostics"]["code"] == "RELAY_PAUSED"
+    pause_log = (
+        pause_root / "tasks" / ".sessions" / "friction-sensors.jsonl"
+    ).read_text(encoding="utf-8")
+    assert "relay_pause" in pause_log
+
+    soft_root = tmp_path / "relay-symlink"
+    soft_root.mkdir()
+    (soft_root / "tasks").mkdir()
+    outside = soft_root / "outside"
+    outside.mkdir()
+    os.symlink(outside, soft_root / "tasks" / ".sessions")
+    soft = run_turn(soft_root, spin_handler, "Handoff-ID: hoff_spin\nQA follow-up")
+    assert soft["diagnostics"]["code"] == "RELAY_PAUSED"
+    assert list(outside.iterdir()) == []
+
+
+def test_context_server_friction_mcp_tool_wrappers_end_to_end(tmp_path: Path) -> None:
+    """Invoke the three MCP wrappers and prove export fails closed without live gh."""
+    mod = _load_context_server()
+    recorded = mod.record_friction_event(
+        category="workflow_friction",
+        summary="Wrapper test Bearer supersecret999",
+        evidence_ref="tasks/completed/1-demo.md:2",
+        task_id="1",
+        severity="med",
+        source="hands",
+        project_root=str(tmp_path),
+    )
+    assert "Recorded friction event" in recorded
+    stored = (tmp_path / "tasks" / ".sessions" / "friction-sensors.jsonl").read_text(
+        encoding="utf-8"
+    )
+    assert "supersecret999" not in stored
+
+    digest = mod.build_retrospective_digest(
+        window_tasks=7,
+        include_changelog=False,
+        project_root=str(tmp_path),
+    )
+    assert "### Retrospective Session Report:" in digest
+    assert "Wrapper test" in digest
+
+    exported = mod.export_hq_sensor_issue(
+        hq_repo="",
+        downstream_project="demo-app",
+        retrospective_id="retro_wrap",
+        evidence_ref="tasks/completed/1-demo.md:2",
+        short_finding="Wrapper finding",
+        session_window="Tasks 1 to 1",
+        downstream_version="1.0.0",
+        refinement_sketch="Before -> After",
+        expected_impact="Safer wrapper",
+        risk_level="Low",
+        dry_run=True,
+        project_root=str(tmp_path),
+    )
+    assert "[INVALID_PAYLOAD] (HQ_REPO_REQUIRED)" in exported
diff --git a/tests/test_mcp_servers.py b/tests/test_mcp_servers.py
index 983b84a..33398f6 100644
--- a/tests/test_mcp_servers.py
+++ b/tests/test_mcp_servers.py
@@ -3497,15 +3497,17 @@ def test_graph_precision_full_scan_vocab_dfs_rationale_noise():


 def test_graph_tool_registry_has_no_helper_leak():
-    """Only the 16 intended MCP tools register; plain helpers never expose."""
+    """Only the 19 intended MCP tools register; plain helpers never expose."""
     mod = _load_context_server_hardening()
     names = sorted(mod.mcp._tool_manager._tools.keys())
     assert names == [
         "build_graph",
+        "build_retrospective_digest",
         "bundle_tasks",
         "commit_and_clean_task",
         "create_tree_report",
         "explain_node",
+        "export_hq_sensor_issue",
         "extract_signatures",
         "get_directory_tree",
         "god_nodes",
@@ -3513,6 +3515,7 @@ def test_graph_tool_registry_has_no_helper_leak():
         "qa_transition",
         "query_graph",
         "read_source_files",
+        "record_friction_event",
         "shortest_path",
         "stage_and_inject_diff",
         "sync_task_times",
diff --git a/tests/test_prompt_sync.py b/tests/test_prompt_sync.py
index 4b32ef8..e2e532f 100644
--- a/tests/test_prompt_sync.py
+++ b/tests/test_prompt_sync.py
@@ -53,7 +53,7 @@ def test_shipped_version_is_expected_minor_bump():
     shipped = re.search(
         r"<system_version>(.*?)</system_version>", _read(SHIPPED)
     ).group(1)
-    assert shipped == "9.105.0"
+    assert shipped == "9.106.0"


 def test_shipped_prompt_documents_context_path_line_ranges():
@@ -491,9 +491,9 @@ def test_executor_contains_full_dto_mandate():
     )


-def test_shipped_prompt_version_is_9_105_0():
+def test_shipped_prompt_version_is_9_106_0():
     prompt = _read_shipped_prompt_for_approval_contract()
-    assert "9.105.0" in prompt
+    assert "9.106.0" in prompt


 def test_openui_and_openchamber_render_purged_from_prompts_and_executor():
@@ -848,7 +848,7 @@ def test_manual_prompt_courier_and_fenced_xml():
     """The manual artifact must be a courier, fenced-XML prompt with no
     automatic-only transport assumptions and no leaked MODE tags."""
     manual = _read(REPO / "system-prompt.manual.md")
-    assert "<system_version>9.105.0</system_version>" in manual
+    assert "<system_version>9.106.0</system_version>" in manual
     assert "<!--MODE:" not in manual
     assert "<!--/MODE:" not in manual
     assert "Executive Technical Output Contract" in manual
@@ -1708,3 +1708,36 @@ def test_tri_mode_relay_documented_across_agents_skills_and_docs():
     bridge_doc = _read(REPO / "docs" / "brain-bridge.md")
     assert "RELAY_PAUSED" in bridge_doc
     assert "Handoff-ID:" in bridge_doc
+
+
+def test_self_improvement_sensor_and_workspace_body_file_contract():
+    """Passive sensor logs, digest/export tools, and workspace body-file must ship together."""
+    fragment_01 = _read(FRAGMENT_01)
+    fragment_21 = _read(REPO / "prompts" / "fragments" / "21-self_improvement_protocol.md")
+    shipped = _read(SHIPPED)
+    manual = _read(REPO / "system-prompt.manual.md")
+    for text in (fragment_01, shipped, manual):
+        assert "<system_version>9.106.0</system_version>" in text
+    for text in (fragment_21, shipped, manual):
+        assert "tasks/.sessions/friction-sensors.jsonl" in text
+        assert "tasks/.sessions/hq-sensor-exports.jsonl" in text
+        assert "build_retrospective_digest" in text
+        assert "export_hq_sensor_issue" in text
+        assert "/tmp/hq-sensor-issue.md" not in text
+
+    copies = [EXECUTOR]
+    copies.extend(sorted((REPO / "harnesses").glob("*/agents/cognitive-executor.md")))
+    copies.extend(sorted((REPO / "harnesses").glob("*/skills/cognitive-executor/SKILL.md")))
+    assert len(copies) >= 9, f"expected source + generated executor copies, got {len(copies)}"
+    for path in copies:
+        text = _read(path)
+        assert "build_retrospective_digest" in text, path
+        assert "export_hq_sensor_issue" in text, path
+        assert "brain-viewer" not in text, path
+        assert "render_output" not in text, path
+        assert "Task 512" not in text, path
+
+    archive = _read(
+        REPO / "skill-templates" / "kanban-lifecycle" / "templates" / "04-archive.md"
+    )
+    assert "build_retrospective_digest" in archive
diff --git a/tests/test_zed_acp.py b/tests/test_zed_acp.py
index 0454039..f022aa8 100644
--- a/tests/test_zed_acp.py
+++ b/tests/test_zed_acp.py
@@ -935,10 +935,11 @@ def test_llm_txt_global_upgrade_workflow_shell_safety(tmp_path: Path) -> None:
     assert u4_u5.count('[ -d "$skill_dir" ] || continue') >= 3


-def test_llm_txt_synced_for_v9_105_0_and_tri_mode_relay_cutover() -> None:
-    """LLM.txt must cite 9.105.0 and document relay token, mode, and drift checks."""
+def test_llm_txt_synced_for_v9_106_0_and_tri_mode_relay_cutover() -> None:
+    """LLM.txt must cite 9.106.0 and document relay token, mode, and drift checks."""
     text = (REPO / "LLM.txt").read_text(encoding="utf-8")
-    assert "9.105.0" in text
+    assert "9.106.0" in text
+    assert "9.105.0" not in text
     assert "9.104.2" not in text
     assert "relay_v2.py" in text
     assert "brain-viewer-relay.token" in text
@@ -951,3 +952,4 @@ def test_llm_txt_synced_for_v9_105_0_and_tri_mode_relay_cutover() -> None:
     u8_section = upgrade_section.split("### U8.", 1)[1]
     assert "scripts/web-shell-reconnect.js" in u3_section
     assert "relay_v2.py" in u8_section
+    assert "friction_sensor.py" in u8_section
```
<!-- END_GIT_DIFF -->

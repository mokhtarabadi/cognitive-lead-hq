# Task 520: Final cleanup, CWD-safe assembler, and v10.0.0 release prep

**File:** `tasks/qa/520-final-cleanup-cwd-upgrade-workflow-and-v10-release.md`
**Source:** manager
**Type:** chore
**Status:** in-progress
**Submitted:** 2026-12-27T19:49:04Z
**Started:** 2026-12-27T19:34:57Z
**Estimate:** 2.0h
**Deadline:** 2026-12-27

## Goal

Finish the v10.0.0 cleanup: make prompt assembly CWD-independent, retire leftover manual-prompt references, refresh stale upgrade memory, archive completed tasks 504-519, and prepare the release without tagging or pushing.

## Manager's Notes

Brainstorm: not required — cleanup, memory refresh, and archive-on-release follow existing release and upgrade specs.
Option O1 selected: one multi-phase task covers CWD fixes, five memory shards, archive, changelog promotion, and the Manager push script.
`system-prompt.md` stays at 10.0.0. Do not edit `prompts/fragments/`.
Hands must not run `git tag`, `git push`, `gh release create`, or service restarts. The push script is generated only.

## Local TODOs

- [x] Create, schedule, and claim this task
- [x] Add RED-first regression tests
- [x] Anchor assembler defaults to the repository root
- [x] Clean leftover manual-prompt and credential references
- [x] Refresh the five stale memory shards
- [x] Archive completed tasks and promote the changelog
- [x] Generate the Manager push script without executing it
- [x] Run release verification gates

## Phase 1: CWD-safe assembler and living-reference cleanup

### Local TODOs

- [x] Inspect assembler, bridge, generator, LLM.txt, and sibling docs
- [x] Add failing tests for CWD-independent `--check`, unified prompt loading, and LLM.txt upgrade wording
- [x] Anchor assembler defaults to `REPO_ROOT`
- [x] Replace leftover `system-prompt.manual.md` references and rebuild harnesses
- [x] Harden LLM.txt Path A and Path B upgrade checks

## Phase 2: Memory workflow refresh

### Local TODOs

- [x] Update the five approved memory shards through `store_memory`
- [x] Confirm stale active claims are gone and leave zen-bridge ownership memory untouched

## Phase 3: Archive and release prep

### Local TODOs

- [x] Compact completed tasks 504-519 into the next milestone summary
- [x] Move those task files to `tasks/archive/` and update only their File headers
- [x] Promote CHANGELOG to `## [10.0.0] - 2026-12-27` with an empty Unreleased section
- [x] Write `/tmp/cognitive-lead-push-release.sh` and validate it with `bash -n`

## Phase 4: Verification

### Local TODOs

- [x] Run the release gates from the repository root and from `/tmp`
- [x] Confirm hard scope exclusions have zero diff
- [x] Record evidence and check acceptance boxes

## Acceptance Criteria

- [x] Assembler `--check` exits 0 from `/tmp` and prints `check: system-prompt.md is current`
- [x] `brain-viewer/acp_bridge.py` loads `system-prompt.md` and contains no `system-prompt.manual.md`
- [x] Harness READMEs for OpenCode and Claude cite `system-prompt.md`
- [x] Executor and architecture prose no longer say `instead of the direct provider bridge`
- [x] LLM.txt Path A no longer tells users to configure legacy Brain API credentials for the bridge
- [x] LLM.txt Path B prunes the Claude manual twin, waits before health checks, and verifies LiteLLM absence
- [x] The five approved memory shards describe the unified prompt and relay upgrade
- [x] `tasks/completed/` has no task Markdown files and milestone 29 summary exists
- [x] CHANGELOG has empty `## [Unreleased]` above `## [10.0.0] - 2026-12-27`
- [x] `/tmp/cognitive-lead-push-release.sh` passes `bash -n` and was not executed
- [x] `system-prompt.md` remains `<system_version>10.0.0</system_version>`

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_prompt_sync.py tests/test_brain_viewer.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_harness_agents.py tests/test_zed_acp.py tests/test_stage_prompts.py
- **Expected result:** RED exit 1 before the source fix, then GREEN exit 0 on the targeted suite and collecting-interpreter release gates
- **Actual result:** RED failed for the CWD assembler, manual-prompt bridge reference, and LLM.txt upgrade checks. GREEN targeted suite reported `210 passed, 1 warning in 27.13s`. Collecting-interpreter full suite reported `964 passed, 176 warnings in 163.16s`.
- **Exit code:** 0

Stack-skill skip: root `/home/mohammad/cognitive-lead-hq`; markers scanned: `scripts/prompt-build/assemble_system_prompt.py`, `scripts/build_antigravity_plugin.py`, `brain-viewer/acp_bridge.py`, `prompts/fragments/`, `tests/`; matched stack skills: none; reason: this chore updates Markdown docs, memory shards, pure-Python assembler defaults, and offline pytest suites without React, Vue, Next.js, FastAPI, or mobile frameworks.

### RED

- Command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q -k "test_assembler_check_runs_from_outside_repo_cwd or test_acp_bridge_references_unified_system_prompt_only"`
- Result: `Interrupted: 5 errors during collection`, `885 deselected, 1 warning, 5 errors in 7.24s`
- Exit code: 2
- Diagnostic rerun: `mcp-brain-bridge/.venv/bin/python -m pytest -q -k "test_assembler_check_runs_from_outside_repo_cwd or test_acp_bridge_references_unified_system_prompt_only" tests/test_prompt_sync.py tests/test_brain_viewer.py`
- Diagnostic result: `FAILED tests/test_prompt_sync.py::test_assembler_check_runs_from_outside_repo_cwd` with `FileNotFoundError: prompts/manifest.txt`; `FAILED tests/test_brain_viewer.py::test_acp_bridge_references_unified_system_prompt_only` because `system-prompt.manual.md` was still present; `2 failed, 155 deselected, 1 warning in 2.04s`
- Diagnostic exit code: 1
- Command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_zed_acp.py::test_llm_txt_global_upgrade_workflow_shell_safety`
- Result: `FAILED tests/test_zed_acp.py::test_llm_txt_global_upgrade_workflow_shell_safety`; `1 failed in 0.56s`
- Exit code: 1
- Diagnostic rerun: `mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_zed_acp.py::test_llm_txt_global_upgrade_workflow_shell_safety`
- Diagnostic result: U5 lacked the Claude twin prune; exit 1

### GREEN gates

- Command: `python3 -m py_compile scripts/prompt-build/assemble_system_prompt.py scripts/build_antigravity_plugin.py brain-viewer/acp_bridge.py`
- Result: no output
- Exit code: 0
- Command: `bash -n /tmp/cognitive-lead-push-release.sh`
- Result: no output
- Exit code: 0
- Command: `(cd /tmp && python3 /home/mohammad/cognitive-lead-hq/scripts/prompt-build/assemble_system_prompt.py --check)`
- Result: `check: system-prompt.md is current`
- Exit code: 0
- Command: `(cd /tmp && python3 /home/mohammad/cognitive-lead-hq/scripts/build_antigravity_plugin.py --check)`
- Result: `plugin (all): in sync (248 generated files, 8 harnesses)`
- Exit code: 0
- Command: `(cd /tmp && python3 /home/mohammad/cognitive-lead-hq/scripts/check_docs_sync.py)`
- Result: `docs-sync: OK`
- Exit code: 0
- Command: `python3 scripts/check_docs_sync.py`
- Result: `docs-sync: OK`
- Exit code: 0
- Command: `agy plugin validate --strict harnesses/cognitive-lead-agy`
- Result: `skills 27 · agents 3 · rules 1 · hooks 1 · mcpServers 8`; `Validation passed`
- Exit code: 0
- Command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_prompt_sync.py tests/test_brain_viewer.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_harness_agents.py tests/test_zed_acp.py tests/test_stage_prompts.py`
- Result: `210 passed, 1 warning in 27.13s`
- Exit code: 0
- Command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/ --ignore=tests/test_hybrid_graph.py --ignore=tests/test_context_server.py --ignore=tests/test_context_graph.py --ignore=tests/test_context_graph_mcp.py --ignore=tests/test_context_bundle.py --ignore=tests/test_context_server_paths.py`
- Result: `Interrupted: 5 errors during collection`; `1 warning, 5 errors in 4.62s`; RTK recall `2c23deafb43d2f2e`
- Exit code: 2
- Diagnostic rerun: `mcp-brain-bridge/.venv/bin/python -m pytest -q tests/ --ignore=tests/test_hybrid_graph.py --ignore=tests/test_context_server.py --ignore=tests/test_context_graph.py --ignore=tests/test_context_graph_mcp.py --ignore=tests/test_context_bundle.py --ignore=tests/test_context_server_paths.py --collect-only`
- Diagnostic result: `871 tests collected, 5 errors in 4.13s`. Collection failed in `tests/test_439_meta_contract.py`, `tests/test_bundle_tasks.py`, `tests/test_graph_tree_sitter.py`, `tests/test_manual_discovery_bundle.py`, and `tests/test_task_timestamps.py` with `ModuleNotFoundError: No module named 'pathspec'`. `mcp-context-server/.venv` imports `pathspec 1.1.1`; `mcp-brain-bridge/.venv` does not. This interpreter split is pre-existing and unchanged by this task.
- Diagnostic exit code: 2
- Collecting-interpreter full suite: `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q --ignore=tests/test_hybrid_graph.py --ignore=tests/test_context_server.py --ignore=tests/test_context_graph.py --ignore=tests/test_context_graph_mcp.py --ignore=tests/test_context_bundle.py --ignore=tests/test_context_server_paths.py`
- Result: `964 passed, 176 warnings in 163.16s (0:02:43)`
- Exit code: 0
- Command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_hybrid_graph.py`
- Result: `11 passed in 1.62s`
- Exit code: 0
- Command: `rtk test mcp-context-server/.venv/bin/python -m pytest -q tests/test_friction_sensor.py tests/test_context_server.py tests/test_context_graph.py tests/test_context_graph_mcp.py tests/test_context_bundle.py tests/test_context_server_paths.py`
- Result: only `tests/test_friction_sensor.py` exists. Missing filenames skipped: `tests/test_context_server.py`, `tests/test_context_graph.py`, `tests/test_context_graph_mcp.py`, `tests/test_context_bundle.py`, `tests/test_context_server_paths.py`. Prescribed interpreter failed with `No module named pytest`.
- Exit code: 1
- Working friction gates: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_friction_sensor.py` reported `9 passed in 9.88s`, exit 0. `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_friction_sensor.py` reported `9 passed in 7.42s`, exit 0.
- Exclusion audit: `git diff -- prompts/fragments system-prompt.md mcp-brain-bridge zen-bridge docs/zen-bridge.md scripts/release-9.66.0.sh .opencode/cognitive-mode.json .opencode/memory/architecture/zen-bridge-ownership.md` empty, exit 0. Cached exclusion diff empty, exit 0. `grep -rnE "system-prompt\.manual|direct provider bridge" brain-viewer/acp_bridge.py agents/cognitive-executor.md docs/architecture.md harnesses/cognitive-lead-opencode/README.md harnesses/cognitive-lead-claude/README.md` returned zero matches.
- `lint_system_prompt_sync`: prompt in sync, plus the pre-existing warning `DECISIONS.md` line 101 unactionable `prompt-refactor` reference. Fragments were not edited.
- `lint_markdown` passed for `CHANGELOG.md`, `docs/history/milestone-29-summary.md`, `scripts/README.md`, `docs/architecture.md`, `scripts/DECISIONS.md`, `tests/DECISIONS.md`, `LLM.txt`, `agents/cognitive-executor.md`, both harness READMEs, and the five updated memory shards.
- `system-prompt.md` still starts `<system_version>10.0.0</system_version>`. `.opencode/cognitive-mode.json` remains `manual`. `git tag -l v10.0.0` printed nothing. The push script was not executed.

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded
- [x] Hard scope exclusions remain unmodified
- [x] No tag, push, or service restart was performed

## Risk & Rollback

- **Risk:** Archive moves or prompt-path edits can break lint, tests, or Brain prompt loading.
- **Rollback plan:** Revert the uncommitted worktree changes and move archived task files back to `tasks/completed/` before any release script is run.

## Execution Log & Reasoning

Relay handoff `hoff_e40beeb30a1a` implemented the approved cleanup. Assembler defaults now resolve from `REPO_ROOT`, so `--check` succeeds from `/tmp`. `brain-viewer/acp_bridge.py` loads unified `system-prompt.md`. OpenCode and Claude harness READMEs were edited directly because the builder has no README templates. Executor and architecture prose dropped the residual direct-provider phrase. `LLM.txt` Path A now names relay credentials, and Path B prunes the Claude twin, waits `sleep 2`, and checks LiteLLM absence. Five memory shards were refreshed through `store_memory`. Completed tasks 504-519 moved to `tasks/archive/` after only their File headers changed, and `docs/history/milestone-29-summary.md` records Milestone 29. `CHANGELOG.md` now has an empty Unreleased section above `## [10.0.0] - 2026-12-27`. `/tmp/cognitive-lead-push-release.sh` was generated and syntax-checked, then left unexecuted.

Assumption A1: `scripts/build_antigravity_plugin.py` has no README templates for the OpenCode and Claude bundles, so those living READMEs were edited by hand and the later `--check` still passed.
Assumption A2: the prescribed full-suite interpreter cannot import `pathspec`. The collecting interpreter used by the prior release gates is `uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1`, and that suite passed with the same ignores named by the handoff.
Assumption A3: `mcp-context-server/.venv` has no pytest, so the prescribed friction command cannot run there. The same friction file passed under the bridge venv and under the context-server uv project.
Assumption A4: `docs/history/README.md` is absent, so the milestone summary was written without an index update.
Assumption A5: `brain-viewer/README.md` did not name the retired manual prompt, so it was left unchanged.

Q1: Should the release bash phase name the collecting interpreter for the full suite, since the bridge venv still fails collection on five context-server modules?

The first `qa_transition` moved the task file and then failed staging because the listed in-progress path no longer existed. Recovery used `stage_and_inject_diff` on the QA path with the remaining modified files. No commit, tag, push, or service restart was performed.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/.opencode/memory/index.md b/.opencode/memory/index.md
index cb1c060..705775c 100644
--- a/.opencode/memory/index.md
+++ b/.opencode/memory/index.md
@@ -14,7 +14,7 @@
 | architecture | zen-bridge-ownership | # zen-bridge is owned by this repo (2026-10-23) | zen-bridge, gateway, brain-provider, systemd, global-install |
 | conventions | cdn-first-no-vendoring | All external third-party frontend CSS, fonts, and JS libraries across the repository MUST load from pinned CDNs (jsDe... |  |
 | opencode_config | blowsh_image_policy | # Blowsh image and proxy policy — direct by default, any HTTP proxy by env (supersedes two-backend rule) | blowsh, docker, images, opencode, proxy |
-| opencode_config | brain-model-routing-2026-11-22 | # Brain model routing uses Responses API (automatic) or Brain Viewer API v2 (relay) | opencode_config, brain, routing, manual-mode, relay |
+| opencode_config | brain-model-routing-2026-11-22 | # Brain model routing uses Brain ACP Chat Relay | opencode_config, brain, routing, manual-mode, relay |
 | opencode_config | opencode-v2-policy | # OpenCode V2 plugin, compaction, and install policy | opencode, plugins, smart-compact, install |
 | opencode_config | skill-sources-multiple-roots | # Skills load from ONE writable global root | skills, opencode |
 | project | free-tier-bash-gate | # Free-tier bash gate (upstream OpenCode behavior, recorded 2026-10-17) |  |
@@ -23,7 +23,7 @@
 | quirks | code_search_skill_sync_pattern | # Skill template single-source sync pattern | skills, multi-harness, sync |
 | quirks | full_output_verification_rule | Never trust truncated command output. Head tail cuts hide status lines and cause false alarms. Always re-run with ful... |  |
 | quirks | skill-tool-output-discarded-by-smart-compact | # Skill output must never be discarded or pruned | skills, smart-compact, opencode |
-| release | release-workflow | # Release workflow for cognitive-lead-hq | release, prompts, stage-artifacts, changelog, zac |
+| release | release-workflow | # Release workflow for cognitive-lead-hq | release, prompts, changelog, zac |
 | telegram-sync | message-formatting-contract | # Telegram Message Formatting Contract (Manager rule, 2026-10-21) | telegram-sync, formatting |
 | telegram-sync | topic-scoped-sync-workflow | # Telegram Sync Workflow Constraints (Cognitive Lead HQ) | telegram-sync, workflows |
 | workflows | approval_gates_use_question_tool | # Approval gates must use the question tool (Manager standing rule 2026-09-27) |  |
diff --git a/.opencode/memory/opencode_config/brain-model-routing-2026-11-22.md b/.opencode/memory/opencode_config/brain-model-routing-2026-11-22.md
index b4e343b..99b18f8 100644
--- a/.opencode/memory/opencode_config/brain-model-routing-2026-11-22.md
+++ b/.opencode/memory/opencode_config/brain-model-routing-2026-11-22.md
@@ -2,8 +2,8 @@
 tags: [opencode_config, brain, routing, manual-mode, relay]
 ---

-# Brain model routing uses Responses API (automatic) or Brain Viewer API v2 (relay)
+# Brain model routing uses Brain ACP Chat Relay

-- In `automatic` mode, `mcp-brain-bridge/server.py` speaks the OpenAI Responses API only, via `litellm.responses` against `{api_base}/responses`. The retired `/go/chat` mount and `chat_completions` smoke notes are not current.
-- In `relay` mode (`COGNITIVE_MODE=relay` or `"mode": "relay"`), `mcp-brain-bridge/server.py` dispatches immediately after the `manual` lock to the clean-room `mcp-brain-bridge/relay_v2.py` client over loopback `brain-viewer` API v2 (`127.0.0.1:8110`), with zero LiteLLM calls.
-- `.opencode/cognitive-mode.json` defaults to `manual`, which locks `brain_turn` with `MODE_LOCKED_MANUAL`. Set `COGNITIVE_MODE=relay` (host systemd drop-in default for Brain ACP Chat) or `COGNITIVE_MODE=automatic` — or update `.opencode/cognitive-mode.json` — to enable `brain_turn`.
+- Legacy LiteLLM `automatic` mode and `litellm.responses` are retired in `v10.0.0`. They are not a live Brain transport.
+- In `relay` mode (`COGNITIVE_MODE=relay` or `"mode": "relay"`), `mcp-brain-bridge/server.py` dispatches to the clean-room `mcp-brain-bridge/relay_v2.py` client over loopback Brain ACP Chat Relay (`127.0.0.1:8110`), with zero LiteLLM calls.
+- `.opencode/cognitive-mode.json` defaults to `manual`, which locks `brain_turn` with `MODE_LOCKED_MANUAL`. Set `COGNITIVE_MODE=relay` (host systemd drop-in default for Brain ACP Chat) or update a downstream `.opencode/cognitive-mode.json` to `relay` to enable `brain_turn`. Legacy `automatic` fails closed to `manual`.
diff --git a/.opencode/memory/opencode_config/opencode-v2-policy.md b/.opencode/memory/opencode_config/opencode-v2-policy.md
index 27979ef..c7bd2eb 100644
--- a/.opencode/memory/opencode_config/opencode-v2-policy.md
+++ b/.opencode/memory/opencode_config/opencode-v2-policy.md
@@ -45,5 +45,5 @@ After `custom_context_commit_and_clean_task` or `custom_context_qa_transition`,
 - OpenCode V2 installs only from `https://opencode.ai/v2/install` (never the V1 installer). The binary lives at `~/.opencode/bin/opencode`.
 - Git-spec plugins refresh via `plugin remove` + `plugin add`, then delete stale `~/.cache/opencode/npm/git-opencode-<plugin>-*/`. `plugin update` does not refresh git specs.
 - A binary upgrade is not a global install sync. Follow `workflows/global-install-upgrade`.
-- Stage prompt artifacts live only under `~/.config/opencode/build/stage-prompts/` (8 files). The config root holds `system-prompt.md` and `system-prompt.manual.md`.
+- `~/.config/opencode/` holds only unified `system-prompt.md`. `system-prompt.manual.md` and `build/stage-prompts/` are retired.
 - OpenChamber is retired. Browser QA runs via standalone `mcp-browser-server` (`:8109`, `browser-qa` skill), separate from `blowsh` (`:8107`).
diff --git a/.opencode/memory/release/release-workflow.md b/.opencode/memory/release/release-workflow.md
index 43272a0..4285179 100644
--- a/.opencode/memory/release/release-workflow.md
+++ b/.opencode/memory/release/release-workflow.md
@@ -1,5 +1,5 @@
 ---
-tags: [release, prompts, stage-artifacts, changelog, zac]
+tags: [release, prompts, changelog, zac]
 ---

 # Release workflow for cognitive-lead-hq
@@ -30,10 +30,10 @@ Every release must compact all files in `tasks/completed/` into `docs/history/mi
 Whenever prompt fragments change:

 1. Bump `prompts/fragments/01-system_version.md`.
-2. Run `python3 scripts/prompt-build/assemble_system_prompt.py`, `--mode manual`, `--stages`, and `--check`.
+2. Run `python3 scripts/prompt-build/assemble_system_prompt.py`, then `python3 scripts/prompt-build/assemble_system_prompt.py --check`.
 3. Run `python3 scripts/build_antigravity_plugin.py`, `--check`, and `agy plugin validate --strict harnesses/cognitive-lead-agy`.

-Full prompt, manual prompt, all 8 stage artifacts, and all 8 harness bundles (`248` files) must stay in sync. A release with a stale stage artifact is incomplete because Brain Bridge prefers stage artifacts when present.
+Only the unified `system-prompt.md` and all 8 harness bundles (`248` files) must stay in sync. `--mode manual`, `--stages`, the retired manual twin, and the eight retired stage artifacts are no longer part of the release set.

 ## Verification gates before QA staging

diff --git a/.opencode/memory/workflows/brain_turn_mode_line.md b/.opencode/memory/workflows/brain_turn_mode_line.md
index dbba4da..bf4a846 100644
--- a/.opencode/memory/workflows/brain_turn_mode_line.md
+++ b/.opencode/memory/workflows/brain_turn_mode_line.md
@@ -4,12 +4,9 @@ tags: [workflows, brain, modes, relay]

 # Brain calls and the cognitive mode switch

-The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as the environment override (`manual`, `automatic`, or `relay`; invalid values fail closed to `manual`).
+The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as the environment override. Live values are `manual` and `relay`. Legacy `automatic` fails closed to `manual`. Invalid values also fail closed to `manual`.

-- `manual` mode (git default) locks `brain_turn` with `MODE_LOCKED_MANUAL`. External Brain courier handoffs use `system-prompt.manual.md` and fenced XML. Closure approval is the standalone Hands-chat literal defined by the manual courier protocol.
-- `automatic` mode invokes `brain_turn` directly over the Responses API bridge. Every `brain_turn` user prompt MUST open with one mode line:
-  - `MODE: AUTOMATIC (autopilot locked)` expects bare unfenced XML.
-  - `MODE: MANUAL (supervised approvals)` is the supervised automatic header. The Hands still chains QA and review turns, and the Manager answers approval prompts only.
-- `relay` mode routes `brain_turn` through `mcp-brain-bridge/relay_v2.py` to loopback `brain-viewer` API v2 (`127.0.0.1:8110`). Brain ACP Chat exports provenance-locked XML to `tasks/.relay/inbox/<handoff_id>.xml`, delivers a safe one-line pointer (or inbox path) with `Handoff-ID: <id>`, and enforces `RELAY_APPROVAL_REQUIRED` / `HUMAN_GATE_REQUIRED` / `RELAY_PAUSED` plus `diff_hash` spin guards via `/relay/ack`.
+- `manual` mode (git default) locks `brain_turn` with `MODE_LOCKED_MANUAL`. External Brain courier handoffs use unified `system-prompt.md` and fenced XML. Closure approval is the standalone Hands-chat literal defined by the manual courier protocol.
+- `relay` mode routes `brain_turn` through `mcp-brain-bridge/relay_v2.py` to loopback `brain-viewer` API v2 (`127.0.0.1:8110`). Set `COGNITIVE_MODE=relay` or `"mode": "relay"`. Brain ACP Chat exports provenance-locked XML to `tasks/.relay/inbox/<handoff_id>.xml`, delivers a safe one-line pointer (or inbox path) with `Handoff-ID: <id>`, and enforces `RELAY_APPROVAL_REQUIRED` / `HUMAN_GATE_REQUIRED` / `RELAY_PAUSED` plus `diff_hash` spin guards via `/relay/ack`. Every relay `brain_turn` user prompt MUST open with `MODE: RELAY`.

-Cognitive mode (`manual | automatic | relay`) is independent of Brain ACP Chat delivery posture (`manual | assisted | auto`). On the HQ host, `.opencode/cognitive-mode.json` stays `manual` in git while `mcp-brain.service.d/override.conf` sets `COGNITIVE_MODE=relay`.
+Cognitive mode (`manual | relay`) is independent of Brain ACP Chat delivery posture (`manual | assisted | auto`). On the HQ host, `.opencode/cognitive-mode.json` stays `manual` in git while `mcp-brain.service.d/override.conf` sets `COGNITIVE_MODE=relay`.
diff --git a/.opencode/memory/workflows/global-install-upgrade.md b/.opencode/memory/workflows/global-install-upgrade.md
index 371985c..e21955c 100644
--- a/.opencode/memory/workflows/global-install-upgrade.md
+++ b/.opencode/memory/workflows/global-install-upgrade.md
@@ -6,9 +6,11 @@ tags: [workflows, global-install, harnesses, opencode, antigravity, cursor, grok

 Role split: `LLM.txt` Path A handles fresh installs. `LLM.txt` Path B (`## Global Upgrade Workflow (Existing Installs)`) is the step-by-step executable upgrade runbook. `workflows/global-install-upgrade` and `workflows/upstream-upgrade-dep-sync` carry the standing invariants. Command text lives in `LLM.txt`.

+The shipped Brain prompt is one unified `system-prompt.md` at `v10.0.0`. Dual prompts and the eight retired stage prompt files are gone.
+
 1. Repo-to-Global Split. Repo `opencode.json` has permissions only. Global `~/.config/opencode/opencode.json` has 8 `type: "remote"` loopback URLs on `8101`-`8103` and `8105`-`8109`. `browser_run_code_unsafe` stays denied.

-2. OpenCode (`~/.config/opencode/`). Sync all MCP servers, `mcp-common`, `mcp-planner-server` (`+ static/`), `mcp-browser-server` (`npm install --no-package-lock && npx playwright install chromium`), `zen-bridge`, and `scripts/`. Keep 27 skills: prune retired directories and remove `README.md`/`DECISIONS.md`. Keep 2 agents (`cognitive-executor.md`, `cognitive-discovery.md`). Sync both prompts and the 8 stage prompts. Run `uv sync --frozen` before restart. Keep `~/.agents/skills/` absent.
+2. OpenCode (`~/.config/opencode/`). Sync all MCP servers, `mcp-common`, `mcp-planner-server` (`+ static/`), `mcp-browser-server` (`npm install --no-package-lock && npx playwright install chromium`), `zen-bridge`, and `scripts/`. Keep 27 skills: prune retired directories and remove `README.md`/`DECISIONS.md`. Keep 2 agents (`cognitive-executor.md`, `cognitive-discovery.md`). Sync only unified `system-prompt.md`. Prune `system-prompt.manual.md` and `build/stage-prompts/`. Also prune `~/.config/claude-brain/prompts/system-prompt.manual.md`. Remove the four retired LiteLLM files `jev_adapter.py`, `jev_live.py`, `loop_guard.py`, and `session_ledger.py`, then verify `LITELLM_ABSENT`. Run `uv sync --frozen` before restart. Keep `~/.agents/skills/` absent.

 3. Antigravity. Run `build_antigravity_plugin.py --check`, `agy plugin validate --strict`, and `agy plugin install` (27 skills, 3 agents, 8 MCPs). Preserve `settings.json`.

@@ -16,6 +18,8 @@ Role split: `LLM.txt` Path A handles fresh installs. `LLM.txt` Path B (`## Globa

 5. Gemini CLI. Sync `GEMINI.md`. Keep the extension link `~/.gemini/extensions/cognitive-lead-gemini` (28 skills). Remove duplicate `~/.gemini/{skills,agents,policies/zac.toml}`.

-6. Systemd. 16 units under `services/`, including `mcp-browser`, `acp-*`, `zen-bridge`, `brain-viewer`, `web-shell`, and `code-server`. Sync units, `daemon-reload`, and restart in order. Never restart the self ACP daemon or OpenCode mid-turn. Verify with `diff -rq` and `is-active`.
+6. Systemd. 16 units under `services/`, including `mcp-browser`, `acp-*`, `zen-bridge`, `brain-viewer`, `web-shell`, and `code-server`. Sync units, `daemon-reload`, and restart in order. After the restart block, wait `sleep 2` before the `:8081`, `:8108`, and `:8110` health checks. Never restart the self ACP daemon or OpenCode mid-turn. Verify with `diff -rq` and `is-active`.

 7. Prompt-only Brain profiles. Sync `~/.config/opencode-brain/`, `~/.config/claude-brain/` (`chmod +x launch-brain.sh`), `~/.config/grok-brain/`, and `~/.grok/agents/cognitive-brain.md`. Never copy `cognitive-brain.md` into `~/.config/opencode/agents/`.
+
+Hands boundary: Hands runs repo preflight and read-only drift verification. Host-dir file sync and `mcp-brain.service` / self-ACP restarts execute from the Manager's host shell, never mid-`brain_turn`.
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 17c9eca..f2ab35c 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -6,8 +6,13 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ## [Unreleased]

+## [10.0.0] - 2026-12-27
+
 ### Added

+- **Task 520 — Final cleanup, CWD-safe assembler, memory upgrade workflow, archive 504–519, and v10.0.0 release prep (2026-12-27):** assembler defaults now resolve from the repository root, leftover manual-prompt references were removed, five upgrade memory shards were refreshed, completed tasks 504–519 were archived, and the Manager push script was generated without tagging or pushing. `system-prompt.md` version unchanged (`10.0.0`).
+
+
 - **Task 516 — Harness-agnostic Hands Working lamp and relay prose directive (2026-12-27):** Brain ACP Chat `?v=21` hydrates `#relay-working-badge` from `active_handoff` and `relay_handoff`, then settles it on `relay_handoff_acked`. Assisted and auto sessions prepend `ACP_CHAT_RELAY_AUTO_DIRECTIVE` at runtime without editing prompt files.

 - **Task 512 — Passive friction sensor, retrospective digest, and Manager-gated HQ exporter (`v9.106.0`) (2026-12-27):** added stdlib-only `mcp-context-server/friction_sensor.py`, three `CustomContext` tools (`record_friction_event`, `build_retrospective_digest`, `export_hq_sensor_issue`), fail-soft hooks in `qa_transition`, `commit_and_clean_task`, and `relay_v2.py`, plus workspace `--body-file` export under `tasks/.sessions/`. Bumped `<system_version>` from `9.105.0` to `9.106.0` before prompt rebuild.
diff --git a/LLM.txt b/LLM.txt
index ea55f96..83a20e4 100644
--- a/LLM.txt
+++ b/LLM.txt
@@ -137,10 +137,11 @@ done
 mkdir -p ~/.config/opencode/skills
 ```

-> `zen-bridge` is not an MCP server — it is the loopback gateway sidecar the
-> Brain Bridge calls as its provider (`BRAIN_API_BASE` → `127.0.0.1:8081`).
-> It is installed globally alongside the servers so one provisioning pass
-> covers both. See the copy block below and `docs/zen-bridge.md`.
+> `zen-bridge` is not an MCP server — it is the loopback gateway sidecar on
+> `127.0.0.1:8081`. It is installed globally alongside the servers so one
+> provisioning pass covers both. See the copy block below and `docs/zen-bridge.md`.
+> `mcp-brain-bridge` uses `manual | relay` (`COGNITIVE_MODE=relay`,
+> `BRAIN_VIEWER_URL`, `BRAIN_VIEWER_TOKEN_FILE`), not retired provider credentials.

 ---

@@ -186,8 +187,10 @@ cp /tmp/cognitive-lead-hq/docs/opencode-shell-strategy.md ~/.config/opencode/ope
 # --- credentials: create the repo .env, then seed it globally ---------------
 # 1. Create the repo .env from the template and fill the keys:
 #      cp /tmp/cognitive-lead-hq/.env.example /tmp/cognitive-lead-hq/.env
-#      # edit: BRAIN_API_BASE, BRAIN_API_KEY, (optional) BRAIN_MODEL,
+#      # edit: COGNITIVE_MODE, BRAIN_VIEWER_URL, BRAIN_VIEWER_TOKEN_FILE,
 #      #       TELEGRAM_*
+#      # mcp-brain-bridge accepts manual | relay. Set COGNITIVE_MODE=relay
+#      # only after the Brain ACP Chat token file exists.
 #    The MCP servers self-load .env at import in this order (first match wins):
 #      <server-dir>/.env  ->  <server-dir>/../.env  ->  <cwd>/.env
 #    - repo runs use /tmp/cognitive-lead-hq/.env (= <server-dir>/../.env)
@@ -1002,7 +1005,7 @@ After completing all steps, verify:
 - [ ] `docker pull ghcr.io/mokhtarabadi/blowsh-mcp:latest` succeeds (or `docker` not installed → blowsh stays disabled, document it); `blowsh-singleton` runs and returns a Cloudflare trace through `fetch_web` (direct exit unless you configured a proxy; see `docs/blowsh-proxy-options.md`)
 - [ ] `~/.config/opencode/mcp-telegram-server/main.py` exists if telegram enabled (`ls $HOME/.config/opencode/mcp-telegram-server/main.py`); otherwise server stays `enabled:false` and no crash
 - [ ] Telegram smoke check (only if `TELEGRAM_SESSION_STRING` set): `telegram_get_messages` or `list_accounts` returns without `No Telegram session configured`
-- [ ] `.env` is seeded (repo-root `.env` for CLI runs and `~/.config/opencode/.env` for the singleton services; `chmod 600`) — verify `grep -c BRAIN_API_KEY .env ~/.config/opencode/.env`
+- [ ] `.env` is seeded (repo-root `.env` for CLI runs and `~/.config/opencode/.env` for the singleton services; `chmod 600`) — verify `grep -c BRAIN_VIEWER_URL .env ~/.config/opencode/.env`
 - [ ] `docs/telegram-setup.md` exists and is linked from `README.md` and this file
 - [ ] Start each local MCP server to verify it launches without errors (direct venv form):
   ```bash
@@ -1082,7 +1085,7 @@ chmod +x ~/.config/opencode/scripts/acp_daemon.py ~/.config/opencode/scripts/acp
 for srv in mcp-context-server mcp-memory-server mcp-lint-server mcp-brain-bridge mcp-planner-server; do
   (cd "$HOME/.config/opencode/$srv" && uv sync --frozen)
 done
-  (cd "$HOME/.config/opencode/zen-bridge" && uv sync --frozen)
+(cd "$HOME/.config/opencode/zen-bridge" && uv sync --frozen)
 rm -f ~/.config/opencode/mcp-brain-bridge/{jev_adapter,jev_live,loop_guard,session_ledger}.py
 ```

@@ -1228,6 +1231,7 @@ fi
 mkdir -p ~/.config/opencode-brain ~/.config/claude-brain/prompts ~/.config/claude-brain/scripts ~/.config/grok-brain/.grok
 cp -a "$REPO_ROOT/harnesses/cognitive-lead-opencode/brain-profile/." ~/.config/opencode-brain/
 cp "$REPO_ROOT/harnesses/cognitive-lead-claude/prompts/system-prompt.md" ~/.config/claude-brain/prompts/
+rm -f ~/.config/claude-brain/prompts/system-prompt.manual.md
 cp "$REPO_ROOT/harnesses/cognitive-lead-claude/scripts/launch-brain.sh" ~/.config/claude-brain/scripts/
 chmod +x ~/.config/claude-brain/scripts/launch-brain.sh
 cp "$REPO_ROOT/harnesses/cognitive-lead-grok/brain-profile/.grok/config.toml" ~/.config/grok-brain/.grok/config.toml
@@ -1274,8 +1278,11 @@ systemctl --user restart mcp-lint mcp-context mcp-memory mcp-brain mcp-planner m
 if [ -f "$HOME/.config/opencode/mcp-telegram-server/main.py" ]; then
   systemctl --user restart mcp-telegram
 fi
+sleep 2
 ```

+Wait two seconds after the restart block so U8 health checks do not race unit startup. Hands runs repo preflight and read-only drift verification. Host-dir file sync and `mcp-brain.service` / self-ACP restarts execute from the Manager's host shell, never mid-`brain_turn`.
+
 Copying a unit file must not replace `~/.config/systemd/user/*.service.d/override.conf`.

 Relay-mode cutover: inspect `mcp-brain.service.d/override.conf` because `COGNITIVE_MODE` wins over `.opencode/cognitive-mode.json`. Keep `cognitive-lead-hq/.opencode/cognitive-mode.json` at `"manual"` and set `COGNITIVE_MODE=relay` in that override for HQ, or set `"mode": "relay"` in a downstream project's `.opencode/cognitive-mode.json`. Mint `~/.config/opencode/brain-viewer-relay.token` (`0600`) if it is missing.
@@ -1291,6 +1298,8 @@ set -euo pipefail
 diff -q "$REPO_ROOT/system-prompt.md" ~/.config/opencode/system-prompt.md
 test ! -e ~/.config/opencode/system-prompt.manual.md
 test ! -d ~/.config/opencode/build/stage-prompts
+for f in jev_adapter.py jev_live.py loop_guard.py session_ledger.py; do test ! -e "$HOME/.config/opencode/mcp-brain-bridge/$f"; done
+~/.config/opencode/mcp-brain-bridge/.venv/bin/python -c "import importlib.util; assert importlib.util.find_spec('litellm') is None; print('LITELLM_ABSENT')"
 diff -q "$REPO_ROOT/agents/cognitive-executor.md" ~/.config/opencode/agents/cognitive-executor.md
 diff -q "$REPO_ROOT/agents/cognitive-discovery.md" ~/.config/opencode/agents/cognitive-discovery.md
 diff -q "$REPO_ROOT/mcp-brain-bridge/relay_v2.py" ~/.config/opencode/mcp-brain-bridge/relay_v2.py
diff --git a/agents/cognitive-executor.md b/agents/cognitive-executor.md
index 86321f6..81ea79a 100644
--- a/agents/cognitive-executor.md
+++ b/agents/cognitive-executor.md
@@ -739,7 +739,7 @@ task file.

 ### Relay Mode Protocol (COGNITIVE_MODE=relay / mode: "relay")

-When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay instead of the direct provider bridge. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.
+When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.

 - **Executing inbox handoff pointers:** On `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`, confirm the file is a regular file inside `tasks/.relay/inbox/` (never follow symlinks or paths outside the workspace), read its XML body, validate against `AGENTS.md`, and execute its phases mechanically.
 - **Follow-up ack & spin guard:** When chaining a QA or review `brain_turn` (`include_diff=True`) after executing an inbox handoff, place `Handoff-ID: <handoff_id>` on the first line of the `brain_turn` prompt. The bridge computes the staged `diff_hash`, posts the ack automatically, and halts with `RELAY_PAUSED` if three identical diffs trigger the spin guard.
diff --git a/brain-viewer/acp_bridge.py b/brain-viewer/acp_bridge.py
index 820678b..2171d45 100644
--- a/brain-viewer/acp_bridge.py
+++ b/brain-viewer/acp_bridge.py
@@ -38,7 +38,7 @@ ACP_CHAT_OPENUI_REMINDER = (
 )

 # Option O1: inject relay courier prose at runtime for assisted/auto sessions.
-# Editing system-prompt.manual.md would change every manual courier session and
+# Editing system-prompt.md would change every manual courier session and
 # is outside this viewer's prompt-file boundary. Session-scoped injection keeps
 # human approval gates intact while stopping copy-paste ferry instructions.
 ACP_CHAT_RELAY_AUTO_DIRECTIVE = (
@@ -285,7 +285,7 @@ def _gemini_brain_env(repo_root: Path) -> dict[str, str]:
     prompt_candidates = (
         Path.home() / ".gemini" / "extensions" / "cognitive-lead-gemini" / "prompts" / "brain.md",
         repo_root / "harnesses" / "cognitive-lead-gemini" / "prompts" / "brain.md",
-        repo_root / "system-prompt.manual.md",
+        repo_root / "system-prompt.md",
     )
     prompt_file = next((p for p in prompt_candidates if p.is_file()), None)
     if prompt_file is None:
diff --git a/docs/architecture.md b/docs/architecture.md
index b8c3d78..a577f48 100644
--- a/docs/architecture.md
+++ b/docs/architecture.md
@@ -18,7 +18,7 @@ Two operating modes are selected by `.opencode/cognitive-mode.json` (`manual` de
 ### Relay Mode (Brain ACP Chat API v2, Opt-In)

 - Set `mode` to `relay` in `.opencode/cognitive-mode.json`, or set `COGNITIVE_MODE=relay`.
-- `relay_v2.py` calls the loopback brain-viewer API v2 instead of the direct provider bridge.
+- `relay_v2.py` calls the loopback brain-viewer API v2.
 - Executable Hands XML is exported only as provenance-locked `tasks/.relay/inbox/<handoff_id>.xml` pointers.
 - A follow-up `Handoff-ID:` line makes the relay client post `/relay/ack` with the staged `diff_hash` spin guard.
 - Paused or capped sessions fail closed as `RELAY_PAUSED`; unapproved exports fail closed as `RELAY_APPROVAL_REQUIRED`.
diff --git a/docs/history/milestone-29-summary.md b/docs/history/milestone-29-summary.md
new file mode 100644
index 0000000..f078023
--- /dev/null
+++ b/docs/history/milestone-29-summary.md
@@ -0,0 +1,174 @@
+# Milestone 29 Summary
+
+**Date:** 2026-12-27
+**Tasks Compacted:** 16
+**Version Range:** 9.104.2 → 10.0.0
+**Release Notes:** See [`CHANGELOG.md`](../../CHANGELOG.md) (`## [10.0.0] - 2026-12-27`)
+
+## Source Distribution
+
+| Source       | Count |
+| ------------ | ----- |
+| manager      | 13    |
+| orchestrator | 3     |
+| telegram     | 0     |
+
+## Architectural Changes
+
+- **Brain ACP Chat Relay:** API v2 auth, CSRF, project binding, provenance-locked inbox export, clean-room `brain_turn` relay client, safe tmux pointer delivery, auto-loop pause, Telegram gate pings, Hands Working lamp, and human-gate idle.
+- **Prompt unification:** one canonical `system-prompt.md` at `10.0.0` replaced the manual twin and stage artifacts. Legacy LiteLLM automatic transport was retired, and cognitive mode locked to `manual | relay`.
+- **Brain Chat and Web Shell UI:** unified typography, multi-voice drafts, icon-first controls, installable PWA, login accessibility, and graceful SSE shutdown.
+- **Observability and self-improvement:** passive friction sensor, retrospective digest, Manager-gated HQ exporter, and closure XML classification hardening.
+- **Release baseline:** `v9.104.2` archived Milestone 28 and consolidated project memory before the later `10.0.0` prompt rewrite.
+
+## Files Modified
+
+| File | Change |
+| ---- | ------ |
+| `brain-viewer/` | API v2, relay inbox, tmux delivery, Hands Working lamp, PWA, voice, and SSE shutdown |
+| `mcp-brain-bridge/` | Relay client, pause/ack spin guard, and LiteLLM retirement |
+| `system-prompt.md` | Unified prompt at `10.0.0` |
+| `agents/`, `skill-templates/`, `harnesses/` | Relay executor contracts and rebuilt bundles |
+| `LLM.txt` | Install and upgrade workflow for the unified prompt and relay cutover |
+| `.opencode/memory/` | Memory consolidation during the `9.104.2` release |
+| `DESIGN.md` | Typography, icon, and PWA contracts |
+
+## Criteria Met
+
+| Task | Acceptance Criteria | Status |
+| ---- | ------------------- | ------ |
+| 504 | Memory bank consolidated and Milestone 28 archived for `v9.104.2` | Met |
+| 505 | Unified typography, multi-voice drafts, and Web Shell reconnect shipped | Met |
+| 506 | Icon-first controls and installable PWA shipped on both surfaces | Met |
+| 507 | Brain viewer API v2 auth, CSRF, and relay inbox shipped | Met |
+| 508 | Clean-room relay `brain_turn` client shipped | Met |
+| 509 | Safe tmux pointer delivery, auto-loop pause, and Telegram pings shipped | Met |
+| 510 | Prompt and executor upgrades landed at `9.105.0` | Met |
+| 511 | Relay execution loop, agents, skills, and `LLM.txt` synced | Met |
+| 512 | Friction sensor, digest, and Manager-gated exporter shipped | Met |
+| 513 | brain-viewer httpx unit dependency and graceful SSE shutdown fixed | Met |
+| 514 | Closure XML classification and relay observability fixed | Met |
+| 515 | Full-auto relay chaining, UI feedback, and test parity fixed | Met |
+| 516 | Hands Working lamp, relay prose directive, and login a11y fixed | Met |
+| 517 | Relay human-gate idle and closure provenance fixed | Met |
+| 518 | Legacy LiteLLM Brain runtime retired | Met |
+| 519 | System prompt unified and automatic artifacts retired | Met |
+
+## Tasks Compacted
+
+| File | Title | Type | Source | Goal |
+| ---- | ----- | ---- | ------ | ---- |
+| `504-release-v9-104-2-archive-milestone-28-and-memory-cleanup.md` | Task 504: Release v9.104.2, Milestone 28 archive, and memory cleanup | chore | manager | Archive Milestone 28, consolidate memory, and prepare the `v9.104.2` release. |
+| `505-unified-typography-multi-voice-and-web-shell-reconnect.md` | Task 505: Unified typography, Brain Chat multi-voice drafts, and Web Shell auto-reconnect | feature | manager | Unify typography, add multi-voice drafts, and reconnect the Web Shell. |
+| `506-icon-buttons-and-installable-pwa.md` | Task 506: Icon-first buttons and Chrome-installable PWA across Brain ACP Chat and Web Shell | feature | manager | Replace text chrome with icon controls and enable installable PWAs. |
+| `507-brain-viewer-api-v2-auth-csrf-and-relay-inbox.md` | Task 507: Brain viewer API v2 auth, CSRF, and relay inbox | feature | manager | Harden Brain ACP Chat with API v2 auth, CSRF, and relay inbox export. |
+| `508-clean-room-brain-turn-v2-relay-client.md` | Task 508: Clean-room brain_turn v2 relay client over brain-viewer API v2 | feature | manager | Route relay `brain_turn` through the loopback Brain ACP Chat API. |
+| `509-safe-tmux-delivery-autoloop-and-telegram-pings.md` | Task 509: Safe tmux pointer delivery, auto-loop kill switch, and Telegram gate pings | feature | manager | Deliver verified tmux pointers, pause auto-loops, and send gate pings. |
+| `510-prompt-and-executor-upgrades-v9-105-0.md` | Task 510: Prompt and Executor Upgrades (v9.105.0) | feature | manager | Ship `v9.105.0` prompt and executor upgrades across harnesses. |
+| `511-tri-mode-relay-executor-skills-and-llm-txt-sync.md` | Task 511: Tri-Mode relay Execution Loop, Agents/Skills, and LLM.txt Sync | feature | manager | Close the relay execution loop and sync agents, skills, and `LLM.txt`. |
+| `512-passive-friction-sensor-and-hq-exporter.md` | Task 512: Passive friction sensor, retrospective digest, and Manager-gated HQ exporter (v9.106.0) | feature | manager | Record friction, build retrospectives, and gate HQ issue export. |
+| `513-brain-viewer-httpx-unit-and-graceful-sse-shutdown.md` | Task 513: Fix brain-viewer systemd httpx dependency and graceful SSE shutdown | bug | manager | Fix the brain-viewer unit dependency and graceful SSE shutdown. |
+| `514-fix-closure-xml-classification-and-relay-observability.md` | Task 514: Fix closure XML classification and relay auto-delivery observability | bug | manager | Classify closure XML fail-closed and publish relay delivery reasons. |
+| `515-full-auto-relay-chaining-ui-feedback-and-test-parity.md` | Task 515: Full-auto relay chaining, Brain ACP Chat UI feedback, and test venv parity | bug | manager | Fix relay auto-chaining, chat UI feedback, and test venv discovery. |
+| `516-hands-working-lamp-relay-prose-and-login-a11y.md` | Task 516: Harness-agnostic Hands Working lamp, relay prose directive, and login a11y fix | feature | manager | Add the Hands Working lamp, relay prose directive, and login a11y fix. |
+| `517-relay-human-gate-idle-and-closure-provenance.md` | Task 517: Relay human-gate idle contract and closure provenance | bug | orchestrator | Idle on relay human gates and keep closure provenance after a blocked export. |
+| `518-retire-legacy-litellm-brain-runtime.md` | Task 518: Retire legacy LiteLLM Brain runtime | refactor | orchestrator | Retire LiteLLM automatic transport and lock modes to `manual \| relay`. |
+| `519-unify-system-prompt-retire-automatic-artifacts.md` | Task 519: Unify system prompt and retire automatic artifacts | refactor | orchestrator | Ship one `system-prompt.md` and retire the manual twin and stage artifacts. |
+
+## Individual Task Summaries
+
+### Task 504: Release v9.104.2, Milestone 28 archive, and memory cleanup
+
+- **Type:** chore
+- **Source:** manager
+- **Reasoning:** Archived Milestone 28, consolidated memory, and prepared the `v9.104.2` Manager push script.
+
+### Task 505: Unified typography, Brain Chat multi-voice drafts, and Web Shell auto-reconnect
+
+- **Type:** feature
+- **Source:** manager
+- **Reasoning:** Unified type scale and zoom, added multi-voice drafts, and shipped two-tier Web Shell reconnect.
+
+### Task 506: Icon-first buttons and Chrome-installable PWA
+
+- **Type:** feature
+- **Source:** manager
+- **Reasoning:** Replaced text chrome with accessible icon controls and enabled installable PWAs on both surfaces.
+
+### Task 507: Brain viewer API v2 auth, CSRF, and relay inbox
+
+- **Type:** feature
+- **Source:** manager
+- **Reasoning:** Added loopback Bearer tokens, CSRF, project binding, and provenance-locked inbox export.
+
+### Task 508: Clean-room brain_turn v2 relay client
+
+- **Type:** feature
+- **Source:** manager
+- **Reasoning:** Routed relay turns through brain-viewer API v2 and exported Hands XML only after provenance checks.
+
+### Task 509: Safe tmux pointer delivery, auto-loop kill switch, and Telegram gate pings
+
+- **Type:** feature
+- **Source:** manager
+- **Reasoning:** Pasted verified one-line inbox pointers, capped auto-loops, and added privacy-safe gate pings.
+
+### Task 510: Prompt and Executor Upgrades (v9.105.0)
+
+- **Type:** feature
+- **Source:** manager
+- **Reasoning:** Shipped blueprint continuity, voice-to-text normalization, and always-English executor enforcement.
+
+### Task 511: Tri-Mode relay Execution Loop, Agents/Skills, and LLM.txt Sync
+
+- **Type:** feature
+- **Source:** manager
+- **Reasoning:** Added relay pause classification, handoff acks, and synced executor, skills, and `LLM.txt`.
+
+### Task 512: Passive friction sensor, retrospective digest, and Manager-gated HQ exporter
+
+- **Type:** feature
+- **Source:** manager
+- **Reasoning:** Added the friction sensor, retrospective digest, and Manager-gated HQ exporter.
+
+### Task 513: Fix brain-viewer systemd httpx dependency and graceful SSE shutdown
+
+- **Type:** bug
+- **Source:** manager
+- **Reasoning:** Restored the httpx launch dependency and closed SSE streams on shutdown.
+
+### Task 514: Fix closure XML classification and relay auto-delivery observability
+
+- **Type:** bug
+- **Source:** manager
+- **Reasoning:** Replaced substring closure detection with clause-aware fail-closed classification.
+
+### Task 515: Full-auto relay chaining, Brain ACP Chat UI feedback, and test venv parity
+
+- **Type:** bug
+- **Source:** manager
+- **Reasoning:** Authorized inbox-pointer Relay Mode chaining and surfaced relay UI feedback.
+
+### Task 516: Harness-agnostic Hands Working lamp, relay prose directive, and login a11y fix
+
+- **Type:** feature
+- **Source:** manager
+- **Reasoning:** Added the live Hands Working lamp and stopped hidden login glyph leaks.
+
+### Task 517: Relay human-gate idle contract and closure provenance
+
+- **Type:** bug
+- **Source:** orchestrator
+- **Reasoning:** Stopped question-tool use on relay human gates and preserved closure provenance.
+
+### Task 518: Retire legacy LiteLLM Brain runtime
+
+- **Type:** refactor
+- **Source:** orchestrator
+- **Reasoning:** Removed the LiteLLM automatic transport and locked cognitive mode to `manual | relay`.
+
+### Task 519: Unify system prompt and retire automatic artifacts
+
+- **Type:** refactor
+- **Source:** orchestrator
+- **Reasoning:** Shipped one `system-prompt.md` at `10.0.0` and retired the manual twin and stage artifacts.
diff --git a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
index ae52979..2b69fd6 100644
--- a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
@@ -720,7 +720,7 @@ task file.

 ### Relay Mode Protocol (COGNITIVE_MODE=relay / mode: "relay")

-When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay instead of the direct provider bridge. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.
+When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.

 - **Executing inbox handoff pointers:** On `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`, confirm the file is a regular file inside `tasks/.relay/inbox/` (never follow symlinks or paths outside the workspace), read its XML body, validate against `AGENTS.md`, and execute its phases mechanically.
 - **Follow-up ack & spin guard:** When chaining a QA or review `brain_turn` (`include_diff=True`) after executing an inbox handoff, place `Handoff-ID: <handoff_id>` on the first line of the `brain_turn` prompt. The bridge computes the staged `diff_hash`, posts the ack automatically, and halts with `RELAY_PAUSED` if three identical diffs trigger the spin guard.
diff --git a/harnesses/cognitive-lead-claude/README.md b/harnesses/cognitive-lead-claude/README.md
index 4eb71a7..b783804 100644
--- a/harnesses/cognitive-lead-claude/README.md
+++ b/harnesses/cognitive-lead-claude/README.md
@@ -12,4 +12,4 @@ Scaffolded plugin and ACP integration bundle for running Anthropic Claude Code (

 ## Prompt-only Brain launcher

-This bundle also ships the prompt-only Brain inputs, generated by `scripts/build_antigravity_plugin.py`: `prompts/system-prompt.manual.md` (verbatim copy of the built manual prompt) and `scripts/launch-brain.sh`. The launcher runs the installed `claude` binary with `--system-prompt-file` pointing at the prompt copy (replacing the entire default prompt), `--tools ""` plus `--disallowedTools "mcp__*"` so no built-in or MCP tool is offered, an empty strict MCP configuration, and `--setting-sources ""` so no user, project, or local settings layer (including instruction files) loads. Managed settings still apply at the platform level. Copy `prompts/` and `scripts/launch-brain.sh` to `~/.config/claude-brain/` during global sync; the `claude-brain` shell launcher prefers that installed copy and falls back to the bundle copy.
+This bundle also ships the prompt-only Brain inputs, generated by `scripts/build_antigravity_plugin.py`: `prompts/system-prompt.md` (verbatim copy of the built unified prompt) and `scripts/launch-brain.sh`. The launcher runs the installed `claude` binary with `--system-prompt-file` pointing at the prompt copy (replacing the entire default prompt), `--tools ""` plus `--disallowedTools "mcp__*"` so no built-in or MCP tool is offered, an empty strict MCP configuration, and `--setting-sources ""` so no user, project, or local settings layer (including instruction files) loads. Managed settings still apply at the platform level. Copy `prompts/` and `scripts/launch-brain.sh` to `~/.config/claude-brain/` during global sync; the `claude-brain` shell launcher prefers that installed copy and falls back to the bundle copy.
diff --git a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
index def0074..cce58bd 100644
--- a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
@@ -704,7 +704,7 @@ task file.

 ### Relay Mode Protocol (COGNITIVE_MODE=relay / mode: "relay")

-When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay instead of the direct provider bridge. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.
+When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.

 - **Executing inbox handoff pointers:** On `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`, confirm the file is a regular file inside `tasks/.relay/inbox/` (never follow symlinks or paths outside the workspace), read its XML body, validate against `AGENTS.md`, and execute its phases mechanically.
 - **Follow-up ack & spin guard:** When chaining a QA or review `brain_turn` (`include_diff=True`) after executing an inbox handoff, place `Handoff-ID: <handoff_id>` on the first line of the `brain_turn` prompt. The bridge computes the staged `diff_hash`, posts the ack automatically, and halts with `RELAY_PAUSED` if three identical diffs trigger the spin guard.
diff --git a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
index c5c173e..ed00905 100644
--- a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
@@ -704,7 +704,7 @@ task file.

 ### Relay Mode Protocol (COGNITIVE_MODE=relay / mode: "relay")

-When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay instead of the direct provider bridge. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.
+When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.

 - **Executing inbox handoff pointers:** On `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`, confirm the file is a regular file inside `tasks/.relay/inbox/` (never follow symlinks or paths outside the workspace), read its XML body, validate against `AGENTS.md`, and execute its phases mechanically.
 - **Follow-up ack & spin guard:** When chaining a QA or review `brain_turn` (`include_diff=True`) after executing an inbox handoff, place `Handoff-ID: <handoff_id>` on the first line of the `brain_turn` prompt. The bridge computes the staged `diff_hash`, posts the ack automatically, and halts with `RELAY_PAUSED` if three identical diffs trigger the spin guard.
diff --git a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
index a622417..3835f4c 100644
--- a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
@@ -702,7 +702,7 @@ task file.

 ### Relay Mode Protocol (COGNITIVE_MODE=relay / mode: "relay")

-When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay instead of the direct provider bridge. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.
+When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.

 - **Executing inbox handoff pointers:** On `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`, confirm the file is a regular file inside `tasks/.relay/inbox/` (never follow symlinks or paths outside the workspace), read its XML body, validate against `AGENTS.md`, and execute its phases mechanically.
 - **Follow-up ack & spin guard:** When chaining a QA or review `brain_turn` (`include_diff=True`) after executing an inbox handoff, place `Handoff-ID: <handoff_id>` on the first line of the `brain_turn` prompt. The bridge computes the staged `diff_hash`, posts the ack automatically, and halts with `RELAY_PAUSED` if three identical diffs trigger the spin guard.
diff --git a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
index 6632d37..0b2ca06 100644
--- a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
@@ -700,7 +700,7 @@ task file.

 ### Relay Mode Protocol (COGNITIVE_MODE=relay / mode: "relay")

-When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay instead of the direct provider bridge. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.
+When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.

 - **Executing inbox handoff pointers:** On `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`, confirm the file is a regular file inside `tasks/.relay/inbox/` (never follow symlinks or paths outside the workspace), read its XML body, validate against `AGENTS.md`, and execute its phases mechanically.
 - **Follow-up ack & spin guard:** When chaining a QA or review `brain_turn` (`include_diff=True`) after executing an inbox handoff, place `Handoff-ID: <handoff_id>` on the first line of the `brain_turn` prompt. The bridge computes the staged `diff_hash`, posts the ack automatically, and halts with `RELAY_PAUSED` if three identical diffs trigger the spin guard.
diff --git a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
index 9b89bc1..598d729 100644
--- a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
@@ -701,7 +701,7 @@ task file.

 ### Relay Mode Protocol (COGNITIVE_MODE=relay / mode: "relay")

-When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay instead of the direct provider bridge. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.
+When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.

 - **Executing inbox handoff pointers:** On `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`, confirm the file is a regular file inside `tasks/.relay/inbox/` (never follow symlinks or paths outside the workspace), read its XML body, validate against `AGENTS.md`, and execute its phases mechanically.
 - **Follow-up ack & spin guard:** When chaining a QA or review `brain_turn` (`include_diff=True`) after executing an inbox handoff, place `Handoff-ID: <handoff_id>` on the first line of the `brain_turn` prompt. The bridge computes the staged `diff_hash`, posts the ack automatically, and halts with `RELAY_PAUSED` if three identical diffs trigger the spin guard.
diff --git a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
index 85ad4f5..8851acd 100644
--- a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
@@ -700,7 +700,7 @@ task file.

 ### Relay Mode Protocol (COGNITIVE_MODE=relay / mode: "relay")

-When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay instead of the direct provider bridge. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.
+When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.

 - **Executing inbox handoff pointers:** On `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`, confirm the file is a regular file inside `tasks/.relay/inbox/` (never follow symlinks or paths outside the workspace), read its XML body, validate against `AGENTS.md`, and execute its phases mechanically.
 - **Follow-up ack & spin guard:** When chaining a QA or review `brain_turn` (`include_diff=True`) after executing an inbox handoff, place `Handoff-ID: <handoff_id>` on the first line of the `brain_turn` prompt. The bridge computes the staged `diff_hash`, posts the ack automatically, and halts with `RELAY_PAUSED` if three identical diffs trigger the spin guard.
diff --git a/harnesses/cognitive-lead-opencode/README.md b/harnesses/cognitive-lead-opencode/README.md
index d4bb161..5668fb4 100644
--- a/harnesses/cognitive-lead-opencode/README.md
+++ b/harnesses/cognitive-lead-opencode/README.md
@@ -7,7 +7,7 @@ Packages the canonical OpenCode V2 Hands configuration (`default_agent: "cogniti
 - `plugin.json`: Unique plugin manifest (`"name": "cognitive-lead-opencode"`).
 - `opencode.json.template`: Canonical OpenCode V2 configuration (`default_agent: "cognitive-executor"`, 8 remote MCP singletons on `127.0.0.1:8101-8103, 8105-8109`, and V2 `permission` rules).
 - `agents/cognitive-executor.md` & `agents/cognitive-discovery.md`: Generated verbatim from `agents/*.md` by `scripts/build_antigravity_plugin.py`.
-- `agents/cognitive-brain.md` & `brain-profile/`: Prompt-only Brain agent generated verbatim from `system-prompt.manual.md` (deny-all primary agent, no banner inside the prompt body), plus an isolated profile whose `opencode.json` sets `default_agent: "cognitive-brain"`. The Brain profile installs to `~/.config/opencode-brain/`, never into the main profile.
+- `agents/cognitive-brain.md` & `brain-profile/`: Prompt-only Brain agent generated verbatim from `system-prompt.md` (deny-all primary agent, no banner inside the prompt body), plus an isolated profile whose `opencode.json` sets `default_agent: "cognitive-brain"`. The Brain profile installs to `~/.config/opencode-brain/`, never into the main profile.
 - `skills/*/`: All 25 HQ skills generated verbatim from `skill-templates/*/`.
 - `scripts/zac_guard.py`: Shared Zero-Autonomous-Commit command guard helper.

diff --git a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
index 86321f6..81ea79a 100644
--- a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
@@ -739,7 +739,7 @@ task file.

 ### Relay Mode Protocol (COGNITIVE_MODE=relay / mode: "relay")

-When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay instead of the direct provider bridge. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.
+When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.

 - **Executing inbox handoff pointers:** On `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`, confirm the file is a regular file inside `tasks/.relay/inbox/` (never follow symlinks or paths outside the workspace), read its XML body, validate against `AGENTS.md`, and execute its phases mechanically.
 - **Follow-up ack & spin guard:** When chaining a QA or review `brain_turn` (`include_diff=True`) after executing an inbox handoff, place `Handoff-ID: <handoff_id>` on the first line of the `brain_turn` prompt. The bridge computes the staged `diff_hash`, posts the ack automatically, and halts with `RELAY_PAUSED` if three identical diffs trigger the spin guard.
diff --git a/scripts/DECISIONS.md b/scripts/DECISIONS.md
index dc5285a..7d7551e 100644
--- a/scripts/DECISIONS.md
+++ b/scripts/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: scripts

+## [2026-12-27] ADR-025: Assembler defaults resolve from the repository root
+
+- **Context:** `assemble()`, `check_freshness()`, and the CLI defaulted to CWD-relative `prompts/` and `system-prompt.md`, so `--check` failed when launched from outside the repository.
+- **Decision:** Define `REPO_ROOT` from the assembler file location and use repository-absolute defaults for output, fragments, shared partials, and the manifest. Explicit caller and test path overrides stay supported.
+- **Consequences:** Upgrade and release checks can run from `/tmp` without a prior `cd` into the checkout. A missing repository layout still fails loud.
+- **Rollback:** Restore the previous CWD-relative default strings.
+
 ## [2026-12-27] ADR-024: Assembler and harness builder ship one system prompt

 - **Context:** The assembler still offered mode and stage flags, and the harness builder copied `system-prompt.manual.md` into Brain profiles.
diff --git a/scripts/README.md b/scripts/README.md
index 1092722..35d0ddb 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -20,7 +20,7 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 - `web-shell-reconnect.js` — Automatic two-tier WebSocket reconnect engine (Node-testable `createReconnectController`, `GRACE_MS=400`, `GET /token` probe with exponential backoff `1s..15s`, Tier 1 synthetic `Enter`, Tier 2 `3-per-60s` bounded reload guard in `sessionStorage` `clws_reload_guard_v1`, standalone `#web-shell-reconnect-banner` using `DESIGN.md` tokens, zero `innerHTML`, works under both `SIDEBAR=1` and `SIDEBAR=0`, exposes `win.__clwsReconnect`). See `docs/web-shell.md` and ADR-022.
 - `web-shell.tmux.conf` — Canonical tmux persistence config, installed as `~/.config/tmux/tmux.conf`: `tmux-resurrect` + `tmux-continuum` settings with `if-shell`-guarded plugin sourcing and the bounded `run-shell -b` restore wrapper. See ADR-015.
 - `gemini_oauth_login.py` — Single-shot Gemini CLI OAuth login for headless hosts: reads the client id/secret from the installed bundle, one stable PKCE S256 challenge, no TUI timer or retry-with-new-challenge, Google's exact error body on failure, and writes `~/.gemini/oauth_creds.json` in the CLI's own credential shape. `--state`/`--exchange` split the URL step from the code step.
-- `prompt-build/assemble_system_prompt.py` — Assembles `system-prompt.md` from `prompts/` in `manifest.txt` order, splices the seven persona slices, and rejects leftover mode tags. `--check` gates only the unified prompt and fails if a retired manual prompt, stage manifest, or stage artifact is still present.
+- `prompt-build/assemble_system_prompt.py` — Assembles `system-prompt.md` from `prompts/` in `manifest.txt` order, splices the seven persona slices, and rejects leftover mode tags. Default input and output paths resolve from the repository root, so `--check` succeeds from any working directory. `--check` gates only the unified prompt and fails if a retired manual prompt, stage manifest, or stage artifact is still present.
 - `prompt-build/split_system_prompt.py` — Splits an assembled prompt back into fragment sources.
 - `format-guard.sh` — OpenCode formatter guard: dispatches Markdown/code formatting (prettier, ruff, shfmt) on `write`/`edit`/`patch` while skipping byte-sensitive artifacts (fragments, shared partials, assembled prompts, task files with injected diffs).
 - `acp_daemon.py` — Persistent ACP v1 Unix-socket multiplexer (stdlib-only): owns one long-lived agent child per name in its own POSIX session (`start_new_session=True`, `os.killpg` teardown) behind a `0600` socket in a `0700` runtime dir, caches `initialize`, buffers offline session updates for replay on `session/load`, and queues agent permission requests while detached. Subcommands: `serve <name> -- <cmd...>`, `attach <name>`, `status [name] [--json]` (5 default targets: `opencode`, `agy`, `grok`, `cursor`, `gemini`), `stop <name>`. Closes client writers before `server.wait_closed()` and returns `0` on intentional stops (`SIGTERM`, `SIGINT`, `_acpmux/stop`) while returning `1` on unexpected child crashes. Runtime dir from `ACP_DAEMON_RUNTIME_DIR`, else `$XDG_RUNTIME_DIR/cognitive-lead-acp/`, else `~/.local/state/cognitive-lead-acp/`.
@@ -31,7 +31,7 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 - Defensive shell/Python protocol: strict mode, no error masking on data commands.
 - Assembler output must be byte-identical to committed `system-prompt.md` (lint gate).
 - Version bump in `<system_version>` required on every prompt rebuild.
-- Every prompt release regenerates AND verifies the full prompt plus all eight stage artifacts before global install; `assemble_system_prompt.py --check` exits 1 on drift.
+- Every prompt release regenerates AND verifies the unified `system-prompt.md` before global install; `assemble_system_prompt.py --check` exits 1 on drift and does not depend on the process working directory.
 - Auto-format exclusions live in two places: `.prettierignore`, which prettier reads, and the `case` arm in `scripts/format-guard.sh`. Both directions are pinned by `test_format_guard_matches_prettierignore` and `test_prettierignore_covers_guard_arms`, so editing one without the other is a red test. The exclusion is defense in depth: these files are Prettier-stable today, and the guard keeps them that way rather than repairing them.
 - ACP daemon socket security: runtime dir is `0700` and daemon sockets are `0600` (bound under a restrictive umask); the daemon binds loopback Unix sockets only, never TCP, and holds zero secrets.
 - ACP stdout purity: attach mode and Zed-facing wrapper stdout carry NDJSON JSON-RPC only — the wrapper writes nothing to stdout on any error path (invalid targets fail on stderr), and the daemon drops non-JSON child stdout lines to stderr instead of forwarding them.
diff --git a/scripts/prompt-build/assemble_system_prompt.py b/scripts/prompt-build/assemble_system_prompt.py
index af83377..c2f9526 100644
--- a/scripts/prompt-build/assemble_system_prompt.py
+++ b/scripts/prompt-build/assemble_system_prompt.py
@@ -48,6 +48,15 @@ import tempfile
 from pathlib import Path
 from typing import Callable, List, Sequence

+# Anchor default paths to the repository root, not the process working directory.
+# `__file__` is `scripts/prompt-build/assemble_system_prompt.py`, so three parents
+# reach the repo root. Callers and tests may still pass explicit path overrides.
+REPO_ROOT = Path(__file__).resolve().parent.parent.parent
+DEFAULT_OUTPUT_PATH = str(REPO_ROOT / "system-prompt.md")
+DEFAULT_FRAGMENTS_DIR = str(REPO_ROOT / "prompts" / "fragments")
+DEFAULT_SHARED_DIR = str(REPO_ROOT / "prompts" / "shared")
+DEFAULT_MANIFEST_PATH = str(REPO_ROOT / "prompts" / "manifest.txt")
+
 # ---------------------------------------------------------------------------
 # Include-marker resolution
 # ---------------------------------------------------------------------------
@@ -441,10 +450,10 @@ def _build_prompt(


 def assemble(
-    output_path: str = "system-prompt.md",
-    fragments_dir: str = "prompts/fragments",
-    shared_dir: str = "prompts/shared",
-    manifest_path: str = "prompts/manifest.txt",
+    output_path: str = DEFAULT_OUTPUT_PATH,
+    fragments_dir: str = DEFAULT_FRAGMENTS_DIR,
+    shared_dir: str = DEFAULT_SHARED_DIR,
+    manifest_path: str = DEFAULT_MANIFEST_PATH,
 ) -> str:
     """Assemble system-prompt.md from fragments and include markers.

@@ -452,13 +461,19 @@ def assemble(
     slices from ``prompts/fragments/personas/manifest.txt``, and writes one
     unified prompt. ``shared_dir`` stays in the signature so callers and the
     CLI keep a stable contract; include paths resolve from the prompts parent.
+    Defaults resolve from ``REPO_ROOT`` so assembly stays correct when the
+    process CWD is outside the repository.

     Args:
-        output_path: Where to write the assembled prompt.
-        fragments_dir: Directory containing per-tag fragment files.
+        output_path: Where to write the assembled prompt. Defaults to the
+            repository ``system-prompt.md``.
+        fragments_dir: Directory containing per-tag fragment files. Defaults
+            to the repository ``prompts/fragments``.
         shared_dir: Directory containing shared partials. Kept for caller
             compatibility; include resolution uses the fragments parent.
-        manifest_path: Path to the assembly-order manifest.
+            Defaults to the repository ``prompts/shared``.
+        manifest_path: Path to the assembly-order manifest. Defaults to the
+            repository ``prompts/manifest.txt``.

     Returns:
         The assembled system-prompt text (also written to output_path).
@@ -515,18 +530,19 @@ def _retired_artifact_offenders(repo_root: Path) -> List[str]:


 def check_freshness(
-    output_path: str = "system-prompt.md",
-    fragments_dir: str = "prompts/fragments",
-    shared_dir: str = "prompts/shared",
-    manifest_path: str = "prompts/manifest.txt",
+    output_path: str = DEFAULT_OUTPUT_PATH,
+    fragments_dir: str = DEFAULT_FRAGMENTS_DIR,
+    shared_dir: str = DEFAULT_SHARED_DIR,
+    manifest_path: str = DEFAULT_MANIFEST_PATH,
 ) -> int:
     """Fail when the shipped prompt is stale or a retired artifact still exists.

     Regeneration is the only honest definition of fresh. The prompt is rebuilt
     into a throwaway directory and compared byte-for-byte against output_path,
-    so a check never rewrites the tree it audits. The repo root is inferred
-    from the fragments directory parent parent when the default layout is used,
-    otherwise from the current working directory.
+    so a check never rewrites the tree it audits. Defaults resolve from
+    ``REPO_ROOT`` so ``--check`` succeeds from any working directory. The repo
+    root is inferred from the fragments directory parent parent when that
+    layout is used, otherwise from ``REPO_ROOT``.

     Returns:
         The number of stale, missing, or retired artifacts. Zero means current.
@@ -538,7 +554,9 @@ def check_freshness(
     if frag_dir.name == "fragments" and frag_dir.parent.name == "prompts":
         repo_root = frag_dir.parent.parent.resolve()
     else:
-        repo_root = Path.cwd()
+        # Non-default fragment layouts still audit retired artifacts from the
+        # repository that owns this assembler, not from an arbitrary CWD.
+        repo_root = REPO_ROOT
     offenders.extend(_retired_artifact_offenders(repo_root))

     with tempfile.TemporaryDirectory() as tmp:
@@ -577,24 +595,26 @@ def main() -> None:
     )
     parser.add_argument(
         "--output",
-        default="system-prompt.md",
-        help="Output path (default: system-prompt.md). Use a temp path for "
-        "verification before overwriting the real file.",
+        default=DEFAULT_OUTPUT_PATH,
+        help="Output path (default: repository system-prompt.md). Use a temp "
+        "path for verification before overwriting the real file.",
     )
     parser.add_argument(
         "--fragments-dir",
-        default="prompts/fragments",
-        help="Directory holding the fragment files (default: prompts/fragments).",
+        default=DEFAULT_FRAGMENTS_DIR,
+        help="Directory holding the fragment files (default: repository "
+        "prompts/fragments).",
     )
     parser.add_argument(
         "--shared-dir",
-        default="prompts/shared",
-        help="Directory holding the shared partials (default: prompts/shared).",
+        default=DEFAULT_SHARED_DIR,
+        help="Directory holding the shared partials (default: repository "
+        "prompts/shared).",
     )
     parser.add_argument(
         "--manifest",
-        default="prompts/manifest.txt",
-        help="Assembly-order manifest (default: prompts/manifest.txt).",
+        default=DEFAULT_MANIFEST_PATH,
+        help="Assembly-order manifest (default: repository prompts/manifest.txt).",
     )
     parser.add_argument(
         "--check",
diff --git a/tests/DECISIONS.md b/tests/DECISIONS.md
index 2773228..fa7c2dc 100644
--- a/tests/DECISIONS.md
+++ b/tests/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: tests

+## [2026-12-27] ADR-021: Pin CWD-safe assembly, unified prompt loading, and upgrade prune checks
+
+- **Context:** Assembler `--check` failed outside the repo, the ACP bridge still named the retired manual prompt, and `LLM.txt` still described retired Brain API credentials and incomplete upgrade prune checks.
+- **Decision:** Add regression tests that run assembler `--check` from a foreign CWD, require `brain-viewer/acp_bridge.py` to load `system-prompt.md`, and require `LLM.txt` to prune the Claude manual twin, wait after restarts, and verify LiteLLM absence.
+- **Consequences:** A CWD-relative assembler default, a restored manual-prompt fallback, or a missing upgrade prune check fails the suite.
+- **Rollback:** Remove the new assertions and restore the previous assembler and bridge defaults.
+
 ## [2026-12-27] ADR-020: Pin the unified prompt and retired dual-mode artifacts

 - **Context:** Prompt, harness, and LLM.txt tests still required the manual twin, stage manifest, stage artifacts, and the `9.106.0` install citation.
diff --git a/tests/test_brain_viewer.py b/tests/test_brain_viewer.py
index 71fa5d8..2c69394 100644
--- a/tests/test_brain_viewer.py
+++ b/tests/test_brain_viewer.py
@@ -9098,3 +9098,24 @@ def test_closure_provenance_allows_approval_after_blocked_closure_and_blocks_rep
         outcomes = list(pool.map(_check, ["valid", "replay"] * 8))
     assert outcomes == [True, True] * 8

+
+def test_acp_bridge_references_unified_system_prompt_only(tmp_path, monkeypatch):
+    """The ACP bridge must load the unified prompt and never name the retired manual twin."""
+    source = (VIEWER_DIR / "acp_bridge.py").read_text(encoding="utf-8")
+    assert "system-prompt.manual.md" not in source
+
+    import acp_bridge
+
+    repo = tmp_path / "repo"
+    gemini_dir = repo / "harnesses" / "cognitive-lead-gemini"
+    gemini_dir.mkdir(parents=True)
+    (repo / "system-prompt.md").write_text("unified-prompt\n", encoding="utf-8")
+    (gemini_dir / "settings.brain.json").write_text("{}", encoding="utf-8")
+    home = tmp_path / "home"
+    home.mkdir()
+    monkeypatch.setenv("HOME", str(home))
+    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
+
+    env = acp_bridge._gemini_brain_env(repo)
+    assert env["GEMINI_SYSTEM_MD"] == str(repo / "system-prompt.md")
+
diff --git a/tests/test_prompt_sync.py b/tests/test_prompt_sync.py
index 8d96413..df473a1 100644
--- a/tests/test_prompt_sync.py
+++ b/tests/test_prompt_sync.py
@@ -1858,3 +1858,17 @@ def test_unified_system_prompt_retires_dual_mode_and_stages(tmp_path):
         blobs = list(pool.map(_assemble_one, range(4)))
     assert len(blobs) == 4
     assert all(blob == shipped_bytes for blob in blobs)
+
+
+def test_assembler_check_runs_from_outside_repo_cwd(tmp_path):
+    """`--check` must resolve repo paths from the assembler file, not the process CWD."""
+    result = subprocess.run(
+        [sys.executable, str(ASSEMBLER), "--check"],
+        cwd=str(tmp_path),
+        capture_output=True,
+        text=True,
+        check=False,
+    )
+    assert result.returncode == 0, result.stderr
+    assert "check: system-prompt.md is current" in result.stdout
+    assert assemble_system_prompt.REPO_ROOT == REPO
diff --git a/tests/test_zed_acp.py b/tests/test_zed_acp.py
index 498650e..3efbdd2 100644
--- a/tests/test_zed_acp.py
+++ b/tests/test_zed_acp.py
@@ -934,6 +934,34 @@ def test_llm_txt_global_upgrade_workflow_shell_safety(tmp_path: Path) -> None:
     u4_u5 = upgrade_section.split("### U4.", 1)[1].split("### U6.", 1)[0]
     assert u4_u5.count('[ -d "$skill_dir" ] || continue') >= 3

+    # Unified-prompt upgrade: Claude twin prune, post-restart wait, LiteLLM absence.
+    u5_section = upgrade_section.split("### U5.", 1)[1].split("### U6.", 1)[0]
+    assert (
+        'cp "$REPO_ROOT/harnesses/cognitive-lead-claude/prompts/system-prompt.md" ~/.config/claude-brain/prompts/'
+        in u5_section
+    )
+    assert "rm -f ~/.config/claude-brain/prompts/system-prompt.manual.md" in u5_section
+    assert u7_section.index("systemctl --user restart mcp-lint") < u7_section.index("sleep 2")
+    assert "sleep 2" in u7_section
+    assert (
+        'for f in jev_adapter.py jev_live.py loop_guard.py session_ledger.py; do test ! -e "$HOME/.config/opencode/mcp-brain-bridge/$f"; done'
+        in u8_section
+    )
+    assert "LITELLM_ABSENT" in u8_section
+    assert "importlib.util.find_spec('litellm') is None" in u8_section
+
+    # Path A must not tell users to configure retired Brain API credentials for the bridge.
+    path_a = text.split("\n## Global Upgrade Workflow (Existing Installs)\n", 1)[0]
+    cred_block = path_a.split("# --- credentials:", 1)[1].split(
+        "if [ ! -f /tmp/cognitive-lead-hq/.env ]", 1
+    )[0]
+    for stale in ("BRAIN_API_BASE", "BRAIN_API_KEY", "BRAIN_MODEL"):
+        assert stale not in cred_block, f"Path A credentials still name {stale}"
+    assert "BRAIN_VIEWER_URL" in cred_block
+    assert "BRAIN_VIEWER_TOKEN_FILE" in cred_block
+    assert "COGNITIVE_MODE=relay" in cred_block
+    assert "grep -c BRAIN_API_KEY" not in path_a
+

 def test_llm_txt_synced_for_v9_106_0_and_tri_mode_relay_cutover() -> None:
     """LLM.txt must cite 10.0.0 and document relay token, mode, and drift checks."""
```
<!-- END_GIT_DIFF -->

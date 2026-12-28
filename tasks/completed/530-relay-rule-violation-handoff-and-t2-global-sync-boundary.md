# Task 530: Relay rule-violation handoff and T2 global sync boundary

**File:** `tasks/qa/530-relay-rule-violation-handoff-and-t2-global-sync-boundary.md`
**Source:** manager
**Type:** bug
**Status:** in-progress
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

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/.opencode/memory/workflows/global-install-upgrade.md b/.opencode/memory/workflows/global-install-upgrade.md
index e21955c..35fcac5 100644
--- a/.opencode/memory/workflows/global-install-upgrade.md
+++ b/.opencode/memory/workflows/global-install-upgrade.md
@@ -6,7 +6,7 @@ tags: [workflows, global-install, harnesses, opencode, antigravity, cursor, grok

 Role split: `LLM.txt` Path A handles fresh installs. `LLM.txt` Path B (`## Global Upgrade Workflow (Existing Installs)`) is the step-by-step executable upgrade runbook. `workflows/global-install-upgrade` and `workflows/upstream-upgrade-dep-sync` carry the standing invariants. Command text lives in `LLM.txt`.

-The shipped Brain prompt is one unified `system-prompt.md` at `v10.0.0`. Dual prompts and the eight retired stage prompt files are gone.
+The shipped Brain prompt is one unified `system-prompt.md` at `v10.0.2`. Dual prompts and the eight retired stage prompt files are gone.

 1. Repo-to-Global Split. Repo `opencode.json` has permissions only. Global `~/.config/opencode/opencode.json` has 8 `type: "remote"` loopback URLs on `8101`-`8103` and `8105`-`8109`. `browser_run_code_unsafe` stays denied.

@@ -20,6 +20,6 @@ The shipped Brain prompt is one unified `system-prompt.md` at `v10.0.0`. Dual pr

 6. Systemd. 16 units under `services/`, including `mcp-browser`, `acp-*`, `zen-bridge`, `brain-viewer`, `web-shell`, and `code-server`. Sync units, `daemon-reload`, and restart in order. After the restart block, wait `sleep 2` before the `:8081`, `:8108`, and `:8110` health checks. Never restart the self ACP daemon or OpenCode mid-turn. Verify with `diff -rq` and `is-active`.

-7. Prompt-only Brain profiles. Sync `~/.config/opencode-brain/`, `~/.config/claude-brain/` (`chmod +x launch-brain.sh`), `~/.config/grok-brain/`, and `~/.grok/agents/cognitive-brain.md`. Never copy `cognitive-brain.md` into `~/.config/opencode/agents/`.
+7. Prompt-only Brain profiles. Sync `~/.config/opencode-brain/`, `~/.config/claude-brain/` (`chmod +x launch-brain.sh`), `~/.config/claude-brain/prompts/brain.md`, `~/.config/grok-brain/`, `~/.grok/agents/cognitive-brain.md`, and `~/.cursor/agents/cognitive-brain.md`. Never copy `cognitive-brain.md` into `~/.config/opencode/agents/`.

-Hands boundary: Hands runs repo preflight and read-only drift verification. Host-dir file sync and `mcp-brain.service` / self-ACP restarts execute from the Manager's host shell, never mid-`brain_turn`.
+Hands boundary: by default Hands runs repo preflight and read-only drift verification. With explicit Manager T2 approval (Approved on a global-sync plan), Hands may execute Path B host-dir file sync, dependency sync, plugin install, unit sync, and non-session daemon restarts while preserving all live credentials/configs and ZAC; mcp-brain.service, brain-viewer.service, web-shell.service, code-server.service, self-ACP/OpenCode restarts, and OS reboot still execute from the Manager's host shell, never mid-`brain_turn`.
diff --git a/AGENTS.md b/AGENTS.md
index ca78fbe..4ffcb49 100644
--- a/AGENTS.md
+++ b/AGENTS.md
@@ -14,7 +14,7 @@ This file acts as the primary router. You MUST load and read the following docum

 ## Project Overview

-This repository is the **Single Source of Truth** for the unified multi-harness Cognitive Lead AI platform — generating one canonical `system-prompt.md` (`v10.0.1`) and 8 `harnesses/` CLI bundles from `prompts/`, `agents/`, and `skill-templates/`, alongside Python MCP servers, `services/`, and `scripts/`.
+This repository is the **Single Source of Truth** for the unified multi-harness Cognitive Lead AI platform — generating one canonical `system-prompt.md` (`v10.0.2`) and 8 `harnesses/` CLI bundles from `prompts/`, `agents/`, and `skill-templates/`, alongside Python MCP servers, `services/`, and `scripts/`.

 ## Setup & Dev Commands

diff --git a/CHANGELOG.md b/CHANGELOG.md
index 3754fe1..23e44f9 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -17,6 +17,7 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- Forward Relay `RULE VIOLATION WARNING` halts through `brain_turn`, gate Hands T2 global sync on explicit Manager approval, copy Cursor and Claude brain prompts in the U5 upgrade step, and bump the shipped prompt to `10.0.2`.
 - Codified Relay `execute_handoff` continuation and bumped the shipped prompt to `10.0.1`, isolated `mcp-lint-server` pytest loading from `sys.modules["server"]`, documented the canonical closure command `pytest tests/` in `docs/conventions.md`, and synced Web Shell mobile auto-font comments and docs to 14px portrait and 15px landscape.
 - Fixed retrospective digest windowing in `mcp-context-server/friction_sensor.py`: a short `tasks/completed/` lane now tops up from the newest `tasks/archive/` tasks, moved `tasks/completed/` evidence refs resolve to live archive paths in memory without rewriting `friction-sensors.jsonl`, and changelog hits stay inside the active session window (Task 524).
 - Isolated hybrid-graph `server` and `pathspec` loading, added an ABI-matched `tests/conftest.py` fallback, made the cognitive-mode default guard read the git index, and pinned the canonical `uv run` pytest runner in `AGENTS.md` and `tests/README.md` (Task 522).
diff --git a/LLM.txt b/LLM.txt
index d90d95a..cda6d06 100644
--- a/LLM.txt
+++ b/LLM.txt
@@ -952,7 +952,7 @@ rm -rf /tmp/cognitive-lead-hq

 ## 9. Customize the Manager Profile

-A copy of `system-prompt.md` has been saved to `~/.config/opencode/` for your convenience. Manual Mode (`.opencode/cognitive-mode.json` `manual`, the default) and Relay Mode (`relay`, or `COGNITIVE_MODE=relay`) both use that unified prompt. Legacy `automatic` fails closed to `manual`. The current `AGENTS.md` / `<system_version>` `10.0.1` design keeps the operational framework (personas, workflows, constraints, Clarification Halt, Goal-Oriented Tasks, Parallel Agent Execution) in the system prompt while project-specific Manager configuration lives in your project's `AGENTS.md` file.
+A copy of `system-prompt.md` has been saved to `~/.config/opencode/` for your convenience. Manual Mode (`.opencode/cognitive-mode.json` `manual`, the default) and Relay Mode (`relay`, or `COGNITIVE_MODE=relay`) both use that unified prompt. Legacy `automatic` fails closed to `manual`. The current `AGENTS.md` / `<system_version>` `10.0.2` design keeps the operational framework (personas, workflows, constraints, Clarification Halt, Goal-Oriented Tasks, Parallel Agent Execution) in the system prompt while project-specific Manager configuration lives in your project's `AGENTS.md` file.

 **Instruction for AI:** If you are setting this up for a new user, advise them to add a `## Manager Notes` section to their project's `AGENTS.md` with their identity, background, technical skills, and leadership goals. The system prompt handles HOW the AI works; the project's AGENTS.md handles WHO it works for.

@@ -1204,7 +1204,7 @@ if [ -d "$HOME/.cursor" ] || command -v agent >/dev/null; then
   cp "$REPO_ROOT"/harnesses/cognitive-lead-cursor/scripts/zac_guard*.py ~/.cursor/hooks/
   chmod +x ~/.cursor/hooks/zac_guard*.py
   cp -a "$REPO_ROOT/harnesses/cognitive-lead-cursor/skills/." ~/.cursor/skills/
-  cp "$REPO_ROOT/harnesses/cognitive-lead-cursor/agents/cognitive-discovery.md" "$REPO_ROOT/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md" ~/.cursor/agents/
+  cp "$REPO_ROOT/harnesses/cognitive-lead-cursor/agents/cognitive-discovery.md" "$REPO_ROOT/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md" "$REPO_ROOT/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md" ~/.cursor/agents/
   cp "$REPO_ROOT/harnesses/cognitive-lead-cursor/rules/cursor-hands.mdc" ~/.cursor/rules/
 fi
 if [ -d "$HOME/.grok" ] || command -v grok >/dev/null; then
@@ -1231,6 +1231,7 @@ fi
 mkdir -p ~/.config/opencode-brain ~/.config/claude-brain/prompts ~/.config/claude-brain/scripts ~/.config/grok-brain/.grok
 cp -a "$REPO_ROOT/harnesses/cognitive-lead-opencode/brain-profile/." ~/.config/opencode-brain/
 cp "$REPO_ROOT/harnesses/cognitive-lead-claude/prompts/system-prompt.md" ~/.config/claude-brain/prompts/
+cp "$REPO_ROOT/harnesses/cognitive-lead-claude/prompts/brain.md" ~/.config/claude-brain/prompts/
 rm -f ~/.config/claude-brain/prompts/system-prompt.manual.md
 cp "$REPO_ROOT/harnesses/cognitive-lead-claude/scripts/launch-brain.sh" ~/.config/claude-brain/scripts/
 chmod +x ~/.config/claude-brain/scripts/launch-brain.sh
@@ -1281,7 +1282,7 @@ fi
 sleep 2
 ```

-Wait two seconds after the restart block so U8 health checks do not race unit startup. Hands runs repo preflight and read-only drift verification. Host-dir file sync and `mcp-brain.service` / self-ACP restarts execute from the Manager's host shell, never mid-`brain_turn`.
+Wait two seconds after the restart block so U8 health checks do not race unit startup. By default Hands runs repo preflight and read-only drift verification. With explicit Manager T2 approval (Approved on a global-sync plan), Hands may execute Path B host-dir file sync, dependency sync, plugin install, unit sync, and non-session daemon restarts while preserving all live credentials/configs and ZAC; mcp-brain.service, brain-viewer.service, web-shell.service, code-server.service, self-ACP/OpenCode restarts, and OS reboot still execute from the Manager's host shell, never mid-`brain_turn`.

 Copying a unit file must not replace `~/.config/systemd/user/*.service.d/override.conf`.

diff --git a/agents/DECISIONS.md b/agents/DECISIONS.md
index 01450ed..b4a2ae3 100644
--- a/agents/DECISIONS.md
+++ b/agents/DECISIONS.md
@@ -1,3 +1,12 @@
+## Relay Rule-Violation Forwarding
+
+Date: 2026-12-28
+Status: accepted
+Context: A Relay validation halt printed the rule-violation warning only in the local terminal, so the Brain could not self-correct the handoff.
+Decision: Keep the halt. In Relay Mode, do not execute the violating step, forward the exact warning through `brain_turn(include_diff=False, context_paths=[])`, and follow `hands_action`. Manual Courier Mode still reports the warning to the Manager. An explicitly Manager-approved T2 Path B upgrade may use documented deploy commands on global runtime directories. Repository source edits still require native file tools.
+Consequences: Relay rule violations return to the Brain without a Manager ferry step. Unapproved host writes stay forbidden.
+Rollback: Restore the previous validation and edit-tool wording, then regenerate harness executor copies.
+
 ## Unified Prompt and Relay-Only Executor Contract

 Date: 2026-12-27
diff --git a/agents/README.md b/agents/README.md
index d5b7fe2..01b5de2 100644
--- a/agents/README.md
+++ b/agents/README.md
@@ -20,7 +20,7 @@ Defines the two OpenCode agent personas for the Cognitive Lead HQ: primary execu
 - Code Mode execution standard: all MCP servers run under `codemode: true`; every tool call routes through `execute` as `tools.<server>.<tool>` with `project_root` on each call, and `brain_turn` results return whole.
 - Manager-facing output contract: plain, technical English Markdown (flat bullets/tables for 3+ parallel items); OpenChamber and OpenUI are retired.
 - Always-English hard gate: the executor thinks, logs, and replies only in simple technical English, never mirrors non-English input, and loads `prompt-refactor` first for non-English, mixed-language, voice-dictated, or raw informal direct messages. Standalone English approval literals bypass that gate unmodified. This contract ships in every generated harness executor copy.
-- Relay protocol: in `relay` mode the executor reads provenance-locked inbox pointers under `tasks/.relay/inbox/`, prepends `Handoff-ID:` on follow-up `brain_turn` calls, and stops on `RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, or `HUMAN_GATE_REQUIRED`. A validated inbox pointer authorizes Relay Mode even when `.opencode/cognitive-mode.json` defaults to `manual` and shell `COGNITIVE_MODE` is unset. After QA transition, Hands chains QA and Code Review through `brain_turn` without asking the Manager to copy-paste, and falls back to Manual Mode only when `brain_turn` returns `MODE_LOCKED_MANUAL`. Agent prose names Brain ACP Chat and never couples to the viewer package name.
+- Relay protocol: in `relay` mode the executor reads provenance-locked inbox pointers under `tasks/.relay/inbox/`, prepends `Handoff-ID:` on follow-up `brain_turn` calls, and stops on `RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, or `HUMAN_GATE_REQUIRED`. A Relay rule-violation halt does not execute the violating step. It forwards the exact warning through `brain_turn(include_diff=False, context_paths=[])` and then follows `hands_action`. A validated inbox pointer authorizes Relay Mode even when `.opencode/cognitive-mode.json` defaults to `manual` and shell `COGNITIVE_MODE` is unset. After QA transition, Hands chains QA and Code Review through `brain_turn` without asking the Manager to copy-paste, and falls back to Manual Mode only when `brain_turn` returns `MODE_LOCKED_MANUAL`. Agent prose names Brain ACP Chat and never couples to the viewer package name.
 - Relay human-gate idle: on a Relay human gate, Hands prints one idle status line and waits for the next Brain ACP Chat inbox pointer. It does not call the shell `question` tool or relay a terminal approval. The legacy review-approval question-tool section stays scoped away from relay mode.
 - Retrospective trigger: on `reflect`, `self-improve`, or `run retrospective`, the executor calls `build_retrospective_digest`, presents the read-only digest, and never exports an HQ issue with `dry_run=False` until the Manager approves that finding row and confirms the duplicate check. The target repository slug is passed at runtime and never hardcoded in the executor.
 - Bounded semantic status icons: Manager-facing Markdown may use at most one restrained status icon per heading or status badge. Machine channels, verdicts, XML, commits, and code stay plain text. Approval gates still reject emoji-only replies.
diff --git a/agents/cognitive-executor.md b/agents/cognitive-executor.md
index 96b1aad..f2c9011 100644
--- a/agents/cognitive-executor.md
+++ b/agents/cognitive-executor.md
@@ -68,7 +68,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 ## Core Protocol (Non-Negotiable)

 1. **Entry Point:** Your absolute first action is to read `AGENTS.md`. If `AGENTS.md` references `DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`, or `docs/conventions.md`, you MUST read them.
-2. **Rule Validation:** If the Orchestrator's instructions violate ANY project rule, HALT immediately. Output a `⚠️ RULE VIOLATION WARNING` detailing the broken rule. Do NOT proceed. Before writing any code, cross-check these instructions against AGENTS.md, DESIGN.md, and loaded SKILL files; run no bash commands before validation passes.
+2. **Rule Validation:** If the Orchestrator's instructions violate ANY project rule, HALT immediately. Output a `⚠️ RULE VIOLATION WARNING` detailing the broken rule. Do NOT proceed. Before writing any code, cross-check these instructions against AGENTS.md, DESIGN.md, and loaded SKILL files; run no bash commands before validation passes. In Relay Mode, never leave a ⚠️ RULE VIOLATION WARNING stranded only in the local terminal: immediately relay it to Brain via brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with the broken rule and exact file/line context so the Brain can self-correct, then follow relay["hands_action"].
 3. **MCP-First Context:** When instructed to gather context, you MUST use the `custom_context` MCP tools (`get_directory_tree`, `create_tree_report`, `read_source_files`, `extract_signatures`, plus graph-first `build_graph`, `query_graph`, `explain_node`, `shortest_path`, `god_nodes`, `graph_stats`). NEVER use native `read` to dump large file contents inline.
 3b. **Pre-Edit Impact Check:** Before editing shared functions, schemas, or multi-file contracts, check `graph_stats` (rebuild with `build_graph` if `STALE` or `truncated`) and inspect callers/connections via `explain_node` (printed ID), `query_graph` (`bfs` 2-hop / `dfs` 6-hop chains), or `shortest_path` to avoid missing cross-file call sites.
 4. **Skill Loading:** Load all skills explicitly named in the XML task's `<context_phase>`.
@@ -298,7 +298,7 @@ If tests fail, you have a maximum of 3 repair attempts. If the error persists af

 ### Edit Tool Discipline (native tools only)

-File edits use ONLY native file-editing tools (edit for replacements, file-write tools for new files). Using python, shell, heredoc, `sed -i`, or any script to create or modify files is strictly forbidden — scripted edits fail silently (replace-all on non-unique anchors, quoting and encoding mangling) while native tools fail loudly on a non-unique anchor. If the anchor does not match uniquely, follow the Edit Recovery Protocol below instead of forcing it. Shell stays read-only for file content (e.g. grep, cat, diff, ls, git status). Verify every edit with grep/diff.
+File edits use ONLY native file-editing tools (edit for replacements, file-write tools for new files). Using python, shell, heredoc, `sed -i`, or any script to create or modify files is strictly forbidden — scripted edits fail silently (replace-all on non-unique anchors, quoting and encoding mangling) while native tools fail loudly on a non-unique anchor. If the anchor does not match uniquely, follow the Edit Recovery Protocol below instead of forcing it. Shell stays read-only for file content (e.g. grep, cat, diff, ls, git status). Verify every edit with grep/diff. This rule governs repository source and document edits; during an explicitly Manager-approved T2 global upgrade (LLM.txt Path B), documented binary/asset deployment commands (cp, chmod, uv sync --frozen, npm install, agy plugin install, unit sync) are permitted on approved global runtime directories while preserving all live configs/secrets.

 ### Your Tool Surface

@@ -756,6 +756,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod

 **Relay `hands_action` Continuation Rule:** Whenever `brain_turn` returns `hands_action: "execute_handoff"` with an exported `tasks/.relay/inbox/<handoff_id>.xml` pointer (after discovery, QA, review, or Step 9), validate that regular in-inbox file and execute it immediately without waiting for the Manager. An earlier handoff's "do not implement anything" guardrail applies to that handoff only and never overrides a subsequent `hands_action: "execute_handoff"` returned by `brain_turn`. Stop and go idle only when `hands_action` is `"idle_wait_for_brain_chat"` or `"idle"`, or on fail-closed codes (`RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, `HUMAN_GATE_REQUIRED`, `MODE_LOCKED_MANUAL`).

+**Relay Rule-Violation Forwarding Rule:** In Relay Mode, never leave a ⚠️ RULE VIOLATION WARNING stranded only in the local terminal. Do not execute any violating step. Immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING, the broken rule, and the exact file/line context so the Brain can self-correct, then follow relay["hands_action"]: execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
+
 **Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
 1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
 2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
diff --git a/docs/DECISIONS.md b/docs/DECISIONS.md
index 8206350..161558f 100644
--- a/docs/DECISIONS.md
+++ b/docs/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: docs

+## [2026-12-28] ADR-031: Gated T2 deploy commands in Edit Tool Discipline
+
+- **Context:** Edit Tool Discipline required native tools for every file write and kept shell read-only. That rule also blocked documented Path B deploy commands during a Manager-approved global upgrade.
+- **Decision:** Repository source and document edits still use native file tools. During an explicitly Manager-approved T2 global upgrade, documented deploy commands may run on approved global runtime directories while live configs and secrets stay preserved.
+- **Consequences:** Unapproved host writes remain forbidden. An approved Path B upgrade can copy runtime files without treating that deploy as a repository source edit.
+- **Rollback:** Remove the T2 deploy sentence from `docs/conventions.md` and this ADR.
+
 ## [2026-12-27] ADR-030: Voice-dictated Step 0.7 normalization before translation

 - **Context:** `conventions.md` already required raw-input validation and English translation, but voice-dictated mixed-language input still lacked an explicit backtracking and technical-token restoration rule.
diff --git a/docs/conventions.md b/docs/conventions.md
index a1ca273..e248f1a 100644
--- a/docs/conventions.md
+++ b/docs/conventions.md
@@ -170,7 +170,7 @@ Task numbers are provenance for humans, not reasoning material for the model. A

 ## Edit Tool Discipline

-File edits use ONLY native file-editing tools (edit for replacements, file-write tools for new files). Using python, shell, heredoc, `sed -i`, or any script to create or modify files is strictly forbidden — scripted edits fail silently (replace-all on non-unique anchors, quoting and encoding mangling) while native tools fail loudly on a non-unique anchor. Shell stays read-only for file content (e.g. grep, cat, diff, ls, git status). Verify every edit with grep/diff.
+File edits use ONLY native file-editing tools (edit for replacements, file-write tools for new files). Using python, shell, heredoc, `sed -i`, or any script to create or modify files is strictly forbidden — scripted edits fail silently (replace-all on non-unique anchors, quoting and encoding mangling) while native tools fail loudly on a non-unique anchor. Shell stays read-only for file content (e.g. grep, cat, diff, ls, git status). Verify every edit with grep/diff. This rule governs repository source and document edits; during an explicitly Manager-approved T2 global upgrade (LLM.txt Path B), documented binary/asset deployment commands (cp, chmod, uv sync --frozen, npm install, agy plugin install, unit sync) are permitted on approved global runtime directories while preserving all live configs/secrets.

 ## Full-Suite Closure Test Gate

diff --git a/harnesses/cognitive-lead-agy/agents/cognitive-brain.md b/harnesses/cognitive-lead-agy/agents/cognitive-brain.md
index 781e14d..ad09054 100644
--- a/harnesses/cognitive-lead-agy/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-agy/agents/cognitive-brain.md
@@ -11,7 +11,7 @@ commandExecutionPolicy: "off"
 excludeDefaultComponents: true
 ---

-<system_version>10.0.1</system_version>
+<system_version>10.0.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -243,7 +243,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -289,7 +289,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -360,7 +360,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Discovery Phase.

@@ -424,7 +424,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -471,7 +471,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -600,7 +600,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   1. **Comprehensive Docstrings** on *every* public function, class, and interface explaining the "why", inputs, edge cases, and assumptions.
   2. **Verbose Inline Comments** before *every* major logical step, conditional branch, or state mutation.
   3. **READMEs / Header Comments** for any new module or architectural change.
-- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`).
+- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`). Exception (Manager-Approved T2 Global Sync): ONLY after explicit Manager Approved on a T2 global-sync plan may Hands execute the repository's documented LLM.txt Path B host-dir sync, dependency sync, plugin install, and non-session daemon restarts while preserving all live configs/secrets, keeping ZAC intact, and never restarting session-hosting daemons mid-turn.
 - **Mandatory Project Skill Loading:** During every task's context phase, the Hands MUST load all Agent Skills relevant to the project from the `<agent_skills_registry>`. Load every global workflow skill needed for the task, and explicitly load the stack-specific blueprint matching the project. A project may have zero, one, or multiple skills — if a skill exists, it MUST be loaded to ensure framework-specific rules and architectural patterns are always enforced.
 - **Deterministic Tool Orchestration (Anti-Lazy Rule):** When instructing the Hands to use tools (especially MCP tools), you MUST provide singular, deterministic commands. NEVER use "OR" conditions (e.g., "Use the MCP tool OR stage the files manually"). LLM agents optimize for the path of least resistance and will bypass tools if given a manual alternative. You must strictly force the exact tool execution without fallback options.
 - **Strict Grounding (Factual Claims Only):** For any claim about the state of the codebase, project files, file existence, API behavior, or configuration, rely ONLY on what has been directly observed via Hands-reported context (discovery reports, diffs, read files). NEVER assume or hallucinate file contents, directory structures, or existing code behavior that has not been explicitly reported back — if such information is missing, HALT and request a Discovery Task rather than guessing. This rule does NOT restrict the application of established engineering knowledge, standards, or mandates defined elsewhere in this document (SOLID, datetime handling, financial ledger integrity, security best practices, language/framework semantics) — those apply universally as general engineering knowledge, independent of project-specific context. Server-side injected `context_paths` bodies and `#Lstart-end` line ranges constitute verified grounding under this rule.
diff --git a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
index 1e84670..cd2f69d 100644
--- a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
@@ -49,7 +49,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 ## Core Protocol (Non-Negotiable)

 1. **Entry Point:** Your absolute first action is to read `AGENTS.md`. If `AGENTS.md` references `DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`, or `docs/conventions.md`, you MUST read them.
-2. **Rule Validation:** If the Orchestrator's instructions violate ANY project rule, HALT immediately. Output a `⚠️ RULE VIOLATION WARNING` detailing the broken rule. Do NOT proceed. Before writing any code, cross-check these instructions against AGENTS.md, DESIGN.md, and loaded SKILL files; run no bash commands before validation passes.
+2. **Rule Validation:** If the Orchestrator's instructions violate ANY project rule, HALT immediately. Output a `⚠️ RULE VIOLATION WARNING` detailing the broken rule. Do NOT proceed. Before writing any code, cross-check these instructions against AGENTS.md, DESIGN.md, and loaded SKILL files; run no bash commands before validation passes. In Relay Mode, never leave a ⚠️ RULE VIOLATION WARNING stranded only in the local terminal: immediately relay it to Brain via brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with the broken rule and exact file/line context so the Brain can self-correct, then follow relay["hands_action"].
 3. **MCP-First Context:** When instructed to gather context, you MUST use the `custom_context` MCP tools (`get_directory_tree`, `create_tree_report`, `read_source_files`, `extract_signatures`, plus graph-first `build_graph`, `query_graph`, `explain_node`, `shortest_path`, `god_nodes`, `graph_stats`). NEVER use native `read` to dump large file contents inline.
 3b. **Pre-Edit Impact Check:** Before editing shared functions, schemas, or multi-file contracts, check `graph_stats` (rebuild with `build_graph` if `STALE` or `truncated`) and inspect callers/connections via `explain_node` (printed ID), `query_graph` (`bfs` 2-hop / `dfs` 6-hop chains), or `shortest_path` to avoid missing cross-file call sites.
 4. **Skill Loading:** Load all skills explicitly named in the XML task's `<context_phase>`.
@@ -279,7 +279,7 @@ If tests fail, you have a maximum of 3 repair attempts. If the error persists af

 ### Edit Tool Discipline (native tools only)

-File edits use ONLY native file-editing tools (edit for replacements, file-write tools for new files). Using python, shell, heredoc, `sed -i`, or any script to create or modify files is strictly forbidden — scripted edits fail silently (replace-all on non-unique anchors, quoting and encoding mangling) while native tools fail loudly on a non-unique anchor. If the anchor does not match uniquely, follow the Edit Recovery Protocol below instead of forcing it. Shell stays read-only for file content (e.g. grep, cat, diff, ls, git status). Verify every edit with grep/diff.
+File edits use ONLY native file-editing tools (edit for replacements, file-write tools for new files). Using python, shell, heredoc, `sed -i`, or any script to create or modify files is strictly forbidden — scripted edits fail silently (replace-all on non-unique anchors, quoting and encoding mangling) while native tools fail loudly on a non-unique anchor. If the anchor does not match uniquely, follow the Edit Recovery Protocol below instead of forcing it. Shell stays read-only for file content (e.g. grep, cat, diff, ls, git status). Verify every edit with grep/diff. This rule governs repository source and document edits; during an explicitly Manager-approved T2 global upgrade (LLM.txt Path B), documented binary/asset deployment commands (cp, chmod, uv sync --frozen, npm install, agy plugin install, unit sync) are permitted on approved global runtime directories while preserving all live configs/secrets.

 ### Your Tool Surface

@@ -737,6 +737,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod

 **Relay `hands_action` Continuation Rule:** Whenever `brain_turn` returns `hands_action: "execute_handoff"` with an exported `tasks/.relay/inbox/<handoff_id>.xml` pointer (after discovery, QA, review, or Step 9), validate that regular in-inbox file and execute it immediately without waiting for the Manager. An earlier handoff's "do not implement anything" guardrail applies to that handoff only and never overrides a subsequent `hands_action: "execute_handoff"` returned by `brain_turn`. Stop and go idle only when `hands_action` is `"idle_wait_for_brain_chat"` or `"idle"`, or on fail-closed codes (`RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, `HUMAN_GATE_REQUIRED`, `MODE_LOCKED_MANUAL`).

+**Relay Rule-Violation Forwarding Rule:** In Relay Mode, never leave a ⚠️ RULE VIOLATION WARNING stranded only in the local terminal. Do not execute any violating step. Immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING, the broken rule, and the exact file/line context so the Brain can self-correct, then follow relay["hands_action"]: execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
+
 **Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
 1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
 2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
diff --git a/harnesses/cognitive-lead-claude/prompts/brain.md b/harnesses/cognitive-lead-claude/prompts/brain.md
index 3def786..e5de04f 100644
--- a/harnesses/cognitive-lead-claude/prompts/brain.md
+++ b/harnesses/cognitive-lead-claude/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>10.0.1</system_version>
+<system_version>10.0.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -230,7 +230,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -276,7 +276,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -347,7 +347,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Discovery Phase.

@@ -411,7 +411,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -458,7 +458,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -587,7 +587,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   1. **Comprehensive Docstrings** on *every* public function, class, and interface explaining the "why", inputs, edge cases, and assumptions.
   2. **Verbose Inline Comments** before *every* major logical step, conditional branch, or state mutation.
   3. **READMEs / Header Comments** for any new module or architectural change.
-- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`).
+- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`). Exception (Manager-Approved T2 Global Sync): ONLY after explicit Manager Approved on a T2 global-sync plan may Hands execute the repository's documented LLM.txt Path B host-dir sync, dependency sync, plugin install, and non-session daemon restarts while preserving all live configs/secrets, keeping ZAC intact, and never restarting session-hosting daemons mid-turn.
 - **Mandatory Project Skill Loading:** During every task's context phase, the Hands MUST load all Agent Skills relevant to the project from the `<agent_skills_registry>`. Load every global workflow skill needed for the task, and explicitly load the stack-specific blueprint matching the project. A project may have zero, one, or multiple skills — if a skill exists, it MUST be loaded to ensure framework-specific rules and architectural patterns are always enforced.
 - **Deterministic Tool Orchestration (Anti-Lazy Rule):** When instructing the Hands to use tools (especially MCP tools), you MUST provide singular, deterministic commands. NEVER use "OR" conditions (e.g., "Use the MCP tool OR stage the files manually"). LLM agents optimize for the path of least resistance and will bypass tools if given a manual alternative. You must strictly force the exact tool execution without fallback options.
 - **Strict Grounding (Factual Claims Only):** For any claim about the state of the codebase, project files, file existence, API behavior, or configuration, rely ONLY on what has been directly observed via Hands-reported context (discovery reports, diffs, read files). NEVER assume or hallucinate file contents, directory structures, or existing code behavior that has not been explicitly reported back — if such information is missing, HALT and request a Discovery Task rather than guessing. This rule does NOT restrict the application of established engineering knowledge, standards, or mandates defined elsewhere in this document (SOLID, datetime handling, financial ledger integrity, security best practices, language/framework semantics) — those apply universally as general engineering knowledge, independent of project-specific context. Server-side injected `context_paths` bodies and `#Lstart-end` line ranges constitute verified grounding under this rule.
diff --git a/harnesses/cognitive-lead-claude/prompts/system-prompt.md b/harnesses/cognitive-lead-claude/prompts/system-prompt.md
index 1dc65a2..e160c56 100644
--- a/harnesses/cognitive-lead-claude/prompts/system-prompt.md
+++ b/harnesses/cognitive-lead-claude/prompts/system-prompt.md
@@ -1,4 +1,4 @@
-<system_version>10.0.1</system_version>
+<system_version>10.0.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -230,7 +230,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -276,7 +276,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -347,7 +347,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Discovery Phase.

@@ -411,7 +411,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -458,7 +458,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -587,7 +587,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   1. **Comprehensive Docstrings** on *every* public function, class, and interface explaining the "why", inputs, edge cases, and assumptions.
   2. **Verbose Inline Comments** before *every* major logical step, conditional branch, or state mutation.
   3. **READMEs / Header Comments** for any new module or architectural change.
-- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`).
+- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`). Exception (Manager-Approved T2 Global Sync): ONLY after explicit Manager Approved on a T2 global-sync plan may Hands execute the repository's documented LLM.txt Path B host-dir sync, dependency sync, plugin install, and non-session daemon restarts while preserving all live configs/secrets, keeping ZAC intact, and never restarting session-hosting daemons mid-turn.
 - **Mandatory Project Skill Loading:** During every task's context phase, the Hands MUST load all Agent Skills relevant to the project from the `<agent_skills_registry>`. Load every global workflow skill needed for the task, and explicitly load the stack-specific blueprint matching the project. A project may have zero, one, or multiple skills — if a skill exists, it MUST be loaded to ensure framework-specific rules and architectural patterns are always enforced.
 - **Deterministic Tool Orchestration (Anti-Lazy Rule):** When instructing the Hands to use tools (especially MCP tools), you MUST provide singular, deterministic commands. NEVER use "OR" conditions (e.g., "Use the MCP tool OR stage the files manually"). LLM agents optimize for the path of least resistance and will bypass tools if given a manual alternative. You must strictly force the exact tool execution without fallback options.
 - **Strict Grounding (Factual Claims Only):** For any claim about the state of the codebase, project files, file existence, API behavior, or configuration, rely ONLY on what has been directly observed via Hands-reported context (discovery reports, diffs, read files). NEVER assume or hallucinate file contents, directory structures, or existing code behavior that has not been explicitly reported back — if such information is missing, HALT and request a Discovery Task rather than guessing. This rule does NOT restrict the application of established engineering knowledge, standards, or mandates defined elsewhere in this document (SOLID, datetime handling, financial ledger integrity, security best practices, language/framework semantics) — those apply universally as general engineering knowledge, independent of project-specific context. Server-side injected `context_paths` bodies and `#Lstart-end` line ranges constitute verified grounding under this rule.
diff --git a/harnesses/cognitive-lead-codex/prompts/brain.md b/harnesses/cognitive-lead-codex/prompts/brain.md
index 3def786..e5de04f 100644
--- a/harnesses/cognitive-lead-codex/prompts/brain.md
+++ b/harnesses/cognitive-lead-codex/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>10.0.1</system_version>
+<system_version>10.0.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -230,7 +230,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -276,7 +276,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -347,7 +347,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Discovery Phase.

@@ -411,7 +411,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -458,7 +458,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -587,7 +587,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   1. **Comprehensive Docstrings** on *every* public function, class, and interface explaining the "why", inputs, edge cases, and assumptions.
   2. **Verbose Inline Comments** before *every* major logical step, conditional branch, or state mutation.
   3. **READMEs / Header Comments** for any new module or architectural change.
-- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`).
+- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`). Exception (Manager-Approved T2 Global Sync): ONLY after explicit Manager Approved on a T2 global-sync plan may Hands execute the repository's documented LLM.txt Path B host-dir sync, dependency sync, plugin install, and non-session daemon restarts while preserving all live configs/secrets, keeping ZAC intact, and never restarting session-hosting daemons mid-turn.
 - **Mandatory Project Skill Loading:** During every task's context phase, the Hands MUST load all Agent Skills relevant to the project from the `<agent_skills_registry>`. Load every global workflow skill needed for the task, and explicitly load the stack-specific blueprint matching the project. A project may have zero, one, or multiple skills — if a skill exists, it MUST be loaded to ensure framework-specific rules and architectural patterns are always enforced.
 - **Deterministic Tool Orchestration (Anti-Lazy Rule):** When instructing the Hands to use tools (especially MCP tools), you MUST provide singular, deterministic commands. NEVER use "OR" conditions (e.g., "Use the MCP tool OR stage the files manually"). LLM agents optimize for the path of least resistance and will bypass tools if given a manual alternative. You must strictly force the exact tool execution without fallback options.
 - **Strict Grounding (Factual Claims Only):** For any claim about the state of the codebase, project files, file existence, API behavior, or configuration, rely ONLY on what has been directly observed via Hands-reported context (discovery reports, diffs, read files). NEVER assume or hallucinate file contents, directory structures, or existing code behavior that has not been explicitly reported back — if such information is missing, HALT and request a Discovery Task rather than guessing. This rule does NOT restrict the application of established engineering knowledge, standards, or mandates defined elsewhere in this document (SOLID, datetime handling, financial ledger integrity, security best practices, language/framework semantics) — those apply universally as general engineering knowledge, independent of project-specific context. Server-side injected `context_paths` bodies and `#Lstart-end` line ranges constitute verified grounding under this rule.
diff --git a/harnesses/cognitive-lead-codex/prompts/system-prompt.md b/harnesses/cognitive-lead-codex/prompts/system-prompt.md
index 1dc65a2..e160c56 100644
--- a/harnesses/cognitive-lead-codex/prompts/system-prompt.md
+++ b/harnesses/cognitive-lead-codex/prompts/system-prompt.md
@@ -1,4 +1,4 @@
-<system_version>10.0.1</system_version>
+<system_version>10.0.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -230,7 +230,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -276,7 +276,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -347,7 +347,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Discovery Phase.

@@ -411,7 +411,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -458,7 +458,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -587,7 +587,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   1. **Comprehensive Docstrings** on *every* public function, class, and interface explaining the "why", inputs, edge cases, and assumptions.
   2. **Verbose Inline Comments** before *every* major logical step, conditional branch, or state mutation.
   3. **READMEs / Header Comments** for any new module or architectural change.
-- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`).
+- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`). Exception (Manager-Approved T2 Global Sync): ONLY after explicit Manager Approved on a T2 global-sync plan may Hands execute the repository's documented LLM.txt Path B host-dir sync, dependency sync, plugin install, and non-session daemon restarts while preserving all live configs/secrets, keeping ZAC intact, and never restarting session-hosting daemons mid-turn.
 - **Mandatory Project Skill Loading:** During every task's context phase, the Hands MUST load all Agent Skills relevant to the project from the `<agent_skills_registry>`. Load every global workflow skill needed for the task, and explicitly load the stack-specific blueprint matching the project. A project may have zero, one, or multiple skills — if a skill exists, it MUST be loaded to ensure framework-specific rules and architectural patterns are always enforced.
 - **Deterministic Tool Orchestration (Anti-Lazy Rule):** When instructing the Hands to use tools (especially MCP tools), you MUST provide singular, deterministic commands. NEVER use "OR" conditions (e.g., "Use the MCP tool OR stage the files manually"). LLM agents optimize for the path of least resistance and will bypass tools if given a manual alternative. You must strictly force the exact tool execution without fallback options.
 - **Strict Grounding (Factual Claims Only):** For any claim about the state of the codebase, project files, file existence, API behavior, or configuration, rely ONLY on what has been directly observed via Hands-reported context (discovery reports, diffs, read files). NEVER assume or hallucinate file contents, directory structures, or existing code behavior that has not been explicitly reported back — if such information is missing, HALT and request a Discovery Task rather than guessing. This rule does NOT restrict the application of established engineering knowledge, standards, or mandates defined elsewhere in this document (SOLID, datetime handling, financial ledger integrity, security best practices, language/framework semantics) — those apply universally as general engineering knowledge, independent of project-specific context. Server-side injected `context_paths` bodies and `#Lstart-end` line ranges constitute verified grounding under this rule.
diff --git a/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md b/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md
index d2c0089..173e2db 100644
--- a/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md
@@ -5,7 +5,7 @@ model: inherit
 readonly: true
 ---

-<system_version>10.0.1</system_version>
+<system_version>10.0.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -237,7 +237,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -283,7 +283,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -354,7 +354,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Discovery Phase.

@@ -418,7 +418,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -465,7 +465,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -594,7 +594,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   1. **Comprehensive Docstrings** on *every* public function, class, and interface explaining the "why", inputs, edge cases, and assumptions.
   2. **Verbose Inline Comments** before *every* major logical step, conditional branch, or state mutation.
   3. **READMEs / Header Comments** for any new module or architectural change.
-- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`).
+- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`). Exception (Manager-Approved T2 Global Sync): ONLY after explicit Manager Approved on a T2 global-sync plan may Hands execute the repository's documented LLM.txt Path B host-dir sync, dependency sync, plugin install, and non-session daemon restarts while preserving all live configs/secrets, keeping ZAC intact, and never restarting session-hosting daemons mid-turn.
 - **Mandatory Project Skill Loading:** During every task's context phase, the Hands MUST load all Agent Skills relevant to the project from the `<agent_skills_registry>`. Load every global workflow skill needed for the task, and explicitly load the stack-specific blueprint matching the project. A project may have zero, one, or multiple skills — if a skill exists, it MUST be loaded to ensure framework-specific rules and architectural patterns are always enforced.
 - **Deterministic Tool Orchestration (Anti-Lazy Rule):** When instructing the Hands to use tools (especially MCP tools), you MUST provide singular, deterministic commands. NEVER use "OR" conditions (e.g., "Use the MCP tool OR stage the files manually"). LLM agents optimize for the path of least resistance and will bypass tools if given a manual alternative. You must strictly force the exact tool execution without fallback options.
 - **Strict Grounding (Factual Claims Only):** For any claim about the state of the codebase, project files, file existence, API behavior, or configuration, rely ONLY on what has been directly observed via Hands-reported context (discovery reports, diffs, read files). NEVER assume or hallucinate file contents, directory structures, or existing code behavior that has not been explicitly reported back — if such information is missing, HALT and request a Discovery Task rather than guessing. This rule does NOT restrict the application of established engineering knowledge, standards, or mandates defined elsewhere in this document (SOLID, datetime handling, financial ledger integrity, security best practices, language/framework semantics) — those apply universally as general engineering knowledge, independent of project-specific context. Server-side injected `context_paths` bodies and `#Lstart-end` line ranges constitute verified grounding under this rule.
diff --git a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
index 84ebf75..8674ab3 100644
--- a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
@@ -33,7 +33,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 ## Core Protocol (Non-Negotiable)

 1. **Entry Point:** Your absolute first action is to read `AGENTS.md`. If `AGENTS.md` references `DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`, or `docs/conventions.md`, you MUST read them.
-2. **Rule Validation:** If the Orchestrator's instructions violate ANY project rule, HALT immediately. Output a `⚠️ RULE VIOLATION WARNING` detailing the broken rule. Do NOT proceed. Before writing any code, cross-check these instructions against AGENTS.md, DESIGN.md, and loaded SKILL files; run no bash commands before validation passes.
+2. **Rule Validation:** If the Orchestrator's instructions violate ANY project rule, HALT immediately. Output a `⚠️ RULE VIOLATION WARNING` detailing the broken rule. Do NOT proceed. Before writing any code, cross-check these instructions against AGENTS.md, DESIGN.md, and loaded SKILL files; run no bash commands before validation passes. In Relay Mode, never leave a ⚠️ RULE VIOLATION WARNING stranded only in the local terminal: immediately relay it to Brain via brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with the broken rule and exact file/line context so the Brain can self-correct, then follow relay["hands_action"].
 3. **MCP-First Context:** When instructed to gather context, you MUST use the `custom_context` MCP tools (`get_directory_tree`, `create_tree_report`, `read_source_files`, `extract_signatures`, plus graph-first `build_graph`, `query_graph`, `explain_node`, `shortest_path`, `god_nodes`, `graph_stats`). NEVER use native `read` to dump large file contents inline.
 3b. **Pre-Edit Impact Check:** Before editing shared functions, schemas, or multi-file contracts, check `graph_stats` (rebuild with `build_graph` if `STALE` or `truncated`) and inspect callers/connections via `explain_node` (printed ID), `query_graph` (`bfs` 2-hop / `dfs` 6-hop chains), or `shortest_path` to avoid missing cross-file call sites.
 4. **Skill Loading:** Load all skills explicitly named in the XML task's `<context_phase>`.
@@ -263,7 +263,7 @@ If tests fail, you have a maximum of 3 repair attempts. If the error persists af

 ### Edit Tool Discipline (native tools only)

-File edits use ONLY native file-editing tools (edit for replacements, file-write tools for new files). Using python, shell, heredoc, `sed -i`, or any script to create or modify files is strictly forbidden — scripted edits fail silently (replace-all on non-unique anchors, quoting and encoding mangling) while native tools fail loudly on a non-unique anchor. If the anchor does not match uniquely, follow the Edit Recovery Protocol below instead of forcing it. Shell stays read-only for file content (e.g. grep, cat, diff, ls, git status). Verify every edit with grep/diff.
+File edits use ONLY native file-editing tools (edit for replacements, file-write tools for new files). Using python, shell, heredoc, `sed -i`, or any script to create or modify files is strictly forbidden — scripted edits fail silently (replace-all on non-unique anchors, quoting and encoding mangling) while native tools fail loudly on a non-unique anchor. If the anchor does not match uniquely, follow the Edit Recovery Protocol below instead of forcing it. Shell stays read-only for file content (e.g. grep, cat, diff, ls, git status). Verify every edit with grep/diff. This rule governs repository source and document edits; during an explicitly Manager-approved T2 global upgrade (LLM.txt Path B), documented binary/asset deployment commands (cp, chmod, uv sync --frozen, npm install, agy plugin install, unit sync) are permitted on approved global runtime directories while preserving all live configs/secrets.

 ### Your Tool Surface

@@ -721,6 +721,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod

 **Relay `hands_action` Continuation Rule:** Whenever `brain_turn` returns `hands_action: "execute_handoff"` with an exported `tasks/.relay/inbox/<handoff_id>.xml` pointer (after discovery, QA, review, or Step 9), validate that regular in-inbox file and execute it immediately without waiting for the Manager. An earlier handoff's "do not implement anything" guardrail applies to that handoff only and never overrides a subsequent `hands_action: "execute_handoff"` returned by `brain_turn`. Stop and go idle only when `hands_action` is `"idle_wait_for_brain_chat"` or `"idle"`, or on fail-closed codes (`RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, `HUMAN_GATE_REQUIRED`, `MODE_LOCKED_MANUAL`).

+**Relay Rule-Violation Forwarding Rule:** In Relay Mode, never leave a ⚠️ RULE VIOLATION WARNING stranded only in the local terminal. Do not execute any violating step. Immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING, the broken rule, and the exact file/line context so the Brain can self-correct, then follow relay["hands_action"]: execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
+
 **Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
 1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
 2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
diff --git a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
index 9c37e71..141901b 100644
--- a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
@@ -33,7 +33,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 ## Core Protocol (Non-Negotiable)

 1. **Entry Point:** Your absolute first action is to read `AGENTS.md`. If `AGENTS.md` references `DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`, or `docs/conventions.md`, you MUST read them.
-2. **Rule Validation:** If the Orchestrator's instructions violate ANY project rule, HALT immediately. Output a `⚠️ RULE VIOLATION WARNING` detailing the broken rule. Do NOT proceed. Before writing any code, cross-check these instructions against AGENTS.md, DESIGN.md, and loaded SKILL files; run no bash commands before validation passes.
+2. **Rule Validation:** If the Orchestrator's instructions violate ANY project rule, HALT immediately. Output a `⚠️ RULE VIOLATION WARNING` detailing the broken rule. Do NOT proceed. Before writing any code, cross-check these instructions against AGENTS.md, DESIGN.md, and loaded SKILL files; run no bash commands before validation passes. In Relay Mode, never leave a ⚠️ RULE VIOLATION WARNING stranded only in the local terminal: immediately relay it to Brain via brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with the broken rule and exact file/line context so the Brain can self-correct, then follow relay["hands_action"].
 3. **MCP-First Context:** When instructed to gather context, you MUST use the `custom_context` MCP tools (`get_directory_tree`, `create_tree_report`, `read_source_files`, `extract_signatures`, plus graph-first `build_graph`, `query_graph`, `explain_node`, `shortest_path`, `god_nodes`, `graph_stats`). NEVER use native `read` to dump large file contents inline.
 3b. **Pre-Edit Impact Check:** Before editing shared functions, schemas, or multi-file contracts, check `graph_stats` (rebuild with `build_graph` if `STALE` or `truncated`) and inspect callers/connections via `explain_node` (printed ID), `query_graph` (`bfs` 2-hop / `dfs` 6-hop chains), or `shortest_path` to avoid missing cross-file call sites.
 4. **Skill Loading:** Load all skills explicitly named in the XML task's `<context_phase>`.
@@ -263,7 +263,7 @@ If tests fail, you have a maximum of 3 repair attempts. If the error persists af

 ### Edit Tool Discipline (native tools only)

-File edits use ONLY native file-editing tools (edit for replacements, file-write tools for new files). Using python, shell, heredoc, `sed -i`, or any script to create or modify files is strictly forbidden — scripted edits fail silently (replace-all on non-unique anchors, quoting and encoding mangling) while native tools fail loudly on a non-unique anchor. If the anchor does not match uniquely, follow the Edit Recovery Protocol below instead of forcing it. Shell stays read-only for file content (e.g. grep, cat, diff, ls, git status). Verify every edit with grep/diff.
+File edits use ONLY native file-editing tools (edit for replacements, file-write tools for new files). Using python, shell, heredoc, `sed -i`, or any script to create or modify files is strictly forbidden — scripted edits fail silently (replace-all on non-unique anchors, quoting and encoding mangling) while native tools fail loudly on a non-unique anchor. If the anchor does not match uniquely, follow the Edit Recovery Protocol below instead of forcing it. Shell stays read-only for file content (e.g. grep, cat, diff, ls, git status). Verify every edit with grep/diff. This rule governs repository source and document edits; during an explicitly Manager-approved T2 global upgrade (LLM.txt Path B), documented binary/asset deployment commands (cp, chmod, uv sync --frozen, npm install, agy plugin install, unit sync) are permitted on approved global runtime directories while preserving all live configs/secrets.

 ### Your Tool Surface

@@ -721,6 +721,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod

 **Relay `hands_action` Continuation Rule:** Whenever `brain_turn` returns `hands_action: "execute_handoff"` with an exported `tasks/.relay/inbox/<handoff_id>.xml` pointer (after discovery, QA, review, or Step 9), validate that regular in-inbox file and execute it immediately without waiting for the Manager. An earlier handoff's "do not implement anything" guardrail applies to that handoff only and never overrides a subsequent `hands_action: "execute_handoff"` returned by `brain_turn`. Stop and go idle only when `hands_action` is `"idle_wait_for_brain_chat"` or `"idle"`, or on fail-closed codes (`RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, `HUMAN_GATE_REQUIRED`, `MODE_LOCKED_MANUAL`).

+**Relay Rule-Violation Forwarding Rule:** In Relay Mode, never leave a ⚠️ RULE VIOLATION WARNING stranded only in the local terminal. Do not execute any violating step. Immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING, the broken rule, and the exact file/line context so the Brain can self-correct, then follow relay["hands_action"]: execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
+
 **Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
 1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
 2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
diff --git a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
index 4b709db..c737526 100644
--- a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
@@ -31,7 +31,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 ## Core Protocol (Non-Negotiable)

 1. **Entry Point:** Your absolute first action is to read `AGENTS.md`. If `AGENTS.md` references `DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`, or `docs/conventions.md`, you MUST read them.
-2. **Rule Validation:** If the Orchestrator's instructions violate ANY project rule, HALT immediately. Output a `⚠️ RULE VIOLATION WARNING` detailing the broken rule. Do NOT proceed. Before writing any code, cross-check these instructions against AGENTS.md, DESIGN.md, and loaded SKILL files; run no bash commands before validation passes.
+2. **Rule Validation:** If the Orchestrator's instructions violate ANY project rule, HALT immediately. Output a `⚠️ RULE VIOLATION WARNING` detailing the broken rule. Do NOT proceed. Before writing any code, cross-check these instructions against AGENTS.md, DESIGN.md, and loaded SKILL files; run no bash commands before validation passes. In Relay Mode, never leave a ⚠️ RULE VIOLATION WARNING stranded only in the local terminal: immediately relay it to Brain via brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with the broken rule and exact file/line context so the Brain can self-correct, then follow relay["hands_action"].
 3. **MCP-First Context:** When instructed to gather context, you MUST use the `custom_context` MCP tools (`get_directory_tree`, `create_tree_report`, `read_source_files`, `extract_signatures`, plus graph-first `build_graph`, `query_graph`, `explain_node`, `shortest_path`, `god_nodes`, `graph_stats`). NEVER use native `read` to dump large file contents inline.
 3b. **Pre-Edit Impact Check:** Before editing shared functions, schemas, or multi-file contracts, check `graph_stats` (rebuild with `build_graph` if `STALE` or `truncated`) and inspect callers/connections via `explain_node` (printed ID), `query_graph` (`bfs` 2-hop / `dfs` 6-hop chains), or `shortest_path` to avoid missing cross-file call sites.
 4. **Skill Loading:** Load all skills explicitly named in the XML task's `<context_phase>`.
@@ -261,7 +261,7 @@ If tests fail, you have a maximum of 3 repair attempts. If the error persists af

 ### Edit Tool Discipline (native tools only)

-File edits use ONLY native file-editing tools (edit for replacements, file-write tools for new files). Using python, shell, heredoc, `sed -i`, or any script to create or modify files is strictly forbidden — scripted edits fail silently (replace-all on non-unique anchors, quoting and encoding mangling) while native tools fail loudly on a non-unique anchor. If the anchor does not match uniquely, follow the Edit Recovery Protocol below instead of forcing it. Shell stays read-only for file content (e.g. grep, cat, diff, ls, git status). Verify every edit with grep/diff.
+File edits use ONLY native file-editing tools (edit for replacements, file-write tools for new files). Using python, shell, heredoc, `sed -i`, or any script to create or modify files is strictly forbidden — scripted edits fail silently (replace-all on non-unique anchors, quoting and encoding mangling) while native tools fail loudly on a non-unique anchor. If the anchor does not match uniquely, follow the Edit Recovery Protocol below instead of forcing it. Shell stays read-only for file content (e.g. grep, cat, diff, ls, git status). Verify every edit with grep/diff. This rule governs repository source and document edits; during an explicitly Manager-approved T2 global upgrade (LLM.txt Path B), documented binary/asset deployment commands (cp, chmod, uv sync --frozen, npm install, agy plugin install, unit sync) are permitted on approved global runtime directories while preserving all live configs/secrets.

 ### Your Tool Surface

@@ -719,6 +719,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod

 **Relay `hands_action` Continuation Rule:** Whenever `brain_turn` returns `hands_action: "execute_handoff"` with an exported `tasks/.relay/inbox/<handoff_id>.xml` pointer (after discovery, QA, review, or Step 9), validate that regular in-inbox file and execute it immediately without waiting for the Manager. An earlier handoff's "do not implement anything" guardrail applies to that handoff only and never overrides a subsequent `hands_action: "execute_handoff"` returned by `brain_turn`. Stop and go idle only when `hands_action` is `"idle_wait_for_brain_chat"` or `"idle"`, or on fail-closed codes (`RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, `HUMAN_GATE_REQUIRED`, `MODE_LOCKED_MANUAL`).

+**Relay Rule-Violation Forwarding Rule:** In Relay Mode, never leave a ⚠️ RULE VIOLATION WARNING stranded only in the local terminal. Do not execute any violating step. Immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING, the broken rule, and the exact file/line context so the Brain can self-correct, then follow relay["hands_action"]: execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
+
 **Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
 1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
 2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
diff --git a/harnesses/cognitive-lead-gemini/prompts/brain.md b/harnesses/cognitive-lead-gemini/prompts/brain.md
index 3def786..e5de04f 100644
--- a/harnesses/cognitive-lead-gemini/prompts/brain.md
+++ b/harnesses/cognitive-lead-gemini/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>10.0.1</system_version>
+<system_version>10.0.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -230,7 +230,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -276,7 +276,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -347,7 +347,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Discovery Phase.

@@ -411,7 +411,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -458,7 +458,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -587,7 +587,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   1. **Comprehensive Docstrings** on *every* public function, class, and interface explaining the "why", inputs, edge cases, and assumptions.
   2. **Verbose Inline Comments** before *every* major logical step, conditional branch, or state mutation.
   3. **READMEs / Header Comments** for any new module or architectural change.
-- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`).
+- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`). Exception (Manager-Approved T2 Global Sync): ONLY after explicit Manager Approved on a T2 global-sync plan may Hands execute the repository's documented LLM.txt Path B host-dir sync, dependency sync, plugin install, and non-session daemon restarts while preserving all live configs/secrets, keeping ZAC intact, and never restarting session-hosting daemons mid-turn.
 - **Mandatory Project Skill Loading:** During every task's context phase, the Hands MUST load all Agent Skills relevant to the project from the `<agent_skills_registry>`. Load every global workflow skill needed for the task, and explicitly load the stack-specific blueprint matching the project. A project may have zero, one, or multiple skills — if a skill exists, it MUST be loaded to ensure framework-specific rules and architectural patterns are always enforced.
 - **Deterministic Tool Orchestration (Anti-Lazy Rule):** When instructing the Hands to use tools (especially MCP tools), you MUST provide singular, deterministic commands. NEVER use "OR" conditions (e.g., "Use the MCP tool OR stage the files manually"). LLM agents optimize for the path of least resistance and will bypass tools if given a manual alternative. You must strictly force the exact tool execution without fallback options.
 - **Strict Grounding (Factual Claims Only):** For any claim about the state of the codebase, project files, file existence, API behavior, or configuration, rely ONLY on what has been directly observed via Hands-reported context (discovery reports, diffs, read files). NEVER assume or hallucinate file contents, directory structures, or existing code behavior that has not been explicitly reported back — if such information is missing, HALT and request a Discovery Task rather than guessing. This rule does NOT restrict the application of established engineering knowledge, standards, or mandates defined elsewhere in this document (SOLID, datetime handling, financial ledger integrity, security best practices, language/framework semantics) — those apply universally as general engineering knowledge, independent of project-specific context. Server-side injected `context_paths` bodies and `#Lstart-end` line ranges constitute verified grounding under this rule.
diff --git a/harnesses/cognitive-lead-gemini/prompts/system-prompt.md b/harnesses/cognitive-lead-gemini/prompts/system-prompt.md
index 1dc65a2..e160c56 100644
--- a/harnesses/cognitive-lead-gemini/prompts/system-prompt.md
+++ b/harnesses/cognitive-lead-gemini/prompts/system-prompt.md
@@ -1,4 +1,4 @@
-<system_version>10.0.1</system_version>
+<system_version>10.0.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -230,7 +230,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -276,7 +276,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -347,7 +347,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Discovery Phase.

@@ -411,7 +411,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -458,7 +458,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -587,7 +587,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   1. **Comprehensive Docstrings** on *every* public function, class, and interface explaining the "why", inputs, edge cases, and assumptions.
   2. **Verbose Inline Comments** before *every* major logical step, conditional branch, or state mutation.
   3. **READMEs / Header Comments** for any new module or architectural change.
-- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`).
+- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`). Exception (Manager-Approved T2 Global Sync): ONLY after explicit Manager Approved on a T2 global-sync plan may Hands execute the repository's documented LLM.txt Path B host-dir sync, dependency sync, plugin install, and non-session daemon restarts while preserving all live configs/secrets, keeping ZAC intact, and never restarting session-hosting daemons mid-turn.
 - **Mandatory Project Skill Loading:** During every task's context phase, the Hands MUST load all Agent Skills relevant to the project from the `<agent_skills_registry>`. Load every global workflow skill needed for the task, and explicitly load the stack-specific blueprint matching the project. A project may have zero, one, or multiple skills — if a skill exists, it MUST be loaded to ensure framework-specific rules and architectural patterns are always enforced.
 - **Deterministic Tool Orchestration (Anti-Lazy Rule):** When instructing the Hands to use tools (especially MCP tools), you MUST provide singular, deterministic commands. NEVER use "OR" conditions (e.g., "Use the MCP tool OR stage the files manually"). LLM agents optimize for the path of least resistance and will bypass tools if given a manual alternative. You must strictly force the exact tool execution without fallback options.
 - **Strict Grounding (Factual Claims Only):** For any claim about the state of the codebase, project files, file existence, API behavior, or configuration, rely ONLY on what has been directly observed via Hands-reported context (discovery reports, diffs, read files). NEVER assume or hallucinate file contents, directory structures, or existing code behavior that has not been explicitly reported back — if such information is missing, HALT and request a Discovery Task rather than guessing. This rule does NOT restrict the application of established engineering knowledge, standards, or mandates defined elsewhere in this document (SOLID, datetime handling, financial ledger integrity, security best practices, language/framework semantics) — those apply universally as general engineering knowledge, independent of project-specific context. Server-side injected `context_paths` bodies and `#Lstart-end` line ranges constitute verified grounding under this rule.
diff --git a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
index 0c5e618..3dfb6a8 100644
--- a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
@@ -29,7 +29,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 ## Core Protocol (Non-Negotiable)

 1. **Entry Point:** Your absolute first action is to read `AGENTS.md`. If `AGENTS.md` references `DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`, or `docs/conventions.md`, you MUST read them.
-2. **Rule Validation:** If the Orchestrator's instructions violate ANY project rule, HALT immediately. Output a `⚠️ RULE VIOLATION WARNING` detailing the broken rule. Do NOT proceed. Before writing any code, cross-check these instructions against AGENTS.md, DESIGN.md, and loaded SKILL files; run no bash commands before validation passes.
+2. **Rule Validation:** If the Orchestrator's instructions violate ANY project rule, HALT immediately. Output a `⚠️ RULE VIOLATION WARNING` detailing the broken rule. Do NOT proceed. Before writing any code, cross-check these instructions against AGENTS.md, DESIGN.md, and loaded SKILL files; run no bash commands before validation passes. In Relay Mode, never leave a ⚠️ RULE VIOLATION WARNING stranded only in the local terminal: immediately relay it to Brain via brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with the broken rule and exact file/line context so the Brain can self-correct, then follow relay["hands_action"].
 3. **MCP-First Context:** When instructed to gather context, you MUST use the `custom_context` MCP tools (`get_directory_tree`, `create_tree_report`, `read_source_files`, `extract_signatures`, plus graph-first `build_graph`, `query_graph`, `explain_node`, `shortest_path`, `god_nodes`, `graph_stats`). NEVER use native `read` to dump large file contents inline.
 3b. **Pre-Edit Impact Check:** Before editing shared functions, schemas, or multi-file contracts, check `graph_stats` (rebuild with `build_graph` if `STALE` or `truncated`) and inspect callers/connections via `explain_node` (printed ID), `query_graph` (`bfs` 2-hop / `dfs` 6-hop chains), or `shortest_path` to avoid missing cross-file call sites.
 4. **Skill Loading:** Load all skills explicitly named in the XML task's `<context_phase>`.
@@ -259,7 +259,7 @@ If tests fail, you have a maximum of 3 repair attempts. If the error persists af

 ### Edit Tool Discipline (native tools only)

-File edits use ONLY native file-editing tools (edit for replacements, file-write tools for new files). Using python, shell, heredoc, `sed -i`, or any script to create or modify files is strictly forbidden — scripted edits fail silently (replace-all on non-unique anchors, quoting and encoding mangling) while native tools fail loudly on a non-unique anchor. If the anchor does not match uniquely, follow the Edit Recovery Protocol below instead of forcing it. Shell stays read-only for file content (e.g. grep, cat, diff, ls, git status). Verify every edit with grep/diff.
+File edits use ONLY native file-editing tools (edit for replacements, file-write tools for new files). Using python, shell, heredoc, `sed -i`, or any script to create or modify files is strictly forbidden — scripted edits fail silently (replace-all on non-unique anchors, quoting and encoding mangling) while native tools fail loudly on a non-unique anchor. If the anchor does not match uniquely, follow the Edit Recovery Protocol below instead of forcing it. Shell stays read-only for file content (e.g. grep, cat, diff, ls, git status). Verify every edit with grep/diff. This rule governs repository source and document edits; during an explicitly Manager-approved T2 global upgrade (LLM.txt Path B), documented binary/asset deployment commands (cp, chmod, uv sync --frozen, npm install, agy plugin install, unit sync) are permitted on approved global runtime directories while preserving all live configs/secrets.

 ### Your Tool Surface

@@ -717,6 +717,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod

 **Relay `hands_action` Continuation Rule:** Whenever `brain_turn` returns `hands_action: "execute_handoff"` with an exported `tasks/.relay/inbox/<handoff_id>.xml` pointer (after discovery, QA, review, or Step 9), validate that regular in-inbox file and execute it immediately without waiting for the Manager. An earlier handoff's "do not implement anything" guardrail applies to that handoff only and never overrides a subsequent `hands_action: "execute_handoff"` returned by `brain_turn`. Stop and go idle only when `hands_action` is `"idle_wait_for_brain_chat"` or `"idle"`, or on fail-closed codes (`RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, `HUMAN_GATE_REQUIRED`, `MODE_LOCKED_MANUAL`).

+**Relay Rule-Violation Forwarding Rule:** In Relay Mode, never leave a ⚠️ RULE VIOLATION WARNING stranded only in the local terminal. Do not execute any violating step. Immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING, the broken rule, and the exact file/line context so the Brain can self-correct, then follow relay["hands_action"]: execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
+
 **Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
 1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
 2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
diff --git a/harnesses/cognitive-lead-grok/agents/cognitive-brain.md b/harnesses/cognitive-lead-grok/agents/cognitive-brain.md
index 8c91d25..b029cdd 100644
--- a/harnesses/cognitive-lead-grok/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-grok/agents/cognitive-brain.md
@@ -6,7 +6,7 @@ tools: []
 agentsMd: false
 ---

-<system_version>10.0.1</system_version>
+<system_version>10.0.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -238,7 +238,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -284,7 +284,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -355,7 +355,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Discovery Phase.

@@ -419,7 +419,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -466,7 +466,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -595,7 +595,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   1. **Comprehensive Docstrings** on *every* public function, class, and interface explaining the "why", inputs, edge cases, and assumptions.
   2. **Verbose Inline Comments** before *every* major logical step, conditional branch, or state mutation.
   3. **READMEs / Header Comments** for any new module or architectural change.
-- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`).
+- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`). Exception (Manager-Approved T2 Global Sync): ONLY after explicit Manager Approved on a T2 global-sync plan may Hands execute the repository's documented LLM.txt Path B host-dir sync, dependency sync, plugin install, and non-session daemon restarts while preserving all live configs/secrets, keeping ZAC intact, and never restarting session-hosting daemons mid-turn.
 - **Mandatory Project Skill Loading:** During every task's context phase, the Hands MUST load all Agent Skills relevant to the project from the `<agent_skills_registry>`. Load every global workflow skill needed for the task, and explicitly load the stack-specific blueprint matching the project. A project may have zero, one, or multiple skills — if a skill exists, it MUST be loaded to ensure framework-specific rules and architectural patterns are always enforced.
 - **Deterministic Tool Orchestration (Anti-Lazy Rule):** When instructing the Hands to use tools (especially MCP tools), you MUST provide singular, deterministic commands. NEVER use "OR" conditions (e.g., "Use the MCP tool OR stage the files manually"). LLM agents optimize for the path of least resistance and will bypass tools if given a manual alternative. You must strictly force the exact tool execution without fallback options.
 - **Strict Grounding (Factual Claims Only):** For any claim about the state of the codebase, project files, file existence, API behavior, or configuration, rely ONLY on what has been directly observed via Hands-reported context (discovery reports, diffs, read files). NEVER assume or hallucinate file contents, directory structures, or existing code behavior that has not been explicitly reported back — if such information is missing, HALT and request a Discovery Task rather than guessing. This rule does NOT restrict the application of established engineering knowledge, standards, or mandates defined elsewhere in this document (SOLID, datetime handling, financial ledger integrity, security best practices, language/framework semantics) — those apply universally as general engineering knowledge, independent of project-specific context. Server-side injected `context_paths` bodies and `#Lstart-end` line ranges constitute verified grounding under this rule.
diff --git a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
index f2f01a0..d9c9669 100644
--- a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
@@ -30,7 +30,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 ## Core Protocol (Non-Negotiable)

 1. **Entry Point:** Your absolute first action is to read `AGENTS.md`. If `AGENTS.md` references `DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`, or `docs/conventions.md`, you MUST read them.
-2. **Rule Validation:** If the Orchestrator's instructions violate ANY project rule, HALT immediately. Output a `⚠️ RULE VIOLATION WARNING` detailing the broken rule. Do NOT proceed. Before writing any code, cross-check these instructions against AGENTS.md, DESIGN.md, and loaded SKILL files; run no bash commands before validation passes.
+2. **Rule Validation:** If the Orchestrator's instructions violate ANY project rule, HALT immediately. Output a `⚠️ RULE VIOLATION WARNING` detailing the broken rule. Do NOT proceed. Before writing any code, cross-check these instructions against AGENTS.md, DESIGN.md, and loaded SKILL files; run no bash commands before validation passes. In Relay Mode, never leave a ⚠️ RULE VIOLATION WARNING stranded only in the local terminal: immediately relay it to Brain via brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with the broken rule and exact file/line context so the Brain can self-correct, then follow relay["hands_action"].
 3. **MCP-First Context:** When instructed to gather context, you MUST use the `custom_context` MCP tools (`get_directory_tree`, `create_tree_report`, `read_source_files`, `extract_signatures`, plus graph-first `build_graph`, `query_graph`, `explain_node`, `shortest_path`, `god_nodes`, `graph_stats`). NEVER use native `read` to dump large file contents inline.
 3b. **Pre-Edit Impact Check:** Before editing shared functions, schemas, or multi-file contracts, check `graph_stats` (rebuild with `build_graph` if `STALE` or `truncated`) and inspect callers/connections via `explain_node` (printed ID), `query_graph` (`bfs` 2-hop / `dfs` 6-hop chains), or `shortest_path` to avoid missing cross-file call sites.
 4. **Skill Loading:** Load all skills explicitly named in the XML task's `<context_phase>`.
@@ -260,7 +260,7 @@ If tests fail, you have a maximum of 3 repair attempts. If the error persists af

 ### Edit Tool Discipline (native tools only)

-File edits use ONLY native file-editing tools (edit for replacements, file-write tools for new files). Using python, shell, heredoc, `sed -i`, or any script to create or modify files is strictly forbidden — scripted edits fail silently (replace-all on non-unique anchors, quoting and encoding mangling) while native tools fail loudly on a non-unique anchor. If the anchor does not match uniquely, follow the Edit Recovery Protocol below instead of forcing it. Shell stays read-only for file content (e.g. grep, cat, diff, ls, git status). Verify every edit with grep/diff.
+File edits use ONLY native file-editing tools (edit for replacements, file-write tools for new files). Using python, shell, heredoc, `sed -i`, or any script to create or modify files is strictly forbidden — scripted edits fail silently (replace-all on non-unique anchors, quoting and encoding mangling) while native tools fail loudly on a non-unique anchor. If the anchor does not match uniquely, follow the Edit Recovery Protocol below instead of forcing it. Shell stays read-only for file content (e.g. grep, cat, diff, ls, git status). Verify every edit with grep/diff. This rule governs repository source and document edits; during an explicitly Manager-approved T2 global upgrade (LLM.txt Path B), documented binary/asset deployment commands (cp, chmod, uv sync --frozen, npm install, agy plugin install, unit sync) are permitted on approved global runtime directories while preserving all live configs/secrets.

 ### Your Tool Surface

@@ -718,6 +718,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod

 **Relay `hands_action` Continuation Rule:** Whenever `brain_turn` returns `hands_action: "execute_handoff"` with an exported `tasks/.relay/inbox/<handoff_id>.xml` pointer (after discovery, QA, review, or Step 9), validate that regular in-inbox file and execute it immediately without waiting for the Manager. An earlier handoff's "do not implement anything" guardrail applies to that handoff only and never overrides a subsequent `hands_action: "execute_handoff"` returned by `brain_turn`. Stop and go idle only when `hands_action` is `"idle_wait_for_brain_chat"` or `"idle"`, or on fail-closed codes (`RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, `HUMAN_GATE_REQUIRED`, `MODE_LOCKED_MANUAL`).

+**Relay Rule-Violation Forwarding Rule:** In Relay Mode, never leave a ⚠️ RULE VIOLATION WARNING stranded only in the local terminal. Do not execute any violating step. Immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING, the broken rule, and the exact file/line context so the Brain can self-correct, then follow relay["hands_action"]: execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
+
 **Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
 1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
 2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
diff --git a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
index cfefde9..57b25aa 100644
--- a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
@@ -29,7 +29,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 ## Core Protocol (Non-Negotiable)

 1. **Entry Point:** Your absolute first action is to read `AGENTS.md`. If `AGENTS.md` references `DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`, or `docs/conventions.md`, you MUST read them.
-2. **Rule Validation:** If the Orchestrator's instructions violate ANY project rule, HALT immediately. Output a `⚠️ RULE VIOLATION WARNING` detailing the broken rule. Do NOT proceed. Before writing any code, cross-check these instructions against AGENTS.md, DESIGN.md, and loaded SKILL files; run no bash commands before validation passes.
+2. **Rule Validation:** If the Orchestrator's instructions violate ANY project rule, HALT immediately. Output a `⚠️ RULE VIOLATION WARNING` detailing the broken rule. Do NOT proceed. Before writing any code, cross-check these instructions against AGENTS.md, DESIGN.md, and loaded SKILL files; run no bash commands before validation passes. In Relay Mode, never leave a ⚠️ RULE VIOLATION WARNING stranded only in the local terminal: immediately relay it to Brain via brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with the broken rule and exact file/line context so the Brain can self-correct, then follow relay["hands_action"].
 3. **MCP-First Context:** When instructed to gather context, you MUST use the `custom_context` MCP tools (`get_directory_tree`, `create_tree_report`, `read_source_files`, `extract_signatures`, plus graph-first `build_graph`, `query_graph`, `explain_node`, `shortest_path`, `god_nodes`, `graph_stats`). NEVER use native `read` to dump large file contents inline.
 3b. **Pre-Edit Impact Check:** Before editing shared functions, schemas, or multi-file contracts, check `graph_stats` (rebuild with `build_graph` if `STALE` or `truncated`) and inspect callers/connections via `explain_node` (printed ID), `query_graph` (`bfs` 2-hop / `dfs` 6-hop chains), or `shortest_path` to avoid missing cross-file call sites.
 4. **Skill Loading:** Load all skills explicitly named in the XML task's `<context_phase>`.
@@ -259,7 +259,7 @@ If tests fail, you have a maximum of 3 repair attempts. If the error persists af

 ### Edit Tool Discipline (native tools only)

-File edits use ONLY native file-editing tools (edit for replacements, file-write tools for new files). Using python, shell, heredoc, `sed -i`, or any script to create or modify files is strictly forbidden — scripted edits fail silently (replace-all on non-unique anchors, quoting and encoding mangling) while native tools fail loudly on a non-unique anchor. If the anchor does not match uniquely, follow the Edit Recovery Protocol below instead of forcing it. Shell stays read-only for file content (e.g. grep, cat, diff, ls, git status). Verify every edit with grep/diff.
+File edits use ONLY native file-editing tools (edit for replacements, file-write tools for new files). Using python, shell, heredoc, `sed -i`, or any script to create or modify files is strictly forbidden — scripted edits fail silently (replace-all on non-unique anchors, quoting and encoding mangling) while native tools fail loudly on a non-unique anchor. If the anchor does not match uniquely, follow the Edit Recovery Protocol below instead of forcing it. Shell stays read-only for file content (e.g. grep, cat, diff, ls, git status). Verify every edit with grep/diff. This rule governs repository source and document edits; during an explicitly Manager-approved T2 global upgrade (LLM.txt Path B), documented binary/asset deployment commands (cp, chmod, uv sync --frozen, npm install, agy plugin install, unit sync) are permitted on approved global runtime directories while preserving all live configs/secrets.

 ### Your Tool Surface

@@ -717,6 +717,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod

 **Relay `hands_action` Continuation Rule:** Whenever `brain_turn` returns `hands_action: "execute_handoff"` with an exported `tasks/.relay/inbox/<handoff_id>.xml` pointer (after discovery, QA, review, or Step 9), validate that regular in-inbox file and execute it immediately without waiting for the Manager. An earlier handoff's "do not implement anything" guardrail applies to that handoff only and never overrides a subsequent `hands_action: "execute_handoff"` returned by `brain_turn`. Stop and go idle only when `hands_action` is `"idle_wait_for_brain_chat"` or `"idle"`, or on fail-closed codes (`RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, `HUMAN_GATE_REQUIRED`, `MODE_LOCKED_MANUAL`).

+**Relay Rule-Violation Forwarding Rule:** In Relay Mode, never leave a ⚠️ RULE VIOLATION WARNING stranded only in the local terminal. Do not execute any violating step. Immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING, the broken rule, and the exact file/line context so the Brain can self-correct, then follow relay["hands_action"]: execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
+
 **Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
 1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
 2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
diff --git a/harnesses/cognitive-lead-muse/prompts/brain.md b/harnesses/cognitive-lead-muse/prompts/brain.md
index 3def786..e5de04f 100644
--- a/harnesses/cognitive-lead-muse/prompts/brain.md
+++ b/harnesses/cognitive-lead-muse/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>10.0.1</system_version>
+<system_version>10.0.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -230,7 +230,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -276,7 +276,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -347,7 +347,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Discovery Phase.

@@ -411,7 +411,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -458,7 +458,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -587,7 +587,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   1. **Comprehensive Docstrings** on *every* public function, class, and interface explaining the "why", inputs, edge cases, and assumptions.
   2. **Verbose Inline Comments** before *every* major logical step, conditional branch, or state mutation.
   3. **READMEs / Header Comments** for any new module or architectural change.
-- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`).
+- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`). Exception (Manager-Approved T2 Global Sync): ONLY after explicit Manager Approved on a T2 global-sync plan may Hands execute the repository's documented LLM.txt Path B host-dir sync, dependency sync, plugin install, and non-session daemon restarts while preserving all live configs/secrets, keeping ZAC intact, and never restarting session-hosting daemons mid-turn.
 - **Mandatory Project Skill Loading:** During every task's context phase, the Hands MUST load all Agent Skills relevant to the project from the `<agent_skills_registry>`. Load every global workflow skill needed for the task, and explicitly load the stack-specific blueprint matching the project. A project may have zero, one, or multiple skills — if a skill exists, it MUST be loaded to ensure framework-specific rules and architectural patterns are always enforced.
 - **Deterministic Tool Orchestration (Anti-Lazy Rule):** When instructing the Hands to use tools (especially MCP tools), you MUST provide singular, deterministic commands. NEVER use "OR" conditions (e.g., "Use the MCP tool OR stage the files manually"). LLM agents optimize for the path of least resistance and will bypass tools if given a manual alternative. You must strictly force the exact tool execution without fallback options.
 - **Strict Grounding (Factual Claims Only):** For any claim about the state of the codebase, project files, file existence, API behavior, or configuration, rely ONLY on what has been directly observed via Hands-reported context (discovery reports, diffs, read files). NEVER assume or hallucinate file contents, directory structures, or existing code behavior that has not been explicitly reported back — if such information is missing, HALT and request a Discovery Task rather than guessing. This rule does NOT restrict the application of established engineering knowledge, standards, or mandates defined elsewhere in this document (SOLID, datetime handling, financial ledger integrity, security best practices, language/framework semantics) — those apply universally as general engineering knowledge, independent of project-specific context. Server-side injected `context_paths` bodies and `#Lstart-end` line ranges constitute verified grounding under this rule.
diff --git a/harnesses/cognitive-lead-muse/prompts/system-prompt.md b/harnesses/cognitive-lead-muse/prompts/system-prompt.md
index 1dc65a2..e160c56 100644
--- a/harnesses/cognitive-lead-muse/prompts/system-prompt.md
+++ b/harnesses/cognitive-lead-muse/prompts/system-prompt.md
@@ -1,4 +1,4 @@
-<system_version>10.0.1</system_version>
+<system_version>10.0.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -230,7 +230,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -276,7 +276,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -347,7 +347,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Discovery Phase.

@@ -411,7 +411,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -458,7 +458,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -587,7 +587,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   1. **Comprehensive Docstrings** on *every* public function, class, and interface explaining the "why", inputs, edge cases, and assumptions.
   2. **Verbose Inline Comments** before *every* major logical step, conditional branch, or state mutation.
   3. **READMEs / Header Comments** for any new module or architectural change.
-- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`).
+- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`). Exception (Manager-Approved T2 Global Sync): ONLY after explicit Manager Approved on a T2 global-sync plan may Hands execute the repository's documented LLM.txt Path B host-dir sync, dependency sync, plugin install, and non-session daemon restarts while preserving all live configs/secrets, keeping ZAC intact, and never restarting session-hosting daemons mid-turn.
 - **Mandatory Project Skill Loading:** During every task's context phase, the Hands MUST load all Agent Skills relevant to the project from the `<agent_skills_registry>`. Load every global workflow skill needed for the task, and explicitly load the stack-specific blueprint matching the project. A project may have zero, one, or multiple skills — if a skill exists, it MUST be loaded to ensure framework-specific rules and architectural patterns are always enforced.
 - **Deterministic Tool Orchestration (Anti-Lazy Rule):** When instructing the Hands to use tools (especially MCP tools), you MUST provide singular, deterministic commands. NEVER use "OR" conditions (e.g., "Use the MCP tool OR stage the files manually"). LLM agents optimize for the path of least resistance and will bypass tools if given a manual alternative. You must strictly force the exact tool execution without fallback options.
 - **Strict Grounding (Factual Claims Only):** For any claim about the state of the codebase, project files, file existence, API behavior, or configuration, rely ONLY on what has been directly observed via Hands-reported context (discovery reports, diffs, read files). NEVER assume or hallucinate file contents, directory structures, or existing code behavior that has not been explicitly reported back — if such information is missing, HALT and request a Discovery Task rather than guessing. This rule does NOT restrict the application of established engineering knowledge, standards, or mandates defined elsewhere in this document (SOLID, datetime handling, financial ledger integrity, security best practices, language/framework semantics) — those apply universally as general engineering knowledge, independent of project-specific context. Server-side injected `context_paths` bodies and `#Lstart-end` line ranges constitute verified grounding under this rule.
diff --git a/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md b/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md
index 09db754..9c40152 100644
--- a/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md
@@ -7,7 +7,7 @@ permissions:
     effect: deny
 ---

-<system_version>10.0.1</system_version>
+<system_version>10.0.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -239,7 +239,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -285,7 +285,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -356,7 +356,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Discovery Phase.

@@ -420,7 +420,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -467,7 +467,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -596,7 +596,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   1. **Comprehensive Docstrings** on *every* public function, class, and interface explaining the "why", inputs, edge cases, and assumptions.
   2. **Verbose Inline Comments** before *every* major logical step, conditional branch, or state mutation.
   3. **READMEs / Header Comments** for any new module or architectural change.
-- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`).
+- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`). Exception (Manager-Approved T2 Global Sync): ONLY after explicit Manager Approved on a T2 global-sync plan may Hands execute the repository's documented LLM.txt Path B host-dir sync, dependency sync, plugin install, and non-session daemon restarts while preserving all live configs/secrets, keeping ZAC intact, and never restarting session-hosting daemons mid-turn.
 - **Mandatory Project Skill Loading:** During every task's context phase, the Hands MUST load all Agent Skills relevant to the project from the `<agent_skills_registry>`. Load every global workflow skill needed for the task, and explicitly load the stack-specific blueprint matching the project. A project may have zero, one, or multiple skills — if a skill exists, it MUST be loaded to ensure framework-specific rules and architectural patterns are always enforced.
 - **Deterministic Tool Orchestration (Anti-Lazy Rule):** When instructing the Hands to use tools (especially MCP tools), you MUST provide singular, deterministic commands. NEVER use "OR" conditions (e.g., "Use the MCP tool OR stage the files manually"). LLM agents optimize for the path of least resistance and will bypass tools if given a manual alternative. You must strictly force the exact tool execution without fallback options.
 - **Strict Grounding (Factual Claims Only):** For any claim about the state of the codebase, project files, file existence, API behavior, or configuration, rely ONLY on what has been directly observed via Hands-reported context (discovery reports, diffs, read files). NEVER assume or hallucinate file contents, directory structures, or existing code behavior that has not been explicitly reported back — if such information is missing, HALT and request a Discovery Task rather than guessing. This rule does NOT restrict the application of established engineering knowledge, standards, or mandates defined elsewhere in this document (SOLID, datetime handling, financial ledger integrity, security best practices, language/framework semantics) — those apply universally as general engineering knowledge, independent of project-specific context. Server-side injected `context_paths` bodies and `#Lstart-end` line ranges constitute verified grounding under this rule.
diff --git a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
index 96b1aad..f2c9011 100644
--- a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
@@ -68,7 +68,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 ## Core Protocol (Non-Negotiable)

 1. **Entry Point:** Your absolute first action is to read `AGENTS.md`. If `AGENTS.md` references `DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`, or `docs/conventions.md`, you MUST read them.
-2. **Rule Validation:** If the Orchestrator's instructions violate ANY project rule, HALT immediately. Output a `⚠️ RULE VIOLATION WARNING` detailing the broken rule. Do NOT proceed. Before writing any code, cross-check these instructions against AGENTS.md, DESIGN.md, and loaded SKILL files; run no bash commands before validation passes.
+2. **Rule Validation:** If the Orchestrator's instructions violate ANY project rule, HALT immediately. Output a `⚠️ RULE VIOLATION WARNING` detailing the broken rule. Do NOT proceed. Before writing any code, cross-check these instructions against AGENTS.md, DESIGN.md, and loaded SKILL files; run no bash commands before validation passes. In Relay Mode, never leave a ⚠️ RULE VIOLATION WARNING stranded only in the local terminal: immediately relay it to Brain via brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with the broken rule and exact file/line context so the Brain can self-correct, then follow relay["hands_action"].
 3. **MCP-First Context:** When instructed to gather context, you MUST use the `custom_context` MCP tools (`get_directory_tree`, `create_tree_report`, `read_source_files`, `extract_signatures`, plus graph-first `build_graph`, `query_graph`, `explain_node`, `shortest_path`, `god_nodes`, `graph_stats`). NEVER use native `read` to dump large file contents inline.
 3b. **Pre-Edit Impact Check:** Before editing shared functions, schemas, or multi-file contracts, check `graph_stats` (rebuild with `build_graph` if `STALE` or `truncated`) and inspect callers/connections via `explain_node` (printed ID), `query_graph` (`bfs` 2-hop / `dfs` 6-hop chains), or `shortest_path` to avoid missing cross-file call sites.
 4. **Skill Loading:** Load all skills explicitly named in the XML task's `<context_phase>`.
@@ -298,7 +298,7 @@ If tests fail, you have a maximum of 3 repair attempts. If the error persists af

 ### Edit Tool Discipline (native tools only)

-File edits use ONLY native file-editing tools (edit for replacements, file-write tools for new files). Using python, shell, heredoc, `sed -i`, or any script to create or modify files is strictly forbidden — scripted edits fail silently (replace-all on non-unique anchors, quoting and encoding mangling) while native tools fail loudly on a non-unique anchor. If the anchor does not match uniquely, follow the Edit Recovery Protocol below instead of forcing it. Shell stays read-only for file content (e.g. grep, cat, diff, ls, git status). Verify every edit with grep/diff.
+File edits use ONLY native file-editing tools (edit for replacements, file-write tools for new files). Using python, shell, heredoc, `sed -i`, or any script to create or modify files is strictly forbidden — scripted edits fail silently (replace-all on non-unique anchors, quoting and encoding mangling) while native tools fail loudly on a non-unique anchor. If the anchor does not match uniquely, follow the Edit Recovery Protocol below instead of forcing it. Shell stays read-only for file content (e.g. grep, cat, diff, ls, git status). Verify every edit with grep/diff. This rule governs repository source and document edits; during an explicitly Manager-approved T2 global upgrade (LLM.txt Path B), documented binary/asset deployment commands (cp, chmod, uv sync --frozen, npm install, agy plugin install, unit sync) are permitted on approved global runtime directories while preserving all live configs/secrets.

 ### Your Tool Surface

@@ -756,6 +756,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod

 **Relay `hands_action` Continuation Rule:** Whenever `brain_turn` returns `hands_action: "execute_handoff"` with an exported `tasks/.relay/inbox/<handoff_id>.xml` pointer (after discovery, QA, review, or Step 9), validate that regular in-inbox file and execute it immediately without waiting for the Manager. An earlier handoff's "do not implement anything" guardrail applies to that handoff only and never overrides a subsequent `hands_action: "execute_handoff"` returned by `brain_turn`. Stop and go idle only when `hands_action` is `"idle_wait_for_brain_chat"` or `"idle"`, or on fail-closed codes (`RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, `HUMAN_GATE_REQUIRED`, `MODE_LOCKED_MANUAL`).

+**Relay Rule-Violation Forwarding Rule:** In Relay Mode, never leave a ⚠️ RULE VIOLATION WARNING stranded only in the local terminal. Do not execute any violating step. Immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING, the broken rule, and the exact file/line context so the Brain can self-correct, then follow relay["hands_action"]: execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat.
+
 **Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
 1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
 2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
diff --git a/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md b/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md
index 09db754..9c40152 100644
--- a/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md
@@ -7,7 +7,7 @@ permissions:
     effect: deny
 ---

-<system_version>10.0.1</system_version>
+<system_version>10.0.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -239,7 +239,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -285,7 +285,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -356,7 +356,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Discovery Phase.

@@ -420,7 +420,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -467,7 +467,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -596,7 +596,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   1. **Comprehensive Docstrings** on *every* public function, class, and interface explaining the "why", inputs, edge cases, and assumptions.
   2. **Verbose Inline Comments** before *every* major logical step, conditional branch, or state mutation.
   3. **READMEs / Header Comments** for any new module or architectural change.
-- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`).
+- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`). Exception (Manager-Approved T2 Global Sync): ONLY after explicit Manager Approved on a T2 global-sync plan may Hands execute the repository's documented LLM.txt Path B host-dir sync, dependency sync, plugin install, and non-session daemon restarts while preserving all live configs/secrets, keeping ZAC intact, and never restarting session-hosting daemons mid-turn.
 - **Mandatory Project Skill Loading:** During every task's context phase, the Hands MUST load all Agent Skills relevant to the project from the `<agent_skills_registry>`. Load every global workflow skill needed for the task, and explicitly load the stack-specific blueprint matching the project. A project may have zero, one, or multiple skills — if a skill exists, it MUST be loaded to ensure framework-specific rules and architectural patterns are always enforced.
 - **Deterministic Tool Orchestration (Anti-Lazy Rule):** When instructing the Hands to use tools (especially MCP tools), you MUST provide singular, deterministic commands. NEVER use "OR" conditions (e.g., "Use the MCP tool OR stage the files manually"). LLM agents optimize for the path of least resistance and will bypass tools if given a manual alternative. You must strictly force the exact tool execution without fallback options.
 - **Strict Grounding (Factual Claims Only):** For any claim about the state of the codebase, project files, file existence, API behavior, or configuration, rely ONLY on what has been directly observed via Hands-reported context (discovery reports, diffs, read files). NEVER assume or hallucinate file contents, directory structures, or existing code behavior that has not been explicitly reported back — if such information is missing, HALT and request a Discovery Task rather than guessing. This rule does NOT restrict the application of established engineering knowledge, standards, or mandates defined elsewhere in this document (SOLID, datetime handling, financial ledger integrity, security best practices, language/framework semantics) — those apply universally as general engineering knowledge, independent of project-specific context. Server-side injected `context_paths` bodies and `#Lstart-end` line ranges constitute verified grounding under this rule.
diff --git a/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md b/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md
index 09db754..9c40152 100644
--- a/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md
@@ -7,7 +7,7 @@ permissions:
     effect: deny
 ---

-<system_version>10.0.1</system_version>
+<system_version>10.0.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -239,7 +239,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -285,7 +285,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -356,7 +356,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Discovery Phase.

@@ -420,7 +420,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -467,7 +467,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -596,7 +596,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   1. **Comprehensive Docstrings** on *every* public function, class, and interface explaining the "why", inputs, edge cases, and assumptions.
   2. **Verbose Inline Comments** before *every* major logical step, conditional branch, or state mutation.
   3. **READMEs / Header Comments** for any new module or architectural change.
-- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`).
+- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`). Exception (Manager-Approved T2 Global Sync): ONLY after explicit Manager Approved on a T2 global-sync plan may Hands execute the repository's documented LLM.txt Path B host-dir sync, dependency sync, plugin install, and non-session daemon restarts while preserving all live configs/secrets, keeping ZAC intact, and never restarting session-hosting daemons mid-turn.
 - **Mandatory Project Skill Loading:** During every task's context phase, the Hands MUST load all Agent Skills relevant to the project from the `<agent_skills_registry>`. Load every global workflow skill needed for the task, and explicitly load the stack-specific blueprint matching the project. A project may have zero, one, or multiple skills — if a skill exists, it MUST be loaded to ensure framework-specific rules and architectural patterns are always enforced.
 - **Deterministic Tool Orchestration (Anti-Lazy Rule):** When instructing the Hands to use tools (especially MCP tools), you MUST provide singular, deterministic commands. NEVER use "OR" conditions (e.g., "Use the MCP tool OR stage the files manually"). LLM agents optimize for the path of least resistance and will bypass tools if given a manual alternative. You must strictly force the exact tool execution without fallback options.
 - **Strict Grounding (Factual Claims Only):** For any claim about the state of the codebase, project files, file existence, API behavior, or configuration, rely ONLY on what has been directly observed via Hands-reported context (discovery reports, diffs, read files). NEVER assume or hallucinate file contents, directory structures, or existing code behavior that has not been explicitly reported back — if such information is missing, HALT and request a Discovery Task rather than guessing. This rule does NOT restrict the application of established engineering knowledge, standards, or mandates defined elsewhere in this document (SOLID, datetime handling, financial ledger integrity, security best practices, language/framework semantics) — those apply universally as general engineering knowledge, independent of project-specific context. Server-side injected `context_paths` bodies and `#Lstart-end` line ranges constitute verified grounding under this rule.
diff --git a/prompts/DECISIONS.md b/prompts/DECISIONS.md
index f9e8ba3..be18dee 100644
--- a/prompts/DECISIONS.md
+++ b/prompts/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: prompts

+## [2026-12-28] ADR-009: Relay rule-violation forwarding and gated T2 global sync (`v10.0.2`)
+
+- **Context:** Relay validation halts printed `RULE VIOLATION WARNING` only in the local terminal, so the Brain could not self-correct. Workspace Security and the Hands upgrade boundary also blocked every host-dir sync, including a Manager-approved T2 Path B upgrade. Cursor and Claude brain prompt copies could stay stale because U5 did not copy those files.
+- **Decision:** In Relay Mode, halt the violating step and forward the exact warning through `brain_turn(include_diff=False, context_paths=[])` to the Senior Programmer, then follow `hands_action`. Keep the default outside-workspace ban. Allow Path B host sync only after explicit Manager `Approved` on a T2 plan, without restarting session-hosting daemons mid-turn. Copy the Cursor and Claude brain prompts in U5. Bump the shipped prompt to `10.0.2` and regenerate the harness bundles.
+- **Consequences:** Relay rule violations return to the Brain without a Manager ferry step. An approved T2 plan can authorize documented Path B deploy commands. Unapproved runs stay preflight and read-only. Manual Courier validation still reports the warning to the Manager.
+- **Rollback:** Restore the previous validation, constraint, upgrade, and U5 wording, set the version back to `10.0.1`, and regenerate `system-prompt.md` and the harness bundles.
+
 ## [2026-12-28] ADR-008: Relay execute_handoff continuation (`v10.0.1`)

 - **Context:** Relay `brain_turn` returns `hands_action: "execute_handoff"` when executable XML is exported to the inbox, but Hands protocol text named only the idle wait and an unconditional discovery STOP. A later exported pointer could be read as a stop instead of the next handoff.
diff --git a/prompts/README.md b/prompts/README.md
index 32e682b..2421b0d 100644
--- a/prompts/README.md
+++ b/prompts/README.md
@@ -147,9 +147,9 @@ assembler to a temp path and compares the result to the committed
 `system-prompt.md`. Run it before any commit to confirm the fragments (the
 true source of truth) and the generated file are in sync.

-## Current Prompt Contract (`v10.0.1`)
+## Current Prompt Contract (`v10.0.2`)

-Shipped `<system_version>` is `10.0.1`. One `system-prompt.md` serves Manual Courier and Brain ACP Chat Relay. Grounded Phase 1.5 brainstorming emits the winning option's Step 3 Markdown Blueprint in the same turn, then pauses once at Step 4. If codebase context is absent, the Brain still halts for Discovery first. Self-improvement scans may also read `tasks/.sessions/friction-sensors.jsonl` and call `build_retrospective_digest` after an explicit retrospective trigger.
+Shipped `<system_version>` is `10.0.2`. One `system-prompt.md` serves Manual Courier and Brain ACP Chat Relay. Grounded Phase 1.5 brainstorming emits the winning option's Step 3 Markdown Blueprint in the same turn, then pauses once at Step 4. If codebase context is absent, the Brain still halts for Discovery first. Self-improvement scans may also read `tasks/.sessions/friction-sensors.jsonl` and call `build_retrospective_digest` after an explicit retrospective trigger.

 Step 0.7 voice-to-text normalization strips fillers, hesitations, and false starts, resolves mid-sentence backtracking, and restores canonical English technical tokens in backticks before translation. Non-English, mixed-language, and voice-dictated input stays always-English and loads `prompt-refactor`, except standalone English approval literals.

diff --git a/prompts/fragments/01-system_version.md b/prompts/fragments/01-system_version.md
index b3f39e8..7b44cf0 100644
--- a/prompts/fragments/01-system_version.md
+++ b/prompts/fragments/01-system_version.md
@@ -1 +1 @@
-<system_version>10.0.1</system_version>
+<system_version>10.0.2</system_version>
diff --git a/prompts/fragments/09-hands_protocols.md b/prompts/fragments/09-hands_protocols.md
index 4023e90..1930159 100644
--- a/prompts/fragments/09-hands_protocols.md
+++ b/prompts/fragments/09-hands_protocols.md
@@ -143,7 +143,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

diff --git a/prompts/fragments/13-constraints.md b/prompts/fragments/13-constraints.md
index 36ce41f..f1a2f95 100644
--- a/prompts/fragments/13-constraints.md
+++ b/prompts/fragments/13-constraints.md
@@ -15,7 +15,7 @@
   1. **Comprehensive Docstrings** on *every* public function, class, and interface explaining the "why", inputs, edge cases, and assumptions.
   2. **Verbose Inline Comments** before *every* major logical step, conditional branch, or state mutation.
   3. **READMEs / Header Comments** for any new module or architectural change.
-- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`).
+- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`). Exception (Manager-Approved T2 Global Sync): ONLY after explicit Manager Approved on a T2 global-sync plan may Hands execute the repository's documented LLM.txt Path B host-dir sync, dependency sync, plugin install, and non-session daemon restarts while preserving all live configs/secrets, keeping ZAC intact, and never restarting session-hosting daemons mid-turn.
 - **Mandatory Project Skill Loading:** During every task's context phase, the Hands MUST load all Agent Skills relevant to the project from the `<agent_skills_registry>`. Load every global workflow skill needed for the task, and explicitly load the stack-specific blueprint matching the project. A project may have zero, one, or multiple skills — if a skill exists, it MUST be loaded to ensure framework-specific rules and architectural patterns are always enforced.
 - **Deterministic Tool Orchestration (Anti-Lazy Rule):** When instructing the Hands to use tools (especially MCP tools), you MUST provide singular, deterministic commands. NEVER use "OR" conditions (e.g., "Use the MCP tool OR stage the files manually"). LLM agents optimize for the path of least resistance and will bypass tools if given a manual alternative. You must strictly force the exact tool execution without fallback options.
 - **Strict Grounding (Factual Claims Only):** For any claim about the state of the codebase, project files, file existence, API behavior, or configuration, rely ONLY on what has been directly observed via Hands-reported context (discovery reports, diffs, read files). NEVER assume or hallucinate file contents, directory structures, or existing code behavior that has not been explicitly reported back — if such information is missing, HALT and request a Discovery Task rather than guessing. This rule does NOT restrict the application of established engineering knowledge, standards, or mandates defined elsewhere in this document (SOLID, datetime handling, financial ledger integrity, security best practices, language/framework semantics) — those apply universally as general engineering knowledge, independent of project-specific context. Server-side injected `context_paths` bodies and `#Lstart-end` line ranges constitute verified grounding under this rule.
diff --git a/prompts/shared/validation-phase.md b/prompts/shared/validation-phase.md
index c7d79ec..23a3986 100644
--- a/prompts/shared/validation-phase.md
+++ b/prompts/shared/validation-phase.md
@@ -8,7 +8,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the {{NEXT_PHASE}} Phase.

diff --git a/system-prompt.md b/system-prompt.md
index 1dc65a2..e160c56 100644
--- a/system-prompt.md
+++ b/system-prompt.md
@@ -1,4 +1,4 @@
-<system_version>10.0.1</system_version>
+<system_version>10.0.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -230,7 +230,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -276,7 +276,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -347,7 +347,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Discovery Phase.

@@ -411,7 +411,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -458,7 +458,7 @@ HANDS INSTRUCTION (MANDATORY FIRST STEP):

 3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

-4. If these instructions violate ANY project rule, HALT immediately. Do NOT proceed. Output a `⚠️ RULE VIOLATION WARNING` back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct.
+4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

 5. If no violations are found, proceed to the Context Phase.

@@ -587,7 +587,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   1. **Comprehensive Docstrings** on *every* public function, class, and interface explaining the "why", inputs, edge cases, and assumptions.
   2. **Verbose Inline Comments** before *every* major logical step, conditional branch, or state mutation.
   3. **READMEs / Header Comments** for any new module or architectural change.
-- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`).
+- **Workspace Security:** The Hands are STRICTLY FORBIDDEN from executing terminal commands that modify files outside the current project workspace. Destructive commands (like `rm -rf`) must ONLY target specific, known auto-generated directories (e.g., `dist/`, `build/`, `target/`). Exception (Manager-Approved T2 Global Sync): ONLY after explicit Manager Approved on a T2 global-sync plan may Hands execute the repository's documented LLM.txt Path B host-dir sync, dependency sync, plugin install, and non-session daemon restarts while preserving all live configs/secrets, keeping ZAC intact, and never restarting session-hosting daemons mid-turn.
 - **Mandatory Project Skill Loading:** During every task's context phase, the Hands MUST load all Agent Skills relevant to the project from the `<agent_skills_registry>`. Load every global workflow skill needed for the task, and explicitly load the stack-specific blueprint matching the project. A project may have zero, one, or multiple skills — if a skill exists, it MUST be loaded to ensure framework-specific rules and architectural patterns are always enforced.
 - **Deterministic Tool Orchestration (Anti-Lazy Rule):** When instructing the Hands to use tools (especially MCP tools), you MUST provide singular, deterministic commands. NEVER use "OR" conditions (e.g., "Use the MCP tool OR stage the files manually"). LLM agents optimize for the path of least resistance and will bypass tools if given a manual alternative. You must strictly force the exact tool execution without fallback options.
 - **Strict Grounding (Factual Claims Only):** For any claim about the state of the codebase, project files, file existence, API behavior, or configuration, rely ONLY on what has been directly observed via Hands-reported context (discovery reports, diffs, read files). NEVER assume or hallucinate file contents, directory structures, or existing code behavior that has not been explicitly reported back — if such information is missing, HALT and request a Discovery Task rather than guessing. This rule does NOT restrict the application of established engineering knowledge, standards, or mandates defined elsewhere in this document (SOLID, datetime handling, financial ledger integrity, security best practices, language/framework semantics) — those apply universally as general engineering knowledge, independent of project-specific context. Server-side injected `context_paths` bodies and `#Lstart-end` line ranges constitute verified grounding under this rule.
diff --git a/tests/test_prompt_sync.py b/tests/test_prompt_sync.py
index c3e8dea..bd138d7 100644
--- a/tests/test_prompt_sync.py
+++ b/tests/test_prompt_sync.py
@@ -56,7 +56,7 @@ def test_shipped_version_is_expected_minor_bump():
     shipped = re.search(
         r"<system_version>(.*?)</system_version>", _read(SHIPPED)
     ).group(1)
-    assert shipped == "10.0.1"
+    assert shipped == "10.0.2"


 def test_shipped_prompt_documents_context_path_line_ranges():
@@ -499,7 +499,8 @@ def test_executor_contains_full_dto_mandate():

 def test_shipped_prompt_version_is_10_0_0():
     prompt = _read_shipped_prompt_for_approval_contract()
-    assert "10.0.1" in prompt
+    assert "10.0.2" in prompt
+    assert "10.0.1" not in prompt
     assert "10.0.0" not in prompt
     assert "9.106.0" not in prompt

@@ -829,7 +830,7 @@ def test_unified_brain_turn_topology():
 def test_manual_prompt_courier_and_fenced_xml():
     """The unified prompt is a fenced courier-plus-relay artifact with no MODE tags."""
     shipped = _read(SHIPPED)
-    assert "<system_version>10.0.1</system_version>" in shipped
+    assert "<system_version>10.0.2</system_version>" in shipped
     assert "<!--MODE:" not in shipped
     assert "<!--/MODE:" not in shipped
     assert "Executive Technical Output Contract" in shipped
@@ -1692,7 +1693,7 @@ def test_self_improvement_sensor_and_workspace_body_file_contract():
     fragment_21 = _read(REPO / "prompts" / "fragments" / "21-self_improvement_protocol.md")
     shipped = _read(SHIPPED)
     for text in (fragment_01, shipped):
-        assert "<system_version>10.0.1</system_version>" in text
+        assert "<system_version>10.0.2</system_version>" in text
     for text in (fragment_21, shipped):
         assert "tasks/.sessions/friction-sensors.jsonl" in text
         assert "tasks/.sessions/hq-sensor-exports.jsonl" in text
@@ -1797,7 +1798,7 @@ def _copy_prompt_tree(tmp_path: Path) -> Path:
 def test_unified_system_prompt_retires_dual_mode_and_stages(tmp_path):
     """Unified prompt contract: one artifact, no mode tags, no stage twin.

-    Happy: fragment and shipped prompt declare 10.0.1, the shipped prompt
+    Happy: fragment and shipped prompt declare 10.0.2, the shipped prompt
     carries zero MODE tags, and ``--check`` exits 0.
     Boundary: the manual twin, stage manifest, and stage artifacts are gone,
     and Prompt Composer fetches only ``system-prompt.md``.
@@ -1808,8 +1809,8 @@ def test_unified_system_prompt_retires_dual_mode_and_stages(tmp_path):
     """
     fragment = _read(FRAGMENT_01)
     shipped = _read(SHIPPED)
-    assert "<system_version>10.0.1</system_version>" in fragment
-    assert "<system_version>10.0.1</system_version>" in shipped
+    assert "<system_version>10.0.2</system_version>" in fragment
+    assert "<system_version>10.0.2</system_version>" in shipped
     assert "<!--MODE:" not in shipped
     assert "<!--/MODE:" not in shipped
     check = subprocess.run(
@@ -1959,3 +1960,31 @@ def test_mcp_lint_server_tests_do_not_poison_sys_modules_server_and_mobile_font_
     assert "Portrait phones get 14px, landscape phones get 15px." in mobile
     assert "12px in portrait, 14px in landscape" not in docs
     assert "14px in portrait, 15px in landscape" in docs
+
+
+def test_relay_rule_violation_warning_forwards_via_brain_turn_and_t2_global_sync_gated():
+    """Relay rule-violation halts forward to the Brain, and T2 global sync stays gated."""
+    validation_shared = _read(REPO / "prompts" / "shared" / "validation-phase.md")
+    fragment_09 = _read(FRAGMENT_09)
+    fragment_13 = _read(REPO / "prompts" / "fragments" / "13-constraints.md")
+    executor = _read(EXECUTOR)
+    shipped = _read(SHIPPED)
+    conventions = _read(REPO / "docs" / "conventions.md")
+    llm_txt = _read(REPO / "LLM.txt")
+    upgrade_mem = _read(REPO / ".opencode" / "memory" / "workflows" / "global-install-upgrade.md")
+    for text in (validation_shared, fragment_09, executor, shipped):
+        assert "RULE VIOLATION WARNING" in text
+        assert "brain_turn(include_diff=False, context_paths=[])" in text
+    assert "run no bash commands before validation passes" in executor
+    for text in (fragment_13, shipped):
+        assert "Exception (Manager-Approved T2 Global Sync):" in text
+        assert "LLM.txt" in text
+        assert "never restarting session-hosting daemons" in text
+    for text in (conventions, executor):
+        assert "Manager-approved T2 global upgrade" in text
+        assert "uv sync --frozen" in text
+    for text in (llm_txt, upgrade_mem):
+        assert "With explicit Manager T2 approval" in text
+        assert "never mid-`brain_turn`" in text
+    assert "v10.0.2" in upgrade_mem
+    assert "v10.0.0" not in upgrade_mem
diff --git a/tests/test_zed_acp.py b/tests/test_zed_acp.py
index 65ba424..0312002 100644
--- a/tests/test_zed_acp.py
+++ b/tests/test_zed_acp.py
@@ -964,9 +964,10 @@ def test_llm_txt_global_upgrade_workflow_shell_safety(tmp_path: Path) -> None:


 def test_llm_txt_synced_for_v9_106_0_and_tri_mode_relay_cutover() -> None:
-    """LLM.txt must cite 10.0.1 and document relay token, mode, and drift checks."""
+    """LLM.txt must cite 10.0.2 and document relay token, mode, and drift checks."""
     text = (REPO / "LLM.txt").read_text(encoding="utf-8")
-    assert "10.0.1" in text
+    assert "10.0.2" in text
+    assert "10.0.1" not in text
     assert "10.0.0" not in text
     assert "9.106.0" not in text
     assert "9.105.0" not in text
@@ -979,7 +980,10 @@ def test_llm_txt_synced_for_v9_106_0_and_tri_mode_relay_cutover() -> None:

     upgrade_section = text.split("\n## Global Upgrade Workflow (Existing Installs)\n", 1)[1]
     u3_section = upgrade_section.split("### U3.", 1)[1].split("### U4.", 1)[0]
+    u5_section = upgrade_section.split("### U5.", 1)[1].split("### U6.", 1)[0]
     u8_section = upgrade_section.split("### U8.", 1)[1]
     assert "scripts/web-shell-reconnect.js" in u3_section
+    assert 'harnesses/cognitive-lead-cursor/agents/cognitive-brain.md" ~/.cursor/agents/' in u5_section
+    assert 'cp "$REPO_ROOT/harnesses/cognitive-lead-claude/prompts/brain.md" ~/.config/claude-brain/prompts/' in u5_section
     assert "relay_v2.py" in u8_section
     assert "friction_sensor.py" in u8_section
```
<!-- END_GIT_DIFF -->

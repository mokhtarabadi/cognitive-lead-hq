# Task 476: Global sync, LLM.txt completion, and memory cleanup

**File:** `tasks/qa/476-global-sync-llm-txt-and-memory-cleanup.md`
**Source:** manager
**Type:** improvement
**Status:** in-progress
**Submitted:** 2026-12-15T06:14:51Z
**Started:** 2026-12-15T05:55:02Z

## Source Context

### Variant C: Manager (`**Source:** manager`)

## Goal

Complete `LLM.txt` for all five Hands harnesses and seven MCP servers, refresh and prune stale `.opencode/memory/` shards, sync all global homes and `systemd --user` units with zero drift, and verify all runtime and test gates.

## Manager's Notes

Keep protected user configs untouched (`~/.config/opencode/opencode.json`, `~/.config/opencode/.env`, `.venv/`, `planner-users.json`, `~/.gemini/antigravity-cli/settings.json`, `~/.cursor/cli-config.json`, `~/.grok/config.toml`, `~/.gemini/settings.json`). Keep `~/.agents/skills/` and `~/.gemini/{skills,agents,policies}` absent per ADR-023. Check `/proc/self/cgroup` before restarting `acp-*` units so the current session is not killed mid-turn.

## Local TODOs

- [x] Create `tasks/backlog/476-global-sync-llm-txt-and-memory-cleanup.md` and claim via `claim_next`
- [x] Update `LLM.txt` (refresh chain, Gemini permanent clone link, skill counts, 5-daemon ACP/MCP coverage, V2 permissions, Cursor `cli-config.json`, §9 version alignment) and pass targeted tests
- [x] Read, refresh, and (with Manager Safety Gate approval) clean `.opencode/memory/` shards and rebuild index
- [x] Rebuild repo artifacts and sync all global homes (`~/.config/opencode/`, Antigravity, Cursor, Grok, Gemini) with `uv sync --frozen`
- [x] Sync `systemd --user` units, `daemon-reload`, restart all 6 MCP units and non-self `acp-*` units
- [x] Run final verification gates, update `CHANGELOG.md`, lint, and transition to `tasks/qa/`
- [x] Reopen amendment: add TDD audit-parity test in `tests/test_zed_acp.py`
- [x] Reopen amendment: align `README.md` with single-source multi-harness, dual-mode, 26-skill, 5-daemon, and install-vs-upgrade truth
- [x] Reopen amendment: align `AGENTS.md` overview, atomic `custom_context_qa_transition`, and upgrade/install split (`< 32 KiB`)
- [x] Reopen amendment: fix `docs/` and `services/README.md` parity drift
- [x] Reopen amendment: polish `workflows/global-install-upgrade` boundary note, rebuild index, and run full verification

## Acceptance Criteria

- [x] `LLM.txt` documents all 5 ACP daemons, all 7 MCP servers, exact skill counts (`26` HQ / `27` in Cursor/Grok/Gemini), permanent-clone Gemini link, and `opencode.json` / `cli-config.permissions.json` parity
- [x] `.opencode/memory/` shards are refreshed (`workflows/global-install-upgrade`, `workflows/upstream-upgrade-dep-sync`, `opencode_config/global-skills-copy-excludes-docs`, `opencode_config/all_proxies_disabled`, `quirks/code_search_skill_sync_pattern`), Safety-Gate-confirmed deletions applied, and `.opencode/memory/index.md` rebuilt
- [x] Global homes (`~/.config/opencode/`, Antigravity, Cursor, Grok, Gemini) and `systemd --user` units match repo sources with zero drift (`diff -rq` clean) and protected user configs preserved
- [x] All 6 MCP units (`mcp-lint`, `mcp-context`, `mcp-memory`, `mcp-brain`, `mcp-planner`, `mcp-telegram`) and non-self `acp-*` units are `active` after restart
- [x] `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `agy plugin validate --strict harnesses/cognitive-lead-agy`, `check_docs_sync.py`, and full `rtk test` suite exit 0
- [x] `README.md`, `AGENTS.md`, `docs/`, `services/README.md`, and `workflows/global-install-upgrade` pass `test_final_repo_audit_single_source_and_lifecycle_docs` with `AGENTS.md < 32768` bytes

## Verification Evidence

- **Test command:** `rtk test uv run --project mcp-context-server --with pytest python -m pytest tests/test_zed_acp.py tests/test_grok_gemini_adapters.py tests/test_cursor_zac_guard.py tests/test_antigravity_zac_guard.py -q --tb=line`
- **Expected result:** harness/LLM.txt/Zed ACP tests exit 0
- **Actual result:** 51 passed in 4.32s
- **Exit code:** 0

- **Test command (full suite, post-final-edit):** `rtk test uv run --project mcp-context-server --with pytest python -m pytest tests/ -q --tb=line`
- **Expected result:** full suite exit 0
- **Actual result:** 1150 passed, 170 warnings in 96.07s (0:01:36)
- **Exit code:** 0

- **Other gates:** `python3 scripts/prompt-build/assemble_system_prompt.py --check` (`check: full prompt, manual prompt and 8 stage artifacts are current`, exit 0); `python3 scripts/build_antigravity_plugin.py --check` (`plugin (all): in sync (225 generated files, 8 harnesses)`, exit 0); `agy plugin validate --strict harnesses/cognitive-lead-agy` (`Validation passed`, exit 0); `python3 scripts/check_docs_sync.py` (`docs-sync: OK`, exit 0); `diff -rq` on `mcp-context-server/graph.py`, `system-prompt.md`, and `system-prompt.manual.md` exited 0 with zero diff; `systemctl --user is-active` returned `active` for all 11 units (`mcp-lint`, `mcp-context`, `mcp-memory`, `mcp-brain`, `mcp-planner`, `mcp-telegram`, `acp-agy`, `acp-cursor`, `acp-gemini`, `acp-grok`, `acp-opencode`); `~/.config/opencode/scripts/acp-hands.sh status` showed `opencode`, `agy`, `grok` `RUNNING`; `curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8108/` returned `200`.

- **Test command (Reopened final-audit amendment, post-final-edit):** `rtk test uv run --project mcp-context-server --with pytest python -m pytest tests/ -q --tb=line`
- **Expected result:** full suite exit 0 (including `test_final_repo_audit_single_source_and_lifecycle_docs`)
- **Actual result:** 1151 passed, 170 warnings in 95.41s (0:01:35)
- **Exit code:** 0

- **Other gates (Reopened amendment):** `wc -c AGENTS.md` (`18858` bytes < `32768`); `python3 scripts/prompt-build/assemble_system_prompt.py --check` (exit 0); `python3 scripts/build_antigravity_plugin.py --check` (`in sync (225 generated files, 8 harnesses)`, exit 0); `agy plugin validate --strict harnesses/cognitive-lead-agy` (`Validation passed`, exit 0); `python3 scripts/check_docs_sync.py` (`docs-sync: OK`, exit 0).

## Definition of Done

The task is NOT done unless ALL of the following are true:

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Restarting the `acp-*` unit that owns the current Hands process would send SIGTERM mid-turn; overwriting protected config files would drop API keys or user permissions.
- **Rollback plan:** Restore `LLM.txt` and `CHANGELOG.md` from git, restore any refreshed memory shards via `store_memory`, and re-run global sync from the previous commit.

---

## Execution Log & Reasoning

Created Task 476 in `tasks/backlog/` and claimed via `claim_next` into `tasks/in-progress/`. Updated `LLM.txt` to replace the broken `rsync ... 2>/dev/null || true` snippet with explicit per-directory sync + `uv sync --frozen`, fixed the Gemini permanent-clone link placeholder, corrected skill counts (`26` HQ / `27` Cursor, Grok, Gemini) and `~/.grok/agents/cognitive-{discovery,executor}.md`, expanded §7.8 and §10 from 3 to all 5 active ACP daemons (`acp-opencode`, `acp-agy`, `acp-grok`, `acp-cursor`, `acp-gemini`) plus `mcp-telegram`, synced §7 `opencode.json` V2 permissions and §7.12 Cursor `cli-config.json`, and updated §9 to `<system_version>` `9.102.0`.

Refreshed 5 stale `.opencode/memory/` shards (`workflows/global-install-upgrade`, `workflows/upstream-upgrade-dep-sync`, `opencode_config/global-skills-copy-excludes-docs`, `opencode_config/all_proxies_disabled`, `quirks/code_search_skill_sync_pattern`), obtained Manager Safety Gate confirmation (`Delete both obsolete shards`) via `ask_question` before calling `delete_memory` on `tooling/antigravity-cli-account-blocked` and `opencode_config/psiphon_user_mode_proxy_setup`, and rebuilt `.opencode/memory/index.md` (`38` memories).

Synced all global homes (`~/.config/opencode/`, Antigravity, Cursor, Grok, Gemini) with `uv sync --frozen` in each `.venv` server dir while preserving protected configs. Copied `services/{mcp,acp}-*.service` to `~/.config/systemd/user/`, ran `systemctl --user daemon-reload`, checked `/proc/self/cgroup` (tmux scope, not inside any `acp-*` cgroup), and restarted all 6 MCP units and all 5 `acp-*` daemons cleanly. Updated `CHANGELOG.md` under `[Unreleased]`.

**Reopened final-audit amendment (2026-12-15):** Added TDD test `test_final_repo_audit_single_source_and_lifecycle_docs` in `tests/test_zed_acp.py` (confirmed RED, 1 failed). Updated `README.md` (single-source multi-harness `harnesses/` overview, `manual` default vs `automatic` opt-in, 26/27 skill counts, 5 ACP daemons, `LLM.txt` initial install vs `project-memory` upgrade split), `AGENTS.md` (`18858` bytes < 32 KiB, atomic `custom_context_qa_transition`, lifecycle split), `docs/{conventions,architecture,data_model,gemini-cli,cursor,grok,zed-acp,services,setup}.md`, and `services/README.md` (5 ACP units, `DECISION_*` removal, `harnesses/` & `~/.cursor/rules/cursor-hands.mdc` fixes). Added the explicit `Role split:` line to `workflows/global-install-upgrade` and rebuilt `.opencode/memory/index.md` (`38` memories). All verification gates (`wc -c AGENTS.md`, `--check`, `validate --strict`, `check_docs_sync.py`, and `rtk test` full suite `1151 passed`) exited 0.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/AGENTS.md b/AGENTS.md
index c648f67..ec93d65 100644
--- a/AGENTS.md
+++ b/AGENTS.md
@@ -14,7 +14,7 @@ This file acts as the primary router. You MUST load and read the following docum

 ## Project Overview

-This repository is the Headquarters for the Cognitive Lead AI multi-agent system. It is a **documentation-only** repository containing system prompts, MCP servers, and Agent Skills (`SKILL.md`).
+This repository is the **Single Source of Truth** for the unified multi-harness Cognitive Lead AI platform — generating `system-prompt.md` (`automatic`), `system-prompt.manual.md` (`manual`), 8 stage prompts, and 8 `harnesses/` CLI bundles from `prompts/`, `agents/`, and `skill-templates/`, alongside Python MCP servers, `services/`, and `scripts/`.

 ## Setup & Dev Commands

@@ -37,7 +37,7 @@ This repository is the Headquarters for the Cognitive Lead AI multi-agent system
 - **Don't** make UI/UX changes without reading `DESIGN.md` first.
   -> **Do** follow `DESIGN.md` tokens always — colors, typography, spacing, and component styling come only from `DESIGN.md`. Never hard-code values. If `DESIGN.md` is missing, STOP for UI work and request it — do not proceed from memory (the Absent-File skip applies to non-UI tasks only).
 - **Don't** execute `git add`, `git commit`, `git checkout`, or `git push` autonomously or try to guess when to stage code — these commands are STRICTLY FORBIDDEN.
-  -> **Do** execute Git commands ONLY when explicitly instructed by an Orchestrator task block. Otherwise, rely on the `custom_context_stage_and_inject_diff` MCP tool.
+  -> **Do** execute Git commands ONLY when explicitly instructed by an Orchestrator task block. Otherwise, rely on `custom_context_qa_transition` (or `custom_context_stage_and_inject_diff` for parallel hunk isolation).
   -> **Exception:** the ONLY permitted autonomous Git operation is `git mv` for moving task files between Kanban directories (`backlog`, `in-progress`, `qa`, `completed`, `archive`).
 - **Don't** guess blindly when facing complex bugs, deadlocks, race conditions, or silent failures.
   -> **Do** utilize the `debug-instrumentation` skill to inject strategic logs and trace the runtime execution path.
@@ -56,11 +56,11 @@ This repository is the Headquarters for the Cognitive Lead AI multi-agent system
 - **Don't** skip the execution workflow for trivial, single-file changes.
   -> **Do** traverse the full workflow for every task; keep scope minimal for trivial changes.
 - **Don't** guess or assume intent from ambiguous, fragmented, or unclear Manager input.
-  -> **Do** HALT immediately, output a clarification request in simple English, and ask targeted questions to confirm the exact intent before proceeding. (Clarification Halt — V9.1.0)
+  -> **Do** HALT immediately, output a clarification request in simple English, and ask targeted questions to confirm the exact intent before proceeding.
 - **Don't** issue multi-step or large tasks without loading relevant skills and structuring work as a Goal.
-  -> **Do** instruct the Hands to load all relevant skills from `<agent_skills_registry>` and treat multi-phase implementations as Goal units with explicit verification gates. (Goal-Oriented Tasks — V9.1.0)
+  -> **Do** instruct the Hands to load all relevant skills from `<agent_skills_registry>` and treat multi-phase implementations as Goal units with explicit verification gates.
 - **Don't** execute independent file scans, signature extractions, or decoupled module changes serially.
-  -> **Do** spawn parallel subagents (up to 4 concurrent agents) via the `subagent` tool with `agent` set to `explore`, `general`, or `cognitive-discovery` whenever a task involves 2+ independent workstreams. (Parallel Agent Execution — V9.1.0)
+  -> **Do** spawn parallel subagents (up to 4 concurrent agents) via `cognitive-discovery` or disjoint implementation lanes for genuinely wide multi-directory/independent workstreams, avoiding subagent sprawl on focused lookups.
 - **Don't** reference task numbers in Markdown prose (prompts, skills, docs, headings).
   -> **Do** reference task numbers ONLY in code comments, `CHANGELOG.md`, task files, history archives, and HTML comments. See Task-Number Reference Discipline in `docs/conventions.md`.
 - **Don't** silently alter slice architecture or domain invariants.
@@ -74,7 +74,7 @@ When modifying this repository, you must keep these files synchronized:
 2. `CHANGELOG.md` (Keep a Changelog format)
 3. `DESIGN.md` (UI/UX design system, if modified)
 4. Relevant `SKILL.md` files (if structural patterns were altered)
-5. **Multi-Harness Sync (OpenCode → Antigravity, Cursor, Grok Build, Gemini CLI):** OpenCode files (`agents/*.md`, `skill-templates/*/`) remain the sole source of truth. Never hand-edit generated files inside `harnesses/cognitive-lead*/{agents,skills}/`. Whenever you edit `agents/*.md` or `skill-templates/*/`, run `python3 scripts/build_antigravity_plugin.py`, verify with `--check` and `agy plugin validate --strict harnesses/cognitive-lead-agy`, and reinstall all global targets (`agy plugin install harnesses/cognitive-lead-agy`, `~/.cursor/{skills,agents,rules}/`, `~/.grok/{skills,agents,rules}/`, and the Gemini CLI extension link `~/.gemini/extensions/cognitive-lead-gemini` plus `~/.gemini/{settings.json,GEMINI.md}`; never duplicate `~/.gemini/{skills,agents,policies}/`). Whenever you add or rename OpenCode tools, MCP servers, permissions, or protocol rules, update the hand-written adapter files for Antigravity (`harnesses/cognitive-lead-agy/`, `docs/antigravity.md`), Cursor (`harnesses/cognitive-lead-cursor/`, `docs/cursor.md`), Grok Build (`harnesses/cognitive-lead-grok/`, `docs/grok.md`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`, `docs/gemini-cli.md`) as well (see `docs/conventions.md`). Keep `~/.agents/skills/` absent per the OpenCode single-global-skill-root rule.
+5. **Multi-Harness Sync (OpenCode → Antigravity, Cursor, Grok Build, Gemini CLI):** OpenCode files (`agents/*.md`, `skill-templates/*/`) remain the sole source of truth. Never hand-edit generated files inside `harnesses/cognitive-lead*/{agents,skills}/`. Whenever you edit `agents/*.md` or `skill-templates/*/`, run `python3 scripts/build_antigravity_plugin.py`, verify with `--check` and `agy plugin validate --strict harnesses/cognitive-lead-agy`, and reinstall all global targets (`agy plugin install harnesses/cognitive-lead-agy`, `~/.cursor/{skills,agents,rules}/`, `~/.grok/{skills,agents,rules}/`, and the Gemini CLI extension link `~/.gemini/extensions/cognitive-lead-gemini` plus `~/.gemini/{settings.json,GEMINI.md}`; never duplicate `~/.gemini/{skills,agents,policies}/`). Whenever you add or rename OpenCode tools, MCP servers, permissions, or protocol rules, update the hand-written adapter files for Antigravity (`harnesses/cognitive-lead-agy/`, `docs/antigravity.md`), Cursor (`harnesses/cognitive-lead-cursor/`, `docs/cursor.md`), Grok Build (`harnesses/cognitive-lead-grok/`, `docs/grok.md`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`, `docs/gemini-cli.md`) as well (see `docs/conventions.md`). Keep `~/.agents/skills/` absent per the OpenCode single-global-skill-root rule. **Lifecycle split:** `LLM.txt` handles initial installation; `project-memory` (`workflows/global-install-upgrade`, `workflows/upstream-upgrade-dep-sync`) governs ongoing upgrades.

 ## 🛑 GATEKEEPER VALIDATION (HALT PROTOCOL)

@@ -146,8 +146,6 @@ When finishing a task, you MUST execute these exact steps in order:

 1. **Update Changelog:** You MUST insert a formal entry into CHANGELOG.md logging your modifications.
 2. **Write your Summary:** Manually write your architectural reasoning, local TODO checks, and execution notes into the active task file under "Execution Log & Reasoning".
-3. **Call MCP Tool (Staging):** Call the `custom_context_stage_and_inject_diff` MCP tool passing the task file path AND the `modified_files` array (list of all code files you changed) to automatically stage ONLY those files and inject the factual code diff. DO NOT execute any `git commit` commands afterward. If the staged diff contains another task's files, remove them first with the `custom_context_unstage_files` MCP tool (index-only, worktree untouched), then re-run staging with `skip_add=True` after your own hunk-level staging.
-4. **QA Transition (implementation tasks only):** After successful staging, move the implementation task file from `tasks/in-progress/` to `tasks/qa/` via the explicitly authorized `git mv` — the ONLY autonomous Git operation, reserved for Kanban transitions. Discovery tasks stay in place. Do NOT move the task to `tasks/completed/` at this stage.
-5. **Kanban Metadata Synchronization (mandatory after ANY authorized `git mv`):** After the move, you MUST update the task file's `**File:**` metadata header to the new path. If the move happened AFTER staging, you MUST also re-run `lint_task_file` and call `custom_context_stage_and_inject_diff` again using the NEW task path before notifying the Manager — the re-stage keeps the injected diff and the staging state in sync with the final path. Never notify the Manager with a stale `**File:**` header.
-6. **Closure (Manager-authorized only):** Move the task to `tasks/completed/` and update its status to `closed` ONLY after the Manager explicitly says "Approved for closure" or "Close task"; after that closure move, update the `**File:**` metadata to the new `tasks/completed/` path; then use `custom_context_commit_and_clean_task` as the ONLY commit path.
-7. **Notify Manager:** Read the active task file's `**File:**` path and confirm its lane. Automatic Mode notification: "Reasoning logged, Git diff injected, QA/review chained via `brain_turn`. Manager, approvals and Relay answers only — no ferrying." Manual Mode notification: "Reasoning logged, Git diff injected; QA/review prompt ready for the external Brain. Manager, paste the fenced prompt when ready — no autonomous Brain turn."
+3. **Atomic QA Transition (Staging + Move + Diff Injection):** Run `lint_task_file`, then call `custom_context_qa_transition(task_file_path, modified_files)` once — it atomically moves implementation tasks to `tasks/qa/`, updates the `**File:**` header, stages `modified_files`, and injects the factual diff. Never run a separate `git mv` + manual header edit + re-stage for QA transition, and never run `git commit` afterward. Reserve `custom_context_unstage_files` + `custom_context_stage_and_inject_diff(skip_add=True)` strictly for parallel-session hunk isolation. Discovery tasks stay in place.
+4. **Closure (Manager-authorized only):** Move the task to `tasks/completed/` and update its status to `closed` ONLY after the Manager explicitly says "Approved for closure" or "Close task"; after that closure move, update the `**File:**` metadata to the new `tasks/completed/` path; then use `custom_context_commit_and_clean_task` as the ONLY commit path.
+5. **Notify Manager:** Read the active task file's `**File:**` path and confirm its lane. Automatic Mode notification: "Reasoning logged, Git diff injected, QA/review chained via `brain_turn`. Manager, approvals and Relay answers only — no ferrying." Manual Mode notification: "Task implemented, reasoning logged, Git diff injected; QA/review prompt ready for the external Brain."
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 1b0a8df..e7fdd1d 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -12,6 +12,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Changed

+- **Task 476 — `LLM.txt` completion, `.opencode/memory/` cleanup, global home sync, and `systemd --user` restarts (2026-12-15):** completed `LLM.txt` (explicit per-server copy + `uv sync --frozen` refresh chain, permanent-clone Gemini link, exact `26`/`27` skill counts, all 5 ACP daemons and 7 MCP servers, `opencode.json` V2 permissions, `cli-config.permissions.json` parity, and §9 `<system_version>` `9.102.0` alignment); refreshed 5 stale `.opencode/memory/` shards (`workflows/global-install-upgrade`, `workflows/upstream-upgrade-dep-sync`, `opencode_config/global-skills-copy-excludes-docs`, `opencode_config/all_proxies_disabled`, `quirks/code_search_skill_sync_pattern`), deleted 2 obsolete shards (`tooling/antigravity-cli-account-blocked`, `opencode_config/psiphon_user_mode_proxy_setup`) with Manager Safety Gate approval, and rebuilt `.opencode/memory/index.md` (`38` memories); synced all global homes (`~/.config/opencode/`, Antigravity, Cursor, Grok, Gemini) with `uv sync --frozen` and `ZERO_DRIFT`, synced `systemd --user` units, and restarted all 6 MCP units and 5 ACP daemons; folded final governance/doc audit fixes (`README.md`, `AGENTS.md`, `docs/{conventions,architecture,data_model,gemini-cli,cursor,grok,zed-acp,services,setup}.md`, `services/README.md`, `workflows/global-install-upgrade` install-vs-upgrade split, and `test_final_repo_audit_single_source_and_lifecycle_docs` in `tests/test_zed_acp.py`).
+
 - **Task 475 reopened amendment — 7-seat, agent, skill, and stage-docstring alignment (`<system_version>` `9.102.0`) (2026-12-15):** added **Failure Modes & Blast Radius** + static-prefix/32 KiB routing to `software-architect.md` and `project-planner.md`, WCAG 2.2 AA (`24x24px`, `aria-live`, focus-not-obscured) + Idle-vs-Empty recovery to `ui-ux-designer.md`, surgical boundary checks + self-contained parallel lanes to `senior-programmer.md`, downstream QA capacity (`tasks/qa/` <= 3) to `sprint-strategist.md`, reproducible-defect `QA_REJECTED` guard to `qa-engineer.md`, and blast-radius checklist + `[NIT]`-non-blocking rule to `code-reviewer.md`; updated `agents/cognitive-executor.md` (manual-mode `brain_turn` guard, avoid subagent sprawl, surgical Plan-Execute-Observe) and `agents/cognitive-discovery.md` (`Stop-on-Satisfaction`); enhanced `prompt-refactor`, `testing-verification`, `code-search`, and `kanban-lifecycle` skills; reconciled `scripts/prompt-build/assemble_system_prompt.py` docstring with `prompts/stage-manifest.json`; added `test_task_475_amendment_role_agent_skill_contracts` in `tests/test_prompt_sync.py`; regenerated prompts, stage prompts, and all 8 harnesses (`225` files) and synced global homes (`ZERO_DRIFT`).

 - **Task 475 amendment — Prompt, agent, 7-seat, and multi-harness skill upgrades (`<system_version>` `9.102.0`) (2026-12-14):** added anti-context-anxiety & compaction handoff contracts to `agents/cognitive-executor.md` and `prompts/fragments/08-agentic_reasoning.md`; mandated self-contained subagent delegation (exact paths, constraints, `#Lstart-end` schema) across `agents/cognitive-executor.md`, `agents/cognitive-discovery.md`, `prompts/fragments/13-constraints.md`, and `skill-templates/code-search/SKILL.md`; upgraded 7-seat personas (`software-architect.md` Alternatives & Trade-offs, `ui-ux-designer.md` 4-State UI Matrix, `qa-engineer.md` 4-Category Test Matrix, `code-reviewer.md` `[BLOCKER]`/`[SHOULD FIX]`/`[NIT]` severity ranking); generalized `skill-templates/code-search/SKILL.md` and `skill-templates/governance/{SKILL.md,templates/audit.md}` for multi-harness portability; rebuilt `system-prompt.md`, `system-prompt.manual.md`, all 8 stage prompts, and all 8 harness bundles (`225` generated files across `8` harnesses); documented single-source generation via `scripts/build_antigravity_plugin.py` in `README.md` and `LLM.txt`, and synced global homes (Antigravity, OpenCode, Cursor, Grok, Gemini symlink) with zero drift.
diff --git a/LLM.txt b/LLM.txt
index ff44563..33bf8a2 100644
--- a/LLM.txt
+++ b/LLM.txt
@@ -109,9 +109,20 @@ opencode --version

 # 2. Re-sync every global install target from the fresh clone (Step 5, 6, 6.5).
 #    Servers, skills, agents, prompts, plugins — NOT just the servers.
-rsync -a --exclude='.venv' --exclude='__pycache__' \
-  /tmp/cognitive-lead-hq/mcp-{context,brain-bridge,lint,memory}-server/ \
-  ~/.config/opencode/ 2>/dev/null || true
+set -euo pipefail
+for srv in mcp-context-server mcp-memory-server mcp-lint-server mcp-brain-bridge; do
+  mkdir -p "$HOME/.config/opencode/$srv"
+  cp /tmp/cognitive-lead-hq/"$srv"/*.py /tmp/cognitive-lead-hq/"$srv"/pyproject.toml /tmp/cognitive-lead-hq/"$srv"/uv.lock "$HOME/.config/opencode/$srv/"
+  [ -d "$HOME/.config/opencode/$srv/.venv" ] && (cd "$HOME/.config/opencode/$srv" && uv sync --frozen)
+done
+mkdir -p ~/.config/opencode/mcp-common ~/.config/opencode/mcp-planner-server/static ~/.config/opencode/zen-bridge ~/.config/opencode/scripts
+cp -r /tmp/cognitive-lead-hq/mcp-common/. ~/.config/opencode/mcp-common/
+cp /tmp/cognitive-lead-hq/mcp-planner-server/{server.py,pyproject.toml,uv.lock,README.md,DECISIONS.md} ~/.config/opencode/mcp-planner-server/
+cp -r /tmp/cognitive-lead-hq/mcp-planner-server/static/. ~/.config/opencode/mcp-planner-server/static/
+[ -d ~/.config/opencode/mcp-planner-server/.venv ] && (cd ~/.config/opencode/mcp-planner-server && uv sync --frozen)
+cp /tmp/cognitive-lead-hq/zen-bridge/{proxy.py,pyproject.toml,README.md,DECISIONS.md} ~/.config/opencode/zen-bridge/
+cp /tmp/cognitive-lead-hq/scripts/{acp_daemon.py,acp-hands.sh,shell-aliases.sh} ~/.config/opencode/scripts/
+chmod +x ~/.config/opencode/scripts/{acp_daemon.py,acp-hands.sh,shell-aliases.sh}
 cp -r /tmp/cognitive-lead-hq/skill-templates/* ~/.config/opencode/skills/
 rm -f ~/.config/opencode/skills/{DECISIONS.md,README.md}
 cp /tmp/cognitive-lead-hq/agents/cognitive-{executor,discovery}.md ~/.config/opencode/agents/
@@ -152,7 +163,8 @@ if [ -f ~/.gemini/settings.json ] || command -v gemini >/dev/null 2>&1; then
   mkdir -p ~/.gemini/extensions
   rm -rf ~/.gemini/skills ~/.gemini/agents ~/.gemini/policies/zac.toml ~/.gemini/extensions/cognitive-lead
   cp /tmp/cognitive-lead-hq/harnesses/cognitive-lead-gemini/GEMINI.md ~/.gemini/GEMINI.md
-  gemini extensions link /path/to/cognitive-lead-hq/harnesses/cognitive-lead-gemini
+  # Replace <PERMANENT_CLONE> with your permanent repo path (never /tmp/cognitive-lead-hq, which Step 8 deletes):
+  gemini extensions link <PERMANENT_CLONE>/harnesses/cognitive-lead-gemini
 fi

 # 3. Refresh plugin caches so the next start reinstalls from the pushed sources.
@@ -167,10 +179,10 @@ systemctl --user restart zen-bridge

 # 5. Verify — drift audit, then the Manager restarts OpenCode to load the new binary.
 diff -q /tmp/cognitive-lead-hq/system-prompt.md ~/.config/opencode/system-prompt.md
-ls -1d ~/.config/opencode/skills/*/ | wc -l          # expect 24
+ls -1d ~/.config/opencode/skills/*/ | wc -l          # expect 26
 ls ~/.config/opencode/agents/*.md | wc -l            # expect 2
 ls ~/.config/opencode/build/stage-prompts/system-prompt.*.md | wc -l     # expect 8 (stage artifacts)
-systemctl --user is-active mcp-brain mcp-context mcp-lint mcp-memory mcp-planner zen-bridge
+systemctl --user is-active mcp-brain mcp-context mcp-lint mcp-memory mcp-planner mcp-telegram zen-bridge acp-opencode acp-agy acp-grok acp-cursor acp-gemini
 ```

 > **The Manager restarts OpenCode.** The Hands prepares the install and says so; it never restarts the editor or the app itself. The V1→V2 upgrade itself is a one-time migration; after V2, an upgrade is this chain.
@@ -297,7 +309,7 @@ cp -r /tmp/cognitive-lead-hq/skill-templates/* ~/.config/opencode/skills/
 rm -f ~/.config/opencode/skills/DECISIONS.md ~/.config/opencode/skills/README.md
 ```

-After this, the skills will be available via `/help` from any directory. `skill-templates/` contains **24 skills** (`kanban-lifecycle`, `telegram-suite`, `testing-verification`, and 21 more). `DECISIONS.md` and `README.md` stay in the repo only — they are not skills and must never be copied globally, so stray docs are never discovered as skills.
+After this, the skills will be available via `/help` from any directory. `skill-templates/` contains **26 skills** (`kanban-lifecycle`, `telegram-suite`, `testing-verification`, and 23 more). `DECISIONS.md` and `README.md` stay in the repo only — they are not skills and must never be copied globally, so stray docs are never discovered as skills.

 > **One global skill root — sync it completely.** OpenCode V2 merges skills from several sources, so cleaning one root leaves the others stale and the app keeps listing removed skills. On a clean V2 machine there is exactly ONE writable global root, `~/.config/opencode/skills`. The former `~/.agents/skills` root (a Freebuff-era artifact) was removed on 2026-11-13 — do not recreate it. After any skill change, sync the global root and the project root, and verify the counts match:

@@ -411,6 +423,7 @@ Write the following JSON (replace `$HOME` with the actual home directory path on
     "lint_markdown": "allow",
     "lint_task_file": "allow",
     "lint_all_tasks": "allow",
+    "brain_turn": "allow",
     "store_memory": "allow",
     "delete_memory": "ask",
     "read_memory": "allow",
@@ -421,10 +434,35 @@ Write the following JSON (replace `$HOME` with the actual home directory path on
     "bundle_tasks": "allow",
     "blowsh_*": "allow",
     "telegram_*": "allow",
-    "brain_turn": "allow",
     "external_directory": {
       "*": "ask",
-      "/tmp/**": "allow"
+      "/tmp/**": "allow",
+      "*/.config/opencode/**": "allow",
+      "*/.config/zed/**": "allow",
+      "*/.config/systemd/user/**": "allow",
+      "*/.cursor/**": "allow",
+      "*/.grok/**": "allow",
+      "*/.gemini/**": "allow"
+    },
+    "shell": {
+      "*": "allow",
+      "git add": "deny",
+      "git add *": "deny",
+      "git add*": "deny",
+      "git checkout": "deny",
+      "git checkout *": "deny",
+      "git checkout*": "deny",
+      "git commit": "deny",
+      "git commit *": "deny",
+      "git commit*": "deny",
+      "git push": "deny",
+      "git push *": "deny",
+      "git push*": "deny",
+      "*git *add*": "deny",
+      "*git *checkout*": "deny",
+      "*git *commit*": "deny",
+      "*git *push*": "deny",
+      "rm -rf *": "ask"
     }
   },
   "plugins": [
@@ -456,7 +494,7 @@ The `cli.json` `plugins` entry enables the todolist TUI sidebar strip.

 **Important:** Replace `$HOME` with the actual absolute path resolved in Step 3 (e.g., `/home/alice` or `/Users/alice`). This is critical — MCP servers will NOT work with relative paths or `~` in the global config because OpenCode may be invoked from any working directory.

-**Launch form + credentials:** no session spawns servers anymore — the 7 MCP singletons plus the `zen-bridge` gateway sidecar run as supervised services on `127.0.0.1:8101-8108` and `:8081` (started in Step 7.5, full map in `docs/services.md`), and the config above only points at them via `type: "remote"`. The old per-session stdio storm (and its `mcp connect failed: Request timed out` failures, ~200/day before the 2026-09-29 singleton fix) is gone by construction. The Brain timeout ladder is `ZEN_BRIDGE_UPSTREAM_TIMEOUT=900s` ≤ `BRAIN_HTTP_READ_TIMEOUT=960s` ≤ the MCP client execution timeout (`1500000ms`). The bridge does not retry, so there is no outer deadline to keep above them. Keep `BRAIN_REASONING_EFFORT=medium` for normal Qwen Flash turns; use `xhigh` only when deeper reasoning is required. Credentials (`BRAIN_*`, `TELEGRAM_*`) are **not** in the OpenCode config: each server self-loads `.env` at import, in order `<server-dir>/.env` → `<server-dir>/../.env` → `<cwd>/.env`, never overriding real process env. For the global install that effective file is **`~/.config/opencode/.env`** (seeded in Step 5, `chmod 600`); for servers run straight from the repo it is the repo-root `.env`. The systemd/launchd/Windows units therefore need **no** `EnvironmentFile=` for these keys. Telegram prerequisites (clone + `uv sync` + `.env` + allowed-root dirs) are still installed per §7.6 — only the launch moved into the `mcp-telegram` service.
+**Launch form + credentials:** no session spawns servers anymore — the 7 MCP singletons plus the `zen-bridge` gateway sidecar run as supervised services on `127.0.0.1:8101-8108` and `:8081` (started in Step 7.5, full map in `docs/services.md`), and the config above only points at them via `type: "remote"`. The old per-session stdio storm (and its `mcp connect failed: Request timed out` failures, ~200/day before the 2026-09-29 singleton fix) is gone by construction. The Brain timeout ladder is `ZEN_BRIDGE_UPSTREAM_TIMEOUT=900s` ≤ `BRAIN_HTTP_READ_TIMEOUT=960s` ≤ the MCP client execution timeout (`1500000ms`). The bridge does not retry, so there is no outer deadline to keep above them. Keep `BRAIN_REASONING_EFFORT=medium` for normal Brain turns; use `xhigh` only when deeper reasoning is required. Credentials (`BRAIN_*`, `TELEGRAM_*`) are **not** in the OpenCode config: each server self-loads `.env` at import, in order `<server-dir>/.env` → `<server-dir>/../.env` → `<cwd>/.env`, never overriding real process env. For the global install that effective file is **`~/.config/opencode/.env`** (seeded in Step 5, `chmod 600`); for servers run straight from the repo it is the repo-root `.env`. The systemd/launchd/Windows units therefore need **no** `EnvironmentFile=` for these keys. Telegram prerequisites (clone + `uv sync` + `.env` + allowed-root dirs) are still installed per §7.6 — only the launch moved into the `mcp-telegram` service.

 **QA/review run through the bridge:** the Hands calls `brain_turn` with the instruction + task file (see the Bridge section in `agents/cognitive-executor.md`); history continues under the active session thread (ambient `OPENCODE_SESSION_ID` auto-detection). No per-persona commands or learning stores.

@@ -471,17 +509,20 @@ The `cli.json` `plugins` entry enables the todolist TUI sidebar strip.
 The config in Step 7 points at services — they must be running before OpenCode connects. Full reference: `docs/services.md`.

 ```bash
-# Python singletons (Linux): install + start the 7 systemd user units
+# Python singletons (Linux): install + start the 7 systemd user units (services/web-shell.service is optional)
 # (run from your clone of this repo — services/ ships in the clone, no /tmp copy needed)
 mkdir -p ~/.config/systemd/user
 cp services/mcp-*.service services/zen-bridge.service ~/.config/systemd/user/

-# planner: build its venv from the committed lock BEFORE starting the unit
-# (ExecStart needs .venv/bin/python), and point the dashboard at the project
-# it should report on — the unit's WorkingDirectory is the install dir, which
-# holds no tasks/. A drop-in keeps the committed unit machine-independent.
+# Sync frozen venvs from committed uv.lock BEFORE starting the units
+for srv in mcp-lint-server mcp-context-server mcp-memory-server mcp-brain-bridge mcp-planner-server; do
+  (cd ~/.config/opencode/"$srv" && uv sync --frozen)
+done
+
+# planner: point the dashboard at the project it should report on — the unit's
+# WorkingDirectory is the install dir, which holds no tasks/. A drop-in keeps
+# the committed unit machine-independent.
 PLANNER_REPO="$PWD"
-(cd ~/.config/opencode/mcp-planner-server && uv sync)
 mkdir -p ~/.config/systemd/user/mcp-planner.service.d
 printf '[Service]\nEnvironment=PLANNER_PROJECT_ROOT=%s\n' "$PLANNER_REPO" \
   > ~/.config/systemd/user/mcp-planner.service.d/override.conf
@@ -726,27 +767,27 @@ Native OpenCode compaction stays enabled as the automatic safety net (the `compa

 ## 7.8. Zed Editor + Persistent ACP Daemons (First-Class Hands Workspace)

-Zed (Desktop and Mobile over SSH Remote) is the primary Hands workspace. Three `systemd --user` ACP daemons (`acp-opencode`, `acp-agy`, `acp-grok`) keep each CLI child alive behind `0600` Unix sockets under `$XDG_RUNTIME_DIR/cognitive-lead-acp/` so SSH drops never kill in-flight work. Install the scripts and units, then generate remote `~/.config/zed/settings.json` from `zed/settings.json.template` with `$HOME` substituted for `/ABSOLUTE_HOME`:
+Zed (Desktop and Mobile over SSH Remote) is the primary Hands workspace. Five `systemd --user` ACP daemons (`acp-opencode`, `acp-agy`, `acp-grok`, `acp-cursor`, `acp-gemini`) keep each CLI child alive behind `0600` Unix sockets under `$XDG_RUNTIME_DIR/cognitive-lead-acp/` so SSH drops never kill in-flight work. Install the scripts and units, then generate remote `~/.config/zed/settings.json` from `zed/settings.json.template` with `$HOME` substituted for `/ABSOLUTE_HOME` (note: former §7.9–§7.10 were consolidated into this runbook):

 ```bash
 mkdir -p ~/.config/opencode/scripts ~/.config/systemd/user ~/.config/zed
 cp scripts/acp_daemon.py scripts/acp-hands.sh ~/.config/opencode/scripts/
 chmod +x ~/.config/opencode/scripts/acp_daemon.py ~/.config/opencode/scripts/acp-hands.sh
-cp services/acp-opencode.service services/acp-agy.service services/acp-grok.service ~/.config/systemd/user/
+cp services/acp-opencode.service services/acp-agy.service services/acp-grok.service services/acp-cursor.service services/acp-gemini.service ~/.config/systemd/user/
 systemctl --user daemon-reload
-systemctl --user enable --now acp-opencode.service acp-agy.service acp-grok.service
+systemctl --user enable --now acp-opencode.service acp-agy.service acp-grok.service acp-cursor.service acp-gemini.service
 # ~/.config/zed/settings.json: merge zed/settings.json.template agent_servers with $HOME substituted for /ABSOLUTE_HOME
 ~/.config/opencode/scripts/acp-hands.sh status
 ```

-Zed Panel agents: `OpenCode (Hands)`, `Antigravity (Hands)`, `Grok Build (Hands)`. Verify all three daemons report `RUNNING`. Full runbook (disconnect guarantees, matrix, daily workflow, rollback): `docs/zed-acp.md`.
+Zed Panel agents: `OpenCode (Hands)`, `Antigravity (Hands)`, `Grok Build (Hands)`, `Cursor (Hands)`, `Gemini CLI (Hands)`. Verify all five daemons report `RUNNING`. Full runbook (disconnect guarantees, matrix, daily workflow, rollback): `docs/zed-acp.md`.

 ## 7.11. Antigravity Global Install (Optional — Second Hands)

 If Google Antigravity (`agy` CLI, App, or IDE) is installed on this machine, install the bundled `cognitive-lead` plugin globally so Antigravity can act as a Hands in any project using the same 7 singleton MCP daemons. No OpenCode file is modified.

 ```bash
-# 1. Verify the generated plugin (2 agents + 25 skills + 7 MCP servers + ZAC hook + rule)
+# 1. Verify the generated plugin (2 agents + 26 skills + 7 MCP servers + ZAC hook + rule)
 python3 /tmp/cognitive-lead-hq/scripts/build_antigravity_plugin.py --check
 agy plugin validate --strict /tmp/cognitive-lead-hq/harnesses/cognitive-lead-agy

@@ -832,17 +873,20 @@ Merge non-critical permissions into `~/.cursor/cli-config.json` (preserving `aut
       "Mcp(telegram:*)",
       "Mcp(planner:*)",
       "Read(**)",
+      "Write(**)",
       "Write(/tmp/**)",
-      "Shell(ls)",
-      "Shell(git status)",
-      "Shell(git diff)",
-      "Shell(git mv)"
+      "Shell(*)"
     ],
     "deny": [
       "Shell(git add)",
+      "Shell(git add *)",
       "Shell(git checkout)",
+      "Shell(git checkout *)",
       "Shell(git commit)",
-      "Shell(git push)"
+      "Shell(git commit *)",
+      "Shell(git push)",
+      "Shell(git push *)",
+      "Shell(rm -rf *)"
     ]
   }
 }
@@ -880,8 +924,8 @@ mkdir -p ~/.gemini/extensions
 rm -rf ~/.gemini/skills ~/.gemini/agents ~/.gemini/policies/zac.toml ~/.gemini/extensions/cognitive-lead
 cp /tmp/cognitive-lead-hq/harnesses/cognitive-lead-gemini/settings.json.template ~/.gemini/settings.json
 cp /tmp/cognitive-lead-hq/harnesses/cognitive-lead-gemini/GEMINI.md ~/.gemini/GEMINI.md
-# Link directly from a permanent clone (the extension is the sole carrier):
-gemini extensions link /path/to/cognitive-lead-hq/harnesses/cognitive-lead-gemini
+# Replace <PERMANENT_CLONE> with your permanent repo path (never /tmp/cognitive-lead-hq, which Step 8 deletes):
+# gemini extensions link <PERMANENT_CLONE>/harnesses/cognitive-lead-gemini
 ```

 OpenCode's `smart-compact` and `opencode-todolist` map to Gemini CLI's built-in `/compress` and `write_todos` (`Ctrl+T`); Goal tracking stays in the active `tasks/` Kanban file. Full guide: `docs/gemini-cli.md`.
@@ -917,7 +961,7 @@ rm -rf /tmp/cognitive-lead-hq

 ## 9. Customize the Manager Profile

-Copies of `system-prompt.md` and `system-prompt.manual.md` have been saved to `~/.config/opencode/` for your convenience. Manual Mode (`.opencode/cognitive-mode.json` `manual`, the default) uses the manual artifact; `COGNITIVE_MODE=automatic` or `"mode": "automatic"` re-enables the Brain Bridge. V9.1.0 has removed the embedded `<manager_profile>` — the system prompt now provides the operational framework (personas, workflows, constraints) while project-specific Manager configuration lives in your project's `AGENTS.md` file. V9.1.0 adds three hardening enhancements: Clarification Halt (halt and ask when input is ambiguous), Goal-Oriented Tasks (load skills + treat multi-step as Goals), and Parallel Agent Execution (spawn parallel subagents for independent workstreams).
+Copies of `system-prompt.md` and `system-prompt.manual.md` have been saved to `~/.config/opencode/` for your convenience. Manual Mode (`.opencode/cognitive-mode.json` `manual`, the default) uses the manual artifact; `COGNITIVE_MODE=automatic` or `"mode": "automatic"` re-enables the Brain Bridge. The current `AGENTS.md` / `<system_version>` `9.102.0` design keeps the operational framework (personas, workflows, constraints, Clarification Halt, Goal-Oriented Tasks, Parallel Agent Execution) in the system prompt while project-specific Manager configuration lives in your project's `AGENTS.md` file.

 **Instruction for AI:** If you are setting this up for a new user, advise them to add a `## Manager Notes` section to their project's `AGENTS.md` with their identity, background, technical skills, and leadership goals. The system prompt handles HOW the AI works; the project's AGENTS.md handles WHO it works for.

@@ -943,22 +987,22 @@ After completing all steps, verify:
 - [ ] `~/.config/opencode/mcp-brain-bridge/server.py` exists and is executable (plus its sibling modules `capability.py`, `preflight.py`, `loop_guard.py`, `session_ledger.py`)
 - [ ] `~/.config/opencode/mcp-common/src/mcp_common/env.py` exists
 - [ ] `~/.config/opencode/zen-bridge/proxy.py` exists and is executable, `~/.config/opencode/zen-bridge/.venv/bin/python` exists (built with `uv venv`), and `systemctl --user is-active zen-bridge` returns `active` on `127.0.0.1:8081` (`curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8081/health` → 200); the unit reads `~/.config/opencode/.env` and needs no API key of its own
-- [ ] Skills are installed under `~/.config/opencode/skills/` — exactly **24 skill directories**, including `kanban-lifecycle`, and NO stray `DECISIONS.md` / `README.md` at the skills root (they are not skills) and no retired names (`task-generator`, `audit-agents`, `bundle-tasks`, …). The legacy `~/.agents/skills` root must NOT exist (removed 2026-11-13 with Freebuff) — if it reappears, delete it.
+- [ ] Skills are installed under `~/.config/opencode/skills/` — exactly **26 skill directories**, including `kanban-lifecycle`, and NO stray `DECISIONS.md` / `README.md` at the skills root (they are not skills) and no retired names (`task-generator`, `audit-agents`, `bundle-tasks`, …). The legacy `~/.agents/skills` root must NOT exist (removed 2026-11-13 with Freebuff) — if it reappears, delete it.
 - [ ] `~/.config/opencode/agents/cognitive-executor.md` exists
 - [ ] `~/.config/opencode/agents/cognitive-discovery.md` exists
 - [ ] `~/.config/opencode/agents/` holds ONLY those two agent files (no `DECISIONS.md` / `README.md`)
 - [ ] `~/.config/opencode/opencode.json` exists with **absolute paths** (not `~` or relative paths) and 7 `mcp` entries (`custom_context`, `project_memory`, `lint`, `brain`, `blowsh`, `telegram`, `planner`) + `blowsh_*`/`telegram_*`/`brain_turn` permissions, no former browser entry
 - [ ] `~/.config/opencode/mcp-planner-server/` holds `server.py`, `uv.lock`, and `static/index.html`; `systemctl --user is-active mcp-planner` reports `active`; `curl http://127.0.0.1:8108/api/status` returns a non-zero task count for this repo
-- [ ] `~/.config/opencode/scripts/{acp_daemon.py,acp-hands.sh}` exist and are executable, and `~/.config/zed/settings.json` carries the three `agent_servers` entries (`OpenCode (Hands)`, `Antigravity (Hands)`, `Grok Build (Hands)`)
-- [ ] `systemctl --user is-active acp-opencode acp-agy acp-grok` reports `active` for all three and `~/.config/opencode/scripts/acp-hands.sh status` shows all three `RUNNING`
+- [ ] `~/.config/opencode/scripts/{acp_daemon.py,acp-hands.sh}` exist and are executable, and `~/.config/zed/settings.json` carries all five `agent_servers` entries (`OpenCode (Hands)`, `Antigravity (Hands)`, `Grok Build (Hands)`, `Cursor (Hands)`, `Gemini CLI (Hands)`)
+- [ ] `systemctl --user is-active acp-opencode acp-agy acp-grok acp-cursor acp-gemini` reports `active` for all five and `~/.config/opencode/scripts/acp-hands.sh status` shows all five `RUNNING`
 - [ ] `~/.config/opencode/opencode.json` `plugins` carries `smart-compact` plus `opencode-goal-plugin` plus `opencode-todolist`, and `~/.config/opencode/cli.json` `plugins` carries `opencode-todolist` for the sidebar strip
 - [ ] `opencode plugin list` shows smart-compact, goal, and todolist entries (after restart)
 - [ ] `~/.config/opencode/opencode.json` all 7 `mcp` entries are `type: "remote"` loopback URLs (8101 lint, 8102 context execution 120000, 8103 memory, 8105 brain execution 1500000, 8106 telegram timeout 300000, 8107 blowsh timeout 960000, 8108 planner timeout 15000/30000) served by the supervised singletons — no stdio/`uv run` entries remain
 - [ ] `~/.config/opencode/opencode-shell-strategy.md` exists (instructions file referenced by the `instructions` key)
-- [ ] (optional) Antigravity: if `agy` is installed, `agy plugin list` shows `cognitive-lead (enabled)` with 25 skills, 2 agents, 1 rule, 7 MCP servers, 1 hook, and `~/.gemini/antigravity-cli/settings.json` has the default `permissions` block (`allow` for non-destructive `cognitive-lead_*` MCP tools, `ask` for `delete_memory`/`rm -rf`, `deny` for `git add/checkout/commit/push`)
-- [ ] (optional) Cursor / Grok Build: if `agent` is installed, `agent mcp list` reports all 7 servers `ready`, `~/.cursor/skills/` holds 26 dirs (25 HQ + `cognitive-executor`), `~/.cursor/hooks.json` + `~/.cursor/hooks/zac_guard_cursor.py` block `git add/checkout/commit/push`, `~/.cursor/cli-config.json` has colon-syntax `Mcp(server:tool)` allow rules + `Shell` Git denies, and `~/.agents/skills` still does NOT exist
-- [ ] (optional) Grok Build TUI: `~/.grok/{config.toml,hooks/zac_guard.json,hooks/zac_guard_grok.py,rules/grok-hands.md,agents/cognitive-discovery.md,skills/}` populated (26 skill dirs)
-- [ ] (optional) Gemini CLI: `~/.gemini/{settings.json,GEMINI.md}` + `~/.gemini/extensions/cognitive-lead-gemini` populated (26 skill dirs), with `~/.gemini/{skills,agents,policies/zac.toml}` and `~/.gemini/extensions/cognitive-lead` absent, and Antigravity's `~/.gemini/{config,antigravity-cli}` untouched
+- [ ] (optional) Antigravity: if `agy` is installed, `agy plugin list` shows `cognitive-lead (enabled)` with 26 skills, 2 agents, 1 rule, 7 MCP servers, 1 hook, and `~/.gemini/antigravity-cli/settings.json` has the default `permissions` block (`allow` for `read_file(*)`, `write_file(*)`, `command(*)`, and non-destructive `cognitive-lead_*` MCP tools, `ask` for `delete_memory`/`rm -rf`, `deny` for `git add/checkout/commit/push`)
+- [ ] (optional) Cursor / Grok Build: if `agent` is installed, `agent mcp list` reports all 7 servers `ready`, `~/.cursor/skills/` holds 27 dirs (26 HQ + `cognitive-executor`), `~/.cursor/hooks.json` + `~/.cursor/hooks/zac_guard_cursor.py` block `git add/checkout/commit/push`, `~/.cursor/cli-config.json` has colon-syntax `Mcp(server:tool)` allow rules + `Shell` Git denies, and `~/.agents/skills` still does NOT exist
+- [ ] (optional) Grok Build TUI: `~/.grok/{config.toml,hooks/zac_guard.json,hooks/zac_guard_grok.py,rules/grok-hands.md,agents/cognitive-{discovery,executor}.md,skills/}` populated (27 skill dirs)
+- [ ] (optional) Gemini CLI: `~/.gemini/{settings.json,GEMINI.md}` + `~/.gemini/extensions/cognitive-lead-gemini` populated (27 skill dirs), with `~/.gemini/{skills,agents,policies/zac.toml}` and `~/.gemini/extensions/cognitive-lead` absent, and Antigravity's `~/.gemini/{config,antigravity-cli}` untouched
 - [ ] (optional) Bash launchers: `~/.bash_aliases` sources `scripts/shell-aliases.sh`. Interactive `agy` and `agy acp` inject `--agent cognitive-executor`. Interactive `grok` and `grok agent` inject `--agent cognitive-executor`. `oc-hands` is `opencode` (`default_agent` is `cognitive-executor`). Other subcommands pass through.
 - [ ] `/tmp/cognitive-lead-hq` no longer exists
 - [ ] `docker pull ghcr.io/mokhtarabadi/blowsh-mcp:latest` succeeds (or `docker` not installed → blowsh stays disabled, document it); `blowsh-singleton` runs and returns a Cloudflare trace through `fetch_web` (direct exit unless you configured a proxy; see `docs/blowsh-proxy-options.md`)
diff --git a/README.md b/README.md
index ea27067..277d21e 100644
--- a/README.md
+++ b/README.md
@@ -1,6 +1,6 @@
 # Cognitive Lead AI HQ 🧠⚡

-Autonomous Multi-Agent Orchestration Platform • Industrial 9-Step Production Line • FastMCP Tooling for OpenCode & Claude
+Autonomous Multi-Agent Orchestration Platform • Single Source of Truth for Multi-Harness Hands (`harnesses/`) • FastMCP Tooling

 [![Version](https://img.shields.io/github/v/release/mokhtarabadi/cognitive-lead-hq?style=flat-square)](https://github.com/mokhtarabadi/cognitive-lead-hq/releases)
 [![License](https://img.shields.io/github/license/mokhtarabadi/cognitive-lead-hq?style=flat-square)](LICENSE)
@@ -9,9 +9,11 @@ Autonomous Multi-Agent Orchestration Platform • Industrial 9-Step Production L
 [![ZAC](https://img.shields.io/badge/Zero--Autonomous--Commit-enforced-red?style=flat-square)](AGENTS.md)
 [![PRs](https://img.shields.io/badge/PRs-welcome-brightgreen?style=flat-square)](https://github.com/mokhtarabadi/cognitive-lead-hq/pulls)

-The centralized **Headquarters** for the Cognitive Lead AI multi-agent system — a collection of hallucination-resistant system prompts, MCP servers, and strict Agent Skills (SKILL.md) built for [OpenCode](https://opencode.ai).
+The centralized **Single Source of Truth** for the unified multi-harness Cognitive Lead AI system — generating `system-prompt.md` (`automatic`), `system-prompt.manual.md` (`manual`), 8 stage prompts, and 8 CLI harness bundles under `harnesses/` (OpenCode, Antigravity, Cursor, Grok Build, Gemini CLI, Zed ACP, plus scaffolded Claude, Codex, and Muse) from `prompts/`, `agents/`, and `skill-templates/`, alongside FastMCP servers.

-> **Quick Install:** Copy this line and give it to OpenCode:
+> **Initial Setup vs Ongoing Upgrades:** Use [`LLM.txt`](LLM.txt) for **initial machine installation**; use `project-memory` (`workflows/global-install-upgrade` and `workflows/upstream-upgrade-dep-sync`) for **ongoing upgrades**.
+
+> **Quick Install:** Copy this line and give it to your Hands CLI:
 >
 > ```
 > Use webfetch on https://raw.githubusercontent.com/mokhtarabadi/cognitive-lead-hq/main/LLM.txt and follow its instructions to auto-configure everything for me.
@@ -21,21 +23,19 @@ The centralized **Headquarters** for the Cognitive Lead AI multi-agent system

 ## 🚀 Quick Start

-Give the prompt above to OpenCode and it will auto-configure itself globally using [`LLM.txt`](LLM.txt) — the canonical auto-setup source. No manual steps required.
-
-For full platform-specific instructions (Windows, macOS, Linux), see [`LLM.txt`](LLM.txt).
+Give the prompt above to your Hands CLI and it will auto-configure the machine using [`LLM.txt`](LLM.txt) — the canonical initial-setup source. Ongoing upgrades follow `project-memory` (`workflows/global-install-upgrade`).

-See [`docs/setup.md`](docs/setup.md) for full setup instructions and all platform tools.
+For full platform-specific instructions (Windows, macOS, Linux), see [`LLM.txt`](LLM.txt) and [`docs/setup.md`](docs/setup.md).

 ---

 ## 🧠 How to Operate: The Brain & 🛠️ The Hands

-This system relies on a strict separation of concerns:
+This system relies on a strict separation of concerns across two modes (`.opencode/cognitive-mode.json` or `COGNITIVE_MODE`):

-- **The Brain (The Orchestrator):** Lives behind the `brain_turn` MCP tool. It has _no_ direct access to your files or terminal. It thinks, plans, and returns XML task blocks or verdict reports.
-- **The Hands (OpenCode):** Runs locally on your machine. It calls the Brain itself, executes file changes, runs bash commands, triggers Agent Skills, and records results in the task file. You never ferry text between them.
-- **The QA Loop:** After implementation, the Hands sends the task file to the Brain for QA and review through the same tool. If QA fails, a fix round runs. If QA passes, the task moves to `tasks/qa/` and waits for your approval word before it is committed and closed.
+- **The Brain (The Orchestrator):** In **Manual Mode** (`manual` courier default), runs in external chat using `system-prompt.manual.md` with fenced XML blocks and single-file discovery reports. In **Automatic Mode** (`automatic` opt-in), lives behind the `brain_turn` MCP tool using `system-prompt.md` and stage artifacts.
+- **The Hands (Multi-Harness CLI):** Runs locally from `harnesses/` (OpenCode, Antigravity, Cursor, Grok Build, Gemini CLI). Executes file changes, runs verification, triggers Agent Skills, and records results in the task file.
+- **The QA Loop:** In `manual` mode, the Hands moves the task to `tasks/qa/` via `custom_context_qa_transition` and outputs the fenced QA/review prompt for the external Brain. In `automatic` mode, the Hands chains QA and review directly via `brain_turn` and pauses only for Manager approvals and closure.

 ### Scenario A: Phase 0 for a Brand New Project

@@ -79,30 +79,26 @@ To leave feedback directly on the generated Markdown plans:

 The AI will process your inline feedback, generate a revised plan, and wait for your final "Approved" signal before writing code.

-## ⚡ Manual Mode Workflow (Pure-MCP Human-in-the-Loop) — ACTIVE / DEFAULT
+## ⚡ Dual-Mode Workflow (Manual Courier Default vs Automatic `brain_turn` Opt-In)

-> **Brain Bridge active:** QA/review run through one MCP (`brain_turn`) — no manual ferrying, no per-persona commands. This manual cycle remains available; autopilot mode runs it end-to-end.
+> **Code-backed switch:** `.opencode/cognitive-mode.json` (`COGNITIVE_MODE` env override) selects `manual` (default external Brain courier) or `automatic` (opt-in `brain_turn` MCP bridge). In `manual` mode, `brain_turn` returns `MODE_LOCKED_MANUAL`.

-This is the canonical pure-MCP cycle:
+The 6-step pure-MCP production line:

 1. **Manager inputs raw thought / Telegram message** — raw bilingual draft or structured task file in `tasks/backlog/`.
-2. **Orchestrator issues architectural blueprint & awaits approval** — Brain reviews context, proposes plan, and halts for explicit Manager `Approved`.
-3. **Hands receives the implementation XML and runs locally with ZAC enforcement** — no pasting between chats; the Hands calls the Brain itself.
-4. **Hands executes code, runs tests, and invokes `custom_context_qa_transition`** — stages `modified_files`, injects factual diff, and moves task `tasks/in-progress/` → `tasks/qa/` via pure MCP.
-5. **Hands sends the QA task file to the Brain for QA Engineer adversarial testing and Code Reviewer architectural review via `brain_turn`** — no pasting; history continues under the active session thread.
-6. **Manager approves closure and Hands commits atomically via `custom_context_commit_and_clean_task`** — commits staged diff, replaces raw diff with hash reference, and moves task to `tasks/completed/` — the only commit path.
+2. **Orchestrator issues architectural blueprint & awaits approval** — Brain reviews grounded context (`context-reports/` in `manual` mode; `context_paths` in `automatic` mode), proposes plan, and halts for explicit Manager `Approved`.
+3. **Hands receives the implementation XML and runs locally with ZAC enforcement** — executes step-by-step using native edit tools and verification gates.
+4. **Hands executes code, runs tests, and invokes `custom_context_qa_transition`** — stages `modified_files`, injects factual diff, and moves task `tasks/in-progress/` → `tasks/qa/` atomically via pure MCP.
+5. **QA & Code Review** — in `manual` mode, Hands outputs the fenced prompt for the external Brain; in `automatic` mode, Hands chains QA Engineer and Code Reviewer directly via `brain_turn`.
+6. **Manager approves closure (`"Approved for closure"` / `"Close task"`) and Hands commits atomically via `custom_context_commit_and_clean_task`** — commits staged diff, cleans the diff block, and archives task to `tasks/completed/`.

 All transitions use pure FastMCP tools (`custom_context_qa_transition`, `bundle_tasks`, `custom_context_commit_and_clean_task`) — no `uv run scripts/...` CLI required.

-### Modes: manual (default) vs autopilot (locked)
-
-There is no switch in code — the switch is words, and enforcement is
-prompt-level only (no code lock; the lock is recorded in the task file):
+### Modes: `manual` (default) vs `automatic` (opt-in) vs `autopilot` (locked)

-- **Manual (default).** The Hands calls `brain_turn` itself, but questions and approvals come to you. You never ferry XML or task text between them.
-- **Autopilot (locked).** Say "on autopilot do X". The Hands announces the lock in one line and runs end-to-end (implement, Brain-QA, fix, Brain-review, stage, move to QA) with zero pauses — stopping only for hard blockers. It never auto-commits and never closes tasks; closure always needs your explicit approval word.
-- **Switch back.** Say "manual mode" or "back to manual". The lock breaks at once.
-- **How you always know.** The Hands confirms every switch in one line ("Autopilot locked for …" / "Back to manual.") and records the lock in the task file.
+- **Manual (`manual`, default):** `.opencode/cognitive-mode.json` sets `mode: "manual"`. The Brain runs in external chat (`system-prompt.manual.md`), discovery compiles one `context-reports/*.md` file, and QA/review prompts are fenced for the Manager to relay.
+- **Automatic (`automatic`, opt-in):** Set `mode: "automatic"` or `COGNITIVE_MODE=automatic` to enable `brain_turn` (`system-prompt.md` + stage artifacts). Questions and approvals still route to the Manager, never XML ferrying.
+- **Autopilot (locked in automatic mode):** Say `"on autopilot do X"` to run end-to-end (implement, Brain-QA, fix, Brain-review, stage, move to QA) with zero pauses except hard blockers, plan approval, and Relay questions; closure still requires explicit Manager approval. Say `"manual mode"` or `"back to manual"` to unlock.

 ### System Prompt V9 Architecture (Separation of Concerns)

@@ -174,8 +170,11 @@ cp .env.example .env
 ```
 /
 ├── README.md                           # This file
-├── system-prompt.md                    # Generated Orchestrator system prompt (assembled from prompts/)
+├── system-prompt.md                    # Generated Orchestrator system prompt (automatic mode)
+├── system-prompt.manual.md             # Generated Orchestrator system prompt (manual courier mode)
 ├── CHANGELOG.md                        # Version history
+├── harnesses/                          # Generated single-source bundles for 8 CLIs (agy, claude, codex, cursor, gemini, grok, muse, opencode)
+├── zed/settings.json.template          # Canonical 5-harness Zed ACP agent_servers template
 ├── tasks/
 │   ├── backlog/                        # Open / unstarted tasks
 │   ├── in-progress/                    # Currently being worked on
@@ -189,6 +188,7 @@ cp .env.example .env
 │   ├── conventions.md                  # Syntax rules and automation conventions
 │   ├── setup.md                        # Platform tool setup and installation guide
 │   ├── history/                        # Milestone compaction summaries
+├── mcp-common/                         # Shared env/config loader for Python MCP servers
 ├── mcp-context-server/
 │   └── server.py                       # FastMCP server for .gitignore-aware file reading & tree
 ├── mcp-lint-server/
@@ -209,7 +209,8 @@ cp .env.example .env
 ├── prompts/                            # System prompt source tree (fragments + shared partials)
 │   ├── README.md                       # Authoring workflow guide
 │   ├── manifest.txt                    # Ordered fragment list (assembly order)
-│   ├── fragments/                      # One file per top-level XML tag (01-19, V9.0.0)
+│   ├── stage-manifest.json             # Stage-to-persona routing manifest
+│   ├── fragments/                      # 20 numbered fragments + personas/ + stage-manifest.json
 │   └── shared/                         # Shared partials (e.g. validation-phase.md)
 ├── tests/
 │   └── test_mcp_servers.py             # Pytest suite for MCP servers
@@ -218,13 +219,20 @@ cp .env.example .env
 │       └── sop-maintenance/
 │           └── SKILL.md                # Native OpenCode skill for repo rules
 ├── scripts/
+│   ├── build_antigravity_plugin.py     # Unified 8-harness generator (agents/ + skill-templates/ -> harnesses/)
+│   ├── acp-hands.sh                    # Persistent ACP launcher for all 5 active harnesses
+│   ├── shell-aliases.sh                # Bash wrappers for agy, agent, grok, gemini, opencode
 │   └── prompt-build/
 │       ├── split_system_prompt.py     # Disassembler: system-prompt.md → fragments/
-│       └── assemble_system_prompt.py  # Assembler: fragments/ → system-prompt.md
-├── skill-templates/                    # Reusable stack blueprints (Agent Skills)
+│       └── assemble_system_prompt.py  # Assembler: fragments/ → system-prompt*.md + stage prompts
+├── skill-templates/                    # Reusable stack & workflow blueprints (26 Agent Skills)
 │
 │   **General & Workflow:**
 │
+│   ├── blowsh/                         # Live-web search, fetch, crawl, and link extraction
+│   │   └── SKILL.md
+│   ├── brain-orchestration/            # 7-seat orchestration, modes, gates, and recovery contracts
+│   │   └── SKILL.md
 │   ├── kanban-lifecycle/              # Unified Kanban — generate, lint, bundle, archive, migrate
 │   │   └── SKILL.md
 │   ├── governance/                     # AGENTS.md audits + living-folder scaffolding
@@ -260,15 +268,17 @@ cp .env.example .env
 │   │   └── SKILL.md
 │   ├── nextjs/                         # App Router + Server Actions + Tailwind
 │   │   └── SKILL.md
+│   ├── node-hexagonal-api/             # Hexagonal Architecture (Ports & Adapters) for Node.js
+│   │   └── SKILL.md
 │   ├── python-fastapi/                 # Pydantic V2 + modular routing
 │   │   └── SKILL.md
 │   ├── react-native-expo/              # Expo Managed + NativeWind
 │   │   └── SKILL.md
-│   ├── react-vite/                     # React 18+ SPA + hooks
+│   ├── react-vite/                     # React 19+ SPA + hooks
 │   │   └── SKILL.md
 │   ├── spring-boot/                    # DDD + hexagonal-style packaging
 │   │   └── SKILL.md
-│   ├── vue-nuxt/                       # Vue 3 Composition API + Nuxt 3
+│   ├── vue-nuxt/                       # Vue 3 Composition API + Nuxt 4
 │   │   └── SKILL.md
 │   └── openui/                         # OpenUI 1.3 & OpenUI Lang 1.0 Generative UI
 │       └── SKILL.md
@@ -290,6 +300,8 @@ cp .env.example .env
 | `design-md`              | Extracts a comprehensive design system (`DESIGN.md`) directly from frontend source code — React, Vue, Svelte, Angular, plain HTML/CSS, or any web framework.                                                                    |
 | `doc-coauthoring`        | Guides users through a structured 3-stage workflow (Context Gathering, Refinement & Structure, Reader Testing) for co-authoring documentation with AI.                                                                          |
 | `github`                 | GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.                                                                                                                        |
+| `project-memory`         | Persistent project memory bank (`store_memory`, `read_memory`, `search_memory`, `rebuild_memory_index`) and upgrade workflows.                                                                                                  |
+| `brain-orchestration`    | Seven-seat Brain/Hands orchestration, dual modes, approval gates, context maps, and omitted-output recovery contracts.                                                                                                          |
 | `prompt-refactor`        | Meta-cognitive skill that refactors basic human prompts into elite, highly constrained, XML-tagged instructions optimized for AI agent reasoning.                                                                               |
 | `telegram-suite`         | Unified Telegram skills — HTML message formatting, contextual export to ZIP, and issue sync to tasks/GitHub.                                                                                                                    |
 | `testing-verification`   | TDD test ordering with coverage gates plus mandatory fresh verification evidence before any completion claim.                                                                                                                   |
@@ -306,9 +318,9 @@ cp .env.example .env
 | Next.js                | App Router, Server/Client Component separation, Server Actions, and Tailwind CSS design tokens.                                            |
 | Python FastAPI         | Pydantic schemas, dependency injection, async routing, and layered service architecture.                                                   |
 | React Native Expo      | **Expo Managed Workflow ONLY — no native folders.** Expo Router, NativeWind, Zustand, strict TypeScript.                                   |
-| React Vite             | React 18+ SPA architecture, hooks, and Vite configuration with optimized build tooling.                                                    |
+| React Vite             | React 19+ SPA architecture, hooks, and Vite configuration with optimized build tooling.                                                    |
 | Spring Boot            | DDD, hexagonal-style packaging, MapStruct, constructor injection, and global exception handlers.                                           |
-| Vue Nuxt               | Vue 3 Composition API, Nuxt 3 routing, and Pinia state management.                                                                         |
+| Vue Nuxt               | Vue 3 Composition API, Nuxt 4 routing, and Pinia state management.                                                                         |
 | OpenUI (Generative UI) | `openui`: OpenUI Lang 1.0, `@openuidev/*` (React, Vue, Svelte, Angular, Channels), SwiftUI, Jetpack Compose, and `openui-server` (Python). |

 ---
@@ -391,7 +403,7 @@ _(Note: Replace `/Users/<YOUR_USER>` with your actual home directory path)._

 `codemode: true` (the default — key absent or explicit) keeps the server's tools behind `execute` instead of exposing them as native calls. The HQ ships Code Mode for every server, including `telegram` (147 tools); see `docs/services.md`.

-Full HQ install covering all core MCP servers plus skills plus both agents is documented in LLM.txt sections 4 through 7 and the global-install-upgrade memory workflow not here. The steps above cover only the standalone context server for third party projects.
+Full HQ install covering all core MCP servers, skills, agents, and harnesses lives in `LLM.txt` for initial setup and in `project-memory` (`workflows/global-install-upgrade`) for ongoing upgrades—not here. The steps above cover only the standalone context server for third-party projects.

 ### How It Works

@@ -477,11 +489,11 @@ Three plugins: **`smart-compact`** (`@mokhtarabadi/opencode-smart-compact`) —

 ### Zed Editor + Persistent ACP Daemons (First-Class Hands Workspace)

-Zed (Desktop and Mobile over SSH Remote) is the primary Hands workspace: three persistent `systemd --user` ACP daemons (`acp-opencode`, `acp-agy`, `acp-grok`) keep each CLI child alive behind `0600` Unix sockets so SSH drops never kill in-flight work. Zed launches `scripts/acp-hands.sh` from remote `~/.config/zed/settings.json` (generated from `zed/settings.json.template`); full runbook in [`docs/zed-acp.md`](docs/zed-acp.md).
+Zed (Desktop and Mobile over SSH Remote) is the primary Hands workspace: five persistent `systemd --user` ACP daemons (`acp-opencode`, `acp-agy`, `acp-grok`, `acp-cursor`, `acp-gemini`) keep each CLI child alive behind `0600` Unix sockets so SSH drops never kill in-flight work. Zed launches `scripts/acp-hands.sh` from remote `~/.config/zed/settings.json` (generated from `zed/settings.json.template`); full runbook in [`docs/zed-acp.md`](docs/zed-acp.md).

 ### Antigravity as a Hands (Global Plugin)

-Google Antigravity (`agy` CLI, App, IDE) can run as a second Hands without modifying any OpenCode file. The installable plugin at `harnesses/cognitive-lead-agy/` bundles all 7 singleton MCP servers, both custom agents (`cognitive-executor` and read-only `cognitive-discovery`, generated verbatim from `agents/*.md`), all 25 skills (auto-split to fit Antigravity's 24 KB skill limit), the `zac-guard` PreToolUse hook, and the `antigravity-hands` tool-translation rule. OpenCode's three plugins (`smart-compact`, `goal`, `todolist`) map to Antigravity's native `/compact`, `/goal`, and `update_steps`.
+Google Antigravity (`agy` CLI, App, IDE) can run as a second Hands without modifying any OpenCode file. The installable plugin at `harnesses/cognitive-lead-agy/` bundles all 7 singleton MCP servers, both custom agents (`cognitive-executor` and read-only `cognitive-discovery`, generated verbatim from `agents/*.md`), all 26 skills (auto-split to fit Antigravity's 24 KB skill limit), the `zac-guard` PreToolUse hook, and the `antigravity-hands` tool-translation rule. OpenCode's three plugins (`smart-compact`, `goal`, `todolist`) map to Antigravity's native `/compact`, `/goal`, and `update_steps`.

 ```bash
 agy plugin install harnesses/cognitive-lead-agy
@@ -492,7 +504,7 @@ See [`docs/antigravity.md`](docs/antigravity.md) and `LLM.txt` §7.11 for global

 ### Cursor / Grok Build as a Hands

-Cursor (`agent` CLI and Desktop/IDE, unified under Grok Build) runs as a third Hands with zero OpenCode or Antigravity changes. The sibling plugin at `harnesses/cognitive-lead-cursor/` bundles all 7 singleton MCP servers (`mcp.json`), the read-only `cognitive-discovery` subagent, all 25 unsplit skills + `/cognitive-executor` (Custom Mode via `Alt+Enter`), the `beforeShellExecution` ZAC hook (`zac_guard_cursor.py`), and `cursor-hands.mdc`. OpenCode's three plugins map to Cursor's built-in `/compact`, `/goal` (`CreateGoal`), and `TodoWrite`.
+Cursor (`agent` CLI and Desktop/IDE, unified under Grok Build) runs as a third Hands with zero OpenCode or Antigravity changes. The sibling plugin at `harnesses/cognitive-lead-cursor/` bundles all 7 singleton MCP servers (`mcp.json`), the read-only `cognitive-discovery` subagent, all 26 unsplit skills + `/cognitive-executor` (27 skill dirs total, Custom Mode via `Alt+Enter`), the `beforeShellExecution` ZAC hook (`zac_guard_cursor.py`), and `cursor-hands.mdc`. OpenCode's three plugins map to Cursor's built-in `/compact`, `/goal` (`CreateGoal`), and `TodoWrite`.

 ```bash
 agent --plugin-dir harnesses/cognitive-lead-cursor --approve-mcps
@@ -502,8 +514,8 @@ See [`docs/cursor.md`](docs/cursor.md) and `LLM.txt` §7.12 for global `~/.curso

 ### Grok Build Terminal UI (`grok`) & Gemini CLI (`gemini`) as Hands

-- **Grok Build TUI (`harnesses/cognitive-lead-grok/`):** `[mcp_servers.*]` in `~/.grok/config.toml`, PascalCase `PreToolUse` hook (`zac_guard_grok.py`), plain-Markdown `grok-hands.md`, and 26 unsplit skills in `~/.grok/skills/`. Native `/compact`, `/goal`, and `TodoWrite` replace the OpenCode plugins. Guide: [`docs/grok.md`](docs/grok.md) and `LLM.txt` §7.13.
-- **Gemini CLI (`harnesses/cognitive-lead-gemini/`):** standard `gemini-extension.json` (`httpUrl` MCP servers, `excludeTools`), `BeforeTool` hook (`zac_guard_gemini.py`), Policy Engine `policies/zac.toml`, and `~/.gemini/settings.json` (`context.fileName: ["AGENTS.md", "GEMINI.md"]`). Native `/compress` and `write_todos` (`Ctrl+T`) replace Smart Compact and todolist. Guide: [`docs/gemini-cli.md`](docs/gemini-cli.md) and `LLM.txt` §7.14.
+- **Grok Build TUI (`harnesses/cognitive-lead-grok/`):** `[mcp_servers.*]` in `~/.grok/config.toml`, PascalCase `PreToolUse` hook (`zac_guard_grok.py`), plain-Markdown `grok-hands.md`, and 27 unsplit skills (`26 HQ + cognitive-executor`) in `~/.grok/skills/`. Native `/compact`, `/goal`, and `TodoWrite` replace the OpenCode plugins. Guide: [`docs/grok.md`](docs/grok.md) and `LLM.txt` §7.13.
+- **Gemini CLI (`harnesses/cognitive-lead-gemini/`):** standard `gemini-extension.json` (`httpUrl` MCP servers, `excludeTools`), `BeforeTool` hook (`zac_guard_gemini.py`), Policy Engine `policies/zac.toml`, `~/.gemini/settings.json` (`context.fileName: ["AGENTS.md", "GEMINI.md"]`), and 27 unsplit skills (`26 HQ + cognitive-executor`) via the extension symlink. Native `/compress` and `write_todos` (`Ctrl+T`) replace Smart Compact and todolist. Guide: [`docs/gemini-cli.md`](docs/gemini-cli.md) and `LLM.txt` §7.14.

 ### Single-Source Harness Generation & Drift Check

diff --git a/docs/architecture.md b/docs/architecture.md
index 85bea45..af3384c 100644
--- a/docs/architecture.md
+++ b/docs/architecture.md
@@ -19,7 +19,7 @@ Two operating modes are selected by `.opencode/cognitive-mode.json` (`manual` de

 - Set `mode` to `automatic` in the config or `COGNITIVE_MODE=automatic`.
 - `system-prompt.md` plus the stage artifacts are the shipped prompt set; XML is bare.
-- OpenCode runs with `mcp-brain-bridge` active.
+- The active Hands CLI (from `harnesses/`) runs with `mcp-brain-bridge` active.
 - The Hands calls `brain_turn` directly via the MCP server.
 - The Manager supervises and approves gates, never ferrying task text.
 - 100% headless MCP cycle.
@@ -73,7 +73,9 @@ Two operating modes are selected by `.opencode/cognitive-mode.json` (`manual` de

 - `prompts/` — Brain-facing instructions (system prompt fragments)
 - `agents/` — Hands-facing agent definitions
+- `harnesses/` — Generated multi-harness bundles (never hand-edited)
 - `mcp-*/` — MCP server implementations (Python, stdlib-only where specified)
+- `services/` — `systemd --user`, launchd, and Windows singleton definitions
 - `skill-templates/` — Reusable skill definitions
 - `tasks/` — Kanban task files (single source of truth for work items)
 - `docs/` — Project documentation and conventions
diff --git a/docs/conventions.md b/docs/conventions.md
index ad5b54f..8dd5884 100644
--- a/docs/conventions.md
+++ b/docs/conventions.md
@@ -190,6 +190,7 @@ This repository serves OpenCode, Google Antigravity (`agy`), Cursor (`agent`), G
 - **Generated artifacts (edit ONE place, regenerate the others):** `agents/*.md` and `skill-templates/*/` are the sole editable sources for agent contracts and skills. Never edit generated files inside `harnesses/cognitive-lead*/{agents,skills}/` by hand. `scripts/build_antigravity_plugin.py` enforces globally unique manifest names (`cognitive-lead` for Antigravity, `cognitive-lead-{opencode,cursor,grok,gemini,claude,codex,muse}` for sibling harnesses) via `HARNESS_REGISTRY`. After editing any OpenCode agent or skill template, run `python3 scripts/build_antigravity_plugin.py`, verify `agy plugin validate --strict harnesses/cognitive-lead-agy` and `--check`, and reinstall globally (`agy plugin install`, `~/.cursor/`, `~/.grok/`, `~/.gemini/`) alongside the OpenCode global sync.
 - **Hand-written adapter files (check ALL harnesses on capability changes):** Whenever you add, rename, or remove an MCP server, tool name, permission rule, or hook behavior in `opencode.json` or `agents/*.md`, update the corresponding adapter files for Antigravity (`harnesses/cognitive-lead-agy/`, `~/.gemini/antigravity-cli/settings.json`, `docs/antigravity.md`), Cursor (`harnesses/cognitive-lead-cursor/`, `~/.cursor/`, `docs/cursor.md`), Grok Build (`harnesses/cognitive-lead-grok/`, `~/.grok/`, `docs/grok.md`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`, `~/.gemini/`, `docs/gemini-cli.md`), plus `scripts/shell-aliases.sh` if CLI flags change.
 - **Single-root & plugin boundaries:** Keep `~/.agents/skills/` absent (global skills live in `~/.config/opencode/skills/`, `~/.cursor/skills/`, `~/.grok/skills/`, and `~/.gemini/skills/`). OpenCode's three plugins (`smart-compact`, `opencode-goal-plugin`, `opencode-todolist`) map to native equivalents in Antigravity (`/compact`, `/goal`, `update_steps`), Cursor & Grok (`/compact`, `/goal` `CreateGoal`, `TodoWrite`), and Gemini CLI (`/compress`, Kanban task file, `write_todos`) — never remove OpenCode plugin wiring or inject harness-specific directives into `agents/*.md` or `opencode.json`.
+- **Lifecycle split:** `LLM.txt` owns initial machine installation; `project-memory` (`workflows/global-install-upgrade`, `workflows/upstream-upgrade-dep-sync`) governs ongoing upgrades.

 ### Agent Permission Schema V1 to V2

diff --git a/docs/cursor.md b/docs/cursor.md
index 8a67167..5a41566 100644
--- a/docs/cursor.md
+++ b/docs/cursor.md
@@ -9,7 +9,7 @@ Docs checked 2026-12-08: `cursor.com/docs/{plugins,subagents,cli/mcp,cli/using,m
 | Need                                  | Cursor mechanism                                                                                                                                                                                                                                                                                       | Status                                                                  |
 | ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------- |
 | MCP servers                           | `~/.cursor/mcp.json` and plugin `mcp.json`, Streamable HTTP via `url`                                                                                                                                                                                                                                  | `agent mcp list` reports all 7 daemons `ready`                          |
-| Skills (25 HQ + `cognitive-executor`) | `~/.cursor/skills/` (global) and plugin `skills/` (unsplit, no 24 KB limit)                                                                                                                                                                                                                            | Loaded on demand or via `/<skill-name>` (and Custom Mode `Alt+Enter`)   |
+| Skills (26 HQ + `cognitive-executor`) | `~/.cursor/skills/` (global) and plugin `skills/` (unsplit, no 24 KB limit)                                                                                                                                                                                                                            | Loaded on demand or via `/<skill-name>` (and Custom Mode `Alt+Enter`)   |
 | Read-only subagent                    | `~/.cursor/agents/cognitive-discovery.md` (`readonly: true`, `model: inherit`)                                                                                                                                                                                                                         | Tested live in `agent -p`                                               |
 | Git deny list (ZAC)                   | Agents Window and standalone `cursor-agent`: `beforeShellExecution` (`zac_guard_cursor.py`) + `~/.cursor/cli-config.json` `deny`. Unified `grok` / `agent`: `PreToolUse` `zac_guard_grok.py` + `[permission]` deny rules. `beforeShellExecution` in `~/.cursor/hooks.json` does not run on that binary | Denies `git add/commit/checkout/push`; allows `git mv` and `git status` |
 | Protocol and tool-name mapping        | Always-on rule `cursor-hands.mdc`                                                                                                                                                                                                                                                                      | Loaded from `~/.cursor/rules/`, not a project `.cursor/rules/`          |
diff --git a/docs/data_model.md b/docs/data_model.md
index 0b25a1c..d8f94a8 100644
--- a/docs/data_model.md
+++ b/docs/data_model.md
@@ -16,7 +16,7 @@ Task files are Markdown files stored in `tasks/{backlog,in-progress,qa,completed
 **File:** `tasks/<lane>/<filename>.md`
 **Source:** [orchestrator|telegram|manager]
 **Type:** [bug|improvement|feature]
-**Status:** [open|in-progress|qa|completed|closed]
+**Status:** [backlog|in-progress|qa|completed|closed|superseded]
 **Estimate:** [e.g., 4h]
 **Deadline:** [YYYY-MM-DD]
 **Depends on:** [task IDs]
@@ -36,7 +36,7 @@ Task files are Markdown files stored in `tasks/{backlog,in-progress,qa,completed
 - `## Definition of Done` — unconditional checklist
 - `## Risk & Rollback` — risk assessment and rollback plan
 - `## Execution Log & Reasoning` — technical changes and reasoning
-- `## Factual Git Diff` — auto-injected by `custom_context_stage_and_inject_diff`
+- `## Factual Git Diff` — auto-injected by `custom_context_qa_transition` (or `custom_context_stage_and_inject_diff` for parallel hunk isolation)

 ## Session Data

diff --git a/docs/gemini-cli.md b/docs/gemini-cli.md
index e5e7e7e..53049b3 100644
--- a/docs/gemini-cli.md
+++ b/docs/gemini-cli.md
@@ -1,6 +1,6 @@
 # Gemini CLI (`gemini`) as a Hands

-Gemini CLI (`gemini`) runs as a Hands alongside OpenCode, Antigravity, Cursor (`agent`), and Grok Build (`grok`). It installs into `~/.gemini/{settings.json,GEMINI.md,policies/,extensions/,skills/,agents/}` and **never** collides with Antigravity (`~/.gemini/config/` and `~/.gemini/antigravity-cli/`). No OpenCode file is modified.
+Gemini CLI (`gemini`) runs as a Hands alongside OpenCode, Antigravity, Cursor (`agent`), and Grok Build (`grok`). It installs into `~/.gemini/{settings.json,GEMINI.md,extensions/}` and **never** collides with Antigravity (`~/.gemini/config/` and `~/.gemini/antigravity-cli/`). No OpenCode file is modified.

 Docs checked 2026-12-08: `geminicli.com/docs/{extensions/reference,tools/mcp-server,cli/skills,hooks,hooks/reference,core/subagents,reference/policy-engine,cli/gemini-md,cli/cli-reference,cli/settings,cli/tutorials/task-planning}/`.

@@ -11,7 +11,7 @@ Docs checked 2026-12-08: `geminicli.com/docs/{extensions/reference,tools/mcp-ser
 | Extension bundle                      | `harnesses/cognitive-lead-gemini/` (`gemini-extension.json`, `"name": "cognitive-lead-gemini"`), linked into `~/.gemini/extensions/cognitive-lead-gemini` | Ready (`gemini extensions link`) |
 | Persistent ACP daemon                 | `services/acp-gemini.service` via `scripts/acp-hands.sh serve gemini` (`gemini --acp --approval-mode auto_edit`)                                                    | Ready (`acp-gemini.service`)     |
 | MCP servers                           | `mcpServers` in `gemini-extension.json` using Streamable HTTP `httpUrl` (`127.0.0.1:8101-8103, 8105-8108`, `trust: true`)                                                                                                                                                                           | Ready (`mcp_<server>_<tool>`)                                                      |
-| Skills (25 HQ + `cognitive-executor`) | Extension `skills/` only (single carrier)                                                                                                                                                                                                                                                           | Keep `~/.agents/skills/` absent; no `~/.gemini/skills` copy                        |
+| Skills (26 HQ + `cognitive-executor`) | Extension `skills/` only (single carrier)                                                                                                                                                                                                                                                           | Keep `~/.agents/skills/` absent; no `~/.gemini/skills` copy                        |
 | Read-only subagent & executor parity  | `agents/cognitive-discovery.md` (`kind: local`, read-only tools) and `agents/cognitive-executor.md` inside the extension                                             | Generated from `agents/*.md`     |
 | Git deny list (ZAC)                   | `BeforeTool` hook `zac_guard_gemini.py`, `excludeTools`, and the extension's `policies/zac.toml` (`priority = 999`)                                                                                                                                                                                 | Unit-tested (denies `git add/checkout/commit/push` even in `--approval-mode=yolo`) |
 | Root rules                            | `~/.gemini/settings.json` sets `"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}`, `"general": {"defaultApprovalMode": "auto_edit"}` (CLI launches still use `--approval-mode=yolo` via `scripts/shell-aliases.sh`), `"security": {"folderTrust": {"enabled": false}}`, plus `GEMINI.md` mapping | Loads `AGENTS.md` natively without untrusted-folder MCP disablement                |
diff --git a/docs/grok.md b/docs/grok.md
index 1467e6a..1b393ad 100644
--- a/docs/grok.md
+++ b/docs/grok.md
@@ -9,7 +9,7 @@ Docs checked 2026-12-09 against `docs.grok.com/build/{overview,features/skills-p
 | Need                                  | Grok Build TUI (`grok`) mechanism                                                                                                                   | Status                                                                       |
 | ------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
 | MCP servers                           | `[mcp_servers.*]` in `~/.grok/config.toml` (`url = "http://127.0.0.1:<port>/mcp"`), plus automatic `.cursor/mcp.json` scan                          | Ready to connect (`<server>__<tool>`)                                        |
-| Skills (25 HQ + `cognitive-executor`) | `~/.grok/skills/` and `.grok/skills/` (unsplit)                                                                                                     | Auto-discovered or `/<skill-name>`                                           |
+| Skills (26 HQ + `cognitive-executor`) | `~/.grok/skills/` and `.grok/skills/` (unsplit)                                                                                                     | Auto-discovered or `/<skill-name>`                                           |
 | Read-only subagent                    | `~/.grok/agents/cognitive-discovery.md` (`readonly: true`, `model: inherit`)                                                                        | Generated verbatim from `agents/cognitive-discovery.md`                      |
 | Git deny list (ZAC)                   | PascalCase `PreToolUse` hook `~/.grok/hooks/zac_guard.json` (`failClosed: true`) + `zac_guard_grok.py` + `[permission]` deny rules in `config.toml` | Unit-tested (exits `2` and returns `deny` on `git add/checkout/commit/push`) |
 | Protocol and tool-name mapping        | Shared table is `cursor-hands.mdc` (this CLI loads `*.mdc`). `~/.grok/rules/grok-hands.md` is only the TUI delta, plus root `AGENTS.md`             | Loaded every session                                                         |
diff --git a/docs/services.md b/docs/services.md
index b468862..e7bba75 100644
--- a/docs/services.md
+++ b/docs/services.md
@@ -25,7 +25,7 @@ to the nearest ancestor of its working directory that holds `tasks/`.

 ### Persistent ACP Daemons (Unix Sockets, not TCP)

-Three `systemd --user` units keep ACP agent children alive across Zed SSH drops: `acp-opencode.service`, `acp-agy.service`, and `acp-grok.service`. Each listens on a `0600` Unix socket under `$XDG_RUNTIME_DIR/cognitive-lead-acp/` and is managed via `scripts/acp-hands.sh` (`serve`, attach, `status`, `stop`); see `docs/zed-acp.md`.
+Five `systemd --user` units keep ACP agent children alive across Zed SSH drops: `acp-opencode.service`, `acp-agy.service`, `acp-grok.service`, `acp-cursor.service`, and `acp-gemini.service`. Each listens on a `0600` Unix socket under `$XDG_RUNTIME_DIR/cognitive-lead-acp/` and is managed via `scripts/acp-hands.sh` (`serve`, attach, `status`, `stop`); see `docs/zed-acp.md`.

 ### Code Mode policy (v2 `mcp.servers.<name>.codemode`)

@@ -162,8 +162,7 @@ Consequence for the global singleton install (`<server-dir>` =
 straight from the repo, that is the repo-root `.env`. Telegram is
 third-party and reads its own `.env` in its install dir.

-Therefore the unit files need **no** `EnvironmentFile=` for `BRAIN_*` /
-`DECISION_*` / `TELEGRAM_*`; just keep the keys in the right `.env`:
+Therefore the unit files need **no** `EnvironmentFile=` for `BRAIN_*` / `TELEGRAM_*`; just keep the keys in the right `.env`:

 ```bash
 # global install: seed once, keep chmod 600
@@ -267,7 +266,7 @@ Repeat for the remaining ports (8102-8106 and 8108) with the matching
 server directory. Credentials
 are self-loaded by each server from `~/.config/opencode/.env`
 (`<server-dir>/../.env`) — no `EnvironmentVariables` entry is needed for
-`BRAIN_*`/`DECISION_*` (see the Credentials section above).
+`BRAIN_*` / `TELEGRAM_*` (see the Credentials section above).

 ## Windows

@@ -284,7 +283,7 @@ GUI/NSSM alternative (also untested on Windows):
   then set `MCP_TRANSPORT` under the Environment tab. NSSM gives
   `Restart=always` equivalent behavior.

-Credentials (`BRAIN_*`/`DECISION_*`/`TELEGRAM_*`) are self-loaded by each
+Credentials (`BRAIN_*` / `TELEGRAM_*`) are self-loaded by each
 server from `%USERPROFILE%\.config\opencode\.env`
 (`<server-dir>/../.env`); you do not need to set them in the task/service
 environment (see the Credentials section above).
diff --git a/docs/setup.md b/docs/setup.md
index 3c3acdf..f4d9427 100644
--- a/docs/setup.md
+++ b/docs/setup.md
@@ -72,8 +72,8 @@ Each unit launches its server via the persistent venv interpreter (`<dir>/.venv/
 `<server-dir>/.env` → `<server-dir>/../.env` → `<cwd>/.env` at import
 (first match wins; real process env wins over files; blank = unset). For a
 global install that effective file is **`~/.config/opencode/.env`**; for
-repo runs it is the repo-root `.env`. So keep `BRAIN_*`/`DECISION_*`/
-`TELEGRAM_*` in that file (`chmod 600`) and no unit needs an
+repo runs it is the repo-root `.env`. So keep `BRAIN_*` / `TELEGRAM_*`
+in that file (`chmod 600`) and no unit needs an
 `EnvironmentFile=`. Full detail: `docs/services.md` §Credentials.

 ```bash
diff --git a/docs/zed-acp.md b/docs/zed-acp.md
index b9d6d4d..a643536 100644
--- a/docs/zed-acp.md
+++ b/docs/zed-acp.md
@@ -1,6 +1,6 @@
 # Zed Editor + Persistent ACP Daemons (First-Class Hands Workspace)

-Zed (Desktop and Mobile over SSH Remote) is the primary Hands workspace for this platform, paired with the External Brain in Google AI Studio (`MODE: manual` in `.opencode/cognitive-mode.json`). All five active coding CLIs — OpenCode (`opencode`), Google Antigravity (`agy`), Grok Build (`grok`), Cursor (`cursor-agent`), and Gemini CLI (`gemini`) — run as switchable Agent Client Protocol (ACP v1) servers in Zed's Agent Panel while sharing the same `cognitive-executor` contract, the 7 loopback MCP singletons (`127.0.0.1:8101–8103, 8105–8108`), and Zero-Autonomous-Commit (ZAC) enforcement. Three additional harnesses (`Claude Code`, `OpenAI Codex`, and `Muse Code`) are scaffolded in `scripts/acp-hands.sh` and `.agents/plugins/`.
+Zed (Desktop and Mobile over SSH Remote) is the primary Hands workspace for this platform, paired with the External Brain in Google AI Studio (`MODE: manual` in `.opencode/cognitive-mode.json`). All five active coding CLIs — OpenCode (`opencode`), Google Antigravity (`agy`), Grok Build (`grok`), Cursor (`cursor-agent`), and Gemini CLI (`gemini`) — run as switchable Agent Client Protocol (ACP v1) servers in Zed's Agent Panel while sharing the same `cognitive-executor` contract, the 7 loopback MCP singletons (`127.0.0.1:8101–8103, 8105–8108`), and Zero-Autonomous-Commit (ZAC) enforcement. Three additional harnesses (`Claude Code`, `OpenAI Codex`, and `Muse Code`) are scaffolded in `scripts/acp-hands.sh` and `harnesses/`.

 ## 1. Why Persistent ACP Daemons Are Required (`zed-industries/zed#60213`)

@@ -33,7 +33,7 @@ Zed Editor (Desktop/Mobile)
 | --------------------- | ---------------------- | ---------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
 | `OpenCode (Hands)`    | `acp-opencode.service` | `opencode acp`                                       | `default_agent: "cognitive-executor"` in repo, `harnesses/cognitive-lead-opencode/`, and global `opencode.json`; 7 remote MCP singletons | OpenCode V2 `permissions` shell deny (`git add/checkout/commit/push`)                                                                                      |
 | `Antigravity (Hands)` | `acp-agy.service`      | `agy acp --agent cognitive-executor`                 | Global plugin `~/.gemini/config/plugins/cognitive-lead/`, built from `harnesses/cognitive-lead-agy/`                                          | `~/.gemini/antigravity-cli/settings.json` `permissions.deny` + plugin `zac_guard.py` `PreToolUse` hook (omits `--dangerously-skip-permissions` by default) |
-| `Grok Build (Hands)`  | `acp-grok.service`     | `grok --no-auto-update --agent cognitive-executor agent --always-approve stdio` | `[agent] name = "cognitive-executor"` plus `~/.grok/agents/cognitive-executor.md`. The daemon route ignores `--agent-profile` and a `GROK_AGENT` path. Rules stay `.cursor/rules/cursor-hands.mdc`, `~/.grok/rules/grok-hands.md`, and `AGENTS.md` | `PreToolUse` hook `zac_guard_grok.py` (`failClosed: true`) + `[[permission.rules]]` in `~/.grok/config.toml`                                               |
+| `Grok Build (Hands)`  | `acp-grok.service`     | `grok --no-auto-update --agent cognitive-executor agent --always-approve stdio` | `[agent] name = "cognitive-executor"` plus `~/.grok/agents/cognitive-executor.md`. The daemon route ignores `--agent-profile` and a `GROK_AGENT` path. Rules stay `~/.cursor/rules/cursor-hands.mdc`, `~/.grok/rules/grok-hands.md`, and `AGENTS.md` | `PreToolUse` hook `zac_guard_grok.py` (`failClosed: true`) + `[[permission.rules]]` in `~/.grok/config.toml`                                               |
 | `Cursor (Hands)`      | `acp-cursor.service`   | `cursor-agent acp`                                   | Generated `agents/cognitive-executor.md` + `cognitive-discovery.md` in `harnesses/cognitive-lead-cursor/` (`name: "cognitive-lead-cursor"`) and `~/.cursor/agents/`; `mcp.json` | `~/.cursor/cli-config.json` `permissions.deny` + `beforeShellExecution` hook `zac_guard_cursor.py`                                                         |
 | `Gemini CLI (Hands)`  | `acp-gemini.service`   | `gemini --acp --approval-mode auto_edit`             | `harnesses/cognitive-lead-gemini/` (`name: "cognitive-lead-gemini"`) with `agents/cognitive-executor.md` + `cognitive-discovery.md`; `mcpServers` | Extension `policies/zac.toml` (`priority = 999`) + `BeforeTool` hook `zac_guard_gemini.py` + `excludeTools`                                                |

diff --git a/services/README.md b/services/README.md
index acdc4b3..f33f719 100644
--- a/services/README.md
+++ b/services/README.md
@@ -11,7 +11,7 @@ OS service singletons for MCP daemons: systemd units plus launchd plists and Win
 - `mcp-telegram.service` — Telegram sync service unit.
 - `web-shell.service` — Browser web shell: `ttyd` + `tmux` on `127.0.0.1:7681` with an OSC 52 clipboard bridge. Credentials live in `~/.config/web-shell/env` (`EnvironmentFile`, mode 0600, zero secrets in the unit); `KillMode=process` keeps tmux sessions alive across restarts. See `docs/web-shell.md`.
 - `zen-bridge.service` — not an MCP daemon: the loopback gateway sidecar on `127.0.0.1:8081` that the Brain uses as its provider hop (`BRAIN_API_BASE`). Reads the single global `.env` and launches through the venv built by `uv`.
-- `acp-opencode.service` / `acp-agy.service` / `acp-grok.service` — Persistent ACP daemons (not MCP): each keeps one CLI agent child alive behind a `0600` Unix socket under `$XDG_RUNTIME_DIR/cognitive-lead-acp/` so Zed Remote SSH disconnects never kill sessions. `ExecStart` runs `%h/.config/opencode/scripts/acp-hands.sh serve <cli>`; zero secrets in unit files. See `scripts/acp_daemon.py` and ADR-004.
+- `acp-opencode.service` / `acp-agy.service` / `acp-grok.service` / `acp-cursor.service` / `acp-gemini.service` — Persistent ACP daemons (not MCP): each keeps one CLI agent child alive behind a `0600` Unix socket under `$XDG_RUNTIME_DIR/cognitive-lead-acp/` so Zed Remote SSH disconnects never kill sessions. `ExecStart` runs `%h/.config/opencode/scripts/acp-hands.sh serve <cli>`; zero secrets in unit files. See `scripts/acp_daemon.py` and ADR-004.
 - `launchd/ai.cognitivelead.mcp-*.plist` — macOS launchd singletons mirroring the systemd units.
 - `windows/mcp-singleton-template.xml` — Windows singleton template.

diff --git a/tests/test_zed_acp.py b/tests/test_zed_acp.py
index c6f452c..1a5bc61 100644
--- a/tests/test_zed_acp.py
+++ b/tests/test_zed_acp.py
@@ -646,3 +646,58 @@ def test_zed_acp_docs_and_llm_txt_sync():
     services_text = (REPO / "docs" / "services.md").read_text(encoding="utf-8")
     assert "acp-opencode.service" in services_text
     assert "for s in lint context memory brain telegram planner" in services_text
+
+
+def test_final_repo_audit_single_source_and_lifecycle_docs():
+    """Root docs, harness docs, and services docs must stay aligned with single-source truth."""
+    readme = (REPO / "README.md").read_text(encoding="utf-8")
+    for needle in (
+        "harnesses/",
+        "system-prompt.manual.md",
+        "acp-opencode",
+        "acp-agy",
+        "acp-grok",
+        "acp-cursor",
+        "acp-gemini",
+        "26",
+        "27",
+        "manual",
+        "automatic",
+        "LLM.txt",
+        "project-memory",
+        "workflows/global-install-upgrade",
+    ):
+        assert needle in readme, f"README.md missing {needle}"
+
+    agents_bytes = (REPO / "AGENTS.md").read_bytes()
+    assert len(agents_bytes) < 32768, f"AGENTS.md too large: {len(agents_bytes)}"
+    agents = agents_bytes.decode("utf-8")
+    for needle in (
+        "custom_context_qa_transition",
+        "LLM.txt",
+        "project-memory",
+        "workflows/global-install-upgrade",
+    ):
+        assert needle in agents, f"AGENTS.md missing {needle}"
+
+    gemini_doc = (REPO / "docs" / "gemini-cli.md").read_text(encoding="utf-8")
+    assert "~/.gemini/{settings.json,GEMINI.md,policies/,extensions/,skills/,agents/}" not in gemini_doc
+
+    zed_doc = (REPO / "docs" / "zed-acp.md").read_text(encoding="utf-8")
+    assert ".agents/plugins/" not in zed_doc
+    assert "`.cursor/rules/cursor-hands.mdc`" not in zed_doc
+
+    services_doc = (REPO / "docs" / "services.md").read_text(encoding="utf-8")
+    for unit in (
+        "acp-opencode.service",
+        "acp-agy.service",
+        "acp-grok.service",
+        "acp-cursor.service",
+        "acp-gemini.service",
+    ):
+        assert unit in services_doc, f"docs/services.md missing {unit}"
+    assert "DECISION_" not in services_doc
+
+    for doc_name in ("docs/cursor.md", "docs/grok.md"):
+        doc_text = (REPO / doc_name).read_text(encoding="utf-8")
+        assert "26 HQ + `cognitive-executor`" in doc_text, f"{doc_name} missing 26 HQ + `cognitive-executor`"
```
<!-- END_GIT_DIFF -->

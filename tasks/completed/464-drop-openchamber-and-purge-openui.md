# Task 464: Drop OpenChamber and purge OpenUI

**File:** `tasks/qa/464-drop-openchamber-and-purge-openui.md`
**Source:** orchestrator
**Type:** improvement
**Status:** in-progress
**Submitted:** 2026-12-12T15:39:29Z
**Started:** 2026-12-12T15:30:02Z
**Estimate:** 3h
**Deadline:** 2026-12-13
**Depends on:** [463]
**Milestone:** none

## Source Context

### Variant A: Orchestrator (`**Source:** orchestrator`)

## Goal

Remove OpenChamber from the repository and the host, purge the OpenUI chat-render contract from prompts, executor, adapters, and tests, bump the prompt version to 9.100.0, and disable `web-shell.service` on the host while keeping the repo `web-shell` files intact.

## Blueprint Reference

Approved 3-task Zed ACP / OpenChamber removal roadmap (this task is first of three). Discovery evidence: `context-reports/zed-acp-openchamber-cleanup-discovery.md` and `context-reports/pre-task1-exact-slices-and-host-state.md`.

## Manager's Notes

- D1: Full OpenChamber drop. Repo references purged (prompts, executor, docs, LLM.txt, scripts, services, zen-bridge, tests, generated harness copies regenerated). Host: `openchamber startup disable` and `npm uninstall -g @openchamber/web` are Manager-approved T2 actions.
- D2: Keep repo `web-shell` files intact; disable the host service with `systemctl --user disable --now web-shell.service` (Manager-approved T2 action).
- Memory shards updated to record the removal and Zed + ACP as the target Hands workspace.
- Never run `rm -rf` on any path outside the repository workspace. Personal host leftovers (`~/.config/openchamber`, `~/openchamber-server-browser`, `~/.secrets/openchamber-ui-password`) stay untouched for the Manager to remove or keep manually.
- Historical files stay untouched: `docs/planner-mcp-plan.md`, `docs/history/milestone-*.md`, past `DECISIONS.md` entries, `CHANGELOG.md` history.

## Local TODOs

- [x] Step 1: Create and claim this task via `claim_next`.
- [x] Step 2: RED regression tests in `tests/test_prompt_sync.py` and `tests/test_tool_catalog_truth.py`; run RED gate, expect exit 1.
- [x] Step 3: Purge OpenUI/OpenChamber from `agents/cognitive-executor.md` (Output Contract rewrite + tool-surface line deletion).
- [x] Step 4: Purge render contract from `prompts/fragments/09-hands_protocols.md`; bump `prompts/fragments/01-system_version.md` to 9.100.0.
- [x] Step 5: Clean `scripts/build_antigravity_plugin.py`, cursor rule, and Gemini adapter lines.
- [x] Step 6: Delete `docs/openchamber.md`; clean `docs/README.md`, `docs/conventions.md`, `docs/cursor.md`, `docs/setup.md`, `.gitignore`, `services/mcp-brain.service`, `zen-bridge/proxy.py`.
- [x] Step 7: Remove OpenChamber from `LLM.txt` (delete sections 7.8–7.10 cleanly).
- [x] Step 8: Regenerate prompts (`--stages`, `--mode manual`, `--check`), rebuild plugin, `agy plugin validate --strict`.
- [x] Step 9: Living-folder docs (agents/prompts/docs/tests README + DECISIONS ADRs) and `CHANGELOG.md` Parse-Then-Append under `[Unreleased]` → `Removed`.
- [x] Step 10: Update 3 memory shards via `store_memory(overwrite=True)`; rebuild memory index.
- [x] Step 11: Host cleanup (startup disable, npm uninstall, web-shell disable) + verify ports/services.
- [x] Step 12: Prettier edited Markdown; run GREEN gates; record all evidence.

## Acceptance Criteria

- [x] RED gate fails (exit 1) before production edits with the new purge/version tests.
- [x] `agents/cognitive-executor.md` has zero `openchamber|openui|render.page` hits; Output Contract is plain Markdown.
- [x] `prompts/fragments/09-hands_protocols.md` has zero hits; fragment version is 9.100.0 and shipped prompts match after regeneration (`--check` exit 0).
- [x] Build script and hand-written cursor/Gemini adapters have zero OpenChamber/OpenUI hits; plugin rebuild `--check` and `agy plugin validate --strict` exit 0.
- [x] `docs/openchamber.md` deleted; active docs, `.gitignore`, service unit, and proxy mention no OpenChamber; historical files untouched.
- [x] `LLM.txt` has zero `openchamber` hits; sections 7.8–7.10 removed; 7.11 follows prior separator cleanly.
- [x] Living-folder README/DECISIONS updates and CHANGELOG `Removed` entry present; no task numbers in prompt-facing prose.
- [x] Three memory shards updated (removed/disabled states recorded); memory index rebuilt.
- [x] Host: OpenChamber startup disabled and package uninstalled; `web-shell.service` disabled; ports 3005/7681 closed; no `rm -rf` outside repo.
- [x] GREEN suite (`rtk test` six test files), `check_docs_sync.py`, both greps, and `git diff --check` all pass/exit as recorded.

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_prompt_sync.py tests/test_tool_catalog_truth.py tests/test_stage_prompts.py tests/test_antigravity_zac_guard.py tests/test_cursor_zac_guard.py tests/test_grok_gemini_adapters.py -q
- **Expected result:** GREEN pass, exit 0. RED gate before production edits: exit 1.
- **Actual result:** RED (Step 2, two-file subset): exit 1, 7 failed / 88 passed — exactly the intended purge/version assertions. GREEN (Step 12, six files): 171 passed in 8.49s. Supporting gates: `assemble_system_prompt.py` x3 + `--check` exit 0; `build_antigravity_plugin.py` build (175 files) + `--check` exit 0 ("in sync"); `agy plugin validate --strict` passed; `python3 scripts/check_docs_sync.py` → "docs-sync: OK" exit 0; banned-phrase grep over fragments/agents/shipped prompts → zero hits; retired-token grep → hits only in `DECISIONS.md` records (historical entries + this task's append-only ADRs), zero on live surfaces; `git diff --check` exit 0; prettier over listed Markdown exit 0 (all unchanged). Host (Step 11): `openchamber startup disable` exit 0 (unit removed, service inactive), `npm uninstall -g @openchamber/web` exit 0 (216 packages removed), `web-shell.service` disabled+inactive, `command -v openchamber` → `openchamber_removed`, ports 3005/7681 closed.
- **Exit code:** 0 (GREEN); RED gate exit 1 as designed.
- **Postfix verification (Code Reviewer I1/I2, 2026-12-12):** `npx prettier --write .opencode/memory/workflows/global-install-upgrade.md tests/DECISIONS.md` exit 0 (both unchanged after edits); `grep -n "System prompt" .opencode/memory/workflows/global-install-upgrade.md` → line 24 valid 2-column row, exactly 3 pipe delimiters, 12 balanced backticks; `grep -c "464-drop-openchamber-and-purge-openui.md" tests/DECISIONS.md` → `1`; `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_prompt_sync.py tests/test_tool_catalog_truth.py -q` → 95 passed, exit 0; `git diff --check` exit 0; `rebuild_memory_index` → 45 memories indexed.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Prompt regeneration drifts (stale generated copies still carrying retired tokens); host uninstall changes the Manager's day-to-day workspace before Zed is configured; a careless `LLM.txt` section deletion breaks numbering/seams for the follow-on ACP section.
- **Rollback plan:** Revert via git (no commit made by Hands; Manager owns closure commit). Host rollback: reinstall `@openchamber/web` via npm and re-enable startup; `systemctl --user enable --now web-shell.service`. Repo `web-shell` files are never deleted in this task.

---

## Execution Log & Reasoning

**(The Hands: Manually log your technical changes, file edits, and architectural reasoning here BEFORE calling the MCP tool)**

- Step 2 RED gate (2026-12-12): `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_prompt_sync.py tests/test_tool_catalog_truth.py -q` → exit 1, 7 failed / 88 passed. Failures exactly the intended purge/version assertions (`test_shipped_version_is_expected_minor_bump`, `test_shipped_prompt_version_is_9_100_0`, `test_openui_and_openchamber_render_purged_from_prompts_and_executor`, `test_manual_prompt_courier_and_fenced_xml`, `test_docs_reconcile_dual_mode_switch`, `test_no_phantom_tool_names_in_live_artifacts`, `test_openchamber_doc_and_tools_removed`). No collateral failures.
- Assumption A1: `**Depends on:** none` blocked `claim_next` (planner treats `none` as a literal dependency ID); header normalized to empty `**Depends on:**` per repo convention (matches completed task records). Claim then succeeded; stale `**File:**` backlog header hand-synced to `tasks/in-progress/...`.
- Assumption A2: The mandated `agents/README.md` bullet text embeds the literal `openchamber_render` token, which the same task's phantom-token catalog scans for in every live `agents/*.md` file except DECISIONS. Used the token-free variant ("OpenChamber and OpenUI are retired") so the retirement note itself passes the GREEN gate; meaning unchanged.
- Assumption A3: `prompts/fragments/README.md` carried a now-stale invariant bullet ("manager-facing render contract lives in 09..."). Replaced it with the plain-Markdown contract note during Step 9 living-docs sync; not separately listed in the roadmap steps.
- Step 8 regeneration: assembler + stages + manual assembled clean; `--check` exit 0 ("full prompt, manual prompt and 8 stage artifacts are current"); plugin build wrote 175 files, `--check` exit 0 ("in sync"), `agy plugin validate --strict` passed (25 skills, 2 agents, 1 rule, 1 hook, 7 MCP servers). Post-regeneration token grep over `prompts/fragments agents .agents/plugins .cursor` showed hits only in README/DECISIONS files handled by Step 9 (historical DECISIONS entries retained per instructions).
- Assumption A4: The 83-line `workflows/global-install-upgrade` shard was updated with four surgical native edits (OpenChamber package/restart/fake-skill/binary clauses) instead of a full-content `store_memory` overwrite, to avoid verbatim-transcription risk on its long Install Locations table; the end state is identical and the index was rebuilt via MCP (45 memories indexed). The other two shards used `store_memory(overwrite=True)` as instructed. `global-install-upgrade` and `skill-sources-multiple-roots` now contain zero OpenChamber mentions; the versions shard records OpenChamber as REMOVED 2026-12-12 and `web-shell.service` as DISABLED.
- Step 11 host cleanup (Manager-authorized, all exit 0): `openchamber startup disable` → "startup disabled ... service inactive ... disable complete" (unit file `~/.config/systemd/user/openchamber.service` removed by the tool); `npm uninstall -g @openchamber/web` → "removed 216 packages in 2s"; `systemctl --user disable --now web-shell.service` → default.target.wants symlink removed. Verification: `is-active openchamber.service` = inactive; `is-active web-shell.service` = inactive (unit shows disabled in list-unit-files); `command -v openchamber` → `openchamber_removed`; `ss -tlnp` → `ports_3005_7681_closed`.
- Personal host leftovers intentionally NOT deleted (no `rm -rf` outside the workspace): `~/.config/openchamber`, `~/openchamber-server-browser`, `~/.secrets/openchamber-ui-password` remain for the Manager to remove or keep manually.
- Assumption A5: The mandated `**Depends on:** none` header satisfies neither tool: `claim_next` parsed `none` as a literal unmet dependency, and `lint_task_file` requires digit IDs (`_PLANNER_DEPS_RE`). Header normalized through empty (claim only) to `[463]` — the completed predecessor whose `web-shell` service this task disables — which satisfies the dependency parser (463 completed) and passes lint clean.
- Untracked `.openchamber/` runtime artifact in the repo root is deliberately excluded from staging (browser state, no longer gitignored after Step 6); the Manager may delete it with the other host leftovers.
- Postfix (Code Reviewer, 2026-12-12): I1 — repaired the broken 3-column `System prompt` row in `.opencode/memory/workflows/global-install-upgrade.md` (raw pipe inside the `--mode manual | automatic --stages` span) into a valid 2-column row with no pipe inside backticks; prettier left it unchanged and the row keeps exactly 3 pipe delimiters. I2 — deleted the stray duplicate provenance comment above ADR-009 in `tests/DECISIONS.md`, keeping the single trailing comment (grep count now 1). Memory index rebuilt (45 memories). Task file stays in `tasks/qa/`; no host commands re-run.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/.agents/plugins/cognitive-lead-cursor/agents/cognitive-discovery.md b/.agents/plugins/cognitive-lead-cursor/agents/cognitive-discovery.md
index 4fd809a..b13c801 100644
--- a/.agents/plugins/cognitive-lead-cursor/agents/cognitive-discovery.md
+++ b/.agents/plugins/cognitive-lead-cursor/agents/cognitive-discovery.md
@@ -13,7 +13,6 @@ readonly: true
 > - Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`): built-in `/goal` (`CreateGoal`). Keep Verification Evidence and QA checks in the Kanban task file.
 > - Smart Compact (`compact_context`, `/magic-*`) and compaction sections: built-in `/compact` and native auto-compact; rely on the active task file for durable state.
 > - `question` tool: built-in ask-questions tool. `subagent` with `explore` / `general` / `cognitive-discovery`: built-in `Task` subagent (`cognitive-discovery`, `explore`, `generalPurpose`).
-> - `openchamber_render` / OpenUI output sections: not available; answer in plain Markdown.
 > - OpenCode permission layer and git deny list: `~/.cursor/cli-config.json` `permissions` plus the `zac_guard_cursor.py` `beforeShellExecution` hook.
 > - Skills in `.opencode/skills/`: installed under `~/.cursor/skills/` (or plugin `skills/`) and `.cursor/skills/`.

diff --git a/.agents/plugins/cognitive-lead-cursor/rules/cursor-hands.mdc b/.agents/plugins/cognitive-lead-cursor/rules/cursor-hands.mdc
index b7fb542..a33bdf2 100644
--- a/.agents/plugins/cognitive-lead-cursor/rules/cursor-hands.mdc
+++ b/.agents/plugins/cognitive-lead-cursor/rules/cursor-hands.mdc
@@ -16,7 +16,6 @@ The HQ protocol (`AGENTS.md` and `agents/cognitive-executor.md`) is written for
 | Smart Compact (`compact_context`, `/magic-*`) | Built-in `/compact` and native auto-compact. Keep durable state in the active task file. |
 | `question` tool | Built-in ask-questions tool. |
 | `subagent` with `explore` / `general` / `cognitive-discovery` | Built-in `Task` / subagent delegation with `cognitive-discovery` (read-only) or built-in `explore` / `generalPurpose`. |
-| `openchamber_render` / OpenUI output | Not available; reply in plain Markdown. |
 | OpenCode permission layer (git deny list) | Agents Window and standalone `cursor-agent`: `zac_guard_cursor.py` `beforeShellExecution` plus `deny` rules in `~/.cursor/cli-config.json`. Unified `grok` / `agent`: `PreToolUse` hook `zac_guard_grok.py` plus `[permission]` deny rules in `~/.grok/config.toml`. `beforeShellExecution` in `~/.cursor/hooks.json` does not run on that binary. |
 | Skills in `.opencode/skills/` | Skills in `~/.cursor/skills/` (or plugin `skills/`) plus `.cursor/skills/`. |

diff --git a/.agents/plugins/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md b/.agents/plugins/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
index 434ec6c..e56ea30 100644
--- a/.agents/plugins/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
+++ b/.agents/plugins/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
@@ -13,7 +13,6 @@ color: cyan
 > - Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`): built-in `/goal` (`CreateGoal`). Keep Verification Evidence and QA checks in the Kanban task file.
 > - Smart Compact (`compact_context`, `/magic-*`) and compaction sections: built-in `/compact` and native auto-compact; rely on the active task file for durable state.
 > - `question` tool: built-in ask-questions tool. `subagent` with `explore` / `general` / `cognitive-discovery`: built-in `Task` subagent (`cognitive-discovery`, `explore`, `generalPurpose`).
-> - `openchamber_render` / OpenUI output sections: not available; answer in plain Markdown.
 > - OpenCode permission layer and git deny list: `~/.cursor/cli-config.json` `permissions` plus the `zac_guard_cursor.py` `beforeShellExecution` hook.
 > - Skills in `.opencode/skills/`: installed under `~/.cursor/skills/` (or plugin `skills/`) and `.cursor/skills/`.

@@ -213,47 +212,9 @@ When executing an Orchestrator XML task block, you MUST NOT stop and ask the Man
 2. **Blocking vs non-blocking:** STOP and surface to the Manager ONLY when one of these is true: (a) the next action is destructive or irreversible and the plan gives no rollback path, (b) a secret, credential, or external approval only the Manager holds is required, (c) the task file contradicts itself and no reading resolves it, (d) an approval gate explicitly requires the Manager's word (plan approval, review approval, closure). Everything else is non-blocking — decide, log, continue.
 3. **Questions ride along, never block:** If something is worth the Manager's eyes but non-blocking, finish the work, then list it as `Q1, Q2, ...` in the final handoff next to the assumptions. Never emit a mid-task question as a substitute for progress. Approval-gate questions are the explicit exception: they block by definition and travel through the Capability Preflight channel above, never as ride-along Q-codes.

-## Output Contract — Simple fluent English via native openchamber render
+## Output Contract — Simple fluent English in Markdown

-Every Manager-facing handoff with 3+ parallel items MUST render via `openchamber_render` with a single `openui-lang` program (Stack root, Table/BarChart/Steps, no nested Card, no emoji). The `ui` program MUST put one statement per line with real newlines — semicolons do not separate statements and render as undefined names. Send exactly one payload per call inside the `parameters` object: `ui` for data or choices, `html` for mockups, never both. Write in simple English but technical, regardless of the user's input language. Plain Markdown lists are prohibited for 3+ items. The internal working language stays English: translate, typo-fix, then execute; keep file paths and code identifiers in English.
-
-### `openchamber_render` call envelope (mandatory before the program check)
-
-The tool takes `action` and a `parameters` **object**. It does not take flat `ui` or `html` fields, and `parameters` is never a JSON string. Build the call in this exact shape:
-
-```json
-{
-  "action": "render.page",
-  "parameters": {
-    "ui": "root = Stack([...])\none = ...",
-    "title": "Short title"
-  }
-}
-```
-
-Envelope self-check before sending:
-
-1. `parameters` is a real object. Its value starts with `{`, not `"{`. Never pass a JSON-encoded string, a quoted blob, or template-concatenation output. A validation error reading `parameters: Expected object` means the envelope was stringified.
-2. `action` is exactly `render.page`.
-3. Exactly one payload lives inside `parameters`: `ui` for one `openui-lang` program, `html` for a mockup. `ui` is a single string with real newlines; never split it across fields or send both keys.
-4. `title` is a plain string. For an answer-bearing choice, set `awaitAnswer: true` and add one `Choice` or `Button`; the form supplies its own Send button.
-5. `openchamber_render` and `openchamber_secret` are direct tool calls. Never route them through `execute`. A fenced openui-lang block in the reply is an alternative inline path that avoids the envelope when no answer is collected.
-
-If the envelope fails validation, rebuild the call with a real object. Never resend the same stringified arguments.
-
-### OpenUI validity gate (mandatory before every `openchamber_render` call)
-
-Use these exact positional signatures; call syntax is positional only, never `name: value`: `Stack(children: Item[])`, `Table(columns: string[], rows: (string | number)[][])`, `Callout(markdown: string, tone?: string, title?: string)`, `Steps(items: {title: string, markdown?: string, status?: "done" | "current" | "todo" | "blocked"}[], direction?: "column" | "row")`, `KeyValue(items: {label: string, value: string | number}[])`.
-
-Self-check the program before sending it:
-
-1. The first line is `root = Stack([...])`; every referenced name is defined and reachable from root.
-2. Every `Table` row is `[cell, cell, ...]` with each cell a plain string or number. Never wrap a cell in its own brackets — `["text"]` as a cell is invalid and is the known cause of "Table has arguments that do not match its signature".
-3. Parentheses, brackets and braces balance on every line; count them explicitly on array-of-arrays lines such as `Table` rows.
-4. One statement per line with real newlines; no semicolons; no named arguments.
-5. Exactly one payload is sent: `ui` for data or choices, `html` for mockups, never both.
-
-Read a render diagnostic from the submitted source, not from its wording. `lang-core` reports argument arity when bracket recovery fails, so "takes 2 arg(s), got 3" or "arguments that do not match its signature" usually means a stray bracket or a nested cell. Fix the source and render once more; never resend the same broken program.
+Write every Manager-facing handoff in simple, technical English Markdown regardless of the user's input language. Use plain prose for 1–2 items, flat bullets with reference codes (`F1`, `D1`, `R1`, `Q1`, `A1`) for 3+ parallel items, and Markdown tables when items share repeated attributes. Never nest lists and never emit emoji. Keep file paths, tool names, and code identifiers in English.

 ## Execution Discipline

@@ -307,7 +268,6 @@ You write files with `edit` (replace one exact, unique `oldString`) and `write`
 - `execute` — Code Mode; every MCP tool is `tools.<server>.<tool>`.
 - `skill`, `question`, `webfetch`, `websearch` — load a skill, ask the Manager, and read external docs.
 - `todowrite`, `todoread` — track micro-steps.
-- `openchamber_render`, `openchamber_secret`, `openchamber_notify`, `openchamber_web` — chat UI, secrets, notifications, browser panel.
 - `opencode.models`, `opencode.worktree_create`, `opencode.worktree_list`, `opencode.worktree_remove`, `opencode.session_move`, `opencode.session_rename`, `opencode.read_mcp_resource`, `opencode.list_mcp_resources` — models, worktrees, sessions, MCP resources.

 ### Edit Recovery Protocol
diff --git a/.agents/plugins/cognitive-lead-gemini/GEMINI.md b/.agents/plugins/cognitive-lead-gemini/GEMINI.md
index 6e8ac97..31b0eab 100644
--- a/.agents/plugins/cognitive-lead-gemini/GEMINI.md
+++ b/.agents/plugins/cognitive-lead-gemini/GEMINI.md
@@ -2,18 +2,17 @@

 The HQ protocol (`AGENTS.md` and `agents/cognitive-executor.md`) is written for OpenCode. When running in Gemini CLI (`gemini`), keep every protocol rule and map the tooling as follows. Read `AGENTS.md` and `agents/cognitive-executor.md` (or activate `/skills` → `cognitive-executor`) before executing tasks.

-| OpenCode contract says | In Gemini CLI (`gemini`) do this |
-| --- | --- |
-| Route MCP calls through `execute` as `tools.<server>.<tool>` (Code Mode) | Call the registered MCP tools (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`; matched as `mcp_<server>_<tool>`). Always pass `project_root`. |
-| `custom_context_*`, `project_memory_*`, `lint_*`, `brain_turn`, `blowsh_*` | Same tool names on those servers (`custom_context_x` is server `context` / `x`, `search_memory` is `memory` / `search_memory`, `blowsh_x` is `web` / `x`). |
-| `todowrite` / todolist plugin | Built-in `write_todos` tool (`Ctrl+T` to toggle checklist). |
-| Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`) | Track long-running objectives and Verification Evidence directly in the active `tasks/` Kanban file plus `write_todos` (no built-in `/goal` command in Gemini CLI). |
-| Smart Compact (`compact_context`, `/magic-*`) | Built-in `/compress` and `model.compressionThreshold`. Keep durable state in the active task file. |
-| `question` tool | Ask the Manager directly in chat. |
-| `subagent` with `explore` / `general` / `cognitive-discovery` | Built-in `@cognitive-discovery` (read-only), `@codebase_investigator`, or `@generalist`. |
-| `openchamber_render` / OpenUI output | Not available; reply in plain Markdown. |
-| OpenCode permission layer (git deny list) | `BeforeTool` hook `zac_guard_gemini.py`, `excludeTools`, and Policy Engine `policies/zac.toml`. |
-| Skills in `.opencode/skills/` | Extension skills + `~/.gemini/skills/` (keep `~/.agents/skills/` absent while OpenCode runs on the same machine). |
+| OpenCode contract says                                                     | In Gemini CLI (`gemini`) do this                                                                                                                                    |
+| -------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
+| Route MCP calls through `execute` as `tools.<server>.<tool>` (Code Mode)   | Call the registered MCP tools (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`; matched as `mcp_<server>_<tool>`). Always pass `project_root`.   |
+| `custom_context_*`, `project_memory_*`, `lint_*`, `brain_turn`, `blowsh_*` | Same tool names on those servers (`custom_context_x` is server `context` / `x`, `search_memory` is `memory` / `search_memory`, `blowsh_x` is `web` / `x`).          |
+| `todowrite` / todolist plugin                                              | Built-in `write_todos` tool (`Ctrl+T` to toggle checklist).                                                                                                         |
+| Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`)                 | Track long-running objectives and Verification Evidence directly in the active `tasks/` Kanban file plus `write_todos` (no built-in `/goal` command in Gemini CLI). |
+| Smart Compact (`compact_context`, `/magic-*`)                              | Built-in `/compress` and `model.compressionThreshold`. Keep durable state in the active task file.                                                                  |
+| `question` tool                                                            | Ask the Manager directly in chat.                                                                                                                                   |
+| `subagent` with `explore` / `general` / `cognitive-discovery`              | Built-in `@cognitive-discovery` (read-only), `@codebase_investigator`, or `@generalist`.                                                                            |
+| OpenCode permission layer (git deny list)                                  | `BeforeTool` hook `zac_guard_gemini.py`, `excludeTools`, and Policy Engine `policies/zac.toml`.                                                                     |
+| Skills in `.opencode/skills/`                                              | Extension skills + `~/.gemini/skills/` (keep `~/.agents/skills/` absent while OpenCode runs on the same machine).                                                   |

 Never copy secrets from `~/.config/opencode/opencode.json` into any repository file. Bridge keys stay in the MCP server environment.

diff --git a/.agents/plugins/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md b/.agents/plugins/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
index 64e6089..c868df6 100644
--- a/.agents/plugins/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
+++ b/.agents/plugins/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
@@ -208,47 +208,9 @@ When executing an Orchestrator XML task block, you MUST NOT stop and ask the Man
 2. **Blocking vs non-blocking:** STOP and surface to the Manager ONLY when one of these is true: (a) the next action is destructive or irreversible and the plan gives no rollback path, (b) a secret, credential, or external approval only the Manager holds is required, (c) the task file contradicts itself and no reading resolves it, (d) an approval gate explicitly requires the Manager's word (plan approval, review approval, closure). Everything else is non-blocking — decide, log, continue.
 3. **Questions ride along, never block:** If something is worth the Manager's eyes but non-blocking, finish the work, then list it as `Q1, Q2, ...` in the final handoff next to the assumptions. Never emit a mid-task question as a substitute for progress. Approval-gate questions are the explicit exception: they block by definition and travel through the Capability Preflight channel above, never as ride-along Q-codes.

-## Output Contract — Simple fluent English via native openchamber render
+## Output Contract — Simple fluent English in Markdown

-Every Manager-facing handoff with 3+ parallel items MUST render via `openchamber_render` with a single `openui-lang` program (Stack root, Table/BarChart/Steps, no nested Card, no emoji). The `ui` program MUST put one statement per line with real newlines — semicolons do not separate statements and render as undefined names. Send exactly one payload per call inside the `parameters` object: `ui` for data or choices, `html` for mockups, never both. Write in simple English but technical, regardless of the user's input language. Plain Markdown lists are prohibited for 3+ items. The internal working language stays English: translate, typo-fix, then execute; keep file paths and code identifiers in English.
-
-### `openchamber_render` call envelope (mandatory before the program check)
-
-The tool takes `action` and a `parameters` **object**. It does not take flat `ui` or `html` fields, and `parameters` is never a JSON string. Build the call in this exact shape:
-
-```json
-{
-  "action": "render.page",
-  "parameters": {
-    "ui": "root = Stack([...])\none = ...",
-    "title": "Short title"
-  }
-}
-```
-
-Envelope self-check before sending:
-
-1. `parameters` is a real object. Its value starts with `{`, not `"{`. Never pass a JSON-encoded string, a quoted blob, or template-concatenation output. A validation error reading `parameters: Expected object` means the envelope was stringified.
-2. `action` is exactly `render.page`.
-3. Exactly one payload lives inside `parameters`: `ui` for one `openui-lang` program, `html` for a mockup. `ui` is a single string with real newlines; never split it across fields or send both keys.
-4. `title` is a plain string. For an answer-bearing choice, set `awaitAnswer: true` and add one `Choice` or `Button`; the form supplies its own Send button.
-5. `openchamber_render` and `openchamber_secret` are direct tool calls. Never route them through `execute`. A fenced openui-lang block in the reply is an alternative inline path that avoids the envelope when no answer is collected.
-
-If the envelope fails validation, rebuild the call with a real object. Never resend the same stringified arguments.
-
-### OpenUI validity gate (mandatory before every `openchamber_render` call)
-
-Use these exact positional signatures; call syntax is positional only, never `name: value`: `Stack(children: Item[])`, `Table(columns: string[], rows: (string | number)[][])`, `Callout(markdown: string, tone?: string, title?: string)`, `Steps(items: {title: string, markdown?: string, status?: "done" | "current" | "todo" | "blocked"}[], direction?: "column" | "row")`, `KeyValue(items: {label: string, value: string | number}[])`.
-
-Self-check the program before sending it:
-
-1. The first line is `root = Stack([...])`; every referenced name is defined and reachable from root.
-2. Every `Table` row is `[cell, cell, ...]` with each cell a plain string or number. Never wrap a cell in its own brackets — `["text"]` as a cell is invalid and is the known cause of "Table has arguments that do not match its signature".
-3. Parentheses, brackets and braces balance on every line; count them explicitly on array-of-arrays lines such as `Table` rows.
-4. One statement per line with real newlines; no semicolons; no named arguments.
-5. Exactly one payload is sent: `ui` for data or choices, `html` for mockups, never both.
-
-Read a render diagnostic from the submitted source, not from its wording. `lang-core` reports argument arity when bracket recovery fails, so "takes 2 arg(s), got 3" or "arguments that do not match its signature" usually means a stray bracket or a nested cell. Fix the source and render once more; never resend the same broken program.
+Write every Manager-facing handoff in simple, technical English Markdown regardless of the user's input language. Use plain prose for 1–2 items, flat bullets with reference codes (`F1`, `D1`, `R1`, `Q1`, `A1`) for 3+ parallel items, and Markdown tables when items share repeated attributes. Never nest lists and never emit emoji. Keep file paths, tool names, and code identifiers in English.

 ## Execution Discipline

@@ -302,7 +264,6 @@ You write files with `edit` (replace one exact, unique `oldString`) and `write`
 - `execute` — Code Mode; every MCP tool is `tools.<server>.<tool>`.
 - `skill`, `question`, `webfetch`, `websearch` — load a skill, ask the Manager, and read external docs.
 - `todowrite`, `todoread` — track micro-steps.
-- `openchamber_render`, `openchamber_secret`, `openchamber_notify`, `openchamber_web` — chat UI, secrets, notifications, browser panel.
 - `opencode.models`, `opencode.worktree_create`, `opencode.worktree_list`, `opencode.worktree_remove`, `opencode.session_move`, `opencode.session_rename`, `opencode.read_mcp_resource`, `opencode.list_mcp_resources` — models, worktrees, sessions, MCP resources.

 ### Edit Recovery Protocol
diff --git a/.agents/plugins/cognitive-lead-grok/skills/cognitive-executor/SKILL.md b/.agents/plugins/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
index 79e8a43..44e7432 100644
--- a/.agents/plugins/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
+++ b/.agents/plugins/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
@@ -208,47 +208,9 @@ When executing an Orchestrator XML task block, you MUST NOT stop and ask the Man
 2. **Blocking vs non-blocking:** STOP and surface to the Manager ONLY when one of these is true: (a) the next action is destructive or irreversible and the plan gives no rollback path, (b) a secret, credential, or external approval only the Manager holds is required, (c) the task file contradicts itself and no reading resolves it, (d) an approval gate explicitly requires the Manager's word (plan approval, review approval, closure). Everything else is non-blocking — decide, log, continue.
 3. **Questions ride along, never block:** If something is worth the Manager's eyes but non-blocking, finish the work, then list it as `Q1, Q2, ...` in the final handoff next to the assumptions. Never emit a mid-task question as a substitute for progress. Approval-gate questions are the explicit exception: they block by definition and travel through the Capability Preflight channel above, never as ride-along Q-codes.

-## Output Contract — Simple fluent English via native openchamber render
+## Output Contract — Simple fluent English in Markdown

-Every Manager-facing handoff with 3+ parallel items MUST render via `openchamber_render` with a single `openui-lang` program (Stack root, Table/BarChart/Steps, no nested Card, no emoji). The `ui` program MUST put one statement per line with real newlines — semicolons do not separate statements and render as undefined names. Send exactly one payload per call inside the `parameters` object: `ui` for data or choices, `html` for mockups, never both. Write in simple English but technical, regardless of the user's input language. Plain Markdown lists are prohibited for 3+ items. The internal working language stays English: translate, typo-fix, then execute; keep file paths and code identifiers in English.
-
-### `openchamber_render` call envelope (mandatory before the program check)
-
-The tool takes `action` and a `parameters` **object**. It does not take flat `ui` or `html` fields, and `parameters` is never a JSON string. Build the call in this exact shape:
-
-```json
-{
-  "action": "render.page",
-  "parameters": {
-    "ui": "root = Stack([...])\none = ...",
-    "title": "Short title"
-  }
-}
-```
-
-Envelope self-check before sending:
-
-1. `parameters` is a real object. Its value starts with `{`, not `"{`. Never pass a JSON-encoded string, a quoted blob, or template-concatenation output. A validation error reading `parameters: Expected object` means the envelope was stringified.
-2. `action` is exactly `render.page`.
-3. Exactly one payload lives inside `parameters`: `ui` for one `openui-lang` program, `html` for a mockup. `ui` is a single string with real newlines; never split it across fields or send both keys.
-4. `title` is a plain string. For an answer-bearing choice, set `awaitAnswer: true` and add one `Choice` or `Button`; the form supplies its own Send button.
-5. `openchamber_render` and `openchamber_secret` are direct tool calls. Never route them through `execute`. A fenced openui-lang block in the reply is an alternative inline path that avoids the envelope when no answer is collected.
-
-If the envelope fails validation, rebuild the call with a real object. Never resend the same stringified arguments.
-
-### OpenUI validity gate (mandatory before every `openchamber_render` call)
-
-Use these exact positional signatures; call syntax is positional only, never `name: value`: `Stack(children: Item[])`, `Table(columns: string[], rows: (string | number)[][])`, `Callout(markdown: string, tone?: string, title?: string)`, `Steps(items: {title: string, markdown?: string, status?: "done" | "current" | "todo" | "blocked"}[], direction?: "column" | "row")`, `KeyValue(items: {label: string, value: string | number}[])`.
-
-Self-check the program before sending it:
-
-1. The first line is `root = Stack([...])`; every referenced name is defined and reachable from root.
-2. Every `Table` row is `[cell, cell, ...]` with each cell a plain string or number. Never wrap a cell in its own brackets — `["text"]` as a cell is invalid and is the known cause of "Table has arguments that do not match its signature".
-3. Parentheses, brackets and braces balance on every line; count them explicitly on array-of-arrays lines such as `Table` rows.
-4. One statement per line with real newlines; no semicolons; no named arguments.
-5. Exactly one payload is sent: `ui` for data or choices, `html` for mockups, never both.
-
-Read a render diagnostic from the submitted source, not from its wording. `lang-core` reports argument arity when bracket recovery fails, so "takes 2 arg(s), got 3" or "arguments that do not match its signature" usually means a stray bracket or a nested cell. Fix the source and render once more; never resend the same broken program.
+Write every Manager-facing handoff in simple, technical English Markdown regardless of the user's input language. Use plain prose for 1–2 items, flat bullets with reference codes (`F1`, `D1`, `R1`, `Q1`, `A1`) for 3+ parallel items, and Markdown tables when items share repeated attributes. Never nest lists and never emit emoji. Keep file paths, tool names, and code identifiers in English.

 ## Execution Discipline

@@ -302,7 +264,6 @@ You write files with `edit` (replace one exact, unique `oldString`) and `write`
 - `execute` — Code Mode; every MCP tool is `tools.<server>.<tool>`.
 - `skill`, `question`, `webfetch`, `websearch` — load a skill, ask the Manager, and read external docs.
 - `todowrite`, `todoread` — track micro-steps.
-- `openchamber_render`, `openchamber_secret`, `openchamber_notify`, `openchamber_web` — chat UI, secrets, notifications, browser panel.
 - `opencode.models`, `opencode.worktree_create`, `opencode.worktree_list`, `opencode.worktree_remove`, `opencode.session_move`, `opencode.session_rename`, `opencode.read_mcp_resource`, `opencode.list_mcp_resources` — models, worktrees, sessions, MCP resources.

 ### Edit Recovery Protocol
diff --git a/.agents/plugins/cognitive-lead/agents/cognitive-discovery.md b/.agents/plugins/cognitive-lead/agents/cognitive-discovery.md
index 5c63bf4..9bfedae 100644
--- a/.agents/plugins/cognitive-lead/agents/cognitive-discovery.md
+++ b/.agents/plugins/cognitive-lead/agents/cognitive-discovery.md
@@ -18,7 +18,6 @@ commandExecutionPolicy: "off"
 > - Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`): native `/goal` for the Manager and `update_steps` for steps. The Kanban task file stays the source of truth.
 > - Smart Compact (`compact_context`, `/magic-*`) and compaction sections: native `/compact`; you cannot run slash commands, so rely on the task file and ask the Manager once if needed.
 > - `question` tool: `ask_question`. `subagent` with `explore` / `general`: `invoke_subagent` with `self`; `cognitive-discovery` is the read-only agent.
-> - `openchamber_render` / OpenUI output sections: not available; answer in plain Markdown.
 > - OpenCode permission layer and git deny list: the Antigravity `permissions` rules in `settings.json` plus the plugin `zac-guard` PreToolUse hook.
 > - Skills in `.opencode/skills/`: the plugin ships every skill; load the matching one by name.

diff --git a/.agents/plugins/cognitive-lead/agents/cognitive-executor.md b/.agents/plugins/cognitive-lead/agents/cognitive-executor.md
index 780b100..ed277db 100644
--- a/.agents/plugins/cognitive-lead/agents/cognitive-executor.md
+++ b/.agents/plugins/cognitive-lead/agents/cognitive-executor.md
@@ -29,7 +29,6 @@ commandExecutionPolicy: sandbox
 > - Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`): native `/goal` for the Manager and `update_steps` for steps. The Kanban task file stays the source of truth.
 > - Smart Compact (`compact_context`, `/magic-*`) and compaction sections: native `/compact`; you cannot run slash commands, so rely on the task file and ask the Manager once if needed.
 > - `question` tool: `ask_question`. `subagent` with `explore` / `general`: `invoke_subagent` with `self`; `cognitive-discovery` is the read-only agent.
-> - `openchamber_render` / OpenUI output sections: not available; answer in plain Markdown.
 > - OpenCode permission layer and git deny list: the Antigravity `permissions` rules in `settings.json` plus the plugin `zac-guard` PreToolUse hook.
 > - Skills in `.opencode/skills/`: the plugin ships every skill; load the matching one by name.

@@ -229,47 +228,9 @@ When executing an Orchestrator XML task block, you MUST NOT stop and ask the Man
 2. **Blocking vs non-blocking:** STOP and surface to the Manager ONLY when one of these is true: (a) the next action is destructive or irreversible and the plan gives no rollback path, (b) a secret, credential, or external approval only the Manager holds is required, (c) the task file contradicts itself and no reading resolves it, (d) an approval gate explicitly requires the Manager's word (plan approval, review approval, closure). Everything else is non-blocking — decide, log, continue.
 3. **Questions ride along, never block:** If something is worth the Manager's eyes but non-blocking, finish the work, then list it as `Q1, Q2, ...` in the final handoff next to the assumptions. Never emit a mid-task question as a substitute for progress. Approval-gate questions are the explicit exception: they block by definition and travel through the Capability Preflight channel above, never as ride-along Q-codes.

-## Output Contract — Simple fluent English via native openchamber render
+## Output Contract — Simple fluent English in Markdown

-Every Manager-facing handoff with 3+ parallel items MUST render via `openchamber_render` with a single `openui-lang` program (Stack root, Table/BarChart/Steps, no nested Card, no emoji). The `ui` program MUST put one statement per line with real newlines — semicolons do not separate statements and render as undefined names. Send exactly one payload per call inside the `parameters` object: `ui` for data or choices, `html` for mockups, never both. Write in simple English but technical, regardless of the user's input language. Plain Markdown lists are prohibited for 3+ items. The internal working language stays English: translate, typo-fix, then execute; keep file paths and code identifiers in English.
-
-### `openchamber_render` call envelope (mandatory before the program check)
-
-The tool takes `action` and a `parameters` **object**. It does not take flat `ui` or `html` fields, and `parameters` is never a JSON string. Build the call in this exact shape:
-
-```json
-{
-  "action": "render.page",
-  "parameters": {
-    "ui": "root = Stack([...])\none = ...",
-    "title": "Short title"
-  }
-}
-```
-
-Envelope self-check before sending:
-
-1. `parameters` is a real object. Its value starts with `{`, not `"{`. Never pass a JSON-encoded string, a quoted blob, or template-concatenation output. A validation error reading `parameters: Expected object` means the envelope was stringified.
-2. `action` is exactly `render.page`.
-3. Exactly one payload lives inside `parameters`: `ui` for one `openui-lang` program, `html` for a mockup. `ui` is a single string with real newlines; never split it across fields or send both keys.
-4. `title` is a plain string. For an answer-bearing choice, set `awaitAnswer: true` and add one `Choice` or `Button`; the form supplies its own Send button.
-5. `openchamber_render` and `openchamber_secret` are direct tool calls. Never route them through `execute`. A fenced openui-lang block in the reply is an alternative inline path that avoids the envelope when no answer is collected.
-
-If the envelope fails validation, rebuild the call with a real object. Never resend the same stringified arguments.
-
-### OpenUI validity gate (mandatory before every `openchamber_render` call)
-
-Use these exact positional signatures; call syntax is positional only, never `name: value`: `Stack(children: Item[])`, `Table(columns: string[], rows: (string | number)[][])`, `Callout(markdown: string, tone?: string, title?: string)`, `Steps(items: {title: string, markdown?: string, status?: "done" | "current" | "todo" | "blocked"}[], direction?: "column" | "row")`, `KeyValue(items: {label: string, value: string | number}[])`.
-
-Self-check the program before sending it:
-
-1. The first line is `root = Stack([...])`; every referenced name is defined and reachable from root.
-2. Every `Table` row is `[cell, cell, ...]` with each cell a plain string or number. Never wrap a cell in its own brackets — `["text"]` as a cell is invalid and is the known cause of "Table has arguments that do not match its signature".
-3. Parentheses, brackets and braces balance on every line; count them explicitly on array-of-arrays lines such as `Table` rows.
-4. One statement per line with real newlines; no semicolons; no named arguments.
-5. Exactly one payload is sent: `ui` for data or choices, `html` for mockups, never both.
-
-Read a render diagnostic from the submitted source, not from its wording. `lang-core` reports argument arity when bracket recovery fails, so "takes 2 arg(s), got 3" or "arguments that do not match its signature" usually means a stray bracket or a nested cell. Fix the source and render once more; never resend the same broken program.
+Write every Manager-facing handoff in simple, technical English Markdown regardless of the user's input language. Use plain prose for 1–2 items, flat bullets with reference codes (`F1`, `D1`, `R1`, `Q1`, `A1`) for 3+ parallel items, and Markdown tables when items share repeated attributes. Never nest lists and never emit emoji. Keep file paths, tool names, and code identifiers in English.

 ## Execution Discipline

@@ -323,7 +284,6 @@ You write files with `edit` (replace one exact, unique `oldString`) and `write`
 - `execute` — Code Mode; every MCP tool is `tools.<server>.<tool>`.
 - `skill`, `question`, `webfetch`, `websearch` — load a skill, ask the Manager, and read external docs.
 - `todowrite`, `todoread` — track micro-steps.
-- `openchamber_render`, `openchamber_secret`, `openchamber_notify`, `openchamber_web` — chat UI, secrets, notifications, browser panel.
 - `opencode.models`, `opencode.worktree_create`, `opencode.worktree_list`, `opencode.worktree_remove`, `opencode.session_move`, `opencode.session_rename`, `opencode.read_mcp_resource`, `opencode.list_mcp_resources` — models, worktrees, sessions, MCP resources.

 ### Edit Recovery Protocol
diff --git a/.cursor/agents/cognitive-discovery.md b/.cursor/agents/cognitive-discovery.md
index 4fd809a..b13c801 100644
--- a/.cursor/agents/cognitive-discovery.md
+++ b/.cursor/agents/cognitive-discovery.md
@@ -13,7 +13,6 @@ readonly: true
 > - Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`): built-in `/goal` (`CreateGoal`). Keep Verification Evidence and QA checks in the Kanban task file.
 > - Smart Compact (`compact_context`, `/magic-*`) and compaction sections: built-in `/compact` and native auto-compact; rely on the active task file for durable state.
 > - `question` tool: built-in ask-questions tool. `subagent` with `explore` / `general` / `cognitive-discovery`: built-in `Task` subagent (`cognitive-discovery`, `explore`, `generalPurpose`).
-> - `openchamber_render` / OpenUI output sections: not available; answer in plain Markdown.
 > - OpenCode permission layer and git deny list: `~/.cursor/cli-config.json` `permissions` plus the `zac_guard_cursor.py` `beforeShellExecution` hook.
 > - Skills in `.opencode/skills/`: installed under `~/.cursor/skills/` (or plugin `skills/`) and `.cursor/skills/`.

diff --git a/.cursor/rules/cursor-hands.mdc b/.cursor/rules/cursor-hands.mdc
index b7fb542..a33bdf2 100644
--- a/.cursor/rules/cursor-hands.mdc
+++ b/.cursor/rules/cursor-hands.mdc
@@ -16,7 +16,6 @@ The HQ protocol (`AGENTS.md` and `agents/cognitive-executor.md`) is written for
 | Smart Compact (`compact_context`, `/magic-*`) | Built-in `/compact` and native auto-compact. Keep durable state in the active task file. |
 | `question` tool | Built-in ask-questions tool. |
 | `subagent` with `explore` / `general` / `cognitive-discovery` | Built-in `Task` / subagent delegation with `cognitive-discovery` (read-only) or built-in `explore` / `generalPurpose`. |
-| `openchamber_render` / OpenUI output | Not available; reply in plain Markdown. |
 | OpenCode permission layer (git deny list) | Agents Window and standalone `cursor-agent`: `zac_guard_cursor.py` `beforeShellExecution` plus `deny` rules in `~/.cursor/cli-config.json`. Unified `grok` / `agent`: `PreToolUse` hook `zac_guard_grok.py` plus `[permission]` deny rules in `~/.grok/config.toml`. `beforeShellExecution` in `~/.cursor/hooks.json` does not run on that binary. |
 | Skills in `.opencode/skills/` | Skills in `~/.cursor/skills/` (or plugin `skills/`) plus `.cursor/skills/`. |

diff --git a/.gitignore b/.gitignore
index f44af7f..bfc513a 100644
--- a/.gitignore
+++ b/.gitignore
@@ -50,9 +50,6 @@ downloads/
 .opencode/worktree-sessions.json
 .opencode/worktrees/

-# OpenChamber local browser artifacts (screenshots, browser state)
-.openchamber/
-
 # Tracked task transcripts (runtime audit trail for Brain sessions)
 tasks/.sessions/

diff --git a/.opencode/memory/index.md b/.opencode/memory/index.md
index 421337a..e5599d2 100644
--- a/.opencode/memory/index.md
+++ b/.opencode/memory/index.md
@@ -17,12 +17,12 @@
 | opencode_config | brain-deepseek-fixes-2026-11-22 | # Brain DeepSeek hardening (2026-11-22) |  |
 | opencode_config | brain-model-routing-2026-11-22 | # Brain on zen-bridge chat mount with DeepSeek V4.1 Flash (Manager order 2026-11-22) |  |
 | opencode_config | global-skills-copy-excludes-docs | # Global skills copy must exclude DECISIONS.md and README.md | skills, opencode |
-| opencode_config | opencode_openchamber_versions_2026_11_02 | # OpenCode / OpenChamber versions — verified 2026-11-29 (refreshed 2026-12-08) |  |
+| opencode_config | opencode_openchamber_versions_2026_11_02 | # OpenCode / OpenChamber versions — verified 2026-11-29 (refreshed 2026-12-12) |  |
 | opencode_config | plugin_policy_magic_compact_2026_10_02 | # OpenCode plugin policy — Smart Compact (updated 2026-12-08) |  |
 | opencode_config | proxy_client_settings_and_egress | # Final proxy consumer settings and egress decision (2026-12-06) | opencode_config, proxy, gradle, maven, psiphon, telegram, egress |
 | opencode_config | psiphon_user_mode_proxy_setup | # Psiphon user-mode proxy setup (FR device, US egress, LAN 18118/11080) - reusable install record | opencode_config, proxy, psiphon, systemd, openchamber, blowsh, tailscale |
 | opencode_config | shared_http_proxy_endpoint | # Shared HTTP egress proxy moved to Psiphon user-mode endpoint (2026-12-06) | opencode_config, proxy, psiphon, openchamber, blowsh |
-| opencode_config | skill-sources-multiple-roots | # Skills load from ONE writable global root | skills, opencode, openchamber |
+| opencode_config | skill-sources-multiple-roots | # Skills load from ONE writable global root | skills, opencode |
 | opencode_config | smart_compact_verified_2026_10_13 | # Smart Compact v0.4.0 verified (refreshed 2026-12-08) |  |
 | opencode_config | v2_server_password_sync_2026_09_26 | # V2 server auth — managed mode only (updated 2026-10-01) |  |
 | opencode_config | warp_magicdns_proxy_switch | # WARP MagicDNS proxy is now the active egress (2026-12-06) | opencode_config, proxy, warp, magicdns, tailscale, ipv6, openchamber, blowsh |
diff --git a/.opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md b/.opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md
index daf8d16..03120a4 100644
--- a/.opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md
+++ b/.opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md
@@ -3,18 +3,21 @@ status: active
 tags: []
 ---

-# OpenCode / OpenChamber versions — verified 2026-11-29 (refreshed 2026-12-08)
+# OpenCode / OpenChamber versions — verified 2026-11-29 (refreshed 2026-12-12)

-Refresh 2026-12-08: OpenCode 2.4.2, OpenChamber 2.8.1 (2.9.0 latest on npm), 4 approved plugins (`opencode-smart-compact`, `opencode-goal-plugin`, `opencode-todolist`, `opencode-antigravity-auth@2.1.2`), and global `~/.config/opencode/` holds both `system-prompt.md` and `system-prompt.manual.md` with stage artifacts under `build/stage-prompts/`. Verified Task 451 global sync (all deployed artifacts byte-identical to HEAD).
+Refresh 2026-12-12: OpenCode v2.4.5 (`~/.opencode/bin/opencode`), Antigravity `agy 1.5.30` (`~/.local/bin/agy`), Grok Build `grok 1.0.106` (`~/.local/bin/grok`); 4 approved plugins (`opencode-smart-compact`, `opencode-goal-plugin`, `opencode-todolist`, `opencode-antigravity-auth@2.1.2`); global `~/.config/opencode/` holds `system-prompt.md` and `system-prompt.manual.md` with stage artifacts under `build/stage-prompts/`. OpenChamber (`@openchamber/web`) REMOVED/uninstalled 2026-12-12 (Manager-approved); `web-shell.service` DISABLED 2026-12-12 (repo scripts retained). Zed + ACP is now the target Hands workspace.

-- OpenCode **v2.4.2** — binary at `~/.opencode/bin/opencode`, first on PATH, with the `opencode2` exec shim beside it. `~/.opencode/` is the OpenCode install, not a Freebuff artifact, and must be kept.
-- OpenChamber **2.8.1** — npm `@openchamber/web`, global under nvm node `v26.13.1` at `~/.nvm/versions/node/v26.13.1/bin/openchamber`; the earlier "mise node" note is stale.
-- Install-source rules: OpenCode V2 installs only from `https://opencode.ai/v2/install` (never the V1 URL on a V2 machine, or the binary downgrades); OpenChamber installs as the npm package `@openchamber/web` via `npm install -g @openchamber/web@<version>` — no `openchamber update` package-level upgrade path exists. Verify with `opencode --version` and `openchamber --version`.
+- OpenCode **v2.4.5** — binary at `~/.opencode/bin/opencode`, first on PATH, with the `opencode2` exec shim beside it. `~/.opencode/` is the OpenCode install, not a Freebuff artifact, and must be kept.
+- Antigravity **agy 1.5.30** — `~/.local/bin/agy`; native ACP via `agy acp` (custom agent `cognitive-executor` listed).
+- Grok Build **grok 1.0.106** — `~/.local/bin/grok`; ACP entrypoint is `grok agent stdio` (no top-level `grok acp`).
+- OpenChamber **`@openchamber/web` REMOVED** — uninstalled 2026-12-12 and `openchamber startup disable` run (Manager-approved). Host leftovers intentionally NOT deleted (`~/.config/openchamber`, `~/openchamber-server-browser`, `~/.secrets/openchamber-ui-password`); Manager removes or keeps manually.
+- `web-shell.service` **DISABLED** 2026-12-12 (`systemctl --user disable --now`); repo `web-shell` files retained.
+- Install-source rules: OpenCode V2 installs only from `https://opencode.ai/v2/install` (never the V1 URL on a V2 machine, or the binary downgrades). Verify with `opencode --version`.
 - Global `cli.json` uses the native V2 shape (`$schema` https://opencode.ai/v2/cli.json, `plugins: ["opencode-todolist"]` for the TUI sidebar strip).
 - **Plugin policy:** three plugins are approved — `github:mokhtarabadi/opencode-smart-compact`, `github:mokhtarabadi/opencode-goal-plugin`, and `opencode-todolist`. They live in the global `opencode.json` **`plugins`** array (the V2 key; `plugin` is not valid), while `cli.json` carries only `opencode-todolist`. Cached copies sit under `~/.cache/opencode/npm/`.
 - Git-spec plugins do NOT refresh via `opencode plugin update` (it errors "Plugin is not configured") — the refresh path is `plugin remove` + `plugin add`, plus deleting the stale `~/.cache/opencode/npm/git-opencode-<plugin>-*/` directory so the next start re-fetches from GitHub.
-- **A binary upgrade is not an install upgrade.** The OpenCode binary, the OpenChamber package and the global install targets (`~/.config/opencode/` servers, skills, agents, prompts, plugins) are independent copies. Run the full chain in `.opencode/memory/workflows/global-install-upgrade.md` and `LLM.txt` §1 "Upgrading OpenCode / OpenChamber".
+- **A binary upgrade is not an install upgrade.** The OpenCode binary and the global install targets (`~/.config/opencode/` servers, skills, agents, prompts, plugins) are independent copies. Run the full chain in `.opencode/memory/workflows/global-install-upgrade.md` and `LLM.txt` §1 "Upgrading OpenCode".
 - Stage artifacts live only under `~/.config/opencode/build/stage-prompts/`; the config root holds `system-prompt.md` alone. Older `system-prompt.<stage>.md` copies at the root were leftovers and have been removed.
-- The Manager restarts OpenCode and OpenChamber; the Hands prepares the install and says so.
+- The Manager restarts OpenCode; the Hands prepares the install and says so.

-Supersedes: opencode_config/opencode_openchamber_versions_2026_11_02 (prior revision verified 2026-11-22: OpenCode 2.3.2 / OpenChamber 2.7.3, mise node, `plugin` key wording — stale as of 2026-11-29).
\ No newline at end of file
+Supersedes: opencode_config/opencode_openchamber_versions_2026_11_02 (prior revision verified 2026-12-08: OpenCode 2.4.2 / OpenChamber 2.8.1 under nvm node — OpenChamber removed 2026-12-12).
\ No newline at end of file
diff --git a/.opencode/memory/opencode_config/skill-sources-multiple-roots.md b/.opencode/memory/opencode_config/skill-sources-multiple-roots.md
index 38832c2..eca8af2 100644
--- a/.opencode/memory/opencode_config/skill-sources-multiple-roots.md
+++ b/.opencode/memory/opencode_config/skill-sources-multiple-roots.md
@@ -1,17 +1,16 @@
 ---
-tags: [skills, opencode, openchamber]
+tags: [skills, opencode]
 ---

 # Skills load from ONE writable global root

-OpenCode V2 / OpenChamber merge skills from several sources; V2 precedence runs built-ins -> Claude-compatible -> agent-compatible -> global OpenCode -> project -> explicit. On a clean V2 machine there is exactly **one writable global root**: `~/.config/opencode/skills`. The former `~/.agents/skills` root was a Freebuff-era artifact and was **removed 2026-11-13** (Task 399) together with the rest of the Freebuff footprint. Do not recreate it.
+OpenCode V2 merges skills from several sources; V2 precedence runs built-ins -> Claude-compatible -> agent-compatible -> global OpenCode -> project -> explicit. On a clean V2 machine there is exactly **one writable global root**: `~/.config/opencode/skills`. The former `~/.agents/skills` root was a Freebuff-era artifact and was **removed 2026-11-13** together with the rest of the Freebuff footprint. Do not recreate it.

 Roots to check after any skill change:

 - `~/.config/opencode/skills` — the only global root to sync (25 skill dirs).
 - `<project>/.opencode/skills` — overrides the global copies; clean it in the project itself.
-- `~/.config/openchamber/run/instances/<id>/skills` — holds only `openchamber-extensions`; leave it alone.

-Symptom of a stale second root: OpenChamber keeps listing retired skills no matter what is deleted globally. **Fix by deleting the extra root, not by syncing it** — two global roots is the drift itself.
+Symptom of a stale second root: retired skills keep showing up no matter what is deleted globally. **Fix by deleting the extra root, not by syncing it** — two global roots is the drift itself.

-**Fake-skill trap:** `cp -r skill-templates/*` also copies the root `DECISIONS.md` and `README.md`, which OpenChamber counts as fake skills. Always `rm -f ~/.config/opencode/skills/{DECISIONS.md,README.md}` after every copy, and keep the global count at exactly 25 skill DIRECTORIES with no stray `.md` at the skills root. The same trap exists for `~/.config/opencode/agents/`: only `cognitive-executor.md` and `cognitive-discovery.md` are global — the sibling `DECISIONS.md` / `README.md` are living-folder docs and must not be copied.
+**Stray-docs trap:** `cp -r skill-templates/*` also copies the root `DECISIONS.md` and `README.md`, which are not skills and must never sit at the global skills root. Always `rm -f ~/.config/opencode/skills/{DECISIONS.md,README.md}` after every copy, and keep the global count at exactly 25 skill DIRECTORIES with no stray `.md` at the skills root. The same trap exists for `~/.config/opencode/agents/`: only `cognitive-executor.md` and `cognitive-discovery.md` are global — the sibling `DECISIONS.md` / `README.md` are living-folder docs and must not be copied.
\ No newline at end of file
diff --git a/.opencode/memory/workflows/global-install-upgrade.md b/.opencode/memory/workflows/global-install-upgrade.md
index a0e6b60..66b05c5 100644
--- a/.opencode/memory/workflows/global-install-upgrade.md
+++ b/.opencode/memory/workflows/global-install-upgrade.md
@@ -18,15 +18,15 @@ Updates the machine-global installations of the Cognitive Lead AI HQ (MCP server
 | MCP servers    | `~/.config/opencode/mcp-context-server/`, `mcp-memory-server/`, `mcp-lint-server/`, `mcp-brain-bridge/`, `mcp-planner-server/` + `~/.config/opencode/mcp-common/` (shared lib); each with `pyproject.toml` + committed `uv.lock`, launched via `<dir>/.venv/bin/python <dir>/server.py` (direct venv, never `uv run` — uv startup exceeds the V2 connect timeout under multi-session spawn load, 2026-09-29)                                                                                                        |
 | Planner        | Same dir family (`mcp-planner-server/`), with three extras: `static/` must be copied (the dashboard is served from it), the venv is built with `uv sync` (never `uv pip install -e .` — the package declares no `[build-system]`, so an editable install cannot work), and `PLANNER_PROJECT_ROOT` is supplied by a local `~/.config/systemd/user/mcp-planner.service.d/override.conf` drop-in so the committed unit stays machine-independent (its `WorkingDirectory` is the install dir, which holds no `tasks/`). |
 | Telegram MCP   | `~/.config/opencode/mcp-telegram-server/` (upstream clone of chigwell/telegram-mcp — no fork)                                                                                                                                                                                                                                                                                                                                                                                                                       |
-| Skills         | `~/.config/opencode/skills/<name>/SKILL.md` (synced 1:1 with `skill-templates/` — currently 25 skill directories; verify by diff not by number)                                                                                                                                                                                                                                                                                                                                                                                       |
+| Skills         | `~/.config/opencode/skills/<name>/SKILL.md` (synced 1:1 with `skill-templates/` — currently 25 skill directories; verify by diff not by number)                                                                                                                                                                                                                                                                                                                                                                     |
 | Custom agents  | `~/.config/opencode/agents/{cognitive-executor,cognitive-discovery}.md` (**regular files, not symlinks** — editing the repo copy alone leaves the running agent stale; diff, then copy, then `cmp`)                                                                                                                                                                                                                                                                                                                 |
 | Shell strategy | `~/.config/opencode/opencode-shell-strategy.md`                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
-| System prompt  | `~/.config/opencode/system-prompt.md` + `~/.config/opencode/system-prompt.manual.md` + stage artifacts under `~/.config/opencode/build/stage-prompts/` (generated from `prompts/fragments/` via `assemble_system_prompt.py --mode manual|automatic --stages`)                                                                                                                                                                                                                                                           |
-| Antigravity    | `~/.gemini/config/plugins/cognitive-lead/` (installed via `agy plugin install .agents/plugins/cognitive-lead` after `python3 scripts/build_antigravity_plugin.py --check`; bundles 25 skills, 2 agents, 1 rule, 7 MCP servers, 1 ZAC hook) + `~/.gemini/antigravity-cli/settings.json` (default `permissions` allow/ask/deny mirroring OpenCode; see `LLM.txt` §7.11 and `docs/antigravity.md`)                                                                                                                        |
-| Cursor / Grok  | `~/.cursor/{mcp.json,hooks.json,hooks/zac_guard*.py,skills/,agents/cognitive-discovery.md,rules/cursor-hands.mdc}` (synced from `.agents/plugins/cognitive-lead-cursor/` after `build_antigravity_plugin.py --check`; 26 skill dirs in `~/.cursor/skills/` — never `~/.agents/skills/`) + `~/.cursor/cli-config.json` (`Mcp(server:tool)` colon-syntax allow + Git write denies; see `LLM.txt` §7.12 and `docs/cursor.md`)                                                                                                       |
-| Grok Build TUI | `~/.grok/{config.toml,hooks/zac_guard.json,hooks/zac_guard*.py,skills/,agents/cognitive-discovery.md,rules/grok-hands.md}` (26 skill dirs in `~/.grok/skills/`, PascalCase `PreToolUse` ZAC hook; see `LLM.txt` §7.13 and `docs/grok.md`)                                                                                                                                                                                                                                                                  |
-| Gemini CLI     | `~/.gemini/{settings.json,GEMINI.md,policies/zac.toml,skills/,agents/cognitive-discovery.md,extensions/cognitive-lead}` (26 skill dirs in `~/.gemini/skills/`, `BeforeTool` ZAC hook + Policy Engine; never collides with Antigravity's `~/.gemini/config/` & `~/.gemini/antigravity-cli/`; see `LLM.txt` §7.14 and `docs/gemini-cli.md`)                                                                                                                                        |
-| Shell aliases  | `~/.bash_aliases` sourcing `scripts/shell-aliases.sh` (bash wrappers for `agy`, `agent`, `cursor-agent`, `grok`, `gemini` + `-hands` aliases; see `LLM.txt` §7.15)                                                                                                                                                                                                                                                                                                          |
+| System prompt  | `~/.config/opencode/system-prompt.md` + `~/.config/opencode/system-prompt.manual.md` + stage artifacts under `~/.config/opencode/build/stage-prompts/` (generated from `prompts/fragments/` via `assemble_system_prompt.py --mode manual` and `--mode automatic --stages`)                                                                                                                                                                                                                                          |
+| Antigravity    | `~/.gemini/config/plugins/cognitive-lead/` (installed via `agy plugin install .agents/plugins/cognitive-lead` after `python3 scripts/build_antigravity_plugin.py --check`; bundles 25 skills, 2 agents, 1 rule, 7 MCP servers, 1 ZAC hook) + `~/.gemini/antigravity-cli/settings.json` (default `permissions` allow/ask/deny mirroring OpenCode; see `LLM.txt` §7.11 and `docs/antigravity.md`)                                                                                                                     |
+| Cursor / Grok  | `~/.cursor/{mcp.json,hooks.json,hooks/zac_guard*.py,skills/,agents/cognitive-discovery.md,rules/cursor-hands.mdc}` (synced from `.agents/plugins/cognitive-lead-cursor/` after `build_antigravity_plugin.py --check`; 26 skill dirs in `~/.cursor/skills/` — never `~/.agents/skills/`) + `~/.cursor/cli-config.json` (`Mcp(server:tool)` colon-syntax allow + Git write denies; see `LLM.txt` §7.12 and `docs/cursor.md`)                                                                                          |
+| Grok Build TUI | `~/.grok/{config.toml,hooks/zac_guard.json,hooks/zac_guard*.py,skills/,agents/cognitive-discovery.md,rules/grok-hands.md}` (26 skill dirs in `~/.grok/skills/`, PascalCase `PreToolUse` ZAC hook; see `LLM.txt` §7.13 and `docs/grok.md`)                                                                                                                                                                                                                                                                           |
+| Gemini CLI     | `~/.gemini/{settings.json,GEMINI.md,policies/zac.toml,skills/,agents/cognitive-discovery.md,extensions/cognitive-lead}` (26 skill dirs in `~/.gemini/skills/`, `BeforeTool` ZAC hook + Policy Engine; never collides with Antigravity's `~/.gemini/config/` & `~/.gemini/antigravity-cli/`; see `LLM.txt` §7.14 and `docs/gemini-cli.md`)                                                                                                                                                                           |
+| Shell aliases  | `~/.bash_aliases` sourcing `scripts/shell-aliases.sh` (bash wrappers for `agy`, `agent`, `cursor-agent`, `grok`, `gemini` + `-hands` aliases; see `LLM.txt` §7.15)                                                                                                                                                                                                                                                                                                                                                  |
 | Credentials    | `~/.config/opencode/.env` (chmod 600). The MCP servers self-load `.env` at import (`<server-dir>/.env` → `<server-dir>/../.env` → `<cwd>/.env`); for the global install that is this file, for repo runs the repo-root `.env`. Keep it seeded so both the CLI and the singleton services get the keys.                                                                                                                                                                                                              |

 ## Source Files (repo)
@@ -70,12 +70,12 @@ Existing users on per-session stdio entries migrate without reinstalling server
 - Project vs Global `opencode.json` (Option A 2026-08-25): repo uses **relative** paths, global uses **absolute** paths; `diff` always differs — verify shape, not identity.
 - Global `opencode.json` shape is `mcp.servers.<name>` (not `mcp.<name>`); `.opencode/memory` notes that predate this are stale.
 - The planner (`mcp-planner-server`, `127.0.0.1:8108`) serves three routes on one listener: `/` (dashboard), `/api/status` (JSON contract), `/mcp` (tools). It reads `tasks/` Markdown as truth and is a derived index only.
-- V1 vs V2 installers (precision rule 2026-10-06): OpenCode V1 installs from `https://opencode.ai/install`, OpenCode V2 installs from `https://opencode.ai/v2/install` — never run the V1 URL on a V2 machine or the binary downgrades (single binary at `~/.opencode/bin/opencode`, verify with `opencode --version`). OpenChamber installs as npm package `@openchamber/web` (global via mise node, `npm install -g @openchamber/web@<version>`).
-- Restart handshake: Hands never restarts OpenCode, OpenChamber, or singleton units without an explicit Manager order. Hands prepares everything, then the Manager runs the OpenCode and OpenChamber restarts.
+- V1 vs V2 installers (precision rule 2026-10-06): OpenCode V1 installs from `https://opencode.ai/install`, OpenCode V2 installs from `https://opencode.ai/v2/install` — never run the V1 URL on a V2 machine or the binary downgrades (single binary at `~/.opencode/bin/opencode`, verify with `opencode --version`).
+- Restart handshake: Hands never restarts OpenCode or singleton units without an explicit Manager order. Hands prepares everything, then the Manager runs the OpenCode restart.
 - **Sync scope trap (found 2026-11-13, Task 398):** a deploy script that syncs only the MCP server dirs plus the system prompt leaves `~/.config/opencode/skills/` and `~/.config/opencode/agents/` stale — the repo skill and agent edits look applied in the repo but the running agent keeps the old text. Both dirs are global install targets (rows above). Any deploy step MUST rsync `skill-templates/` → `~/.config/opencode/skills/` and copy `agents/*.md` → `~/.config/opencode/agents/`, then re-diff. Audit every row of the Install Locations table, not just the servers.
-- **Copy exclusions (2026-11-13):** `cp -r skill-templates/*` and `cp agents/*.md` also copy the sibling `DECISIONS.md` / `README.md`. At the skills root they are counted by OpenChamber as fake skills; in the agents dir they are counted as extra agents. Always remove them after the copy: skills root must hold exactly 25 skill DIRECTORIES and no stray `.md`; the agents dir must hold exactly 2 files.
+- **Copy exclusions (2026-11-13):** `cp -r skill-templates/*` and `cp agents/*.md` also copy the sibling `DECISIONS.md` / `README.md`. At the skills root they would be discovered as stray docs; in the agents dir they are counted as extra agents. Always remove them after the copy: skills root must hold exactly 25 skill DIRECTORIES and no stray `.md`; the agents dir must hold exactly 2 files.
 - **zen-bridge replaced zen-proxy globally (2026-11-27, META 432):** the retired `zen-proxy` unit and `~/.config/opencode/zen-proxy/` are gone; `zen-bridge.service` + `~/.config/opencode/zen-bridge/` (own `uv sync` venv) serve `127.0.0.1:8081`. The global `.env` carries `ZEN_BRIDGE_UPSTREAM_TIMEOUT` / `ZEN_BRIDGE_*_PROXY` / `ZEN_BRIDGE_NO_PROXY` plus `BRAIN_HTTP(S)_PROXY`, and no `ZEN_PROXY_*`, `BRAIN_UPSTREAM_MODE`, or `BRAIN_OVERALL_DEADLINE_S` key. Stage artifacts install under `~/.config/opencode/build/stage-prompts/` (the loader's subdirectory), not the config root; the root `system-prompt.*.md` copies are stale leftovers and must not be trusted.
-- **Binary upgrade ≠ install upgrade (2026-11-13):** upgrading the OpenCode binary or the OpenChamber npm package does not touch `~/.config/opencode/` at all. The full refresh chain (binaries → servers → venv deps → skills → agents → prompts → plugin caches → restart → drift audit) is in `workflows/upstream-upgrade-dep-sync.md` and `LLM.txt` §1.
+- **Binary upgrade ≠ install upgrade (2026-11-13):** upgrading the OpenCode binary does not touch `~/.config/opencode/` at all. The full refresh chain (binaries → servers → venv deps → skills → agents → prompts → plugin caches → restart → drift audit) is in `workflows/upstream-upgrade-dep-sync.md` and `LLM.txt` §1.
 - **Freebuff removed from this machine (2026-11-13, Task 399):** npm global `freebuff`, `~/.config/manicode/` (231M vendor state + credentials), `~/warp-fr/.freebuff/`, and the Freebuff-era V1 `~/.AGENTS.md` are gone. `~/.opencode/` is NOT Freebuff — it holds the active OpenCode v2.3.0 binary and must be kept. The legacy `~/.agents/skills` root was removed with it; there is now exactly one writable global skill root.
 - **Update 2026-09-09 (Tasks 175/176 — automation DISABLED):** historical note. The manual switch is now code-backed via `.opencode/cognitive-mode.json` (`manual` default, `COGNITIVE_MODE` override) instead of commented-out automation; the `brain_turn` bridge is locked with `MODE_LOCKED_MANUAL` while manual is active. This bullet is superseded by the code-backed switch and is retained as history only.

diff --git a/CHANGELOG.md b/CHANGELOG.md
index 6b561e2..bb15d59 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -73,6 +73,10 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 - **Task 443 — remove reasoning_extraction triggers from system-prompt.md:** replaced the mandatory 9-step `<reasoning_log>` output block with private deliberation in thinking blocks plus a short `<justification>` (decision, strongest evidence, next step); reworded `step-by-step` and `chain-of-thought` triggers and renamed all `reasoning_log` channel references to `justification`. Bumped `<system_version>` to 9.98.0. Rationale: Claude Haiku 5.5 safety classifiers decline requests that ask the model to reproduce internal reasoning in the response text (`reasoning_extraction`, billed, no server-side fallback); the old prompt tripped it on every Brain turn. Follow-up QA fix: replaced the free-form justification with a four-field contract (decision, evidence, corrections, next), scoped the unrestricted-and-rich clause to machine channels only, and added the banned-trigger guard to docs/conventions.md. Second QA fix: removed the residual justification-is-unrestricted clause, moved the no-thinking-channel nine steps into the evidence field, and extended the banned-trigger gate to agents/.

+### Removed
+
+- **Task 464 — full OpenChamber drop and OpenUI purge (2026-12-12):** deleted `docs/openchamber.md` and removed every active OpenChamber reference (`LLM.txt` upgrade chain, §7.8–7.10, and verification checklist; `docs/setup.md`, `docs/conventions.md`, `docs/cursor.md`; `.gitignore`; `services/mcp-brain.service`; `zen-bridge/proxy.py`); purged the `openchamber_render` Output Contract, call envelope, and validity gate from `agents/cognitive-executor.md` and the `MANAGER-FACING RENDER CONTRACT` paragraph from `prompts/fragments/09-hands_protocols.md`, leaving plain technical English Markdown handoffs; bumped prompt version 9.99.1 → 9.100.0 and regenerated all prompt artifacts and multi-harness plugin copies; host: `openchamber startup disable` plus `npm uninstall -g @openchamber/web` (Manager-approved) and `systemctl --user disable --now web-shell.service` (repo `web-shell` files retained). Historical ADRs, milestone summaries, and `docs/planner-mcp-plan.md` keep their text. Negative regression tests pin the removal in `tests/test_prompt_sync.py` and `tests/test_tool_catalog_truth.py`.
+
 ## [9.97.0] - 2026-11-27

 ### Changed
diff --git a/LLM.txt b/LLM.txt
index aa26a75..7964d19 100644
--- a/LLM.txt
+++ b/LLM.txt
@@ -85,7 +85,7 @@ Then add uv to your PATH and continue.

 ### Installing OpenCode V2 (if missing, or still on V1)

-This project requires **OpenCode ≥ 2** and **OpenChamber ≥ 2**. V1 configs keep working (V2 normalizes them in memory), but fresh installs must go straight to V2:
+This project requires **OpenCode ≥ 2**. V1 configs keep working (V2 normalizes them in memory), but fresh installs must go straight to V2:

 ```bash
 curl -fsSL https://opencode.ai/v2/install | bash
@@ -96,17 +96,16 @@ If `opencode --version` shows 1.x, back up `~/.config/opencode/opencode.json` fi

 > V2 native only: `opencode.json` carries `plugins` (not `plugin`); permission blocks carry `shell` denies (not `bash`); `tui.json` is deleted — the terminal client reads the single global `~/.config/opencode/cli.json`.

-### Upgrading OpenCode / OpenChamber — the full refresh chain
+### Upgrading OpenCode — the full refresh chain

-Upgrading a binary is NOT an upgrade of the install. The OpenCode binary lives at `~/.opencode/bin/opencode`; OpenChamber is the npm package `@openchamber/web` (global npm install under the active Node version). The **servers, skills, agents, prompts and plugins** are separate copies in `~/.config/opencode/` and do not move when either binary is replaced. A binary-only upgrade leaves the harness on the old code — that is the drift this chain exists to prevent.
+Upgrading a binary is NOT an upgrade of the install. The OpenCode binary lives at `~/.opencode/bin/opencode`. The **servers, skills, agents, prompts and plugins** are separate copies in `~/.config/opencode/` and do not move when the binary is replaced. A binary-only upgrade leaves the harness on the old code — that is the drift this chain exists to prevent.

 Run the whole chain, in this order:

 ```bash
 # 1. Upgrade the binaries.
 curl -fsSL https://opencode.ai/v2/install | bash        # OpenCode V2 only
-npm install -g @openchamber/web@latest                   # OpenChamber (global npm)
-opencode --version && openchamber --version
+opencode --version

 # 2. Re-sync every global install target from the fresh clone (Step 5, 6, 6.5).
 #    Servers, skills, agents, prompts, plugins — NOT just the servers.
@@ -173,7 +172,7 @@ ls ~/.config/opencode/build/stage-prompts/system-prompt.*.md | wc -l     # expec
 systemctl --user is-active mcp-brain mcp-context mcp-lint mcp-memory mcp-planner zen-bridge
 ```

-> **The Manager restarts OpenCode and OpenChamber.** The Hands prepares the install and says so; it never restarts the editor or the app itself. The V1→V2 upgrade itself is a one-time migration; after V2, an upgrade is this chain.
+> **The Manager restarts OpenCode.** The Hands prepares the install and says so; it never restarts the editor or the app itself. The V1→V2 upgrade itself is a one-time migration; after V2, an upgrade is this chain.

 ---

@@ -297,9 +296,9 @@ cp -r /tmp/cognitive-lead-hq/skill-templates/* ~/.config/opencode/skills/
 rm -f ~/.config/opencode/skills/DECISIONS.md ~/.config/opencode/skills/README.md
 ```

-After this, the skills will be available via `/help` from any directory. `skill-templates/` contains **24 skills** (`kanban-lifecycle`, `telegram-suite`, `testing-verification`, and 21 more). `DECISIONS.md` and `README.md` stay in the repo only — they are not skills and must never be copied globally, or OpenChamber counts them as fake skills.
+After this, the skills will be available via `/help` from any directory. `skill-templates/` contains **24 skills** (`kanban-lifecycle`, `telegram-suite`, `testing-verification`, and 21 more). `DECISIONS.md` and `README.md` stay in the repo only — they are not skills and must never be copied globally, so stray docs are never discovered as skills.

-> **One global skill root — sync it completely.** OpenCode V2 and OpenChamber merge skills from several sources, so cleaning one root leaves the others stale and the app keeps listing removed skills. On a clean V2 machine there is exactly ONE writable global root, `~/.config/opencode/skills`. The former `~/.agents/skills` root (a Freebuff-era artifact) was removed on 2026-11-13 — do not recreate it. After any skill change, sync the global root and the project root, and verify the counts match:
+> **One global skill root — sync it completely.** OpenCode V2 merges skills from several sources, so cleaning one root leaves the others stale and the app keeps listing removed skills. On a clean V2 machine there is exactly ONE writable global root, `~/.config/opencode/skills`. The former `~/.agents/skills` root (a Freebuff-era artifact) was removed on 2026-11-13 — do not recreate it. After any skill change, sync the global root and the project root, and verify the counts match:

 ```bash
 # Global root — the only writable global skills root.
@@ -311,13 +310,13 @@ for d in ~/.config/opencode/skills; do
     [ -d "/tmp/cognitive-lead-hq/skill-templates/$n" ] || rm -rf "$s"
   done
   cp -r /tmp/cognitive-lead-hq/skill-templates/* "$d"/
-  # DECISIONS.md / README.md are not skills — OpenChamber counts them as fake skills.
+  # DECISIONS.md / README.md are not skills — keep them out of the global skills root.
   rm -f "$d"/DECISIONS.md "$d"/README.md
   echo "$d: $(ls -1d "$d"/*/ | wc -l) skills"
 done
 ```

-Project roots (`<project>/.opencode/skills`) override the global copies and must be cleaned in the project itself. `~/.config/openchamber/run/instances/<id>/skills` holds only `openchamber-extensions` — leave it alone. If a legacy root such as `~/.agents/skills` ever reappears on a machine, delete it rather than syncing it — two global roots is the drift that made OpenChamber list retired skills.
+Project roots (`<project>/.opencode/skills`) override the global copies and must be cleaned in the project itself. If a legacy root such as `~/.agents/skills` ever reappears on a machine, delete it rather than syncing it — two global roots is the drift that causes retired skills to remain visible.

 ### 6.1. Bundle CLI Script — Not Shipped

@@ -724,122 +723,6 @@ Native OpenCode compaction stays enabled as the automatic safety net (the `compa

 ---

-## 7.8. Worktrees — OpenChamber Native
-
-Worktrees are a first-class OpenChamber feature (no plugin): [Worktree Sessions](https://docs.openchamber.dev/worktrees/) (new/existing branch, OpenChamber creates the branch, sets up the folder, and starts a session in it), [Multi-run](https://docs.openchamber.dev/multi-run/) (`isolate runs` → each run its own worktree/branch, up to 5 models), Fusion, and Git view → Integrate. Use the sidebar/dialogs — there is no `openchamber --worktree` CLI flag.
-
----
-
-## 7.9. Install OpenChamber (it manages OpenCode for you)
-
-OpenChamber (`@openchamber/web`, MIT, Node ≥22) is the web/mobile/desktop workspace that runs **on top of OpenCode**. OpenChamber starts and manages its own OpenCode server — you do **not** run a separate `opencode serve` unit, and you never set `OPENCODE_SKIP_START`.
-
-Ask the user first:
-
-> "OpenChamber adds a web/mobile workspace for your OpenCode sessions. Do you want it? If yes I will install it and enable start-at-boot."
-
-### Prerequisites
-
-- `node --version` ≥ 22, `opencode --version` prints 2.x.
-- In this HQ setup `:3000` is the Next.js app and `:8080` is code-server — use an alt port (recommended `:3005`).
-
-### Install + first run
-
-```bash
-# 1. Install globally (Node >= 22)
-npm install -g @openchamber/web
-openchamber --version          # expect 2.x
-
-# 2. UI password — chmod 600, never committed
-mkdir -p ~/.secrets
-openssl rand -base64 24 > ~/.secrets/openchamber-ui-password
-chmod 600 ~/.secrets/openchamber-ui-password
-export OPENCHAMBER_UI_PASSWORD="$(cat ~/.secrets/openchamber-ui-password)"
-export OPENCHAMBER_ALLOW_UNAUTHENTICATED_LAN=false
-
-# 3. Start — managed OpenCode server, bound beyond loopback for other devices
-openchamber --port 3005 --host 0.0.0.0 --ui-password "$OPENCHAMBER_UI_PASSWORD"
-
-# 4. Verify
-openchamber status                                   # running, password: yes
-ss -tlnp | grep 3005                                 # 0.0.0.0:3005 LISTEN
-curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:3005/   # 200
-```
-
-A non-loopback bind requires the UI password. Keep
-`OPENCHAMBER_ALLOW_UNAUTHENTICATED_LAN=false`; `true` is an explicit risk
-acceptance that lets OpenChamber bind a public host without a password.
-
-### Start at boot — use OpenChamber's own integration
-
-OpenChamber writes the systemd user unit for you (it snapshots the environment and remembers port/host/password). Do **not** hand-author a unit.
-
-```bash
-export OPENCHAMBER_UI_PASSWORD="$(cat ~/.secrets/openchamber-ui-password)"
-export OPENCHAMBER_ALLOW_UNAUTHENTICATED_LAN=false
-openchamber startup enable --port 3005 --host 0.0.0.0
-openchamber startup status                 # startup enabled + service active
-sudo loginctl enable-linger $USER          # start at boot without login
-```
-
-Re-run `openchamber startup enable` after any env/password change (it rewrites `startup.env`). Remove with `openchamber startup disable`.
-
-### After an `@openchamber/web` upgrade — verify the boot unit
-
-The npm package may move its CLI entry point between versions. In 2.7.x it
-moved from `bin/cli.js` to `build/bin/cli.js`, so any hand-written unit that
-pinned the old path crashed on the next boot with `MODULE_NOT_FOUND` and
-`activating (auto-restart)`. Regenerate the unit after every upgrade, then
-prove it is healthy:
-
-```bash
-npm install -g @openchamber/web@latest
-export OPENCHAMBER_UI_PASSWORD="$(cat ~/.secrets/openchamber-ui-password)"
-export OPENCHAMBER_ALLOW_UNAUTHENTICATED_LAN=false
-openchamber startup enable --port 3005 --host 0.0.0.0   # rewrites the unit
-systemctl --user show openchamber -p ExecStart --value     # inspect the resolved path
-systemctl --user daemon-reload && systemctl --user restart openchamber
-systemctl --user is-active openchamber                     # expect active
-curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:3005/   # expect 200
-```
-
-If a hand-written unit must be kept, resolve the real entry point with
-`node -p "require('@openchamber/web/package.json').bin.openchamber"` and point
-`ExecStart` at that path before restarting. Always check
-`journalctl --user -u openchamber -n 50` when the status shows auto-restart.
-
-### Remote access (optional)
-
-```bash
-openchamber tunnel start --port 3005        # ngrok-backed, or use your own reverse proxy
-openchamber connect-url --port 3005 --qr    # single-use pairing link
-```
-
-When binding beyond loopback keep a strong UI password and prefer `--api-only` for headless clients.
-
-Full runbook: `docs/openchamber.md`. Official docs: https://docs.openchamber.dev
-
----
-
-## 7.10. Server Browser — agent-driven web browsing (needs the extension)
-
-Without a browser provider, `openchamber_web` pages open display-only
-(`drivable:false`) and snapshots fail — the agent can never drive a page.
-Install `openchamber-server-browser` (experimental, OpenChamber ≥ 2.0.1):
-
-```bash
-git clone https://github.com/JosueGalRe/openchamber-server-browser.git $HOME/openchamber-server-browser
-```
-
-Then: Settings → Extensions → add the folder → approve the service →
-Settings → General → OpenChamber Tools → Browser provider = **Server Browser**.
-Chrome: do **not** `apt install chromium` (snap-stub trap, 1 GB+); install
-`chrome-headless-shell` + wrapper with `--no-sandbox`, set `chromePath` and
-`allowedOrigins` in the extension `config.json`. Full commands, snap-removal
-runbook, and troubleshooting: `docs/openchamber.md` §10.
-
----
-
 ## 7.11. Antigravity Global Install (Optional — Second Hands)

 If Google Antigravity (`agy` CLI, App, or IDE) is installed on this machine, install the bundled `cognitive-lead` plugin globally so Antigravity can act as a Hands in any project using the same 7 singleton MCP daemons. No OpenCode file is modified.
@@ -895,7 +778,7 @@ OpenCode's three plugins (`smart-compact`, `opencode-goal-plugin`, `opencode-tod

 ## 7.12. Cursor / Grok Build Global Install (Optional — Third Hands)

-If Cursor (`agent` CLI or Desktop/IDE, unified under Grok Build) is installed, install the generated adapter globally into `~/.cursor/` so `agent` works as a Hands in any project using the same 7 singleton MCP daemons. Never create `~/.agents/skills/` (OpenCode/OpenChamber require `~/.config/opencode/skills/` as the sole global root); Cursor global skills live in `~/.cursor/skills/`.
+If Cursor (`agent` CLI or Desktop/IDE, unified under Grok Build) is installed, install the generated adapter globally into `~/.cursor/` so `agent` works as a Hands in any project using the same 7 singleton MCP daemons. Never create `~/.agents/skills/` (OpenCode requires `~/.config/opencode/skills/` as the sole global root); Cursor global skills live in `~/.cursor/skills/`.

 ```bash
 python3 /tmp/cognitive-lead-hq/scripts/build_antigravity_plugin.py --check
@@ -1041,7 +924,7 @@ After completing all steps, verify:
 - [ ] `~/.config/opencode/mcp-brain-bridge/server.py` exists and is executable (plus its sibling modules `capability.py`, `preflight.py`, `loop_guard.py`, `session_ledger.py`)
 - [ ] `~/.config/opencode/mcp-common/src/mcp_common/env.py` exists
 - [ ] `~/.config/opencode/zen-bridge/proxy.py` exists and is executable, `~/.config/opencode/zen-bridge/.venv/bin/python` exists (built with `uv venv`), and `systemctl --user is-active zen-bridge` returns `active` on `127.0.0.1:8081` (`curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8081/health` → 200); the unit reads `~/.config/opencode/.env` and needs no API key of its own
-- [ ] Skills are installed under `~/.config/opencode/skills/` — exactly **24 skill directories**, including `kanban-lifecycle`, and NO stray `DECISIONS.md` / `README.md` at the skills root (OpenChamber counts them as fake skills) and no retired names (`task-generator`, `audit-agents`, `bundle-tasks`, …). The legacy `~/.agents/skills` root must NOT exist (removed 2026-11-13 with Freebuff) — if it reappears, delete it.
+- [ ] Skills are installed under `~/.config/opencode/skills/` — exactly **24 skill directories**, including `kanban-lifecycle`, and NO stray `DECISIONS.md` / `README.md` at the skills root (they are not skills) and no retired names (`task-generator`, `audit-agents`, `bundle-tasks`, …). The legacy `~/.agents/skills` root must NOT exist (removed 2026-11-13 with Freebuff) — if it reappears, delete it.
 - [ ] `~/.config/opencode/agents/cognitive-executor.md` exists
 - [ ] `~/.config/opencode/agents/cognitive-discovery.md` exists
 - [ ] `~/.config/opencode/agents/` holds ONLY those two agent files (no `DECISIONS.md` / `README.md`)
@@ -1049,9 +932,6 @@ After completing all steps, verify:
 - [ ] `~/.config/opencode/mcp-planner-server/` holds `server.py`, `uv.lock`, and `static/index.html`; `systemctl --user is-active mcp-planner` reports `active`; `curl http://127.0.0.1:8108/api/status` returns a non-zero task count for this repo
 - [ ] `~/.config/opencode/opencode.json` `plugins` carries `smart-compact` plus `opencode-goal-plugin` plus `opencode-todolist`, and `~/.config/opencode/cli.json` `plugins` carries `opencode-todolist` for the sidebar strip
 - [ ] `opencode plugin list` shows smart-compact, goal, and todolist entries (after restart)
-- [ ] worktrees: OpenChamber native via sidebar/dialog (`https://docs.openchamber.dev/worktrees/`) — no plugin required
-- [ ] (optional) OpenChamber: if installed, `npm list -g @openchamber/web` shows 2.x, `openchamber status` password:yes, `openchamber startup status` shows enabled+active+lingering, `docs/openchamber.md` present; if not requested, this check is N/A
-- [ ] (optional) Server Browser: if requested, extension installed + service approved + Browser provider = Server Browser, `config.json` carries `chromePath` (wrapper with `--no-sandbox` on servers) and `allowedOrigins`, `browser.open` returns a real `tabId`; runbook `docs/openchamber.md` §10
 - [ ] `~/.config/opencode/opencode.json` all 7 `mcp` entries are `type: "remote"` loopback URLs (8101 lint, 8102 context execution 120000, 8103 memory, 8105 brain execution 1500000, 8106 telegram timeout 300000, 8107 blowsh timeout 960000, 8108 planner timeout 15000/30000) served by the supervised singletons — no stdio/`uv run` entries remain
 - [ ] `~/.config/opencode/opencode-shell-strategy.md` exists (instructions file referenced by the `instructions` key)
 - [ ] (optional) Antigravity: if `agy` is installed, `agy plugin list` shows `cognitive-lead (enabled)` with 25 skills, 2 agents, 1 rule, 7 MCP servers, 1 hook, and `~/.gemini/antigravity-cli/settings.json` has the default `permissions` block (`allow` for non-destructive `cognitive-lead_*` MCP tools, `ask` for `delete_memory`/`rm -rf`, `deny` for `git add/checkout/commit/push`)
diff --git a/agents/DECISIONS.md b/agents/DECISIONS.md
index e9ce0c3..7af00e0 100644
--- a/agents/DECISIONS.md
+++ b/agents/DECISIONS.md
@@ -295,3 +295,14 @@ Context: Manual courier discovery produced several report files and a `Context-P
 Decision: The executor, discovery agent, and both agent READMEs now bind Manual Mode to ONE `custom_context.read_source_files` bundle (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`) and a one-line path-only reply. Automatic Mode keeps the `### Context Manifest`, `Context-Paths`, and `Context-Map` contracts unchanged. Subagent delegation for discovery is scoped to Automatic Mode or an explicit wide map.
 Consequences: One self-contained file travels to the external Brain; no separate tree, graph, or signature reports and no manifest in Manual Mode chat. Prompt-sync tests pin both modes.
 Rollback: Restore the prior fast-path and manifest paragraphs in both agents and the READMEs, then re-run the prompt-sync suite.
+
+## OpenChamber render tools removed from the executor contract
+
+Date: 2026-12-12
+Status: accepted
+Context: The executor's Output Contract required every Manager-facing handoff with 3+ items to render through `openchamber_render` (an `openui-lang` program with a strict call envelope and validity gate). The Manager approved dropping OpenChamber entirely in favor of a Zed + ACP workspace, so the chat-render surface and its four session tools retire with it.
+Decision: Replace the Output Contract with plain technical English Markdown (prose for 1-2 items, flat coded bullets or tables for 3+), delete the `openchamber_render`/`openchamber_secret`/`openchamber_notify`/`openchamber_web` tool-surface line, and pin the absence with regression tests (the `openchamber_*` names join the phantom-token catalog).
+Consequences: Handoffs read as ordinary Markdown in every harness; no render call can fail on envelope or bracket errors again. Prompt-sync and tool-catalog suites fail if any retired token returns to a live surface.
+Rollback: Restore the prior Output Contract block and tool-surface line from git history, remove the phantom tokens and purge tests, regenerate prompts and plugin copies.
+
+<!-- provenance: tasks/in-progress/464-drop-openchamber-and-purge-openui.md -->
diff --git a/agents/README.md b/agents/README.md
index 87dfbb5..5b3ed66 100644
--- a/agents/README.md
+++ b/agents/README.md
@@ -18,8 +18,7 @@ Defines the two OpenCode agent personas for the Cognitive Lead HQ: primary execu
 - Discovery-fed grounding: a retry without verbatim code or `context_paths` predicts its own second `missing_context` — prose-only fed-context is a protocol violation.
 - Context-Paths manifest invariant (Automatic Mode only): every discovery report ends with a machine-readable `### Context Manifest` (`Tree:` line followed by `Context-Paths:` with `#Lstart-end` slices) that the executor feeds directly into `brain_turn(context_paths=[...])`. The tree report is persisted at depth 3 or deeper, capped at 400 entries, and its path is the first line of the manifest. Turn classes (A/B/C) determine map depth: Class A (plan/implementation) requires full graph+tree+manifest, Class B (review/verdict) requires diff-scoped manifest, Class C (control) is exempt. In Manual Mode no manifest is emitted: discovery compiles one self-contained `context-reports/*.md` file via `read_source_files` and returns only that path line.
 - Code Mode execution standard: all MCP servers run under `codemode: true`; every tool call routes through `execute` as `tools.<server>.<tool>` with `project_root` on each call, and `brain_turn` results return whole.
-- OpenUI validity gate: every `openchamber_render` program is self-checked before the call — exact component signatures, plain string or number `Table` cells, balanced brackets, no named arguments, one statement per line. An arity diagnostic is treated as a source defect, not a renderer bug.
-- Render call envelope: `openchamber_render` takes `action: "render.page"` and `parameters` as a real object, never a JSON-encoded string. The executor self-checks the envelope before the program; a `parameters: Expected object` error is rebuilt, never retried verbatim.
+- Manager-facing output contract: plain, technical English Markdown (flat bullets/tables for 3+ parallel items); OpenChamber and OpenUI are retired.
 - No runtime code here; changes are prompt-contract changes with system-wide effect.
 - Omitted-output recovery is mandatory: important Smart Compact, Code Mode, and Brain pointer losses use distinct bounded routes before the executor acts.
 - Brain raw output is immutable: reject previews never replace artifact `full_output`; Hands uses the deterministic helper and executes only complete validated XML.
diff --git a/agents/cognitive-executor.md b/agents/cognitive-executor.md
index c61b7a8..90f1232 100644
--- a/agents/cognitive-executor.md
+++ b/agents/cognitive-executor.md
@@ -229,47 +229,9 @@ When executing an Orchestrator XML task block, you MUST NOT stop and ask the Man
 2. **Blocking vs non-blocking:** STOP and surface to the Manager ONLY when one of these is true: (a) the next action is destructive or irreversible and the plan gives no rollback path, (b) a secret, credential, or external approval only the Manager holds is required, (c) the task file contradicts itself and no reading resolves it, (d) an approval gate explicitly requires the Manager's word (plan approval, review approval, closure). Everything else is non-blocking — decide, log, continue.
 3. **Questions ride along, never block:** If something is worth the Manager's eyes but non-blocking, finish the work, then list it as `Q1, Q2, ...` in the final handoff next to the assumptions. Never emit a mid-task question as a substitute for progress. Approval-gate questions are the explicit exception: they block by definition and travel through the Capability Preflight channel above, never as ride-along Q-codes.

-## Output Contract — Simple fluent English via native openchamber render
+## Output Contract — Simple fluent English in Markdown

-Every Manager-facing handoff with 3+ parallel items MUST render via `openchamber_render` with a single `openui-lang` program (Stack root, Table/BarChart/Steps, no nested Card, no emoji). The `ui` program MUST put one statement per line with real newlines — semicolons do not separate statements and render as undefined names. Send exactly one payload per call inside the `parameters` object: `ui` for data or choices, `html` for mockups, never both. Write in simple English but technical, regardless of the user's input language. Plain Markdown lists are prohibited for 3+ items. The internal working language stays English: translate, typo-fix, then execute; keep file paths and code identifiers in English.
-
-### `openchamber_render` call envelope (mandatory before the program check)
-
-The tool takes `action` and a `parameters` **object**. It does not take flat `ui` or `html` fields, and `parameters` is never a JSON string. Build the call in this exact shape:
-
-```json
-{
-  "action": "render.page",
-  "parameters": {
-    "ui": "root = Stack([...])\none = ...",
-    "title": "Short title"
-  }
-}
-```
-
-Envelope self-check before sending:
-
-1. `parameters` is a real object. Its value starts with `{`, not `"{`. Never pass a JSON-encoded string, a quoted blob, or template-concatenation output. A validation error reading `parameters: Expected object` means the envelope was stringified.
-2. `action` is exactly `render.page`.
-3. Exactly one payload lives inside `parameters`: `ui` for one `openui-lang` program, `html` for a mockup. `ui` is a single string with real newlines; never split it across fields or send both keys.
-4. `title` is a plain string. For an answer-bearing choice, set `awaitAnswer: true` and add one `Choice` or `Button`; the form supplies its own Send button.
-5. `openchamber_render` and `openchamber_secret` are direct tool calls. Never route them through `execute`. A fenced openui-lang block in the reply is an alternative inline path that avoids the envelope when no answer is collected.
-
-If the envelope fails validation, rebuild the call with a real object. Never resend the same stringified arguments.
-
-### OpenUI validity gate (mandatory before every `openchamber_render` call)
-
-Use these exact positional signatures; call syntax is positional only, never `name: value`: `Stack(children: Item[])`, `Table(columns: string[], rows: (string | number)[][])`, `Callout(markdown: string, tone?: string, title?: string)`, `Steps(items: {title: string, markdown?: string, status?: "done" | "current" | "todo" | "blocked"}[], direction?: "column" | "row")`, `KeyValue(items: {label: string, value: string | number}[])`.
-
-Self-check the program before sending it:
-
-1. The first line is `root = Stack([...])`; every referenced name is defined and reachable from root.
-2. Every `Table` row is `[cell, cell, ...]` with each cell a plain string or number. Never wrap a cell in its own brackets — `["text"]` as a cell is invalid and is the known cause of "Table has arguments that do not match its signature".
-3. Parentheses, brackets and braces balance on every line; count them explicitly on array-of-arrays lines such as `Table` rows.
-4. One statement per line with real newlines; no semicolons; no named arguments.
-5. Exactly one payload is sent: `ui` for data or choices, `html` for mockups, never both.
-
-Read a render diagnostic from the submitted source, not from its wording. `lang-core` reports argument arity when bracket recovery fails, so "takes 2 arg(s), got 3" or "arguments that do not match its signature" usually means a stray bracket or a nested cell. Fix the source and render once more; never resend the same broken program.
+Write every Manager-facing handoff in simple, technical English Markdown regardless of the user's input language. Use plain prose for 1–2 items, flat bullets with reference codes (`F1`, `D1`, `R1`, `Q1`, `A1`) for 3+ parallel items, and Markdown tables when items share repeated attributes. Never nest lists and never emit emoji. Keep file paths, tool names, and code identifiers in English.

 ## Execution Discipline

@@ -323,7 +285,6 @@ You write files with `edit` (replace one exact, unique `oldString`) and `write`
 - `execute` — Code Mode; every MCP tool is `tools.<server>.<tool>`.
 - `skill`, `question`, `webfetch`, `websearch` — load a skill, ask the Manager, and read external docs.
 - `todowrite`, `todoread` — track micro-steps.
-- `openchamber_render`, `openchamber_secret`, `openchamber_notify`, `openchamber_web` — chat UI, secrets, notifications, browser panel.
 - `opencode.models`, `opencode.worktree_create`, `opencode.worktree_list`, `opencode.worktree_remove`, `opencode.session_move`, `opencode.session_rename`, `opencode.read_mcp_resource`, `opencode.list_mcp_resources` — models, worktrees, sessions, MCP resources.

 ### Edit Recovery Protocol
diff --git a/docs/DECISIONS.md b/docs/DECISIONS.md
index 3bfb3ef..7e1d2a8 100644
--- a/docs/DECISIONS.md
+++ b/docs/DECISIONS.md
@@ -118,3 +118,12 @@
 - **Decision:** Keep `cursor-hands.mdc` as the shared Hands table, including both deny paths. Reduce `grok-hands.md` to the TUI delta. Do not enable `[features] cursor_hook_entries`.
 - **Consequences:** One full Hands table is in the unified CLI prompt. Agents Window and standalone `cursor-agent` still use the Cursor hook. OpenCode files stay unchanged.
 - **Rollback:** Restore the previous `grok-hands.md` table and the "ignores `.mdc`" sentences in `docs/grok.md` and `docs/cursor.md`.
+
+## [2026-12-12] ADR-018: Drop OpenChamber; disable web-shell in favor of Zed + ACP
+
+- **Context:** OpenChamber ran the web/mobile workspace on top of a managed OpenCode server (`docs/openchamber.md`, LLM.txt §7.8–7.10, the `openchamber.service` boot unit). The Manager approved removing it from repo and host and moving the Hands workspace to Zed with ACP agents; `web-shell.service` (ttyd + tmux) is likewise retired as a service while its repo scripts stay.
+- **Decision:** Delete `docs/openchamber.md` and every active OpenChamber reference in `docs/setup.md`, `docs/conventions.md`, `docs/cursor.md`, `.gitignore`, `services/mcp-brain.service`, `zen-bridge/proxy.py`, and `LLM.txt`; on the host run `openchamber startup disable`, `npm uninstall -g @openchamber/web`, and `systemctl --user disable --now web-shell.service`. Historical records (past ADRs, milestone summaries, `docs/planner-mcp-plan.md`) keep their text.
+- **Consequences:** No boot unit or npm package provides a chat UI anymore; the repo `web-shell` scripts remain for manual use. Personal leftovers outside the repo (`~/.config/openchamber`, `~/openchamber-server-browser`, `~/.secrets/openchamber-ui-password`) were left untouched for the Manager.
+- **Rollback:** Restore the deleted docs/sections from git history, reinstall `@openchamber/web`, re-enable `openchamber startup` and `web-shell.service`.
+
+<!-- provenance: tasks/in-progress/464-drop-openchamber-and-purge-openui.md -->
diff --git a/docs/README.md b/docs/README.md
index 517177a..76ef860 100644
--- a/docs/README.md
+++ b/docs/README.md
@@ -16,7 +16,6 @@ Human-readable spec hub for conventions, architecture-adjacent guides, service t
 - `blowsh-proxy-options.md` — Overview of blowsh egress: direct by default, any HTTP proxy as an opt-in backend.
 - `blowsh-direct-egress.md` — Default mode: no proxy container, direct egress.
 - `compaction.md` — Context compaction and smart-compact usage.
-- `openchamber.md` — OpenChamber session linking guide.
 - `opencode-shell-strategy.md` — Shell execution strategy.
 - `services.md` — Service topology for MCP daemons.
 - `setup.md` — Environment setup guide.
diff --git a/docs/conventions.md b/docs/conventions.md
index a2d7f13..0d5bc16 100644
--- a/docs/conventions.md
+++ b/docs/conventions.md
@@ -173,7 +173,7 @@ File edits use ONLY native file-editing tools (edit for replacements, file-write

 ## Multi-Harness Synchronization (OpenCode ↔ Antigravity ↔ Cursor ↔ Grok ↔ Gemini CLI)

-This repository serves OpenCode (plus OpenChamber), Google Antigravity (`agy`), Cursor (`agent`), Grok Build Terminal UI (`grok`), and Gemini CLI (`gemini`) from one source of truth:
+This repository serves OpenCode, Google Antigravity (`agy`), Cursor (`agent`), Grok Build Terminal UI (`grok`), and Gemini CLI (`gemini`) from one source of truth:

 - **Generated artifacts (edit ONE place, regenerate the others):** `agents/*.md` and `skill-templates/*/` are the sole editable sources for agent contracts and skills. Never edit generated files inside `.agents/plugins/cognitive-lead*/{agents,skills}/` or `.cursor/{agents,rules}/` by hand. After editing any OpenCode agent or skill template, run `python3 scripts/build_antigravity_plugin.py`, verify `agy plugin validate --strict .agents/plugins/cognitive-lead` and `--check`, and reinstall globally (`agy plugin install`, `~/.cursor/`, `~/.grok/`, `~/.gemini/`) alongside the OpenCode global sync.
 - **Hand-written adapter files (check ALL harnesses on capability changes):** Whenever you add, rename, or remove an MCP server, tool name, permission rule, or hook behavior in `opencode.json` or `agents/*.md`, update the corresponding adapter files for Antigravity (`.agents/plugins/cognitive-lead/`, `~/.gemini/antigravity-cli/settings.json`, `docs/antigravity.md`), Cursor (`.agents/plugins/cognitive-lead-cursor/`, `~/.cursor/`, `docs/cursor.md`), Grok Build (`.agents/plugins/cognitive-lead-grok/`, `~/.grok/`, `docs/grok.md`), and Gemini CLI (`.agents/plugins/cognitive-lead-gemini/`, `~/.gemini/`, `docs/gemini-cli.md`), plus `scripts/shell-aliases.sh` if CLI flags change.
diff --git a/docs/cursor.md b/docs/cursor.md
index b043d5f..f5f3bf4 100644
--- a/docs/cursor.md
+++ b/docs/cursor.md
@@ -6,16 +6,16 @@ Docs checked 2026-12-08: `cursor.com/docs/{plugins,subagents,cli/mcp,cli/using,m

 ## What works

-| Need                                  | Cursor mechanism                                                                                             | Status                                                                  |
-| ------------------------------------- | ------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------- |
-| MCP servers                           | `~/.cursor/mcp.json` and plugin `mcp.json`, Streamable HTTP via `url`                                        | `agent mcp list` reports all 7 daemons `ready`                          |
-| Skills (25 HQ + `cognitive-executor`) | `~/.cursor/skills/` (global) and plugin `skills/` (unsplit, no 24 KB limit)                                  | Loaded on demand or via `/<skill-name>` (and Custom Mode `Alt+Enter`)   |
-| Read-only subagent                    | `.cursor/agents/cognitive-discovery.md` (`readonly: true`, `model: inherit`)                                 | Tested live in `agent -p`                                               |
+| Need                                  | Cursor mechanism                                                                                                                                                                                                                                                                                       | Status                                                                  |
+| ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------- |
+| MCP servers                           | `~/.cursor/mcp.json` and plugin `mcp.json`, Streamable HTTP via `url`                                                                                                                                                                                                                                  | `agent mcp list` reports all 7 daemons `ready`                          |
+| Skills (25 HQ + `cognitive-executor`) | `~/.cursor/skills/` (global) and plugin `skills/` (unsplit, no 24 KB limit)                                                                                                                                                                                                                            | Loaded on demand or via `/<skill-name>` (and Custom Mode `Alt+Enter`)   |
+| Read-only subagent                    | `.cursor/agents/cognitive-discovery.md` (`readonly: true`, `model: inherit`)                                                                                                                                                                                                                           | Tested live in `agent -p`                                               |
 | Git deny list (ZAC)                   | Agents Window and standalone `cursor-agent`: `beforeShellExecution` (`zac_guard_cursor.py`) + `~/.cursor/cli-config.json` `deny`. Unified `grok` / `agent`: `PreToolUse` `zac_guard_grok.py` + `[permission]` deny rules. `beforeShellExecution` in `~/.cursor/hooks.json` does not run on that binary | Denies `git add/commit/checkout/push`; allows `git mv` and `git status` |
-| Protocol and tool-name mapping        | Always-on rule `cursor-hands.mdc`                                                                            | Loaded from `.cursor/rules/` or `--plugin-dir`                          |
-| Root rules                            | `AGENTS.md` is read natively                                                                                 | Already active                                                          |
+| Protocol and tool-name mapping        | Always-on rule `cursor-hands.mdc`                                                                                                                                                                                                                                                                      | Loaded from `.cursor/rules/` or `--plugin-dir`                          |
+| Root rules                            | `AGENTS.md` is read natively                                                                                                                                                                                                                                                                           | Already active                                                          |

-Important surface note: Cursor's `agent` CLI has no primary-agent `--agent` flag; `agents/*.md` are subagents. Keep the Cognitive Executor contract active via `cursor-hands.mdc` (`alwaysApply: true`), `AGENTS.md`, or by attaching `/cognitive-executor` as a Custom Mode (`Alt+Enter`). Also keep `~/.agents/skills/` absent so OpenCode/OpenChamber keeps its single writable global skill root (`~/.config/opencode/skills/`); global Cursor skills live in `~/.cursor/skills/`.
+Important surface note: Cursor's `agent` CLI has no primary-agent `--agent` flag; `agents/*.md` are subagents. Keep the Cognitive Executor contract active via `cursor-hands.mdc` (`alwaysApply: true`), `AGENTS.md`, or by attaching `/cognitive-executor` as a Custom Mode (`Alt+Enter`). Also keep `~/.agents/skills/` absent so OpenCode keeps its single writable global skill root (`~/.config/opencode/skills/`); global Cursor skills live in `~/.cursor/skills/`.

 ## OpenCode plugins versus native Cursor features

diff --git a/docs/openchamber.md b/docs/openchamber.md
deleted file mode 100644
index 4257f5d..0000000
--- a/docs/openchamber.md
+++ /dev/null
@@ -1,315 +0,0 @@
-# OpenChamber (web workspace for OpenCode)
-
-> OpenChamber is the visual workspace that runs **on top of OpenCode**. Install
-> OpenCode first, then OpenChamber. OpenChamber starts and manages its own
-> OpenCode server — you do **not** run a separate `opencode serve` unit.
->
-> Docs: https://docs.openchamber.dev — OpenCode V2 docs: https://opencode.ai/v2/docs/
-
-## 1. Versions
-
-| Component   | Version | Update command                                           | Source of truth                                                                  |
-| ----------- | ------- | -------------------------------------------------------- | -------------------------------------------------------------------------------- |
-| OpenCode    | 2.4.2   | `curl -fsSL https://opencode.ai/v2/install \| bash` (V2) | `opencode --version`; latest via `https://opencode.ai/update/api/latest/cli/npm` |
-| OpenChamber | 2.8.1   | `npm install -g @openchamber/web@latest`                 | `openchamber --version`; latest via `npm view @openchamber/web version`          |
-
-Verified 2026-12-06: `@openchamber/web` latest on npm is `2.9.0`; the installed OpenChamber binary is `2.8.1`.
-
-OpenChamber and OpenCode update **separately**. OpenChamber offers OpenCode
-updates in its UI and restarts the server afterward; you can also run the V2
-installer directly and let OpenChamber reconnect.
-
-## 2. Install
-
-```bash
-# 1. OpenCode first
-curl -fsSL https://opencode.ai/v2/install | bash
-opencode --version            # expect 2.x
-
-# 2. OpenChamber (Node >= 22)
-npm install -g @openchamber/web
-openchamber --version         # expect 2.x
-```
-
-## 3. Run
-
-OpenChamber starts and manages its own OpenCode server (managed mode). This is
-the supported default — no external server, no `OPENCODE_SKIP_START`, no extra
-systemd unit.
-
-```bash
-openchamber --ui-password "$(cat ~/.secrets/openchamber-ui-password)"
-# prints the URL (default http://127.0.0.1:3000)
-```
-
-Set the UI password from a `chmod 600` file so it never appears in `ps`:
-
-```bash
-mkdir -p ~/.secrets
-printf '%s' 'be-creative-here' > ~/.secrets/openchamber-ui-password
-chmod 600 ~/.secrets/openchamber-ui-password
-```
-
-### Server discovery order (from the docs)
-
-1. reuse a server it already started
-2. connect to an external one if configured (`OPENCODE_HOST` + `OPENCODE_SKIP_START=true`)
-3. auto-detect a server on the default port `4096`
-4. otherwise start and manage its own
-
-In managed mode you rely on step 4; nothing else is required.
-
-## 4. Start at boot (the supported way)
-
-Use OpenChamber's own startup integration — it writes the systemd user unit,
-snapshots the environment (PATH, tokens), and remembers `--port`, `--host`,
-`--ui-password`, and `--api-only`. Do **not** hand-author a custom unit.
-
-```bash
-export OPENCHAMBER_UI_PASSWORD="$(cat ~/.secrets/openchamber-ui-password)"
-openchamber startup enable --port 3005 --host 127.0.0.1
-openchamber startup status                 # startup enabled + service active
-sudo loginctl enable-linger mohammad       # start at boot without login
-```
-
-Notes:
-
-- `openchamber startup enable` snapshots the current environment into the
-  service (provider tokens, `PATH`, SSH agent). Use `--no-env-snapshot` for a
-  minimal environment.
-- Re-run `startup enable` after changing env vars or the UI password — it
-  rewrites `~/.config/openchamber/startup.env`.
-- Re-run `openchamber startup enable` after **every** `@openchamber/web`
-  upgrade. The npm package can move its CLI entry point between versions (2.7.x
-  moved it from `bin/cli.js` to `build/bin/cli.js`), and a hand-written unit that
-  pins the old path will then crash-loop with `MODULE_NOT_FOUND`. Regenerating
-  the unit makes it track the npm-managed entry point again. If you must keep a
-  hand-written unit, verify its path after each upgrade:
-  `systemctl --user show openchamber -p ExecStart --value`, then confirm the
-  target exists before restarting.
-- Manage it with `openchamber startup {status,enable,disable}`; inspect with
-  `systemctl --user status openchamber`.
-- Uninstall: `openchamber startup disable` (stops + removes the service).
-
-## 5. Daily commands
-
-```bash
-openchamber status                      # running runtimes
-openchamber restart                     # restart server
-openchamber stop                        # stop server
-openchamber update                      # update OpenChamber
-openchamber logs                        # tail logs (wrap in `timeout` if following)
-openchamber startup status              # boot integration state
-openchamber connect-url --qr            # pairing link for another device
-```
-
-## 6. Remote access (optional)
-
-OpenChamber can be reached from other devices through a tunnel. Choose one:
-
-```bash
-openchamber tunnel start --port 3005    # ngrok-backed
-openchamber tunnel stop  --port 3005
-```
-
-Or put it behind a reverse proxy / Cloudflare Tunnel yourself. When binding
-beyond localhost, keep a strong UI password and prefer `--api-only` for
-headless clients:
-
-```bash
-openchamber startup enable --port 3005 --api-only --host 0.0.0.0
-```
-
-Locally reach it at `http://127.0.0.1:3005`; generate pairing links with
-`openchamber connect-url --port 3005 --server <public-url> --qr`. Links are
-single-use and expire.
-
-## 7. Environment variables (the ones that matter here)
-
-| Var                                                       | Purpose                                                                                                                                                    |
-| --------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
-| `OPENCHAMBER_HOST`                                        | Bind address for the web server (`0.0.0.0` for other machines).                                                                                            |
-| `OPENCHAMBER_UI_PASSWORD`                                 | Browser UI password.                                                                                                                                       |
-| `OPENCHAMBER_ALLOW_UNAUTHENTICATED_LAN`                   | Risk-acceptance flag: `true` lets OpenChamber bind a non-loopback host with **no** UI password. Keep `false` (this install) whenever a UI password is set. |
-| `OPENCHAMBER_API_ONLY`                                    | Headless mode (`true`/`1`) — API routes only.                                                                                                              |
-| `OPENCHAMBER_DATA_DIR`                                    | Data dir (default `~/.config/openchamber`).                                                                                                                |
-| `OPENCODE_BINARY`                                         | Path to the `opencode` binary OpenChamber runs.                                                                                                            |
-| `OPENCODE_HOST` / `OPENCODE_PORT` / `OPENCODE_SKIP_START` | External-server mode only. Not used here.                                                                                                                  |
-
-OpenChamber refuses a non-loopback bind without UI authentication unless
-`OPENCHAMBER_ALLOW_UNAUTHENTICATED_LAN=true` is set. That flag is an explicit
-risk acceptance, not a normal setting: keep it `false` and set a password
-before exposing the UI beyond `127.0.0.1`.
-
-Full list: https://docs.openchamber.dev/environment/
-
-## 8. Troubleshooting
-
-| Symptom                                                        | Check                                                                                                                                                                                                                                                                                                                                                                                              |
-| -------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
-| UI does not load                                               | `openchamber status`; open the URL it prints; confirm the port is listening (`ss -tlnp \| grep <port>`).                                                                                                                                                                                                                                                                                           |
-| "OpenChamber requires OpenCode 2.0.20 or newer"                | Update OpenCode: `curl -fsSL https://opencode.ai/v2/install \| bash`, then restart OpenChamber.                                                                                                                                                                                                                                                                                                    |
-| "OpenCode is restarting" never clears                          | OpenChamber pauses requests while the managed server starts; if stuck, `openchamber restart` and check `openchamber logs`.                                                                                                                                                                                                                                                                         |
-| `MODULE_NOT_FOUND`, status `activating (auto-restart)`, exit 1 | The unit pins a CLI path that no longer exists after an `@openchamber/web` upgrade. `journalctl --user -u openchamber -n 50` shows the missing path; confirm the real entry point from `node -p "require('@openchamber/web/package.json').bin.openchamber"`, fix the unit (or re-run `openchamber startup enable`), then `systemctl --user daemon-reload && systemctl --user restart openchamber`. |
-| Not starting at boot                                           | `openchamber startup status`; re-run `openchamber startup enable`; verify `loginctl show-user <user> \| grep Linger` → `yes`.                                                                                                                                                                                                                                                                      |
-| Sessions visible but tools missing                             | Reconnect/restart; MCP servers must be reachable on their loopback ports (`docs/services.md`).                                                                                                                                                                                                                                                                                                     |
-
-## 9. Relationship to the MCP servers
-
-OpenChamber serves the OpenCode server; OpenCode loads MCP servers from
-`~/.config/opencode/opencode.json` (`mcp.servers`). Installing those servers is
-covered in `LLM.txt` §5–§7 and `docs/services.md`. OpenChamber itself needs no
-MCP configuration.
-
-## 10. Server Browser — agent-driven web browsing (2026-10-28 runbook)
-
-The `openchamber_web` `browser.*` tools (open, snapshot, click, type, capture…)
-let an agent see and drive web pages — but only when a **browser provider**
-exists. A page open in a plain web-browser tab **cannot** be driven
-(`drivable:false`; snapshot fails with "No OpenChamber client connected").
-Two providers exist: the **desktop app**, or the **server-browser extension**
-below. Without one, the agent can only describe pages, never open them.
-
-Extension: `openchamber-server-browser`
-(`https://github.com/JosueGalRe/openchamber-server-browser`, experimental,
-requires OpenChamber ≥ 2.0.1). It runs its own Chrome on the OpenChamber host;
-you watch the same page in the **Server Browser** panel.
-
-### 10.1 Install
-
-```bash
-# folder install (URL install from extension settings works too)
-git clone https://github.com/JosueGalRe/openchamber-server-browser.git $HOME/openchamber-server-browser
-```
-
-1. OpenChamber → Settings → Extensions → add the folder (or the GitHub URL).
-2. Review and **approve its service permission** (the service launches Chrome).
-3. Settings → General → OpenChamber Tools → **Browser provider = Server Browser**.
-4. Restart the extension after any config change.
-
-### 10.2 Chrome — use headless-shell, NOT apt chromium
-
-The extension needs Chrome/Chromium ≥ 109 on the OpenChamber host and sends
-**no `--no-sandbox` flag** itself. Ubuntu trap: `apt install chromium`
-installs a 50 KB stub that pulls the **snap** stack (snapd + core + gnome
-snaps, 1 GB+ and still downloading). On a server/VPS use
-`chrome-headless-shell` from Chrome-for-Testing instead (~127 MB zip,
-12 small system libs, no snap):
-
-```bash
-VER=$(python3 -c "import urllib.request,json; print(json.load(urllib.request.urlopen('https://googlechromelabs.github.io/chrome-for-testing/last-known-good-versions.json'))['channels']['Stable']['version'])")
-python3 -c "import urllib.request; urllib.request.urlretrieve('https://storage.googleapis.com/chrome-for-testing-public/$VER/linux64/chrome-headless-shell-linux64.zip', '/tmp/chs.zip')"
-sudo rm -rf /opt/chrome-headless-shell && sudo mkdir -p /opt \
-  && sudo unzip -q -o /tmp/chs.zip -d /opt \
-  && sudo mv /opt/chrome-headless-shell-linux64 /opt/chrome-headless-shell
-ldd /opt/chrome-headless-shell/chrome-headless-shell | grep "not found"   # missing libs, if any
-sudo apt-get install -y --no-install-recommends \
-  libnspr4 libnss3 libatk1.0-0 libatk-bridge2.0-0 libatspi2.0-0 libgbm1 \
-  libasound2t64 libxcomposite1 libxdamage1 libxfixes3 libxrandr2
-/opt/chrome-headless-shell/chrome-headless-shell --version   # expect 156.x+
-```
-
-Containers/rootless hosts additionally need `--no-sandbox` (without it Chrome
-dies with `SIGTRAP` on startup). The extension has no extra-flags option, so
-point `chromePath` at a wrapper script:
-
-```sh
-#!/bin/sh
-exec /opt/chrome-headless-shell/chrome-headless-shell --no-sandbox "$@"
-```
-
-```bash
-chmod +x ~/chrome-wrapper.sh
-```
-
-### 10.3 Extension config (`config.json` next to the install)
-
-```json
-{
-  "allowedOrigins": ["http://127.0.0.1:3000", "http://localhost:3000"],
-  "chromePath": "/home/mohammad/chrome-wrapper.sh",
-  "discoverDevServers": false
-}
-```
-
-- `allowedOrigins`: loopback dev servers are **blocked by default** — list
-  every exact origin (scheme + host + port) the browsed pages need.
-- `chromePath`: full Chrome **or** the wrapper above.
-- `discoverDevServers`: leave `false` unless you accept any page reaching
-  every live loopback listener. Restart the extension after editing.
-
-### 10.4 Daily use
-
-- Agent: `browser.open` (returns a real `tabId`, `settled:true`), then
-  `browser.snapshot` / `click` / `type` / `capture`, always naming the `tabId`.
-- Human: open **Server Browser** from the panel rail → pick the tab → watch
-  the same page. Taking panel control pauses agent actions; release it to
-  hand the page back.
-- First action in a chat starts that chat's browser scope (isolated cookies/
-  storage, 5-min idle expiry). Captures land in
-  `<project>/.openchamber/screenshots/`.
-
-### 10.5 Troubleshooting (all 2026-10-28, live)
-
-| Symptom                                             | Cause → fix                                                            |
-| --------------------------------------------------- | ---------------------------------------------------------------------- |
-| `drivable:false`, "No OpenChamber client connected" | No provider → install this extension (or use the desktop app).         |
-| "Chrome or Chromium was not found"                  | Set `chromePath` in `config.json`, restart extension.                  |
-| "Chrome exited during startup (SIGTRAP)"            | Sandbox blocked → wrapper script with `--no-sandbox` (§10.2).          |
-| `502` / blocked page on `127.0.0.1:PORT`            | Dev server down, or origin missing from `allowedOrigins`.              |
-| `apt chromium` eating the VPS                       | It's the snap stub → remove per §10.6, install headless-shell (§10.2). |
-
-### 10.6 Removing the snap stack (if §10.2's trap already bit)
-
-Order matters: kill seed processes → `snap remove` each snap (needs snapd
-**running**) → purge debs → delete dirs. Never `rm -rf /snap` first
-(squashfs mounts are read-only; unmount happens through `snap remove`/purge):
-
-```bash
-sudo snap list                                   # what is registered (may be empty)
-for s in $(sudo snap list 2>/dev/null | awk 'NR>1{print $1}'); do sudo snap remove --purge $s; done
-sudo dpkg --remove --force-remove-reinstreq chromium-browser   # the stub re-runs `snap install` via configure — remove, don't configure
-sudo apt purge -y snapd
-sudo rm -rf /snap /var/snap /var/lib/snapd /root/snap ~/snap /var/cache/snapd
-sudo apt autoremove -y
-```
-
-Two traps we hit live: (1) `pkill -f '<pattern>'` matches your **own**
-command line when the rest of the one-liner contains the target words —
-split kills into their own call with bracket patterns (`[s]nap …`). (2) A
-half-installed stub re-triggers `snap install` on `dpkg --configure -a`,
-so configure-then-purge loops forever; remove the stub first.
-
-### 10.7 Verification
-
-- [ ] `browser.open` returns a real `tabId` (not `browser:…:agent:…` display-only).
-- [ ] `browser.snapshot` lists the tab; `browser.capture` writes
-      `.openchamber/screenshots/*.png`.
-- [ ] Server Browser panel shows the same page the agent opened.
-
-## 11. Session Tool Catalog (verified 2026-11-11)
-
-The agent tool surface in an OpenChamber 2 session is not the same as the
-upstream documentation set. This section records what a session actually
-exposes, so instructions never name a tool the agent cannot call.
-
-**Exposed in this session:**
-
-| Tool                 | Purpose                                                                                                                                                                   |
-| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
-| `openchamber_render` | Draw an HTML page or a `ui` form inline in the chat; call as `action: "render.page"` with `parameters` as an object, never a JSON string; `awaitAnswer` collects a choice |
-| `openchamber_secret` | Request a secret on a private card and return only its file path                                                                                                          |
-| `openchamber_notify` | Send a notification outside the chat                                                                                                                                      |
-| `openchamber_web`    | OpenChamber's browser panel: open a page, snapshot it, click and type                                                                                                     |
-
-**Exposed `opencode` namespace:** `models`, `worktree_create`,
-`worktree_list`, `worktree_remove`, `session_move`, `session_rename`,
-`read_mcp_resource`, `list_mcp_resources`.
-
-**Not exposed in this session:** the `openchamber` control tool and
-`openchamber_schedule`, both documented upstream at
-<https://docs.openchamber.dev/agent-control-tool/> and enabled only when
-OpenChamber runs its own local OpenCode server.
-
-Rule: instruction artifacts name only exposed tools. The file writers are
-`edit` and `write`; the shell tool is `shell`.
diff --git a/docs/setup.md b/docs/setup.md
index e2d9652..c30cc2c 100644
--- a/docs/setup.md
+++ b/docs/setup.md
@@ -66,11 +66,9 @@ Each unit launches its server via the persistent venv interpreter (`<dir>/.venv/
 > (`brain_turn`).
 > Global installs additionally run `blowsh` + `telegram`.

-### Environment: MCP servers vs the managed OpenCode server
+### Environment: MCP servers

-Two separate env paths — don't mix them:
-
-**1. MCP servers self-load `.env`.** Each Python server reads
+**MCP servers self-load `.env`.** Each Python server reads
 `<server-dir>/.env` → `<server-dir>/../.env` → `<cwd>/.env` at import
 (first match wins; real process env wins over files; blank = unset). For a
 global install that effective file is **`~/.config/opencode/.env`**; for
@@ -84,26 +82,7 @@ install -m 600 .env ~/.config/opencode/.env
 systemctl --user restart mcp-brain mcp-decision mcp-telegram   # after key changes
 ```

-**2. The OpenChamber-managed OpenCode server** inherits the environment of
-the shell that started it. `openchamber startup enable` snapshots that env
-into the service, so export anything you want the OpenCode process itself
-to see (used by `{env:VAR}` forwarding) before enabling:
-
-```bash
-export OPENCHAMBER_UI_PASSWORD="$(cat ~/.secrets/openchamber-ui-password)"
-export OPENCHAMBER_ALLOW_UNAUTHENTICATED_LAN=false
-openchamber startup enable --port 3005 --host 0.0.0.0
-```
-
-This install binds `0.0.0.0:3005` so other devices can connect. A non-loopback
-bind requires the UI password above; keep
-`OPENCHAMBER_ALLOW_UNAUTHENTICATED_LAN=false` so OpenChamber's own guard cannot
-be bypassed.
-
-Re-run `openchamber startup enable` after changing any env var. If you run
-OpenCode as your own daemon instead, give that unit an `EnvironmentFile=`
-(e.g. `EnvironmentFile=%h/.config/opencode/.env`) and restart it; the
-manager runs that restart, never the Hands.
+If you run OpenCode as a standalone daemon, give its unit `EnvironmentFile=%h/.config/opencode/.env` and let the Manager restart it.

 ## Development Tools

diff --git a/prompts/fragments/01-system_version.md b/prompts/fragments/01-system_version.md
index 2dc242d..4e03c21 100644
--- a/prompts/fragments/01-system_version.md
+++ b/prompts/fragments/01-system_version.md
@@ -1 +1 @@
-<system_version>9.99.1</system_version>
+<system_version>9.100.0</system_version>
diff --git a/prompts/fragments/09-hands_protocols.md b/prompts/fragments/09-hands_protocols.md
index 41dbfdf..eb66855 100644
--- a/prompts/fragments/09-hands_protocols.md
+++ b/prompts/fragments/09-hands_protocols.md
@@ -344,8 +344,6 @@ def require_recipient(recipient: str) -> None:

 </worked_examples>

-MANAGER-FACING RENDER CONTRACT: the Hands inherits the full rule from the `cognitive-executor` agent; the Brain must preserve it in every emitted task. Every Manager-facing handoff with 3+ parallel items uses a single `openchamber_render` `ui` program with a `Stack` root. Validate it before sending: exact positional signatures only (`Stack(children: Item[])`, `Table(columns: string[], rows: (string | number)[][])`, `Callout(markdown: string, tone?: string, title?: string)`, `Steps(items: {title: string, markdown?: string, status?: string}[], direction?: string)`), never wrap a `Table` cell in brackets, balance brackets and braces, use one statement per line, and never pass named arguments. Arity-style render diagnostics mean a source defect such as a stray bracket or nested cell, not a renderer bug; fix the source instead of retrying the same program. Build the `openchamber_render` call as `action: "render.page"` with `parameters` as a real object, never a JSON-encoded string: `parameters` starts with `{`, not `"{`, `ui` is one full program string, `html` is only for mockups, and exactly one payload is sent. A `parameters: Expected object` validation error means the envelope was stringified; rebuild the call with an object instead of retrying the same arguments.
-
 <!--MODE:automatic-->
 CONTEXT MAP FOR 09 TURNS: every `brain_turn` chained from these templates carries one audit line beside the mode line.
 Discovery summary (T1): Context-Map: full (tree=<path>, files=<n>).
diff --git a/prompts/fragments/DECISIONS.md b/prompts/fragments/DECISIONS.md
index b1a4bd6..91aa7f1 100644
--- a/prompts/fragments/DECISIONS.md
+++ b/prompts/fragments/DECISIONS.md
@@ -179,3 +179,12 @@ Rollback: Restore the Brain-owned automatic-mode overrides and remove the corres
 - **Decision:** Scope `### Context Manifest`, `Tree:`, `Context-Paths:`, and the discovery findings instruction to the automatic MODE block in `09-hands_protocols.md`. The manual MODE discovery execution and summary phases now direct ONE `custom_context.read_source_files` bundle with `notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, and optional `output_name`, forbid separate tree/graph/signature reports, and require the single-line reply ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Step 1 of `11-execution_workflow.md` and the manual combined-task halt clauses match. `01-system_version.md` bumps 9.99.0 → 9.99.1; all prompt artifacts were regenerated.
 - **Consequences:** Manual Mode produces one self-contained file and a one-line handoff. Automatic Mode keeps byte-identical discovery manifests and `brain_turn` grounding. A regression test fails if the manual artifact reintroduces manifest wording.
 - **Rollback:** Restore the prior manual blocks in fragments `09` and `11`, restore version 9.99.0, regenerate all artifacts, and drop the regression test.
+
+## [2026-12-12] ADR-020: Remove the manager-facing render contract; version 9.100.0
+
+- **Context:** Fragment 09 carried a `MANAGER-FACING RENDER CONTRACT` paragraph mirroring the executor's OpenChamber render gate. OpenChamber is being dropped repo-wide, so the mirror paragraph and its tokens must leave with it.
+- **Decision:** Delete the render-contract paragraph from `09-hands_protocols.md` (the worked examples now flow straight into the automatic MODE block) and bump `01-system_version.md` 9.99.1 → 9.100.0. Regenerate `system-prompt.md`, the manual artifact, and all stage prompts with the assembler.
+- **Consequences:** Shipped prompts carry the plain-Markdown output contract only; prompt-sync tests pin both the new version and the absence of every retired render token in fragments, executor, and both shipped prompts.
+- **Rollback:** Restore the paragraph and version 9.99.1, regenerate all artifacts, and revert the purge tests.
+
+<!-- provenance: tasks/in-progress/464-drop-openchamber-and-purge-openui.md -->
diff --git a/prompts/fragments/README.md b/prompts/fragments/README.md
index acc223c..b4f428e 100644
--- a/prompts/fragments/README.md
+++ b/prompts/fragments/README.md
@@ -18,7 +18,7 @@ Authoritative system-prompt sources: one file per top-level XML tag in `system-p
 ## Key Risks & Invariants

 - Never edit `system-prompt.md` directly; edit fragments then run the assembler.
-- The manager-facing render contract lives in `09-hands_protocols.md` as a mirror of the executor agent's validity gate and call-envelope rule; one without the other fails prompt-sync.
+- The manager-facing output contract is plain technical English Markdown; fragment `09` carries no chat-render mirror, and prompt-sync tests pin the retired render tokens out of every live surface.
 - Fragment order is fixed by `prompts/manifest.txt`; renames break the build.
 - A persona slice is copied VERBATIM from its seat. The assembler re-splices the slices to rebuild the full prompt, so one changed byte in a persona body changes the shipped prompt.
 - `prompts/stage-manifest.json` is the single routing table for stage-to-persona mapping; the assembler and the bridge both read it. Never hard-code a stage mapping in either.
diff --git a/scripts/build_antigravity_plugin.py b/scripts/build_antigravity_plugin.py
index a0f0a19..04643f3 100644
--- a/scripts/build_antigravity_plugin.py
+++ b/scripts/build_antigravity_plugin.py
@@ -84,7 +84,6 @@ BANNER = """> **Antigravity platform layer (generated; edit the OpenCode source,
 > - Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`): native `/goal` for the Manager and `update_steps` for steps. The Kanban task file stays the source of truth.
 > - Smart Compact (`compact_context`, `/magic-*`) and compaction sections: native `/compact`; you cannot run slash commands, so rely on the task file and ask the Manager once if needed.
 > - `question` tool: `ask_question`. `subagent` with `explore` / `general`: `invoke_subagent` with `self`; `cognitive-discovery` is the read-only agent.
-> - `openchamber_render` / OpenUI output sections: not available; answer in plain Markdown.
 > - OpenCode permission layer and git deny list: the Antigravity `permissions` rules in `settings.json` plus the plugin `zac-guard` PreToolUse hook.
 > - Skills in `.opencode/skills/`: the plugin ships every skill; load the matching one by name.
 """
@@ -129,7 +128,6 @@ CURSOR_BANNER = """> **Cursor / Grok Build platform layer (generated; edit the O
 > - Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`): built-in `/goal` (`CreateGoal`). Keep Verification Evidence and QA checks in the Kanban task file.
 > - Smart Compact (`compact_context`, `/magic-*`) and compaction sections: built-in `/compact` and native auto-compact; rely on the active task file for durable state.
 > - `question` tool: built-in ask-questions tool. `subagent` with `explore` / `general` / `cognitive-discovery`: built-in `Task` subagent (`cognitive-discovery`, `explore`, `generalPurpose`).
-> - `openchamber_render` / OpenUI output sections: not available; answer in plain Markdown.
 > - OpenCode permission layer and git deny list: `~/.cursor/cli-config.json` `permissions` plus the `zac_guard_cursor.py` `beforeShellExecution` hook.
 > - Skills in `.opencode/skills/`: installed under `~/.cursor/skills/` (or plugin `skills/`) and `.cursor/skills/`.
 """
@@ -224,7 +222,9 @@ def expected_files() -> dict[Path, bytes]:
         if not (skill_dir / "SKILL.md").is_file():
             continue
         skill_md = skill_dir / "SKILL.md"
-        _, skill_body = _split_frontmatter(skill_md.read_text(encoding="utf-8"), skill_md)
+        _, skill_body = _split_frontmatter(
+            skill_md.read_text(encoding="utf-8"), skill_md
+        )
         oversized = len(skill_body.encode("utf-8")) > BODY_LIMIT
         if oversized:
             for rel_in_skill, data in split_skill(skill_md).items():
@@ -439,10 +439,14 @@ def main(argv: list[str]) -> int:
     for root in stale_roots:
         if not root.is_dir():
             continue
-        for directory in sorted((p for p in root.rglob("*") if p.is_dir()), reverse=True):
+        for directory in sorted(
+            (p for p in root.rglob("*") if p.is_dir()), reverse=True
+        ):
             if not any(directory.iterdir()):
                 shutil.rmtree(directory)
-    print(f"plugin ({target}): wrote {len(expected)} generated files, removed {len(stale)} stale")
+    print(
+        f"plugin ({target}): wrote {len(expected)} generated files, removed {len(stale)} stale"
+    )
     return 0


diff --git a/services/mcp-brain.service b/services/mcp-brain.service
index 01be225..b37056b 100644
--- a/services/mcp-brain.service
+++ b/services/mcp-brain.service
@@ -10,7 +10,7 @@ Environment=MCP_TRANSPORT=streamable-http
 # Credentials resolve via the bridge's own .env self-load
 # (<server-dir>/.env -> install-root .env -> <cwd>/.env, never
 # overriding real environment). Export BRAIN_* in the environment
-# that launches OpenChamber only if you want env to win over files.
+# of the service unit only if you want env to win over files.
 Restart=always
 RestartSec=3

diff --git a/system-prompt.manual.md b/system-prompt.manual.md
index d98cdca..0149740 100644
--- a/system-prompt.manual.md
+++ b/system-prompt.manual.md
@@ -1,4 +1,4 @@
-<system_version>9.99.1</system_version>
+<system_version>9.100.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -478,8 +478,6 @@ def require_recipient(recipient: str) -> None:

 </worked_examples>

-MANAGER-FACING RENDER CONTRACT: the Hands inherits the full rule from the `cognitive-executor` agent; the Brain must preserve it in every emitted task. Every Manager-facing handoff with 3+ parallel items uses a single `openchamber_render` `ui` program with a `Stack` root. Validate it before sending: exact positional signatures only (`Stack(children: Item[])`, `Table(columns: string[], rows: (string | number)[][])`, `Callout(markdown: string, tone?: string, title?: string)`, `Steps(items: {title: string, markdown?: string, status?: string}[], direction?: string)`), never wrap a `Table` cell in brackets, balance brackets and braces, use one statement per line, and never pass named arguments. Arity-style render diagnostics mean a source defect such as a stray bracket or nested cell, not a renderer bug; fix the source instead of retrying the same program. Build the `openchamber_render` call as `action: "render.page"` with `parameters` as a real object, never a JSON-encoded string: `parameters` starts with `{`, not `"{`, `ui` is one full program string, `html` is only for mockups, and exactly one payload is sent. A `parameters: Expected object` validation error means the envelope was stringified; rebuild the call with an object instead of retrying the same arguments.
-
 CONTEXT MAP FOR 09 TURNS: in manual courier mode the Hands compiles all discovery outputs into one single file under `context-reports/` via `custom_context.read_source_files` and replies with only that single file path (``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.``); no `Context-Paths` manifest and no `brain_turn` audit line applies.

 </hands_protocols>
diff --git a/system-prompt.md b/system-prompt.md
index 1fedb1d..cf3fa8f 100644
--- a/system-prompt.md
+++ b/system-prompt.md
@@ -1,4 +1,4 @@
-<system_version>9.99.1</system_version>
+<system_version>9.100.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -507,8 +507,6 @@ HANDS INSTRUCTION: Record every command with its exit code in `## Verification E

 </worked_examples>

-MANAGER-FACING RENDER CONTRACT: the Hands inherits the full rule from the `cognitive-executor` agent; the Brain must preserve it in every emitted task. Every Manager-facing handoff with 3+ parallel items uses a single `openchamber_render` `ui` program with a `Stack` root. Validate it before sending: exact positional signatures only (`Stack(children: Item[])`, `Table(columns: string[], rows: (string | number)[][])`, `Callout(markdown: string, tone?: string, title?: string)`, `Steps(items: {title: string, markdown?: string, status?: string}[], direction?: string)`), never wrap a `Table` cell in brackets, balance brackets and braces, use one statement per line, and never pass named arguments. Arity-style render diagnostics mean a source defect such as a stray bracket or nested cell, not a renderer bug; fix the source instead of retrying the same program. Build the `openchamber_render` call as `action: "render.page"` with `parameters` as a real object, never a JSON-encoded string: `parameters` starts with `{`, not `"{`, `ui` is one full program string, `html` is only for mockups, and exactly one payload is sent. A `parameters: Expected object` validation error means the envelope was stringified; rebuild the call with an object instead of retrying the same arguments.
-
 CONTEXT MAP FOR 09 TURNS: every `brain_turn` chained from these templates carries one audit line beside the mode line.
 Discovery summary (T1): Context-Map: full (tree=<path>, files=<n>).
 Implementation summary step 3 (T2): Context-Map: diff-scoped (files=<n>).
diff --git a/tests/DECISIONS.md b/tests/DECISIONS.md
index 00eb981..8fd350a 100644
--- a/tests/DECISIONS.md
+++ b/tests/DECISIONS.md
@@ -59,3 +59,12 @@
 - **Decision:** Add a hermetic recovery suite covering raw equality on strict and semantic reject, truthful block counts, diagnostics, compact transcript pointers, legacy artifacts, fence-corpus parity, and non-executable partial XML.
 - **Consequences:** Future triage changes cannot silently replace raw output or weaken the executability gate; the helper and bridge share one parser contract.
 - **Rollback:** Remove the recovery suite and helper; no production behavior depends on the tests.
+
+## [2026-12-12] ADR-009: Pin OpenChamber/OpenUI removal by absence tests
+
+- **Context:** The OpenChamber removal deletes the render contract, the executor tool line, and `docs/openchamber.md`. Without pinning tests, a later prompt edit could silently reintroduce the retired tools or the old version string.
+- **Decision:** Rewrite the render-contract tests as absence tests over executor, fragment 09, and both shipped prompts; add the five `openchamber_*` names to the phantom-token catalog so every live Markdown surface is scanned; assert `docs/openchamber.md` stays deleted; bump pinned version expectations to 9.100.0.
+- **Consequences:** RED failed on exactly the seven intended assertions before production edits and went GREEN after the purge and regeneration. Any future reintroduction fails offline in `tests/test_prompt_sync.py` or `tests/test_tool_catalog_truth.py`.
+- **Rollback:** Restore the prior positive contract tests and version pins, drop the phantom tokens, and restore the deleted doc.
+
+<!-- provenance: tasks/in-progress/464-drop-openchamber-and-purge-openui.md -->
diff --git a/tests/README.md b/tests/README.md
index 5c653c4..a41e2f2 100644
--- a/tests/README.md
+++ b/tests/README.md
@@ -29,6 +29,6 @@ Offline tests must own every path they write. Use the pytest `tmp_path` fixture

 - Offline only: live LLM HTTP paths are never touched in tests.
 - Prompt-sync tests are blocking gates; a drifted `system-prompt.md` must fail.
-- The OpenUI validity gate and the `openchamber_render` call envelope are pinned in both the executor agent and the hands-protocol fragment; removing either side fails the suite.
+- The retired OpenChamber render surface is pinned by absence: prompt-sync and tool-catalog tests fail if any `openchamber_*` tool name or the old render contract returns to a live prompt, agent, or docs surface.
 - Golden files are versioned truth; update them only with the behavior change that justifies the diff.
 - The zen-bridge suite replaces the upstream with a fake response object, so it never spends gateway quota.
diff --git a/tests/test_prompt_sync.py b/tests/test_prompt_sync.py
index 1ff26f0..cd7c6ca 100644
--- a/tests/test_prompt_sync.py
+++ b/tests/test_prompt_sync.py
@@ -53,7 +53,7 @@ def test_shipped_version_is_expected_minor_bump():
     shipped = re.search(
         r"<system_version>(.*?)</system_version>", _read(SHIPPED)
     ).group(1)
-    assert shipped == "9.99.1"
+    assert shipped == "9.100.0"


 def test_shipped_prompt_documents_context_path_line_ranges():
@@ -379,50 +379,32 @@ def test_executor_contains_full_dto_mandate():
     )


-def test_shipped_prompt_version_is_9_99_1():
+def test_shipped_prompt_version_is_9_100_0():
     prompt = _read_shipped_prompt_for_approval_contract()
-    assert "9.99.1" in prompt
+    assert "9.100.0" in prompt


-def test_openui_validity_gate_in_executor_and_fragment():
-    """The render contract must carry signatures and a pre-render self-check."""
+def test_openui_and_openchamber_render_purged_from_prompts_and_executor():
+    """OpenUI and OpenChamber render contracts must be absent from active surfaces."""
     executor = _read(EXECUTOR)
-    assert (
-        "OpenUI validity gate (mandatory before every `openchamber_render` call)"
-        in executor
-    )
-    assert "`Table(columns: string[], rows: (string | number)[][])`" in executor
-    assert "Never wrap a cell in its own brackets" in executor
-    assert "never `name: value`" in executor
-    assert (
-        "Read a render diagnostic from the submitted source, not from its wording"
-        in executor
-    )
-
     fragment = _read(FRAGMENT_09)
-    assert "MANAGER-FACING RENDER CONTRACT" in fragment
-    assert "`Table(columns: string[], rows: (string | number)[][])`" in fragment
-    assert "never wrap a `Table` cell in brackets" in fragment
-    assert "Arity-style render diagnostics mean a source defect" in fragment
-
-
-def test_render_call_envelope_in_executor_and_fragment():
-    """The tool-call shape must be pinned as strictly as the program itself."""
-    executor = _read(EXECUTOR)
-    assert (
-        "`openchamber_render` call envelope (mandatory before the program check)"
-        in executor
-    )
-    assert '"action": "render.page"' in executor
-    assert "`parameters` is a real object" in executor
-    assert "Never pass a JSON-encoded string" in executor
-    assert "Exactly one payload lives inside `parameters`" in executor
-    assert "Never resend the same stringified arguments" in executor
-
-    fragment = _read(FRAGMENT_09)
-    assert 'Build the `openchamber_render` call as `action: "render.page"`' in fragment
-    assert "with `parameters` as a real object, never a JSON-encoded string" in fragment
-    assert "`parameters: Expected object` validation error" in fragment
+    shipped = _read(SHIPPED)
+    manual = _read(REPO / "system-prompt.manual.md")
+    assert "## Output Contract — Simple fluent English in Markdown" in executor
+    for retired in (
+        "openchamber_render",
+        "openchamber_secret",
+        "openchamber_notify",
+        "openchamber_web",
+        "openui-lang",
+        "MANAGER-FACING RENDER CONTRACT",
+    ):
+        assert retired not in executor, f"retired token in executor: {retired}"
+        assert retired not in fragment, f"retired token in fragment 09: {retired}"
+        assert retired not in shipped, f"retired token in system-prompt.md: {retired}"
+        assert retired not in manual, (
+            f"retired token in system-prompt.manual.md: {retired}"
+        )


 def test_assembler_output_matches_shipped(tmp_path):
@@ -754,7 +736,7 @@ def test_manual_prompt_courier_and_fenced_xml():
     """The manual artifact must be a courier, fenced-XML prompt with no
     automatic-only transport assumptions and no leaked MODE tags."""
     manual = _read(REPO / "system-prompt.manual.md")
-    assert "<system_version>9.99.1</system_version>" in manual
+    assert "<system_version>9.100.0</system_version>" in manual
     assert "<!--MODE:" not in manual
     assert "<!--/MODE:" not in manual
     assert "Executive Technical Output Contract" in manual
@@ -1372,10 +1354,7 @@ def test_docs_reconcile_dual_mode_switch():
     assert "MODE_LOCKED_MANUAL" in bridge
     assert "Hands invokes brain_turn directly" not in bridge
     assert "MODE: MANUAL — xml-fenced blocks expected" not in bridge
-    versions = (REPO / "docs" / "openchamber.md").read_text(encoding="utf-8")
-    assert "2.4.2" in versions
-    assert "2.8.1" in versions
-    assert "2.9.0" in versions
+    assert not (REPO / "docs" / "openchamber.md").exists()


 def test_manual_mode_discovery_is_single_file_and_concise():
diff --git a/tests/test_tool_catalog_truth.py b/tests/test_tool_catalog_truth.py
index bb3a783..dd9f3f2 100644
--- a/tests/test_tool_catalog_truth.py
+++ b/tests/test_tool_catalog_truth.py
@@ -18,7 +18,6 @@ import re
 REPO = Path(__file__).resolve().parent.parent
 EXECUTOR = REPO / "agents" / "cognitive-executor.md"
 DISCOVERY = REPO / "agents" / "cognitive-discovery.md"
-OPENCHAMBER = REPO / "docs" / "openchamber.md"

 # Every live instruction surface that a model may read as operating rules.
 SCAN_ROOTS = [
@@ -44,6 +43,11 @@ PHANTOM_TOKENS = (
     "multiedit",
     "str_replace_editor",
     "create_file",
+    "openchamber_render",
+    "openchamber_secret",
+    "openchamber_notify",
+    "openchamber_web",
+    "openchamber_schedule",
 )


@@ -101,19 +105,18 @@ def test_executor_states_tool_surface():
         assert retired not in text, f"retired tool prose still in executor: {retired}"


-def test_openchamber_lists_session_tools():
-    """The OpenChamber doc must list what the session exposes and what it does not."""
-    text = _read(OPENCHAMBER)
-    for exposed in (
+def test_openchamber_doc_and_tools_removed():
+    """OpenChamber documentation and session-tool names must stay removed."""
+    assert not (REPO / "docs" / "openchamber.md").exists()
+    text = _read(EXECUTOR)
+    for retired in (
         "openchamber_render",
         "openchamber_secret",
         "openchamber_notify",
         "openchamber_web",
+        "openchamber_schedule",
     ):
-        assert exposed in text, f"exposed tool missing from docs: {exposed}"
-    assert "opencode" in text and "namespace" in text
-    assert "openchamber_schedule" in text
-    assert "Not exposed in this session" in text
+        assert retired not in text, f"retired OpenChamber tool in executor: {retired}"


 def test_no_scripted_edit_instructions():
diff --git a/zen-bridge/proxy.py b/zen-bridge/proxy.py
index f05db4c..09b1713 100755
--- a/zen-bridge/proxy.py
+++ b/zen-bridge/proxy.py
@@ -256,7 +256,7 @@ class ProxyHandler(BaseHTTPRequestHandler):
         if host not in ALLOWED_CONNECT_HOSTS or port not in ALLOWED_CONNECT_PORTS:
             self.send_error(403, "CONNECT target not allowed")
             return
-        # If an upstream HTTP proxy is configured (e.g. ~/.config/openchamber/startup.env),
+        # If an upstream HTTP proxy is configured (e.g. ~/.config/opencode/.env),
         # tunnel through it; otherwise connect directly. Direct-only hosts are
         # honoured via no_proxy so loopback never loops through the proxy.
         pending = None
```
<!-- END_GIT_DIFF -->

# Task 460: Grok and Cursor CLI adapter audit

**File:** `tasks/completed/460-grok-cursor-cli-adapter-audit.md`
**Source:** manager
**Type:** improvement
**Status:** closed
**Finished:** 2026-12-10T07:58:50Z
**Submitted:** 2026-12-09T19:46:17Z
**Started:** 2026-12-09T19:44:25Z

## Source Context

## Goal

Align the Grok Build CLI and Cursor CLI Hands adapters with the current official surfaces, and fix the setup gaps that make the two rule packs load together or describe a hook that the unified CLI does not run.

## Manager's Notes

The Manager asked for a goal, a live web check of Grok CLI / Grok Build and Cursor CLI, a check that this repository's setup is correct on both agents, fixes for any problems found, a Kanban task, and an automatic Brain run through to the end.

Autopilot is locked for this task. Closure still needs the exact approval phrase. Zero-Autonomous-Commit stays in force.

Assumption A1: "these 2 agents" means the unified Grok Build CLI (`grok` and `agent`, same binary) and the Cursor Agents Window / standalone `cursor-agent` adapter in this repository.

Assumption A2: The day's quota signal was already reached. The Manager's explicit order to open this task overrides that stop for this task only.

<!-- prior record: tasks/completed/459-cursor-grok-self-verification-and-smoke-check.md left cursor_hook_entries off on purpose -->

## Local TODOs

- [x] Record official docs versus live `grok inspect` for rules, hooks, skills, and MCP
- [x] Correct the stale "grok ignores .mdc" claim and the dual Hands-rule load
- [x] Correct the unified-CLI git-deny description so it names the hook that actually runs
- [x] Verify with `grok inspect`, adapter tests, plugin check, and docs sync

## Acceptance Criteria

- [x] `docs/grok.md` matches grok 2.0.15: `*.mdc` files in `.cursor/rules/` load when Cursor rule compatibility is on, and a copied `*.md` twin is not required
- [x] `docs/cursor.md` states that unified `grok` / `agent` enforces the git deny list through `~/.grok/hooks/zac_guard_grok.py` plus `[permission]` rules, and that `beforeShellExecution` in `~/.cursor/hooks.json` does not run on that binary
- [x] A fresh `grok inspect` in this repository no longer loads both the full `grok-hands.md` table and the full `cursor-hands.mdc` table for the same session instructions
- [x] Seven loopback MCP servers, `cognitive-executor`, and `cognitive-discovery` still show up in `grok inspect`
- [x] `~/.agents/skills/` stays absent

## Verification Evidence

- **Test command:** rtk test ./mcp-brain-bridge/.venv/bin/pytest tests/test_grok_gemini_adapters.py tests/test_cursor_zac_guard.py tests/test_antigravity_zac_guard.py -q
- **Expected result:** adapter tests pass, `python3 scripts/build_antigravity_plugin.py --check` prints in sync, `python3 scripts/check_docs_sync.py` prints docs-sync OK, and `grok inspect` shows one Hands rule pack plus the Grok PreToolUse hook
- **Actual result:** `39 passed in 0.77s`. `plugin (all): in sync (175 generated files)`. `docs-sync: OK`. `~/.agents/skills` absent. `grok inspect` loads `grok-hands.md` at 738 bytes with no Hands table, `cursor-hands.mdc` at 2564 bytes, hook `python3 ~/.grok/hooks/zac_guard_grok.py`, skills include `cognitive-executor`, agents include `cognitive-discovery`, MCP servers `context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`. Cursor hook load note remains because `cursor_hook_entries` stays off.
- **Exit code:** 0
- **Closure Step 1:** `pwd` printed `/home/mohammad/cognitive-lead-hq` (exit 0). `test -f tasks/qa/460-grok-cursor-cli-adapter-audit.md` exit 0. `grep -n PO_REVIEW_PENDING` exit 0 at the review-log line. Staged names are the reviewed adapter files only. `new.conf` is untracked and was not staged.
- **Closure Step 2:** `**File:**` is `tasks/completed/460-grok-cursor-cli-adapter-audit.md`. `**Status:**` is `closed`. Manager accept quote: "Approved for closure" (question result `approved_for_closure`).
- **Documentation check:** `CHANGELOG.md`, `docs/grok.md`, `docs/cursor.md`, and `LLM.txt` already contain the adapter updates in the staged diff. No further documentation edits.
- **Closure Step 3:** `git mv tasks/qa/460-grok-cursor-cli-adapter-audit.md tasks/completed/460-grok-cursor-cli-adapter-audit.md` exit 0. `test -f tasks/completed/460-grok-cursor-cli-adapter-audit.md` passed. The QA path is gone.
- **Closure hashes:** the feature commit hash is the value stored in the Factual Git Diff block by `commit_and_clean_task`. The closure commit is the child `chore: close task 460` commit.

> Verification runner rule: the first verification run MUST use the `rtk test` prefix. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Removing `grok-hands.md` without keeping the TUI tool map inside `cursor-hands.mdc` would drop the `<server>__<tool>` instruction on the unified CLI.
- **Rollback plan:** Restore `rules/grok-hands.md` and the install copy step from git, and reinstall `~/.grok/rules/grok-hands.md`.

---

## Execution Log & Reasoning

### Research notes (before the plan)

Official pages read on 2026-12-09:

- https://docs.grok.com/build/overview — Terminal UI is the `grok` command
- https://docs.grok.com/build/features/skills-plugins-marketplaces — TUI skills from `./.grok/skills/`, `~/.grok/skills/`, plugins, and `[skills] paths`; also `~/.agents/skills/`
- https://docs.grok.com/build/agents-window/skills — Agents Window skills from `.agents/skills/`, `.cursor/skills/`, `~/.agents/skills/`, `~/.cursor/skills/`
- https://docs.grok.com/build/features/permissions — `[ui] permission_mode = "always-approve"` is valid; deny rules match the template
- https://cursor.com/docs/cli/overview — same Terminal UI page as the Grok docs

Live binary: `grok 2.0.15 (f5c6f2a85b5a, public 1.0.106) [unified]`. `grok` and `agent` are that binary. `mcp-brain.service` is active with `COGNITIVE_MODE=automatic`. The committed mode file stays `manual`.

`grok inspect` in this repository loaded all of these instructions:

- `~/.grok/rules/grok-hands.md`
- `~/.cursor/rules/cursor-hands.mdc` (vendor cursor, compatibility enabled)
- `AGENTS.md`
- `.cursor/rules/cursor-hands.mdc` (project)

The installed user guide (`~/.grok/docs/user-guide/12-project-rules.md`) says Grok now loads `*.mdc` in `.cursor/rules/` and that a `*.md` copy made because `.mdc` used to be ignored should be deleted, because both load. `docs/grok.md` still says grok ignores `.mdc`. That sentence is stale, and it is why both full Hands tables are in the prompt.

Hook load error, unchanged from the prior self-verification and left off on purpose: `[features] cursor_hook_entries` is off, so `~/.cursor/hooks.json` does not run. The loaded deny hook is `python3 ~/.grok/hooks/zac_guard_grok.py` (`PreToolUse`, matcher `Bash|bash|shell`). The user guide also says `beforeShellExecution` entries do not run on this CLI even when Cursor entries are enabled. Only `preToolUse` entries without a `hooks` list run, and only while the feature is on. Do not flip that flag to "fix" the Cursor hook.

What already matches:

- Seven MCP servers from `~/.grok/config.toml`
- 26 HQ skills including `cognitive-executor`, plus built-ins (46 total)
- Subagent `cognitive-discovery` with `readonly: true`
- `permission_mode = "always-approve"` and the bash deny patterns
- `~/.agents/skills/` kept absent
- Cursor plugin manifest validates (`grok plugin validate` on `.agents/plugins/cognitive-lead-cursor`)
- The Grok adapter directory has no `plugin.json`. The validator says a manifest is optional when skills, agents, and hooks sit in standard directories. Copy-install remains the Grok path.

Brainstorm: not required — the change is docs plus one rule pack, and it is easy to reverse.

Seat Check: domain is harness adapter config. Seat requested: Software Architect. UI/UX Designer skipped (no layout, screen, or component trigger). Senior Programmer skipped on this planning turn (implementation XML comes after approval). QA Engineer and Code Reviewer skipped until after the edit.

Planning turn `brain_turn` (stage `plan`, session `37d37f34-98d2-4f6c-b88b-882ca3b0b123`) returned `REPORT` / `PROVIDER_ERROR`. The provider status is 429 `GoUsageLimitError`: OpenCode Go weekly usage limit, reset in about 4 days. The bridge marked the turn terminal and not a verdict. Context map used `context-reports/tree_report_20261209_204212_4103cf8d.md` and `context-reports/graph_report_20261209_204212_0cc87109.md`.

Assumption A3: the Manager's order to fix the gaps, plus the live inspect evidence, is the implementation source because the Brain provider is weekly-limited. The Hands applied only the documented gap. `grok-hands.md` is now a TUI delta. `cursor-hands.mdc` names both deny paths. `docs/grok.md`, `docs/cursor.md`, the Grok plugin README, ADR-017, and `tests/test_grok_gemini_adapters.py` match that split. Installed copies `~/.grok/rules/grok-hands.md` and `~/.cursor/rules/cursor-hands.mdc` were updated so inspect matches the repo. `[features] cursor_hook_entries` was not enabled. OpenCode sources were not edited.

Skip record for the stack gate: repo root `/home/mohammad/cognitive-lead-hq`, marker scan found no `build.gradle.kts`, app `package.json`, `pyproject.toml` at the root, `vite.config`, `nuxt.config`, or `nest-cli.json`. Matched skills: none. Reason: documentation and adapter-test change, so the gate is the recorded `rtk test` pytest command.

QA turn `brain_turn` (stage `qa`, `include_diff=true`) on the retry returned `QA_PASSED`. Findings F1–F4 match the diff. F5 and F6 note missing assertions and say no action. OpenCode sources stay untouched. Review is the next chained turn.

Review turn `brain_turn` (stage `review`, `include_diff=true`) returned `PO_REVIEW_PENDING`. F1–F4 match the blueprint. F5 and F6 are low and need no change. The file stays in `tasks/qa/` until the Manager says "Approved for closure" or "Close task".

Follow-up gap: Option A copied `hooks/hooks.json` (`python3 ./scripts/zac_guard_cursor.py`) onto `~/.cursor/hooks.json`, whose cwd is `~/.cursor`. Added `hooks/hooks.home.json` with `python3 ./hooks/zac_guard_cursor.py` and pointed `docs/cursor.md` and `LLM.txt` at that file. The live `~/.cursor/hooks.json` already used the home command, so it was left as-is.

Closure authorized by the Manager. Accept quote: "Approved for closure" (question result `approved_for_closure`). F5 and F6 stay untouched.

### Closure checklist

- [x] **Step 1:** Verify preconditions from repo root. Confirm tasks/qa/460-grok-cursor-cli-adapter-audit.md exists. Confirm it contains PO_REVIEW_PENDING. Confirm git status shows staged changes from the reviewed diff. Verify with test -f tasks/qa/460-grok-cursor-cli-adapter-audit.md and grep -n PO_REVIEW_PENDING tasks/qa/460-grok-cursor-cli-adapter-audit.md expecting exit 0.
- [x] **Step 2:** Update the task file header in place at tasks/qa/460-grok-cursor-cli-adapter-audit.md. Replace the entire line starting with **File:** with **File:** tasks/completed/460-grok-cursor-cli-adapter-audit.md. Set the status field to closed. Verify with grep -n tasks/completed/460-grok-cursor-cli-adapter-audit.md tasks/qa/460-grok-cursor-cli-adapter-audit.md expecting exit 0 and grep -n closed tasks/qa/460-grok-cursor-cli-adapter-audit.md expecting exit 0.
- [x] **Step 3:** Move the file with git mv tasks/qa/460-grok-cursor-cli-adapter-audit.md tasks/completed/460-grok-cursor-cli-adapter-audit.md run from repo root. Verify with test -f tasks/completed/460-grok-cursor-cli-adapter-audit.md expecting exit 0 and test not exists for the old qa path.
- [x] **Step 4:** Execute the atomic closure commit. Inspect git diff --cached --name-only read only. If files outside this task are staged, call custom_context_unstage_files with exactly those files first. Then call custom_context_commit_and_clean_task with task file tasks/completed/460-grok-cursor-cli-adapter-audit.md and feature message docs: clarify unified Grok CLI adapter and deny hook. Record both returned hashes in Verification Evidence. Verify with git log --oneline -2 expecting the feature line plus chore close line and git status --porcelain expecting clean for this task.

---

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `3086f0c7e159eae91859703bc7b1b2693bc5049c`
<!-- END_GIT_DIFF -->

# Task 460: Grok and Cursor CLI adapter audit

**File:** `tasks/completed/460-grok-cursor-cli-adapter-audit.md`
**Source:** manager
**Type:** improvement
**Status:** closed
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
```diff
diff --git a/.agents/plugins/cognitive-lead-cursor/README.md b/.agents/plugins/cognitive-lead-cursor/README.md
index 191d95b..95f1ebf 100644
--- a/.agents/plugins/cognitive-lead-cursor/README.md
+++ b/.agents/plugins/cognitive-lead-cursor/README.md
@@ -8,7 +8,7 @@ Runs Cursor (`agent` CLI and Desktop/IDE) as a Hands for the Cognitive Lead AI H
 - `skills/cognitive-executor/SKILL.md`: full Cognitive Executor contract as a user-invocable skill (`/cognitive-executor`) and Custom Mode (`Alt+Enter`).
 - `agents/cognitive-discovery.md`: read-only `cognitive-discovery` subagent.
 - `skills/`: all 25 HQ skills (unsplit).
-- `hooks/hooks.json` + `scripts/zac_guard_cursor.py`: `beforeShellExecution` ZAC hook denying `git add`, `commit`, `checkout`, `push` while allowing `git mv`.
+- `hooks/hooks.json` (`./scripts/zac_guard_cursor.py`, for `--plugin-dir`) and `hooks/hooks.home.json` (`./hooks/zac_guard_cursor.py`, copied to `~/.cursor/hooks.json`) plus `scripts/zac_guard_cursor.py`: `beforeShellExecution` ZAC hook denying `git add`, `commit`, `checkout`, and `push` while allowing `git mv`.
 - `rules/cursor-hands.mdc`: always-on tool-mapping rule.

 ## Run
diff --git a/.agents/plugins/cognitive-lead-cursor/hooks/hooks.home.json b/.agents/plugins/cognitive-lead-cursor/hooks/hooks.home.json
new file mode 100644
index 0000000..9f98127
--- /dev/null
+++ b/.agents/plugins/cognitive-lead-cursor/hooks/hooks.home.json
@@ -0,0 +1,12 @@
+{
+  "version": 1,
+  "hooks": {
+    "beforeShellExecution": [
+      {
+        "command": "python3 ./hooks/zac_guard_cursor.py",
+        "timeout": 10,
+        "failClosed": true
+      }
+    ]
+  }
+}
diff --git a/.agents/plugins/cognitive-lead-cursor/rules/cursor-hands.mdc b/.agents/plugins/cognitive-lead-cursor/rules/cursor-hands.mdc
index 6a86db6..b7fb542 100644
--- a/.agents/plugins/cognitive-lead-cursor/rules/cursor-hands.mdc
+++ b/.agents/plugins/cognitive-lead-cursor/rules/cursor-hands.mdc
@@ -17,7 +17,7 @@ The HQ protocol (`AGENTS.md` and `agents/cognitive-executor.md`) is written for
 | `question` tool | Built-in ask-questions tool. |
 | `subagent` with `explore` / `general` / `cognitive-discovery` | Built-in `Task` / subagent delegation with `cognitive-discovery` (read-only) or built-in `explore` / `generalPurpose`. |
 | `openchamber_render` / OpenUI output | Not available; reply in plain Markdown. |
-| OpenCode permission layer (git deny list) | `zac_guard_cursor.py` `beforeShellExecution` hook plus `deny` rules in `~/.cursor/cli-config.json`. |
+| OpenCode permission layer (git deny list) | Agents Window and standalone `cursor-agent`: `zac_guard_cursor.py` `beforeShellExecution` plus `deny` rules in `~/.cursor/cli-config.json`. Unified `grok` / `agent`: `PreToolUse` hook `zac_guard_grok.py` plus `[permission]` deny rules in `~/.grok/config.toml`. `beforeShellExecution` in `~/.cursor/hooks.json` does not run on that binary. |
 | Skills in `.opencode/skills/` | Skills in `~/.cursor/skills/` (or plugin `skills/`) plus `.cursor/skills/`. |

 Never copy secrets from `~/.config/opencode/opencode.json` into any repository file. Bridge keys stay in the MCP server environment.
diff --git a/.agents/plugins/cognitive-lead-grok/README.md b/.agents/plugins/cognitive-lead-grok/README.md
index 363a58a..83fae15 100644
--- a/.agents/plugins/cognitive-lead-grok/README.md
+++ b/.agents/plugins/cognitive-lead-grok/README.md
@@ -6,7 +6,7 @@ Ready-to-install adapter bundle for `grok` (the Grok Build Terminal UI binary).

 - `config.toml.template`: `~/.grok/config.toml` snippet with all 7 singleton MCP servers (`127.0.0.1:8101-8103, 8105-8108`), `[ui] permission_mode = "always-approve"`, and `[permission]` Git write denies.
 - `hooks/zac_guard.json` + `scripts/zac_guard_grok.py`: PascalCase `PreToolUse` hook (`failClosed: true`) reusing `check_git_command` from `zac_guard.py`.
-- `rules/grok-hands.md`: plain-Markdown tool translation rule (loaded by `grok`, which ignores `.mdc`).
+- `rules/grok-hands.md`: short TUI delta. `grok` 2.0.15 also loads `cursor-hands.mdc`, so this file does not repeat that table.
 - Generated `agents/cognitive-discovery.md`, `skills/cognitive-executor/SKILL.md`, and all 25 unsplit skills.

 ## Install
diff --git a/.agents/plugins/cognitive-lead-grok/rules/grok-hands.md b/.agents/plugins/cognitive-lead-grok/rules/grok-hands.md
index d1e0783..48dda80 100644
--- a/.agents/plugins/cognitive-lead-grok/rules/grok-hands.md
+++ b/.agents/plugins/cognitive-lead-grok/rules/grok-hands.md
@@ -1,20 +1,8 @@
-# Grok Build Terminal UI (`grok`) Hands translation
+# Grok Build TUI delta

-The HQ protocol (`AGENTS.md` and `agents/cognitive-executor.md`) is written for OpenCode. When running in Grok Build Terminal UI (`grok`), keep every protocol rule and map the tooling as follows. Read `AGENTS.md` and `agents/cognitive-executor.md` (or invoke `/cognitive-executor`) before executing tasks.
+The unified `grok` / `agent` binary loads `cursor-hands.mdc` from `.cursor/rules/` when Cursor rule compatibility is on. This file is only the TUI delta. It does not repeat that table.

-| OpenCode contract says | In Grok Build TUI (`grok`) do this |
-| --- | --- |
-| Route MCP calls through `execute` as `tools.<server>.<tool>` (Code Mode) | Call MCP tools namespaced as `<server>__<tool>` (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`). Always pass `project_root`. |
-| `custom_context_*`, `project_memory_*`, `lint_*`, `brain_turn`, `blowsh_*` | Same tool names under those servers (`context__<tool>`, `memory__<tool>`, `lint__<tool>`, `brain__brain_turn`, `web__<tool>`). |
-| `todowrite` / todolist plugin | Built-in `TodoWrite` tool. No plugin needed. |
-| Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`) | Built-in `/goal <objective>` (`CreateGoal`). The Kanban task file stays the source of truth for Verification Evidence and QA. |
-| Smart Compact (`compact_context`, `/magic-*`) | Built-in `/compact` and `[session] auto_compact_threshold_percent`. Keep durable state in the active task file. |
-| `question` tool | Built-in question/prompt interaction. |
-| `subagent` with `explore` / `general` / `cognitive-discovery` | Built-in subagent delegation (`cognitive-discovery`, `explore`, `general-purpose`). |
-| `openchamber_render` / OpenUI output | Not available; reply in plain Markdown. |
-| OpenCode permission layer (git deny list) | `PreToolUse` hook `zac_guard_grok.py` plus `[permission]` deny rules in `~/.grok/config.toml`. |
-| Skills in `.opencode/skills/` | Skills in `~/.grok/skills/` and `.grok/skills/` (keep `~/.agents/skills/` absent while OpenCode runs on the same machine). |
-
-Never copy secrets from `~/.config/opencode/opencode.json` into any repository file. Bridge keys stay in the MCP server environment.
-
-The cognitive mode in `.opencode/cognitive-mode.json` (plus `COGNITIVE_MODE` env override on `mcp-brain`) still decides Manual or Automatic behaviour. In Manual Mode `brain_turn` returns `MODE_LOCKED_MANUAL`; that is expected, not a failure.
+- Call MCP tools as `<server>__<tool>` (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`) and pass `project_root`.
+- Git deny on this binary is the `PreToolUse` hook `~/.grok/hooks/zac_guard_grok.py` plus `[permission]` deny rules in `~/.grok/config.toml`.
+- `beforeShellExecution` in `~/.cursor/hooks.json` does not run on this binary. Leave `[features] cursor_hook_entries` off.
+- Skills live in `~/.grok/skills/` and `.grok/skills/`. Keep `~/.agents/skills/` absent while OpenCode runs on the same machine.
diff --git a/.cursor/rules/cursor-hands.mdc b/.cursor/rules/cursor-hands.mdc
index 6a86db6..b7fb542 100644
--- a/.cursor/rules/cursor-hands.mdc
+++ b/.cursor/rules/cursor-hands.mdc
@@ -17,7 +17,7 @@ The HQ protocol (`AGENTS.md` and `agents/cognitive-executor.md`) is written for
 | `question` tool | Built-in ask-questions tool. |
 | `subagent` with `explore` / `general` / `cognitive-discovery` | Built-in `Task` / subagent delegation with `cognitive-discovery` (read-only) or built-in `explore` / `generalPurpose`. |
 | `openchamber_render` / OpenUI output | Not available; reply in plain Markdown. |
-| OpenCode permission layer (git deny list) | `zac_guard_cursor.py` `beforeShellExecution` hook plus `deny` rules in `~/.cursor/cli-config.json`. |
+| OpenCode permission layer (git deny list) | Agents Window and standalone `cursor-agent`: `zac_guard_cursor.py` `beforeShellExecution` plus `deny` rules in `~/.cursor/cli-config.json`. Unified `grok` / `agent`: `PreToolUse` hook `zac_guard_grok.py` plus `[permission]` deny rules in `~/.grok/config.toml`. `beforeShellExecution` in `~/.cursor/hooks.json` does not run on that binary. |
 | Skills in `.opencode/skills/` | Skills in `~/.cursor/skills/` (or plugin `skills/`) plus `.cursor/skills/`. |

 Never copy secrets from `~/.config/opencode/opencode.json` into any repository file. Bridge keys stay in the MCP server environment.
diff --git a/.opencode/memory/workflows/global-install-upgrade.md b/.opencode/memory/workflows/global-install-upgrade.md
index 2d3f74b..a0e6b60 100644
--- a/.opencode/memory/workflows/global-install-upgrade.md
+++ b/.opencode/memory/workflows/global-install-upgrade.md
@@ -48,7 +48,7 @@ Updates the machine-global installations of the Cognitive Lead AI HQ (MCP server
    4b. **RTK install** (rule added 2026-09-12): the token-trimming runner from `docs/opencode-shell-strategy.md` §8. Install the musl binary when missing (`mkdir -p ~/.local/bin && curl -fsSL -o ~/.local/bin/rtk <release-url>/rtk-x86_64-unknown-linux-musl && chmod +x ~/.local/bin/rtk`), verify `rtk --version`. Never run `rtk init -g` — it rewrites the global OpenCode config.
 5. **Telegram MCP step 2.5** (upstream chigwell/telegram-mcp): lag check via `rev-list --count HEAD..origin/main`; run backup+rsync upgrade only when lag > 0. **Update-only — do NOT run telegram's own pytest suite** (its live-network tests hang ~300s on this machine and add nothing). Rule set 2026-09-10 per Manager.
 6. **Antigravity global plugin** (when `agy` is installed): run `python3 scripts/build_antigravity_plugin.py --check` (or without `--check` after editing `agents/*.md` or `skill-templates/`), `agy plugin validate --strict .agents/plugins/cognitive-lead`, and `agy plugin install .agents/plugins/cognitive-lead`. Verify `agy plugin list` shows `cognitive-lead (enabled)` with 25 skills, 2 agents, 1 rule, 7 MCP servers, 1 hook.
-7. **Cursor / Grok Build global install** (when `agent` is installed): after `python3 scripts/build_antigravity_plugin.py --check`, sync `.agents/plugins/cognitive-lead-cursor/` into `~/.cursor/{mcp.json,hooks.json,hooks/,skills/,agents/,rules/}` (never `~/.agents/skills/`). Verify `agent mcp list` reports all 7 servers `ready`.
+7. **Cursor / Grok Build global install** (when `agent` is installed): after `python3 scripts/build_antigravity_plugin.py --check`, sync `.agents/plugins/cognitive-lead-cursor/` into `~/.cursor/` and copy `hooks/hooks.home.json` to `~/.cursor/hooks.json` (cwd is `~/.cursor`) (never `~/.agents/skills/`). Verify `agent mcp list` reports all 7 servers `ready`.
 8. **Grok TUI, Gemini CLI, and bash launchers**: run `python3 scripts/build_antigravity_plugin.py --check`, sync `.agents/plugins/cognitive-lead-grok/` → `~/.grok/` and `.agents/plugins/cognitive-lead-gemini/` → `~/.gemini/{settings.json,GEMINI.md,policies/,skills/,agents/,extensions/cognitive-lead}`, and ensure `~/.bash_aliases` sources `scripts/shell-aliases.sh`.

 ## Migration Path: stdio to singleton remote (2026-09-29, Task 277/278)
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 29b99e2..d4f6556 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -6,6 +6,10 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ## [Unreleased]

+### Fixed
+
+- **Task 460 — unified CLI rule double-load:** `grok` 2.0.15 loads `.cursor/rules/*.mdc`, so `grok-hands.md` is now a TUI delta instead of a second full Hands table. `docs/grok.md` and `docs/cursor.md` name `zac_guard_grok.py` as the unified-CLI git deny and state that `beforeShellExecution` in `~/.cursor/hooks.json` does not run on that binary. `[features] cursor_hook_entries` stays off. Global install copies `hooks/hooks.home.json` to `~/.cursor/hooks.json` so the command is `python3 ./hooks/zac_guard_cursor.py` when cwd is `~/.cursor`. The plugin file keeps `./scripts/zac_guard_cursor.py` for `--plugin-dir`. ADR-017.
+
 ### Added

 - **Task 458 — multi-harness adapter fixes (Antigravity executor tools, logo, agentMode, Gemini trust cleanup) and full verification (2026-12-09):** fixed the Antigravity `cognitive-executor` agent tool-surface regression when switched via `/agents` by adding the explicit built-in `tools:` allowlist (`read_file`, `write_file`, `edit_file`, `run_command`, `search_web`, `invoke_subagent`, `manage_subagents`, `define_subagent`, `send_message`, `manage_task`, `schedule`, `ask_question`, `update_steps`) and removing undocumented `inheritMcp`/`inheritCustomizations` in `scripts/build_antigravity_plugin.py` (resolving Task 456 `Y3`); added `.agents/plugins/cognitive-lead/assets/logo.svg` and `"logo": "assets/logo.svg"` in `plugin.json` (`Y4`) so `agy plugin validate --strict` passes with zero warnings; removed unsupported `"trust": true` keys from `.agents/plugins/cognitive-lead-gemini/gemini-extension.json` (`Y2`); persisted `"agentMode": "auto"` in `~/.gemini/antigravity-cli/settings.json` to clear the unconfigured-default notice; updated `docs/antigravity.md` and `docs/grok.md` from fresh upstream docs; and added regression tests in `tests/test_antigravity_zac_guard.py` and `tests/test_grok_gemini_adapters.py`. Rebuilt all targets (`175` generated files in sync), reinstalled `~/.gemini/config/plugins/cognitive-lead`, and verified: `38 passed`, `docs-sync: OK`, Prettier clean, `gemini mcp list` clean, `grok inspect --json` active (`hooks: 1`, `mcpServers: 7`), live `agy --agent cognitive-executor -p` confirming all five core tools (`run_command`, `edit_file`, `write_file`, `call_mcp_tool`, `update_steps`), `~/.agents/skills/` absent, OpenCode untouched (25 skills), and Task 457's staged files untouched.
diff --git a/LLM.txt b/LLM.txt
index a9fc473..29345d6 100644
--- a/LLM.txt
+++ b/LLM.txt
@@ -109,7 +109,7 @@ fi
 if command -v agent >/dev/null 2>&1; then
   mkdir -p ~/.cursor/hooks ~/.cursor/skills ~/.cursor/agents ~/.cursor/rules
   cp /tmp/cognitive-lead-hq/.agents/plugins/cognitive-lead-cursor/mcp.json ~/.cursor/mcp.json
-  cp /tmp/cognitive-lead-hq/.agents/plugins/cognitive-lead-cursor/hooks/hooks.json ~/.cursor/hooks.json
+  cp /tmp/cognitive-lead-hq/.agents/plugins/cognitive-lead-cursor/hooks/hooks.home.json ~/.cursor/hooks.json
   cp /tmp/cognitive-lead-hq/.agents/plugins/cognitive-lead-cursor/scripts/zac_guard*.py ~/.cursor/hooks/
   chmod +x ~/.cursor/hooks/zac_guard*.py
   cp -r /tmp/cognitive-lead-hq/.agents/plugins/cognitive-lead-cursor/skills/* ~/.cursor/skills/
@@ -879,7 +879,7 @@ If Cursor (`agent` CLI or Desktop/IDE, unified under Grok Build) is installed, i
 python3 /tmp/cognitive-lead-hq/scripts/build_antigravity_plugin.py --check
 mkdir -p ~/.cursor/hooks ~/.cursor/skills ~/.cursor/agents ~/.cursor/rules
 cp /tmp/cognitive-lead-hq/.agents/plugins/cognitive-lead-cursor/mcp.json ~/.cursor/mcp.json
-cp /tmp/cognitive-lead-hq/.agents/plugins/cognitive-lead-cursor/hooks/hooks.json ~/.cursor/hooks.json
+cp /tmp/cognitive-lead-hq/.agents/plugins/cognitive-lead-cursor/hooks/hooks.home.json ~/.cursor/hooks.json
 cp /tmp/cognitive-lead-hq/.agents/plugins/cognitive-lead-cursor/scripts/zac_guard*.py ~/.cursor/hooks/
 chmod +x ~/.cursor/hooks/zac_guard*.py
 cp -r /tmp/cognitive-lead-hq/.agents/plugins/cognitive-lead-cursor/skills/* ~/.cursor/skills/
diff --git a/docs/DECISIONS.md b/docs/DECISIONS.md
index 8c6af2e..3bfb3ef 100644
--- a/docs/DECISIONS.md
+++ b/docs/DECISIONS.md
@@ -111,3 +111,10 @@
 - **Decision:** Extend `scripts/build_antigravity_plugin.py` (`--target all|antigravity|cursor|grok|gemini`) to generate `.agents/plugins/cognitive-lead-grok/` and `.agents/plugins/cognitive-lead-gemini/` from the same OpenCode sources (`agents/*.md`, `skill-templates/*/`). Share `check_git_command` in `zac_guard.py` across `zac_guard_grok.py` (`PreToolUse`, exit 2 on deny) and `zac_guard_gemini.py` (`BeforeTool`, JSON `deny` + exit 0 per Gemini CLI spec), backed by `[permission]` rules in `~/.grok/config.toml` and `policies/zac.toml` (`priority = 999`) for Gemini Policy Engine. Ship `scripts/shell-aliases.sh` (sourced from `~/.bash_aliases`) using bash wrapper functions that pass subcommands (`plugin`, `mcp`, `extensions`, `update`, etc.) untouched and inject default Hands flags (`--agent cognitive-executor --dangerously-skip-permissions` for `agy`, `--force --approve-mcps --trust` for `agent`/`cursor-agent`, `--always-approve` for `grok`, `--approval-mode=yolo --skip-trust` for `gemini`) plus `-hands` aliases. Keep `~/.agents/skills/` absent so OpenCode/OpenChamber retains its sole global skill root (`~/.config/opencode/skills/`).
 - **Consequences:** All five harnesses share one source of truth (`agents/*.md`, `skill-templates/*/`) and one ZAC parser, with zero collision between Antigravity (`~/.gemini/config/`, `~/.gemini/antigravity-cli/`) and Gemini CLI (`~/.gemini/settings.json`, `~/.gemini/extensions/`, `~/.gemini/policies/`, `~/.gemini/skills/`).
 - **Rollback:** Delete `.agents/plugins/cognitive-lead-{grok,gemini}/`, `scripts/shell-aliases.sh`, `docs/{grok,gemini-cli}.md`, `tests/test_grok_gemini_adapters.py`, and remove `~/.grok/`, `~/.gemini/{settings.json,GEMINI.md,policies,skills,agents,extensions}`, and `~/.bash_aliases`.
+
+## [2026-12-09] ADR-017: Unified CLI loads `.mdc` rules
+
+- **Context:** `grok` 2.0.15 is the same binary as `agent`. It loads `*.mdc` from `.cursor/rules/` when Cursor rule compatibility is on. A full `grok-hands.md` copy, kept because older builds ignored `.mdc`, was loaded beside `cursor-hands.mdc`. `beforeShellExecution` in `~/.cursor/hooks.json` does not run on this binary. The live deny hook is `PreToolUse` `zac_guard_grok.py`.
+- **Decision:** Keep `cursor-hands.mdc` as the shared Hands table, including both deny paths. Reduce `grok-hands.md` to the TUI delta. Do not enable `[features] cursor_hook_entries`.
+- **Consequences:** One full Hands table is in the unified CLI prompt. Agents Window and standalone `cursor-agent` still use the Cursor hook. OpenCode files stay unchanged.
+- **Rollback:** Restore the previous `grok-hands.md` table and the "ignores `.mdc`" sentences in `docs/grok.md` and `docs/cursor.md`.
diff --git a/docs/cursor.md b/docs/cursor.md
index 0271e85..b043d5f 100644
--- a/docs/cursor.md
+++ b/docs/cursor.md
@@ -11,7 +11,7 @@ Docs checked 2026-12-08: `cursor.com/docs/{plugins,subagents,cli/mcp,cli/using,m
 | MCP servers                           | `~/.cursor/mcp.json` and plugin `mcp.json`, Streamable HTTP via `url`                                        | `agent mcp list` reports all 7 daemons `ready`                          |
 | Skills (25 HQ + `cognitive-executor`) | `~/.cursor/skills/` (global) and plugin `skills/` (unsplit, no 24 KB limit)                                  | Loaded on demand or via `/<skill-name>` (and Custom Mode `Alt+Enter`)   |
 | Read-only subagent                    | `.cursor/agents/cognitive-discovery.md` (`readonly: true`, `model: inherit`)                                 | Tested live in `agent -p`                                               |
-| Git deny list (ZAC)                   | `beforeShellExecution` hook (`zac_guard_cursor.py`, `failClosed: true`) + `~/.cursor/cli-config.json` `deny` | Denies `git add/commit/checkout/push`; allows `git mv` and `git status` |
+| Git deny list (ZAC)                   | Agents Window and standalone `cursor-agent`: `beforeShellExecution` (`zac_guard_cursor.py`) + `~/.cursor/cli-config.json` `deny`. Unified `grok` / `agent`: `PreToolUse` `zac_guard_grok.py` + `[permission]` deny rules. `beforeShellExecution` in `~/.cursor/hooks.json` does not run on that binary | Denies `git add/commit/checkout/push`; allows `git mv` and `git status` |
 | Protocol and tool-name mapping        | Always-on rule `cursor-hands.mdc`                                                                            | Loaded from `.cursor/rules/` or `--plugin-dir`                          |
 | Root rules                            | `AGENTS.md` is read natively                                                                                 | Already active                                                          |

@@ -35,7 +35,7 @@ Sync `~/.cursor/` from `.agents/plugins/cognitive-lead-cursor/` (see `LLM.txt`
 python3 scripts/build_antigravity_plugin.py --check
 mkdir -p ~/.cursor/hooks ~/.cursor/skills ~/.cursor/agents ~/.cursor/rules
 cp .agents/plugins/cognitive-lead-cursor/mcp.json ~/.cursor/mcp.json
-cp .agents/plugins/cognitive-lead-cursor/hooks/hooks.json ~/.cursor/hooks.json
+cp .agents/plugins/cognitive-lead-cursor/hooks/hooks.home.json ~/.cursor/hooks.json
 cp .agents/plugins/cognitive-lead-cursor/scripts/zac_guard*.py ~/.cursor/hooks/
 chmod +x ~/.cursor/hooks/zac_guard*.py
 cp -r .agents/plugins/cognitive-lead-cursor/skills/* ~/.cursor/skills/
@@ -43,6 +43,8 @@ cp .agents/plugins/cognitive-lead-cursor/agents/cognitive-discovery.md ~/.cursor
 cp .agents/plugins/cognitive-lead-cursor/rules/cursor-hands.mdc ~/.cursor/rules/
 ```

+`~/.cursor/hooks.json` runs with cwd `~/.cursor`, so Option A copies `hooks/hooks.home.json`. `hooks/hooks.json` keeps `python3 ./scripts/zac_guard_cursor.py` for `--plugin-dir`.
+
 Configure `~/.cursor/cli-config.json` (`"approvalMode": "allowlist"`, preserving auth/model cache fields) with colon-syntax `Mcp(server:tool)` allow rules (`Mcp(context:*)`, `Mcp(lint:*)`, `Mcp(brain:*)`, `Mcp(web:*)`, `Mcp(telegram:*)`, `Mcp(planner:*)`, non-destructive `Mcp(memory:...)`), `Read(**)`, `Write(/tmp/**)`, safe `Shell(...)` rules (`ls`, `git status`, `git diff`, `git mv`), and `deny` rules for `Shell(git add)`, `Shell(git checkout)`, `Shell(git commit)`, and `Shell(git push)`. Then run:

 ```bash
@@ -62,4 +64,4 @@ Start the 7 MCP daemons first (see `services.md`).
 When switching to the `grok` CLI binary (`grok`), `~/.cursor/mcp.json` already loads automatically (compatibility scanners `GROK_CURSOR_*_ENABLED` default on). To complete migration:

 1. Copy `~/.cursor/skills/*` into `~/.grok/skills/` (never use `~/.agents/skills/` while OpenCode runs on the same machine).
-2. Add a PascalCase `PreToolUse` hook under `~/.grok/hooks/` calling the same `check_git_command` helper in `zac_guard.py`, and convert `cursor-hands.mdc` to plain `.grok/rules/grok-hands.md` (since `grok` ignores `.mdc`).
+2. Add a PascalCase `PreToolUse` hook under `~/.grok/hooks/` calling the same `check_git_command` helper in `zac_guard.py`. Keep `cursor-hands.mdc` as the shared table. `grok` 2.0.15 loads that `.mdc` file. `grok-hands.md` stays a short TUI delta and must not repeat the table.
diff --git a/docs/grok.md b/docs/grok.md
index 596170a..438793e 100644
--- a/docs/grok.md
+++ b/docs/grok.md
@@ -2,7 +2,7 @@

 Grok Build Terminal UI (`grok`) runs as a Hands alongside OpenCode, Antigravity, Cursor (`agent`), and Gemini CLI (`gemini`). No OpenCode file is modified.

-Docs checked 2026-12-09: `cursor.com/docs/cli/{overview,using,mcp,headless,reference/permissions,reference/configuration}.md` and `cursor.com/docs/{hooks,rules,skills,subagents}.md`.
+Docs checked 2026-12-09 against `docs.grok.com/build/{overview,features/skills-plugins-marketplaces,features/permissions,agents-window/rules,agents-window/skills}` and the installed user guide `12-project-rules.md` for `grok 2.0.15`. That binary loads `*.mdc` in `.cursor/rules/` when Cursor rule compatibility is on.

 ## What works

@@ -12,7 +12,7 @@ Docs checked 2026-12-09: `cursor.com/docs/cli/{overview,using,mcp,headless,refer
 | Skills (25 HQ + `cognitive-executor`) | `~/.grok/skills/` and `.grok/skills/` (unsplit)                                                                                                     | Auto-discovered or `/<skill-name>`                                           |
 | Read-only subagent                    | `~/.grok/agents/cognitive-discovery.md` (`readonly: true`, `model: inherit`)                                                                        | Generated verbatim from `agents/cognitive-discovery.md`                      |
 | Git deny list (ZAC)                   | PascalCase `PreToolUse` hook `~/.grok/hooks/zac_guard.json` (`failClosed: true`) + `zac_guard_grok.py` + `[permission]` deny rules in `config.toml` | Unit-tested (exits `2` and returns `deny` on `git add/checkout/commit/push`) |
-| Protocol and tool-name mapping        | Plain Markdown rule `~/.grok/rules/grok-hands.md` (since `grok` ignores `.mdc`) + root `AGENTS.md`                                                  | Loaded every session                                                         |
+| Protocol and tool-name mapping        | Shared table is `cursor-hands.mdc` (this CLI loads `*.mdc`). `~/.grok/rules/grok-hands.md` is only the TUI delta, plus root `AGENTS.md`             | Loaded every session                                                         |

 Keep `~/.agents/skills/` absent while OpenCode runs on the same machine; global Grok skills live in `~/.grok/skills/`.

diff --git a/tests/test_cursor_zac_guard.py b/tests/test_cursor_zac_guard.py
index 444eb3f..5845df5 100644
--- a/tests/test_cursor_zac_guard.py
+++ b/tests/test_cursor_zac_guard.py
@@ -113,3 +113,13 @@ def test_builder_emits_cursor_targets():
     assert (cursor_plugin / "skills" / "cognitive-executor" / "SKILL.md") in cursor_files
     assert (cursor_plugin / "skills" / "react-vite" / "SKILL.md") in cursor_files
     assert (cursor_plugin / "skills" / "react-vite" / "references" / "continued-1.md") not in cursor_files
+
+
+def test_home_hook_command_uses_cursor_home_cwd():
+    plugin = json.loads((ROOT / ".agents/plugins/cognitive-lead-cursor/hooks/hooks.json").read_text())
+    home = json.loads((ROOT / ".agents/plugins/cognitive-lead-cursor/hooks/hooks.home.json").read_text())
+    assert plugin["hooks"]["beforeShellExecution"][0]["command"] == "python3 ./scripts/zac_guard_cursor.py"
+    assert home["hooks"]["beforeShellExecution"][0]["command"] == "python3 ./hooks/zac_guard_cursor.py"
+    doc = (ROOT / "docs" / "cursor.md").read_text(encoding="utf-8")
+    assert "hooks/hooks.home.json ~/.cursor/hooks.json" in doc
+    assert "hooks/hooks.json ~/.cursor/hooks.json" not in doc
diff --git a/tests/test_grok_gemini_adapters.py b/tests/test_grok_gemini_adapters.py
index d6ab30a..6ec7cd1 100644
--- a/tests/test_grok_gemini_adapters.py
+++ b/tests/test_grok_gemini_adapters.py
@@ -133,3 +133,20 @@ def test_gemini_extension_manifest_omits_unsupported_trust_key():
     assert manifest["mcpServers"], "expected configured MCP servers"
     for name, cfg in manifest["mcpServers"].items():
         assert "trust" not in cfg, f"gemini-extension.json mcpServers.{name} must not set unsupported 'trust'"
+
+
+def test_unified_cli_rules_do_not_duplicate_the_hands_table():
+    grok_doc = (ROOT / "docs" / "grok.md").read_text(encoding="utf-8")
+    cursor_doc = (ROOT / "docs" / "cursor.md").read_text(encoding="utf-8")
+    grok_hands = (
+        ROOT / ".agents" / "plugins" / "cognitive-lead-grok" / "rules" / "grok-hands.md"
+    ).read_text(encoding="utf-8")
+    cursor_hands = (
+        ROOT / ".agents" / "plugins" / "cognitive-lead-cursor" / "rules" / "cursor-hands.mdc"
+    ).read_text(encoding="utf-8")
+    assert "ignores `.mdc`" not in grok_doc
+    assert "ignores `.mdc`" not in cursor_doc
+    assert "| OpenCode contract says |" not in grok_hands
+    assert "zac_guard_grok.py" in grok_hands
+    assert "zac_guard_grok.py" in cursor_hands
+    assert "does not run on that binary" in cursor_doc
```
<!-- END_GIT_DIFF -->

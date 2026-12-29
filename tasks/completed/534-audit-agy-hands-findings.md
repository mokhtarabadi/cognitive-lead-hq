# Task 534: Audit agy-hands Findings — Remediate Wrapper, Docs, and Cache Drift

**File:** `tasks/qa/534-audit-agy-hands-findings.md`
**Source:** manager
**Type:** bug
**Status:** in-progress
**Submitted:** 2026-12-29T08:55:05Z
**Started:** 2026-12-29T08:52:36Z
**Estimate:** 2h
**Deadline:** 2026-12-29

## Source Context

## Goal

Remediate the concrete defects and drift surfaced by the read-only `agy-hands` self-audit across CLI wrappers, `docs/antigravity.md`, `LLM.txt`, plugin docs, and stale global MCP cache directories.

## Manager's Notes

Read-only self-audit executed inside `agy-hands` (`agy 1.6.5`, manual mode, `/home/mohammad/cognitive-lead-hq`) across domains D1–D8. All 8 HQ MCP daemons, `acp-agy.service`, `build_antigravity_plugin.py --check`, `agy plugin validate --strict`, repo-vs-host plugin parity, `check_docs_sync.py`, `smoke_test_setup.py --json`, and 51 targeted pytest tests passed cleanly.

Prioritized findings to remediate:

- **F1 (High — D5):** `scripts/shell-aliases.sh:49-53` unconditionally injects `--dangerously-skip-permissions` in the interactive `agy()` / `agy-hands` wrapper for non-ACP runs, bypassing `~/.gemini/antigravity-cli/settings.json` deny/ask rules even though `docs/antigravity.md:44,57` states the flag is no longer needed and warns against skipping Git denies. (`scripts/acp-hands.sh:119-125` already omits the flag by default.)
- **F2 (Medium — D7):** `docs/antigravity.md:5,61,138` cites stale `agy` versions (`1.5.28` and `1.6.1`) while live `agy --version` is `1.6.5`. Re-run the `cognitive-brain` declaration audit on `1.6.5` if quota permits and update the doc notes.
- **F3 (Medium — D7):** `LLM.txt:775-810` (§7.11 `settings.json` example) omits `"usageIndicators"`, the `command(rm)` / `command(regex:.*\\brm\\b.*)` `ask` entries, and the `command(regex:.*\\bgit(\\s+-[^\\s]+(\\s+[^\\s]+)?)*\\s+(add|checkout|commit|push)\\b.*)` `deny` entry present in `harnesses/cognitive-lead-agy/settings.json.template:1-39` and live `~/.gemini/antigravity-cli/settings.json`.
- **F4 (Medium — D3):** Two retired legacy cache directories (`brain-viewer` and `cognitive-lead_brain-viewer`, dated Dec 16) remain under `~/.gemini/antigravity-cli/mcp/`.
- **F5 (Low — D8):** The live `agy-hands` session injects both Antigravity's `rules/antigravity-hands.md` and Gemini CLI's `<RULE[user_global]>` (`write_todos`, `mcp_<server>_<tool>`), adding minor cross-harness instruction noise.
- **F6 (Low — D1/D7):** `$PATH` contains `/home/mohammad/.local/bin` 4 times (`which -a agy` prints 4 identical hits), and `harnesses/cognitive-lead-agy/README.md` omits `agents/cognitive-brain.md` (3 agents total) and the 27 bundled skills (10 split into `references/continued-1.md`).

Full audit report and narrowed source slices are compiled at `context-reports/agy-hands-self-audit.md`.

## Local TODOs

- [x] Review `F1` (`scripts/shell-aliases.sh:49-53`) and drop unconditional `--dangerously-skip-permissions` from interactive `agy()` / `agy-hands` (opt-in only via `AGY_SKIP_PERMISSIONS=1`; `login|logout|usage` pass through).
- [x] Update `docs/antigravity.md:5,61,138` to reflect `agy 1.6.5` and record the 2026-12-29 live `--output-format json` probe result.
- [x] Sync `LLM.txt:775-810` (§7.11 `settings.json` snippet), §7.15, and §10 with `harnesses/cognitive-lead-agy/settings.json.template`.
- [x] Remove retired `~/.gemini/antigravity-cli/mcp/{brain-viewer,cognitive-lead_brain-viewer}` cache directories on the host (preserving `cando-*` and all 8 `cognitive-lead_*` dirs).
- [x] Document `~/.gemini/GEMINI.md` coexistence inside `docs/antigravity.md` (`F5`) without editing `~/.gemini/GEMINI.md` (Gemini CLI stays functional).
- [x] Update `harnesses/cognitive-lead-agy/README.md` to list `agents/cognitive-brain.md` (3 agents) and the 27 bundled skills (`F6`).
- [x] Re-run `build_antigravity_plugin.py --check`, `check_docs_sync.py`, `smoke_test_setup.py --json`, and targeted pytest suite.

## Acceptance Criteria

- [x] Interactive `agy()` / `agy-hands` in `scripts/shell-aliases.sh` does not silently bypass `settings.json` ZAC deny/ask rules unless explicitly opted in (`AGY_SKIP_PERMISSIONS=1`).
- [x] `docs/antigravity.md` reflects verified `agy 1.6.5` status and `LLM.txt` §7.11 matches `harnesses/cognitive-lead-agy/settings.json.template`.
- [x] Retired `brain-viewer` / `cognitive-lead_brain-viewer` MCP cache directories are removed from `~/.gemini/antigravity-cli/mcp/` (with live 8 HQ MCP servers unaffected).
- [x] `harnesses/cognitive-lead-agy/README.md` accurately documents all 3 agents and 27 skills.
- [x] `python3 scripts/build_antigravity_plugin.py --check`, `python3 scripts/check_docs_sync.py`, `python3 scripts/smoke_test_setup.py --json`, and targeted pytest tests all exit 0.

## Verification Evidence

- **Test command:** rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_setup_smoke.py tests/test_zed_acp.py tests/test_antigravity_zac_guard.py tests/test_grok_gemini_adapters.py tests/test_brain_harness_agents.py -q
- **Expected result:** RED fails before edits on all 7 intended assertions; GREEN passes all 85 tests with exit code 0; `build_antigravity_plugin.py --check`, `check_docs_sync.py`, and `smoke_test_setup.py --json` exit 0.
- **Actual result:**
  - **RED run (before production edits):** `7 failed, 78 passed in 13.68s` (exit 1) — `test_check_repo_configs_validates_agy_shell_alias_zac_and_passthrough`, `test_shell_aliases_agy_omits_skip_permissions_by_default_and_supports_opt_in`, `test_shell_aliases_agy_passes_login_logout_usage_through`, `test_llm_txt_antigravity_settings_matches_template_json`, `test_antigravity_readme_documents_three_agents_and_27_skills`, `test_shell_aliases_syntax_and_subcommand_passthrough`, `test_prompt_only_brain_launchers_do_not_carry_the_headless_permission_flag`.
  - **GREEN run (after edits):** `85 passed in 15.21s` (exit 0).
  - **Syntax & T2 host sync:** `bash -n scripts/shell-aliases.sh` (`OK`), `install -m 0755 scripts/shell-aliases.sh ~/.config/opencode/scripts/shell-aliases.sh && cmp -s ... && bash -n ...` (`shell-aliases sync PARITY_OK`, exit 0).
  - **Retired cache cleanup:** Removed `/home/mohammad/.gemini/antigravity-cli/mcp/brain-viewer` and `/home/mohammad/.gemini/antigravity-cli/mcp/cognitive-lead_brain-viewer`; `remaining cognitive-lead_* count: 8` (exit 0).
  - **Untouched ACP daemons:** `acp-agy.service` (`active`/`running`, PID `1259`), `acp-cursor.service` (`active`/`running`, PID `2305560`), `acp-grok.service` (`active`/`running`, PID `1994710`).
  - **Plugin & docs-sync:** `python3 scripts/build_antigravity_plugin.py --check` (`plugin (all): in sync (248 generated files, 8 harnesses)`, exit 0); `python3 scripts/check_docs_sync.py` (`docs-sync: OK`, exit 0).
  - **Smoke suite:** `python3 scripts/smoke_test_setup.py --json` (`ok= True total= 93 failed= 0`, `repo.shell_aliases_agy_zac: ok=True`, exit 0).
  - **Brain probe (`agy 1.6.5`):** `agy --agent cognitive-brain --disable-slash-commands --output-format json --print='Reply with OK only.'` -> exit `0`, `status: "SUCCESS"`, `response: "OK\n"`, `num_turns: 1`.
  - **Pre-staging index check:** `git diff --cached --name-only` -> empty (exit 0).
  - **Binding Fallback skip record:** repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `build.gradle.kts, pyproject.toml, package.json, vite.config.*, nuxt.config.*, nest-cli.json, prisma/schema.prisma`; matched stack skills list empty; reason phrase HQ platform Bash/Python maintenance scripts and documentation with no application stack blueprint.
- **Exit code:** 0

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Removing `--dangerously-skip-permissions` from interactive `agy()` / `agy-hands` may surface approval prompts for any command not covered by `settings.json` `permissions.allow`. Deleting global MCP cache dirs removes local cached schemas (recreated automatically if a server still existed, which `brain-viewer` no longer does).
- **Rollback plan:** Restore `scripts/shell-aliases.sh`, `docs/antigravity.md`, `LLM.txt`, and `harnesses/cognitive-lead-agy/README.md` via version control; re-sync `~/.config/opencode/scripts/shell-aliases.sh` if modified.

---

## Execution Log & Reasoning

Scheduled (`2h`, deadline `2026-12-29`) and claimed via Planner MCP (`schedule_tasks` + `claim_next`). Followed TDD RED-first order: updated two outdated default-bypass assertions in `tests/test_grok_gemini_adapters.py` and `tests/test_brain_harness_agents.py`, added four regression tests in `tests/test_antigravity_zac_guard.py` and `repo.shell_aliases_agy_zac` unit tests in `tests/test_setup_smoke.py`, verified all 7 failed RED, then implemented the approved changes.

- Hardened `scripts/shell-aliases.sh` (`agy()` and header comment) so interactive `agy` / `agy-hands` omits `--dangerously-skip-permissions` by default (relying on `~/.gemini/antigravity-cli/settings.json` allow/ask/deny rules), allows explicit per-session opt-in only via `AGY_SKIP_PERMISSIONS=1` without duplicating the flag or leaking it into `agy acp` / `agy-brain`, works cleanly under `set -u`, and passes `login`, `logout`, and `usage` through untouched.
- Added `repo.shell_aliases_agy_zac` in `scripts/smoke_test_setup.py` checking both gated opt-in (comment-proof) and `login|logout|usage` passthrough.
- Updated `docs/antigravity.md` to `agy 1.6.5`, recorded the 2026-12-29 live `--output-format json` probe (`status: "SUCCESS"`, `response: "OK\n"`, `num_turns: 1`, noting JSON output omits the `stream-json` `init` tool catalog), and documented `~/.gemini/GEMINI.md` coexistence without modifying `~/.gemini/GEMINI.md`.
- Synced `LLM.txt` §7.11 JSON block verbatim to `harnesses/cognitive-lead-agy/settings.json.template` and updated §7.15 and §10 wording for the ZAC-safe `agy()` wrapper and regex rules.
- Updated `harnesses/cognitive-lead-agy/README.md` to document all 3 agents (adding `agents/cognitive-brain.md`) and 27 bundled skills (10 split into `references/continued-1.md`).
- Executed Manager-approved T2 host sync (`install -m 0755 scripts/shell-aliases.sh ~/.config/opencode/scripts/shell-aliases.sh`, verified `PARITY_OK`) and removed only the two retired cache directories (`~/.gemini/antigravity-cli/mcp/brain-viewer` and `cognitive-lead_brain-viewer`), preserving all 8 live `cognitive-lead_*` dirs and leaving `acp-agy.service`, `acp-cursor.service`, and `acp-grok.service` untouched.
- Updated living folder docs (`scripts/README.md`, `scripts/DECISIONS.md` ADR-029, `docs/DECISIONS.md` ADR-034, `tests/README.md`, `tests/DECISIONS.md` ADR-024) and appended a `### Fixed` entry to `CHANGELOG.md`.
- Note on probe flag order: `agy --agent cognitive-brain --print --disable-slash-commands ...` failed with exit 2 because `--print` consumed `--disable-slash-commands` as its argument; re-ran cleanly with `--print='Reply with OK only.'`.
- Note on approved scope non-goals: `~/.gemini/GEMINI.md`, `~/.gemini/antigravity-cli/settings.json`, `~/.bashrc`, `~/.profile`, and `$PATH` deduplication were intentionally left untouched.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 4223cf8..f82a454 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -19,6 +19,7 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- Hardened interactive `agy()` / `agy-hands` in `scripts/shell-aliases.sh` to omit `--dangerously-skip-permissions` by default (keeping `~/.gemini/antigravity-cli/settings.json` ZAC deny/ask rules active unless `AGY_SKIP_PERMISSIONS=1` is explicitly set) and pass `login`, `logout`, and `usage` through untouched; added `repo.shell_aliases_agy_zac` to `scripts/smoke_test_setup.py`; updated `docs/antigravity.md` to `agy 1.6.5` with the 2026-12-29 single-turn probe and `~/.gemini/GEMINI.md` coexistence note; synced `LLM.txt` §7.11/§7.15/§10 with `harnesses/cognitive-lead-agy/settings.json.template`; updated `harnesses/cognitive-lead-agy/README.md` to list all 3 agents and 27 skills; added regression tests across `tests/test_antigravity_zac_guard.py`, `tests/test_setup_smoke.py`, `tests/test_grok_gemini_adapters.py`, and `tests/test_brain_harness_agents.py`; synced `~/.config/opencode/scripts/shell-aliases.sh`; and removed retired `brain-viewer` / `cognitive-lead_brain-viewer` directories from `~/.gemini/antigravity-cli/mcp/` (Task 534).
 - Restored standalone Cursor CLI identity for Cursor Hands and Cursor ACP: `scripts/acp-hands.sh serve cursor` and `scripts/smoke_test_setup.py` now fail closed when PATH `cursor-agent` is a Grok binary, `docs/cursor.md` and `LLM.txt` warn that a unified Grok install must not overwrite `~/.local/bin/cursor-agent`, and the Cursor plugin description names 8 MCP servers and 27+1 skills (Task 533).
 - Hardened that Cursor identity check: resolved path is inspected before `--version`, stdin is closed, stderr is captured with stdout, Grok/`[unified]` matching is case-insensitive, whitespace-only version output is rejected, and `repo.acp_hands_cursor_identity` requires the guard to be invoked in the `cursor)` arm (Task 533).
 - Synced HQ governance docs after a no-task audit: `AGENTS.md` now names `prompt-refactor`, tree-report tools, the full Context-Map contract, and the current in-repo platform exception list; `docs/README.md`, `docs/living-folder-docs-roadmap.md`, `docs/zed-acp.md`, and `.opencode/skills/sop-maintenance/SKILL.md` drop stale Automatic, milestone-27, `06-personas.md`, Google AI Studio, and SOP-only claims. Restored git-default `.opencode/cognitive-mode.json` to `manual` after the Manager confirmed that contract; HQ relay stays on `COGNITIVE_MODE=relay`.
diff --git a/LLM.txt b/LLM.txt
index 156f793..168abab 100644
--- a/LLM.txt
+++ b/LLM.txt
@@ -775,36 +775,40 @@ Configure non-critical permissions in `~/.gemini/antigravity-cli/settings.json`
 ```json
 {
   "agentMode": "auto",
+  "usageIndicators": ["context", "quota", "reset"],
   "permissions": {
     "allow": [
       "read_file(*)",
       "write_file(*)",
       "command(*)",
+      "read_file(/tmp)",
+      "write_file(/tmp)",
       "mcp(cognitive-lead_context/*)",
-      "mcp(cognitive-lead_memory/list_namespaces)",
-      "mcp(cognitive-lead_memory/search_memory)",
-      "mcp(cognitive-lead_memory/read_memory)",
-      "mcp(cognitive-lead_memory/store_memory)",
-      "mcp(cognitive-lead_memory/rebuild_memory_index)",
       "mcp(cognitive-lead_lint/*)",
       "mcp(cognitive-lead_brain/*)",
       "mcp(cognitive-lead_web/*)",
       "mcp(cognitive-lead_telegram/*)",
       "mcp(cognitive-lead_planner/*)",
       "mcp(cognitive-lead_browser/*)",
-      "read_file(/tmp)",
-      "write_file(/tmp)"
+      "mcp(cognitive-lead_memory/list_namespaces)",
+      "mcp(cognitive-lead_memory/search_memory)",
+      "mcp(cognitive-lead_memory/read_memory)",
+      "mcp(cognitive-lead_memory/store_memory)",
+      "mcp(cognitive-lead_memory/rebuild_memory_index)"
     ],
     "ask": [
       "mcp(cognitive-lead_memory/delete_memory)",
-      "command(rm -rf)"
+      "command(rm -rf)",
+      "command(rm)",
+      "command(regex:.*\\brm\\b.*)"
     ],
     "deny": [
       "mcp(cognitive-lead_browser/browser_run_code_unsafe)",
       "command(git add)",
       "command(git checkout)",
       "command(git commit)",
-      "command(git push)"
+      "command(git push)",
+      "command(regex:.*\\bgit(\\s+-[^\\s]+(\\s+[^\\s]+)?)*\\s+(add|checkout|commit|push)\\b.*)"
     ]
   }
 }
@@ -935,7 +939,7 @@ fi
 EOF
 ```

-The wrapper functions inject the default agent and auto-approve flags (`agy` and `agy acp` → `--agent cognitive-executor`, plus `--dangerously-skip-permissions` on interactive `agy`; `agent`/`cursor-agent` → `--force --approve-mcps --trust`; `grok` and `grok agent` → `--agent cognitive-executor`, plus `--always-approve` on interactive `grok`; `gemini` → `--approval-mode=yolo --skip-trust`) while passing other CLI subcommands (`plugin`, `mcp`, `extensions`, `update`, etc.) untouched. `-hands` aliases are `agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, and `oc-hands`. `oc-hands` is plain `opencode` because OpenCode V2 rejects `--agent`; `default_agent` in `opencode.json` is `cognitive-executor`. Cursor and Gemini have no agent-selection flag. Prompt-only Brain launchers bypass the Hands wrappers entirely (no auto-approve flag can leak onto a Brain call): `agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, and `claude-brain` select the zero-tool `cognitive-brain` agent whose body is the unified system prompt.
+The wrapper functions inject the default agent and auto-approve flags (`agy` and `agy acp` → `--agent cognitive-executor` (omitting `--dangerously-skip-permissions` by default so `~/.gemini/antigravity-cli/settings.json` ZAC denies stay enforced; set `AGY_SKIP_PERMISSIONS=1` only for explicit opt-in; `login`, `logout`, and `usage` pass through untouched); `agent`/`cursor-agent` → `--force --approve-mcps --trust`; `grok` and `grok agent` → `--agent cognitive-executor`, plus `--always-approve` on interactive `grok`; `gemini` → `--approval-mode=yolo --skip-trust`) while passing other CLI subcommands (`plugin`, `mcp`, `extensions`, `update`, etc.) untouched. `-hands` aliases are `agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, and `oc-hands`. `oc-hands` is plain `opencode` because OpenCode V2 rejects `--agent`; `default_agent` in `opencode.json` is `cognitive-executor`. Cursor and Gemini have no agent-selection flag. Prompt-only Brain launchers bypass the Hands wrappers entirely (no auto-approve flag can leak onto a Brain call): `agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, and `claude-brain` select the zero-tool `cognitive-brain` agent whose body is the unified system prompt.

 ---

@@ -995,7 +999,7 @@ After completing all steps, verify:
 - [ ] `opencode plugin list` shows smart-compact, goal, and todolist entries (after restart)
 - [ ] `~/.config/opencode/opencode.json` all 8 `mcp` entries are `type: "remote"` loopback URLs (8101 lint, 8102 context execution 120000, 8103 memory, 8105 brain execution 1500000, 8106 telegram timeout 300000, 8107 blowsh timeout 960000, 8108 planner timeout 15000/30000, 8109 browser timeout 15000/60000) served by the supervised singletons — no stdio/`uv run` entries remain
 - [ ] `~/.config/opencode/opencode-shell-strategy.md` exists (instructions file referenced by the `instructions` key)
-- [ ] (optional) Antigravity: if `agy` is installed, `agy plugin list` shows `cognitive-lead (enabled)` with 27 skills, 3 agents, 1 rule, 8 MCP servers, 1 hook, and `~/.gemini/antigravity-cli/settings.json` has the default `permissions` block (`allow` for `read_file(*)`, `write_file(*)`, `command(*)`, and non-destructive `cognitive-lead_*` MCP tools, `ask` for `delete_memory`/`rm -rf`, `deny` for `browser_run_code_unsafe` and `git add/checkout/commit/push`)
+- [ ] (optional) Antigravity: if `agy` is installed, `agy plugin list` shows `cognitive-lead (enabled)` with 27 skills, 3 agents, 1 rule, 8 MCP servers, 1 hook, and `~/.gemini/antigravity-cli/settings.json` has the default `permissions` block (`allow` for `read_file(*)`, `write_file(*)`, `command(*)`, and non-destructive `cognitive-lead_*` MCP tools, `ask` for `delete_memory`/`rm`/`rm -rf` plus `rm` regex, `deny` for `browser_run_code_unsafe` and `git add/checkout/commit/push` plus flag-variant `git` regex)
 - [ ] (optional) Cursor / Grok Build: if `agent` is installed, `agent mcp list` reports all 8 servers `ready`, `~/.cursor/skills/` holds 28 dirs (27 HQ + `cognitive-executor`), `~/.cursor/hooks.json` + `~/.cursor/hooks/zac_guard_cursor.py` block `git add/checkout/commit/push`, `~/.cursor/cli-config.json` has colon-syntax `Mcp(server:tool)` allow rules (`Mcp(browser:*)`) + `Mcp(browser:browser_run_code_unsafe)` and `Shell` Git denies, and `~/.agents/skills` still does NOT exist
 - [ ] (optional) Grok Build TUI: `~/.grok/{config.toml,hooks/zac_guard.json,hooks/zac_guard_grok.py,rules/grok-hands.md,agents/cognitive-{discovery,executor,brain}.md,skills/}` populated (28 skill dirs), `~/.grok/config.toml` keeps `[compat.cursor] hooks = false` and `[features] cursor_hook_entries = false`, and `~/.config/grok-brain/.grok/config.toml` plus `~/.config/grok-brain/disallowed-tools.txt` exist
 - [ ] (optional) Gemini CLI: `~/.gemini/{settings.json,GEMINI.md}` + `~/.gemini/extensions/cognitive-lead-gemini` populated (28 skill dirs: 27 HQ + `cognitive-executor`), with `~/.gemini/{skills,agents,policies/zac.toml}` and `~/.gemini/extensions/cognitive-lead` absent, and Antigravity's `~/.gemini/{config,antigravity-cli}` untouched
diff --git a/docs/DECISIONS.md b/docs/DECISIONS.md
index f43e2de..84203ba 100644
--- a/docs/DECISIONS.md
+++ b/docs/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: docs

+## [2026-12-29] ADR-034: Sync Antigravity docs to `1.6.5`, template parity, and `~/.gemini/GEMINI.md` coexistence
+
+- **Context:** The `agy-hands` self-audit found stale `agy` version references (`1.5.28`/`1.6.1`) in `docs/antigravity.md`, missing `usageIndicators`/`rm`/`git` regex rules in `LLM.txt` §7.11 compared with `harnesses/cognitive-lead-agy/settings.json.template`, missing `cognitive-brain.md` and 27-skill notes in `harnesses/cognitive-lead-agy/README.md`, and undocumented coexistence of `~/.gemini/GEMINI.md` surfaced as `<RULE[user_global]>` inside Antigravity sessions.
+- **Decision:** Update `docs/antigravity.md` to `agy 1.6.5` (recording the 2026-12-29 live `--output-format json` single-turn probe truthfully while preserving the `1.5.30` `stream-json` `init`-event note), document `~/.gemini/GEMINI.md` coexistence without altering `~/.gemini/GEMINI.md`, replace `LLM.txt` §7.11 JSON verbatim with `settings.json.template`, update `LLM.txt` §7.15/§10 wording for the ZAC-safe `agy()` wrapper and regex rules, and document all 3 agents and 27 skills in `harnesses/cognitive-lead-agy/README.md`.
+- **Consequences:** Antigravity operator docs match live `1.6.5` and repo templates, and Gemini CLI remains untouched.
+- **Rollback:** Restore prior wording in `docs/antigravity.md`, `LLM.txt`, and `harnesses/cognitive-lead-agy/README.md`, and drop this ADR.
+
 ## [2026-12-29] ADR-033: Standalone `cursor-agent` identity on unified Grok hosts

 - **Context:** `docs/cursor.md` told unified hosts to invoke Cursor via `cursor-agent`, but a Grok install can overwrite that PATH name with `agent-host`. Cursor ACP then starts Grok instead of the Cursor CLI.
diff --git a/docs/antigravity.md b/docs/antigravity.md
index 3b53966..68116a0 100644
--- a/docs/antigravity.md
+++ b/docs/antigravity.md
@@ -2,7 +2,7 @@

 Antigravity (`agy` CLI, App, IDE) can run as a Hands for this platform. The integration is the plugin `harnesses/cognitive-lead-agy/`. It is additive: no OpenCode file changes (`opencode.json`, `agents/*.md`, `.opencode/*`, global OpenCode config).

-Docs checked 2026-12-09 (updated and verified against `agy 1.5.28` on 2026-12-10): `antigravity.google/docs/{mcp,plugins,build-plugins,hooks,rules,subagents,cli/using,cli/modes}.md`.
+Docs checked 2026-12-09 (updated and verified against `agy 1.6.5` on 2026-12-29): `antigravity.google/docs/{mcp,plugins,build-plugins,hooks,rules,subagents,cli/using,cli/modes}.md`.

 ## What works

@@ -58,7 +58,7 @@ The file at `~/.gemini/antigravity-cli/settings.json` lives outside the reposito
 - **Ask:** `mcp(cognitive-lead_memory/delete_memory)`, `command(rm -rf)`, `command(rm)`, and `command(regex:.*\brm\b.*)`.
 - **Deny:** `mcp(cognitive-lead_browser/browser_run_code_unsafe)`, `command(git add)`, `command(git checkout)`, `command(git commit)`, `command(git push)`, and `command(regex:.*\bgit(\s+-[^\s]+(\s+[^\s]+)?)*\s+(add|checkout|commit|push)\b.*)` (defense in depth alongside `zac-guard`). The prefix rules cover `git add .`. The regex covers flag forms such as `git -C <path> push` and absolute paths such as `/usr/bin/git push`.

-### Auth, Usage, and Validation (`agy 1.5.28`)
+### Auth, Usage, and Validation (`agy 1.6.5`)

 - **Shell auth & quota:** `agy login` (`--no-browser`, `--status`), `agy logout`, and `agy usage` manage CLI OAuth credentials and inspect account quota directly from the shell.
 - **Hook enforcement:** `PreToolUse` hooks in `hooks.json` returning `ask` or `deny` prompt or deny as configured even on tools without static permission resources.
@@ -127,6 +127,8 @@ Unofficial OpenCode OAuth bridges (`opencode-antigravity-auth`, Antigravity API

 `agy` auto-discovers every directory under `.agents/plugins/` that has a root `plugin.json`. This repo keeps that directory empty. The Antigravity bundle is built at `harnesses/cognitive-lead-agy/` and installed only to `~/.gemini/config/plugins/cognitive-lead/`. The other harnesses also live under `harnesses/` and are installed into their own global homes. Opening this repo must not load a second `cognitive-executor`.

+Antigravity shares `~/.gemini/` with Gemini CLI (`LLM.txt` §7.14) and may surface `~/.gemini/GEMINI.md` as `<RULE[user_global]>` alongside `rules/antigravity-hands.md`. Keep `~/.gemini/GEMINI.md` intact so Gemini CLI stays functional; Antigravity tool mappings remain governed by `rules/antigravity-hands.md`.
+
 ## Next targets

 The goal is one repo that installs into OpenCode (`harnesses/cognitive-lead-opencode/`), Antigravity (`harnesses/cognitive-lead-agy/`), Cursor (`harnesses/cognitive-lead-cursor/`), Grok Build (`harnesses/cognitive-lead-grok/`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`), plus scaffolded future targets (`harnesses/cognitive-lead-claude`, `harnesses/cognitive-lead-codex`, `harnesses/cognitive-lead-muse`). `scripts/build_antigravity_plugin.py` manages all 8 harnesses through `HARNESS_REGISTRY` and enforces globally unique manifest names. See `docs/zed-acp.md` for persistent ACP daemon setup.
@@ -135,7 +137,7 @@ The goal is one repo that installs into OpenCode (`harnesses/cognitive-lead-open

 The Antigravity bundle ships a prompt-only Brain agent at `agents/cognitive-brain.md`, generated with its body copied verbatim from the unified `system-prompt.md` (no platform banner inside the prompt body). Its frontmatter selects it as the primary agent (`mainAgent: true`, `subagent: false`), allows no tools (`tools: []`), disables command execution (`commandExecutionPolicy: "off"`), drops MCP and customization inheritance (`inheritMcp: false`, `inheritCustomizations: false`), and removes the default Antigravity prompt sections and default tools (`excludeDefaultComponents: true`), so `system-prompt.md` is the whole system prompt. Launch it through the `agy-brain` shell launcher or with `agy --agent cognitive-brain`; headless probes use `agy --agent cognitive-brain --print --disable-slash-commands --output-format json`.

-Declaration audit (verified live on `agy` 1.5.30): the headless stream-json `init` event still declares the full built-in tool catalog, including task management and command execution, through both the workspace-agent route and the workspace-plugin route, even though the definition sets `tools: []`, `commandExecutionPolicy: "off"`, and `excludeDefaultComponents: true`. Upstream reports likewise show `disallowedTools` and `disabledTools` keys being ignored entirely. The generated definition therefore follows the documented contract and the model made zero tool calls during the live probe, but declaration-level zero-tool enforcement is an upstream gap on this version: re-inspect the `init` event after every `agy` upgrade instead of trusting the definition alone. As of 2026-12-21, `agy 1.6.1` is installed; a live re-audit was quota-blocked ("Individual quota reached", reset about 42h52m), so the 1.5.30 findings above remain the last verified evidence.
+Declaration audit (verified live on `agy` 1.5.30): the headless stream-json `init` event still declares the full built-in tool catalog, including task management and command execution, through both the workspace-agent route and the workspace-plugin route, even though the definition sets `tools: []`, `commandExecutionPolicy: "off"`, and `excludeDefaultComponents: true`. Upstream reports likewise show `disallowedTools` and `disabledTools` keys being ignored entirely. The generated definition therefore follows the documented contract and the model made zero tool calls during the live probe, but declaration-level zero-tool enforcement is an upstream gap on this version: re-inspect the `init` event after every `agy` upgrade instead of trusting the definition alone. Verified on 2026-12-29 against `agy 1.6.5` (`agy --agent cognitive-brain --disable-slash-commands --output-format json --print='Reply with OK only.'`): exited `0` with `status: "SUCCESS"`, `response: "OK\n"`, and `num_turns: 1` (single-turn text reply, zero tool calls); `--output-format json` omits the `stream-json` `init` catalog event, so the `1.5.30` declaration-audit finding remains the last `init`-event verification.

 ### Zero-tool ACP Brain chat (replaces headless `render_output` pipe)

diff --git a/harnesses/cognitive-lead-agy/README.md b/harnesses/cognitive-lead-agy/README.md
index 3a10227..ec8585e 100644
--- a/harnesses/cognitive-lead-agy/README.md
+++ b/harnesses/cognitive-lead-agy/README.md
@@ -5,10 +5,11 @@ Runs Antigravity as a Hands for the Cognitive Lead AI HQ. It is additive: it cha
 ## What it bundles

 - `mcp_config.json`: the HQ MCP daemons on `127.0.0.1` (8101 lint, 8102 context, 8103 memory, 8105 brain, 8106 telegram, 8107 web, 8108 planner, 8109 browser). Start them first; see `docs/services.md`.
-- `agents/cognitive-executor.md`: main agent. Select it with `agy --agent cognitive-executor`.
-- `agents/cognitive-discovery.md`: read-only subagent for context gathering.
+- `agents/` (3 agents): `agents/cognitive-executor.md` (main Hands agent; select with `agy --agent cognitive-executor`), `agents/cognitive-discovery.md` (read-only context-gathering subagent), and `agents/cognitive-brain.md` (prompt-only Brain agent).
+- `skills/*/` (27 bundled HQ skills generated from `skill-templates/`; 10 oversized >23 KB skills split into `SKILL.md` + `references/continued-1.md`).
 - `hooks.json` + `scripts/zac_guard.py`: denies `git add`, `commit`, `checkout`, `push` (Zero-Autonomous-Commit).
 - `rules/antigravity-hands.md`: maps OpenCode tool names to Antigravity ones.
+- `settings.json.template`: reference `~/.gemini/antigravity-cli/settings.json` permissions (`agentMode`, `usageIndicators`, `allow`, `ask`, `deny`).

 ## Install

diff --git a/scripts/DECISIONS.md b/scripts/DECISIONS.md
index 49e8ac8..acc9569 100644
--- a/scripts/DECISIONS.md
+++ b/scripts/DECISIONS.md
@@ -205,3 +205,10 @@
 - **Decision:** Add a CSRF-protected `POST /api/tmux/kill-session` handler in `scripts/web-shell-proxy.py` serialized by `asyncio.Lock` (`_tmux_mutation_lock`): reject invalid names (`400`), missing sessions (`404`), and attempts to close the last remaining session (`409`), migrate every live attached client on the target session to a deterministic fallback (`web` if present, else first sorted) before executing `kill-session -t =<session>`, and return the refreshed tree. Add a two-click `×` -> `?` confirmation control (`.clws-kill-sess`, `4s` timeout, disabled on sole remaining session, poll-safe, TUI-safe `Escape` only when focused, non-destructive `actionError`) on session rows only in `scripts/web-shell-sidebar.js` using `DESIGN.md` `--gd-*` tokens and `textContent` rendering.
 - **Consequences:** Old tmux sessions can be closed cleanly from the sidebar without disconnecting sibling tabs, without concurrent last-two-session races, and without window/pane clutter on the 260px rail. Window and pane kill controls stay out of scope.
 - **Rollback:** Revert `scripts/web-shell-proxy.py`, `scripts/web-shell-sidebar.js`, `docs/web-shell.md`, and `tests/test_web_shell.py`, then restart `web-shell.service` (`KillMode=process`, tmux sessions survive).
+
+## [2026-12-29] ADR-029: Interactive `agy()` enforces `settings.json` ZAC denies by default
+
+- **Context:** The `agy-hands` self-audit found `scripts/shell-aliases.sh` unconditionally injecting `--dangerously-skip-permissions` on non-ACP interactive `agy()` / `agy-hands` launches, bypassing `~/.gemini/antigravity-cli/settings.json` deny/ask rules even though `docs/antigravity.md` and `scripts/acp-hands.sh` already keep those rules active. Auth/usage subcommands (`login`, `logout`, `usage`) also were not listed in the passthrough arm.
+- **Decision:** Omit `--dangerously-skip-permissions` from interactive `agy()` by default so `settings.json` allow/ask/deny rules remain enforced; allow explicit per-session opt-in only via `AGY_SKIP_PERMISSIONS=1` (never inherited by `agy acp` or `agy-brain`); add `login`, `logout`, and `usage` to the passthrough case arm; and guard both invariants in `scripts/smoke_test_setup.py` via `repo.shell_aliases_agy_zac`.
+- **Consequences:** Interactive `agy` and `agy-hands` match `scripts/acp-hands.sh` ZAC safety by default, and regressions fail `smoke_test_setup.py` offline. Users who explicitly need bypass mode must set `AGY_SKIP_PERMISSIONS=1`.
+- **Rollback:** Restore the prior `agy()` wrapper in `scripts/shell-aliases.sh`, re-sync `~/.config/opencode/scripts/shell-aliases.sh`, and remove `repo.shell_aliases_agy_zac` from `scripts/smoke_test_setup.py`.
diff --git a/scripts/README.md b/scripts/README.md
index 089a924..be6ff02 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -7,9 +7,9 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 ## Files

 - `check_docs_sync.py` — Docs-sync gate: repo vs global `opencode.json` permission deny-set parity plus orphan-script scan (scans `.md`, `.json`, `.py`, `.toml`, `.txt`, `.js`, `.sh`, `.service`).
-- `smoke_test_setup.py` — Unified offline + live setup smoke test suite (`--offline`, `--with-pytest`, `--json`) covering repo mode config, all 8 harness bundles, systemd/launchd/Windows units, live systemd crash-loop detection, loopback ports, relay token hygiene, active CLIs, Cursor CLI identity (rejects a Grok-shadowed `cursor-agent` on realpath before `--version`, case-insensitively, and requires the identity guard to be invoked in the `cursor)` arm), and ACP dry-run wrappers.
+- `smoke_test_setup.py` — Unified offline + live setup smoke test suite (`--offline`, `--with-pytest`, `--json`) covering repo mode config, all 8 harness bundles, `repo.shell_aliases_agy_zac` (verifying interactive `agy()` omits default `--dangerously-skip-permissions` unless `AGY_SKIP_PERMISSIONS=1` and passes `login`/`logout`/`usage` through), systemd/launchd/Windows units, live systemd crash-loop detection, loopback ports, relay token hygiene, active CLIs, Cursor CLI identity (rejects a Grok-shadowed `cursor-agent` on realpath before `--version`, case-insensitively, and requires the identity guard to be invoked in the `cursor)` arm), and ACP dry-run wrappers.
 - `build_antigravity_plugin.py` — Unified 8-harness plugin builder (`HARNESS_REGISTRY`) generating all active Hands plugin/extension adapters from OpenCode sources: Antigravity (`harnesses/cognitive-lead-agy/`, splitting >23 KB `SKILL.md` bodies into `references/continued-*.md`), OpenCode baseline (`harnesses/cognitive-lead-opencode/`), Cursor (`harnesses/cognitive-lead-cursor/`, emitting both `cognitive-executor` and `cognitive-discovery` agents), Grok Build TUI (`harnesses/cognitive-lead-grok/`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`), plus syncing `zac_guard.py` into scaffolded future harnesses (`cognitive-lead-claude`, `cognitive-lead-codex`, `cognitive-lead-muse`). Supports `--target all|antigravity|opencode|cursor|grok|gemini|claude|codex|muse` and `--check` (with manifest uniqueness validation). It also emits the zero-tool `cognitive-brain` profiles from `system-prompt.md` plus the OpenUI skill (OpenCode `brain-profile/`, Gemini `prompts/brain.md` and `settings.brain.json`, Claude `prompts/brain.md` and `launch-brain.sh`). Harness prompt copies are written as `prompts/system-prompt.md`.
-- `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`). Interactive `agy`/`agy acp` and `grok`/`grok agent` inject `--agent cognitive-executor`. `oc-hands` is plain `opencode` (`default_agent` is `cognitive-executor`; OpenCode 2.4.5 rejects `--agent`). Other subcommands (`plugin`, `mcp`, `extensions`, `update`) pass through. `*-brain` launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) select the zero-tool Brain agent with no auto-approve flags. `grok-brain` also sets `--cwd` to `harnesses/cognitive-lead-grok/brain-profile` and `--disallowed-tools` from that profile, because `tools: []` does not drop the Grok catalog.
+- `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`). Interactive `agy`/`agy acp` and `grok`/`grok agent` inject `--agent cognitive-executor`; interactive `agy` omits `--dangerously-skip-permissions` by default so `~/.gemini/antigravity-cli/settings.json` ZAC deny/ask rules stay enforced (set `AGY_SKIP_PERMISSIONS=1` only for explicit opt-in) and passes `login`, `logout`, and `usage` through untouched. `oc-hands` is plain `opencode` (`default_agent` is `cognitive-executor`; OpenCode 2.4.5 rejects `--agent`). Other subcommands (`plugin`, `mcp`, `extensions`, `update`) pass through. `*-brain` launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) select the zero-tool Brain agent with no auto-approve flags. `grok-brain` also sets `--cwd` to `harnesses/cognitive-lead-grok/brain-profile` and `--disallowed-tools` from that profile, because `tools: []` does not drop the Grok catalog.
 - `web-shell.sh` — Localhost-only web shell: launches `scripts/web-shell-proxy.py` fronting internal `ttyd` when `WEB_SHELL_SIDEBAR=1` (or execs `ttyd` directly when `WEB_SHELL_SIDEBAR=0`). Basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, origin check `-O`, URL-arg `-a` client-tag/fallback routing, client cap `-m`, cached `ttyd -I` index injecting PWA metadata plus Google Fonts v2 CDN head (both sidebar modes), the OSC 52 bridge, the RTL font-sync and reading drawer (`web-shell-rtl.js`), the sessions sidebar, the mobile layer, the file-link layer, the notification layer, and the two-tier auto-reconnect engine (`web-shell-reconnect.js`); UTF-8 `LANG` is enforced before the first tmux call with `tmux -u` and `set-environment -g LANG`; `--tmux-attach` creates the target session race-free (exact-match `has-session -t "=${SESSION}"`), wires `allow-passthrough`/`set-clipboard`/`mouse`/`extended-keys` CSI u/`history-limit 50000`/idempotent `terminal-features` including `xterm*:hyperlinks`, unsets stale bare global `refresh-client -S` hooks, records optional `@clws_tty_<client_tag>`, opens the opt-in `pipe-pane` sink atomically through `if-shell -F`, then attaches with `exec tmux new-session -A -s "$SESSION"`; `--log-sink` rotates `0600` logs under a `0700` directory and prunes strictly session-scoped `^{session}-\d{8}T\d{6}Z-\d+\.log$` files. `rightClickSelectsWord=false` preserves TUI paste, default renderer is `dom`, the terminal font stack is JetBrains Mono plus Vazirmatn after `web-shell-rtl.js` restores the ttyd-truncated `fontFamily`, and Zmodem/trzsz/Sixel stay binary-gated. See `docs/web-shell.md` and ADR-026.
 - `web-shell-proxy.py` — Stdlib-only `asyncio` loopback HTTP/WebSocket reverse proxy and `/api/tmux/*` control plane (`GET /api/tmux/tree`, `POST /api/tmux/{switch,new-session,new-window,kill-session,file}`): constant-time Basic auth (`hmac.compare_digest`), public `GET`-only static PWA routes (`/manifest.webmanifest`, `/icon.svg`, `/apple-touch-icon.png`, `/icon-192.png`, `/icon-512.png`, `/icon-maskable-512.png` with pure-stdlib Graphite Desk PNG/SVG icons; `/` and `/sw.js` and `/api/tmux/*` stay strictly `401` without auth), strict `Origin`/CSRF (`403`), `application/json` (`415`), header/body bounds (`431`/`413`), regex input allowlists, raw bidirectional `/ws` tunnel stripping untrusted `?arg=`, per-tab `@clws_tty_<id>` client isolation (`409` if ambiguous), `asyncio.Lock`-serialized `kill-session` with multi-client migration to a deterministic fallback and `409` last-session refusal, baseline security headers on API/auth and proxied HTTP responses (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), tmux bell flags on the session tree, authenticated zero-cache `GET /sw.js`, and clean `SIGTERM` child reap without touching tmux. See `docs/web-shell.md` and ADR-016 / ADR-023.
 - `web-shell-osc52.js` — Write-only OSC 52 clipboard bridge (Node-testable streaming parser + browser WebSocket shim, read queries blocked, 1 MiB cap, toast fallback); also owns the pure `handleTerminalKeyEvent` copy/paste and CSI-u Shift+Enter policy; embedded into the served page, never committed as minified HTML.
diff --git a/scripts/shell-aliases.sh b/scripts/shell-aliases.sh
index 7d35013..df24933 100755
--- a/scripts/shell-aliases.sh
+++ b/scripts/shell-aliases.sh
@@ -4,8 +4,10 @@
 #
 # Each default command injects the Hands defaults (default agent where supported
 # plus auto-approve permissions — ZAC hooks and deny rules still block direct
-# `git add/checkout/commit/push`), while passing subcommands (`plugin`, `mcp`,
-# `extensions`, `update`, `--help`, `--version`, etc.) through untouched.
+# `git add/checkout/commit/push`). `agy` keeps ~/.gemini/antigravity-cli/settings.json
+# allow/ask/deny rules enforced by default; set AGY_SKIP_PERMISSIONS=1 only for
+# explicit interactive bypass. Subcommands (`plugin`, `mcp`, `extensions`,
+# `login`, `logout`, `usage`, `update`, `--help`, `--version`, etc.) pass through untouched.
 # Set CL_DRY_RUN=1 to print the resolved command instead of executing it.

 _cl_run() {
@@ -30,6 +32,9 @@ _cl_has_flag() {

 _CL_REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

+# Launch Antigravity CLI with the Cognitive Lead executor agent by default while
+# keeping ~/.gemini/antigravity-cli/settings.json ZAC deny/ask rules enforced.
+# Set AGY_SKIP_PERMISSIONS=1 only when an explicit bypass is required for a session.
 agy() {
 	case "${1:-}" in
 	acp)
@@ -41,16 +46,24 @@ agy() {
 		fi
 		return $?
 		;;
-	plugin | mcp | agent | agents | changelog | conversations | help | install | mic-serve | -h | --help | -v | --version)
+	plugin | mcp | agent | agents | changelog | conversations | help | install | login | logout | mic-serve | usage | -h | --help | -v | --version)
 		_cl_run agy "$@"
 		return $?
 		;;
 	esac
-	local -a extra=(--dangerously-skip-permissions)
+	local -a extra=()
 	if ! _cl_has_flag "--agent" "$@"; then
-		extra=(--agent cognitive-executor "${extra[@]}")
+		extra+=(--agent cognitive-executor)
+	fi
+	# Mirror scripts/acp-hands.sh: omit --dangerously-skip-permissions unless explicitly opted in.
+	if [[ "${AGY_SKIP_PERMISSIONS:-0}" == "1" ]] && ! _cl_has_flag "--dangerously-skip-permissions" "$@"; then
+		extra+=(--dangerously-skip-permissions)
+	fi
+	if ((${#extra[@]})); then
+		_cl_run agy "${extra[@]}" "$@"
+	else
+		_cl_run agy "$@"
 	fi
-	_cl_run agy "${extra[@]}" "$@"
 }

 agent() {
diff --git a/scripts/smoke_test_setup.py b/scripts/smoke_test_setup.py
index 00e42a2..785c996 100755
--- a/scripts/smoke_test_setup.py
+++ b/scripts/smoke_test_setup.py
@@ -201,6 +201,58 @@ def check_repo_configs(repo_root: Path = REPO_ROOT) -> list[CheckResult]:
         )
     except Exception as exc:
         results.append(CheckResult("repo.acp_hands_cursor_identity", False, str(exc)))
+
+    shell_aliases = repo_root / "scripts" / "shell-aliases.sh"
+    try:
+        alias_text = shell_aliases.read_text(encoding="utf-8")
+        # Extract agy() so we fail if unconditional permission bypass returns or auth passthrough drifts.
+        agy_match = re.search(r"(?ms)^agy\(\)\s*\{(.*?)^\}", alias_text)
+        if not agy_match:
+            results.append(
+                CheckResult("repo.shell_aliases_agy_zac", False, "agy() function missing")
+            )
+        else:
+            agy_body = agy_match.group(1)
+            code_lines = [
+                ln.strip()
+                for ln in agy_body.splitlines()
+                if ln.strip() and not ln.lstrip().startswith("#")
+            ]
+            # Every non-conditional --dangerously-skip-permissions line must sit directly under an AGY_SKIP_PERMISSIONS check.
+            skip_lines = [
+                idx
+                for idx, ln in enumerate(code_lines)
+                if "--dangerously-skip-permissions" in ln
+                and not ln.startswith("if ")
+                and "_cl_has_flag" not in ln
+            ]
+            gated_opt_in = True
+            for idx in skip_lines:
+                prev_line = code_lines[idx - 1] if idx > 0 else ""
+                if "AGY_SKIP_PERMISSIONS" not in prev_line:
+                    gated_opt_in = False
+                    break
+            # Require login, logout, and usage inside the passthrough case arm alongside plugin.
+            passthrough_arm = re.search(r"(?m)^\s*[^\n#]*\bplugin\b[^\n#]*\)", agy_body)
+            has_auth_passthrough = bool(
+                passthrough_arm
+                and all(
+                    re.search(rf"\b{sub}\b", passthrough_arm.group(0))
+                    for sub in ("login", "logout", "usage")
+                )
+            )
+            ok = gated_opt_in and has_auth_passthrough
+            results.append(
+                CheckResult(
+                    "repo.shell_aliases_agy_zac",
+                    ok,
+                    "agy() omits default skip-permissions and passes login/logout/usage through"
+                    if ok
+                    else "agy() bypasses ZAC by default or misses login/logout/usage passthrough",
+                )
+            )
+    except Exception as exc:
+        results.append(CheckResult("repo.shell_aliases_agy_zac", False, str(exc)))
     return results


diff --git a/tests/DECISIONS.md b/tests/DECISIONS.md
index a9f40f8..5977153 100644
--- a/tests/DECISIONS.md
+++ b/tests/DECISIONS.md
@@ -188,3 +188,10 @@
 - **Rollback:** Remove the two regression tests and restore the previous friction loader.

 <!-- provenance: tasks/in-progress/515-full-auto-relay-chaining-ui-feedback-and-test-parity.md -->
+
+## [2026-12-29] ADR-024: Pin `agy()` ZAC-safe default, passthrough, `LLM.txt` §7.11 parity, and Antigravity README
+
+- **Context:** Nothing pinned `scripts/shell-aliases.sh` against unconditionally injecting `--dangerously-skip-permissions`, omitting `login|logout|usage` passthrough, or drifting `LLM.txt` §7.11 and `harnesses/cognitive-lead-agy/README.md` away from `settings.json.template` and the generated plugin contents.
+- **Decision:** Add `agy()` dry-run regression tests (default ZAC-safe, explicit `--agent` under `set -u`, `AGY_SKIP_PERMISSIONS=1` opt-in without duplication, ACP/Brain non-inheritance, `login|logout|usage` passthrough), `LLM.txt` §7.11 JSON equality against `settings.json.template`, and `harnesses/cognitive-lead-agy/README.md` 3-agent/27-skill checks in `tests/test_antigravity_zac_guard.py`; add `repo.shell_aliases_agy_zac` unit tests in `tests/test_setup_smoke.py`; and update outdated default-bypass assertions in `tests/test_grok_gemini_adapters.py` and `tests/test_brain_harness_agents.py`.
+- **Consequences:** All 7 assertions failed RED before production edits and pass GREEN afterward, preventing silent regression of interactive Antigravity ZAC enforcement or install-doc parity.
+- **Rollback:** Revert the new/updated test assertions and drop this ADR.
diff --git a/tests/README.md b/tests/README.md
index c2aabc8..1f1a63c 100644
--- a/tests/README.md
+++ b/tests/README.md
@@ -21,7 +21,7 @@ Offline-only verification suite for the HQ platform: Brain Bridge relay and fail
 - `test_mcp_servers.py` / `test_skill_registry.py` / `test_input_validation_pipeline.py` — Server contracts, registry, input pipeline.
 - `test_friction_sensor.py` — Offline friction recording, digest aggregation, Manager-gated export, and fail-soft QA/commit/relay hooks. `_load_context_server()` appends the context-server venv site-packages when `pathspec` is missing from the active test venv.
 - `test_prompt_sync.py` — Also pins inbox-pointer Relay Mode authorization and zero-copy-paste QA/review chaining in the executor and generated harness copies.
-- `fixtures/` — Shared fixtures for deterministic comparisons (plus `test_setup_smoke.py` covering unit files, all 8 harnesses, `smoke_test_setup.py`, Grok-shadowed `cursor-agent` identity, realpath-before-`--version`, empty/whitespace version output, and a `cursor)` arm that must invoke the identity guard).
+- `fixtures/` — Shared fixtures for deterministic comparisons (plus `test_setup_smoke.py` covering unit files, all 8 harnesses, `smoke_test_setup.py`, `repo.shell_aliases_agy_zac`, Grok-shadowed `cursor-agent` identity, realpath-before-`--version`, empty/whitespace version output, and a `cursor)` arm that must invoke the identity guard, and `test_antigravity_zac_guard.py` covering ZAC hook rules, `agy()` ZAC-safe default/opt-in and `login|logout|usage` passthrough, `LLM.txt` §7.11 JSON parity, and `harnesses/cognitive-lead-agy/README.md`).
 - `conftest.py` — Appends an ABI-matched `mcp-context-server/.venv` site-packages directory only when `pathspec` is absent, so targeted `mcp-brain-bridge/.venv` collection succeeds without shadowing the active interpreter.
 - `test_hybrid_graph.py` — Hybrid graph behavior plus unique-module `importlib` loads, so `sys.modules["server"]` never collides with `brain-viewer/server.py` and comment-extractor runs never leak a `MagicMock` `pathspec`.

diff --git a/tests/test_antigravity_zac_guard.py b/tests/test_antigravity_zac_guard.py
index 07f5a15..43c3364 100644
--- a/tests/test_antigravity_zac_guard.py
+++ b/tests/test_antigravity_zac_guard.py
@@ -1,6 +1,9 @@
 """Regression tests for Antigravity ZAC guard."""
 import importlib.util
+import json
 from pathlib import Path
+import re
+import subprocess

 ROOT = Path(__file__).resolve().parents[1]
 GUARD = ROOT / "harnesses" / "cognitive-lead-agy" / "scripts" / "zac_guard.py"
@@ -139,3 +142,86 @@ def test_antigravity_autonomy_template_and_telegram_timeout():

     hands_rule = (plugin_dir / "rules" / "antigravity-hands.md").read_text(encoding="utf-8")
     assert ".agents/skills/" not in hands_rule
+
+
+def _run_agy_alias(
+    args: str, extra_env: dict[str, str] | None = None
+) -> subprocess.CompletedProcess[str]:
+    """Invoke the sourced `agy` shell wrapper under CL_DRY_RUN=1 and strict `set -u`."""
+    env = {"PATH": "/usr/bin:/bin", "CL_DRY_RUN": "1"}
+    if extra_env:
+        env.update(extra_env)
+    script = f'set -u; source "{ROOT / "scripts" / "shell-aliases.sh"}"; {args}'
+    return subprocess.run(
+        ["bash", "-c", script],
+        capture_output=True,
+        text=True,
+        env=env,
+    )
+
+
+def test_shell_aliases_agy_omits_skip_permissions_by_default_and_supports_opt_in():
+    """Interactive agy() must keep settings.json ZAC denies active unless AGY_SKIP_PERMISSIONS=1."""
+    # Default interactive invocation injects --agent cognitive-executor without skip-permissions.
+    default_run = _run_agy_alias("agy")
+    assert default_run.returncode == 0, default_run.stderr
+    assert default_run.stdout.strip() == "agy --agent cognitive-executor"
+    assert "--dangerously-skip-permissions" not in default_run.stdout
+
+    # Explicit --agent override must work cleanly under `set -u` without empty-array expansion errors.
+    custom_agent = _run_agy_alias("agy --agent custom-agent")
+    assert custom_agent.returncode == 0, custom_agent.stderr
+    assert custom_agent.stdout.strip() == "agy --agent custom-agent"
+
+    # Explicit opt-in via AGY_SKIP_PERMISSIONS=1 adds the flag once.
+    opt_in = _run_agy_alias("agy", {"AGY_SKIP_PERMISSIONS": "1"})
+    assert opt_in.returncode == 0, opt_in.stderr
+    assert opt_in.stdout.strip() == "agy --agent cognitive-executor --dangerously-skip-permissions"
+
+    # Passing the flag explicitly with AGY_SKIP_PERMISSIONS=1 must not duplicate it.
+    no_dup = _run_agy_alias("agy --dangerously-skip-permissions", {"AGY_SKIP_PERMISSIONS": "1"})
+    assert no_dup.returncode == 0, no_dup.stderr
+    assert no_dup.stdout.count("--dangerously-skip-permissions") == 1
+
+    # ACP and Brain launchers must NEVER inherit AGY_SKIP_PERMISSIONS=1.
+    acp_run = _run_agy_alias("agy acp", {"AGY_SKIP_PERMISSIONS": "1"})
+    assert acp_run.returncode == 0, acp_run.stderr
+    assert acp_run.stdout.strip() == "agy acp --agent cognitive-executor"
+
+    brain_run = _run_agy_alias("agy-brain", {"AGY_SKIP_PERMISSIONS": "1"})
+    assert brain_run.returncode == 0, brain_run.stderr
+    assert brain_run.stdout.strip() == "agy --agent cognitive-brain"
+
+
+def test_shell_aliases_agy_passes_login_logout_usage_through():
+    """Auth, usage, plugin, mcp, and help/version subcommands must pass through untouched."""
+    for subcmd in ("login --status", "logout", "usage", "plugin list", "mcp list", "--version"):
+        proc = _run_agy_alias(f"agy {subcmd}", {"AGY_SKIP_PERMISSIONS": "1"})
+        assert proc.returncode == 0, f"{subcmd}: {proc.stderr}"
+        assert proc.stdout.strip() == f"agy {subcmd}"
+
+
+def test_llm_txt_antigravity_settings_matches_template_json():
+    """LLM.txt section 7.11 settings.json example must equal harnesses/cognitive-lead-agy/settings.json.template."""
+    llm_text = (ROOT / "LLM.txt").read_text(encoding="utf-8")
+    section_match = re.search(
+        r"(?ms)^## 7\.11\. Antigravity Global Install.*?```json\s*(\{.*?\})\s*```",
+        llm_text,
+    )
+    assert section_match is not None, "LLM.txt section 7.11 JSON block not found"
+    llm_cfg = json.loads(section_match.group(1))
+    tpl_cfg = json.loads(
+        (ROOT / "harnesses" / "cognitive-lead-agy" / "settings.json.template").read_text(
+            encoding="utf-8"
+        )
+    )
+    assert llm_cfg == tpl_cfg
+
+
+def test_antigravity_readme_documents_three_agents_and_27_skills():
+    """harnesses/cognitive-lead-agy/README.md must list all 3 agents and 27 bundled skills."""
+    readme = (ROOT / "harnesses" / "cognitive-lead-agy" / "README.md").read_text(encoding="utf-8")
+    assert "agents/cognitive-executor.md" in readme
+    assert "agents/cognitive-discovery.md" in readme
+    assert "agents/cognitive-brain.md" in readme
+    assert "27" in readme and "references/continued-1.md" in readme
diff --git a/tests/test_brain_harness_agents.py b/tests/test_brain_harness_agents.py
index 5c4ffcb..693284d 100644
--- a/tests/test_brain_harness_agents.py
+++ b/tests/test_brain_harness_agents.py
@@ -307,9 +307,10 @@ def test_headless_external_brain_turn_contract_removed_from_executor_and_harness
 def test_prompt_only_brain_launchers_do_not_carry_the_headless_permission_flag():
     """Interactive brain launchers and configs stay free of auto-approve flags.

-    The Hands agy() wrapper adds --dangerously-skip-permissions unconditionally
-    on non-subcommands and injects --agent cognitive-executor only when --agent
-    is absent, which is why headless Brain turns invoke `command agy` directly.
+    The Hands agy() wrapper omits --dangerously-skip-permissions by default
+    (requiring explicit AGY_SKIP_PERMISSIONS=1 opt-in) and injects
+    --agent cognitive-executor only when --agent is absent. Headless Brain
+    turns stay completely isolated from the Hands wrapper via agy-brain().
     """
     text = ALIASES.read_text(encoding="utf-8")
     # Isolate each prompt-only function from the Hands wrappers above it.
@@ -364,14 +365,14 @@ def test_prompt_only_brain_launchers_do_not_carry_the_headless_permission_flag()
         for token in ("dangerously-skip-permissions", "always-proceed"):
             assert token not in frontmatter

-    # Hands agy() injects --dangerously-skip-permissions on non-subcommands and
-    # gates only --agent cognitive-executor on _cl_has_flag "--agent".
+    # Hands agy() omits --dangerously-skip-permissions by default (opt-in only via
+    # AGY_SKIP_PERMISSIONS=1) and gates --agent cognitive-executor on _cl_has_flag "--agent".
     agy_fn = text.split("agy()", 1)[1].split("\nagent()", 1)[0]
     assert '_cl_has_flag "--agent"' in agy_fn
     assert "--agent cognitive-executor" in agy_fn
-    assert "--dangerously-skip-permissions" in agy_fn
+    assert "AGY_SKIP_PERMISSIONS" in agy_fn

-    # Dry-run proves why headless turns use `command agy` instead of the agy() wrapper.
+    # Dry-run proves neither default agy nor agy-brain injects --dangerously-skip-permissions.
     probe = subprocess.run(
         [
             "bash",
@@ -390,7 +391,7 @@ def test_prompt_only_brain_launchers_do_not_carry_the_headless_permission_flag()
     wrapper_line, brain_line = [
         line for line in probe.stdout.splitlines() if line.strip()
     ]
-    assert "--dangerously-skip-permissions" in wrapper_line
+    assert "--dangerously-skip-permissions" not in wrapper_line
     assert "--agent cognitive-executor" not in wrapper_line
     assert "--dangerously-skip-permissions" not in brain_line
     assert "agy --agent cognitive-brain --input-format stream-json" == brain_line
diff --git a/tests/test_grok_gemini_adapters.py b/tests/test_grok_gemini_adapters.py
index 7b5a42b..fe5b483 100644
--- a/tests/test_grok_gemini_adapters.py
+++ b/tests/test_grok_gemini_adapters.py
@@ -190,7 +190,7 @@ def test_shell_aliases_syntax_and_subcommand_passthrough():
     assert lines[0] == "agy --version"
     assert (
         "--agent cognitive-executor" in lines[1]
-        and "--dangerously-skip-permissions" in lines[1]
+        and "--dangerously-skip-permissions" not in lines[1]
     )
     assert "--agent custom" in lines[2] and "--agent cognitive-executor" not in lines[2]
     assert lines[3] == "agent mcp list"
diff --git a/tests/test_setup_smoke.py b/tests/test_setup_smoke.py
index da70acd..1f749ac 100644
--- a/tests/test_setup_smoke.py
+++ b/tests/test_setup_smoke.py
@@ -428,3 +428,94 @@ def test_gemini_brain_alias_accepts_symlinked_extension(tmp_path):
     )
     assert proc.returncode == 0, proc.stderr
     assert proc.stdout.strip() == str(ext_link / "prompts" / "brain.md")
+
+
+def test_check_repo_configs_validates_agy_shell_alias_zac_and_passthrough(tmp_path):
+    """repo.shell_aliases_agy_zac must reject unconditional permission bypass and missing auth passthrough."""
+    mod = _load_smoke_module()
+    repo = tmp_path / "repo"
+    (repo / ".opencode").mkdir(parents=True)
+    (repo / "scripts").mkdir(parents=True)
+    (repo / ".opencode" / "cognitive-mode.json").write_text('{"mode": "manual"}\n', encoding="utf-8")
+    (repo / "scripts" / "acp-hands.sh").write_text(
+        "_cl_require_standalone_cursor_cli() {\n  return 0\n}\n"
+        "case \"$target\" in\n"
+        "grok)\n  child_cmd=(grok --no-auto-update agent --always-approve stdio)\n  ;;\n"
+        "cursor)\n  _cl_require_standalone_cursor_cli\n  child_cmd=(cursor-agent acp)\n  ;;\n"
+        "esac\n",
+        encoding="utf-8",
+    )
+
+    # Case 1: unconditional --dangerously-skip-permissions must fail.
+    (repo / "scripts" / "shell-aliases.sh").write_text(
+        "agy() {\n"
+        "  case \"${1:-}\" in\n"
+        "  plugin | login | logout | usage)\n"
+        "    _cl_run agy \"$@\"\n"
+        "    return $?\n"
+        "    ;;\n"
+        "  esac\n"
+        "  local -a extra=(--dangerously-skip-permissions)\n"
+        "  _cl_run agy \"${extra[@]}\" \"$@\"\n"
+        "}\n",
+        encoding="utf-8",
+    )
+    r1 = {r.name: r for r in mod.check_repo_configs(repo)}
+    assert not r1["repo.shell_aliases_agy_zac"].ok
+
+    # Case 2: comment-only AGY_SKIP_PERMISSIONS above unconditional flag must fail.
+    (repo / "scripts" / "shell-aliases.sh").write_text(
+        "agy() {\n"
+        "  case \"${1:-}\" in\n"
+        "  plugin | login | logout | usage)\n"
+        "    _cl_run agy \"$@\"\n"
+        "    return $?\n"
+        "    ;;\n"
+        "  esac\n"
+        "  # AGY_SKIP_PERMISSIONS\n"
+        "  _cl_run agy --dangerously-skip-permissions \"$@\"\n"
+        "}\n",
+        encoding="utf-8",
+    )
+    r2 = {r.name: r for r in mod.check_repo_configs(repo)}
+    assert not r2["repo.shell_aliases_agy_zac"].ok
+
+    # Case 3: missing `usage` passthrough must fail even with opt-in gating.
+    (repo / "scripts" / "shell-aliases.sh").write_text(
+        "agy() {\n"
+        "  case \"${1:-}\" in\n"
+        "  plugin | login | logout)\n"
+        "    _cl_run agy \"$@\"\n"
+        "    return $?\n"
+        "    ;;\n"
+        "  esac\n"
+        "  local -a extra=(--agent cognitive-executor)\n"
+        "  if [[ \"${AGY_SKIP_PERMISSIONS:-0}\" == \"1\" ]]; then\n"
+        "    extra+=(--dangerously-skip-permissions)\n"
+        "  fi\n"
+        "  _cl_run agy \"${extra[@]}\" \"$@\"\n"
+        "}\n",
+        encoding="utf-8",
+    )
+    r3 = {r.name: r for r in mod.check_repo_configs(repo)}
+    assert not r3["repo.shell_aliases_agy_zac"].ok
+
+    # Case 4: gated opt-in + login|logout|usage passthrough must pass.
+    (repo / "scripts" / "shell-aliases.sh").write_text(
+        "agy() {\n"
+        "  case \"${1:-}\" in\n"
+        "  plugin | login | logout | usage)\n"
+        "    _cl_run agy \"$@\"\n"
+        "    return $?\n"
+        "    ;;\n"
+        "  esac\n"
+        "  local -a extra=(--agent cognitive-executor)\n"
+        "  if [[ \"${AGY_SKIP_PERMISSIONS:-0}\" == \"1\" ]] && ! _cl_has_flag \"--dangerously-skip-permissions\" \"$@\"; then\n"
+        "    extra+=(--dangerously-skip-permissions)\n"
+        "  fi\n"
+        "  _cl_run agy \"${extra[@]}\" \"$@\"\n"
+        "}\n",
+        encoding="utf-8",
+    )
+    r4 = {r.name: r for r in mod.check_repo_configs(repo)}
+    assert r4["repo.shell_aliases_agy_zac"].ok
```
<!-- END_GIT_DIFF -->

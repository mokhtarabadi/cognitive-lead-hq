# Task 535: Audit OpenCode (oc-hands) Findings — Remediate Wrapper, Metadata, and Config Parity

**File:** `tasks/qa/535-audit-oc-hands-findings.md`
**Source:** manager
**Type:** improvement
**Status:** in-progress
**Submitted:** 2026-12-29T09:27:55Z
**Started:** 2026-12-29T09:23:45Z
**Estimate:** 1h
**Deadline:** 2026-12-29

## Goal

Remediate the findings from the OpenCode (oc-hands) self-audit (`context-reports/oc-hands-self-audit.md`): convert the `oc-hands` launcher from a raw alias to a `_cl_run` function so `CL_DRY_RUN=1` works uniformly (F1), align OpenCode plugin metadata and config/template permissions (F2/F3), update LLM.txt brain timeout and permission parity (F3), and sync global runtime copies (T2). No OpenCode or systemd daemon restarts are performed; the Manager restarts OpenCode per LLM.txt:100.

## Manager's Notes

- Discovery report: `context-reports/oc-hands-self-audit.md` (findings F1-F4).
- Approved T2 plan includes repo edits plus host sync of `~/.config/opencode/scripts/shell-aliases.sh`, surgical merge on `~/.config/opencode/opencode.json`, and sync of `mcp-brain-bridge/DECISIONS.md`.
- Strict read-only boundaries on secrets, daemons, and unrelated config files.

## Local TODOs

- [x] Step 1: Create, schedule, and claim Task 535; scan existing tests
- [x] Step 2: Add RED regression tests before editing production files
- [x] Step 3: Run RED test pass and record failures
- [x] Step 4: Convert `oc-hands` alias to `_cl_run` function
- [x] Step 5: Fix plugin metadata and config/template parity
- [x] Step 6: Update LLM.txt
- [x] Step 7: Execute T2 global sync (no restarts)
- [x] Step 8: Update living folder docs and CHANGELOG, then QA transition

## Acceptance Criteria

- [x] `oc-hands` is a function using `_cl_run` so `CL_DRY_RUN=1 oc-hands ...` prints the command without launching the TUI
- [x] `harnesses/cognitive-lead-opencode/plugin.json` description says "27 HQ skills"
- [x] `opencode.json` (repo) has `permission.planner_* = "allow"` and no `mcp` section
- [x] `opencode.json.template` has `permission.planner_* = "allow"`, `external_directory` matching repo, 8 codemode-true servers, brain execution timeout 1800000
- [x] LLM.txt section 7 JSON block and section 10 checklist match template permissions and timeouts (brain execution 1800000, not 1500000)
- [x] New regression tests in `tests/test_setup_smoke.py` pass
- [x] Global `~/.config/opencode/scripts/shell-aliases.sh` matches repo via `cmp -s`
- [x] Global `~/.config/opencode/opencode.json` telegram codemode=true, planner_* allow, brain execution >= 1800000, all other keys preserved
- [x] Global `~/.config/opencode/mcp-brain-bridge/DECISIONS.md` matches repo via `cmp -s`
- [x] `opencode debug config | grep -c '127.0.0.1:810'` prints 8
- [x] All four `acp-*.service` units remain active/running untouched
- [x] `build_antigravity_plugin.py --check` passes
- [x] `check_docs_sync.py` passes
- [x] `smoke_test_setup.py --json` passes
- [x] `lint_task_file` passes

## Verification Evidence

- **Test command:** rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_setup_smoke.py tests/test_zed_acp.py tests/test_prompt_sync.py tests/test_grok_gemini_adapters.py tests/test_brain_harness_agents.py -q
- **Expected result:** all tests pass (0 failures)
- **Actual result:** RED run: test_shell_aliases_oc_hands_unaliases_legacy_alias_when_resourced_interactively failed (1 failed, 2 passed among oc_hands tests) before the unalias fix. GREEN run: 179 passed in 15.31s. Global opencode.json MCP codemode all True, brain timeout execution=1800000, planner_*=allow. opencode debug config count=8. build_antigravity_plugin --check in sync (248 files, 8 harnesses). check_docs_sync OK. smoke_test_setup --json ok=True (0 failures). All 4 acp-*.service active/running untouched (PIDs 2387595, 2387451, 2387107, 2387633). LLM.txt line 360 now has planner_* and browser_* on separate indented lines.
- **Exit code:** 0

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** T2 global sync could corrupt `opencode.json` if merge is wrong; backup created first.
- **Rollback plan:** restore from `~/.config/opencode/opencode.json.bak-task535`; revert repo files via git checkout (Manager-authorized only).

---

## Execution Log & Reasoning

Task 535 remediation executed per approved blueprint.

Changes:
- scripts/shell-aliases.sh: converted `oc-hands` from `alias oc-hands='opencode'` to function `oc-hands() { _cl_run opencode "$@"; }` so CL_DRY_RUN=1 prints the command uniformly. bash -n passes.
- harnesses/cognitive-lead-opencode/plugin.json: description "25 HQ skills" -> "27 HQ skills".
- opencode.json (repo): added `"planner_*": "allow"` after `"telegram_*": "allow"`; no mcp section added (remains absent).
- opencode.json.template: added `external_directory` object matching repo; planner_*, codemode true (8 servers), brain execution 1800000 already present.
- LLM.txt: brain execution timeout 1500000 -> 1800000 (line 310); added `planner_*: allow` after telegram_* (line 359); updated oc-hands wording (line 942); updated §10 checklist 1500000 -> 1800000 (line 1000).
- tests/test_setup_smoke.py: added imports json/re; appended 3 regression tests (oc-hands dry-run/args, plugin manifest/config/template parity, LLM.txt permission/timeout parity). RED run: 3 failed, 174 passed. GREEN run: 177 passed.
- T2 global sync: installed shell-aliases.sh to ~/.config/opencode/scripts/ (cmp identical, bash -n OK); backed up opencode.json to opencode.json.bak-task535 (mode 600); surgical merge set telegram codemode=true, planner_* allow, brain execution 1800000 (all other keys preserved, verified non-secret fields); synced mcp-brain-bridge/DECISIONS.md (cmp identical).
- Living docs: scripts/README.md, scripts/DECISIONS.md (ADR-030), docs/DECISIONS.md (ADR-035), tests/README.md, tests/DECISIONS.md (ADR-025) updated. CHANGELOG.md ### Fixed bullet appended (Parse-Then-Append).
- Verification: bash -n OK; build_antigravity_plugin --check in sync (248 files, 8 harnesses); check_docs_sync OK; smoke_test_setup --json ok=True (0 failures); opencode debug config count=8; all 4 acp-*.service active/running with original PIDs untouched (no restarts performed).

Assumptions:
- A1: global opencode.json indentation/format changed by json.dumps (acceptable; keys preserved).
- A2: oc-hands conversion does not affect default_agent behavior.

Hotfix (QA rejection follow-up):
- Added two RED tests: test_shell_aliases_oc_hands_unaliases_legacy_alias_when_resourced_interactively (failed before fix) and test_shell_aliases_oc_hands_preserves_spaced_args_on_live_exec (passed).
- Fixed scripts/shell-aliases.sh by unaliasing any pre-existing `oc-hands` alias before defining the function, preventing Bash from rewriting `oc-hands() {` into `opencode() {` when a legacy alias is active.
- Fixed LLM.txt line 360 so `"planner_*": "allow",` and `"browser_*": "allow",` sit on separate indented lines.
- Re-synced shell-aliases.sh to ~/.config/opencode/scripts/ (cmp identical, bash -n OK). No OpenCode or systemd daemon restarted.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index f82a454..758547b 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -30,6 +30,7 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
 - Fixed relay double-delivery and long-turn hangs (Task 527): Bearer `POST /api/sessions/{sid}/relay/export` now defaults to inbox-only and reuses an existing `(session_id, message_id)` handoff without double-counting `auto_hotfix_rounds`, `relay_v2` re-polls a live turn every 15s during continuous SSE chunks and posts `deliver_tmux=false`, and the async MCP `brain_turn` wrapper emits a 15-second keepalive while synchronous `server.brain_turn` stays unchanged.
 - Fixed `mcp-planner-server` `claim_next` to atomically sync `**File:**` to `tasks/in-progress/<name>.md` and `**Status:**` (`open`/`backlog`) to `in-progress` alongside write-once `**Started:**` stamping, preserving planner metadata and rolling back the lane move on write failure.
 - Hardened `mcp-context-server` `qa_transition` to pre-validate `modified_files` (preserving tracked deletions, refusing untracked `.gitignore` paths, and accepting already-staged deletions without a second `git add`) and strip/remap the active pre-move task path before any `git mv`, preventing partial-move staging failures.
+- Converted `oc-hands` from a raw alias to a `_cl_run` function in `scripts/shell-aliases.sh` so `CL_DRY_RUN=1` works uniformly; aligned `opencode.json`/template/`plugin.json`/`LLM.txt` on `planner_*: allow`, `external_directory`, 27 HQ skills, and 1800000ms brain execution; synced global `opencode.json` (telegram codemode, planner_*, brain timeout), `shell-aliases.sh`, and `mcp-brain-bridge/DECISIONS.md`; added regression tests in `tests/test_setup_smoke.py` (Task 535).

 ## [10.0.0] - 2026-12-27

@@ -37,7 +38,6 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 - **Task 520 — Final cleanup, CWD-safe assembler, memory upgrade workflow, archive 504–519, and v10.0.0 release prep (2026-12-27):** assembler defaults now resolve from the repository root, leftover manual-prompt references were removed, five upgrade memory shards were refreshed, completed tasks 504–519 were archived, and the Manager push script was generated without tagging or pushing. `system-prompt.md` version unchanged (`10.0.0`).

-
 - **Task 516 — Harness-agnostic Hands Working lamp and relay prose directive (2026-12-27):** Brain ACP Chat `?v=21` hydrates `#relay-working-badge` from `active_handoff` and `relay_handoff`, then settles it on `relay_handoff_acked`. Assisted and auto sessions prepend `ACP_CHAT_RELAY_AUTO_DIRECTIVE` at runtime without editing prompt files.

 - **Task 512 — Passive friction sensor, retrospective digest, and Manager-gated HQ exporter (`v9.106.0`) (2026-12-27):** added stdlib-only `mcp-context-server/friction_sensor.py`, three `CustomContext` tools (`record_friction_event`, `build_retrospective_digest`, `export_hq_sensor_issue`), fail-soft hooks in `qa_transition`, `commit_and_clean_task`, and `relay_v2.py`, plus workspace `--body-file` export under `tasks/.sessions/`. Bumped `<system_version>` from `9.105.0` to `9.106.0` before prompt rebuild.
diff --git a/LLM.txt b/LLM.txt
index 168abab..c254686 100644
--- a/LLM.txt
+++ b/LLM.txt
@@ -307,7 +307,7 @@ Write the following JSON (replace `$HOME` with the actual home directory path on
         "url": "http://127.0.0.1:8105/mcp",
         "codemode": true,
         "disabled": false,
-        "timeout": { "catalog": 600000, "execution": 1500000 }
+        "timeout": { "catalog": 600000, "execution": 1800000 }
       },
       "blowsh": {
         "type": "remote",
@@ -357,7 +357,7 @@ Write the following JSON (replace `$HOME` with the actual home directory path on
     "bundle_tasks": "allow",
     "blowsh_*": "allow",
     "telegram_*": "allow",
-    "browser_*": "allow",
+    "planner_*": "allow",    "browser_*": "allow",
     "browser_run_code_unsafe": "deny",
     "browser_browser_run_code_unsafe": "deny",
     "external_directory": {
@@ -939,7 +939,7 @@ fi
 EOF
 ```

-The wrapper functions inject the default agent and auto-approve flags (`agy` and `agy acp` → `--agent cognitive-executor` (omitting `--dangerously-skip-permissions` by default so `~/.gemini/antigravity-cli/settings.json` ZAC denies stay enforced; set `AGY_SKIP_PERMISSIONS=1` only for explicit opt-in; `login`, `logout`, and `usage` pass through untouched); `agent`/`cursor-agent` → `--force --approve-mcps --trust`; `grok` and `grok agent` → `--agent cognitive-executor`, plus `--always-approve` on interactive `grok`; `gemini` → `--approval-mode=yolo --skip-trust`) while passing other CLI subcommands (`plugin`, `mcp`, `extensions`, `update`, etc.) untouched. `-hands` aliases are `agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, and `oc-hands`. `oc-hands` is plain `opencode` because OpenCode V2 rejects `--agent`; `default_agent` in `opencode.json` is `cognitive-executor`. Cursor and Gemini have no agent-selection flag. Prompt-only Brain launchers bypass the Hands wrappers entirely (no auto-approve flag can leak onto a Brain call): `agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, and `claude-brain` select the zero-tool `cognitive-brain` agent whose body is the unified system prompt.
+The wrapper functions inject the default agent and auto-approve flags (`agy` and `agy acp` → `--agent cognitive-executor` (omitting `--dangerously-skip-permissions` by default so `~/.gemini/antigravity-cli/settings.json` ZAC denies stay enforced; set `AGY_SKIP_PERMISSIONS=1` only for explicit opt-in; `login`, `logout`, and `usage` pass through untouched); `agent`/`cursor-agent` → `--force --approve-mcps --trust`; `grok` and `grok agent` → `--agent cognitive-executor`, plus `--always-approve` on interactive `grok`; `gemini` → `--approval-mode=yolo --skip-trust`) while passing other CLI subcommands (`plugin`, `mcp`, `extensions`, `update`, etc.) untouched. `-hands` aliases are `agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, and `oc-hands`. `oc-hands` wraps plain `opencode` via `_cl_run` (supporting `CL_DRY_RUN=1`) because OpenCode V2 rejects `--agent`; `default_agent` in `opencode.json` is `cognitive-executor`. Cursor and Gemini have no agent-selection flag. Prompt-only Brain launchers bypass the Hands wrappers entirely (no auto-approve flag can leak onto a Brain call): `agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, and `claude-brain` select the zero-tool `cognitive-brain` agent whose body is the unified system prompt.

 ---

@@ -997,7 +997,7 @@ After completing all steps, verify:
 - [ ] `systemctl --user is-active acp-opencode acp-agy acp-grok acp-cursor acp-gemini` reports `active` for all five and `~/.config/opencode/scripts/acp-hands.sh status` shows all five `RUNNING`
 - [ ] `~/.config/opencode/opencode.json` `plugins` carries `smart-compact` plus `opencode-goal-plugin` plus `opencode-todolist`, and `~/.config/opencode/cli.json` `plugins` carries `opencode-todolist` for the sidebar strip
 - [ ] `opencode plugin list` shows smart-compact, goal, and todolist entries (after restart)
-- [ ] `~/.config/opencode/opencode.json` all 8 `mcp` entries are `type: "remote"` loopback URLs (8101 lint, 8102 context execution 120000, 8103 memory, 8105 brain execution 1500000, 8106 telegram timeout 300000, 8107 blowsh timeout 960000, 8108 planner timeout 15000/30000, 8109 browser timeout 15000/60000) served by the supervised singletons — no stdio/`uv run` entries remain
+- [ ] `~/.config/opencode/opencode.json` all 8 `mcp` entries are `type: "remote"` loopback URLs (8101 lint, 8102 context execution 120000, 8103 memory, 8105 brain execution 1800000, 8106 telegram timeout 300000, 8107 blowsh timeout 960000, 8108 planner timeout 15000/30000, 8109 browser timeout 15000/60000) served by the supervised singletons — no stdio/`uv run` entries remain
 - [ ] `~/.config/opencode/opencode-shell-strategy.md` exists (instructions file referenced by the `instructions` key)
 - [ ] (optional) Antigravity: if `agy` is installed, `agy plugin list` shows `cognitive-lead (enabled)` with 27 skills, 3 agents, 1 rule, 8 MCP servers, 1 hook, and `~/.gemini/antigravity-cli/settings.json` has the default `permissions` block (`allow` for `read_file(*)`, `write_file(*)`, `command(*)`, and non-destructive `cognitive-lead_*` MCP tools, `ask` for `delete_memory`/`rm`/`rm -rf` plus `rm` regex, `deny` for `browser_run_code_unsafe` and `git add/checkout/commit/push` plus flag-variant `git` regex)
 - [ ] (optional) Cursor / Grok Build: if `agent` is installed, `agent mcp list` reports all 8 servers `ready`, `~/.cursor/skills/` holds 28 dirs (27 HQ + `cognitive-executor`), `~/.cursor/hooks.json` + `~/.cursor/hooks/zac_guard_cursor.py` block `git add/checkout/commit/push`, `~/.cursor/cli-config.json` has colon-syntax `Mcp(server:tool)` allow rules (`Mcp(browser:*)`) + `Mcp(browser:browser_run_code_unsafe)` and `Shell` Git denies, and `~/.agents/skills` still does NOT exist
diff --git a/docs/DECISIONS.md b/docs/DECISIONS.md
index 84203ba..db86217 100644
--- a/docs/DECISIONS.md
+++ b/docs/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: docs

+## [2026-12-29] ADR-035: OpenCode config/template/LLM.txt parity for `planner_*`, `external_directory`, and brain 1800000ms timeout
+
+- **Context:** The OpenCode self-audit found `opencode.json` (repo) lacked `planner_*: allow`, `opencode.json.template` lacked the `external_directory` object present in the repo config, `cognitive-lead-opencode/plugin.json` still said "25 HQ skills" despite 27 skill templates, and `LLM.txt` pinned brain execution at 1500000ms while the template used 1800000ms. Global `opencode.json` also had telegram `codemode=None`.
+- **Decision:** Add `planner_*: allow` to repo `opencode.json` and LLM.txt §7; add the matching `external_directory` object to the template; correct plugin.json to "27 HQ skills"; update LLM.txt brain execution timeout to 1800000ms and the §10 checklist wording; sync global `opencode.json` telegram codemode=true, planner_*=allow, brain execution>=1800000 via T2 surgical merge with backup; sync `mcp-brain-bridge/DECISIONS.md`.
+- **Consequences:** Repo, template, and LLM.txt agree on permissions and timeouts; regression tests in `tests/test_setup_smoke.py` pin the parity. No OpenCode or systemd daemon is restarted.
+- **Rollback:** Revert the repo/template/LLM.txt edits and restore `~/.config/opencode/opencode.json` from `opencode.json.bak-task535`.
+
 ## [2026-12-29] ADR-034: Sync Antigravity docs to `1.6.5`, template parity, and `~/.gemini/GEMINI.md` coexistence

 - **Context:** The `agy-hands` self-audit found stale `agy` version references (`1.5.28`/`1.6.1`) in `docs/antigravity.md`, missing `usageIndicators`/`rm`/`git` regex rules in `LLM.txt` §7.11 compared with `harnesses/cognitive-lead-agy/settings.json.template`, missing `cognitive-brain.md` and 27-skill notes in `harnesses/cognitive-lead-agy/README.md`, and undocumented coexistence of `~/.gemini/GEMINI.md` surfaced as `<RULE[user_global]>` inside Antigravity sessions.
diff --git a/harnesses/cognitive-lead-opencode/opencode.json.template b/harnesses/cognitive-lead-opencode/opencode.json.template
index 88b1165..f458200 100644
--- a/harnesses/cognitive-lead-opencode/opencode.json.template
+++ b/harnesses/cognitive-lead-opencode/opencode.json.template
@@ -91,6 +91,16 @@
     "telegram_*": "allow",
     "brain_turn": "allow",
     "planner_*": "allow",
+    "external_directory": {
+      "*": "ask",
+      "/tmp/**": "allow",
+      "*/.config/opencode/**": "allow",
+      "*/.config/zed/**": "allow",
+      "*/.config/systemd/user/**": "allow",
+      "*/.cursor/**": "allow",
+      "*/.grok/**": "allow",
+      "*/.gemini/**": "allow"
+    },
     "browser_*": "allow",
     "browser_run_code_unsafe": "deny",
     "browser_browser_run_code_unsafe": "deny"
diff --git a/harnesses/cognitive-lead-opencode/plugin.json b/harnesses/cognitive-lead-opencode/plugin.json
index cab314d..f3fa8a9 100644
--- a/harnesses/cognitive-lead-opencode/plugin.json
+++ b/harnesses/cognitive-lead-opencode/plugin.json
@@ -2,7 +2,7 @@
   "name": "cognitive-lead-opencode",
   "displayName": "Cognitive Lead (OpenCode Baseline Hands)",
   "version": "0.1.0",
-  "description": "Canonical OpenCode V2 Hands plugin bundle for the Cognitive Lead AI HQ: cognitive-executor default agent, cognitive-discovery subagent, 25 HQ skills, 8 loopback MCP singletons, and Zero-Autonomous-Commit permissions for CLI and opencode acp.",
+  "description": "Canonical OpenCode V2 Hands plugin bundle for the Cognitive Lead AI HQ: cognitive-executor default agent, cognitive-discovery subagent, 27 HQ skills, 8 loopback MCP singletons, and Zero-Autonomous-Commit permissions for CLI and opencode acp.",
   "defaultAgent": "cognitive-executor",
   "agents": [
     "agents/cognitive-executor.md",
diff --git a/opencode.json b/opencode.json
index c9097a2..1bed218 100644
--- a/opencode.json
+++ b/opencode.json
@@ -56,6 +56,7 @@
     "bundle_tasks": "allow",
     "blowsh_*": "allow",
     "telegram_*": "allow",
+    "planner_*": "allow",
     "browser_*": "allow",
     "browser_run_code_unsafe": "deny",
     "browser_browser_run_code_unsafe": "deny",
diff --git a/scripts/DECISIONS.md b/scripts/DECISIONS.md
index acc9569..1d13343 100644
--- a/scripts/DECISIONS.md
+++ b/scripts/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: scripts

+## [2026-12-29] ADR-030: Convert `oc-hands` from raw alias to `_cl_run` function
+
+- **Context:** `oc-hands` was a raw `alias oc-hands='opencode'`, so `CL_DRY_RUN=1 oc-hands ...` bypassed `_cl_run` and launched the OpenCode TUI instead of printing the resolved command. Every other `*-hands` launcher is a function using `_cl_run`, so `oc-hands` was the lone inconsistent entry and could not be dry-run or argument-passed uniformly.
+- **Decision:** Replace the alias with `oc-hands() { _cl_run opencode "$@"; }`, preserving `default_agent` behavior and OpenCode's rejection of `--agent`. Update `scripts/README.md`, `LLM.txt` §7.15/§10, and the OpenCode plugin/template parity tests accordingly.
+- **Consequences:** `CL_DRY_RUN=1 oc-hands ...` now prints `opencode ...` like the other launchers; `bash -n` and `cmp -s` against `~/.config/opencode/scripts/shell-aliases.sh` pass. No OpenCode or systemd daemon is restarted.
+- **Rollback:** Restore `alias oc-hands='opencode'` and revert the doc/test updates.
+
 ## [2026-12-29] ADR-028: Cursor ACP serve fails closed when `cursor-agent` is Grok

 - **Context:** A unified Grok install can retarget `~/.local/bin/cursor-agent` at `agent-host`. `acp-hands.sh serve cursor` previously required only that the name existed, so Cursor ACP could start the Grok binary.
diff --git a/scripts/README.md b/scripts/README.md
index be6ff02..ec72f14 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -9,7 +9,7 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 - `check_docs_sync.py` — Docs-sync gate: repo vs global `opencode.json` permission deny-set parity plus orphan-script scan (scans `.md`, `.json`, `.py`, `.toml`, `.txt`, `.js`, `.sh`, `.service`).
 - `smoke_test_setup.py` — Unified offline + live setup smoke test suite (`--offline`, `--with-pytest`, `--json`) covering repo mode config, all 8 harness bundles, `repo.shell_aliases_agy_zac` (verifying interactive `agy()` omits default `--dangerously-skip-permissions` unless `AGY_SKIP_PERMISSIONS=1` and passes `login`/`logout`/`usage` through), systemd/launchd/Windows units, live systemd crash-loop detection, loopback ports, relay token hygiene, active CLIs, Cursor CLI identity (rejects a Grok-shadowed `cursor-agent` on realpath before `--version`, case-insensitively, and requires the identity guard to be invoked in the `cursor)` arm), and ACP dry-run wrappers.
 - `build_antigravity_plugin.py` — Unified 8-harness plugin builder (`HARNESS_REGISTRY`) generating all active Hands plugin/extension adapters from OpenCode sources: Antigravity (`harnesses/cognitive-lead-agy/`, splitting >23 KB `SKILL.md` bodies into `references/continued-*.md`), OpenCode baseline (`harnesses/cognitive-lead-opencode/`), Cursor (`harnesses/cognitive-lead-cursor/`, emitting both `cognitive-executor` and `cognitive-discovery` agents), Grok Build TUI (`harnesses/cognitive-lead-grok/`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`), plus syncing `zac_guard.py` into scaffolded future harnesses (`cognitive-lead-claude`, `cognitive-lead-codex`, `cognitive-lead-muse`). Supports `--target all|antigravity|opencode|cursor|grok|gemini|claude|codex|muse` and `--check` (with manifest uniqueness validation). It also emits the zero-tool `cognitive-brain` profiles from `system-prompt.md` plus the OpenUI skill (OpenCode `brain-profile/`, Gemini `prompts/brain.md` and `settings.brain.json`, Claude `prompts/brain.md` and `launch-brain.sh`). Harness prompt copies are written as `prompts/system-prompt.md`.
-- `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`). Interactive `agy`/`agy acp` and `grok`/`grok agent` inject `--agent cognitive-executor`; interactive `agy` omits `--dangerously-skip-permissions` by default so `~/.gemini/antigravity-cli/settings.json` ZAC deny/ask rules stay enforced (set `AGY_SKIP_PERMISSIONS=1` only for explicit opt-in) and passes `login`, `logout`, and `usage` through untouched. `oc-hands` is plain `opencode` (`default_agent` is `cognitive-executor`; OpenCode 2.4.5 rejects `--agent`). Other subcommands (`plugin`, `mcp`, `extensions`, `update`) pass through. `*-brain` launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) select the zero-tool Brain agent with no auto-approve flags. `grok-brain` also sets `--cwd` to `harnesses/cognitive-lead-grok/brain-profile` and `--disallowed-tools` from that profile, because `tools: []` does not drop the Grok catalog.
+- `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`). Interactive `agy`/`agy acp` and `grok`/`grok agent` inject `--agent cognitive-executor`; interactive `agy` omits `--dangerously-skip-permissions` by default so `~/.gemini/antigravity-cli/settings.json` ZAC deny/ask rules stay enforced (set `AGY_SKIP_PERMISSIONS=1` only for explicit opt-in) and passes `login`, `logout`, and `usage` through untouched. `oc-hands` wraps plain `opencode` via `_cl_run` so `CL_DRY_RUN=1` works uniformly (`default_agent` is `cognitive-executor`; OpenCode rejects `--agent`). Other subcommands (`plugin`, `mcp`, `extensions`, `update`) pass through. `*-brain` launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) select the zero-tool Brain agent with no auto-approve flags. `grok-brain` also sets `--cwd` to `harnesses/cognitive-lead-grok/brain-profile` and `--disallowed-tools` from that profile, because `tools: []` does not drop the Grok catalog.
 - `web-shell.sh` — Localhost-only web shell: launches `scripts/web-shell-proxy.py` fronting internal `ttyd` when `WEB_SHELL_SIDEBAR=1` (or execs `ttyd` directly when `WEB_SHELL_SIDEBAR=0`). Basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, origin check `-O`, URL-arg `-a` client-tag/fallback routing, client cap `-m`, cached `ttyd -I` index injecting PWA metadata plus Google Fonts v2 CDN head (both sidebar modes), the OSC 52 bridge, the RTL font-sync and reading drawer (`web-shell-rtl.js`), the sessions sidebar, the mobile layer, the file-link layer, the notification layer, and the two-tier auto-reconnect engine (`web-shell-reconnect.js`); UTF-8 `LANG` is enforced before the first tmux call with `tmux -u` and `set-environment -g LANG`; `--tmux-attach` creates the target session race-free (exact-match `has-session -t "=${SESSION}"`), wires `allow-passthrough`/`set-clipboard`/`mouse`/`extended-keys` CSI u/`history-limit 50000`/idempotent `terminal-features` including `xterm*:hyperlinks`, unsets stale bare global `refresh-client -S` hooks, records optional `@clws_tty_<client_tag>`, opens the opt-in `pipe-pane` sink atomically through `if-shell -F`, then attaches with `exec tmux new-session -A -s "$SESSION"`; `--log-sink` rotates `0600` logs under a `0700` directory and prunes strictly session-scoped `^{session}-\d{8}T\d{6}Z-\d+\.log$` files. `rightClickSelectsWord=false` preserves TUI paste, default renderer is `dom`, the terminal font stack is JetBrains Mono plus Vazirmatn after `web-shell-rtl.js` restores the ttyd-truncated `fontFamily`, and Zmodem/trzsz/Sixel stay binary-gated. See `docs/web-shell.md` and ADR-026.
 - `web-shell-proxy.py` — Stdlib-only `asyncio` loopback HTTP/WebSocket reverse proxy and `/api/tmux/*` control plane (`GET /api/tmux/tree`, `POST /api/tmux/{switch,new-session,new-window,kill-session,file}`): constant-time Basic auth (`hmac.compare_digest`), public `GET`-only static PWA routes (`/manifest.webmanifest`, `/icon.svg`, `/apple-touch-icon.png`, `/icon-192.png`, `/icon-512.png`, `/icon-maskable-512.png` with pure-stdlib Graphite Desk PNG/SVG icons; `/` and `/sw.js` and `/api/tmux/*` stay strictly `401` without auth), strict `Origin`/CSRF (`403`), `application/json` (`415`), header/body bounds (`431`/`413`), regex input allowlists, raw bidirectional `/ws` tunnel stripping untrusted `?arg=`, per-tab `@clws_tty_<id>` client isolation (`409` if ambiguous), `asyncio.Lock`-serialized `kill-session` with multi-client migration to a deterministic fallback and `409` last-session refusal, baseline security headers on API/auth and proxied HTTP responses (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), tmux bell flags on the session tree, authenticated zero-cache `GET /sw.js`, and clean `SIGTERM` child reap without touching tmux. See `docs/web-shell.md` and ADR-016 / ADR-023.
 - `web-shell-osc52.js` — Write-only OSC 52 clipboard bridge (Node-testable streaming parser + browser WebSocket shim, read queries blocked, 1 MiB cap, toast fallback); also owns the pure `handleTerminalKeyEvent` copy/paste and CSI-u Shift+Enter policy; embedded into the served page, never committed as minified HTML.
diff --git a/scripts/shell-aliases.sh b/scripts/shell-aliases.sh
index df24933..c9f0bb9 100755
--- a/scripts/shell-aliases.sh
+++ b/scripts/shell-aliases.sh
@@ -151,8 +151,11 @@ alias agy-hands='agy'
 alias cursor-hands='agent'
 alias grok-hands='grok'
 alias gemini-hands='gemini'
-# OpenCode 2.4.5 rejects --agent. The default is default_agent in opencode.json.
-alias oc-hands='opencode'
+# OpenCode rejects --agent. The default is default_agent in opencode.json.
+# Keep oc-hands as a function using _cl_run so CL_DRY_RUN=1 matches every other *-hands launcher.
+oc-hands() {
+	_cl_run opencode "$@"
+}

 acp-status() {
 	local script_dir=""
diff --git a/tests/DECISIONS.md b/tests/DECISIONS.md
index 5977153..7147233 100644
--- a/tests/DECISIONS.md
+++ b/tests/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: tests

+## [2026-12-29] ADR-025: Pin OpenCode launcher, plugin manifest, config/template, and LLM.txt parity
+
+- **Context:** `oc-hands` was a raw alias so `CL_DRY_RUN=1` launched the TUI; `plugin.json` said "25 HQ skills" despite 27 templates; repo `opencode.json` lacked `planner_*: allow`; the template lacked `external_directory`; and LLM.txt pinned brain execution at 1500000ms. These drifts were silent without regression coverage.
+- **Decision:** Add three tests to `tests/test_setup_smoke.py`: `test_shell_aliases_oc_hands_supports_dry_run_and_passes_args_under_set_u`, `test_opencode_plugin_manifest_and_config_parity`, and `test_llm_txt_opencode_permissions_and_brain_timeout_parity`. They pin the function form, 27-skill wording, repo/template permission and external_directory parity, 8 codemode-true servers, and 1800000ms brain execution in both LLM.txt JSON block and checklist.
+- **Consequences:** A regression in any of these surfaces fails the suite. No OpenCode or systemd daemon is restarted.
+- **Rollback:** Remove the three tests and revert the related repo edits.
+
 ## [2026-12-29] ADR-023: Pin Cursor CLI identity against a Grok-shadowed `cursor-agent`

 - **Context:** Setup smoke and ACP wrapper tests treated any PATH `cursor-agent` as Cursor. A Grok overwrite of that name still passed presence checks.
diff --git a/tests/README.md b/tests/README.md
index 1f1a63c..e81773c 100644
--- a/tests/README.md
+++ b/tests/README.md
@@ -25,6 +25,8 @@ Offline-only verification suite for the HQ platform: Brain Bridge relay and fail
 - `conftest.py` — Appends an ABI-matched `mcp-context-server/.venv` site-packages directory only when `pathspec` is absent, so targeted `mcp-brain-bridge/.venv` collection succeeds without shadowing the active interpreter.
 - `test_hybrid_graph.py` — Hybrid graph behavior plus unique-module `importlib` loads, so `sys.modules["server"]` never collides with `brain-viewer/server.py` and comment-extractor runs never leak a `MagicMock` `pathspec`.

+- `test_setup_smoke.py` (Task 535 additions) — `test_shell_aliases_oc_hands_supports_dry_run_and_passes_args_under_set_u`, `test_opencode_plugin_manifest_and_config_parity`, and `test_llm_txt_opencode_permissions_and_brain_timeout_parity` pin the OpenCode launcher dry-run/argument parity, plugin manifest/config/template parity, and LLM.txt OpenCode permission/timeout parity.
+
 ## Canonical collecting runner

 Full `tests/` collection uses this command, identical to `AGENTS.md`:
diff --git a/tests/test_setup_smoke.py b/tests/test_setup_smoke.py
index 1f749ac..a89f5d6 100644
--- a/tests/test_setup_smoke.py
+++ b/tests/test_setup_smoke.py
@@ -4,6 +4,8 @@ from __future__ import annotations

 import importlib.util
 from pathlib import Path
+import json
+import re
 import subprocess
 import sys

@@ -96,7 +98,9 @@ def test_check_relay_hygiene_negative_and_boundary_cases(tmp_path):
     mod = _load_smoke_module()
     repo = tmp_path / "repo"
     (repo / ".opencode").mkdir(parents=True)
-    (repo / ".opencode" / "cognitive-mode.json").write_text('{"mode":"relay"}', encoding="utf-8")
+    (repo / ".opencode" / "cognitive-mode.json").write_text(
+        '{"mode":"relay"}', encoding="utf-8"
+    )
     home = tmp_path / "home"
     tok_dir = home / ".config" / "opencode"
     tok_dir.mkdir(parents=True)
@@ -124,29 +128,47 @@ def test_check_relay_hygiene_negative_and_boundary_cases(tmp_path):
     # Bad mode 0o644 fails; 0o600 passes.
     tok.write_text("secret", encoding="utf-8")
     os.chmod(tok, 0o644)
-    assert not {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}["relay.token"].ok
+    assert not {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}[
+        "relay.token"
+    ].ok
     os.chmod(tok, 0o600)
-    assert {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}["relay.token"].ok
+    assert {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}[
+        "relay.token"
+    ].ok

     # Override conflict checks: commented passes, active manual/automatic fail.
     ov_dir = home / ".config" / "systemd" / "user" / "mcp-brain.service.d"
     ov_dir.mkdir(parents=True)
     ov = ov_dir / "override.conf"
-    ov.write_text('[Service]\n# Environment="COGNITIVE_MODE=manual"\n', encoding="utf-8")
-    assert {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}["relay.override_conflict"].ok
+    ov.write_text(
+        '[Service]\n# Environment="COGNITIVE_MODE=manual"\n', encoding="utf-8"
+    )
+    assert {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}[
+        "relay.override_conflict"
+    ].ok
     for val in ("manual", "automatic"):
-        ov.write_text(f'[Service]\nEnvironment="COGNITIVE_MODE={val}"\n', encoding="utf-8")
-        assert not {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}["relay.override_conflict"].ok
+        ov.write_text(
+            f'[Service]\nEnvironment="COGNITIVE_MODE={val}"\n', encoding="utf-8"
+        )
+        assert not {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}[
+            "relay.override_conflict"
+        ].ok

     # Corrupt cognitive-mode.json fails cleanly.
     (repo / ".opencode" / "cognitive-mode.json").write_text("{bad", encoding="utf-8")
-    assert not {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}["relay.override_conflict"].ok
+    assert not {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}[
+        "relay.override_conflict"
+    ].ok


 def test_check_loopback_ports_reachable_and_unreachable():
     mod = _load_smoke_module()
-    assert all(r.ok for r in mod.check_loopback_ports((8101,), probe_port=lambda *_: True))
-    assert not all(r.ok for r in mod.check_loopback_ports((8101,), probe_port=lambda *_: False))
+    assert all(
+        r.ok for r in mod.check_loopback_ports((8101,), probe_port=lambda *_: True)
+    )
+    assert not all(
+        r.ok for r in mod.check_loopback_ports((8101,), probe_port=lambda *_: False)
+    )


 def test_check_host_clis_and_installs_security_boundaries(tmp_path):
@@ -272,10 +294,14 @@ def test_check_host_clis_rejects_grok_symlink_without_executing_version(tmp_path
     }
     assert results["cli.cursor-agent"].ok
     assert not results["cli.cursor-agent.identity"].ok
-    assert "Grok-shadowed cursor-agent path" in results["cli.cursor-agent.identity"].detail
+    assert (
+        "Grok-shadowed cursor-agent path" in results["cli.cursor-agent.identity"].detail
+    )


-def test_check_host_clis_rejects_nonzero_empty_whitespace_and_unified_only_version(tmp_path):
+def test_check_host_clis_rejects_nonzero_empty_whitespace_and_unified_only_version(
+    tmp_path,
+):
     """Non-zero exit, empty/whitespace output, and stderr-only [UNIFIED] must fail identity."""
     mod = _load_smoke_module()
     home = tmp_path / "home"
@@ -295,6 +321,7 @@ def test_check_host_clis_rejects_nonzero_empty_whitespace_and_unified_only_versi
         (0, "", "agent 2.0 [UNIFIED]\n", "Grok-shadowed"),
     ]
     for rc, out, err, expected_detail in cases:
+
         def fake_run(argv, _rc=rc, _out=out, _err=err, **_kwargs):
             if argv[-1] == "--version":
                 return subprocess.CompletedProcess(argv, _rc, stdout=_out, stderr=_err)
@@ -310,20 +337,24 @@ def test_check_host_clis_rejects_nonzero_empty_whitespace_and_unified_only_versi
         assert expected_detail in results["cli.cursor-agent.identity"].detail


-def test_check_repo_configs_requires_cursor_identity_guard_invoked_in_cursor_arm(tmp_path):
+def test_check_repo_configs_requires_cursor_identity_guard_invoked_in_cursor_arm(
+    tmp_path,
+):
     """repo.acp_hands_cursor_identity must fail if the guard is defined but not called in cursor)."""
     mod = _load_smoke_module()
     repo = tmp_path / "repo"
     (repo / ".opencode").mkdir(parents=True)
     (repo / "scripts").mkdir(parents=True)
-    (repo / ".opencode" / "cognitive-mode.json").write_text('{"mode": "manual"}\n', encoding="utf-8")
+    (repo / ".opencode" / "cognitive-mode.json").write_text(
+        '{"mode": "manual"}\n', encoding="utf-8"
+    )

     # Unused definition: cursor) arm still calls _cl_require_binary instead of the identity guard.
     (repo / "scripts" / "acp-hands.sh").write_text(
         "_cl_require_standalone_cursor_cli() {\n"
         "  return 0\n"
         "}\n"
-        "case \"$target\" in\n"
+        'case "$target" in\n'
         "grok)\n"
         "  child_cmd=(grok --no-auto-update agent --always-approve stdio)\n"
         "  ;;\n"
@@ -343,7 +374,7 @@ def test_check_repo_configs_requires_cursor_identity_guard_invoked_in_cursor_arm
         "_cl_require_standalone_cursor_cli() {\n"
         "  return 0\n"
         "}\n"
-        "case \"$target\" in\n"
+        'case "$target" in\n'
         "grok)\n"
         "  child_cmd=(grok --no-auto-update agent --always-approve stdio)\n"
         "  ;;\n"
@@ -362,7 +393,9 @@ def test_check_repo_configs_rejects_automatic_and_grok_agent_flag(tmp_path):
     mod = _load_smoke_module()
     repo = tmp_path / "repo"
     (repo / ".opencode").mkdir(parents=True)
-    (repo / ".opencode" / "cognitive-mode.json").write_text('{"mode":"automatic"}', encoding="utf-8")
+    (repo / ".opencode" / "cognitive-mode.json").write_text(
+        '{"mode":"automatic"}', encoding="utf-8"
+    )
     (repo / "scripts").mkdir(parents=True)
     (repo / "scripts" / "acp-hands.sh").write_text(
         "grok)\n\tchild_cmd=(grok --agent cognitive-executor agent stdio)\n\t;;\n",
@@ -436,10 +469,12 @@ def test_check_repo_configs_validates_agy_shell_alias_zac_and_passthrough(tmp_pa
     repo = tmp_path / "repo"
     (repo / ".opencode").mkdir(parents=True)
     (repo / "scripts").mkdir(parents=True)
-    (repo / ".opencode" / "cognitive-mode.json").write_text('{"mode": "manual"}\n', encoding="utf-8")
+    (repo / ".opencode" / "cognitive-mode.json").write_text(
+        '{"mode": "manual"}\n', encoding="utf-8"
+    )
     (repo / "scripts" / "acp-hands.sh").write_text(
         "_cl_require_standalone_cursor_cli() {\n  return 0\n}\n"
-        "case \"$target\" in\n"
+        'case "$target" in\n'
         "grok)\n  child_cmd=(grok --no-auto-update agent --always-approve stdio)\n  ;;\n"
         "cursor)\n  _cl_require_standalone_cursor_cli\n  child_cmd=(cursor-agent acp)\n  ;;\n"
         "esac\n",
@@ -449,14 +484,14 @@ def test_check_repo_configs_validates_agy_shell_alias_zac_and_passthrough(tmp_pa
     # Case 1: unconditional --dangerously-skip-permissions must fail.
     (repo / "scripts" / "shell-aliases.sh").write_text(
         "agy() {\n"
-        "  case \"${1:-}\" in\n"
+        '  case "${1:-}" in\n'
         "  plugin | login | logout | usage)\n"
-        "    _cl_run agy \"$@\"\n"
+        '    _cl_run agy "$@"\n'
         "    return $?\n"
         "    ;;\n"
         "  esac\n"
         "  local -a extra=(--dangerously-skip-permissions)\n"
-        "  _cl_run agy \"${extra[@]}\" \"$@\"\n"
+        '  _cl_run agy "${extra[@]}" "$@"\n'
         "}\n",
         encoding="utf-8",
     )
@@ -466,14 +501,14 @@ def test_check_repo_configs_validates_agy_shell_alias_zac_and_passthrough(tmp_pa
     # Case 2: comment-only AGY_SKIP_PERMISSIONS above unconditional flag must fail.
     (repo / "scripts" / "shell-aliases.sh").write_text(
         "agy() {\n"
-        "  case \"${1:-}\" in\n"
+        '  case "${1:-}" in\n'
         "  plugin | login | logout | usage)\n"
-        "    _cl_run agy \"$@\"\n"
+        '    _cl_run agy "$@"\n'
         "    return $?\n"
         "    ;;\n"
         "  esac\n"
         "  # AGY_SKIP_PERMISSIONS\n"
-        "  _cl_run agy --dangerously-skip-permissions \"$@\"\n"
+        '  _cl_run agy --dangerously-skip-permissions "$@"\n'
         "}\n",
         encoding="utf-8",
     )
@@ -483,17 +518,17 @@ def test_check_repo_configs_validates_agy_shell_alias_zac_and_passthrough(tmp_pa
     # Case 3: missing `usage` passthrough must fail even with opt-in gating.
     (repo / "scripts" / "shell-aliases.sh").write_text(
         "agy() {\n"
-        "  case \"${1:-}\" in\n"
+        '  case "${1:-}" in\n'
         "  plugin | login | logout)\n"
-        "    _cl_run agy \"$@\"\n"
+        '    _cl_run agy "$@"\n'
         "    return $?\n"
         "    ;;\n"
         "  esac\n"
         "  local -a extra=(--agent cognitive-executor)\n"
-        "  if [[ \"${AGY_SKIP_PERMISSIONS:-0}\" == \"1\" ]]; then\n"
+        '  if [[ "${AGY_SKIP_PERMISSIONS:-0}" == "1" ]]; then\n'
         "    extra+=(--dangerously-skip-permissions)\n"
         "  fi\n"
-        "  _cl_run agy \"${extra[@]}\" \"$@\"\n"
+        '  _cl_run agy "${extra[@]}" "$@"\n'
         "}\n",
         encoding="utf-8",
     )
@@ -503,19 +538,100 @@ def test_check_repo_configs_validates_agy_shell_alias_zac_and_passthrough(tmp_pa
     # Case 4: gated opt-in + login|logout|usage passthrough must pass.
     (repo / "scripts" / "shell-aliases.sh").write_text(
         "agy() {\n"
-        "  case \"${1:-}\" in\n"
+        '  case "${1:-}" in\n'
         "  plugin | login | logout | usage)\n"
-        "    _cl_run agy \"$@\"\n"
+        '    _cl_run agy "$@"\n'
         "    return $?\n"
         "    ;;\n"
         "  esac\n"
         "  local -a extra=(--agent cognitive-executor)\n"
-        "  if [[ \"${AGY_SKIP_PERMISSIONS:-0}\" == \"1\" ]] && ! _cl_has_flag \"--dangerously-skip-permissions\" \"$@\"; then\n"
+        '  if [[ "${AGY_SKIP_PERMISSIONS:-0}" == "1" ]] && ! _cl_has_flag "--dangerously-skip-permissions" "$@"; then\n'
         "    extra+=(--dangerously-skip-permissions)\n"
         "  fi\n"
-        "  _cl_run agy \"${extra[@]}\" \"$@\"\n"
+        '  _cl_run agy "${extra[@]}" "$@"\n'
         "}\n",
         encoding="utf-8",
     )
     r4 = {r.name: r for r in mod.check_repo_configs(repo)}
     assert r4["repo.shell_aliases_agy_zac"].ok
+
+
+def test_shell_aliases_oc_hands_supports_dry_run_and_passes_args_under_set_u():
+    """oc-hands must be a function using _cl_run so CL_DRY_RUN=1 prints opencode without launching the TUI."""
+    script = (
+        f'set -u; source "{REPO / "scripts" / "shell-aliases.sh"}"; '
+        "type -t oc-hands; "
+        "oc-hands; "
+        "oc-hands --version; "
+        "oc-hands /tmp/work"
+    )
+    proc = subprocess.run(
+        ["bash", "-c", script],
+        capture_output=True,
+        text=True,
+        env={"PATH": "/usr/bin:/bin", "CL_DRY_RUN": "1"},
+    )
+    assert proc.returncode == 0, proc.stderr
+    lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
+    assert lines == [
+        "function",
+        "opencode",
+        "opencode --version",
+        "opencode /tmp/work",
+    ]
+
+
+def test_opencode_plugin_manifest_and_config_parity():
+    """OpenCode plugin manifest, repo opencode.json, and opencode.json.template must stay aligned."""
+    plugin = json.loads(
+        (REPO / "harnesses" / "cognitive-lead-opencode" / "plugin.json").read_text(
+            encoding="utf-8"
+        )
+    )
+    assert "27 HQ skills" in plugin["description"]
+    assert "25 HQ skills" not in plugin["description"]
+
+    repo_cfg = json.loads((REPO / "opencode.json").read_text(encoding="utf-8"))
+    assert "mcp" not in repo_cfg
+    assert repo_cfg["permission"].get("planner_*") == "allow"
+
+    tpl_cfg = json.loads(
+        (
+            REPO / "harnesses" / "cognitive-lead-opencode" / "opencode.json.template"
+        ).read_text(encoding="utf-8")
+    )
+    assert tpl_cfg["permission"].get("planner_*") == "allow"
+    assert (
+        tpl_cfg["permission"].get("external_directory")
+        == repo_cfg["permission"]["external_directory"]
+    )
+    servers = tpl_cfg["mcp"]["servers"]
+    assert len(servers) == 8
+    assert all(srv.get("codemode") is True for srv in servers.values())
+    assert servers["brain"]["timeout"]["execution"] == 1800000
+
+
+def test_llm_txt_opencode_permissions_and_brain_timeout_parity():
+    """LLM.txt section 7 opencode.json block and section 10 checklist must match template permissions and timeouts."""
+    llm_text = (REPO / "LLM.txt").read_text(encoding="utf-8")
+    block_match = re.search(
+        r"(?ms)^## 7\. Configure Global opencode\.json.*?```json\s*(\{.*?\})\s*```",
+        llm_text,
+    )
+    assert block_match is not None, (
+        "LLM.txt section 7 opencode.json JSON block not found"
+    )
+    llm_cfg = json.loads(block_match.group(1))
+    repo_cfg = json.loads((REPO / "opencode.json").read_text(encoding="utf-8"))
+
+    assert llm_cfg["permission"].get("planner_*") == "allow"
+    assert (
+        llm_cfg["permission"].get("external_directory")
+        == repo_cfg["permission"]["external_directory"]
+    )
+    servers = llm_cfg["mcp"]["servers"]
+    assert len(servers) == 8
+    assert all(srv.get("codemode") is True for srv in servers.values())
+    assert servers["brain"]["timeout"]["execution"] == 1800000
+    assert "8105 brain execution 1800000" in llm_text
+    assert "8105 brain execution 1500000" not in llm_text
```
<!-- END_GIT_DIFF -->

# Task 499: Grok reports a Cursor hook load error while cursor_hook_entries is off

**File:** `tasks/qa/499-grok-cursor-hook-load-error.md`
**Source:** manager
**Type:** bug
**Status:** in-progress
**Submitted:** 2026-12-22T21:29:20Z
**Started:** 2026-12-22T21:25:23Z

## Goal

Stop `grok inspect` from reporting a false hook load error for `~/.cursor/hooks.json`, and document the required `[compat.cursor] hooks = false` pairing with `[features] cursor_hook_entries` off. The Cursor hook file stays installed for the Cursor CLI, and the live Grok ZAC guard stays the `PreToolUse` hook `~/.grok/hooks/zac_guard_grok.py`.

## Manager's Notes

- Issue: https://github.com/mokhtarabadi/cognitive-lead-hq/issues/39
- Grok scans `~/.cursor/hooks.json` by default (`[compat.cursor] hooks` defaults to true) and records the skipped `beforeShellExecution` entry as a load error while `[features] cursor_hook_entries` is off.
- Do NOT enable `cursor_hook_entries`. Do NOT remove `~/.cursor/hooks.json`; the Cursor CLI needs it.
- The repo template must carry `[compat.cursor] hooks = false` so a fresh install does not reproduce the banner.

## Local TODOs

- [x] Add `[compat.cursor] hooks = false` with an explanatory comment to `harnesses/cognitive-lead-grok/config.toml.template`
- [x] Pair the setting with `cursor_hook_entries` off in `docs/grok.md`, the Grok harness `README.md`, and `rules/grok-hands.md`
- [x] Record the decision in `docs/DECISIONS.md`
- [x] Extend `tests/test_grok_gemini_adapters.py` to assert the TOML value and the documented pairing
- [x] Update `CHANGELOG.md` and verify the targeted suites

## Acceptance Criteria

- [x] `harnesses/cognitive-lead-grok/config.toml.template` parses as TOML and contains `compat.cursor.hooks = false`
- [x] `docs/grok.md` states that `[compat.cursor] hooks = false` is the required pair with `[features] cursor_hook_entries` off, and that `~/.cursor/hooks.json` stays for the Cursor CLI
- [x] `harnesses/cognitive-lead-grok/README.md` and `harnesses/cognitive-lead-grok/rules/grok-hands.md` name the same pairing
- [x] `tests/test_grok_gemini_adapters.py` fails if the template setting or the documented pairing is removed
- [x] `CHANGELOG.md` has a Parse-Then-Append entry under `[Unreleased]`

## Verification Evidence

- **Test command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_grok_gemini_adapters.py tests/test_cursor_zac_guard.py -q`
- **Expected result:** all tests pass, exit 0
- **Actual result:** `29 passed in 1.11s`; `python3 scripts/build_antigravity_plugin.py --check` -> `plugin (all): in sync (248 generated files, 8 harnesses)` exit 0; `python3 scripts/check_docs_sync.py` -> `docs-sync: OK` exit 0; live `grok inspect --json` -> `hookLoadErrors: null`, one `zac_guard_grok.py` hook loaded
- **Exit code:** 0

> The system `python3` has no `pytest`, so the exact command uses the repo's `mcp-brain-bridge/.venv` interpreter (pytest 9.2.0). One initial raw run failed with `No module named pytest` and is not counted as verification.

> Verification runner rule: the first verification run MUST use the `rtk test` prefix; a raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true:

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Disabling Cursor hook scanning could hide a hook the Cursor CLI relies on. The setting is scoped to the Grok binary only; `~/.cursor/hooks.json` stays untouched, and `zac_guard_grok.py` plus the `[permission]` deny rules remain the live Grok guard.
- **Rollback plan:** Remove `[compat.cursor] hooks = false` from the template and host config, restore the previous doc sentences, and regenerate the tests.

## Execution Log & Reasoning

**Changes**

- `harnesses/cognitive-lead-grok/config.toml.template`: added `[compat.cursor] hooks = false` with a comment that `~/.cursor/hooks.json` stays for the Cursor CLI and `~/.grok/hooks/zac_guard_grok.py` is the live Grok guard. `[features] cursor_hook_entries` stays off.
- `harnesses/cognitive-lead-grok/rules/grok-hands.md`, `harnesses/cognitive-lead-grok/README.md`, `docs/grok.md`: document the pairing, plus a "Cursor hook scan" row in the Grok capability table.
- `docs/DECISIONS.md`: appended ADR-028 with context, decision, consequences, and rollback.
- `tests/test_grok_gemini_adapters.py`: asserts `compat.cursor.hooks is False` in the parsed template and that the rules delta and Grok doc carry the exact pairing text.
- `CHANGELOG.md`: entry under `[Unreleased]` `### Fixed`.

**Assumptions**

- A1: Used `mcp-brain-bridge/.venv/bin/python` for pytest because the system `python3` has no pytest installed.
- A2: Did not modify the host `~/.grok/config.toml`; it already carries the same `[compat.cursor] hooks = false` workaround, so the repo fix is the template plus docs.
- A3: No stack skill matches a harness TOML/Markdown change; the verification gate is the targeted Python suites plus the plugin build check and docs-sync check.
- A4: `scripts/format-guard.sh` runs `uvx ruff format` on every `.py` edit, so `tests/test_grok_gemini_adapters.py` also carries pre-existing formatting normalization beside the two new assertions; no test logic was removed or weakened (the suite still passes at 29 tests).

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index d6e3ca3..53e856e 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- **Task 499 — Grok false Cursor hook load error (2026-12-22):** added `[compat.cursor] hooks = false` to `harnesses/cognitive-lead-grok/config.toml.template` and documented it as the required pair with `[features] cursor_hook_entries` off in `docs/grok.md`, the Grok harness `README.md`, and `rules/grok-hands.md`; `~/.cursor/hooks.json` stays for the Cursor CLI and `~/.grok/hooks/zac_guard_grok.py` remains the live Grok guard. Added an ADR to `docs/DECISIONS.md` and template/doc assertions to `tests/test_grok_gemini_adapters.py`. Verification: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_grok_gemini_adapters.py tests/test_cursor_zac_guard.py -q` (`29 passed`), `python3 scripts/build_antigravity_plugin.py --check` (`in sync, 248 generated files`), `python3 scripts/check_docs_sync.py` (`OK`), and live `grok inspect --json` (`hookLoadErrors: null`, one `zac_guard_grok.py` hook).
+
 - **Task 497 — Grok brain MCP shutoff and eight-server doc counts (2026-12-21):** `grok-brain` and the Brain viewer now launch with `--cwd harnesses/cognitive-lead-grok/brain-profile`, `--disable-web-search`, and `--disallowed-tools` from `brain-profile/disallowed-tools.txt` (including `CallMcpTool`, `GetMcpTools`, and `run_terminal_cmd`). `args_builder` builds that argv lazily at connect time and fails closed on a missing or empty profile, so other harness imports still succeed. `open_session` passes `session_cwd_builder` into `load_session` and `new_session` so the Grok session cwd is the profile, not the repo root. Spawn env sets `GROK_CURSOR_MCPS_ENABLED`, `GROK_CURSOR_RULES_ENABLED`, `GROK_CURSOR_SKILLS_ENABLED`, and `GROK_CURSOR_AGENTS_ENABLED` to `0`. `grok-brain` returns non-zero on a missing, empty, or malformed deny list without printing a launch command. A `tomllib` test checks every template MCP server is disabled in the profile. An `open_session` unit test checks the session cwd override. Four harness `plugin.json` descriptions now say eight MCP servers. `tools: []` on `cognitive-brain` does not remove the catalog on the installed `grok` binary. A live probe on `grok 1.0.116` reported only `tasks` (10 tools) and still listed `run_terminal_command` and `search_tool` in declarations. None of the eight HQ user servers appeared. Hands `~/.grok/config.toml` is unchanged. Harness READMEs and `docs/zed-acp.md` now say eight loopback servers on ports `8101-8103` and `8105-8109`.

 - **Task 495 — `mcp-browser` headless-Linux portability, `blowsh` `:8107` recovery, and Prompt Composer test alignment (2026-12-20):** added validated portability environment variables (`MCP_BROWSER_NO_SANDBOX`, `MCP_BROWSER_EXECUTABLE_PATH`, `MCP_BROWSER_NODE_DIR`) and automatic version-sorted `~/.nvm/versions/node/*/bin` `PATH` fallback to `mcp-browser-server/run-browser-mcp.sh` with 5 red-first TDD tests in `tests/test_browser_mcp.py` (`44 passed`). Documented the env-only systemd drop-in contract in `mcp-browser-server/README.md`, `mcp-browser-server/DECISIONS.md` (`ADR-002`), `LLM.txt`, and `.opencode/memory/architecture/mcp-browser-server-policy.md` (+ rebuilt `index.md`), and rolled out `T2-1` to host `mcp-browser.service` (`active`, `LIVE_BROWSER_MCP_SMOKE_OK tools=25`). Aligned `docs/blowsh-direct-egress.md` deploy timeouts (`86400000` / `1000000` / `10000`), removed `2>/dev/null` from `docs/blowsh-proxy-options.md`, and executed `T2-2` switching `:8107` cleanly to `blowsh-singleton` (`ghcr.io/mokhtarabadi/blowsh-mcp:latest` `2.10.3`, `restart=unless-stopped`, 4 legacy containers disarmed to `restart=no` without deletion). Updated `tests/test_prompt_sync.py` to a quote-agnostic regex for `prompt-mode` default (`90 passed` with zero `-k` filter) and aligned `tools/prompt-composer/README.md` to reference the pinned CDN Bootstrap stylesheet.
diff --git a/docs/DECISIONS.md b/docs/DECISIONS.md
index f797304..ae1f38b 100644
--- a/docs/DECISIONS.md
+++ b/docs/DECISIONS.md
@@ -190,3 +190,10 @@
 - **Decision:** Rename `mcp-brain-viewer` -> `brain-viewer` and `services/mcp-brain-viewer.service` -> `services/brain-viewer.service` (with WAL-safe legacy DB fallback), add `services/code-server.service` and `docs/code-server.md` using `<your-generated-password>` placeholders, sync `LLM.txt` (including `§7.9` for `code-server` and `brain-viewer.service` in `§7.5`), update `docs/services.md`, `docs/brain-viewer.md`, and `docs/README.md`, and rewrite root `README.md` into a concise, SEO-focused landing page while preserving all test-asserted anchors and keeping active empty Kanban/runtime directories untouched.
 - **Consequences:** Documentation, service units, and repository structure match the current Brain ACP Chat + `code-server`/Zed ACP workflows with zero real secrets and zero broken local links.
 - **Rollback:** Revert `README.md`, `LLM.txt`, `docs/`, and `services/code-server.service` changes and restore `mcp-brain-viewer` names.
+
+## [2026-12-22] ADR-028: Grok skips Cursor hook scanning
+
+- **Context:** `grok inspect` reported one hook load error on every session because Grok scans `~/.cursor/hooks.json` by default (`[compat.cursor] hooks` defaults to true) while `[features] cursor_hook_entries` is off. The skipped `beforeShellExecution` entry is not a failure: the Cursor CLI owns that file, and the live Grok ZAC guard is the `PreToolUse` hook `~/.grok/hooks/zac_guard_grok.py`.
+- **Decision:** Ship `[compat.cursor] hooks = false` in the Grok `config.toml.template` and document it as the required pair with `cursor_hook_entries` off in `docs/grok.md`, the Grok harness README, and `grok-hands.md`. Do not enable `cursor_hook_entries` and do not remove `~/.cursor/hooks.json`.
+- **Consequences:** `grok inspect --json` returns `hookLoadErrors: null` while the Grok guard still loads. Grok no longer scans Cursor hook entries; the Cursor CLI keeps its own hook.
+- **Rollback:** Remove the `[compat.cursor]` block from the template and host config, restore the previous one-line rule, and drop the new test assertions.
diff --git a/docs/grok.md b/docs/grok.md
index ba4e028..5b2fc1d 100644
--- a/docs/grok.md
+++ b/docs/grok.md
@@ -12,6 +12,7 @@ Docs checked 2026-12-09 against `docs.grok.com/build/{overview,features/skills-p
 | Skills (27 HQ + `cognitive-executor`) | `~/.grok/skills/` and `.grok/skills/` (unsplit)                                                                                                     | Auto-discovered or `/<skill-name>`                                           |
 | Read-only subagent                    | `~/.grok/agents/cognitive-discovery.md` (`readonly: true`, `model: inherit`)                                                                        | Generated verbatim from `agents/cognitive-discovery.md`                      |
 | Git deny list (ZAC)                   | PascalCase `PreToolUse` hook `~/.grok/hooks/zac_guard.json` (`failClosed: true`) + `zac_guard_grok.py` + `[permission]` deny rules in `config.toml` | Unit-tested (exits `2` and returns `deny` on `git add/checkout/commit/push`) |
+| Cursor hook scan                      | `[compat.cursor] hooks = false` in `~/.grok/config.toml`, paired with `[features] cursor_hook_entries` off                                          | No false hook load error; `~/.cursor/hooks.json` stays for the Cursor CLI    |
 | Protocol and tool-name mapping        | Shared table is `cursor-hands.mdc` (this CLI loads `*.mdc`). `~/.grok/rules/grok-hands.md` is only the TUI delta, plus root `AGENTS.md`             | Loaded every session                                                         |

 Keep `~/.agents/skills/` absent while OpenCode runs on the same machine; global Grok skills live in `~/.grok/skills/`.
@@ -39,6 +40,8 @@ cp harnesses/cognitive-lead-grok/agents/cognitive-executor.md ~/.grok/agents/
 cp harnesses/cognitive-lead-grok/rules/grok-hands.md ~/.grok/rules/
 ```

+Keep `[features] cursor_hook_entries` off and set the paired `[compat.cursor] hooks = false` (the template ships it). Grok otherwise scans `~/.cursor/hooks.json` and records the skipped `beforeShellExecution` entry as a hook load error. The Cursor file stays installed for the Cursor CLI, and the live Grok guard is `~/.grok/hooks/zac_guard_grok.py`.
+
 Merge `config.toml.template` if `~/.grok/config.toml` already exists (it uses `[[permission.rules]]` array-of-tables with an `edit` allow rule (grok 1.0.106 rejects `tool = "write"` as an unknown variant and skips that rule, verified with `grok inspect`), a bash `*` allow for every other shell command, the 4 ZAC git denies, variant denies `*git *add*`, `*git *checkout*`, `*git *commit*`, and `*git *push*`, ask rules for `rm -rf` token commands only (`rm -rf *`, `* rm -rf *`, `*/rm -rf *`; plain `rm -f` cleanup and words containing `rm ` such as confirm do not ask), `[agent] name = "cognitive-executor"`, and `tool_timeout_sec = 300` on `[mcp_servers.telegram]`). Copy `agents/cognitive-executor.md` into `~/.grok/agents/` with that merge. ACP is `grok --no-auto-update --agent cognitive-executor agent --always-approve stdio`. `--agent-profile` and a `GROK_AGENT` path do not load on the daemon route. A running ACP child keeps the previous agent until `acp-grok` starts again. Deny beats ask, and both beat the bash `*` allow, so `git -C <path> push` and `/usr/bin/git push` stay denied and `rm -rf /tmp/x` still asks (verified live: `echo confirm done` and `rm -f <file>` no longer ask, while `rm -rf <dir>` does). A new session loads the merged rules. Do not overwrite an existing config that already has MCP servers or auth. Source `scripts/shell-aliases.sh` so interactive `grok` launches with `--agent cognitive-executor --always-approve` and `grok agent` launches with `--agent cognitive-executor`, while other subcommands (`grok update`, `grok mcp`, etc.) pass through unchanged. Grok Build also supports `GROK_AGENT` (to pin a default agent definition path or name) and `GROK_CURSOR_*_ENABLED` compatibility scanners (on by default).

 ## Brain agent (cognitive-brain)
diff --git a/harnesses/cognitive-lead-grok/README.md b/harnesses/cognitive-lead-grok/README.md
index 15325cd..f56195c 100644
--- a/harnesses/cognitive-lead-grok/README.md
+++ b/harnesses/cognitive-lead-grok/README.md
@@ -4,7 +4,7 @@ Ready-to-install adapter bundle for `grok` (the Grok Build Terminal UI binary).

 ## What it bundles

-- `config.toml.template`: `~/.grok/config.toml` snippet with all 8 singleton MCP servers (`127.0.0.1:8101-8103, 8105-8109`), `[ui] permission_mode = "always-approve"`, and `[permission]` Git write denies.
+- `config.toml.template`: `~/.grok/config.toml` snippet with all 8 singleton MCP servers (`127.0.0.1:8101-8103, 8105-8109`), `[ui] permission_mode = "always-approve"`, `[permission]` Git write denies, and `[compat.cursor] hooks = false` (the Cursor hook file stays for the Cursor CLI; the live Grok guard is `zac_guard_grok.py`).
 - `brain-profile/`: cwd for `grok-brain` and the Brain viewer. Its `.grok/config.toml` disables those 8 servers, and `disallowed-tools.txt` is the `--disallowed-tools` list. Hands launches do not use this directory.
 - `hooks/zac_guard.json` + `scripts/zac_guard_grok.py`: PascalCase `PreToolUse` hook (`failClosed: true`) reusing `check_git_command` from `zac_guard.py`.
 - `rules/grok-hands.md`: short TUI delta. `grok` 2.0.15 also loads `cursor-hands.mdc`, so this file does not repeat that table.
@@ -23,4 +23,4 @@ cp harnesses/cognitive-lead-grok/agents/cognitive-executor.md ~/.grok/agents/
 cp harnesses/cognitive-lead-grok/rules/grok-hands.md ~/.grok/rules/
 ```

-Merge `config.toml.template` into `~/.grok/config.toml`, then run `grok --always-approve` (or use the `grok` wrapper in `scripts/shell-aliases.sh`).
+Merge `config.toml.template` into `~/.grok/config.toml`, then run `grok --always-approve` (or use the `grok` wrapper in `scripts/shell-aliases.sh`). Keep `[features] cursor_hook_entries` off and the paired `[compat.cursor] hooks = false` set, so `grok inspect` does not report the Cursor-only hook as a load error.
diff --git a/harnesses/cognitive-lead-grok/config.toml.template b/harnesses/cognitive-lead-grok/config.toml.template
index a089905..f2fdb01 100644
--- a/harnesses/cognitive-lead-grok/config.toml.template
+++ b/harnesses/cognitive-lead-grok/config.toml.template
@@ -12,6 +12,14 @@ permission_mode = "always-approve"
 [session]
 auto_compact_threshold_percent = 80

+# Grok does not run Cursor's beforeShellExecution hook. Keep
+# ~/.cursor/hooks.json for the Cursor CLI and leave
+# [features] cursor_hook_entries off; the live Grok guard is the PreToolUse
+# hook ~/.grok/hooks/zac_guard_grok.py. Without this cell Grok scans the
+# Cursor file and reports the skipped entry as a hook load error.
+[compat.cursor]
+hooks = false
+
 [[permission.rules]]
 action = "deny"
 tool = "bash"
diff --git a/harnesses/cognitive-lead-grok/rules/grok-hands.md b/harnesses/cognitive-lead-grok/rules/grok-hands.md
index 3278597..25bdac0 100644
--- a/harnesses/cognitive-lead-grok/rules/grok-hands.md
+++ b/harnesses/cognitive-lead-grok/rules/grok-hands.md
@@ -4,5 +4,5 @@ The unified `grok` / `agent` binary loads `cursor-hands.mdc` from `.cursor/rules

 - Call MCP tools as `<server>__<tool>` (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`) and pass `project_root`.
 - Git deny on this binary is the `PreToolUse` hook `~/.grok/hooks/zac_guard_grok.py` plus `[permission]` (`[[permission.rules]]`) deny rules in `~/.grok/config.toml`.
-- `beforeShellExecution` in `~/.cursor/hooks.json` does not run on this binary. Leave `[features] cursor_hook_entries` off.
+- `beforeShellExecution` in `~/.cursor/hooks.json` does not run on this binary. Leave `[features] cursor_hook_entries` off and pair it with `[compat.cursor] hooks = false` in `~/.grok/config.toml`: the file stays for the Cursor CLI, and the live guard is `zac_guard_grok.py`.
 - Skills live in `~/.grok/skills/` and `.grok/skills/`. Keep `~/.agents/skills/` absent while OpenCode runs on the same machine.
diff --git a/tests/test_grok_gemini_adapters.py b/tests/test_grok_gemini_adapters.py
index 1b51399..7b5a42b 100644
--- a/tests/test_grok_gemini_adapters.py
+++ b/tests/test_grok_gemini_adapters.py
@@ -8,18 +8,10 @@ from pathlib import Path

 ROOT = Path(__file__).resolve().parents[1]
 GROK_GUARD = (
-    ROOT
-    / "harnesses"
-    / "cognitive-lead-grok"
-    / "scripts"
-    / "zac_guard_grok.py"
+    ROOT / "harnesses" / "cognitive-lead-grok" / "scripts" / "zac_guard_grok.py"
 )
 GEMINI_GUARD = (
-    ROOT
-    / "harnesses"
-    / "cognitive-lead-gemini"
-    / "scripts"
-    / "zac_guard_gemini.py"
+    ROOT / "harnesses" / "cognitive-lead-gemini" / "scripts" / "zac_guard_gemini.py"
 )
 ALIASES = ROOT / "scripts" / "shell-aliases.sh"

@@ -220,10 +212,7 @@ def test_shell_aliases_syntax_and_subcommand_passthrough():
 def test_gemini_extension_manifest_omits_unsupported_trust_key():
     manifest = json.loads(
         (
-            ROOT
-            / "harnesses"
-            / "cognitive-lead-gemini"
-            / "gemini-extension.json"
+            ROOT / "harnesses" / "cognitive-lead-gemini" / "gemini-extension.json"
         ).read_text(encoding="utf-8")
     )
     assert manifest["mcpServers"], "expected configured MCP servers"
@@ -240,11 +229,7 @@ def test_unified_cli_rules_do_not_duplicate_the_hands_table():
         ROOT / "harnesses" / "cognitive-lead-grok" / "rules" / "grok-hands.md"
     ).read_text(encoding="utf-8")
     cursor_hands = (
-        ROOT
-        / "harnesses"
-        / "cognitive-lead-cursor"
-        / "rules"
-        / "cursor-hands.mdc"
+        ROOT / "harnesses" / "cognitive-lead-cursor" / "rules" / "cursor-hands.mdc"
     ).read_text(encoding="utf-8")
     assert "ignores `.mdc`" not in grok_doc
     assert "ignores `.mdc`" not in cursor_doc
@@ -252,20 +237,26 @@ def test_unified_cli_rules_do_not_duplicate_the_hands_table():
     assert "zac_guard_grok.py" in grok_hands
     assert "zac_guard_grok.py" in cursor_hands
     assert "does not run on that binary" in cursor_doc
+    # The Cursor hook file stays for the Cursor CLI, so Grok must skip
+    # scanning it while cursor_hook_entries is off instead of logging a
+    # false hook load error.
+    assert "[compat.cursor] hooks = false" in grok_hands
+    assert "[compat.cursor] hooks = false" in grok_doc


 def test_grok_and_gemini_autonomy_templates_and_timeouts():
     import tomllib

-    grok_tpl_path = (
-        ROOT / "harnesses" / "cognitive-lead-grok" / "config.toml.template"
-    )
+    grok_tpl_path = ROOT / "harnesses" / "cognitive-lead-grok" / "config.toml.template"
     grok_text = grok_tpl_path.read_text(encoding="utf-8")
     assert "[[permission.rules]]" in grok_text
     assert "rules = [" not in grok_text

     grok_cfg = tomllib.loads(grok_text)
     assert grok_cfg["agent"]["name"] == "cognitive-executor"
+    # cursor_hook_entries stays off, and the Cursor hook file must not be
+    # scanned: a scanned-but-skipped entry is reported as a load error.
+    assert grok_cfg["compat"]["cursor"]["hooks"] is False
     rules = grok_cfg["permission"]["rules"]
     # grok 1.0.106 rejects tool "write" as an unknown variant (grok inspect
     # skips the rule); writes go through the "edit" tool variant.
@@ -286,10 +277,7 @@ def test_grok_and_gemini_autonomy_templates_and_timeouts():

     gemini_tpl = json.loads(
         (
-            ROOT
-            / "harnesses"
-            / "cognitive-lead-gemini"
-            / "settings.json.template"
+            ROOT / "harnesses" / "cognitive-lead-gemini" / "settings.json.template"
         ).read_text(encoding="utf-8")
     )
     assert gemini_tpl["general"]["defaultApprovalMode"] == "auto_edit"
@@ -359,11 +347,7 @@ def test_harness_registry_manifest_uniqueness_and_negative_cases(tmp_path):
 def test_claude_zac_guard_denies_git_writes_allows_mv_and_fails_closed():
     """Claude Code ZAC guard denies git writes (exit 2), allows git mv/status, and fails closed."""
     claude_guard = (
-        ROOT
-        / "harnesses"
-        / "cognitive-lead-claude"
-        / "scripts"
-        / "zac_guard_claude.py"
+        ROOT / "harnesses" / "cognitive-lead-claude" / "scripts" / "zac_guard_claude.py"
     )
     mod = _load(claude_guard, "zac_guard_claude")
     for cmd in (
```
<!-- END_GIT_DIFF -->

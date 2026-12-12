# Task 470: Shell allow parity for Antigravity and Grok

**File:** `tasks/qa/470-shell-allow-parity-agy-grok.md`
**Source:** manager
**Type:** improvement
**Status:** open
**Submitted:** 2026-12-12T20:27:09Z

## Source Context

### Variant C: Manager (`**Source:** manager`)

## Goal

Stop ordinary shell prompts on Antigravity the same way Grok allows every bash command, and keep that contract in the checked-in templates plus the live global configs.

## Manager's Notes

The Manager asked to apply the Antigravity shell allow the same way as the Grok bash allow, then sync the change globally through a new task. Git add, checkout, commit, and push stay denied. `rm -rf` stays an ask on Antigravity. Do not replace the rest of the live settings files.

## Local TODOs

- [x] Add `command(*)` to the Antigravity settings template and the live CLI settings file
- [x] Add the Grok bash `*` allow to the checked-in template so it matches the live config
- [x] Update the harness docs and the regression tests
- [x] Verify the templates and the live files

## Acceptance Criteria

- [x] Antigravity allow list contains `command(*)` in the template and in `~/.gemini/antigravity-cli/settings.json`
- [x] Antigravity still denies `command(git add)`, `command(git checkout)`, `command(git commit)`, and `command(git push)`, and still asks for `command(rm -rf)`
- [x] Grok template and live `~/.grok/config.toml` allow `bash` pattern `*` and still deny the four Git write patterns
- [x] `docs/antigravity.md` and `docs/grok.md` describe the catch-all shell allow

## Verification Evidence

- **Test command:** rtk test uv run --with pytest pytest tests/test_antigravity_zac_guard.py::test_antigravity_autonomy_template_and_telegram_timeout tests/test_grok_gemini_adapters.py::test_grok_and_gemini_autonomy_templates_and_timeouts -q
- **Expected result:** both tests pass, and the live Antigravity and Grok configs contain the new allow rules without dropping the Git denies
- **Actual result:** Red run after the new asserts and before the rule text: `2 failed in 0.18s`, exit code 1. Green run after the regex and variant rules: `2 passed in 0.06s`, exit code 0. `python3 -m json.tool` on the Antigravity template and the live settings file exited 0. Live Antigravity settings keep `agentMode: auto`, 8 trusted workspaces, `command(*)` in allow, the four Git prefix denies, the git regex deny, `command(rm -rf)`, `command(rm)`, and the `rm` regex in ask. Live Grok config keeps the MCP servers, the bash `*` allow, the four `git …*` denies, the four `*git *…*` denies, and the `*rm *` ask. `systemctl --user is-active acp-agy.service` printed `active` after restart. `acp-grok` was not restarted.
- **Exit code:** 0

> Verification runner rule: `uv run --with pytest pytest tests/test_antigravity_zac_guard.py::test_antigravity_autonomy_template_and_telegram_timeout tests/test_grok_gemini_adapters.py::test_grok_and_gemini_autonomy_templates_and_timeouts -q` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** `command(*)` auto-approves shell commands that Auto mode would still have asked about. A deny or ask rule still wins, so the four Git writes stay blocked and `rm -rf` still asks. Commands the shell cannot analyze may still prompt.
- **Rollback plan:** Remove `command(*)` from the Antigravity allow lists and remove the bash `*` allow from the Grok template and live config. Restart `acp-agy` so the previous settings load again.

---

## Execution Log & Reasoning

Official Antigravity precedence is deny, then ask, then allow. `command(*)` therefore grants every shell command that is not already denied or asked. The four Git write commands stay denied, and `command(rm -rf)` stays an ask. The same shape on Grok is a bash `*` allow under the existing Git deny rules.

The live Antigravity file is outside the repo. Only `command(*)` was inserted into its allow list. Model, trusted workspaces, and the rest of the permissions stayed. The Grok live config already had the bash `*` allow from the previous session. The checked-in template now has the same rule, so a later merge does not drop it. The whole Grok config was not copied over the live file, because that file also holds the seven MCP servers.

`acp-agy` must be restarted before the running child reads the new allow list. `acp-grok` was left running because this session is that process. The new Grok rule is already in the live config and applies to the next session.

Changed files: Antigravity settings template, Grok config template, both harness docs, ADR-021, the two regression tests, and the changelog. The live Antigravity settings file is not in git.

Autopilot locked by Manager order until `PO_REVIEW_PENDING`. Mode file is `automatic`. The Hands chains QA and then Code Reviewer. Closure stays with the Manager.

QA returned `QA_REJECTED` and a hotfix that rewrites ask and deny rules to `command(rm -rf*)` and `command(git add*)`. That shape is not in the Antigravity command grammar. The fetched permissions page says `command` matches a prefix word by word, and the documented forms are `command(prefix)`, `command(regex:pattern)`, and `command(*)`. The page's own example uses `command(rm -rf)` with no star. `command(git add)` therefore already covers `git add .`, and `command(rm -rf)` already covers `rm -rf /tmp/x`. Deny still beats allow, so `command(*)` does not override those rules. The star suffix was not applied. Source: https://antigravity.google/docs/cli/permissions fetched 2026-12-12.

The second QA rejection accepted that prefix dispute and asked for documented regex rules plus Grok variant globs. Those rules are now in the Antigravity template and the live settings file, and in the Grok template and the live `~/.grok/config.toml`. The regex `.*\bgit(\s+-[^\s]+(\s+[^\s]+)?)*\s+(add|checkout|commit|push)\b.*` matches `git add .`, `git -C /tmp push`, `git -c user.email=a@b.c commit`, `env git push`, and `/usr/bin/git push`, and does not match `git status`. The `rm` regex matches `rm -fr /tmp/x`. Grok deny beats ask beats allow, so `*git *push*` and `*rm *` win over bash `*`. The live Antigravity file was edited with the native editor. Model, trusted workspaces, and MCP entries were left in place. `acp-agy` was restarted and is active. `acp-grok` was not restarted.

Stack scan: project root `/home/mohammad/cognitive-lead-hq`. No product-app marker matched this change. Matched skill: `testing-verification`. Reason: docs-only skip — permission templates, harness docs, and regression tests. The task file is already in `tasks/qa/`, so the re-stage uses `stage_and_inject_diff` and does not call `qa_transition`.

Third QA turn returned `QA_PASSED`. The Code Reviewer then returned `PO_REVIEW_PENDING`. Technical approval is recorded. No commit and no move to `tasks/completed/`. Closure waits for the Manager phrase `Approved for closure`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/.agents/plugins/cognitive-lead-grok/config.toml.template b/.agents/plugins/cognitive-lead-grok/config.toml.template
index 6697266..0f22d8a 100644
--- a/.agents/plugins/cognitive-lead-grok/config.toml.template
+++ b/.agents/plugins/cognitive-lead-grok/config.toml.template
@@ -42,6 +42,38 @@ action = "allow"
 tool = "bash"
 pattern = "git diff*"

+# Every other shell command is allowed. Deny still beats ask, which beats
+# this allow. The variant rules cover flag forms and absolute paths.
+[[permission.rules]]
+action = "allow"
+tool = "bash"
+pattern = "*"
+
+[[permission.rules]]
+action = "deny"
+tool = "bash"
+pattern = "*git *add*"
+
+[[permission.rules]]
+action = "deny"
+tool = "bash"
+pattern = "*git *checkout*"
+
+[[permission.rules]]
+action = "deny"
+tool = "bash"
+pattern = "*git *commit*"
+
+[[permission.rules]]
+action = "deny"
+tool = "bash"
+pattern = "*git *push*"
+
+[[permission.rules]]
+action = "ask"
+tool = "bash"
+pattern = "*rm *"
+
 [[permission.rules]]
 action = "allow"
 tool = "read"
diff --git a/.agents/plugins/cognitive-lead/settings.json.template b/.agents/plugins/cognitive-lead/settings.json.template
index 3b9f021..c3b2376 100644
--- a/.agents/plugins/cognitive-lead/settings.json.template
+++ b/.agents/plugins/cognitive-lead/settings.json.template
@@ -7,6 +7,7 @@
       "write_file",
       "edit_file",
       "run_command",
+      "command(*)",
       "search_web",
       "invoke_subagent",
       "manage_subagents",
@@ -32,13 +33,16 @@
     ],
     "ask": [
       "mcp(cognitive-lead_memory/delete_memory)",
-      "command(rm -rf)"
+      "command(rm -rf)",
+      "command(rm)",
+      "command(regex:.*\\brm\\b.*)"
     ],
     "deny": [
       "command(git add)",
       "command(git checkout)",
       "command(git commit)",
-      "command(git push)"
+      "command(git push)",
+      "command(regex:.*\\bgit(\\s+-[^\\s]+(\\s+[^\\s]+)?)*\\s+(add|checkout|commit|push)\\b.*)"
     ]
   }
 }
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 6cbf3ee..bd2da46 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Changed

+- **Task 470 — Catch-all shell allow for Antigravity and Grok (2026-12-12):** added `command(*)` to `.agents/plugins/cognitive-lead/settings.json.template` and the live `~/.gemini/antigravity-cli/settings.json` allow list, and added a bash `*` allow to `.agents/plugins/cognitive-lead-grok/config.toml.template` so it matches the live `~/.grok/config.toml`. Git add, checkout, commit, and push stay denied. Antigravity still asks for `command(rm -rf)`. Deny beats ask beats allow. Documented in `docs/antigravity.md`, `docs/grok.md`, and ADR-021.
+
 - **Task 468 — Five-harness full autonomy and adapter parity fixes (2026-12-12):** fixed all five audit findings (A1–A5) for 100% non-interactive XML task execution across OpenCode, Antigravity, Cursor, Grok Build, and Gemini CLI while preserving ZAC git write denies. Added `.agents/plugins/cognitive-lead/settings.json.template` (`agentMode: "auto"`, `usageIndicators`, built-in + 7 MCP allow rules, 4 ZAC git denies), raised Antigravity and Grok `telegram` MCP timeouts to 300s, and updated `antigravity-hands.md` skill path; added `.agents/plugins/cognitive-lead-cursor/cli-config.permissions.json` (`approvalMode: "allowlist"`, `Read(**)`, `Write(**)`, `Shell(*)`, 7 MCP allows, ZAC + `rm -rf` denies); converted `.agents/plugins/cognitive-lead-grok/config.toml.template` to `[[permission.rules]]` array-of-tables with `write`/`edit` allow rules; updated `.agents/plugins/cognitive-lead-gemini/settings.json.template` to `defaultApprovalMode: "auto_edit"` (schema-valid enum, while CLI launches still use `--approval-mode=yolo` via `scripts/shell-aliases.sh`) with `security.folderTrust.enabled: false`; and expanded `external_directory` allow rules in `opencode.json` and `agents/cognitive-executor.md` for HQ global harness config directories (`*/.config/{opencode,zed,systemd/user}/**`, `*/.{cursor,grok,gemini}/**`). Added regression tests in `tests/test_antigravity_zac_guard.py`, `tests/test_cursor_zac_guard.py`, and `tests/test_grok_gemini_adapters.py`, updated `docs/{antigravity,cursor,grok,gemini-cli}.md`, `agents/DECISIONS.md`, and ADR-020 in `docs/DECISIONS.md`, synced all 5 global harness configs, and restarted `acp-{opencode,agy,grok}.service`.

 ### Fixed
diff --git a/docs/DECISIONS.md b/docs/DECISIONS.md
index 3a2129c..b745cdc 100644
--- a/docs/DECISIONS.md
+++ b/docs/DECISIONS.md
@@ -141,3 +141,10 @@
 - **Decision:** Ship `.agents/plugins/cognitive-lead/settings.json.template` (`agentMode: "auto"`, `usageIndicators`, full tool/MCP allows, ZAC git denies), `.agents/plugins/cognitive-lead-cursor/cli-config.permissions.json` (`approvalMode: "allowlist"`, `Write(**)`, `Shell(*)`, `Mcp(...)`, ZAC git denies), `[[permission.rules]]` with `write`/`edit` allows in `.agents/plugins/cognitive-lead-grok/config.toml.template`, `defaultApprovalMode: "auto_edit"` + `folderTrust.enabled: false` in `.agents/plugins/cognitive-lead-gemini/settings.json.template`, 300s Telegram MCP timeouts in Antigravity and Grok, and explicit `external_directory` allow rules for HQ global harness config areas in `opencode.json` and `agents/cognitive-executor.md`.
 - **Consequences:** All five harnesses execute XML tasks 100% non-interactively while preserving ZAC git write denies and keeping `*` external directories gated as `ask`.
 - **Rollback:** Revert the five template/config changes and restore the prior global harness settings backups.
+
+## [2026-12-12] ADR-021: Catch-all shell allow for Antigravity and Grok
+
+- **Context:** Grok bash rules named only a few `git` commands, so every other shell command fell through to a prompt. Antigravity `auto` mode still asks for commands it treats as risky, and the checked-in allow list had `run_command` without the documented `command(*)` grant. Official Antigravity precedence is deny, then ask, then allow.
+- **Decision:** Allow `command(*)` on Antigravity and `bash` pattern `*` on Grok. Keep the four Git write prefix denies and add a documented `command(regex:…)` deny for flag and absolute-path forms. Keep `command(rm -rf)`, and also ask on `command(rm)` plus a documented `rm` regex. On Grok, deny `*git *add*`, `*git *checkout*`, `*git *commit*`, and `*git *push*`, and ask on `*rm *`. Sync the templates and the live global configs without replacing model, workspace, credential, or MCP entries.
+- **Consequences:** Ordinary shell commands are covered by an allow rule. Git add, checkout, commit, and push stay denied, including `git -C <path> push` and `/usr/bin/git push`. `rm`, `rm -rf`, and `rm -fr` still ask. A command the tool cannot analyze can still prompt. A running CLI process keeps the previous rules until that process starts again.
+- **Rollback:** Remove `command(*)`, the regex and `command(rm)` rules, the bash `*` allow, the `*git *…*` denies, and the `*rm *` ask from the templates and the live configs, then restart the affected CLI process.
diff --git a/docs/antigravity.md b/docs/antigravity.md
index 6add6fd..32aed7e 100644
--- a/docs/antigravity.md
+++ b/docs/antigravity.md
@@ -52,11 +52,11 @@ Add `"agentMode": "auto"` (to persist Auto mode and suppress the unconfigured-de
 }
 ```

-The file at `~/.gemini/antigravity-cli/settings.json` lives outside the repository workspace and is edited manually by the Manager, never by Hands.
+The file at `~/.gemini/antigravity-cli/settings.json` lives outside the repository. Keep its model, trusted workspaces, and credentials. When this permission contract changes, copy the template `permissions` rules into that file. Do not replace the rest of the file.

-- **Allow:** built-in execution tools (`read_file`, `write_file`, `edit_file`, `run_command`, `search_web`, `invoke_subagent`, `manage_subagents`, `define_subagent`, `send_message`, `manage_task`, `schedule`, `ask_question`, `update_steps`), `read_file(/tmp)`, `write_file(/tmp)`, and all non-destructive `cognitive-lead_*` MCP tools (`context/*`, `lint/*`, `brain/*`, `web/*`, `telegram/*`, `planner/*`, and `memory/{list_namespaces,search_memory,read_memory,store_memory,rebuild_memory_index}`). `mcp_config.json` sets `telegram.timeoutSeconds` to `300`.
-- **Ask:** `mcp(cognitive-lead_memory/delete_memory)` and `command(rm -rf)`.
-- **Deny:** `command(git add)`, `command(git checkout)`, `command(git commit)`, `command(git push)` (defense in depth alongside `zac-guard`).
+- **Allow:** built-in execution tools (`read_file`, `write_file`, `edit_file`, `run_command`, `search_web`, `invoke_subagent`, `manage_subagents`, `define_subagent`, `send_message`, `manage_task`, `schedule`, `ask_question`, `update_steps`), `command(*)` (every other shell command), `read_file(/tmp)`, `write_file(/tmp)`, and all non-destructive `cognitive-lead_*` MCP tools (`context/*`, `lint/*`, `brain/*`, `web/*`, `telegram/*`, `planner/*`, and `memory/{list_namespaces,search_memory,read_memory,store_memory,rebuild_memory_index}`). `mcp_config.json` sets `telegram.timeoutSeconds` to `300`. Deny beats ask beats allow, so the Git denies and the `rm` asks still win over `command(*)`.
+- **Ask:** `mcp(cognitive-lead_memory/delete_memory)`, `command(rm -rf)`, `command(rm)`, and `command(regex:.*\brm\b.*)`.
+- **Deny:** `command(git add)`, `command(git checkout)`, `command(git commit)`, `command(git push)`, and `command(regex:.*\bgit(\s+-[^\s]+(\s+[^\s]+)?)*\s+(add|checkout|commit|push)\b.*)` (defense in depth alongside `zac-guard`). The prefix rules cover `git add .`. The regex covers flag forms such as `git -C <path> push` and absolute paths such as `/usr/bin/git push`.

 ### Auth, Usage, and Validation (`agy 1.5.28`)

diff --git a/docs/grok.md b/docs/grok.md
index 9e9065e..7bc9267 100644
--- a/docs/grok.md
+++ b/docs/grok.md
@@ -38,4 +38,4 @@ cp .agents/plugins/cognitive-lead-grok/agents/cognitive-discovery.md ~/.grok/age
 cp .agents/plugins/cognitive-lead-grok/rules/grok-hands.md ~/.grok/rules/
 ```

-Merge `config.toml.template` if `~/.grok/config.toml` already exists (it uses `[[permission.rules]]` array-of-tables with `write` and `edit` allow rules alongside the 4 ZAC git denies, and sets `tool_timeout_sec = 300` on `[mcp_servers.telegram]`). Source `scripts/shell-aliases.sh` so `grok` launches with `--always-approve` while subcommands (`grok update`, `grok mcp`, etc.) pass through unchanged. Grok Build also supports `GROK_AGENT` (to pin a default agent definition path or name) and `GROK_CURSOR_*_ENABLED` compatibility scanners (on by default).
+Merge `config.toml.template` if `~/.grok/config.toml` already exists (it uses `[[permission.rules]]` array-of-tables with `write` and `edit` allow rules, a bash `*` allow for every other shell command, the 4 ZAC git denies, variant denies `*git *add*`, `*git *checkout*`, `*git *commit*`, and `*git *push*`, an ask rule `*rm *`, and `tool_timeout_sec = 300` on `[mcp_servers.telegram]`). Deny beats ask, and both beat the bash `*` allow, so `git -C <path> push` and `/usr/bin/git push` stay denied and `rm -fr /tmp/x` still asks. A new session loads the merged rules. Do not overwrite an existing config that already has MCP servers or auth. Source `scripts/shell-aliases.sh` so `grok` launches with `--always-approve` while subcommands (`grok update`, `grok mcp`, etc.) pass through unchanged. Grok Build also supports `GROK_AGENT` (to pin a default agent definition path or name) and `GROK_CURSOR_*_ENABLED` compatibility scanners (on by default).
diff --git a/tests/test_antigravity_zac_guard.py b/tests/test_antigravity_zac_guard.py
index 868c5ea..ed11c5a 100644
--- a/tests/test_antigravity_zac_guard.py
+++ b/tests/test_antigravity_zac_guard.py
@@ -112,6 +112,7 @@ def test_antigravity_autonomy_template_and_telegram_timeout():
     allow = tpl["permissions"]["allow"]
     for tool in ("read_file", "write_file", "edit_file", "run_command", "update_steps"):
         assert tool in allow, f"missing {tool} in permissions.allow"
+    assert "command(*)" in allow
     for srv in ("context", "lint", "brain", "web", "telegram", "planner"):
         assert f"mcp(cognitive-lead_{srv}/*)" in allow
     assert any(entry.startswith("mcp(cognitive-lead_memory/") for entry in allow)
@@ -119,6 +120,15 @@ def test_antigravity_autonomy_template_and_telegram_timeout():
     deny = tpl["permissions"]["deny"]
     for cmd in ("command(git add)", "command(git checkout)", "command(git commit)", "command(git push)"):
         assert cmd in deny
+    ask = tpl["permissions"]["ask"]
+    assert "command(rm)" in ask
+    assert "command(rm -rf)" in ask
+    assert any(entry.startswith("command(regex:") and "rm" in entry for entry in ask)
+    assert any(
+        entry.startswith("command(regex:") and "add|checkout|commit|push" in entry for entry in deny
+    )
+    assert "command(*)" not in deny
+    assert not any(entry.startswith("command(regex:") for entry in allow)

     mcp_cfg = json.loads((plugin_dir / "mcp_config.json").read_text(encoding="utf-8"))
     assert mcp_cfg["mcpServers"]["telegram"]["timeoutSeconds"] == 300
diff --git a/tests/test_grok_gemini_adapters.py b/tests/test_grok_gemini_adapters.py
index 2eb79a4..71daa60 100644
--- a/tests/test_grok_gemini_adapters.py
+++ b/tests/test_grok_gemini_adapters.py
@@ -166,6 +166,10 @@ def test_grok_and_gemini_autonomy_templates_and_timeouts():
     assert {"action": "allow", "tool": "edit"} in rules
     for pat in ("git add*", "git checkout*", "git commit*", "git push*"):
         assert {"action": "deny", "tool": "bash", "pattern": pat} in rules
+    for pat in ("*git *add*", "*git *checkout*", "*git *commit*", "*git *push*"):
+        assert {"action": "deny", "tool": "bash", "pattern": pat} in rules
+    assert {"action": "ask", "tool": "bash", "pattern": "*rm *"} in rules
+    assert {"action": "allow", "tool": "bash", "pattern": "*"} in rules
     assert grok_cfg["mcp_servers"]["telegram"]["tool_timeout_sec"] == 300

     gemini_tpl = json.loads(
```
<!-- END_GIT_DIFF -->

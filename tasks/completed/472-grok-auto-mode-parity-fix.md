# Task 472: Grok auto-mode parity fix for all Hands

**File:** `tasks/qa/472-grok-auto-mode-parity-fix.md`
**Source:** manager
**Type:** bug
**Status:** in-progress
**Submitted:** 2026-12-13T12:45:00Z
**Started:** 2026-12-13T12:44:35Z

## Source Context

### Variant C: Manager (`**Source:** manager`)

## Goal

Make the Grok Hands behave like the other Hands on auto-approval in both Zed ACP and terminal TUI surfaces, and keep repo templates, live global config, and docs in sync.

## Manager's Notes

- Grok must run in auto mode like Antigravity auto-allowed and OpenCode `--auto`; all Hands must have the same behavior.
- Manager approved both-surface diagnosis, the simple fix without a pre-created task file, and then asked for this task record plus temporary automatic mode with Brain QA and review.

## Local TODOs

- [x] Diagnose launch flags, live copies, and configs for all three Hands
- [x] Probe live ACP permission behavior for bash, write, and MCP tools
- [x] Sync live grok config and fix the repo template, test, and docs
- [x] Restart the grok ACP daemon and rerun parity probes
- [x] Sync global installs and verify generated plugin state
- [ ] Verify functionality through Brain QA and code review

## Acceptance Criteria

- [x] Live `~/.grok/config.toml` loads with 0 skipped permission rules and includes the `edit` allow rule
- [x] Repo grok template contains no invalid `tool = "write"` rule and the regression test asserts its absence
- [x] Parity write probes show zero permission requests for grok fresh, Antigravity, OpenCode, and grok via the daemon
- [x] Adapter regression tests pass with exit code 0 through the recorded `rtk test` command
- [x] Global sync verified: grok plugin build check in sync, live config merged, daemon restarted
- [x] `docs/grok.md` matches the corrected template behavior

## Verification Evidence

- **Test command:** rtk test uv run --with pytest python -m pytest tests/test_grok_gemini_adapters.py -q
- **Expected result:** all adapter tests pass with exit code 0
- **Actual result:** 9 passed in 0.45s (an earlier attempt with system python failed only because pytest was not installed, so the rerun used `uv run --with pytest`)
- **Exit code:** 0
- **Config probe:** `grok inspect` reports Permissions source `/home/mohammad/.grok/config.toml` with 15 loaded and 0 skipped rules
- **Parity probes:** identical temp-file write prompts over ACP stdio produced 0 `session/request_permission` requests and created the file on grok fresh, `agy acp --agent cognitive-executor`, `opencode acp`, and grok through `acp-hands.sh grok` (daemon attach created the file with 0 requests; its prompt-result wait timed out amid buffered replay while another session was in flight)
- **Global sync:** `python3 scripts/build_antigravity_plugin.py --check --target grok` reports in sync with 43 generated files, and `~/.grok/agents/cognitive-executor.md` matches the repo plugin copy

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Removing the `write` rule could reintroduce edit prompts if a future grok version expects it, and the staged test file already carried unrelated formatting changes in the worktree before this fix.
- **Rollback plan:** Restore the removed rule block in the template and live config from git history, rerun `grok inspect` and the adapter tests, then restart `acp-grok`.

---

## Execution Log & Reasoning

- Diagnosis: the grok daemon command already carried `--always-approve` (`scripts/acp-hands.sh:64`), the terminal alias injects the same flag, and `[ui] permission_mode = "always-approve"` is the correct TUI value per grok 1.0.106 binary strings, so launch flags were not the gap.
- Trap avoided: a live probe with `--permission-mode auto` added emitted one edit permission request, while plain `--always-approve` emitted zero for bash, write, and MCP tool calls, so the literal auto flag was not adopted.
- Defect 1: live `~/.grok/config.toml` was missing the template `edit` allow rule (drift), fixed by merging the rule into the live config.
- Defect 2: both live config (after the first sync) and the repo template carried `tool = "write"`, which `grok inspect` reports as an unknown variant that gets skipped; expected variants include `edit`, `read`, `bash`, and `mcp`. The invalid rule was removed from the live config and from `.agents/plugins/cognitive-lead-grok/config.toml.template`, keeping the valid `edit` allow.
- Test corrected: `tests/test_grok_gemini_adapters.py` now asserts the `write` rule is absent with an explanatory comment and keeps the `edit` allow assertion.
- Docs corrected: `docs/grok.md` now describes the single `edit` allow rule and records the verified unknown-variant behavior.
- Service: `acp-grok` was restarted after each live config change; final status shows the daemon running with a fresh grok child on the unchanged `--always-approve stdio` command.
- Assumption A1: the large formatting diff already present in the test file predates this fix (the file was already modified in the worktree), so it is staged as-is and flagged here for QA and review instead of being reverted.
- Known separate gap: grok `ask_user_question` calls fail in Zed with Method not found in the journal, which stalls questions rather than tool approvals and needs its own follow-up if the Manager wants it fixed.
- Brain QA verdict: `QA_PASSED` with no blocking findings (one non-blocking note to rerun the daemon probe alone for clean proof).
- Brain review verdict: `PO_REVIEW_PENDING` — technically approved with no code fixes; low-severity notes only (pre-existing test formatting churn, daemon probe timeout during concurrency). Closure awaits the Manager approval word.
- Manager decision at the closure relay: Keep in QA. The task stays in `tasks/qa/` unclosed, and temporary automatic mode was reverted to manual.
- Amendment (Manager reported grok ACP still asks for shell approvals): a fresh-process battery proved the `*rm *` ask glob fired on `rm -f <file>` and even on `echo confirm done` (substring `rm ` inside "confirm"), while `echo` and `git status` never asked. Earlier probes missed it because they used commands without that substring, and `--always-approve` does not override an explicit ask rule.
- Amendment fix (Manager chose ask-only-`rm -rf`, mirroring Antigravity): the single `*rm *` ask rule was replaced in the live config and the template with token patterns `rm -rf *`, `* rm -rf *`, and `*/rm -rf *`; the regression test now asserts the old glob is absent and the three token patterns are present; `docs/grok.md` and the changelog record the verified behavior. Re-verification, re-staging, and Brain re-checks follow in this amendment round.
- Amendment verification: `grok inspect` reports 17 loaded and 0 skipped rules, adapter tests pass 9 of 9 through the recorded `rtk test` command, `acp-grok` restarted on the new config, and a fresh-process battery of five separate shell calls (`echo`, `rm -f`, `echo confirm done`, `rm -rf` on a temp dir, `git status`) produced exactly 1 permission request for the `rm -rf` call and none for the other four.
- Amendment Brain QA verdict: `QA_PASSED` (notes only: `rm -fr`, `rm -R`, and long-flag forms bypass the token list; plain `rm -f` auto-allows per Manager choice; no automated glob-match test for grok semantics, live proof only).
- Amendment Brain review verdict: `PO_REVIEW_PENDING` — technically approved with no code fixes required. Closure awaits the Manager approval word at this relay.
- Manager decision at the amendment closure relay: Keep in QA. The task stays in `tasks/qa/` unclosed, and temporary automatic mode was reverted to manual.
- Zed-side research (2026-12-13, blowsh deep search, folded at Manager request): the shell approval asks were grok-side (the proven `*rm *` ask glob), not Zed-side. Two genuine Zed edges remain. Edge 1: if Zed launches grok directly with the terminal capability advertised, grok delegates shell execution to the client via ACP `terminal/create` (reproduced in probes: internal permission interaction auto-resolved under yolo, then `terminal/create` sent to the client), and Zed hosts that execution with its own shell policy that `terminal.shell` does not control (zed discussion 61465, feature request with no per-agent override yet). Edge 2: grok `ask_user_question` over ACP gets stuck in Zed because Zed does not implement the `_x.ai/ask_user_question` extension (zed issue 58484, closed as not planned; same Method not found errors appear in this host journal).
- Zed-side workaround verdict: the supported local pattern is already in place and should stay — Zed must launch grok through the `acp-hands.sh grok` daemon wrapper (custom `agent_servers` entry, never the direct registry `grok agent stdio`), because the daemon strips `fs` and `terminal` client capabilities on cold initialize so grok runs shell locally under `--always-approve`. This matches the ACP v2 RFD direction that removes the top-level terminal execution capability from client capabilities. If a daemon child was ever initialized unstripped, restart `acp-grok` so the next cold initialize is sanitized.
- Recommended follow-up for Edge 2 (not implemented in this round): add a grok agent rule for ACP sessions — never call `ask_user_question` over ACP; ask in prose and end the turn, or decide and log the assumption per the Hands autonomy protocol. Optional later hardening: teach the daemon session-affinity routing for agent-to-client requests (`terminal/create`, `fs/*`, permission requests) so responses never cross attaches. Grok permission docs corroborate the mode split used here: `auto` is a classifier that may still prompt for dangerous calls, while `always-approve` auto-approves tool calls with deny rules and hooks still applying.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/.agents/plugins/cognitive-lead-grok/config.toml.template b/.agents/plugins/cognitive-lead-grok/config.toml.template
index 33672c5..be5f294 100644
--- a/.agents/plugins/cognitive-lead-grok/config.toml.template
+++ b/.agents/plugins/cognitive-lead-grok/config.toml.template
@@ -77,15 +77,21 @@ pattern = "*git *push*"
 [[permission.rules]]
 action = "ask"
 tool = "bash"
-pattern = "*rm *"
+pattern = "rm -rf *"

 [[permission.rules]]
-action = "allow"
-tool = "read"
+action = "ask"
+tool = "bash"
+pattern = "* rm -rf *"
+
+[[permission.rules]]
+action = "ask"
+tool = "bash"
+pattern = "*/rm -rf *"

 [[permission.rules]]
 action = "allow"
-tool = "write"
+tool = "read"

 [[permission.rules]]
 action = "allow"
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 5f5749b..27b4f24 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -6,6 +6,12 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ## [Unreleased]

+### Fixed
+
+- **Task 472 — Grok auto-mode parity for all Hands (2026-12-13):** removed the invalid `tool = "write"` permission rule from `.agents/plugins/cognitive-lead-grok/config.toml.template` and the live `~/.grok/config.toml` (grok 1.0.106 rejects `write` as an unknown variant and skips the rule, verified with `grok inspect` at 15 loaded and 0 skipped), merged the missing `edit` allow rule into the live config so it matches the template, corrected the assertion in `tests/test_grok_gemini_adapters.py`, and documented the behavior in `docs/grok.md`. Grok already launches auto-approved via `--always-approve` (daemon, shell alias, and `[ui] permission_mode`); adding the literal `--permission-mode auto` was probed and rejected because it made grok ask for edits. Parity write probes over ACP stdio showed zero permission requests on grok fresh, `agy`, `opencode`, and grok via the daemon after restarting `acp-grok`.
+
+- **Task 472 amendment — Grok ask rule narrowed to `rm -rf` tokens (2026-12-13):** live battery probes proved the `*rm *` ask glob also fired on `echo confirm done`, so the three token patterns `rm -rf *`, `* rm -rf *`, and `*/rm -rf *` now replace it in `.agents/plugins/cognitive-lead-grok/config.toml.template` and the live `~/.grok/config.toml`, mirroring Antigravity `command(rm -rf)`. Plain `rm -f` cleanup and words containing `rm ` no longer ask in grok ACP or TUI; ZAC git denies are unchanged.
+
 ## [9.101.0] - 2026-12-12

 ### Changed
diff --git a/docs/grok.md b/docs/grok.md
index 29b1eae..18a1604 100644
--- a/docs/grok.md
+++ b/docs/grok.md
@@ -39,4 +39,4 @@ cp .agents/plugins/cognitive-lead-grok/agents/cognitive-executor.md ~/.grok/agen
 cp .agents/plugins/cognitive-lead-grok/rules/grok-hands.md ~/.grok/rules/
 ```

-Merge `config.toml.template` if `~/.grok/config.toml` already exists (it uses `[[permission.rules]]` array-of-tables with `write` and `edit` allow rules, a bash `*` allow for every other shell command, the 4 ZAC git denies, variant denies `*git *add*`, `*git *checkout*`, `*git *commit*`, and `*git *push*`, an ask rule `*rm *`, `[agent] name = "cognitive-executor"`, and `tool_timeout_sec = 300` on `[mcp_servers.telegram]`). Copy `agents/cognitive-executor.md` into `~/.grok/agents/` with that merge. ACP `grok agent stdio` loads the agent by that name. `--agent-profile` and a `GROK_AGENT` path do not load on the daemon route. A running ACP child keeps the previous agent until `acp-grok` starts again. Deny beats ask, and both beat the bash `*` allow, so `git -C <path> push` and `/usr/bin/git push` stay denied and `rm -fr /tmp/x` still asks. A new session loads the merged rules. Do not overwrite an existing config that already has MCP servers or auth. Source `scripts/shell-aliases.sh` so `grok` launches with `--always-approve` while subcommands (`grok update`, `grok mcp`, etc.) pass through unchanged. Grok Build also supports `GROK_AGENT` (to pin a default agent definition path or name) and `GROK_CURSOR_*_ENABLED` compatibility scanners (on by default).
+Merge `config.toml.template` if `~/.grok/config.toml` already exists (it uses `[[permission.rules]]` array-of-tables with an `edit` allow rule (grok 1.0.106 rejects `tool = "write"` as an unknown variant and skips that rule, verified with `grok inspect`), a bash `*` allow for every other shell command, the 4 ZAC git denies, variant denies `*git *add*`, `*git *checkout*`, `*git *commit*`, and `*git *push*`, ask rules for `rm -rf` token commands only (`rm -rf *`, `* rm -rf *`, `*/rm -rf *`; plain `rm -f` cleanup and words containing `rm ` such as confirm do not ask), `[agent] name = "cognitive-executor"`, and `tool_timeout_sec = 300` on `[mcp_servers.telegram]`). Copy `agents/cognitive-executor.md` into `~/.grok/agents/` with that merge. ACP `grok agent stdio` loads the agent by that name. `--agent-profile` and a `GROK_AGENT` path do not load on the daemon route. A running ACP child keeps the previous agent until `acp-grok` starts again. Deny beats ask, and both beat the bash `*` allow, so `git -C <path> push` and `/usr/bin/git push` stay denied and `rm -rf /tmp/x` still asks (verified live: `echo confirm done` and `rm -f <file>` no longer ask, while `rm -rf <dir>` does). A new session loads the merged rules. Do not overwrite an existing config that already has MCP servers or auth. Source `scripts/shell-aliases.sh` so `grok` launches with `--always-approve` while subcommands (`grok update`, `grok mcp`, etc.) pass through unchanged. Grok Build also supports `GROK_AGENT` (to pin a default agent definition path or name) and `GROK_CURSOR_*_ENABLED` compatibility scanners (on by default).
diff --git a/tests/test_grok_gemini_adapters.py b/tests/test_grok_gemini_adapters.py
index a2539aa..35c1cf0 100644
--- a/tests/test_grok_gemini_adapters.py
+++ b/tests/test_grok_gemini_adapters.py
@@ -1,4 +1,5 @@
 """Regression tests for Grok TUI, Gemini CLI adapters, and bash launcher aliases."""
+
 import importlib.util
 import json
 import subprocess
@@ -6,8 +7,22 @@ import sys
 from pathlib import Path

 ROOT = Path(__file__).resolve().parents[1]
-GROK_GUARD = ROOT / ".agents" / "plugins" / "cognitive-lead-grok" / "scripts" / "zac_guard_grok.py"
-GEMINI_GUARD = ROOT / ".agents" / "plugins" / "cognitive-lead-gemini" / "scripts" / "zac_guard_gemini.py"
+GROK_GUARD = (
+    ROOT
+    / ".agents"
+    / "plugins"
+    / "cognitive-lead-grok"
+    / "scripts"
+    / "zac_guard_grok.py"
+)
+GEMINI_GUARD = (
+    ROOT
+    / ".agents"
+    / "plugins"
+    / "cognitive-lead-gemini"
+    / "scripts"
+    / "zac_guard_gemini.py"
+)
 ALIASES = ROOT / "scripts" / "shell-aliases.sh"


@@ -20,15 +35,40 @@ def _load(path: Path, name: str):

 def test_grok_guard_denies_git_writes_and_allows_mv():
     mod = _load(GROK_GUARD, "zac_guard_grok")
-    for cmd in ("git add .", "/usr/bin/git commit -m x", "git --git-dir=/tmp/.git push", "git -c a=b checkout main"):
+    for cmd in (
+        "git add .",
+        "/usr/bin/git commit -m x",
+        "git --git-dir=/tmp/.git push",
+        "git -c a=b checkout main",
+    ):
         res = mod.decide({"tool_name": "Bash", "tool_input": {"command": cmd}})
         assert res["decision"] == "deny"
         assert res["hookSpecificOutput"]["permissionDecision"] == "deny"
-    assert mod.decide({"tool_name": "Bash", "tool_input": {"command": "git mv a b"}})["decision"] == "allow"
-    assert mod.decide({"tool_name": "Bash", "tool_input": {"command": "git status"}})["decision"] == "allow"
-    assert mod.decide({"tool_name": "Read", "tool_input": {"path": "AGENTS.md"}})["decision"] == "allow"
+    assert (
+        mod.decide({"tool_name": "Bash", "tool_input": {"command": "git mv a b"}})[
+            "decision"
+        ]
+        == "allow"
+    )
+    assert (
+        mod.decide({"tool_name": "Bash", "tool_input": {"command": "git status"}})[
+            "decision"
+        ]
+        == "allow"
+    )
+    assert (
+        mod.decide({"tool_name": "Read", "tool_input": {"path": "AGENTS.md"}})[
+            "decision"
+        ]
+        == "allow"
+    )
     assert mod.decide(["bad"])["decision"] == "ask"
-    assert mod.decide({"tool_name": "Bash", "tool_input": {"command": ["git", "add"]}})["decision"] == "ask"
+    assert (
+        mod.decide({"tool_name": "Bash", "tool_input": {"command": ["git", "add"]}})[
+            "decision"
+        ]
+        == "ask"
+    )


 def test_grok_guard_cli_exit_2_on_deny():
@@ -44,21 +84,53 @@ def test_grok_guard_cli_exit_2_on_deny():

 def test_gemini_guard_denies_git_writes_and_allows_mv():
     mod = _load(GEMINI_GUARD, "zac_guard_gemini")
-    for cmd in ("git add .", "/usr/bin/git commit -m x", "git --git-dir=/tmp/.git push", "git checkout main"):
-        res = mod.decide({"tool_name": "run_shell_command", "tool_input": {"command": cmd}})
+    for cmd in (
+        "git add .",
+        "/usr/bin/git commit -m x",
+        "git --git-dir=/tmp/.git push",
+        "git checkout main",
+    ):
+        res = mod.decide(
+            {"tool_name": "run_shell_command", "tool_input": {"command": cmd}}
+        )
         assert res["decision"] == "deny"
         assert "reason" in res
-    assert mod.decide({"tool_name": "run_shell_command", "tool_input": {"command": "git mv a b"}})["decision"] == "allow"
-    assert mod.decide({"tool_name": "run_shell_command", "tool_input": {"command": "git status"}})["decision"] == "allow"
-    assert mod.decide({"tool_name": "read_file", "tool_input": {"path": "AGENTS.md"}})["decision"] == "allow"
+    assert (
+        mod.decide(
+            {"tool_name": "run_shell_command", "tool_input": {"command": "git mv a b"}}
+        )["decision"]
+        == "allow"
+    )
+    assert (
+        mod.decide(
+            {"tool_name": "run_shell_command", "tool_input": {"command": "git status"}}
+        )["decision"]
+        == "allow"
+    )
+    assert (
+        mod.decide({"tool_name": "read_file", "tool_input": {"path": "AGENTS.md"}})[
+            "decision"
+        ]
+        == "allow"
+    )
     assert mod.decide(["bad"])["decision"] == "deny"
-    assert mod.decide({"tool_name": "run_shell_command", "tool_input": {"command": 123}})["decision"] == "deny"
+    assert (
+        mod.decide({"tool_name": "run_shell_command", "tool_input": {"command": 123}})[
+            "decision"
+        ]
+        == "deny"
+    )


 def test_gemini_guard_cli_outputs_valid_json_exit_0_per_spec():
     proc = subprocess.run(
         [sys.executable, str(GEMINI_GUARD)],
-        input=json.dumps({"tool_name": "run_shell_command", "tool_input": {"command": "git commit -m x"}}),
+        input=json.dumps(
+            {
+                "tool_name": "run_shell_command",
+                "tool_input": {"command": "git commit -m x"},
+            }
+        ),
         text=True,
         capture_output=True,
     )
@@ -91,7 +163,9 @@ def test_builder_emits_grok_and_gemini_targets():

 def test_shell_aliases_syntax_and_subcommand_passthrough():
     assert ALIASES.is_file()
-    syntax = subprocess.run(["bash", "-n", str(ALIASES)], text=True, capture_output=True)
+    syntax = subprocess.run(
+        ["bash", "-n", str(ALIASES)], text=True, capture_output=True
+    )
     assert syntax.returncode == 0, syntax.stderr
     # Verify wrapper injects flags on bare/prompt invocations and passes subcommands untouched
     probe = subprocess.run(
@@ -118,10 +192,15 @@ def test_shell_aliases_syntax_and_subcommand_passthrough():
     assert probe.returncode == 0, probe.stderr
     lines = probe.stdout.strip().splitlines()
     assert lines[0] == "agy --version"
-    assert "--agent cognitive-executor" in lines[1] and "--dangerously-skip-permissions" in lines[1]
+    assert (
+        "--agent cognitive-executor" in lines[1]
+        and "--dangerously-skip-permissions" in lines[1]
+    )
     assert "--agent custom" in lines[2] and "--agent cognitive-executor" not in lines[2]
     assert lines[3] == "agent mcp list"
-    assert "--force" in lines[4] and "--approve-mcps" in lines[4] and "--trust" in lines[4]
+    assert (
+        "--force" in lines[4] and "--approve-mcps" in lines[4] and "--trust" in lines[4]
+    )
     assert lines[5] == "grok update"
     assert "--always-approve" in lines[6]
     assert lines[7] == "gemini extensions list"
@@ -131,13 +210,19 @@ def test_shell_aliases_syntax_and_subcommand_passthrough():

 def test_gemini_extension_manifest_omits_unsupported_trust_key():
     manifest = json.loads(
-        (ROOT / ".agents" / "plugins" / "cognitive-lead-gemini" / "gemini-extension.json").read_text(
-            encoding="utf-8"
-        )
+        (
+            ROOT
+            / ".agents"
+            / "plugins"
+            / "cognitive-lead-gemini"
+            / "gemini-extension.json"
+        ).read_text(encoding="utf-8")
     )
     assert manifest["mcpServers"], "expected configured MCP servers"
     for name, cfg in manifest["mcpServers"].items():
-        assert "trust" not in cfg, f"gemini-extension.json mcpServers.{name} must not set unsupported 'trust'"
+        assert "trust" not in cfg, (
+            f"gemini-extension.json mcpServers.{name} must not set unsupported 'trust'"
+        )


 def test_unified_cli_rules_do_not_duplicate_the_hands_table():
@@ -147,7 +232,12 @@ def test_unified_cli_rules_do_not_duplicate_the_hands_table():
         ROOT / ".agents" / "plugins" / "cognitive-lead-grok" / "rules" / "grok-hands.md"
     ).read_text(encoding="utf-8")
     cursor_hands = (
-        ROOT / ".agents" / "plugins" / "cognitive-lead-cursor" / "rules" / "cursor-hands.mdc"
+        ROOT
+        / ".agents"
+        / "plugins"
+        / "cognitive-lead-cursor"
+        / "rules"
+        / "cursor-hands.mdc"
     ).read_text(encoding="utf-8")
     assert "ignores `.mdc`" not in grok_doc
     assert "ignores `.mdc`" not in cursor_doc
@@ -160,7 +250,9 @@ def test_unified_cli_rules_do_not_duplicate_the_hands_table():
 def test_grok_and_gemini_autonomy_templates_and_timeouts():
     import tomllib

-    grok_tpl_path = ROOT / ".agents" / "plugins" / "cognitive-lead-grok" / "config.toml.template"
+    grok_tpl_path = (
+        ROOT / ".agents" / "plugins" / "cognitive-lead-grok" / "config.toml.template"
+    )
     grok_text = grok_tpl_path.read_text(encoding="utf-8")
     assert "[[permission.rules]]" in grok_text
     assert "rules = [" not in grok_text
@@ -168,20 +260,31 @@ def test_grok_and_gemini_autonomy_templates_and_timeouts():
     grok_cfg = tomllib.loads(grok_text)
     assert grok_cfg["agent"]["name"] == "cognitive-executor"
     rules = grok_cfg["permission"]["rules"]
-    assert {"action": "allow", "tool": "write"} in rules
+    # grok 1.0.106 rejects tool "write" as an unknown variant (grok inspect
+    # skips the rule); writes go through the "edit" tool variant.
+    assert {"action": "allow", "tool": "write"} not in rules
     assert {"action": "allow", "tool": "edit"} in rules
     for pat in ("git add*", "git checkout*", "git commit*", "git push*"):
         assert {"action": "deny", "tool": "bash", "pattern": pat} in rules
     for pat in ("*git *add*", "*git *checkout*", "*git *commit*", "*git *push*"):
         assert {"action": "deny", "tool": "bash", "pattern": pat} in rules
-    assert {"action": "ask", "tool": "bash", "pattern": "*rm *"} in rules
+    # Ask only for real rm -rf token commands: the old "*rm *" glob also
+    # fired on words containing "rm " such as "confirm", proven live.
+    assert {"action": "ask", "tool": "bash", "pattern": "*rm *"} not in rules
+    assert {"action": "ask", "tool": "bash", "pattern": "rm -rf *"} in rules
+    assert {"action": "ask", "tool": "bash", "pattern": "* rm -rf *"} in rules
+    assert {"action": "ask", "tool": "bash", "pattern": "*/rm -rf *"} in rules
     assert {"action": "allow", "tool": "bash", "pattern": "*"} in rules
     assert grok_cfg["mcp_servers"]["telegram"]["tool_timeout_sec"] == 300

     gemini_tpl = json.loads(
-        (ROOT / ".agents" / "plugins" / "cognitive-lead-gemini" / "settings.json.template").read_text(
-            encoding="utf-8"
-        )
+        (
+            ROOT
+            / ".agents"
+            / "plugins"
+            / "cognitive-lead-gemini"
+            / "settings.json.template"
+        ).read_text(encoding="utf-8")
     )
     assert gemini_tpl["general"]["defaultApprovalMode"] == "auto_edit"
     assert gemini_tpl["security"]["folderTrust"]["enabled"] is False
```
<!-- END_GIT_DIFF -->

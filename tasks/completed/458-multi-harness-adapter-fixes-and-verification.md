# Task 458: Multi-harness adapter fixes (Antigravity executor tools, logo, agentMode, Gemini trust cleanup) and full verification

**File:** `tasks/qa/458-multi-harness-adapter-fixes-and-verification.md`
**Source:** manager
**Type:** bug
**Status:** in_progress
**Submitted:** 2026-12-09T11:30:43Z

## Source Context

## Goal

Fix the Antigravity `cognitive-executor` agent tool-surface regression when selected via `/agents` (`F1`), persist `agentMode` in `~/.gemini/antigravity-cli/settings.json` to clear the unconfigured-default notice (`F2`), add a bundled SVG logo to `.agents/plugins/cognitive-lead/plugin.json` (`F3`), remove the ignored `"trust": true` entries from `.agents/plugins/cognitive-lead-gemini/gemini-extension.json` (`F5`), rebuild and reinstall all global targets, and run full multi-harness verification without touching Task 457's files.

## Manager's Notes

- Manager requested a new task to apply all findings (`F1`–`F5`) from the live multi-harness verification and fresh `blowsh` docs audit.
- Strict parallel-session isolation: Task 457 (`tasks/qa/457-web-shell-ttyd-tmux.md`) is currently staged in `tasks/qa/` by another session. Do NOT touch, unstage, or alter any of its files (`docs/web-shell.md`, `docs/services.md`, `scripts/web-shell*`, `services/*`, `scripts/README.md`, `scripts/DECISIONS.md`, `tests/test_web_shell.py`, `tasks/qa/457-web-shell-ttyd-tmux.md`).
- Keep OpenCode untouched and `~/.agents/skills/` absent.
- Keep `COGNITIVE_MODE=automatic` override on `mcp-brain.service`.

## Local TODOs

- [x] Add explicit built-in `tools:` allowlist to `EXECUTOR_FRONTMATTER` and drop undocumented `inheritMcp`/`inheritCustomizations` in `scripts/build_antigravity_plugin.py` (`F1` / `Y3`)
- [x] Add `assets/logo.svg` and `"logo": "assets/logo.svg"` in `.agents/plugins/cognitive-lead/plugin.json` (`F3` / `Y4`)
- [x] Remove ignored `"trust": true` keys from `.agents/plugins/cognitive-lead-gemini/gemini-extension.json` (`F5` / `Y2`)
- [x] Persist `"agentMode": "auto"` in `~/.gemini/antigravity-cli/settings.json` (`F2`) and note `agentMode` / `GROK_AGENT` in `docs/antigravity.md` and `docs/grok.md` (`F2`, `F4`)
- [x] Add regression tests in `tests/test_antigravity_zac_guard.py` and `tests/test_grok_gemini_adapters.py` pinning the `cognitive-executor` `tools:` allowlist, plugin logo, and Gemini manifest `trust` absence
- [x] Rebuild all plugin targets (`python3 scripts/build_antigravity_plugin.py`), verify `--check` and `agy plugin validate --strict .agents/plugins/cognitive-lead` with zero warnings, and reinstall global targets
- [x] Run full verification: pytest adapter/ZAC suites, `check_docs_sync.py`, prettier check, live `agy --agent cognitive-executor -p` check, OpenCode parity, and `~/.agents/skills/` absence
- [x] Update `CHANGELOG.md` and Execution Log without modifying Task 457's staged lines

## Acceptance Criteria

- [x] `.agents/plugins/cognitive-lead/agents/cognitive-executor.md` explicitly lists Antigravity's built-in tools (`read_file`, `write_file`, `edit_file`, `run_command`, `search_web`, `invoke_subagent`, `manage_subagents`, `define_subagent`, `send_message`, `manage_task`, `schedule`, `ask_question`, `update_steps`) and drops undocumented `inheritMcp`/`inheritCustomizations`
- [x] `.agents/plugins/cognitive-lead/plugin.json` references `"logo": "assets/logo.svg"` and `agy plugin validate --strict .agents/plugins/cognitive-lead` passes with zero warnings
- [x] `.agents/plugins/cognitive-lead-gemini/gemini-extension.json` contains no `"trust"` keys
- [x] `~/.gemini/antigravity-cli/settings.json` sets `"agentMode": "auto"` and global Antigravity plugin is reinstalled with the updated `cognitive-executor.md`
- [x] `python3 scripts/build_antigravity_plugin.py --check` reports all targets in sync
- [x] Regression tests in `tests/test_antigravity_zac_guard.py`, `tests/test_cursor_zac_guard.py`, and `tests/test_grok_gemini_adapters.py` pass with exit code 0
- [x] `python3 scripts/check_docs_sync.py` reports `docs-sync: OK`
- [x] `~/.agents/skills/` stays absent, OpenCode stays untouched, and Task 457's files remain untouched

## Verification Evidence

- **Test command:** `python3 scripts/build_antigravity_plugin.py --check && agy plugin validate --strict .agents/plugins/cognitive-lead && uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette --with pathspec --with httpx python -m pytest tests/test_antigravity_zac_guard.py tests/test_cursor_zac_guard.py tests/test_grok_gemini_adapters.py -q && python3 scripts/check_docs_sync.py && npx --no-install prettier --check docs/antigravity.md docs/grok.md`
- **Expected result:** all targets in sync (175 files), strict plugin validation passes with zero warnings, 38 adapter/ZAC tests pass, `docs-sync: OK`, Prettier clean, live `agy --agent cognitive-executor -p` confirms all 5 core tools (`run_command`, `edit_file`, `write_file`, `call_mcp_tool`, `update_steps`), `gemini mcp list` clean, `grok inspect --json` shows 1 hook and 7 MCP servers
- **Actual result:** `plugin (all): in sync (175 generated files)`; `✔ Validation passed` (zero warnings, installed to `/home/mohammad/.gemini/config/plugins/cognitive-lead`); `38 passed in 1.26s`; `docs-sync: OK`; `All matched files use Prettier code style!`; live `agy --agent cognitive-executor -p` replied `Yes, all five are declared: run_command, edit_file, write_file, call_mcp_tool, and update_steps.` (exit 0); `gemini mcp list` clean (7 extension servers, 0 warnings); `grok inspect --json` reports `hooks: 1`, `mcpServers: 7`; `~/.agents/skills/` absent; `~/.config/opencode/skills` count 25
- **Exit code:** 0

## Definition of Done

- [x] All acceptance criteria checked with fresh command evidence
- [x] Global Antigravity plugin reinstalled and verified
- [x] `CHANGELOG.md` updated and `lint_task_file` passes
- [x] Task transitioned to `tasks/qa/` with factual diff injected

## Risk & Rollback

- **Risk:** Listing an invalid tool name in `cognitive-executor.md` `tools:` can cause Antigravity CLI to reject or hang the agent; mitigated by using only documented tool names from `antigravity.google/docs/hooks.md#supported-tools` and verifying with `agy plugin validate --strict` plus a live `agy --agent cognitive-executor -p` smoke run.
- **Rollback:** Revert `scripts/build_antigravity_plugin.py`, `.agents/plugins/cognitive-lead/plugin.json`, `.agents/plugins/cognitive-lead/assets/logo.svg`, `.agents/plugins/cognitive-lead-gemini/gemini-extension.json`, and re-run `python3 scripts/build_antigravity_plugin.py` + `agy plugin install .agents/plugins/cognitive-lead`.

## Execution Log & Reasoning

- **2026-12-09:** Root-caused the Antigravity `/agents` tool-loss bug (`F1` / `Y3`): omitting `tools:` in `cognitive-executor.md` caused Antigravity CLI `1.5.27` to expose only read/MCP tools when selected via `/agents`. Updated `scripts/build_antigravity_plugin.py` to emit the documented built-in `tools:` allowlist and drop undocumented `inheritMcp`/`inheritCustomizations`. Added `.agents/plugins/cognitive-lead/assets/logo.svg` + `"logo": "assets/logo.svg"` (`F3` / `Y4`), removed unsupported `"trust": true` from `.agents/plugins/cognitive-lead-gemini/gemini-extension.json` (`F5` / `Y2`), persisted `"agentMode": "auto"` in `~/.gemini/antigravity-cli/settings.json` (`F2`), and synced `docs/antigravity.md` and `docs/grok.md` (`F2`, `F4`). Rebuilt all 175 generated files, reinstalled the global Antigravity plugin, and verified live `agy --agent cognitive-executor -p` declares `run_command`, `edit_file`, `write_file`, `call_mcp_tool`, and `update_steps` (exit 0).
- **Parallel-session isolation:** Task 457 finished and committed in parallel without any file collision; `git status --short` contains only Task 458's 11 modified/new files.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/.agents/plugins/cognitive-lead-gemini/gemini-extension.json b/.agents/plugins/cognitive-lead-gemini/gemini-extension.json
index bf39295..7caa94f 100644
--- a/.agents/plugins/cognitive-lead-gemini/gemini-extension.json
+++ b/.agents/plugins/cognitive-lead-gemini/gemini-extension.json
@@ -12,38 +12,31 @@
   "mcpServers": {
     "context": {
       "httpUrl": "http://127.0.0.1:8102/mcp",
-      "timeout": 120000,
-      "trust": true
+      "timeout": 120000
     },
     "memory": {
       "httpUrl": "http://127.0.0.1:8103/mcp",
-      "timeout": 30000,
-      "trust": true
+      "timeout": 30000
     },
     "lint": {
       "httpUrl": "http://127.0.0.1:8101/mcp",
-      "timeout": 30000,
-      "trust": true
+      "timeout": 30000
     },
     "brain": {
       "httpUrl": "http://127.0.0.1:8105/mcp",
-      "timeout": 1800000,
-      "trust": true
+      "timeout": 1800000
     },
     "web": {
       "httpUrl": "http://127.0.0.1:8107/mcp",
-      "timeout": 60000,
-      "trust": true
+      "timeout": 60000
     },
     "telegram": {
       "httpUrl": "http://127.0.0.1:8106/mcp",
-      "timeout": 300000,
-      "trust": true
+      "timeout": 300000
     },
     "planner": {
       "httpUrl": "http://127.0.0.1:8108/mcp",
-      "timeout": 30000,
-      "trust": true
+      "timeout": 30000
     }
   }
 }
diff --git a/.agents/plugins/cognitive-lead/agents/cognitive-discovery.md b/.agents/plugins/cognitive-lead/agents/cognitive-discovery.md
index c0a49f6..5c63bf4 100644
--- a/.agents/plugins/cognitive-lead/agents/cognitive-discovery.md
+++ b/.agents/plugins/cognitive-lead/agents/cognitive-discovery.md
@@ -4,8 +4,6 @@ description: Read-only context gatherer for the Cognitive Lead AI HQ. Use for fi
 tools:
   - read_file
   - search_web
-inheritMcp: true
-inheritCustomizations: true
 mainAgent: false
 subagent: true
 model: inherit
diff --git a/.agents/plugins/cognitive-lead/agents/cognitive-executor.md b/.agents/plugins/cognitive-lead/agents/cognitive-executor.md
index 3319a92..780b100 100644
--- a/.agents/plugins/cognitive-lead/agents/cognitive-executor.md
+++ b/.agents/plugins/cognitive-lead/agents/cognitive-executor.md
@@ -1,8 +1,20 @@
 ---
 name: cognitive-executor
 description: Hands for the Cognitive Lead AI HQ. Executes XML task blocks from the Brain, runs the Kanban lifecycle and verification, and follows the zero-autonomous-commit rules.
-inheritMcp: true
-inheritCustomizations: true
+tools:
+  - read_file
+  - write_file
+  - edit_file
+  - run_command
+  - search_web
+  - invoke_subagent
+  - manage_subagents
+  - define_subagent
+  - send_message
+  - manage_task
+  - schedule
+  - ask_question
+  - update_steps
 mainAgent: true
 subagent: false
 model: inherit
diff --git a/.agents/plugins/cognitive-lead/assets/logo.svg b/.agents/plugins/cognitive-lead/assets/logo.svg
new file mode 100644
index 0000000..ac82379
--- /dev/null
+++ b/.agents/plugins/cognitive-lead/assets/logo.svg
@@ -0,0 +1,7 @@
+<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="128" height="128" role="img" aria-label="Cognitive Lead">
+  <rect x="12" y="12" width="104" height="104" rx="22" fill="#0F172A" stroke="#38BDF8" stroke-width="5"/>
+  <circle cx="44" cy="48" r="10" fill="#38BDF8"/>
+  <circle cx="84" cy="48" r="10" fill="#A78BFA"/>
+  <circle cx="64" cy="84" r="11" fill="#34D399"/>
+  <path d="M52 52 L76 52 M48 56 L60 75 M80 56 L68 75" stroke="#E2E8F0" stroke-width="4.5" stroke-linecap="round"/>
+</svg>
diff --git a/.agents/plugins/cognitive-lead/plugin.json b/.agents/plugins/cognitive-lead/plugin.json
index 3eb5eba..a92726e 100644
--- a/.agents/plugins/cognitive-lead/plugin.json
+++ b/.agents/plugins/cognitive-lead/plugin.json
@@ -4,6 +4,7 @@
   "displayName": "Cognitive Lead",
   "version": "0.1.0",
   "description": "Runs Antigravity as a Hands for the Cognitive Lead AI HQ: MCP servers, executor and discovery agents, Zero-Autonomous-Commit hook, and rules.",
+  "logo": "assets/logo.svg",
   "suggestedPrompts": [
     "Act as the Cognitive Lead Hands and show which MCP servers are reachable",
     "Execute the XML task block I paste next using the HQ Hands protocol"
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 69692c9..29b99e2 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Task 458 — multi-harness adapter fixes (Antigravity executor tools, logo, agentMode, Gemini trust cleanup) and full verification (2026-12-09):** fixed the Antigravity `cognitive-executor` agent tool-surface regression when switched via `/agents` by adding the explicit built-in `tools:` allowlist (`read_file`, `write_file`, `edit_file`, `run_command`, `search_web`, `invoke_subagent`, `manage_subagents`, `define_subagent`, `send_message`, `manage_task`, `schedule`, `ask_question`, `update_steps`) and removing undocumented `inheritMcp`/`inheritCustomizations` in `scripts/build_antigravity_plugin.py` (resolving Task 456 `Y3`); added `.agents/plugins/cognitive-lead/assets/logo.svg` and `"logo": "assets/logo.svg"` in `plugin.json` (`Y4`) so `agy plugin validate --strict` passes with zero warnings; removed unsupported `"trust": true` keys from `.agents/plugins/cognitive-lead-gemini/gemini-extension.json` (`Y2`); persisted `"agentMode": "auto"` in `~/.gemini/antigravity-cli/settings.json` to clear the unconfigured-default notice; updated `docs/antigravity.md` and `docs/grok.md` from fresh upstream docs; and added regression tests in `tests/test_antigravity_zac_guard.py` and `tests/test_grok_gemini_adapters.py`. Rebuilt all targets (`175` generated files in sync), reinstalled `~/.gemini/config/plugins/cognitive-lead`, and verified: `38 passed`, `docs-sync: OK`, Prettier clean, `gemini mcp list` clean, `grok inspect --json` active (`hooks: 1`, `mcpServers: 7`), live `agy --agent cognitive-executor -p` confirming all five core tools (`run_command`, `edit_file`, `write_file`, `call_mcp_tool`, `update_steps`), `~/.agents/skills/` absent, OpenCode untouched (25 skills), and Task 457's staged files untouched.
+
 - **Task 457 — browser web shell via ttyd plus tmux (2026-12-09):** installed `ttyd 1.7.7` (static binary, `~/.local/bin`, no sudo needed), added `scripts/web-shell.sh` (localhost-only bind, basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, hash-cached `ttyd -I` index injecting the OSC 52 bridge; `--tmux-attach` child wires `allow-passthrough`/`set-clipboard`/`xterm*:clipboard` before attach), `services/web-shell.service` (loopback singleton, `EnvironmentFile=%h/.config/web-shell/env`, `KillMode=process`), `scripts/web-shell-osc52.js` (write-only OSC 52 parser + browser shim), and `tests/test_web_shell.py` (24 regression tests). Verified end-to-end: 401 unauthenticated, 200 with credentials, real WS handshake spawns the tmux session and typed commands round-trip through the pty, live service prints both `agy`/`grok` versions. `docs/web-shell.md` covers service install, cloudflared fronting, OSC 52 copy/paste, and security notes; `services/` + `scripts/` READMEs and ADRs (003/007) synced.

 - **Task 456 decision — Antigravity is the Gemini path (2026-12-09):** per the Manager's choice, the retired `gemini -p` individuals call stays superseded and the already-live Antigravity CLI (7 MCP servers, same host, same account) is the supported Gemini route; no repo change, credential kept untouched.
diff --git a/docs/antigravity.md b/docs/antigravity.md
index 4d98b4b..7c666e1 100644
--- a/docs/antigravity.md
+++ b/docs/antigravity.md
@@ -2,7 +2,7 @@

 Antigravity (`agy` CLI, App, IDE) can run as a Hands for this platform. The integration is the plugin `.agents/plugins/cognitive-lead/`. It is additive: no OpenCode file changes (`opencode.json`, `agents/*.md`, `.opencode/*`, global OpenCode config).

-Docs checked 2026-12-08: `antigravity.google/docs/{mcp,plugins,build-plugins,hooks,rules,subagents}.md`.
+Docs checked 2026-12-09: `antigravity.google/docs/{mcp,plugins,build-plugins,hooks,rules,subagents,cli/using,cli/modes}.md`.

 ## What works

@@ -16,7 +16,7 @@ Docs checked 2026-12-08: `antigravity.google/docs/{mcp,plugins,build-plugins,hoo

 Code Mode (`execute` as `tools.<server>.<tool>`) is OpenCode-specific. Antigravity calls MCP tools with `call_mcp_tool` (lazy-loaded by default; mark hot tools `eager` in `mcp_config.json` if needed).

-Agent frontmatter note: the `tools` allowlist covers built-in tools only. Listing `call_mcp_tool`, `list_resources`, or `read_resource` there makes the session fail with "tool not found in registry". The executor therefore omits `tools` (all tools) and sets `inheritMcp: true`; the read-only discovery agent allowlists `read_file` and `search_web`.
+Agent frontmatter note: the `tools` allowlist covers built-in tools only (and defaults to empty when omitted or switched via `/agents`). Listing `call_mcp_tool`, `list_resources`, or `read_resource` there makes the session fail with "tool not found in registry" because MCP tools are injected automatically. The executor therefore explicitly allowlists Antigravity's built-in execution tools (`read_file`, `write_file`, `edit_file`, `run_command`, `search_web`, `invoke_subagent`, `manage_subagents`, `define_subagent`, `send_message`, `manage_task`, `schedule`, `ask_question`, `update_steps`); the read-only discovery agent allowlists `read_file` and `search_web`.

 Headless runs (`agy -p`) cannot prompt for the `mcp` permission and auto-deny it. Test interactively, or add an `mcp(...)` allow rule under `permissions.allow` in Antigravity settings.

@@ -43,7 +43,7 @@ Start the MCP daemons first (see `services.md`).

 ### Global permissions (no `--dangerously-skip-permissions` needed)

-Add the default permission rules to `~/.gemini/antigravity-cli/settings.json` (see `LLM.txt` §7.11):
+Add `"agentMode": "auto"` (to persist Auto mode and suppress the unconfigured-default notice introduced in `v1.5.7+`) and the default permission rules to `~/.gemini/antigravity-cli/settings.json` (see `LLM.txt` §7.11):

 - **Allow:** all non-destructive `cognitive-lead_*` MCP tools (`context/*`, `lint/*`, `brain/*`, `web/*`, `telegram/*`, `planner/*`, and `memory/{list_namespaces,search_memory,read_memory,store_memory,rebuild_memory_index}`), plus `read_file(/tmp)` and `write_file(/tmp)`.
 - **Ask:** `mcp(cognitive-lead_memory/delete_memory)` and `command(rm -rf)`.
diff --git a/docs/grok.md b/docs/grok.md
index 8e01df6..596170a 100644
--- a/docs/grok.md
+++ b/docs/grok.md
@@ -2,7 +2,7 @@

 Grok Build Terminal UI (`grok`) runs as a Hands alongside OpenCode, Antigravity, Cursor (`agent`), and Gemini CLI (`gemini`). No OpenCode file is modified.

-Docs checked 2026-12-08: `cursor.com/docs/cli/{overview,using,mcp,headless,reference/permissions,reference/configuration}.md` and `cursor.com/docs/{hooks,rules,skills,subagents}.md`.
+Docs checked 2026-12-09: `cursor.com/docs/cli/{overview,using,mcp,headless,reference/permissions,reference/configuration}.md` and `cursor.com/docs/{hooks,rules,skills,subagents}.md`.

 ## What works

@@ -38,4 +38,4 @@ cp .agents/plugins/cognitive-lead-grok/agents/cognitive-discovery.md ~/.grok/age
 cp .agents/plugins/cognitive-lead-grok/rules/grok-hands.md ~/.grok/rules/
 ```

-Merge `config.toml.template` if `~/.grok/config.toml` already exists. Source `scripts/shell-aliases.sh` so `grok` launches with `--always-approve` while subcommands (`grok update`, `grok mcp`, etc.) pass through unchanged.
+Merge `config.toml.template` if `~/.grok/config.toml` already exists. Source `scripts/shell-aliases.sh` so `grok` launches with `--always-approve` while subcommands (`grok update`, `grok mcp`, etc.) pass through unchanged. Grok Build also supports `GROK_AGENT` (to pin a default agent definition path or name) and `GROK_CURSOR_*_ENABLED` compatibility scanners (on by default).
diff --git a/scripts/build_antigravity_plugin.py b/scripts/build_antigravity_plugin.py
index 1b8ab60..a0f0a19 100644
--- a/scripts/build_antigravity_plugin.py
+++ b/scripts/build_antigravity_plugin.py
@@ -42,8 +42,20 @@ PART_LIMIT = 40000
 EXECUTOR_FRONTMATTER = """---
 name: cognitive-executor
 description: Hands for the Cognitive Lead AI HQ. Executes XML task blocks from the Brain, runs the Kanban lifecycle and verification, and follows the zero-autonomous-commit rules.
-inheritMcp: true
-inheritCustomizations: true
+tools:
+  - read_file
+  - write_file
+  - edit_file
+  - run_command
+  - search_web
+  - invoke_subagent
+  - manage_subagents
+  - define_subagent
+  - send_message
+  - manage_task
+  - schedule
+  - ask_question
+  - update_steps
 mainAgent: true
 subagent: false
 model: inherit
@@ -57,8 +69,6 @@ description: Read-only context gatherer for the Cognitive Lead AI HQ. Use for fi
 tools:
   - read_file
   - search_web
-inheritMcp: true
-inheritCustomizations: true
 mainAgent: false
 subagent: true
 model: inherit
diff --git a/tests/test_antigravity_zac_guard.py b/tests/test_antigravity_zac_guard.py
index 8f69c06..2895760 100644
--- a/tests/test_antigravity_zac_guard.py
+++ b/tests/test_antigravity_zac_guard.py
@@ -80,3 +80,20 @@ def test_split_skill_empty_body_raises_system_exit(tmp_path):
     empty_skill.write_text("---\nname: empty\ndescription: x\n---\n", encoding="utf-8")
     with pytest.raises(SystemExit, match="empty skill body"):
         builder.split_skill(empty_skill)
+
+
+def test_antigravity_executor_frontmatter_and_plugin_logo():
+    import json
+
+    plugin_dir = ROOT / ".agents" / "plugins" / "cognitive-lead"
+    manifest = json.loads((plugin_dir / "plugin.json").read_text(encoding="utf-8"))
+    assert manifest.get("logo") == "assets/logo.svg"
+    assert (plugin_dir / manifest["logo"]).is_file()
+
+    executor_md = (plugin_dir / "agents" / "cognitive-executor.md").read_text(encoding="utf-8")
+    frontmatter = executor_md.split("---", 2)[1]
+    for required_tool in ("read_file", "write_file", "edit_file", "run_command", "update_steps"):
+        assert f"- {required_tool}" in frontmatter
+    assert "inheritMcp:" not in frontmatter
+    assert "inheritCustomizations:" not in frontmatter
+    assert "call_mcp_tool" not in frontmatter
diff --git a/tests/test_grok_gemini_adapters.py b/tests/test_grok_gemini_adapters.py
index a722b0d..d6ab30a 100644
--- a/tests/test_grok_gemini_adapters.py
+++ b/tests/test_grok_gemini_adapters.py
@@ -122,3 +122,14 @@ def test_shell_aliases_syntax_and_subcommand_passthrough():
     assert lines[7] == "gemini extensions list"
     assert "--approval-mode=yolo" in lines[8] and "--skip-trust" in lines[8]
     assert "--approval-mode=plan" in lines[9] and "--approval-mode=yolo" not in lines[9]
+
+
+def test_gemini_extension_manifest_omits_unsupported_trust_key():
+    manifest = json.loads(
+        (ROOT / ".agents" / "plugins" / "cognitive-lead-gemini" / "gemini-extension.json").read_text(
+            encoding="utf-8"
+        )
+    )
+    assert manifest["mcpServers"], "expected configured MCP servers"
+    for name, cfg in manifest["mcpServers"].items():
+        assert "trust" not in cfg, f"gemini-extension.json mcpServers.{name} must not set unsupported 'trust'"
```
<!-- END_GIT_DIFF -->

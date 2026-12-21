# Task 498: Cross-harness Brain MCP audit and Gemini config

**File:** `tasks/qa/498-cross-harness-brain-mcp-audit-and-gemini-config.md`
**Source:** manager
**Type:** bug
**Status:** in-progress
**Submitted:** 2026-12-21T20:43:43Z
**Started:** 2026-12-21T20:34:59Z

## Source Context

## Goal

Align the Gemini Brain settings generator with the current documented MCP disable keys, document the verified cross-harness Brain isolation matrix, and re-audit Antigravity declaration isolation from live evidence after the quota resets. Also fold the global Grok Brain profile fix: `grok-brain()` must prefer the installed `~/.config/grok-brain/` profile and fall back to the repo bundle, with the duplicate comment removed and the profile installed globally.

## Manager's Notes

Evidence base: the read-only global-sync and harness MCP audit of 2026-12-21 plus the project-memory note `architecture/cross-harness-brain-mcp-audit-2026-12-21`.

- Gemini CLI 0.73.0 docs no longer define a `tools.mcp` key. The current controls are `mcp.allowed`, `mcp.excluded`, and `mcpServers.<name>.excludeTools`. `scripts/build_antigravity_plugin.py` still emits `"tools": {"mcp": []}` into the Gemini brain settings, so the generated `harnesses/cognitive-lead-gemini/settings.brain.json` carries an obsolete key.
- The individual Gemini Code Assist client is deprecated: ACP probes fail with "This client is no longer supported for Gemini Code Assist for individuals" unless `GOOGLE_CLOUD_PROJECT` or `GOOGLE_CLOUD_PROJECT_ID` is set. Migration target is Antigravity.
- Antigravity `agy` is now 1.6.1 (was 1.5.30 when `docs/antigravity.md` was last audited). The live ACP probe was quota-blocked on 2026-12-21 (~43h11m reset), so the declaration audit must wait for quota and be updated strictly from probe output.
- `disallowedTools` is not documented for Antigravity. `inheritMcp` is documented on `/docs/build-plugins/`; `excludeDefaultComponents`, `tools: []`, `mcpServers`, and `commandExecutionPolicy` on `/docs/subagents/`.
- Global Grok Brain profile (folded O1 scope): `grok-brain()` in `scripts/shell-aliases.sh` must prefer `~/.config/grok-brain/` (installed copy of `brain-profile/.grok/config.toml` and `disallowed-tools.txt`) and fall back to `harnesses/cognitive-lead-grok/brain-profile/`. Install the profile globally and re-sync `shell-aliases.sh` to `~/.config/opencode/scripts/`. Update `docs/grok.md`, `workflows/global-install-upgrade` memory item 7, and tests including `HOME` isolation. `~/.grok/config.toml` stays untouched.
- Do not re-open or modify Task 497.

## Local TODOs

- [x] Initial codebase exploration: read `scripts/build_antigravity_plugin.py`, `harnesses/cognitive-lead-gemini/settings.brain.json`, `tests/test_brain_harness_agents.py`, `docs/gemini-cli.md`, `docs/antigravity.md`.
- [x] Inspect local `gemini 0.73.0` settings schema/help and replace the obsolete `"tools": {"mcp": []}` generator output with the current documented MCP disable key (`mcp.allowed` / `mcp.excluded`); regenerate `harnesses/cognitive-lead-gemini/settings.brain.json`.
- [x] Update `tests/test_brain_harness_agents.py` to pin the new key and prove the obsolete key is absent.
- [x] Add the Gemini individual Code Assist deprecation note to `docs/gemini-cli.md`.
- [x] Add the verified cross-harness Brain isolation matrix to docs.
- [ ] Re-run the live `AcpBridgeManager` probe on Antigravity `agy 1.6.1` after quota resets and update the `docs/antigravity.md` declaration audit strictly from that output.
- [x] Fold the global Grok Brain profile fix: prefer `~/.config/grok-brain/` in `grok-brain()`, remove the duplicate comment, install the profile, re-sync `shell-aliases.sh`, and update `docs/grok.md`, memory item 7, and tests with `HOME` isolation.
- [x] Verify functionality and record fresh evidence.

## Acceptance Criteria

- [x] `scripts/build_antigravity_plugin.py` no longer emits `"tools": {"mcp": []}` for the Gemini brain settings; it emits the current documented MCP disable key.
- [x] Regenerated `harnesses/cognitive-lead-gemini/settings.brain.json` contains no obsolete `tools.mcp` key.
- [x] `tests/test_brain_harness_agents.py` asserts the new key and the absence of the obsolete key, and the test suite passes.
- [x] `docs/gemini-cli.md` states the individual Code Assist deprecation and the `GOOGLE_CLOUD_PROJECT` / `GOOGLE_CLOUD_PROJECT_ID` exception.
- [x] Docs carry the cross-harness Brain isolation matrix covering Grok 1.0.116, OpenCode v2.4.5 (including the unverified `OPENCODE_CONFIG_DIR` / `OPENCODE_DISABLE_PROJECT_CONFIG` doc status), Antigravity 1.6.1, Gemini 0.73.0, Claude Code flags, and the Muse `muse acp` MCP-free default.
- [ ] `docs/antigravity.md` declaration audit reflects `agy 1.6.1` and is derived from a fresh live probe, not from assumptions.
- [x] `grok-brain()` prefers `~/.config/grok-brain/` when present and falls back to the repo bundle, with the duplicate comment removed and all fail-closed checks plus the four `GROK_CURSOR_*_ENABLED=0` variables unchanged.
- [x] `tests/test_brain_harness_agents.py` covers global-profile preference and isolates `HOME` in the fallback and fail-closed tests, and the suite passes.

## Verification Evidence

- **Test command:** rtk test uv run --project mcp-context-server --with pytest python -m pytest tests/test_brain_harness_agents.py tests/test_browser_mcp.py tests/test_grok_gemini_adapters.py tests/test_zed_acp.py -q --tb=line
- **Expected result:** all harness-agent, browser MCP, Grok/Gemini adapter, and Zed ACP tests pass; the obsolete Gemini `tools.mcp` key is absent from the generated settings; `grok-brain` prefers the global profile.
- **Actual result:** `rtk test ... -q --tb=line` -> `SUMMARY: 81 passed in 10.80s`. The first run failed one test (`tests/test_browser_mcp.py::test_all_eight_harnesses_and_root_wire_browser_mcp`, `KeyError: 'mcp'`) because it still pinned the obsolete `tools.mcp`; it was updated to assert `"mcp" not in tools` and `mcp.allowed == []`, and the re-run passed. Other gates: `build_antigravity_plugin.py --check` exit 0 (in sync, 248 files), `check_docs_sync.py` exit 0 (`docs-sync: OK`), `agy plugin validate --strict` exit 0 (27 skills, 3 agents, 8 MCP servers), `bash -n` exit 0, global `grok-brain` dry run exit 0.
- **Exit code:** 0

> Verification runner rule: `uv run --project mcp-context-server --with pytest python -m pytest tests/test_brain_harness_agents.py -q --tb=line` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true:

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Removing `tools.mcp` could weaken Gemini MCP isolation if the replacement key is wrong or if the generated settings file is not the one actually installed.
- **Rollback plan:** Revert the generator, settings, test, and docs changes with `git revert` of the task commit (the Manager pushes); the previous generated settings remain available in git history.

---

## Execution Log & Reasoning

- **Step 1 (claim):** `claim_next(project_root, "498")` succeeded via Planner; the file moved to `tasks/in-progress/` and the stale `**File:**` backlog header was corrected to the in-progress path. `git status --short` before work showed the earlier memory edits (`M .opencode/memory/index.md`, `M .opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md`, `M .opencode/memory/workflows/upstream-upgrade-dep-sync.md`, `?? .opencode/memory/architecture/cross-harness-brain-mcp-audit-2026-12-21.md`).
- **Step 3 (grok-brain):** `grok-brain()` now prefers `$HOME/.config/grok-brain` when that directory exists and falls back to `$_CL_REPO_ROOT/harnesses/cognitive-lead-grok/brain-profile`; the duplicated two-line comment was removed. All fail-closed checks and the four `GROK_CURSOR_*_ENABLED=0` variables are untouched. `bash -n` passed.
- **Step 6 (Gemini MCP disable semantics, local evidence, 2026-12-21):** installed package `@google/gemini-cli` 0.73.0 at `~/.nvm/versions/node/v26.13.1/lib/node_modules/@google/gemini-cli`.
  - `bundle/docs/tools/mcp-server.md`: `mcp.allowed` is "A list of MCP server names to allow. If this is set, only servers from this list ... will be connected to." `mcp.excluded` is a literal name list, not a glob.
  - `bundle/docs/reference/configuration.md` (lines 1918-1927): `mcp.allowed` and `mcp.excluded` are arrays defaulting to `undefined`.
  - Implementation proof in `bundle/chunk-TQQPUCBH.js` (module `packages/cli/src/config/mcp/mcpServerEnablement.ts`): `allowedList: settings.merged.mcp?.allowed`; `if (config.allowedList !== void 0) { ... if (!found) return { allowed: false, reason: "Server '...' is not in mcp.allowed list." } }`.
  - Conclusion: `mcp.allowed: []` is DEFINED (empty array), so it denies every MCP server. `mcp.excluded: ["*"]` would NOT deny all because matching is by literal normalized name. Decision: emit `"mcp": {"allowed": []}`, keep `"tools": {"core": []}`, and drop the obsolete `"tools": {"mcp": []}`.
- **Step 7 (generator + regenerate):** `GEMINI_BRAIN_SETTINGS_JSON` now emits `"tools": {"core": []}` plus `"mcp": {"allowed": []}`. `python3 scripts/build_antigravity_plugin.py` wrote 248 files across 8 harnesses (0 removed), `harnesses/cognitive-lead-gemini/settings.brain.json` has no `tools.mcp`, and `--check` exited 0. `tests/test_brain_harness_agents.py` asserts `"mcp" not in settings["tools"]` and `settings["mcp"]["allowed"] == []`; the additional pin in `tests/test_browser_mcp.py` was updated the same way after it failed on the obsolete key.
- **Step 8 (agy 1.6.1 probe):** live `AcpBridgeManager` probe opened ACP session `ab773c9f-de61-4a29-b289-7193cbc371cf` (3 commands, no turn errors) but the reply was `Individual quota reached ... Resets in 42h52m13s`. Per instruction, the verified 1.5.30 findings were not altered; `docs/antigravity.md` got one factual sentence and AC #6 stays unchecked.
- **Step 9 (docs/memory/changelog):** updated `docs/grok.md`, `docs/gemini-cli.md`, `docs/zed-acp.md` (isolation matrix), `docs/antigravity.md`, the `workflows/global-install-upgrade` memory item 7, the cross-harness audit memory, the rebuilt memory index (42 memories), and `CHANGELOG.md` (Task 498 Fixed entry).
- **Bash phase (exact results):** (1) `rtk test` 81 passed, exit 0; (2) builder `--check` exit 0; (3) `docs-sync: OK` exit 0; (4) `agy plugin validate --strict` exit 0; (5) `bash -n` exit 0; (6) global `grok-brain` dry run shows `--cwd /home/mohammad/.config/grok-brain`, `--disable-web-search`, `--disallowed-tools`, exit 0; (7) `git status --short` exit 0 with only the expected Task 498 files plus memory and the in-progress task directory.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/.opencode/memory/architecture/cross-harness-brain-mcp-audit-2026-12-21.md b/.opencode/memory/architecture/cross-harness-brain-mcp-audit-2026-12-21.md
new file mode 100644
index 0000000..eb1626d
--- /dev/null
+++ b/.opencode/memory/architecture/cross-harness-brain-mcp-audit-2026-12-21.md
@@ -0,0 +1,16 @@
+---
+tags: [architecture, harnesses, mcp, brain, acp, audit]
+---
+
+# Cross-harness Brain MCP audit (2026-12-21)
+
+Factual note compiled from the global-sync-and-harness-mcp-audit discovery, CLI version checks, official docs fetches, and live AcpBridgeManager probes.
+
+- Grok 1.0.116: 0/8 HQ user MCP servers via brain-profile plus session_cwd_builder plus plural GROK_CURSOR_{MCPS,RULES,SKILLS,AGENTS}_ENABLED=0. The tasks server (10 tools) and declared built-ins remain, denied by BrainAcpClient.
+- OpenCode v2.4.5: live AcpBridgeManager probe returned "MCP servers connected: none. Client tools available: none." OPENCODE_CONFIG_DIR and OPENCODE_DISABLE_PROJECT_CONFIG were not found in fetched V2 docs.
+- Antigravity 1.6.1: live probe quota-blocked (~43h11m reset on 2026-12-21, message "Individual quota reached"). inheritMcp is documented on /docs/build-plugins/; excludeDefaultComponents and tools: [] on /docs/subagents/. No ACP doc page was found and disallowedTools is not documented.
+- Gemini CLI 0.73.0: live ACP probe failed (individual Code Assist client deprecated; migrate to Antigravity unless GOOGLE_CLOUD_PROJECT or GOOGLE_CLOUD_PROJECT_ID is set). tools.mcp does not exist in current docs; use mcp.allowed, mcp.excluded, mcpServers.<name>.excludeTools.
+- Claude Code (missing locally): --strict-mcp-config, --tools "", --setting-sources "", --system-prompt-file are confirmed in the official CLI reference.
+- Muse Code (missing locally): official muse acp docs confirm MCP servers from settings do not start unless --trust-workspace is passed.
+
+Refresh 2026-12-21: Gemini 0.73.0 local package proof - mcp.allowed is read as settings.merged.mcp?.allowed and checked with !== undefined, so an empty array denies every MCP server; mcp.excluded matches literal names, not globs. tools.mcp does not exist. The Antigravity 1.6.1 live ACP probe remained quota-blocked (about 42h52m reset), so the 1.5.30 declaration findings stay the last verified evidence.
\ No newline at end of file
diff --git a/.opencode/memory/index.md b/.opencode/memory/index.md
index 49466fc..49252e3 100644
--- a/.opencode/memory/index.md
+++ b/.opencode/memory/index.md
@@ -6,6 +6,7 @@
 | :--- | :--- | :--- | :--- |
 | architecture | brain-raw-output-completeness | Brain raw output must be persisted before triage and remain available to Hands in full. | architecture, brain, output-contracts, reliability |
 | architecture | code-search-ast-graph-runtime | # Code Search AST and Knowledge Graph Runtime (`mcp-context-server`, :8102) | architecture, mcp, code-search, ast, graph |
+| architecture | cross-harness-brain-mcp-audit-2026-12-21 | # Cross-harness Brain MCP audit (2026-12-21) | architecture, harnesses, mcp, brain, acp, audit |
 | architecture | mcp-browser-server-policy | # Headless Browser MCP Server Policy (`mcp-browser-server`, :8109) | architecture, mcp, browser, playwright, security |
 | architecture | mcp-tool-output-addressing | # MCP tool output and input strings address the calling agent | mcp, tool-output, agent-facing, conventions |
 | architecture | responses_api_best_practice_audit_2026_10_21 | # Responses API best-practice audit (2026-10-21) — Brain Bridge |  |
diff --git a/.opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md b/.opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md
index 01981b0..594a15b 100644
--- a/.opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md
+++ b/.opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md
@@ -20,4 +20,6 @@ Refresh 2026-12-12: OpenCode v2.4.5 (`~/.opencode/bin/opencode`), Antigravity `a
 - Stage artifacts live only under `~/.config/opencode/build/stage-prompts/`; the config root holds `system-prompt.md` alone. Older `system-prompt.<stage>.md` copies at the root were leftovers and have been removed.
 - The Manager restarts OpenCode; the Hands prepares the install and says so.

-Supersedes: opencode_config/opencode_openchamber_versions_2026_11_02 (prior revision verified 2026-12-12).
\ No newline at end of file
+Supersedes: opencode_config/opencode_openchamber_versions_2026_11_02 (prior revision verified 2026-12-12).
+
+Refresh 2026-12-21 (verified with --version): agy 1.6.1, grok 1.0.116, opencode v2.4.5, gemini 0.73.0, cursor-agent 2026.12.04-3564be9; claude, codex, muse missing locally. No CLI binary upgrade was performed during this sync.
\ No newline at end of file
diff --git a/.opencode/memory/workflows/global-install-upgrade.md b/.opencode/memory/workflows/global-install-upgrade.md
index 11d8e3b..7aba4a3 100644
--- a/.opencode/memory/workflows/global-install-upgrade.md
+++ b/.opencode/memory/workflows/global-install-upgrade.md
@@ -24,4 +24,4 @@ Canonical multi-harness global install and upgrade workflow (`harnesses/cognitiv
 4. **Cursor (`~/.cursor/`) & Grok (`~/.grok/`):** Sync `harnesses/cognitive-lead-cursor/` -> `~/.cursor/` (28 skills = 27 HQ + `cognitive-executor`, `agents/cognitive-{discovery,executor}.md`, hooks, rules, `Mcp(browser:*)` allow and `Mcp(browser:browser_run_code_unsafe)` deny) and `harnesses/cognitive-lead-grok/` -> `~/.grok/` (28 skills, `agents/cognitive-{discovery,executor,brain}.md`, hooks, rules), preserving `~/.cursor/cli-config.json` and `~/.grok/config.toml`.
 5. **Gemini CLI (extension-only):** Sync `~/.gemini/GEMINI.md` and keep `~/.gemini/extensions/cognitive-lead-gemini` linked to `harnesses/cognitive-lead-gemini` (28 skills = 27 HQ + `cognitive-executor`, 8 MCP servers, `mcp_browser_browser_run_code_unsafe` denied via `excludeTools` and `policies/zac.toml`). Never duplicate `~/.gemini/{skills,agents,policies}`.
 6. **Systemd Units:** Sync `services/mcp-*.service` (including `services/mcp-browser.service`), `services/acp-*.service`, and `services/zen-bridge.service` to `~/.config/systemd/user/`, run `systemctl --user daemon-reload`, restart MCP units and non-self `acp-*` units, and verify with `diff -rq` and `systemctl --user is-active`.
-7. **Prompt-Only Brain Profiles:** Sync `harnesses/cognitive-lead-opencode/brain-profile/` -> `~/.config/opencode-brain/` (isolated profile; `~/.config/opencode/agents/` keeps only `cognitive-executor` and `cognitive-discovery`), `harnesses/cognitive-lead-claude/{prompts,scripts}` -> `~/.config/claude-brain/` (`launch-brain.sh` keeps its executable bit), the Gemini bundle `prompts/system-prompt.manual.md` plus `settings.brain.json` through the linked extension, `cognitive-brain.md` into `~/.grok/agents/`, and the Antigravity plugin through `agy plugin install` (3 agents). The `*-brain` shell launchers resolve installed copies first and fall back to repo bundle copies; never copy `cognitive-brain.md` into `~/.config/opencode/agents/`.
\ No newline at end of file
+7. **Prompt-Only Brain Profiles:** Sync `harnesses/cognitive-lead-opencode/brain-profile/` -> `~/.config/opencode-brain/` (isolated profile; `~/.config/opencode/agents/` keeps only `cognitive-executor` and `cognitive-discovery`), `harnesses/cognitive-lead-claude/{prompts,scripts}` -> `~/.config/claude-brain/` (`launch-brain.sh` keeps its executable bit), `harnesses/cognitive-lead-grok/brain-profile/{.grok/config.toml,disallowed-tools.txt}` -> `~/.config/grok-brain/`, the Gemini bundle `prompts/system-prompt.manual.md` plus `settings.brain.json` through the linked extension, `cognitive-brain.md` into `~/.grok/agents/`, and the Antigravity plugin through `agy plugin install` (3 agents). The `*-brain` shell launchers resolve installed copies first and fall back to repo bundle copies; never copy `cognitive-brain.md` into `~/.config/opencode/agents/`.
\ No newline at end of file
diff --git a/.opencode/memory/workflows/upstream-upgrade-dep-sync.md b/.opencode/memory/workflows/upstream-upgrade-dep-sync.md
index 5571f93..0d7a8a0 100644
--- a/.opencode/memory/workflows/upstream-upgrade-dep-sync.md
+++ b/.opencode/memory/workflows/upstream-upgrade-dep-sync.md
@@ -12,7 +12,7 @@ Procedure: 1) `systemctl --user stop <service>` to halt crash loops. 2) Diff new

 1. **Binaries** — `curl -fsSL https://opencode.ai/v2/install | bash` (OpenCode V2).
 2. **Server sources + venv deps** — copy `mcp-*/`, `mcp-common/`, `zen-bridge/`, `scripts/`, `services/`, then run `uv sync --frozen` in each `.venv` server dir.
-3. **Skills** — `cp -r skill-templates/* ~/.config/opencode/skills/` then `rm -f ~/.config/opencode/skills/{DECISIONS.md,README.md}`; expect 26 skill directories and no stray `.md` at the skills root.
+3. **Skills** — `cp -r skill-templates/* ~/.config/opencode/skills/` then `rm -f ~/.config/opencode/skills/{DECISIONS.md,README.md}`; expect 27 skill directories (including browser-qa) and no stray `.md` at the skills root.
 4. **Agents** — copy `agents/cognitive-{executor,discovery}.md` to `~/.config/opencode/agents/` (2 files only).
 5. **Prompts** — run `python3 scripts/prompt-build/assemble_system_prompt.py` (automatic, `--mode manual`, `--stages`, `--check`) and copy `system-prompt.md`, `system-prompt.manual.md`, and `build/stage-prompts/system-prompt.*.md` into `~/.config/opencode/`.
 6. **Plugins & Harnesses** — purge `~/.cache/opencode/npm/git-opencode-*-plugin-*` and sync `harnesses/cognitive-lead-{agy,cursor,grok,gemini}/`.
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 664e149..d6e3ca3 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -16,6 +16,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 - **Task 484 — ACP Brain chat and removal of the viewer MCP (2026-12-16):** replaced the `mcp-brain-viewer` MCP server (`render_output`, `viewer_status`, `/mcp`) and project feeds with a loopback ACP JSON-RPC chat bridge (`mcp-brain-viewer/acp_bridge.py`, `agent-client-protocol`) spawning zero-tool `cognitive-brain` subprocesses (`agy acp --agent cognitive-brain --stdio`, fail-closed `opencode acp`, fail-closed `gemini -e none --acp`, fail-closed `grok --no-auto-update --agent cognitive-brain --no-subagents agent stdio`) with `mcp_servers=[]`, per-session `selected_config` persistence + reopen re-application, real ACP `UsageUpdate`/`PromptResponse.usage`/`agent_info`/`prompt_capabilities` telemetry (`meta`), `AvailableCommandsUpdate` slash-command capture (`commands`), ACP `image_block`/`audio_block` attachment dispatch, ACP-chat-only `ACP_CHAT_OPENUI_PREFERENCE` + compact follow-up `ACP_CHAT_OPENUI_REMINDER` (bypassed on `/` slash commands), dead-process recovery, `session/load` replay suppression, `> 64 KiB` UTF-8-safe paste chunking, Strategy C multi-turn ingestion for `> 128 KiB` pastes (`suppress_turn` + `status` events), and strict permission denial. Made `POST /api/sessions/{id}/prompt` asynchronous (`202 Accepted` + SSE `retry: 2000`, `10s` ping, immediate `commands` replay, `meta`, `done`/`turn_error` + `409` overlap guard + `attachments` validation + slash-command auto-title guard) so turns over 100s survive Cloudflare proxy timeouts, and added `PATCH /api/sessions/{id}` (`title`, `pinned`, `archived`). Built a responsive two-pane chat inbox UI (`mcp-brain-viewer/static/`) with WCAG AA Dark/Light theme switching (`DESIGN.md` + `theme.css`), `#acp-meta-bar` telemetry, O(1) hidden thought length tracking (`streamingThoughtLen`) + adaptive `requestAnimationFrame` (`120–450ms`) + `24 KiB` plain-text streaming & `8 KiB` live thought tail-capping (preventing browser "Page Unresponsive" freezes), incremental `reconcileSessionState` polling, `AbortController` timeouts, 3s reconnect polling, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, cleared only on `202`), smart auto-scroll, `>= 4 KB` UTF-8 paste chips (`resource` blocks), media attach (`#btn-attach-media` + clipboard file paste), `agent_thought_chunk` toggle, model/variant `config_options` pickers, inbox `All`/`Pinned`/`Archived` filters + pin/inline-rename/archive/2-click delete, slash-command popover (`#slash-menu`, `#btn-slash-cmds`, zero-arg `/usage` spacing fix), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration (`openui-preview.js`), Prompt Composer `toggleComposerTheme` closure fix, and Mermaid 12.4.1 from pinned jsDelivr CDN with SRI. Removed the headless Brain pipe from `agents/cognitive-executor.md`, `brain-viewer` MCP wiring from `scripts/build_antigravity_plugin.py` (while generating zero-tool `cognitive-brain` / `prompts/brain.md` across all 8 harnesses including Cursor without `CURSOR_BANNER`, Codex, and Muse), and stale `brain-viewer`/`render_output` references across scripts, harnesses, and docs, regenerating all 8 harnesses. `system-prompt.md`, `system-prompt.manual.md`, and `mcp-brain-bridge/` stay byte-identical, and production `600_000` PBKDF2 iterations remain untouched and regression-pinned.

+- **Task 498 — Global Grok Brain profile resolution, Gemini MCP disable key, and cross-harness Brain isolation matrix (2026-12-21):** `grok-brain()` now prefers the installed `~/.config/grok-brain/` profile (a copy of `brain-profile/.grok/config.toml` and `disallowed-tools.txt`) and falls back to the repo bundle, with the duplicated comment removed and all fail-closed checks plus the four `GROK_CURSOR_*_ENABLED=0` variables unchanged; the profile was installed globally and `shell-aliases.sh` re-synced to `~/.config/opencode/scripts/`. The Gemini Brain settings generator now emits `mcp.allowed: []` instead of the obsolete `tools.mcp`, proven against the local `gemini 0.73.0` package (`allowedList: settings.merged.mcp?.allowed` is checked with `!== undefined`, so an empty array denies every MCP server, while `mcp.excluded` matches literal names, not globs). Added the Gemini individual Code Assist deprecation note and the prompt-only Brain isolation matrix (Grok, OpenCode, Antigravity, Gemini, Claude, Codex, Muse) to the docs, and recorded the `agy 1.6.1` quota-blocked re-audit status. Tests cover global-profile preference and isolate `HOME`.
+
 ### Added

 - **Task 496 — Web shell serialized session close endpoint and two-click sidebar confirmation (2026-12-20):** added `asyncio.Lock`-serialized `POST /api/tmux/kill-session` in `scripts/web-shell-proxy.py` enforcing Basic auth (`401`), `POST`-only (`405`), same-origin CSRF (`403`), `application/json` (`415`), `SESSION_RE`/`CLIENT_ID_RE` validation (`400`), exact `=<session>` existence checks (`404`), `409` refusal on the last remaining session, and pre-kill migration of every live attached client to a deterministic surviving fallback (`web` if present, else first sorted) with baseline security headers and refreshed tree output. Added a poll-safe, TUI-safe two-click `×` -> `?` session close control (`.clws-kill-sess`, `4s` timeout, disabled on sole session, non-destructive `actionError`, `DESIGN.md` `--gd-*` tokens, `textContent`-only rendering, sessions only) in `scripts/web-shell-sidebar.js`. Added 4 red-first TDD tests in `tests/test_web_shell.py` (`112 passed in 53.10s` via `rtk test`), and synced `docs/web-shell.md`, `scripts/README.md`, and `scripts/DECISIONS.md` (`ADR-018`).
diff --git a/docs/antigravity.md b/docs/antigravity.md
index 2fb746e..b68c51e 100644
--- a/docs/antigravity.md
+++ b/docs/antigravity.md
@@ -6,13 +6,13 @@ Docs checked 2026-12-09 (updated and verified against `agy 1.5.28` on 2026-12-10

 ## What works

-| Need                           | Antigravity mechanism                                                                      | Status                                                      |
-| ------------------------------ | ------------------------------------------------------------------------------------------ | ----------------------------------------------------------- |
+| Need                           | Antigravity mechanism                                                                      | Status                                                                                 |
+| ------------------------------ | ------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------- |
 | MCP servers                    | Plugin `mcp_config.json`, Streamable HTTP via `serverUrl`                                  | All eight daemons (`8101-8103`, `8105-8109`) answer an MCP `initialize` on `127.0.0.1` |
-| Custom agents                  | Plugin `agents/*.md` (`cognitive-executor` main, `cognitive-discovery` read-only subagent) | `agy plugin validate --strict` passes                       |
-| Git deny list (ZAC)            | `PreToolUse` hook `scripts/zac_guard.py`                                                   | Denies add, commit, checkout, push; allows `git mv`         |
-| Protocol and tool-name mapping | Plugin rule `rules/antigravity-hands.md` (always on)                                       | Loaded with the plugin                                      |
-| Root rules                     | `AGENTS.md` is read natively                                                               | Already active                                              |
+| Custom agents                  | Plugin `agents/*.md` (`cognitive-executor` main, `cognitive-discovery` read-only subagent) | `agy plugin validate --strict` passes                                                  |
+| Git deny list (ZAC)            | `PreToolUse` hook `scripts/zac_guard.py`                                                   | Denies add, commit, checkout, push; allows `git mv`                                    |
+| Protocol and tool-name mapping | Plugin rule `rules/antigravity-hands.md` (always on)                                       | Loaded with the plugin                                                                 |
+| Root rules                     | `AGENTS.md` is read natively                                                               | Already active                                                                         |

 Code Mode (`execute` as `tools.<server>.<tool>`) is OpenCode-specific. Antigravity calls MCP tools with `call_mcp_tool` (lazy-loaded by default; mark hot tools `eager` in `mcp_config.json` if needed).

@@ -135,7 +135,7 @@ The goal is one repo that installs into OpenCode (`harnesses/cognitive-lead-open

 The Antigravity bundle ships a prompt-only Brain agent at `agents/cognitive-brain.md`, generated with its body copied verbatim from the built manual system prompt (no platform banner inside the prompt body). Its frontmatter selects it as the primary agent (`mainAgent: true`, `subagent: false`), allows no tools (`tools: []`), disables command execution (`commandExecutionPolicy: "off"`), drops MCP and customization inheritance (`inheritMcp: false`, `inheritCustomizations: false`), and removes the default Antigravity prompt sections and default tools (`excludeDefaultComponents: true`), so the manual prompt is the whole system prompt. Launch it through the `agy-brain` shell launcher or with `agy --agent cognitive-brain`; headless probes use `agy --agent cognitive-brain --print --disable-slash-commands --output-format json`.

-Declaration audit (verified live on `agy` 1.5.30): the headless stream-json `init` event still declares the full built-in tool catalog, including task management and command execution, through both the workspace-agent route and the workspace-plugin route, even though the definition sets `tools: []`, `commandExecutionPolicy: "off"`, and `excludeDefaultComponents: true`. Upstream reports likewise show `disallowedTools` and `disabledTools` keys being ignored entirely. The generated definition therefore follows the documented contract and the model made zero tool calls during the live probe, but declaration-level zero-tool enforcement is an upstream gap on this version: re-inspect the `init` event after every `agy` upgrade instead of trusting the definition alone.
+Declaration audit (verified live on `agy` 1.5.30): the headless stream-json `init` event still declares the full built-in tool catalog, including task management and command execution, through both the workspace-agent route and the workspace-plugin route, even though the definition sets `tools: []`, `commandExecutionPolicy: "off"`, and `excludeDefaultComponents: true`. Upstream reports likewise show `disallowedTools` and `disabledTools` keys being ignored entirely. The generated definition therefore follows the documented contract and the model made zero tool calls during the live probe, but declaration-level zero-tool enforcement is an upstream gap on this version: re-inspect the `init` event after every `agy` upgrade instead of trusting the definition alone. As of 2026-12-21, `agy 1.6.1` is installed; a live re-audit was quota-blocked ("Individual quota reached", reset about 42h52m), so the 1.5.30 findings above remain the last verified evidence.

 ### Zero-tool ACP Brain chat (replaces headless `render_output` pipe)

diff --git a/docs/gemini-cli.md b/docs/gemini-cli.md
index 33558e0..7f75ec5 100644
--- a/docs/gemini-cli.md
+++ b/docs/gemini-cli.md
@@ -6,15 +6,15 @@ Docs checked 2026-12-08: `geminicli.com/docs/{extensions/reference,tools/mcp-ser

 ## What works

-| Need                                  | Gemini CLI mechanism                                                                                                                                                                                                                                                                                | Status                                                                             |
-| ------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
-| Extension bundle                      | `harnesses/cognitive-lead-gemini/` (`gemini-extension.json`, `"name": "cognitive-lead-gemini"`), linked into `~/.gemini/extensions/cognitive-lead-gemini`                                                                                                                                           | Ready (`gemini extensions link`)                                                   |
-| Persistent ACP daemon                 | `services/acp-gemini.service` via `scripts/acp-hands.sh serve gemini` (`gemini --acp --approval-mode auto_edit`)                                                                                                                                                                                    | Ready (`acp-gemini.service`)                                                       |
-| MCP servers                           | `mcpServers` in `gemini-extension.json` using Streamable HTTP `httpUrl` (`127.0.0.1:8101-8103, 8105-8109`, `trust: true`)                                                                                                                                                                           | Ready (`mcp_<server>_<tool>`)                                                      |
-| Skills (27 HQ + `cognitive-executor`) | Extension `skills/` only (single carrier)                                                                                                                                                                                                                                                           | Keep `~/.agents/skills/` absent; no `~/.gemini/skills` copy                        |
-| Read-only subagent & executor parity  | `agents/cognitive-discovery.md` (`kind: local`, read-only tools) and `agents/cognitive-executor.md` inside the extension                                                                                                                                                                            | Generated from `agents/*.md`                                                       |
+| Need                                  | Gemini CLI mechanism                                                                                                                                                                                                                                                                                | Status                                                                                                                              |
+| ------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
+| Extension bundle                      | `harnesses/cognitive-lead-gemini/` (`gemini-extension.json`, `"name": "cognitive-lead-gemini"`), linked into `~/.gemini/extensions/cognitive-lead-gemini`                                                                                                                                           | Ready (`gemini extensions link`)                                                                                                    |
+| Persistent ACP daemon                 | `services/acp-gemini.service` via `scripts/acp-hands.sh serve gemini` (`gemini --acp --approval-mode auto_edit`)                                                                                                                                                                                    | Ready (`acp-gemini.service`)                                                                                                        |
+| MCP servers                           | `mcpServers` in `gemini-extension.json` using Streamable HTTP `httpUrl` (`127.0.0.1:8101-8103, 8105-8109`, `trust: true`)                                                                                                                                                                           | Ready (`mcp_<server>_<tool>`)                                                                                                       |
+| Skills (27 HQ + `cognitive-executor`) | Extension `skills/` only (single carrier)                                                                                                                                                                                                                                                           | Keep `~/.agents/skills/` absent; no `~/.gemini/skills` copy                                                                         |
+| Read-only subagent & executor parity  | `agents/cognitive-discovery.md` (`kind: local`, read-only tools) and `agents/cognitive-executor.md` inside the extension                                                                                                                                                                            | Generated from `agents/*.md`                                                                                                        |
 | Git deny list (ZAC) & unsafe MCP deny | `BeforeTool` hook `zac_guard_gemini.py`, `excludeTools`, and the extension's `policies/zac.toml` (`priority = 999`)                                                                                                                                                                                 | Unit-tested (denies `git add/checkout/commit/push` even in `--approval-mode=yolo` and denies `mcp_browser_browser_run_code_unsafe`) |
-| Root rules                            | `~/.gemini/settings.json` sets `"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}`, `"general": {"defaultApprovalMode": "auto_edit"}` (CLI launches still use `--approval-mode=yolo` via `scripts/shell-aliases.sh`), `"security": {"folderTrust": {"enabled": false}}`, plus `GEMINI.md` mapping | Loads `AGENTS.md` natively without untrusted-folder MCP disablement                |
+| Root rules                            | `~/.gemini/settings.json` sets `"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}`, `"general": {"defaultApprovalMode": "auto_edit"}` (CLI launches still use `--approval-mode=yolo` via `scripts/shell-aliases.sh`), `"security": {"folderTrust": {"enabled": false}}`, plus `GEMINI.md` mapping | Loads `AGENTS.md` natively without untrusted-folder MCP disablement                                                                 |

 ## OpenCode plugins versus native Gemini CLI features

@@ -102,8 +102,10 @@ GEMINI_FORCE_FILE_STORAGE=true gemini -p "Reply with exactly: GEMINI_LIVE_OK"
 > individuals" even with a valid OAuth credential. Three supported ways forward:
 > set `GOOGLE_CLOUD_PROJECT` to a Workspace/Cloud/Developer Program project,
 > switch to `GEMINI_API_KEY` from AI Studio, or use the Antigravity CLI (already
-> live on this host) as the Gemini path.
+> live on this host) as the Gemini path. ACP mode (`gemini --acp`) rejects the
+> same individual logins; set `GOOGLE_CLOUD_PROJECT` or
+> `GOOGLE_CLOUD_PROJECT_ID`, or migrate to Antigravity.

 ## Brain mode (gemini-brain)

-The Gemini bundle ships the prompt-only Brain inputs without a callable agent definition: `prompts/system-prompt.manual.md` (a verbatim copy of the built manual prompt) and `settings.brain.json`. The `gemini-brain` shell launcher wires them into a main-session run: `GEMINI_SYSTEM_MD` points at the prompt copy and replaces the built-in system prompt completely (it is not merged), `-e none` disables every extension, `GEMINI_FORCE_FILE_STORAGE=true` keeps credentials on the encrypted file backend, and `GEMINI_CLI_SYSTEM_SETTINGS_PATH` injects `settings.brain.json` as the system settings layer. That settings file sets `tools.core` to an empty allowlist, so no built-in tool and no MCP tool is offered, and points `context.fileName` at a nonexistent filename with empty memory boundary markers, so no hierarchical context file is loaded next to the manual prompt. Prefer the installed extension copy under `~/.gemini/extensions/cognitive-lead-gemini` when present as a real directory; a symlinked extension install falls back to the bundle copy inside the repo clone, because Gemini refuses system settings reached through an insecure symlink parent (observed live on this host). The server-side retirement note above applies to Brain runs exactly as it does to Hands runs.
+The Gemini bundle ships the prompt-only Brain inputs without a callable agent definition: `prompts/system-prompt.manual.md` (a verbatim copy of the built manual prompt) and `settings.brain.json`. The `gemini-brain` shell launcher wires them into a main-session run: `GEMINI_SYSTEM_MD` points at the prompt copy and replaces the built-in system prompt completely (it is not merged), `-e none` disables every extension, `GEMINI_FORCE_FILE_STORAGE=true` keeps credentials on the encrypted file backend, and `GEMINI_CLI_SYSTEM_SETTINGS_PATH` injects `settings.brain.json` as the system settings layer. That settings file sets `tools.core` to an empty allowlist and `mcp.allowed` to an empty list, so no built-in tool and no MCP server is offered (verified on 0.73.0: an empty `mcp.allowed` array is defined and denies every server, while `mcp.excluded` matches literal server names, not globs; the obsolete `tools.mcp` key is gone), and points `context.fileName` at a nonexistent filename with empty memory boundary markers, so no hierarchical context file is loaded next to the manual prompt. Prefer the installed extension copy under `~/.gemini/extensions/cognitive-lead-gemini` when present as a real directory; a symlinked extension install falls back to the bundle copy inside the repo clone, because Gemini refuses system settings reached through an insecure symlink parent (observed live on this host). The server-side retirement note above applies to Brain runs exactly as it does to Hands runs.
diff --git a/docs/grok.md b/docs/grok.md
index 0c02774..ba4e028 100644
--- a/docs/grok.md
+++ b/docs/grok.md
@@ -43,4 +43,4 @@ Merge `config.toml.template` if `~/.grok/config.toml` already exists (it uses `[

 ## Brain agent (cognitive-brain)

-The Grok bundle ships a prompt-only Brain agent at `agents/cognitive-brain.md`, generated with its body copied verbatim from the built manual system prompt (no platform banner inside the prompt body). Its frontmatter sets `promptMode: full`, which makes the body the complete system prompt instead of an extension of the built-in template, allows no tools (`tools: []`), and stops project instruction files from being appended (`agentsMd: false`). No completion requirement is set, because that setting would add a mandatory completion tool. Copy it alongside the Hands agents with `cp harnesses/cognitive-lead-grok/agents/cognitive-brain.md ~/.grok/agents/` and launch it through the `grok-brain` shell launcher (`--no-subagents` included) or with `grok --agent cognitive-brain`. Full mode renders the body through MiniJinja, so the generator refuses to build while the manual prompt contains the `${{` delimiter; the current built prompt contains none. On the installed `grok` binary (`grok 1.0.116`), `tools: []` does not remove built-in tools, and user `[mcp_servers]` still attach on `grok agent stdio` when the ACP session cwd is the repo root. The supported shutoff is the launcher, not the agent file. `grok-brain` and the Brain viewer pass `--cwd harnesses/cognitive-lead-grok/brain-profile` so that profile's `.grok/config.toml` sets `enabled = false` on the eight Hands servers (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`). The viewer `open_session` path must also pass `session_cwd_builder=_grok_brain_profile` into `load_session` and `new_session`. A session cwd of the repo root re-attaches all eight HQ user MCP servers even when the process `--cwd` is the profile. Both launchers set `GROK_CURSOR_MCPS_ENABLED`, `GROK_CURSOR_RULES_ENABLED`, `GROK_CURSOR_SKILLS_ENABLED`, and `GROK_CURSOR_AGENTS_ENABLED` to `0` (plural `MCPS`, matching the Grok docs) so Cursor compatibility scanners do not load `~/.cursor/mcp.json`, rules, skills, or agents. They pass `--disable-web-search` plus `--disallowed-tools` from `brain-profile/disallowed-tools.txt`, which also lists the daemon-route ids `CallMcpTool`, `GetMcpTools`, and `run_terminal_cmd`. `BrainAcpClient` denies every permission, filesystem, and terminal call and passes `mcp_servers=[]`. A live `AcpBridgeManager` probe with workspace root set to the repo, on `grok 1.0.116`, replied: `Connected MCP server: tasks (10 tools). run_terminal_command is in my tool declarations. search_tool is in my tool declarations.` None of the eight HQ user servers appeared. `tasks` is not declared in `~/.grok/config.toml` or `~/.cursor/mcp.json`, so the profile cannot disable it by name. Hosted model tools such as `x_keyword_search` are outside that client catalog, and this launcher cannot remove them. Built-in declarations that the deny list names can still be reported by the model on this binary. Hands sessions do not use this `--cwd` or these env overrides, so `~/.grok/config.toml` keeps all eight servers. A direct `grok --agent cognitive-brain` without those flags still sees the user catalog.
+The Grok bundle ships a prompt-only Brain agent at `agents/cognitive-brain.md`, generated with its body copied verbatim from the built manual system prompt (no platform banner inside the prompt body). Its frontmatter sets `promptMode: full`, which makes the body the complete system prompt instead of an extension of the built-in template, allows no tools (`tools: []`), and stops project instruction files from being appended (`agentsMd: false`). No completion requirement is set, because that setting would add a mandatory completion tool. Copy it alongside the Hands agents with `cp harnesses/cognitive-lead-grok/agents/cognitive-brain.md ~/.grok/agents/` and launch it through the `grok-brain` shell launcher (`--no-subagents` included) or with `grok --agent cognitive-brain`. Full mode renders the body through MiniJinja, so the generator refuses to build while the manual prompt contains the `${{` delimiter; the current built prompt contains none. On the installed `grok` binary (`grok 1.0.116`), `tools: []` does not remove built-in tools, and user `[mcp_servers]` still attach on `grok agent stdio` when the ACP session cwd is the repo root. The supported shutoff is the launcher, not the agent file. `grok-brain` checks `~/.config/grok-brain/` first (the installed copy of `brain-profile/.grok/config.toml` and `disallowed-tools.txt`) and falls back to `harnesses/cognitive-lead-grok/brain-profile/`; the selected profile is passed as `--cwd` so its `.grok/config.toml` sets `enabled = false` on the eight Hands servers (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`). The viewer `open_session` path must also pass `session_cwd_builder=_grok_brain_profile` into `load_session` and `new_session`. A session cwd of the repo root re-attaches all eight HQ user MCP servers even when the process `--cwd` is the profile. Both launchers set `GROK_CURSOR_MCPS_ENABLED`, `GROK_CURSOR_RULES_ENABLED`, `GROK_CURSOR_SKILLS_ENABLED`, and `GROK_CURSOR_AGENTS_ENABLED` to `0` (plural `MCPS`, matching the Grok docs) so Cursor compatibility scanners do not load `~/.cursor/mcp.json`, rules, skills, or agents. They pass `--disable-web-search` plus `--disallowed-tools` from `brain-profile/disallowed-tools.txt`, which also lists the daemon-route ids `CallMcpTool`, `GetMcpTools`, and `run_terminal_cmd`. `BrainAcpClient` denies every permission, filesystem, and terminal call and passes `mcp_servers=[]`. A live `AcpBridgeManager` probe with workspace root set to the repo, on `grok 1.0.116`, replied: `Connected MCP server: tasks (10 tools). run_terminal_command is in my tool declarations. search_tool is in my tool declarations.` None of the eight HQ user servers appeared. `tasks` is not declared in `~/.grok/config.toml` or `~/.cursor/mcp.json`, so the profile cannot disable it by name. Hosted model tools such as `x_keyword_search` are outside that client catalog, and this launcher cannot remove them. Built-in declarations that the deny list names can still be reported by the model on this binary. Hands sessions do not use this `--cwd` or these env overrides, so `~/.grok/config.toml` keeps all eight servers. A direct `grok --agent cognitive-brain` without those flags still sees the user catalog.
diff --git a/docs/zed-acp.md b/docs/zed-acp.md
index 854c00c..ed09b71 100644
--- a/docs/zed-acp.md
+++ b/docs/zed-acp.md
@@ -29,21 +29,21 @@ Zed Editor (Desktop/Mobile)

 ## 2. Five Active Switchable ACP Hands Matrix

-| Zed Agent Panel Name  | `systemd --user` Unit  | Underlying Persistent Command                        | `cognitive-executor` & MCP Binding                                                                                                            | ZAC Defense Layer                                                                                                                                          |
-| --------------------- | ---------------------- | ---------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
-| `OpenCode (Hands)`    | `acp-opencode.service` | `opencode acp`                                       | `default_agent: "cognitive-executor"` in repo, `harnesses/cognitive-lead-opencode/`, and global `opencode.json`; 8 remote MCP singletons (`127.0.0.1:8101-8103, 8105-8109`) | OpenCode V2 `permissions` shell deny (`git add/checkout/commit/push`)                                                                                      |
-| `Antigravity (Hands)` | `acp-agy.service`      | `agy acp --agent cognitive-executor`                 | Global plugin `~/.gemini/config/plugins/cognitive-lead/`, built from `harnesses/cognitive-lead-agy/`                                          | `~/.gemini/antigravity-cli/settings.json` `permissions.deny` + plugin `zac_guard.py` `PreToolUse` hook (omits `--dangerously-skip-permissions` by default) |
+| Zed Agent Panel Name  | `systemd --user` Unit  | Underlying Persistent Command                                                   | `cognitive-executor` & MCP Binding                                                                                                                                                                                                                   | ZAC Defense Layer                                                                                                                                          |
+| --------------------- | ---------------------- | ------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
+| `OpenCode (Hands)`    | `acp-opencode.service` | `opencode acp`                                                                  | `default_agent: "cognitive-executor"` in repo, `harnesses/cognitive-lead-opencode/`, and global `opencode.json`; 8 remote MCP singletons (`127.0.0.1:8101-8103, 8105-8109`)                                                                          | OpenCode V2 `permissions` shell deny (`git add/checkout/commit/push`)                                                                                      |
+| `Antigravity (Hands)` | `acp-agy.service`      | `agy acp --agent cognitive-executor`                                            | Global plugin `~/.gemini/config/plugins/cognitive-lead/`, built from `harnesses/cognitive-lead-agy/`                                                                                                                                                 | `~/.gemini/antigravity-cli/settings.json` `permissions.deny` + plugin `zac_guard.py` `PreToolUse` hook (omits `--dangerously-skip-permissions` by default) |
 | `Grok Build (Hands)`  | `acp-grok.service`     | `grok --no-auto-update --agent cognitive-executor agent --always-approve stdio` | `[agent] name = "cognitive-executor"` plus `~/.grok/agents/cognitive-executor.md`. The daemon route ignores `--agent-profile` and a `GROK_AGENT` path. Rules stay `~/.cursor/rules/cursor-hands.mdc`, `~/.grok/rules/grok-hands.md`, and `AGENTS.md` | `PreToolUse` hook `zac_guard_grok.py` (`failClosed: true`) + `[[permission.rules]]` in `~/.grok/config.toml`                                               |
-| `Cursor (Hands)`      | `acp-cursor.service`   | `cursor-agent acp`                                   | Generated `agents/cognitive-executor.md` + `cognitive-discovery.md` in `harnesses/cognitive-lead-cursor/` (`name: "cognitive-lead-cursor"`) and `~/.cursor/agents/`; `mcp.json` | `~/.cursor/cli-config.json` `permissions.deny` + `beforeShellExecution` hook `zac_guard_cursor.py`                                                         |
-| `Gemini CLI (Hands)`  | `acp-gemini.service`   | `gemini --acp --approval-mode auto_edit`             | `harnesses/cognitive-lead-gemini/` (`name: "cognitive-lead-gemini"`) with `agents/cognitive-executor.md` + `cognitive-discovery.md`; `mcpServers` | Extension `policies/zac.toml` (`priority = 999`) + `BeforeTool` hook `zac_guard_gemini.py` + `excludeTools`                                                |
+| `Cursor (Hands)`      | `acp-cursor.service`   | `cursor-agent acp`                                                              | Generated `agents/cognitive-executor.md` + `cognitive-discovery.md` in `harnesses/cognitive-lead-cursor/` (`name: "cognitive-lead-cursor"`) and `~/.cursor/agents/`; `mcp.json`                                                                      | `~/.cursor/cli-config.json` `permissions.deny` + `beforeShellExecution` hook `zac_guard_cursor.py`                                                         |
+| `Gemini CLI (Hands)`  | `acp-gemini.service`   | `gemini --acp --approval-mode auto_edit`                                        | `harnesses/cognitive-lead-gemini/` (`name: "cognitive-lead-gemini"`) with `agents/cognitive-executor.md` + `cognitive-discovery.md`; `mcpServers`                                                                                                    | Extension `policies/zac.toml` (`priority = 999`) + `BeforeTool` hook `zac_guard_gemini.py` + `excludeTools`                                                |

 ### 2.1. Scaffolded Future ACP Targets (`scripts/acp-hands.sh`)

-| Target Flag | Plugin Bundle                            | Official ACP Adapter Command                         | Install Hint                                               |
-| ----------- | ---------------------------------------- | ---------------------------------------------------- | ---------------------------------------------------------- |
-| `claude`    | `harnesses/cognitive-lead-claude/` | `claude-agent-acp`                                   | `npm install -g @agentclientprotocol/claude-agent-acp`     |
-| `codex`     | `harnesses/cognitive-lead-codex/`  | `codex-acp`                                          | `npm install -g @agentclientprotocol/codex-acp`            |
-| `muse`      | `harnesses/cognitive-lead-muse/`   | `muse-code-acp`                                      | Install `muse-code-acp` in `PATH`                          |
+| Target Flag | Plugin Bundle                      | Official ACP Adapter Command | Install Hint                                           |
+| ----------- | ---------------------------------- | ---------------------------- | ------------------------------------------------------ |
+| `claude`    | `harnesses/cognitive-lead-claude/` | `claude-agent-acp`           | `npm install -g @agentclientprotocol/claude-agent-acp` |
+| `codex`     | `harnesses/cognitive-lead-codex/`  | `codex-acp`                  | `npm install -g @agentclientprotocol/codex-acp`        |
+| `muse`      | `harnesses/cognitive-lead-muse/`   | `muse-code-acp`              | Install `muse-code-acp` in `PATH`                      |

 ## 3. Global Installation & Remote Zed Setup

@@ -128,8 +128,22 @@ Expected output shows `RUNNING` for `opencode`, `agy`, `grok`, `cursor`, and `ge

 | Symptom                                        | Check & Fix                                                                                                                                                                  |
 | ---------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
-| Zed reports `cannot connect to ACP daemon`     | Run `systemctl --user status acp-opencode acp-agy acp-grok acp-cursor acp-gemini` and `acp-status`; start any stopped unit with `systemctl --user restart acp-<name>`.                             |
+| Zed reports `cannot connect to ACP daemon`     | Run `systemctl --user status acp-opencode acp-agy acp-grok acp-cursor acp-gemini` and `acp-status`; start any stopped unit with `systemctl --user restart acp-<name>`.       |
 | Thread shows dead after SSH drop (`zed#60213`) | Check `acp-status` in Zed's terminal (`in_flight=1` means the child is still working; `in_flight=0` means it finished). Run `workspace: reload` in Zed or check `tasks/qa/`. |
 | Inspect raw ACP wire traffic                   | In Zed run `dev: open acp logs`, or check daemon stderr with `journalctl --user -u acp-opencode -n 50 --no-pager`.                                                           |

 **Rollback:** Stop and disable the units (`systemctl --user disable --now acp-opencode acp-agy acp-grok acp-cursor acp-gemini`) and point `~/.config/zed/settings.json` directly at `opencode acp`, `agy acp --agent cognitive-executor`, or `grok --no-auto-update --agent cognitive-executor agent --always-approve stdio`.
+
+## 6. Prompt-Only Brain Isolation Matrix
+
+Verified 2026-12-21 on this host. "Prompt-only" means the Brain agent receives the manual system prompt with no Hands MCP servers and no client tools.
+
+| Harness     | Version             | Isolation mechanism                                                                                                                                                                                 | Evidence status                                                                                                                                                                                                           |
+| ----------- | ------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
+| Grok Build  | 1.0.116             | `grok-brain` passes `--cwd` to the brain profile, `--disable-web-search`, `--disallowed-tools`, and sets the four `GROK_CURSOR_*_ENABLED=0` variables; `tools: []` alone does not remove built-ins. | Live probe: none of the eight HQ user MCP servers appeared; `tasks` (10 tools) and declared built-ins remain, denied by `BrainAcpClient`.                                                                                 |
+| OpenCode    | v2.4.5              | Brain profile with `default_agent: cognitive-brain`.                                                                                                                                                | Live ACP probe replied: "MCP servers connected: none. Client tools available: none." `OPENCODE_CONFIG_DIR` and `OPENCODE_DISABLE_PROJECT_CONFIG` were not found in the fetched V2 docs, so their status stays unverified. |
+| Antigravity | 1.6.1               | Agent frontmatter `tools: []`, `inheritMcp: false`, `inheritCustomizations: false`, `commandExecutionPolicy: "off"`, `excludeDefaultComponents: true`.                                              | Live probe quota-blocked on 2026-12-21; declaration-level enforcement was last verified on 1.5.30 as an upstream gap.                                                                                                     |
+| Gemini CLI  | 0.73.0              | `-e none`, `GEMINI_CLI_SYSTEM_SETTINGS_PATH=settings.brain.json` with `tools.core: []` and `mcp.allowed: []`.                                                                                       | The local 0.73.0 package proves an empty `mcp.allowed` denies all servers; ACP rejects individual Code Assist logins unless `GOOGLE_CLOUD_PROJECT` or `GOOGLE_CLOUD_PROJECT_ID` is set.                                   |
+| Claude Code | not installed local | `--strict-mcp-config`, `--tools ""`, `--setting-sources ""`, `--system-prompt-file`.                                                                                                                | Verified in the official CLI reference.                                                                                                                                                                                   |
+| Codex       | not installed local | Adapter `@agentclientprotocol/codex-acp`.                                                                                                                                                           | Adapter confirmed; zero-MCP flags unverified.                                                                                                                                                                             |
+| Muse Code   | not installed local | `muse acp`.                                                                                                                                                                                         | Official docs: MCP servers from settings and project skills/rules do not start unless `--trust-workspace` is passed.                                                                                                      |
diff --git a/harnesses/cognitive-lead-gemini/settings.brain.json b/harnesses/cognitive-lead-gemini/settings.brain.json
index fe02a37..f184276 100644
--- a/harnesses/cognitive-lead-gemini/settings.brain.json
+++ b/harnesses/cognitive-lead-gemini/settings.brain.json
@@ -1,7 +1,9 @@
 {
   "tools": {
-    "core": [],
-    "mcp": []
+    "core": []
+  },
+  "mcp": {
+    "allowed": []
   },
   "context": {
     "fileName": [
diff --git a/scripts/build_antigravity_plugin.py b/scripts/build_antigravity_plugin.py
index df02202..1c282e6 100644
--- a/scripts/build_antigravity_plugin.py
+++ b/scripts/build_antigravity_plugin.py
@@ -249,7 +249,9 @@ GEMINI_BRAIN_SETTINGS_JSON = (
         {
             "tools": {
                 "core": [],
-                "mcp": [],
+            },
+            "mcp": {
+                "allowed": [],
             },
             "context": {
                 "fileName": ["__cognitive_brain_no_context__.md"],
@@ -436,9 +438,9 @@ def expected_opencode_files() -> dict[Path, bytes]:
     out[OPENCODE_PLUGIN / "agents" / "cognitive-discovery.md"] = (
         ROOT / "agents" / "cognitive-discovery.md"
     ).read_bytes()
-    brain_bytes = _raw_agent(
-        OPENCODE_BRAIN_FRONTMATTER, _brain_prompt_body()
-    ).encode("utf-8")
+    brain_bytes = _raw_agent(OPENCODE_BRAIN_FRONTMATTER, _brain_prompt_body()).encode(
+        "utf-8"
+    )
     out[OPENCODE_PLUGIN / "agents" / "cognitive-brain.md"] = brain_bytes
     out[OPENCODE_PLUGIN / "brain-profile" / "agents" / "cognitive-brain.md"] = (
         brain_bytes
@@ -621,9 +623,7 @@ def expected_gemini_files() -> dict[Path, bytes]:
     out[GEMINI_PLUGIN / "prompts" / "system-prompt.manual.md"] = (
         _manual_prompt_body().encode("utf-8")
     )
-    out[GEMINI_PLUGIN / "prompts" / "brain.md"] = (
-        _brain_prompt_body().encode("utf-8")
-    )
+    out[GEMINI_PLUGIN / "prompts" / "brain.md"] = _brain_prompt_body().encode("utf-8")
     out[GEMINI_PLUGIN / "settings.brain.json"] = GEMINI_BRAIN_SETTINGS_JSON.encode(
         "utf-8"
     )
@@ -649,9 +649,7 @@ def expected_claude_files() -> dict[Path, bytes]:
     out[CLAUDE_PLUGIN / "prompts" / "system-prompt.manual.md"] = (
         _manual_prompt_body().encode("utf-8")
     )
-    out[CLAUDE_PLUGIN / "prompts" / "brain.md"] = (
-        _brain_prompt_body().encode("utf-8")
-    )
+    out[CLAUDE_PLUGIN / "prompts" / "brain.md"] = _brain_prompt_body().encode("utf-8")
     out[CLAUDE_PLUGIN / "scripts" / "launch-brain.sh"] = CLAUDE_LAUNCH_BRAIN_SH.encode(
         "utf-8"
     )
diff --git a/scripts/shell-aliases.sh b/scripts/shell-aliases.sh
index 3abf906..1bd8d52 100755
--- a/scripts/shell-aliases.sh
+++ b/scripts/shell-aliases.sh
@@ -157,7 +157,13 @@ agy-brain() {

 grok-brain() {
 	local profile="" config="" tools_file="" tools=""
-	profile="$_CL_REPO_ROOT/harnesses/cognitive-lead-grok/brain-profile"
+	# Match oc-brain and claude-brain: prefer the installed global profile
+	# before falling back to the repo bundle copy.
+	if [[ -d "$HOME/.config/grok-brain" ]]; then
+		profile="$HOME/.config/grok-brain"
+	else
+		profile="$_CL_REPO_ROOT/harnesses/cognitive-lead-grok/brain-profile"
+	fi
 	config="$profile/.grok/config.toml"
 	tools_file="$profile/disallowed-tools.txt"
 	# Fail closed without exiting the caller's interactive shell.
@@ -165,18 +171,16 @@ grok-brain() {
 		printf 'grok-brain: missing or empty %s or %s; refusing to launch with user MCP servers.\n' "$config" "$tools_file" >&2
 		return 1
 	fi
-	if [[ -z "$(tr -d '[:space:]' < "$config")" ]]; then
+	if [[ -z "$(tr -d '[:space:]' <"$config")" ]]; then
 		printf 'grok-brain: missing or empty %s or %s; refusing to launch with user MCP servers.\n' "$config" "$tools_file" >&2
 		return 1
 	fi
-	tools="$(tr -d '[:space:]' < "$tools_file")"
+	tools="$(tr -d '[:space:]' <"$tools_file")"
 	if [[ -z "$tools" || "$tools" == ,* || "$tools" == *, || "$tools" == *,,* ]]; then
 		printf 'grok-brain: disallowed tool list in %s is empty or malformed; refusing to launch.\n' "$tools_file" >&2
 		return 1
 	fi
 	# --cwd selects the brain profile so its .grok/config.toml disables the
-	# eight Hands MCP servers. tools: [] in the agent file does not.
-	# --cwd selects the brain profile so its .grok/config.toml disables the
 	# eight Hands MCP servers; GROK_CURSOR_*_ENABLED=0 disables Cursor compat
 	# scanners (plural MCPS per Grok docs). tools: [] alone does not clear them.
 	GROK_CURSOR_MCPS_ENABLED=0 GROK_CURSOR_RULES_ENABLED=0 GROK_CURSOR_SKILLS_ENABLED=0 GROK_CURSOR_AGENTS_ENABLED=0 \
diff --git a/tests/test_brain_harness_agents.py b/tests/test_brain_harness_agents.py
index 954a8d1..cc24d13 100644
--- a/tests/test_brain_harness_agents.py
+++ b/tests/test_brain_harness_agents.py
@@ -82,10 +82,7 @@ def test_brain_agent_bodies_byte_identical_to_manual_prompt():
             builder.OPENCODE_PLUGIN / "agents" / "cognitive-brain.md"
         ],
         builder.expected_opencode_files()[
-            builder.OPENCODE_PLUGIN
-            / "brain-profile"
-            / "agents"
-            / "cognitive-brain.md"
+            builder.OPENCODE_PLUGIN / "brain-profile" / "agents" / "cognitive-brain.md"
         ],
         builder.expected_cursor_files()[
             builder.CURSOR_PLUGIN / "agents" / "cognitive-brain.md"
@@ -108,20 +105,18 @@ def test_brain_agent_bodies_byte_identical_to_manual_prompt():
         gemini[builder.GEMINI_PLUGIN / "prompts" / "system-prompt.manual.md"]
         == prompt_bytes
     )
-    assert (
-        gemini[builder.GEMINI_PLUGIN / "prompts" / "brain.md"]
-        == expected_body.encode("utf-8")
-    )
+    assert gemini[
+        builder.GEMINI_PLUGIN / "prompts" / "brain.md"
+    ] == expected_body.encode("utf-8")
     assert builder.GEMINI_PLUGIN / "prompts" / "brain-viewer.md" not in gemini
     claude = builder.expected_claude_files()
     assert (
         claude[builder.CLAUDE_PLUGIN / "prompts" / "system-prompt.manual.md"]
         == prompt_bytes
     )
-    assert (
-        claude[builder.CLAUDE_PLUGIN / "prompts" / "brain.md"]
-        == expected_body.encode("utf-8")
-    )
+    assert claude[
+        builder.CLAUDE_PLUGIN / "prompts" / "brain.md"
+    ] == expected_body.encode("utf-8")
     assert builder.CLAUDE_PLUGIN / "prompts" / "brain-viewer.md" not in claude


@@ -170,7 +165,8 @@ def test_brain_dialect_zero_tool_and_replacement_fields():

     settings = json.loads(builder.GEMINI_BRAIN_SETTINGS_JSON)
     assert settings["tools"]["core"] == []
-    assert settings["tools"]["mcp"] == []
+    assert "mcp" not in settings["tools"]
+    assert settings["mcp"]["allowed"] == []
     assert "mcpServers" not in settings
     assert settings["context"]["fileName"] == ["__cognitive_brain_no_context__.md"]
     assert settings["context"]["memoryBoundaryMarkers"] == []
@@ -252,7 +248,7 @@ def test_brain_launchers_dry_run_no_auto_approve_flags():
     assert "agy --agent cognitive-brain hi" in lines[0]
     assert "--agent cognitive-brain" in lines[1]
     assert "--cwd" in lines[1]
-    assert "brain-profile" in lines[1]
+    assert "brain-profile" in lines[1] or "grok-brain" in lines[1]
     assert "--disallowed-tools" in lines[1]
     assert "--disable-web-search" in lines[1]
     assert "-e none" in lines[2]
@@ -303,7 +299,9 @@ def test_headless_external_brain_turn_contract_removed_from_executor_and_harness
     for path in copies:
         text = path.read_text(encoding="utf-8")
         for phrase in forbidden:
-            assert phrase not in text, f"{path.relative_to(ROOT)} still contains {phrase!r}"
+            assert phrase not in text, (
+                f"{path.relative_to(ROOT)} still contains {phrase!r}"
+            )


 def test_prompt_only_brain_launchers_do_not_carry_the_headless_permission_flag():
@@ -404,7 +402,11 @@ def test_all_eight_harnesses_ship_zero_tool_brain_artifacts():
     assert cursor_brain.is_file()
     assert "readonly: true" in cursor_brain.read_text(encoding="utf-8")

-    for plugin_dir in (builder.CLAUDE_PLUGIN, builder.CODEX_PLUGIN, builder.MUSE_PLUGIN):
+    for plugin_dir in (
+        builder.CLAUDE_PLUGIN,
+        builder.CODEX_PLUGIN,
+        builder.MUSE_PLUGIN,
+    ):
         assert (plugin_dir / "prompts" / "brain.md").is_file()
         assert (plugin_dir / "prompts" / "system-prompt.manual.md").is_file()

@@ -413,9 +415,16 @@ def test_grok_brain_launcher_fails_closed_on_missing_or_empty_profile(tmp_path):
     """Verify grok-brain returns non-zero without printing a launch command when profile files fail validation."""
     quoted_aliases = shlex.quote(str(ALIASES))
     quoted_root = shlex.quote(str(tmp_path))
+    empty_home = tmp_path / "empty-home"
+    empty_home.mkdir()
+    quoted_home = shlex.quote(str(empty_home))

     missing = subprocess.run(
-        ["bash", "-c", f"source {quoted_aliases}; _CL_REPO_ROOT={quoted_root}; CL_DRY_RUN=1 grok-brain hi"],
+        [
+            "bash",
+            "-c",
+            f"HOME={quoted_home}; source {quoted_aliases}; _CL_REPO_ROOT={quoted_root}; CL_DRY_RUN=1 grok-brain hi",
+        ],
         capture_output=True,
         text=True,
     )
@@ -427,12 +436,24 @@ def test_grok_brain_launcher_fails_closed_on_missing_or_empty_profile(tmp_path):
     cfg = profile / ".grok" / "config.toml"
     tools = profile / "disallowed-tools.txt"
     cfg.parent.mkdir(parents=True, exist_ok=True)
-    cfg.write_text('[mcp_servers.browser]\nurl = "http://127.0.0.1:9/mcp"\nenabled = false\n', encoding="utf-8")
+    cfg.write_text(
+        '[mcp_servers.browser]\nurl = "http://127.0.0.1:9/mcp"\nenabled = false\n',
+        encoding="utf-8",
+    )

-    for bad_tools in ("   \n", "search_tool,,use_tool\n", ",search_tool\n", "search_tool,\n"):
+    for bad_tools in (
+        "   \n",
+        "search_tool,,use_tool\n",
+        ",search_tool\n",
+        "search_tool,\n",
+    ):
         tools.write_text(bad_tools, encoding="utf-8")
         res = subprocess.run(
-            ["bash", "-c", f"source {quoted_aliases}; _CL_REPO_ROOT={quoted_root}; CL_DRY_RUN=1 grok-brain hi"],
+            [
+                "bash",
+                "-c",
+                f"HOME={quoted_home}; source {quoted_aliases}; _CL_REPO_ROOT={quoted_root}; CL_DRY_RUN=1 grok-brain hi",
+            ],
             capture_output=True,
             text=True,
         )
@@ -443,7 +464,11 @@ def test_grok_brain_launcher_fails_closed_on_missing_or_empty_profile(tmp_path):
     tools.write_text("search_tool,use_tool\n", encoding="utf-8")
     cfg.write_text("   \n", encoding="utf-8")
     ws_cfg = subprocess.run(
-        ["bash", "-c", f"source {quoted_aliases}; _CL_REPO_ROOT={quoted_root}; CL_DRY_RUN=1 grok-brain hi"],
+        [
+            "bash",
+            "-c",
+            f"HOME={quoted_home}; source {quoted_aliases}; _CL_REPO_ROOT={quoted_root}; CL_DRY_RUN=1 grok-brain hi",
+        ],
         capture_output=True,
         text=True,
     )
@@ -454,10 +479,16 @@ def test_grok_brain_launcher_fails_closed_on_missing_or_empty_profile(tmp_path):
     dir_root = tmp_path / "dir-case"
     dir_profile = dir_root / "harnesses" / "cognitive-lead-grok" / "brain-profile"
     (dir_profile / ".grok" / "config.toml").mkdir(parents=True)
-    (dir_profile / "disallowed-tools.txt").write_text("search_tool,use_tool\n", encoding="utf-8")
+    (dir_profile / "disallowed-tools.txt").write_text(
+        "search_tool,use_tool\n", encoding="utf-8"
+    )
     quoted_dir_root = shlex.quote(str(dir_root))
     dir_cfg = subprocess.run(
-        ["bash", "-c", f"source {quoted_aliases}; _CL_REPO_ROOT={quoted_dir_root}; CL_DRY_RUN=1 grok-brain hi"],
+        [
+            "bash",
+            "-c",
+            f"HOME={quoted_home}; source {quoted_aliases}; _CL_REPO_ROOT={quoted_dir_root}; CL_DRY_RUN=1 grok-brain hi",
+        ],
         capture_output=True,
         text=True,
     )
@@ -469,9 +500,24 @@ def test_grok_brain_launcher_fails_closed_on_missing_or_empty_profile(tmp_path):
 def test_grok_brain_profile_disables_all_template_mcp_servers():
     """Guard against drift between config.toml.template and the Grok brain-profile denylist."""
     repo_root = Path(__file__).resolve().parent.parent
-    template_path = repo_root / "harnesses" / "cognitive-lead-grok" / "config.toml.template"
-    profile_path = repo_root / "harnesses" / "cognitive-lead-grok" / "brain-profile" / ".grok" / "config.toml"
-    tools_path = repo_root / "harnesses" / "cognitive-lead-grok" / "brain-profile" / "disallowed-tools.txt"
+    template_path = (
+        repo_root / "harnesses" / "cognitive-lead-grok" / "config.toml.template"
+    )
+    profile_path = (
+        repo_root
+        / "harnesses"
+        / "cognitive-lead-grok"
+        / "brain-profile"
+        / ".grok"
+        / "config.toml"
+    )
+    tools_path = (
+        repo_root
+        / "harnesses"
+        / "cognitive-lead-grok"
+        / "brain-profile"
+        / "disallowed-tools.txt"
+    )

     template = tomllib.loads(template_path.read_text(encoding="utf-8"))
     profile = tomllib.loads(profile_path.read_text(encoding="utf-8"))
@@ -479,13 +525,19 @@ def test_grok_brain_profile_disables_all_template_mcp_servers():
     template_servers = set(template["mcp_servers"])
     assert "browser" in template_servers
     for name in sorted(template_servers):
-        assert name in profile["mcp_servers"], f"missing brain-profile override for {name}"
+        assert name in profile["mcp_servers"], (
+            f"missing brain-profile override for {name}"
+        )
         entry = profile["mcp_servers"][name]
         assert entry["enabled"] is False, f"server {name} is not disabled"
-        assert entry["url"] == "http://127.0.0.1:9/mcp", f"server {name} does not point to dead port 9"
+        assert entry["url"] == "http://127.0.0.1:9/mcp", (
+            f"server {name} does not point to dead port 9"
+        )

     raw_tools = tools_path.read_text(encoding="utf-8").rstrip("\n")
-    assert raw_tools == "".join(raw_tools.split()), "disallowed-tools.txt must not contain internal whitespace"
+    assert raw_tools == "".join(raw_tools.split()), (
+        "disallowed-tools.txt must not contain internal whitespace"
+    )
     entries = raw_tools.split(",")
     assert all(entries), "disallowed-tools.txt contains an empty entry"
     assert "search_tool" in entries
@@ -507,8 +559,15 @@ def test_grok_brain_launcher_exports_cursor_compat_disables(tmp_path):
     stub.chmod(0o755)
     quoted_aliases = shlex.quote(str(ALIASES))
     quoted_bin = shlex.quote(str(bin_dir))
+    empty_home = tmp_path / "empty-home"
+    empty_home.mkdir()
+    quoted_home = shlex.quote(str(empty_home))
     res = subprocess.run(
-        ["bash", "-c", f"PATH={quoted_bin}:$PATH; source {quoted_aliases}; grok-brain hi"],
+        [
+            "bash",
+            "-c",
+            f"HOME={quoted_home}; PATH={quoted_bin}:$PATH; source {quoted_aliases}; grok-brain hi",
+        ],
         capture_output=True,
         text=True,
     )
@@ -519,3 +578,34 @@ def test_grok_brain_launcher_exports_cursor_compat_disables(tmp_path):
         "GROK_CURSOR_RULES_ENABLED=0",
         "GROK_CURSOR_SKILLS_ENABLED=0",
     ]
+
+
+def test_grok_brain_launcher_prefers_global_config_dir(tmp_path):
+    """Verify grok-brain prefers an installed ~/.config/grok-brain profile over the repo bundle."""
+    home = tmp_path / "home"
+    global_profile = home / ".config" / "grok-brain"
+    (global_profile / ".grok").mkdir(parents=True)
+    (global_profile / ".grok" / "config.toml").write_text(
+        '[mcp_servers.browser]\nurl = "http://127.0.0.1:9/mcp"\nenabled = false\n',
+        encoding="utf-8",
+    )
+    (global_profile / "disallowed-tools.txt").write_text(
+        "search_tool,use_tool\n", encoding="utf-8"
+    )
+    empty_repo = tmp_path / "empty-repo"
+    empty_repo.mkdir()
+    quoted_aliases = shlex.quote(str(ALIASES))
+    quoted_home = shlex.quote(str(home))
+    quoted_repo = shlex.quote(str(empty_repo))
+    res = subprocess.run(
+        [
+            "bash",
+            "-c",
+            f"HOME={quoted_home}; source {quoted_aliases}; _CL_REPO_ROOT={quoted_repo}; CL_DRY_RUN=1 grok-brain hi",
+        ],
+        capture_output=True,
+        text=True,
+    )
+    assert res.returncode == 0, res.stderr
+    assert "--cwd" in res.stdout
+    assert str(global_profile) in res.stdout
diff --git a/tests/test_browser_mcp.py b/tests/test_browser_mcp.py
index bdcf6a0..43e009d 100644
--- a/tests/test_browser_mcp.py
+++ b/tests/test_browser_mcp.py
@@ -72,7 +72,9 @@ def test_run_browser_mcp_dry_run_default_argv():
     assert "--port" in lines and lines[lines.index("--port") + 1] == "8109"
     assert "--headless" in lines
     assert "--isolated" in lines
-    assert "--allowed-hosts" not in lines  # built-in default safely allows localhost + loopback IPs with ports
+    assert (
+        "--allowed-hosts" not in lines
+    )  # built-in default safely allows localhost + loopback IPs with ports


 @pytest.mark.parametrize(
@@ -139,7 +141,10 @@ def test_run_browser_mcp_origin_host_viewport_overrides_and_injection_rejection(
     )
     assert ok.returncode == 0, ok.stderr
     lines = ok.stdout.strip().splitlines()
-    assert lines[lines.index("--allowed-origins") + 1] == "https://[::1]:8443;http://127.0.0.1:8110"
+    assert (
+        lines[lines.index("--allowed-origins") + 1]
+        == "https://[::1]:8443;http://127.0.0.1:8110"
+    )
     assert lines[lines.index("--allowed-hosts") + 1] == "[::1]:8109,localhost:8109"
     assert lines[lines.index("--viewport-size") + 1] == "1280x800"

@@ -206,7 +211,10 @@ def test_run_browser_mcp_defensive_shell_protocol():
     assert "set -euo pipefail" in text
     assert "2>/dev/null" not in text
     assert os.access(LAUNCHER, os.X_OK)
-    assert "# Sibling Docs: mcp-browser-server/README.md | Decisions: mcp-browser-server/DECISIONS.md" in text
+    assert (
+        "# Sibling Docs: mcp-browser-server/README.md | Decisions: mcp-browser-server/DECISIONS.md"
+        in text
+    )


 def test_mcp_browser_service_unit_hardening():
@@ -233,7 +241,9 @@ def test_all_eight_harnesses_and_root_wire_browser_mcp():
     assert root_oc["permission"]["shell"]["git commit"] == "deny"

     oc_tpl = json.loads(
-        (REPO / "harnesses/cognitive-lead-opencode/opencode.json.template").read_text(encoding="utf-8")
+        (REPO / "harnesses/cognitive-lead-opencode/opencode.json.template").read_text(
+            encoding="utf-8"
+        )
     )
     assert oc_tpl["mcp"]["browser"]["url"] == "http://127.0.0.1:8109/mcp"
     assert oc_tpl["permission"]["browser_*"] == "allow"
@@ -241,37 +251,52 @@ def test_all_eight_harnesses_and_root_wire_browser_mcp():
     assert oc_tpl["permission"]["browser_browser_run_code_unsafe"] == "deny"

     agy_mcp = json.loads(
-        (REPO / "harnesses/cognitive-lead-agy/mcp_config.json").read_text(encoding="utf-8")
+        (REPO / "harnesses/cognitive-lead-agy/mcp_config.json").read_text(
+            encoding="utf-8"
+        )
     )
     assert agy_mcp["mcpServers"]["browser"]["serverUrl"] == "http://127.0.0.1:8109/mcp"
     agy_set = json.loads(
-        (REPO / "harnesses/cognitive-lead-agy/settings.json.template").read_text(encoding="utf-8")
+        (REPO / "harnesses/cognitive-lead-agy/settings.json.template").read_text(
+            encoding="utf-8"
+        )
     )
     assert "mcp(cognitive-lead_browser/*)" in agy_set["permissions"]["allow"]
-    assert "mcp(cognitive-lead_browser/browser_run_code_unsafe)" in agy_set["permissions"]["deny"]
+    assert (
+        "mcp(cognitive-lead_browser/browser_run_code_unsafe)"
+        in agy_set["permissions"]["deny"]
+    )

     cur_mcp = json.loads(
         (REPO / "harnesses/cognitive-lead-cursor/mcp.json").read_text(encoding="utf-8")
     )
     assert cur_mcp["mcpServers"]["browser"]["url"] == "http://127.0.0.1:8109/mcp"
     cur_perm = json.loads(
-        (REPO / "harnesses/cognitive-lead-cursor/cli-config.permissions.json").read_text(encoding="utf-8")
+        (
+            REPO / "harnesses/cognitive-lead-cursor/cli-config.permissions.json"
+        ).read_text(encoding="utf-8")
     )
     assert "Mcp(browser:*)" in cur_perm["permissions"]["allow"]
     assert "Mcp(browser:browser_run_code_unsafe)" in cur_perm["permissions"]["deny"]

-    grok_toml = (REPO / "harnesses/cognitive-lead-grok/config.toml.template").read_text(encoding="utf-8")
+    grok_toml = (REPO / "harnesses/cognitive-lead-grok/config.toml.template").read_text(
+        encoding="utf-8"
+    )
     assert "[mcp_servers.browser]" in grok_toml
     assert 'url = "http://127.0.0.1:8109/mcp"' in grok_toml

     gem_ext = json.loads(
-        (REPO / "harnesses/cognitive-lead-gemini/gemini-extension.json").read_text(encoding="utf-8")
+        (REPO / "harnesses/cognitive-lead-gemini/gemini-extension.json").read_text(
+            encoding="utf-8"
+        )
     )
     assert gem_ext["mcpServers"]["browser"]["httpUrl"] == "http://127.0.0.1:8109/mcp"
     assert "8 MCP servers" in gem_ext["description"]
     assert "27+1 skills" in gem_ext["description"]
     assert "mcp_browser_browser_run_code_unsafe" in gem_ext["excludeTools"]
-    gem_zac = (REPO / "harnesses/cognitive-lead-gemini/policies/zac.toml").read_text(encoding="utf-8")
+    gem_zac = (REPO / "harnesses/cognitive-lead-gemini/policies/zac.toml").read_text(
+        encoding="utf-8"
+    )
     assert 'toolName = "mcp_browser_browser_run_code_unsafe"' in gem_zac

     claude_mcp = json.loads(
@@ -279,7 +304,9 @@ def test_all_eight_harnesses_and_root_wire_browser_mcp():
     )
     assert claude_mcp["mcpServers"]["browser"]["url"] == "http://127.0.0.1:8109/mcp"

-    codex_toml = (REPO / "harnesses/cognitive-lead-codex/config.toml.template").read_text(encoding="utf-8")
+    codex_toml = (
+        REPO / "harnesses/cognitive-lead-codex/config.toml.template"
+    ).read_text(encoding="utf-8")
     assert "[mcp_servers.browser]" in codex_toml
     assert 'url = "http://127.0.0.1:8109/mcp"' in codex_toml

@@ -300,12 +327,17 @@ def test_all_eight_harnesses_and_root_wire_browser_mcp():
         assert "openchamber" not in path.read_text(encoding="utf-8").lower(), path

     # Brain profiles stay zero-MCP
-    agy_brain = (REPO / "harnesses/cognitive-lead-agy/agents/cognitive-brain.md").read_text(encoding="utf-8")
+    agy_brain = (
+        REPO / "harnesses/cognitive-lead-agy/agents/cognitive-brain.md"
+    ).read_text(encoding="utf-8")
     assert "inheritMcp: false" in agy_brain
     gem_brain = json.loads(
-        (REPO / "harnesses/cognitive-lead-gemini/settings.brain.json").read_text(encoding="utf-8")
+        (REPO / "harnesses/cognitive-lead-gemini/settings.brain.json").read_text(
+            encoding="utf-8"
+        )
     )
-    assert gem_brain["tools"]["mcp"] == []
+    assert "mcp" not in gem_brain["tools"]
+    assert gem_brain["mcp"]["allowed"] == []


 def test_browser_qa_skill_and_docs_grounded_in_real_tools():
@@ -357,7 +389,8 @@ def test_live_loopback_mcp_handshake_and_skill_tool_parity():
             with urllib.request.urlopen(req, timeout=10) as resp:
                 return (
                     resp.status,
-                    resp.headers.get("Mcp-Session-Id") or resp.headers.get("mcp-session-id"),
+                    resp.headers.get("Mcp-Session-Id")
+                    or resp.headers.get("mcp-session-id"),
                     resp.read().decode("utf-8"),
                 )

@@ -406,7 +439,11 @@ def test_live_loopback_mcp_handshake_and_skill_tool_parity():

         # Verify exact 1:1 parity: zero unknown tools AND zero omitted real tools.
         for doc_path in (SKILL_FILE, README_FILE):
-            cited = set(re.findall(r"`(browser_[a-z0-9_]+)`", doc_path.read_text(encoding="utf-8")))
+            cited = set(
+                re.findall(
+                    r"`(browser_[a-z0-9_]+)`", doc_path.read_text(encoding="utf-8")
+                )
+            )
             assert cited == real_tools, (
                 f"{doc_path.name} tool mismatch: unknown={sorted(cited - real_tools)}, "
                 f"omitted={sorted(real_tools - cited)}"
@@ -424,12 +461,18 @@ def test_llm_txt_provisions_browser_server_before_starting_service_and_cursor_do
     llm = (REPO / "LLM.txt").read_text(encoding="utf-8")
     copy_idx = llm.find("mcp-browser-server")
     npm_idx = llm.find("npm install --no-package-lock")
-    enable_idx = llm.find("for s in lint context memory brain telegram planner browser; do")
+    enable_idx = llm.find(
+        "for s in lint context memory brain telegram planner browser; do"
+    )
     assert copy_idx != -1, "LLM.txt missing mcp-browser-server copy step"
     assert npm_idx != -1, "LLM.txt missing npm install --no-package-lock step"
     assert enable_idx != -1, "LLM.txt missing browser in systemd enable loop"
-    assert copy_idx < enable_idx, "LLM.txt must copy mcp-browser-server before enabling mcp-browser.service"
-    assert npm_idx < enable_idx, "LLM.txt must run npm install before enabling mcp-browser.service"
+    assert copy_idx < enable_idx, (
+        "LLM.txt must copy mcp-browser-server before enabling mcp-browser.service"
+    )
+    assert npm_idx < enable_idx, (
+        "LLM.txt must run npm install before enabling mcp-browser.service"
+    )

     cursor_doc = (REPO / "docs/cursor.md").read_text(encoding="utf-8")
     assert "all 8 daemons" in cursor_doc
@@ -534,7 +577,9 @@ def test_launcher_rejects_invalid_portability_env_vars_with_exit_2(
         env=_sanitized_env(**{env_key: bad_val}),
         check=False,
     )
-    assert res.returncode == 2, f"{env_key}={bad_val!r}: rc={res.returncode}, stderr={res.stderr}"
+    assert res.returncode == 2, (
+        f"{env_key}={bad_val!r}: rc={res.returncode}, stderr={res.stderr}"
+    )
     assert res.stderr.strip() != ""


@@ -567,7 +612,9 @@ def test_launcher_rejects_missing_or_non_executable_paths_with_exit_1(tmp_path:
             env=_sanitized_env(MCP_BROWSER_BIN=str(stub), **{env_key: bad_path}),
             check=False,
         )
-        assert res.returncode == 1, f"{env_key}={bad_path!r}: rc={res.returncode}, stderr={res.stderr}"
+        assert res.returncode == 1, (
+            f"{env_key}={bad_path!r}: rc={res.returncode}, stderr={res.stderr}"
+        )
         assert res.stderr.strip() != ""


@@ -586,7 +633,9 @@ def test_launcher_resolves_node_via_node_dir_and_nvm_fallback(tmp_path: Path):
         ["bash", str(LAUNCHER)],
         capture_output=True,
         text=True,
-        env=_sanitized_env(MCP_BROWSER_BIN=str(stub), MCP_BROWSER_NODE_DIR=str(explicit_bin)),
+        env=_sanitized_env(
+            MCP_BROWSER_BIN=str(stub), MCP_BROWSER_NODE_DIR=str(explicit_bin)
+        ),
         check=False,
     )
     assert res1.returncode == 0, res1.stderr
@@ -613,7 +662,9 @@ def test_launcher_resolves_node_via_node_dir_and_nvm_fallback(tmp_path: Path):
     node_free_dir = tmp_path / "no-node-path"
     node_free_dir.mkdir()
     for tool in ("bash", "dirname", "cd", "sort", "printf", "python3"):
-        found = subprocess.run(["which", tool], capture_output=True, text=True, check=False).stdout.strip()
+        found = subprocess.run(
+            ["which", tool], capture_output=True, text=True, check=False
+        ).stdout.strip()
         if found and Path(found).is_file():
             target = node_free_dir / tool
             if not target.exists():
```
<!-- END_GIT_DIFF -->

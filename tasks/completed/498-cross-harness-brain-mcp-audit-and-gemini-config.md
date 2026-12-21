# Task 498: Cross-harness Brain MCP audit and Gemini config

**File:** `tasks/completed/498-cross-harness-brain-mcp-audit-and-gemini-config.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-21T20:47:17Z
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
- [ ] `docs/antigravity.md` declaration audit reflects `agy 1.6.1` and is derived from a fresh live probe, not from assumptions. (Deferred at PO closure: agy 1.6.1 quota-blocked on 2026-12-21, ~42h52m reset; re-run probe after reset.)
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
PO closure approved in chat: "Approved for closure".

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `81f640000be773916b2dad1c4d1eb38c951f5461`
<!-- END_GIT_DIFF -->

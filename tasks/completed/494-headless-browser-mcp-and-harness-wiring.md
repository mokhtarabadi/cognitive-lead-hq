# Task 494: Headless browser MCP server and cross-harness wiring

**File:** `tasks/completed/494-headless-browser-mcp-and-harness-wiring.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-19T22:15:32Z
**Submitted:** 2026-12-19T21:23:26Z
**Started:** 2026-12-19T21:18:04Z
**Estimate:** 5h
**Deadline:** 2026-12-20

## Goal

Integrate Microsoft `@playwright/mcp` (`v0.0.88`, pinned) as HQ's 8th shared loopback Streamable HTTP MCP singleton (`http://127.0.0.1:8109/mcp`) with a hardened DSP launcher (`mcp-browser-server/run-browser-mcp.sh`), `services/mcp-browser.service`, living docs, a fresh `skill-templates/browser-qa/SKILL.md` authored strictly from real installed package and official web verification, full 8-harness wiring (keeping all Brain profiles zero-MCP), and prompt bump `9.103.0 -> 9.104.0`.

## Blueprint Reference

Brainstorm: required — Option O1 selected, tradeoffs T1-T3; O2 (pinchtab) rejected for stdio bridge and scraping defaults; O3 (chrome-devtools-mcp) rejected for stdio-only default requiring custom HTTP proxy; O4 (lightpanda/agent-browser) rejected for missing full Chromium CSS/Canvas/screenshot fidelity and CLI-first stdio model.

- O1 (selected): Pinned Microsoft `@playwright/mcp@0.0.88` over native Streamable HTTP on `http://127.0.0.1:8109/mcp` (`--headless --isolated`) with YAML accessibility snapshots (`browser_snapshot`), console/network inspection, optional screenshots, fresh `browser-qa` skill, and 8-harness wiring.
- T1: Chromium memory footprint (~200-500 MB active) bounded via systemd `MemoryMax=1536M` and `TasksMax=256`.
- T2: Host provisioning (`~/.config/` + Playwright Chromium binary + systemd enable/start) deferred until explicit post-closure T2 Manager order; workspace build and live MCP `tools/list` verification run safely inside `/home/mohammad/cognitive-lead-hq`.
- T3: Local-first browser QA (`:8109`) stays strictly separate from `blowsh` (`:8107`) public-internet search/crawl so SSRF boundaries remain intact.

## Phase 1: Real `@playwright/mcp@0.0.88` Inspection, `mcp-browser-server/`, Service Unit & TDD Tests

- [x] Step 1.1: Create `mcp-browser-server/.gitignore` and `mcp-browser-server/package.json` (pinned `@playwright/mcp@0.0.88`).
- [x] Step 1.2: Install locally (`PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1`, workspace npm cache cleaned), inspect `package.json`, `README.md`, `--help`, live loopback `initialize` + `tools/list`, and live official docs; record verified facts in `## Execution Log & Reasoning`.
- [x] Step 1.3: Write red-first TDD suite `tests/test_browser_mcp.py` (4-category + live loopback MCP handshake + skill tool-name parity).
- [x] Step 1.4: Implement `mcp-browser-server/run-browser-mcp.sh` (`chmod +x`, DSP `set -euo pipefail`) and `services/mcp-browser.service`.
- [x] Step 1.5: Create `mcp-browser-server/README.md` and `mcp-browser-server/DECISIONS.md` (`ADR-001`), and update `services/README.md`, `services/DECISIONS.md`, and `docs/architecture.md`.

## Phase 2: Fresh `skill-templates/browser-qa/SKILL.md`, `testing-verification` & `agents/cognitive-executor.md`

- [x] Step 2.1: Create `skill-templates/browser-qa/SKILL.md` (< 23 KB) strictly from verified `tools/list` output and official docs.
- [x] Step 2.2: Add `browser-qa` pointer to `skill-templates/testing-verification/SKILL.md`.
- [x] Step 2.3: Update `agents/cognitive-executor.md` (`All 7 MCP servers` -> `All 8 MCP servers`, add `browser`).

## Phase 3: Wire All 8 Harnesses, Root `opencode.json` & Builder Banners

- [x] Step 3.1: Update root `opencode.json` and `harnesses/cognitive-lead-opencode/opencode.json.template`.
- [x] Step 3.2: Update `agy`, `cursor`, `grok`, and `gemini` harness configs, permission templates, and rules/GEMINI.md.
- [x] Step 3.3: Update scaffold harnesses (`claude`, `codex`, `muse`).
- [x] Step 3.4: Update `scripts/build_antigravity_plugin.py` Hands banners (`BANNER`, `CURSOR_BANNER`, `GROK_BANNER`, `GEMINI_BANNER`) while keeping all Brain profiles zero-MCP.
- [x] Step 3.5: Update any hardcoded MCP/skill counts in `tests/test_tool_catalog_truth.py` and `tests/test_brain_harness_agents.py` (none needed; both suites passed unchanged).

## Phase 4: System Prompt `9.104.0`, Rebuild, Full Verification & Atomic QA Transition

- [x] Step 4.1: Add `browser-qa` entry to `prompts/fragments/07-agent_skills_registry.md`.
- [x] Step 4.2: Bump `prompts/fragments/01-system_version.md` `9.103.0` -> `9.104.0`.
- [x] Step 4.3: Update version pins in `tests/test_prompt_sync.py` to `9.104.0`.
- [x] Step 4.4: Rebuild prompts (`--mode automatic`, `--mode manual`, `--stages`), rebuild all 8 harnesses, and run full verification gates.
- [x] Step 4.5: Update `CHANGELOG.md` via Parse-Then-Append.
- [x] Step 4.6: Verify zero `node_modules/` tracking, check AC/DoD boxes, run `lint_task_file`, and execute `custom_context_qa_transition`.

## Phase 5: Project Documentation, LLM.txt, Config Parity & Memory Audit

- [x] Step 1: Red-first tests in `tests/test_browser_mcp.py` for Option `D1` (`"mcp" not in root_oc`), `"27+1 skills"`, and `zac.toml` deny rule.
- [x] Step 2: Restored V2 Repo-to-Global Split in `opencode.json` (removed `mcp` block) and updated `gemini-extension.json` to `27+1 skills`.
- [x] Step 3: Updated root `README.md` (8 MCPs `:8101–:8109`, Web Shell row, `mcp-browser-server/`, `mcp-context-server` 16 tools, `27`/`28` skills including `browser-qa`).
- [x] Step 4: Updated root `LLM.txt` (`27 skills`, `8 MCP servers`, `browser` on `:8109` + `browser_run_code_unsafe` denies, `9.104.0`, Step 7.5/7.11/10 checklists).
- [x] Step 5: Updated `docs/{services,cursor,gemini-cli,antigravity,grok,README}.md`, `brain-viewer/README.md` (`?v=13`), and `tests/test_zed_acp.py` skill-count needles (`26/27 -> 27/28`).
- [x] Step 6: Updated `.opencode/memory/` via `store_memory` (`global-install-upgrade`, `codemode-policy`, `opencode_openchamber_versions_2026_11_02`, new `mcp-browser-server-policy`, new `code-search-ast-graph-runtime`) and ran `rebuild_memory_index` (`41 memories indexed`).
- [x] Step 7: Verified all test suites, zero task-number leaks, `AGENTS.md` untouched, updated `CHANGELOG.md`, linted, and re-injected diff.

## Local TODOs

- [x] Step 0.1 & 0.2: Created, scheduled, and claimed Task 494.
- [x] Record stack-skill fallback note in Execution Log.
- [x] Verify `mcp-browser-server/node_modules/` is gitignored and never staged.
- [x] Run red-first tests before writing launcher/service code.
- [x] Verify live loopback MCP handshake + exact tool-name parity against `SKILL.md` and `README.md`.

## Acceptance Criteria

- [x] `mcp-browser-server/package.json` pins `@playwright/mcp` to `0.0.88`, `.gitignore` excludes `node_modules/`/`package-lock.json`/`.npm-cache/`, and `git check-ignore -v mcp-browser-server/node_modules` exits `0`.
- [x] `mcp-browser-server/run-browser-mcp.sh` is executable, uses `set -euo pipefail`, has zero `2>/dev/null`, validates loopback host/port/overrides strictly, uses only verified CLI flags from `--help`, and supports `--dry-run`.
- [x] `services/mcp-browser.service` sets `MemoryMax=1536M`, `TasksMax=256`, `Restart=always`, `TZ=UTC`, loopback `run-browser-mcp.sh` `ExecStart`, and zero secrets.
- [x] `mcp-browser-server/README.md`, `mcp-browser-server/DECISIONS.md` (`ADR-001`), `services/README.md`, `services/DECISIONS.md`, and `docs/architecture.md` document `browser` (`:8109`) cleanly and separately from `blowsh` (`:8107`).
- [x] `skill-templates/browser-qa/SKILL.md` (< 23 KB) references ONLY real verified `tools/list` tools from `@playwright/mcp@0.0.88`, and `skill-templates/testing-verification/SKILL.md` points to `browser-qa`.
- [x] `agents/cognitive-executor.md`, root `opencode.json`, all 8 harnesses, and `scripts/build_antigravity_plugin.py` banners wire `browser` (`http://127.0.0.1:8109/mcp`) while keeping all Brain profiles zero-MCP, `cognitive-discovery` `custom_context_*`-only, zero `openchamber_*` leaks, and all ZAC denies intact.
- [x] Prompt version bumped `9.103.0` -> `9.104.0`, `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `agy plugin validate --strict harnesses/cognitive-lead-agy`, and `scripts/check_docs_sync.py` all exit `0`.
- [x] `tests/test_browser_mcp.py`, `tests/test_brain_harness_agents.py`, `tests/test_tool_catalog_truth.py`, `tests/test_stage_prompts.py`, and `tests/test_prompt_sync.py` (excluding pre-existing untouched `test_prompt_composer_defaults_to_manual_prompt`) all pass.
- [x] Phase 5: Repo `opencode.json` restores V2 split (no `mcp` block), `README.md`, `LLM.txt`, `docs/*`, `brain-viewer/README.md`, and `.opencode/memory/` shards + regenerated `index.md` are synced with zero task numbers in prose docs and `AGENTS.md` untouched.

## Verification Evidence

- **Red-first run:** `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_browser_mcp.py -q --no-header` -> `21 failed in 9.09s`, exit `1`.
- **Launcher dry-run:** `bash mcp-browser-server/run-browser-mcp.sh --dry-run` -> prints `playwright-mcp --host 127.0.0.1 --port 8109 --headless --isolated`, exit `0`.
- **Prompt & harness rebuild/sync gates:**
  - `python3 scripts/prompt-build/assemble_system_prompt.py --check` -> `check: full prompt, manual prompt and 8 stage artifacts are current`, exit `0`.
  - `python3 scripts/build_antigravity_plugin.py --check` -> `plugin (all): in sync (248 generated files, 8 harnesses)`, exit `0`.
  - `agy plugin validate --strict harnesses/cognitive-lead-agy` -> `skills 27 · agents 3 · rules 1 · hooks 1 · mcpServers 8` (`Validation passed`), exit `0`.
  - `python3 scripts/check_docs_sync.py` -> `docs-sync: OK`, exit `0`.
- **Green pytest suites:**
  - `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_browser_mcp.py -q --no-header` -> `21 passed in 2.05s`, exit `0` (includes live loopback Streamable HTTP `initialize` -> `tools/list` and exact `SKILL.md`/`README.md` tool-name parity).
  - `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_brain_harness_agents.py tests/test_tool_catalog_truth.py tests/test_stage_prompts.py -q --no-header` -> `56 passed in 6.60s`, exit `0`.
  - `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_prompt_sync.py -k "not test_prompt_composer_defaults_to_manual_prompt" -q --no-header` -> `89 passed, 1 deselected in 0.89s`, exit `0`.
- **Ignore check:** `git check-ignore -v mcp-browser-server/node_modules` -> `mcp-browser-server/.gitignore:1:node_modules/`, exit `0`.
- **QA Round 1 Hotfix (V1–V4):**
  - Red-first run: `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_browser_mcp.py -q --no-header` -> `3 failed, 21 passed in 2.11s` (failed on wildcard `*`, `node >=18`, and missing `browser_run_code_unsafe` deny).
  - Green `tests/test_browser_mcp.py`: `24 passed in 1.93s`, exit `0` (live loopback handshake + exact 1:1 `cited == real_tools` parity across `SKILL.md` and `README.md`).
  - Green `tests/test_brain_harness_agents.py tests/test_tool_catalog_truth.py tests/test_stage_prompts.py`: `56 passed in 6.28s`, exit `0`.
  - Green `tests/test_prompt_sync.py -k "not test_prompt_composer_defaults_to_manual_prompt"`: `89 passed, 1 deselected in 0.58s`, exit `0`.
  - `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `agy plugin validate --strict harnesses/cognitive-lead-agy` (`skills 27 · mcpServers 8`), `scripts/check_docs_sync.py` (`docs-sync: OK`), and `git check-ignore -v mcp-browser-server/node_modules` all exit `0`.
- **Phase 5 (Docs, LLM.txt, Config Parity & Memory Audit):**
  - Red-first run: `tests/test_browser_mcp.py` -> `1 failed, 23 passed in 2.26s` (`AssertionError: assert 'mcp' not in root_oc`).
  - Green `tests/test_browser_mcp.py`: `24 passed in 2.02s`, exit `0`.
  - Green `tests/test_zed_acp.py tests/test_tool_catalog_truth.py tests/test_skill_registry.py tests/test_brain_harness_agents.py tests/test_stage_prompts.py`: `87 passed in 17.19s`, exit `0`.
  - Green `tests/test_prompt_sync.py -k "not test_prompt_composer_defaults_to_manual_prompt"`: `89 passed, 1 deselected in 0.57s`, exit `0`.
  - `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `agy plugin validate --strict harnesses/cognitive-lead-agy` (`skills 27 · agents 3 · rules 1 · hooks 1 · mcpServers 8`), and `scripts/check_docs_sync.py` (`docs-sync: OK`) all exit `0`.
  - `wc -c AGENTS.md` -> `19186` bytes (`< 32768`).
  - Task-number leak grep -> `ZERO_TASK_NUMBER_LEAKS`.
  - `rebuild_memory_index` -> `Memory index built: 41 memories indexed`.
- **QA Round 2 Hotfix (V5–V7):**
  - Red-first run: `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_browser_mcp.py -q --no-header` -> `1 failed, 24 passed in 2.37s` (`copy_idx < enable_idx` failed before provisioning block moved ahead of enable loop).
  - Green `tests/test_browser_mcp.py`: `25 passed in 2.24s`, exit `0`.
  - Green `tests/test_zed_acp.py tests/test_tool_catalog_truth.py tests/test_skill_registry.py tests/test_brain_harness_agents.py tests/test_stage_prompts.py`: `87 passed in 16.60s`, exit `0`.
  - Green `tests/test_prompt_sync.py -k "not test_prompt_composer_defaults_to_manual_prompt"`: `89 passed, 1 deselected in 0.79s`, exit `0`.
  - `python3 scripts/check_docs_sync.py` -> `docs-sync: OK`, exit `0`.
  - Verified single provisioning block in `LLM.txt` at line `536`.

## Definition of Done

- [x] Workspace-only edits inside `/home/mohammad/cognitive-lead-hq` (zero `~/.config/` writes, zero `systemctl --user` runs, zero `~/.cache/ms-playwright` downloads).
- [x] Red-first test output and fresh green verification outputs with exit codes recorded.
- [x] `CHANGELOG.md` updated via Parse-Then-Append.
- [x] `lint_task_file` passes and `custom_context_qa_transition` moves the task to `tasks/qa/` with empty `git diff --name-only`.

## Risk & Rollback

- **Risk:** Hallucinated CLI flags or MCP tool names in launcher/docs/skill would break runtime startup or agent calls.
  - **Mitigation:** Step 1.2 extracts real `bin`, `--help`, and live `tools/list` schema before authoring code/docs; `test_live_loopback_mcp_handshake_and_skill_tool_parity` enforces exact parity.
- **Risk:** Adding an 8th MCP server could break Brain zero-MCP isolation or drift harness manifests.
  - **Mitigation:** Keep Brain frontmatters untouched, regenerate all 8 harnesses via `scripts/build_antigravity_plugin.py`, and run `test_brain_harness_agents.py` + `agy plugin validate --strict`.
- **Rollback:** Revert Task 494 modified/added files via git history and remove untracked `mcp-browser-server/node_modules/`. No global installs or live services were modified.

## Execution Log & Reasoning

- Stack skill skip: root=/home/mohammad/cognitive-lead-hq; markers=[package.json, bash wrapper, systemd unit, pytest, harness json/toml/md]; matched=[]; reason=MCP server wrapper and cross-harness orchestration task governed by global workflow skills.
- **Step 1.2 Verified Ground Truth (`@playwright/mcp@0.0.88`):**
  - `node_modules/.bin/playwright-mcp` -> `../@playwright/mcp/cli.js` (also `playwright`, `playwright-core`; `engines.node >=20`, deps `playwright`/`playwright-core` `1.67.0-alpha-2026-12-17`).
  - `git check-ignore -v mcp-browser-server/node_modules` -> `mcp-browser-server/.gitignore:1:node_modules/` (exit `0`).
  - Verified `--help` flags used by launcher: `--host`, `--port`, `--headless`, `--isolated`, optional `--allowed-hosts` (comma-separated), `--allowed-origins` (semicolon-separated), `--viewport-size` (`WxH`).
  - **Live probe finding:** passing `--allowed-hosts localhost,127.0.0.1` returned HTTP `403 Forbidden` because Host header includes port; omitting `--allowed-hosts` uses the safe built-in default (localhost, loopback IPs, and `--host`) and returned HTTP `200`, `session: true`, `serverInfo: {"name": "Playwright", "version": "1.67.0-alpha-2026-12-17"}`, `protocolVersion: "2025-03-26"`.
  - **Verified `tools/list` (25 tools):** `browser_close`, `browser_resize`, `browser_console_messages` (req: `level`), `browser_handle_dialog`, `browser_emulate_media`, `browser_evaluate`, `browser_file_upload`, `browser_drop`, `browser_find`, `browser_fill_form`, `browser_press_key`, `browser_type` (req: `target`, `text`), `browser_navigate` (req: `url`), `browser_navigate_back`, `browser_network_requests` (req: `static`), `browser_network_request` (req: `index`), `browser_run_code_unsafe` (RCE-equivalent — forbid in normal QA), `browser_take_screenshot` (req: `scale`), `browser_snapshot`, `browser_click` (req: `target`), `browser_drag`, `browser_hover`, `browser_select_option`, `browser_tabs`, `browser_wait_for`.
- **QA Round 1 Hotfix (V1–V4):** Confirmed `@playwright/mcp@0.0.88` `--help` exposes NO CLI flag to disable or block `browser_run_code_unsafe` (`--caps` only adds optional `vision, pdf, devtools`). Applied defense-in-depth permission denies across `opencode.json`, `harnesses/cognitive-lead-opencode/opencode.json.template`, `harnesses/cognitive-lead-agy/settings.json.template`, `harnesses/cognitive-lead-cursor/cli-config.permissions.json`, `harnesses/cognitive-lead-gemini/gemini-extension.json`, and `harnesses/cognitive-lead-gemini/policies/zac.toml`. Hardened `MCP_BROWSER_ALLOWED_HOSTS` (rejects `*`, leading `-`, empty items) and `MCP_BROWSER_ALLOWED_ORIGINS` (requires `http://`/`https://`, rejects `file://`, empty segments, leading `-`, whitespace/metacharacters). Aligned `mcp-browser-server/package.json` `engines.node` to `>=20`. Added unsupported-flag, missing-binary, early-exit, skip-if-uninstalled, and exact 1:1 tool-parity assertions in `tests/test_browser_mcp.py`.
- **Phase 5 (Docs, LLM.txt, Config Parity & Memory Audit):** Restored V2 Repo-to-Global Split in `opencode.json` (Option D1: permissions only, no `mcp` block). Updated `gemini-extension.json` to `27+1 skills`, synced `README.md`, `LLM.txt` (`9.104.0`, 8 MCPs, 27/28 skills), `docs/{services,cursor,gemini-cli,antigravity,grok,README}.md`, `brain-viewer/README.md` (`?v=13`), and `.opencode/memory/` (3 updated + 2 new shards + rebuilt `index.md`). Also updated `tests/test_zed_acp.py` skill-count needles from `26`/`27` to `27`/`28` and `26 HQ` -> `27 HQ`.
- **QA Round 2 Hotfix (V5–V7):** Added `mcp-browser-server` copy/install + Chromium install block in `LLM.txt` Step 7.5 (line 536, strictly before `for s in lint context memory brain telegram planner browser; do`) and updated unit comment `7 -> 8`. Updated `docs/cursor.md:11` from `all 7 daemons` to `all 8 daemons`. Added red-first regression test `test_llm_txt_provisions_browser_server_before_starting_service_and_cursor_doc_lists_8` in `tests/test_browser_mcp.py`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `35be805d75e4530da6531ef55de0c5db163fe503`
<!-- END_GIT_DIFF -->

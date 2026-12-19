# Task 494: Headless browser MCP server and cross-harness wiring

**File:** `tasks/qa/494-headless-browser-mcp-and-harness-wiring.md`
**Source:** manager
**Type:** feature
**Status:** in-progress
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
```diff
diff --git a/.opencode/memory/architecture/code-search-ast-graph-runtime.md b/.opencode/memory/architecture/code-search-ast-graph-runtime.md
new file mode 100644
index 0000000..4da83e5
--- /dev/null
+++ b/.opencode/memory/architecture/code-search-ast-graph-runtime.md
@@ -0,0 +1,10 @@
+---
+tags: [architecture, mcp, code-search, ast, graph]
+---
+
+# Code Search AST and Knowledge Graph Runtime (`mcp-context-server`, :8102)
+
+`mcp-context-server` exposes 16 MCP tools on `http://127.0.0.1:8102/mcp` combining deterministic schema-3 AST/regex knowledge graphs (`graph.py`, `signatures.py`, lazy tree-sitter grammars for Python, JS/TS incl. `.mts`/`.cts`, Go, Java, Rust, Kotlin) with hybrid semantic reranking in `server.py` (`fastembed` `BAAI/bge-small-en-v1.5` 384-d + `vector.rrf_fuse(k=60)` over top-30 lexical candidates). Chroma helpers remain optional in `vector.py`.
+
+- **Non-comment seed priority:** `_comment_node_ids(data)` identifies display-only comment nodes via explicit `kind == "comment"` plus legacy schema-3 fallback (`contains[INFERRED]` only). `_rank_graph_nodes` weights real `sym:` (6) > `file:` (4) > `sec:` (2) > `comment` (1), pinning exact non-comment matches ahead of exact comment matches and RRF-only hits. Exact printed comment IDs still win over 1-token filename overlap; comment-only queries fall back cleanly.
+- **Discovery order:** load `code-search`, check `graph_stats` (`STALE`/`truncated`), build/query the graph (`bfs`/`dfs`/`explain_node`/`shortest_path`/`god_nodes`), extract AST signatures, and slice only narrowed `#Lstart-end` ranges.
\ No newline at end of file
diff --git a/.opencode/memory/architecture/mcp-browser-server-policy.md b/.opencode/memory/architecture/mcp-browser-server-policy.md
new file mode 100644
index 0000000..ef03794
--- /dev/null
+++ b/.opencode/memory/architecture/mcp-browser-server-policy.md
@@ -0,0 +1,13 @@
+---
+tags: [architecture, mcp, browser, playwright, security]
+---
+
+# Headless Browser MCP Server Policy (`mcp-browser-server`, :8109)
+
+Local web UI verification uses pinned Microsoft `@playwright/mcp@0.0.88` (`engines.node >=20`, binary `node_modules/.bin/playwright-mcp`) wrapped by `mcp-browser-server/run-browser-mcp.sh` and `services/mcp-browser.service` on loopback Streamable HTTP `http://127.0.0.1:8109/mcp` (`--headless --isolated`, `MemoryMax=1536M`, `TasksMax=256`, `TZ=UTC`, zero secrets).
+
+- **Boundary:** strictly separate from `blowsh` (`http://127.0.0.1:8107/mcp`), which handles SSRF-guarded public internet search/fetch/crawl.
+- **Host header quirk:** omit `--allowed-hosts` by default because `@playwright/mcp@0.0.88` matches `Host` including port when overridden and rejects `127.0.0.1:<port>` with HTTP `403`, whereas the built-in default safely allows `localhost`, loopback IPs, and `--host`.
+- **Launcher validation:** `HOSTS_RE` requires explicit comma-separated `host[:port]` (rejects wildcard `*`, leading `-`, empty items); `ORIGIN_RE` requires explicit semicolon-separated `http://` or `https://` origins (rejects `file://`, leading `-`, empty segments, whitespace, shell metacharacters).
+- **RCE-equivalent tool guard:** upstream ships no CLI flag to remove `browser_run_code_unsafe`, so defense-in-depth denies it at the harness permission layer (`opencode.json`, `opencode.json.template`, `agy/settings.json.template`, `cursor/cli-config.permissions.json`, `gemini-extension.json`, `policies/zac.toml`).
+- **Git hygiene:** `mcp-browser-server/node_modules/`, `package-lock.json`, and `.npm-cache/` stay gitignored and are never staged.
\ No newline at end of file
diff --git a/.opencode/memory/index.md b/.opencode/memory/index.md
index 5a62571..49466fc 100644
--- a/.opencode/memory/index.md
+++ b/.opencode/memory/index.md
@@ -5,6 +5,8 @@
 | Namespace | Key | Summary | Tags |
 | :--- | :--- | :--- | :--- |
 | architecture | brain-raw-output-completeness | Brain raw output must be persisted before triage and remain available to Hands in full. | architecture, brain, output-contracts, reliability |
+| architecture | code-search-ast-graph-runtime | # Code Search AST and Knowledge Graph Runtime (`mcp-context-server`, :8102) | architecture, mcp, code-search, ast, graph |
+| architecture | mcp-browser-server-policy | # Headless Browser MCP Server Policy (`mcp-browser-server`, :8109) | architecture, mcp, browser, playwright, security |
 | architecture | mcp-tool-output-addressing | # MCP tool output and input strings address the calling agent | mcp, tool-output, agent-facing, conventions |
 | architecture | responses_api_best_practice_audit_2026_10_21 | # Responses API best-practice audit (2026-10-21) — Brain Bridge |  |
 | architecture | responses_api_provider_diagnostics | # Responses-API servers must surface provider diagnostics |  |
@@ -16,7 +18,7 @@
 | opencode_config | brain-deepseek-fixes-2026-11-22 | # Brain DeepSeek hardening (2026-11-22) |  |
 | opencode_config | brain-model-routing-2026-11-22 | # Brain on zen-bridge chat mount with DeepSeek V4.1 Flash (Manager order 2026-11-22) |  |
 | opencode_config | global-skills-copy-excludes-docs | # Global skills copy must exclude DECISIONS.md and README.md | skills, opencode |
-| opencode_config | opencode_openchamber_versions_2026_11_02 | # OpenCode / OpenChamber versions — verified 2026-11-29 (refreshed 2026-12-12) |  |
+| opencode_config | opencode_openchamber_versions_2026_11_02 | # OpenCode / OpenChamber versions — verified 2026-11-29 (refreshed 2026-12-19) | opencode, versions, harnesses, browser-mcp |
 | opencode_config | plugin_policy_magic_compact_2026_10_02 | # OpenCode plugin policy — Smart Compact (updated 2026-12-08) |  |
 | opencode_config | skill-sources-multiple-roots | # Skills load from ONE writable global root | skills, opencode |
 | opencode_config | smart_compact_verified_2026_10_13 | # Smart Compact v0.4.0 verified (refreshed 2026-12-08) |  |
@@ -35,7 +37,7 @@
 | telegram-sync | topic-scoped-sync-workflow | # Telegram Sync Workflow Constraints (Cognitive Lead HQ) |  |
 | workflows | approval_gates_use_question_tool | # Approval gates must use the question tool (Manager standing rule 2026-09-27) |  |
 | workflows | brain_turn_mode_line | # Brain calls MUST carry a mode line (Manager order 2026-10-16) |  |
-| workflows | codemode-policy | # Code Mode policy (OpenCode v2, 2026-10-29) |  |
+| workflows | codemode-policy | # Code Mode policy (OpenCode v2, 2026-10-29) | workflows, opencode, codemode, mcp |
 | workflows | free-model-context-window-workflow | # Free-model context-window workflow (verified 2026-10-21) |  |
 | workflows | global-install-upgrade | # Global Install Upgrade Workflow (All 5 Harnesses) | workflows, global-install, harnesses, opencode, antigravity, cursor, grok, gemini |
 | workflows | no_task_for_global_upgrade | Global install **syncs** run WITHOUT a task file: Manager order 2026-09-14 — execute `workflows/global-install-upgrad... |  |
diff --git a/.opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md b/.opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md
index 03120a4..01981b0 100644
--- a/.opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md
+++ b/.opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md
@@ -1,17 +1,17 @@
 ---
 status: active
-tags: []
+tags: [opencode, versions, harnesses, browser-mcp]
 ---

-# OpenCode / OpenChamber versions — verified 2026-11-29 (refreshed 2026-12-12)
+# OpenCode / OpenChamber versions — verified 2026-11-29 (refreshed 2026-12-19)

-Refresh 2026-12-12: OpenCode v2.4.5 (`~/.opencode/bin/opencode`), Antigravity `agy 1.5.30` (`~/.local/bin/agy`), Grok Build `grok 1.0.106` (`~/.local/bin/grok`); 4 approved plugins (`opencode-smart-compact`, `opencode-goal-plugin`, `opencode-todolist`, `opencode-antigravity-auth@2.1.2`); global `~/.config/opencode/` holds `system-prompt.md` and `system-prompt.manual.md` with stage artifacts under `build/stage-prompts/`. OpenChamber (`@openchamber/web`) REMOVED/uninstalled 2026-12-12 (Manager-approved); `web-shell.service` DISABLED 2026-12-12 (repo scripts retained). Zed + ACP is now the target Hands workspace.
+Refresh 2026-12-12: OpenCode v2.4.5 (`~/.opencode/bin/opencode`), Antigravity `agy 1.5.30` (`~/.local/bin/agy`), Grok Build `grok 1.0.106` (`~/.local/bin/grok`); approved plugins (`opencode-smart-compact`, `opencode-goal-plugin`, `opencode-todolist`, `opencode-antigravity-auth@2.1.2`); global `~/.config/opencode/` holds `system-prompt.md` and `system-prompt.manual.md` with stage artifacts under `build/stage-prompts/`. OpenChamber (`@openchamber/web`) REMOVED/uninstalled 2026-12-12 (Manager-approved). Zed + ACP is the target Hands workspace.

 - OpenCode **v2.4.5** — binary at `~/.opencode/bin/opencode`, first on PATH, with the `opencode2` exec shim beside it. `~/.opencode/` is the OpenCode install, not a Freebuff artifact, and must be kept.
 - Antigravity **agy 1.5.30** — `~/.local/bin/agy`; native ACP via `agy acp` (custom agent `cognitive-executor` listed).
 - Grok Build **grok 1.0.106** — `~/.local/bin/grok`; ACP entrypoint is `grok agent stdio` (no top-level `grok acp`).
 - OpenChamber **`@openchamber/web` REMOVED** — uninstalled 2026-12-12 and `openchamber startup disable` run (Manager-approved). Host leftovers intentionally NOT deleted (`~/.config/openchamber`, `~/openchamber-server-browser`, `~/.secrets/openchamber-ui-password`); Manager removes or keeps manually.
-- `web-shell.service` **DISABLED** 2026-12-12 (`systemctl --user disable --now`); repo `web-shell` files retained.
+- Refresh 2026-12-19: headless browser verification now runs as the standalone loopback `@playwright/mcp@0.0.88` singleton (`mcp-browser-server/`, `http://127.0.0.1:8109/mcp`, `browser-qa` skill), completely decoupled from the retired OpenChamber web UI and separate from `blowsh` (`:8107`).
 - Install-source rules: OpenCode V2 installs only from `https://opencode.ai/v2/install` (never the V1 URL on a V2 machine, or the binary downgrades). Verify with `opencode --version`.
 - Global `cli.json` uses the native V2 shape (`$schema` https://opencode.ai/v2/cli.json, `plugins: ["opencode-todolist"]` for the TUI sidebar strip).
 - **Plugin policy:** three plugins are approved — `github:mokhtarabadi/opencode-smart-compact`, `github:mokhtarabadi/opencode-goal-plugin`, and `opencode-todolist`. They live in the global `opencode.json` **`plugins`** array (the V2 key; `plugin` is not valid), while `cli.json` carries only `opencode-todolist`. Cached copies sit under `~/.cache/opencode/npm/`.
@@ -20,4 +20,4 @@ Refresh 2026-12-12: OpenCode v2.4.5 (`~/.opencode/bin/opencode`), Antigravity `a
 - Stage artifacts live only under `~/.config/opencode/build/stage-prompts/`; the config root holds `system-prompt.md` alone. Older `system-prompt.<stage>.md` copies at the root were leftovers and have been removed.
 - The Manager restarts OpenCode; the Hands prepares the install and says so.

-Supersedes: opencode_config/opencode_openchamber_versions_2026_11_02 (prior revision verified 2026-12-08: OpenCode 2.4.2 / OpenChamber 2.8.1 under nvm node — OpenChamber removed 2026-12-12).
\ No newline at end of file
+Supersedes: opencode_config/opencode_openchamber_versions_2026_11_02 (prior revision verified 2026-12-12).
\ No newline at end of file
diff --git a/.opencode/memory/workflows/codemode-policy.md b/.opencode/memory/workflows/codemode-policy.md
index fafd468..b92b056 100644
--- a/.opencode/memory/workflows/codemode-policy.md
+++ b/.opencode/memory/workflows/codemode-policy.md
@@ -1,16 +1,13 @@
 ---
-created_at: "2026-10-29T06:47:37.577473+00:00"
-status: active
-tags: []
-updated_at: "2026-10-29T06:47:37.577501+00:00"
+tags: [workflows, opencode, codemode, mcp]
 ---

 # Code Mode policy (OpenCode v2, 2026-10-29)

 Per-server flag: `mcp.servers.<name>.codemode` (default true = tools behind `execute`).

-Policy in force (2026-11-06): EVERY server runs in Code Mode (`codemode: true`, the default). `custom_context`, `project_memory`, `lint`, `brain`, `planner`, `blowsh` and `telegram` are all `execute` wrappers — no MCP tool schemas enter the system prompt. Cost accepted by explicit Manager order: one `execute` hop per call.
+Policy in force (2026-11-06, extended for `browser`): EVERY server runs in Code Mode (`codemode: true`, the default). All 8 servers — `custom_context`, `project_memory`, `lint`, `brain`, `planner`, `blowsh`, `telegram`, and `browser` — are `execute` wrappers so no MCP tool schemas enter the system prompt. Cost accepted by explicit Manager order: one `execute` hop per call.

-Apply by editing `~/.config/opencode/opencode.json` after a timestamped backup, then validating with `python3 -c "import json;json.load(open(...))"`. The flag is host-level: the singleton services do not change, and an OpenCode/session restart applies it. Do NOT use this flag to hide individual tools — that is `permission` on the normalized `<server>_<tool>` name.
+Apply by editing `~/.config/opencode/opencode.json` after a timestamped backup, then validating with `python3 -c "import json;json.load(open(...))"`. The flag is host-level: the singleton services do not change, and an OpenCode/session restart applies it. Do NOT use this flag to hide individual tools — per-tool denies such as `browser_run_code_unsafe` belong to `permission` on the normalized `<server>_<tool>` name.

-Docs: `docs/services.md` (policy table), `docs/setup.md`, `README.md` Option B, `LLM.txt` install block.
+Docs: `docs/services.md` (policy table), `docs/setup.md`, `README.md`, `LLM.txt` install block.
\ No newline at end of file
diff --git a/.opencode/memory/workflows/global-install-upgrade.md b/.opencode/memory/workflows/global-install-upgrade.md
index db9628b..11d8e3b 100644
--- a/.opencode/memory/workflows/global-install-upgrade.md
+++ b/.opencode/memory/workflows/global-install-upgrade.md
@@ -18,10 +18,10 @@ Role split: `LLM.txt` handles initial installation; `project-memory` (`workflows

 Canonical multi-harness global install and upgrade workflow (`harnesses/cognitive-lead-*`):

-1. **Repo-to-Global Split (`opencode.json`):** Repo `opencode.json` has no `mcp` section; `~/.config/opencode/opencode.json` carries all 7 `type: "remote"` loopback URLs (`8101` lint, `8102` context, `8103` memory, `8105` brain, `8106` telegram, `8107` blowsh, `8108` planner).
-2. **OpenCode (`~/.config/opencode/`):** Copy `mcp-{context,memory,lint}-server`, `mcp-brain-bridge`, `mcp-common`, `mcp-planner-server` (+ `static/`), `zen-bridge`, `scripts/{acp_daemon.py,acp-hands.sh,shell-aliases.sh}`, `agents/cognitive-{executor,discovery}.md`, `skill-templates/*/` (26 skills; remove `README.md`/`DECISIONS.md`), `system-prompt.md`, `system-prompt.manual.md`, and `build/stage-prompts/system-prompt.*.md` (8 stage artifacts). Run `uv sync --frozen` in each `.venv` server directory before restarting services. Keep `~/.agents/skills/` absent.
-3. **Antigravity (`~/.gemini/config/plugins/cognitive-lead/`):** Run `python3 scripts/build_antigravity_plugin.py --check`, `agy plugin validate --strict harnesses/cognitive-lead-agy`, and `agy plugin install harnesses/cognitive-lead-agy` (26 skills, 3 agents including the prompt-only `cognitive-brain`, 1 rule, 7 MCP servers, 1 hook). Keep `~/.gemini/antigravity-cli/settings.json` (`agentMode: "auto"`, `read_file(*)`, `write_file(*)`, `command(*)`).
-4. **Cursor (`~/.cursor/`) & Grok (`~/.grok/`):** Sync `harnesses/cognitive-lead-cursor/` -> `~/.cursor/` (27 skills = 26 HQ + `cognitive-executor`, `agents/cognitive-{discovery,executor}.md`, hooks, rules) and `harnesses/cognitive-lead-grok/` -> `~/.grok/` (27 skills, `agents/cognitive-{discovery,executor,brain}.md`, hooks, rules), preserving `~/.cursor/cli-config.json` and `~/.grok/config.toml`.
-5. **Gemini CLI (extension-only):** Sync `~/.gemini/GEMINI.md` and keep `~/.gemini/extensions/cognitive-lead-gemini` linked to `harnesses/cognitive-lead-gemini` (27 skills). Never duplicate `~/.gemini/{skills,agents,policies}`.
-6. **Systemd Units:** Sync `services/mcp-*.service`, `services/acp-*.service`, and `services/zen-bridge.service` to `~/.config/systemd/user/`, run `systemctl --user daemon-reload`, restart MCP units and non-self `acp-*` units, and verify with `diff -rq` and `systemctl --user is-active`.
-7. **Prompt-Only Brain Profiles:** Sync `harnesses/cognitive-lead-opencode/brain-profile/` -> `~/.config/opencode-brain/` (isolated profile; `~/.config/opencode/agents/` keeps only `cognitive-executor` and `cognitive-discovery`), `harnesses/cognitive-lead-claude/{prompts,scripts}` -> `~/.config/claude-brain/` (`launch-brain.sh` keeps its executable bit), the Gemini bundle `prompts/system-prompt.manual.md` plus `settings.brain.json` through the linked extension, `cognitive-brain.md` into `~/.grok/agents/`, and the Antigravity plugin through `agy plugin install` (3 agents). The `*-brain` shell launchers resolve installed copies first and fall back to repo bundle copies; never copy `cognitive-brain.md` into `~/.config/opencode/agents/`.
+1. **Repo-to-Global Split (`opencode.json`):** Repo `opencode.json` has no `mcp` section (permissions only, including `browser_*` allow and `browser_run_code_unsafe` denies); `~/.config/opencode/opencode.json` carries all 8 `type: "remote"` loopback URLs (`8101` lint, `8102` context, `8103` memory, `8105` brain, `8106` telegram, `8107` blowsh, `8108` planner, `8109` browser).
+2. **OpenCode (`~/.config/opencode/`):** Copy `mcp-{context,memory,lint}-server`, `mcp-brain-bridge`, `mcp-common`, `mcp-planner-server` (+ `static/`), `mcp-browser-server` (`npm install --no-package-lock && npx playwright install chromium`), `zen-bridge`, `scripts/{acp_daemon.py,acp-hands.sh,shell-aliases.sh,web-shell-proxy.py}`, `agents/cognitive-{executor,discovery}.md`, `skill-templates/*/` (27 skills including `browser-qa`; remove `README.md`/`DECISIONS.md`), `system-prompt.md`, `system-prompt.manual.md`, and `build/stage-prompts/system-prompt.*.md` (8 stage artifacts). Run `uv sync --frozen` in each `.venv` server directory before restarting services. Keep `~/.agents/skills/` absent.
+3. **Antigravity (`~/.gemini/config/plugins/cognitive-lead/`):** Run `python3 scripts/build_antigravity_plugin.py --check`, `agy plugin validate --strict harnesses/cognitive-lead-agy`, and `agy plugin install harnesses/cognitive-lead-agy` (27 skills, 3 agents including the prompt-only `cognitive-brain`, 1 rule, 8 MCP servers, 1 hook). Keep `~/.gemini/antigravity-cli/settings.json` (`agentMode: "auto"`, `read_file(*)`, `write_file(*)`, `command(*)`, `mcp(cognitive-lead_browser/*)` allow, and `mcp(cognitive-lead_browser/browser_run_code_unsafe)` deny).
+4. **Cursor (`~/.cursor/`) & Grok (`~/.grok/`):** Sync `harnesses/cognitive-lead-cursor/` -> `~/.cursor/` (28 skills = 27 HQ + `cognitive-executor`, `agents/cognitive-{discovery,executor}.md`, hooks, rules, `Mcp(browser:*)` allow and `Mcp(browser:browser_run_code_unsafe)` deny) and `harnesses/cognitive-lead-grok/` -> `~/.grok/` (28 skills, `agents/cognitive-{discovery,executor,brain}.md`, hooks, rules), preserving `~/.cursor/cli-config.json` and `~/.grok/config.toml`.
+5. **Gemini CLI (extension-only):** Sync `~/.gemini/GEMINI.md` and keep `~/.gemini/extensions/cognitive-lead-gemini` linked to `harnesses/cognitive-lead-gemini` (28 skills = 27 HQ + `cognitive-executor`, 8 MCP servers, `mcp_browser_browser_run_code_unsafe` denied via `excludeTools` and `policies/zac.toml`). Never duplicate `~/.gemini/{skills,agents,policies}`.
+6. **Systemd Units:** Sync `services/mcp-*.service` (including `services/mcp-browser.service`), `services/acp-*.service`, and `services/zen-bridge.service` to `~/.config/systemd/user/`, run `systemctl --user daemon-reload`, restart MCP units and non-self `acp-*` units, and verify with `diff -rq` and `systemctl --user is-active`.
+7. **Prompt-Only Brain Profiles:** Sync `harnesses/cognitive-lead-opencode/brain-profile/` -> `~/.config/opencode-brain/` (isolated profile; `~/.config/opencode/agents/` keeps only `cognitive-executor` and `cognitive-discovery`), `harnesses/cognitive-lead-claude/{prompts,scripts}` -> `~/.config/claude-brain/` (`launch-brain.sh` keeps its executable bit), the Gemini bundle `prompts/system-prompt.manual.md` plus `settings.brain.json` through the linked extension, `cognitive-brain.md` into `~/.grok/agents/`, and the Antigravity plugin through `agy plugin install` (3 agents). The `*-brain` shell launchers resolve installed copies first and fall back to repo bundle copies; never copy `cognitive-brain.md` into `~/.config/opencode/agents/`.
\ No newline at end of file
diff --git a/CHANGELOG.md b/CHANGELOG.md
index f000094..35628fe 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -14,6 +14,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Task 494 — Headless browser MCP server (`@playwright/mcp@0.0.88`) and 8-harness wiring (2026-12-19):** added `mcp-browser-server/` (`.gitignore`, pinned `package.json`, DSP `run-browser-mcp.sh`, `README.md`, `DECISIONS.md` `ADR-001`) and `services/mcp-browser.service` (`http://127.0.0.1:8109/mcp`, `--headless --isolated`, `MemoryMax=1536M`, `TasksMax=256`, `TZ=UTC`, zero secrets), keeping local UI QA strictly separate from `blowsh` (`:8107`). Created fresh `skill-templates/browser-qa/SKILL.md` (< 23 KB) strictly from live `tools/list` (25 real tools, noting `browser_run_code_unsafe` as forbidden for standard QA and default omission of `--allowed-hosts` to avoid HTTP `403` on portful `Host` headers); added pointer in `skill-templates/testing-verification/SKILL.md`. Updated `services/{README,DECISIONS}.md` (`ADR-006`), `docs/architecture.md`, `agents/cognitive-executor.md` (`7 -> 8` MCP servers), root `opencode.json`, all 8 harnesses + 4 translation rule files, `scripts/build_antigravity_plugin.py` banners (all Brain profiles kept zero-MCP), and `prompts/fragments/{01-system_version,07-agent_skills_registry}.md` (`9.103.0 -> 9.104.0`). Updated 3 version pins in `tests/test_prompt_sync.py`. Regenerated `system-prompt.md`, `system-prompt.manual.md`, 8 stage prompts, and 248 files across 8 harnesses. Phase 5 restored the V2 Repo-to-Global Split in `opencode.json` (Option D1: permissions only, no `mcp` block), updated `gemini-extension.json` to `27+1 skills`, synchronized `README.md`, `LLM.txt` (version `9.104.0`, 8 MCPs, 27/28 skills), `docs/{services,cursor,gemini-cli,antigravity,grok,README}.md`, `brain-viewer/README.md` (`?v=13`), and `.opencode/memory/` shards + regenerated `index.md` (`41 memories indexed`), and updated `tests/test_zed_acp.py` skill-count needles (`26/27 -> 27/28`). Verification: `tests/test_browser_mcp.py` `24 passed` (incl. live loopback handshake & 1:1 skill/README tool parity, D1 split, V1 `browser_run_code_unsafe` denies, V2 strict host/origin validation, V3 `node >=20`); `test_zed_acp` + `test_tool_catalog_truth` + `test_skill_registry` + `test_brain_harness_agents` + `test_stage_prompts` `87 passed`; `test_prompt_sync` (`not test_prompt_composer_defaults_to_manual_prompt`) `89 passed, 1 deselected`; `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `agy plugin validate --strict` (`skills 27 · mcpServers 8`), and `check_docs_sync.py` all exit `0`; `ZERO_TASK_NUMBER_LEAKS`; `AGENTS.md` untouched (`19186` bytes).
+
 - **Task 493 — Code search graph precision and agent/skill/prompt wiring (2026-12-19):** fixed `query_graph` comment-seed hijacking (G1) in `mcp-context-server/server.py` by adding `_comment_node_ids(data)` (explicit `kind == "comment"` plus legacy schema-3 `contains[INFERRED]` fallback), widening `_rank_graph_nodes` with `6/4/2/1` weights and exact non-comment pinning, and partitioning `primary_scored` from `comment_scored` inside `_render_query_graph_result` (keeping ADR-014 comment-only fallback and `cand_nodes = [n for _, n in scored[:30]]` intact). Added TypeScript `.mts`/`.cts` parity (G2) in `mcp-context-server/graph.py` (`_AST_LANG_IDS`). Synced `mcp-context-server/README.md` (16 tools, `vector.py`, fastembed `BAAI/bge-small-en-v1.5` + `rrf_fuse(k=60)` runtime truth, comment fallback, `.mts`/`.cts`) and prepended `ADR-023` in `mcp-context-server/DECISIONS.md` (leaving historical duplicate `ADR-014` untouched). Upgraded `skill-templates/` (`code-search`, `debug-instrumentation`, `testing-verification`, `governance`, `design-md`), `agents/{cognitive-executor,cognitive-discovery}.md`, `opencode.json` (8 explicit bare allow entries for graph/AST tools; ZAC deny block preserved), and ADR-004/ADR-005-compliant `prompts/fragments/` (`01-system_version` bumped `9.102.0` -> `9.103.0`, `07-agent_skills_registry`, `personas/{software-architect,senior-programmer,project-planner}`, `09-hands_protocols`, `11-execution_workflow`); updated 3 version pins in `tests/test_prompt_sync.py`. Regenerated `system-prompt.md`, `system-prompt.manual.md`, 8 stage prompts, and 243 files across 8 harnesses. Verification: `mcp-context-server` suite `170 passed`; prompt/stage/harness suite `139 passed, 1 pre-existing unrelated failure` (`test_prompt_composer_defaults_to_manual_prompt` in untouched `tools/prompt-composer/index.html`); `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `agy plugin validate --strict harnesses/cognitive-lead-agy`, `check_docs_sync.py`, and live G1 + exact-comment-ID dogfood probe (`G1_AND_EXACT_COMMENT_ID_OK`) all exit `0`.

 - **Task 492 — Unified UI fonts and chat UX across brain-viewer and web-shell (2026-12-19):** CDN-first (zero vendoring) UI unification: Google Fonts v2 CDN (`Inter`/`Vazirmatn`/`JetBrains Mono`, `display=swap`) + jsDelivr Bootstrap 5.3.3 SRI across surfaces; removed vendored font/bootstrap assets. Brain ACP Chat: `?v=13`, 260px collapsible sidebar, minimal message actions (`Copy`, `Copy fences`, `Expand/Collapse all`, user `Copy`/`Reuse`, `HH:MM` timestamps), `Alt+Shift+L`/`Ctrl+Cmd+K`, Auto-RTL prose with isolated LTR code/XML/Mermaid, and fixed `renderAttachments`/`toggleTheme` defects. Web shell: Light/Dark + live xterm palette, Focus/Fullscreen (TUI-safe Escape), Google Fonts + UTF-8 `tmux -u` Persian/Arabic support, security headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), and sidebar tokenized Light CSS. Verification: `rtk test ... pytest tests/test_brain_viewer.py -q` (`33 passed`), `tests/test_web_shell.py -q` (`108 passed`), `tests/test_planner_server.py -q` (`130 passed, 1 warning`), `tests/test_openui_skill.py -q` (`4 passed`); docs sync/syntax checks passed.
diff --git a/LLM.txt b/LLM.txt
index 06b387e..c5ebe11 100644
--- a/LLM.txt
+++ b/LLM.txt
@@ -305,7 +305,7 @@ cp -r /tmp/cognitive-lead-hq/skill-templates/* ~/.config/opencode/skills/
 rm -f ~/.config/opencode/skills/DECISIONS.md ~/.config/opencode/skills/README.md
 ```

-After this, the skills will be available via `/help` from any directory. `skill-templates/` contains **26 skills** (`kanban-lifecycle`, `telegram-suite`, `testing-verification`, and 23 more). `DECISIONS.md` and `README.md` stay in the repo only — they are not skills and must never be copied globally, so stray docs are never discovered as skills.
+After this, the skills will be available via `/help` from any directory. `skill-templates/` contains **27 skills** (`browser-qa`, `kanban-lifecycle`, `telegram-suite`, `testing-verification`, and 23 more). `DECISIONS.md` and `README.md` stay in the repo only — they are not skills and must never be copied globally, so stray docs are never discovered as skills.

 > **One global skill root — sync it completely.** OpenCode V2 merges skills from several sources, so cleaning one root leaves the others stale and the app keeps listing removed skills. On a clean V2 machine there is exactly ONE writable global root, `~/.config/opencode/skills`. The former `~/.agents/skills` root (a Freebuff-era artifact) was removed on 2026-11-13 — do not recreate it. After any skill change, sync the global root and the project root, and verify the counts match:

@@ -351,7 +351,7 @@ After this, the `cognitive-executor` will be available as a primary agent, enfor

 ## 7. Configure Global opencode.json (with Absolute Paths)

-Create or update `~/.config/opencode/opencode.json`. You MUST use **absolute paths** in the `command` array — resolve the `~` to the full home directory path discovered in Step 3. The project ships **7 MCP servers** (3 core + `brain` bridge + `blowsh` browsing + `telegram` account routing + `planner` capacity/QA gating); the persona server and the previous browser automation MCP are retired — use `blowsh` for JS-heavy browsing.
+Create or update `~/.config/opencode/opencode.json`. You MUST use **absolute paths** in the `command` array — resolve the `~` to the full home directory path discovered in Step 3. The project ships **8 MCP servers** (3 core + `brain` bridge + `blowsh` public web search/crawl + `telegram` account routing + `planner` capacity/QA gating + `browser` local headless Chromium UI/a11y QA via `@playwright/mcp@0.0.88` on `:8109`, strictly separate from `blowsh` on `:8107`).

 Write the following JSON (replace `$HOME` with the actual home directory path only where it still appears — the `mcp` entries are loopback URLs shared by every session and project, so they contain no paths at all). V2 structure per https://opencode.ai/v2/docs/mcp-servers/ (verified 2026-09-29): each MCP runs as **one supervised singleton** on `127.0.0.1` (see `docs/services.md` + Step 7.5), and OpenCode connects via `mcp.servers` entries with `type: "remote"` + `url` + `disabled: false` + `timeout: {catalog, execution}` (ours are raised above the 5000ms default — 15s standard, 120s `custom_context` execution for slow graph builds/queries, 300s telegram, 960s blowsh, 1200s brain). No session ever spawns its own server processes: with 2+ sessions open the OS process count per server stays exactly one.

@@ -409,6 +409,13 @@ Write the following JSON (replace `$HOME` with the actual home directory path on
         "codemode": true,
         "disabled": false,
         "timeout": { "catalog": 15000, "execution": 30000 }
+      },
+      "browser": {
+        "type": "remote",
+        "url": "http://127.0.0.1:8109/mcp",
+        "codemode": true,
+        "disabled": false,
+        "timeout": { "catalog": 15000, "execution": 60000 }
       }
     }
   },
@@ -430,6 +437,9 @@ Write the following JSON (replace `$HOME` with the actual home directory path on
     "bundle_tasks": "allow",
     "blowsh_*": "allow",
     "telegram_*": "allow",
+    "browser_*": "allow",
+    "browser_run_code_unsafe": "deny",
+    "browser_browser_run_code_unsafe": "deny",
     "external_directory": {
       "*": "ask",
       "/tmp/**": "allow",
@@ -490,11 +500,11 @@ The `cli.json` `plugins` entry enables the todolist TUI sidebar strip.

 **Important:** Replace `$HOME` with the actual absolute path resolved in Step 3 (e.g., `/home/alice` or `/Users/alice`). This is critical — MCP servers will NOT work with relative paths or `~` in the global config because OpenCode may be invoked from any working directory.

-**Launch form + credentials:** no session spawns servers anymore — the 7 MCP singletons plus the `zen-bridge` gateway sidecar run as supervised services on `127.0.0.1:8101-8108` and `:8081` (started in Step 7.5, full map in `docs/services.md`), and the config above only points at them via `type: "remote"`. The old per-session stdio storm (and its `mcp connect failed: Request timed out` failures, ~200/day before the 2026-09-29 singleton fix) is gone by construction. The Brain timeout ladder is `ZEN_BRIDGE_UPSTREAM_TIMEOUT=900s` ≤ `BRAIN_HTTP_READ_TIMEOUT=960s` ≤ the MCP client execution timeout (`1500000ms`). The bridge does not retry, so there is no outer deadline to keep above them. Keep `BRAIN_REASONING_EFFORT=medium` for normal Brain turns; use `xhigh` only when deeper reasoning is required. Credentials (`BRAIN_*`, `TELEGRAM_*`) are **not** in the OpenCode config: each server self-loads `.env` at import, in order `<server-dir>/.env` → `<server-dir>/../.env` → `<cwd>/.env`, never overriding real process env. For the global install that effective file is **`~/.config/opencode/.env`** (seeded in Step 5, `chmod 600`); for servers run straight from the repo it is the repo-root `.env`. The systemd/launchd/Windows units therefore need **no** `EnvironmentFile=` for these keys. Telegram prerequisites (clone + `uv sync` + `.env` + allowed-root dirs) are still installed per §7.6 — only the launch moved into the `mcp-telegram` service.
+**Launch form + credentials:** no session spawns servers anymore — the 8 MCP singletons plus the `zen-bridge` gateway sidecar run as supervised services on `127.0.0.1:8101-8109` and `:8081` (started in Step 7.5, full map in `docs/services.md`), and the config above only points at them via `type: "remote"`. The old per-session stdio storm (and its `mcp connect failed: Request timed out` failures, ~200/day before the 2026-09-29 singleton fix) is gone by construction. The Brain timeout ladder is `ZEN_BRIDGE_UPSTREAM_TIMEOUT=900s` ≤ `BRAIN_HTTP_READ_TIMEOUT=960s` ≤ the MCP client execution timeout (`1500000ms`). The bridge does not retry, so there is no outer deadline to keep above them. Keep `BRAIN_REASONING_EFFORT=medium` for normal Brain turns; use `xhigh` only when deeper reasoning is required. Credentials (`BRAIN_*`, `TELEGRAM_*`) are **not** in the OpenCode config: each server self-loads `.env` at import, in order `<server-dir>/.env` → `<server-dir>/../.env` → `<cwd>/.env`, never overriding real process env. For the global install that effective file is **`~/.config/opencode/.env`** (seeded in Step 5, `chmod 600`); for servers run straight from the repo it is the repo-root `.env`. The systemd/launchd/Windows units therefore need **no** `EnvironmentFile=` for these keys. Telegram prerequisites (clone + `uv sync` + `.env` + allowed-root dirs) are still installed per §7.6 — only the launch moved into the `mcp-telegram` service.

 **QA/review run through the bridge:** the Hands calls `brain_turn` with the instruction + task file (see the Bridge section in `agents/cognitive-executor.md`); history continues under the active session thread (ambient `OPENCODE_SESSION_ID` auto-detection). No per-persona commands or learning stores.

-> **Project vs Global `opencode.json` (full V2, 2026-10-01):** The **repo's** `opencode.json` (committed) carries **no `mcp` section at all** — all 7 MCP servers live in the **global** `~/.config/opencode/opencode.json` (created here) under `mcp.servers` as `type: "remote"` loopback URLs (identical for every user — no per-machine paths). New installations and `global-install-upgrade` (Step 5 in `.opencode/memory/workflows/global-install-upgrade.md`) must keep this split — `diff` of repo vs global `opencode.json` will always differ (repo has no `mcp`, global has 7 remote entries) by design; verify global shows 7 `127.0.0.1:810*/mcp` URLs (8101 lint, 8102 context, 8103 memory, 8105 brain, 8106 telegram, 8107 blowsh, 8108 planner — there is no 8104 entry, the decision server was retired).
+> **Project vs Global `opencode.json` (full V2, 2026-10-01):** The **repo's** `opencode.json` (committed) carries **no `mcp` section at all** — all 8 MCP servers live in the **global** `~/.config/opencode/opencode.json` (created here) under `mcp.servers` as `type: "remote"` loopback URLs (identical for every user — no per-machine paths). New installations and `global-install-upgrade` (Step 5 in `.opencode/memory/workflows/global-install-upgrade.md`) must keep this split — `diff` of repo vs global `opencode.json` will always differ (repo has no `mcp`, global has 8 remote entries) by design; verify global shows 8 `127.0.0.1:810*/mcp` URLs (8101 lint, 8102 context, 8103 memory, 8105 brain, 8106 telegram, 8107 blowsh, 8108 planner, 8109 browser — there is no 8104 entry, the decision server was retired).

 **Telegram is optional but auto-configured:** the entry above points at `~/.config/opencode/mcp-telegram-server` (installed in the opencode config dir per global-install-upgrade, absolute path required) with three allowed roots (`/tmp/telegram-mcp` for temp state + `~/.config/opencode/mcp-telegram-server/downloads` for exported media + `$HOME` so home files upload). If you cloned elsewhere, update the venv-python path, the `main.py` path and the trailing roots — keep them inside `$HOME` or `/tmp` and ensure `telegram_download_media` can write there. The server is installed in Step 7.6 even before you have API credentials; it stays idle (no `TELEGRAM_SESSION_STRING`) until you finish 7.6. For Docker blowsh no host binary is needed — pull the auto-built `ghcr.io/mokhtarabadi/blowsh-mcp:latest` per Step 7.6 and run it with direct egress by default; when a proxy is needed, set the generic `PROXY_TYPE` / `PROXY_HOST` / `PROXY_PORT` / `PROXY_BYPASS` variables to any HTTP proxy you operate.

@@ -524,7 +534,7 @@ printf '[Service]\nEnvironment=PLANNER_PROJECT_ROOT=%s\n' "$PLANNER_REPO" \
   > ~/.config/systemd/user/mcp-planner.service.d/override.conf

 systemctl --user daemon-reload
-for s in lint context memory brain telegram planner; do
+for s in lint context memory brain telegram planner browser; do
   systemctl --user enable --now mcp-$s
 done

@@ -576,8 +586,9 @@ Verify before continuing:
 ```bash
 # `opencode mcp list` prints "No MCP servers configured" on v2.1.4 even when the
 # entries are live, so read the resolved config instead:
-opencode debug config | grep -c '127.0.0.1:810'   # 7 MCP entries resolved
+opencode debug config | grep -c '127.0.0.1:810'   # 8 MCP entries resolved
 systemctl --user is-active mcp-planner   # active
+systemctl --user is-active mcp-browser   # active
 curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8108/        # 200 — planner dashboard
 systemctl --user is-active zen-bridge    # active — the Brain's provider hop
 curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8081/health   # 200
@@ -807,10 +818,10 @@ sudo loginctl enable-linger "$USER"

 ## 7.11. Antigravity Global Install (Optional — Second Hands)

-If Google Antigravity (`agy` CLI, App, or IDE) is installed on this machine, install the bundled `cognitive-lead` plugin globally so Antigravity can act as a Hands in any project using the same 7 singleton MCP daemons. No OpenCode file is modified.
+If Google Antigravity (`agy` CLI, App, or IDE) is installed on this machine, install the bundled `cognitive-lead` plugin globally so Antigravity can act as a Hands in any project using the same 8 singleton MCP daemons. No OpenCode file is modified.

 ```bash
-# 1. Verify the generated plugin (3 agents: cognitive-executor, cognitive-discovery, cognitive-brain + 26 skills + 7 MCP servers + ZAC hook + rule)
+# 1. Verify the generated plugin (3 agents: cognitive-executor, cognitive-discovery, cognitive-brain + 27 skills + 8 MCP servers + ZAC hook + rule)
 python3 /tmp/cognitive-lead-hq/scripts/build_antigravity_plugin.py --check
 agy plugin validate --strict /tmp/cognitive-lead-hq/harnesses/cognitive-lead-agy

@@ -840,6 +851,7 @@ Configure non-critical permissions in `~/.gemini/antigravity-cli/settings.json`
       "mcp(cognitive-lead_web/*)",
       "mcp(cognitive-lead_telegram/*)",
       "mcp(cognitive-lead_planner/*)",
+      "mcp(cognitive-lead_browser/*)",
       "read_file(/tmp)",
       "write_file(/tmp)"
     ],
@@ -848,6 +860,7 @@ Configure non-critical permissions in `~/.gemini/antigravity-cli/settings.json`
       "command(rm -rf)"
     ],
     "deny": [
+      "mcp(cognitive-lead_browser/browser_run_code_unsafe)",
       "command(git add)",
       "command(git checkout)",
       "command(git commit)",
@@ -863,7 +876,7 @@ OpenCode's three plugins (`smart-compact`, `opencode-goal-plugin`, `opencode-tod

 ## 7.12. Cursor / Grok Build Global Install (Optional — Third Hands)

-If Cursor (`agent` CLI or Desktop/IDE, unified under Grok Build) is installed, install the generated adapter globally into `~/.cursor/` so `agent` works as a Hands in any project using the same 7 singleton MCP daemons. Never create `~/.agents/skills/` (OpenCode requires `~/.config/opencode/skills/` as the sole global root); Cursor global skills live in `~/.cursor/skills/`.
+If Cursor (`agent` CLI or Desktop/IDE, unified under Grok Build) is installed, install the generated adapter globally into `~/.cursor/` so `agent` works as a Hands in any project using the same 8 singleton MCP daemons. Never create `~/.agents/skills/` (OpenCode requires `~/.config/opencode/skills/` as the sole global root); Cursor global skills live in `~/.cursor/skills/`.

 ```bash
 python3 /tmp/cognitive-lead-hq/scripts/build_antigravity_plugin.py --check
@@ -986,7 +999,7 @@ rm -rf /tmp/cognitive-lead-hq

 ## 9. Customize the Manager Profile

-Copies of `system-prompt.md` and `system-prompt.manual.md` have been saved to `~/.config/opencode/` for your convenience. Manual Mode (`.opencode/cognitive-mode.json` `manual`, the default) uses the manual artifact; `COGNITIVE_MODE=automatic` or `"mode": "automatic"` re-enables the Brain Bridge. The current `AGENTS.md` / `<system_version>` `9.102.0` design keeps the operational framework (personas, workflows, constraints, Clarification Halt, Goal-Oriented Tasks, Parallel Agent Execution) in the system prompt while project-specific Manager configuration lives in your project's `AGENTS.md` file.
+Copies of `system-prompt.md` and `system-prompt.manual.md` have been saved to `~/.config/opencode/` for your convenience. Manual Mode (`.opencode/cognitive-mode.json` `manual`, the default) uses the manual artifact; `COGNITIVE_MODE=automatic` or `"mode": "automatic"` re-enables the Brain Bridge. The current `AGENTS.md` / `<system_version>` `9.104.0` design keeps the operational framework (personas, workflows, constraints, Clarification Halt, Goal-Oriented Tasks, Parallel Agent Execution) in the system prompt while project-specific Manager configuration lives in your project's `AGENTS.md` file.

 **Instruction for AI:** If you are setting this up for a new user, advise them to add a `## Manager Notes` section to their project's `AGENTS.md` with their identity, background, technical skills, and leadership goals. The system prompt handles HOW the AI works; the project's AGENTS.md handles WHO it works for.

@@ -1013,24 +1026,25 @@ After completing all steps, verify:
 - [ ] `~/.config/opencode/mcp-brain-bridge/server.py` exists and is executable (plus its sibling modules `capability.py`, `preflight.py`, `loop_guard.py`, `session_ledger.py`)
 - [ ] `~/.config/opencode/mcp-common/src/mcp_common/env.py` exists
 - [ ] `~/.config/opencode/zen-bridge/proxy.py` exists and is executable, `~/.config/opencode/zen-bridge/.venv/bin/python` exists (built with `uv venv`), and `systemctl --user is-active zen-bridge` returns `active` on `127.0.0.1:8081` (`curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8081/health` → 200); the unit reads `~/.config/opencode/.env` and needs no API key of its own
-- [ ] Skills are installed under `~/.config/opencode/skills/` — exactly **26 skill directories**, including `kanban-lifecycle`, and NO stray `DECISIONS.md` / `README.md` at the skills root (they are not skills) and no retired names (`task-generator`, `audit-agents`, `bundle-tasks`, …). The legacy `~/.agents/skills` root must NOT exist (removed 2026-11-13 with Freebuff) — if it reappears, delete it.
+- [ ] Skills are installed under `~/.config/opencode/skills/` — exactly **27 skill directories**, including `browser-qa` and `kanban-lifecycle`, and NO stray `DECISIONS.md` / `README.md` at the skills root (they are not skills) and no retired names (`task-generator`, `audit-agents`, `bundle-tasks`, …). The legacy `~/.agents/skills` root must NOT exist (removed 2026-11-13 with Freebuff) — if it reappears, delete it.
 - [ ] `~/.config/opencode/agents/cognitive-executor.md` exists
 - [ ] `~/.config/opencode/agents/cognitive-discovery.md` exists
 - [ ] `~/.config/opencode/agents/` holds ONLY those two agent files (no `DECISIONS.md` / `README.md`)
-- [ ] `~/.config/opencode/opencode.json` exists with **absolute paths** (not `~` or relative paths) and 7 `mcp` entries (`custom_context`, `project_memory`, `lint`, `brain`, `blowsh`, `telegram`, `planner`) + `blowsh_*`/`telegram_*`/`brain_turn` permissions, no former browser entry
+- [ ] `~/.config/opencode/opencode.json` exists with **absolute paths** (not `~` or relative paths) and 8 `mcp` entries (`custom_context`, `project_memory`, `lint`, `brain`, `blowsh`, `telegram`, `planner`, `browser`) + `blowsh_*`/`telegram_*`/`browser_*`/`brain_turn` permissions and `browser_run_code_unsafe` denies
 - [ ] `~/.config/opencode/mcp-planner-server/` holds `server.py`, `uv.lock`, and `static/index.html`; `systemctl --user is-active mcp-planner` reports `active`; `curl http://127.0.0.1:8108/api/status` returns a non-zero task count for this repo
+- [ ] `~/.config/opencode/mcp-browser-server/` holds `package.json`, `run-browser-mcp.sh`, and installed Playwright Chromium (`npm install --no-package-lock && npx playwright install chromium`); `systemctl --user is-active mcp-browser` reports `active` on `127.0.0.1:8109/mcp`
 - [ ] `systemctl --user is-active brain-viewer.service` reports `active`, `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8110/api/health` returns `200` (with `fonts.googleapis.com` / `fonts.gstatic.com` in `content-security-policy`), and `~/.local/state/brain-viewer/acp-chat.sqlite` is initialized
 - [ ] (optional) `code-server`: `systemctl --user is-active code-server.service` reports `active` on `127.0.0.1:8080` (`curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8080/healthz` → `200` or `302`)
 - [ ] `~/.config/opencode/scripts/{acp_daemon.py,acp-hands.sh}` exist and are executable, and `~/.config/zed/settings.json` carries all five `agent_servers` entries (`OpenCode (Hands)`, `Antigravity (Hands)`, `Grok Build (Hands)`, `Cursor (Hands)`, `Gemini CLI (Hands)`)
 - [ ] `systemctl --user is-active acp-opencode acp-agy acp-grok acp-cursor acp-gemini` reports `active` for all five and `~/.config/opencode/scripts/acp-hands.sh status` shows all five `RUNNING`
 - [ ] `~/.config/opencode/opencode.json` `plugins` carries `smart-compact` plus `opencode-goal-plugin` plus `opencode-todolist`, and `~/.config/opencode/cli.json` `plugins` carries `opencode-todolist` for the sidebar strip
 - [ ] `opencode plugin list` shows smart-compact, goal, and todolist entries (after restart)
-- [ ] `~/.config/opencode/opencode.json` all 7 `mcp` entries are `type: "remote"` loopback URLs (8101 lint, 8102 context execution 120000, 8103 memory, 8105 brain execution 1500000, 8106 telegram timeout 300000, 8107 blowsh timeout 960000, 8108 planner timeout 15000/30000) served by the supervised singletons — no stdio/`uv run` entries remain
+- [ ] `~/.config/opencode/opencode.json` all 8 `mcp` entries are `type: "remote"` loopback URLs (8101 lint, 8102 context execution 120000, 8103 memory, 8105 brain execution 1500000, 8106 telegram timeout 300000, 8107 blowsh timeout 960000, 8108 planner timeout 15000/30000, 8109 browser timeout 15000/60000) served by the supervised singletons — no stdio/`uv run` entries remain
 - [ ] `~/.config/opencode/opencode-shell-strategy.md` exists (instructions file referenced by the `instructions` key)
-- [ ] (optional) Antigravity: if `agy` is installed, `agy plugin list` shows `cognitive-lead (enabled)` with 26 skills, 3 agents, 1 rule, 7 MCP servers, 1 hook, and `~/.gemini/antigravity-cli/settings.json` has the default `permissions` block (`allow` for `read_file(*)`, `write_file(*)`, `command(*)`, and non-destructive `cognitive-lead_*` MCP tools, `ask` for `delete_memory`/`rm -rf`, `deny` for `git add/checkout/commit/push`)
-- [ ] (optional) Cursor / Grok Build: if `agent` is installed, `agent mcp list` reports all 7 servers `ready`, `~/.cursor/skills/` holds 27 dirs (26 HQ + `cognitive-executor`), `~/.cursor/hooks.json` + `~/.cursor/hooks/zac_guard_cursor.py` block `git add/checkout/commit/push`, `~/.cursor/cli-config.json` has colon-syntax `Mcp(server:tool)` allow rules + `Shell` Git denies, and `~/.agents/skills` still does NOT exist
-- [ ] (optional) Grok Build TUI: `~/.grok/{config.toml,hooks/zac_guard.json,hooks/zac_guard_grok.py,rules/grok-hands.md,agents/cognitive-{discovery,executor,brain}.md,skills/}` populated (27 skill dirs)
-- [ ] (optional) Gemini CLI: `~/.gemini/{settings.json,GEMINI.md}` + `~/.gemini/extensions/cognitive-lead-gemini` populated (27 skill dirs), with `~/.gemini/{skills,agents,policies/zac.toml}` and `~/.gemini/extensions/cognitive-lead` absent, and Antigravity's `~/.gemini/{config,antigravity-cli}` untouched
+- [ ] (optional) Antigravity: if `agy` is installed, `agy plugin list` shows `cognitive-lead (enabled)` with 27 skills, 3 agents, 1 rule, 8 MCP servers, 1 hook, and `~/.gemini/antigravity-cli/settings.json` has the default `permissions` block (`allow` for `read_file(*)`, `write_file(*)`, `command(*)`, and non-destructive `cognitive-lead_*` MCP tools, `ask` for `delete_memory`/`rm -rf`, `deny` for `browser_run_code_unsafe` and `git add/checkout/commit/push`)
+- [ ] (optional) Cursor / Grok Build: if `agent` is installed, `agent mcp list` reports all 8 servers `ready`, `~/.cursor/skills/` holds 28 dirs (27 HQ + `cognitive-executor`), `~/.cursor/hooks.json` + `~/.cursor/hooks/zac_guard_cursor.py` block `git add/checkout/commit/push`, `~/.cursor/cli-config.json` has colon-syntax `Mcp(server:tool)` allow rules (`Mcp(browser:*)`) + `Mcp(browser:browser_run_code_unsafe)` and `Shell` Git denies, and `~/.agents/skills` still does NOT exist
+- [ ] (optional) Grok Build TUI: `~/.grok/{config.toml,hooks/zac_guard.json,hooks/zac_guard_grok.py,rules/grok-hands.md,agents/cognitive-{discovery,executor,brain}.md,skills/}` populated (28 skill dirs)
+- [ ] (optional) Gemini CLI: `~/.gemini/{settings.json,GEMINI.md}` + `~/.gemini/extensions/cognitive-lead-gemini` populated (28 skill dirs: 27 HQ + `cognitive-executor`), with `~/.gemini/{skills,agents,policies/zac.toml}` and `~/.gemini/extensions/cognitive-lead` absent, and Antigravity's `~/.gemini/{config,antigravity-cli}` untouched
 - [ ] (optional) Bash launchers: `~/.bash_aliases` sources `scripts/shell-aliases.sh`. Interactive `agy` and `agy acp` inject `--agent cognitive-executor`. Interactive `grok` and `grok agent` inject `--agent cognitive-executor`. `oc-hands` is `opencode` (`default_agent` is `cognitive-executor`). Other subcommands pass through. Prompt-only Brain launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) resolve under `CL_DRY_RUN=1` with `cognitive-brain` selected and no auto-approve flags; `~/.config/opencode/agents/` keeps only the two Hands agents while `~/.config/opencode-brain/` holds the isolated Brain profile (`default_agent` set to `cognitive-brain`).
 - [ ] `/tmp/cognitive-lead-hq` no longer exists
 - [ ] `docker pull ghcr.io/mokhtarabadi/blowsh-mcp:latest` succeeds (or `docker` not installed → blowsh stays disabled, document it); `blowsh-singleton` runs and returns a Cloudflare trace through `fetch_web` (direct exit unless you configured a proxy; see `docs/blowsh-proxy-options.md`)
diff --git a/README.md b/README.md
index 5555f7e..29f1dbe 100644
--- a/README.md
+++ b/README.md
@@ -1,8 +1,8 @@
 # Cognitive Lead AI HQ — Multi-Agent Software Agency & ACP Orchestration Platform

-> **Zero-Autonomous-Commit (ZAC) · Dual-Mode Brain/Hands Orchestration · 7 Loopback MCP Singletons · Brain ACP Chat · Multi-Harness CLI Bundles**
+> **Zero-Autonomous-Commit (ZAC) · Dual-Mode Brain/Hands Orchestration · 8 Loopback MCP Singletons · Brain ACP Chat · Multi-Harness CLI Bundles**

-Cognitive Lead AI HQ is the single source of truth for a multi-agent AI software engineering platform. It pairs a zero-tool **Brain** (architect, designer, planner, QA, and code reviewer) with a local **Hands** executor across **OpenCode**, **Google Antigravity (`agy`)**, **Cursor (`agent`)**, **Grok Build (`grok`)**, **Gemini CLI (`gemini`)**, **Claude**, **Codex**, and **Muse**, backed by seven supervised loopback MCP singletons and a dedicated web chat workbench (`brain-viewer/`).
+Cognitive Lead AI HQ is the single source of truth for a multi-agent AI software engineering platform. It pairs a zero-tool **Brain** (architect, designer, planner, QA, and code reviewer) with a local **Hands** executor across **OpenCode**, **Google Antigravity (`agy`)**, **Cursor (`agent`)**, **Grok Build (`grok`)**, **Gemini CLI (`gemini`)**, **Claude**, **Codex**, and **Muse**, backed by eight supervised loopback MCP singletons and a dedicated web chat workbench (`brain-viewer/`).

 ---

@@ -26,7 +26,7 @@ flowchart LR
   M["Manager (Product Owner)"] <-->|Voice, Focus Mode & Inline Review| BV["Brain ACP Chat :8110\n(brain-viewer/)"]
   M <-->|Code & Terminal Side-by-Side| IDE["code-server :8080 / Zed ACP"]
   IDE --> H["Hands CLI\n(agy-hands, oc-hands, grok-hands, cursor, gemini)"]
-  H <-->|Code Mode MCP| MCP["7 Loopback MCP Singletons\n(:8101–:8108)"]
+  H <-->|Code Mode MCP| MCP["8 Loopback MCP Singletons\n(:8101–:8109)"]
   H <-->|automatic mode only| BB["mcp-brain-bridge (:8105)\n-> zen-bridge (:8081)"]
 ```

@@ -51,7 +51,8 @@ flowchart LR

 | Workspace / Tool | Port / Socket | Purpose | Guide |
 | --- | --- | --- | --- |
-| **Brain ACP Chat** (`brain-viewer/`) | `127.0.0.1:8110` | Multi-tab zero-tool Brain chat with voice recording + FFmpeg, Focus/Fullscreen mode, and inline Markdown & OpenUI review commenting (`> **MANAGER REVIEW:**`) | [`docs/brain-viewer.md`](docs/brain-viewer.md) |
+| **Brain ACP Chat** (`brain-viewer/`) | `127.0.0.1:8110` | Multi-tab zero-tool Brain chat with CDN-first typography, Auto-RTL prose, voice recording + FFmpeg, Focus/Fullscreen mode, and inline Markdown & OpenUI review commenting (`> **MANAGER REVIEW:**`) | [`docs/brain-viewer.md`](docs/brain-viewer.md) |
+| **Web Shell** (`scripts/web-shell-proxy.py`) | `127.0.0.1:7681` | Loopback `ttyd` + `tmux` terminal with in-place `Ctrl+b s` tree sidebar, Light/Dark theme, Focus/Fullscreen mode, and UTF-8 rendering | [`docs/web-shell.md`](docs/web-shell.md) |
 | **Browser IDE + Hands Terminal** (`code-server`) | `127.0.0.1:8080` | VS Code in the browser (`services/code-server.service`) with code/diffs on the left and `agy-hands` / `oc-hands` / `grok-hands` in the right terminal | [`docs/code-server.md`](docs/code-server.md) |
 | **Zed + Persistent ACP Daemons** | `0600` Unix sockets | Five `systemd --user` daemons (`acp-opencode`, `acp-agy`, `acp-grok`, `acp-cursor`, `acp-gemini`) managed by `scripts/acp-hands.sh` | [`docs/zed-acp.md`](docs/zed-acp.md) |
 | **Planner Dashboard** (`mcp-planner-server/`) | `127.0.0.1:8108` | Capacity-aware Kanban board, lead-time metrics, and QA budget enforcement | [`docs/kanban-board-manager-guide.md`](docs/kanban-board-manager-guide.md) |
@@ -68,15 +69,16 @@ cognitive-lead-hq/
 ├── docs/                   # Architecture, conventions, harness guides, and runbooks
 ├── harnesses/              # Generated multi-harness bundles (8 targets, never hand-edited)
 ├── mcp-brain-bridge/       # Brain turn MCP server (:8105)
+├── mcp-browser-server/     # Local headless Chromium UI/a11y QA MCP (:8109)
 ├── mcp-common/             # Shared stdlib .env & configuration utilities
-├── mcp-context-server/     # AST/tree-sitter graph, signatures, diff & commit MCP (:8102)
+├── mcp-context-server/     # AST/tree-sitter graph, hybrid fastembed+RRF, 16 tools (:8102)
 ├── mcp-lint-server/        # Task file & Markdown linting MCP (:8101)
 ├── mcp-memory-server/      # Persistent project memory shards MCP (:8103)
 ├── mcp-planner-server/     # Kanban capacity & QA-budget MCP + dashboard (:8108)
 ├── prompts/                # Fragment sources assembled into system-prompt*.md
 ├── scripts/                # Build, harness sync, ACP daemon, and shell-alias scripts
 ├── services/               # systemd --user units, launchd plists, and Windows templates
-├── skill-templates/        # 26 canonical reusable skills synced to all harnesses
+├── skill-templates/        # 27 canonical reusable skills synced to all harnesses
 ├── tasks/                  # Decentralized Kanban truth (backlog, in-progress, qa, completed, archive)
 ├── tests/                  # Pytest + Node VM regression suite
 ├── tools/                  # Prompt Composer and helper assets
@@ -85,14 +87,14 @@ cognitive-lead-hq/

 ---

-## Complete 26-Skill Agent Registry
+## Complete 27-Skill Agent Registry

-All **26** canonical skills live in `skill-templates/` and sync into **27** global skill directories for Cursor, Grok, and Gemini CLI (26 HQ skills + `cognitive-executor`).
+All **27** canonical skills live in `skill-templates/` and sync into **28** global skill directories for Cursor, Grok, and Gemini CLI (27 HQ skills + `cognitive-executor`).

 | Category | Skills |
 | --- | --- |
 | **Workflow & Governance** | `brain-orchestration`, `code-search`, `doc-coauthoring`, `github`, `governance`, `kanban-lifecycle`, `project-memory`, `prompt-refactor`, `testing-verification`, `versioning-and-release` |
-| **Operations & Tooling** | `blowsh`, `database-migration`, `debug-instrumentation`, `design-md`, `telegram-suite` |
+| **Operations & Tooling** | `blowsh`, `browser-qa`, `database-migration`, `debug-instrumentation`, `design-md`, `telegram-suite` |
 | **Backend & APIs** | `flask-python`, `nestjs-prisma-vertical`, `node-hexagonal-api`, `python-fastapi`, `spring-boot` |
 | **Frontend, Mobile & GenUI** | `android-kotlin`, `nextjs`, `openui`, `react-native-expo`, `react-vite`, `vue-nuxt` |

diff --git a/agents/cognitive-executor.md b/agents/cognitive-executor.md
index f3c368f..89ba82c 100644
--- a/agents/cognitive-executor.md
+++ b/agents/cognitive-executor.md
@@ -586,7 +586,7 @@ When discovery finishes, extract the `Context-Paths` manifest from its report an

 ## Code Mode Tool Calling Protocol (tools.<server>.<tool>)

-All 7 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, and `telegram`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`. Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).
+All 8 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, `telegram`, and `browser`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`, `tools.browser.*` (`http://127.0.0.1:8109/mcp`, local headless Chromium UI/a11y QA via Playwright MCP; separate from `blowsh` public web research). Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).

 ## Brain Bridge (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

diff --git a/brain-viewer/README.md b/brain-viewer/README.md
index 8536794..a8921c3 100644
--- a/brain-viewer/README.md
+++ b/brain-viewer/README.md
@@ -11,7 +11,7 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero
 - `hub.py` — In-memory async pub/sub fan-out to connected SSE clients scoped by `session_id`.
 - `auth.py` — PBKDF2-HMAC-SHA256 (`600_000` iterations) login aligned with `mcp-planner-server/manage_users.py`, `UserStore` with `(st_mtime_ns, st_ctime_ns, st_size, st_ino)` stat-keyed caching + `threading.Lock` for immediate revocation without re-parsing JSON on every SSE frame, and a sliding login rate limiter.
 - `clock.py` — Injectable UTC clock (`Clock`, `SystemClock`, `FixedClock`).
-- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `?v=12`) Google Fonts v2 typography (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) with Dark/Light `--gd-sans` and `--gd-mono` token parity, `#acp-meta-bar` telemetry strip, Focus Mode (`#btn-focus-mode` + persisted `bv_focus_mode` collapsing sidebar, header, and meta bar), Browser Fullscreen (`#btn-fullscreen-toggle` with graceful CSS fallback when `requestFullscreen` is unavailable or denied), floating always-reachable `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`), `Alt+Shift+F` shortcut and prioritized `Escape` unwind (`#selection-comment-popover` -> `#slash-menu` -> open row actions -> mobile drawer -> Focus Mode), inline selection commenting (`#selection-comment-popover`, `#review-comments-tray`, `bv_review_comments:<id>` `localStorage` queue, `Jump`/`Edit`/`Clear all`, structured `### Manager Inline Review Comments` with `> **MANAGER REVIEW:**` submission across Markdown, OpenUI, and Code fences), windowed message history (`MESSAGE_PAGE_SIZE = 20`, `#load-older-bar` scroll-anchored prepend on click or upward scroll `<= 80px`, `after_seq` delta reconciliation, `.msg-card` `content-visibility: auto`), lazy Mermaid rendering on `<details>` expand (`toggle`), O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI rendered once on `done`), `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl`, active voice capture/preview URLs, Focus Mode, Fullscreen, and row actions, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + swipe-to-reveal and `⋯` single-open sidebar row actions (pin/inline-rename/archive/2-click delete) + compact responsive header, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + dynamic `mediaInputEl.accept` + inline validation errors + clipboard file paste), inline voice recording (`#btn-record-voice` capability-gated + `#voice-tray` live timer up to `3:00` + `<audio controls>` `blob:` preview + Delete/Cancel + `Send voice` with retry preservation on error and zero-leak `MediaStreamTrack`/object-URL cleanup), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.
+- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `?v=13`) Google Fonts v2 typography (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) with Dark/Light `--gd-sans` and `--gd-mono` token parity, `#acp-meta-bar` telemetry strip, Focus Mode (`#btn-focus-mode` + persisted `bv_focus_mode` collapsing sidebar, header, and meta bar), Browser Fullscreen (`#btn-fullscreen-toggle` with graceful CSS fallback when `requestFullscreen` is unavailable or denied), floating always-reachable `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`), `Alt+Shift+F` shortcut and prioritized `Escape` unwind (`#selection-comment-popover` -> `#slash-menu` -> open row actions -> mobile drawer -> Focus Mode), inline selection commenting (`#selection-comment-popover`, `#review-comments-tray`, `bv_review_comments:<id>` `localStorage` queue, `Jump`/`Edit`/`Clear all`, structured `### Manager Inline Review Comments` with `> **MANAGER REVIEW:**` submission across Markdown, OpenUI, and Code fences), windowed message history (`MESSAGE_PAGE_SIZE = 20`, `#load-older-bar` scroll-anchored prepend on click or upward scroll `<= 80px`, `after_seq` delta reconciliation, `.msg-card` `content-visibility: auto`), lazy Mermaid rendering on `<details>` expand (`toggle`), O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI rendered once on `done`), `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl`, active voice capture/preview URLs, Focus Mode, Fullscreen, and row actions, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + swipe-to-reveal and `⋯` single-open sidebar row actions (pin/inline-rename/archive/2-click delete) + compact responsive header, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + dynamic `mediaInputEl.accept` + inline validation errors + clipboard file paste), inline voice recording (`#btn-record-voice` capability-gated + `#voice-tray` live timer up to `3:00` + `<audio controls>` `blob:` preview + Delete/Cancel + `Send voice` with retry preservation on error and zero-leak `MediaStreamTrack`/object-URL cleanup), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.

 ## Key Risks & Invariants

diff --git a/docs/README.md b/docs/README.md
index 5689664..c5506b7 100644
--- a/docs/README.md
+++ b/docs/README.md
@@ -9,7 +9,7 @@ Human-readable spec hub for conventions, architecture-adjacent guides, service t
 - `conventions.md` — Syntax, naming, file boundaries, and automation patterns (bound spec).
 - `architecture.md` — Repository topology for Manual and Automatic modes and the prompt assembly pipeline.
 - `data_model.md` — Kanban task file schema, session transcripts, brain outputs, goal state, and memory shards.
-- `brain-viewer.md` — Brain ACP Chat (`brain-viewer/`) operator guide (auth, voice recording + FFmpeg, Focus/Fullscreen, inline commenting).
+- `brain-viewer.md` — Brain ACP Chat (`brain-viewer/`) operator guide (auth, CDN-first fonts, Auto-RTL prose, voice recording + FFmpeg, Focus/Fullscreen, inline commenting).
 - `code-server.md` — Browser IDE (`code-server`) setup, `systemd --user` unit, SSH/Cloudflare tunnel, and side-by-side Hands workflow.
 - `antigravity.md` — Antigravity as a Hands: plugin contents, native replacements for OpenCode plugins, install steps.
 - `cursor.md` — Cursor / Grok Build as a Hands: plugin bundle, `~/.cursor/` global setup, permissions, `grok` migration path.
@@ -27,7 +27,7 @@ Human-readable spec hub for conventions, architecture-adjacent guides, service t
 - `kanban-board-manager-guide.md` — Manager guide for the Planner Kanban board and dashboard.
 - `kanban-policies.md` — Kanban lane rules, WIP limits, and capacity policies.
 - `planner-mcp-plan.md` — Architecture and roadmap for `mcp-planner-server`.
-- `web-shell.md` — Optional `ttyd` + `tmux` browser shell fallback (`web-shell.service`).
+- `web-shell.md` — Loopback `scripts/web-shell-proxy.py` + `ttyd` + `tmux` browser shell with in-place `Ctrl+b s` tree sidebar (`web-shell.service`).
 - `telegram-setup.md` — Telegram sync setup.
 - `telegram-message-formatting.md` — Message formatting contract for the Telegram MCP (parse mode, length limit, ZWNJ, topic targeting).
 - `living-folder-docs-roadmap.md` — Rollout roadmap for Living Folder Docs.
diff --git a/docs/antigravity.md b/docs/antigravity.md
index 3fbaf05..42d61f8 100644
--- a/docs/antigravity.md
+++ b/docs/antigravity.md
@@ -8,7 +8,7 @@ Docs checked 2026-12-09 (updated and verified against `agy 1.5.28` on 2026-12-10

 | Need                           | Antigravity mechanism                                                                      | Status                                                      |
 | ------------------------------ | ------------------------------------------------------------------------------------------ | ----------------------------------------------------------- |
-| MCP servers                    | Plugin `mcp_config.json`, Streamable HTTP via `serverUrl`                                  | All seven daemons answer an MCP `initialize` on `127.0.0.1` |
+| MCP servers                    | Plugin `mcp_config.json`, Streamable HTTP via `serverUrl`                                  | All eight daemons (`8101-8103`, `8105-8109`) answer an MCP `initialize` on `127.0.0.1` |
 | Custom agents                  | Plugin `agents/*.md` (`cognitive-executor` main, `cognitive-discovery` read-only subagent) | `agy plugin validate --strict` passes                       |
 | Git deny list (ZAC)            | `PreToolUse` hook `scripts/zac_guard.py`                                                   | Denies add, commit, checkout, push; allows `git mv`         |
 | Protocol and tool-name mapping | Plugin rule `rules/antigravity-hands.md` (always on)                                       | Loaded with the plugin                                      |
@@ -54,9 +54,9 @@ Add `"agentMode": "auto"` (to persist Auto mode and suppress the unconfigured-de

 The file at `~/.gemini/antigravity-cli/settings.json` lives outside the repository. Keep its model, trusted workspaces, and credentials. When this permission contract changes, copy the template `permissions` rules into that file. Do not replace the rest of the file.

-- **Allow:** permission grants must be `action(target)`. `agy 1.5.30` ignores a bare name such as `write_file` and logs `invalid grant string`. Use `read_file(*)` and `write_file(*)` for file tools (`edit_file` is covered by `write_file`), `command(*)` for `run_command` and every other shell command, `read_file(/tmp)` and `write_file(/tmp)`, and all non-destructive `cognitive-lead_*` MCP tools (`context/*`, `lint/*`, `brain/*`, `web/*`, `telegram/*`, `planner/*`, and `memory/{list_namespaces,search_memory,read_memory,store_memory,rebuild_memory_index}`). Tools with no permission action (`search_web`, `invoke_subagent`, `send_message`, `manage_task`, `schedule`, `ask_question`, `update_steps`) are not allow-list entries. `mcp_config.json` sets `telegram.timeoutSeconds` to `300`. Deny beats ask beats allow, so the Git denies and the `rm` asks still win over `command(*)`. `agy acp` has no `--mode` flag. `agentMode` selects the startup execution mode (`auto`, `accept-edits`, `plan`, or `""` for default). Zed can still set the ACP session mode. `toolPermission` is a separate key and stays `request-review` so Deny and Ask rules keep winning. Do not set `toolPermission` to `always-proceed`. That matches `--dangerously-skip-permissions` and skips the Git denies. The `write_file(*)` and `command(*)` allows are what stop ACP from auto-denying a write or a shell call it cannot prompt for.
+- **Allow:** permission grants must be `action(target)`. `agy 1.5.30` ignores a bare name such as `write_file` and logs `invalid grant string`. Use `read_file(*)` and `write_file(*)` for file tools (`edit_file` is covered by `write_file`), `command(*)` for `run_command` and every other shell command, `read_file(/tmp)` and `write_file(/tmp)`, and all non-destructive `cognitive-lead_*` MCP tools (`context/*`, `lint/*`, `brain/*`, `web/*`, `telegram/*`, `planner/*`, `browser/*`, and `memory/{list_namespaces,search_memory,read_memory,store_memory,rebuild_memory_index}`). Tools with no permission action (`search_web`, `invoke_subagent`, `send_message`, `manage_task`, `schedule`, `ask_question`, `update_steps`) are not allow-list entries. `mcp_config.json` sets `telegram.timeoutSeconds` to `300`. Deny beats ask beats allow, so the Git denies and the `rm` asks still win over `command(*)`. `agy acp` has no `--mode` flag. `agentMode` selects the startup execution mode (`auto`, `accept-edits`, `plan`, or `""` for default). Zed can still set the ACP session mode. `toolPermission` is a separate key and stays `request-review` so Deny and Ask rules keep winning. Do not set `toolPermission` to `always-proceed`. That matches `--dangerously-skip-permissions` and skips the Git denies. The `write_file(*)` and `command(*)` allows are what stop ACP from auto-denying a write or a shell call it cannot prompt for.
 - **Ask:** `mcp(cognitive-lead_memory/delete_memory)`, `command(rm -rf)`, `command(rm)`, and `command(regex:.*\brm\b.*)`.
-- **Deny:** `command(git add)`, `command(git checkout)`, `command(git commit)`, `command(git push)`, and `command(regex:.*\bgit(\s+-[^\s]+(\s+[^\s]+)?)*\s+(add|checkout|commit|push)\b.*)` (defense in depth alongside `zac-guard`). The prefix rules cover `git add .`. The regex covers flag forms such as `git -C <path> push` and absolute paths such as `/usr/bin/git push`.
+- **Deny:** `mcp(cognitive-lead_browser/browser_run_code_unsafe)`, `command(git add)`, `command(git checkout)`, `command(git commit)`, `command(git push)`, and `command(regex:.*\bgit(\s+-[^\s]+(\s+[^\s]+)?)*\s+(add|checkout|commit|push)\b.*)` (defense in depth alongside `zac-guard`). The prefix rules cover `git add .`. The regex covers flag forms such as `git -C <path> push` and absolute paths such as `/usr/bin/git push`.

 ### Auth, Usage, and Validation (`agy 1.5.28`)

diff --git a/docs/architecture.md b/docs/architecture.md
index af3384c..48debaa 100644
--- a/docs/architecture.md
+++ b/docs/architecture.md
@@ -36,8 +36,9 @@ Two operating modes are selected by `.opencode/cognitive-mode.json` (`manual` de
 | 8104 | retired             | No listener, kept for numbering continuity              |
 | 8105 | mcp-brain-bridge    | Brain turn orchestration (the ONLY automation path)     |
 | 8106 | mcp-telegram-server | Telegram integration                                    |
-| 8107 | blowsh-singleton    | Web search, fetch, crawl                                |
+| 8107 | blowsh-singleton    | Public web search, fetch, crawl (SSRF-guarded)          |
 | 8108 | mcp-planner-server  | Daily workload and queue circuit-breaking               |
+| 8109 | mcp-browser-server  | Local headless Chromium UI/a11y QA (`@playwright/mcp`)  |

 ### Agent Architecture

diff --git a/docs/cursor.md b/docs/cursor.md
index 09f4c0f..d6c2e20 100644
--- a/docs/cursor.md
+++ b/docs/cursor.md
@@ -9,7 +9,7 @@ Docs checked 2026-12-08: `cursor.com/docs/{plugins,subagents,cli/mcp,cli/using,m
 | Need                                  | Cursor mechanism                                                                                                                                                                                                                                                                                       | Status                                                                  |
 | ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------- |
 | MCP servers                           | `~/.cursor/mcp.json` and plugin `mcp.json`, Streamable HTTP via `url`                                                                                                                                                                                                                                  | `agent mcp list` reports all 7 daemons `ready`                          |
-| Skills (26 HQ + `cognitive-executor`) | `~/.cursor/skills/` (global) and plugin `skills/` (unsplit, no 24 KB limit)                                                                                                                                                                                                                            | Loaded on demand or via `/<skill-name>` (and Custom Mode `Alt+Enter`)   |
+| Skills (27 HQ + `cognitive-executor`) | `~/.cursor/skills/` (global) and plugin `skills/` (unsplit, no 24 KB limit)                                                                                                                                                                                                                            | Loaded on demand or via `/<skill-name>` (and Custom Mode `Alt+Enter`)   |
 | Read-only subagent                    | `~/.cursor/agents/cognitive-discovery.md` (`readonly: true`, `model: inherit`)                                                                                                                                                                                                                         | Tested live in `agent -p`                                               |
 | Git deny list (ZAC)                   | Agents Window and standalone `cursor-agent`: `beforeShellExecution` (`zac_guard_cursor.py`) + `~/.cursor/cli-config.json` `deny`. Unified `grok` / `agent`: `PreToolUse` `zac_guard_grok.py` + `[permission]` deny rules. `beforeShellExecution` in `~/.cursor/hooks.json` does not run on that binary | Denies `git add/commit/checkout/push`; allows `git mv` and `git status` |
 | Protocol and tool-name mapping        | Always-on rule `cursor-hands.mdc`                                                                                                                                                                                                                                                                      | Loaded from `~/.cursor/rules/`, not a project `.cursor/rules/`          |
@@ -46,7 +46,7 @@ cp harnesses/cognitive-lead-cursor/rules/cursor-hands.mdc ~/.cursor/rules/

 `~/.cursor/hooks.json` runs with cwd `~/.cursor`, so Option A copies `hooks/hooks.home.json`. `hooks/hooks.json` keeps `python3 ./scripts/zac_guard_cursor.py` for `--plugin-dir`.

-Configure `~/.cursor/cli-config.json` from `harnesses/cognitive-lead-cursor/cli-config.permissions.json` (`"approvalMode": "allowlist"`, preserving auth/model cache fields) with colon-syntax `Mcp(server:tool)` allow rules (`Mcp(context:*)`, `Mcp(lint:*)`, `Mcp(brain:*)`, `Mcp(web:*)`, `Mcp(telegram:*)`, `Mcp(planner:*)`, non-destructive `Mcp(memory:...)`), `Read(**)`, `Write(**)`, `Write(/tmp/**)`, `Shell(*)`, and `deny` rules for `Shell(git add)`, `Shell(git add *)`, `Shell(git checkout)`, `Shell(git checkout *)`, `Shell(git commit)`, `Shell(git commit *)`, `Shell(git push)`, `Shell(git push *)`, and `Shell(rm -rf *)`. Then run:
+Configure `~/.cursor/cli-config.json` from `harnesses/cognitive-lead-cursor/cli-config.permissions.json` (`"approvalMode": "allowlist"`, preserving auth/model cache fields) with colon-syntax `Mcp(server:tool)` allow rules (`Mcp(context:*)`, `Mcp(lint:*)`, `Mcp(brain:*)`, `Mcp(web:*)`, `Mcp(telegram:*)`, `Mcp(planner:*)`, `Mcp(browser:*)`, non-destructive `Mcp(memory:...)`), `Read(**)`, `Write(**)`, `Write(/tmp/**)`, `Shell(*)`, and `deny` rules for `Mcp(browser:browser_run_code_unsafe)`, `Shell(git add)`, `Shell(git add *)`, `Shell(git checkout)`, `Shell(git checkout *)`, `Shell(git commit)`, `Shell(git commit *)`, `Shell(git push)`, `Shell(git push *)`, and `Shell(rm -rf *)`. Then run:

 ```bash
 agent --approve-mcps
@@ -58,7 +58,7 @@ agent --approve-mcps
 agent --plugin-dir /path/to/cognitive-lead-hq/harnesses/cognitive-lead-cursor --approve-mcps
 ```

-Start the 7 MCP daemons first (see `services.md`).
+Start the 8 MCP daemons first (see `services.md`).

 ## Easy migration to `grok` Terminal UI

diff --git a/docs/gemini-cli.md b/docs/gemini-cli.md
index 3853a2b..33558e0 100644
--- a/docs/gemini-cli.md
+++ b/docs/gemini-cli.md
@@ -10,10 +10,10 @@ Docs checked 2026-12-08: `geminicli.com/docs/{extensions/reference,tools/mcp-ser
 | ------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
 | Extension bundle                      | `harnesses/cognitive-lead-gemini/` (`gemini-extension.json`, `"name": "cognitive-lead-gemini"`), linked into `~/.gemini/extensions/cognitive-lead-gemini`                                                                                                                                           | Ready (`gemini extensions link`)                                                   |
 | Persistent ACP daemon                 | `services/acp-gemini.service` via `scripts/acp-hands.sh serve gemini` (`gemini --acp --approval-mode auto_edit`)                                                                                                                                                                                    | Ready (`acp-gemini.service`)                                                       |
-| MCP servers                           | `mcpServers` in `gemini-extension.json` using Streamable HTTP `httpUrl` (`127.0.0.1:8101-8103, 8105-8108`, `trust: true`)                                                                                                                                                                           | Ready (`mcp_<server>_<tool>`)                                                      |
-| Skills (26 HQ + `cognitive-executor`) | Extension `skills/` only (single carrier)                                                                                                                                                                                                                                                           | Keep `~/.agents/skills/` absent; no `~/.gemini/skills` copy                        |
+| MCP servers                           | `mcpServers` in `gemini-extension.json` using Streamable HTTP `httpUrl` (`127.0.0.1:8101-8103, 8105-8109`, `trust: true`)                                                                                                                                                                           | Ready (`mcp_<server>_<tool>`)                                                      |
+| Skills (27 HQ + `cognitive-executor`) | Extension `skills/` only (single carrier)                                                                                                                                                                                                                                                           | Keep `~/.agents/skills/` absent; no `~/.gemini/skills` copy                        |
 | Read-only subagent & executor parity  | `agents/cognitive-discovery.md` (`kind: local`, read-only tools) and `agents/cognitive-executor.md` inside the extension                                                                                                                                                                            | Generated from `agents/*.md`                                                       |
-| Git deny list (ZAC)                   | `BeforeTool` hook `zac_guard_gemini.py`, `excludeTools`, and the extension's `policies/zac.toml` (`priority = 999`)                                                                                                                                                                                 | Unit-tested (denies `git add/checkout/commit/push` even in `--approval-mode=yolo`) |
+| Git deny list (ZAC) & unsafe MCP deny | `BeforeTool` hook `zac_guard_gemini.py`, `excludeTools`, and the extension's `policies/zac.toml` (`priority = 999`)                                                                                                                                                                                 | Unit-tested (denies `git add/checkout/commit/push` even in `--approval-mode=yolo` and denies `mcp_browser_browser_run_code_unsafe`) |
 | Root rules                            | `~/.gemini/settings.json` sets `"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}`, `"general": {"defaultApprovalMode": "auto_edit"}` (CLI launches still use `--approval-mode=yolo` via `scripts/shell-aliases.sh`), `"security": {"folderTrust": {"enabled": false}}`, plus `GEMINI.md` mapping | Loads `AGENTS.md` natively without untrusted-folder MCP disablement                |

 ## OpenCode plugins versus native Gemini CLI features
diff --git a/docs/grok.md b/docs/grok.md
index 8d2744b..bf6a4c4 100644
--- a/docs/grok.md
+++ b/docs/grok.md
@@ -9,7 +9,7 @@ Docs checked 2026-12-09 against `docs.grok.com/build/{overview,features/skills-p
 | Need                                  | Grok Build TUI (`grok`) mechanism                                                                                                                   | Status                                                                       |
 | ------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
 | MCP servers                           | `[mcp_servers.*]` in `~/.grok/config.toml` (`url = "http://127.0.0.1:<port>/mcp"`), plus automatic `.cursor/mcp.json` scan                          | Ready to connect (`<server>__<tool>`)                                        |
-| Skills (26 HQ + `cognitive-executor`) | `~/.grok/skills/` and `.grok/skills/` (unsplit)                                                                                                     | Auto-discovered or `/<skill-name>`                                           |
+| Skills (27 HQ + `cognitive-executor`) | `~/.grok/skills/` and `.grok/skills/` (unsplit)                                                                                                     | Auto-discovered or `/<skill-name>`                                           |
 | Read-only subagent                    | `~/.grok/agents/cognitive-discovery.md` (`readonly: true`, `model: inherit`)                                                                        | Generated verbatim from `agents/cognitive-discovery.md`                      |
 | Git deny list (ZAC)                   | PascalCase `PreToolUse` hook `~/.grok/hooks/zac_guard.json` (`failClosed: true`) + `zac_guard_grok.py` + `[permission]` deny rules in `config.toml` | Unit-tested (exits `2` and returns `deny` on `git add/checkout/commit/push`) |
 | Protocol and tool-name mapping        | Shared table is `cursor-hands.mdc` (this CLI loads `*.mdc`). `~/.grok/rules/grok-hands.md` is only the TUI delta, plus root `AGENTS.md`             | Loaded every session                                                         |
diff --git a/docs/services.md b/docs/services.md
index 5cb3219..a49b041 100644
--- a/docs/services.md
+++ b/docs/services.md
@@ -14,10 +14,11 @@ One supervised instance of each MCP server, shared across all sessions and proje
 | telegram            | 8106 | mcp-telegram                                                                                               |
 | blowsh              | 8107 | blowsh-singleton (Docker)                                                                                  |
 | planner             | 8108 | mcp-planner                                                                                                |
+| browser             | 8109 | mcp-browser (`@playwright/mcp@0.0.88`, `--headless --isolated`, `MemoryMax=1536M`, `TasksMax=256`; local UI QA) |
 | zen-bridge          | 8081 | zen-bridge (not MCP — the Brain's provider hop)                                                                                |
 | brain-viewer        | 8110 | brain-viewer (Brain ACP Chat UI + stdio bridge; see `docs/brain-viewer.md`)                                                     |
 | code-server         | 8080 | code-server (browser VS Code IDE, optional; see `docs/code-server.md`)                                                          |
-| web-shell           | 7681 | web-shell (optional legacy fallback: `ttyd` + `tmux` web shell, `EnvironmentFile=%h/.config/web-shell/env`; see `docs/web-shell.md`) |
+| web-shell           | 7681 | web-shell (`scripts/web-shell-proxy.py` + `ttyd` + `tmux` web shell, `EnvironmentFile=%h/.config/web-shell/env`; see `docs/web-shell.md`) |

 `planner` is the capacity-aware, QA-gated planning layer over `tasks/`
 Markdown. It serves the MCP Streamable HTTP endpoint at `/mcp` and a
@@ -32,11 +33,11 @@ Five `systemd --user` units keep ACP agent children alive across Zed SSH drops:
 ### Code Mode policy (v2 `mcp.servers.<name>.codemode`)

 Code Mode keeps a server's tool schemas out of the system prompt, but it
-adds one `execute` hop per call. Code Mode applies uniformly to all seven servers:
+adds one `execute` hop per call. Code Mode applies uniformly to all eight servers:

-| Servers                                                                                          | `codemode`       | Why                                                                                                                     |
-| ------------------------------------------------------------------------------------------------ | ---------------- | ----------------------------------------------------------------------------------------------------------------------- |
-| all seven (`custom_context`, `project_memory`, `lint`, `brain`, `planner`, `blowsh`, `telegram`) | `true` (default) | Manager decision 2026-11-06: every server's tools route through `execute`, keeping all schemas out of the system prompt |
+| Servers                                                                                                     | `codemode`       | Why                                                                                                                     |
+| ----------------------------------------------------------------------------------------------------------- | ---------------- | ----------------------------------------------------------------------------------------------------------------------- |
+| all eight (`custom_context`, `project_memory`, `lint`, `brain`, `planner`, `blowsh`, `telegram`, `browser`) | `true` (default) | Manager decision 2026-11-06 (extended for `browser`): every server's tools route through `execute`, keeping all schemas out of the system prompt |

 Setting `codemode: false` would put each tool in the native tool list
 (`lint_task_file`, `claim_next`, `brain_turn`, …) instead of behind
@@ -264,7 +265,7 @@ path for `{HOME}`); the inline template below shows the shape
 ```

 Load with `launchctl load ~/Library/LaunchAgents/mcp-<name>.plist`.
-Repeat for the remaining ports (8102-8106 and 8108) with the matching
+Repeat for the remaining ports (8102-8106 and 8108-8109) with the matching
 server directory. Credentials
 are self-loaded by each server from `~/.config/opencode/.env`
 (`<server-dir>/../.env`) — no `EnvironmentVariables` entry is needed for
@@ -296,6 +297,7 @@ environment (see the Credentials section above).
 opencode mcp list            # every configured server connected
 ps aux | grep mcp- | grep -v grep   # exactly one process per server
 curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8108/   # planner dashboard: 200
+systemctl --user is-active mcp-browser                            # browser QA singleton: active (127.0.0.1:8109/mcp)
 ```

 Open a second session and repeat: process count must not grow.
diff --git a/harnesses/cognitive-lead-agy/agents/cognitive-brain.md b/harnesses/cognitive-lead-agy/agents/cognitive-brain.md
index 020f204..626eaf1 100644
--- a/harnesses/cognitive-lead-agy/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-agy/agents/cognitive-brain.md
@@ -11,7 +11,7 @@ commandExecutionPolicy: "off"
 excludeDefaultComponents: true
 ---

-<system_version>9.103.0</system_version>
+<system_version>9.104.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -152,6 +152,7 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **database-migration**: Forbid direct schema alterations and force standard migration tools (Alembic, Prisma, Flyway) for safe, repeatable deployments.
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
+- **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
 - **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, modes, approval gates, context maps, and output-recovery contracts. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**
diff --git a/harnesses/cognitive-lead-agy/agents/cognitive-discovery.md b/harnesses/cognitive-lead-agy/agents/cognitive-discovery.md
index e4a42f1..67947dd 100644
--- a/harnesses/cognitive-lead-agy/agents/cognitive-discovery.md
+++ b/harnesses/cognitive-lead-agy/agents/cognitive-discovery.md
@@ -13,7 +13,7 @@ commandExecutionPolicy: "off"
 > **Antigravity platform layer (generated; edit the OpenCode source, then run `scripts/build_antigravity_plugin.py`).**
 > The contract below is the OpenCode agent, ported verbatim so no protocol rule is lost. Only the tooling differs. Wherever the contract names an OpenCode tool, use the Antigravity equivalent:
 >
-> - Code Mode `execute` with `tools.<server>.<tool>`: call `call_mcp_tool` with `ServerName` `cognitive-lead_<server>` (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`), the bare `ToolName`, and `project_root` in `Arguments`. `custom_context_x` is server `context`, tool `x`; `project_memory_x` is `memory`; `blowsh_x` is `web`.
+> - Code Mode `execute` with `tools.<server>.<tool>`: call `call_mcp_tool` with `ServerName` `cognitive-lead_<server>` (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`), the bare `ToolName`, and `project_root` in `Arguments`. `custom_context_x` is server `context`, tool `x`; `project_memory_x` is `memory`; `blowsh_x` is `web`.
 > - `todowrite` / `todoread` and the todolist plugin: the native `update_steps` checklist.
 > - Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`): native `/goal` for the Manager and `update_steps` for steps. The Kanban task file stays the source of truth.
 > - Smart Compact (`compact_context`, `/magic-*`) and compaction sections: native `/compact`; you cannot run slash commands, so rely on the task file and ask the Manager once if needed.
diff --git a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
index 87be693..5134210 100644
--- a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
@@ -24,7 +24,7 @@ commandExecutionPolicy: sandbox
 > **Antigravity platform layer (generated; edit the OpenCode source, then run `scripts/build_antigravity_plugin.py`).**
 > The contract below is the OpenCode agent, ported verbatim so no protocol rule is lost. Only the tooling differs. Wherever the contract names an OpenCode tool, use the Antigravity equivalent:
 >
-> - Code Mode `execute` with `tools.<server>.<tool>`: call `call_mcp_tool` with `ServerName` `cognitive-lead_<server>` (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`), the bare `ToolName`, and `project_root` in `Arguments`. `custom_context_x` is server `context`, tool `x`; `project_memory_x` is `memory`; `blowsh_x` is `web`.
+> - Code Mode `execute` with `tools.<server>.<tool>`: call `call_mcp_tool` with `ServerName` `cognitive-lead_<server>` (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`), the bare `ToolName`, and `project_root` in `Arguments`. `custom_context_x` is server `context`, tool `x`; `project_memory_x` is `memory`; `blowsh_x` is `web`.
 > - `todowrite` / `todoread` and the todolist plugin: the native `update_steps` checklist.
 > - Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`): native `/goal` for the Manager and `update_steps` for steps. The Kanban task file stays the source of truth.
 > - Smart Compact (`compact_context`, `/magic-*`) and compaction sections: native `/compact`; you cannot run slash commands, so rely on the task file and ask the Manager once if needed.
@@ -567,7 +567,7 @@ When discovery finishes, extract the `Context-Paths` manifest from its report an

 ## Code Mode Tool Calling Protocol (tools.<server>.<tool>)

-All 7 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, and `telegram`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`. Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).
+All 8 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, `telegram`, and `browser`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`, `tools.browser.*` (`http://127.0.0.1:8109/mcp`, local headless Chromium UI/a11y QA via Playwright MCP; separate from `blowsh` public web research). Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).

 ## Brain Bridge (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

diff --git a/harnesses/cognitive-lead-agy/mcp_config.json b/harnesses/cognitive-lead-agy/mcp_config.json
index 0a51013..5456365 100644
--- a/harnesses/cognitive-lead-agy/mcp_config.json
+++ b/harnesses/cognitive-lead-agy/mcp_config.json
@@ -27,6 +27,10 @@
     "planner": {
       "serverUrl": "http://127.0.0.1:8108/mcp",
       "timeoutSeconds": 30
+    },
+    "browser": {
+      "serverUrl": "http://127.0.0.1:8109/mcp",
+      "timeoutSeconds": 60
     }
   }
 }
diff --git a/harnesses/cognitive-lead-agy/rules/antigravity-hands.md b/harnesses/cognitive-lead-agy/rules/antigravity-hands.md
index b73e4c3..1daac68 100644
--- a/harnesses/cognitive-lead-agy/rules/antigravity-hands.md
+++ b/harnesses/cognitive-lead-agy/rules/antigravity-hands.md
@@ -9,7 +9,7 @@ The HQ protocol is written for OpenCode. When running in Antigravity, keep every

 | OpenCode contract says                                                     | In Antigravity do this                                                                                                                                                                                                                                        |
 | -------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
-| Route MCP calls through `execute` as `tools.<server>.<tool>` (Code Mode)   | Call `call_mcp_tool` with `ServerName`, `ToolName`, `Arguments`. `ServerName` is `cognitive-lead_<server>` (the plugin namespace), where `<server>` is one of `context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`. Always pass `project_root`. |
+| Route MCP calls through `execute` as `tools.<server>.<tool>` (Code Mode)   | Call `call_mcp_tool` with `ServerName`, `ToolName`, `Arguments`. `ServerName` is `cognitive-lead_<server>` (the plugin namespace), where `<server>` is one of `context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`. Always pass `project_root`. |
 | `custom_context_*`, `project_memory_*`, `lint_*`, `brain_turn`, `blowsh_*` | Same tool names, on the server listed above (`custom_context_x` is `context` / `x`, `search_memory` is `memory` / `search_memory`).                                                                                                                           |
 | `todowrite` / todolist plugin                                              | Native `update_steps` checklist. No plugin needed.                                                                                                                                                                                                            |
 | Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`)                 | Native `/goal` (Manager lane) and `update_steps` for the step list. The Kanban task file stays the source of truth.                                                                                                                                           |
diff --git a/harnesses/cognitive-lead-agy/settings.json.template b/harnesses/cognitive-lead-agy/settings.json.template
index df0a748..5bf5b53 100644
--- a/harnesses/cognitive-lead-agy/settings.json.template
+++ b/harnesses/cognitive-lead-agy/settings.json.template
@@ -14,6 +14,7 @@
       "mcp(cognitive-lead_web/*)",
       "mcp(cognitive-lead_telegram/*)",
       "mcp(cognitive-lead_planner/*)",
+      "mcp(cognitive-lead_browser/*)",
       "mcp(cognitive-lead_memory/list_namespaces)",
       "mcp(cognitive-lead_memory/search_memory)",
       "mcp(cognitive-lead_memory/read_memory)",
@@ -27,6 +28,7 @@
       "command(regex:.*\\brm\\b.*)"
     ],
     "deny": [
+      "mcp(cognitive-lead_browser/browser_run_code_unsafe)",
       "command(git add)",
       "command(git checkout)",
       "command(git commit)",
diff --git a/harnesses/cognitive-lead-agy/skills/browser-qa/SKILL.md b/harnesses/cognitive-lead-agy/skills/browser-qa/SKILL.md
new file mode 100644
index 0000000..7d44067
--- /dev/null
+++ b/harnesses/cognitive-lead-agy/skills/browser-qa/SKILL.md
@@ -0,0 +1,88 @@
+---
+name: browser-qa
+description: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, http://127.0.0.1:8109/mcp) — YAML accessibility snapshots, console/network assertions, media emulation, and responsive checks for local web apps.
+---
+
+# Browser QA & Local Web UI Verification
+
+Use the `browser` MCP server (`http://127.0.0.1:8109/mcp`, pinned Microsoft `@playwright/mcp@0.0.88`, `--headless --isolated`) to verify interactive local web UIs (`127.0.0.1` / `localhost`). Prefer structured YAML accessibility snapshots (`browser_snapshot`) and targeted snapshot searches (`browser_find`) over pixel screenshots for fast, deterministic assertions.
+
+## `browser-qa` vs `blowsh`
+
+| Need | Server & Endpoint | Skill |
+| --- | --- | --- |
+| Interactive local web UI QA (`127.0.0.1` / `localhost`), clicks, forms, console, network, theme/RTL, screenshots | `browser` (`http://127.0.0.1:8109/mcp`) | `browser-qa` |
+| Public-internet web search, JS-rendered fetch, docs crawl, link extraction (SSRF-guarded) | `blowsh` (`http://127.0.0.1:8107/mcp`) | `blowsh` |
+
+## Cross-Harness Naming
+
+| Harness | MCP Server / Tool Prefix |
+| --- | --- |
+| OpenCode | `tools.browser.*` (Code Mode) / `browser_*` |
+| Antigravity | `cognitive-lead_browser` (`call_mcp_tool`) |
+| Cursor | `Mcp(browser:*)` |
+| Grok | `browser` |
+| Gemini CLI | `mcp_browser_*` |
+
+## Verified Tool Reference (`@playwright/mcp@0.0.88`, `tools/list`)
+
+All tool names and required arguments below come verbatim from the live `@playwright/mcp@0.0.88` server:
+
+### Navigation & Lifecycle
+- `browser_navigate` (req: `url`) — Open a local URL.
+- `browser_navigate_back` — Go back in history.
+- `browser_tabs` (req: `action`; opt: `index`, `url`, `isolatedContext`) — List, create, close, or select tabs.
+- `browser_wait_for` (opt: `time`, `text`, `textGone`) — Wait for text to appear/disappear or time to elapse.
+- `browser_close` — Close the browser and all open tabs. **Always run after finishing QA.**
+
+### Inspection & Diagnostics
+- `browser_snapshot` (opt: `target`, `filename`, `depth`, `boxes`) — Capture YAML accessibility tree snapshot (default way to inspect page state and obtain `target` element refs).
+- `browser_find` (opt: `text`, `regex`, `maxResults`, `filename`) — Search the current accessibility snapshot cheaply without dumping the entire tree.
+- `browser_console_messages` (req: `level`; opt: `all`, `filename`) — Collect console messages (`error`, `warning`, `info`, `debug`) from page and service workers.
+- `browser_network_requests` (req: `static`; opt: `filter`, `all`, `filename`) — List up to 1000 recent network requests since load.
+- `browser_network_request` (req: `index`; opt: `part`, `filename`) — Inspect headers/body of one request by number from `browser_network_requests`.
+- `browser_take_screenshot` (req: `scale`; opt: `element`, `target`, `type`, `filename`, `fullPage`, `omitBackground`) — Capture a screenshot only when visual/CSS/Canvas/layout verification is needed.
+
+### Interaction & Emulation
+- `browser_click` (req: `target`; opt: `element`, `doubleClick`, `button`, `modifiers`) — Click an element.
+- `browser_type` (req: `target`, `text`; opt: `element`, `submit`, `slowly`) — Type into an editable field.
+- `browser_fill_form` (req: `fields`) — Fill multiple fields in one call.
+- `browser_select_option` (req: `target`, `values`) — Select option(s) in a dropdown.
+- `browser_hover` (req: `target`) — Hover over an element.
+- `browser_drag` (req: `startTarget`, `endTarget`) — Drag and drop between elements.
+- `browser_press_key` (req: `key`) — Press a keyboard key.
+- `browser_handle_dialog` (req: `accept`; opt: `promptText`) — Accept/dismiss alert, confirm, or prompt dialogs.
+- `browser_file_upload` (opt: `paths`) — Upload local file(s).
+- `browser_drop` (req: `target`; opt: `element`, `paths`, `data`) — Drop files or MIME data onto an element.
+- `browser_resize` (req: `width`, `height`) — Resize viewport (e.g. `1280x800` desktop, `390x844` mobile).
+- `browser_emulate_media` (opt: `colorScheme`, `reducedMotion`, `forcedColors`, `contrast`, `media`) — Toggle dark/light theme, contrast, or reduced motion.
+
+### Evaluation (Avoid Unless Required)
+- `browser_evaluate` (req: `function`; opt: `element`, `target`, `filename`, `format`) — Run a small JS assertion on page/element (e.g. `dir` attribute or computed CSS variable).
+- `browser_run_code_unsafe` (opt: `code`, `filename`) — **RCE-equivalent** arbitrary JS inside the Playwright server process. Do NOT use during standard local UI QA.
+
+## Snapshot-First Local QA Playbook
+
+1. **Navigate:** Call `browser_navigate` with the local target URL (`http://127.0.0.1:<port>/...`).
+2. **Snapshot first:** Call `browser_snapshot` (or `browser_find` on large pages) to read semantic roles, text, and `target` element references.
+3. **Interact deterministically:** Drive buttons, inputs, and forms using exact `target` values from the latest snapshot. Re-snapshot after state changes or route transitions.
+4. **Assert runtime health:** Call `browser_console_messages(level="error")` and `browser_network_requests(static=false)` (drilling into failures with `browser_network_request`) as mandatory verification evidence.
+5. **Check responsive & theme states:** Use `browser_resize` (desktop + mobile) and `browser_emulate_media(colorScheme="dark"|"light")`. Take `browser_take_screenshot(scale=...)` only when visual CSS/Canvas/RTL layout proof is needed.
+6. **Clean up:** Always call `browser_close` when finished so the shared singleton stays lean.
+
+## Security & ZAC Rules
+
+- Never type real production credentials, API keys, or secrets into browser forms.
+- Never spawn unmanaged background Chromium instances outside the `mcp-browser.service` singleton.
+- Never use `browser_run_code_unsafe` unless explicitly authorized for a controlled test.
+- Keep Zero-Autonomous-Commit (ZAC): verification artifacts stay untracked or cleaned up, never committed with `git add`/`git commit`.
+
+## Error → Action
+
+| Symptom | Cause | Action |
+| --- | --- | --- |
+| Connection refused on `127.0.0.1:8109/mcp` | `mcp-browser.service` not started or not provisioned | Report plainly to the Manager; do not silently skip UI verification or start ad-hoc global services |
+| Browser executable missing | Host Playwright Chromium not yet installed | Report the missing Chromium binary (`npx playwright install chromium` is operator-gated) |
+| Element `target` not found / stale | DOM changed after previous snapshot | Run `browser_snapshot` or `browser_find` again and retry once with the fresh `target` |
+| HTTP `403` from `:8109/mcp` | Explicit `--allowed-hosts` mismatch with port | Check `MCP_BROWSER_ALLOWED_HOSTS` in `mcp-browser-server/README.md` (omit by default) |
+| Timeout on local dev server | Target app not listening or slow startup | Verify local target port/service status once before retrying |
diff --git a/harnesses/cognitive-lead-agy/skills/testing-verification/SKILL.md b/harnesses/cognitive-lead-agy/skills/testing-verification/SKILL.md
index 059cea4..92eb180 100644
--- a/harnesses/cognitive-lead-agy/skills/testing-verification/SKILL.md
+++ b/harnesses/cognitive-lead-agy/skills/testing-verification/SKILL.md
@@ -25,6 +25,7 @@ Turn "write tests too" from a wish into a gate. Every implementation task ships
 ## Coverage Gates

 - **Diff coverage:** every changed line of behavior code must be executed by at least one new or updated test. Untested changed lines block the task.
+- **Local web UI QA:** when verifying web UI changes (`brain-viewer`, `web-shell`, `mcp-planner`, or downstream web apps), load `browser-qa` to verify accessibility snapshots, console errors, and failed network requests with fresh evidence against the shared loopback Playwright MCP server (`http://127.0.0.1:8109/mcp`).
 - **Error paths:** every new `raise` / error return / exception handler needs a test that triggers it. Happy-path-only suites fail the gate.
 - **One assertion focus:** one behavior per test; name tests `test_<unit>_<condition>_<expectation>`. Multi-assertion mega-tests are a smell — split them.
 - **4-Category Test Matrix & Deterministic Oracles:** Cover `Happy`, `Boundary`, `Negative/Error`, and `Concurrency/Race` (when async or shared state exists) using concrete output, exit-code, and error-type assertions; never weaken assertions, rely on sleep-based timing, or mock away the unit under test.
diff --git a/harnesses/cognitive-lead-claude/.mcp.json b/harnesses/cognitive-lead-claude/.mcp.json
index 522af6f..857bf83 100644
--- a/harnesses/cognitive-lead-claude/.mcp.json
+++ b/harnesses/cognitive-lead-claude/.mcp.json
@@ -27,6 +27,10 @@
     "planner": {
       "type": "http",
       "url": "http://127.0.0.1:8108/mcp"
+    },
+    "browser": {
+      "type": "http",
+      "url": "http://127.0.0.1:8109/mcp"
     }
   }
 }
diff --git a/harnesses/cognitive-lead-claude/prompts/brain.md b/harnesses/cognitive-lead-claude/prompts/brain.md
index 371f9c6..fa491ee 100644
--- a/harnesses/cognitive-lead-claude/prompts/brain.md
+++ b/harnesses/cognitive-lead-claude/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>9.103.0</system_version>
+<system_version>9.104.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -139,6 +139,7 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **database-migration**: Forbid direct schema alterations and force standard migration tools (Alembic, Prisma, Flyway) for safe, repeatable deployments.
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
+- **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
 - **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, modes, approval gates, context maps, and output-recovery contracts. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**
diff --git a/harnesses/cognitive-lead-claude/prompts/system-prompt.manual.md b/harnesses/cognitive-lead-claude/prompts/system-prompt.manual.md
index 7a38c47..2a68092 100644
--- a/harnesses/cognitive-lead-claude/prompts/system-prompt.manual.md
+++ b/harnesses/cognitive-lead-claude/prompts/system-prompt.manual.md
@@ -1,4 +1,4 @@
-<system_version>9.103.0</system_version>
+<system_version>9.104.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -139,6 +139,7 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **database-migration**: Forbid direct schema alterations and force standard migration tools (Alembic, Prisma, Flyway) for safe, repeatable deployments.
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
+- **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
 - **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, modes, approval gates, context maps, and output-recovery contracts. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**
diff --git a/harnesses/cognitive-lead-codex/config.toml.template b/harnesses/cognitive-lead-codex/config.toml.template
index 8378025..8154003 100644
--- a/harnesses/cognitive-lead-codex/config.toml.template
+++ b/harnesses/cognitive-lead-codex/config.toml.template
@@ -22,3 +22,6 @@ url = "http://127.0.0.1:8106/mcp"

 [mcp_servers.planner]
 url = "http://127.0.0.1:8108/mcp"
+
+[mcp_servers.browser]
+url = "http://127.0.0.1:8109/mcp"
diff --git a/harnesses/cognitive-lead-codex/prompts/brain.md b/harnesses/cognitive-lead-codex/prompts/brain.md
index 371f9c6..fa491ee 100644
--- a/harnesses/cognitive-lead-codex/prompts/brain.md
+++ b/harnesses/cognitive-lead-codex/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>9.103.0</system_version>
+<system_version>9.104.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -139,6 +139,7 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **database-migration**: Forbid direct schema alterations and force standard migration tools (Alembic, Prisma, Flyway) for safe, repeatable deployments.
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
+- **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
 - **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, modes, approval gates, context maps, and output-recovery contracts. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**
diff --git a/harnesses/cognitive-lead-codex/prompts/system-prompt.manual.md b/harnesses/cognitive-lead-codex/prompts/system-prompt.manual.md
index 7a38c47..2a68092 100644
--- a/harnesses/cognitive-lead-codex/prompts/system-prompt.manual.md
+++ b/harnesses/cognitive-lead-codex/prompts/system-prompt.manual.md
@@ -1,4 +1,4 @@
-<system_version>9.103.0</system_version>
+<system_version>9.104.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -139,6 +139,7 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **database-migration**: Forbid direct schema alterations and force standard migration tools (Alembic, Prisma, Flyway) for safe, repeatable deployments.
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
+- **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
 - **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, modes, approval gates, context maps, and output-recovery contracts. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**
diff --git a/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md b/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md
index 3242410..1c03455 100644
--- a/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md
@@ -5,7 +5,7 @@ model: inherit
 readonly: true
 ---

-<system_version>9.103.0</system_version>
+<system_version>9.104.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -146,6 +146,7 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **database-migration**: Forbid direct schema alterations and force standard migration tools (Alembic, Prisma, Flyway) for safe, repeatable deployments.
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
+- **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
 - **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, modes, approval gates, context maps, and output-recovery contracts. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**
diff --git a/harnesses/cognitive-lead-cursor/agents/cognitive-discovery.md b/harnesses/cognitive-lead-cursor/agents/cognitive-discovery.md
index 18130dc..75fb895 100644
--- a/harnesses/cognitive-lead-cursor/agents/cognitive-discovery.md
+++ b/harnesses/cognitive-lead-cursor/agents/cognitive-discovery.md
@@ -8,7 +8,7 @@ readonly: true
 > **Cursor / Grok Build platform layer (generated; edit the OpenCode source, then run `scripts/build_antigravity_plugin.py`).**
 > The contract below is the OpenCode agent, ported verbatim so no protocol rule is lost. Only the tooling differs. Wherever the contract names an OpenCode tool, use the Cursor equivalent:
 >
-> - Code Mode `execute` with `tools.<server>.<tool>`: call the configured MCP server tools directly (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`; in Grok TUI namespaced as `<server>__<tool>`) with `project_root`. `custom_context_x` is server `context`, tool `x`; `project_memory_x` is `memory`; `blowsh_x` is `web`.
+> - Code Mode `execute` with `tools.<server>.<tool>`: call the configured MCP server tools directly (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`; in Grok TUI namespaced as `<server>__<tool>`) with `project_root`. `custom_context_x` is server `context`, tool `x`; `project_memory_x` is `memory`; `blowsh_x` is `web`.
 > - `todowrite` / `todoread` and the todolist plugin: built-in `TodoWrite`.
 > - Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`): built-in `/goal` (`CreateGoal`). Keep Verification Evidence and QA checks in the Kanban task file.
 > - Smart Compact (`compact_context`, `/magic-*`) and compaction sections: built-in `/compact` and native auto-compact; rely on the active task file for durable state.
diff --git a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
index b4fa169..b47223b 100644
--- a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
@@ -8,7 +8,7 @@ readonly: false
 > **Cursor / Grok Build platform layer (generated; edit the OpenCode source, then run `scripts/build_antigravity_plugin.py`).**
 > The contract below is the OpenCode agent, ported verbatim so no protocol rule is lost. Only the tooling differs. Wherever the contract names an OpenCode tool, use the Cursor equivalent:
 >
-> - Code Mode `execute` with `tools.<server>.<tool>`: call the configured MCP server tools directly (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`; in Grok TUI namespaced as `<server>__<tool>`) with `project_root`. `custom_context_x` is server `context`, tool `x`; `project_memory_x` is `memory`; `blowsh_x` is `web`.
+> - Code Mode `execute` with `tools.<server>.<tool>`: call the configured MCP server tools directly (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`; in Grok TUI namespaced as `<server>__<tool>`) with `project_root`. `custom_context_x` is server `context`, tool `x`; `project_memory_x` is `memory`; `blowsh_x` is `web`.
 > - `todowrite` / `todoread` and the todolist plugin: built-in `TodoWrite`.
 > - Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`): built-in `/goal` (`CreateGoal`). Keep Verification Evidence and QA checks in the Kanban task file.
 > - Smart Compact (`compact_context`, `/magic-*`) and compaction sections: built-in `/compact` and native auto-compact; rely on the active task file for durable state.
@@ -551,7 +551,7 @@ When discovery finishes, extract the `Context-Paths` manifest from its report an

 ## Code Mode Tool Calling Protocol (tools.<server>.<tool>)

-All 7 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, and `telegram`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`. Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).
+All 8 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, `telegram`, and `browser`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`, `tools.browser.*` (`http://127.0.0.1:8109/mcp`, local headless Chromium UI/a11y QA via Playwright MCP; separate from `blowsh` public web research). Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).

 ## Brain Bridge (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

diff --git a/harnesses/cognitive-lead-cursor/cli-config.permissions.json b/harnesses/cognitive-lead-cursor/cli-config.permissions.json
index 607f164..e6bdd39 100644
--- a/harnesses/cognitive-lead-cursor/cli-config.permissions.json
+++ b/harnesses/cognitive-lead-cursor/cli-config.permissions.json
@@ -12,6 +12,7 @@
       "Mcp(web:*)",
       "Mcp(telegram:*)",
       "Mcp(planner:*)",
+      "Mcp(browser:*)",
       "Mcp(memory:list_namespaces)",
       "Mcp(memory:search_memory)",
       "Mcp(memory:read_memory)",
@@ -19,6 +20,7 @@
       "Mcp(memory:rebuild_memory_index)"
     ],
     "deny": [
+      "Mcp(browser:browser_run_code_unsafe)",
       "Shell(git add)",
       "Shell(git add *)",
       "Shell(git checkout)",
diff --git a/harnesses/cognitive-lead-cursor/mcp.json b/harnesses/cognitive-lead-cursor/mcp.json
index fde7f95..aec1f47 100644
--- a/harnesses/cognitive-lead-cursor/mcp.json
+++ b/harnesses/cognitive-lead-cursor/mcp.json
@@ -20,6 +20,9 @@
     },
     "planner": {
       "url": "http://127.0.0.1:8108/mcp"
+    },
+    "browser": {
+      "url": "http://127.0.0.1:8109/mcp"
     }
   }
 }
diff --git a/harnesses/cognitive-lead-cursor/rules/cursor-hands.mdc b/harnesses/cognitive-lead-cursor/rules/cursor-hands.mdc
index 200370e..f8c925b 100644
--- a/harnesses/cognitive-lead-cursor/rules/cursor-hands.mdc
+++ b/harnesses/cognitive-lead-cursor/rules/cursor-hands.mdc
@@ -9,7 +9,7 @@ The HQ protocol (`AGENTS.md` and `agents/cognitive-executor.md`) is written for

 | OpenCode contract says | In Cursor / Grok Build do this |
 | --- | --- |
-| Route MCP calls through `execute` as `tools.<server>.<tool>` (Code Mode) | Call the configured MCP tools directly (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`; in Grok TUI namespaced as `<server>__<tool>`). Always pass `project_root`. |
+| Route MCP calls through `execute` as `tools.<server>.<tool>` (Code Mode) | Call the configured MCP tools directly (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`; in Grok TUI namespaced as `<server>__<tool>`). Always pass `project_root`. |
 | `custom_context_*`, `project_memory_*`, `lint_*`, `brain_turn`, `blowsh_*` | Same tool names on those servers (`custom_context_x` is server `context` / `x`, `search_memory` is `memory` / `search_memory`, `blowsh_x` is `web` / `x`). |
 | `todowrite` / todolist plugin | Built-in `TodoWrite` tool. No plugin needed. |
 | Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`) | Built-in `/goal` (`CreateGoal`) for long-running objectives. The Kanban task file stays the source of truth for Verification Evidence and QA. |
diff --git a/harnesses/cognitive-lead-cursor/skills/browser-qa/SKILL.md b/harnesses/cognitive-lead-cursor/skills/browser-qa/SKILL.md
new file mode 100644
index 0000000..7d44067
--- /dev/null
+++ b/harnesses/cognitive-lead-cursor/skills/browser-qa/SKILL.md
@@ -0,0 +1,88 @@
+---
+name: browser-qa
+description: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, http://127.0.0.1:8109/mcp) — YAML accessibility snapshots, console/network assertions, media emulation, and responsive checks for local web apps.
+---
+
+# Browser QA & Local Web UI Verification
+
+Use the `browser` MCP server (`http://127.0.0.1:8109/mcp`, pinned Microsoft `@playwright/mcp@0.0.88`, `--headless --isolated`) to verify interactive local web UIs (`127.0.0.1` / `localhost`). Prefer structured YAML accessibility snapshots (`browser_snapshot`) and targeted snapshot searches (`browser_find`) over pixel screenshots for fast, deterministic assertions.
+
+## `browser-qa` vs `blowsh`
+
+| Need | Server & Endpoint | Skill |
+| --- | --- | --- |
+| Interactive local web UI QA (`127.0.0.1` / `localhost`), clicks, forms, console, network, theme/RTL, screenshots | `browser` (`http://127.0.0.1:8109/mcp`) | `browser-qa` |
+| Public-internet web search, JS-rendered fetch, docs crawl, link extraction (SSRF-guarded) | `blowsh` (`http://127.0.0.1:8107/mcp`) | `blowsh` |
+
+## Cross-Harness Naming
+
+| Harness | MCP Server / Tool Prefix |
+| --- | --- |
+| OpenCode | `tools.browser.*` (Code Mode) / `browser_*` |
+| Antigravity | `cognitive-lead_browser` (`call_mcp_tool`) |
+| Cursor | `Mcp(browser:*)` |
+| Grok | `browser` |
+| Gemini CLI | `mcp_browser_*` |
+
+## Verified Tool Reference (`@playwright/mcp@0.0.88`, `tools/list`)
+
+All tool names and required arguments below come verbatim from the live `@playwright/mcp@0.0.88` server:
+
+### Navigation & Lifecycle
+- `browser_navigate` (req: `url`) — Open a local URL.
+- `browser_navigate_back` — Go back in history.
+- `browser_tabs` (req: `action`; opt: `index`, `url`, `isolatedContext`) — List, create, close, or select tabs.
+- `browser_wait_for` (opt: `time`, `text`, `textGone`) — Wait for text to appear/disappear or time to elapse.
+- `browser_close` — Close the browser and all open tabs. **Always run after finishing QA.**
+
+### Inspection & Diagnostics
+- `browser_snapshot` (opt: `target`, `filename`, `depth`, `boxes`) — Capture YAML accessibility tree snapshot (default way to inspect page state and obtain `target` element refs).
+- `browser_find` (opt: `text`, `regex`, `maxResults`, `filename`) — Search the current accessibility snapshot cheaply without dumping the entire tree.
+- `browser_console_messages` (req: `level`; opt: `all`, `filename`) — Collect console messages (`error`, `warning`, `info`, `debug`) from page and service workers.
+- `browser_network_requests` (req: `static`; opt: `filter`, `all`, `filename`) — List up to 1000 recent network requests since load.
+- `browser_network_request` (req: `index`; opt: `part`, `filename`) — Inspect headers/body of one request by number from `browser_network_requests`.
+- `browser_take_screenshot` (req: `scale`; opt: `element`, `target`, `type`, `filename`, `fullPage`, `omitBackground`) — Capture a screenshot only when visual/CSS/Canvas/layout verification is needed.
+
+### Interaction & Emulation
+- `browser_click` (req: `target`; opt: `element`, `doubleClick`, `button`, `modifiers`) — Click an element.
+- `browser_type` (req: `target`, `text`; opt: `element`, `submit`, `slowly`) — Type into an editable field.
+- `browser_fill_form` (req: `fields`) — Fill multiple fields in one call.
+- `browser_select_option` (req: `target`, `values`) — Select option(s) in a dropdown.
+- `browser_hover` (req: `target`) — Hover over an element.
+- `browser_drag` (req: `startTarget`, `endTarget`) — Drag and drop between elements.
+- `browser_press_key` (req: `key`) — Press a keyboard key.
+- `browser_handle_dialog` (req: `accept`; opt: `promptText`) — Accept/dismiss alert, confirm, or prompt dialogs.
+- `browser_file_upload` (opt: `paths`) — Upload local file(s).
+- `browser_drop` (req: `target`; opt: `element`, `paths`, `data`) — Drop files or MIME data onto an element.
+- `browser_resize` (req: `width`, `height`) — Resize viewport (e.g. `1280x800` desktop, `390x844` mobile).
+- `browser_emulate_media` (opt: `colorScheme`, `reducedMotion`, `forcedColors`, `contrast`, `media`) — Toggle dark/light theme, contrast, or reduced motion.
+
+### Evaluation (Avoid Unless Required)
+- `browser_evaluate` (req: `function`; opt: `element`, `target`, `filename`, `format`) — Run a small JS assertion on page/element (e.g. `dir` attribute or computed CSS variable).
+- `browser_run_code_unsafe` (opt: `code`, `filename`) — **RCE-equivalent** arbitrary JS inside the Playwright server process. Do NOT use during standard local UI QA.
+
+## Snapshot-First Local QA Playbook
+
+1. **Navigate:** Call `browser_navigate` with the local target URL (`http://127.0.0.1:<port>/...`).
+2. **Snapshot first:** Call `browser_snapshot` (or `browser_find` on large pages) to read semantic roles, text, and `target` element references.
+3. **Interact deterministically:** Drive buttons, inputs, and forms using exact `target` values from the latest snapshot. Re-snapshot after state changes or route transitions.
+4. **Assert runtime health:** Call `browser_console_messages(level="error")` and `browser_network_requests(static=false)` (drilling into failures with `browser_network_request`) as mandatory verification evidence.
+5. **Check responsive & theme states:** Use `browser_resize` (desktop + mobile) and `browser_emulate_media(colorScheme="dark"|"light")`. Take `browser_take_screenshot(scale=...)` only when visual CSS/Canvas/RTL layout proof is needed.
+6. **Clean up:** Always call `browser_close` when finished so the shared singleton stays lean.
+
+## Security & ZAC Rules
+
+- Never type real production credentials, API keys, or secrets into browser forms.
+- Never spawn unmanaged background Chromium instances outside the `mcp-browser.service` singleton.
+- Never use `browser_run_code_unsafe` unless explicitly authorized for a controlled test.
+- Keep Zero-Autonomous-Commit (ZAC): verification artifacts stay untracked or cleaned up, never committed with `git add`/`git commit`.
+
+## Error → Action
+
+| Symptom | Cause | Action |
+| --- | --- | --- |
+| Connection refused on `127.0.0.1:8109/mcp` | `mcp-browser.service` not started or not provisioned | Report plainly to the Manager; do not silently skip UI verification or start ad-hoc global services |
+| Browser executable missing | Host Playwright Chromium not yet installed | Report the missing Chromium binary (`npx playwright install chromium` is operator-gated) |
+| Element `target` not found / stale | DOM changed after previous snapshot | Run `browser_snapshot` or `browser_find` again and retry once with the fresh `target` |
+| HTTP `403` from `:8109/mcp` | Explicit `--allowed-hosts` mismatch with port | Check `MCP_BROWSER_ALLOWED_HOSTS` in `mcp-browser-server/README.md` (omit by default) |
+| Timeout on local dev server | Target app not listening or slow startup | Verify local target port/service status once before retrying |
diff --git a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
index 185ed56..fd82714 100644
--- a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
@@ -8,7 +8,7 @@ color: cyan
 > **Cursor / Grok Build platform layer (generated; edit the OpenCode source, then run `scripts/build_antigravity_plugin.py`).**
 > The contract below is the OpenCode agent, ported verbatim so no protocol rule is lost. Only the tooling differs. Wherever the contract names an OpenCode tool, use the Cursor equivalent:
 >
-> - Code Mode `execute` with `tools.<server>.<tool>`: call the configured MCP server tools directly (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`; in Grok TUI namespaced as `<server>__<tool>`) with `project_root`. `custom_context_x` is server `context`, tool `x`; `project_memory_x` is `memory`; `blowsh_x` is `web`.
+> - Code Mode `execute` with `tools.<server>.<tool>`: call the configured MCP server tools directly (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`; in Grok TUI namespaced as `<server>__<tool>`) with `project_root`. `custom_context_x` is server `context`, tool `x`; `project_memory_x` is `memory`; `blowsh_x` is `web`.
 > - `todowrite` / `todoread` and the todolist plugin: built-in `TodoWrite`.
 > - Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`): built-in `/goal` (`CreateGoal`). Keep Verification Evidence and QA checks in the Kanban task file.
 > - Smart Compact (`compact_context`, `/magic-*`) and compaction sections: built-in `/compact` and native auto-compact; rely on the active task file for durable state.
@@ -551,7 +551,7 @@ When discovery finishes, extract the `Context-Paths` manifest from its report an

 ## Code Mode Tool Calling Protocol (tools.<server>.<tool>)

-All 7 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, and `telegram`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`. Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).
+All 8 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, `telegram`, and `browser`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`, `tools.browser.*` (`http://127.0.0.1:8109/mcp`, local headless Chromium UI/a11y QA via Playwright MCP; separate from `blowsh` public web research). Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).

 ## Brain Bridge (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

diff --git a/harnesses/cognitive-lead-cursor/skills/testing-verification/SKILL.md b/harnesses/cognitive-lead-cursor/skills/testing-verification/SKILL.md
index 059cea4..92eb180 100644
--- a/harnesses/cognitive-lead-cursor/skills/testing-verification/SKILL.md
+++ b/harnesses/cognitive-lead-cursor/skills/testing-verification/SKILL.md
@@ -25,6 +25,7 @@ Turn "write tests too" from a wish into a gate. Every implementation task ships
 ## Coverage Gates

 - **Diff coverage:** every changed line of behavior code must be executed by at least one new or updated test. Untested changed lines block the task.
+- **Local web UI QA:** when verifying web UI changes (`brain-viewer`, `web-shell`, `mcp-planner`, or downstream web apps), load `browser-qa` to verify accessibility snapshots, console errors, and failed network requests with fresh evidence against the shared loopback Playwright MCP server (`http://127.0.0.1:8109/mcp`).
 - **Error paths:** every new `raise` / error return / exception handler needs a test that triggers it. Happy-path-only suites fail the gate.
 - **One assertion focus:** one behavior per test; name tests `test_<unit>_<condition>_<expectation>`. Multi-assertion mega-tests are a smell — split them.
 - **4-Category Test Matrix & Deterministic Oracles:** Cover `Happy`, `Boundary`, `Negative/Error`, and `Concurrency/Race` (when async or shared state exists) using concrete output, exit-code, and error-type assertions; never weaken assertions, rely on sleep-based timing, or mock away the unit under test.
diff --git a/harnesses/cognitive-lead-gemini/GEMINI.md b/harnesses/cognitive-lead-gemini/GEMINI.md
index 31b0eab..23dc64d 100644
--- a/harnesses/cognitive-lead-gemini/GEMINI.md
+++ b/harnesses/cognitive-lead-gemini/GEMINI.md
@@ -4,7 +4,7 @@ The HQ protocol (`AGENTS.md` and `agents/cognitive-executor.md`) is written for

 | OpenCode contract says                                                     | In Gemini CLI (`gemini`) do this                                                                                                                                    |
 | -------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
-| Route MCP calls through `execute` as `tools.<server>.<tool>` (Code Mode)   | Call the registered MCP tools (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`; matched as `mcp_<server>_<tool>`). Always pass `project_root`.   |
+| Route MCP calls through `execute` as `tools.<server>.<tool>` (Code Mode)   | Call the registered MCP tools (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`; matched as `mcp_<server>_<tool>`). Always pass `project_root`.   |
 | `custom_context_*`, `project_memory_*`, `lint_*`, `brain_turn`, `blowsh_*` | Same tool names on those servers (`custom_context_x` is server `context` / `x`, `search_memory` is `memory` / `search_memory`, `blowsh_x` is `web` / `x`).          |
 | `todowrite` / todolist plugin                                              | Built-in `write_todos` tool (`Ctrl+T` to toggle checklist).                                                                                                         |
 | Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`)                 | Track long-running objectives and Verification Evidence directly in the active `tasks/` Kanban file plus `write_todos` (no built-in `/goal` command in Gemini CLI). |
diff --git a/harnesses/cognitive-lead-gemini/agents/cognitive-discovery.md b/harnesses/cognitive-lead-gemini/agents/cognitive-discovery.md
index 323aabc..f50bc9f 100644
--- a/harnesses/cognitive-lead-gemini/agents/cognitive-discovery.md
+++ b/harnesses/cognitive-lead-gemini/agents/cognitive-discovery.md
@@ -15,7 +15,7 @@ tools:
 > **Gemini CLI (`gemini`) platform layer (generated; edit the OpenCode source, then run `scripts/build_antigravity_plugin.py`).**
 > The contract below is the OpenCode agent, ported verbatim so no protocol rule is lost. Only the tooling differs:
 >
-> - MCP calls: call the registered MCP tools (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`; matched as `mcp_<server>_<tool>`) with `project_root`.
+> - MCP calls: call the registered MCP tools (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`; matched as `mcp_<server>_<tool>`) with `project_root`.
 > - `todowrite`/`todoread`: built-in `write_todos` (`Ctrl+T`). Smart Compact: built-in `/compress`. Goal tracking: Kanban task file + `write_todos`.
 > - `subagent`: built-in `@cognitive-discovery`, `@codebase_investigator`, `@generalist`.
 > - ZAC deny list: `BeforeTool` hook `zac_guard_gemini.py`, `excludeTools`, and Policy Engine `policies/zac.toml`.
diff --git a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
index 332cdae..c7f82b4 100644
--- a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
@@ -8,7 +8,7 @@ model: inherit
 > **Gemini CLI (`gemini`) platform layer (generated; edit the OpenCode source, then run `scripts/build_antigravity_plugin.py`).**
 > The contract below is the OpenCode agent, ported verbatim so no protocol rule is lost. Only the tooling differs:
 >
-> - MCP calls: call the registered MCP tools (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`; matched as `mcp_<server>_<tool>`) with `project_root`.
+> - MCP calls: call the registered MCP tools (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`; matched as `mcp_<server>_<tool>`) with `project_root`.
 > - `todowrite`/`todoread`: built-in `write_todos` (`Ctrl+T`). Smart Compact: built-in `/compress`. Goal tracking: Kanban task file + `write_todos`.
 > - `subagent`: built-in `@cognitive-discovery`, `@codebase_investigator`, `@generalist`.
 > - ZAC deny list: `BeforeTool` hook `zac_guard_gemini.py`, `excludeTools`, and Policy Engine `policies/zac.toml`.
@@ -549,7 +549,7 @@ When discovery finishes, extract the `Context-Paths` manifest from its report an

 ## Code Mode Tool Calling Protocol (tools.<server>.<tool>)

-All 7 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, and `telegram`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`. Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).
+All 8 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, `telegram`, and `browser`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`, `tools.browser.*` (`http://127.0.0.1:8109/mcp`, local headless Chromium UI/a11y QA via Playwright MCP; separate from `blowsh` public web research). Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).

 ## Brain Bridge (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

diff --git a/harnesses/cognitive-lead-gemini/gemini-extension.json b/harnesses/cognitive-lead-gemini/gemini-extension.json
index 3ed3a77..4f3a27b 100644
--- a/harnesses/cognitive-lead-gemini/gemini-extension.json
+++ b/harnesses/cognitive-lead-gemini/gemini-extension.json
@@ -1,9 +1,10 @@
 {
   "name": "cognitive-lead-gemini",
   "version": "0.1.0",
-  "description": "Runs Gemini CLI (gemini and gemini --acp) as a Hands for the Cognitive Lead AI HQ: 7 MCP servers, cognitive-executor and cognitive-discovery agents, 25+1 skills, BeforeTool ZAC hook, Policy Engine rules, and GEMINI.md translation.",
+  "description": "Runs Gemini CLI (gemini and gemini --acp) as a Hands for the Cognitive Lead AI HQ: 8 MCP servers, cognitive-executor and cognitive-discovery agents, 27+1 skills, BeforeTool ZAC hook, Policy Engine rules, and GEMINI.md translation.",
   "contextFileName": "GEMINI.md",
   "excludeTools": [
+    "mcp_browser_browser_run_code_unsafe",
     "run_shell_command(git add)",
     "run_shell_command(git checkout)",
     "run_shell_command(git commit)",
@@ -37,6 +38,10 @@
     "planner": {
       "httpUrl": "http://127.0.0.1:8108/mcp",
       "timeout": 30000
+    },
+    "browser": {
+      "httpUrl": "http://127.0.0.1:8109/mcp",
+      "timeout": 60000
     }
   }
 }
diff --git a/harnesses/cognitive-lead-gemini/policies/zac.toml b/harnesses/cognitive-lead-gemini/policies/zac.toml
index 8c9fd58..c596888 100644
--- a/harnesses/cognitive-lead-gemini/policies/zac.toml
+++ b/harnesses/cognitive-lead-gemini/policies/zac.toml
@@ -22,3 +22,9 @@ commandPrefix = ["git add", "git checkout", "git commit", "git push"]
 decision = "deny"
 priority = 999
 denyMessage = "Zero-Autonomous-Commit: staging goes through the custom_context staging tools and commits only after the Manager says 'Approved for closure'. git mv is allowed for Kanban moves."
+
+[[rule]]
+toolName = "mcp_browser_browser_run_code_unsafe"
+decision = "deny"
+priority = 999
+denyMessage = "browser_run_code_unsafe is RCE-equivalent and denied across Cognitive Lead AI HQ harnesses."
diff --git a/harnesses/cognitive-lead-gemini/prompts/brain.md b/harnesses/cognitive-lead-gemini/prompts/brain.md
index 371f9c6..fa491ee 100644
--- a/harnesses/cognitive-lead-gemini/prompts/brain.md
+++ b/harnesses/cognitive-lead-gemini/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>9.103.0</system_version>
+<system_version>9.104.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -139,6 +139,7 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **database-migration**: Forbid direct schema alterations and force standard migration tools (Alembic, Prisma, Flyway) for safe, repeatable deployments.
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
+- **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
 - **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, modes, approval gates, context maps, and output-recovery contracts. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**
diff --git a/harnesses/cognitive-lead-gemini/prompts/system-prompt.manual.md b/harnesses/cognitive-lead-gemini/prompts/system-prompt.manual.md
index 7a38c47..2a68092 100644
--- a/harnesses/cognitive-lead-gemini/prompts/system-prompt.manual.md
+++ b/harnesses/cognitive-lead-gemini/prompts/system-prompt.manual.md
@@ -1,4 +1,4 @@
-<system_version>9.103.0</system_version>
+<system_version>9.104.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -139,6 +139,7 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **database-migration**: Forbid direct schema alterations and force standard migration tools (Alembic, Prisma, Flyway) for safe, repeatable deployments.
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
+- **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
 - **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, modes, approval gates, context maps, and output-recovery contracts. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**
diff --git a/harnesses/cognitive-lead-gemini/skills/browser-qa/SKILL.md b/harnesses/cognitive-lead-gemini/skills/browser-qa/SKILL.md
new file mode 100644
index 0000000..7d44067
--- /dev/null
+++ b/harnesses/cognitive-lead-gemini/skills/browser-qa/SKILL.md
@@ -0,0 +1,88 @@
+---
+name: browser-qa
+description: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, http://127.0.0.1:8109/mcp) — YAML accessibility snapshots, console/network assertions, media emulation, and responsive checks for local web apps.
+---
+
+# Browser QA & Local Web UI Verification
+
+Use the `browser` MCP server (`http://127.0.0.1:8109/mcp`, pinned Microsoft `@playwright/mcp@0.0.88`, `--headless --isolated`) to verify interactive local web UIs (`127.0.0.1` / `localhost`). Prefer structured YAML accessibility snapshots (`browser_snapshot`) and targeted snapshot searches (`browser_find`) over pixel screenshots for fast, deterministic assertions.
+
+## `browser-qa` vs `blowsh`
+
+| Need | Server & Endpoint | Skill |
+| --- | --- | --- |
+| Interactive local web UI QA (`127.0.0.1` / `localhost`), clicks, forms, console, network, theme/RTL, screenshots | `browser` (`http://127.0.0.1:8109/mcp`) | `browser-qa` |
+| Public-internet web search, JS-rendered fetch, docs crawl, link extraction (SSRF-guarded) | `blowsh` (`http://127.0.0.1:8107/mcp`) | `blowsh` |
+
+## Cross-Harness Naming
+
+| Harness | MCP Server / Tool Prefix |
+| --- | --- |
+| OpenCode | `tools.browser.*` (Code Mode) / `browser_*` |
+| Antigravity | `cognitive-lead_browser` (`call_mcp_tool`) |
+| Cursor | `Mcp(browser:*)` |
+| Grok | `browser` |
+| Gemini CLI | `mcp_browser_*` |
+
+## Verified Tool Reference (`@playwright/mcp@0.0.88`, `tools/list`)
+
+All tool names and required arguments below come verbatim from the live `@playwright/mcp@0.0.88` server:
+
+### Navigation & Lifecycle
+- `browser_navigate` (req: `url`) — Open a local URL.
+- `browser_navigate_back` — Go back in history.
+- `browser_tabs` (req: `action`; opt: `index`, `url`, `isolatedContext`) — List, create, close, or select tabs.
+- `browser_wait_for` (opt: `time`, `text`, `textGone`) — Wait for text to appear/disappear or time to elapse.
+- `browser_close` — Close the browser and all open tabs. **Always run after finishing QA.**
+
+### Inspection & Diagnostics
+- `browser_snapshot` (opt: `target`, `filename`, `depth`, `boxes`) — Capture YAML accessibility tree snapshot (default way to inspect page state and obtain `target` element refs).
+- `browser_find` (opt: `text`, `regex`, `maxResults`, `filename`) — Search the current accessibility snapshot cheaply without dumping the entire tree.
+- `browser_console_messages` (req: `level`; opt: `all`, `filename`) — Collect console messages (`error`, `warning`, `info`, `debug`) from page and service workers.
+- `browser_network_requests` (req: `static`; opt: `filter`, `all`, `filename`) — List up to 1000 recent network requests since load.
+- `browser_network_request` (req: `index`; opt: `part`, `filename`) — Inspect headers/body of one request by number from `browser_network_requests`.
+- `browser_take_screenshot` (req: `scale`; opt: `element`, `target`, `type`, `filename`, `fullPage`, `omitBackground`) — Capture a screenshot only when visual/CSS/Canvas/layout verification is needed.
+
+### Interaction & Emulation
+- `browser_click` (req: `target`; opt: `element`, `doubleClick`, `button`, `modifiers`) — Click an element.
+- `browser_type` (req: `target`, `text`; opt: `element`, `submit`, `slowly`) — Type into an editable field.
+- `browser_fill_form` (req: `fields`) — Fill multiple fields in one call.
+- `browser_select_option` (req: `target`, `values`) — Select option(s) in a dropdown.
+- `browser_hover` (req: `target`) — Hover over an element.
+- `browser_drag` (req: `startTarget`, `endTarget`) — Drag and drop between elements.
+- `browser_press_key` (req: `key`) — Press a keyboard key.
+- `browser_handle_dialog` (req: `accept`; opt: `promptText`) — Accept/dismiss alert, confirm, or prompt dialogs.
+- `browser_file_upload` (opt: `paths`) — Upload local file(s).
+- `browser_drop` (req: `target`; opt: `element`, `paths`, `data`) — Drop files or MIME data onto an element.
+- `browser_resize` (req: `width`, `height`) — Resize viewport (e.g. `1280x800` desktop, `390x844` mobile).
+- `browser_emulate_media` (opt: `colorScheme`, `reducedMotion`, `forcedColors`, `contrast`, `media`) — Toggle dark/light theme, contrast, or reduced motion.
+
+### Evaluation (Avoid Unless Required)
+- `browser_evaluate` (req: `function`; opt: `element`, `target`, `filename`, `format`) — Run a small JS assertion on page/element (e.g. `dir` attribute or computed CSS variable).
+- `browser_run_code_unsafe` (opt: `code`, `filename`) — **RCE-equivalent** arbitrary JS inside the Playwright server process. Do NOT use during standard local UI QA.
+
+## Snapshot-First Local QA Playbook
+
+1. **Navigate:** Call `browser_navigate` with the local target URL (`http://127.0.0.1:<port>/...`).
+2. **Snapshot first:** Call `browser_snapshot` (or `browser_find` on large pages) to read semantic roles, text, and `target` element references.
+3. **Interact deterministically:** Drive buttons, inputs, and forms using exact `target` values from the latest snapshot. Re-snapshot after state changes or route transitions.
+4. **Assert runtime health:** Call `browser_console_messages(level="error")` and `browser_network_requests(static=false)` (drilling into failures with `browser_network_request`) as mandatory verification evidence.
+5. **Check responsive & theme states:** Use `browser_resize` (desktop + mobile) and `browser_emulate_media(colorScheme="dark"|"light")`. Take `browser_take_screenshot(scale=...)` only when visual CSS/Canvas/RTL layout proof is needed.
+6. **Clean up:** Always call `browser_close` when finished so the shared singleton stays lean.
+
+## Security & ZAC Rules
+
+- Never type real production credentials, API keys, or secrets into browser forms.
+- Never spawn unmanaged background Chromium instances outside the `mcp-browser.service` singleton.
+- Never use `browser_run_code_unsafe` unless explicitly authorized for a controlled test.
+- Keep Zero-Autonomous-Commit (ZAC): verification artifacts stay untracked or cleaned up, never committed with `git add`/`git commit`.
+
+## Error → Action
+
+| Symptom | Cause | Action |
+| --- | --- | --- |
+| Connection refused on `127.0.0.1:8109/mcp` | `mcp-browser.service` not started or not provisioned | Report plainly to the Manager; do not silently skip UI verification or start ad-hoc global services |
+| Browser executable missing | Host Playwright Chromium not yet installed | Report the missing Chromium binary (`npx playwright install chromium` is operator-gated) |
+| Element `target` not found / stale | DOM changed after previous snapshot | Run `browser_snapshot` or `browser_find` again and retry once with the fresh `target` |
+| HTTP `403` from `:8109/mcp` | Explicit `--allowed-hosts` mismatch with port | Check `MCP_BROWSER_ALLOWED_HOSTS` in `mcp-browser-server/README.md` (omit by default) |
+| Timeout on local dev server | Target app not listening or slow startup | Verify local target port/service status once before retrying |
diff --git a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
index b713390..5cc10c7 100644
--- a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
@@ -6,7 +6,7 @@ description: Hands for the Cognitive Lead AI HQ in Gemini CLI. Use when executin
 > **Gemini CLI (`gemini`) platform layer (generated; edit the OpenCode source, then run `scripts/build_antigravity_plugin.py`).**
 > The contract below is the OpenCode agent, ported verbatim so no protocol rule is lost. Only the tooling differs:
 >
-> - MCP calls: call the registered MCP tools (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`; matched as `mcp_<server>_<tool>`) with `project_root`.
+> - MCP calls: call the registered MCP tools (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`; matched as `mcp_<server>_<tool>`) with `project_root`.
 > - `todowrite`/`todoread`: built-in `write_todos` (`Ctrl+T`). Smart Compact: built-in `/compress`. Goal tracking: Kanban task file + `write_todos`.
 > - `subagent`: built-in `@cognitive-discovery`, `@codebase_investigator`, `@generalist`.
 > - ZAC deny list: `BeforeTool` hook `zac_guard_gemini.py`, `excludeTools`, and Policy Engine `policies/zac.toml`.
@@ -547,7 +547,7 @@ When discovery finishes, extract the `Context-Paths` manifest from its report an

 ## Code Mode Tool Calling Protocol (tools.<server>.<tool>)

-All 7 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, and `telegram`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`. Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).
+All 8 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, `telegram`, and `browser`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`, `tools.browser.*` (`http://127.0.0.1:8109/mcp`, local headless Chromium UI/a11y QA via Playwright MCP; separate from `blowsh` public web research). Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).

 ## Brain Bridge (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

diff --git a/harnesses/cognitive-lead-gemini/skills/testing-verification/SKILL.md b/harnesses/cognitive-lead-gemini/skills/testing-verification/SKILL.md
index 059cea4..92eb180 100644
--- a/harnesses/cognitive-lead-gemini/skills/testing-verification/SKILL.md
+++ b/harnesses/cognitive-lead-gemini/skills/testing-verification/SKILL.md
@@ -25,6 +25,7 @@ Turn "write tests too" from a wish into a gate. Every implementation task ships
 ## Coverage Gates

 - **Diff coverage:** every changed line of behavior code must be executed by at least one new or updated test. Untested changed lines block the task.
+- **Local web UI QA:** when verifying web UI changes (`brain-viewer`, `web-shell`, `mcp-planner`, or downstream web apps), load `browser-qa` to verify accessibility snapshots, console errors, and failed network requests with fresh evidence against the shared loopback Playwright MCP server (`http://127.0.0.1:8109/mcp`).
 - **Error paths:** every new `raise` / error return / exception handler needs a test that triggers it. Happy-path-only suites fail the gate.
 - **One assertion focus:** one behavior per test; name tests `test_<unit>_<condition>_<expectation>`. Multi-assertion mega-tests are a smell — split them.
 - **4-Category Test Matrix & Deterministic Oracles:** Cover `Happy`, `Boundary`, `Negative/Error`, and `Concurrency/Race` (when async or shared state exists) using concrete output, exit-code, and error-type assertions; never weaken assertions, rely on sleep-based timing, or mock away the unit under test.
diff --git a/harnesses/cognitive-lead-grok/agents/cognitive-brain.md b/harnesses/cognitive-lead-grok/agents/cognitive-brain.md
index a63ad8a..574adf0 100644
--- a/harnesses/cognitive-lead-grok/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-grok/agents/cognitive-brain.md
@@ -6,7 +6,7 @@ tools: []
 agentsMd: false
 ---

-<system_version>9.103.0</system_version>
+<system_version>9.104.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -147,6 +147,7 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **database-migration**: Forbid direct schema alterations and force standard migration tools (Alembic, Prisma, Flyway) for safe, repeatable deployments.
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
+- **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
 - **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, modes, approval gates, context maps, and output-recovery contracts. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**
diff --git a/harnesses/cognitive-lead-grok/agents/cognitive-discovery.md b/harnesses/cognitive-lead-grok/agents/cognitive-discovery.md
index 8f5bf85..219da61 100644
--- a/harnesses/cognitive-lead-grok/agents/cognitive-discovery.md
+++ b/harnesses/cognitive-lead-grok/agents/cognitive-discovery.md
@@ -8,7 +8,7 @@ readonly: true
 > **Grok Build TUI (`grok`) platform layer (generated; edit the OpenCode source, then run `scripts/build_antigravity_plugin.py`).**
 > The contract below is the OpenCode agent, ported verbatim so no protocol rule is lost. Only the tooling differs:
 >
-> - MCP calls: call `<server>__<tool>` (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`) with `project_root`.
+> - MCP calls: call `<server>__<tool>` (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`) with `project_root`.
 > - `todowrite`/`todoread`: built-in `TodoWrite`. Goal plugin: built-in `/goal` (`CreateGoal`). Smart Compact: built-in `/compact`.
 > - `subagent`: built-in subagents (`cognitive-discovery`, `explore`, `general-purpose`).
 > - ZAC deny list: `~/.grok/hooks/zac_guard.json` (`PreToolUse` -> `zac_guard_grok.py`) + `[permission]` rules in `~/.grok/config.toml`.
diff --git a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
index 792aa65..606a920 100644
--- a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
@@ -7,7 +7,7 @@ model: inherit
 > **Grok Build TUI (`grok`) platform layer (generated; edit the OpenCode source, then run `scripts/build_antigravity_plugin.py`).**
 > The contract below is the OpenCode agent, ported verbatim so no protocol rule is lost. Only the tooling differs:
 >
-> - MCP calls: call `<server>__<tool>` (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`) with `project_root`.
+> - MCP calls: call `<server>__<tool>` (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`) with `project_root`.
 > - `todowrite`/`todoread`: built-in `TodoWrite`. Goal plugin: built-in `/goal` (`CreateGoal`). Smart Compact: built-in `/compact`.
 > - `subagent`: built-in subagents (`cognitive-discovery`, `explore`, `general-purpose`).
 > - ZAC deny list: `~/.grok/hooks/zac_guard.json` (`PreToolUse` -> `zac_guard_grok.py`) + `[permission]` rules in `~/.grok/config.toml`.
@@ -548,7 +548,7 @@ When discovery finishes, extract the `Context-Paths` manifest from its report an

 ## Code Mode Tool Calling Protocol (tools.<server>.<tool>)

-All 7 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, and `telegram`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`. Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).
+All 8 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, `telegram`, and `browser`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`, `tools.browser.*` (`http://127.0.0.1:8109/mcp`, local headless Chromium UI/a11y QA via Playwright MCP; separate from `blowsh` public web research). Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).

 ## Brain Bridge (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

diff --git a/harnesses/cognitive-lead-grok/config.toml.template b/harnesses/cognitive-lead-grok/config.toml.template
index be5f294..a089905 100644
--- a/harnesses/cognitive-lead-grok/config.toml.template
+++ b/harnesses/cognitive-lead-grok/config.toml.template
@@ -124,3 +124,7 @@ tool_timeout_sec = 300
 [mcp_servers.planner]
 url = "http://127.0.0.1:8108/mcp"
 tool_timeout_sec = 30
+
+[mcp_servers.browser]
+url = "http://127.0.0.1:8109/mcp"
+tool_timeout_sec = 60
diff --git a/harnesses/cognitive-lead-grok/rules/grok-hands.md b/harnesses/cognitive-lead-grok/rules/grok-hands.md
index 3fdf819..3278597 100644
--- a/harnesses/cognitive-lead-grok/rules/grok-hands.md
+++ b/harnesses/cognitive-lead-grok/rules/grok-hands.md
@@ -2,7 +2,7 @@

 The unified `grok` / `agent` binary loads `cursor-hands.mdc` from `.cursor/rules/` when Cursor rule compatibility is on. This file is only the TUI delta. It does not repeat that table.

-- Call MCP tools as `<server>__<tool>` (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`) and pass `project_root`.
+- Call MCP tools as `<server>__<tool>` (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`) and pass `project_root`.
 - Git deny on this binary is the `PreToolUse` hook `~/.grok/hooks/zac_guard_grok.py` plus `[permission]` (`[[permission.rules]]`) deny rules in `~/.grok/config.toml`.
 - `beforeShellExecution` in `~/.cursor/hooks.json` does not run on this binary. Leave `[features] cursor_hook_entries` off.
 - Skills live in `~/.grok/skills/` and `.grok/skills/`. Keep `~/.agents/skills/` absent while OpenCode runs on the same machine.
diff --git a/harnesses/cognitive-lead-grok/skills/browser-qa/SKILL.md b/harnesses/cognitive-lead-grok/skills/browser-qa/SKILL.md
new file mode 100644
index 0000000..7d44067
--- /dev/null
+++ b/harnesses/cognitive-lead-grok/skills/browser-qa/SKILL.md
@@ -0,0 +1,88 @@
+---
+name: browser-qa
+description: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, http://127.0.0.1:8109/mcp) — YAML accessibility snapshots, console/network assertions, media emulation, and responsive checks for local web apps.
+---
+
+# Browser QA & Local Web UI Verification
+
+Use the `browser` MCP server (`http://127.0.0.1:8109/mcp`, pinned Microsoft `@playwright/mcp@0.0.88`, `--headless --isolated`) to verify interactive local web UIs (`127.0.0.1` / `localhost`). Prefer structured YAML accessibility snapshots (`browser_snapshot`) and targeted snapshot searches (`browser_find`) over pixel screenshots for fast, deterministic assertions.
+
+## `browser-qa` vs `blowsh`
+
+| Need | Server & Endpoint | Skill |
+| --- | --- | --- |
+| Interactive local web UI QA (`127.0.0.1` / `localhost`), clicks, forms, console, network, theme/RTL, screenshots | `browser` (`http://127.0.0.1:8109/mcp`) | `browser-qa` |
+| Public-internet web search, JS-rendered fetch, docs crawl, link extraction (SSRF-guarded) | `blowsh` (`http://127.0.0.1:8107/mcp`) | `blowsh` |
+
+## Cross-Harness Naming
+
+| Harness | MCP Server / Tool Prefix |
+| --- | --- |
+| OpenCode | `tools.browser.*` (Code Mode) / `browser_*` |
+| Antigravity | `cognitive-lead_browser` (`call_mcp_tool`) |
+| Cursor | `Mcp(browser:*)` |
+| Grok | `browser` |
+| Gemini CLI | `mcp_browser_*` |
+
+## Verified Tool Reference (`@playwright/mcp@0.0.88`, `tools/list`)
+
+All tool names and required arguments below come verbatim from the live `@playwright/mcp@0.0.88` server:
+
+### Navigation & Lifecycle
+- `browser_navigate` (req: `url`) — Open a local URL.
+- `browser_navigate_back` — Go back in history.
+- `browser_tabs` (req: `action`; opt: `index`, `url`, `isolatedContext`) — List, create, close, or select tabs.
+- `browser_wait_for` (opt: `time`, `text`, `textGone`) — Wait for text to appear/disappear or time to elapse.
+- `browser_close` — Close the browser and all open tabs. **Always run after finishing QA.**
+
+### Inspection & Diagnostics
+- `browser_snapshot` (opt: `target`, `filename`, `depth`, `boxes`) — Capture YAML accessibility tree snapshot (default way to inspect page state and obtain `target` element refs).
+- `browser_find` (opt: `text`, `regex`, `maxResults`, `filename`) — Search the current accessibility snapshot cheaply without dumping the entire tree.
+- `browser_console_messages` (req: `level`; opt: `all`, `filename`) — Collect console messages (`error`, `warning`, `info`, `debug`) from page and service workers.
+- `browser_network_requests` (req: `static`; opt: `filter`, `all`, `filename`) — List up to 1000 recent network requests since load.
+- `browser_network_request` (req: `index`; opt: `part`, `filename`) — Inspect headers/body of one request by number from `browser_network_requests`.
+- `browser_take_screenshot` (req: `scale`; opt: `element`, `target`, `type`, `filename`, `fullPage`, `omitBackground`) — Capture a screenshot only when visual/CSS/Canvas/layout verification is needed.
+
+### Interaction & Emulation
+- `browser_click` (req: `target`; opt: `element`, `doubleClick`, `button`, `modifiers`) — Click an element.
+- `browser_type` (req: `target`, `text`; opt: `element`, `submit`, `slowly`) — Type into an editable field.
+- `browser_fill_form` (req: `fields`) — Fill multiple fields in one call.
+- `browser_select_option` (req: `target`, `values`) — Select option(s) in a dropdown.
+- `browser_hover` (req: `target`) — Hover over an element.
+- `browser_drag` (req: `startTarget`, `endTarget`) — Drag and drop between elements.
+- `browser_press_key` (req: `key`) — Press a keyboard key.
+- `browser_handle_dialog` (req: `accept`; opt: `promptText`) — Accept/dismiss alert, confirm, or prompt dialogs.
+- `browser_file_upload` (opt: `paths`) — Upload local file(s).
+- `browser_drop` (req: `target`; opt: `element`, `paths`, `data`) — Drop files or MIME data onto an element.
+- `browser_resize` (req: `width`, `height`) — Resize viewport (e.g. `1280x800` desktop, `390x844` mobile).
+- `browser_emulate_media` (opt: `colorScheme`, `reducedMotion`, `forcedColors`, `contrast`, `media`) — Toggle dark/light theme, contrast, or reduced motion.
+
+### Evaluation (Avoid Unless Required)
+- `browser_evaluate` (req: `function`; opt: `element`, `target`, `filename`, `format`) — Run a small JS assertion on page/element (e.g. `dir` attribute or computed CSS variable).
+- `browser_run_code_unsafe` (opt: `code`, `filename`) — **RCE-equivalent** arbitrary JS inside the Playwright server process. Do NOT use during standard local UI QA.
+
+## Snapshot-First Local QA Playbook
+
+1. **Navigate:** Call `browser_navigate` with the local target URL (`http://127.0.0.1:<port>/...`).
+2. **Snapshot first:** Call `browser_snapshot` (or `browser_find` on large pages) to read semantic roles, text, and `target` element references.
+3. **Interact deterministically:** Drive buttons, inputs, and forms using exact `target` values from the latest snapshot. Re-snapshot after state changes or route transitions.
+4. **Assert runtime health:** Call `browser_console_messages(level="error")` and `browser_network_requests(static=false)` (drilling into failures with `browser_network_request`) as mandatory verification evidence.
+5. **Check responsive & theme states:** Use `browser_resize` (desktop + mobile) and `browser_emulate_media(colorScheme="dark"|"light")`. Take `browser_take_screenshot(scale=...)` only when visual CSS/Canvas/RTL layout proof is needed.
+6. **Clean up:** Always call `browser_close` when finished so the shared singleton stays lean.
+
+## Security & ZAC Rules
+
+- Never type real production credentials, API keys, or secrets into browser forms.
+- Never spawn unmanaged background Chromium instances outside the `mcp-browser.service` singleton.
+- Never use `browser_run_code_unsafe` unless explicitly authorized for a controlled test.
+- Keep Zero-Autonomous-Commit (ZAC): verification artifacts stay untracked or cleaned up, never committed with `git add`/`git commit`.
+
+## Error → Action
+
+| Symptom | Cause | Action |
+| --- | --- | --- |
+| Connection refused on `127.0.0.1:8109/mcp` | `mcp-browser.service` not started or not provisioned | Report plainly to the Manager; do not silently skip UI verification or start ad-hoc global services |
+| Browser executable missing | Host Playwright Chromium not yet installed | Report the missing Chromium binary (`npx playwright install chromium` is operator-gated) |
+| Element `target` not found / stale | DOM changed after previous snapshot | Run `browser_snapshot` or `browser_find` again and retry once with the fresh `target` |
+| HTTP `403` from `:8109/mcp` | Explicit `--allowed-hosts` mismatch with port | Check `MCP_BROWSER_ALLOWED_HOSTS` in `mcp-browser-server/README.md` (omit by default) |
+| Timeout on local dev server | Target app not listening or slow startup | Verify local target port/service status once before retrying |
diff --git a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
index 1bbee1a..60ce87b 100644
--- a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
@@ -6,7 +6,7 @@ description: Hands for the Cognitive Lead AI HQ in Grok Build Terminal UI. Use w
 > **Grok Build TUI (`grok`) platform layer (generated; edit the OpenCode source, then run `scripts/build_antigravity_plugin.py`).**
 > The contract below is the OpenCode agent, ported verbatim so no protocol rule is lost. Only the tooling differs:
 >
-> - MCP calls: call `<server>__<tool>` (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`) with `project_root`.
+> - MCP calls: call `<server>__<tool>` (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`) with `project_root`.
 > - `todowrite`/`todoread`: built-in `TodoWrite`. Goal plugin: built-in `/goal` (`CreateGoal`). Smart Compact: built-in `/compact`.
 > - `subagent`: built-in subagents (`cognitive-discovery`, `explore`, `general-purpose`).
 > - ZAC deny list: `~/.grok/hooks/zac_guard.json` (`PreToolUse` -> `zac_guard_grok.py`) + `[permission]` rules in `~/.grok/config.toml`.
@@ -547,7 +547,7 @@ When discovery finishes, extract the `Context-Paths` manifest from its report an

 ## Code Mode Tool Calling Protocol (tools.<server>.<tool>)

-All 7 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, and `telegram`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`. Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).
+All 8 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, `telegram`, and `browser`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`, `tools.browser.*` (`http://127.0.0.1:8109/mcp`, local headless Chromium UI/a11y QA via Playwright MCP; separate from `blowsh` public web research). Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).

 ## Brain Bridge (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

diff --git a/harnesses/cognitive-lead-grok/skills/testing-verification/SKILL.md b/harnesses/cognitive-lead-grok/skills/testing-verification/SKILL.md
index 059cea4..92eb180 100644
--- a/harnesses/cognitive-lead-grok/skills/testing-verification/SKILL.md
+++ b/harnesses/cognitive-lead-grok/skills/testing-verification/SKILL.md
@@ -25,6 +25,7 @@ Turn "write tests too" from a wish into a gate. Every implementation task ships
 ## Coverage Gates

 - **Diff coverage:** every changed line of behavior code must be executed by at least one new or updated test. Untested changed lines block the task.
+- **Local web UI QA:** when verifying web UI changes (`brain-viewer`, `web-shell`, `mcp-planner`, or downstream web apps), load `browser-qa` to verify accessibility snapshots, console errors, and failed network requests with fresh evidence against the shared loopback Playwright MCP server (`http://127.0.0.1:8109/mcp`).
 - **Error paths:** every new `raise` / error return / exception handler needs a test that triggers it. Happy-path-only suites fail the gate.
 - **One assertion focus:** one behavior per test; name tests `test_<unit>_<condition>_<expectation>`. Multi-assertion mega-tests are a smell — split them.
 - **4-Category Test Matrix & Deterministic Oracles:** Cover `Happy`, `Boundary`, `Negative/Error`, and `Concurrency/Race` (when async or shared state exists) using concrete output, exit-code, and error-type assertions; never weaken assertions, rely on sleep-based timing, or mock away the unit under test.
diff --git a/harnesses/cognitive-lead-muse/mcp.json b/harnesses/cognitive-lead-muse/mcp.json
index fde7f95..aec1f47 100644
--- a/harnesses/cognitive-lead-muse/mcp.json
+++ b/harnesses/cognitive-lead-muse/mcp.json
@@ -20,6 +20,9 @@
     },
     "planner": {
       "url": "http://127.0.0.1:8108/mcp"
+    },
+    "browser": {
+      "url": "http://127.0.0.1:8109/mcp"
     }
   }
 }
diff --git a/harnesses/cognitive-lead-muse/prompts/brain.md b/harnesses/cognitive-lead-muse/prompts/brain.md
index 371f9c6..fa491ee 100644
--- a/harnesses/cognitive-lead-muse/prompts/brain.md
+++ b/harnesses/cognitive-lead-muse/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>9.103.0</system_version>
+<system_version>9.104.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -139,6 +139,7 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **database-migration**: Forbid direct schema alterations and force standard migration tools (Alembic, Prisma, Flyway) for safe, repeatable deployments.
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
+- **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
 - **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, modes, approval gates, context maps, and output-recovery contracts. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**
diff --git a/harnesses/cognitive-lead-muse/prompts/system-prompt.manual.md b/harnesses/cognitive-lead-muse/prompts/system-prompt.manual.md
index 7a38c47..2a68092 100644
--- a/harnesses/cognitive-lead-muse/prompts/system-prompt.manual.md
+++ b/harnesses/cognitive-lead-muse/prompts/system-prompt.manual.md
@@ -1,4 +1,4 @@
-<system_version>9.103.0</system_version>
+<system_version>9.104.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -139,6 +139,7 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **database-migration**: Forbid direct schema alterations and force standard migration tools (Alembic, Prisma, Flyway) for safe, repeatable deployments.
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
+- **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
 - **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, modes, approval gates, context maps, and output-recovery contracts. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**
diff --git a/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md b/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md
index 9c78443..43bdd0c 100644
--- a/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md
@@ -7,7 +7,7 @@ permissions:
     effect: deny
 ---

-<system_version>9.103.0</system_version>
+<system_version>9.104.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -148,6 +148,7 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **database-migration**: Forbid direct schema alterations and force standard migration tools (Alembic, Prisma, Flyway) for safe, repeatable deployments.
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
+- **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
 - **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, modes, approval gates, context maps, and output-recovery contracts. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**
diff --git a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
index f3c368f..89ba82c 100644
--- a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
@@ -586,7 +586,7 @@ When discovery finishes, extract the `Context-Paths` manifest from its report an

 ## Code Mode Tool Calling Protocol (tools.<server>.<tool>)

-All 7 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, and `telegram`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`. Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).
+All 8 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, `telegram`, and `browser`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`, `tools.browser.*` (`http://127.0.0.1:8109/mcp`, local headless Chromium UI/a11y QA via Playwright MCP; separate from `blowsh` public web research). Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).

 ## Brain Bridge (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

diff --git a/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md b/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md
index 9c78443..43bdd0c 100644
--- a/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md
@@ -7,7 +7,7 @@ permissions:
     effect: deny
 ---

-<system_version>9.103.0</system_version>
+<system_version>9.104.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -148,6 +148,7 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **database-migration**: Forbid direct schema alterations and force standard migration tools (Alembic, Prisma, Flyway) for safe, repeatable deployments.
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
+- **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
 - **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, modes, approval gates, context maps, and output-recovery contracts. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**
diff --git a/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md b/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md
index 9c78443..43bdd0c 100644
--- a/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md
@@ -7,7 +7,7 @@ permissions:
     effect: deny
 ---

-<system_version>9.103.0</system_version>
+<system_version>9.104.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -148,6 +148,7 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **database-migration**: Forbid direct schema alterations and force standard migration tools (Alembic, Prisma, Flyway) for safe, repeatable deployments.
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
+- **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
 - **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, modes, approval gates, context maps, and output-recovery contracts. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**
diff --git a/harnesses/cognitive-lead-opencode/opencode.json.template b/harnesses/cognitive-lead-opencode/opencode.json.template
index af2310a..c43c7ab 100644
--- a/harnesses/cognitive-lead-opencode/opencode.json.template
+++ b/harnesses/cognitive-lead-opencode/opencode.json.template
@@ -43,6 +43,12 @@
       "url": "http://127.0.0.1:8108/mcp",
       "enabled": true,
       "timeout": 30000
+    },
+    "browser": {
+      "type": "remote",
+      "url": "http://127.0.0.1:8109/mcp",
+      "enabled": true,
+      "timeout": 60000
     }
   },
   "permission": {
@@ -74,6 +80,9 @@
     "blowsh_*": "allow",
     "telegram_*": "allow",
     "brain_turn": "allow",
-    "planner_*": "allow"
+    "planner_*": "allow",
+    "browser_*": "allow",
+    "browser_run_code_unsafe": "deny",
+    "browser_browser_run_code_unsafe": "deny"
   }
 }
diff --git a/harnesses/cognitive-lead-opencode/skills/browser-qa/SKILL.md b/harnesses/cognitive-lead-opencode/skills/browser-qa/SKILL.md
new file mode 100644
index 0000000..7d44067
--- /dev/null
+++ b/harnesses/cognitive-lead-opencode/skills/browser-qa/SKILL.md
@@ -0,0 +1,88 @@
+---
+name: browser-qa
+description: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, http://127.0.0.1:8109/mcp) — YAML accessibility snapshots, console/network assertions, media emulation, and responsive checks for local web apps.
+---
+
+# Browser QA & Local Web UI Verification
+
+Use the `browser` MCP server (`http://127.0.0.1:8109/mcp`, pinned Microsoft `@playwright/mcp@0.0.88`, `--headless --isolated`) to verify interactive local web UIs (`127.0.0.1` / `localhost`). Prefer structured YAML accessibility snapshots (`browser_snapshot`) and targeted snapshot searches (`browser_find`) over pixel screenshots for fast, deterministic assertions.
+
+## `browser-qa` vs `blowsh`
+
+| Need | Server & Endpoint | Skill |
+| --- | --- | --- |
+| Interactive local web UI QA (`127.0.0.1` / `localhost`), clicks, forms, console, network, theme/RTL, screenshots | `browser` (`http://127.0.0.1:8109/mcp`) | `browser-qa` |
+| Public-internet web search, JS-rendered fetch, docs crawl, link extraction (SSRF-guarded) | `blowsh` (`http://127.0.0.1:8107/mcp`) | `blowsh` |
+
+## Cross-Harness Naming
+
+| Harness | MCP Server / Tool Prefix |
+| --- | --- |
+| OpenCode | `tools.browser.*` (Code Mode) / `browser_*` |
+| Antigravity | `cognitive-lead_browser` (`call_mcp_tool`) |
+| Cursor | `Mcp(browser:*)` |
+| Grok | `browser` |
+| Gemini CLI | `mcp_browser_*` |
+
+## Verified Tool Reference (`@playwright/mcp@0.0.88`, `tools/list`)
+
+All tool names and required arguments below come verbatim from the live `@playwright/mcp@0.0.88` server:
+
+### Navigation & Lifecycle
+- `browser_navigate` (req: `url`) — Open a local URL.
+- `browser_navigate_back` — Go back in history.
+- `browser_tabs` (req: `action`; opt: `index`, `url`, `isolatedContext`) — List, create, close, or select tabs.
+- `browser_wait_for` (opt: `time`, `text`, `textGone`) — Wait for text to appear/disappear or time to elapse.
+- `browser_close` — Close the browser and all open tabs. **Always run after finishing QA.**
+
+### Inspection & Diagnostics
+- `browser_snapshot` (opt: `target`, `filename`, `depth`, `boxes`) — Capture YAML accessibility tree snapshot (default way to inspect page state and obtain `target` element refs).
+- `browser_find` (opt: `text`, `regex`, `maxResults`, `filename`) — Search the current accessibility snapshot cheaply without dumping the entire tree.
+- `browser_console_messages` (req: `level`; opt: `all`, `filename`) — Collect console messages (`error`, `warning`, `info`, `debug`) from page and service workers.
+- `browser_network_requests` (req: `static`; opt: `filter`, `all`, `filename`) — List up to 1000 recent network requests since load.
+- `browser_network_request` (req: `index`; opt: `part`, `filename`) — Inspect headers/body of one request by number from `browser_network_requests`.
+- `browser_take_screenshot` (req: `scale`; opt: `element`, `target`, `type`, `filename`, `fullPage`, `omitBackground`) — Capture a screenshot only when visual/CSS/Canvas/layout verification is needed.
+
+### Interaction & Emulation
+- `browser_click` (req: `target`; opt: `element`, `doubleClick`, `button`, `modifiers`) — Click an element.
+- `browser_type` (req: `target`, `text`; opt: `element`, `submit`, `slowly`) — Type into an editable field.
+- `browser_fill_form` (req: `fields`) — Fill multiple fields in one call.
+- `browser_select_option` (req: `target`, `values`) — Select option(s) in a dropdown.
+- `browser_hover` (req: `target`) — Hover over an element.
+- `browser_drag` (req: `startTarget`, `endTarget`) — Drag and drop between elements.
+- `browser_press_key` (req: `key`) — Press a keyboard key.
+- `browser_handle_dialog` (req: `accept`; opt: `promptText`) — Accept/dismiss alert, confirm, or prompt dialogs.
+- `browser_file_upload` (opt: `paths`) — Upload local file(s).
+- `browser_drop` (req: `target`; opt: `element`, `paths`, `data`) — Drop files or MIME data onto an element.
+- `browser_resize` (req: `width`, `height`) — Resize viewport (e.g. `1280x800` desktop, `390x844` mobile).
+- `browser_emulate_media` (opt: `colorScheme`, `reducedMotion`, `forcedColors`, `contrast`, `media`) — Toggle dark/light theme, contrast, or reduced motion.
+
+### Evaluation (Avoid Unless Required)
+- `browser_evaluate` (req: `function`; opt: `element`, `target`, `filename`, `format`) — Run a small JS assertion on page/element (e.g. `dir` attribute or computed CSS variable).
+- `browser_run_code_unsafe` (opt: `code`, `filename`) — **RCE-equivalent** arbitrary JS inside the Playwright server process. Do NOT use during standard local UI QA.
+
+## Snapshot-First Local QA Playbook
+
+1. **Navigate:** Call `browser_navigate` with the local target URL (`http://127.0.0.1:<port>/...`).
+2. **Snapshot first:** Call `browser_snapshot` (or `browser_find` on large pages) to read semantic roles, text, and `target` element references.
+3. **Interact deterministically:** Drive buttons, inputs, and forms using exact `target` values from the latest snapshot. Re-snapshot after state changes or route transitions.
+4. **Assert runtime health:** Call `browser_console_messages(level="error")` and `browser_network_requests(static=false)` (drilling into failures with `browser_network_request`) as mandatory verification evidence.
+5. **Check responsive & theme states:** Use `browser_resize` (desktop + mobile) and `browser_emulate_media(colorScheme="dark"|"light")`. Take `browser_take_screenshot(scale=...)` only when visual CSS/Canvas/RTL layout proof is needed.
+6. **Clean up:** Always call `browser_close` when finished so the shared singleton stays lean.
+
+## Security & ZAC Rules
+
+- Never type real production credentials, API keys, or secrets into browser forms.
+- Never spawn unmanaged background Chromium instances outside the `mcp-browser.service` singleton.
+- Never use `browser_run_code_unsafe` unless explicitly authorized for a controlled test.
+- Keep Zero-Autonomous-Commit (ZAC): verification artifacts stay untracked or cleaned up, never committed with `git add`/`git commit`.
+
+## Error → Action
+
+| Symptom | Cause | Action |
+| --- | --- | --- |
+| Connection refused on `127.0.0.1:8109/mcp` | `mcp-browser.service` not started or not provisioned | Report plainly to the Manager; do not silently skip UI verification or start ad-hoc global services |
+| Browser executable missing | Host Playwright Chromium not yet installed | Report the missing Chromium binary (`npx playwright install chromium` is operator-gated) |
+| Element `target` not found / stale | DOM changed after previous snapshot | Run `browser_snapshot` or `browser_find` again and retry once with the fresh `target` |
+| HTTP `403` from `:8109/mcp` | Explicit `--allowed-hosts` mismatch with port | Check `MCP_BROWSER_ALLOWED_HOSTS` in `mcp-browser-server/README.md` (omit by default) |
+| Timeout on local dev server | Target app not listening or slow startup | Verify local target port/service status once before retrying |
diff --git a/harnesses/cognitive-lead-opencode/skills/testing-verification/SKILL.md b/harnesses/cognitive-lead-opencode/skills/testing-verification/SKILL.md
index 059cea4..92eb180 100644
--- a/harnesses/cognitive-lead-opencode/skills/testing-verification/SKILL.md
+++ b/harnesses/cognitive-lead-opencode/skills/testing-verification/SKILL.md
@@ -25,6 +25,7 @@ Turn "write tests too" from a wish into a gate. Every implementation task ships
 ## Coverage Gates

 - **Diff coverage:** every changed line of behavior code must be executed by at least one new or updated test. Untested changed lines block the task.
+- **Local web UI QA:** when verifying web UI changes (`brain-viewer`, `web-shell`, `mcp-planner`, or downstream web apps), load `browser-qa` to verify accessibility snapshots, console errors, and failed network requests with fresh evidence against the shared loopback Playwright MCP server (`http://127.0.0.1:8109/mcp`).
 - **Error paths:** every new `raise` / error return / exception handler needs a test that triggers it. Happy-path-only suites fail the gate.
 - **One assertion focus:** one behavior per test; name tests `test_<unit>_<condition>_<expectation>`. Multi-assertion mega-tests are a smell — split them.
 - **4-Category Test Matrix & Deterministic Oracles:** Cover `Happy`, `Boundary`, `Negative/Error`, and `Concurrency/Race` (when async or shared state exists) using concrete output, exit-code, and error-type assertions; never weaken assertions, rely on sleep-based timing, or mock away the unit under test.
diff --git a/mcp-browser-server/.gitignore b/mcp-browser-server/.gitignore
new file mode 100644
index 0000000..31d8ac9
--- /dev/null
+++ b/mcp-browser-server/.gitignore
@@ -0,0 +1,5 @@
+node_modules/
+package-lock.json
+.npm-cache/
+output/
+*.log
diff --git a/mcp-browser-server/DECISIONS.md b/mcp-browser-server/DECISIONS.md
new file mode 100644
index 0000000..8ad2fa9
--- /dev/null
+++ b/mcp-browser-server/DECISIONS.md
@@ -0,0 +1,16 @@
+# Architectural Decisions: mcp-browser-server
+
+## [2026-12-19] ADR-001: Pin `@playwright/mcp@0.0.88` on loopback Streamable HTTP `:8109`
+
+- **Context:** Agents need interactive headless Chromium verification (accessibility-tree snapshots, console errors, network status/headers, media/theme emulation, and optional screenshots) for local web UIs (`brain-viewer`, `web-shell`, `mcp-planner`, and downstream apps). `blowsh` (`:8107`) is strictly read-only public-web search/crawl behind SSRF guards and cannot reach host `127.0.0.1` or perform interactive UI assertions.
+- **Decision:** Adopt Option O1 — pinned Microsoft `@playwright/mcp@0.0.88` (`node_modules/.bin/playwright-mcp`) wrapped by DSP launcher `run-browser-mcp.sh` and `services/mcp-browser.service` on `http://127.0.0.1:8109/mcp` with `--headless --isolated`, `MemoryMax=1536M`, and `TasksMax=256`. Rejected alternatives:
+  - **O2 (`pinchtab`):** Go HTTP server with strong defaults, but its MCP bridge (`pinchtab-mcp`) is `stdio` rather than native Streamable HTTP.
+  - **O3 (`chrome-devtools-mcp`):** `stdio`-only default requiring a custom HTTP proxy wrapper.
+  - **O4 (`lightpanda` / `agent-browser`):** Lightpanda lacks full Chromium CSS layout, Canvas/WebGL, and screenshot fidelity; `agent-browser` is CLI-first `stdio`.
+  - **Retired `@josuegalre/openchamber-server-browser`:** Coupled to removed OpenChamber UI; stays purged.
+- **Tradeoffs:**
+  - `T1`: Active Chromium RAM (~200–500 MB) bounded via systemd `MemoryMax=1536M` and `TasksMax=256`.
+  - `T2`: Host provisioning (`~/.config/`, Chromium binary download, systemd enable/start) deferred to an explicit post-closure operator pass; workspace install skips browser download (`PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1`) while still verifying live MCP `initialize` + `tools/list`.
+  - `T3`: Local UI QA (`:8109`) remains strictly isolated from public-internet `blowsh` (`:8107`).
+- **Consequences:** All 8 harnesses gain one shared loopback Streamable HTTP `browser` MCP server with zero per-agent browser spawn overhead and exact `tools/list` parity verified in `tests/test_browser_mcp.py`.
+- **Rollback:** Revert the Task 494 changes across `mcp-browser-server/`, `services/mcp-browser.service`, `skill-templates/browser-qa/`, `agents/cognitive-executor.md`, `opencode.json`, `harnesses/`, `scripts/build_antigravity_plugin.py`, and `prompts/fragments/`, then remove untracked `mcp-browser-server/node_modules/`.
diff --git a/mcp-browser-server/README.md b/mcp-browser-server/README.md
new file mode 100644
index 0000000..1004193
--- /dev/null
+++ b/mcp-browser-server/README.md
@@ -0,0 +1,88 @@
+# Slice: mcp-browser-server
+
+## Duties
+
+Loopback Streamable HTTP wrapper around pinned Microsoft `@playwright/mcp@0.0.88` (`http://127.0.0.1:8109/mcp`) for headless Chromium UI verification, YAML accessibility-tree snapshots, console/network assertions, and optional visual screenshots against local web applications.
+
+Stays strictly separate from `blowsh` (`http://127.0.0.1:8107/mcp`), which handles public-internet search, fetch, and crawl behind SSRF guards.
+
+## Files
+
+- `package.json` — Pins `@playwright/mcp` to `0.0.88` (`node_modules/.bin/playwright-mcp`, `engines.node >=20` in upstream package).
+- `.gitignore` — Excludes `node_modules/`, `package-lock.json`, `.npm-cache/`, `output/`, and `*.log`.
+- `run-browser-mcp.sh` — Defensive-Shell-Protocol launcher (`set -euo pipefail`, zero `2>/dev/null`), enforcing loopback host (`127.0.0.1`/`::1`), unprivileged port bounds (`1024..65535`), strict override validation, and `--dry-run`.
+- `README.md` — This file.
+- `DECISIONS.md` — Architectural decision records (`ADR-001`).
+
+## Verified CLI Flags & Environment Contract
+
+Verified directly against `mcp-browser-server/node_modules/.bin/playwright-mcp --help` (`@playwright/mcp@0.0.88`, server `Playwright 1.67.0-alpha-2026-12-17`, MCP protocol `2025-03-26`):
+
+| Env var | Launcher flag | Default | Notes |
+| --- | --- | --- | --- |
+| `MCP_BROWSER_HOST` | `--host` | `127.0.0.1` | Strictly `127.0.0.1` or `::1`; anything else exits `2`. |
+| `MCP_BROWSER_PORT` | `--port` | `8109` | Strictly `1024..65535` without leading zero. |
+| *(always on)* | `--headless` | enabled | Runs Chromium headless. |
+| *(always on)* | `--isolated` | enabled | Ephemeral in-memory browser profile; nothing persisted to disk. |
+| `MCP_BROWSER_ALLOWED_HOSTS` | `--allowed-hosts` | *(omitted)* | Optional comma-separated explicit `host[:port]` list (rejects wildcard `*`, leading `-`, empty items). Omitted by default because upstream matches `Host` including port when overridden, whereas the built-in default safely permits `localhost`, loopback IPs, and `--host`. |
+| `MCP_BROWSER_ALLOWED_ORIGINS` | `--allowed-origins` | *(omitted)* | Optional semicolon-separated explicit `http://` or `https://` origins (rejects `file://`, leading `-`, empty segments, whitespace, shell metacharacters). |
+| `MCP_BROWSER_VIEWPORT` | `--viewport-size` | *(omitted)* | Optional `WxH` pixels (e.g. `1280x800`). |
+| `MCP_BROWSER_BIN` | *(argv[0])* | `node_modules/.bin/playwright-mcp` | Optional explicit executable override. |
+
+## Verified MCP Tool Catalog (`tools/list`, 25 tools)
+
+Every tool below was captured live from `POST http://127.0.0.1:<port>/mcp` (`tools/list`) on `@playwright/mcp@0.0.88`:
+
+### Navigation & Lifecycle
+- `browser_navigate` (req: `url`) — Navigate to a URL.
+- `browser_navigate_back` — Go back in history.
+- `browser_tabs` (req: `action`; props: `action`, `index`, `url`, `isolatedContext`) — List, create, close, or select tabs.
+- `browser_wait_for` (props: `time`, `text`, `textGone`) — Wait for text/time condition.
+- `browser_close` — Close the browser and all open tabs.
+
+### Inspection & Diagnostics
+- `browser_snapshot` (props: `target`, `filename`, `depth`, `boxes`) — Capture YAML accessibility tree snapshot (preferred over screenshots).
+- `browser_find` (props: `text`, `regex`, `maxResults`, `filename`) — Search current accessibility snapshot cheaply by text or regex.
+- `browser_console_messages` (req: `level`; props: `level`, `all`, `filename`) — Return console messages from page and service workers.
+- `browser_network_requests` (req: `static`; props: `static`, `filter`, `all`, `filename`) — List up to 1000 recent network requests.
+- `browser_network_request` (req: `index`; props: `index`, `part`, `filename`) — Inspect headers/body of one numbered request.
+- `browser_take_screenshot` (req: `scale`; props: `element`, `target`, `type`, `filename`, `fullPage`, `scale`, `omitBackground`) — Capture PNG/JPEG screenshot.
+
+### Interaction & Emulation
+- `browser_click` (req: `target`; props: `element`, `target`, `doubleClick`, `button`, `modifiers`) — Click an element.
+- `browser_type` (req: `target`, `text`; props: `element`, `target`, `text`, `submit`, `slowly`) — Type into editable element.
+- `browser_fill_form` (req: `fields`) — Fill multiple form fields.
+- `browser_select_option` (req: `target`, `values`) — Select dropdown option(s).
+- `browser_hover` (req: `target`) — Hover over element.
+- `browser_drag` (req: `startTarget`, `endTarget`) — Drag and drop between elements.
+- `browser_press_key` (req: `key`) — Press a keyboard key.
+- `browser_handle_dialog` (req: `accept`; props: `accept`, `promptText`) — Handle alert/confirm/prompt dialog.
+- `browser_file_upload` (props: `paths`) — Upload file(s).
+- `browser_drop` (req: `target`; props: `element`, `target`, `paths`, `data`) — Drop files or MIME data onto element.
+- `browser_resize` (req: `width`, `height`) — Resize browser viewport.
+- `browser_emulate_media` (props: `colorScheme`, `reducedMotion`, `forcedColors`, `contrast`, `media`) — Emulate CSS media features (light/dark, contrast, reduced motion).
+
+### Evaluation (Use With Caution)
+- `browser_evaluate` (req: `function`; props: `element`, `target`, `function`, `filename`, `format`) — Evaluate JS expression on page/element.
+- `browser_run_code_unsafe` (props: `code`, `filename`) — **RCE-equivalent** arbitrary JS inside the Playwright server process. Avoid during standard local UI QA.
+
+## Security & Isolation
+
+- Loopback-only (`127.0.0.1` or `::1`), zero auth on loopback, consistent with all sibling MCP singletons.
+- `--headless` and `--isolated` prevent disk profile leaks and cross-run cookie contamination.
+- `services/mcp-browser.service` bounds Chromium via `MemoryMax=1536M` and `TasksMax=256`.
+- Local-only UI QA (`:8109`) never shares runtime or cookies with `blowsh` (`:8107`).
+- Never store credentials in the unit file or commit `node_modules/`.
+- `@playwright/mcp@0.0.88` ships no CLI flag to remove `browser_run_code_unsafe`, so defense-in-depth denies it at the harness permission layer (`opencode.json`, `harnesses/cognitive-lead-opencode/opencode.json.template`, `harnesses/cognitive-lead-agy/settings.json.template`, `harnesses/cognitive-lead-cursor/cli-config.permissions.json`, `harnesses/cognitive-lead-gemini/gemini-extension.json`, and `harnesses/cognitive-lead-gemini/policies/zac.toml`).
+
+## Key Risks & Invariants
+
+- Do not pass `--allowed-hosts localhost,127.0.0.1` without ports — `@playwright/mcp@0.0.88` rejects `Host: 127.0.0.1:<port>` with HTTP `403`. Rely on the built-in default or pass explicit `host:port` entries.
+- Always call `browser_close` after QA runs so the shared singleton does not accumulate idle tabs.
+
+## Host Provisioning (Post-Closure Operator Runbook)
+
+1. Sync `mcp-browser-server/` and `services/mcp-browser.service` to `~/.config/opencode/` and `~/.config/systemd/user/`.
+2. Install packages (`npm install --no-package-lock`) and Chromium (`npx playwright install chromium`).
+3. Verify `bash ~/.config/opencode/mcp-browser-server/run-browser-mcp.sh --dry-run`.
+4. Enable and start: `systemctl --user daemon-reload && systemctl --user enable --now mcp-browser.service`.
diff --git a/mcp-browser-server/package.json b/mcp-browser-server/package.json
new file mode 100644
index 0000000..19b21cd
--- /dev/null
+++ b/mcp-browser-server/package.json
@@ -0,0 +1,16 @@
+{
+  "name": "cognitive-lead-mcp-browser-server",
+  "version": "1.0.0",
+  "private": true,
+  "description": "Pinned Microsoft Playwright MCP loopback Streamable HTTP server wrapper for cognitive-lead-hq",
+  "engines": {
+    "node": ">=20"
+  },
+  "dependencies": {
+    "@playwright/mcp": "0.0.88"
+  },
+  "scripts": {
+    "start": "bash ./run-browser-mcp.sh",
+    "dry-run": "bash ./run-browser-mcp.sh --dry-run"
+  }
+}
diff --git a/mcp-browser-server/run-browser-mcp.sh b/mcp-browser-server/run-browser-mcp.sh
new file mode 100755
index 0000000..8e634af
--- /dev/null
+++ b/mcp-browser-server/run-browser-mcp.sh
@@ -0,0 +1,109 @@
+#!/usr/bin/env bash
+# Sibling Docs: mcp-browser-server/README.md | Decisions: mcp-browser-server/DECISIONS.md
+#
+# Hardened Defensive-Shell-Protocol launcher for the pinned Microsoft
+# @playwright/mcp@0.0.88 loopback Streamable HTTP MCP singleton.
+#
+# Environment variables (all optional):
+#   MCP_BROWSER_HOST             Loopback bind IP only: "127.0.0.1" (default) or "::1"
+#   MCP_BROWSER_PORT             TCP port 1024..65535 without leading zero (default: 8109)
+#   MCP_BROWSER_BIN              Explicit override path to playwright-mcp executable
+#   MCP_BROWSER_ALLOWED_HOSTS    Optional comma-separated Host allowlist (--allowed-hosts)
+#   MCP_BROWSER_ALLOWED_ORIGINS  Optional semicolon-separated trusted origins (--allowed-origins)
+#   MCP_BROWSER_VIEWPORT         Optional viewport WxH (e.g. 1280x800 -> --viewport-size)
+#
+# CLI options:
+#   --dry-run                    Print resolved argv (one line per token) and exit 0
+set -euo pipefail
+
+SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
+
+DRY_RUN=0
+for arg in "$@"; do
+  case "${arg}" in
+    --dry-run)
+      DRY_RUN=1
+      ;;
+    *)
+      printf 'ERROR: unsupported argument: %s\n' "${arg}" >&2
+      exit 2
+      ;;
+  esac
+done
+
+# Fail closed on any non-loopback bind address so the browser control plane
+# cannot accidentally be exposed to LAN or WAN interfaces.
+HOST="${MCP_BROWSER_HOST:-127.0.0.1}"
+if [[ "${HOST}" != "127.0.0.1" && "${HOST}" != "::1" ]]; then
+  printf 'ERROR: MCP_BROWSER_HOST must be 127.0.0.1 or ::1 (got: %s)\n' "${HOST}" >&2
+  exit 2
+fi
+
+# Accept strictly unprivileged numeric TCP ports without leading zeros or
+# trailing shell metacharacters.
+PORT="${MCP_BROWSER_PORT:-8109}"
+if [[ ! "${PORT}" =~ ^[1-9][0-9]{3,4}$ ]] || (( PORT < 1024 || PORT > 65535 )); then
+  printf 'ERROR: MCP_BROWSER_PORT must be an integer in 1024..65535 (got: %s)\n' "${PORT}" >&2
+  exit 2
+fi
+
+BIN="${MCP_BROWSER_BIN:-${SCRIPT_DIR}/node_modules/.bin/playwright-mcp}"
+
+# Build argv strictly from CLI flags verified against @playwright/mcp@0.0.88 --help.
+# We omit --allowed-hosts by default because @playwright/mcp@0.0.88 matches the Host
+# header including port when overridden, whereas its built-in default safely permits
+# localhost, loopback IPs, and the bound --host.
+CMD=(
+  "${BIN}"
+  "--host" "${HOST}"
+  "--port" "${PORT}"
+  "--headless"
+  "--isolated"
+)
+
+if [[ -n "${MCP_BROWSER_ALLOWED_HOSTS:-}" ]]; then
+  ALLOWED_HOSTS="${MCP_BROWSER_ALLOWED_HOSTS}"
+  # Require explicit comma-separated host[:port] entries starting with an alphanumeric
+  # or '[' (IPv6); reject leading '-' (flag injection), empty items, and wildcard '*'.
+  HOST_ITEM='[A-Za-z0-9[][]A-Za-z0-9._:[-]*'
+  HOSTS_RE="^${HOST_ITEM}(,${HOST_ITEM})*$"
+  if [[ ! "${ALLOWED_HOSTS}" =~ ${HOSTS_RE} ]]; then
+    printf 'ERROR: invalid MCP_BROWSER_ALLOWED_HOSTS value\n' >&2
+    exit 2
+  fi
+  CMD+=("--allowed-hosts" "${ALLOWED_HOSTS}")
+fi
+
+if [[ -n "${MCP_BROWSER_ALLOWED_ORIGINS:-}" ]]; then
+  ALLOWED_ORIGINS="${MCP_BROWSER_ALLOWED_ORIGINS}"
+  # Require explicit semicolon-separated http:// or https:// origins; reject leading '-',
+  # non-HTTP schemes (e.g. file://), empty segments, whitespace, and shell metacharacters.
+  ORIGIN_ITEM='https?://[A-Za-z0-9[][]A-Za-z0-9._:[-]*'
+  ORIGIN_RE="^${ORIGIN_ITEM}(;${ORIGIN_ITEM})*$"
+  if [[ ! "${ALLOWED_ORIGINS}" =~ ${ORIGIN_RE} ]]; then
+    printf 'ERROR: invalid MCP_BROWSER_ALLOWED_ORIGINS value\n' >&2
+    exit 2
+  fi
+  CMD+=("--allowed-origins" "${ALLOWED_ORIGINS}")
+fi
+
+if [[ -n "${MCP_BROWSER_VIEWPORT:-}" ]]; then
+  VIEWPORT="${MCP_BROWSER_VIEWPORT}"
+  if [[ ! "${VIEWPORT}" =~ ^[1-9][0-9]{2,3}x[1-9][0-9]{2,3}$ ]]; then
+    printf 'ERROR: MCP_BROWSER_VIEWPORT must match WxH (e.g. 1280x800, got: %s)\n' "${VIEWPORT}" >&2
+    exit 2
+  fi
+  CMD+=("--viewport-size" "${VIEWPORT}")
+fi
+
+if (( DRY_RUN == 1 )); then
+  printf '%s\n' "${CMD[@]}"
+  exit 0
+fi
+
+if [[ ! -x "${BIN}" ]]; then
+  printf 'ERROR: playwright-mcp binary not executable at %s\n' "${BIN}" >&2
+  exit 1
+fi
+
+exec "${CMD[@]}"
diff --git a/opencode.json b/opencode.json
index 2179bca..c9097a2 100644
--- a/opencode.json
+++ b/opencode.json
@@ -56,6 +56,9 @@
     "bundle_tasks": "allow",
     "blowsh_*": "allow",
     "telegram_*": "allow",
+    "browser_*": "allow",
+    "browser_run_code_unsafe": "deny",
+    "browser_browser_run_code_unsafe": "deny",
     "external_directory": {
       "*": "ask",
       "/tmp/**": "allow",
diff --git a/prompts/fragments/01-system_version.md b/prompts/fragments/01-system_version.md
index c91e91b..1ded0da 100644
--- a/prompts/fragments/01-system_version.md
+++ b/prompts/fragments/01-system_version.md
@@ -1 +1 @@
-<system_version>9.103.0</system_version>
+<system_version>9.104.0</system_version>
diff --git a/prompts/fragments/07-agent_skills_registry.md b/prompts/fragments/07-agent_skills_registry.md
index 4a06ffe..320404e 100644
--- a/prompts/fragments/07-agent_skills_registry.md
+++ b/prompts/fragments/07-agent_skills_registry.md
@@ -17,6 +17,7 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **database-migration**: Forbid direct schema alterations and force standard migration tools (Alembic, Prisma, Flyway) for safe, repeatable deployments.
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
+- **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
 - **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, modes, approval gates, context maps, and output-recovery contracts. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**
diff --git a/scripts/build_antigravity_plugin.py b/scripts/build_antigravity_plugin.py
index df25dc7..df02202 100644
--- a/scripts/build_antigravity_plugin.py
+++ b/scripts/build_antigravity_plugin.py
@@ -124,7 +124,7 @@ commandExecutionPolicy: "off"
 BANNER = """> **Antigravity platform layer (generated; edit the OpenCode source, then run `scripts/build_antigravity_plugin.py`).**
 > The contract below is the OpenCode agent, ported verbatim so no protocol rule is lost. Only the tooling differs. Wherever the contract names an OpenCode tool, use the Antigravity equivalent:
 >
-> - Code Mode `execute` with `tools.<server>.<tool>`: call `call_mcp_tool` with `ServerName` `cognitive-lead_<server>` (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`), the bare `ToolName`, and `project_root` in `Arguments`. `custom_context_x` is server `context`, tool `x`; `project_memory_x` is `memory`; `blowsh_x` is `web`.
+> - Code Mode `execute` with `tools.<server>.<tool>`: call `call_mcp_tool` with `ServerName` `cognitive-lead_<server>` (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`), the bare `ToolName`, and `project_root` in `Arguments`. `custom_context_x` is server `context`, tool `x`; `project_memory_x` is `memory`; `blowsh_x` is `web`.
 > - `todowrite` / `todoread` and the todolist plugin: the native `update_steps` checklist.
 > - Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`): native `/goal` for the Manager and `update_steps` for steps. The Kanban task file stays the source of truth.
 > - Smart Compact (`compact_context`, `/magic-*`) and compaction sections: native `/compact`; you cannot run slash commands, so rely on the task file and ask the Manager once if needed.
@@ -306,7 +306,7 @@ color: cyan
 CURSOR_BANNER = """> **Cursor / Grok Build platform layer (generated; edit the OpenCode source, then run `scripts/build_antigravity_plugin.py`).**
 > The contract below is the OpenCode agent, ported verbatim so no protocol rule is lost. Only the tooling differs. Wherever the contract names an OpenCode tool, use the Cursor equivalent:
 >
-> - Code Mode `execute` with `tools.<server>.<tool>`: call the configured MCP server tools directly (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`; in Grok TUI namespaced as `<server>__<tool>`) with `project_root`. `custom_context_x` is server `context`, tool `x`; `project_memory_x` is `memory`; `blowsh_x` is `web`.
+> - Code Mode `execute` with `tools.<server>.<tool>`: call the configured MCP server tools directly (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`; in Grok TUI namespaced as `<server>__<tool>`) with `project_root`. `custom_context_x` is server `context`, tool `x`; `project_memory_x` is `memory`; `blowsh_x` is `web`.
 > - `todowrite` / `todoread` and the todolist plugin: built-in `TodoWrite`.
 > - Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`): built-in `/goal` (`CreateGoal`). Keep Verification Evidence and QA checks in the Kanban task file.
 > - Smart Compact (`compact_context`, `/magic-*`) and compaction sections: built-in `/compact` and native auto-compact; rely on the active task file for durable state.
@@ -519,7 +519,7 @@ model: inherit
 GROK_BANNER = """> **Grok Build TUI (`grok`) platform layer (generated; edit the OpenCode source, then run `scripts/build_antigravity_plugin.py`).**
 > The contract below is the OpenCode agent, ported verbatim so no protocol rule is lost. Only the tooling differs:
 >
-> - MCP calls: call `<server>__<tool>` (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`) with `project_root`.
+> - MCP calls: call `<server>__<tool>` (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`) with `project_root`.
 > - `todowrite`/`todoread`: built-in `TodoWrite`. Goal plugin: built-in `/goal` (`CreateGoal`). Smart Compact: built-in `/compact`.
 > - `subagent`: built-in subagents (`cognitive-discovery`, `explore`, `general-purpose`).
 > - ZAC deny list: `~/.grok/hooks/zac_guard.json` (`PreToolUse` -> `zac_guard_grok.py`) + `[permission]` rules in `~/.grok/config.toml`.
@@ -558,7 +558,7 @@ description: Hands for the Cognitive Lead AI HQ in Gemini CLI. Use when executin
 GEMINI_BANNER = """> **Gemini CLI (`gemini`) platform layer (generated; edit the OpenCode source, then run `scripts/build_antigravity_plugin.py`).**
 > The contract below is the OpenCode agent, ported verbatim so no protocol rule is lost. Only the tooling differs:
 >
-> - MCP calls: call the registered MCP tools (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`; matched as `mcp_<server>_<tool>`) with `project_root`.
+> - MCP calls: call the registered MCP tools (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`; matched as `mcp_<server>_<tool>`) with `project_root`.
 > - `todowrite`/`todoread`: built-in `write_todos` (`Ctrl+T`). Smart Compact: built-in `/compress`. Goal tracking: Kanban task file + `write_todos`.
 > - `subagent`: built-in `@cognitive-discovery`, `@codebase_investigator`, `@generalist`.
 > - ZAC deny list: `BeforeTool` hook `zac_guard_gemini.py`, `excludeTools`, and Policy Engine `policies/zac.toml`.
diff --git a/services/DECISIONS.md b/services/DECISIONS.md
index 18bb01b..eb52860 100644
--- a/services/DECISIONS.md
+++ b/services/DECISIONS.md
@@ -43,3 +43,10 @@
 - **Decision:** Set `KillMode=mixed` and `TimeoutStopSec=15` across all five `services/acp-{opencode,agy,grok,cursor,gemini}.service` units so systemd sends `SIGTERM` to the main `acp_daemon.py` process (allowing its process-group teardown to run cleanly) and caps stop escalation at 15 seconds.
 - **Consequences:** `systemctl --user stop` and `restart` complete within seconds without 90-second hangs, and any lingering cgroup processes are cleaned up at 15 seconds.
 - **Rollback:** Remove `KillMode=mixed` and `TimeoutStopSec=15` from `services/acp-*.service` and reload systemd.
+
+## [2026-12-19] ADR-006: `mcp-browser.service` loopback singleton with memory and task caps
+
+- **Context:** Agents need a shared headless Chromium MCP server on `127.0.0.1:8109/mcp` for local UI verification without spawning per-session browsers or breaching `blowsh`'s (`:8107`) public-web SSRF boundary.
+- **Decision:** Ship `services/mcp-browser.service` invoking `%h/.config/opencode/mcp-browser-server/run-browser-mcp.sh` with `TZ=UTC`, `MCP_BROWSER_HOST=127.0.0.1`, `MCP_BROWSER_PORT=8109`, `Restart=always`, `MemoryMax=1536M`, `TasksMax=256`, and zero secrets.
+- **Consequences:** One bounded singleton serves all 8 harnesses; host provisioning and Chromium binary installation run separately after Task 494 closure.
+- **Rollback:** Remove `services/mcp-browser.service` (and installed copy if deployed) and reload systemd user units.
diff --git a/services/README.md b/services/README.md
index 958c658..851c57d 100644
--- a/services/README.md
+++ b/services/README.md
@@ -8,6 +8,7 @@ OS service singletons for MCP daemons: systemd units plus launchd plists and Win

 - `mcp-context.service` / `mcp-brain.service` / `mcp-lint.service` / `mcp-memory.service` — systemd units (streamable HTTP, loopback only).
 - `mcp-planner.service` — Planner singleton on `127.0.0.1:8108`: the capacity-aware, QA-gated planning layer over `tasks/` Markdown, serving the MCP endpoint at `/mcp` and the standalone dashboard at `/` plus `/api/status`. Reads `PLANNER_PROJECT_ROOT` (default: nearest ancestor of the working directory holding `tasks/`); `PLANNER_PROJECTS` feeds the dashboard's project switcher. Needs no credentials.
+- `mcp-browser.service` — Browser QA singleton on `127.0.0.1:8109`: loopback Streamable HTTP wrapper around pinned Microsoft `@playwright/mcp@0.0.88` (`--headless --isolated`, `MemoryMax=1536M`, `TasksMax=256`, `TZ=UTC`, zero secrets) for local web UI verification, separate from `blowsh` (`:8107`). See `mcp-browser-server/README.md`.
 - `brain-viewer.service` — Brain ACP Chat singleton on `127.0.0.1:8110`: loopback ACP stdio bridge (`acp_bridge.py`, zero-tool `cognitive-brain` subprocesses) plus the authenticated two-pane chat UI, `/api/sessions`, and `/api/events` SSE. FastMCP and `/mcp` are removed (`/mcp` returns `404`). See `docs/brain-viewer.md`.
 - `code-server.service` — Browser VS Code IDE on `127.0.0.1:8080` (optional): loopback `code-server` paired with the integrated right-side terminal for Hands launchers (`agy-hands`, `oc-hands`, `grok-hands`). See `docs/code-server.md`.
 - `mcp-telegram.service` — Telegram sync service unit.
diff --git a/services/mcp-browser.service b/services/mcp-browser.service
new file mode 100644
index 0000000..678763a
--- /dev/null
+++ b/services/mcp-browser.service
@@ -0,0 +1,19 @@
+[Unit]
+Description=MCP Browser Server singleton (Playwright MCP streamable HTTP, loopback only)
+After=network-online.target
+Wants=network-online.target
+
+[Service]
+Type=simple
+WorkingDirectory=%h/.config/opencode/mcp-browser-server
+Environment=TZ=UTC
+Environment=MCP_BROWSER_HOST=127.0.0.1
+Environment=MCP_BROWSER_PORT=8109
+ExecStart=%h/.config/opencode/mcp-browser-server/run-browser-mcp.sh
+Restart=always
+RestartSec=3
+MemoryMax=1536M
+TasksMax=256
+
+[Install]
+WantedBy=default.target
diff --git a/skill-templates/browser-qa/SKILL.md b/skill-templates/browser-qa/SKILL.md
new file mode 100644
index 0000000..7d44067
--- /dev/null
+++ b/skill-templates/browser-qa/SKILL.md
@@ -0,0 +1,88 @@
+---
+name: browser-qa
+description: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, http://127.0.0.1:8109/mcp) — YAML accessibility snapshots, console/network assertions, media emulation, and responsive checks for local web apps.
+---
+
+# Browser QA & Local Web UI Verification
+
+Use the `browser` MCP server (`http://127.0.0.1:8109/mcp`, pinned Microsoft `@playwright/mcp@0.0.88`, `--headless --isolated`) to verify interactive local web UIs (`127.0.0.1` / `localhost`). Prefer structured YAML accessibility snapshots (`browser_snapshot`) and targeted snapshot searches (`browser_find`) over pixel screenshots for fast, deterministic assertions.
+
+## `browser-qa` vs `blowsh`
+
+| Need | Server & Endpoint | Skill |
+| --- | --- | --- |
+| Interactive local web UI QA (`127.0.0.1` / `localhost`), clicks, forms, console, network, theme/RTL, screenshots | `browser` (`http://127.0.0.1:8109/mcp`) | `browser-qa` |
+| Public-internet web search, JS-rendered fetch, docs crawl, link extraction (SSRF-guarded) | `blowsh` (`http://127.0.0.1:8107/mcp`) | `blowsh` |
+
+## Cross-Harness Naming
+
+| Harness | MCP Server / Tool Prefix |
+| --- | --- |
+| OpenCode | `tools.browser.*` (Code Mode) / `browser_*` |
+| Antigravity | `cognitive-lead_browser` (`call_mcp_tool`) |
+| Cursor | `Mcp(browser:*)` |
+| Grok | `browser` |
+| Gemini CLI | `mcp_browser_*` |
+
+## Verified Tool Reference (`@playwright/mcp@0.0.88`, `tools/list`)
+
+All tool names and required arguments below come verbatim from the live `@playwright/mcp@0.0.88` server:
+
+### Navigation & Lifecycle
+- `browser_navigate` (req: `url`) — Open a local URL.
+- `browser_navigate_back` — Go back in history.
+- `browser_tabs` (req: `action`; opt: `index`, `url`, `isolatedContext`) — List, create, close, or select tabs.
+- `browser_wait_for` (opt: `time`, `text`, `textGone`) — Wait for text to appear/disappear or time to elapse.
+- `browser_close` — Close the browser and all open tabs. **Always run after finishing QA.**
+
+### Inspection & Diagnostics
+- `browser_snapshot` (opt: `target`, `filename`, `depth`, `boxes`) — Capture YAML accessibility tree snapshot (default way to inspect page state and obtain `target` element refs).
+- `browser_find` (opt: `text`, `regex`, `maxResults`, `filename`) — Search the current accessibility snapshot cheaply without dumping the entire tree.
+- `browser_console_messages` (req: `level`; opt: `all`, `filename`) — Collect console messages (`error`, `warning`, `info`, `debug`) from page and service workers.
+- `browser_network_requests` (req: `static`; opt: `filter`, `all`, `filename`) — List up to 1000 recent network requests since load.
+- `browser_network_request` (req: `index`; opt: `part`, `filename`) — Inspect headers/body of one request by number from `browser_network_requests`.
+- `browser_take_screenshot` (req: `scale`; opt: `element`, `target`, `type`, `filename`, `fullPage`, `omitBackground`) — Capture a screenshot only when visual/CSS/Canvas/layout verification is needed.
+
+### Interaction & Emulation
+- `browser_click` (req: `target`; opt: `element`, `doubleClick`, `button`, `modifiers`) — Click an element.
+- `browser_type` (req: `target`, `text`; opt: `element`, `submit`, `slowly`) — Type into an editable field.
+- `browser_fill_form` (req: `fields`) — Fill multiple fields in one call.
+- `browser_select_option` (req: `target`, `values`) — Select option(s) in a dropdown.
+- `browser_hover` (req: `target`) — Hover over an element.
+- `browser_drag` (req: `startTarget`, `endTarget`) — Drag and drop between elements.
+- `browser_press_key` (req: `key`) — Press a keyboard key.
+- `browser_handle_dialog` (req: `accept`; opt: `promptText`) — Accept/dismiss alert, confirm, or prompt dialogs.
+- `browser_file_upload` (opt: `paths`) — Upload local file(s).
+- `browser_drop` (req: `target`; opt: `element`, `paths`, `data`) — Drop files or MIME data onto an element.
+- `browser_resize` (req: `width`, `height`) — Resize viewport (e.g. `1280x800` desktop, `390x844` mobile).
+- `browser_emulate_media` (opt: `colorScheme`, `reducedMotion`, `forcedColors`, `contrast`, `media`) — Toggle dark/light theme, contrast, or reduced motion.
+
+### Evaluation (Avoid Unless Required)
+- `browser_evaluate` (req: `function`; opt: `element`, `target`, `filename`, `format`) — Run a small JS assertion on page/element (e.g. `dir` attribute or computed CSS variable).
+- `browser_run_code_unsafe` (opt: `code`, `filename`) — **RCE-equivalent** arbitrary JS inside the Playwright server process. Do NOT use during standard local UI QA.
+
+## Snapshot-First Local QA Playbook
+
+1. **Navigate:** Call `browser_navigate` with the local target URL (`http://127.0.0.1:<port>/...`).
+2. **Snapshot first:** Call `browser_snapshot` (or `browser_find` on large pages) to read semantic roles, text, and `target` element references.
+3. **Interact deterministically:** Drive buttons, inputs, and forms using exact `target` values from the latest snapshot. Re-snapshot after state changes or route transitions.
+4. **Assert runtime health:** Call `browser_console_messages(level="error")` and `browser_network_requests(static=false)` (drilling into failures with `browser_network_request`) as mandatory verification evidence.
+5. **Check responsive & theme states:** Use `browser_resize` (desktop + mobile) and `browser_emulate_media(colorScheme="dark"|"light")`. Take `browser_take_screenshot(scale=...)` only when visual CSS/Canvas/RTL layout proof is needed.
+6. **Clean up:** Always call `browser_close` when finished so the shared singleton stays lean.
+
+## Security & ZAC Rules
+
+- Never type real production credentials, API keys, or secrets into browser forms.
+- Never spawn unmanaged background Chromium instances outside the `mcp-browser.service` singleton.
+- Never use `browser_run_code_unsafe` unless explicitly authorized for a controlled test.
+- Keep Zero-Autonomous-Commit (ZAC): verification artifacts stay untracked or cleaned up, never committed with `git add`/`git commit`.
+
+## Error → Action
+
+| Symptom | Cause | Action |
+| --- | --- | --- |
+| Connection refused on `127.0.0.1:8109/mcp` | `mcp-browser.service` not started or not provisioned | Report plainly to the Manager; do not silently skip UI verification or start ad-hoc global services |
+| Browser executable missing | Host Playwright Chromium not yet installed | Report the missing Chromium binary (`npx playwright install chromium` is operator-gated) |
+| Element `target` not found / stale | DOM changed after previous snapshot | Run `browser_snapshot` or `browser_find` again and retry once with the fresh `target` |
+| HTTP `403` from `:8109/mcp` | Explicit `--allowed-hosts` mismatch with port | Check `MCP_BROWSER_ALLOWED_HOSTS` in `mcp-browser-server/README.md` (omit by default) |
+| Timeout on local dev server | Target app not listening or slow startup | Verify local target port/service status once before retrying |
diff --git a/skill-templates/testing-verification/SKILL.md b/skill-templates/testing-verification/SKILL.md
index 059cea4..92eb180 100644
--- a/skill-templates/testing-verification/SKILL.md
+++ b/skill-templates/testing-verification/SKILL.md
@@ -25,6 +25,7 @@ Turn "write tests too" from a wish into a gate. Every implementation task ships
 ## Coverage Gates

 - **Diff coverage:** every changed line of behavior code must be executed by at least one new or updated test. Untested changed lines block the task.
+- **Local web UI QA:** when verifying web UI changes (`brain-viewer`, `web-shell`, `mcp-planner`, or downstream web apps), load `browser-qa` to verify accessibility snapshots, console errors, and failed network requests with fresh evidence against the shared loopback Playwright MCP server (`http://127.0.0.1:8109/mcp`).
 - **Error paths:** every new `raise` / error return / exception handler needs a test that triggers it. Happy-path-only suites fail the gate.
 - **One assertion focus:** one behavior per test; name tests `test_<unit>_<condition>_<expectation>`. Multi-assertion mega-tests are a smell — split them.
 - **4-Category Test Matrix & Deterministic Oracles:** Cover `Happy`, `Boundary`, `Negative/Error`, and `Concurrency/Race` (when async or shared state exists) using concrete output, exit-code, and error-type assertions; never weaken assertions, rely on sleep-based timing, or mock away the unit under test.
diff --git a/system-prompt.manual.md b/system-prompt.manual.md
index 7a38c47..2a68092 100644
--- a/system-prompt.manual.md
+++ b/system-prompt.manual.md
@@ -1,4 +1,4 @@
-<system_version>9.103.0</system_version>
+<system_version>9.104.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -139,6 +139,7 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **database-migration**: Forbid direct schema alterations and force standard migration tools (Alembic, Prisma, Flyway) for safe, repeatable deployments.
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
+- **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
 - **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, modes, approval gates, context maps, and output-recovery contracts. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**
diff --git a/system-prompt.md b/system-prompt.md
index f553bf9..3e5bed0 100644
--- a/system-prompt.md
+++ b/system-prompt.md
@@ -1,4 +1,4 @@
-<system_version>9.103.0</system_version>
+<system_version>9.104.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -141,6 +141,7 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **database-migration**: Forbid direct schema alterations and force standard migration tools (Alembic, Prisma, Flyway) for safe, repeatable deployments.
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
+- **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
 - **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, modes, approval gates, context maps, and output-recovery contracts. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**
diff --git a/tests/test_browser_mcp.py b/tests/test_browser_mcp.py
new file mode 100644
index 0000000..c56b3c4
--- /dev/null
+++ b/tests/test_browser_mcp.py
@@ -0,0 +1,419 @@
+"""TDD tests for Task 494: headless browser MCP wrapper, service unit, docs, skill, and 8-harness wiring.
+
+Covers 4 categories (Happy, Boundary, Negative, Live Handshake & Tool Parity):
+- Launcher CLI validation (--dry-run, loopback host, port bounds, origin/viewport injection rejection, DSP hygiene)
+- Systemd user service hardening (MemoryMax, TasksMax, Restart, TZ=UTC, zero secrets)
+- Cross-harness wiring across root opencode.json and all 8 harnesses (preserving Brain zero-MCP & ZAC denies)
+- Living docs + browser-qa SKILL.md grounded strictly in real @playwright/mcp@0.0.88 tools/list output
+- Live ephemeral loopback Streamable HTTP handshake (initialize -> notifications/initialized -> tools/list)
+"""
+
+from __future__ import annotations
+
+import json
+import os
+import re
+import socket
+import subprocess
+import time
+import urllib.error
+import urllib.request
+from pathlib import Path
+
+import pytest
+
+REPO = Path(__file__).resolve().parent.parent
+SERVER_DIR = REPO / "mcp-browser-server"
+LAUNCHER = SERVER_DIR / "run-browser-mcp.sh"
+SERVICE_UNIT = REPO / "services" / "mcp-browser.service"
+SKILL_FILE = REPO / "skill-templates" / "browser-qa" / "SKILL.md"
+README_FILE = SERVER_DIR / "README.md"
+DECISIONS_FILE = SERVER_DIR / "DECISIONS.md"
+
+
+def _sanitized_env(**overrides: str) -> dict[str, str]:
+    """Return a clean copy of os.environ without MCP_BROWSER_* overrides."""
+    env = {k: v for k, v in os.environ.items() if not k.startswith("MCP_BROWSER_")}
+    env.update(overrides)
+    return env
+
+
+def _free_loopback_port() -> int:
+    """Allocate an unused ephemeral TCP port on 127.0.0.1."""
+    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
+        s.bind(("127.0.0.1", 0))
+        return int(s.getsockname()[1])
+
+
+def _parse_mcp_body(body: str) -> dict:
+    """Parse either JSON or SSE data: line payloads from Streamable HTTP MCP."""
+    text = body.strip()
+    if text.startswith("{"):
+        return json.loads(text)
+    for line in text.splitlines():
+        if line.startswith("data:"):
+            return json.loads(line[5:].strip())
+    raise AssertionError(f"Unparseable MCP response body: {text[:240]}")
+
+
+def test_run_browser_mcp_dry_run_default_argv():
+    """Default --dry-run emits verified playwright-mcp binary with safe loopback flags."""
+    res = subprocess.run(
+        ["bash", str(LAUNCHER), "--dry-run"],
+        capture_output=True,
+        text=True,
+        env=_sanitized_env(),
+        check=False,
+    )
+    assert res.returncode == 0, res.stderr
+    lines = res.stdout.strip().splitlines()
+    assert lines[0].endswith("node_modules/.bin/playwright-mcp"), lines
+    assert "--host" in lines and lines[lines.index("--host") + 1] == "127.0.0.1"
+    assert "--port" in lines and lines[lines.index("--port") + 1] == "8109"
+    assert "--headless" in lines
+    assert "--isolated" in lines
+    assert "--allowed-hosts" not in lines  # built-in default safely allows localhost + loopback IPs with ports
+
+
+@pytest.mark.parametrize(
+    "bad_host",
+    ["0.0.0.0", "::", "192.168.1.10", "example.com", "127.0.0.2", "127.0.0.1 --bad"],
+)
+def test_run_browser_mcp_rejects_non_loopback_host(bad_host: str):
+    """Non-loopback or injected host values must fail closed with exit 2."""
+    res = subprocess.run(
+        ["bash", str(LAUNCHER), "--dry-run"],
+        capture_output=True,
+        text=True,
+        env=_sanitized_env(MCP_BROWSER_HOST=bad_host),
+        check=False,
+    )
+    assert res.returncode == 2
+    assert res.stderr.strip() != ""
+
+
+@pytest.mark.parametrize(
+    "bad_port",
+    ["0", "80", "1023", "65536", "abc", "8109;id", "08109"],
+)
+def test_run_browser_mcp_rejects_invalid_port(bad_port: str):
+    """Out-of-range, leading-zero, or injected port values must fail closed with exit 2."""
+    res = subprocess.run(
+        ["bash", str(LAUNCHER), "--dry-run"],
+        capture_output=True,
+        text=True,
+        env=_sanitized_env(MCP_BROWSER_PORT=bad_port),
+        check=False,
+    )
+    assert res.returncode == 2
+    assert res.stderr.strip() != ""
+
+
+def test_run_browser_mcp_accepts_ipv6_loopback_and_valid_custom_port():
+    """IPv6 loopback ::1 and valid high port 18109 pass strict validation."""
+    res = subprocess.run(
+        ["bash", str(LAUNCHER), "--dry-run"],
+        capture_output=True,
+        text=True,
+        env=_sanitized_env(MCP_BROWSER_HOST="::1", MCP_BROWSER_PORT="18109"),
+        check=False,
+    )
+    assert res.returncode == 0, res.stderr
+    lines = res.stdout.strip().splitlines()
+    assert lines[lines.index("--host") + 1] == "::1"
+    assert lines[lines.index("--port") + 1] == "18109"
+
+
+def test_run_browser_mcp_origin_host_viewport_overrides_and_injection_rejection():
+    """Valid overrides pass through; wildcard '*', leading '-', file://, empty items, and bad viewports exit 2."""
+    ok = subprocess.run(
+        ["bash", str(LAUNCHER), "--dry-run"],
+        capture_output=True,
+        text=True,
+        env=_sanitized_env(
+            MCP_BROWSER_ALLOWED_ORIGINS="https://[::1]:8443;http://127.0.0.1:8110",
+            MCP_BROWSER_ALLOWED_HOSTS="[::1]:8109,localhost:8109",
+            MCP_BROWSER_VIEWPORT="1280x800",
+        ),
+        check=False,
+    )
+    assert ok.returncode == 0, ok.stderr
+    lines = ok.stdout.strip().splitlines()
+    assert lines[lines.index("--allowed-origins") + 1] == "https://[::1]:8443;http://127.0.0.1:8110"
+    assert lines[lines.index("--allowed-hosts") + 1] == "[::1]:8109,localhost:8109"
+    assert lines[lines.index("--viewport-size") + 1] == "1280x800"
+
+    for env_key, bad_val in [
+        ("MCP_BROWSER_ALLOWED_HOSTS", "*"),
+        ("MCP_BROWSER_ALLOWED_HOSTS", "--no-sandbox"),
+        ("MCP_BROWSER_ALLOWED_HOSTS", "-h"),
+        ("MCP_BROWSER_ALLOWED_HOSTS", "127.0.0.1,,localhost"),
+        ("MCP_BROWSER_ALLOWED_HOSTS", "localhost;id"),
+        ("MCP_BROWSER_ALLOWED_ORIGINS", "--browser=chrome"),
+        ("MCP_BROWSER_ALLOWED_ORIGINS", "file:///etc/passwd"),
+        ("MCP_BROWSER_ALLOWED_ORIGINS", "http://127.0.0.1:8110;;"),
+        ("MCP_BROWSER_ALLOWED_ORIGINS", "http://127.0.0.1:8110\nhttp://evil.com"),
+        ("MCP_BROWSER_ALLOWED_ORIGINS", "http://127.0.0.1:8110 $(id)"),
+        ("MCP_BROWSER_VIEWPORT", "1280x800;id"),
+        ("MCP_BROWSER_VIEWPORT", "80x80"),
+    ]:
+        bad = subprocess.run(
+            ["bash", str(LAUNCHER), "--dry-run"],
+            capture_output=True,
+            text=True,
+            env=_sanitized_env(**{env_key: bad_val}),
+            check=False,
+        )
+        assert bad.returncode == 2, f"{env_key}={bad_val!r} should exit 2"
+
+
+def test_run_browser_mcp_rejects_unsupported_cli_flag():
+    """Unsupported CLI flags must fail closed with exit 2 and stderr diagnostic."""
+    res = subprocess.run(
+        ["bash", str(LAUNCHER), "--unknown"],
+        capture_output=True,
+        text=True,
+        env=_sanitized_env(),
+        check=False,
+    )
+    assert res.returncode == 2
+    assert res.stderr.strip() != ""
+
+
+def test_run_browser_mcp_missing_binary_exits_1():
+    """Missing executable without --dry-run must exit 1 with stderr diagnostic."""
+    res = subprocess.run(
+        ["bash", str(LAUNCHER)],
+        capture_output=True,
+        text=True,
+        env=_sanitized_env(MCP_BROWSER_BIN="/nonexistent/playwright-mcp"),
+        check=False,
+    )
+    assert res.returncode == 1
+    assert res.stderr.strip() != ""
+
+
+def test_package_json_pins_version_and_node_20_engine():
+    """package.json must pin @playwright/mcp@0.0.88 and match upstream engines.node >=20."""
+    pkg = json.loads((SERVER_DIR / "package.json").read_text(encoding="utf-8"))
+    assert pkg["dependencies"]["@playwright/mcp"] == "0.0.88"
+    assert pkg["engines"]["node"] == ">=20"
+
+
+def test_run_browser_mcp_defensive_shell_protocol():
+    """Launcher obeys DSP: strict mode, no 2>/dev/null, executable bit, sibling docs pointer."""
+    text = LAUNCHER.read_text(encoding="utf-8")
+    assert "set -euo pipefail" in text
+    assert "2>/dev/null" not in text
+    assert os.access(LAUNCHER, os.X_OK)
+    assert "# Sibling Docs: mcp-browser-server/README.md | Decisions: mcp-browser-server/DECISIONS.md" in text
+
+
+def test_mcp_browser_service_unit_hardening():
+    """systemd unit enforces MemoryMax=1536M, TasksMax=256, Restart=always, TZ=UTC, zero secrets."""
+    text = SERVICE_UNIT.read_text(encoding="utf-8")
+    assert "MemoryMax=1536M" in text
+    assert "TasksMax=256" in text
+    assert "Restart=always" in text
+    assert "Environment=TZ=UTC" in text
+    assert "run-browser-mcp.sh" in text
+    assert "127.0.0.1" in text
+    for secret_tok in ("PASSWORD=", "TOKEN=", "API_KEY=", "SECRET="):
+        assert secret_tok not in text
+
+
+def test_all_eight_harnesses_and_root_wire_browser_mcp():
+    """Root opencode.json and all 8 harnesses register browser at http://127.0.0.1:8109/mcp."""
+    root_oc = json.loads((REPO / "opencode.json").read_text(encoding="utf-8"))
+    # Preserve V2 Repo-to-Global Split: repo opencode.json carries permissions only, no mcp block.
+    assert "mcp" not in root_oc
+    assert root_oc["permission"]["browser_*"] == "allow"
+    assert root_oc["permission"]["browser_run_code_unsafe"] == "deny"
+    assert root_oc["permission"]["browser_browser_run_code_unsafe"] == "deny"
+    assert root_oc["permission"]["shell"]["git commit"] == "deny"
+
+    oc_tpl = json.loads(
+        (REPO / "harnesses/cognitive-lead-opencode/opencode.json.template").read_text(encoding="utf-8")
+    )
+    assert oc_tpl["mcp"]["browser"]["url"] == "http://127.0.0.1:8109/mcp"
+    assert oc_tpl["permission"]["browser_*"] == "allow"
+    assert oc_tpl["permission"]["browser_run_code_unsafe"] == "deny"
+    assert oc_tpl["permission"]["browser_browser_run_code_unsafe"] == "deny"
+
+    agy_mcp = json.loads(
+        (REPO / "harnesses/cognitive-lead-agy/mcp_config.json").read_text(encoding="utf-8")
+    )
+    assert agy_mcp["mcpServers"]["browser"]["serverUrl"] == "http://127.0.0.1:8109/mcp"
+    agy_set = json.loads(
+        (REPO / "harnesses/cognitive-lead-agy/settings.json.template").read_text(encoding="utf-8")
+    )
+    assert "mcp(cognitive-lead_browser/*)" in agy_set["permissions"]["allow"]
+    assert "mcp(cognitive-lead_browser/browser_run_code_unsafe)" in agy_set["permissions"]["deny"]
+
+    cur_mcp = json.loads(
+        (REPO / "harnesses/cognitive-lead-cursor/mcp.json").read_text(encoding="utf-8")
+    )
+    assert cur_mcp["mcpServers"]["browser"]["url"] == "http://127.0.0.1:8109/mcp"
+    cur_perm = json.loads(
+        (REPO / "harnesses/cognitive-lead-cursor/cli-config.permissions.json").read_text(encoding="utf-8")
+    )
+    assert "Mcp(browser:*)" in cur_perm["permissions"]["allow"]
+    assert "Mcp(browser:browser_run_code_unsafe)" in cur_perm["permissions"]["deny"]
+
+    grok_toml = (REPO / "harnesses/cognitive-lead-grok/config.toml.template").read_text(encoding="utf-8")
+    assert "[mcp_servers.browser]" in grok_toml
+    assert 'url = "http://127.0.0.1:8109/mcp"' in grok_toml
+
+    gem_ext = json.loads(
+        (REPO / "harnesses/cognitive-lead-gemini/gemini-extension.json").read_text(encoding="utf-8")
+    )
+    assert gem_ext["mcpServers"]["browser"]["httpUrl"] == "http://127.0.0.1:8109/mcp"
+    assert "8 MCP servers" in gem_ext["description"]
+    assert "27+1 skills" in gem_ext["description"]
+    assert "mcp_browser_browser_run_code_unsafe" in gem_ext["excludeTools"]
+    gem_zac = (REPO / "harnesses/cognitive-lead-gemini/policies/zac.toml").read_text(encoding="utf-8")
+    assert 'toolName = "mcp_browser_browser_run_code_unsafe"' in gem_zac
+
+    claude_mcp = json.loads(
+        (REPO / "harnesses/cognitive-lead-claude/.mcp.json").read_text(encoding="utf-8")
+    )
+    assert claude_mcp["mcpServers"]["browser"]["url"] == "http://127.0.0.1:8109/mcp"
+
+    codex_toml = (REPO / "harnesses/cognitive-lead-codex/config.toml.template").read_text(encoding="utf-8")
+    assert "[mcp_servers.browser]" in codex_toml
+    assert 'url = "http://127.0.0.1:8109/mcp"' in codex_toml
+
+    muse_mcp = json.loads(
+        (REPO / "harnesses/cognitive-lead-muse/mcp.json").read_text(encoding="utf-8")
+    )
+    assert muse_mcp["mcpServers"]["browser"]["url"] == "http://127.0.0.1:8109/mcp"
+
+    # Zero openchamber leaks across any modified config
+    for path in (
+        REPO / "opencode.json",
+        REPO / "harnesses/cognitive-lead-opencode/opencode.json.template",
+        REPO / "harnesses/cognitive-lead-agy/mcp_config.json",
+        REPO / "harnesses/cognitive-lead-cursor/mcp.json",
+        REPO / "harnesses/cognitive-lead-grok/config.toml.template",
+        REPO / "harnesses/cognitive-lead-gemini/gemini-extension.json",
+    ):
+        assert "openchamber" not in path.read_text(encoding="utf-8").lower(), path
+
+    # Brain profiles stay zero-MCP
+    agy_brain = (REPO / "harnesses/cognitive-lead-agy/agents/cognitive-brain.md").read_text(encoding="utf-8")
+    assert "inheritMcp: false" in agy_brain
+    gem_brain = json.loads(
+        (REPO / "harnesses/cognitive-lead-gemini/settings.brain.json").read_text(encoding="utf-8")
+    )
+    assert gem_brain["tools"]["mcp"] == []
+
+
+def test_browser_qa_skill_and_docs_grounded_in_real_tools():
+    """Skill and living docs stay under 23 KB, separate :8109 from :8107, and avoid openchamber_*."""
+    readme = README_FILE.read_text(encoding="utf-8")
+    decisions = DECISIONS_FILE.read_text(encoding="utf-8")
+    skill = SKILL_FILE.read_text(encoding="utf-8")
+
+    assert len(skill.encode("utf-8")) < 23000
+    assert "ADR-001" in decisions
+    for text in (readme, skill):
+        assert "8109" in text
+        assert "8107" in text
+        assert "blowsh" in text
+        assert "browser_snapshot" in text
+        assert "browser_close" in text
+        assert "openchamber_" not in text
+
+
+def test_live_loopback_mcp_handshake_and_skill_tool_parity():
+    """Live ephemeral Streamable HTTP handshake confirms exact 1:1 browser_* tool parity."""
+    if not (SERVER_DIR / "node_modules" / ".bin" / "playwright-mcp").is_file():
+        pytest.skip("mcp-browser-server/node_modules not installed")
+    port = _free_loopback_port()
+    proc = subprocess.Popen(
+        ["bash", str(LAUNCHER)],
+        stdout=subprocess.PIPE,
+        stderr=subprocess.PIPE,
+        text=True,
+        env=_sanitized_env(MCP_BROWSER_HOST="127.0.0.1", MCP_BROWSER_PORT=str(port)),
+    )
+    try:
+        url = f"http://127.0.0.1:{port}/mcp"
+        base_headers = {
+            "Content-Type": "application/json",
+            "Accept": "application/json, text/event-stream",
+        }
+
+        def post(payload: dict, sid: str | None = None) -> tuple[int, str | None, str]:
+            hdrs = dict(base_headers)
+            if sid:
+                hdrs["Mcp-Session-Id"] = sid
+            req = urllib.request.Request(
+                url,
+                data=json.dumps(payload).encode("utf-8"),
+                headers=hdrs,
+                method="POST",
+            )
+            with urllib.request.urlopen(req, timeout=10) as resp:
+                return (
+                    resp.status,
+                    resp.headers.get("Mcp-Session-Id") or resp.headers.get("mcp-session-id"),
+                    resp.read().decode("utf-8"),
+                )
+
+        sid = None
+        last_err: Exception | None = None
+        for _ in range(40):
+            if proc.poll() is not None:
+                raise AssertionError(
+                    f"playwright-mcp exited early ({proc.returncode}): {proc.stderr.read()}"
+                )
+            try:
+                status, sid, _body = post(
+                    {
+                        "jsonrpc": "2.0",
+                        "id": 1,
+                        "method": "initialize",
+                        "params": {
+                            "protocolVersion": "2025-03-26",
+                            "capabilities": {},
+                            "clientInfo": {"name": "hq-pytest-probe", "version": "1.0"},
+                        },
+                    }
+                )
+                assert status == 200
+                break
+            except Exception as exc:
+                last_err = exc
+                time.sleep(0.2)
+        else:
+            raise AssertionError(f"Server did not become ready on :{port}: {last_err}")
+
+        try:
+            post({"jsonrpc": "2.0", "method": "notifications/initialized"}, sid=sid)
+        except urllib.error.HTTPError:
+            pass
+
+        status, _, body = post(
+            {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
+            sid=sid,
+        )
+        assert status == 200
+        tools_payload = _parse_mcp_body(body)
+        real_tools = {t["name"] for t in tools_payload["result"]["tools"]}
+        assert "browser_snapshot" in real_tools
+        assert "browser_navigate" in real_tools
+
+        # Verify exact 1:1 parity: zero unknown tools AND zero omitted real tools.
+        for doc_path in (SKILL_FILE, README_FILE):
+            cited = set(re.findall(r"`(browser_[a-z0-9_]+)`", doc_path.read_text(encoding="utf-8")))
+            assert cited == real_tools, (
+                f"{doc_path.name} tool mismatch: unknown={sorted(cited - real_tools)}, "
+                f"omitted={sorted(real_tools - cited)}"
+            )
+    finally:
+        proc.terminate()
+        try:
+            proc.wait(timeout=5)
+        except subprocess.TimeoutExpired:
+            proc.kill()
diff --git a/tests/test_prompt_sync.py b/tests/test_prompt_sync.py
index 592b57e..b61d9a0 100644
--- a/tests/test_prompt_sync.py
+++ b/tests/test_prompt_sync.py
@@ -53,7 +53,7 @@ def test_shipped_version_is_expected_minor_bump():
     shipped = re.search(
         r"<system_version>(.*?)</system_version>", _read(SHIPPED)
     ).group(1)
-    assert shipped == "9.103.0"
+    assert shipped == "9.104.0"


 def test_shipped_prompt_documents_context_path_line_ranges():
@@ -379,9 +379,9 @@ def test_executor_contains_full_dto_mandate():
     )


-def test_shipped_prompt_version_is_9_103_0():
+def test_shipped_prompt_version_is_9_104_0():
     prompt = _read_shipped_prompt_for_approval_contract()
-    assert "9.103.0" in prompt
+    assert "9.104.0" in prompt


 def test_openui_and_openchamber_render_purged_from_prompts_and_executor():
@@ -736,7 +736,7 @@ def test_manual_prompt_courier_and_fenced_xml():
     """The manual artifact must be a courier, fenced-XML prompt with no
     automatic-only transport assumptions and no leaked MODE tags."""
     manual = _read(REPO / "system-prompt.manual.md")
-    assert "<system_version>9.103.0</system_version>" in manual
+    assert "<system_version>9.104.0</system_version>" in manual
     assert "<!--MODE:" not in manual
     assert "<!--/MODE:" not in manual
     assert "Executive Technical Output Contract" in manual
diff --git a/tests/test_zed_acp.py b/tests/test_zed_acp.py
index 7dcb7cb..6711941 100644
--- a/tests/test_zed_acp.py
+++ b/tests/test_zed_acp.py
@@ -661,8 +661,8 @@ def test_final_repo_audit_single_source_and_lifecycle_docs():
         "acp-grok",
         "acp-cursor",
         "acp-gemini",
-        "26",
         "27",
+        "28",
         "manual",
         "automatic",
         "LLM.txt",
@@ -702,7 +702,7 @@ def test_final_repo_audit_single_source_and_lifecycle_docs():

     for doc_name in ("docs/cursor.md", "docs/grok.md"):
         doc_text = (REPO / doc_name).read_text(encoding="utf-8")
-        assert "26 HQ + `cognitive-executor`" in doc_text, f"{doc_name} missing 26 HQ + `cognitive-executor`"
+        assert "27 HQ + `cognitive-executor`" in doc_text, f"{doc_name} missing 27 HQ + `cognitive-executor`"


 def test_acp_daemon_default_targets_and_clean_shutdown_matrix(tmp_path):
```
<!-- END_GIT_DIFF -->

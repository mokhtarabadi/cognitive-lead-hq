# Task 496: Add close/kill session action to web-shell left sidebar

**File:** `tasks/qa/496-web-shell-close-session-sidebar.md`
**Source:** manager
**Type:** feature
**Status:** in-progress
**Submitted:** 2026-12-20T10:33:47Z
**Started:** 2026-12-20T10:27:56Z
**Estimate:** 3h
**Deadline:** 2026-12-20

## Source Context

## Goal

Add a CSRF-protected `POST /api/tmux/kill-session` endpoint in `scripts/web-shell-proxy.py` and a two-click confirmation close/kill button on each session row in the `web-shell` left sidebar (`scripts/web-shell-sidebar.js`) so old tmux sessions can be removed directly from `https://shell.surfshield.org/`.

## Blueprint Reference

Brainstorm: required — Option O1 selected (tradeoffs T1-T3: locked POST /api/tmux/kill-session with multi-client switchover to deterministic fallback, 409 on last session, poll-safe 2-click x -> ? sidebar control with non-destructive actionError, sessions only); O2 rejected for sibling-tab disconnects and concurrent last-2-session race; O3 rejected for 260px rail clutter and out-of-scope window/pane kills.

## Manager's Notes

- Target app: **`web-shell`** (`ttyd` + `tmux` via `scripts/web-shell-proxy.py` and `scripts/web-shell-sidebar.js`, served behind `https://shell.surfshield.org/`), NOT `brain-viewer` (`127.0.0.1:8110`).
- Current verified state:
  - `scripts/web-shell-proxy.py` (lines 568–627) only exposes `GET /api/tmux/tree`, `POST /api/tmux/switch`, `POST /api/tmux/new-session`, and `POST /api/tmux/new-window`. There is no close/kill/delete endpoint.
  - `scripts/web-shell-sidebar.js` (lines 821–873) renders only chevron (collapse/expand), session switch button, and `+` (new window) per session header. There is no `⋯` menu or close button.
  - Users can currently only remove an old session from inside tmux (`tmux kill-session -t <name>` or `Ctrl+b s` -> `x` -> `y`).
- Keep the existing security model: exact `SESSION_RE` validation, `=session` exact tmux target prefix, `_check_csrf` same-origin enforcement on `POST /api/tmux/*`, `textContent` + `createElement` only rendering in the sidebar, and no page reload / WebSocket disconnect.
- Confirm whether window/pane kill buttons are out of scope (default: sessions only unless the Brain/Manager widens scope during planning).
- Never store credentials in task files, docs, or code.

## Local TODOs

- [x] Inspect `scripts/web-shell-proxy.py`, `scripts/web-shell-sidebar.js`, `docs/web-shell.md`, and `tests/test_web_shell.py`
- [x] Add `POST /api/tmux/kill-session` handler in `scripts/web-shell-proxy.py` with CSRF check, `SESSION_RE` validation, `has-session` existence check, active-client handling (switch attached client to another remaining session before killing if applicable, or reject cleanly if it is the last session—decide in plan), and updated tree response
- [x] Add a 2-click confirm close/kill button (`×` -> `?` with timeout reset) on each session header in `scripts/web-shell-sidebar.js` with accessible `aria-label`, matching theme styling, and keyboard/drawer behavior
- [x] Add unit/integration tests covering valid kill, missing session (`404`), invalid session name (`400`), CSRF rejection (`403`), and sidebar 2-click confirmation in `tests/test_web_shell.py`
- [x] Update `docs/web-shell.md` to document the new sidebar close/kill action and endpoint
- [x] Verify functionality and run `rtk test`

## Acceptance Criteria

- [x] `POST /api/tmux/kill-session` rejects non-POST methods (`405`), cross-origin requests (`403`), invalid session names (`400`), and nonexistent sessions (`404`)
- [x] Killing an existing detached or non-active tmux session succeeds (`200`) and returns the refreshed `/api/tmux/tree` payload without that session
- [x] Killing the currently attached/active session behaves safely per the approved plan (switches the client to a remaining session first or fails cleanly with a clear error) without dropping the browser tab into a broken state
- [x] Each session row in `scripts/web-shell-sidebar.js` shows a close/kill control requiring two clicks (confirm within timeout) so accidental single clicks never kill a session
- [x] Rendering stays XSS-safe (`createElement` + `textContent` only) and `docs/web-shell.md` documents the new action
- [x] Automated tests in `tests/test_web_shell.py` pass with exit code 0

## Verification Evidence

- **Test command:** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_web_shell.py -q`
- **Expected result:** All web-shell proxy and sidebar tests pass with exit code 0
- **Actual result:** `SUMMARY: 112 passed in 53.10s`
- **Exit code:** `0`
- **RED proxy run:** `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_web_shell.py -k "kill_session or kill_active" -q` -> `3 failed, 108 deselected in 2.70s` (exit `1`, `404` on unimplemented `/api/tmux/kill-session`)
- **GREEN proxy run:** same command -> `3 passed, 108 deselected in 2.78s` (exit `0`)
- **RED sidebar run:** `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_web_shell.py -k "test_sidebar_close_session_two_click_confirm_node_matrix" -q` -> `1 failed, 111 deselected in 0.76s` (exit `1`, `AssertionError: expected .clws-kill-sess on single session`)
- **GREEN sidebar run:** `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_web_shell.py -k "sidebar" -q` -> `7 passed, 105 deselected in 3.14s` (exit `0`)
- **Syntax & docs-sync gate:** `python3 -m py_compile scripts/web-shell-proxy.py && node --check scripts/web-shell-sidebar.js && python3 scripts/check_docs_sync.py` -> `docs-sync: OK` (exit `0`)
- **Task-number prose gate:** `grep -En "Task 496|#496" docs/web-shell.md scripts/README.md scripts/DECISIONS.md` -> 0 hits (exit `1`)
- **XSS & inline-script gate:** `grep -En "\.innerHTML|</script" scripts/web-shell-sidebar.js` -> 0 hits (exit `1`)
- **QA Round 1 RED regression run (`V1`–`V3`, `M1`):** `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_web_shell.py -k "test_sidebar_close_session_two_click_confirm_node_matrix" -q` -> `1 failed, 111 deselected in 0.69s` (exit `1`, `AssertionError: undefined !== true` on connected focus check `oldBtnArmed._focused`)
- **QA Round 1 GREEN full suite:** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_web_shell.py -q` -> `SUMMARY: 112 passed in 55.67s` (exit `0`)
- **QA Round 1 syntax/docs/XSS gate:** `node --check scripts/web-shell-sidebar.js && python3 scripts/check_docs_sync.py && grep -En "\.innerHTML|</script" scripts/web-shell-sidebar.js` -> `docs-sync: OK`, `xss_rc=1` (exit `0` for `node --check` and `check_docs_sync.py`, `1` = 0 hits for XSS grep)

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Accidentally killing an active tmux session running an agent or shell, or disconnecting the browser's attached tmux client when the last session is removed.
- **Rollback plan:** Revert the changes in `scripts/web-shell-proxy.py`, `scripts/web-shell-sidebar.js`, `docs/web-shell.md`, and `tests/test_web_shell.py`. Existing tmux sessions survive proxy restarts (`KillMode=process`).

---

## Execution Log & Reasoning

- **Stack skill fallback record:** This slice uses stdlib Python 3 `asyncio` (`scripts/web-shell-proxy.py`) and zero-build vanilla browser JS (`scripts/web-shell-sidebar.js`) inside HQ, so no downstream app stack skill matches and the global workflow skills (`kanban-lifecycle`, `testing-verification`, `versioning-and-release`) govern this task.
- **Schedule & claim:** Scheduled via Planner MCP (`schedule_tasks`: `496:3h:2026-12-20`) and claimed via `claim_next` into `tasks/in-progress/496-web-shell-close-session-sidebar.md`.
- **Implementation summary (Option O1, sessions only):**
  - `scripts/web-shell-proxy.py`: added `self._tmux_mutation_lock = asyncio.Lock()` in `WebShellProxy.__init__`, registered `POST /api/tmux/kill-session` in `_handle_api`, and implemented `_handle_kill_session` with strict `SESSION_RE` validation (`400`), raw line-based `list-sessions` check (`404`), sole-session guard (`409`), deterministic fallback selection (`web` if present, else first sorted), pre-kill migration of every live attached client on the target session (tolerating mid-flight disconnects while aborting with `500` if still live), exact `kill-session -t =<session>`, and refreshed tree response.
  - `scripts/web-shell-sidebar.js`: added `KILL_CONFIRM_MS = 4000`, `DESIGN.md` `--gd-*` CSS rules for `.clws-kill-sess` (including `min-width:30px` desktop / `min-width:44px` drawer touch target and `prefers-reduced-motion`), poll-safe `pendingKillSession` / `pendingKillTimer` / `killingSession` / `actionError` state, JSON `{error}` parsing in `apiRequest`, two-click `×` -> `?` button rendering with `createElement` + `textContent` only (disabled when `sessions.length <= 1`), focus transfer to the armed `?` button, TUI-safe `Escape` cancellation only when the armed button has focus, drawer/WS cleanup, and `pendingKillSession` getter on the controller.
  - `tests/test_web_shell.py`: added 3 proxy tests (`test_proxy_kill_session_validation_csrf_and_last_session_409`, `test_proxy_kill_active_session_migrates_all_attached_clients`, `test_proxy_concurrent_kill_session_preserves_last_surviving_session`) and 1 Node VM sidebar test (`test_sidebar_close_session_two_click_confirm_node_matrix`), verified red-first then green (`112 passed`).
  - Docs synced: `docs/web-shell.md`, `scripts/README.md`, `scripts/DECISIONS.md` (`ADR-018`) with zero task numbers in prose, plus `CHANGELOG.md` Parse-Then-Append entry.
  - Left `scripts/web-shell.sh`, A1 auth, and live `web-shell.service` untouched as instructed (live restart deferred until post-closure approval).
  - Note: Initial `test_sidebar_close_session_two_click_confirm_node_matrix` fake-DOM helper omitted `get firstChild()` and used `sandbox.WebShellSidebar` instead of `require()`; both test-harness issues were fixed in `tests/test_web_shell.py` without weakening any assertion.
- **QA Round 1 hotfix (`V1`, `V2`, `V3`, `M1`):**
  - `V1` (connected focus): deferred `btnToFocus.focus()` in `render(focusKillSessionName)` until after `listEl.appendChild(group)` so real browsers focus the newly armed `?` button.
  - `V2` (background refreshes preserve `actionError`): passed `{ preserveActionError: true }` from the delayed post-WS-open refresh, `visibilitychange`, `window` `focus`, and `setInterval` poll calls (keeping explicit `Retry` and initial `mountDom` load clearing `actionError`).
  - `V3` (mobile drawer focus guard): guarded `win.term.focus()` inside `killSession` with `!isDrawer` so mobile users stay in the drawer after closing a session.
  - `M1` (regression test oracles): updated `test_sidebar_close_session_two_click_confirm_node_matrix` in `tests/test_web_shell.py` to enforce DOM connectedness in `focus()`, use numeric tmux IDs (`@1`/`%1`, `@2`/`%2`), test `visibilitychange` + `window` `focus` preservation of `409` `actionError`, `404` follow-up `GET /api/tmux/tree` with preserved error text, in-flight double-click `disabled` + `aria-busy` guard, and mobile drawer `termFocusCalls === 0`. Total suite count stayed `112 passed`, so `CHANGELOG.md` remained unchanged.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 9c6fd1f..e1ecf9d 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -16,6 +16,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Task 496 — Web shell serialized session close endpoint and two-click sidebar confirmation (2026-12-20):** added `asyncio.Lock`-serialized `POST /api/tmux/kill-session` in `scripts/web-shell-proxy.py` enforcing Basic auth (`401`), `POST`-only (`405`), same-origin CSRF (`403`), `application/json` (`415`), `SESSION_RE`/`CLIENT_ID_RE` validation (`400`), exact `=<session>` existence checks (`404`), `409` refusal on the last remaining session, and pre-kill migration of every live attached client to a deterministic surviving fallback (`web` if present, else first sorted) with baseline security headers and refreshed tree output. Added a poll-safe, TUI-safe two-click `×` -> `?` session close control (`.clws-kill-sess`, `4s` timeout, disabled on sole session, non-destructive `actionError`, `DESIGN.md` `--gd-*` tokens, `textContent`-only rendering, sessions only) in `scripts/web-shell-sidebar.js`. Added 4 red-first TDD tests in `tests/test_web_shell.py` (`112 passed in 53.10s` via `rtk test`), and synced `docs/web-shell.md`, `scripts/README.md`, and `scripts/DECISIONS.md` (`ADR-018`).
+
 - **Task 494 — Headless browser MCP server (`@playwright/mcp@0.0.88`) and 8-harness wiring (2026-12-19):** added `mcp-browser-server/` (`.gitignore`, pinned `package.json`, DSP `run-browser-mcp.sh`, `README.md`, `DECISIONS.md` `ADR-001`) and `services/mcp-browser.service` (`http://127.0.0.1:8109/mcp`, `--headless --isolated`, `MemoryMax=1536M`, `TasksMax=256`, `TZ=UTC`, zero secrets), keeping local UI QA strictly separate from `blowsh` (`:8107`). Created fresh `skill-templates/browser-qa/SKILL.md` (< 23 KB) strictly from live `tools/list` (25 real tools, noting `browser_run_code_unsafe` as forbidden for standard QA and default omission of `--allowed-hosts` to avoid HTTP `403` on portful `Host` headers); added pointer in `skill-templates/testing-verification/SKILL.md`. Updated `services/{README,DECISIONS}.md` (`ADR-006`), `docs/architecture.md`, `agents/cognitive-executor.md` (`7 -> 8` MCP servers), root `opencode.json`, all 8 harnesses + 4 translation rule files, `scripts/build_antigravity_plugin.py` banners (all Brain profiles kept zero-MCP), and `prompts/fragments/{01-system_version,07-agent_skills_registry}.md` (`9.103.0 -> 9.104.0`). Updated 3 version pins in `tests/test_prompt_sync.py`. Regenerated `system-prompt.md`, `system-prompt.manual.md`, 8 stage prompts, and 248 files across 8 harnesses. Phase 5 restored the V2 Repo-to-Global Split in `opencode.json` (Option D1: permissions only, no `mcp` block), updated `gemini-extension.json` to `27+1 skills`, synchronized `README.md`, `LLM.txt` (version `9.104.0`, 8 MCPs, 27/28 skills), `docs/{services,cursor,gemini-cli,antigravity,grok,README}.md`, `brain-viewer/README.md` (`?v=13`), and `.opencode/memory/` shards + regenerated `index.md` (`41 memories indexed`), and updated `tests/test_zed_acp.py` skill-count needles (`26/27 -> 27/28`). Verification: `tests/test_browser_mcp.py` `25 passed` (incl. live loopback handshake & 1:1 skill/README tool parity, D1 split, V1 `browser_run_code_unsafe` denies, V2 strict host/origin validation, V3 `node >=20`, V5–V7 `LLM.txt` provisioning order & `docs/cursor.md` 8 daemons); `test_zed_acp` + `test_tool_catalog_truth` + `test_skill_registry` + `test_brain_harness_agents` + `test_stage_prompts` `87 passed`; `test_prompt_sync` (`not test_prompt_composer_defaults_to_manual_prompt`) `89 passed, 1 deselected`; `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `agy plugin validate --strict` (`skills 27 · mcpServers 8`), and `check_docs_sync.py` all exit `0`; `ZERO_TASK_NUMBER_LEAKS`; `AGENTS.md` untouched (`19186` bytes).

 - **Task 493 — Code search graph precision and agent/skill/prompt wiring (2026-12-19):** fixed `query_graph` comment-seed hijacking (G1) in `mcp-context-server/server.py` by adding `_comment_node_ids(data)` (explicit `kind == "comment"` plus legacy schema-3 `contains[INFERRED]` fallback), widening `_rank_graph_nodes` with `6/4/2/1` weights and exact non-comment pinning, and partitioning `primary_scored` from `comment_scored` inside `_render_query_graph_result` (keeping ADR-014 comment-only fallback and `cand_nodes = [n for _, n in scored[:30]]` intact). Added TypeScript `.mts`/`.cts` parity (G2) in `mcp-context-server/graph.py` (`_AST_LANG_IDS`). Synced `mcp-context-server/README.md` (16 tools, `vector.py`, fastembed `BAAI/bge-small-en-v1.5` + `rrf_fuse(k=60)` runtime truth, comment fallback, `.mts`/`.cts`) and prepended `ADR-023` in `mcp-context-server/DECISIONS.md` (leaving historical duplicate `ADR-014` untouched). Upgraded `skill-templates/` (`code-search`, `debug-instrumentation`, `testing-verification`, `governance`, `design-md`), `agents/{cognitive-executor,cognitive-discovery}.md`, `opencode.json` (8 explicit bare allow entries for graph/AST tools; ZAC deny block preserved), and ADR-004/ADR-005-compliant `prompts/fragments/` (`01-system_version` bumped `9.102.0` -> `9.103.0`, `07-agent_skills_registry`, `personas/{software-architect,senior-programmer,project-planner}`, `09-hands_protocols`, `11-execution_workflow`); updated 3 version pins in `tests/test_prompt_sync.py`. Regenerated `system-prompt.md`, `system-prompt.manual.md`, 8 stage prompts, and 243 files across 8 harnesses. Verification: `mcp-context-server` suite `170 passed`; prompt/stage/harness suite `139 passed, 1 pre-existing unrelated failure` (`test_prompt_composer_defaults_to_manual_prompt` in untouched `tools/prompt-composer/index.html`); `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `agy plugin validate --strict harnesses/cognitive-lead-agy`, `check_docs_sync.py`, and live G1 + exact-comment-ID dogfood probe (`G1_AND_EXACT_COMMENT_ID_OK`) all exit `0`.
diff --git a/docs/web-shell.md b/docs/web-shell.md
index f03f7ff..3c2df34 100644
--- a/docs/web-shell.md
+++ b/docs/web-shell.md
@@ -179,6 +179,14 @@ The served page includes an in-place `Ctrl+b s` tmux tree sidebar
 - `+` on a session calls `POST /api/tmux/new-window`; `+ New session` validates
   the name and calls `POST /api/tmux/new-session` in-place; `Paste` sends
   clipboard text to the terminal.
+- `×` on a session row is a two-click close control (`×` -> `?`, auto-reset
+  after `4s`) calling `POST /api/tmux/kill-session`. When the target session
+  has attached browser tabs or tmux clients, the proxy switches every live
+  client to a deterministic surviving session (`web` if present, else first
+  sorted) before closing with exact `=<session>` targeting. The last remaining
+  session cannot be closed (`×` is disabled in the UI and the proxy returns
+  HTTP `409`). Pressing `Escape` cancels confirmation only when the armed `?`
+  button has focus so TUI `Escape` stays untouched.
 - The sidebar re-validates every payload and renders with `textContent` only,
   never markup. Global bare `refresh-client -S` hooks and the old `OSC 2`
   title serializer are removed so detached creates never trigger
diff --git a/scripts/DECISIONS.md b/scripts/DECISIONS.md
index 3e44a01..f49fc4d 100644
--- a/scripts/DECISIONS.md
+++ b/scripts/DECISIONS.md
@@ -128,3 +128,10 @@
 - **Decision:** Load Google Fonts v2 CDN (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) in both sidebar modes and use `"JetBrains Mono", "Vazirmatn", ui-monospace, ...` for xterm; enforce UTF-8 `LANG` before the first tmux call, run `tmux -u`, and propagate `tmux set-environment -g LANG`; add `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and `Referrer-Policy: no-referrer` to API/auth and proxied HTTP responses; add Light/Dark toggle (`Alt+Shift+L`) with persisted preference and live xterm theme update, plus Focus Mode (`Alt+Shift+F`) with a floating restore bar; `Escape` closes only the mobile drawer to preserve TUI behavior; keep the mobile bar and sidebar on `--gd-*` tokens with a live connection dot.
 - **Consequences:** Both surfaces share CDN-first typography and token parity; Persian/Arabic text survives tmux; browser responses carry baseline hardening headers; theme/focus state is per-browser local storage; no A1 auth or tmux lifecycle behavior changes.
 - **Rollback:** Revert the CDN/CSS/JS changes, restart `web-shell.service` (and brain-viewer if running), and clear cached `~/.cache/web-shell/index-*.html` by relaunch.
+
+## [2026-12-20] ADR-018: Serialized in-place session close endpoint and two-click sidebar confirmation
+
+- **Context:** Users could create and switch tmux sessions in the web shell sidebar, but had no way to close old sessions without typing `tmux kill-session` inside the terminal. Closing a session while browser tabs were attached risked disconnecting sibling tabs or destroying the last remaining tmux session under concurrent clicks.
+- **Decision:** Add a CSRF-protected `POST /api/tmux/kill-session` handler in `scripts/web-shell-proxy.py` serialized by `asyncio.Lock` (`_tmux_mutation_lock`): reject invalid names (`400`), missing sessions (`404`), and attempts to close the last remaining session (`409`), migrate every live attached client on the target session to a deterministic fallback (`web` if present, else first sorted) before executing `kill-session -t =<session>`, and return the refreshed tree. Add a two-click `×` -> `?` confirmation control (`.clws-kill-sess`, `4s` timeout, disabled on sole remaining session, poll-safe, TUI-safe `Escape` only when focused, non-destructive `actionError`) on session rows only in `scripts/web-shell-sidebar.js` using `DESIGN.md` `--gd-*` tokens and `textContent` rendering.
+- **Consequences:** Old tmux sessions can be closed cleanly from the sidebar without disconnecting sibling tabs, without concurrent last-two-session races, and without window/pane clutter on the 260px rail. Window and pane kill controls stay out of scope.
+- **Rollback:** Revert `scripts/web-shell-proxy.py`, `scripts/web-shell-sidebar.js`, `docs/web-shell.md`, and `tests/test_web_shell.py`, then restart `web-shell.service` (`KillMode=process`, tmux sessions survive).
diff --git a/scripts/README.md b/scripts/README.md
index 8e46571..6a75c01 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -10,9 +10,9 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 - `build_antigravity_plugin.py` — Unified 8-harness plugin builder (`HARNESS_REGISTRY`) generating all active Hands plugin/extension adapters from OpenCode sources: Antigravity (`harnesses/cognitive-lead-agy/`, splitting >23 KB `SKILL.md` bodies into `references/continued-*.md`), OpenCode baseline (`harnesses/cognitive-lead-opencode/`), Cursor (`harnesses/cognitive-lead-cursor/`, emitting both `cognitive-executor` and `cognitive-discovery` agents), Grok Build TUI (`harnesses/cognitive-lead-grok/`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`), plus syncing `zac_guard.py` into scaffolded future harnesses (`cognitive-lead-claude`, `cognitive-lead-codex`, `cognitive-lead-muse`). Supports `--target all|antigravity|opencode|cursor|grok|gemini|claude|codex|muse` and `--check` (with manifest uniqueness validation). It also emits the zero-tool `cognitive-brain` profiles from `system-prompt.manual.md` plus the OpenUI skill (OpenCode `brain-profile/`, Gemini `prompts/brain.md` and `settings.brain.json`, Claude `prompts/brain.md` and `launch-brain.sh`). `system-prompt.manual.md` itself stays untouched.
 - `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`). Interactive `agy`/`agy acp` and `grok`/`grok agent` inject `--agent cognitive-executor`. `oc-hands` is plain `opencode` (`default_agent` is `cognitive-executor`; OpenCode 2.4.5 rejects `--agent`). Other subcommands (`plugin`, `mcp`, `extensions`, `update`) pass through. `*-brain` launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) select the zero-tool Brain agent with no auto-approve flags.
 - `web-shell.sh` — Localhost-only web shell: launches `scripts/web-shell-proxy.py` fronting internal `ttyd` when `WEB_SHELL_SIDEBAR=1` (or execs `ttyd` directly when `WEB_SHELL_SIDEBAR=0`). Basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, origin check `-O`, URL-arg `-a` client-tag/fallback routing, client cap `-m`, cached `ttyd -I` index injecting PWA metadata plus Google Fonts v2 CDN head (both sidebar modes), the OSC 52 bridge, the sessions sidebar, and the mobile layer; UTF-8 `LANG` is enforced before the first tmux call with `tmux -u` and `set-environment -g LANG`; `--tmux-attach` creates the target session race-free (exact-match `has-session -t "=${SESSION}"`), wires `allow-passthrough`/`set-clipboard`/`mouse`/`extended-keys` CSI u/`history-limit 50000`/idempotent `terminal-features`, unsets stale bare global `refresh-client -S` hooks, records optional `@clws_tty_<client_tag>`, opens the opt-in `pipe-pane` sink atomically through `if-shell -F`, then attaches with `exec tmux new-session -A -s "$SESSION"`; `--log-sink` rotates `0600` logs under a `0700` directory and prunes strictly session-scoped `^{session}-\d{8}T\d{6}Z-\d+\.log$` files. `rightClickSelectsWord=false` preserves TUI paste, terminal font is JetBrains Mono stack, and Zmodem/trzsz/Sixel stay binary-gated. See `docs/web-shell.md`.
-- `web-shell-proxy.py` — Stdlib-only `asyncio` loopback HTTP/WebSocket reverse proxy and `/api/tmux/*` control plane (`GET /api/tmux/tree`, `POST /api/tmux/{switch,new-session,new-window}`): constant-time Basic auth (`hmac.compare_digest`), strict `Origin`/CSRF (`403`), `application/json` (`415`), header/body bounds (`431`/`413`), regex input allowlists, raw bidirectional `/ws` tunnel stripping untrusted `?arg=`, per-tab `@clws_tty_<id>` client isolation (`409` if ambiguous), baseline security headers on API/auth and proxied HTTP responses (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), and clean `SIGTERM` child reap without touching tmux. See `docs/web-shell.md` and ADR-016.
+- `web-shell-proxy.py` — Stdlib-only `asyncio` loopback HTTP/WebSocket reverse proxy and `/api/tmux/*` control plane (`GET /api/tmux/tree`, `POST /api/tmux/{switch,new-session,new-window,kill-session}`): constant-time Basic auth (`hmac.compare_digest`), strict `Origin`/CSRF (`403`), `application/json` (`415`), header/body bounds (`431`/`413`), regex input allowlists, raw bidirectional `/ws` tunnel stripping untrusted `?arg=`, per-tab `@clws_tty_<id>` client isolation (`409` if ambiguous), `asyncio.Lock`-serialized `kill-session` with multi-client migration to a deterministic fallback and `409` last-session refusal, baseline security headers on API/auth and proxied HTTP responses (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), and clean `SIGTERM` child reap without touching tmux. See `docs/web-shell.md` and ADR-016.
 - `web-shell-osc52.js` — Write-only OSC 52 clipboard bridge (Node-testable streaming parser + browser WebSocket shim, read queries blocked, 1 MiB cap, toast fallback); also owns the pure `handleTerminalKeyEvent` copy/paste and CSI-u Shift+Enter policy; embedded into the served page, never committed as minified HTML.
-- `web-shell-sidebar.js` — In-place `Ctrl+b s` tmux tree sidebar (Node-testable validators, `normalizeTreePayload`, `appendClientIdToWsUrl`, `DESIGN.md` Graphite Desk expandable `sessions -> windows -> panes` UI, `textContent`-only rendering, 260px desktop rail / mobile drawer, Light/Dark + Focus/Fullscreen controls, in-place switch/new-session/new-window, paste control). See `docs/web-shell.md` and ADR-016.
+- `web-shell-sidebar.js` — In-place `Ctrl+b s` tmux tree sidebar (Node-testable validators, `normalizeTreePayload`, `appendClientIdToWsUrl`, `DESIGN.md` Graphite Desk expandable `sessions -> windows -> panes` UI, `textContent`-only rendering, 260px desktop rail / mobile drawer, Light/Dark + Focus/Fullscreen controls, in-place switch/new-session/new-window, poll-safe two-click `×` -> `?` session close control with non-destructive inline action errors, paste control). See `docs/web-shell.md` and ADR-016.
 - `web-shell-tmux-restore.sh` — Bounded tmux-resurrect boot restore wrapper (validated timeout, once-per-server guard, process-group spinner cleanup). See ADR-015.
 - `web-shell-mobile.js` — Coarse-pointer-only mobile layer (Node-testable auto-font rules + fixed touch-key table; phone font 12px/14px via `window.term`, 44px toolbar sending ttyd INPUT frames including `^R` copy-mode search, wake lock); injected after the OSC 52 bridge, desktops untouched. See `docs/web-shell.md` (On a phone) and ADR-008.
 - `web-shell.tmux.conf` — Canonical tmux persistence config, installed as `~/.config/tmux/tmux.conf`: `tmux-resurrect` + `tmux-continuum` settings with `if-shell`-guarded plugin sourcing and the bounded `run-shell -b` restore wrapper. See ADR-015.
diff --git a/scripts/web-shell-proxy.py b/scripts/web-shell-proxy.py
index 48028b3..c24a87e 100644
--- a/scripts/web-shell-proxy.py
+++ b/scripts/web-shell-proxy.py
@@ -401,6 +401,7 @@ class WebShellProxy:
         self.expected_auth = expected_auth
         self._active_writers: set[asyncio.StreamWriter] = set()
         self._active_client_ids: dict[str, int] = {}
+        self._tmux_mutation_lock = asyncio.Lock()
         self.server: asyncio.AbstractServer | None = None

     async def start(self) -> None:
@@ -580,6 +581,7 @@ class WebShellProxy:
             "/api/tmux/switch",
             "/api/tmux/new-session",
             "/api/tmux/new-window",
+            "/api/tmux/kill-session",
         ):
             await self._send_and_close(
                 writer, _json_response(404, {"error": "not found"})
@@ -625,6 +627,8 @@ class WebShellProxy:
             await self._handle_new_session(payload, cid, writer)
         elif path == "/api/tmux/new-window":
             await self._handle_new_window(payload, cid, writer)
+        elif path == "/api/tmux/kill-session":
+            await self._handle_kill_session(payload, cid, writer)

     async def _handle_switch(
         self,
@@ -825,6 +829,103 @@ class WebShellProxy:
         tree = await _build_tree(client_id)
         await self._send_and_close(writer, _json_response(200, tree))

+    async def _handle_kill_session(
+        self,
+        payload: dict[str, Any],
+        client_id: str | None,
+        writer: asyncio.StreamWriter,
+    ) -> None:
+        """Close an existing tmux session safely after migrating attached clients.
+
+        Serialized through ``self._tmux_mutation_lock`` so concurrent kills
+        across browser tabs cannot destroy the last remaining tmux session.
+        Every live client attached to ``session`` is switched to a deterministic
+        surviving session before ``kill-session -t =<session>`` runs so tmux's
+        ``detach-on-destroy`` never disconnects sibling tabs.
+        """
+        session = payload.get("session")
+        if not isinstance(session, str) or not SESSION_RE.match(session):
+            await self._send_and_close(
+                writer, _json_response(400, {"error": "invalid session name"})
+            )
+            return
+
+        async with self._tmux_mutation_lock:
+            rc_ls, out_ls, _err_ls = await _tmux_exec(
+                "list-sessions", "-F", "#{session_name}"
+            )
+            # Keep raw line names (no .strip()) so whitespace-padded invalid names cannot alias valid ones.
+            all_sessions = (
+                [line for line in out_ls.splitlines() if line] if rc_ls == 0 else []
+            )
+            if session not in all_sessions:
+                await self._send_and_close(
+                    writer, _json_response(404, {"error": "session not found"})
+                )
+                return
+
+            remaining = sorted(
+                s for s in all_sessions if s != session and SESSION_RE.match(s)
+            )
+            if not remaining:
+                await self._send_and_close(
+                    writer,
+                    _json_response(
+                        409, {"error": "cannot close the last remaining session"}
+                    ),
+                )
+                return
+
+            # Deterministic fallback: prefer default 'web' session when present, else first sorted.
+            fallback = "web" if "web" in remaining else remaining[0]
+
+            # Migrate every live client currently attached to the target session before killing it.
+            live_clients = await _list_live_clients()
+            attached_clients = [c for c in live_clients if c["session"] == session]
+            if attached_clients:
+                await _ensure_session_ergonomics(fallback)
+                for client in attached_clients:
+                    rc_sw, _out_sw, err_sw = await _tmux_exec(
+                        "switch-client", "-c", client["tty"], "-t", f"={fallback}"
+                    )
+                    if rc_sw != 0:
+                        # Tolerate a client that disconnected mid-flight; abort if still live.
+                        current_ttys = {c["tty"] for c in await _list_live_clients()}
+                        if client["tty"] in current_ttys:
+                            await self._send_and_close(
+                                writer,
+                                _json_response(
+                                    500,
+                                    {
+                                        "error": f"switch-client failed: {err_sw.strip()}"
+                                    },
+                                ),
+                            )
+                            return
+
+            rc_kill, _out_k, err_kill = await _tmux_exec(
+                "kill-session", "-t", f"={session}"
+            )
+            if rc_kill != 0:
+                rc_has, _o_h, _e_h = await _tmux_exec(
+                    "has-session", "-t", f"={session}"
+                )
+                if rc_has != 0:
+                    await self._send_and_close(
+                        writer, _json_response(404, {"error": "session not found"})
+                    )
+                    return
+                await self._send_and_close(
+                    writer,
+                    _json_response(
+                        500, {"error": f"cannot close session: {err_kill.strip()}"}
+                    ),
+                )
+                return
+
+            tree = await _build_tree(client_id)
+        await self._send_and_close(writer, _json_response(200, tree))
+
     async def _pipe_stream(
         self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
     ) -> None:
diff --git a/scripts/web-shell-sidebar.js b/scripts/web-shell-sidebar.js
index 31de955..b1de8cd 100644
--- a/scripts/web-shell-sidebar.js
+++ b/scripts/web-shell-sidebar.js
@@ -42,6 +42,8 @@
   var STORAGE_KEY = "web-shell-sidebar-collapsed";
   /** Visibility-aware tree refresh interval in milliseconds. */
   var POLL_INTERVAL_MS = 2500;
+  /** Two-click session close confirmation timeout in milliseconds. */
+  var KILL_CONFIRM_MS = 4000;

   /**
    * Generate a random per-tab client tag (`cl_<16 hex>`).
@@ -335,6 +337,10 @@
     "#web-shell-sidebar-list .clws-badge{color:var(--gd-muted,#8C99AB);font:11px/1 var(--gd-mono,\"JetBrains Mono\",\"Vazirmatn\",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace);",
     "background:var(--gd-raised,#1B2430);border:1px solid var(--gd-border,#263141);border-radius:4px;padding:2px 4px}",
     "#web-shell-sidebar-list .clws-add-win{min-width:30px;min-height:32px;padding:0;text-align:center}",
+    "#web-shell-sidebar-list .clws-kill-sess{min-width:30px;min-height:32px;padding:0;text-align:center;background:transparent;border-color:transparent;color:var(--gd-muted,#8C99AB);transition:background 120ms ease-out,border-color 120ms ease-out,color 120ms ease-out}",
+    "#web-shell-sidebar-list .clws-kill-sess:hover:not(:disabled){color:var(--gd-danger,#F87171);border-color:var(--gd-danger,#F87171);background:rgba(248,113,113,0.12)}",
+    "#web-shell-sidebar-list .clws-kill-sess[data-confirm=true]{color:var(--gd-danger,#F87171);border-color:var(--gd-danger,#F87171);background:rgba(248,113,113,0.16);font-weight:700}",
+    "#web-shell-sidebar-list .clws-kill-sess:disabled{opacity:0.4;cursor:not-allowed}",
     "#web-shell-sidebar-list .clws-windows{display:flex;flex-direction:column;gap:2px;padding-left:14px}",
     "#web-shell-sidebar-list .clws-window-btn,#web-shell-sidebar-list .clws-pane-btn{",
     "display:flex;align-items:center;justify-content:space-between;gap:6px;width:100%;box-sizing:border-box;",
@@ -358,8 +364,9 @@
     "body.clws-drawer #web-shell-sidebar.clws-open{transform:translateX(0);visibility:visible;pointer-events:auto}",
     "body.clws-drawer #web-shell-sidebar-backdrop.clws-open{display:block}",
     "body.clws-drawer #web-shell-sidebar-list .clws-session-header,body.clws-drawer #web-shell-sidebar-list button,body.clws-drawer #web-shell-sidebar button{min-height:44px}",
+    "body.clws-drawer #web-shell-sidebar-list .clws-kill-sess,body.clws-drawer #web-shell-sidebar-list .clws-add-win{min-width:44px}",
     "@media (max-width:520px){#web-shell-sidebar input{font-size:16px}}",
-    "@media (prefers-reduced-motion:reduce){#web-shell-sidebar{transition:none}}",
+    "@media (prefers-reduced-motion:reduce){#web-shell-sidebar,#web-shell-sidebar-list .clws-kill-sess{transition:none}}",
   ].join("");

   /**
@@ -432,10 +439,16 @@
     var collapsedSessions = {};
     var wsDisconnected = false;
     var apiError = "";
+    var actionError = "";
+    var pendingKillSession = null;
+    var pendingKillTimer = null;
+    var killingSession = null;
     var mounted = false;
     var isDrawer = false;
     var desktopCollapsed = safeGetStorage(storage, STORAGE_KEY) === "1";
     var setTimeoutFn = scope.setTimeout || (win && win.setTimeout) || (typeof setTimeout === "function" ? setTimeout : null);
+    var clearTimeoutFn = scope.clearTimeout || (win && win.clearTimeout) || (typeof clearTimeout === "function" ? clearTimeout : null);
+    var killConfirmMs = typeof scope.killConfirmMs === "number" && scope.killConfirmMs > 0 ? scope.killConfirmMs : KILL_CONFIRM_MS;
     var currentTheme = "dark";
     var focusMode = false;

@@ -622,13 +635,60 @@
         " \u2014 Web Shell";
     }

-    function applyTree(raw) {
+    function clearPendingKill(shouldRender) {
+      if (pendingKillTimer !== null && typeof clearTimeoutFn === "function") {
+        clearTimeoutFn(pendingKillTimer);
+      }
+      pendingKillTimer = null;
+      var hadPending = pendingKillSession !== null;
+      pendingKillSession = null;
+      if (shouldRender && hadPending) {
+        render();
+      }
+    }
+
+    function armKillSession(sessionName) {
+      if (!lastTree || lastTree.sessions.length <= 1 || killingSession) {
+        return;
+      }
+      clearPendingKill(false);
+      actionError = "";
+      pendingKillSession = sessionName;
+      if (typeof setTimeoutFn === "function") {
+        pendingKillTimer = setTimeoutFn(function () {
+          pendingKillTimer = null;
+          if (pendingKillSession === sessionName) {
+            pendingKillSession = null;
+            render();
+          }
+        }, killConfirmMs);
+      }
+      render(sessionName);
+    }
+
+    function applyTree(raw, opts) {
       var normalized = normalizeTreePayload(raw);
       if (!normalized) {
         return false;
       }
       lastTree = normalized;
       apiError = "";
+      if (!(opts && opts.preserveActionError)) {
+        actionError = "";
+      }
+      // Keep an armed close button alive across background polls while the session still exists.
+      if (pendingKillSession) {
+        var stillExists = false;
+        for (var i = 0; i < normalized.sessions.length; i++) {
+          if (normalized.sessions[i].name === pendingKillSession) {
+            stillExists = true;
+            break;
+          }
+        }
+        if (!stillExists || normalized.sessions.length <= 1) {
+          clearPendingKill(false);
+        }
+      }
       updateDocumentTitle(normalized);
       render();
       return true;
@@ -647,20 +707,41 @@
       }
       return fetchFn(url, opts).then(function (resp) {
         if (!resp || !resp.ok) {
-          throw new Error("HTTP " + (resp ? resp.status : "error"));
+          var statusCode = resp ? resp.status : 0;
+          var fallbackMsg = "HTTP " + (resp ? resp.status : "error");
+          if (resp && typeof resp.json === "function") {
+            return resp
+              .json()
+              .catch(function () {
+                return null;
+              })
+              .then(function (errBody) {
+                var serverMsg =
+                  errBody && typeof errBody.error === "string" && errBody.error.trim()
+                    ? errBody.error.trim().slice(0, 160)
+                    : fallbackMsg;
+                var err = new Error(serverMsg);
+                err.status = statusCode;
+                throw err;
+              });
+          }
+          var plainErr = new Error(fallbackMsg);
+          plainErr.status = statusCode;
+          throw plainErr;
         }
         return resp.json();
       });
     }

-    function refreshTree() {
+    function refreshTree(opts) {
       if (!fetchFn) {
         return Promise.resolve(false);
       }
+      var preserveActionError = !!(opts && opts.preserveActionError);
       var url = "/api/tmux/tree?client_id=" + encodeURIComponent(clientId);
       return apiRequest("GET", url)
         .then(function (data) {
-          if (!applyTree(data)) {
+          if (!applyTree(data, { preserveActionError: preserveActionError })) {
             apiError = "Invalid tmux tree response";
             render();
             return false;
@@ -675,6 +756,8 @@
     }

     function switchTarget(payload) {
+      actionError = "";
+      clearPendingKill(false);
       var reqBody = {
         client_id: clientId,
         session: payload.session,
@@ -702,6 +785,8 @@
     }

     function createWindowInSession(sessionName) {
+      actionError = "";
+      clearPendingKill(false);
       return apiRequest("POST", "/api/tmux/new-window", {
         client_id: clientId,
         session: sessionName,
@@ -723,6 +808,8 @@
     }

     function createSession(name) {
+      actionError = "";
+      clearPendingKill(false);
       return apiRequest("POST", "/api/tmux/new-session", {
         client_id: clientId,
         name: name,
@@ -745,17 +832,49 @@
         });
     }

+    function killSession(sessionName) {
+      if (killingSession) {
+        return Promise.resolve(false);
+      }
+      clearPendingKill(false);
+      actionError = "";
+      killingSession = sessionName;
+      render();
+      return apiRequest("POST", "/api/tmux/kill-session", {
+        client_id: clientId,
+        session: sessionName,
+      })
+        .then(function (data) {
+          killingSession = null;
+          delete collapsedSessions[sessionName];
+          applyTree(data);
+          if (win && win.term && typeof win.term.focus === "function") {
+            win.term.focus();
+          }
+          return true;
+        })
+        .catch(function (err) {
+          killingSession = null;
+          actionError = err && err.message ? err.message : "Failed to close session";
+          render();
+          if (err && err.status === 404) {
+            refreshTree({ preserveActionError: true });
+          }
+          return false;
+        });
+    }
+
     /**
      * Render the 4-state Ctrl+b s tree using textContent + createElement only.
      */
-    function render() {
+    function render(focusKillSessionName) {
       if (!mounted || !listEl || !statusEl) {
         return;
       }
       while (listEl.firstChild) {
         listEl.removeChild(listEl.firstChild);
       }
-      var hasError = wsDisconnected || !!apiError;
+      var hasError = wsDisconnected || !!apiError || !!actionError;
       var connDotEl = doc && doc.getElementById ? doc.getElementById("web-shell-conn-dot") : null;
       if (connDotEl) {
         if (!connDotEl.dataset) connDotEl.dataset = {};
@@ -792,6 +911,7 @@
         retry.type = "button";
         retry.textContent = "Retry";
         retry.addEventListener("click", function () {
+          actionError = "";
           refreshTree();
         });
         listEl.appendChild(retry);
@@ -804,7 +924,11 @@
       }

       var sessions = lastTree.sessions;
-      if (sessions.length <= 1) {
+      if (actionError) {
+        statusEl.textContent = actionError;
+      } else if (pendingKillSession) {
+        statusEl.textContent = "Click ? again to close " + pendingKillSession;
+      } else if (sessions.length <= 1) {
         statusEl.textContent = sessions.length ? "Only one session" : "No sessions yet";
       } else {
         statusEl.textContent = sessions.length + " sessions";
@@ -867,11 +991,63 @@
             createWindowInSession(sess.name);
           });

+          var isLastSession = sessions.length <= 1;
+          var isArmed = pendingKillSession === sess.name && !isLastSession;
+          var isKilling = killingSession === sess.name;
+          var killBtn = doc.createElement("button");
+          killBtn.type = "button";
+          killBtn.className = "clws-kill-sess";
+          killBtn.setAttribute("data-kill-session", sess.name);
+          killBtn.setAttribute("data-confirm", isArmed ? "true" : "false");
+          if (isLastSession || (killingSession && !isKilling)) {
+            killBtn.disabled = true;
+            killBtn.setAttribute("aria-disabled", "true");
+          }
+          if (isKilling) {
+            killBtn.disabled = true;
+            killBtn.setAttribute("aria-busy", "true");
+            killBtn.setAttribute("aria-label", "Closing session " + sess.name);
+            killBtn.title = "Closing session " + sess.name;
+            killBtn.textContent = "\u2026";
+          } else if (isArmed) {
+            killBtn.setAttribute("aria-label", "Confirm close session " + sess.name);
+            killBtn.title = "Click again to close session " + sess.name;
+            killBtn.textContent = "?";
+          } else if (isLastSession) {
+            killBtn.setAttribute("aria-label", "Cannot close the last remaining session");
+            killBtn.title = "Cannot close the last remaining session";
+            killBtn.textContent = "\u00d7";
+          } else {
+            killBtn.setAttribute("aria-label", "Close session " + sess.name);
+            killBtn.title = "Close session " + sess.name;
+            killBtn.textContent = "\u00d7";
+          }
+          killBtn.addEventListener("click", function (ev) {
+            if (ev && ev.stopPropagation) {
+              ev.stopPropagation();
+            }
+            if (killBtn.disabled || killingSession) {
+              return;
+            }
+            if (pendingKillSession === sess.name) {
+              killSession(sess.name);
+            } else {
+              armKillSession(sess.name);
+            }
+          });
+
           header.appendChild(chevron);
           header.appendChild(sessBtn);
           header.appendChild(addWinBtn);
+          header.appendChild(killBtn);
           group.appendChild(header);

+          if (focusKillSessionName === sess.name && typeof killBtn.focus === "function") {
+            try {
+              killBtn.focus();
+            } catch (_err) {}
+          }
+
           if (!isCollapsed && sess.windows.length) {
             var winsBox = doc.createElement("div");
             winsBox.className = "clws-windows";
@@ -969,6 +1145,7 @@
       if (!mounted || !rootEl || !backdropEl) {
         return;
       }
+      clearPendingKill(false);
       rootEl.classList.remove("clws-open");
       backdropEl.classList.remove("clws-open");
       if (isDrawer) {
@@ -1011,10 +1188,14 @@
         });
         ws.addEventListener("close", function () {
           wsDisconnected = true;
+          killingSession = null;
+          clearPendingKill(false);
           render();
         });
         ws.addEventListener("error", function () {
           wsDisconnected = true;
+          killingSession = null;
+          clearPendingKill(false);
           render();
         });
         return ws;
@@ -1198,8 +1379,19 @@
           applyTheme(currentTheme === "light" ? "dark" : "light");
           return;
         }
-        // Escape closes ONLY an open mobile drawer; never exit Focus Mode (TUI safety).
+        // Escape disarms an armed kill button ONLY when it has focus, or closes the mobile drawer; never steal TUI Escape.
         if (ev.key === "Escape") {
+          var activeEl = doc ? doc.activeElement : null;
+          if (
+            pendingKillSession &&
+            activeEl &&
+            typeof activeEl.getAttribute === "function" &&
+            activeEl.getAttribute("data-kill-session") === pendingKillSession
+          ) {
+            if (ev.preventDefault) ev.preventDefault();
+            clearPendingKill(true);
+            return;
+          }
           if (isDrawer && rootEl && rootEl.classList && rootEl.classList.contains("clws-open")) {
             closeDrawer();
           }
@@ -1352,6 +1544,9 @@
       applyFocusMode: applyFocusMode,
       toggleFullscreenMode: toggleFullscreenMode,
       exitFocusAndFullscreen: exitFocusAndFullscreen,
+      get pendingKillSession() {
+        return pendingKillSession;
+      },
       setFailed: function (value) {
         wsDisconnected = !!value;
         render();
diff --git a/tests/test_web_shell.py b/tests/test_web_shell.py
index a2a20a9..4258274 100644
--- a/tests/test_web_shell.py
+++ b/tests/test_web_shell.py
@@ -2152,6 +2152,286 @@ runDom().catch((err) => { console.error(err); process.exit(1); });
     assert "SIDEBAR_TREE_MATRIX_OK" in res.stdout


+def test_sidebar_close_session_two_click_confirm_node_matrix() -> None:
+    """Two-click session close button enforces last-session disable, arm/timeout/focus/poll preservation, Escape safety, 2-click kill POST, non-destructive 409 error, and DESIGN.md tokens."""
+    if not shutil.which("node"):
+        pytest.skip("node not available")
+    node_script = r"""
+const assert = require("assert");
+const { installSidebarLayer } = require(process.argv[1]);
+
+function makeClassList() {
+  const set = new Set();
+  return {
+    add(...xs) { xs.forEach((x) => set.add(x)); },
+    remove(...xs) { xs.forEach((x) => set.delete(x)); },
+    contains(x) { return set.has(x); },
+    toggle(x, force) {
+      if (force === undefined) { if (set.has(x)) { set.delete(x); return false; } set.add(x); return true; }
+      if (force) set.add(x); else set.delete(x);
+      return force;
+    },
+  };
+}
+
+function makeEl(tag, ownerDoc) {
+  const attrs = Object.create(null);
+  const listeners = Object.create(null);
+  const el = {
+    tagName: tag.toUpperCase(),
+    id: "",
+    className: "",
+    textContent: "",
+    value: "",
+    type: "",
+    disabled: false,
+    title: "",
+    children: [],
+    get firstChild() { return el.children.length ? el.children[0] : null; },
+    parentNode: null,
+    style: {},
+    dataset: {},
+    classList: makeClassList(),
+    setAttribute(k, v) { attrs[k] = String(v); if (k === "id") el.id = String(v); },
+    getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null; },
+    appendChild(child) {
+      child.parentNode = el;
+      el.children.push(child);
+      return child;
+    },
+    removeChild(child) {
+      const idx = el.children.indexOf(child);
+      if (idx >= 0) el.children.splice(idx, 1);
+      child.parentNode = null;
+      return child;
+    },
+    addEventListener(type, fn) { (listeners[type] || (listeners[type] = [])).push(fn); },
+    dispatch(type, ev = {}) {
+      const event = Object.assign({ type, target: el, preventDefault() {}, stopPropagation() {} }, ev);
+      (listeners[type] || []).forEach((fn) => fn(event));
+      return event;
+    },
+    focus() {
+      el._focused = true;
+      if (ownerDoc) ownerDoc.activeElement = el;
+    },
+    querySelectorAll(sel) {
+      const out = [];
+      function walk(node) {
+        if (!node || !node.children) return;
+        for (const ch of node.children) {
+          if (matches(ch, sel)) out.push(ch);
+          walk(ch);
+        }
+      }
+      walk(el);
+      return out;
+    },
+  };
+  function matches(node, sel) {
+    if (sel.startsWith(".")) return String(node.className || "").split(/\s+/).includes(sel.slice(1));
+    if (sel.startsWith("#")) return node.id === sel.slice(1);
+    return node.tagName === sel.toUpperCase();
+  }
+  return el;
+}
+
+function makeDoc() {
+  const listeners = Object.create(null);
+  const doc = {
+    activeElement: null,
+    createElement(tag) { return makeEl(tag, doc); },
+    getElementById(id) {
+      function find(node) {
+        if (node.id === id) return node;
+        for (const ch of node.children || []) { const r = find(ch); if (r) return r; }
+        return null;
+      }
+      return find(doc.head) || find(doc.body);
+    },
+    addEventListener(type, fn) { (listeners[type] || (listeners[type] = [])).push(fn); },
+    dispatch(type, ev = {}) {
+      const event = Object.assign({ type, preventDefault() {}, stopPropagation() {} }, ev);
+      (listeners[type] || []).forEach((fn) => fn(event));
+      return event;
+    },
+  };
+  doc.head = makeEl("head", doc);
+  doc.body = makeEl("body", doc);
+  doc.documentElement = makeEl("html", doc);
+  return doc;
+}
+
+function makeStorage() {
+  const m = Object.create(null);
+  return { getItem(k) { return Object.prototype.hasOwnProperty.call(m, k) ? m[k] : null; }, setItem(k, v) { m[k] = String(v); } };
+}
+
+function sess(name) {
+  return { name, attached: true, windows: [{ id: "@" + name, index: 0, name: "bash", active: true, panes: [{ id: "%" + name, index: 0, cmd: "bash", active: true, mode: false }] }] };
+}
+
+function findKillBtn(listEl, name) {
+  return listEl.querySelectorAll(".clws-kill-sess").find((b) => b.getAttribute("data-kill-session") === name);
+}
+
+async function run() {
+  const doc = makeDoc();
+  const timers = [];
+  let timerSeq = 1;
+  function fakeSetTimeout(fn, ms) {
+    const id = timerSeq++;
+    timers.push({ id, fn, ms, cleared: false });
+    return id;
+  }
+  function fakeClearTimeout(id) {
+    const t = timers.find((x) => x.id === id);
+    if (t) t.cleared = true;
+  }
+
+  const fetches = [];
+  let killResponder = () => ({ status: 200, json: { ok: true, active_session: "cando", sessions: [sess("cando")] } });
+  const twoTree = { ok: true, active_session: "cando", sessions: [sess("cando"), sess("old_sess")] };
+  const oneTree = { ok: true, active_session: "cando", sessions: [sess("cando")] };
+  let treeResponder = () => ({ status: 200, json: oneTree });
+
+  function fakeFetch(url, opts) {
+    fetches.push({ url, opts: opts || {} });
+    let out;
+    if (url.startsWith("/api/tmux/tree")) out = treeResponder();
+    else if (url === "/api/tmux/kill-session") out = killResponder(JSON.parse(opts.body));
+    else out = { status: 200, json: twoTree };
+    return Promise.resolve({
+      ok: out.status >= 200 && out.status < 300,
+      status: out.status,
+      json: () => Promise.resolve(out.json),
+    });
+  }
+
+  const term = { focus() {}, paste() {}, _addonManager: null };
+  const win = { term, fetch: fakeFetch, matchMedia: () => ({ matches: false, addEventListener() {} }), addEventListener() {}, location: { reload() { throw new Error("unexpected reload"); }, assign() { throw new Error("unexpected assign"); } } };
+  const c = installSidebarLayer({
+    document: doc,
+    window: win,
+    navigator: { clipboard: { readText: () => Promise.resolve("") } },
+    localStorage: makeStorage(),
+    fetch: fakeFetch,
+    clientId: "cl_0123456789abcdef",
+    setTimeout: fakeSetTimeout,
+    clearTimeout: fakeClearTimeout,
+    killConfirmMs: 40,
+  });
+  await new Promise((r) => setImmediate(r));
+  const listEl = doc.getElementById("web-shell-sidebar-list");
+  const statusEl = doc.getElementById("web-shell-sidebar-status");
+
+  // 1. Single session: close button exists but disabled, zero POST on click
+  const soloBtn = findKillBtn(listEl, "cando");
+  assert(soloBtn, "expected .clws-kill-sess on single session");
+  assert.strictEqual(soloBtn.disabled, true);
+  assert.strictEqual(soloBtn.getAttribute("aria-disabled"), "true");
+  const beforeSolo = fetches.length;
+  soloBtn.dispatch("click");
+  await new Promise((r) => setImmediate(r));
+  assert.strictEqual(fetches.length, beforeSolo);
+
+  // 2. Click 1 arming, focus, aria-live status, and poll preservation
+  c.applyTree(twoTree);
+  const oldBtn1 = findKillBtn(listEl, "old_sess");
+  assert(oldBtn1 && oldBtn1.disabled === false);
+  const beforeArm = fetches.filter((f) => f.url === "/api/tmux/kill-session").length;
+  oldBtn1.dispatch("click");
+  assert.strictEqual(fetches.filter((f) => f.url === "/api/tmux/kill-session").length, beforeArm);
+  assert.strictEqual(c.pendingKillSession, "old_sess");
+  const oldBtnArmed = findKillBtn(listEl, "old_sess");
+  assert.strictEqual(oldBtnArmed.textContent, "?");
+  assert.strictEqual(oldBtnArmed.getAttribute("data-confirm"), "true");
+  assert.strictEqual(oldBtnArmed.getAttribute("aria-label"), "Confirm close session old_sess");
+  assert.strictEqual(statusEl.textContent, "Click ? again to close old_sess");
+  assert.strictEqual(oldBtnArmed._focused, true);
+
+  // Intervening poll must not disarm pendingKillSession
+  c.applyTree(twoTree);
+  assert.strictEqual(c.pendingKillSession, "old_sess");
+  assert.strictEqual(findKillBtn(listEl, "old_sess").getAttribute("data-confirm"), "true");
+
+  // 3. Timeout auto-reset using captured fake timer
+  const activeTimer = timers.filter((t) => !t.cleared).pop();
+  assert(activeTimer && activeTimer.ms === 40, "expected killConfirmMs timer");
+  activeTimer.fn();
+  assert.strictEqual(c.pendingKillSession, null);
+  assert.strictEqual(findKillBtn(listEl, "old_sess").textContent, "\u00d7");
+  assert.strictEqual(findKillBtn(listEl, "old_sess").getAttribute("data-confirm"), "false");
+  assert.strictEqual(fetches.filter((f) => f.url === "/api/tmux/kill-session").length, beforeArm);
+
+  // 4. Switch-arm & Escape safety (never steal TUI Escape when terminal focused)
+  findKillBtn(listEl, "old_sess").dispatch("click");
+  assert.strictEqual(c.pendingKillSession, "old_sess");
+  findKillBtn(listEl, "cando").dispatch("click");
+  assert.strictEqual(c.pendingKillSession, "cando");
+  doc.activeElement = null;
+  doc.dispatch("keydown", { key: "Escape" });
+  assert.strictEqual(c.pendingKillSession, "cando", "Escape must not disarm when kill button is not focused");
+  const candoArmed = findKillBtn(listEl, "cando");
+  doc.activeElement = candoArmed;
+  doc.dispatch("keydown", { key: "Escape" });
+  assert.strictEqual(c.pendingKillSession, null, "Escape must disarm when armed kill button is focused");
+
+  // 5. Click 2 confirm sends exactly one POST /api/tmux/kill-session and updates in-place
+  findKillBtn(listEl, "old_sess").dispatch("click");
+  findKillBtn(listEl, "old_sess").dispatch("click");
+  await new Promise((r) => setImmediate(r));
+  await new Promise((r) => setImmediate(r));
+  const killCalls = fetches.filter((f) => f.url === "/api/tmux/kill-session");
+  assert.strictEqual(killCalls.length, 1);
+  assert.deepStrictEqual(JSON.parse(killCalls[0].opts.body), {
+    client_id: "cl_0123456789abcdef",
+    session: "old_sess",
+  });
+  assert(!findKillBtn(listEl, "old_sess"), "old_sess should be removed from DOM");
+  assert.strictEqual(findKillBtn(listEl, "cando").disabled, true);
+
+  // 6. Non-destructive 409 error keeps session rows rendered and survives background refresh
+  c.applyTree(twoTree);
+  treeResponder = () => ({ status: 200, json: twoTree });
+  killResponder = () => ({ status: 409, json: { error: "cannot close the last remaining session" } });
+  findKillBtn(listEl, "old_sess").dispatch("click");
+  findKillBtn(listEl, "old_sess").dispatch("click");
+  await new Promise((r) => setImmediate(r));
+  await new Promise((r) => setImmediate(r));
+  assert.strictEqual(statusEl.textContent, "cannot close the last remaining session");
+  assert(statusEl.classList.contains("clws-error"));
+  assert(!doc.getElementById("web-shell-sidebar-retry"), "non-destructive 409 must not wipe tree with Retry button");
+  assert(findKillBtn(listEl, "cando") && findKillBtn(listEl, "old_sess"));
+  await c.refreshTree({ preserveActionError: true });
+  assert.strictEqual(statusEl.textContent, "cannot close the last remaining session");
+
+  // 7. CSS tokens & touch target sizes
+  const css = doc.getElementById("web-shell-sidebar-style").textContent;
+  for (const tok of [".clws-kill-sess", "data-confirm=true", "var(--gd-danger,#F87171)", "min-width:30px", "min-width:44px"]) {
+    assert(css.includes(tok), "missing CSS token: " + tok);
+  }
+  console.log("SIDEBAR_KILL_MATRIX_OK");
+}
+
+run().catch((err) => { console.error(err); process.exit(1); });
+"""
+    res = subprocess.run(
+        [
+            "node",
+            "-e",
+            node_script,
+            str(REPO_ROOT / "scripts" / "web-shell-sidebar.js"),
+        ],
+        capture_output=True,
+        text=True,
+        timeout=30,
+        check=False,
+    )
+    assert res.returncode == 0, f"stdout={res.stdout}\nstderr={res.stderr}"
+    assert "SIDEBAR_KILL_MATRIX_OK" in res.stdout
+
+
 def test_sidebar_theme_focus_font_dom_node_matrix() -> None:
     """Web shell theme/focus/fullscreen/font DOM behavior (DESIGN.md tokens, TUI-safe Escape)."""
     if not shutil.which("node"):
@@ -3877,3 +4157,398 @@ def test_proxy_concurrent_api_requests_preserve_tab_isolation(
             check=False,
         )
         _terminate(procs, masters)
+
+
+def test_proxy_kill_session_validation_csrf_and_last_session_409(
+    tmp_path: pathlib.Path,
+) -> None:
+    """POST /api/tmux/kill-session enforces auth, method, CSRF, content-type, allowlists, 404, 409, and headers."""
+    env = _isolated_tmux_env(tmp_path)
+    cred = "user:strongpass1"
+    env["WEB_SHELL_CREDENTIAL"] = cred
+    proxy_port = _free_loopback_port()
+    proxy_proc: subprocess.Popen[str] | None = None
+    try:
+        rc_init = _tmux(env, "new-session", "-d", "-s", "web")
+        assert rc_init.returncode == 0, rc_init.stderr
+
+        proxy_proc = subprocess.Popen(
+            [
+                "python3",
+                str(PROXY_PY),
+                "--host",
+                "127.0.0.1",
+                "--port",
+                str(proxy_port),
+                "--check-origin",
+                "1",
+                "--no-child",
+            ],
+            env=env,
+            stdout=subprocess.PIPE,
+            stderr=subprocess.PIPE,
+            text=True,
+        )
+        _wait_for_tcp(proxy_port)
+        origin = f"http://127.0.0.1:{proxy_port}"
+        base_hdrs = {
+            "Authorization": _basic_auth(cred),
+            "Content-Type": "application/json",
+            "Origin": origin,
+        }
+        valid_body = json.dumps({"session": "web"}).encode()
+
+        # Auth required
+        code, _, _ = _http_raw(
+            proxy_port,
+            "POST",
+            "/api/tmux/kill-session",
+            headers={"Content-Type": "application/json", "Origin": origin},
+            body=valid_body,
+        )
+        assert code == 401
+
+        # Method check
+        code, _, _ = _http_raw(
+            proxy_port,
+            "GET",
+            "/api/tmux/kill-session",
+            headers={"Authorization": _basic_auth(cred)},
+        )
+        assert code == 405
+
+        # CSRF / Origin checks
+        for bad_hdrs in (
+            {
+                "Authorization": _basic_auth(cred),
+                "Content-Type": "application/json",
+                "Origin": "https://evil.example",
+            },
+            {
+                "Authorization": _basic_auth(cred),
+                "Content-Type": "application/json",
+            },
+            {
+                "Authorization": _basic_auth(cred),
+                "Content-Type": "application/json",
+                "Sec-Fetch-Site": "cross-site",
+            },
+        ):
+            code, _, _ = _http_raw(
+                proxy_port,
+                "POST",
+                "/api/tmux/kill-session",
+                headers=bad_hdrs,
+                body=valid_body,
+            )
+            assert code == 403, (bad_hdrs, code)
+
+        # Wrong Content-Type
+        code, _, _ = _http_raw(
+            proxy_port,
+            "POST",
+            "/api/tmux/kill-session",
+            headers={
+                "Authorization": _basic_auth(cred),
+                "Content-Type": "text/plain",
+                "Origin": origin,
+            },
+            body=valid_body,
+        )
+        assert code == 415
+
+        # Invalid session values and invalid client_id
+        for bad_sess in ("", "-bad", "a:b", "a.b", 123):
+            code, _, _ = _http_raw(
+                proxy_port,
+                "POST",
+                "/api/tmux/kill-session",
+                headers=base_hdrs,
+                body=json.dumps({"session": bad_sess}).encode(),
+            )
+            assert code == 400, (bad_sess, code)
+
+        code, _, _ = _http_raw(
+            proxy_port,
+            "POST",
+            "/api/tmux/kill-session",
+            headers=base_hdrs,
+            body=json.dumps({"session": "web", "client_id": "bad_cid"}).encode(),
+        )
+        assert code == 400
+
+        # Nonexistent session
+        code, _, _ = _http_raw(
+            proxy_port,
+            "POST",
+            "/api/tmux/kill-session",
+            headers=base_hdrs,
+            body=json.dumps({"session": "no_such_sess"}).encode(),
+        )
+        assert code == 404
+
+        # Sole remaining session must refuse with 409 and remain alive
+        code, _, raw_409 = _http_raw(
+            proxy_port,
+            "POST",
+            "/api/tmux/kill-session",
+            headers=base_hdrs,
+            body=valid_body,
+        )
+        assert code == 409, (code, raw_409)
+        assert "last" in json.loads(raw_409.decode())["error"].lower()
+        assert _tmux(env, "has-session", "-t", "=web").returncode == 0
+
+        # Create detached session and close it
+        assert _tmux(env, "new-session", "-d", "-s", "old_sess").returncode == 0
+        code, resp_hdrs, raw_200 = _http_raw(
+            proxy_port,
+            "POST",
+            "/api/tmux/kill-session",
+            headers=base_hdrs,
+            body=json.dumps({"session": "old_sess"}).encode(),
+        )
+        assert code == 200, (code, raw_200)
+        tree = json.loads(raw_200.decode())
+        names = [s["name"] for s in tree["sessions"]]
+        assert "old_sess" not in names and "web" in names, names
+        assert resp_hdrs.get("x-content-type-options") == "nosniff"
+        assert resp_hdrs.get("x-frame-options") == "DENY"
+        assert resp_hdrs.get("referrer-policy") == "no-referrer"
+        assert resp_hdrs.get("cache-control") == "no-store"
+
+        # Repeating kill returns 404
+        code, _, _ = _http_raw(
+            proxy_port,
+            "POST",
+            "/api/tmux/kill-session",
+            headers=base_hdrs,
+            body=json.dumps({"session": "old_sess"}).encode(),
+        )
+        assert code == 404
+    finally:
+        if proxy_proc and proxy_proc.poll() is None:
+            proxy_proc.terminate()
+            proxy_proc.wait(timeout=5)
+        subprocess.run(
+            ["tmux", "kill-server"],
+            env=env,
+            capture_output=True,
+            timeout=10,
+            check=False,
+        )
+
+
+def test_proxy_kill_active_session_migrates_all_attached_clients(
+    tmp_path: pathlib.Path,
+) -> None:
+    """Killing an active session switches every attached client to the deterministic fallback and keeps exact target isolation."""
+    env = _isolated_tmux_env(tmp_path)
+    cred = "user:strongpass1"
+    env["WEB_SHELL_CREDENTIAL"] = cred
+    proxy_port = _free_loopback_port()
+    procs: list[subprocess.Popen[bytes]] = []
+    masters: list[int] = []
+    proxy_proc: subprocess.Popen[str] | None = None
+    try:
+        tab_a = "cl_1111111111111111"
+        tab_b = "cl_2222222222222222"
+        pa, ma = _spawn_attach(env, "web", (tab_a,))
+        pb, mb = _spawn_attach(env, "web", (tab_b,))
+        procs.extend([pa, pb])
+        masters.extend([ma, mb])
+
+        tty_a = ""
+        tty_b = ""
+        deadline = time.monotonic() + 5.0
+        while time.monotonic() < deadline:
+            tty_a = _tmux(
+                env, "show-option", "-gqv", f"@clws_tty_{tab_a}"
+            ).stdout.strip()
+            tty_b = _tmux(
+                env, "show-option", "-gqv", f"@clws_tty_{tab_b}"
+            ).stdout.strip()
+            if tty_a and tty_b and tty_a != tty_b:
+                break
+            time.sleep(0.1)
+        assert tty_a and tty_b and tty_a != tty_b, (tty_a, tty_b)
+
+        proxy_proc = subprocess.Popen(
+            [
+                "python3",
+                str(PROXY_PY),
+                "--host",
+                "127.0.0.1",
+                "--port",
+                str(proxy_port),
+                "--check-origin",
+                "1",
+                "--no-child",
+            ],
+            env=env,
+            stdout=subprocess.PIPE,
+            stderr=subprocess.PIPE,
+            text=True,
+        )
+        _wait_for_tcp(proxy_port)
+        hdrs = {
+            "Authorization": _basic_auth(cred),
+            "Content-Type": "application/json",
+            "Origin": f"http://127.0.0.1:{proxy_port}",
+        }
+
+        assert _tmux(env, "new-session", "-d", "-s", "cando").returncode == 0
+        for cid in (tab_a, tab_b):
+            code, _, raw = _http_raw(
+                proxy_port,
+                "POST",
+                "/api/tmux/switch",
+                headers=hdrs,
+                body=json.dumps({"session": "cando", "client_id": cid}).encode(),
+            )
+            assert code == 200, (cid, code, raw)
+
+        code, _, raw_kill = _http_raw(
+            proxy_port,
+            "POST",
+            "/api/tmux/kill-session",
+            headers=hdrs,
+            body=json.dumps({"session": "cando", "client_id": tab_a}).encode(),
+        )
+        assert code == 200, (code, raw_kill)
+        tree = json.loads(raw_kill.decode())
+        assert tree["active_session"] == "web", tree
+        assert "cando" not in [s["name"] for s in tree["sessions"]]
+        assert pa.poll() is None and pb.poll() is None
+        assert (
+            _tmux(
+                env, "display-message", "-p", "-t", tty_a, "#{session_name}"
+            ).stdout.strip()
+            == "web"
+        )
+        assert (
+            _tmux(
+                env, "display-message", "-p", "-t", tty_b, "#{session_name}"
+            ).stdout.strip()
+            == "web"
+        )
+
+        # Prefix isolation: exact '=web' target must not kill 'web-extra'
+        assert _tmux(env, "new-session", "-d", "-s", "web-extra").returncode == 0
+        code, _, raw_kill_web = _http_raw(
+            proxy_port,
+            "POST",
+            "/api/tmux/kill-session",
+            headers=hdrs,
+            body=json.dumps({"session": "web", "client_id": tab_a}).encode(),
+        )
+        assert code == 200, (code, raw_kill_web)
+        tree_after = json.loads(raw_kill_web.decode())
+        names_after = [s["name"] for s in tree_after["sessions"]]
+        assert names_after == ["web-extra"], names_after
+        assert pa.poll() is None and pb.poll() is None
+        assert (
+            _tmux(
+                env, "display-message", "-p", "-t", tty_a, "#{session_name}"
+            ).stdout.strip()
+            == "web-extra"
+        )
+        assert (
+            _tmux(
+                env, "display-message", "-p", "-t", tty_b, "#{session_name}"
+            ).stdout.strip()
+            == "web-extra"
+        )
+    finally:
+        if proxy_proc and proxy_proc.poll() is None:
+            proxy_proc.terminate()
+            proxy_proc.wait(timeout=5)
+        subprocess.run(
+            ["tmux", "kill-server"],
+            env=env,
+            capture_output=True,
+            timeout=10,
+            check=False,
+        )
+        _terminate(procs, masters)
+
+
+def test_proxy_concurrent_kill_session_preserves_last_surviving_session(
+    tmp_path: pathlib.Path,
+) -> None:
+    """Simultaneous kills of the last two sessions serialize under the lock so exactly one survives."""
+    env = _isolated_tmux_env(tmp_path)
+    cred = "user:strongpass1"
+    env["WEB_SHELL_CREDENTIAL"] = cred
+    proxy_port = _free_loopback_port()
+    proxy_proc: subprocess.Popen[str] | None = None
+    try:
+        assert _tmux(env, "new-session", "-d", "-s", "alpha").returncode == 0
+        assert _tmux(env, "new-session", "-d", "-s", "beta").returncode == 0
+
+        proxy_proc = subprocess.Popen(
+            [
+                "python3",
+                str(PROXY_PY),
+                "--host",
+                "127.0.0.1",
+                "--port",
+                str(proxy_port),
+                "--check-origin",
+                "1",
+                "--no-child",
+            ],
+            env=env,
+            stdout=subprocess.PIPE,
+            stderr=subprocess.PIPE,
+            text=True,
+        )
+        _wait_for_tcp(proxy_port)
+        hdrs = {
+            "Authorization": _basic_auth(cred),
+            "Content-Type": "application/json",
+            "Origin": f"http://127.0.0.1:{proxy_port}",
+        }
+        barrier = threading.Barrier(2)
+        codes: list[int] = []
+        lock = threading.Lock()
+
+        def worker(sess_name: str) -> None:
+            barrier.wait(timeout=10)
+            code, _, _ = _http_raw(
+                proxy_port,
+                "POST",
+                "/api/tmux/kill-session",
+                headers=hdrs,
+                body=json.dumps({"session": sess_name}).encode(),
+            )
+            with lock:
+                codes.append(code)
+
+        t1 = threading.Thread(target=worker, args=("alpha",))
+        t2 = threading.Thread(target=worker, args=("beta",))
+        t1.start()
+        t2.start()
+        t1.join(timeout=15)
+        t2.join(timeout=15)
+
+        assert sorted(codes) == [200, 409], codes
+        remaining = [
+            line
+            for line in _tmux(
+                env, "list-sessions", "-F", "#{session_name}"
+            ).stdout.splitlines()
+            if line
+        ]
+        assert len(remaining) == 1 and remaining[0] in ("alpha", "beta"), remaining
+    finally:
+        if proxy_proc and proxy_proc.poll() is None:
+            proxy_proc.terminate()
+            proxy_proc.wait(timeout=5)
+        subprocess.run(
+            ["tmux", "kill-server"],
+            env=env,
+            capture_output=True,
+            timeout=10,
+            check=False,
+        )
```
<!-- END_GIT_DIFF -->

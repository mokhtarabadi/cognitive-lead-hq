# Task 511: Tri-Mode relay Execution Loop, Agents/Skills, and LLM.txt Sync

**File:** `tasks/qa/511-tri-mode-relay-executor-skills-and-llm-txt-sync.md`
**Source:** manager
**Type:** feature
**Status:** in-progress
**Submitted:** 2026-12-27T09:52:23Z
**Started:** 2026-12-27T09:46:54Z
**Estimate:** 3.5h
**Deadline:** 2026-12-28

## Goal

Close the tri-mode `relay` execution loop by adding `RELAY_PAUSED` 409 classification and `Handoff-ID:` `/relay/ack` (`diff_hash` spin guard) to `mcp-brain-bridge/relay_v2.py`, teaching `cognitive-executor`, `cognitive-discovery`, dual-mode skills, `AGENTS.md`, and `docs/architecture.md` tri-mode `relay` + inbox pointer handling, and syncing `LLM.txt` to `v9.105.0` and relay cutover readiness across all 8 harnesses.

## Manager's Notes

Brainstorm: required — selected Option O1 (T1–T4); O2 lost because it left spin guard unwired and paused 409 misdiagnosed, O3 lost because adding a second MCP tool broke the single-tool brain contract across 8 harnesses.

Stack-skill skip note: root `/home/mohammad/cognitive-lead-hq`; markers scanned: `mcp-brain-bridge/pyproject.toml`, `agents/`, `skill-templates/`, `LLM.txt`, `tests/`; matched stack skills: none; reason: Task 511 updates the pure-Python `httpx` relay client (`mcp-brain-bridge/relay_v2.py`), Markdown agents, skill templates, docs, `LLM.txt`, generated harness bundles, and pytest suites with no FastAPI/Flask/React/NestJS/mobile framework code.

Hard scope exclusions:
- Do NOT edit `brain-viewer/`, `prompts/fragments/`, `system-prompt.md`, `system-prompt.manual.md`, `mcp-brain-bridge/server.py`, `scripts/web-shell*`, or live `~/.config/opencode/` / systemd services.
- Keep `.opencode/cognitive-mode.json` `"mode": "manual"` (pinned by `test_cognitive_mode_config_is_manual_by_default`).
- NEVER write the literal string `"brain-viewer"`, `"render_output"`, or any task number (`511`, `Task 511`) inside `agents/cognitive-executor.md` or `agents/cognitive-discovery.md` (`tests/test_brain_harness_agents.py:279-300` forbids `"brain-viewer"` across all 9 executor copies). Use `"Brain ACP Chat"` or `"the relay bridge"` instead.
- NEVER edit `## Manager-Facing Concision Contract` in `agents/cognitive-executor.md` or line 92 of `agents/cognitive-discovery.md` (`test_concision_contract_mirrored_in_all_surfaces`).
- NEVER hand-edit generated `harnesses/` files — regenerate them ONLY via `python3 scripts/build_antigravity_plugin.py`.
- In `LLM.txt` `## Global Upgrade Workflow (Existing Installs)`, every fenced `bash` block MUST start with `set -euo pipefail`, pass `bash -n`, and contain ZERO `2>/dev/null` anywhere in that section (`tests/test_zed_acp.py:847-862`).
- NEVER call `brain_turn`, `git add`, `git commit`, `git checkout`, or `git push`.

## Local TODOs

## Phase 1: Task File Creation, Planner Scheduling, and TDD RED Tests

- [x] Step 1: Create, schedule, and claim the task
- [x] Step 2: Write TDD RED contract and runtime tests

## Phase 2: Upgrade mcp-brain-bridge/relay_v2.py

- [x] Step 3: Implement extract_handoff_id, ack_handoff, diff_hash, and RELAY_PAUSED split

## Phase 3: Tri-Mode Agents, Skill Templates, Docs, and LLM.txt Sync

- [x] Step 4: Update cognitive-executor.md and cognitive-discovery.md
- [x] Step 5: Update skill templates
- [x] Step 6: Update cognitive-mode.json reason, AGENTS.md, architecture, brain-bridge docs, and LLM.txt

## Phase 4: Harness Rebuild, GREEN Suites, Living Docs, and Atomic QA Transition

- [x] Step 7: Rebuild multi-harness bundles and run verification suites
- [x] Step 8: Update living folder docs and CHANGELOG, then QA transition

## Acceptance Criteria

- [x] `extract_handoff_id` accepts a valid `Handoff-ID: hoff_...` line and rejects malformed, traversal, overlong, and unprefixed values.
- [x] Export HTTP 409 responses split `RELAY_PAUSED` from `RELAY_APPROVAL_REQUIRED`.
- [x] A follow-up prompt with `Handoff-ID:` posts `/relay/ack` before `/prompt`, and a spin-detected ack returns `RELAY_PAUSED` without submitting a prompt.
- [x] Ack is fail-soft on 404 and redacts the Bearer token in transport warnings. Empty diff omits `diff_hash`.
- [x] Executor, discovery, named skill templates, `AGENTS.md`, `docs/architecture.md`, and `docs/brain-bridge.md` document `manual`, `automatic`, and `relay`.
- [x] `LLM.txt` cites `9.105.0`, names `relay_v2.py`, documents relay token minting and `COGNITIVE_MODE=relay` cutover, and keeps Path B bash blocks strict.
- [x] Generated harness executor copies stay free of `brain-viewer`, `render_output`, and task numbers.
- [x] `.opencode/cognitive-mode.json` remains `"mode": "manual"`.

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_relay_v2.py tests/test_prompt_sync.py tests/test_zed_acp.py -k "extract_handoff_id or splits_relay_paused or handoff_ack_diff_hash or tri_mode_relay_documented or v9_105_0_and_tri_mode_relay" -q
- **Expected result:** RED before implementation; GREEN after implementation on the full named suite.
- **Actual result (RED):** RTK exit 1. Raw rerun: `5 failed, 119 deselected`. Failures: missing `extract_handoff_id`; paused export 409 still `RELAY_APPROVAL_REQUIRED`; no `/relay/ack` before `/prompt`; executor missing `### Relay Mode Protocol`; `LLM.txt` missing `9.105.0`.
- **Exit code (RED):** 1
- **Relay compile:** `python3 -m py_compile mcp-brain-bridge/relay_v2.py` exit 0
- **Relay + preflight:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_relay_v2.py tests/test_brain_preflight.py -q` exit 0, `43 passed, 1 warning`
- **Harness build:** `python3 scripts/build_antigravity_plugin.py` exit 0, `248 generated files across 8 harnesses`
- **Harness check:** `python3 scripts/build_antigravity_plugin.py --check` exit 0, `in sync (248 generated files, 8 harnesses)`
- **Prompt check:** `python3 scripts/prompt-build/assemble_system_prompt.py --check` exit 0
- **Docs sync:** `python3 scripts/check_docs_sync.py` exit 0, `docs-sync: OK`
- **Final suite:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_relay_v2.py tests/test_brain_preflight.py tests/test_prompt_sync.py tests/test_brain_harness_agents.py tests/test_brain_orchestration_skill.py tests/test_zed_acp.py tests/test_browser_mcp.py -q` exit 0, `224 passed, 1 warning`
- **Prompt lint:** `lint_system_prompt_sync` reported `system-prompt.md is in sync` plus two pre-existing advisory warnings on untouched Brain-owned fragments. Fragments were out of scope.
- **Stack-skill skip:** root `/home/mohammad/cognitive-lead-hq`; markers scanned: `mcp-brain-bridge/pyproject.toml`, `agents/`, `skill-templates/`, `LLM.txt`, `tests/`; matched stack skills: none; reason: pure-Python relay client, Markdown agents/skills/docs, and pytest suites.
- **Exit code (GREEN):** 0

> Verification runner rule: the first verification run MUST use the `rtk test` prefix. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded
- [x] Living folder docs and dated ADRs updated for every changed slice
- [x] Harness bundles regenerated and `--check` is green
- [x] No edits under excluded paths

## Risk & Rollback

- **Risk:** Misclassifying paused 409 as approval-required, or acking a handoff id quoted inside a task body.
- **Rollback plan:** Revert `relay_v2.py`, agents, skills, docs, `LLM.txt`, tests, and regenerate harness bundles from the prior commit.

## Execution Log & Reasoning

Validation passed against `AGENTS.md`, `DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`, and `docs/conventions.md`. Cognitive mode stayed `manual`. `brain_turn` was not called.

Assumption A1: the portable `brain-orchestration` skill describes relay inbox pointers without the `tasks/` path, because the skill-template portability rule forbids hard-coded `tasks/` identifiers. The executor and HQ docs keep the concrete inbox path.

Relay client: `extract_handoff_id` reads only the raw caller prompt. `compose_relay_prompt` stores a 32-hex `diff_hash` when `include_diff` yields a non-empty diff. `ack_handoff` posts `/relay/ack` before `/prompt`, omits a blank hash, fail-softs on ack errors, and returns `RELAY_PAUSED` on spin or pause without submitting the prompt. Export `409` now distinguishes pause from approval.

Agents, skills, docs, and `LLM.txt` now describe `manual`, `automatic`, and `relay`. Executor copies use Brain ACP Chat wording and stay free of forbidden viewer literals. Harness bundles were regenerated, not hand-edited. Living README and dated ADR updates landed for `mcp-brain-bridge`, `agents`, `skill-templates`, `docs`, and `tests`, and `CHANGELOG.md` gained the Unreleased Changed entry.

Scope held: no edits under `brain-viewer/`, `prompts/fragments/`, `system-prompt.md`, `system-prompt.manual.md`, `mcp-brain-bridge/server.py`, or `scripts/web-shell*`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/.opencode/cognitive-mode.json b/.opencode/cognitive-mode.json
index eebda94..f347c3b 100644
--- a/.opencode/cognitive-mode.json
+++ b/.opencode/cognitive-mode.json
@@ -1,4 +1,4 @@
 {
   "mode": "manual",
-  "reason": "Manual AI Studio Courier Mode is active by default; set mode to automatic or COGNITIVE_MODE=automatic to re-enable brain_turn."
+  "reason": "Manual AI Studio Courier Mode is active by default; set mode to automatic or relay (or COGNITIVE_MODE=automatic|relay) to enable brain_turn."
 }
diff --git a/AGENTS.md b/AGENTS.md
index 4b005b9..68507c1 100644
--- a/AGENTS.md
+++ b/AGENTS.md
@@ -92,7 +92,7 @@ You MUST strictly adhere to these exact paths. Do not create duplicates elsewher
 - **Agent Skills:** `.opencode/skills/<skill-name>/SKILL.md` (Local workspace)
 - **Active Tasks:** `tasks/backlog/<task-number>-<name>.md` (backlog), `tasks/in-progress/`, `tasks/qa/`, `tasks/completed/`, `tasks/archive/`
 - **Bundle Tool:** `bundle_tasks` MCP tool (`mcp-context-server/server.py`) — deterministic meta-task bundler for `kanban-lifecycle`
-- **Cognitive Mode:** `.opencode/cognitive-mode.json` selects `manual` (default) or `automatic`; `COGNITIVE_MODE` overrides it. Manual Mode uses `system-prompt.manual.md` and an external Brain courier; Automatic Mode uses `system-prompt.md` plus the stage artifacts and the `brain_turn` bridge.
+- **Cognitive Mode:** `.opencode/cognitive-mode.json` selects `manual` (default), `automatic`, or `relay`; `COGNITIVE_MODE` overrides it. Manual Mode uses `system-prompt.manual.md` and an external Brain courier; Automatic Mode uses `system-prompt.md` plus the stage artifacts and the `brain_turn` bridge; Relay Mode routes `brain_turn` through the loopback Brain ACP Chat relay.

 ## 🛑 HQ-ONLY RULES (cognitive-lead-hq — Local, NOT part of global governance)

@@ -138,7 +138,7 @@ At the start of every task, you MUST call `search_memory` or `list_namespaces` t
 ## 🛑 BRAIN BRIDGE

 - Multi-project root resolution: always pass `project_root` (or set `BRAIN_PROJECT_ROOT` per project launch) when more than one project is active; a bridge log line about falling back to the install dir is a defect report, not a warning to ignore.
-- The code-backed switch in `.opencode/cognitive-mode.json` (`COGNITIVE_MODE` overrides) returns a `MODE_LOCKED_MANUAL` REPORT and disables `brain_turn` while `manual` is active. Set the config to `automatic` or `COGNITIVE_MODE=automatic` to re-enable the bridge.
+- The code-backed switch in `.opencode/cognitive-mode.json` (`COGNITIVE_MODE` overrides) returns a `MODE_LOCKED_MANUAL` REPORT and disables `brain_turn` while `manual` is active. Set the config to `automatic` or `relay` (`COGNITIVE_MODE=automatic` or `COGNITIVE_MODE=relay`) to re-enable the bridge. HQ keeps the committed `.opencode/cognitive-mode.json` at `"manual"` and uses `COGNITIVE_MODE=relay` in `mcp-brain.service.d/override.conf` when relay cutover is required.

 ## 🛑 MANDATORY END-OF-TASK SEQUENCE

diff --git a/CHANGELOG.md b/CHANGELOG.md
index 366584e..d753151 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -20,6 +20,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Changed

+- **Task 511 — Tri-mode relay execution loop, agents/skills, and LLM.txt sync (2026-12-27):** `relay_v2.py` now classifies paused or capped export `409` responses as `RELAY_PAUSED` and posts `/relay/ack` with a staged `diff_hash` when a follow-up prompt echoes `Handoff-ID:`. Spin or pause acks halt before `/prompt`. Executor, discovery, portable skills, `AGENTS.md`, architecture, and bridge docs describe `manual`, `automatic`, and `relay`. `LLM.txt` cites `9.105.0` and records relay token minting plus cutover checks. HQ `.opencode/cognitive-mode.json` stays `manual`. Harness bundles were regenerated.
+
 - **Task 510 — Prompt and executor upgrades (`v9.105.0`) (2026-12-27):** grounded Phase 1.5 brainstorming now emits the winning Step 3 Markdown Blueprint in the same turn, Step 0.7 and `prompt-refactor` normalize voice-to-text disfluencies, backtracking, and canonical technical tokens, every executor copy enforces always-English replies plus standalone approval-literal bypass, and bounded semantic emoji plus an OpenUI Visual Composition Playbook replace the blanket prose ban while approval and machine-channel guards stay strict. Regenerated both system prompts, 8 stage artifacts, and all 8 harness bundles.

 ## [9.104.2] - 2026-12-25
diff --git a/LLM.txt b/LLM.txt
index 8b71790..2b46c69 100644
--- a/LLM.txt
+++ b/LLM.txt
@@ -146,7 +146,7 @@ mkdir -p ~/.config/opencode/skills

 ## 5. Copy MCP Servers and Make Them Executable

-Copy the MCP server modules from the cloned repo. Every server is multi-module (`brain-bridge` = `server.py` + `capability.py`/`preflight.py`/`loop_guard.py`/`session_ledger.py`), so copy **all `*.py`**. Each dir also carries `pyproject.toml` + committed `uv.lock` — copy those too so launches resolve locked deps:
+Copy the MCP server modules from the cloned repo. Every server is multi-module (`brain-bridge` = `server.py` + `capability.py`/`preflight.py`/`loop_guard.py`/`session_ledger.py`/`relay_v2.py`), so copy **all `*.py`**. Each dir also carries `pyproject.toml` + committed `uv.lock` — copy those too so launches resolve locked deps:

 ```bash
 for d in mcp-context-server mcp-memory-server mcp-lint-server mcp-brain-bridge; do
@@ -180,8 +180,8 @@ cp /tmp/cognitive-lead-hq/system-prompt.manual.md ~/.config/opencode/system-prom
 cp /tmp/cognitive-lead-hq/docs/opencode-shell-strategy.md ~/.config/opencode/opencode-shell-strategy.md

 # Code-backed mode switch: projects ship `.opencode/cognitive-mode.json`
-# ({ "mode": "manual" } by default; set "automatic" or `COGNITIVE_MODE=automatic`
-# to re-enable `brain_turn`). `COGNITIVE_MODE` overrides the file per session.
+# ({ "mode": "manual" } by default; set "automatic" or "relay", or COGNITIVE_MODE=automatic|relay,
+# to enable `brain_turn`). `COGNITIVE_MODE` overrides the file per session.

 # --- credentials: create the repo .env, then seed it globally ---------------
 # 1. Create the repo .env from the template and fill the keys:
@@ -482,6 +482,10 @@ curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8081/health   # 200
 systemctl --user enable --now brain-viewer.service
 curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8110/api/health   # 200

+# Optional relay-mode token: mint a 0600 non-symlink Bearer file before enabling COGNITIVE_MODE=relay.
+# uv run python brain-viewer/server.py --create-token brain-bridge-v2 --token-scopes read,chat,relay --out-file ~/.config/opencode/brain-viewer-relay.token
+# Optional Telegram Human-Gate env: BRAIN_VIEWER_TELEGRAM_BOT_TOKEN, BRAIN_VIEWER_TELEGRAM_CHAT_ID, and optional BRAIN_VIEWER_TELEGRAM_THREAD_ID.
+
 # Blowsh runs with direct egress by default. Proxy support is opt-in and
 # backend-agnostic: point PROXY_TYPE/PROXY_HOST/PROXY_PORT at any HTTP proxy
 # you operate (one reachable from the container's network), and keep loopback
@@ -945,7 +949,7 @@ rm -rf /tmp/cognitive-lead-hq

 ## 9. Customize the Manager Profile

-Copies of `system-prompt.md` and `system-prompt.manual.md` have been saved to `~/.config/opencode/` for your convenience. Manual Mode (`.opencode/cognitive-mode.json` `manual`, the default) uses the manual artifact; `COGNITIVE_MODE=automatic` or `"mode": "automatic"` re-enables the Brain Bridge. The current `AGENTS.md` / `<system_version>` `9.104.2` design keeps the operational framework (personas, workflows, constraints, Clarification Halt, Goal-Oriented Tasks, Parallel Agent Execution) in the system prompt while project-specific Manager configuration lives in your project's `AGENTS.md` file.
+Copies of `system-prompt.md` and `system-prompt.manual.md` have been saved to `~/.config/opencode/` for your convenience. Manual Mode (`.opencode/cognitive-mode.json` `manual`, the default) uses the manual artifact; `automatic` or `relay` (`COGNITIVE_MODE=automatic|relay`) re-enables the Brain Bridge. The current `AGENTS.md` / `<system_version>` `9.105.0` design keeps the operational framework (personas, workflows, constraints, Clarification Halt, Goal-Oriented Tasks, Parallel Agent Execution) in the system prompt while project-specific Manager configuration lives in your project's `AGENTS.md` file.

 **Instruction for AI:** If you are setting this up for a new user, advise them to add a `## Manager Notes` section to their project's `AGENTS.md` with their identity, background, technical skills, and leadership goals. The system prompt handles HOW the AI works; the project's AGENTS.md handles WHO it works for.

@@ -965,11 +969,11 @@ After completing all steps, verify:
 - [ ] `~/.config/opencode/system-prompt.md` exists
 - [ ] `~/.config/opencode/system-prompt.manual.md` exists
 - [ ] `~/.config/opencode/build/stage-prompts/system-prompt.*.md` holds the 8 stage artifacts
-- [ ] `.opencode/cognitive-mode.json` in the active project selects `manual` (default) or `automatic`; `COGNITIVE_MODE` can override it
+- [ ] `.opencode/cognitive-mode.json` in the active project selects `manual` (default), `automatic`, or `relay`; `COGNITIVE_MODE` can override it
 - [ ] `~/.config/opencode/mcp-context-server/server.py` exists and is executable
 - [ ] `~/.config/opencode/mcp-memory-server/server.py` exists and is executable
 - [ ] `~/.config/opencode/mcp-lint-server/server.py` exists and is executable
-- [ ] `~/.config/opencode/mcp-brain-bridge/server.py` exists and is executable (plus its sibling modules `capability.py`, `preflight.py`, `loop_guard.py`, `session_ledger.py`)
+- [ ] `~/.config/opencode/mcp-brain-bridge/server.py` exists and is executable (plus its sibling modules `capability.py`, `preflight.py`, `loop_guard.py`, `session_ledger.py`, `relay_v2.py`)
 - [ ] `~/.config/opencode/mcp-common/src/mcp_common/env.py` exists
 - [ ] `~/.config/opencode/zen-bridge/proxy.py` exists and is executable, `~/.config/opencode/zen-bridge/.venv/bin/python` exists (built with `uv venv`), and `systemctl --user is-active zen-bridge` returns `active` on `127.0.0.1:8081` (`curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8081/health` → 200); the unit reads `~/.config/opencode/.env` and needs no API key of its own
 - [ ] Skills are installed under `~/.config/opencode/skills/` — exactly **27 skill directories**, including `browser-qa` and `kanban-lifecycle`, and NO stray `DECISIONS.md` / `README.md` at the skills root (they are not skills) and no retired names (`task-generator`, `audit-agents`, `bundle-tasks`, …). The legacy `~/.agents/skills` root must NOT exist (removed 2026-11-13 with Freebuff) — if it reappears, delete it.
@@ -980,6 +984,7 @@ After completing all steps, verify:
 - [ ] `~/.config/opencode/mcp-planner-server/` holds `server.py`, `uv.lock`, and `static/index.html`; `systemctl --user is-active mcp-planner` reports `active`; `curl http://127.0.0.1:8108/api/status` returns a non-zero task count for this repo
 - [ ] `~/.config/opencode/mcp-browser-server/` holds `package.json`, `run-browser-mcp.sh`, and installed Playwright Chromium (`npm install --no-package-lock && npx playwright install chromium`); `systemctl --user is-active mcp-browser` reports `active` on `127.0.0.1:8109/mcp`
 - [ ] `systemctl --user is-active brain-viewer.service` reports `active`, `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8110/api/health` returns `200` (with `fonts.googleapis.com` / `fonts.gstatic.com` in `content-security-policy`), and `~/.local/state/brain-viewer/acp-chat.sqlite` is initialized
+- [ ] (optional) `~/.config/opencode/brain-viewer-relay.token` exists as a `0600` non-symlink file when relay mode is enabled
 - [ ] (optional) `web-shell.service`: `systemctl --user is-active web-shell.service` reports `active` on `127.0.0.1:7681`
 - [ ] (optional) `code-server`: `systemctl --user is-active code-server.service` reports `active` on `127.0.0.1:8080` (`curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8080/healthz` → `200` or `302`)
 - [ ] `~/.config/opencode/scripts/{acp_daemon.py,acp-hands.sh}` exist and are executable, and `~/.config/zed/settings.json` carries all five `agent_servers` entries (`OpenCode (Hands)`, `Antigravity (Hands)`, `Grok Build (Hands)`, `Cursor (Hands)`, `Gemini CLI (Hands)`)
@@ -1145,7 +1150,7 @@ fi

 If the live container already uses proxy env, recreate it with those same `PROXY_*` values instead of `PROXY_TYPE=none`.

-`brain-viewer` and `web-shell` execute from the permanent checkout. Preserve `~/.local/state/brain-viewer/acp-chat.sqlite` and `~/.config/brain-viewer/env`. If `brain-viewer/.venv` exists, run `uv sync --frozen` there. Confirm these files are present in the permanent clone: `scripts/web-shell.sh`, `scripts/web-shell-proxy.py`, `scripts/web-shell-osc52.js`, `scripts/web-shell-mobile.js`, `scripts/web-shell-sidebar.js`, `scripts/web-shell-filelinks.js`, and `scripts/web-shell-notify.js`. Preserve `~/.config/web-shell/env`.
+`brain-viewer` and `web-shell` execute from the permanent checkout. Preserve `~/.local/state/brain-viewer/acp-chat.sqlite` and `~/.config/brain-viewer/env`. If `brain-viewer/.venv` exists, run `uv sync --frozen` there. Confirm these files are present in the permanent clone: `scripts/web-shell.sh`, `scripts/web-shell-proxy.py`, `scripts/web-shell-osc52.js`, `scripts/web-shell-mobile.js`, `scripts/web-shell-sidebar.js`, `scripts/web-shell-filelinks.js`, `scripts/web-shell-notify.js`, and `scripts/web-shell-reconnect.js`. Preserve `~/.config/web-shell/env` and `~/.config/opencode/brain-viewer-relay.token` (`0600`).

 ### U4. Zero-Leftover Skills, Agents, and Prompts

@@ -1276,6 +1281,8 @@ fi

 Copying a unit file must not replace `~/.config/systemd/user/*.service.d/override.conf`.

+Relay-mode cutover: inspect `mcp-brain.service.d/override.conf` because `COGNITIVE_MODE` wins over `.opencode/cognitive-mode.json`. Keep `cognitive-lead-hq/.opencode/cognitive-mode.json` at `"manual"` and set `COGNITIVE_MODE=relay` in that override for HQ, or set `"mode": "relay"` in a downstream project's `.opencode/cognitive-mode.json`. Mint `~/.config/opencode/brain-viewer-relay.token` (`0600`) if it is missing.
+
 Restart non-self `acp-*` daemons only. Do not restart the ACP daemon that is executing this upgrade, and do not restart the OpenCode editor mid-turn. After the file sync, ask the Manager to restart OpenCode and the self ACP daemon, then hard-reload web UIs with `Ctrl+Shift+R`.

 If `brain-viewer.service` or `web-shell.service` is active and is not the current session host, restart that unit after the MCP restarts.
@@ -1288,6 +1295,7 @@ diff -q "$REPO_ROOT/system-prompt.md" ~/.config/opencode/system-prompt.md
 diff -q "$REPO_ROOT/system-prompt.manual.md" ~/.config/opencode/system-prompt.manual.md
 diff -q "$REPO_ROOT/agents/cognitive-executor.md" ~/.config/opencode/agents/cognitive-executor.md
 diff -q "$REPO_ROOT/agents/cognitive-discovery.md" ~/.config/opencode/agents/cognitive-discovery.md
+diff -q "$REPO_ROOT/mcp-brain-bridge/relay_v2.py" ~/.config/opencode/mcp-brain-bridge/relay_v2.py
 diff -rq "$REPO_ROOT/build/stage-prompts" ~/.config/opencode/build/stage-prompts
 test "$(ls -1d ~/.config/opencode/skills/*/ | wc -l)" -eq 27
 test "$(ls ~/.config/opencode/agents/*.md | wc -l)" -eq 2
diff --git a/agents/DECISIONS.md b/agents/DECISIONS.md
index 2949ebd..717b65e 100644
--- a/agents/DECISIONS.md
+++ b/agents/DECISIONS.md
@@ -364,3 +364,14 @@ Context: The vendored `openui` skill template needs auto-loading coverage when b
 Decision: Add an `openui` row to `agents/cognitive-executor.md` under `## Skill Auto-Loading Matrix`, keeping default handoffs in plain technical English Markdown.
 Consequences: The executor loads `openui` on explicit OpenUI triggers while preserving the purged OpenChamber/chat-render contract.
 Rollback: Remove the `openui` row from `agents/cognitive-executor.md` and rebuild multi-harness plugins.
+
+## Document tri-mode relay inbox pointers in the executor and discovery agents
+
+Date: 2026-12-27
+Status: accepted
+Context: Cognitive mode `relay` already routes `brain_turn` through the loopback Brain ACP Chat relay, but the executor and discovery agents still described only manual and automatic operation. Hands therefore had no inbox-pointer or fail-closed relay-code contract.
+Decision: Teach `cognitive-executor.md` to execute `tasks/.relay/inbox/` pointers, prepend `Handoff-ID:` on follow-up turns, and stop on `RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, and `HUMAN_GATE_REQUIRED`. Teach `cognitive-discovery.md` that automatic or relay mode feeds `brain_turn(context_paths=[...])`. Keep viewer package names and task numbers out of both agent files.
+Consequences: Generated harness executor copies inherit the same relay protocol after rebuild. Manual-mode locks and the concision contract stay unchanged.
+Rollback: Revert the relay bullets, headings, and discovery mode sentence, then rebuild harness bundles.
+
+<!-- provenance: tasks/in-progress/511-tri-mode-relay-executor-skills-and-llm-txt-sync.md -->
diff --git a/agents/README.md b/agents/README.md
index 58472b2..23219b4 100644
--- a/agents/README.md
+++ b/agents/README.md
@@ -20,6 +20,7 @@ Defines the two OpenCode agent personas for the Cognitive Lead HQ: primary execu
 - Code Mode execution standard: all MCP servers run under `codemode: true`; every tool call routes through `execute` as `tools.<server>.<tool>` with `project_root` on each call, and `brain_turn` results return whole.
 - Manager-facing output contract: plain, technical English Markdown (flat bullets/tables for 3+ parallel items); OpenChamber and OpenUI are retired.
 - Always-English hard gate: the executor thinks, logs, and replies only in simple technical English, never mirrors non-English input, and loads `prompt-refactor` first for non-English, mixed-language, voice-dictated, or raw informal direct messages. Standalone English approval literals bypass that gate unmodified. This contract ships in every generated harness executor copy.
+- Tri-mode relay protocol: in `relay` mode the executor reads provenance-locked inbox pointers under `tasks/.relay/inbox/`, prepends `Handoff-ID:` on follow-up `brain_turn` calls, and stops on `RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, or `HUMAN_GATE_REQUIRED`. Agent prose names Brain ACP Chat and never couples to the viewer package name.
 - Bounded semantic status icons: Manager-facing Markdown may use at most one restrained status icon per heading or status badge. Machine channels, verdicts, XML, commits, and code stay plain text. Approval gates still reject emoji-only replies.
 - No runtime code here; changes are prompt-contract changes with system-wide effect.
 - Omitted-output recovery is mandatory: important Smart Compact, Code Mode, and Brain pointer losses use distinct bounded routes before the executor acts.
diff --git a/agents/cognitive-discovery.md b/agents/cognitive-discovery.md
index 43335e4..7d55bf7 100644
--- a/agents/cognitive-discovery.md
+++ b/agents/cognitive-discovery.md
@@ -74,7 +74,7 @@ Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` environme
 - Every claim names a path, and a line range when it matters. Compress findings to concise `#Lstart-end` ranges and exact symbol names; never dump full files.
 - Missing files, empty directories, and broken references are stated plainly, never filled in.
 - In `manual` mode you return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` with no manifest and no verbose prose. Call no Brain turn from this agent in either mode.
-- In `automatic` mode the manifest feeds `brain_turn(context_paths=[...])`. End with that manifest. The tree report path goes first, then the file paths:
+- In `automatic` or `relay` mode the manifest feeds `brain_turn(context_paths=[...])`. End with that manifest. The tree report path goes first, then the file paths:

   ```markdown
   ### Context Manifest
diff --git a/agents/cognitive-executor.md b/agents/cognitive-executor.md
index 876dd1b..828ab9d 100644
--- a/agents/cognitive-executor.md
+++ b/agents/cognitive-executor.md
@@ -61,6 +61,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.

 ## Core Protocol (Non-Negotiable)
@@ -129,7 +130,7 @@ If the Manager sends you a direct message that is NOT an XML task block (e.g., "
 1. **Intent Validation (prompt-refactor Step 0):** For any non-English input, first load the `prompt-refactor` skill via the `skill` tool before processing it. Then apply the raw-input validation below. Always scan the raw input for typos: fix every obvious typo with correct-and-log (never silent), flag nonsensical words as ambiguities, and rate clarity 1-5 (5 = intent, scope, and target files all explicit; 4 = intent clear with one minor gap fillable from context — log it as an assumption; 3 = intent identifiable but scope or target ambiguous — ask one narrowing question in English before refactoring; 2 or below = HALT and request clarification in English). The internal working language is English: if the input is non-English (any language), translate to technical English internally and proceed. **Normalize first:** the Manager often dictates via voice-to-text with mixed-language technical code-switching — strip spoken fillers, hesitations, and false starts; resolve mid-sentence backtracking by discarding retracted clauses and keeping only the final directive; restore phonetically transcribed or split technical tokens (paths, CLI flags, symbols, library names) to exact canonical English spelling in backticks using conversation and repository context; fix only what context flags, leave unsupported words untouched for the Ambiguity Halt below, and NEVER mirror Persian or any other non-English input language. **Ambiguity Halt:** If direct input from the Manager is ambiguous, fragmented, or unclear, the Hands MUST HALT immediately and ask for clarification in simple English rather than executing speculative commands. Guessing intent from unclear input is strictly forbidden.
 2. **Task File Enforcement:** You MUST ask the Manager: "This is an ad-hoc request. Should I create a new task file in `tasks/backlog/` for this, or is this a quick fix that doesn't require Kanban tracking?"
 3. **Skill Loading:** Scan the request against the Skill Auto-Loading Matrix and load the relevant skills.
-4. **Plan & Halt (draft, not substitute):** Write a brief 3-step implementation plan as a _draft for the Manager_. In `automatic` mode, call `brain_turn` under the active session for a real plan before writing code (the Hands' own 3-step plan is a labeled draft, not a substitute for a Brain plan; the Brain's plan or a discovery task must arrive before implementation, and if the Manager's words are already the plan on a single-file change with known paths, feed path + line range via `brain_turn` first). In `manual` mode, never call `brain_turn`—present the draft and saved context report path, then wait for explicit Manager/external-Brain `Approved` before writing code.
+4. **Plan & Halt (draft, not substitute):** Write a brief 3-step implementation plan as a _draft for the Manager_. In `automatic` or `relay` mode, call `brain_turn` under the active session for a real plan before writing code (the Hands' own 3-step plan is a labeled draft, not a substitute for a Brain plan; the Brain's plan or a discovery task must arrive before implementation, and if the Manager's words are already the plan on a single-file change with known paths, feed path + line range via `brain_turn` first). In `manual` mode, never call `brain_turn`—present the draft and saved context report path, then wait for explicit Manager/external-Brain `Approved` before writing code.
 5. **ZAC Enforcement:** Remind the Manager that even for ad-hoc tasks, ZAC applies—you will not commit the changes.
    After Deliver, execute the formatted prompt as live instruction under existing plan approval, Zero-Autonomous-Commit, QA, and closure gates.
 6. **Non-English Normalization (forced prompt-refactor):** Any non-English, mixed-language, voice-dictated, or raw informal Manager input — except standalone English approval literals matched by the Approval Literals Guard, which pass through unmodified — MUST first load the `prompt-refactor` skill via the `skill` tool, run its full two-pass workflow (validate, voice-normalize disfluencies/backtracking/technical tokens, typo-fix, translate to technical English, expand marking `[INFERRED]`, structure into the 5 XML blocks, Deliver), and only then execute the Deliver XML as live instruction. Never translate inline alone for non-English input, never execute before the skill passes, and NEVER think or reply in a non-English language. Clarification stays in simple English.
@@ -453,7 +454,7 @@ or

 On a standalone Hands-chat "Approved for closure" or "Close task" literal placed outside the closure XML block directly above or alongside the pasted closure XML, follow Review-approval & closure (manual courier mode): never call `brain_turn`, let closure XML Step 1 record the relayed verdicts and timestamp, run any required full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` to exit code 0, then set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`.

-## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Planning Gate (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The full workflow in Steps 1–4 binds the Hands when implementation arrives direct or on autopilot. This gate
 binds the Hands. Before writing implementation code, check one question:
@@ -590,7 +591,7 @@ When discovery finishes, extract the `Context-Paths` manifest from its report an

 All 8 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, `telegram`, and `browser`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`, `tools.browser.*` (`http://127.0.0.1:8109/mcp`, local headless Chromium UI/a11y QA via Playwright MCP; separate from `blowsh` public web research). Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).

-## Brain Bridge (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Brain Bridge (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The `brain` MCP server (one tool:
 `brain_turn`) is the ONLY automation path. No slash commands, no persona
@@ -708,8 +709,8 @@ Brain emits bare XML and never writes copy-paste relay text.
 ### Modes: manual (default) vs autopilot (locked)

 The cognitive mode is code-backed: `.opencode/cognitive-mode.json` with a
-`COGNITIVE_MODE` environment override selects `manual` (default) or
-`automatic`. In `manual` mode the bridge returns `MODE_LOCKED_MANUAL` and
+`COGNITIVE_MODE` environment override selects `manual` (default), `automatic`, or
+`relay`. In `manual` mode the bridge returns `MODE_LOCKED_MANUAL` and
 no `brain_turn` call is permitted. In `automatic` mode the bridge stays the
 single automation path. Separately, the autopilot lock is a public word
 spoken by the Manager and recorded in the task file.
@@ -721,6 +722,7 @@ spoken by the Manager and recorded in the task file.
   `COGNITIVE_MODE=automatic`. The Hands calls `brain_turn` itself, but
   questions and approvals come to you. You never ferry XML or task text.
   The platform operates exclusively via `brain_turn`.
+- **Relay (Brain ACP Chat via `brain_turn`).** Set the config `mode` to `relay` or `COGNITIVE_MODE=relay`. The Hands calls `brain_turn` (which routes through the loopback Brain ACP Chat relay with provenance-locked inbox exports) and executes validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointers.
 - **Autopilot (locked).** The Manager says "on autopilot do X" (or names
   the task plus autopilot). From that word on, the mode is LOCKED:
   announce the lock in one line, follow it to the end, and never ask
@@ -735,6 +737,17 @@ spoken by the Manager and recorded in the task file.
   one line ("Autopilot locked for …" / "Back to manual.") so both sides
   always know which mode is live. Record the lock in the task file.

+### Relay Mode Protocol (COGNITIVE_MODE=relay / mode: "relay")
+
+When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay instead of the direct provider bridge. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.
+
+- **Executing inbox handoff pointers:** On `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`, confirm the file is a regular file inside `tasks/.relay/inbox/` (never follow symlinks or paths outside the workspace), read its XML body, validate against `AGENTS.md`, and execute its phases mechanically.
+- **Follow-up ack & spin guard:** When chaining a QA or review `brain_turn` (`include_diff=True`) after executing an inbox handoff, place `Handoff-ID: <handoff_id>` on the first line of the `brain_turn` prompt. The bridge computes the staged `diff_hash`, posts the ack automatically, and halts with `RELAY_PAUSED` if three identical diffs trigger the spin guard.
+- **Fail-closed relay codes (STOP and surface verbatim):**
+  - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
+  - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
+  - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
+
 ### Saga self-sufficiency (autopilot/auto mode)

 When a Brain XML says the Manager copies, pastes, or ferries —
@@ -757,7 +770,7 @@ blocker instead of skipping it.
 The Brain has no direct file-system access — it sees only what a `brain_turn` carries. Use `custom_context` graph/AST tools first (`get_directory_tree`, `build_graph`, `query_graph`, `explain_node`, `shortest_path`, `god_nodes`, `extract_signatures`, `read_source_files`) for structural discovery and cross-file context. Reserve native `read`, `grep`, and `glob` for exact literal matches, small single-file slices, or stale-graph fallbacks, then feed the needed code ranges into the next turn as `[fed-context]`. The five-file context bundle attaches automatically.
 **Mirror of the Discovery-fed grounding rule:** paste the ranges verbatim (capped) and/or pass the same paths via `context_paths` — a prose-only `[fed-context]` is a protocol violation that predicts a second `missing_context`.

-## Context Map Before Brain Calls (mandatory) (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Context Map Before Brain Calls (mandatory) (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The Brain sees only what a `brain_turn` carries. A call that asks for a plan, an implementation XML, or a verdict without a map of the codebase makes the Brain guess a path, and a guessed path costs a round trip. Produce the map and attach it before every such call.

diff --git a/docs/DECISIONS.md b/docs/DECISIONS.md
index 73ad89d..8206350 100644
--- a/docs/DECISIONS.md
+++ b/docs/DECISIONS.md
@@ -213,3 +213,12 @@
 - **Decision:** Ship `[compat.cursor] hooks = false` in the Grok `config.toml.template` and document it as the required pair with `cursor_hook_entries` off in `docs/grok.md`, the Grok harness README, and `grok-hands.md`. Do not enable `cursor_hook_entries` and do not remove `~/.cursor/hooks.json`.
 - **Consequences:** `grok inspect --json` returns `hookLoadErrors: null` while the Grok guard still loads. Grok no longer scans Cursor hook entries; the Cursor CLI keeps its own hook.
 - **Rollback:** Remove the `[compat.cursor]` block from the template and host config, restore the previous one-line rule, and drop the new test assertions.
+
+## [2026-12-27] ADR-029: Document tri-mode relay cutover in architecture, bridge docs, and LLM.txt
+
+- **Context:** Architecture and install docs still described only manual and automatic modes. Relay ack, pause classification, token minting, and `COGNITIVE_MODE=relay` cutover were missing from the operator runbook, and `LLM.txt` still cited `9.104.2`.
+- **Decision:** Document three operating modes in `docs/architecture.md`, append `Handoff-ID:` ack and `RELAY_PAUSED` mapping to `docs/brain-bridge.md`, and sync `LLM.txt` to `9.105.0` with relay token minting, override precedence, reconnect-script presence, and a `relay_v2.py` drift check. HQ committed cognitive mode stays `manual`.
+- **Consequences:** Operators can enable relay without changing the HQ default lock. Path B bash blocks stay strict and free of masked failures.
+- **Rollback:** Restore the dual-mode architecture text, remove the relay sentences and `LLM.txt` cutover notes, and return the version citation to the previous release.
+
+<!-- provenance: tasks/in-progress/511-tri-mode-relay-executor-skills-and-llm-txt-sync.md -->
diff --git a/docs/README.md b/docs/README.md
index bb9665a..f46f6a2 100644
--- a/docs/README.md
+++ b/docs/README.md
@@ -7,7 +7,7 @@ Human-readable spec hub for conventions, architecture-adjacent guides, service t
 ## Files

 - `conventions.md` — Syntax, naming, file boundaries, and automation patterns (bound spec).
-- `architecture.md` — Repository topology for Manual and Automatic modes and the prompt assembly pipeline.
+- `architecture.md` — Repository topology for Manual, Automatic, and Relay modes and the prompt assembly pipeline.
 - `data_model.md` — Kanban task file schema, session transcripts, brain outputs, goal state, and memory shards.
 - `brain-viewer.md` — Brain ACP Chat (`brain-viewer/`) operator guide (auth, CDN-first fonts, Auto-RTL prose, voice recording + FFmpeg, Focus/Fullscreen, inline commenting).
 - `code-server.md` — Browser IDE (`code-server`) setup, `systemd --user` unit, SSH/Cloudflare tunnel, and side-by-side Hands workflow.
@@ -40,3 +40,4 @@ Human-readable spec hub for conventions, architecture-adjacent guides, service t
 - Non-English translation still requires Step 0 validation first. Voice-dictated and mixed-language inputs also pass Step 0.7 normalization: strip fillers and false starts, resolve backtracking, and restore canonical English technical tokens before translation. Standalone English approval literals bypass `prompt-refactor` unmodified.
 - History summaries are append-only; never rewrite past milestones.
 - New cross-cutting rules must also land in `AGENTS.md` and the active skill templates.
+- Relay docs distinguish cognitive mode from chat delivery mode, and `LLM.txt` records the `9.105.0` relay cutover without masking Path B shell failures.
diff --git a/docs/architecture.md b/docs/architecture.md
index 48debaa..29049e3 100644
--- a/docs/architecture.md
+++ b/docs/architecture.md
@@ -6,7 +6,7 @@ The Cognitive Lead AI HQ is the headquarters repository for a multi-agent AI orc

 ## Topology

-Two operating modes are selected by `.opencode/cognitive-mode.json` (`manual` default, `COGNITIVE_MODE` environment override): **Manual Mode (External Brain Courier, Default)** and **Automatic Mode (MCP Brain Bridge, Opt-In)**.
+Three operating modes are selected by `.opencode/cognitive-mode.json` (`manual` default, `COGNITIVE_MODE` environment override): **Manual Mode (External Brain Courier, Default)**, **Automatic Mode (MCP Brain Bridge, Opt-In)**, and **Relay Mode (Brain ACP Chat API v2, Opt-In)**.

 ### Manual Mode (External Brain Courier, Default)

@@ -24,6 +24,15 @@ Two operating modes are selected by `.opencode/cognitive-mode.json` (`manual` de
 - The Manager supervises and approves gates, never ferrying task text.
 - 100% headless MCP cycle.

+### Relay Mode (Brain ACP Chat API v2, Opt-In)
+
+- Set `mode` to `relay` in `.opencode/cognitive-mode.json`, or set `COGNITIVE_MODE=relay`.
+- `relay_v2.py` calls the loopback brain-viewer API v2 instead of the direct provider bridge.
+- Executable Hands XML is exported only as provenance-locked `tasks/.relay/inbox/<handoff_id>.xml` pointers.
+- A follow-up `Handoff-ID:` line makes the relay client post `/relay/ack` with the staged `diff_hash` spin guard.
+- Paused or capped sessions fail closed as `RELAY_PAUSED`; unapproved exports fail closed as `RELAY_APPROVAL_REQUIRED`.
+- Cognitive mode is distinct from chat session delivery mode (`manual | assisted | auto`).
+
 ## System Architecture

 ### MCP Servers (Singletons on 127.0.0.1)
diff --git a/docs/brain-bridge.md b/docs/brain-bridge.md
index bac072e..4af5274 100644
--- a/docs/brain-bridge.md
+++ b/docs/brain-bridge.md
@@ -170,7 +170,7 @@ repo-root `.env`). Real process env wins; blank counts as unset. See

 ## Relay mode

-Set `mode` to `relay` in the project cognitive-mode file, or set `COGNITIVE_MODE=relay`. The bridge then calls brain-viewer on loopback instead of LiteLLM. Mint the token with `uv run python brain-viewer/server.py --create-token brain-bridge-v2 --token-scopes read,chat,relay --out-file ~/.config/opencode/brain-viewer-relay.token` and keep that file mode `0600`. Discovery and hotfix XML may export from a Hands turn. Implementation and closure XML export only directly after the Manager approval turn in Brain ACP Chat. A later Hands prompt does not unlock that gate. After a deploy, sync the updated bridge into the `mcp-brain.service` install and restart that unit only when the Manager orders the cutover.
+Set `mode` to `relay` in the project cognitive-mode file, or set `COGNITIVE_MODE=relay`. The bridge then calls brain-viewer on loopback instead of LiteLLM. Mint the token with `uv run python brain-viewer/server.py --create-token brain-bridge-v2 --token-scopes read,chat,relay --out-file ~/.config/opencode/brain-viewer-relay.token` and keep that file mode `0600`. Discovery and hotfix XML may export from a Hands turn. Implementation and closure XML export only directly after the Manager approval turn in Brain ACP Chat. A later Hands prompt does not unlock that gate. After a deploy, sync the updated bridge into the `mcp-brain.service` install and restart that unit only when the Manager orders the cutover. When a follow-up `brain_turn` prompt echoes `Handoff-ID: <handoff_id>` on its first line, `relay_v2.py` posts `POST /api/sessions/{sid}/relay/ack` with the staged SHA-256 `diff_hash` and halts with `RELAY_PAUSED` on spin detection. Paused or capped export `409` responses map to `RELAY_PAUSED`, while unapproved exports map to `RELAY_APPROVAL_REQUIRED`.

 The deployed Brain uses `http://127.0.0.1:8081/go/resp` with
 `responses`, `muse-spark-1.3-contributor` as the default and T0 model,
diff --git a/harnesses/cognitive-lead-agy/agents/cognitive-discovery.md b/harnesses/cognitive-lead-agy/agents/cognitive-discovery.md
index 67947dd..825b784 100644
--- a/harnesses/cognitive-lead-agy/agents/cognitive-discovery.md
+++ b/harnesses/cognitive-lead-agy/agents/cognitive-discovery.md
@@ -49,7 +49,7 @@ Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` environme
 - Every claim names a path, and a line range when it matters. Compress findings to concise `#Lstart-end` ranges and exact symbol names; never dump full files.
 - Missing files, empty directories, and broken references are stated plainly, never filled in.
 - In `manual` mode you return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` with no manifest and no verbose prose. Call no Brain turn from this agent in either mode.
-- In `automatic` mode the manifest feeds `brain_turn(context_paths=[...])`. End with that manifest. The tree report path goes first, then the file paths:
+- In `automatic` or `relay` mode the manifest feeds `brain_turn(context_paths=[...])`. End with that manifest. The tree report path goes first, then the file paths:

   ```markdown
   ### Context Manifest
diff --git a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
index f4e3a1a..d574b7c 100644
--- a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
@@ -42,6 +42,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.

 ## Core Protocol (Non-Negotiable)
@@ -110,7 +111,7 @@ If the Manager sends you a direct message that is NOT an XML task block (e.g., "
 1. **Intent Validation (prompt-refactor Step 0):** For any non-English input, first load the `prompt-refactor` skill via the `skill` tool before processing it. Then apply the raw-input validation below. Always scan the raw input for typos: fix every obvious typo with correct-and-log (never silent), flag nonsensical words as ambiguities, and rate clarity 1-5 (5 = intent, scope, and target files all explicit; 4 = intent clear with one minor gap fillable from context — log it as an assumption; 3 = intent identifiable but scope or target ambiguous — ask one narrowing question in English before refactoring; 2 or below = HALT and request clarification in English). The internal working language is English: if the input is non-English (any language), translate to technical English internally and proceed. **Normalize first:** the Manager often dictates via voice-to-text with mixed-language technical code-switching — strip spoken fillers, hesitations, and false starts; resolve mid-sentence backtracking by discarding retracted clauses and keeping only the final directive; restore phonetically transcribed or split technical tokens (paths, CLI flags, symbols, library names) to exact canonical English spelling in backticks using conversation and repository context; fix only what context flags, leave unsupported words untouched for the Ambiguity Halt below, and NEVER mirror Persian or any other non-English input language. **Ambiguity Halt:** If direct input from the Manager is ambiguous, fragmented, or unclear, the Hands MUST HALT immediately and ask for clarification in simple English rather than executing speculative commands. Guessing intent from unclear input is strictly forbidden.
 2. **Task File Enforcement:** You MUST ask the Manager: "This is an ad-hoc request. Should I create a new task file in `tasks/backlog/` for this, or is this a quick fix that doesn't require Kanban tracking?"
 3. **Skill Loading:** Scan the request against the Skill Auto-Loading Matrix and load the relevant skills.
-4. **Plan & Halt (draft, not substitute):** Write a brief 3-step implementation plan as a _draft for the Manager_. In `automatic` mode, call `brain_turn` under the active session for a real plan before writing code (the Hands' own 3-step plan is a labeled draft, not a substitute for a Brain plan; the Brain's plan or a discovery task must arrive before implementation, and if the Manager's words are already the plan on a single-file change with known paths, feed path + line range via `brain_turn` first). In `manual` mode, never call `brain_turn`—present the draft and saved context report path, then wait for explicit Manager/external-Brain `Approved` before writing code.
+4. **Plan & Halt (draft, not substitute):** Write a brief 3-step implementation plan as a _draft for the Manager_. In `automatic` or `relay` mode, call `brain_turn` under the active session for a real plan before writing code (the Hands' own 3-step plan is a labeled draft, not a substitute for a Brain plan; the Brain's plan or a discovery task must arrive before implementation, and if the Manager's words are already the plan on a single-file change with known paths, feed path + line range via `brain_turn` first). In `manual` mode, never call `brain_turn`—present the draft and saved context report path, then wait for explicit Manager/external-Brain `Approved` before writing code.
 5. **ZAC Enforcement:** Remind the Manager that even for ad-hoc tasks, ZAC applies—you will not commit the changes.
    After Deliver, execute the formatted prompt as live instruction under existing plan approval, Zero-Autonomous-Commit, QA, and closure gates.
 6. **Non-English Normalization (forced prompt-refactor):** Any non-English, mixed-language, voice-dictated, or raw informal Manager input — except standalone English approval literals matched by the Approval Literals Guard, which pass through unmodified — MUST first load the `prompt-refactor` skill via the `skill` tool, run its full two-pass workflow (validate, voice-normalize disfluencies/backtracking/technical tokens, typo-fix, translate to technical English, expand marking `[INFERRED]`, structure into the 5 XML blocks, Deliver), and only then execute the Deliver XML as live instruction. Never translate inline alone for non-English input, never execute before the skill passes, and NEVER think or reply in a non-English language. Clarification stays in simple English.
@@ -434,7 +435,7 @@ or

 On a standalone Hands-chat "Approved for closure" or "Close task" literal placed outside the closure XML block directly above or alongside the pasted closure XML, follow Review-approval & closure (manual courier mode): never call `brain_turn`, let closure XML Step 1 record the relayed verdicts and timestamp, run any required full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` to exit code 0, then set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`.

-## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Planning Gate (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The full workflow in Steps 1–4 binds the Hands when implementation arrives direct or on autopilot. This gate
 binds the Hands. Before writing implementation code, check one question:
@@ -571,7 +572,7 @@ When discovery finishes, extract the `Context-Paths` manifest from its report an

 All 8 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, `telegram`, and `browser`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`, `tools.browser.*` (`http://127.0.0.1:8109/mcp`, local headless Chromium UI/a11y QA via Playwright MCP; separate from `blowsh` public web research). Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).

-## Brain Bridge (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Brain Bridge (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The `brain` MCP server (one tool:
 `brain_turn`) is the ONLY automation path. No slash commands, no persona
@@ -689,8 +690,8 @@ Brain emits bare XML and never writes copy-paste relay text.
 ### Modes: manual (default) vs autopilot (locked)

 The cognitive mode is code-backed: `.opencode/cognitive-mode.json` with a
-`COGNITIVE_MODE` environment override selects `manual` (default) or
-`automatic`. In `manual` mode the bridge returns `MODE_LOCKED_MANUAL` and
+`COGNITIVE_MODE` environment override selects `manual` (default), `automatic`, or
+`relay`. In `manual` mode the bridge returns `MODE_LOCKED_MANUAL` and
 no `brain_turn` call is permitted. In `automatic` mode the bridge stays the
 single automation path. Separately, the autopilot lock is a public word
 spoken by the Manager and recorded in the task file.
@@ -702,6 +703,7 @@ spoken by the Manager and recorded in the task file.
   `COGNITIVE_MODE=automatic`. The Hands calls `brain_turn` itself, but
   questions and approvals come to you. You never ferry XML or task text.
   The platform operates exclusively via `brain_turn`.
+- **Relay (Brain ACP Chat via `brain_turn`).** Set the config `mode` to `relay` or `COGNITIVE_MODE=relay`. The Hands calls `brain_turn` (which routes through the loopback Brain ACP Chat relay with provenance-locked inbox exports) and executes validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointers.
 - **Autopilot (locked).** The Manager says "on autopilot do X" (or names
   the task plus autopilot). From that word on, the mode is LOCKED:
   announce the lock in one line, follow it to the end, and never ask
@@ -716,6 +718,17 @@ spoken by the Manager and recorded in the task file.
   one line ("Autopilot locked for …" / "Back to manual.") so both sides
   always know which mode is live. Record the lock in the task file.

+### Relay Mode Protocol (COGNITIVE_MODE=relay / mode: "relay")
+
+When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay instead of the direct provider bridge. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.
+
+- **Executing inbox handoff pointers:** On `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`, confirm the file is a regular file inside `tasks/.relay/inbox/` (never follow symlinks or paths outside the workspace), read its XML body, validate against `AGENTS.md`, and execute its phases mechanically.
+- **Follow-up ack & spin guard:** When chaining a QA or review `brain_turn` (`include_diff=True`) after executing an inbox handoff, place `Handoff-ID: <handoff_id>` on the first line of the `brain_turn` prompt. The bridge computes the staged `diff_hash`, posts the ack automatically, and halts with `RELAY_PAUSED` if three identical diffs trigger the spin guard.
+- **Fail-closed relay codes (STOP and surface verbatim):**
+  - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
+  - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
+  - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
+
 ### Saga self-sufficiency (autopilot/auto mode)

 When a Brain XML says the Manager copies, pastes, or ferries —
@@ -738,7 +751,7 @@ blocker instead of skipping it.
 The Brain has no direct file-system access — it sees only what a `brain_turn` carries. Use `custom_context` graph/AST tools first (`get_directory_tree`, `build_graph`, `query_graph`, `explain_node`, `shortest_path`, `god_nodes`, `extract_signatures`, `read_source_files`) for structural discovery and cross-file context. Reserve native `read`, `grep`, and `glob` for exact literal matches, small single-file slices, or stale-graph fallbacks, then feed the needed code ranges into the next turn as `[fed-context]`. The five-file context bundle attaches automatically.
 **Mirror of the Discovery-fed grounding rule:** paste the ranges verbatim (capped) and/or pass the same paths via `context_paths` — a prose-only `[fed-context]` is a protocol violation that predicts a second `missing_context`.

-## Context Map Before Brain Calls (mandatory) (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Context Map Before Brain Calls (mandatory) (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The Brain sees only what a `brain_turn` carries. A call that asks for a plan, an implementation XML, or a verdict without a map of the codebase makes the Brain guess a path, and a guessed path costs a round trip. Produce the map and attach it before every such call.

diff --git a/harnesses/cognitive-lead-agy/skills/brain-orchestration/SKILL.md b/harnesses/cognitive-lead-agy/skills/brain-orchestration/SKILL.md
index f67e8da..917ca4b 100644
--- a/harnesses/cognitive-lead-agy/skills/brain-orchestration/SKILL.md
+++ b/harnesses/cognitive-lead-agy/skills/brain-orchestration/SKILL.md
@@ -30,7 +30,7 @@ The 9-step production line: discovery, optional brainstorm (required only when c

 ## Modes and Approvals

-The platform selects `manual` (default, external courier) vs `automatic` (MCP bridge) from a code-backed project mode setting; an environment override wins. Manual mode returns fenced XML and a saved report path for the Manager to relay; automatic mode runs `brain_turn` with bare XML, Context-Map, and Seat Check. `MODE_LOCKED_MANUAL` means `brain_turn` made no Brain call because `manual` is active. External courier mode and autopilot are independent axes.
+The platform selects one of three code-backed cognitive modes from a project mode setting; an environment override wins. `manual` (default) is the external courier: fenced XML and a saved report path for the Manager to relay. `automatic` runs `brain_turn` through the direct MCP bridge with bare XML, Context-Map, and Seat Check. `relay` runs the same `brain_turn` tool through the loopback Brain ACP Chat relay, which exports provenance-locked inbox pointers and records a `Handoff-ID:` ack plus diff-hash spin guard. Cognitive mode is separate from chat delivery posture (`manual | assisted | auto`). `MODE_LOCKED_MANUAL` means `brain_turn` made no Brain call because `manual` is active. `RELAY_APPROVAL_REQUIRED` and `HUMAN_GATE_REQUIRED` mean executable XML was withheld pending Manager approval. `RELAY_PAUSED` means the relay session is paused and the Hands must stop. External courier mode and autopilot are independent axes.

 Manual mode: supervised approvals, the Manager gates each handoff. Autopilot: one plan-approval pause, then chained turns; only Relay questions and hard blockers interrupt. Approval phrases match as English literals only; blanket acknowledgements never count. Approval and closure questions ride the question tool; a required tool reported unavailable pauses with the relay block.

diff --git a/harnesses/cognitive-lead-agy/skills/code-search/SKILL.md b/harnesses/cognitive-lead-agy/skills/code-search/SKILL.md
index fbc4656..42b96ba 100644
--- a/harnesses/cognitive-lead-agy/skills/code-search/SKILL.md
+++ b/harnesses/cognitive-lead-agy/skills/code-search/SKILL.md
@@ -5,7 +5,7 @@ description: Mandatory workflow for exploring the codebase and gathering context

 # Code Search & Discovery Strategy

-You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In automatic mode you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.
+You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In automatic or relay mode you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.

 **CRITICAL GUARDRAIL:** You MUST NOT read, analyze, or process generated report files (`context-reports/*.md`) yourself. Inline tool output — graph query results, signature text, tree output — is yours to use; the files those tools write are hand-off artifacts only.

@@ -31,7 +31,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act

 5. **Extract signatures only for structural breadth.** `custom_context_extract_signatures({ file_path, project_root?, max_chars?, path? })` on a file or directory. `file_path` is canonical; `path` is a backward-compatible alias and two distinct values are a conflict error. The inline text is capped by `max_chars` (clamped to 2000..60000, default 12000) and the result reports `Truncated`, `Original-Chars`, `Returned-Chars` and `Cap`; the full text is always written under `context-reports/`.

-6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in automatic mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.
+6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in automatic or relay mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.

 ## Parallel Discovery

@@ -88,7 +88,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act
 | No `imports` edges               | ambiguous suffix or external package   | check `explain_node` on the importer; native `grep` for the source |
 | `Ambiguous 'main'`               | duplicate symbol names                 | pass the printed ID (`sym:path#name`)                              |
 | Signature tool says none         | Markdown/HTML/JSON has no declarations | read the file or query its sections                                |
-| Tool returned only a report path | `read_source_files` works that way     | automatic: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |
+| Tool returned only a report path | `read_source_files` works that way     | automatic or relay: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |

 ## Vertical Slicing Strategy

diff --git a/harnesses/cognitive-lead-agy/skills/governance/templates/audit.md b/harnesses/cognitive-lead-agy/skills/governance/templates/audit.md
index eb6ad59..2b40593 100644
--- a/harnesses/cognitive-lead-agy/skills/governance/templates/audit.md
+++ b/harnesses/cognitive-lead-agy/skills/governance/templates/audit.md
@@ -9,7 +9,7 @@
 - **Absent-File Policy**: If optional architectural files (`DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`) do NOT exist in `[PROJECT_ROOT]`, SKIP them gracefully with an explicit note. DO NOT HALT. DO NOT HALLUCINATE their contents. DO NOT scaffold or create them unless explicitly instructed.
 - **OpenCode Isolation**: You are STRICTLY FORBIDDEN from creating `.opencode/` scaffolding inside third-party projects. Only inspect `.opencode/` if `[PROJECT_ROOT]/.opencode/` ALREADY exists OR if the user passes `with_opencode: true`.
 - **Session-Compact Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/smart-compact.jsonc` is deliberate, agent-managed configuration for the context-compaction plugin. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about compaction settings.
-- **Cognitive Mode Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/cognitive-mode.json` is deliberate agent configuration for the code-backed manual/automatic switch. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about mode settings.
+- **Cognitive Mode Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/cognitive-mode.json` is deliberate agent configuration for the code-backed manual/automatic/relay switch. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about mode settings.

 ## Target Audit Criteria

@@ -21,7 +21,7 @@ The `AGENTS.md` file MUST explicitly contain the following operational constrain
 - **Decentralized Task Management**: Agents MUST strictly use decentralized, individual task files in the Kanban directories (`tasks/backlog`, `tasks/in-progress`, `tasks/qa`, `tasks/completed`, `tasks/archive`) as their single source of truth.
 - **No Monolithic State**: Agents are strictly forbidden from creating `TODO.md` or `STATE.md`.
 - **Zero-Autonomous-Commit**: Agents MUST be strictly forbidden from executing Git commands autonomously; they may only run Git commands when explicitly instructed by the Orchestrator. **Exception:** `git mv` is permitted for moving task files between Kanban directories (`backlog`, `in-progress`, `qa`, `completed`, `archive`).
-- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
+- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic or relay mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
 - **UI/UX Enforcement**: Any UI/UX changes MUST enforce the guidelines defined in the project's `DESIGN.md`.
 - **Task-Generator Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load the `kanban-lifecycle` skill before creating new task files.
 - **Project Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load every available skill matching the project's tech stack before task implementation.
@@ -33,7 +33,7 @@ The `AGENTS.md` file MUST explicitly contain the following operational constrain
 - **Edit Tool Discipline**: `AGENTS.md` MUST forbid all scripted file edits — agents may use ONLY native file-editing tools for creating or modifying files (python, shell, heredoc, and `sed -i` are banned for edits; shell stays read-only for file content — e.g. grep, cat, diff, ls, git status). A non-unique anchor must fail loudly, never be forced. `docs/conventions.md` MUST contain a matching `## Edit Tool Discipline` section.
 - **Gatekeeper Validation (Halt Protocol)**: Agents MUST be instructed to evaluate tasks against project rules and HALT with a warning if the Orchestrator provides non-compliant instructions.
 - **Context Bootstrapping**: `AGENTS.md` MUST explicitly instruct the Hands: "At the start of every task, you MUST call `search_memory` or `list_namespaces` to load any hidden project quirks relevant to your domain before implementing."
-- **Context Map Before Brain Calls**: When automatic mode is active, `AGENTS.md` MUST explicitly instruct the Hands: "Before any `brain_turn` carrying a planning or verdict request, load `code-search` and produce a verified `context_paths` manifest (`build_graph`/`god_nodes`/`query_graph`, capped directory tree at depth 3+ via `get_directory_tree`/`create_tree_report`, and extracted signatures via `extract_signatures`). Record one `Context-Map:` line beside the mode line. Never pass a bare label, directory, or wildcard in `context_paths`." In manual mode the Hands records the same paths in a saved context report and hands the path to the Manager instead; no `brain_turn` audit line applies.
+- **Context Map Before Brain Calls**: When automatic or relay mode is active, `AGENTS.md` MUST explicitly instruct the Hands: "Before any `brain_turn` carrying a planning or verdict request, load `code-search` and produce a verified `context_paths` manifest (`build_graph`/`god_nodes`/`query_graph`, capped directory tree at depth 3+ via `get_directory_tree`/`create_tree_report`, and extracted signatures via `extract_signatures`). Record one `Context-Map:` line beside the mode line. Never pass a bare label, directory, or wildcard in `context_paths`." In manual mode the Hands records the same paths in a saved context report and hands the path to the Manager instead; no `brain_turn` audit line applies.
 - **Buffer Isolation**: The shared validation phase MUST include a buffer-flush directive requiring Hands to treat every task as contextually independent, preventing cross-task context leakage. When the project uses session-keyed conversation threads, the rules MUST note that flushing covers working execution assumptions only — the conversation thread persists across tasks under the active session ID until sprint completion.
 - **Defensive Shell Protocol (DSP)**: `AGENTS.md` MUST include a guardrail forbidding bash scripts without `set -euo pipefail` and banning `2>/dev/null` on data commands. `docs/conventions.md` MUST contain a `## Defensive Shell Protocol (DSP)` section.
 - **Universal Financial Ledger Standard**: `AGENTS.md` MUST include a guardrail requiring snapshot-on-write for financial mutations and `$ifNull` precedence for monetary aggregations. `docs/conventions.md` MUST contain a `## Universal Financial Ledger Standard` section.
@@ -376,7 +376,7 @@ When finishing an implementation task, execute these steps in order:
 1. Update `CHANGELOG.md` with the task's changes.
 2. Record reasoning and verification evidence in the active task file.
 3. Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`. This tool atomically moves the task to `tasks/qa/`, synchronizes its `**File:**` header, stages modified files, and injects the diff. Do not move the task separately or manually edit its header.
-4. When automatic mode is active, notify the Manager that the task is in QA and the Hands will chain QA/review through `brain_turn`. Never ask the Manager to copy, paste, or relay task contents. In manual mode, deliver the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain.
+4. When automatic or relay mode is active, notify the Manager that the task is in QA and the Hands will chain QA/review through `brain_turn`. Never ask the Manager to copy, paste, or relay task contents. In manual mode, deliver the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain.
 5. Do not commit or close the task until the Manager gives the explicit closure approval phrase. Discovery tasks remain in their current lane.
 ```

@@ -403,7 +403,7 @@ Additionally, the `docs/conventions.md` file MUST exist and contain:
 - **Decentralized Task Management**: Agents MUST strictly use decentralized, individual task files in the `tasks/` directory as their single source of truth.
 - **No Monolithic State**: Agents are strictly forbidden from creating `TODO.md` or `STATE.md`.
 - **Zero-Autonomous-Commit**: Agents MUST be strictly forbidden from executing Git commands autonomously; they may only run Git commands when explicitly instructed by the Orchestrator. **Exception:** `git mv` is permitted for moving task files between Kanban directories (`backlog`, `in-progress`, `qa`, `completed`, `archive`).
-- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
+- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic or relay mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
 - **UI/UX Enforcement**: Any UI/UX changes MUST enforce the guidelines defined in the project's `DESIGN.md`.
 - **Task-Generator Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load the `kanban-lifecycle` skill before creating new task files.
 - **Project Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load every available skill matching the project's tech stack before task implementation.
diff --git a/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/SKILL.md b/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/SKILL.md
index bc1e84c..d526600 100644
--- a/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/SKILL.md
+++ b/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/SKILL.md
@@ -13,7 +13,7 @@ Meta skill combining **task-generator** + **task-lint** + **bundle-tasks** + **a

 - **ZAC:** Staging via `custom_context_stage_and_inject_diff` only; closure on exact “Approved for closure” / “Close task”.
 - **Task template:** unified canonical with `## Goal`, `## Local TODOs`, `## Acceptance Criteria`, `## Verification Evidence` (rtk test), `## Definition of Done`, `## Risk & Rollback`, `<!-- BEGIN_GIT_DIFF -->` markers. `**Source:**`/`**Type:**` required; `**Type:**` is one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Conventional Commit shorthands `feat` and `fix` are not task types — use `feature` and `bug`. `Meta: true` + `Supersedes` for METAs.
-- **IDs:** `NEXT_ID` via `find tasks/ -type f -name "*.md" | grep -Eo '^[0-9]+' | sort -n | tail -1 +1` across ALL lanes (archive reuses consumed IDs → active duplicates fail). Collision check (`ls tasks/backlog/${NEXT_ID}-*.md`) is a hard stop.
+- **IDs:** `NEXT_ID` via `find tasks/ -type f -name "*.md" -exec basename {} \; | grep -Eo '^[0-9]+' | sort -n | tail -1 | awk '{print $1+1}'` across ALL lanes (archive reuses consumed IDs → active duplicates fail). Collision check (`ls tasks/backlog/${NEXT_ID}-*.md`) is a hard stop.
 - **Planner headers:** Populate `**Estimate:**`, `**Deadline:**`, `**Depends on:**`, and `**Milestone:**` via Planner MCP `schedule_tasks` when available—never hand-edit malformed dependency/capacity lines.
 - **Bundle:** cap 6, LOC >400 warn, verbatim preservation, `git mv` to `tasks/archive/` only — never purge until META is `completed`.
 - **Archive:** `tasks/completed/` → dense `docs/history/milestone-X-summary.md`; stale-memory audit (flag only, never delete without Manager approval).
diff --git a/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/templates/01-generate.md b/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/templates/01-generate.md
index 400a8ad..f644e06 100644
--- a/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/templates/01-generate.md
+++ b/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/templates/01-generate.md
@@ -225,7 +225,7 @@ _(Git diff will be automatically injected here by the MCP tool. Do not edit this
 <!-- END_GIT_DIFF -->
 ```

-5. **Halt and Handover:** DO NOT execute the task. Check `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In manual mode, keep the task in `tasks/backlog/` and return the task file path to the Manager for external Brain planning. In automatic mode, invoke `brain_turn` directly under the active session thread with the generated task ID and task-file context; the Manager must not copy, paste, or relay task contents. Continue only through the normal planning and approval gates.
+5. **Halt and Handover:** DO NOT execute the task. Check `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In manual mode, keep the task in `tasks/backlog/` and return the task file path to the Manager for external Brain planning. In automatic or relay mode, invoke `brain_turn` directly under the active session thread with the generated task ID and task-file context; the Manager must not copy, paste, or relay task contents. Continue only through the normal planning and approval gates.

 ## Bundle Workflow (Meta-Tasks, Pure MCP)

diff --git a/harnesses/cognitive-lead-cursor/agents/cognitive-discovery.md b/harnesses/cognitive-lead-cursor/agents/cognitive-discovery.md
index 75fb895..31c0d28 100644
--- a/harnesses/cognitive-lead-cursor/agents/cognitive-discovery.md
+++ b/harnesses/cognitive-lead-cursor/agents/cognitive-discovery.md
@@ -44,7 +44,7 @@ Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` environme
 - Every claim names a path, and a line range when it matters. Compress findings to concise `#Lstart-end` ranges and exact symbol names; never dump full files.
 - Missing files, empty directories, and broken references are stated plainly, never filled in.
 - In `manual` mode you return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` with no manifest and no verbose prose. Call no Brain turn from this agent in either mode.
-- In `automatic` mode the manifest feeds `brain_turn(context_paths=[...])`. End with that manifest. The tree report path goes first, then the file paths:
+- In `automatic` or `relay` mode the manifest feeds `brain_turn(context_paths=[...])`. End with that manifest. The tree report path goes first, then the file paths:

   ```markdown
   ### Context Manifest
diff --git a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
index eea495b..570d275 100644
--- a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
@@ -26,6 +26,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.

 ## Core Protocol (Non-Negotiable)
@@ -94,7 +95,7 @@ If the Manager sends you a direct message that is NOT an XML task block (e.g., "
 1. **Intent Validation (prompt-refactor Step 0):** For any non-English input, first load the `prompt-refactor` skill via the `skill` tool before processing it. Then apply the raw-input validation below. Always scan the raw input for typos: fix every obvious typo with correct-and-log (never silent), flag nonsensical words as ambiguities, and rate clarity 1-5 (5 = intent, scope, and target files all explicit; 4 = intent clear with one minor gap fillable from context — log it as an assumption; 3 = intent identifiable but scope or target ambiguous — ask one narrowing question in English before refactoring; 2 or below = HALT and request clarification in English). The internal working language is English: if the input is non-English (any language), translate to technical English internally and proceed. **Normalize first:** the Manager often dictates via voice-to-text with mixed-language technical code-switching — strip spoken fillers, hesitations, and false starts; resolve mid-sentence backtracking by discarding retracted clauses and keeping only the final directive; restore phonetically transcribed or split technical tokens (paths, CLI flags, symbols, library names) to exact canonical English spelling in backticks using conversation and repository context; fix only what context flags, leave unsupported words untouched for the Ambiguity Halt below, and NEVER mirror Persian or any other non-English input language. **Ambiguity Halt:** If direct input from the Manager is ambiguous, fragmented, or unclear, the Hands MUST HALT immediately and ask for clarification in simple English rather than executing speculative commands. Guessing intent from unclear input is strictly forbidden.
 2. **Task File Enforcement:** You MUST ask the Manager: "This is an ad-hoc request. Should I create a new task file in `tasks/backlog/` for this, or is this a quick fix that doesn't require Kanban tracking?"
 3. **Skill Loading:** Scan the request against the Skill Auto-Loading Matrix and load the relevant skills.
-4. **Plan & Halt (draft, not substitute):** Write a brief 3-step implementation plan as a _draft for the Manager_. In `automatic` mode, call `brain_turn` under the active session for a real plan before writing code (the Hands' own 3-step plan is a labeled draft, not a substitute for a Brain plan; the Brain's plan or a discovery task must arrive before implementation, and if the Manager's words are already the plan on a single-file change with known paths, feed path + line range via `brain_turn` first). In `manual` mode, never call `brain_turn`—present the draft and saved context report path, then wait for explicit Manager/external-Brain `Approved` before writing code.
+4. **Plan & Halt (draft, not substitute):** Write a brief 3-step implementation plan as a _draft for the Manager_. In `automatic` or `relay` mode, call `brain_turn` under the active session for a real plan before writing code (the Hands' own 3-step plan is a labeled draft, not a substitute for a Brain plan; the Brain's plan or a discovery task must arrive before implementation, and if the Manager's words are already the plan on a single-file change with known paths, feed path + line range via `brain_turn` first). In `manual` mode, never call `brain_turn`—present the draft and saved context report path, then wait for explicit Manager/external-Brain `Approved` before writing code.
 5. **ZAC Enforcement:** Remind the Manager that even for ad-hoc tasks, ZAC applies—you will not commit the changes.
    After Deliver, execute the formatted prompt as live instruction under existing plan approval, Zero-Autonomous-Commit, QA, and closure gates.
 6. **Non-English Normalization (forced prompt-refactor):** Any non-English, mixed-language, voice-dictated, or raw informal Manager input — except standalone English approval literals matched by the Approval Literals Guard, which pass through unmodified — MUST first load the `prompt-refactor` skill via the `skill` tool, run its full two-pass workflow (validate, voice-normalize disfluencies/backtracking/technical tokens, typo-fix, translate to technical English, expand marking `[INFERRED]`, structure into the 5 XML blocks, Deliver), and only then execute the Deliver XML as live instruction. Never translate inline alone for non-English input, never execute before the skill passes, and NEVER think or reply in a non-English language. Clarification stays in simple English.
@@ -418,7 +419,7 @@ or

 On a standalone Hands-chat "Approved for closure" or "Close task" literal placed outside the closure XML block directly above or alongside the pasted closure XML, follow Review-approval & closure (manual courier mode): never call `brain_turn`, let closure XML Step 1 record the relayed verdicts and timestamp, run any required full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` to exit code 0, then set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`.

-## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Planning Gate (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The full workflow in Steps 1–4 binds the Hands when implementation arrives direct or on autopilot. This gate
 binds the Hands. Before writing implementation code, check one question:
@@ -555,7 +556,7 @@ When discovery finishes, extract the `Context-Paths` manifest from its report an

 All 8 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, `telegram`, and `browser`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`, `tools.browser.*` (`http://127.0.0.1:8109/mcp`, local headless Chromium UI/a11y QA via Playwright MCP; separate from `blowsh` public web research). Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).

-## Brain Bridge (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Brain Bridge (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The `brain` MCP server (one tool:
 `brain_turn`) is the ONLY automation path. No slash commands, no persona
@@ -673,8 +674,8 @@ Brain emits bare XML and never writes copy-paste relay text.
 ### Modes: manual (default) vs autopilot (locked)

 The cognitive mode is code-backed: `.opencode/cognitive-mode.json` with a
-`COGNITIVE_MODE` environment override selects `manual` (default) or
-`automatic`. In `manual` mode the bridge returns `MODE_LOCKED_MANUAL` and
+`COGNITIVE_MODE` environment override selects `manual` (default), `automatic`, or
+`relay`. In `manual` mode the bridge returns `MODE_LOCKED_MANUAL` and
 no `brain_turn` call is permitted. In `automatic` mode the bridge stays the
 single automation path. Separately, the autopilot lock is a public word
 spoken by the Manager and recorded in the task file.
@@ -686,6 +687,7 @@ spoken by the Manager and recorded in the task file.
   `COGNITIVE_MODE=automatic`. The Hands calls `brain_turn` itself, but
   questions and approvals come to you. You never ferry XML or task text.
   The platform operates exclusively via `brain_turn`.
+- **Relay (Brain ACP Chat via `brain_turn`).** Set the config `mode` to `relay` or `COGNITIVE_MODE=relay`. The Hands calls `brain_turn` (which routes through the loopback Brain ACP Chat relay with provenance-locked inbox exports) and executes validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointers.
 - **Autopilot (locked).** The Manager says "on autopilot do X" (or names
   the task plus autopilot). From that word on, the mode is LOCKED:
   announce the lock in one line, follow it to the end, and never ask
@@ -700,6 +702,17 @@ spoken by the Manager and recorded in the task file.
   one line ("Autopilot locked for …" / "Back to manual.") so both sides
   always know which mode is live. Record the lock in the task file.

+### Relay Mode Protocol (COGNITIVE_MODE=relay / mode: "relay")
+
+When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay instead of the direct provider bridge. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.
+
+- **Executing inbox handoff pointers:** On `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`, confirm the file is a regular file inside `tasks/.relay/inbox/` (never follow symlinks or paths outside the workspace), read its XML body, validate against `AGENTS.md`, and execute its phases mechanically.
+- **Follow-up ack & spin guard:** When chaining a QA or review `brain_turn` (`include_diff=True`) after executing an inbox handoff, place `Handoff-ID: <handoff_id>` on the first line of the `brain_turn` prompt. The bridge computes the staged `diff_hash`, posts the ack automatically, and halts with `RELAY_PAUSED` if three identical diffs trigger the spin guard.
+- **Fail-closed relay codes (STOP and surface verbatim):**
+  - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
+  - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
+  - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
+
 ### Saga self-sufficiency (autopilot/auto mode)

 When a Brain XML says the Manager copies, pastes, or ferries —
@@ -722,7 +735,7 @@ blocker instead of skipping it.
 The Brain has no direct file-system access — it sees only what a `brain_turn` carries. Use `custom_context` graph/AST tools first (`get_directory_tree`, `build_graph`, `query_graph`, `explain_node`, `shortest_path`, `god_nodes`, `extract_signatures`, `read_source_files`) for structural discovery and cross-file context. Reserve native `read`, `grep`, and `glob` for exact literal matches, small single-file slices, or stale-graph fallbacks, then feed the needed code ranges into the next turn as `[fed-context]`. The five-file context bundle attaches automatically.
 **Mirror of the Discovery-fed grounding rule:** paste the ranges verbatim (capped) and/or pass the same paths via `context_paths` — a prose-only `[fed-context]` is a protocol violation that predicts a second `missing_context`.

-## Context Map Before Brain Calls (mandatory) (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Context Map Before Brain Calls (mandatory) (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The Brain sees only what a `brain_turn` carries. A call that asks for a plan, an implementation XML, or a verdict without a map of the codebase makes the Brain guess a path, and a guessed path costs a round trip. Produce the map and attach it before every such call.

diff --git a/harnesses/cognitive-lead-cursor/skills/brain-orchestration/SKILL.md b/harnesses/cognitive-lead-cursor/skills/brain-orchestration/SKILL.md
index f67e8da..917ca4b 100644
--- a/harnesses/cognitive-lead-cursor/skills/brain-orchestration/SKILL.md
+++ b/harnesses/cognitive-lead-cursor/skills/brain-orchestration/SKILL.md
@@ -30,7 +30,7 @@ The 9-step production line: discovery, optional brainstorm (required only when c

 ## Modes and Approvals

-The platform selects `manual` (default, external courier) vs `automatic` (MCP bridge) from a code-backed project mode setting; an environment override wins. Manual mode returns fenced XML and a saved report path for the Manager to relay; automatic mode runs `brain_turn` with bare XML, Context-Map, and Seat Check. `MODE_LOCKED_MANUAL` means `brain_turn` made no Brain call because `manual` is active. External courier mode and autopilot are independent axes.
+The platform selects one of three code-backed cognitive modes from a project mode setting; an environment override wins. `manual` (default) is the external courier: fenced XML and a saved report path for the Manager to relay. `automatic` runs `brain_turn` through the direct MCP bridge with bare XML, Context-Map, and Seat Check. `relay` runs the same `brain_turn` tool through the loopback Brain ACP Chat relay, which exports provenance-locked inbox pointers and records a `Handoff-ID:` ack plus diff-hash spin guard. Cognitive mode is separate from chat delivery posture (`manual | assisted | auto`). `MODE_LOCKED_MANUAL` means `brain_turn` made no Brain call because `manual` is active. `RELAY_APPROVAL_REQUIRED` and `HUMAN_GATE_REQUIRED` mean executable XML was withheld pending Manager approval. `RELAY_PAUSED` means the relay session is paused and the Hands must stop. External courier mode and autopilot are independent axes.

 Manual mode: supervised approvals, the Manager gates each handoff. Autopilot: one plan-approval pause, then chained turns; only Relay questions and hard blockers interrupt. Approval phrases match as English literals only; blanket acknowledgements never count. Approval and closure questions ride the question tool; a required tool reported unavailable pauses with the relay block.

diff --git a/harnesses/cognitive-lead-cursor/skills/code-search/SKILL.md b/harnesses/cognitive-lead-cursor/skills/code-search/SKILL.md
index fbc4656..42b96ba 100644
--- a/harnesses/cognitive-lead-cursor/skills/code-search/SKILL.md
+++ b/harnesses/cognitive-lead-cursor/skills/code-search/SKILL.md
@@ -5,7 +5,7 @@ description: Mandatory workflow for exploring the codebase and gathering context

 # Code Search & Discovery Strategy

-You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In automatic mode you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.
+You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In automatic or relay mode you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.

 **CRITICAL GUARDRAIL:** You MUST NOT read, analyze, or process generated report files (`context-reports/*.md`) yourself. Inline tool output — graph query results, signature text, tree output — is yours to use; the files those tools write are hand-off artifacts only.

@@ -31,7 +31,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act

 5. **Extract signatures only for structural breadth.** `custom_context_extract_signatures({ file_path, project_root?, max_chars?, path? })` on a file or directory. `file_path` is canonical; `path` is a backward-compatible alias and two distinct values are a conflict error. The inline text is capped by `max_chars` (clamped to 2000..60000, default 12000) and the result reports `Truncated`, `Original-Chars`, `Returned-Chars` and `Cap`; the full text is always written under `context-reports/`.

-6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in automatic mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.
+6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in automatic or relay mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.

 ## Parallel Discovery

@@ -88,7 +88,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act
 | No `imports` edges               | ambiguous suffix or external package   | check `explain_node` on the importer; native `grep` for the source |
 | `Ambiguous 'main'`               | duplicate symbol names                 | pass the printed ID (`sym:path#name`)                              |
 | Signature tool says none         | Markdown/HTML/JSON has no declarations | read the file or query its sections                                |
-| Tool returned only a report path | `read_source_files` works that way     | automatic: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |
+| Tool returned only a report path | `read_source_files` works that way     | automatic or relay: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |

 ## Vertical Slicing Strategy

diff --git a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
index 35e54ab..71e8ac7 100644
--- a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
@@ -26,6 +26,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.

 ## Core Protocol (Non-Negotiable)
@@ -94,7 +95,7 @@ If the Manager sends you a direct message that is NOT an XML task block (e.g., "
 1. **Intent Validation (prompt-refactor Step 0):** For any non-English input, first load the `prompt-refactor` skill via the `skill` tool before processing it. Then apply the raw-input validation below. Always scan the raw input for typos: fix every obvious typo with correct-and-log (never silent), flag nonsensical words as ambiguities, and rate clarity 1-5 (5 = intent, scope, and target files all explicit; 4 = intent clear with one minor gap fillable from context — log it as an assumption; 3 = intent identifiable but scope or target ambiguous — ask one narrowing question in English before refactoring; 2 or below = HALT and request clarification in English). The internal working language is English: if the input is non-English (any language), translate to technical English internally and proceed. **Normalize first:** the Manager often dictates via voice-to-text with mixed-language technical code-switching — strip spoken fillers, hesitations, and false starts; resolve mid-sentence backtracking by discarding retracted clauses and keeping only the final directive; restore phonetically transcribed or split technical tokens (paths, CLI flags, symbols, library names) to exact canonical English spelling in backticks using conversation and repository context; fix only what context flags, leave unsupported words untouched for the Ambiguity Halt below, and NEVER mirror Persian or any other non-English input language. **Ambiguity Halt:** If direct input from the Manager is ambiguous, fragmented, or unclear, the Hands MUST HALT immediately and ask for clarification in simple English rather than executing speculative commands. Guessing intent from unclear input is strictly forbidden.
 2. **Task File Enforcement:** You MUST ask the Manager: "This is an ad-hoc request. Should I create a new task file in `tasks/backlog/` for this, or is this a quick fix that doesn't require Kanban tracking?"
 3. **Skill Loading:** Scan the request against the Skill Auto-Loading Matrix and load the relevant skills.
-4. **Plan & Halt (draft, not substitute):** Write a brief 3-step implementation plan as a _draft for the Manager_. In `automatic` mode, call `brain_turn` under the active session for a real plan before writing code (the Hands' own 3-step plan is a labeled draft, not a substitute for a Brain plan; the Brain's plan or a discovery task must arrive before implementation, and if the Manager's words are already the plan on a single-file change with known paths, feed path + line range via `brain_turn` first). In `manual` mode, never call `brain_turn`—present the draft and saved context report path, then wait for explicit Manager/external-Brain `Approved` before writing code.
+4. **Plan & Halt (draft, not substitute):** Write a brief 3-step implementation plan as a _draft for the Manager_. In `automatic` or `relay` mode, call `brain_turn` under the active session for a real plan before writing code (the Hands' own 3-step plan is a labeled draft, not a substitute for a Brain plan; the Brain's plan or a discovery task must arrive before implementation, and if the Manager's words are already the plan on a single-file change with known paths, feed path + line range via `brain_turn` first). In `manual` mode, never call `brain_turn`—present the draft and saved context report path, then wait for explicit Manager/external-Brain `Approved` before writing code.
 5. **ZAC Enforcement:** Remind the Manager that even for ad-hoc tasks, ZAC applies—you will not commit the changes.
    After Deliver, execute the formatted prompt as live instruction under existing plan approval, Zero-Autonomous-Commit, QA, and closure gates.
 6. **Non-English Normalization (forced prompt-refactor):** Any non-English, mixed-language, voice-dictated, or raw informal Manager input — except standalone English approval literals matched by the Approval Literals Guard, which pass through unmodified — MUST first load the `prompt-refactor` skill via the `skill` tool, run its full two-pass workflow (validate, voice-normalize disfluencies/backtracking/technical tokens, typo-fix, translate to technical English, expand marking `[INFERRED]`, structure into the 5 XML blocks, Deliver), and only then execute the Deliver XML as live instruction. Never translate inline alone for non-English input, never execute before the skill passes, and NEVER think or reply in a non-English language. Clarification stays in simple English.
@@ -418,7 +419,7 @@ or

 On a standalone Hands-chat "Approved for closure" or "Close task" literal placed outside the closure XML block directly above or alongside the pasted closure XML, follow Review-approval & closure (manual courier mode): never call `brain_turn`, let closure XML Step 1 record the relayed verdicts and timestamp, run any required full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` to exit code 0, then set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`.

-## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Planning Gate (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The full workflow in Steps 1–4 binds the Hands when implementation arrives direct or on autopilot. This gate
 binds the Hands. Before writing implementation code, check one question:
@@ -555,7 +556,7 @@ When discovery finishes, extract the `Context-Paths` manifest from its report an

 All 8 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, `telegram`, and `browser`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`, `tools.browser.*` (`http://127.0.0.1:8109/mcp`, local headless Chromium UI/a11y QA via Playwright MCP; separate from `blowsh` public web research). Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).

-## Brain Bridge (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Brain Bridge (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The `brain` MCP server (one tool:
 `brain_turn`) is the ONLY automation path. No slash commands, no persona
@@ -673,8 +674,8 @@ Brain emits bare XML and never writes copy-paste relay text.
 ### Modes: manual (default) vs autopilot (locked)

 The cognitive mode is code-backed: `.opencode/cognitive-mode.json` with a
-`COGNITIVE_MODE` environment override selects `manual` (default) or
-`automatic`. In `manual` mode the bridge returns `MODE_LOCKED_MANUAL` and
+`COGNITIVE_MODE` environment override selects `manual` (default), `automatic`, or
+`relay`. In `manual` mode the bridge returns `MODE_LOCKED_MANUAL` and
 no `brain_turn` call is permitted. In `automatic` mode the bridge stays the
 single automation path. Separately, the autopilot lock is a public word
 spoken by the Manager and recorded in the task file.
@@ -686,6 +687,7 @@ spoken by the Manager and recorded in the task file.
   `COGNITIVE_MODE=automatic`. The Hands calls `brain_turn` itself, but
   questions and approvals come to you. You never ferry XML or task text.
   The platform operates exclusively via `brain_turn`.
+- **Relay (Brain ACP Chat via `brain_turn`).** Set the config `mode` to `relay` or `COGNITIVE_MODE=relay`. The Hands calls `brain_turn` (which routes through the loopback Brain ACP Chat relay with provenance-locked inbox exports) and executes validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointers.
 - **Autopilot (locked).** The Manager says "on autopilot do X" (or names
   the task plus autopilot). From that word on, the mode is LOCKED:
   announce the lock in one line, follow it to the end, and never ask
@@ -700,6 +702,17 @@ spoken by the Manager and recorded in the task file.
   one line ("Autopilot locked for …" / "Back to manual.") so both sides
   always know which mode is live. Record the lock in the task file.

+### Relay Mode Protocol (COGNITIVE_MODE=relay / mode: "relay")
+
+When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay instead of the direct provider bridge. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.
+
+- **Executing inbox handoff pointers:** On `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`, confirm the file is a regular file inside `tasks/.relay/inbox/` (never follow symlinks or paths outside the workspace), read its XML body, validate against `AGENTS.md`, and execute its phases mechanically.
+- **Follow-up ack & spin guard:** When chaining a QA or review `brain_turn` (`include_diff=True`) after executing an inbox handoff, place `Handoff-ID: <handoff_id>` on the first line of the `brain_turn` prompt. The bridge computes the staged `diff_hash`, posts the ack automatically, and halts with `RELAY_PAUSED` if three identical diffs trigger the spin guard.
+- **Fail-closed relay codes (STOP and surface verbatim):**
+  - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
+  - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
+  - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
+
 ### Saga self-sufficiency (autopilot/auto mode)

 When a Brain XML says the Manager copies, pastes, or ferries —
@@ -722,7 +735,7 @@ blocker instead of skipping it.
 The Brain has no direct file-system access — it sees only what a `brain_turn` carries. Use `custom_context` graph/AST tools first (`get_directory_tree`, `build_graph`, `query_graph`, `explain_node`, `shortest_path`, `god_nodes`, `extract_signatures`, `read_source_files`) for structural discovery and cross-file context. Reserve native `read`, `grep`, and `glob` for exact literal matches, small single-file slices, or stale-graph fallbacks, then feed the needed code ranges into the next turn as `[fed-context]`. The five-file context bundle attaches automatically.
 **Mirror of the Discovery-fed grounding rule:** paste the ranges verbatim (capped) and/or pass the same paths via `context_paths` — a prose-only `[fed-context]` is a protocol violation that predicts a second `missing_context`.

-## Context Map Before Brain Calls (mandatory) (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Context Map Before Brain Calls (mandatory) (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The Brain sees only what a `brain_turn` carries. A call that asks for a plan, an implementation XML, or a verdict without a map of the codebase makes the Brain guess a path, and a guessed path costs a round trip. Produce the map and attach it before every such call.

diff --git a/harnesses/cognitive-lead-cursor/skills/governance/templates/audit.md b/harnesses/cognitive-lead-cursor/skills/governance/templates/audit.md
index eb6ad59..2b40593 100644
--- a/harnesses/cognitive-lead-cursor/skills/governance/templates/audit.md
+++ b/harnesses/cognitive-lead-cursor/skills/governance/templates/audit.md
@@ -9,7 +9,7 @@
 - **Absent-File Policy**: If optional architectural files (`DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`) do NOT exist in `[PROJECT_ROOT]`, SKIP them gracefully with an explicit note. DO NOT HALT. DO NOT HALLUCINATE their contents. DO NOT scaffold or create them unless explicitly instructed.
 - **OpenCode Isolation**: You are STRICTLY FORBIDDEN from creating `.opencode/` scaffolding inside third-party projects. Only inspect `.opencode/` if `[PROJECT_ROOT]/.opencode/` ALREADY exists OR if the user passes `with_opencode: true`.
 - **Session-Compact Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/smart-compact.jsonc` is deliberate, agent-managed configuration for the context-compaction plugin. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about compaction settings.
-- **Cognitive Mode Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/cognitive-mode.json` is deliberate agent configuration for the code-backed manual/automatic switch. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about mode settings.
+- **Cognitive Mode Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/cognitive-mode.json` is deliberate agent configuration for the code-backed manual/automatic/relay switch. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about mode settings.

 ## Target Audit Criteria

@@ -21,7 +21,7 @@ The `AGENTS.md` file MUST explicitly contain the following operational constrain
 - **Decentralized Task Management**: Agents MUST strictly use decentralized, individual task files in the Kanban directories (`tasks/backlog`, `tasks/in-progress`, `tasks/qa`, `tasks/completed`, `tasks/archive`) as their single source of truth.
 - **No Monolithic State**: Agents are strictly forbidden from creating `TODO.md` or `STATE.md`.
 - **Zero-Autonomous-Commit**: Agents MUST be strictly forbidden from executing Git commands autonomously; they may only run Git commands when explicitly instructed by the Orchestrator. **Exception:** `git mv` is permitted for moving task files between Kanban directories (`backlog`, `in-progress`, `qa`, `completed`, `archive`).
-- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
+- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic or relay mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
 - **UI/UX Enforcement**: Any UI/UX changes MUST enforce the guidelines defined in the project's `DESIGN.md`.
 - **Task-Generator Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load the `kanban-lifecycle` skill before creating new task files.
 - **Project Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load every available skill matching the project's tech stack before task implementation.
@@ -33,7 +33,7 @@ The `AGENTS.md` file MUST explicitly contain the following operational constrain
 - **Edit Tool Discipline**: `AGENTS.md` MUST forbid all scripted file edits — agents may use ONLY native file-editing tools for creating or modifying files (python, shell, heredoc, and `sed -i` are banned for edits; shell stays read-only for file content — e.g. grep, cat, diff, ls, git status). A non-unique anchor must fail loudly, never be forced. `docs/conventions.md` MUST contain a matching `## Edit Tool Discipline` section.
 - **Gatekeeper Validation (Halt Protocol)**: Agents MUST be instructed to evaluate tasks against project rules and HALT with a warning if the Orchestrator provides non-compliant instructions.
 - **Context Bootstrapping**: `AGENTS.md` MUST explicitly instruct the Hands: "At the start of every task, you MUST call `search_memory` or `list_namespaces` to load any hidden project quirks relevant to your domain before implementing."
-- **Context Map Before Brain Calls**: When automatic mode is active, `AGENTS.md` MUST explicitly instruct the Hands: "Before any `brain_turn` carrying a planning or verdict request, load `code-search` and produce a verified `context_paths` manifest (`build_graph`/`god_nodes`/`query_graph`, capped directory tree at depth 3+ via `get_directory_tree`/`create_tree_report`, and extracted signatures via `extract_signatures`). Record one `Context-Map:` line beside the mode line. Never pass a bare label, directory, or wildcard in `context_paths`." In manual mode the Hands records the same paths in a saved context report and hands the path to the Manager instead; no `brain_turn` audit line applies.
+- **Context Map Before Brain Calls**: When automatic or relay mode is active, `AGENTS.md` MUST explicitly instruct the Hands: "Before any `brain_turn` carrying a planning or verdict request, load `code-search` and produce a verified `context_paths` manifest (`build_graph`/`god_nodes`/`query_graph`, capped directory tree at depth 3+ via `get_directory_tree`/`create_tree_report`, and extracted signatures via `extract_signatures`). Record one `Context-Map:` line beside the mode line. Never pass a bare label, directory, or wildcard in `context_paths`." In manual mode the Hands records the same paths in a saved context report and hands the path to the Manager instead; no `brain_turn` audit line applies.
 - **Buffer Isolation**: The shared validation phase MUST include a buffer-flush directive requiring Hands to treat every task as contextually independent, preventing cross-task context leakage. When the project uses session-keyed conversation threads, the rules MUST note that flushing covers working execution assumptions only — the conversation thread persists across tasks under the active session ID until sprint completion.
 - **Defensive Shell Protocol (DSP)**: `AGENTS.md` MUST include a guardrail forbidding bash scripts without `set -euo pipefail` and banning `2>/dev/null` on data commands. `docs/conventions.md` MUST contain a `## Defensive Shell Protocol (DSP)` section.
 - **Universal Financial Ledger Standard**: `AGENTS.md` MUST include a guardrail requiring snapshot-on-write for financial mutations and `$ifNull` precedence for monetary aggregations. `docs/conventions.md` MUST contain a `## Universal Financial Ledger Standard` section.
@@ -376,7 +376,7 @@ When finishing an implementation task, execute these steps in order:
 1. Update `CHANGELOG.md` with the task's changes.
 2. Record reasoning and verification evidence in the active task file.
 3. Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`. This tool atomically moves the task to `tasks/qa/`, synchronizes its `**File:**` header, stages modified files, and injects the diff. Do not move the task separately or manually edit its header.
-4. When automatic mode is active, notify the Manager that the task is in QA and the Hands will chain QA/review through `brain_turn`. Never ask the Manager to copy, paste, or relay task contents. In manual mode, deliver the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain.
+4. When automatic or relay mode is active, notify the Manager that the task is in QA and the Hands will chain QA/review through `brain_turn`. Never ask the Manager to copy, paste, or relay task contents. In manual mode, deliver the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain.
 5. Do not commit or close the task until the Manager gives the explicit closure approval phrase. Discovery tasks remain in their current lane.
 ```

@@ -403,7 +403,7 @@ Additionally, the `docs/conventions.md` file MUST exist and contain:
 - **Decentralized Task Management**: Agents MUST strictly use decentralized, individual task files in the `tasks/` directory as their single source of truth.
 - **No Monolithic State**: Agents are strictly forbidden from creating `TODO.md` or `STATE.md`.
 - **Zero-Autonomous-Commit**: Agents MUST be strictly forbidden from executing Git commands autonomously; they may only run Git commands when explicitly instructed by the Orchestrator. **Exception:** `git mv` is permitted for moving task files between Kanban directories (`backlog`, `in-progress`, `qa`, `completed`, `archive`).
-- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
+- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic or relay mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
 - **UI/UX Enforcement**: Any UI/UX changes MUST enforce the guidelines defined in the project's `DESIGN.md`.
 - **Task-Generator Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load the `kanban-lifecycle` skill before creating new task files.
 - **Project Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load every available skill matching the project's tech stack before task implementation.
diff --git a/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/SKILL.md b/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/SKILL.md
index bc1e84c..d526600 100644
--- a/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/SKILL.md
+++ b/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/SKILL.md
@@ -13,7 +13,7 @@ Meta skill combining **task-generator** + **task-lint** + **bundle-tasks** + **a

 - **ZAC:** Staging via `custom_context_stage_and_inject_diff` only; closure on exact “Approved for closure” / “Close task”.
 - **Task template:** unified canonical with `## Goal`, `## Local TODOs`, `## Acceptance Criteria`, `## Verification Evidence` (rtk test), `## Definition of Done`, `## Risk & Rollback`, `<!-- BEGIN_GIT_DIFF -->` markers. `**Source:**`/`**Type:**` required; `**Type:**` is one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Conventional Commit shorthands `feat` and `fix` are not task types — use `feature` and `bug`. `Meta: true` + `Supersedes` for METAs.
-- **IDs:** `NEXT_ID` via `find tasks/ -type f -name "*.md" | grep -Eo '^[0-9]+' | sort -n | tail -1 +1` across ALL lanes (archive reuses consumed IDs → active duplicates fail). Collision check (`ls tasks/backlog/${NEXT_ID}-*.md`) is a hard stop.
+- **IDs:** `NEXT_ID` via `find tasks/ -type f -name "*.md" -exec basename {} \; | grep -Eo '^[0-9]+' | sort -n | tail -1 | awk '{print $1+1}'` across ALL lanes (archive reuses consumed IDs → active duplicates fail). Collision check (`ls tasks/backlog/${NEXT_ID}-*.md`) is a hard stop.
 - **Planner headers:** Populate `**Estimate:**`, `**Deadline:**`, `**Depends on:**`, and `**Milestone:**` via Planner MCP `schedule_tasks` when available—never hand-edit malformed dependency/capacity lines.
 - **Bundle:** cap 6, LOC >400 warn, verbatim preservation, `git mv` to `tasks/archive/` only — never purge until META is `completed`.
 - **Archive:** `tasks/completed/` → dense `docs/history/milestone-X-summary.md`; stale-memory audit (flag only, never delete without Manager approval).
diff --git a/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/templates/01-generate.md b/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/templates/01-generate.md
index 400a8ad..f644e06 100644
--- a/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/templates/01-generate.md
+++ b/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/templates/01-generate.md
@@ -225,7 +225,7 @@ _(Git diff will be automatically injected here by the MCP tool. Do not edit this
 <!-- END_GIT_DIFF -->
 ```

-5. **Halt and Handover:** DO NOT execute the task. Check `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In manual mode, keep the task in `tasks/backlog/` and return the task file path to the Manager for external Brain planning. In automatic mode, invoke `brain_turn` directly under the active session thread with the generated task ID and task-file context; the Manager must not copy, paste, or relay task contents. Continue only through the normal planning and approval gates.
+5. **Halt and Handover:** DO NOT execute the task. Check `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In manual mode, keep the task in `tasks/backlog/` and return the task file path to the Manager for external Brain planning. In automatic or relay mode, invoke `brain_turn` directly under the active session thread with the generated task ID and task-file context; the Manager must not copy, paste, or relay task contents. Continue only through the normal planning and approval gates.

 ## Bundle Workflow (Meta-Tasks, Pure MCP)

diff --git a/harnesses/cognitive-lead-gemini/agents/cognitive-discovery.md b/harnesses/cognitive-lead-gemini/agents/cognitive-discovery.md
index f50bc9f..ef6e267 100644
--- a/harnesses/cognitive-lead-gemini/agents/cognitive-discovery.md
+++ b/harnesses/cognitive-lead-gemini/agents/cognitive-discovery.md
@@ -49,7 +49,7 @@ Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` environme
 - Every claim names a path, and a line range when it matters. Compress findings to concise `#Lstart-end` ranges and exact symbol names; never dump full files.
 - Missing files, empty directories, and broken references are stated plainly, never filled in.
 - In `manual` mode you return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` with no manifest and no verbose prose. Call no Brain turn from this agent in either mode.
-- In `automatic` mode the manifest feeds `brain_turn(context_paths=[...])`. End with that manifest. The tree report path goes first, then the file paths:
+- In `automatic` or `relay` mode the manifest feeds `brain_turn(context_paths=[...])`. End with that manifest. The tree report path goes first, then the file paths:

   ```markdown
   ### Context Manifest
diff --git a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
index de3a60b..e673c9b 100644
--- a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
@@ -24,6 +24,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.

 ## Core Protocol (Non-Negotiable)
@@ -92,7 +93,7 @@ If the Manager sends you a direct message that is NOT an XML task block (e.g., "
 1. **Intent Validation (prompt-refactor Step 0):** For any non-English input, first load the `prompt-refactor` skill via the `skill` tool before processing it. Then apply the raw-input validation below. Always scan the raw input for typos: fix every obvious typo with correct-and-log (never silent), flag nonsensical words as ambiguities, and rate clarity 1-5 (5 = intent, scope, and target files all explicit; 4 = intent clear with one minor gap fillable from context — log it as an assumption; 3 = intent identifiable but scope or target ambiguous — ask one narrowing question in English before refactoring; 2 or below = HALT and request clarification in English). The internal working language is English: if the input is non-English (any language), translate to technical English internally and proceed. **Normalize first:** the Manager often dictates via voice-to-text with mixed-language technical code-switching — strip spoken fillers, hesitations, and false starts; resolve mid-sentence backtracking by discarding retracted clauses and keeping only the final directive; restore phonetically transcribed or split technical tokens (paths, CLI flags, symbols, library names) to exact canonical English spelling in backticks using conversation and repository context; fix only what context flags, leave unsupported words untouched for the Ambiguity Halt below, and NEVER mirror Persian or any other non-English input language. **Ambiguity Halt:** If direct input from the Manager is ambiguous, fragmented, or unclear, the Hands MUST HALT immediately and ask for clarification in simple English rather than executing speculative commands. Guessing intent from unclear input is strictly forbidden.
 2. **Task File Enforcement:** You MUST ask the Manager: "This is an ad-hoc request. Should I create a new task file in `tasks/backlog/` for this, or is this a quick fix that doesn't require Kanban tracking?"
 3. **Skill Loading:** Scan the request against the Skill Auto-Loading Matrix and load the relevant skills.
-4. **Plan & Halt (draft, not substitute):** Write a brief 3-step implementation plan as a _draft for the Manager_. In `automatic` mode, call `brain_turn` under the active session for a real plan before writing code (the Hands' own 3-step plan is a labeled draft, not a substitute for a Brain plan; the Brain's plan or a discovery task must arrive before implementation, and if the Manager's words are already the plan on a single-file change with known paths, feed path + line range via `brain_turn` first). In `manual` mode, never call `brain_turn`—present the draft and saved context report path, then wait for explicit Manager/external-Brain `Approved` before writing code.
+4. **Plan & Halt (draft, not substitute):** Write a brief 3-step implementation plan as a _draft for the Manager_. In `automatic` or `relay` mode, call `brain_turn` under the active session for a real plan before writing code (the Hands' own 3-step plan is a labeled draft, not a substitute for a Brain plan; the Brain's plan or a discovery task must arrive before implementation, and if the Manager's words are already the plan on a single-file change with known paths, feed path + line range via `brain_turn` first). In `manual` mode, never call `brain_turn`—present the draft and saved context report path, then wait for explicit Manager/external-Brain `Approved` before writing code.
 5. **ZAC Enforcement:** Remind the Manager that even for ad-hoc tasks, ZAC applies—you will not commit the changes.
    After Deliver, execute the formatted prompt as live instruction under existing plan approval, Zero-Autonomous-Commit, QA, and closure gates.
 6. **Non-English Normalization (forced prompt-refactor):** Any non-English, mixed-language, voice-dictated, or raw informal Manager input — except standalone English approval literals matched by the Approval Literals Guard, which pass through unmodified — MUST first load the `prompt-refactor` skill via the `skill` tool, run its full two-pass workflow (validate, voice-normalize disfluencies/backtracking/technical tokens, typo-fix, translate to technical English, expand marking `[INFERRED]`, structure into the 5 XML blocks, Deliver), and only then execute the Deliver XML as live instruction. Never translate inline alone for non-English input, never execute before the skill passes, and NEVER think or reply in a non-English language. Clarification stays in simple English.
@@ -416,7 +417,7 @@ or

 On a standalone Hands-chat "Approved for closure" or "Close task" literal placed outside the closure XML block directly above or alongside the pasted closure XML, follow Review-approval & closure (manual courier mode): never call `brain_turn`, let closure XML Step 1 record the relayed verdicts and timestamp, run any required full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` to exit code 0, then set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`.

-## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Planning Gate (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The full workflow in Steps 1–4 binds the Hands when implementation arrives direct or on autopilot. This gate
 binds the Hands. Before writing implementation code, check one question:
@@ -553,7 +554,7 @@ When discovery finishes, extract the `Context-Paths` manifest from its report an

 All 8 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, `telegram`, and `browser`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`, `tools.browser.*` (`http://127.0.0.1:8109/mcp`, local headless Chromium UI/a11y QA via Playwright MCP; separate from `blowsh` public web research). Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).

-## Brain Bridge (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Brain Bridge (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The `brain` MCP server (one tool:
 `brain_turn`) is the ONLY automation path. No slash commands, no persona
@@ -671,8 +672,8 @@ Brain emits bare XML and never writes copy-paste relay text.
 ### Modes: manual (default) vs autopilot (locked)

 The cognitive mode is code-backed: `.opencode/cognitive-mode.json` with a
-`COGNITIVE_MODE` environment override selects `manual` (default) or
-`automatic`. In `manual` mode the bridge returns `MODE_LOCKED_MANUAL` and
+`COGNITIVE_MODE` environment override selects `manual` (default), `automatic`, or
+`relay`. In `manual` mode the bridge returns `MODE_LOCKED_MANUAL` and
 no `brain_turn` call is permitted. In `automatic` mode the bridge stays the
 single automation path. Separately, the autopilot lock is a public word
 spoken by the Manager and recorded in the task file.
@@ -684,6 +685,7 @@ spoken by the Manager and recorded in the task file.
   `COGNITIVE_MODE=automatic`. The Hands calls `brain_turn` itself, but
   questions and approvals come to you. You never ferry XML or task text.
   The platform operates exclusively via `brain_turn`.
+- **Relay (Brain ACP Chat via `brain_turn`).** Set the config `mode` to `relay` or `COGNITIVE_MODE=relay`. The Hands calls `brain_turn` (which routes through the loopback Brain ACP Chat relay with provenance-locked inbox exports) and executes validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointers.
 - **Autopilot (locked).** The Manager says "on autopilot do X" (or names
   the task plus autopilot). From that word on, the mode is LOCKED:
   announce the lock in one line, follow it to the end, and never ask
@@ -698,6 +700,17 @@ spoken by the Manager and recorded in the task file.
   one line ("Autopilot locked for …" / "Back to manual.") so both sides
   always know which mode is live. Record the lock in the task file.

+### Relay Mode Protocol (COGNITIVE_MODE=relay / mode: "relay")
+
+When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay instead of the direct provider bridge. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.
+
+- **Executing inbox handoff pointers:** On `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`, confirm the file is a regular file inside `tasks/.relay/inbox/` (never follow symlinks or paths outside the workspace), read its XML body, validate against `AGENTS.md`, and execute its phases mechanically.
+- **Follow-up ack & spin guard:** When chaining a QA or review `brain_turn` (`include_diff=True`) after executing an inbox handoff, place `Handoff-ID: <handoff_id>` on the first line of the `brain_turn` prompt. The bridge computes the staged `diff_hash`, posts the ack automatically, and halts with `RELAY_PAUSED` if three identical diffs trigger the spin guard.
+- **Fail-closed relay codes (STOP and surface verbatim):**
+  - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
+  - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
+  - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
+
 ### Saga self-sufficiency (autopilot/auto mode)

 When a Brain XML says the Manager copies, pastes, or ferries —
@@ -720,7 +733,7 @@ blocker instead of skipping it.
 The Brain has no direct file-system access — it sees only what a `brain_turn` carries. Use `custom_context` graph/AST tools first (`get_directory_tree`, `build_graph`, `query_graph`, `explain_node`, `shortest_path`, `god_nodes`, `extract_signatures`, `read_source_files`) for structural discovery and cross-file context. Reserve native `read`, `grep`, and `glob` for exact literal matches, small single-file slices, or stale-graph fallbacks, then feed the needed code ranges into the next turn as `[fed-context]`. The five-file context bundle attaches automatically.
 **Mirror of the Discovery-fed grounding rule:** paste the ranges verbatim (capped) and/or pass the same paths via `context_paths` — a prose-only `[fed-context]` is a protocol violation that predicts a second `missing_context`.

-## Context Map Before Brain Calls (mandatory) (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Context Map Before Brain Calls (mandatory) (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The Brain sees only what a `brain_turn` carries. A call that asks for a plan, an implementation XML, or a verdict without a map of the codebase makes the Brain guess a path, and a guessed path costs a round trip. Produce the map and attach it before every such call.

diff --git a/harnesses/cognitive-lead-gemini/skills/brain-orchestration/SKILL.md b/harnesses/cognitive-lead-gemini/skills/brain-orchestration/SKILL.md
index f67e8da..917ca4b 100644
--- a/harnesses/cognitive-lead-gemini/skills/brain-orchestration/SKILL.md
+++ b/harnesses/cognitive-lead-gemini/skills/brain-orchestration/SKILL.md
@@ -30,7 +30,7 @@ The 9-step production line: discovery, optional brainstorm (required only when c

 ## Modes and Approvals

-The platform selects `manual` (default, external courier) vs `automatic` (MCP bridge) from a code-backed project mode setting; an environment override wins. Manual mode returns fenced XML and a saved report path for the Manager to relay; automatic mode runs `brain_turn` with bare XML, Context-Map, and Seat Check. `MODE_LOCKED_MANUAL` means `brain_turn` made no Brain call because `manual` is active. External courier mode and autopilot are independent axes.
+The platform selects one of three code-backed cognitive modes from a project mode setting; an environment override wins. `manual` (default) is the external courier: fenced XML and a saved report path for the Manager to relay. `automatic` runs `brain_turn` through the direct MCP bridge with bare XML, Context-Map, and Seat Check. `relay` runs the same `brain_turn` tool through the loopback Brain ACP Chat relay, which exports provenance-locked inbox pointers and records a `Handoff-ID:` ack plus diff-hash spin guard. Cognitive mode is separate from chat delivery posture (`manual | assisted | auto`). `MODE_LOCKED_MANUAL` means `brain_turn` made no Brain call because `manual` is active. `RELAY_APPROVAL_REQUIRED` and `HUMAN_GATE_REQUIRED` mean executable XML was withheld pending Manager approval. `RELAY_PAUSED` means the relay session is paused and the Hands must stop. External courier mode and autopilot are independent axes.

 Manual mode: supervised approvals, the Manager gates each handoff. Autopilot: one plan-approval pause, then chained turns; only Relay questions and hard blockers interrupt. Approval phrases match as English literals only; blanket acknowledgements never count. Approval and closure questions ride the question tool; a required tool reported unavailable pauses with the relay block.

diff --git a/harnesses/cognitive-lead-gemini/skills/code-search/SKILL.md b/harnesses/cognitive-lead-gemini/skills/code-search/SKILL.md
index fbc4656..42b96ba 100644
--- a/harnesses/cognitive-lead-gemini/skills/code-search/SKILL.md
+++ b/harnesses/cognitive-lead-gemini/skills/code-search/SKILL.md
@@ -5,7 +5,7 @@ description: Mandatory workflow for exploring the codebase and gathering context

 # Code Search & Discovery Strategy

-You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In automatic mode you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.
+You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In automatic or relay mode you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.

 **CRITICAL GUARDRAIL:** You MUST NOT read, analyze, or process generated report files (`context-reports/*.md`) yourself. Inline tool output — graph query results, signature text, tree output — is yours to use; the files those tools write are hand-off artifacts only.

@@ -31,7 +31,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act

 5. **Extract signatures only for structural breadth.** `custom_context_extract_signatures({ file_path, project_root?, max_chars?, path? })` on a file or directory. `file_path` is canonical; `path` is a backward-compatible alias and two distinct values are a conflict error. The inline text is capped by `max_chars` (clamped to 2000..60000, default 12000) and the result reports `Truncated`, `Original-Chars`, `Returned-Chars` and `Cap`; the full text is always written under `context-reports/`.

-6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in automatic mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.
+6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in automatic or relay mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.

 ## Parallel Discovery

@@ -88,7 +88,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act
 | No `imports` edges               | ambiguous suffix or external package   | check `explain_node` on the importer; native `grep` for the source |
 | `Ambiguous 'main'`               | duplicate symbol names                 | pass the printed ID (`sym:path#name`)                              |
 | Signature tool says none         | Markdown/HTML/JSON has no declarations | read the file or query its sections                                |
-| Tool returned only a report path | `read_source_files` works that way     | automatic: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |
+| Tool returned only a report path | `read_source_files` works that way     | automatic or relay: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |

 ## Vertical Slicing Strategy

diff --git a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
index 8418460..fe1591d 100644
--- a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
@@ -22,6 +22,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.

 ## Core Protocol (Non-Negotiable)
@@ -90,7 +91,7 @@ If the Manager sends you a direct message that is NOT an XML task block (e.g., "
 1. **Intent Validation (prompt-refactor Step 0):** For any non-English input, first load the `prompt-refactor` skill via the `skill` tool before processing it. Then apply the raw-input validation below. Always scan the raw input for typos: fix every obvious typo with correct-and-log (never silent), flag nonsensical words as ambiguities, and rate clarity 1-5 (5 = intent, scope, and target files all explicit; 4 = intent clear with one minor gap fillable from context — log it as an assumption; 3 = intent identifiable but scope or target ambiguous — ask one narrowing question in English before refactoring; 2 or below = HALT and request clarification in English). The internal working language is English: if the input is non-English (any language), translate to technical English internally and proceed. **Normalize first:** the Manager often dictates via voice-to-text with mixed-language technical code-switching — strip spoken fillers, hesitations, and false starts; resolve mid-sentence backtracking by discarding retracted clauses and keeping only the final directive; restore phonetically transcribed or split technical tokens (paths, CLI flags, symbols, library names) to exact canonical English spelling in backticks using conversation and repository context; fix only what context flags, leave unsupported words untouched for the Ambiguity Halt below, and NEVER mirror Persian or any other non-English input language. **Ambiguity Halt:** If direct input from the Manager is ambiguous, fragmented, or unclear, the Hands MUST HALT immediately and ask for clarification in simple English rather than executing speculative commands. Guessing intent from unclear input is strictly forbidden.
 2. **Task File Enforcement:** You MUST ask the Manager: "This is an ad-hoc request. Should I create a new task file in `tasks/backlog/` for this, or is this a quick fix that doesn't require Kanban tracking?"
 3. **Skill Loading:** Scan the request against the Skill Auto-Loading Matrix and load the relevant skills.
-4. **Plan & Halt (draft, not substitute):** Write a brief 3-step implementation plan as a _draft for the Manager_. In `automatic` mode, call `brain_turn` under the active session for a real plan before writing code (the Hands' own 3-step plan is a labeled draft, not a substitute for a Brain plan; the Brain's plan or a discovery task must arrive before implementation, and if the Manager's words are already the plan on a single-file change with known paths, feed path + line range via `brain_turn` first). In `manual` mode, never call `brain_turn`—present the draft and saved context report path, then wait for explicit Manager/external-Brain `Approved` before writing code.
+4. **Plan & Halt (draft, not substitute):** Write a brief 3-step implementation plan as a _draft for the Manager_. In `automatic` or `relay` mode, call `brain_turn` under the active session for a real plan before writing code (the Hands' own 3-step plan is a labeled draft, not a substitute for a Brain plan; the Brain's plan or a discovery task must arrive before implementation, and if the Manager's words are already the plan on a single-file change with known paths, feed path + line range via `brain_turn` first). In `manual` mode, never call `brain_turn`—present the draft and saved context report path, then wait for explicit Manager/external-Brain `Approved` before writing code.
 5. **ZAC Enforcement:** Remind the Manager that even for ad-hoc tasks, ZAC applies—you will not commit the changes.
    After Deliver, execute the formatted prompt as live instruction under existing plan approval, Zero-Autonomous-Commit, QA, and closure gates.
 6. **Non-English Normalization (forced prompt-refactor):** Any non-English, mixed-language, voice-dictated, or raw informal Manager input — except standalone English approval literals matched by the Approval Literals Guard, which pass through unmodified — MUST first load the `prompt-refactor` skill via the `skill` tool, run its full two-pass workflow (validate, voice-normalize disfluencies/backtracking/technical tokens, typo-fix, translate to technical English, expand marking `[INFERRED]`, structure into the 5 XML blocks, Deliver), and only then execute the Deliver XML as live instruction. Never translate inline alone for non-English input, never execute before the skill passes, and NEVER think or reply in a non-English language. Clarification stays in simple English.
@@ -414,7 +415,7 @@ or

 On a standalone Hands-chat "Approved for closure" or "Close task" literal placed outside the closure XML block directly above or alongside the pasted closure XML, follow Review-approval & closure (manual courier mode): never call `brain_turn`, let closure XML Step 1 record the relayed verdicts and timestamp, run any required full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` to exit code 0, then set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`.

-## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Planning Gate (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The full workflow in Steps 1–4 binds the Hands when implementation arrives direct or on autopilot. This gate
 binds the Hands. Before writing implementation code, check one question:
@@ -551,7 +552,7 @@ When discovery finishes, extract the `Context-Paths` manifest from its report an

 All 8 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, `telegram`, and `browser`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`, `tools.browser.*` (`http://127.0.0.1:8109/mcp`, local headless Chromium UI/a11y QA via Playwright MCP; separate from `blowsh` public web research). Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).

-## Brain Bridge (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Brain Bridge (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The `brain` MCP server (one tool:
 `brain_turn`) is the ONLY automation path. No slash commands, no persona
@@ -669,8 +670,8 @@ Brain emits bare XML and never writes copy-paste relay text.
 ### Modes: manual (default) vs autopilot (locked)

 The cognitive mode is code-backed: `.opencode/cognitive-mode.json` with a
-`COGNITIVE_MODE` environment override selects `manual` (default) or
-`automatic`. In `manual` mode the bridge returns `MODE_LOCKED_MANUAL` and
+`COGNITIVE_MODE` environment override selects `manual` (default), `automatic`, or
+`relay`. In `manual` mode the bridge returns `MODE_LOCKED_MANUAL` and
 no `brain_turn` call is permitted. In `automatic` mode the bridge stays the
 single automation path. Separately, the autopilot lock is a public word
 spoken by the Manager and recorded in the task file.
@@ -682,6 +683,7 @@ spoken by the Manager and recorded in the task file.
   `COGNITIVE_MODE=automatic`. The Hands calls `brain_turn` itself, but
   questions and approvals come to you. You never ferry XML or task text.
   The platform operates exclusively via `brain_turn`.
+- **Relay (Brain ACP Chat via `brain_turn`).** Set the config `mode` to `relay` or `COGNITIVE_MODE=relay`. The Hands calls `brain_turn` (which routes through the loopback Brain ACP Chat relay with provenance-locked inbox exports) and executes validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointers.
 - **Autopilot (locked).** The Manager says "on autopilot do X" (or names
   the task plus autopilot). From that word on, the mode is LOCKED:
   announce the lock in one line, follow it to the end, and never ask
@@ -696,6 +698,17 @@ spoken by the Manager and recorded in the task file.
   one line ("Autopilot locked for …" / "Back to manual.") so both sides
   always know which mode is live. Record the lock in the task file.

+### Relay Mode Protocol (COGNITIVE_MODE=relay / mode: "relay")
+
+When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay instead of the direct provider bridge. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.
+
+- **Executing inbox handoff pointers:** On `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`, confirm the file is a regular file inside `tasks/.relay/inbox/` (never follow symlinks or paths outside the workspace), read its XML body, validate against `AGENTS.md`, and execute its phases mechanically.
+- **Follow-up ack & spin guard:** When chaining a QA or review `brain_turn` (`include_diff=True`) after executing an inbox handoff, place `Handoff-ID: <handoff_id>` on the first line of the `brain_turn` prompt. The bridge computes the staged `diff_hash`, posts the ack automatically, and halts with `RELAY_PAUSED` if three identical diffs trigger the spin guard.
+- **Fail-closed relay codes (STOP and surface verbatim):**
+  - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
+  - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
+  - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
+
 ### Saga self-sufficiency (autopilot/auto mode)

 When a Brain XML says the Manager copies, pastes, or ferries —
@@ -718,7 +731,7 @@ blocker instead of skipping it.
 The Brain has no direct file-system access — it sees only what a `brain_turn` carries. Use `custom_context` graph/AST tools first (`get_directory_tree`, `build_graph`, `query_graph`, `explain_node`, `shortest_path`, `god_nodes`, `extract_signatures`, `read_source_files`) for structural discovery and cross-file context. Reserve native `read`, `grep`, and `glob` for exact literal matches, small single-file slices, or stale-graph fallbacks, then feed the needed code ranges into the next turn as `[fed-context]`. The five-file context bundle attaches automatically.
 **Mirror of the Discovery-fed grounding rule:** paste the ranges verbatim (capped) and/or pass the same paths via `context_paths` — a prose-only `[fed-context]` is a protocol violation that predicts a second `missing_context`.

-## Context Map Before Brain Calls (mandatory) (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Context Map Before Brain Calls (mandatory) (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The Brain sees only what a `brain_turn` carries. A call that asks for a plan, an implementation XML, or a verdict without a map of the codebase makes the Brain guess a path, and a guessed path costs a round trip. Produce the map and attach it before every such call.

diff --git a/harnesses/cognitive-lead-gemini/skills/governance/templates/audit.md b/harnesses/cognitive-lead-gemini/skills/governance/templates/audit.md
index eb6ad59..2b40593 100644
--- a/harnesses/cognitive-lead-gemini/skills/governance/templates/audit.md
+++ b/harnesses/cognitive-lead-gemini/skills/governance/templates/audit.md
@@ -9,7 +9,7 @@
 - **Absent-File Policy**: If optional architectural files (`DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`) do NOT exist in `[PROJECT_ROOT]`, SKIP them gracefully with an explicit note. DO NOT HALT. DO NOT HALLUCINATE their contents. DO NOT scaffold or create them unless explicitly instructed.
 - **OpenCode Isolation**: You are STRICTLY FORBIDDEN from creating `.opencode/` scaffolding inside third-party projects. Only inspect `.opencode/` if `[PROJECT_ROOT]/.opencode/` ALREADY exists OR if the user passes `with_opencode: true`.
 - **Session-Compact Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/smart-compact.jsonc` is deliberate, agent-managed configuration for the context-compaction plugin. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about compaction settings.
-- **Cognitive Mode Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/cognitive-mode.json` is deliberate agent configuration for the code-backed manual/automatic switch. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about mode settings.
+- **Cognitive Mode Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/cognitive-mode.json` is deliberate agent configuration for the code-backed manual/automatic/relay switch. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about mode settings.

 ## Target Audit Criteria

@@ -21,7 +21,7 @@ The `AGENTS.md` file MUST explicitly contain the following operational constrain
 - **Decentralized Task Management**: Agents MUST strictly use decentralized, individual task files in the Kanban directories (`tasks/backlog`, `tasks/in-progress`, `tasks/qa`, `tasks/completed`, `tasks/archive`) as their single source of truth.
 - **No Monolithic State**: Agents are strictly forbidden from creating `TODO.md` or `STATE.md`.
 - **Zero-Autonomous-Commit**: Agents MUST be strictly forbidden from executing Git commands autonomously; they may only run Git commands when explicitly instructed by the Orchestrator. **Exception:** `git mv` is permitted for moving task files between Kanban directories (`backlog`, `in-progress`, `qa`, `completed`, `archive`).
-- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
+- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic or relay mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
 - **UI/UX Enforcement**: Any UI/UX changes MUST enforce the guidelines defined in the project's `DESIGN.md`.
 - **Task-Generator Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load the `kanban-lifecycle` skill before creating new task files.
 - **Project Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load every available skill matching the project's tech stack before task implementation.
@@ -33,7 +33,7 @@ The `AGENTS.md` file MUST explicitly contain the following operational constrain
 - **Edit Tool Discipline**: `AGENTS.md` MUST forbid all scripted file edits — agents may use ONLY native file-editing tools for creating or modifying files (python, shell, heredoc, and `sed -i` are banned for edits; shell stays read-only for file content — e.g. grep, cat, diff, ls, git status). A non-unique anchor must fail loudly, never be forced. `docs/conventions.md` MUST contain a matching `## Edit Tool Discipline` section.
 - **Gatekeeper Validation (Halt Protocol)**: Agents MUST be instructed to evaluate tasks against project rules and HALT with a warning if the Orchestrator provides non-compliant instructions.
 - **Context Bootstrapping**: `AGENTS.md` MUST explicitly instruct the Hands: "At the start of every task, you MUST call `search_memory` or `list_namespaces` to load any hidden project quirks relevant to your domain before implementing."
-- **Context Map Before Brain Calls**: When automatic mode is active, `AGENTS.md` MUST explicitly instruct the Hands: "Before any `brain_turn` carrying a planning or verdict request, load `code-search` and produce a verified `context_paths` manifest (`build_graph`/`god_nodes`/`query_graph`, capped directory tree at depth 3+ via `get_directory_tree`/`create_tree_report`, and extracted signatures via `extract_signatures`). Record one `Context-Map:` line beside the mode line. Never pass a bare label, directory, or wildcard in `context_paths`." In manual mode the Hands records the same paths in a saved context report and hands the path to the Manager instead; no `brain_turn` audit line applies.
+- **Context Map Before Brain Calls**: When automatic or relay mode is active, `AGENTS.md` MUST explicitly instruct the Hands: "Before any `brain_turn` carrying a planning or verdict request, load `code-search` and produce a verified `context_paths` manifest (`build_graph`/`god_nodes`/`query_graph`, capped directory tree at depth 3+ via `get_directory_tree`/`create_tree_report`, and extracted signatures via `extract_signatures`). Record one `Context-Map:` line beside the mode line. Never pass a bare label, directory, or wildcard in `context_paths`." In manual mode the Hands records the same paths in a saved context report and hands the path to the Manager instead; no `brain_turn` audit line applies.
 - **Buffer Isolation**: The shared validation phase MUST include a buffer-flush directive requiring Hands to treat every task as contextually independent, preventing cross-task context leakage. When the project uses session-keyed conversation threads, the rules MUST note that flushing covers working execution assumptions only — the conversation thread persists across tasks under the active session ID until sprint completion.
 - **Defensive Shell Protocol (DSP)**: `AGENTS.md` MUST include a guardrail forbidding bash scripts without `set -euo pipefail` and banning `2>/dev/null` on data commands. `docs/conventions.md` MUST contain a `## Defensive Shell Protocol (DSP)` section.
 - **Universal Financial Ledger Standard**: `AGENTS.md` MUST include a guardrail requiring snapshot-on-write for financial mutations and `$ifNull` precedence for monetary aggregations. `docs/conventions.md` MUST contain a `## Universal Financial Ledger Standard` section.
@@ -376,7 +376,7 @@ When finishing an implementation task, execute these steps in order:
 1. Update `CHANGELOG.md` with the task's changes.
 2. Record reasoning and verification evidence in the active task file.
 3. Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`. This tool atomically moves the task to `tasks/qa/`, synchronizes its `**File:**` header, stages modified files, and injects the diff. Do not move the task separately or manually edit its header.
-4. When automatic mode is active, notify the Manager that the task is in QA and the Hands will chain QA/review through `brain_turn`. Never ask the Manager to copy, paste, or relay task contents. In manual mode, deliver the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain.
+4. When automatic or relay mode is active, notify the Manager that the task is in QA and the Hands will chain QA/review through `brain_turn`. Never ask the Manager to copy, paste, or relay task contents. In manual mode, deliver the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain.
 5. Do not commit or close the task until the Manager gives the explicit closure approval phrase. Discovery tasks remain in their current lane.
 ```

@@ -403,7 +403,7 @@ Additionally, the `docs/conventions.md` file MUST exist and contain:
 - **Decentralized Task Management**: Agents MUST strictly use decentralized, individual task files in the `tasks/` directory as their single source of truth.
 - **No Monolithic State**: Agents are strictly forbidden from creating `TODO.md` or `STATE.md`.
 - **Zero-Autonomous-Commit**: Agents MUST be strictly forbidden from executing Git commands autonomously; they may only run Git commands when explicitly instructed by the Orchestrator. **Exception:** `git mv` is permitted for moving task files between Kanban directories (`backlog`, `in-progress`, `qa`, `completed`, `archive`).
-- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
+- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic or relay mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
 - **UI/UX Enforcement**: Any UI/UX changes MUST enforce the guidelines defined in the project's `DESIGN.md`.
 - **Task-Generator Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load the `kanban-lifecycle` skill before creating new task files.
 - **Project Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load every available skill matching the project's tech stack before task implementation.
diff --git a/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/SKILL.md b/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/SKILL.md
index bc1e84c..d526600 100644
--- a/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/SKILL.md
+++ b/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/SKILL.md
@@ -13,7 +13,7 @@ Meta skill combining **task-generator** + **task-lint** + **bundle-tasks** + **a

 - **ZAC:** Staging via `custom_context_stage_and_inject_diff` only; closure on exact “Approved for closure” / “Close task”.
 - **Task template:** unified canonical with `## Goal`, `## Local TODOs`, `## Acceptance Criteria`, `## Verification Evidence` (rtk test), `## Definition of Done`, `## Risk & Rollback`, `<!-- BEGIN_GIT_DIFF -->` markers. `**Source:**`/`**Type:**` required; `**Type:**` is one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Conventional Commit shorthands `feat` and `fix` are not task types — use `feature` and `bug`. `Meta: true` + `Supersedes` for METAs.
-- **IDs:** `NEXT_ID` via `find tasks/ -type f -name "*.md" | grep -Eo '^[0-9]+' | sort -n | tail -1 +1` across ALL lanes (archive reuses consumed IDs → active duplicates fail). Collision check (`ls tasks/backlog/${NEXT_ID}-*.md`) is a hard stop.
+- **IDs:** `NEXT_ID` via `find tasks/ -type f -name "*.md" -exec basename {} \; | grep -Eo '^[0-9]+' | sort -n | tail -1 | awk '{print $1+1}'` across ALL lanes (archive reuses consumed IDs → active duplicates fail). Collision check (`ls tasks/backlog/${NEXT_ID}-*.md`) is a hard stop.
 - **Planner headers:** Populate `**Estimate:**`, `**Deadline:**`, `**Depends on:**`, and `**Milestone:**` via Planner MCP `schedule_tasks` when available—never hand-edit malformed dependency/capacity lines.
 - **Bundle:** cap 6, LOC >400 warn, verbatim preservation, `git mv` to `tasks/archive/` only — never purge until META is `completed`.
 - **Archive:** `tasks/completed/` → dense `docs/history/milestone-X-summary.md`; stale-memory audit (flag only, never delete without Manager approval).
diff --git a/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/templates/01-generate.md b/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/templates/01-generate.md
index 400a8ad..f644e06 100644
--- a/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/templates/01-generate.md
+++ b/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/templates/01-generate.md
@@ -225,7 +225,7 @@ _(Git diff will be automatically injected here by the MCP tool. Do not edit this
 <!-- END_GIT_DIFF -->
 ```

-5. **Halt and Handover:** DO NOT execute the task. Check `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In manual mode, keep the task in `tasks/backlog/` and return the task file path to the Manager for external Brain planning. In automatic mode, invoke `brain_turn` directly under the active session thread with the generated task ID and task-file context; the Manager must not copy, paste, or relay task contents. Continue only through the normal planning and approval gates.
+5. **Halt and Handover:** DO NOT execute the task. Check `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In manual mode, keep the task in `tasks/backlog/` and return the task file path to the Manager for external Brain planning. In automatic or relay mode, invoke `brain_turn` directly under the active session thread with the generated task ID and task-file context; the Manager must not copy, paste, or relay task contents. Continue only through the normal planning and approval gates.

 ## Bundle Workflow (Meta-Tasks, Pure MCP)

diff --git a/harnesses/cognitive-lead-grok/agents/cognitive-discovery.md b/harnesses/cognitive-lead-grok/agents/cognitive-discovery.md
index 219da61..8f2efc7 100644
--- a/harnesses/cognitive-lead-grok/agents/cognitive-discovery.md
+++ b/harnesses/cognitive-lead-grok/agents/cognitive-discovery.md
@@ -42,7 +42,7 @@ Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` environme
 - Every claim names a path, and a line range when it matters. Compress findings to concise `#Lstart-end` ranges and exact symbol names; never dump full files.
 - Missing files, empty directories, and broken references are stated plainly, never filled in.
 - In `manual` mode you return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` with no manifest and no verbose prose. Call no Brain turn from this agent in either mode.
-- In `automatic` mode the manifest feeds `brain_turn(context_paths=[...])`. End with that manifest. The tree report path goes first, then the file paths:
+- In `automatic` or `relay` mode the manifest feeds `brain_turn(context_paths=[...])`. End with that manifest. The tree report path goes first, then the file paths:

   ```markdown
   ### Context Manifest
diff --git a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
index 92feebe..597c3d0 100644
--- a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
@@ -23,6 +23,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.

 ## Core Protocol (Non-Negotiable)
@@ -91,7 +92,7 @@ If the Manager sends you a direct message that is NOT an XML task block (e.g., "
 1. **Intent Validation (prompt-refactor Step 0):** For any non-English input, first load the `prompt-refactor` skill via the `skill` tool before processing it. Then apply the raw-input validation below. Always scan the raw input for typos: fix every obvious typo with correct-and-log (never silent), flag nonsensical words as ambiguities, and rate clarity 1-5 (5 = intent, scope, and target files all explicit; 4 = intent clear with one minor gap fillable from context — log it as an assumption; 3 = intent identifiable but scope or target ambiguous — ask one narrowing question in English before refactoring; 2 or below = HALT and request clarification in English). The internal working language is English: if the input is non-English (any language), translate to technical English internally and proceed. **Normalize first:** the Manager often dictates via voice-to-text with mixed-language technical code-switching — strip spoken fillers, hesitations, and false starts; resolve mid-sentence backtracking by discarding retracted clauses and keeping only the final directive; restore phonetically transcribed or split technical tokens (paths, CLI flags, symbols, library names) to exact canonical English spelling in backticks using conversation and repository context; fix only what context flags, leave unsupported words untouched for the Ambiguity Halt below, and NEVER mirror Persian or any other non-English input language. **Ambiguity Halt:** If direct input from the Manager is ambiguous, fragmented, or unclear, the Hands MUST HALT immediately and ask for clarification in simple English rather than executing speculative commands. Guessing intent from unclear input is strictly forbidden.
 2. **Task File Enforcement:** You MUST ask the Manager: "This is an ad-hoc request. Should I create a new task file in `tasks/backlog/` for this, or is this a quick fix that doesn't require Kanban tracking?"
 3. **Skill Loading:** Scan the request against the Skill Auto-Loading Matrix and load the relevant skills.
-4. **Plan & Halt (draft, not substitute):** Write a brief 3-step implementation plan as a _draft for the Manager_. In `automatic` mode, call `brain_turn` under the active session for a real plan before writing code (the Hands' own 3-step plan is a labeled draft, not a substitute for a Brain plan; the Brain's plan or a discovery task must arrive before implementation, and if the Manager's words are already the plan on a single-file change with known paths, feed path + line range via `brain_turn` first). In `manual` mode, never call `brain_turn`—present the draft and saved context report path, then wait for explicit Manager/external-Brain `Approved` before writing code.
+4. **Plan & Halt (draft, not substitute):** Write a brief 3-step implementation plan as a _draft for the Manager_. In `automatic` or `relay` mode, call `brain_turn` under the active session for a real plan before writing code (the Hands' own 3-step plan is a labeled draft, not a substitute for a Brain plan; the Brain's plan or a discovery task must arrive before implementation, and if the Manager's words are already the plan on a single-file change with known paths, feed path + line range via `brain_turn` first). In `manual` mode, never call `brain_turn`—present the draft and saved context report path, then wait for explicit Manager/external-Brain `Approved` before writing code.
 5. **ZAC Enforcement:** Remind the Manager that even for ad-hoc tasks, ZAC applies—you will not commit the changes.
    After Deliver, execute the formatted prompt as live instruction under existing plan approval, Zero-Autonomous-Commit, QA, and closure gates.
 6. **Non-English Normalization (forced prompt-refactor):** Any non-English, mixed-language, voice-dictated, or raw informal Manager input — except standalone English approval literals matched by the Approval Literals Guard, which pass through unmodified — MUST first load the `prompt-refactor` skill via the `skill` tool, run its full two-pass workflow (validate, voice-normalize disfluencies/backtracking/technical tokens, typo-fix, translate to technical English, expand marking `[INFERRED]`, structure into the 5 XML blocks, Deliver), and only then execute the Deliver XML as live instruction. Never translate inline alone for non-English input, never execute before the skill passes, and NEVER think or reply in a non-English language. Clarification stays in simple English.
@@ -415,7 +416,7 @@ or

 On a standalone Hands-chat "Approved for closure" or "Close task" literal placed outside the closure XML block directly above or alongside the pasted closure XML, follow Review-approval & closure (manual courier mode): never call `brain_turn`, let closure XML Step 1 record the relayed verdicts and timestamp, run any required full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` to exit code 0, then set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`.

-## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Planning Gate (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The full workflow in Steps 1–4 binds the Hands when implementation arrives direct or on autopilot. This gate
 binds the Hands. Before writing implementation code, check one question:
@@ -552,7 +553,7 @@ When discovery finishes, extract the `Context-Paths` manifest from its report an

 All 8 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, `telegram`, and `browser`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`, `tools.browser.*` (`http://127.0.0.1:8109/mcp`, local headless Chromium UI/a11y QA via Playwright MCP; separate from `blowsh` public web research). Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).

-## Brain Bridge (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Brain Bridge (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The `brain` MCP server (one tool:
 `brain_turn`) is the ONLY automation path. No slash commands, no persona
@@ -670,8 +671,8 @@ Brain emits bare XML and never writes copy-paste relay text.
 ### Modes: manual (default) vs autopilot (locked)

 The cognitive mode is code-backed: `.opencode/cognitive-mode.json` with a
-`COGNITIVE_MODE` environment override selects `manual` (default) or
-`automatic`. In `manual` mode the bridge returns `MODE_LOCKED_MANUAL` and
+`COGNITIVE_MODE` environment override selects `manual` (default), `automatic`, or
+`relay`. In `manual` mode the bridge returns `MODE_LOCKED_MANUAL` and
 no `brain_turn` call is permitted. In `automatic` mode the bridge stays the
 single automation path. Separately, the autopilot lock is a public word
 spoken by the Manager and recorded in the task file.
@@ -683,6 +684,7 @@ spoken by the Manager and recorded in the task file.
   `COGNITIVE_MODE=automatic`. The Hands calls `brain_turn` itself, but
   questions and approvals come to you. You never ferry XML or task text.
   The platform operates exclusively via `brain_turn`.
+- **Relay (Brain ACP Chat via `brain_turn`).** Set the config `mode` to `relay` or `COGNITIVE_MODE=relay`. The Hands calls `brain_turn` (which routes through the loopback Brain ACP Chat relay with provenance-locked inbox exports) and executes validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointers.
 - **Autopilot (locked).** The Manager says "on autopilot do X" (or names
   the task plus autopilot). From that word on, the mode is LOCKED:
   announce the lock in one line, follow it to the end, and never ask
@@ -697,6 +699,17 @@ spoken by the Manager and recorded in the task file.
   one line ("Autopilot locked for …" / "Back to manual.") so both sides
   always know which mode is live. Record the lock in the task file.

+### Relay Mode Protocol (COGNITIVE_MODE=relay / mode: "relay")
+
+When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay instead of the direct provider bridge. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.
+
+- **Executing inbox handoff pointers:** On `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`, confirm the file is a regular file inside `tasks/.relay/inbox/` (never follow symlinks or paths outside the workspace), read its XML body, validate against `AGENTS.md`, and execute its phases mechanically.
+- **Follow-up ack & spin guard:** When chaining a QA or review `brain_turn` (`include_diff=True`) after executing an inbox handoff, place `Handoff-ID: <handoff_id>` on the first line of the `brain_turn` prompt. The bridge computes the staged `diff_hash`, posts the ack automatically, and halts with `RELAY_PAUSED` if three identical diffs trigger the spin guard.
+- **Fail-closed relay codes (STOP and surface verbatim):**
+  - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
+  - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
+  - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
+
 ### Saga self-sufficiency (autopilot/auto mode)

 When a Brain XML says the Manager copies, pastes, or ferries —
@@ -719,7 +732,7 @@ blocker instead of skipping it.
 The Brain has no direct file-system access — it sees only what a `brain_turn` carries. Use `custom_context` graph/AST tools first (`get_directory_tree`, `build_graph`, `query_graph`, `explain_node`, `shortest_path`, `god_nodes`, `extract_signatures`, `read_source_files`) for structural discovery and cross-file context. Reserve native `read`, `grep`, and `glob` for exact literal matches, small single-file slices, or stale-graph fallbacks, then feed the needed code ranges into the next turn as `[fed-context]`. The five-file context bundle attaches automatically.
 **Mirror of the Discovery-fed grounding rule:** paste the ranges verbatim (capped) and/or pass the same paths via `context_paths` — a prose-only `[fed-context]` is a protocol violation that predicts a second `missing_context`.

-## Context Map Before Brain Calls (mandatory) (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Context Map Before Brain Calls (mandatory) (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The Brain sees only what a `brain_turn` carries. A call that asks for a plan, an implementation XML, or a verdict without a map of the codebase makes the Brain guess a path, and a guessed path costs a round trip. Produce the map and attach it before every such call.

diff --git a/harnesses/cognitive-lead-grok/skills/brain-orchestration/SKILL.md b/harnesses/cognitive-lead-grok/skills/brain-orchestration/SKILL.md
index f67e8da..917ca4b 100644
--- a/harnesses/cognitive-lead-grok/skills/brain-orchestration/SKILL.md
+++ b/harnesses/cognitive-lead-grok/skills/brain-orchestration/SKILL.md
@@ -30,7 +30,7 @@ The 9-step production line: discovery, optional brainstorm (required only when c

 ## Modes and Approvals

-The platform selects `manual` (default, external courier) vs `automatic` (MCP bridge) from a code-backed project mode setting; an environment override wins. Manual mode returns fenced XML and a saved report path for the Manager to relay; automatic mode runs `brain_turn` with bare XML, Context-Map, and Seat Check. `MODE_LOCKED_MANUAL` means `brain_turn` made no Brain call because `manual` is active. External courier mode and autopilot are independent axes.
+The platform selects one of three code-backed cognitive modes from a project mode setting; an environment override wins. `manual` (default) is the external courier: fenced XML and a saved report path for the Manager to relay. `automatic` runs `brain_turn` through the direct MCP bridge with bare XML, Context-Map, and Seat Check. `relay` runs the same `brain_turn` tool through the loopback Brain ACP Chat relay, which exports provenance-locked inbox pointers and records a `Handoff-ID:` ack plus diff-hash spin guard. Cognitive mode is separate from chat delivery posture (`manual | assisted | auto`). `MODE_LOCKED_MANUAL` means `brain_turn` made no Brain call because `manual` is active. `RELAY_APPROVAL_REQUIRED` and `HUMAN_GATE_REQUIRED` mean executable XML was withheld pending Manager approval. `RELAY_PAUSED` means the relay session is paused and the Hands must stop. External courier mode and autopilot are independent axes.

 Manual mode: supervised approvals, the Manager gates each handoff. Autopilot: one plan-approval pause, then chained turns; only Relay questions and hard blockers interrupt. Approval phrases match as English literals only; blanket acknowledgements never count. Approval and closure questions ride the question tool; a required tool reported unavailable pauses with the relay block.

diff --git a/harnesses/cognitive-lead-grok/skills/code-search/SKILL.md b/harnesses/cognitive-lead-grok/skills/code-search/SKILL.md
index fbc4656..42b96ba 100644
--- a/harnesses/cognitive-lead-grok/skills/code-search/SKILL.md
+++ b/harnesses/cognitive-lead-grok/skills/code-search/SKILL.md
@@ -5,7 +5,7 @@ description: Mandatory workflow for exploring the codebase and gathering context

 # Code Search & Discovery Strategy

-You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In automatic mode you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.
+You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In automatic or relay mode you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.

 **CRITICAL GUARDRAIL:** You MUST NOT read, analyze, or process generated report files (`context-reports/*.md`) yourself. Inline tool output — graph query results, signature text, tree output — is yours to use; the files those tools write are hand-off artifacts only.

@@ -31,7 +31,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act

 5. **Extract signatures only for structural breadth.** `custom_context_extract_signatures({ file_path, project_root?, max_chars?, path? })` on a file or directory. `file_path` is canonical; `path` is a backward-compatible alias and two distinct values are a conflict error. The inline text is capped by `max_chars` (clamped to 2000..60000, default 12000) and the result reports `Truncated`, `Original-Chars`, `Returned-Chars` and `Cap`; the full text is always written under `context-reports/`.

-6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in automatic mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.
+6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in automatic or relay mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.

 ## Parallel Discovery

@@ -88,7 +88,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act
 | No `imports` edges               | ambiguous suffix or external package   | check `explain_node` on the importer; native `grep` for the source |
 | `Ambiguous 'main'`               | duplicate symbol names                 | pass the printed ID (`sym:path#name`)                              |
 | Signature tool says none         | Markdown/HTML/JSON has no declarations | read the file or query its sections                                |
-| Tool returned only a report path | `read_source_files` works that way     | automatic: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |
+| Tool returned only a report path | `read_source_files` works that way     | automatic or relay: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |

 ## Vertical Slicing Strategy

diff --git a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
index 09626ab..1f048ce 100644
--- a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
@@ -22,6 +22,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.

 ## Core Protocol (Non-Negotiable)
@@ -90,7 +91,7 @@ If the Manager sends you a direct message that is NOT an XML task block (e.g., "
 1. **Intent Validation (prompt-refactor Step 0):** For any non-English input, first load the `prompt-refactor` skill via the `skill` tool before processing it. Then apply the raw-input validation below. Always scan the raw input for typos: fix every obvious typo with correct-and-log (never silent), flag nonsensical words as ambiguities, and rate clarity 1-5 (5 = intent, scope, and target files all explicit; 4 = intent clear with one minor gap fillable from context — log it as an assumption; 3 = intent identifiable but scope or target ambiguous — ask one narrowing question in English before refactoring; 2 or below = HALT and request clarification in English). The internal working language is English: if the input is non-English (any language), translate to technical English internally and proceed. **Normalize first:** the Manager often dictates via voice-to-text with mixed-language technical code-switching — strip spoken fillers, hesitations, and false starts; resolve mid-sentence backtracking by discarding retracted clauses and keeping only the final directive; restore phonetically transcribed or split technical tokens (paths, CLI flags, symbols, library names) to exact canonical English spelling in backticks using conversation and repository context; fix only what context flags, leave unsupported words untouched for the Ambiguity Halt below, and NEVER mirror Persian or any other non-English input language. **Ambiguity Halt:** If direct input from the Manager is ambiguous, fragmented, or unclear, the Hands MUST HALT immediately and ask for clarification in simple English rather than executing speculative commands. Guessing intent from unclear input is strictly forbidden.
 2. **Task File Enforcement:** You MUST ask the Manager: "This is an ad-hoc request. Should I create a new task file in `tasks/backlog/` for this, or is this a quick fix that doesn't require Kanban tracking?"
 3. **Skill Loading:** Scan the request against the Skill Auto-Loading Matrix and load the relevant skills.
-4. **Plan & Halt (draft, not substitute):** Write a brief 3-step implementation plan as a _draft for the Manager_. In `automatic` mode, call `brain_turn` under the active session for a real plan before writing code (the Hands' own 3-step plan is a labeled draft, not a substitute for a Brain plan; the Brain's plan or a discovery task must arrive before implementation, and if the Manager's words are already the plan on a single-file change with known paths, feed path + line range via `brain_turn` first). In `manual` mode, never call `brain_turn`—present the draft and saved context report path, then wait for explicit Manager/external-Brain `Approved` before writing code.
+4. **Plan & Halt (draft, not substitute):** Write a brief 3-step implementation plan as a _draft for the Manager_. In `automatic` or `relay` mode, call `brain_turn` under the active session for a real plan before writing code (the Hands' own 3-step plan is a labeled draft, not a substitute for a Brain plan; the Brain's plan or a discovery task must arrive before implementation, and if the Manager's words are already the plan on a single-file change with known paths, feed path + line range via `brain_turn` first). In `manual` mode, never call `brain_turn`—present the draft and saved context report path, then wait for explicit Manager/external-Brain `Approved` before writing code.
 5. **ZAC Enforcement:** Remind the Manager that even for ad-hoc tasks, ZAC applies—you will not commit the changes.
    After Deliver, execute the formatted prompt as live instruction under existing plan approval, Zero-Autonomous-Commit, QA, and closure gates.
 6. **Non-English Normalization (forced prompt-refactor):** Any non-English, mixed-language, voice-dictated, or raw informal Manager input — except standalone English approval literals matched by the Approval Literals Guard, which pass through unmodified — MUST first load the `prompt-refactor` skill via the `skill` tool, run its full two-pass workflow (validate, voice-normalize disfluencies/backtracking/technical tokens, typo-fix, translate to technical English, expand marking `[INFERRED]`, structure into the 5 XML blocks, Deliver), and only then execute the Deliver XML as live instruction. Never translate inline alone for non-English input, never execute before the skill passes, and NEVER think or reply in a non-English language. Clarification stays in simple English.
@@ -414,7 +415,7 @@ or

 On a standalone Hands-chat "Approved for closure" or "Close task" literal placed outside the closure XML block directly above or alongside the pasted closure XML, follow Review-approval & closure (manual courier mode): never call `brain_turn`, let closure XML Step 1 record the relayed verdicts and timestamp, run any required full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` to exit code 0, then set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`.

-## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Planning Gate (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The full workflow in Steps 1–4 binds the Hands when implementation arrives direct or on autopilot. This gate
 binds the Hands. Before writing implementation code, check one question:
@@ -551,7 +552,7 @@ When discovery finishes, extract the `Context-Paths` manifest from its report an

 All 8 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, `telegram`, and `browser`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`, `tools.browser.*` (`http://127.0.0.1:8109/mcp`, local headless Chromium UI/a11y QA via Playwright MCP; separate from `blowsh` public web research). Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).

-## Brain Bridge (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Brain Bridge (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The `brain` MCP server (one tool:
 `brain_turn`) is the ONLY automation path. No slash commands, no persona
@@ -669,8 +670,8 @@ Brain emits bare XML and never writes copy-paste relay text.
 ### Modes: manual (default) vs autopilot (locked)

 The cognitive mode is code-backed: `.opencode/cognitive-mode.json` with a
-`COGNITIVE_MODE` environment override selects `manual` (default) or
-`automatic`. In `manual` mode the bridge returns `MODE_LOCKED_MANUAL` and
+`COGNITIVE_MODE` environment override selects `manual` (default), `automatic`, or
+`relay`. In `manual` mode the bridge returns `MODE_LOCKED_MANUAL` and
 no `brain_turn` call is permitted. In `automatic` mode the bridge stays the
 single automation path. Separately, the autopilot lock is a public word
 spoken by the Manager and recorded in the task file.
@@ -682,6 +683,7 @@ spoken by the Manager and recorded in the task file.
   `COGNITIVE_MODE=automatic`. The Hands calls `brain_turn` itself, but
   questions and approvals come to you. You never ferry XML or task text.
   The platform operates exclusively via `brain_turn`.
+- **Relay (Brain ACP Chat via `brain_turn`).** Set the config `mode` to `relay` or `COGNITIVE_MODE=relay`. The Hands calls `brain_turn` (which routes through the loopback Brain ACP Chat relay with provenance-locked inbox exports) and executes validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointers.
 - **Autopilot (locked).** The Manager says "on autopilot do X" (or names
   the task plus autopilot). From that word on, the mode is LOCKED:
   announce the lock in one line, follow it to the end, and never ask
@@ -696,6 +698,17 @@ spoken by the Manager and recorded in the task file.
   one line ("Autopilot locked for …" / "Back to manual.") so both sides
   always know which mode is live. Record the lock in the task file.

+### Relay Mode Protocol (COGNITIVE_MODE=relay / mode: "relay")
+
+When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay instead of the direct provider bridge. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.
+
+- **Executing inbox handoff pointers:** On `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`, confirm the file is a regular file inside `tasks/.relay/inbox/` (never follow symlinks or paths outside the workspace), read its XML body, validate against `AGENTS.md`, and execute its phases mechanically.
+- **Follow-up ack & spin guard:** When chaining a QA or review `brain_turn` (`include_diff=True`) after executing an inbox handoff, place `Handoff-ID: <handoff_id>` on the first line of the `brain_turn` prompt. The bridge computes the staged `diff_hash`, posts the ack automatically, and halts with `RELAY_PAUSED` if three identical diffs trigger the spin guard.
+- **Fail-closed relay codes (STOP and surface verbatim):**
+  - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
+  - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
+  - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
+
 ### Saga self-sufficiency (autopilot/auto mode)

 When a Brain XML says the Manager copies, pastes, or ferries —
@@ -718,7 +731,7 @@ blocker instead of skipping it.
 The Brain has no direct file-system access — it sees only what a `brain_turn` carries. Use `custom_context` graph/AST tools first (`get_directory_tree`, `build_graph`, `query_graph`, `explain_node`, `shortest_path`, `god_nodes`, `extract_signatures`, `read_source_files`) for structural discovery and cross-file context. Reserve native `read`, `grep`, and `glob` for exact literal matches, small single-file slices, or stale-graph fallbacks, then feed the needed code ranges into the next turn as `[fed-context]`. The five-file context bundle attaches automatically.
 **Mirror of the Discovery-fed grounding rule:** paste the ranges verbatim (capped) and/or pass the same paths via `context_paths` — a prose-only `[fed-context]` is a protocol violation that predicts a second `missing_context`.

-## Context Map Before Brain Calls (mandatory) (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Context Map Before Brain Calls (mandatory) (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The Brain sees only what a `brain_turn` carries. A call that asks for a plan, an implementation XML, or a verdict without a map of the codebase makes the Brain guess a path, and a guessed path costs a round trip. Produce the map and attach it before every such call.

diff --git a/harnesses/cognitive-lead-grok/skills/governance/templates/audit.md b/harnesses/cognitive-lead-grok/skills/governance/templates/audit.md
index eb6ad59..2b40593 100644
--- a/harnesses/cognitive-lead-grok/skills/governance/templates/audit.md
+++ b/harnesses/cognitive-lead-grok/skills/governance/templates/audit.md
@@ -9,7 +9,7 @@
 - **Absent-File Policy**: If optional architectural files (`DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`) do NOT exist in `[PROJECT_ROOT]`, SKIP them gracefully with an explicit note. DO NOT HALT. DO NOT HALLUCINATE their contents. DO NOT scaffold or create them unless explicitly instructed.
 - **OpenCode Isolation**: You are STRICTLY FORBIDDEN from creating `.opencode/` scaffolding inside third-party projects. Only inspect `.opencode/` if `[PROJECT_ROOT]/.opencode/` ALREADY exists OR if the user passes `with_opencode: true`.
 - **Session-Compact Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/smart-compact.jsonc` is deliberate, agent-managed configuration for the context-compaction plugin. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about compaction settings.
-- **Cognitive Mode Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/cognitive-mode.json` is deliberate agent configuration for the code-backed manual/automatic switch. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about mode settings.
+- **Cognitive Mode Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/cognitive-mode.json` is deliberate agent configuration for the code-backed manual/automatic/relay switch. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about mode settings.

 ## Target Audit Criteria

@@ -21,7 +21,7 @@ The `AGENTS.md` file MUST explicitly contain the following operational constrain
 - **Decentralized Task Management**: Agents MUST strictly use decentralized, individual task files in the Kanban directories (`tasks/backlog`, `tasks/in-progress`, `tasks/qa`, `tasks/completed`, `tasks/archive`) as their single source of truth.
 - **No Monolithic State**: Agents are strictly forbidden from creating `TODO.md` or `STATE.md`.
 - **Zero-Autonomous-Commit**: Agents MUST be strictly forbidden from executing Git commands autonomously; they may only run Git commands when explicitly instructed by the Orchestrator. **Exception:** `git mv` is permitted for moving task files between Kanban directories (`backlog`, `in-progress`, `qa`, `completed`, `archive`).
-- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
+- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic or relay mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
 - **UI/UX Enforcement**: Any UI/UX changes MUST enforce the guidelines defined in the project's `DESIGN.md`.
 - **Task-Generator Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load the `kanban-lifecycle` skill before creating new task files.
 - **Project Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load every available skill matching the project's tech stack before task implementation.
@@ -33,7 +33,7 @@ The `AGENTS.md` file MUST explicitly contain the following operational constrain
 - **Edit Tool Discipline**: `AGENTS.md` MUST forbid all scripted file edits — agents may use ONLY native file-editing tools for creating or modifying files (python, shell, heredoc, and `sed -i` are banned for edits; shell stays read-only for file content — e.g. grep, cat, diff, ls, git status). A non-unique anchor must fail loudly, never be forced. `docs/conventions.md` MUST contain a matching `## Edit Tool Discipline` section.
 - **Gatekeeper Validation (Halt Protocol)**: Agents MUST be instructed to evaluate tasks against project rules and HALT with a warning if the Orchestrator provides non-compliant instructions.
 - **Context Bootstrapping**: `AGENTS.md` MUST explicitly instruct the Hands: "At the start of every task, you MUST call `search_memory` or `list_namespaces` to load any hidden project quirks relevant to your domain before implementing."
-- **Context Map Before Brain Calls**: When automatic mode is active, `AGENTS.md` MUST explicitly instruct the Hands: "Before any `brain_turn` carrying a planning or verdict request, load `code-search` and produce a verified `context_paths` manifest (`build_graph`/`god_nodes`/`query_graph`, capped directory tree at depth 3+ via `get_directory_tree`/`create_tree_report`, and extracted signatures via `extract_signatures`). Record one `Context-Map:` line beside the mode line. Never pass a bare label, directory, or wildcard in `context_paths`." In manual mode the Hands records the same paths in a saved context report and hands the path to the Manager instead; no `brain_turn` audit line applies.
+- **Context Map Before Brain Calls**: When automatic or relay mode is active, `AGENTS.md` MUST explicitly instruct the Hands: "Before any `brain_turn` carrying a planning or verdict request, load `code-search` and produce a verified `context_paths` manifest (`build_graph`/`god_nodes`/`query_graph`, capped directory tree at depth 3+ via `get_directory_tree`/`create_tree_report`, and extracted signatures via `extract_signatures`). Record one `Context-Map:` line beside the mode line. Never pass a bare label, directory, or wildcard in `context_paths`." In manual mode the Hands records the same paths in a saved context report and hands the path to the Manager instead; no `brain_turn` audit line applies.
 - **Buffer Isolation**: The shared validation phase MUST include a buffer-flush directive requiring Hands to treat every task as contextually independent, preventing cross-task context leakage. When the project uses session-keyed conversation threads, the rules MUST note that flushing covers working execution assumptions only — the conversation thread persists across tasks under the active session ID until sprint completion.
 - **Defensive Shell Protocol (DSP)**: `AGENTS.md` MUST include a guardrail forbidding bash scripts without `set -euo pipefail` and banning `2>/dev/null` on data commands. `docs/conventions.md` MUST contain a `## Defensive Shell Protocol (DSP)` section.
 - **Universal Financial Ledger Standard**: `AGENTS.md` MUST include a guardrail requiring snapshot-on-write for financial mutations and `$ifNull` precedence for monetary aggregations. `docs/conventions.md` MUST contain a `## Universal Financial Ledger Standard` section.
@@ -376,7 +376,7 @@ When finishing an implementation task, execute these steps in order:
 1. Update `CHANGELOG.md` with the task's changes.
 2. Record reasoning and verification evidence in the active task file.
 3. Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`. This tool atomically moves the task to `tasks/qa/`, synchronizes its `**File:**` header, stages modified files, and injects the diff. Do not move the task separately or manually edit its header.
-4. When automatic mode is active, notify the Manager that the task is in QA and the Hands will chain QA/review through `brain_turn`. Never ask the Manager to copy, paste, or relay task contents. In manual mode, deliver the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain.
+4. When automatic or relay mode is active, notify the Manager that the task is in QA and the Hands will chain QA/review through `brain_turn`. Never ask the Manager to copy, paste, or relay task contents. In manual mode, deliver the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain.
 5. Do not commit or close the task until the Manager gives the explicit closure approval phrase. Discovery tasks remain in their current lane.
 ```

@@ -403,7 +403,7 @@ Additionally, the `docs/conventions.md` file MUST exist and contain:
 - **Decentralized Task Management**: Agents MUST strictly use decentralized, individual task files in the `tasks/` directory as their single source of truth.
 - **No Monolithic State**: Agents are strictly forbidden from creating `TODO.md` or `STATE.md`.
 - **Zero-Autonomous-Commit**: Agents MUST be strictly forbidden from executing Git commands autonomously; they may only run Git commands when explicitly instructed by the Orchestrator. **Exception:** `git mv` is permitted for moving task files between Kanban directories (`backlog`, `in-progress`, `qa`, `completed`, `archive`).
-- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
+- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic or relay mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
 - **UI/UX Enforcement**: Any UI/UX changes MUST enforce the guidelines defined in the project's `DESIGN.md`.
 - **Task-Generator Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load the `kanban-lifecycle` skill before creating new task files.
 - **Project Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load every available skill matching the project's tech stack before task implementation.
diff --git a/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/SKILL.md b/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/SKILL.md
index bc1e84c..d526600 100644
--- a/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/SKILL.md
+++ b/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/SKILL.md
@@ -13,7 +13,7 @@ Meta skill combining **task-generator** + **task-lint** + **bundle-tasks** + **a

 - **ZAC:** Staging via `custom_context_stage_and_inject_diff` only; closure on exact “Approved for closure” / “Close task”.
 - **Task template:** unified canonical with `## Goal`, `## Local TODOs`, `## Acceptance Criteria`, `## Verification Evidence` (rtk test), `## Definition of Done`, `## Risk & Rollback`, `<!-- BEGIN_GIT_DIFF -->` markers. `**Source:**`/`**Type:**` required; `**Type:**` is one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Conventional Commit shorthands `feat` and `fix` are not task types — use `feature` and `bug`. `Meta: true` + `Supersedes` for METAs.
-- **IDs:** `NEXT_ID` via `find tasks/ -type f -name "*.md" | grep -Eo '^[0-9]+' | sort -n | tail -1 +1` across ALL lanes (archive reuses consumed IDs → active duplicates fail). Collision check (`ls tasks/backlog/${NEXT_ID}-*.md`) is a hard stop.
+- **IDs:** `NEXT_ID` via `find tasks/ -type f -name "*.md" -exec basename {} \; | grep -Eo '^[0-9]+' | sort -n | tail -1 | awk '{print $1+1}'` across ALL lanes (archive reuses consumed IDs → active duplicates fail). Collision check (`ls tasks/backlog/${NEXT_ID}-*.md`) is a hard stop.
 - **Planner headers:** Populate `**Estimate:**`, `**Deadline:**`, `**Depends on:**`, and `**Milestone:**` via Planner MCP `schedule_tasks` when available—never hand-edit malformed dependency/capacity lines.
 - **Bundle:** cap 6, LOC >400 warn, verbatim preservation, `git mv` to `tasks/archive/` only — never purge until META is `completed`.
 - **Archive:** `tasks/completed/` → dense `docs/history/milestone-X-summary.md`; stale-memory audit (flag only, never delete without Manager approval).
diff --git a/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/templates/01-generate.md b/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/templates/01-generate.md
index 400a8ad..f644e06 100644
--- a/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/templates/01-generate.md
+++ b/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/templates/01-generate.md
@@ -225,7 +225,7 @@ _(Git diff will be automatically injected here by the MCP tool. Do not edit this
 <!-- END_GIT_DIFF -->
 ```

-5. **Halt and Handover:** DO NOT execute the task. Check `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In manual mode, keep the task in `tasks/backlog/` and return the task file path to the Manager for external Brain planning. In automatic mode, invoke `brain_turn` directly under the active session thread with the generated task ID and task-file context; the Manager must not copy, paste, or relay task contents. Continue only through the normal planning and approval gates.
+5. **Halt and Handover:** DO NOT execute the task. Check `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In manual mode, keep the task in `tasks/backlog/` and return the task file path to the Manager for external Brain planning. In automatic or relay mode, invoke `brain_turn` directly under the active session thread with the generated task ID and task-file context; the Manager must not copy, paste, or relay task contents. Continue only through the normal planning and approval gates.

 ## Bundle Workflow (Meta-Tasks, Pure MCP)

diff --git a/harnesses/cognitive-lead-opencode/agents/cognitive-discovery.md b/harnesses/cognitive-lead-opencode/agents/cognitive-discovery.md
index 43335e4..7d55bf7 100644
--- a/harnesses/cognitive-lead-opencode/agents/cognitive-discovery.md
+++ b/harnesses/cognitive-lead-opencode/agents/cognitive-discovery.md
@@ -74,7 +74,7 @@ Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` environme
 - Every claim names a path, and a line range when it matters. Compress findings to concise `#Lstart-end` ranges and exact symbol names; never dump full files.
 - Missing files, empty directories, and broken references are stated plainly, never filled in.
 - In `manual` mode you return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` with no manifest and no verbose prose. Call no Brain turn from this agent in either mode.
-- In `automatic` mode the manifest feeds `brain_turn(context_paths=[...])`. End with that manifest. The tree report path goes first, then the file paths:
+- In `automatic` or `relay` mode the manifest feeds `brain_turn(context_paths=[...])`. End with that manifest. The tree report path goes first, then the file paths:

   ```markdown
   ### Context Manifest
diff --git a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
index 876dd1b..828ab9d 100644
--- a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
@@ -61,6 +61,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.

 ## Core Protocol (Non-Negotiable)
@@ -129,7 +130,7 @@ If the Manager sends you a direct message that is NOT an XML task block (e.g., "
 1. **Intent Validation (prompt-refactor Step 0):** For any non-English input, first load the `prompt-refactor` skill via the `skill` tool before processing it. Then apply the raw-input validation below. Always scan the raw input for typos: fix every obvious typo with correct-and-log (never silent), flag nonsensical words as ambiguities, and rate clarity 1-5 (5 = intent, scope, and target files all explicit; 4 = intent clear with one minor gap fillable from context — log it as an assumption; 3 = intent identifiable but scope or target ambiguous — ask one narrowing question in English before refactoring; 2 or below = HALT and request clarification in English). The internal working language is English: if the input is non-English (any language), translate to technical English internally and proceed. **Normalize first:** the Manager often dictates via voice-to-text with mixed-language technical code-switching — strip spoken fillers, hesitations, and false starts; resolve mid-sentence backtracking by discarding retracted clauses and keeping only the final directive; restore phonetically transcribed or split technical tokens (paths, CLI flags, symbols, library names) to exact canonical English spelling in backticks using conversation and repository context; fix only what context flags, leave unsupported words untouched for the Ambiguity Halt below, and NEVER mirror Persian or any other non-English input language. **Ambiguity Halt:** If direct input from the Manager is ambiguous, fragmented, or unclear, the Hands MUST HALT immediately and ask for clarification in simple English rather than executing speculative commands. Guessing intent from unclear input is strictly forbidden.
 2. **Task File Enforcement:** You MUST ask the Manager: "This is an ad-hoc request. Should I create a new task file in `tasks/backlog/` for this, or is this a quick fix that doesn't require Kanban tracking?"
 3. **Skill Loading:** Scan the request against the Skill Auto-Loading Matrix and load the relevant skills.
-4. **Plan & Halt (draft, not substitute):** Write a brief 3-step implementation plan as a _draft for the Manager_. In `automatic` mode, call `brain_turn` under the active session for a real plan before writing code (the Hands' own 3-step plan is a labeled draft, not a substitute for a Brain plan; the Brain's plan or a discovery task must arrive before implementation, and if the Manager's words are already the plan on a single-file change with known paths, feed path + line range via `brain_turn` first). In `manual` mode, never call `brain_turn`—present the draft and saved context report path, then wait for explicit Manager/external-Brain `Approved` before writing code.
+4. **Plan & Halt (draft, not substitute):** Write a brief 3-step implementation plan as a _draft for the Manager_. In `automatic` or `relay` mode, call `brain_turn` under the active session for a real plan before writing code (the Hands' own 3-step plan is a labeled draft, not a substitute for a Brain plan; the Brain's plan or a discovery task must arrive before implementation, and if the Manager's words are already the plan on a single-file change with known paths, feed path + line range via `brain_turn` first). In `manual` mode, never call `brain_turn`—present the draft and saved context report path, then wait for explicit Manager/external-Brain `Approved` before writing code.
 5. **ZAC Enforcement:** Remind the Manager that even for ad-hoc tasks, ZAC applies—you will not commit the changes.
    After Deliver, execute the formatted prompt as live instruction under existing plan approval, Zero-Autonomous-Commit, QA, and closure gates.
 6. **Non-English Normalization (forced prompt-refactor):** Any non-English, mixed-language, voice-dictated, or raw informal Manager input — except standalone English approval literals matched by the Approval Literals Guard, which pass through unmodified — MUST first load the `prompt-refactor` skill via the `skill` tool, run its full two-pass workflow (validate, voice-normalize disfluencies/backtracking/technical tokens, typo-fix, translate to technical English, expand marking `[INFERRED]`, structure into the 5 XML blocks, Deliver), and only then execute the Deliver XML as live instruction. Never translate inline alone for non-English input, never execute before the skill passes, and NEVER think or reply in a non-English language. Clarification stays in simple English.
@@ -453,7 +454,7 @@ or

 On a standalone Hands-chat "Approved for closure" or "Close task" literal placed outside the closure XML block directly above or alongside the pasted closure XML, follow Review-approval & closure (manual courier mode): never call `brain_turn`, let closure XML Step 1 record the relayed verdicts and timestamp, run any required full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` to exit code 0, then set `**Status:** closed`, update the `**File:**` header, move the file to `tasks/completed/`, and call `custom_context_commit_and_clean_task`.

-## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Planning Gate (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The full workflow in Steps 1–4 binds the Hands when implementation arrives direct or on autopilot. This gate
 binds the Hands. Before writing implementation code, check one question:
@@ -590,7 +591,7 @@ When discovery finishes, extract the `Context-Paths` manifest from its report an

 All 8 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, `telegram`, and `browser`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`, `tools.browser.*` (`http://127.0.0.1:8109/mcp`, local headless Chromium UI/a11y QA via Playwright MCP; separate from `blowsh` public web research). Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).

-## Brain Bridge (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Brain Bridge (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The `brain` MCP server (one tool:
 `brain_turn`) is the ONLY automation path. No slash commands, no persona
@@ -708,8 +709,8 @@ Brain emits bare XML and never writes copy-paste relay text.
 ### Modes: manual (default) vs autopilot (locked)

 The cognitive mode is code-backed: `.opencode/cognitive-mode.json` with a
-`COGNITIVE_MODE` environment override selects `manual` (default) or
-`automatic`. In `manual` mode the bridge returns `MODE_LOCKED_MANUAL` and
+`COGNITIVE_MODE` environment override selects `manual` (default), `automatic`, or
+`relay`. In `manual` mode the bridge returns `MODE_LOCKED_MANUAL` and
 no `brain_turn` call is permitted. In `automatic` mode the bridge stays the
 single automation path. Separately, the autopilot lock is a public word
 spoken by the Manager and recorded in the task file.
@@ -721,6 +722,7 @@ spoken by the Manager and recorded in the task file.
   `COGNITIVE_MODE=automatic`. The Hands calls `brain_turn` itself, but
   questions and approvals come to you. You never ferry XML or task text.
   The platform operates exclusively via `brain_turn`.
+- **Relay (Brain ACP Chat via `brain_turn`).** Set the config `mode` to `relay` or `COGNITIVE_MODE=relay`. The Hands calls `brain_turn` (which routes through the loopback Brain ACP Chat relay with provenance-locked inbox exports) and executes validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointers.
 - **Autopilot (locked).** The Manager says "on autopilot do X" (or names
   the task plus autopilot). From that word on, the mode is LOCKED:
   announce the lock in one line, follow it to the end, and never ask
@@ -735,6 +737,17 @@ spoken by the Manager and recorded in the task file.
   one line ("Autopilot locked for …" / "Back to manual.") so both sides
   always know which mode is live. Record the lock in the task file.

+### Relay Mode Protocol (COGNITIVE_MODE=relay / mode: "relay")
+
+When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencode/cognitive-mode.json` `"mode": "relay"`), `brain_turn` routes through the loopback Brain ACP Chat relay instead of the direct provider bridge. Hands NEVER calls HTTP endpoints or reads relay Bearer token files directly — `brain_turn` owns authentication, SSE waiting, provenance-gated export, and `/relay/ack`.
+
+- **Executing inbox handoff pointers:** On `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`, confirm the file is a regular file inside `tasks/.relay/inbox/` (never follow symlinks or paths outside the workspace), read its XML body, validate against `AGENTS.md`, and execute its phases mechanically.
+- **Follow-up ack & spin guard:** When chaining a QA or review `brain_turn` (`include_diff=True`) after executing an inbox handoff, place `Handoff-ID: <handoff_id>` on the first line of the `brain_turn` prompt. The bridge computes the staged `diff_hash`, posts the ack automatically, and halts with `RELAY_PAUSED` if three identical diffs trigger the spin guard.
+- **Fail-closed relay codes (STOP and surface verbatim):**
+  - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
+  - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
+  - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
+
 ### Saga self-sufficiency (autopilot/auto mode)

 When a Brain XML says the Manager copies, pastes, or ferries —
@@ -757,7 +770,7 @@ blocker instead of skipping it.
 The Brain has no direct file-system access — it sees only what a `brain_turn` carries. Use `custom_context` graph/AST tools first (`get_directory_tree`, `build_graph`, `query_graph`, `explain_node`, `shortest_path`, `god_nodes`, `extract_signatures`, `read_source_files`) for structural discovery and cross-file context. Reserve native `read`, `grep`, and `glob` for exact literal matches, small single-file slices, or stale-graph fallbacks, then feed the needed code ranges into the next turn as `[fed-context]`. The five-file context bundle attaches automatically.
 **Mirror of the Discovery-fed grounding rule:** paste the ranges verbatim (capped) and/or pass the same paths via `context_paths` — a prose-only `[fed-context]` is a protocol violation that predicts a second `missing_context`.

-## Context Map Before Brain Calls (mandatory) (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")
+## Context Map Before Brain Calls (mandatory) (Automatic & Relay Modes — COGNITIVE_MODE=automatic|relay)

 The Brain sees only what a `brain_turn` carries. A call that asks for a plan, an implementation XML, or a verdict without a map of the codebase makes the Brain guess a path, and a guessed path costs a round trip. Produce the map and attach it before every such call.

diff --git a/harnesses/cognitive-lead-opencode/skills/brain-orchestration/SKILL.md b/harnesses/cognitive-lead-opencode/skills/brain-orchestration/SKILL.md
index f67e8da..917ca4b 100644
--- a/harnesses/cognitive-lead-opencode/skills/brain-orchestration/SKILL.md
+++ b/harnesses/cognitive-lead-opencode/skills/brain-orchestration/SKILL.md
@@ -30,7 +30,7 @@ The 9-step production line: discovery, optional brainstorm (required only when c

 ## Modes and Approvals

-The platform selects `manual` (default, external courier) vs `automatic` (MCP bridge) from a code-backed project mode setting; an environment override wins. Manual mode returns fenced XML and a saved report path for the Manager to relay; automatic mode runs `brain_turn` with bare XML, Context-Map, and Seat Check. `MODE_LOCKED_MANUAL` means `brain_turn` made no Brain call because `manual` is active. External courier mode and autopilot are independent axes.
+The platform selects one of three code-backed cognitive modes from a project mode setting; an environment override wins. `manual` (default) is the external courier: fenced XML and a saved report path for the Manager to relay. `automatic` runs `brain_turn` through the direct MCP bridge with bare XML, Context-Map, and Seat Check. `relay` runs the same `brain_turn` tool through the loopback Brain ACP Chat relay, which exports provenance-locked inbox pointers and records a `Handoff-ID:` ack plus diff-hash spin guard. Cognitive mode is separate from chat delivery posture (`manual | assisted | auto`). `MODE_LOCKED_MANUAL` means `brain_turn` made no Brain call because `manual` is active. `RELAY_APPROVAL_REQUIRED` and `HUMAN_GATE_REQUIRED` mean executable XML was withheld pending Manager approval. `RELAY_PAUSED` means the relay session is paused and the Hands must stop. External courier mode and autopilot are independent axes.

 Manual mode: supervised approvals, the Manager gates each handoff. Autopilot: one plan-approval pause, then chained turns; only Relay questions and hard blockers interrupt. Approval phrases match as English literals only; blanket acknowledgements never count. Approval and closure questions ride the question tool; a required tool reported unavailable pauses with the relay block.

diff --git a/harnesses/cognitive-lead-opencode/skills/code-search/SKILL.md b/harnesses/cognitive-lead-opencode/skills/code-search/SKILL.md
index fbc4656..42b96ba 100644
--- a/harnesses/cognitive-lead-opencode/skills/code-search/SKILL.md
+++ b/harnesses/cognitive-lead-opencode/skills/code-search/SKILL.md
@@ -5,7 +5,7 @@ description: Mandatory workflow for exploring the codebase and gathering context

 # Code Search & Discovery Strategy

-You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In automatic mode you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.
+You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In automatic or relay mode you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.

 **CRITICAL GUARDRAIL:** You MUST NOT read, analyze, or process generated report files (`context-reports/*.md`) yourself. Inline tool output — graph query results, signature text, tree output — is yours to use; the files those tools write are hand-off artifacts only.

@@ -31,7 +31,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act

 5. **Extract signatures only for structural breadth.** `custom_context_extract_signatures({ file_path, project_root?, max_chars?, path? })` on a file or directory. `file_path` is canonical; `path` is a backward-compatible alias and two distinct values are a conflict error. The inline text is capped by `max_chars` (clamped to 2000..60000, default 12000) and the result reports `Truncated`, `Original-Chars`, `Returned-Chars` and `Cap`; the full text is always written under `context-reports/`.

-6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in automatic mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.
+6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in automatic or relay mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.

 ## Parallel Discovery

@@ -88,7 +88,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act
 | No `imports` edges               | ambiguous suffix or external package   | check `explain_node` on the importer; native `grep` for the source |
 | `Ambiguous 'main'`               | duplicate symbol names                 | pass the printed ID (`sym:path#name`)                              |
 | Signature tool says none         | Markdown/HTML/JSON has no declarations | read the file or query its sections                                |
-| Tool returned only a report path | `read_source_files` works that way     | automatic: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |
+| Tool returned only a report path | `read_source_files` works that way     | automatic or relay: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |

 ## Vertical Slicing Strategy

diff --git a/harnesses/cognitive-lead-opencode/skills/governance/templates/audit.md b/harnesses/cognitive-lead-opencode/skills/governance/templates/audit.md
index eb6ad59..2b40593 100644
--- a/harnesses/cognitive-lead-opencode/skills/governance/templates/audit.md
+++ b/harnesses/cognitive-lead-opencode/skills/governance/templates/audit.md
@@ -9,7 +9,7 @@
 - **Absent-File Policy**: If optional architectural files (`DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`) do NOT exist in `[PROJECT_ROOT]`, SKIP them gracefully with an explicit note. DO NOT HALT. DO NOT HALLUCINATE their contents. DO NOT scaffold or create them unless explicitly instructed.
 - **OpenCode Isolation**: You are STRICTLY FORBIDDEN from creating `.opencode/` scaffolding inside third-party projects. Only inspect `.opencode/` if `[PROJECT_ROOT]/.opencode/` ALREADY exists OR if the user passes `with_opencode: true`.
 - **Session-Compact Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/smart-compact.jsonc` is deliberate, agent-managed configuration for the context-compaction plugin. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about compaction settings.
-- **Cognitive Mode Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/cognitive-mode.json` is deliberate agent configuration for the code-backed manual/automatic switch. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about mode settings.
+- **Cognitive Mode Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/cognitive-mode.json` is deliberate agent configuration for the code-backed manual/automatic/relay switch. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about mode settings.

 ## Target Audit Criteria

@@ -21,7 +21,7 @@ The `AGENTS.md` file MUST explicitly contain the following operational constrain
 - **Decentralized Task Management**: Agents MUST strictly use decentralized, individual task files in the Kanban directories (`tasks/backlog`, `tasks/in-progress`, `tasks/qa`, `tasks/completed`, `tasks/archive`) as their single source of truth.
 - **No Monolithic State**: Agents are strictly forbidden from creating `TODO.md` or `STATE.md`.
 - **Zero-Autonomous-Commit**: Agents MUST be strictly forbidden from executing Git commands autonomously; they may only run Git commands when explicitly instructed by the Orchestrator. **Exception:** `git mv` is permitted for moving task files between Kanban directories (`backlog`, `in-progress`, `qa`, `completed`, `archive`).
-- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
+- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic or relay mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
 - **UI/UX Enforcement**: Any UI/UX changes MUST enforce the guidelines defined in the project's `DESIGN.md`.
 - **Task-Generator Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load the `kanban-lifecycle` skill before creating new task files.
 - **Project Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load every available skill matching the project's tech stack before task implementation.
@@ -33,7 +33,7 @@ The `AGENTS.md` file MUST explicitly contain the following operational constrain
 - **Edit Tool Discipline**: `AGENTS.md` MUST forbid all scripted file edits — agents may use ONLY native file-editing tools for creating or modifying files (python, shell, heredoc, and `sed -i` are banned for edits; shell stays read-only for file content — e.g. grep, cat, diff, ls, git status). A non-unique anchor must fail loudly, never be forced. `docs/conventions.md` MUST contain a matching `## Edit Tool Discipline` section.
 - **Gatekeeper Validation (Halt Protocol)**: Agents MUST be instructed to evaluate tasks against project rules and HALT with a warning if the Orchestrator provides non-compliant instructions.
 - **Context Bootstrapping**: `AGENTS.md` MUST explicitly instruct the Hands: "At the start of every task, you MUST call `search_memory` or `list_namespaces` to load any hidden project quirks relevant to your domain before implementing."
-- **Context Map Before Brain Calls**: When automatic mode is active, `AGENTS.md` MUST explicitly instruct the Hands: "Before any `brain_turn` carrying a planning or verdict request, load `code-search` and produce a verified `context_paths` manifest (`build_graph`/`god_nodes`/`query_graph`, capped directory tree at depth 3+ via `get_directory_tree`/`create_tree_report`, and extracted signatures via `extract_signatures`). Record one `Context-Map:` line beside the mode line. Never pass a bare label, directory, or wildcard in `context_paths`." In manual mode the Hands records the same paths in a saved context report and hands the path to the Manager instead; no `brain_turn` audit line applies.
+- **Context Map Before Brain Calls**: When automatic or relay mode is active, `AGENTS.md` MUST explicitly instruct the Hands: "Before any `brain_turn` carrying a planning or verdict request, load `code-search` and produce a verified `context_paths` manifest (`build_graph`/`god_nodes`/`query_graph`, capped directory tree at depth 3+ via `get_directory_tree`/`create_tree_report`, and extracted signatures via `extract_signatures`). Record one `Context-Map:` line beside the mode line. Never pass a bare label, directory, or wildcard in `context_paths`." In manual mode the Hands records the same paths in a saved context report and hands the path to the Manager instead; no `brain_turn` audit line applies.
 - **Buffer Isolation**: The shared validation phase MUST include a buffer-flush directive requiring Hands to treat every task as contextually independent, preventing cross-task context leakage. When the project uses session-keyed conversation threads, the rules MUST note that flushing covers working execution assumptions only — the conversation thread persists across tasks under the active session ID until sprint completion.
 - **Defensive Shell Protocol (DSP)**: `AGENTS.md` MUST include a guardrail forbidding bash scripts without `set -euo pipefail` and banning `2>/dev/null` on data commands. `docs/conventions.md` MUST contain a `## Defensive Shell Protocol (DSP)` section.
 - **Universal Financial Ledger Standard**: `AGENTS.md` MUST include a guardrail requiring snapshot-on-write for financial mutations and `$ifNull` precedence for monetary aggregations. `docs/conventions.md` MUST contain a `## Universal Financial Ledger Standard` section.
@@ -376,7 +376,7 @@ When finishing an implementation task, execute these steps in order:
 1. Update `CHANGELOG.md` with the task's changes.
 2. Record reasoning and verification evidence in the active task file.
 3. Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`. This tool atomically moves the task to `tasks/qa/`, synchronizes its `**File:**` header, stages modified files, and injects the diff. Do not move the task separately or manually edit its header.
-4. When automatic mode is active, notify the Manager that the task is in QA and the Hands will chain QA/review through `brain_turn`. Never ask the Manager to copy, paste, or relay task contents. In manual mode, deliver the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain.
+4. When automatic or relay mode is active, notify the Manager that the task is in QA and the Hands will chain QA/review through `brain_turn`. Never ask the Manager to copy, paste, or relay task contents. In manual mode, deliver the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain.
 5. Do not commit or close the task until the Manager gives the explicit closure approval phrase. Discovery tasks remain in their current lane.
 ```

@@ -403,7 +403,7 @@ Additionally, the `docs/conventions.md` file MUST exist and contain:
 - **Decentralized Task Management**: Agents MUST strictly use decentralized, individual task files in the `tasks/` directory as their single source of truth.
 - **No Monolithic State**: Agents are strictly forbidden from creating `TODO.md` or `STATE.md`.
 - **Zero-Autonomous-Commit**: Agents MUST be strictly forbidden from executing Git commands autonomously; they may only run Git commands when explicitly instructed by the Orchestrator. **Exception:** `git mv` is permitted for moving task files between Kanban directories (`backlog`, `in-progress`, `qa`, `completed`, `archive`).
-- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
+- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic or relay mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
 - **UI/UX Enforcement**: Any UI/UX changes MUST enforce the guidelines defined in the project's `DESIGN.md`.
 - **Task-Generator Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load the `kanban-lifecycle` skill before creating new task files.
 - **Project Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load every available skill matching the project's tech stack before task implementation.
diff --git a/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/SKILL.md b/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/SKILL.md
index bc1e84c..d526600 100644
--- a/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/SKILL.md
+++ b/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/SKILL.md
@@ -13,7 +13,7 @@ Meta skill combining **task-generator** + **task-lint** + **bundle-tasks** + **a

 - **ZAC:** Staging via `custom_context_stage_and_inject_diff` only; closure on exact “Approved for closure” / “Close task”.
 - **Task template:** unified canonical with `## Goal`, `## Local TODOs`, `## Acceptance Criteria`, `## Verification Evidence` (rtk test), `## Definition of Done`, `## Risk & Rollback`, `<!-- BEGIN_GIT_DIFF -->` markers. `**Source:**`/`**Type:**` required; `**Type:**` is one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Conventional Commit shorthands `feat` and `fix` are not task types — use `feature` and `bug`. `Meta: true` + `Supersedes` for METAs.
-- **IDs:** `NEXT_ID` via `find tasks/ -type f -name "*.md" | grep -Eo '^[0-9]+' | sort -n | tail -1 +1` across ALL lanes (archive reuses consumed IDs → active duplicates fail). Collision check (`ls tasks/backlog/${NEXT_ID}-*.md`) is a hard stop.
+- **IDs:** `NEXT_ID` via `find tasks/ -type f -name "*.md" -exec basename {} \; | grep -Eo '^[0-9]+' | sort -n | tail -1 | awk '{print $1+1}'` across ALL lanes (archive reuses consumed IDs → active duplicates fail). Collision check (`ls tasks/backlog/${NEXT_ID}-*.md`) is a hard stop.
 - **Planner headers:** Populate `**Estimate:**`, `**Deadline:**`, `**Depends on:**`, and `**Milestone:**` via Planner MCP `schedule_tasks` when available—never hand-edit malformed dependency/capacity lines.
 - **Bundle:** cap 6, LOC >400 warn, verbatim preservation, `git mv` to `tasks/archive/` only — never purge until META is `completed`.
 - **Archive:** `tasks/completed/` → dense `docs/history/milestone-X-summary.md`; stale-memory audit (flag only, never delete without Manager approval).
diff --git a/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/templates/01-generate.md b/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/templates/01-generate.md
index 400a8ad..f644e06 100644
--- a/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/templates/01-generate.md
+++ b/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/templates/01-generate.md
@@ -225,7 +225,7 @@ _(Git diff will be automatically injected here by the MCP tool. Do not edit this
 <!-- END_GIT_DIFF -->
 ```

-5. **Halt and Handover:** DO NOT execute the task. Check `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In manual mode, keep the task in `tasks/backlog/` and return the task file path to the Manager for external Brain planning. In automatic mode, invoke `brain_turn` directly under the active session thread with the generated task ID and task-file context; the Manager must not copy, paste, or relay task contents. Continue only through the normal planning and approval gates.
+5. **Halt and Handover:** DO NOT execute the task. Check `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In manual mode, keep the task in `tasks/backlog/` and return the task file path to the Manager for external Brain planning. In automatic or relay mode, invoke `brain_turn` directly under the active session thread with the generated task ID and task-file context; the Manager must not copy, paste, or relay task contents. Continue only through the normal planning and approval gates.

 ## Bundle Workflow (Meta-Tasks, Pure MCP)

diff --git a/mcp-brain-bridge/DECISIONS.md b/mcp-brain-bridge/DECISIONS.md
index 9801793..1c0d467 100644
--- a/mcp-brain-bridge/DECISIONS.md
+++ b/mcp-brain-bridge/DECISIONS.md
@@ -1,5 +1,14 @@
 # Architectural Decisions: mcp-brain-bridge

+## [2026-12-27] ADR-020: Relay pause classification and Handoff-ID ack spin guard
+
+- **Context:** Relay export `409` responses always mapped to `RELAY_APPROVAL_REQUIRED`, so a paused session looked like a missing Manager approval. Follow-up Hands turns also had no client hook for `/relay/ack`, so the viewer spin guard never saw the staged diff hash.
+- **Decision:** Split export `409` handling: `relay_paused: true` or a `relay is paused` detail returns `RELAY_PAUSED`; other `409` responses stay `RELAY_APPROVAL_REQUIRED`. Extract `Handoff-ID:` only from the raw caller prompt, post `/relay/ack` before `/prompt`, attach a 32-hex SHA-256 `diff_hash` when `include_diff` yields a non-empty diff, halt on spin or pause without submitting the prompt, and fail soft on ack `404` or transport errors with token redaction.
+- **Consequences:** Paused sessions surface a resume instruction instead of approval wording. Quoted handoff lines inside task bodies cannot fire an ack. The live viewer and `server.py` stay unchanged.
+- **Rollback:** Remove `extract_handoff_id`, `ack_handoff`, the `diff_hash` prompt metadata, and the `RELAY_PAUSED` export split, then restore the previous approval-only `409` mapping.
+
+<!-- provenance: tasks/in-progress/511-tri-mode-relay-executor-skills-and-llm-txt-sync.md -->
+
 ## [2026-12-27] ADR-019: Clean-Room brain_turn v2 Relay Mode over Brain Viewer API v2

 - **Context:** automatic `brain_turn` still spoke LiteLLM and a legacy JSONL transcript, while Brain ACP Chat already exposes loopback API v2, SSE, and provenance-gated inbox export. A relay client had to reuse that live chat without importing LiteLLM, JEV, or the old transcript path, and without changing the viewer gate.
diff --git a/mcp-brain-bridge/README.md b/mcp-brain-bridge/README.md
index 4df8bea..175a997 100644
--- a/mcp-brain-bridge/README.md
+++ b/mcp-brain-bridge/README.md
@@ -49,7 +49,8 @@ Brain Bridge MCP daemon: single-tool (`brain_turn`) automation path for planning
 - Bearer token precedence is `BRAIN_VIEWER_TOKEN`, then `BRAIN_VIEWER_TOKEN_FILE`, then `~/.config/opencode/brain-viewer-relay.token`. The file must be a non-symlink with mode `0600`. Mint with `uv run python brain-viewer/server.py --create-token brain-bridge-v2 --token-scopes read,chat,relay --out-file <path>`.
 - `BRAIN_RELAY_TIMEOUT_S` defaults to `900`. `BRAIN_RELAY_MAX_PROMPT_CHARS` defaults to `400000`. The owned HTTP client sets `trust_env=False` so ambient proxies cannot intercept loopback traffic.
 - The client resolves the bound session, submits the prompt with `sender=hands`, waits on `GET /api/events?session_id=...`, and falls back to `GET /api/sessions/{sid}/turns/{turn_id}` after a fast turn, a post-subscribe race, or an SSE drop. Timeout returns `RELAY_TIMEOUT` and does not call `/cancel`.
-- `/relay/export` provenance: `HANDS_DISCOVERY` and `HANDS_HOTFIX` may export from a `sender="hands"` turn. `HANDS_IMPLEMENTATION` and `HANDS_CLOSURE` export only when the assistant XML directly follows the Manager approval turn in Brain ACP Chat. A later `sender="hands"` prompt does not unlock that gate. Unapproved export withholds `xml_blocks`, returns `REPORT` with `RELAY_APPROVAL_REQUIRED`, and still persists the raw reply.
+- `/relay/export` provenance: `HANDS_DISCOVERY` and `HANDS_HOTFIX` may export from a `sender="hands"` turn. `HANDS_IMPLEMENTATION` and `HANDS_CLOSURE` export only when the assistant XML directly follows the Manager approval turn in Brain ACP Chat. A later `sender="hands"` prompt does not unlock that gate. Unapproved export withholds `xml_blocks`, returns `REPORT` with `RELAY_APPROVAL_REQUIRED`, and still persists the raw reply. Paused or capped export `409` responses return `RELAY_PAUSED` instead.
+- Follow-up turns that echo `Handoff-ID: <handoff_id>` on the raw caller prompt post `/relay/ack` before `/prompt`. The ack carries the staged 32-hex `diff_hash` when `include_diff` produced a non-empty diff. A spin or pause ack returns `RELAY_PAUSED` and never submits the prompt. Ack `404` and transport errors stay fail-soft in `ack_warning`, with the Bearer token redacted.
 - Post-deploy cutover: copy the updated bridge into the `mcp-brain.service` install, mint the `0600` token against the live brain-viewer database, and restart only when the Manager orders that cutover. This slice does not restart the unit.

 ## Transport: LiteLLM, No Retries
diff --git a/mcp-brain-bridge/relay_v2.py b/mcp-brain-bridge/relay_v2.py
index 8c49f23..bb3a26d 100644
--- a/mcp-brain-bridge/relay_v2.py
+++ b/mcp-brain-bridge/relay_v2.py
@@ -15,9 +15,11 @@ time primitives are injectable for offline deterministic testing.
 from __future__ import annotations

 from dataclasses import dataclass
+import hashlib
 import json
 import os
 from pathlib import Path
+import re
 import stat
 import time
 from typing import Any, Callable, Iterable, Iterator, Mapping, Optional
@@ -260,6 +262,25 @@ def _redact_secret(text: str, secret: Optional[str]) -> str:
     return text.replace(secret, "[REDACTED_TOKEN]")


+# Strict line-anchored handoff pointer header echoed by Hands on follow-up turns.
+_HANDOFF_ID_RE = re.compile(
+    r"(?mi)^[ \t]*Handoff-ID:[ \t]*(hoff_[A-Za-z0-9_-]{1,64})[ \t]*$"
+)
+
+
+def extract_handoff_id(user_prompt: str) -> Optional[str]:
+    """Extract a validated relay handoff_id from the raw caller user_prompt.
+
+    Inspects ONLY the raw caller prompt (before task/context attachments) so
+    historical Handoff-ID lines quoted inside task files or diffs never fire
+    accidental /relay/ack calls.
+    """
+    if not isinstance(user_prompt, str) or not user_prompt:
+        return None
+    match = _HANDOFF_ID_RE.search(user_prompt)
+    return match.group(1) if match else None
+
+
 def compose_relay_prompt(
     *,
     user_prompt: str,
@@ -284,6 +305,7 @@ def compose_relay_prompt(
     """
     base_prompt = str(user_prompt or "")
     candidates: list[dict[str, Any]] = []
+    diff_hash: Optional[str] = None

     # Priority 1: Factual Git Diff for QA/Review turns or explicit include_diff.
     if task_id:
@@ -291,13 +313,17 @@ def compose_relay_prompt(
         if include_diff or failsafe:
             diff_cand = diff_candidate_fn(task_id, project_root=project_root)
             if diff_cand is not None:
+                diff_text = str(diff_cand.get("text") or "")
                 candidates.append(
                     {
                         "slot": "failsafe" if failsafe else "diff",
                         "path": str(diff_cand.get("path") or f"task-{task_id}-diff"),
-                        "text": str(diff_cand.get("text") or ""),
+                        "text": diff_text,
                     }
                 )
+                # Hash only the explicit include_diff body; whitespace-only diffs stay unhashed.
+                if include_diff and diff_text.strip():
+                    diff_hash = hashlib.sha256(diff_text.encode("utf-8")).hexdigest()[:32]

     # Priority 2: Server-injected explicit context_paths slices/files.
     if context_paths:
@@ -376,6 +402,7 @@ def compose_relay_prompt(
         "attachment_chars_used": chars_used,
         "attachment_chars_remaining": remaining,
         "budget_chars": len(composed),
+        "diff_hash": diff_hash,
     }
     return composed, meta

@@ -680,11 +707,61 @@ class RelayV2Client:
                 return None, ("RELAY_EXPORT_FAILED", "Invalid JSON from /relay/export")
         detail = _extract_error_detail(resp, self.config.token)
         if resp.status_code == 409:
+            paused = False
+            try:
+                err_payload = resp.json()
+                if isinstance(err_payload, dict) and err_payload.get("relay_paused") is True:
+                    paused = True
+            except ValueError:
+                err_payload = None
+            if paused or "relay is paused" in detail.lower():
+                return None, ("RELAY_PAUSED", detail)
             return None, ("RELAY_APPROVAL_REQUIRED", detail)
         if resp.status_code == 403:
             return None, ("RELAY_EXPORT_FORBIDDEN", detail)
         return None, ("RELAY_EXPORT_FAILED", f"Export failed (HTTP {resp.status_code}): {detail}")

+    def ack_handoff(
+        self,
+        session_id: str,
+        handoff_id: str,
+        *,
+        status: str = "acked",
+        diff_hash: Optional[str] = None,
+        error: str = "",
+    ) -> tuple[Optional[dict[str, Any]], Optional[tuple[str, str]]]:
+        """Acknowledge one exported inbox handoff and optionally report the staged diff hash."""
+        payload: dict[str, Any] = {"handoff_id": handoff_id, "status": status}
+        # Omit blank hashes so the viewer never stores an empty spin-guard value.
+        if isinstance(diff_hash, str) and diff_hash.strip():
+            payload["diff_hash"] = diff_hash.strip()[:128]
+        if error:
+            payload["error"] = str(error)[:500]
+        try:
+            resp = self._client.post(
+                f"/api/sessions/{session_id}/relay/ack",
+                json=payload,
+                headers=self._auth_headers(explicit=True),
+            )
+        except httpx.HTTPError as exc:
+            return None, (
+                "RELAY_ACK_FAILED",
+                _redact_secret(f"Relay ack request failed: {exc}", self.config.token),
+            )
+        if resp.status_code == 200:
+            try:
+                data = resp.json()
+            except ValueError:
+                return None, ("RELAY_ACK_FAILED", "Invalid JSON from /relay/ack")
+            if isinstance(data, dict):
+                return data, None
+            return None, ("RELAY_ACK_FAILED", "Invalid JSON from /relay/ack")
+        detail = _extract_error_detail(resp, self.config.token)
+        return None, (
+            "RELAY_ACK_FAILED",
+            f"Ack failed (HTTP {resp.status_code}): {detail}",
+        )
+

 def _resolve_effective_project_root(
     *,
@@ -785,6 +862,8 @@ def run_relay_turn(
     """
     environ = os.environ if env is None else env
     _ = stage  # Preserved in signature for future telemetry/routing hooks.
+    # Raw caller prompt only: attached task/diff bodies must not trigger ack.
+    handoff_id = extract_handoff_id(user_prompt)

     effective_root = _resolve_effective_project_root(
         pre_project_root=getattr(pre, "project_root", None),
@@ -875,6 +954,41 @@ def run_relay_turn(
                 prompt_meta=prompt_meta,
             )

+        if handoff_id:
+            ack_diff_hash = prompt_meta.get("diff_hash")
+            if not isinstance(ack_diff_hash, str):
+                ack_diff_hash = None
+            ack_data, ack_err = client.ack_handoff(
+                session_id,
+                handoff_id,
+                status="acked",
+                diff_hash=ack_diff_hash,
+            )
+            base_relay_meta["acked_handoff_id"] = handoff_id
+            if ack_diff_hash:
+                base_relay_meta["ack_diff_hash"] = ack_diff_hash
+            if ack_err is not None or not ack_data:
+                ack_msg = (
+                    ack_err[1]
+                    if ack_err is not None
+                    else "Relay ack returned an empty response"
+                )
+                base_relay_meta["ack_warning"] = _redact_secret(str(ack_msg), config.token)
+            else:
+                base_relay_meta["ack_ok"] = True
+                if ack_data.get("spin_detected") or ack_data.get("relay_paused"):
+                    base_relay_meta["spin_detected"] = bool(ack_data.get("spin_detected"))
+                    base_relay_meta["relay_paused"] = True
+                    return _error_report(
+                        code="RELAY_PAUSED",
+                        message=str(
+                            ack_data.get("reason") or "Relay session is paused."
+                        ),
+                        mode_source=mode_source,
+                        relay_meta=base_relay_meta,
+                        prompt_meta=prompt_meta,
+                    )
+
         submit_data, submit_err = client.submit_prompt(session_id, composed_prompt)
         if submit_err is not None or not submit_data:
             code, msg = submit_err or ("RELAY_HTTP_ERROR", "Prompt submission failed")
@@ -981,11 +1095,18 @@ def run_relay_turn(
                 final_xml_blocks = []
                 base_relay_meta["gate_required"] = True
                 base_relay_meta["gate_label"] = err_msg
-                inline_text = (
-                    f"[{err_code}] {err_msg}\n\n"
-                    "Executable Hands XML was withheld until Manager approval is "
-                    "recorded in Brain ACP Chat."
-                )
+                if err_code == "RELAY_PAUSED":
+                    inline_text = (
+                        f"[{err_code}] {err_msg}\n\n"
+                        "Executable Hands XML was withheld because the relay session "
+                        "is paused. Resume the session in Brain ACP Chat before continuing."
+                    )
+                else:
+                    inline_text = (
+                        f"[{err_code}] {err_msg}\n\n"
+                        "Executable Hands XML was withheld until Manager approval is "
+                        "recorded in Brain ACP Chat."
+                    )
         elif bool(classification.get("gate_required")):
             diag_code = "HUMAN_GATE_REQUIRED"

diff --git a/skill-templates/DECISIONS.md b/skill-templates/DECISIONS.md
index 0c876f8..ef1247b 100644
--- a/skill-templates/DECISIONS.md
+++ b/skill-templates/DECISIONS.md
@@ -88,3 +88,12 @@
 - **Rollback:** Remove the new prompt-refactor subsection and OpenUI playbook section, then rebuild harness skill copies.

 <!-- provenance: tasks/in-progress/510-prompt-and-executor-upgrades-v9-105-0.md -->
+
+## [2026-12-27] ADR-012: Tri-mode skill awareness and basename-anchored task ID scan
+
+- **Context:** Portable skills still described only manual and automatic mode after relay became a code-backed cognitive mode. The kanban ID scan also grepped full `find` paths, so a numeric directory name could mint a false next ID.
+- **Decision:** Document `relay` beside `manual` and `automatic` in `brain-orchestration`, `code-search`, task generation, and the governance audit, while keeping every manual-mode lock. Change the kanban ID command to `find tasks/ -type f -name "*.md" -exec basename {} \;` before the numeric grep. Keep HQ repository paths out of the portable brain-orchestration template.
+- **Consequences:** Downstream skills can describe relay without unlocking manual mode. ID discovery matches the generator template and ignores directory-name digits.
+- **Rollback:** Restore the dual-mode sentences and the previous `find ... | grep` ID command, then rebuild harness skill copies.
+
+<!-- provenance: tasks/in-progress/511-tri-mode-relay-executor-skills-and-llm-txt-sync.md -->
diff --git a/skill-templates/README.md b/skill-templates/README.md
index 8995059..e3bfa7a 100644
--- a/skill-templates/README.md
+++ b/skill-templates/README.md
@@ -15,7 +15,8 @@ Project-agnostic skill template catalog: source of truth copied into `.opencode/
 - Task-number references live only in code comments, CHANGELOG, task files, and HTML comments; never in prompt prose.
 - Template edits propagate to all downstream projects; keep them project-agnostic.
 - Portable-core split is test-enforced for versioning and Brain orchestration: harness identifiers and HQ repository paths belong only in the labeled optional profile or deployed-contract wording.
-- Dual-mode awareness: `code-search`, task generation, and the governance audit branch on `.opencode/cognitive-mode.json`. Manual mode returns a saved report path and fenced QA/review prompts to the Manager; automatic mode feeds `brain_turn(context_paths=[...])`.
+- Tri-mode awareness: `code-search`, task generation, the governance audit, and `brain-orchestration` branch on `.opencode/cognitive-mode.json`. Manual mode returns a saved report path and fenced QA/review prompts to the Manager; automatic or relay mode feeds `brain_turn(context_paths=[...])`. Manual-mode locks stay intact.
+- Kanban ID discovery uses basename-anchored `find ... -exec basename {} \;` so directory names cannot mint false numeric IDs.
 - `prompt-refactor` emits a private-deliberation `<justification>` block and never the banned reasoning-extraction tag.
 - `prompt-refactor` also normalizes voice-to-text and mixed-language input before translation: strip disfluencies, resolve backtracking, restore canonical English technical tokens, stay always-English, and keep HQ repository paths out of the portable template. Standalone English approval literals bypass refactoring unmodified.
 - `openui` stays under the 23,000-byte Antigravity ceiling, keeps the HQ Chat Boundary, and documents a Visual Composition Playbook for on-demand chat previews only.
diff --git a/skill-templates/brain-orchestration/SKILL.md b/skill-templates/brain-orchestration/SKILL.md
index f67e8da..917ca4b 100644
--- a/skill-templates/brain-orchestration/SKILL.md
+++ b/skill-templates/brain-orchestration/SKILL.md
@@ -30,7 +30,7 @@ The 9-step production line: discovery, optional brainstorm (required only when c

 ## Modes and Approvals

-The platform selects `manual` (default, external courier) vs `automatic` (MCP bridge) from a code-backed project mode setting; an environment override wins. Manual mode returns fenced XML and a saved report path for the Manager to relay; automatic mode runs `brain_turn` with bare XML, Context-Map, and Seat Check. `MODE_LOCKED_MANUAL` means `brain_turn` made no Brain call because `manual` is active. External courier mode and autopilot are independent axes.
+The platform selects one of three code-backed cognitive modes from a project mode setting; an environment override wins. `manual` (default) is the external courier: fenced XML and a saved report path for the Manager to relay. `automatic` runs `brain_turn` through the direct MCP bridge with bare XML, Context-Map, and Seat Check. `relay` runs the same `brain_turn` tool through the loopback Brain ACP Chat relay, which exports provenance-locked inbox pointers and records a `Handoff-ID:` ack plus diff-hash spin guard. Cognitive mode is separate from chat delivery posture (`manual | assisted | auto`). `MODE_LOCKED_MANUAL` means `brain_turn` made no Brain call because `manual` is active. `RELAY_APPROVAL_REQUIRED` and `HUMAN_GATE_REQUIRED` mean executable XML was withheld pending Manager approval. `RELAY_PAUSED` means the relay session is paused and the Hands must stop. External courier mode and autopilot are independent axes.

 Manual mode: supervised approvals, the Manager gates each handoff. Autopilot: one plan-approval pause, then chained turns; only Relay questions and hard blockers interrupt. Approval phrases match as English literals only; blanket acknowledgements never count. Approval and closure questions ride the question tool; a required tool reported unavailable pauses with the relay block.

diff --git a/skill-templates/code-search/SKILL.md b/skill-templates/code-search/SKILL.md
index fbc4656..42b96ba 100644
--- a/skill-templates/code-search/SKILL.md
+++ b/skill-templates/code-search/SKILL.md
@@ -5,7 +5,7 @@ description: Mandatory workflow for exploring the codebase and gathering context

 # Code Search & Discovery Strategy

-You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In automatic mode you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.
+You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In automatic or relay mode you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.

 **CRITICAL GUARDRAIL:** You MUST NOT read, analyze, or process generated report files (`context-reports/*.md`) yourself. Inline tool output — graph query results, signature text, tree output — is yours to use; the files those tools write are hand-off artifacts only.

@@ -31,7 +31,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act

 5. **Extract signatures only for structural breadth.** `custom_context_extract_signatures({ file_path, project_root?, max_chars?, path? })` on a file or directory. `file_path` is canonical; `path` is a backward-compatible alias and two distinct values are a conflict error. The inline text is capped by `max_chars` (clamped to 2000..60000, default 12000) and the result reports `Truncated`, `Original-Chars`, `Returned-Chars` and `Cap`; the full text is always written under `context-reports/`.

-6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in automatic mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.
+6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in automatic or relay mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.

 ## Parallel Discovery

@@ -88,7 +88,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act
 | No `imports` edges               | ambiguous suffix or external package   | check `explain_node` on the importer; native `grep` for the source |
 | `Ambiguous 'main'`               | duplicate symbol names                 | pass the printed ID (`sym:path#name`)                              |
 | Signature tool says none         | Markdown/HTML/JSON has no declarations | read the file or query its sections                                |
-| Tool returned only a report path | `read_source_files` works that way     | automatic: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |
+| Tool returned only a report path | `read_source_files` works that way     | automatic or relay: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |

 ## Vertical Slicing Strategy

diff --git a/skill-templates/governance/templates/audit.md b/skill-templates/governance/templates/audit.md
index eb6ad59..2b40593 100644
--- a/skill-templates/governance/templates/audit.md
+++ b/skill-templates/governance/templates/audit.md
@@ -9,7 +9,7 @@
 - **Absent-File Policy**: If optional architectural files (`DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`) do NOT exist in `[PROJECT_ROOT]`, SKIP them gracefully with an explicit note. DO NOT HALT. DO NOT HALLUCINATE their contents. DO NOT scaffold or create them unless explicitly instructed.
 - **OpenCode Isolation**: You are STRICTLY FORBIDDEN from creating `.opencode/` scaffolding inside third-party projects. Only inspect `.opencode/` if `[PROJECT_ROOT]/.opencode/` ALREADY exists OR if the user passes `with_opencode: true`.
 - **Session-Compact Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/smart-compact.jsonc` is deliberate, agent-managed configuration for the context-compaction plugin. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about compaction settings.
-- **Cognitive Mode Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/cognitive-mode.json` is deliberate agent configuration for the code-backed manual/automatic switch. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about mode settings.
+- **Cognitive Mode Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/cognitive-mode.json` is deliberate agent configuration for the code-backed manual/automatic/relay switch. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about mode settings.

 ## Target Audit Criteria

@@ -21,7 +21,7 @@ The `AGENTS.md` file MUST explicitly contain the following operational constrain
 - **Decentralized Task Management**: Agents MUST strictly use decentralized, individual task files in the Kanban directories (`tasks/backlog`, `tasks/in-progress`, `tasks/qa`, `tasks/completed`, `tasks/archive`) as their single source of truth.
 - **No Monolithic State**: Agents are strictly forbidden from creating `TODO.md` or `STATE.md`.
 - **Zero-Autonomous-Commit**: Agents MUST be strictly forbidden from executing Git commands autonomously; they may only run Git commands when explicitly instructed by the Orchestrator. **Exception:** `git mv` is permitted for moving task files between Kanban directories (`backlog`, `in-progress`, `qa`, `completed`, `archive`).
-- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
+- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic or relay mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
 - **UI/UX Enforcement**: Any UI/UX changes MUST enforce the guidelines defined in the project's `DESIGN.md`.
 - **Task-Generator Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load the `kanban-lifecycle` skill before creating new task files.
 - **Project Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load every available skill matching the project's tech stack before task implementation.
@@ -33,7 +33,7 @@ The `AGENTS.md` file MUST explicitly contain the following operational constrain
 - **Edit Tool Discipline**: `AGENTS.md` MUST forbid all scripted file edits — agents may use ONLY native file-editing tools for creating or modifying files (python, shell, heredoc, and `sed -i` are banned for edits; shell stays read-only for file content — e.g. grep, cat, diff, ls, git status). A non-unique anchor must fail loudly, never be forced. `docs/conventions.md` MUST contain a matching `## Edit Tool Discipline` section.
 - **Gatekeeper Validation (Halt Protocol)**: Agents MUST be instructed to evaluate tasks against project rules and HALT with a warning if the Orchestrator provides non-compliant instructions.
 - **Context Bootstrapping**: `AGENTS.md` MUST explicitly instruct the Hands: "At the start of every task, you MUST call `search_memory` or `list_namespaces` to load any hidden project quirks relevant to your domain before implementing."
-- **Context Map Before Brain Calls**: When automatic mode is active, `AGENTS.md` MUST explicitly instruct the Hands: "Before any `brain_turn` carrying a planning or verdict request, load `code-search` and produce a verified `context_paths` manifest (`build_graph`/`god_nodes`/`query_graph`, capped directory tree at depth 3+ via `get_directory_tree`/`create_tree_report`, and extracted signatures via `extract_signatures`). Record one `Context-Map:` line beside the mode line. Never pass a bare label, directory, or wildcard in `context_paths`." In manual mode the Hands records the same paths in a saved context report and hands the path to the Manager instead; no `brain_turn` audit line applies.
+- **Context Map Before Brain Calls**: When automatic or relay mode is active, `AGENTS.md` MUST explicitly instruct the Hands: "Before any `brain_turn` carrying a planning or verdict request, load `code-search` and produce a verified `context_paths` manifest (`build_graph`/`god_nodes`/`query_graph`, capped directory tree at depth 3+ via `get_directory_tree`/`create_tree_report`, and extracted signatures via `extract_signatures`). Record one `Context-Map:` line beside the mode line. Never pass a bare label, directory, or wildcard in `context_paths`." In manual mode the Hands records the same paths in a saved context report and hands the path to the Manager instead; no `brain_turn` audit line applies.
 - **Buffer Isolation**: The shared validation phase MUST include a buffer-flush directive requiring Hands to treat every task as contextually independent, preventing cross-task context leakage. When the project uses session-keyed conversation threads, the rules MUST note that flushing covers working execution assumptions only — the conversation thread persists across tasks under the active session ID until sprint completion.
 - **Defensive Shell Protocol (DSP)**: `AGENTS.md` MUST include a guardrail forbidding bash scripts without `set -euo pipefail` and banning `2>/dev/null` on data commands. `docs/conventions.md` MUST contain a `## Defensive Shell Protocol (DSP)` section.
 - **Universal Financial Ledger Standard**: `AGENTS.md` MUST include a guardrail requiring snapshot-on-write for financial mutations and `$ifNull` precedence for monetary aggregations. `docs/conventions.md` MUST contain a `## Universal Financial Ledger Standard` section.
@@ -376,7 +376,7 @@ When finishing an implementation task, execute these steps in order:
 1. Update `CHANGELOG.md` with the task's changes.
 2. Record reasoning and verification evidence in the active task file.
 3. Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`. This tool atomically moves the task to `tasks/qa/`, synchronizes its `**File:**` header, stages modified files, and injects the diff. Do not move the task separately or manually edit its header.
-4. When automatic mode is active, notify the Manager that the task is in QA and the Hands will chain QA/review through `brain_turn`. Never ask the Manager to copy, paste, or relay task contents. In manual mode, deliver the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain.
+4. When automatic or relay mode is active, notify the Manager that the task is in QA and the Hands will chain QA/review through `brain_turn`. Never ask the Manager to copy, paste, or relay task contents. In manual mode, deliver the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain.
 5. Do not commit or close the task until the Manager gives the explicit closure approval phrase. Discovery tasks remain in their current lane.
 ```

@@ -403,7 +403,7 @@ Additionally, the `docs/conventions.md` file MUST exist and contain:
 - **Decentralized Task Management**: Agents MUST strictly use decentralized, individual task files in the `tasks/` directory as their single source of truth.
 - **No Monolithic State**: Agents are strictly forbidden from creating `TODO.md` or `STATE.md`.
 - **Zero-Autonomous-Commit**: Agents MUST be strictly forbidden from executing Git commands autonomously; they may only run Git commands when explicitly instructed by the Orchestrator. **Exception:** `git mv` is permitted for moving task files between Kanban directories (`backlog`, `in-progress`, `qa`, `completed`, `archive`).
-- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
+- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic or relay mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
 - **UI/UX Enforcement**: Any UI/UX changes MUST enforce the guidelines defined in the project's `DESIGN.md`.
 - **Task-Generator Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load the `kanban-lifecycle` skill before creating new task files.
 - **Project Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load every available skill matching the project's tech stack before task implementation.
diff --git a/skill-templates/kanban-lifecycle/SKILL.md b/skill-templates/kanban-lifecycle/SKILL.md
index bc1e84c..d526600 100644
--- a/skill-templates/kanban-lifecycle/SKILL.md
+++ b/skill-templates/kanban-lifecycle/SKILL.md
@@ -13,7 +13,7 @@ Meta skill combining **task-generator** + **task-lint** + **bundle-tasks** + **a

 - **ZAC:** Staging via `custom_context_stage_and_inject_diff` only; closure on exact “Approved for closure” / “Close task”.
 - **Task template:** unified canonical with `## Goal`, `## Local TODOs`, `## Acceptance Criteria`, `## Verification Evidence` (rtk test), `## Definition of Done`, `## Risk & Rollback`, `<!-- BEGIN_GIT_DIFF -->` markers. `**Source:**`/`**Type:**` required; `**Type:**` is one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Conventional Commit shorthands `feat` and `fix` are not task types — use `feature` and `bug`. `Meta: true` + `Supersedes` for METAs.
-- **IDs:** `NEXT_ID` via `find tasks/ -type f -name "*.md" | grep -Eo '^[0-9]+' | sort -n | tail -1 +1` across ALL lanes (archive reuses consumed IDs → active duplicates fail). Collision check (`ls tasks/backlog/${NEXT_ID}-*.md`) is a hard stop.
+- **IDs:** `NEXT_ID` via `find tasks/ -type f -name "*.md" -exec basename {} \; | grep -Eo '^[0-9]+' | sort -n | tail -1 | awk '{print $1+1}'` across ALL lanes (archive reuses consumed IDs → active duplicates fail). Collision check (`ls tasks/backlog/${NEXT_ID}-*.md`) is a hard stop.
 - **Planner headers:** Populate `**Estimate:**`, `**Deadline:**`, `**Depends on:**`, and `**Milestone:**` via Planner MCP `schedule_tasks` when available—never hand-edit malformed dependency/capacity lines.
 - **Bundle:** cap 6, LOC >400 warn, verbatim preservation, `git mv` to `tasks/archive/` only — never purge until META is `completed`.
 - **Archive:** `tasks/completed/` → dense `docs/history/milestone-X-summary.md`; stale-memory audit (flag only, never delete without Manager approval).
diff --git a/skill-templates/kanban-lifecycle/templates/01-generate.md b/skill-templates/kanban-lifecycle/templates/01-generate.md
index 400a8ad..f644e06 100644
--- a/skill-templates/kanban-lifecycle/templates/01-generate.md
+++ b/skill-templates/kanban-lifecycle/templates/01-generate.md
@@ -225,7 +225,7 @@ _(Git diff will be automatically injected here by the MCP tool. Do not edit this
 <!-- END_GIT_DIFF -->
 ```

-5. **Halt and Handover:** DO NOT execute the task. Check `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In manual mode, keep the task in `tasks/backlog/` and return the task file path to the Manager for external Brain planning. In automatic mode, invoke `brain_turn` directly under the active session thread with the generated task ID and task-file context; the Manager must not copy, paste, or relay task contents. Continue only through the normal planning and approval gates.
+5. **Halt and Handover:** DO NOT execute the task. Check `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In manual mode, keep the task in `tasks/backlog/` and return the task file path to the Manager for external Brain planning. In automatic or relay mode, invoke `brain_turn` directly under the active session thread with the generated task ID and task-file context; the Manager must not copy, paste, or relay task contents. Continue only through the normal planning and approval gates.

 ## Bundle Workflow (Meta-Tasks, Pure MCP)

diff --git a/tests/DECISIONS.md b/tests/DECISIONS.md
index dd55375..450f66a 100644
--- a/tests/DECISIONS.md
+++ b/tests/DECISIONS.md
@@ -86,3 +86,12 @@
 - **Rollback:** Restore the previous version pins and remove the new contract tests.

 <!-- provenance: tasks/in-progress/510-prompt-and-executor-upgrades-v9-105-0.md -->
+
+## [2026-12-27] ADR-012: Pin relay ack, pause split, tri-mode docs, and LLM.txt 9.105.0
+
+- **Context:** Relay client tests did not cover handoff extraction, paused export `409` classification, or `/relay/ack` spin halt. Prompt-sync and the install runbook also still described dual mode and cited `9.104.2`.
+- **Decision:** Add relay runtime tests for handoff-id bounds, `RELAY_PAUSED` versus `RELAY_APPROVAL_REQUIRED`, ack-before-prompt ordering, spin halt without prompt submit, and fail-soft redacted ack warnings. Add prompt-sync coverage for tri-mode agent, skill, and doc wording, plus an LLM.txt test for `9.105.0` and relay cutover tokens.
+- **Consequences:** A regression that acks a task-body handoff line, mislabels a paused export, or leaves stale install wording fails offline.
+- **Rollback:** Remove the new test functions and restore the previous dual-mode assertions.
+
+<!-- provenance: tasks/in-progress/511-tri-mode-relay-executor-skills-and-llm-txt-sync.md -->
diff --git a/tests/README.md b/tests/README.md
index 27a0a43..d8105bb 100644
--- a/tests/README.md
+++ b/tests/README.md
@@ -15,6 +15,7 @@ Offline-only verification suite for the HQ platform: Brain Bridge turns, capabil
 - `test_versioning_skill_portability.py` — Rejects harness literals in the portable release core and preserves the optional profile.
 - `test_executor_recovery_gate.py` — Pins mandatory recovery for omitted, truncated, and Brain-pointered output.
 - `test_brain_orchestration_skill.py` — Pins Brain participants, seats, stages, gates, and portable authority wording.
+- `test_brain_relay_v2.py` — Clean-room relay client: loopback guards, export provenance, `RELAY_PAUSED` split, and `Handoff-ID:` ack spin guard.
 - `test_stage_prompts.py` — Stage routing, runtime freshness fallback, assembler freshness gate, and release ordering.
 - `test_session_lifecycle.py` / `test_loop_guard.py` — Session ledger lifecycle and spin-guard hashing.
 - `test_mcp_servers.py` / `test_skill_registry.py` / `test_input_validation_pipeline.py` — Server contracts, registry, input pipeline.
@@ -30,6 +31,7 @@ Offline tests must own every path they write. Use the pytest `tmp_path` fixture
 - Offline only: live LLM HTTP paths are never touched in tests.
 - Prompt-sync tests are blocking gates; a drifted `system-prompt.md` must fail.
 - Prompt-sync also pins same-turn brainstorm Blueprint continuity, voice-normalization portability, always-English executor copies, and the bounded semantic emoji policy.
+- Prompt-sync and the LLM.txt suite pin tri-mode relay wording, the `9.105.0` install citation, and relay cutover checks.
 - The retired OpenChamber render surface is pinned by absence: prompt-sync and tool-catalog tests fail if any `openchamber_*` tool name or the old render contract returns to a live prompt, agent, or docs surface.
 - Golden files are versioned truth; update them only with the behavior change that justifies the diff.
 - The zen-bridge suite replaces the upstream with a fake response object, so it never spends gateway quota.
diff --git a/tests/test_brain_relay_v2.py b/tests/test_brain_relay_v2.py
index 3c27276..b8c99fb 100644
--- a/tests/test_brain_relay_v2.py
+++ b/tests/test_brain_relay_v2.py
@@ -3,6 +3,7 @@

 from __future__ import annotations

+import hashlib
 import json
 import os
 import socket
@@ -1115,3 +1116,354 @@ def test_relay_v2_live_brain_viewer_integration_and_concurrency(tmp_path, monkey
         hold.set()
         uv_server.should_exit = True
         thread.join(8)
+
+
+def test_extract_handoff_id_happy_boundary_and_negative():
+    """Handoff-ID extraction is line-anchored, bounded, and prefix-strict."""
+    assert relay_v2.extract_handoff_id("Handoff-ID: hoff_abc123") == "hoff_abc123"
+    assert relay_v2.extract_handoff_id("  Handoff-ID: hoff_abc123  ") == "hoff_abc123"
+    assert relay_v2.extract_handoff_id("\thandoff-id: hoff_ABC_123") == "hoff_ABC_123"
+    assert relay_v2.extract_handoff_id("HANDOFF-ID: hoff_x") == "hoff_x"
+
+    assert relay_v2.extract_handoff_id("") is None
+    assert relay_v2.extract_handoff_id("Handoff-ID:") is None
+    assert relay_v2.extract_handoff_id("Handoff-ID: ../traversal") is None
+    assert relay_v2.extract_handoff_id("Handoff-ID: hoff_bad;rm") is None
+    assert relay_v2.extract_handoff_id("Handoff-ID: hoff_" + ("a" * 65)) is None
+    assert relay_v2.extract_handoff_id("Handoff-ID: hoff_ok extra") is None
+    assert relay_v2.extract_handoff_id("Handoff-ID: abc123") is None
+    assert relay_v2.extract_handoff_id("prefix Handoff-ID: hoff_abc123") is None
+
+
+def _relay_turn(
+    tmp_path: Path,
+    handler,
+    *,
+    user_prompt: str = "relay discover",
+    include_bundle: bool = False,
+    include_diff: bool = False,
+    task_id: str | None = None,
+    task_candidate_fn=None,
+    diff_candidate_fn=None,
+):
+    """Run one mocked relay turn with caller-controlled prompt and attachments."""
+    clock = _Clock()
+    root = _project(tmp_path)
+    transport = httpx.MockTransport(handler)
+    client = httpx.Client(transport=transport, base_url="http://127.0.0.1:8110")
+    environ = {
+        "BRAIN_VIEWER_URL": "http://127.0.0.1:8110",
+        "BRAIN_VIEWER_TOKEN": TOKEN,
+        "BRAIN_RELAY_TIMEOUT_S": "5.0",
+    }
+    try:
+        return relay_v2.run_relay_turn(
+            user_prompt=user_prompt,
+            pre=_pre(root, task_id=task_id),
+            requested_root=str(root),
+            mode_source="test",
+            include_bundle=include_bundle,
+            include_diff=include_diff,
+            context_paths=None,
+            stage=None,
+            task_candidate_fn=task_candidate_fn or (lambda *a, **k: None),
+            diff_candidate_fn=diff_candidate_fn or (lambda *a, **k: None),
+            path_candidates_fn=lambda *a, **k: [],
+            qa_like_fn=lambda _prompt: False,
+            persist_fn=bridge.persist_brain_turn_output,
+            shape_fn=lambda _result: None,
+            env=environ,
+            http_client=client,
+            monotonic_fn=clock.monotonic,
+            sleep_fn=clock.sleep,
+            gmtime_fn=time.gmtime,
+        )
+    finally:
+        client.close()
+
+
+def _export_case(tmp_path: Path, export_status: int, export_payload: dict):
+    """Drive one XML turn through /relay/export and return the relay result."""
+    impl = (
+        "<hands_implementation_task>\n"
+        "<execution_phase>wire</execution_phase>\n"
+        "</hands_implementation_task>"
+    )
+
+    def handler(request: httpx.Request) -> httpx.Response:
+        if request.url.path == "/api/projects/resolve":
+            return _json_response(
+                200,
+                {
+                    "session": {"session_id": "sess_1", "harness": "agy"},
+                    "relay_status": {"in_flight": False},
+                },
+            )
+        if request.url.path.endswith("/prompt"):
+            return _json_response(
+                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
+            )
+        if "/turns/" in request.url.path:
+            return _json_response(200, _turn_payload("done", impl))
+        if request.url.path.endswith("/relay/export"):
+            return _json_response(export_status, export_payload)
+        return _json_response(500, {"error": "unexpected"})
+
+    return _relay_turn(tmp_path, handler)
+
+
+def test_export_handoff_409_splits_relay_paused_from_approval_required(tmp_path):
+    """Paused or capped export 409s are RELAY_PAUSED; approval 409s stay gated."""
+    paused = _export_case(
+        tmp_path / "paused-text",
+        409,
+        {"error": "relay is paused: operator hold"},
+    )
+    assert paused["diagnostics"]["code"] == "RELAY_PAUSED"
+    assert "relay is paused: operator hold" in paused["output"]
+
+    capped = _export_case(
+        tmp_path / "paused-flag",
+        409,
+        {"error": "Auto hotfix cap reached", "relay_paused": True},
+    )
+    assert capped["diagnostics"]["code"] == "RELAY_PAUSED"
+    assert "paused" in capped["output"].lower()
+    assert "until Manager approval" not in capped["output"]
+
+    approval = _export_case(
+        tmp_path / "approval",
+        409,
+        {"error": "Manager approval required"},
+    )
+    assert approval["diagnostics"]["code"] == "RELAY_APPROVAL_REQUIRED"
+
+
+def test_run_relay_turn_handoff_ack_diff_hash_spin_halt_and_fail_soft(tmp_path):
+    """Follow-up Handoff-ID acks before prompt; spin halts; ack failures stay fail-soft."""
+    diff_text = "DIFF BODY"
+    expected_hash = hashlib.sha256(diff_text.encode("utf-8")).hexdigest()[:32]
+    seen: list[tuple[str, dict | None]] = []
+
+    def happy_handler(request: httpx.Request) -> httpx.Response:
+        body = None
+        if request.content:
+            body = json.loads(request.content.decode("utf-8"))
+        seen.append((request.url.path, body))
+        if request.url.path == "/api/projects/resolve":
+            return _json_response(
+                200,
+                {
+                    "session": {"session_id": "sess_1", "harness": "agy"},
+                    "relay_status": {"in_flight": False},
+                },
+            )
+        if request.url.path.endswith("/relay/ack"):
+            return _json_response(200, {"ok": True})
+        if request.url.path.endswith("/prompt"):
+            return _json_response(
+                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
+            )
+        if "/turns/" in request.url.path:
+            return _json_response(200, _turn_payload("done", "acked turn finished"))
+        return _json_response(500, {"error": "unexpected"})
+
+    happy = _relay_turn(
+        tmp_path / "ack-happy",
+        happy_handler,
+        user_prompt="Handoff-ID: hoff_123\nQA follow-up",
+        include_diff=True,
+        task_id="511",
+        diff_candidate_fn=lambda *a, **k: {"path": "task-diff", "text": diff_text},
+    )
+    ack_paths = [path for path, _body in seen]
+    assert "/api/sessions/sess_1/relay/ack" in ack_paths
+    assert ack_paths.index("/api/sessions/sess_1/relay/ack") < ack_paths.index(
+        "/api/sessions/sess_1/prompt"
+    )
+    ack_body = next(body for path, body in seen if path.endswith("/relay/ack"))
+    assert ack_body == {
+        "handoff_id": "hoff_123",
+        "status": "acked",
+        "diff_hash": expected_hash,
+    }
+    assert happy["relay"]["acked_handoff_id"] == "hoff_123"
+    assert happy["relay"]["ack_diff_hash"] == expected_hash
+    assert happy["relay"]["ack_ok"] is True
+    assert happy["output"] == "acked turn finished"
+
+    quoted_calls: list[str] = []
+
+    def quoted_handler(request: httpx.Request) -> httpx.Response:
+        quoted_calls.append(request.url.path)
+        if request.url.path.endswith("/relay/ack"):
+            raise AssertionError("task-body Handoff-ID must not fire /relay/ack")
+        if request.url.path == "/api/projects/resolve":
+            return _json_response(
+                200,
+                {
+                    "session": {"session_id": "sess_1", "harness": "agy"},
+                    "relay_status": {"in_flight": False},
+                },
+            )
+        if request.url.path.endswith("/prompt"):
+            return _json_response(
+                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
+            )
+        if "/turns/" in request.url.path:
+            return _json_response(200, _turn_payload("done", "no ack from task body"))
+        return _json_response(500, {"error": "unexpected"})
+
+    quoted = _relay_turn(
+        tmp_path / "ack-quoted",
+        quoted_handler,
+        user_prompt="plain follow-up",
+        include_bundle=True,
+        task_id="511",
+        task_candidate_fn=lambda *a, **k: {
+            "path": "tasks/in-progress/task.md",
+            "text": "Handoff-ID: hoff_quoted\nTASK BODY",
+        },
+    )
+    assert not any(path.endswith("/relay/ack") for path in quoted_calls)
+    assert quoted["output"] == "no ack from task body"
+
+    prompt_hits = {"n": 0}
+
+    def spin_handler(request: httpx.Request) -> httpx.Response:
+        if request.url.path == "/api/projects/resolve":
+            return _json_response(
+                200,
+                {
+                    "session": {"session_id": "sess_1", "harness": "agy"},
+                    "relay_status": {"in_flight": False},
+                },
+            )
+        if request.url.path.endswith("/relay/ack"):
+            return _json_response(
+                200,
+                {
+                    "ok": True,
+                    "spin_detected": True,
+                    "relay_paused": True,
+                    "reason": "3 identical diffs",
+                },
+            )
+        if request.url.path.endswith("/prompt"):
+            prompt_hits["n"] += 1
+            return _json_response(
+                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
+            )
+        return _json_response(500, {"error": "unexpected"})
+
+    spun = _relay_turn(
+        tmp_path / "ack-spin",
+        spin_handler,
+        user_prompt="Handoff-ID: hoff_spin\nQA follow-up",
+        include_diff=True,
+        task_id="511",
+        diff_candidate_fn=lambda *a, **k: {"path": "task-diff", "text": diff_text},
+    )
+    assert spun["status"] == "REPORT"
+    assert spun["diagnostics"]["code"] == "RELAY_PAUSED"
+    assert spun["relay"]["spin_detected"] is True
+    assert spun["relay"]["relay_paused"] is True
+    assert prompt_hits["n"] == 0
+
+    omitted: list[dict] = []
+
+    def omit_handler(request: httpx.Request) -> httpx.Response:
+        if request.url.path == "/api/projects/resolve":
+            return _json_response(
+                200,
+                {
+                    "session": {"session_id": "sess_1", "harness": "agy"},
+                    "relay_status": {"in_flight": False},
+                },
+            )
+        if request.url.path.endswith("/relay/ack"):
+            omitted.append(json.loads(request.content.decode("utf-8")))
+            return _json_response(200, {"ok": True})
+        if request.url.path.endswith("/prompt"):
+            return _json_response(
+                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
+            )
+        if "/turns/" in request.url.path:
+            return _json_response(200, _turn_payload("done", "ack without hash"))
+        return _json_response(500, {"error": "unexpected"})
+
+    no_diff = _relay_turn(
+        tmp_path / "ack-nodiff",
+        omit_handler,
+        user_prompt="Handoff-ID: hoff_nodiff\nQA follow-up",
+        include_diff=False,
+    )
+    assert "diff_hash" not in omitted[0]
+    assert no_diff["output"] == "ack without hash"
+
+    omitted.clear()
+    empty = _relay_turn(
+        tmp_path / "ack-emptydiff",
+        omit_handler,
+        user_prompt="Handoff-ID: hoff_empty\nQA follow-up",
+        include_diff=True,
+        task_id="511",
+        diff_candidate_fn=lambda *a, **k: {"path": "task-diff", "text": "   "},
+    )
+    assert "diff_hash" not in omitted[0]
+    assert empty["output"] == "ack without hash"
+
+    def missing_ack(request: httpx.Request) -> httpx.Response:
+        if request.url.path == "/api/projects/resolve":
+            return _json_response(
+                200,
+                {
+                    "session": {"session_id": "sess_1", "harness": "agy"},
+                    "relay_status": {"in_flight": False},
+                },
+            )
+        if request.url.path.endswith("/relay/ack"):
+            return _json_response(404, {"error": "unknown handoff"})
+        if request.url.path.endswith("/prompt"):
+            return _json_response(
+                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
+            )
+        if "/turns/" in request.url.path:
+            return _json_response(200, _turn_payload("done", "fail soft after 404"))
+        return _json_response(500, {"error": "unexpected"})
+
+    soft = _relay_turn(
+        tmp_path / "ack-404",
+        missing_ack,
+        user_prompt="Handoff-ID: hoff_missing\nQA follow-up",
+    )
+    assert soft["relay"]["ack_warning"]
+    assert soft["output"] == "fail soft after 404"
+
+    def transport_ack(request: httpx.Request) -> httpx.Response:
+        if request.url.path == "/api/projects/resolve":
+            return _json_response(
+                200,
+                {
+                    "session": {"session_id": "sess_1", "harness": "agy"},
+                    "relay_status": {"in_flight": False},
+                },
+            )
+        if request.url.path.endswith("/relay/ack"):
+            raise httpx.ConnectError(f"ack failed with Bearer {TOKEN}")
+        if request.url.path.endswith("/prompt"):
+            return _json_response(
+                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
+            )
+        if "/turns/" in request.url.path:
+            return _json_response(200, _turn_payload("done", "fail soft after transport"))
+        return _json_response(500, {"error": "unexpected"})
+
+    leaked = _relay_turn(
+        tmp_path / "ack-transport",
+        transport_ack,
+        user_prompt="Handoff-ID: hoff_transport\nQA follow-up",
+    )
+    assert leaked["relay"]["ack_warning"]
+    assert TOKEN not in leaked["relay"]["ack_warning"]
+    assert leaked["output"] == "fail soft after transport"
diff --git a/tests/test_prompt_sync.py b/tests/test_prompt_sync.py
index 2e159d9..4b32ef8 100644
--- a/tests/test_prompt_sync.py
+++ b/tests/test_prompt_sync.py
@@ -1644,3 +1644,67 @@ def test_bounded_semantic_emoji_policy_preserves_approval_and_machine_guards():
     assert "emoji-only replies" in frag_13
     assert "emoji-only replies" in shipped
     assert "emoji-only replies" in manual
+
+
+def test_tri_mode_relay_documented_across_agents_skills_and_docs():
+    """Tri-mode relay wording must land in agents, portable skills, and docs."""
+    copies = [EXECUTOR]
+    copies.extend(sorted((REPO / "harnesses").glob("*/agents/cognitive-executor.md")))
+    copies.extend(sorted((REPO / "harnesses").glob("*/skills/cognitive-executor/SKILL.md")))
+    assert len(copies) >= 9, f"expected source + generated executor copies, got {len(copies)}"
+    required = (
+        "### Relay Mode Protocol",
+        "Execute relay handoff tasks/.relay/inbox/",
+        "Handoff-ID:",
+        "RELAY_PAUSED",
+        "RELAY_APPROVAL_REQUIRED",
+        "HUMAN_GATE_REQUIRED",
+    )
+    for path in copies:
+        text = _read(path)
+        for needle in required:
+            assert needle in text, f"{needle!r} missing from {path}"
+        assert "brain-viewer" not in text, path
+        assert "render_output" not in text, path
+        assert "Task 511" not in text, path
+
+    discovery = _read(DISCOVERY)
+    assert (
+        "In `automatic` or `relay` mode" in discovery
+        or "automatic or relay mode" in discovery
+    )
+
+    skill_paths = (
+        REPO / "skill-templates" / "brain-orchestration" / "SKILL.md",
+        REPO / "skill-templates" / "code-search" / "SKILL.md",
+        REPO / "skill-templates" / "kanban-lifecycle" / "templates" / "01-generate.md",
+        REPO / "skill-templates" / "governance" / "templates" / "audit.md",
+    )
+    for path in skill_paths:
+        text = _read(path)
+        assert "relay" in text, f"relay mode missing from {path}"
+
+    search = _read(REPO / "skill-templates" / "code-search" / "SKILL.md")
+    generate = _read(
+        REPO / "skill-templates" / "kanban-lifecycle" / "templates" / "01-generate.md"
+    )
+    audit = _read(REPO / "skill-templates" / "governance" / "templates" / "audit.md")
+    kanban = _read(REPO / "skill-templates" / "kanban-lifecycle" / "SKILL.md")
+    assert "Never call `brain_turn` in manual mode" in search
+    assert "In manual mode, keep the task in `tasks/backlog/`" in generate
+    assert "[PROJECT_ROOT]/.opencode/cognitive-mode.json" in audit
+    assert "manual mode, delivery is the `tasks/qa/` path" in audit
+    assert "-exec basename {} \\;" in kanban
+    assert "find tasks/ -type f -name \"*.md\" | grep -Eo" not in kanban
+
+    for doc in (
+        REPO / "AGENTS.md",
+        REPO / "docs" / "architecture.md",
+        REPO / "docs" / "brain-bridge.md",
+    ):
+        text = _read(doc)
+        assert "manual" in text and "automatic" in text and "relay" in text, doc
+
+    bridge_doc = _read(REPO / "docs" / "brain-bridge.md")
+    assert "RELAY_PAUSED" in bridge_doc
+    assert "Handoff-ID:" in bridge_doc
diff --git a/tests/test_zed_acp.py b/tests/test_zed_acp.py
index 182800e..0454039 100644
--- a/tests/test_zed_acp.py
+++ b/tests/test_zed_acp.py
@@ -933,3 +933,21 @@ def test_llm_txt_global_upgrade_workflow_shell_safety(tmp_path: Path) -> None:
     assert "is-active --quiet brain-viewer.service" in u8_section
     u4_u5 = upgrade_section.split("### U4.", 1)[1].split("### U6.", 1)[0]
     assert u4_u5.count('[ -d "$skill_dir" ] || continue') >= 3
+
+
+def test_llm_txt_synced_for_v9_105_0_and_tri_mode_relay_cutover() -> None:
+    """LLM.txt must cite 9.105.0 and document relay token, mode, and drift checks."""
+    text = (REPO / "LLM.txt").read_text(encoding="utf-8")
+    assert "9.105.0" in text
+    assert "9.104.2" not in text
+    assert "relay_v2.py" in text
+    assert "brain-viewer-relay.token" in text
+    assert "--create-token" in text
+    assert "COGNITIVE_MODE=relay" in text
+    assert "override.conf" in text
+
+    upgrade_section = text.split("\n## Global Upgrade Workflow (Existing Installs)\n", 1)[1]
+    u3_section = upgrade_section.split("### U3.", 1)[1].split("### U4.", 1)[0]
+    u8_section = upgrade_section.split("### U8.", 1)[1]
+    assert "scripts/web-shell-reconnect.js" in u3_section
+    assert "relay_v2.py" in u8_section
```
<!-- END_GIT_DIFF -->

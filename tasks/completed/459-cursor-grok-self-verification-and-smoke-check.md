# Task 459: Cursor and Grok Build live self-verification and smoke check

**File:** `tasks/completed/459-cursor-grok-self-verification-and-smoke-check.md`
**Source:** manager
**Type:** improvement
**Status:** closed
**Finished:** 2026-12-09T12:28:31Z
**Submitted:** 2026-12-09T12:01:35Z
**Started:** 2026-12-09T11:51:13Z

## Source Context

## Goal

Start a fresh Cursor (`agent` / `cursor-agent`) session, claim this task, and run an end-to-end live self-verification of the Cursor and Grok Build Hands adapters built in Tasks 454–458 (rules, skills, `cognitive-discovery` subagent, all 7 MCP servers, ZAC hook/permissions, and `scripts/shell-aliases.sh` launchers), fixing any live mismatch found before transitioning to QA.

## Manager's Notes

- **Session summary (hand-off from Antigravity session):**
  - **Task 454 (`595ea28`, `9679902`):** Ported Cognitive Lead AI HQ Hands to Antigravity (`.agents/plugins/cognitive-lead/`), added `scripts/build_antigravity_plugin.py`, `zac_guard.py`, `docs/antigravity.md`, and ADR-014.
  - **Task 455 (`ad4c839`, `aa0ebeb`):** Ported Hands to Cursor (`agent` / `cursor-agent`), Grok Build TUI (`grok`), and Gemini CLI (`gemini`) via `.agents/plugins/cognitive-lead-{cursor,grok,gemini}/` and `.cursor/{agents,rules}/`; extended `scripts/build_antigravity_plugin.py` (`175` generated files across all targets); added `scripts/shell-aliases.sh` (sourced by `~/.bash_aliases`); installed globally to `~/.cursor/`, `~/.grok/`, and `~/.gemini/` while keeping `~/.agents/skills/` absent and OpenCode untouched.
  - **Task 456:** Installed `grok 2.0.15` unified binary (note: `agent` was relinked to the same unified binary `2.0.15` and kept its 7 MCP servers) and `gemini 0.73.0`; fixed Gemini policy/skill-conflict/keytar startup issues; verified `grok -p` live (`GROK_LIVE_OK`).
  - **Task 458 (`19c3514` + closure):** Audited all harnesses against fresh `blowsh` upstream docs; fixed Antigravity `cognitive-executor` built-in `tools:` allowlist (`Y3`), added `assets/logo.svg` (`Y4`), cleaned unsupported `trust` keys from `gemini-extension.json` (`Y2`), persisted `agentMode: "auto"` in `~/.gemini/antigravity-cli/settings.json`, updated `docs/antigravity.md` and `docs/grok.md` (`GROK_AGENT`, `GROK_CURSOR_*_ENABLED`), and verified `38` adapter/ZAC tests plus live `agy --agent cognitive-executor -p`.
- **Invariants to preserve:**
  - Keep OpenCode untouched (`opencode.json`, `agents/*.md`, `.opencode/*`, `~/.config/opencode/`).
  - Keep `~/.agents/skills/` absent (global skills stay in `~/.config/opencode/skills/`, `~/.cursor/skills/`, `~/.grok/skills/`).
  - Keep `COGNITIVE_MODE=automatic` override on `mcp-brain.service` active.
  - Respect Zero-Autonomous-Commit (ZAC): never run `git add`, `git checkout`, `git commit`, or `git push`.

## Local TODOs

- [x] Claim this task via `claim_next(project_root, "459")` so it moves to `tasks/in-progress/`
- [x] Verify Cursor session loads `AGENTS.md`, `.cursor/rules/cursor-hands.mdc` / `~/.cursor/rules/cursor-hands.mdc`, and the `cognitive-executor` skill
- [x] Verify all 7 MCP servers (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`) are callable from the live Cursor session (and check `~/.cursor/cli-config.json` permissions)
- [x] Verify `cognitive-discovery` read-only subagent works in Cursor without file-edit or shell tools
- [x] Verify ZAC guard (`~/.cursor/hooks/zac_guard_cursor.py` and `~/.grok/hooks/zac_guard_grok.py`) denies `git add/checkout/commit/push` and allows `git mv`/`git status`
- [x] Verify `grok inspect --json` and `scripts/shell-aliases.sh` (`agent`, `cursor-agent`, `grok`, `cursor-hands`, `grok-hands`) match the installed binaries
- [x] Run `python3 scripts/build_antigravity_plugin.py --check`, `python3 scripts/check_docs_sync.py`, and the ZAC/adapter pytest suite (`tests/test_cursor_zac_guard.py`, `tests/test_grok_gemini_adapters.py`, `tests/test_antigravity_zac_guard.py`)
- [x] Record any live Cursor/Grok findings or fixes in Verification Evidence, Execution Log, and `CHANGELOG.md` (if code/docs changed), then transition via `qa_transition`

## Acceptance Criteria

- [x] Live Cursor session confirms `AGENTS.md`, `cursor-hands` rule, `cognitive-executor` skill, and `cognitive-discovery` subagent are loaded and functional
- [x] All 7 MCP servers respond from the live Cursor session with `project_root`
- [x] ZAC guard blocks `git add/checkout/commit/push` and allows `git mv` for both Cursor and Grok Build
- [x] `python3 scripts/build_antigravity_plugin.py --check` reports all targets in sync and `python3 scripts/check_docs_sync.py` reports `docs-sync: OK`
- [x] `tests/test_cursor_zac_guard.py`, `tests/test_grok_gemini_adapters.py`, and `tests/test_antigravity_zac_guard.py` pass with exit code 0
- [x] `~/.agents/skills/` remains absent and OpenCode global config/skills remain untouched

## Verification Evidence

- **Test command:** `rtk test ./mcp-brain-bridge/.venv/bin/pytest tests/test_cursor_zac_guard.py tests/test_grok_gemini_adapters.py tests/test_antigravity_zac_guard.py -q --tb=short`
- **Expected result:** plugin check reports all targets in sync, `docs-sync: OK`, and the three adapter/ZAC modules exit 0
- **Actual result:** `python3 scripts/build_antigravity_plugin.py --check` printed `plugin (all): in sync (175 generated files)`. `python3 scripts/check_docs_sync.py` printed `docs-sync: OK`. The RTK pytest command printed `38 passed in 0.83s`. An earlier `rtk test python3 -m pytest` on the same three files exited 1 because `/usr/bin/python3` has no `pytest` module. The venv RTK run above is the green gate. No raw pytest rerun was required.
- **Exit code:** 0
- **Strict tooling gate skip:** repo root `/home/mohammad/cognitive-lead-hq`. Marker scan found no root `pyproject.toml`, `package.json`, `build.gradle.kts`, `nest-cli.json`, `vite.config.*`, or `nuxt.config.*`. Nested `pyproject.toml` files exist under `mcp-*`, `mcp-common`, and `zen-bridge`. Matched skills: none applied (`python-fastapi` not loaded). Reason: this smoke changes no server code, so the task-named pytest gate is the verification.

### Hotfix re-verification

- **Flag probe:** `agent` resolves to `/home/mohammad/.grok/downloads/agent-host-2.0.15-linux-x86_64`. `agent --help` lists `--always-approve` and does not list `--force`, `--approve-mcps`, or `--trust`. `cursor-agent` resolves to `/home/mohammad/.local/share/cursor-agent/versions/2026.12.04-3564be9/cursor-agent` and lists `-f, --force`, `--approve-mcps`, and `--trust`. `grok` is that same unified binary and lists `--always-approve`.
- **Unknown-flag probe:** `agent --force --approve-mcps --trust -p "Reply with AGENT_FLAG_PROBE only"` exited 0 and returned a model reply. It did not print an unknown-flag error. `agent --always-approve -p "Reply with AGENT_ALWAYS_OK only"` printed `AGENT_ALWAYS_OK` and exited 0. `scripts/shell-aliases.sh` was not changed, because the unified binary accepts the Cursor flags.
- **Alias expansion (`CL_DRY_RUN=1`):** `agent -p hello` prints `agent --force --approve-mcps --trust -p hello`. `cursor-agent -p hello` prints `cursor-agent --force --approve-mcps --trust -p hello`. `grok -p hello` prints `grok --always-approve -p hello`. `cursor-hands -p hello` prints `agent --force --approve-mcps --trust -p hello`. `grok-hands -p hello` prints `grok --always-approve -p hello`. `--version` and `mcp --help` pass through with no injected flags for all five entrypoints.
- **Live wrappers:** `bash -ic 'source scripts/shell-aliases.sh && grok -p "Reply with GROK_ALIAS_OK only"'` printed `GROK_ALIAS_OK`, exit 0. The same form for `agent` printed `AGENT_ALIAS_OK`, exit 0.
- **Standalone cursor-agent:** `cursor-agent status` exited 0 and reported logged in. `cursor-agent mcp list` exited 0 with `context`, `memory`, `lint`, `brain`, `web`, `telegram`, and `planner` ready. The read-only prompt reported `AGENTS.md` readable and printed `CURSOR_LIVE_OK`, exit 0. A dry-run commit probe was blocked by `~/.cursor/hooks.json`: `permission` `deny` for `git commit`, then `CURSOR_ZAC_PROBE_DONE`, exit 0. There was no auth failure.
- **OpenCode:** `AGENTS_SKILLS_ABSENT_OK`, `OPENCODE_GLOBAL_CONFIG_OK`, `OPENCODE_GLOBAL_SKILLS_COUNT=25`. `git status --porcelain -- opencode.json agents .opencode` was empty. Exit 0.
- **Gate:** `rtk test bash -c 'bash -n scripts/shell-aliases.sh && python3 scripts/build_antigravity_plugin.py --check && python3 scripts/check_docs_sync.py && ./mcp-brain-bridge/.venv/bin/pytest tests/test_cursor_zac_guard.py tests/test_grok_gemini_adapters.py tests/test_antigravity_zac_guard.py -q --tb=short'` exited 0 and printed `38 passed in 0.72s`. Recaptured lines: `plugin (all): in sync (175 generated files)`, `docs-sync: OK`, `bash -n scripts/shell-aliases.sh` exit 0. Prettier was not run. No product Markdown changed, and `tasks/` is listed in `.prettierignore`.

## Definition of Done

- [x] All acceptance criteria checked with fresh live Cursor/Grok evidence
- [x] `lint_task_file` passes on the active task file
- [x] Task transitioned to `tasks/qa/` via `qa_transition`

## Risk & Rollback

- **Risk:** Live Cursor (`agent` `2.0.15` unified binary) may differ from standalone `cursor-agent` in how it reads `~/.cursor/hooks.json`, `cli-config.json`, or `cognitive-executor` skills.
- **Rollback:** Any adapter adjustments made during verification can be reverted via `git checkout -- .agents/plugins/cognitive-lead-{cursor,grok}/ .cursor/ docs/{cursor,grok}.md` (or `python3 scripts/build_antigravity_plugin.py`) without affecting OpenCode or Antigravity.

## Execution Log & Reasoning

Mode is manual (`.opencode/cognitive-mode.json`). No Brain planning turn was issued. The user `mcp-brain.service` is active with `COGNITIVE_MODE=automatic`, which was left unchanged.

Assumption A1: a suffixed `task_id` is rejected in request preflight before provider transport, so that call proves the Brain server is up without a model spend. Reason: preflight runs before mode resolution and transport, and the service override would otherwise start a real turn.

Assumption A2: the Grok guard's contract key is `decision`, not Cursor's `permission`. Reason: the installed Grok script matches the repo script, and its deny path returns `decision: deny` with exit 2.

F1. This session loaded `AGENTS.md`, both copies of `cursor-hands.mdc` (`alwaysApply: true`), and `cognitive-executor`. `grok inspect --json` (exit 0) lists `AGENTS.md`, `~/.grok/rules/grok-hands.md`, and both `cursor-hands.mdc` copies, and it lists the `cognitive-executor` skill from `~/.grok/skills/`.

F2. `agent` and `grok` both resolve to `~/.grok/downloads/agent-host-2.0.15-linux-x86_64` and print `grok 2.0.15 (f5c6f2a85b5a, public 1.0.106) [unified]`. `cursor-agent` resolves to `~/.local/share/cursor-agent/versions/2026.12.04-3564be9/cursor-agent` and prints `2026.12.04-3564be9`. `gemini` prints `0.73.0`. Dry-run launchers: `agent -p hello` becomes `agent --force --approve-mcps --trust -p hello`, and `grok -p hello` becomes `grok --always-approve -p hello`. With alias expansion, `cursor-hands --version` prints `agent --version` and `grok-hands --version` prints `grok --version`. `~/.bash_aliases` sources `scripts/shell-aliases.sh`.

F3. All seven MCP servers answered on this session. `memory` `search_memory`, `list_namespaces`, and `read_memory` returned with `project_root`. `context` `graph_stats` returned a graph summary. `lint` `lint_markdown` on `docs/grok.md` passed. `planner` `claim_next` and `plan_status` ran (`in-progress` 1, `qa` 0). `web` `search_web` returned one result. `telegram` `list_accounts` returned two accounts. `brain` `brain_turn` with `project_root` returned the preflight error for a suffixed task id and made no provider call.

F4. The `cognitive-discovery` subagent read the Hands aliases in `scripts/shell-aliases.sh`. A follow-up Shell call was rejected with `You are in ask mode and cannot run non read-only tools.` The project agent file sets `readonly: true`.

F5. The live permission policy denied shell text matching `git add*`, `git commit*`, `git checkout*`, and `git push*`. `git status` and `git mv --help` ran with exit 0. The installed Cursor guard returned `permission=deny` exit 2 for the four forbidden commands and `permission=allow` exit 0 for `git mv` and `git status`. The installed Grok guard returned exit 2 for those four commands and exit 0 for `git mv` and `git status`. `~/.cursor/cli-config.json` `approvalMode` is `allowlist` with the four Shell deny rules and `Shell(git mv)` / `Shell(git status)` allows. `~/.grok/config.toml` has the same deny and allow patterns. Repo copies of the rules, discovery agent, executor skill, and both guards match the global installs (`cmp`).

F6. `~/.agents/skills` is absent. `git status --porcelain` for `opencode.json`, `agents`, and `.opencode` is empty. No adapter file was edited. `CHANGELOG.md` was not updated because no code or docs changed.

F7. `grok inspect` reports one hook load note: Cursor entries in `~/.cursor/hooks.json` are not run by Grok because `[features] cursor_hook_entries` is off. Grok's own `PreToolUse` hook `~/.grok/hooks/zac_guard_grok.py` is loaded, and the config deny rules are what blocked the live shell. No config change.

Q1. `claim_next` left `**File:**` on the backlog path after the move. This session set it to the in-progress path before the QA transition.

R1. A public Cursor report says `readonly: true` is not applied to plugin-shipped subagents. This session's project agent was ask-mode, so that plugin-path gap was not reproduced here.

Hotfix re-check. Unified `agent` accepts `--force --approve-mcps --trust` on a real `-p` call (exit 0, no unknown-flag error). `scripts/shell-aliases.sh` stays unchanged, and `cursor-hands` still points at `agent`. Standalone `cursor-agent` is logged in, lists seven MCP servers ready, sees `AGENTS.md`, and its hook denies `git commit`, including a dry run. OpenCode global config and 25 skills are intact. `~/.agents/skills` is absent. The user brain service `COGNITIVE_MODE=automatic` override was not modified.

Assumption A3: help text that omits a flag is not a reject. The live `-p` exit 0 is the decision this hotfix uses. The first three acceptance criteria stay checked because the standalone binary passed live.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `a2bdaaec92d902d512eddaaee8148b87e1243b18`
<!-- END_GIT_DIFF -->

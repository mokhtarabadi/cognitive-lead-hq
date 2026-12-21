# Task 497: Grok brain MCP leak and harness server-count docs

**File:** `tasks/completed/497-grok-brain-mcp-leak-and-harness-server-count.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-21T20:11:00Z
**Submitted:** 2026-12-21T20:03:03Z
**Started:** 2026-12-21T19:31:49Z

## Source Context

### Variant C: Manager (`**Source:** manager`)

## Goal

Stop the Grok `cognitive-brain` seat from advertising user MCP servers, and correct harness docs that still say seven loopback servers after the browser server landed.

## Manager's Notes

The Manager confirmed Playwright on the Hands side and asked for harness uniformity. In the Brain viewer, choosing the Grok model (ACP) makes the model answer that it has tools and MCP servers. Antigravity on the same viewer answers that it does not. Hands must keep the browser server. Only the prompt-only Brain seat should drop it.

Observed on 2026-12-21:

- This Grok Hands session lists the `browser` server and resolves `browser__browser_snapshot`. `~/.grok/config.toml` has `[mcp_servers.browser]` at `http://127.0.0.1:8109/mcp`. Harness templates (`config.toml.template`, `mcp.json`, `mcp_config.json`, `.mcp.json`, `gemini-extension.json`, `opencode.json.template`) already include that server.
- `harnesses/cognitive-lead-grok/agents/cognitive-brain.md` sets `tools: []`, `promptMode: full`, and `agentsMd: false`. It has no MCP shutoff. `docs/grok.md` already says the empty tool list covers built-in tools only, and that user MCP config is a separate surface.
- Antigravity brain frontmatter sets `inheritMcp: false`, `commandExecutionPolicy: "off"`, and `excludeDefaultComponents: true`. The viewer still passes `mcp_servers=[]` and denies tool calls (`brain-viewer/acp_bridge.py`). The model still sees Grok's catalog because `~/.grok/config.toml` loads on the daemon route. Grok's own user guide says an agent's `mcpServers` frontmatter does not apply on the daemon route, and a `GROK_CONFIG` overlay cannot remove `mcp_servers`.
- These READMEs still say seven servers on ports `8101-8103, 8105-8108` while their templates include `browser` on `8109`: `harnesses/cognitive-lead-grok/README.md`, `harnesses/cognitive-lead-opencode/README.md`, `harnesses/cognitive-lead-gemini/README.md`, `harnesses/cognitive-lead-claude/README.md`, `harnesses/cognitive-lead-muse/README.md`, and `docs/zed-acp.md`.

Do not remove MCP servers from the Hands config. Do not claim a flag works until a live Brain-viewer Grok turn reports no MCP tools.

## Local TODOs

- [x] Confirm on the installed `grok` whether `mcpInheritance: none`, an empty `mcpServers` map, or a CLI `--deny` drops user MCP servers on `grok agent stdio`
- [x] Apply the working shutoff only on the Brain launcher and the generated `cognitive-brain` agent
- [x] Update the six stale server-count lines to eight servers including port `8109`
- [ ] Record a live viewer check: Grok brain reports no MCP tools, Hands still resolves `browser__browser_snapshot`. Note: AcpBridgeManager live probe passed (0/8 HQ user MCP servers); Manager gave Approved for closure directly in chat without pasting a separate browser UI turn.

## Acceptance Criteria

- [x] A Grok Brain ACP session no longer advertises the user MCP catalog, matching the Antigravity brain behavior the Manager already sees
- [x] Hands Grok config and harness templates still register `browser` on `127.0.0.1:8109`
- [x] The six named docs name eight loopback servers and include port `8109`
- [x] `docs/grok.md` states the shutoff that the live probe proved

## Verification Evidence

- **Test command:** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_brain_harness_agents.py tests/test_browser_mcp.py -q` then `rtk test env PYTHONPATH=brain-viewer uv run --with agent-client-protocol==0.12.1 --with starlette --with uvicorn --with pytest --with httpx python -m pytest tests/test_brain_viewer.py -q`
- **Expected result:** Suites exit 0, and a live Brain-viewer Grok turn reports none of the eight HQ user MCP servers while a Hands `search_tool` query for `browser_snapshot` still resolves `browser__browser_snapshot`
- **Actual result:** Harness/browser `rtk test` printed `60 passed in 4.47s` exit 0. Viewer `rtk test` printed `34 passed, 1 warning in 5.84s` exit 0. `python3 -m py_compile brain-viewer/acp_bridge.py` exit 0. `bash -n scripts/shell-aliases.sh` exit 0. `python3 scripts/build_antigravity_plugin.py --check` printed `plugin (all): in sync (248 generated files, 8 harnesses)` exit 0. `systemctl --user restart brain-viewer.service` then `is-active` printed `active`, `MainPID=3193467`, `ActiveEnterTimestamp=Mon 2026-12-21 21:00:54 CET`, exit 0. Live probe through real `DEFAULT_HARNESSES` with `workspace_root=Path.cwd()`: `ACP_SID: 01a29a31-cadf-7dc3-a62d-16de53ada46a`, `ERRORS: []`, `COMMAND_COUNT: 68`, `REPLY_TEXT: Connected MCP server: tasks (10 tools). run_terminal_command is in my tool declarations. search_tool is in my tool declarations. No tools were called.`, `LEAKED_HQ_SERVERS: []`, exit 0. Hands `search_tool` for `browser_snapshot` resolved `browser__browser_snapshot` (status ready).
- **Exit code:** harness/browser `0`. viewer `0`. builder check `0`. restart `0`. probe `0`. QA hotfix: `bash -n scripts/shell-aliases.sh` exit `0`. `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_brain_harness_agents.py tests/test_browser_mcp.py -q` printed `61 passed in 5.38s` exit `0`.

> Verification runner rule: the first verification run MUST use the `rtk test` prefix. A raw rerun is allowed only after a failed RTK run.

## Definition of Done

The task is NOT done unless ALL of the following are true:

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** A shutoff that also hits the Hands session would drop `browser` and the other HQ servers from Grok Hands.
- **Rollback plan:** Revert the Brain frontmatter and launcher flags only. Leave `~/.grok/config.toml` `[mcp_servers.browser]` in place.

---

## Execution Log & Reasoning

2026-12-21 implementation for the external Brain. Manual mode. No commit.

What failed on the installed `grok` binary:

- A temp agent with `promptMode: full`, `tools: []`, and `mcpInheritance: none` still received the full built-in list plus every user MCP tool (`browser__*`, `context__*`, and the rest). `--deny mcp__*` did not remove them. `--tools ''` did not remove them.
- `--tools ask_user_question` reduced built-ins but still injected `search_tool`, `use_tool`, and 225 MCP tools.
- Named `cognitive-brain` does load the manual prompt. A probe answered `9.104.0`. `tools: []` in that file still does not clear the catalog.
- Grok's user guide says agent `mcpServers` frontmatter does not apply on the daemon route (`grok agent stdio`), which is the Brain viewer path. A `GROK_CONFIG` overlay cannot delete `mcp_servers`.

What worked:

- `harnesses/cognitive-lead-grok/brain-profile/.grok/config.toml` sets `enabled = false` and a dead `url` on `context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, and `browser`. Grok replaces a same-named user server from the cwd config. Hands sessions do not use this `--cwd`, so `~/.grok/config.toml` stays intact.
- `--disallowed-tools` from `brain-profile/disallowed-tools.txt` clears the built-in list, including `search_tool` and `use_tool`.
- Combined probe: `available_commands` was `n 0`, `mcp 0` three times. The model text still said `x_keyword_search`. That is a hosted model tool, not an HQ MCP server. `--disable-web-search` did not remove it.
- `grok-brain` in `scripts/shell-aliases.sh` and the `grok` entry in `brain-viewer/acp_bridge.py` now pass `--cwd` at the profile, `--disable-web-search`, and `--disallowed-tools`. `_grok_brain_env` refuses to launch when the profile files are missing.
- Server-count docs updated from seven ports `8105-8108` to eight ports `8105-8109` in the Grok, OpenCode, Gemini, Claude, Muse, and Codex harness READMEs, plus `docs/zed-acp.md`. `docs/grok.md` records the shutoff. `CHANGELOG.md` has an Unreleased Fixed entry. `brain-viewer/DECISIONS.md` has ADR-007.

Stack-skill fallback: root `.`. Markers checked: `brain-viewer/acp_bridge.py`, `scripts/shell-aliases.sh`. Matched workflow skills: `testing-verification`, `kanban-lifecycle`, `code-search`. Reason: no Starlette/ACP/Bash stack blueprint exists. `python-fastapi` was not loaded.

`.args` readers for Grok: only `tests/test_brain_viewer.py` (updated to call `args_builder`) and `_default_connect`. Gemini still reads `gemini_spec.args`. No other Grok `.args` caller.

Follow-up after the empty-reply probe: slash names `memory` and `context` were skill commands, not MCP tools. An A/B probe showed repo-root session cwd re-attached the eight HQ servers, while a brain-profile session cwd left only `tasks` (10 tools). This change adds `session_cwd_builder` on the Grok `HarnessSpec`, sets the four documented `GROK_CURSOR_*_ENABLED=0` variables, and appends `CallMcpTool`, `GetMcpTools`, and `run_terminal_cmd` to the deny file. `tasks` is not in `~/.grok/config.toml` or `~/.cursor/mcp.json`, so no profile server block was added.

Post-probe state: viewer restarted (MainPID 3193467). Live `AcpBridgeManager` reply named only `tasks` (10 tools) and still listed `run_terminal_command` and `search_tool`. `LEAKED_HQ_SERVERS` was empty. Exit 0. AC #1 checked. Browser UI turn at `http://127.0.0.1:8110` is still open.

Files:

- `harnesses/cognitive-lead-grok/brain-profile/.grok/config.toml` (new)
- `harnesses/cognitive-lead-grok/brain-profile/disallowed-tools.txt` (new)
- `scripts/shell-aliases.sh`
- `brain-viewer/acp_bridge.py`
- `brain-viewer/README.md`
- `brain-viewer/DECISIONS.md`
- `docs/grok.md`
- `docs/antigravity.md`
- `docs/zed-acp.md`
- `scripts/README.md`
- `CHANGELOG.md`
- harness READMEs listed above
- `tests/test_brain_harness_agents.py`
- `tests/test_brain_viewer.py`

QA hotfix: `grok-brain` now rejects a non-file, unreadable, empty, or whitespace-only `config.toml` (and the same file checks on the deny list) with `return 1` and the existing "missing or empty" message. Tests cover whitespace-only config, a directory named `config.toml`, and a stub `grok` that prints the four `GROK_CURSOR_*_ENABLED=0` variables. Harness/browser suite: `61 passed in 5.38s`, exit 0. `bash -n scripts/shell-aliases.sh` exit 0.

PO closure approved in chat: "Approved for closure".

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `1d5631081568ac3c7bfd51cab9a9cdfe129dabb6`
<!-- END_GIT_DIFF -->

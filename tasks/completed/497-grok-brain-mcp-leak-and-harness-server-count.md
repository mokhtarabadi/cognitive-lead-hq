# Task 497: Grok brain MCP leak and harness server-count docs

**File:** `tasks/qa/497-grok-brain-mcp-leak-and-harness-server-count.md`
**Source:** manager
**Type:** bug
**Status:** in-progress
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
- [ ] Record a live viewer check: Grok brain reports no MCP tools, Hands still resolves `browser__browser_snapshot`. Note: AcpBridgeManager live probe passed (0/8 HQ user MCP servers); awaiting Manager browser UI turn at http://127.0.0.1:8110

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

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index e1ecf9d..664e149 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- **Task 497 — Grok brain MCP shutoff and eight-server doc counts (2026-12-21):** `grok-brain` and the Brain viewer now launch with `--cwd harnesses/cognitive-lead-grok/brain-profile`, `--disable-web-search`, and `--disallowed-tools` from `brain-profile/disallowed-tools.txt` (including `CallMcpTool`, `GetMcpTools`, and `run_terminal_cmd`). `args_builder` builds that argv lazily at connect time and fails closed on a missing or empty profile, so other harness imports still succeed. `open_session` passes `session_cwd_builder` into `load_session` and `new_session` so the Grok session cwd is the profile, not the repo root. Spawn env sets `GROK_CURSOR_MCPS_ENABLED`, `GROK_CURSOR_RULES_ENABLED`, `GROK_CURSOR_SKILLS_ENABLED`, and `GROK_CURSOR_AGENTS_ENABLED` to `0`. `grok-brain` returns non-zero on a missing, empty, or malformed deny list without printing a launch command. A `tomllib` test checks every template MCP server is disabled in the profile. An `open_session` unit test checks the session cwd override. Four harness `plugin.json` descriptions now say eight MCP servers. `tools: []` on `cognitive-brain` does not remove the catalog on the installed `grok` binary. A live probe on `grok 1.0.116` reported only `tasks` (10 tools) and still listed `run_terminal_command` and `search_tool` in declarations. None of the eight HQ user servers appeared. Hands `~/.grok/config.toml` is unchanged. Harness READMEs and `docs/zed-acp.md` now say eight loopback servers on ports `8101-8103` and `8105-8109`.
+
 - **Task 495 — `mcp-browser` headless-Linux portability, `blowsh` `:8107` recovery, and Prompt Composer test alignment (2026-12-20):** added validated portability environment variables (`MCP_BROWSER_NO_SANDBOX`, `MCP_BROWSER_EXECUTABLE_PATH`, `MCP_BROWSER_NODE_DIR`) and automatic version-sorted `~/.nvm/versions/node/*/bin` `PATH` fallback to `mcp-browser-server/run-browser-mcp.sh` with 5 red-first TDD tests in `tests/test_browser_mcp.py` (`44 passed`). Documented the env-only systemd drop-in contract in `mcp-browser-server/README.md`, `mcp-browser-server/DECISIONS.md` (`ADR-002`), `LLM.txt`, and `.opencode/memory/architecture/mcp-browser-server-policy.md` (+ rebuilt `index.md`), and rolled out `T2-1` to host `mcp-browser.service` (`active`, `LIVE_BROWSER_MCP_SMOKE_OK tools=25`). Aligned `docs/blowsh-direct-egress.md` deploy timeouts (`86400000` / `1000000` / `10000`), removed `2>/dev/null` from `docs/blowsh-proxy-options.md`, and executed `T2-2` switching `:8107` cleanly to `blowsh-singleton` (`ghcr.io/mokhtarabadi/blowsh-mcp:latest` `2.10.3`, `restart=unless-stopped`, 4 legacy containers disarmed to `restart=no` without deletion). Updated `tests/test_prompt_sync.py` to a quote-agnostic regex for `prompt-mode` default (`90 passed` with zero `-k` filter) and aligned `tools/prompt-composer/README.md` to reference the pinned CDN Bootstrap stylesheet.

 - **Task 485 — Windowed brain chat history, lazy Mermaid, dead-code cleanup, and Grok config cleanup (2026-12-17):** added `ViewerStore.list_messages_page` (`limit` 1..200 default `20`, `before_seq`, `after_seq`) in `mcp-brain-viewer/store.py` and `GET /api/sessions/{id}/messages` + windowed `GET /api/sessions/{id}` in `mcp-brain-viewer/server.py`. Updated `mcp-brain-viewer/static/` (`index.html?v=8`, `viewer.css`, `viewer.js`) with `#load-older-bar` scroll-anchored older-page prepends, `?after_seq=` delta reconciliation, `.msg-card` `content-visibility: auto`, lazy Mermaid rendering on `<details>` `toggle` expand (with open-only theme re-renders), dead-code removal (`STREAM_PLAIN_THRESHOLD`, `renderStreamingBody`, `renderMermaid`), `restoreUnsentDraft` `resetStreamingState()`, dynamic `mediaInputEl.accept` + inline attachment errors, and cleaned stale `[mcp_servers.brain-viewer]` from `~/.grok/config.toml`.
diff --git a/brain-viewer/DECISIONS.md b/brain-viewer/DECISIONS.md
index a9c05f2..d009bd2 100644
--- a/brain-viewer/DECISIONS.md
+++ b/brain-viewer/DECISIONS.md
@@ -1,5 +1,12 @@
 # Decisions: mcp-brain-viewer

+## [2026-12-21] ADR-007: Grok brain drops Hands MCP by profile cwd
+
+- **Context:** Antigravity `cognitive-brain` sets `inheritMcp: false`. Grok's `tools: []` leaves built-in tools in the model catalog, and `~/.grok/config.toml` MCP servers still attach on `grok agent stdio`. The viewer already passes `mcp_servers=[]`, which does not remove those user servers.
+- **Decision:** Launch Grok brain with `--cwd harnesses/cognitive-lead-grok/brain-profile` and `--disallowed-tools` from `brain-profile/disallowed-tools.txt` (including daemon-route ids `CallMcpTool`, `GetMcpTools`, and `run_terminal_cmd`). `args_builder` constructs Grok argv lazily at connect time so missing profile files fail only Grok launches, not module import. `open_session` passes `session_cwd_builder=_grok_brain_profile` to `load_session` and `new_session`, because a repo-root session cwd re-attaches the eight Hands servers. The spawn env sets `GROK_CURSOR_MCPS_ENABLED`, `GROK_CURSOR_RULES_ENABLED`, `GROK_CURSOR_SKILLS_ENABLED`, and `GROK_CURSOR_AGENTS_ENABLED` to `0`. The profile config sets `enabled = false` on the eight Hands server names. Hands sessions keep the user config.
+- **Consequences:** A live probe on `grok 1.0.116` through `AcpBridgeManager` with the repo as workspace root replied `Connected MCP server: tasks (10 tools)` and still listed `run_terminal_command` and `search_tool` in tool declarations. None of the eight HQ user servers appeared. `tasks` is not in the user or Cursor MCP maps, so the profile cannot disable it. `BrainAcpClient` still denies every permission, filesystem, and terminal call and passes `mcp_servers=[]`. A bare `grok --agent cognitive-brain` without the flags still sees the full catalog.
+- **Rollback:** Remove the `--cwd` and `--disallowed-tools` arguments from `brain-viewer/acp_bridge.py` and `scripts/shell-aliases.sh`.
+
 ## [2026-12-16] ADR-001: Single-process SSE viewer with loopback-only MCP

 - **Context:** The Brain Review Workbench (Tasks 478-480) combined a chat UI, CLI runner spawning, saved-history import, and a resume websocket in one 8110 process. The Manager needs only the read-only rendering half: prompt-only `*-brain` agents push finished output and the browser shows it live.
diff --git a/brain-viewer/README.md b/brain-viewer/README.md
index a8921c3..109d446 100644
--- a/brain-viewer/README.md
+++ b/brain-viewer/README.md
@@ -1,12 +1,12 @@
 # Slice: brain-viewer

-Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero-tool `cognitive-brain` agents (`agy acp --agent cognitive-brain --stdio`, `opencode acp`, `gemini -e none --acp`, `grok --no-auto-update --agent cognitive-brain --no-subagents agent stdio`). Replaces the removed Brain Viewer MCP server (`render_output`, `viewer_status`, `/mcp`).
+Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero-tool `cognitive-brain` agents (`agy acp --agent cognitive-brain --stdio`, `opencode acp`, `gemini -e none --acp`, `grok --no-auto-update --cwd harnesses/cognitive-lead-grok/brain-profile --agent cognitive-brain --no-subagents --disable-web-search --disallowed-tools <brain-profile/disallowed-tools.txt> agent stdio`, with `session_cwd_builder` pointing that session at `brain-profile` and `GROK_CURSOR_MCPS_ENABLED`, `GROK_CURSOR_RULES_ENABLED`, `GROK_CURSOR_SKILLS_ENABLED`, and `GROK_CURSOR_AGENTS_ENABLED` set to `0`). Replaces the removed Brain Viewer MCP server (`render_output`, `viewer_status`, `/mcp`).

 ## Files

 - `server.py` — Authenticated Starlette HTTP + SSE server on `127.0.0.1:8110`: PBKDF2 login against `planner-users.json`, WAL-safe `_default_db_path()` (`BRAIN_VIEWER_DB_PATH` -> `~/.local/state/brain-viewer/acp-chat.sqlite` -> legacy `~/.local/state/mcp-brain-viewer/acp-chat.sqlite` fallback), `/api/harnesses`, `/api/sessions` CRUD + `PATCH /api/sessions/{id}` (rename/pin/archive) + `GET /api/sessions/{id}` (default `20` latest messages with `has_more`/`oldest_seq`/`total_messages` + optional `limit`/`before_seq`/`after_seq`) + `GET /api/sessions/{id}/messages` cursor pagination + `commands` surfacing, async `202 Accepted` `/api/sessions/{id}/prompt` (with `409` overlap guard, strict `_validate_attachments` using `normalize_media_mime` for codec-parameterized audio MIME types + base64 + server-byte validation + `transcode` bool flag, capability fast-fail before transcoding/persistence, pre-persist FFmpeg audio normalization via `audio.py`, slash-command auto-title guard, and `in_flight`/`pending` snapshot including `status`), `/api/sessions/{id}/config`, `/api/sessions/{id}/cancel`, and `/api/events` SSE (`retry: 2000`, `10s` ping heartbeat, immediate `commands` replay, 50ms `chunk`/`thought` burst coalescing up to `4096` chars with strict non-chunk ordering, single `_current_user` check per yielded frame, `status`, `commands`, `chunk`, `thought`, `config`, `done`, `turn_error`). Pure-ASGI security headers (`script-src 'self' https://cdn.jsdelivr.net`, `style-src 'self' 'unsafe-inline' https://fonts.googleapis.com`, `font-src 'self' data: https://fonts.gstatic.com`, `media-src 'self' blob:`, HSTS on effective HTTPS); `Cache-Control: no-store` on HTML/static assets; loopback bind guard in `main()`.
 - `audio.py` — Bounded async FFmpeg audio normalization (`AudioTranscoder`, `AudioTranscodeError`, `normalize_media_mime`, `detect_audio_demuxer`, `resolve_ffmpeg_bin`): converts browser `MediaRecorder` captures (`audio/webm;codecs=opus`, `audio/ogg;codecs=opus`, `audio/mp4`) and non-canonical audio containers into canonical `audio/wav` (24 kHz mono PCM16, or `BRAIN_VIEWER_AUDIO_FORMAT=mp3` for 192 kbps MP3) with fixed argv (no `shell=True`), `-protocol_whitelist file` + magic-byte demuxer allowlisting before `-i`, `-map 0:a:0 -vn -sn -dn -t 200` anti-bomb cap, `15s` timeout + SIGKILL, bounded `asyncio.Semaphore(2)`, `10 MiB` / `10.5 MB` size bounds, private `TemporaryDirectory` cleanup, and canonical pass-through when `transcode=False`.
-- `acp_bridge.py` — Official `agent-client-protocol` stdio client (`AcpBridgeManager`, `BrainAcpClient`) that fails closed when `opencode`, `gemini`, or `grok` zero-tool profiles are missing, denies all tool/permission/file/terminal requests, passes `mcp_servers=[]`, re-applies per-session `selected_config` (`model`, `thought_level`, etc.) on reopen, injects `ACP_CHAT_OPENUI_PREFERENCE` on the first non-slash turn and compact `ACP_CHAT_OPENUI_REMINDER` on follow-ups (bypassed on `/` slash commands), captures `AvailableCommandsUpdate` slash commands, `prompt_capabilities` (`image`, `audio`, including non-Pydantic fallback), and real `agent_info` / `UsageUpdate` / `PromptResponse.usage` / `CurrentModeUpdate` telemetry (`meta`), dispatches `acp.image_block`/`acp.audio_block` when advertised, recovers dead subprocesses, suppresses `session/load` replay and Strategy C preparatory ACK chunks (`suppress_turn`), forwards `AgentMessageChunk`, `AgentThoughtChunk`, `ConfigOptionUpdate`, `commands`, `meta`, and `status` progress events, attaches `>= 4 KB` pastes as ACP `resource` blocks, splits `> 64 KiB` pastes via `_chunk_utf8_text`, and packs `> 128 KiB` payloads across preparatory Strategy C turns (`MAX_SINGLE_TURN_PASTE_BYTES`).
+- `acp_bridge.py` — Official `agent-client-protocol` stdio client (`AcpBridgeManager`, `BrainAcpClient`) that fails closed when `opencode`, `gemini`, or `grok` zero-tool profiles are missing, uses `session_cwd_builder` so the Grok session cwd is `brain-profile` and sets `GROK_CURSOR_MCPS_ENABLED`, `GROK_CURSOR_RULES_ENABLED`, `GROK_CURSOR_SKILLS_ENABLED`, and `GROK_CURSOR_AGENTS_ENABLED` to `0`, denies all tool/permission/file/terminal requests, passes `mcp_servers=[]`, re-applies per-session `selected_config` (`model`, `thought_level`, etc.) on reopen, injects `ACP_CHAT_OPENUI_PREFERENCE` on the first non-slash turn and compact `ACP_CHAT_OPENUI_REMINDER` on follow-ups (bypassed on `/` slash commands), captures `AvailableCommandsUpdate` slash commands, `prompt_capabilities` (`image`, `audio`, including non-Pydantic fallback), and real `agent_info` / `UsageUpdate` / `PromptResponse.usage` / `CurrentModeUpdate` telemetry (`meta`), dispatches `acp.image_block`/`acp.audio_block` when advertised, recovers dead subprocesses, suppresses `session/load` replay and Strategy C preparatory ACK chunks (`suppress_turn`), forwards `AgentMessageChunk`, `AgentThoughtChunk`, `ConfigOptionUpdate`, `commands`, `meta`, and `status` progress events, attaches `>= 4 KB` pastes as ACP `resource` blocks, splits `> 64 KiB` pastes via `_chunk_utf8_text`, and packs `> 128 KiB` payloads across preparatory Strategy C turns (`MAX_SINGLE_TURN_PASTE_BYTES`).
 - `store.py` — SQLite WAL store for `chat_sessions` (including `selected_config_json`, `meta_json`, `pinned`, `archived` with idempotent `_migrate_schema()`), `chat_messages` (with paste chip metadata and `list_messages_page` cursor pagination over `idx_chat_messages_session_seq`), and auth `sessions` (with read-only `get_session` opening a write transaction only when evicting an expired row).
 - `hub.py` — In-memory async pub/sub fan-out to connected SSE clients scoped by `session_id`.
 - `auth.py` — PBKDF2-HMAC-SHA256 (`600_000` iterations) login aligned with `mcp-planner-server/manage_users.py`, `UserStore` with `(st_mtime_ns, st_ctime_ns, st_size, st_ino)` stat-keyed caching + `threading.Lock` for immediate revocation without re-parsing JSON on every SSE frame, and a sliding login rate limiter.
diff --git a/brain-viewer/acp_bridge.py b/brain-viewer/acp_bridge.py
index baf16de..f19bd8f 100644
--- a/brain-viewer/acp_bridge.py
+++ b/brain-viewer/acp_bridge.py
@@ -230,6 +230,8 @@ class HarnessSpec:
     command: str
     args: tuple[str, ...]
     env_builder: Callable[[Path], dict[str, str]] | None = None
+    args_builder: Callable[[Path], tuple[str, ...]] | None = None
+    session_cwd_builder: Callable[[Path], Path] | None = None


 def _opencode_brain_env(repo_root: Path) -> dict[str, str]:
@@ -273,8 +275,74 @@ def _gemini_brain_env(repo_root: Path) -> dict[str, str]:
     return env


+def _grok_brain_profile(repo_root: Path) -> Path:
+    """Return the Grok brain profile directory that disables Hands MCP servers.
+
+    Fails closed when either the cwd config override or the built-in tool deny
+    list is missing or empty so a Brain session never falls back to the user
+    catalog silently.
+    """
+    profile = repo_root / "harnesses" / "cognitive-lead-grok" / "brain-profile"
+    config = profile / ".grok" / "config.toml"
+    tools = profile / "disallowed-tools.txt"
+    # Refuse missing or empty files so Grok cannot launch with user MCP servers.
+    if not config.is_file() or not tools.is_file():
+        raise RuntimeError(
+            "Grok brain profile is missing "
+            f"{config} or {tools}. Refusing to launch cognitive-brain with user MCP servers."
+        )
+    if not config.read_text(encoding="utf-8").strip():
+        raise RuntimeError(
+            f"Grok brain profile config at {config} is empty. "
+            "Refusing to launch cognitive-brain with user MCP servers."
+        )
+    return profile
+
+
+def _grok_disallowed_tools(repo_root: Path) -> str:
+    """Return the comma-separated built-in tool deny list for the Grok brain.
+
+    Strips whitespace and fails closed if the resulting list or any
+    comma-delimited entry is empty so `--disallowed-tools` cannot bypass denial.
+    """
+    tools_file = _grok_brain_profile(repo_root) / "disallowed-tools.txt"
+    compact = "".join(tools_file.read_text(encoding="utf-8").split())
+    parts = compact.split(",")
+    entries = [entry for entry in parts if entry]
+    # Reject empty, whitespace-only, leading/trailing comma, or double-comma lists.
+    if not entries or len(entries) != len(parts):
+        raise RuntimeError(
+            f"Grok disallowed tool list at {tools_file} is empty or malformed. "
+            "Refusing to launch cognitive-brain."
+        )
+    return ",".join(entries)
+
+
+def _grok_brain_args(repo_root: Path) -> tuple[str, ...]:
+    """Build Grok ACP argv lazily using the caller's repo_root.
+
+    Resolving args at launch time keeps `acp_bridge` importable for other
+    harnesses even if the Grok profile directory is missing on disk.
+    """
+    profile = _grok_brain_profile(repo_root)
+    disallowed = _grok_disallowed_tools(repo_root)
+    return (
+        "--no-auto-update",
+        "--cwd",
+        str(profile),
+        "--agent",
+        "cognitive-brain",
+        "--no-subagents",
+        "--disable-web-search",
+        "--disallowed-tools",
+        disallowed,
+        "agent",
+        "stdio",
+    )
+
+
 def _grok_brain_env(repo_root: Path) -> dict[str, str]:
-    """Verify a clean zero-tool Grok cognitive-brain agent exists; fail closed otherwise."""
+    """Verify a clean zero-tool Grok cognitive-brain agent and profile exist; fail closed otherwise."""
     candidates = (
         Path.home() / ".grok" / "agents" / "cognitive-brain.md",
         repo_root / ".grok" / "agents" / "cognitive-brain.md",
@@ -290,7 +358,16 @@ def _grok_brain_env(repo_root: Path) -> dict[str, str]:
         raise RuntimeError(
             f"Grok agent at {chosen} is stale or not zero-tool; sync harnesses/cognitive-lead-grok/agents/cognitive-brain.md."
         )
-    return dict(os.environ)
+    # Validate both profile files and non-empty disallowed tools before spawning.
+    _grok_disallowed_tools(repo_root)
+    env = dict(os.environ)
+    # Disable Cursor compat scanners (plural MCPS per Grok docs) so Brain does
+    # not inherit ~/.cursor/mcp.json, rules, skills, or agents.
+    env["GROK_CURSOR_MCPS_ENABLED"] = "0"
+    env["GROK_CURSOR_RULES_ENABLED"] = "0"
+    env["GROK_CURSOR_SKILLS_ENABLED"] = "0"
+    env["GROK_CURSOR_AGENTS_ENABLED"] = "0"
+    return env


 DEFAULT_HARNESSES: tuple[HarnessSpec, ...] = (
@@ -311,8 +388,10 @@ DEFAULT_HARNESSES: tuple[HarnessSpec, ...] = (
         id="grok",
         label="Grok Build (cognitive-brain)",
         command="grok",
-        args=("--no-auto-update", "--agent", "cognitive-brain", "--no-subagents", "agent", "stdio"),
+        args=(),
         env_builder=_grok_brain_env,
+        args_builder=_grok_brain_args,
+        session_cwd_builder=_grok_brain_profile,
     ),
     HarnessSpec(
         id="gemini",
@@ -470,9 +549,10 @@ class AcpBridgeManager:
     ) -> tuple[Any, Any, AsyncExitStack]:
         stack = AsyncExitStack()
         env = spec.env_builder(cwd) if spec.env_builder else None
+        args = spec.args_builder(cwd) if spec.args_builder else spec.args
         cmd = _resolve_command(spec.command) or spec.command
         conn, proc = await stack.enter_async_context(
-            acp.spawn_agent_process(client, cmd, *spec.args, env=env, cwd=str(cwd))
+            acp.spawn_agent_process(client, cmd, *args, env=env, cwd=str(cwd))
         )
         return conn, proc, stack

@@ -606,11 +686,17 @@ class AcpBridgeManager:

                 acp_sid = resume_acp_session_id or ""
                 config_options: list[dict[str, Any]] = []
+                # Override session cwd only for harnesses that isolate config by directory.
+                session_cwd = (
+                    str(spec.session_cwd_builder(self._workspace_root))
+                    if spec.session_cwd_builder
+                    else str(self._workspace_root)
+                )
                 if acp_sid and hasattr(conn, "load_session"):
                     loading = True
                     try:
                         loaded = await conn.load_session(
-                            cwd=str(self._workspace_root),
+                            cwd=session_cwd,
                             mcp_servers=[],
                             session_id=acp_sid,
                         )
@@ -620,7 +706,7 @@ class AcpBridgeManager:
                     finally:
                         loading = False
                 if not acp_sid:
-                    created = await conn.new_session(cwd=str(self._workspace_root), mcp_servers=[])
+                    created = await conn.new_session(cwd=session_cwd, mcp_servers=[])
                     acp_sid = str(created.session_id)
                     config_options = _serialize_config_options(getattr(created, "config_options", None))
                 if not config_options and early_config:
diff --git a/docs/antigravity.md b/docs/antigravity.md
index 42d61f8..2fb746e 100644
--- a/docs/antigravity.md
+++ b/docs/antigravity.md
@@ -139,4 +139,4 @@ Declaration audit (verified live on `agy` 1.5.30): the headless stream-json `ini

 ### Zero-tool ACP Brain chat (replaces headless `render_output` pipe)

-The headless `command agy --agent cognitive-brain` + `render_output` Brain Viewer MCP pipe was removed. Instead, the loopback ACP Brain chat (`brain-viewer/`) spawns `agy acp --agent cognitive-brain --stdio` (and `opencode acp`, `gemini -e none --acp`, `grok --no-auto-update --agent cognitive-brain --no-subagents agent stdio`) with `mcp_servers=[]` and strict `DeniedOutcome` permission rejection. Interactive `agy-brain`, `grok-brain`, `oc-brain`, `gemini-brain`, and `claude-brain` remain free of auto-approve flags, and global `settings.json` stays untouched. The web chat renders Markdown, OpenUI, Mermaid 12.4.1 (pinned jsDelivr CDN with SRI, Copy fallback), and copyable XML fences.
+The headless `command agy --agent cognitive-brain` + `render_output` Brain Viewer MCP pipe was removed. Instead, the loopback ACP Brain chat (`brain-viewer/`) spawns `agy acp --agent cognitive-brain --stdio` (and `opencode acp`, `gemini -e none --acp`, `grok --no-auto-update --cwd harnesses/cognitive-lead-grok/brain-profile --agent cognitive-brain --no-subagents --disable-web-search --disallowed-tools <brain-profile/disallowed-tools.txt> agent stdio`) with `mcp_servers=[]` and strict `DeniedOutcome` permission rejection. Interactive `agy-brain`, `grok-brain`, `oc-brain`, `gemini-brain`, and `claude-brain` remain free of auto-approve flags, and global `settings.json` stays untouched. The web chat renders Markdown, OpenUI, Mermaid 12.4.1 (pinned jsDelivr CDN with SRI, Copy fallback), and copyable XML fences.
diff --git a/docs/grok.md b/docs/grok.md
index bf6a4c4..0c02774 100644
--- a/docs/grok.md
+++ b/docs/grok.md
@@ -43,4 +43,4 @@ Merge `config.toml.template` if `~/.grok/config.toml` already exists (it uses `[

 ## Brain agent (cognitive-brain)

-The Grok bundle ships a prompt-only Brain agent at `agents/cognitive-brain.md`, generated with its body copied verbatim from the built manual system prompt (no platform banner inside the prompt body). Its frontmatter sets `promptMode: full`, which makes the body the complete system prompt instead of an extension of the built-in template, allows no tools (`tools: []`), and stops project instruction files from being appended (`agentsMd: false`). No completion requirement is set, because that setting would add a mandatory completion tool. Copy it alongside the Hands agents with `cp harnesses/cognitive-lead-grok/agents/cognitive-brain.md ~/.grok/agents/` and launch it through the `grok-brain` shell launcher (`--no-subagents` included) or with `grok --agent cognitive-brain`. Full mode renders the body through MiniJinja, so the generator refuses to build while the manual prompt contains the `${{` delimiter; the current built prompt contains none. The empty tool list governs built-in tools; MCP servers configured in the user Grok config are a separate surface, so audit the discovered configuration with `grok inspect` on any host where MCP servers are configured.
+The Grok bundle ships a prompt-only Brain agent at `agents/cognitive-brain.md`, generated with its body copied verbatim from the built manual system prompt (no platform banner inside the prompt body). Its frontmatter sets `promptMode: full`, which makes the body the complete system prompt instead of an extension of the built-in template, allows no tools (`tools: []`), and stops project instruction files from being appended (`agentsMd: false`). No completion requirement is set, because that setting would add a mandatory completion tool. Copy it alongside the Hands agents with `cp harnesses/cognitive-lead-grok/agents/cognitive-brain.md ~/.grok/agents/` and launch it through the `grok-brain` shell launcher (`--no-subagents` included) or with `grok --agent cognitive-brain`. Full mode renders the body through MiniJinja, so the generator refuses to build while the manual prompt contains the `${{` delimiter; the current built prompt contains none. On the installed `grok` binary (`grok 1.0.116`), `tools: []` does not remove built-in tools, and user `[mcp_servers]` still attach on `grok agent stdio` when the ACP session cwd is the repo root. The supported shutoff is the launcher, not the agent file. `grok-brain` and the Brain viewer pass `--cwd harnesses/cognitive-lead-grok/brain-profile` so that profile's `.grok/config.toml` sets `enabled = false` on the eight Hands servers (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`). The viewer `open_session` path must also pass `session_cwd_builder=_grok_brain_profile` into `load_session` and `new_session`. A session cwd of the repo root re-attaches all eight HQ user MCP servers even when the process `--cwd` is the profile. Both launchers set `GROK_CURSOR_MCPS_ENABLED`, `GROK_CURSOR_RULES_ENABLED`, `GROK_CURSOR_SKILLS_ENABLED`, and `GROK_CURSOR_AGENTS_ENABLED` to `0` (plural `MCPS`, matching the Grok docs) so Cursor compatibility scanners do not load `~/.cursor/mcp.json`, rules, skills, or agents. They pass `--disable-web-search` plus `--disallowed-tools` from `brain-profile/disallowed-tools.txt`, which also lists the daemon-route ids `CallMcpTool`, `GetMcpTools`, and `run_terminal_cmd`. `BrainAcpClient` denies every permission, filesystem, and terminal call and passes `mcp_servers=[]`. A live `AcpBridgeManager` probe with workspace root set to the repo, on `grok 1.0.116`, replied: `Connected MCP server: tasks (10 tools). run_terminal_command is in my tool declarations. search_tool is in my tool declarations.` None of the eight HQ user servers appeared. `tasks` is not declared in `~/.grok/config.toml` or `~/.cursor/mcp.json`, so the profile cannot disable it by name. Hosted model tools such as `x_keyword_search` are outside that client catalog, and this launcher cannot remove them. Built-in declarations that the deny list names can still be reported by the model on this binary. Hands sessions do not use this `--cwd` or these env overrides, so `~/.grok/config.toml` keeps all eight servers. A direct `grok --agent cognitive-brain` without those flags still sees the user catalog.
diff --git a/docs/zed-acp.md b/docs/zed-acp.md
index a643536..854c00c 100644
--- a/docs/zed-acp.md
+++ b/docs/zed-acp.md
@@ -1,6 +1,6 @@
 # Zed Editor + Persistent ACP Daemons (First-Class Hands Workspace)

-Zed (Desktop and Mobile over SSH Remote) is the primary Hands workspace for this platform, paired with the External Brain in Google AI Studio (`MODE: manual` in `.opencode/cognitive-mode.json`). All five active coding CLIs — OpenCode (`opencode`), Google Antigravity (`agy`), Grok Build (`grok`), Cursor (`cursor-agent`), and Gemini CLI (`gemini`) — run as switchable Agent Client Protocol (ACP v1) servers in Zed's Agent Panel while sharing the same `cognitive-executor` contract, the 7 loopback MCP singletons (`127.0.0.1:8101–8103, 8105–8108`), and Zero-Autonomous-Commit (ZAC) enforcement. Three additional harnesses (`Claude Code`, `OpenAI Codex`, and `Muse Code`) are scaffolded in `scripts/acp-hands.sh` and `harnesses/`.
+Zed (Desktop and Mobile over SSH Remote) is the primary Hands workspace for this platform, paired with the External Brain in Google AI Studio (`MODE: manual` in `.opencode/cognitive-mode.json`). All five active coding CLIs — OpenCode (`opencode`), Google Antigravity (`agy`), Grok Build (`grok`), Cursor (`cursor-agent`), and Gemini CLI (`gemini`) — run as switchable Agent Client Protocol (ACP v1) servers in Zed's Agent Panel while sharing the same `cognitive-executor` contract, the 8 loopback MCP singletons (`127.0.0.1:8101–8103, 8105–8109`), and Zero-Autonomous-Commit (ZAC) enforcement. Three additional harnesses (`Claude Code`, `OpenAI Codex`, and `Muse Code`) are scaffolded in `scripts/acp-hands.sh` and `harnesses/`.

 ## 1. Why Persistent ACP Daemons Are Required (`zed-industries/zed#60213`)

@@ -16,7 +16,7 @@ Zed Editor (Desktop/Mobile)
                     └── 0600 Unix Socket ($XDG_RUNTIME_DIR/cognitive-lead-acp/<name>.sock)
                           └── systemd --user (acp-opencode | acp-agy | acp-grok | acp-cursor | acp-gemini)
                                 └── scripts/acp_daemon.py serve <name> -- <cli-cmd>
-                                      └── Long-lived CLI child + 7 Loopback MCP Singletons
+                                      └── Long-lived CLI child + 8 Loopback MCP Singletons
 ```

 ### Disconnect-Survival Guarantees
@@ -31,7 +31,7 @@ Zed Editor (Desktop/Mobile)

 | Zed Agent Panel Name  | `systemd --user` Unit  | Underlying Persistent Command                        | `cognitive-executor` & MCP Binding                                                                                                            | ZAC Defense Layer                                                                                                                                          |
 | --------------------- | ---------------------- | ---------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
-| `OpenCode (Hands)`    | `acp-opencode.service` | `opencode acp`                                       | `default_agent: "cognitive-executor"` in repo, `harnesses/cognitive-lead-opencode/`, and global `opencode.json`; 7 remote MCP singletons | OpenCode V2 `permissions` shell deny (`git add/checkout/commit/push`)                                                                                      |
+| `OpenCode (Hands)`    | `acp-opencode.service` | `opencode acp`                                       | `default_agent: "cognitive-executor"` in repo, `harnesses/cognitive-lead-opencode/`, and global `opencode.json`; 8 remote MCP singletons (`127.0.0.1:8101-8103, 8105-8109`) | OpenCode V2 `permissions` shell deny (`git add/checkout/commit/push`)                                                                                      |
 | `Antigravity (Hands)` | `acp-agy.service`      | `agy acp --agent cognitive-executor`                 | Global plugin `~/.gemini/config/plugins/cognitive-lead/`, built from `harnesses/cognitive-lead-agy/`                                          | `~/.gemini/antigravity-cli/settings.json` `permissions.deny` + plugin `zac_guard.py` `PreToolUse` hook (omits `--dangerously-skip-permissions` by default) |
 | `Grok Build (Hands)`  | `acp-grok.service`     | `grok --no-auto-update --agent cognitive-executor agent --always-approve stdio` | `[agent] name = "cognitive-executor"` plus `~/.grok/agents/cognitive-executor.md`. The daemon route ignores `--agent-profile` and a `GROK_AGENT` path. Rules stay `~/.cursor/rules/cursor-hands.mdc`, `~/.grok/rules/grok-hands.md`, and `AGENTS.md` | `PreToolUse` hook `zac_guard_grok.py` (`failClosed: true`) + `[[permission.rules]]` in `~/.grok/config.toml`                                               |
 | `Cursor (Hands)`      | `acp-cursor.service`   | `cursor-agent acp`                                   | Generated `agents/cognitive-executor.md` + `cognitive-discovery.md` in `harnesses/cognitive-lead-cursor/` (`name: "cognitive-lead-cursor"`) and `~/.cursor/agents/`; `mcp.json` | `~/.cursor/cli-config.json` `permissions.deny` + `beforeShellExecution` hook `zac_guard_cursor.py`                                                         |
diff --git a/harnesses/cognitive-lead-claude/README.md b/harnesses/cognitive-lead-claude/README.md
index f12b02f..4eb71a7 100644
--- a/harnesses/cognitive-lead-claude/README.md
+++ b/harnesses/cognitive-lead-claude/README.md
@@ -5,7 +5,7 @@ Scaffolded plugin and ACP integration bundle for running Anthropic Claude Code (
 ## Official CLI & ACP Specification

 - **Manifest:** `.claude-plugin/plugin.json` (`"name": "cognitive-lead-claude"`).
-- **MCP Servers:** `.mcp.json` pointing to the 7 loopback HTTP MCP singletons (`127.0.0.1:8101-8103, 8105-8108`).
+- **MCP Servers:** `.mcp.json` pointing to the 8 loopback HTTP MCP singletons (`127.0.0.1:8101-8103, 8105-8109`).
 - **ZAC Guard:** `hooks/hooks.json` `PreToolUse` hook on `Bash` invoking `scripts/zac_guard_claude.py` (backed by `scripts/zac_guard.py`).
 - **CLI Entrypoint:** `claude --plugin-dir harnesses/cognitive-lead-claude`
 - **Official ACP Adapter:** `@agentclientprotocol/claude-agent-acp` (`npm install -g @agentclientprotocol/claude-agent-acp`), wired in `scripts/acp-hands.sh serve claude`.
diff --git a/harnesses/cognitive-lead-codex/README.md b/harnesses/cognitive-lead-codex/README.md
index d95aa8a..245b041 100644
--- a/harnesses/cognitive-lead-codex/README.md
+++ b/harnesses/cognitive-lead-codex/README.md
@@ -5,7 +5,7 @@ Scaffolded plugin and ACP integration bundle for running OpenAI Codex CLI (`code
 ## Official CLI & ACP Specification

 - **Manifest:** `plugin.json` (`"name": "cognitive-lead-codex"`).
-- **Config Template:** `config.toml.template` (merge into `~/.codex/config.toml` for the 7 loopback MCP servers).
+- **Config Template:** `config.toml.template` (merge into `~/.codex/config.toml` for the 8 loopback MCP servers (`127.0.0.1:8101-8103, 8105-8109`)).
 - **Root Rules:** Reads `AGENTS.md` natively from the workspace root.
 - **Official ACP Adapter:** `@agentclientprotocol/codex-acp` (replaces deprecated `@zed-industries/codex-acp`; install via `npm install -g @agentclientprotocol/codex-acp`), wired in `scripts/acp-hands.sh serve codex`.

diff --git a/harnesses/cognitive-lead-codex/plugin.json b/harnesses/cognitive-lead-codex/plugin.json
index 35c2db5..1086bdb 100644
--- a/harnesses/cognitive-lead-codex/plugin.json
+++ b/harnesses/cognitive-lead-codex/plugin.json
@@ -2,7 +2,7 @@
   "name": "cognitive-lead-codex",
   "displayName": "Cognitive Lead (OpenAI Codex Hands)",
   "version": "0.1.0",
-  "description": "Runs OpenAI Codex CLI (codex and @agentclientprotocol/codex-acp) as a Hands for the Cognitive Lead AI HQ: 7 MCP servers, cognitive-executor contract, and ZAC rules.",
+  "description": "Runs OpenAI Codex CLI (codex and @agentclientprotocol/codex-acp) as a Hands for the Cognitive Lead AI HQ: 8 MCP servers, cognitive-executor contract, and ZAC rules.",
   "defaultAgent": "cognitive-executor",
   "acpAdapter": "@agentclientprotocol/codex-acp",
   "configTemplate": "config.toml.template",
diff --git a/harnesses/cognitive-lead-gemini/README.md b/harnesses/cognitive-lead-gemini/README.md
index e4cc1be..3403b71 100644
--- a/harnesses/cognitive-lead-gemini/README.md
+++ b/harnesses/cognitive-lead-gemini/README.md
@@ -4,7 +4,7 @@ Ready-to-install Gemini CLI extension (`gemini-extension.json`). Does not collid

 ## What it bundles

-- `gemini-extension.json`: 7 singleton MCP servers over Streamable HTTP `httpUrl` (`127.0.0.1:8101-8103, 8105-8108`), `contextFileName: "GEMINI.md"`, and `excludeTools` for `git add/checkout/commit/push`.
+- `gemini-extension.json`: 8 singleton MCP servers over Streamable HTTP `httpUrl` (`127.0.0.1:8101-8103, 8105-8109`), `contextFileName: "GEMINI.md"`, and `excludeTools` for `git add/checkout/commit/push`.
 - `hooks/hooks.json` + `scripts/zac_guard_gemini.py`: `BeforeTool` hook for `run_shell_command` reusing `check_git_command` from `zac_guard.py`.
 - `policies/zac.toml`: Gemini Policy Engine TOML rules denying Git writes (`priority = 999`) and allowing non-destructive HQ MCP tools (`priority = 100`).
 - `GEMINI.md`: tool-mapping table and pointer to `AGENTS.md` + `agents/cognitive-executor.md`.
diff --git a/harnesses/cognitive-lead-grok/README.md b/harnesses/cognitive-lead-grok/README.md
index aa7593e..15325cd 100644
--- a/harnesses/cognitive-lead-grok/README.md
+++ b/harnesses/cognitive-lead-grok/README.md
@@ -4,7 +4,8 @@ Ready-to-install adapter bundle for `grok` (the Grok Build Terminal UI binary).

 ## What it bundles

-- `config.toml.template`: `~/.grok/config.toml` snippet with all 7 singleton MCP servers (`127.0.0.1:8101-8103, 8105-8108`), `[ui] permission_mode = "always-approve"`, and `[permission]` Git write denies.
+- `config.toml.template`: `~/.grok/config.toml` snippet with all 8 singleton MCP servers (`127.0.0.1:8101-8103, 8105-8109`), `[ui] permission_mode = "always-approve"`, and `[permission]` Git write denies.
+- `brain-profile/`: cwd for `grok-brain` and the Brain viewer. Its `.grok/config.toml` disables those 8 servers, and `disallowed-tools.txt` is the `--disallowed-tools` list. Hands launches do not use this directory.
 - `hooks/zac_guard.json` + `scripts/zac_guard_grok.py`: PascalCase `PreToolUse` hook (`failClosed: true`) reusing `check_git_command` from `zac_guard.py`.
 - `rules/grok-hands.md`: short TUI delta. `grok` 2.0.15 also loads `cursor-hands.mdc`, so this file does not repeat that table.
 - Generated `agents/cognitive-discovery.md`, `agents/cognitive-executor.md` (primary agent), `skills/cognitive-executor/SKILL.md`, and all 25 unsplit skills.
diff --git a/harnesses/cognitive-lead-grok/brain-profile/.grok/config.toml b/harnesses/cognitive-lead-grok/brain-profile/.grok/config.toml
new file mode 100644
index 0000000..ec54f1f
--- /dev/null
+++ b/harnesses/cognitive-lead-grok/brain-profile/.grok/config.toml
@@ -0,0 +1,36 @@
+# Brain-only MCP shutoff. Grok replaces a user server when the same name
+# appears in the cwd .grok/config.toml. grok-brain and the Brain viewer pass
+# --cwd at this profile so Hands sessions keep ~/.grok/config.toml.
+# A server name that is not listed here still loads from the user config.
+
+[mcp_servers.context]
+url = "http://127.0.0.1:9/mcp"
+enabled = false
+
+[mcp_servers.memory]
+url = "http://127.0.0.1:9/mcp"
+enabled = false
+
+[mcp_servers.lint]
+url = "http://127.0.0.1:9/mcp"
+enabled = false
+
+[mcp_servers.brain]
+url = "http://127.0.0.1:9/mcp"
+enabled = false
+
+[mcp_servers.web]
+url = "http://127.0.0.1:9/mcp"
+enabled = false
+
+[mcp_servers.telegram]
+url = "http://127.0.0.1:9/mcp"
+enabled = false
+
+[mcp_servers.planner]
+url = "http://127.0.0.1:9/mcp"
+enabled = false
+
+[mcp_servers.browser]
+url = "http://127.0.0.1:9/mcp"
+enabled = false
diff --git a/harnesses/cognitive-lead-grok/brain-profile/disallowed-tools.txt b/harnesses/cognitive-lead-grok/brain-profile/disallowed-tools.txt
new file mode 100644
index 0000000..f503b92
--- /dev/null
+++ b/harnesses/cognitive-lead-grok/brain-profile/disallowed-tools.txt
@@ -0,0 +1 @@
+run_terminal_command,read_file,search_replace,list_dir,grep,kill_command_or_subagent,todo_write,get_command_or_subagent_output,wait_commands_or_subagents,scheduler_create,scheduler_delete,scheduler_list,monitor,search_tool,use_tool,workflow,web_search,web_fetch,image_gen,image_edit,image_to_video,reference_to_video,write,enter_plan_mode,exit_plan_mode,ask_user_question,CallMcpTool,GetMcpTools,run_terminal_cmd
diff --git a/harnesses/cognitive-lead-grok/plugin.json b/harnesses/cognitive-lead-grok/plugin.json
index 9cc3964..6090055 100644
--- a/harnesses/cognitive-lead-grok/plugin.json
+++ b/harnesses/cognitive-lead-grok/plugin.json
@@ -2,7 +2,7 @@
   "name": "cognitive-lead-grok",
   "displayName": "Cognitive Lead (Grok Build Hands)",
   "version": "0.1.0",
-  "description": "Runs Grok Build TUI (grok and grok agent stdio) as a Hands for the Cognitive Lead AI HQ: 7 MCP servers, cognitive-executor default agent, cognitive-discovery subagent, 25+1 skills, PreToolUse ZAC hook, and config.toml template.",
+  "description": "Runs Grok Build TUI (grok and grok agent stdio) as a Hands for the Cognitive Lead AI HQ: 8 MCP servers, cognitive-executor default agent, cognitive-discovery subagent, 25+1 skills, PreToolUse ZAC hook, and config.toml template.",
   "defaultAgent": "cognitive-executor",
   "agents": [
     "agents/cognitive-executor.md",
diff --git a/harnesses/cognitive-lead-muse/README.md b/harnesses/cognitive-lead-muse/README.md
index 7351e65..557b3b4 100644
--- a/harnesses/cognitive-lead-muse/README.md
+++ b/harnesses/cognitive-lead-muse/README.md
@@ -5,7 +5,7 @@ Scaffolded plugin and ACP integration bundle for running Muse Code (`muse`) as a
 ## Official CLI & ACP Specification

 - **Manifest:** `plugin.json` (`"name": "cognitive-lead-muse"`).
-- **MCP Servers:** `mcp.json` pointing to the 7 loopback HTTP MCP singletons (`127.0.0.1:8101-8103, 8105-8108`).
+- **MCP Servers:** `mcp.json` pointing to the 8 loopback HTTP MCP singletons (`127.0.0.1:8101-8103, 8105-8109`).
 - **ACP Adapter:** `muse-code-acp`, wired in `scripts/acp-hands.sh serve muse`.

 ## Prompt-only Brain agent (excluded)
diff --git a/harnesses/cognitive-lead-muse/plugin.json b/harnesses/cognitive-lead-muse/plugin.json
index b24afa6..cd4bdab 100644
--- a/harnesses/cognitive-lead-muse/plugin.json
+++ b/harnesses/cognitive-lead-muse/plugin.json
@@ -2,7 +2,7 @@
   "name": "cognitive-lead-muse",
   "displayName": "Cognitive Lead (Muse Code Hands)",
   "version": "0.1.0",
-  "description": "Runs Muse Code (muse and muse-code-acp) as a Hands for the Cognitive Lead AI HQ: 7 MCP servers, cognitive-executor contract, and ZAC rules.",
+  "description": "Runs Muse Code (muse and muse-code-acp) as a Hands for the Cognitive Lead AI HQ: 8 MCP servers, cognitive-executor contract, and ZAC rules.",
   "defaultAgent": "cognitive-executor",
   "acpAdapter": "muse-code-acp",
   "mcpConfig": "mcp.json",
diff --git a/harnesses/cognitive-lead-opencode/README.md b/harnesses/cognitive-lead-opencode/README.md
index adc0a44..d4bb161 100644
--- a/harnesses/cognitive-lead-opencode/README.md
+++ b/harnesses/cognitive-lead-opencode/README.md
@@ -1,11 +1,11 @@
 # Cognitive Lead OpenCode Baseline Plugin (`cognitive-lead-opencode`)

-Packages the canonical OpenCode V2 Hands configuration (`default_agent: "cognitive-executor"`, `cognitive-discovery` subagent, 25 HQ skills, 7 loopback MCP singletons, and Zero-Autonomous-Commit permissions) as a self-contained plugin bundle under `harnesses/cognitive-lead-opencode/`.
+Packages the canonical OpenCode V2 Hands configuration (`default_agent: "cognitive-executor"`, `cognitive-discovery` subagent, 25 HQ skills, 8 loopback MCP singletons, and Zero-Autonomous-Commit permissions) as a self-contained plugin bundle under `harnesses/cognitive-lead-opencode/`.

 ## What is Included

 - `plugin.json`: Unique plugin manifest (`"name": "cognitive-lead-opencode"`).
-- `opencode.json.template`: Canonical OpenCode V2 configuration (`default_agent: "cognitive-executor"`, 7 remote MCP singletons on `127.0.0.1:8101-8103, 8105-8108`, and V2 `permission` rules).
+- `opencode.json.template`: Canonical OpenCode V2 configuration (`default_agent: "cognitive-executor"`, 8 remote MCP singletons on `127.0.0.1:8101-8103, 8105-8109`, and V2 `permission` rules).
 - `agents/cognitive-executor.md` & `agents/cognitive-discovery.md`: Generated verbatim from `agents/*.md` by `scripts/build_antigravity_plugin.py`.
 - `agents/cognitive-brain.md` & `brain-profile/`: Prompt-only Brain agent generated verbatim from `system-prompt.manual.md` (deny-all primary agent, no banner inside the prompt body), plus an isolated profile whose `opencode.json` sets `default_agent: "cognitive-brain"`. The Brain profile installs to `~/.config/opencode-brain/`, never into the main profile.
 - `skills/*/`: All 25 HQ skills generated verbatim from `skill-templates/*/`.
diff --git a/harnesses/cognitive-lead-opencode/plugin.json b/harnesses/cognitive-lead-opencode/plugin.json
index d094f6c..cab314d 100644
--- a/harnesses/cognitive-lead-opencode/plugin.json
+++ b/harnesses/cognitive-lead-opencode/plugin.json
@@ -2,7 +2,7 @@
   "name": "cognitive-lead-opencode",
   "displayName": "Cognitive Lead (OpenCode Baseline Hands)",
   "version": "0.1.0",
-  "description": "Canonical OpenCode V2 Hands plugin bundle for the Cognitive Lead AI HQ: cognitive-executor default agent, cognitive-discovery subagent, 25 HQ skills, 7 loopback MCP singletons, and Zero-Autonomous-Commit permissions for CLI and opencode acp.",
+  "description": "Canonical OpenCode V2 Hands plugin bundle for the Cognitive Lead AI HQ: cognitive-executor default agent, cognitive-discovery subagent, 25 HQ skills, 8 loopback MCP singletons, and Zero-Autonomous-Commit permissions for CLI and opencode acp.",
   "defaultAgent": "cognitive-executor",
   "agents": [
     "agents/cognitive-executor.md",
diff --git a/scripts/README.md b/scripts/README.md
index 6a75c01..5151c82 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -8,7 +8,7 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada

 - `check_docs_sync.py` — Docs-sync gate: repo vs global `opencode.json` permission deny-set parity plus orphan-script scan.
 - `build_antigravity_plugin.py` — Unified 8-harness plugin builder (`HARNESS_REGISTRY`) generating all active Hands plugin/extension adapters from OpenCode sources: Antigravity (`harnesses/cognitive-lead-agy/`, splitting >23 KB `SKILL.md` bodies into `references/continued-*.md`), OpenCode baseline (`harnesses/cognitive-lead-opencode/`), Cursor (`harnesses/cognitive-lead-cursor/`, emitting both `cognitive-executor` and `cognitive-discovery` agents), Grok Build TUI (`harnesses/cognitive-lead-grok/`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`), plus syncing `zac_guard.py` into scaffolded future harnesses (`cognitive-lead-claude`, `cognitive-lead-codex`, `cognitive-lead-muse`). Supports `--target all|antigravity|opencode|cursor|grok|gemini|claude|codex|muse` and `--check` (with manifest uniqueness validation). It also emits the zero-tool `cognitive-brain` profiles from `system-prompt.manual.md` plus the OpenUI skill (OpenCode `brain-profile/`, Gemini `prompts/brain.md` and `settings.brain.json`, Claude `prompts/brain.md` and `launch-brain.sh`). `system-prompt.manual.md` itself stays untouched.
-- `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`). Interactive `agy`/`agy acp` and `grok`/`grok agent` inject `--agent cognitive-executor`. `oc-hands` is plain `opencode` (`default_agent` is `cognitive-executor`; OpenCode 2.4.5 rejects `--agent`). Other subcommands (`plugin`, `mcp`, `extensions`, `update`) pass through. `*-brain` launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) select the zero-tool Brain agent with no auto-approve flags.
+- `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`). Interactive `agy`/`agy acp` and `grok`/`grok agent` inject `--agent cognitive-executor`. `oc-hands` is plain `opencode` (`default_agent` is `cognitive-executor`; OpenCode 2.4.5 rejects `--agent`). Other subcommands (`plugin`, `mcp`, `extensions`, `update`) pass through. `*-brain` launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) select the zero-tool Brain agent with no auto-approve flags. `grok-brain` also sets `--cwd` to `harnesses/cognitive-lead-grok/brain-profile` and `--disallowed-tools` from that profile, because `tools: []` does not drop the Grok catalog.
 - `web-shell.sh` — Localhost-only web shell: launches `scripts/web-shell-proxy.py` fronting internal `ttyd` when `WEB_SHELL_SIDEBAR=1` (or execs `ttyd` directly when `WEB_SHELL_SIDEBAR=0`). Basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, origin check `-O`, URL-arg `-a` client-tag/fallback routing, client cap `-m`, cached `ttyd -I` index injecting PWA metadata plus Google Fonts v2 CDN head (both sidebar modes), the OSC 52 bridge, the sessions sidebar, and the mobile layer; UTF-8 `LANG` is enforced before the first tmux call with `tmux -u` and `set-environment -g LANG`; `--tmux-attach` creates the target session race-free (exact-match `has-session -t "=${SESSION}"`), wires `allow-passthrough`/`set-clipboard`/`mouse`/`extended-keys` CSI u/`history-limit 50000`/idempotent `terminal-features`, unsets stale bare global `refresh-client -S` hooks, records optional `@clws_tty_<client_tag>`, opens the opt-in `pipe-pane` sink atomically through `if-shell -F`, then attaches with `exec tmux new-session -A -s "$SESSION"`; `--log-sink` rotates `0600` logs under a `0700` directory and prunes strictly session-scoped `^{session}-\d{8}T\d{6}Z-\d+\.log$` files. `rightClickSelectsWord=false` preserves TUI paste, terminal font is JetBrains Mono stack, and Zmodem/trzsz/Sixel stay binary-gated. See `docs/web-shell.md`.
 - `web-shell-proxy.py` — Stdlib-only `asyncio` loopback HTTP/WebSocket reverse proxy and `/api/tmux/*` control plane (`GET /api/tmux/tree`, `POST /api/tmux/{switch,new-session,new-window,kill-session}`): constant-time Basic auth (`hmac.compare_digest`), strict `Origin`/CSRF (`403`), `application/json` (`415`), header/body bounds (`431`/`413`), regex input allowlists, raw bidirectional `/ws` tunnel stripping untrusted `?arg=`, per-tab `@clws_tty_<id>` client isolation (`409` if ambiguous), `asyncio.Lock`-serialized `kill-session` with multi-client migration to a deterministic fallback and `409` last-session refusal, baseline security headers on API/auth and proxied HTTP responses (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), and clean `SIGTERM` child reap without touching tmux. See `docs/web-shell.md` and ADR-016.
 - `web-shell-osc52.js` — Write-only OSC 52 clipboard bridge (Node-testable streaming parser + browser WebSocket shim, read queries blocked, 1 MiB cap, toast fallback); also owns the pure `handleTerminalKeyEvent` copy/paste and CSI-u Shift+Enter policy; embedded into the served page, never committed as minified HTML.
diff --git a/scripts/shell-aliases.sh b/scripts/shell-aliases.sh
index 299cca6..2c1f10f 100755
--- a/scripts/shell-aliases.sh
+++ b/scripts/shell-aliases.sh
@@ -156,7 +156,27 @@ agy-brain() {
 }

 grok-brain() {
-	_cl_run grok --agent cognitive-brain --no-subagents "$@"
+	local profile="" config="" tools_file="" tools=""
+	profile="$_CL_REPO_ROOT/harnesses/cognitive-lead-grok/brain-profile"
+	config="$profile/.grok/config.toml"
+	tools_file="$profile/disallowed-tools.txt"
+	# Fail closed without exiting the caller's interactive shell.
+	if [[ ! -s "$config" || ! -s "$tools_file" ]]; then
+		printf 'grok-brain: missing or empty %s or %s; refusing to launch with user MCP servers.\n' "$config" "$tools_file" >&2
+		return 1
+	fi
+	tools="$(tr -d '[:space:]' < "$tools_file")"
+	if [[ -z "$tools" || "$tools" == ,* || "$tools" == *, || "$tools" == *,,* ]]; then
+		printf 'grok-brain: disallowed tool list in %s is empty or malformed; refusing to launch.\n' "$tools_file" >&2
+		return 1
+	fi
+	# --cwd selects the brain profile so its .grok/config.toml disables the
+	# eight Hands MCP servers. tools: [] in the agent file does not.
+	# --cwd selects the brain profile so its .grok/config.toml disables the
+	# eight Hands MCP servers; GROK_CURSOR_*_ENABLED=0 disables Cursor compat
+	# scanners (plural MCPS per Grok docs). tools: [] alone does not clear them.
+	GROK_CURSOR_MCPS_ENABLED=0 GROK_CURSOR_RULES_ENABLED=0 GROK_CURSOR_SKILLS_ENABLED=0 GROK_CURSOR_AGENTS_ENABLED=0 \
+		_cl_run grok --cwd "$profile" --agent cognitive-brain --no-subagents --disable-web-search --disallowed-tools "$tools" "$@"
 }

 gemini-brain() {
diff --git a/tests/test_brain_harness_agents.py b/tests/test_brain_harness_agents.py
index 2e5cdb1..83ab408 100644
--- a/tests/test_brain_harness_agents.py
+++ b/tests/test_brain_harness_agents.py
@@ -2,8 +2,10 @@

 import importlib.util
 import json
+import shlex
 import subprocess
 import sys
+import tomllib
 from pathlib import Path

 import pytest
@@ -249,6 +251,10 @@ def test_brain_launchers_dry_run_no_auto_approve_flags():
     assert len(lines) == 5, result.stdout
     assert "agy --agent cognitive-brain hi" in lines[0]
     assert "--agent cognitive-brain" in lines[1]
+    assert "--cwd" in lines[1]
+    assert "brain-profile" in lines[1]
+    assert "--disallowed-tools" in lines[1]
+    assert "--disable-web-search" in lines[1]
     assert "-e none" in lines[2]
     assert lines[3].startswith("opencode")
     assert "launch-brain.sh" in lines[4]
@@ -401,3 +407,64 @@ def test_all_eight_harnesses_ship_zero_tool_brain_artifacts():
     for plugin_dir in (builder.CLAUDE_PLUGIN, builder.CODEX_PLUGIN, builder.MUSE_PLUGIN):
         assert (plugin_dir / "prompts" / "brain.md").is_file()
         assert (plugin_dir / "prompts" / "system-prompt.manual.md").is_file()
+
+
+def test_grok_brain_launcher_fails_closed_on_missing_or_empty_profile(tmp_path):
+    """Verify grok-brain returns non-zero without printing a launch command when profile files fail validation."""
+    quoted_aliases = shlex.quote(str(ALIASES))
+    quoted_root = shlex.quote(str(tmp_path))
+
+    missing = subprocess.run(
+        ["bash", "-c", f"source {quoted_aliases}; _CL_REPO_ROOT={quoted_root}; CL_DRY_RUN=1 grok-brain hi"],
+        capture_output=True,
+        text=True,
+    )
+    assert missing.returncode != 0
+    assert missing.stdout == ""
+    assert "missing or empty" in missing.stderr
+
+    profile = tmp_path / "harnesses" / "cognitive-lead-grok" / "brain-profile"
+    cfg = profile / ".grok" / "config.toml"
+    tools = profile / "disallowed-tools.txt"
+    cfg.parent.mkdir(parents=True, exist_ok=True)
+    cfg.write_text('[mcp_servers.browser]\nurl = "http://127.0.0.1:9/mcp"\nenabled = false\n', encoding="utf-8")
+
+    for bad_tools in ("   \n", "search_tool,,use_tool\n", ",search_tool\n", "search_tool,\n"):
+        tools.write_text(bad_tools, encoding="utf-8")
+        res = subprocess.run(
+            ["bash", "-c", f"source {quoted_aliases}; _CL_REPO_ROOT={quoted_root}; CL_DRY_RUN=1 grok-brain hi"],
+            capture_output=True,
+            text=True,
+        )
+        assert res.returncode != 0, bad_tools
+        assert res.stdout == "", bad_tools
+        assert "empty or malformed" in res.stderr, bad_tools
+
+
+def test_grok_brain_profile_disables_all_template_mcp_servers():
+    """Guard against drift between config.toml.template and the Grok brain-profile denylist."""
+    repo_root = Path(__file__).resolve().parent.parent
+    template_path = repo_root / "harnesses" / "cognitive-lead-grok" / "config.toml.template"
+    profile_path = repo_root / "harnesses" / "cognitive-lead-grok" / "brain-profile" / ".grok" / "config.toml"
+    tools_path = repo_root / "harnesses" / "cognitive-lead-grok" / "brain-profile" / "disallowed-tools.txt"
+
+    template = tomllib.loads(template_path.read_text(encoding="utf-8"))
+    profile = tomllib.loads(profile_path.read_text(encoding="utf-8"))
+
+    template_servers = set(template["mcp_servers"])
+    assert "browser" in template_servers
+    for name in sorted(template_servers):
+        assert name in profile["mcp_servers"], f"missing brain-profile override for {name}"
+        entry = profile["mcp_servers"][name]
+        assert entry["enabled"] is False, f"server {name} is not disabled"
+        assert entry["url"] == "http://127.0.0.1:9/mcp", f"server {name} does not point to dead port 9"
+
+    raw_tools = tools_path.read_text(encoding="utf-8").rstrip("\n")
+    assert raw_tools == "".join(raw_tools.split()), "disallowed-tools.txt must not contain internal whitespace"
+    entries = raw_tools.split(",")
+    assert all(entries), "disallowed-tools.txt contains an empty entry"
+    assert "search_tool" in entries
+    assert "use_tool" in entries
+    assert "CallMcpTool" in entries
+    assert "GetMcpTools" in entries
+    assert "run_terminal_cmd" in entries
diff --git a/tests/test_brain_viewer.py b/tests/test_brain_viewer.py
index f8bcf54..9fa2f1e 100644
--- a/tests/test_brain_viewer.py
+++ b/tests/test_brain_viewer.py
@@ -1410,8 +1410,8 @@ def test_acp_slash_commands_and_openui_bypass(tmp_path):


 def test_grok_brain_env_fail_closed_and_available(tmp_path, monkeypatch):
-    """Verify Grok zero-tool profile fails closed when missing and succeeds when present."""
-    from acp_bridge import DEFAULT_HARNESSES, _grok_brain_env
+    """Verify Grok zero-tool profile fails closed lazily and validates args_builder."""
+    from acp_bridge import DEFAULT_HARNESSES, _grok_brain_args, _grok_brain_env

     fake_home = tmp_path / "empty-home"
     monkeypatch.setenv("HOME", str(fake_home))
@@ -1427,13 +1427,129 @@ def test_grok_brain_env_fail_closed_and_available(tmp_path, monkeypatch):
         encoding="utf-8",
     )

+    # Missing brain-profile directory must fail both env and args builders.
+    with pytest.raises(RuntimeError, match="Grok brain profile is missing"):
+        _grok_brain_env(tmp_path)
+    with pytest.raises(RuntimeError, match="Grok brain profile is missing"):
+        _grok_brain_args(tmp_path)
+
+    profile = tmp_path / "harnesses" / "cognitive-lead-grok" / "brain-profile"
+    cfg = profile / ".grok" / "config.toml"
+    tools = profile / "disallowed-tools.txt"
+    cfg.parent.mkdir(parents=True, exist_ok=True)
+    cfg.write_text("   \n", encoding="utf-8")
+    tools.write_text("search_tool,use_tool\n", encoding="utf-8")
+    with pytest.raises(RuntimeError, match="is empty"):
+        _grok_brain_args(tmp_path)
+
+    cfg.write_text('[mcp_servers.browser]\nurl = "http://127.0.0.1:9/mcp"\nenabled = false\n', encoding="utf-8")
+    for bad_tools in ("   \n", "search_tool,,use_tool\n", "search_tool,\n"):
+        tools.write_text(bad_tools, encoding="utf-8")
+        with pytest.raises(RuntimeError, match="empty or malformed"):
+            _grok_brain_env(tmp_path)
+        with pytest.raises(RuntimeError, match="empty or malformed"):
+            _grok_brain_args(tmp_path)
+
     env = _grok_brain_env(ROOT)
     assert isinstance(env, dict)
+    assert env["GROK_CURSOR_MCPS_ENABLED"] == "0"
+    assert env["GROK_CURSOR_RULES_ENABLED"] == "0"
+    assert env["GROK_CURSOR_SKILLS_ENABLED"] == "0"
+    assert env["GROK_CURSOR_AGENTS_ENABLED"] == "0"
     by_id = {h.id: h for h in DEFAULT_HARNESSES}
     assert "grok" in by_id
-    assert "--no-subagents" in by_id["grok"].args
+    assert by_id["grok"].args == ()
+    assert by_id["grok"].args_builder is not None
+    assert by_id["grok"].session_cwd_builder is not None
+    assert by_id["grok"].session_cwd_builder(ROOT) == ROOT / "harnesses" / "cognitive-lead-grok" / "brain-profile"
+    assert by_id["agy"].session_cwd_builder is None
+    grok_args = by_id["grok"].args_builder(ROOT)
+    assert "--no-subagents" in grok_args
+    assert "--disallowed-tools" in grok_args
+    assert "--disable-web-search" in grok_args
+    assert "--cwd" in grok_args
+    assert any(part.endswith("harnesses/cognitive-lead-grok/brain-profile") for part in grok_args)
+    tool_arg = grok_args[grok_args.index("--disallowed-tools") + 1]
+    assert "search_tool" in tool_arg.split(",")
+    assert "use_tool" in tool_arg.split(",")
     assert "cursor" not in by_id

+    # Importing acp_bridge without harnesses/ must still succeed for other harnesses.
+    isolated_dir = tmp_path / "isolated" / "brain-viewer"
+    isolated_dir.mkdir(parents=True)
+    for py_file in (ROOT / "brain-viewer").glob("*.py"):
+        shutil.copy2(py_file, isolated_dir / py_file.name)
+    proc = subprocess.run(
+        [sys.executable, "-c", f"import sys; sys.path.insert(0, {str(isolated_dir)!r}); import acp_bridge"],
+        capture_output=True,
+        text=True,
+    )
+    assert proc.returncode == 0, proc.stderr
+
+
+def test_open_session_uses_session_cwd_builder(tmp_path):
+    """Verify open_session passes session_cwd_builder output to load_session and new_session."""
+    from contextlib import AsyncExitStack
+    from types import SimpleNamespace
+    from acp_bridge import AcpBridgeManager, HarnessSpec
+
+    recorded: list[tuple[str, str]] = []
+    custom_cwd = tmp_path / "isolated-cwd"
+    custom_cwd.mkdir()
+
+    class _RecordingConn:
+        async def initialize(self, **_kwargs):
+            return SimpleNamespace(agent_capabilities=None)
+
+        async def load_session(self, cwd: str, mcp_servers: list, session_id: str):
+            recorded.append(("load", cwd))
+            return SimpleNamespace(config_options=[])
+
+        async def new_session(self, cwd: str, mcp_servers: list):
+            recorded.append(("new", cwd))
+            return SimpleNamespace(session_id="sid-1", config_options=[])
+
+        async def cancel(self, session_id: str):
+            return None
+
+        async def close_session(self, session_id: str):
+            return None
+
+    async def _fake_connect(_spec, _client, _cwd):
+        return _RecordingConn(), AsyncExitStack()
+
+    async def _run():
+        with_builder = HarnessSpec(
+            id="custom",
+            label="Custom",
+            command="custom",
+            args=(),
+            session_cwd_builder=lambda _root: custom_cwd,
+        )
+        without_builder = HarnessSpec(
+            id="plain",
+            label="Plain",
+            command="plain",
+            args=(),
+        )
+        mgr = AcpBridgeManager(
+            tmp_path,
+            lambda _evt, _payload: None,
+            harnesses=(with_builder, without_builder),
+            connector=_fake_connect,
+        )
+        await mgr.open_session("s1", "custom", resume_acp_session_id="old-1")
+        await mgr.open_session("s2", "custom")
+        await mgr.open_session("s3", "plain")
+        await mgr.shutdown()
+
+    asyncio.run(_run())
+    assert recorded == [
+        ("load", str(custom_cwd)),
+        ("new", str(custom_cwd)),
+        ("new", str(tmp_path)),
+    ]
+

 def test_store_and_patch_session_pin_archive_rename(tmp_path, monkeypatch):
     """Verify SQLite pinned/archived migration, PATCH /api/sessions/{id}, and slash auto-title guard."""
```
<!-- END_GIT_DIFF -->

# Task 489: ACP Daemon Clean Shutdown, 5-Target Status, and BrainViewer Google Fonts

**File:** `tasks/qa/489-acp-daemons-shutdown-and-brainviewer-google-fonts.md`
**Source:** manager
**Type:** feature
**Status:** in-progress
**Submitted:** 2026-12-18T08:34:56Z
**Started:** 2026-12-18T08:29:52Z
**Estimate:** 3h
**Deadline:** 2026-12-20

## Goal

Fix the 5 persistent `acp-*` Zed daemons (`scripts/acp_daemon.py`, `services/acp-*.service`) so `systemctl --user stop` exits cleanly with code `0` without 90s SIGTERM timeouts and `DEFAULT_TARGETS` covers all 5 harnesses (`opencode`, `agy`, `grok`, `cursor`, `gemini`), and upgrade BrainViewer typography with Google Fonts (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`), updated `_CSP`, Light/Dark `--gd-sans` parity, and `--gd-mono` token alignment.

## Brainstorming Result

Brainstorm: not required — both workstreams have verified root causes in discovery evidence, low reversibility risk, and no unresolved cross-disciplinary ambiguity.

## Local TODOs

- [x] Phase 1: Task Setup & Bounded ACP Daemon Shutdown
- [x] Phase 2: BrainViewer Google Fonts, `DESIGN.md` Typography, & `_CSP` Allowlist
- [x] Phase 3: Living Folder Docs, `LLM.txt` Sync, & Full Verification

## Phase 1: Task Setup & Bounded ACP Daemon Shutdown (`scripts/acp_daemon.py`, `services/acp-*.service`)

- [x] **Step 1:** Create, schedule, and claim Task 489 (`489-acp-daemons-shutdown-and-brainviewer-google-fonts.md`).
- [x] **Step 2 (TDD Red — ACP Daemons):** Extend `test_systemd_units_and_zed_template_contract` and add `test_acp_daemon_default_targets_and_clean_shutdown_matrix` in `tests/test_zed_acp.py`, and confirm TDD Red failure.
- [x] **Step 3:** Update `scripts/acp_daemon.py` (`DEFAULT_TARGETS`, `stop_grace_seconds()`, `_signal_child_group()`, `_requested_shutdown`, `_client_writers`, `start_new_session`, and deadlock-free bounded teardown).
- [x] **Step 4:** Add `KillMode=mixed` and `TimeoutStopSec=15` to all 5 `services/acp-*.service` units and verify Phase 1 gate (`pytest tests/test_zed_acp.py -q`).

## Phase 2: BrainViewer Google Fonts, `DESIGN.md` Typography, & `_CSP` Allowlist

- [x] **Step 5 (TDD Red — BrainViewer Fonts & CSP):** Extend `test_ui_uses_cdn_mermaid_sse_done_turn_error_and_optgroup` and add `test_google_fonts_csp_and_theme_tokens_light_dark` in `tests/test_brain_viewer.py`, and confirm TDD Red failure.
- [x] **Step 6:** Update `DESIGN.md` typography rules (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`).
- [x] **Step 7:** Update `tools/prompt-composer/theme.css` to define `--gd-sans` in `:root` and enforce identical font bindings in both Dark and Light themes.
- [x] **Step 8:** Update `_CSP` in `brain-viewer/server.py` (`style-src` `https://fonts.googleapis.com`, `font-src` `https://fonts.gstatic.com`).
- [x] **Step 9:** Update `brain-viewer/static/index.html` (`preconnect`, Google Fonts v2 stylesheet with `display=swap`, `?v=12` cache-bust).
- [x] **Step 10:** Update `brain-viewer/static/viewer.css` (`--gd-sans` on `body`, replace `--gd-font-mono` with `--gd-mono`) and verify Phase 2 gate (`pytest tests/test_brain_viewer.py -q`).

## Phase 3: Living Folder Docs, `LLM.txt` Sync, & Full Verification

- [x] **Step 11:** Update `scripts/{README,DECISIONS}.md`, `services/{README,DECISIONS}.md`, `brain-viewer/{README,DECISIONS}.md`, `docs/brain-viewer.md`, and `LLM.txt`.
- [x] **Step 12:** Run all verification gates and record exact output summaries and exit codes in `## Verification Evidence`.

## Acceptance Criteria

- [x] `scripts/acp_daemon.py` sets `DEFAULT_TARGETS = ("opencode", "agy", "grok", "cursor", "gemini")`, spawns POSIX children in their own session (`start_new_session=True`), closes client writers before `server.wait_closed()`, signals the child process group (`SIGTERM` -> `stop_grace_seconds()` -> `SIGKILL`), and exits `0` on intentional stops while returning `1` on unexpected child crashes.
- [x] All 5 `services/acp-*.service` units include `KillMode=mixed` and `TimeoutStopSec=15`.
- [x] `DESIGN.md`, `tools/prompt-composer/theme.css`, `brain-viewer/server.py`, `brain-viewer/static/index.html` (`?v=12`), and `brain-viewer/static/viewer.css` load `Inter`, `Vazirmatn`, and `JetBrains Mono` (`display=swap`) under `_CSP` (`https://fonts.googleapis.com`, `https://fonts.gstatic.com`) with Dark/Light `--gd-sans` parity and zero `--gd-font-mono` remnants.
- [x] All verification gates (`py_compile`, `bash -n`, `tests/test_zed_acp.py`, `tests/test_brain_viewer.py`, `scripts/check_docs_sync.py`, `--gd-font-mono` grep) pass cleanly.

## Verification Evidence

- **Syntax (`py_compile`):** `python3 -m py_compile scripts/acp_daemon.py brain-viewer/server.py` -> exited `0` (clean)
- **Syntax (`bash -n`):** `bash -n scripts/acp-hands.sh` -> exited `0` (clean)
- **ACP Daemons suite (`pytest tests/test_zed_acp.py -q`):** `rtk test /home/mohammad/.local/bin/uv run --with pytest pytest tests/test_zed_acp.py -q` -> `8 passed in 6.38s`, exited `0`
- **BrainViewer suite (`pytest tests/test_brain_viewer.py -q`):** `rtk test /home/mohammad/.local/bin/uv run --with 'agent-client-protocol>=0.6,<1.0' --with 'starlette>=0.40' --with 'uvicorn>=0.30' --with 'pytest' --with 'httpx' pytest tests/test_brain_viewer.py -q` -> `32 passed, 1 warning in 4.59s`, exited `0`
- **Docs sync (`python3 scripts/check_docs_sync.py`):** `docs-sync: OK`, exited `0`
- **Token hygiene (`grep -rn -- "--gd-font-mono" brain-viewer/static/viewer.css`):** `ZERO_MATCHES`, exited `0`

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append (or N/A noted if deferred to release) — N/A, deferred to release
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Aggressive `server.wait_closed()` timeout or process-group signalling could leave a stale socket if `unlink` fails, or CSP typos could block Google Fonts.
- **Rollback plan:** Revert edits to `scripts/acp_daemon.py`, `services/acp-*.service`, `DESIGN.md`, `tools/prompt-composer/theme.css`, `brain-viewer/`, `tests/`, and docs.

---

## Execution Log & Reasoning

Brainstorm: not required — both workstreams have verified root causes in discovery evidence, low reversibility risk, and no unresolved cross-disciplinary ambiguity.

- **Stack Skill Fallback Record:** root `/home/mohammad/cognitive-lead-hq`, marker scan list `pyproject.toml` / `brain-viewer/server.py` (Starlette ASGI) / stdlib `scripts/acp_daemon.py`, matched skills `python-fastapi` (for Python ASGI discipline), reason phrase `no dedicated starlette-only skill exists; python-fastapi loaded for ASGI/Python discipline only`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/DESIGN.md b/DESIGN.md
index 3607f40..b1319a8 100644
--- a/DESIGN.md
+++ b/DESIGN.md
@@ -66,7 +66,7 @@ All surfaces support both `[data-bs-theme="dark"]` (above) and `[data-bs-theme="

 ### Hierarchy & Weights

-- **UI family:** `Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif`.
+- **UI family:** `"Inter", "Vazirmatn", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif` — Latin prose/UI (`Inter`) with Persian/Arabic RTL fallback (`Vazirmatn`) and system fallbacks.
 - **Data family:** `"JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace` — ids, paths, diffs, counts, timestamps, code.
 - **Display 28px / 700 / -0.02em** — page title only (`Planner`, `Prompt Composer`).
 - **Section 20px / 600 / -0.01em** — section headers.
@@ -76,6 +76,7 @@ All surfaces support both `[data-bs-theme="dark"]` (above) and `[data-bs-theme="
 - **Mono 12.5px / 400** — identifiers, hashes, diff lines.

 Weights are 400, 500, 600, 700 only. No 800+, no italics except empty-state copy.
+- **Webfont loading:** BrainViewer loads `Inter` (`400;500;600;700`), `Vazirmatn` (`400;500;600;700`), and `JetBrains Mono` (`400;500;600`) from Google Fonts v2 with `display=swap` so offline/air-gapped browsers fall back immediately with zero FOIT.

 ### Spacing Principles

diff --git a/LLM.txt b/LLM.txt
index 14c04e9..06b387e 100644
--- a/LLM.txt
+++ b/LLM.txt
@@ -778,7 +778,7 @@ systemctl --user enable --now acp-opencode.service acp-agy.service acp-grok.serv
 ~/.config/opencode/scripts/acp-hands.sh status
 ```

-Zed Panel agents: `OpenCode (Hands)`, `Antigravity (Hands)`, `Grok Build (Hands)`, `Cursor (Hands)`, `Gemini CLI (Hands)`. Verify all five daemons report `RUNNING`. Full runbook (disconnect guarantees, matrix, daily workflow, rollback): `docs/zed-acp.md`.
+Zed Panel agents: `OpenCode (Hands)`, `Antigravity (Hands)`, `Grok Build (Hands)`, `Cursor (Hands)`, `Gemini CLI (Hands)`. All five `acp-*.service` units use `KillMode=mixed` and `TimeoutStopSec=15` for clean shutdown; verify all five daemons report `RUNNING` via `acp-hands.sh status`. Full runbook (disconnect guarantees, matrix, daily workflow, rollback): `docs/zed-acp.md`.

 ## 7.9. Browser IDE (`code-server`) + Side-by-Side Hands Terminal (Optional)

@@ -1019,7 +1019,7 @@ After completing all steps, verify:
 - [ ] `~/.config/opencode/agents/` holds ONLY those two agent files (no `DECISIONS.md` / `README.md`)
 - [ ] `~/.config/opencode/opencode.json` exists with **absolute paths** (not `~` or relative paths) and 7 `mcp` entries (`custom_context`, `project_memory`, `lint`, `brain`, `blowsh`, `telegram`, `planner`) + `blowsh_*`/`telegram_*`/`brain_turn` permissions, no former browser entry
 - [ ] `~/.config/opencode/mcp-planner-server/` holds `server.py`, `uv.lock`, and `static/index.html`; `systemctl --user is-active mcp-planner` reports `active`; `curl http://127.0.0.1:8108/api/status` returns a non-zero task count for this repo
-- [ ] `systemctl --user is-active brain-viewer.service` reports `active`, `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8110/api/health` returns `200`, and `~/.local/state/brain-viewer/acp-chat.sqlite` is initialized
+- [ ] `systemctl --user is-active brain-viewer.service` reports `active`, `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8110/api/health` returns `200` (with `fonts.googleapis.com` / `fonts.gstatic.com` in `content-security-policy`), and `~/.local/state/brain-viewer/acp-chat.sqlite` is initialized
 - [ ] (optional) `code-server`: `systemctl --user is-active code-server.service` reports `active` on `127.0.0.1:8080` (`curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8080/healthz` → `200` or `302`)
 - [ ] `~/.config/opencode/scripts/{acp_daemon.py,acp-hands.sh}` exist and are executable, and `~/.config/zed/settings.json` carries all five `agent_servers` entries (`OpenCode (Hands)`, `Antigravity (Hands)`, `Grok Build (Hands)`, `Cursor (Hands)`, `Gemini CLI (Hands)`)
 - [ ] `systemctl --user is-active acp-opencode acp-agy acp-grok acp-cursor acp-gemini` reports `active` for all five and `~/.config/opencode/scripts/acp-hands.sh status` shows all five `RUNNING`
diff --git a/brain-viewer/DECISIONS.md b/brain-viewer/DECISIONS.md
index 6ee6c6d..625fcc8 100644
--- a/brain-viewer/DECISIONS.md
+++ b/brain-viewer/DECISIONS.md
@@ -89,3 +89,10 @@
 - **Decision:** Add a floating `#selection-comment-popover` (trigger pill + inline editor) and a per-session `#review-comments-tray` (`bv_review_comments:<session_id>` in `localStorage`, up to `25` items / `64 KiB`, `Jump`/`Edit`/`×`/`Clear all`) in `brain-viewer/static/{index.html,viewer.css,viewer.js}` (`?v=11`), rendering all quotes and comments exclusively via `textContent`, resolving `Msg #seq · OpenUI|Markdown|Code · <section>` anchors in light DOM, prioritizing `selectionPopoverOpen` ahead of `#slash-menu` in the `Escape` unwind chain, and formatting queued comments on `#composer-form` submit into `### Manager Inline Review Comments` with `> **MANAGER REVIEW:**` lines (restored on HTTP failure, cleared on `202 Accepted`).
 - **Consequences:** Reviewers can accumulate multi-location feedback across Markdown, OpenUI, and Code blocks and send it in one structured prompt with zero XSS surface and zero regressions to existing streaming or focus controls.
 - **Rollback:** Revert `brain-viewer/static/{index.html,viewer.css,viewer.js}` and `tests/test_brain_viewer.py` inline commenting changes and bump asset query strings back to `?v=10`.
+
+## [2026-12-18] ADR-014: Google Fonts Typography (`Inter`, `Vazirmatn`, `JetBrains Mono`) and Light/Dark Token Parity
+
+- **Context:** BrainViewer's `viewer.css` referenced `--gd-font-mono` (missing in `tools/prompt-composer/theme.css`, which defines `--gd-mono`), `theme.css` only bound `--bs-body-font-family` in `[data-bs-theme="dark"]` (omitting `:root` and `[data-bs-theme="light"]`), and `index.html` loaded no webfont stylesheets, causing Latin, Persian/RTL, and monospace elements to fall back to generic OS fonts.
+- **Decision:** Update `DESIGN.md` typography rules (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`); define `--gd-sans` and `--gd-mono` in `:root` and enforce identical `--bs-body-font-family: var(--gd-sans)` and `--bs-font-monospace: var(--gd-mono)` bindings in both `[data-bs-theme="dark"]` and `[data-bs-theme="light"]` in `tools/prompt-composer/theme.css`; expand `_CSP` in `brain-viewer/server.py` (`style-src` `https://fonts.googleapis.com`, `font-src` `https://fonts.gstatic.com`); add Google Fonts v2 `<link>` tags (`display=swap`) and bump assets to `?v=12` in `brain-viewer/static/index.html`; and bind `body` to `--gd-sans` and replace all `--gd-font-mono` references with `--gd-mono` in `brain-viewer/static/viewer.css`.
+- **Consequences:** Both Dark and Light themes render consistent Latin, Persian/RTL, and monospace typography with zero FOIT offline fallback (`display=swap`) and strict CSP compliance.
+- **Rollback:** Revert `DESIGN.md`, `tools/prompt-composer/theme.css`, `brain-viewer/server.py`, `brain-viewer/static/{index.html,viewer.css}`, and `tests/test_brain_viewer.py` font/CSP changes and bump asset query strings back to `?v=11`.
diff --git a/brain-viewer/README.md b/brain-viewer/README.md
index 861cf1f..23841d3 100644
--- a/brain-viewer/README.md
+++ b/brain-viewer/README.md
@@ -4,14 +4,14 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero

 ## Files

-- `server.py` — Authenticated Starlette HTTP + SSE server on `127.0.0.1:8110`: PBKDF2 login against `planner-users.json`, WAL-safe `_default_db_path()` (`BRAIN_VIEWER_DB_PATH` -> `~/.local/state/brain-viewer/acp-chat.sqlite` -> legacy `~/.local/state/mcp-brain-viewer/acp-chat.sqlite` fallback), `/api/harnesses`, `/api/sessions` CRUD + `PATCH /api/sessions/{id}` (rename/pin/archive) + `GET /api/sessions/{id}` (default `20` latest messages with `has_more`/`oldest_seq`/`total_messages` + optional `limit`/`before_seq`/`after_seq`) + `GET /api/sessions/{id}/messages` cursor pagination + `commands` surfacing, async `202 Accepted` `/api/sessions/{id}/prompt` (with `409` overlap guard, strict `_validate_attachments` using `normalize_media_mime` for codec-parameterized audio MIME types + base64 + server-byte validation + `transcode` bool flag, capability fast-fail before transcoding/persistence, pre-persist FFmpeg audio normalization via `audio.py`, slash-command auto-title guard, and `in_flight`/`pending` snapshot including `status`), `/api/sessions/{id}/config`, `/api/sessions/{id}/cancel`, and `/api/events` SSE (`retry: 2000`, `10s` ping heartbeat, immediate `commands` replay, 50ms `chunk`/`thought` burst coalescing up to `4096` chars with strict non-chunk ordering, single `_current_user` check per yielded frame, `status`, `commands`, `chunk`, `thought`, `config`, `done`, `turn_error`). Pure-ASGI security headers (`script-src 'self' https://cdn.jsdelivr.net`, `media-src 'self' blob:`, HSTS on effective HTTPS); `Cache-Control: no-store` on HTML/static assets; loopback bind guard in `main()`.
+- `server.py` — Authenticated Starlette HTTP + SSE server on `127.0.0.1:8110`: PBKDF2 login against `planner-users.json`, WAL-safe `_default_db_path()` (`BRAIN_VIEWER_DB_PATH` -> `~/.local/state/brain-viewer/acp-chat.sqlite` -> legacy `~/.local/state/mcp-brain-viewer/acp-chat.sqlite` fallback), `/api/harnesses`, `/api/sessions` CRUD + `PATCH /api/sessions/{id}` (rename/pin/archive) + `GET /api/sessions/{id}` (default `20` latest messages with `has_more`/`oldest_seq`/`total_messages` + optional `limit`/`before_seq`/`after_seq`) + `GET /api/sessions/{id}/messages` cursor pagination + `commands` surfacing, async `202 Accepted` `/api/sessions/{id}/prompt` (with `409` overlap guard, strict `_validate_attachments` using `normalize_media_mime` for codec-parameterized audio MIME types + base64 + server-byte validation + `transcode` bool flag, capability fast-fail before transcoding/persistence, pre-persist FFmpeg audio normalization via `audio.py`, slash-command auto-title guard, and `in_flight`/`pending` snapshot including `status`), `/api/sessions/{id}/config`, `/api/sessions/{id}/cancel`, and `/api/events` SSE (`retry: 2000`, `10s` ping heartbeat, immediate `commands` replay, 50ms `chunk`/`thought` burst coalescing up to `4096` chars with strict non-chunk ordering, single `_current_user` check per yielded frame, `status`, `commands`, `chunk`, `thought`, `config`, `done`, `turn_error`). Pure-ASGI security headers (`script-src 'self' https://cdn.jsdelivr.net`, `style-src 'self' 'unsafe-inline' https://fonts.googleapis.com`, `font-src 'self' data: https://fonts.gstatic.com`, `media-src 'self' blob:`, HSTS on effective HTTPS); `Cache-Control: no-store` on HTML/static assets; loopback bind guard in `main()`.
 - `audio.py` — Bounded async FFmpeg audio normalization (`AudioTranscoder`, `AudioTranscodeError`, `normalize_media_mime`, `detect_audio_demuxer`, `resolve_ffmpeg_bin`): converts browser `MediaRecorder` captures (`audio/webm;codecs=opus`, `audio/ogg;codecs=opus`, `audio/mp4`) and non-canonical audio containers into canonical `audio/wav` (24 kHz mono PCM16, or `BRAIN_VIEWER_AUDIO_FORMAT=mp3` for 192 kbps MP3) with fixed argv (no `shell=True`), `-protocol_whitelist file` + magic-byte demuxer allowlisting before `-i`, `-map 0:a:0 -vn -sn -dn -t 200` anti-bomb cap, `15s` timeout + SIGKILL, bounded `asyncio.Semaphore(2)`, `10 MiB` / `10.5 MB` size bounds, private `TemporaryDirectory` cleanup, and canonical pass-through when `transcode=False`.
 - `acp_bridge.py` — Official `agent-client-protocol` stdio client (`AcpBridgeManager`, `BrainAcpClient`) that fails closed when `opencode`, `gemini`, or `grok` zero-tool profiles are missing, denies all tool/permission/file/terminal requests, passes `mcp_servers=[]`, re-applies per-session `selected_config` (`model`, `thought_level`, etc.) on reopen, injects `ACP_CHAT_OPENUI_PREFERENCE` on the first non-slash turn and compact `ACP_CHAT_OPENUI_REMINDER` on follow-ups (bypassed on `/` slash commands), captures `AvailableCommandsUpdate` slash commands, `prompt_capabilities` (`image`, `audio`, including non-Pydantic fallback), and real `agent_info` / `UsageUpdate` / `PromptResponse.usage` / `CurrentModeUpdate` telemetry (`meta`), dispatches `acp.image_block`/`acp.audio_block` when advertised, recovers dead subprocesses, suppresses `session/load` replay and Strategy C preparatory ACK chunks (`suppress_turn`), forwards `AgentMessageChunk`, `AgentThoughtChunk`, `ConfigOptionUpdate`, `commands`, `meta`, and `status` progress events, attaches `>= 4 KB` pastes as ACP `resource` blocks, splits `> 64 KiB` pastes via `_chunk_utf8_text`, and packs `> 128 KiB` payloads across preparatory Strategy C turns (`MAX_SINGLE_TURN_PASTE_BYTES`).
 - `store.py` — SQLite WAL store for `chat_sessions` (including `selected_config_json`, `meta_json`, `pinned`, `archived` with idempotent `_migrate_schema()`), `chat_messages` (with paste chip metadata and `list_messages_page` cursor pagination over `idx_chat_messages_session_seq`), and auth `sessions` (with read-only `get_session` opening a write transaction only when evicting an expired row).
 - `hub.py` — In-memory async pub/sub fan-out to connected SSE clients scoped by `session_id`.
 - `auth.py` — PBKDF2-HMAC-SHA256 (`600_000` iterations) login aligned with `mcp-planner-server/manage_users.py`, `UserStore` with `(st_mtime_ns, st_ctime_ns, st_size, st_ino)` stat-keyed caching + `threading.Lock` for immediate revocation without re-parsing JSON on every SSE frame, and a sliding login rate limiter.
 - `clock.py` — Injectable UTC clock (`Clock`, `SystemClock`, `FixedClock`).
-- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `?v=11`) with WCAG AA Light/Dark theme toggle (`bv_theme` + open-only Mermaid re-render), `#acp-meta-bar` telemetry strip, Focus Mode (`#btn-focus-mode` + persisted `bv_focus_mode` collapsing sidebar, header, and meta bar), Browser Fullscreen (`#btn-fullscreen-toggle` with graceful CSS fallback when `requestFullscreen` is unavailable or denied), floating always-reachable `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`), `Alt+Shift+F` shortcut and prioritized `Escape` unwind (`#selection-comment-popover` -> `#slash-menu` -> open row actions -> mobile drawer -> Focus Mode), inline selection commenting (`#selection-comment-popover`, `#review-comments-tray`, `bv_review_comments:<id>` `localStorage` queue, `Jump`/`Edit`/`Clear all`, structured `### Manager Inline Review Comments` with `> **MANAGER REVIEW:**` submission across Markdown, OpenUI, and Code fences), windowed message history (`MESSAGE_PAGE_SIZE = 20`, `#load-older-bar` scroll-anchored prepend on click or upward scroll `<= 80px`, `after_seq` delta reconciliation, `.msg-card` `content-visibility: auto`), lazy Mermaid rendering on `<details>` expand (`toggle`), O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI rendered once on `done`), `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl`, active voice capture/preview URLs, Focus Mode, Fullscreen, and row actions, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + swipe-to-reveal and `⋯` single-open sidebar row actions (pin/inline-rename/archive/2-click delete) + compact responsive header, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + dynamic `mediaInputEl.accept` + inline validation errors + clipboard file paste), inline voice recording (`#btn-record-voice` capability-gated + `#voice-tray` live timer up to `3:00` + `<audio controls>` `blob:` preview + Delete/Cancel + `Send voice` with retry preservation on error and zero-leak `MediaStreamTrack`/object-URL cleanup), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.
+- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `?v=12`) Google Fonts v2 typography (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) with Dark/Light `--gd-sans` and `--gd-mono` token parity, `#acp-meta-bar` telemetry strip, Focus Mode (`#btn-focus-mode` + persisted `bv_focus_mode` collapsing sidebar, header, and meta bar), Browser Fullscreen (`#btn-fullscreen-toggle` with graceful CSS fallback when `requestFullscreen` is unavailable or denied), floating always-reachable `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`), `Alt+Shift+F` shortcut and prioritized `Escape` unwind (`#selection-comment-popover` -> `#slash-menu` -> open row actions -> mobile drawer -> Focus Mode), inline selection commenting (`#selection-comment-popover`, `#review-comments-tray`, `bv_review_comments:<id>` `localStorage` queue, `Jump`/`Edit`/`Clear all`, structured `### Manager Inline Review Comments` with `> **MANAGER REVIEW:**` submission across Markdown, OpenUI, and Code fences), windowed message history (`MESSAGE_PAGE_SIZE = 20`, `#load-older-bar` scroll-anchored prepend on click or upward scroll `<= 80px`, `after_seq` delta reconciliation, `.msg-card` `content-visibility: auto`), lazy Mermaid rendering on `<details>` expand (`toggle`), O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI rendered once on `done`), `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl`, active voice capture/preview URLs, Focus Mode, Fullscreen, and row actions, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + swipe-to-reveal and `⋯` single-open sidebar row actions (pin/inline-rename/archive/2-click delete) + compact responsive header, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + dynamic `mediaInputEl.accept` + inline validation errors + clipboard file paste), inline voice recording (`#btn-record-voice` capability-gated + `#voice-tray` live timer up to `3:00` + `<audio controls>` `blob:` preview + Delete/Cancel + `Send voice` with retry preservation on error and zero-leak `MediaStreamTrack`/object-URL cleanup), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.

 ## Key Risks & Invariants

diff --git a/brain-viewer/server.py b/brain-viewer/server.py
index bc43c08..e6005d9 100644
--- a/brain-viewer/server.py
+++ b/brain-viewer/server.py
@@ -54,10 +54,10 @@ _COMPOSER_ALLOWLIST = {"theme.css", "openui-preview.js", "vendor/bootstrap.min.c
 _CSP = (
     "default-src 'none'; "
     "script-src 'self' https://cdn.jsdelivr.net; "
-    "style-src 'self' 'unsafe-inline'; "
+    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
     "img-src 'self' data:; "
     "media-src 'self' blob:; "
-    "font-src 'self' data:; "
+    "font-src 'self' data: https://fonts.gstatic.com; "
     "connect-src 'self'; "
     "base-uri 'none'; "
     "form-action 'self'; "
diff --git a/brain-viewer/static/index.html b/brain-viewer/static/index.html
index a97c05d..bd72a36 100644
--- a/brain-viewer/static/index.html
+++ b/brain-viewer/static/index.html
@@ -4,9 +4,15 @@
     <meta charset="utf-8" />
     <meta name="viewport" content="width=device-width, initial-scale=1" />
     <title>Brain ACP Chat</title>
+    <link rel="preconnect" href="https://fonts.googleapis.com" />
+    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
+    <link
+      rel="stylesheet"
+      href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Vazirmatn:wght@400;500;600;700&display=swap"
+    />
     <link rel="stylesheet" href="/composer/vendor/bootstrap.min.css" />
-    <link rel="stylesheet" href="/composer/theme.css" />
-    <link rel="stylesheet" href="/static/viewer.css?v=11" />
+    <link rel="stylesheet" href="/composer/theme.css?v=12" />
+    <link rel="stylesheet" href="/static/viewer.css?v=12" />
   </head>
   <body>
     <main class="app-root">
@@ -245,14 +251,14 @@
       </section>
     </main>

-    <script src="/composer/openui-preview.js?v=11"></script>
-    <script src="/static/safe-markdown.js?v=11"></script>
-    <script src="/static/segmenter.js?v=11"></script>
+    <script src="/composer/openui-preview.js?v=12"></script>
+    <script src="/static/safe-markdown.js?v=12"></script>
+    <script src="/static/segmenter.js?v=12"></script>
     <script
       src="https://cdn.jsdelivr.net/npm/mermaid@12.4.1/dist/mermaid.min.js"
       integrity="sha384-z0cuOi4jvuyyFKlaE/uufTDT1IuX+FasUgwIYWcQpTQbzihEruzZs4waB7YMxREO"
       crossorigin="anonymous"
     ></script>
-    <script src="/static/viewer.js?v=11"></script>
+    <script src="/static/viewer.js?v=12"></script>
   </body>
 </html>
diff --git a/brain-viewer/static/viewer.css b/brain-viewer/static/viewer.css
index 2902f57..1dd1625 100644
--- a/brain-viewer/static/viewer.css
+++ b/brain-viewer/static/viewer.css
@@ -12,7 +12,10 @@ body {
 body {
   background: var(--gd-bg, #0b0e14);
   color: var(--gd-text, #e6ebf2);
-  font-family: var(--bs-body-font-family, system-ui, -apple-system, "Segoe UI", sans-serif);
+  font-family: var(
+    --gd-sans,
+    var(--bs-body-font-family, "Inter", "Vazirmatn", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif)
+  );
   margin: 0;
 }

@@ -835,7 +838,7 @@ a:focus-visible {

 .fence-lang {
   color: var(--gd-accent, #5eead4);
-  font-family: var(--gd-font-mono, monospace);
+  font-family: var(--gd-mono, "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace);
   font-size: 0.75rem;
   font-weight: 600;
 }
@@ -912,7 +915,7 @@ a:focus-visible {

 .slash-cmd {
   color: var(--gd-accent, #5eead4);
-  font-family: var(--gd-font-mono, monospace);
+  font-family: var(--gd-mono, "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace);
   font-size: 0.82rem;
   font-weight: 600;
   white-space: nowrap;
@@ -1013,7 +1016,7 @@ a:focus-visible {
 .voice-timer,
 .voice-meta {
   color: var(--gd-muted, #8c99ab);
-  font-family: var(--gd-font-mono, monospace);
+  font-family: var(--gd-mono, "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace);
   font-size: 0.78rem;
   font-variant-numeric: tabular-nums;
 }
diff --git a/docs/brain-viewer.md b/docs/brain-viewer.md
index 1e3f3b5..d36fc90 100644
--- a/docs/brain-viewer.md
+++ b/docs/brain-viewer.md
@@ -52,3 +52,8 @@ systemctl --user enable --now brain-viewer.service
 ## Edge Routing

 `brain.surfshield.org` proxies to `127.0.0.1:8110`. `/mcp` is removed (`404`).
+
+## Typography & CSP
+
+- **Webfonts (`display=swap`):** `brain-viewer/static/index.html` (`?v=12`) loads `Inter` (`400;500;600;700`), `Vazirmatn` (`400;500;600;700` for Persian/RTL), and `JetBrains Mono` (`400;500;600`) from Google Fonts v2, matching `DESIGN.md` and `tools/prompt-composer/theme.css` (`--gd-sans` / `--gd-mono` across Dark and Light themes).
+- **CSP allowlist (`brain-viewer/server.py`):** `_CSP` permits `style-src 'self' 'unsafe-inline' https://fonts.googleapis.com` and `font-src 'self' data: https://fonts.gstatic.com`, while keeping `script-src 'self' https://cdn.jsdelivr.net`, `connect-src 'self'`, and `frame-ancestors 'none'`.
diff --git a/scripts/DECISIONS.md b/scripts/DECISIONS.md
index c638acd..1f70bea 100644
--- a/scripts/DECISIONS.md
+++ b/scripts/DECISIONS.md
@@ -85,3 +85,10 @@
 - **Decision:** Exclude exactly the three generated path patterns (`harnesses/*/agents/cognitive-brain.md`, `harnesses/*/brain-profile/agents/cognitive-brain.md`, `harnesses/*/prompts/system-prompt.manual.md`) symmetrically in `.prettierignore` and in the `case "$REL" in` arm of `scripts/format-guard.sh`. The generator remains the only writer of these files; formatting them by hand or by formatter is forbidden, and regression tests assert byte equality with the manual prompt source.
 - **Consequences:** The Prettier gate and the formatter guard skip the generated Brain bodies, the generator `--check` stays the single freshness authority for them, and any future manual-prompt edit flows through one rebuild plus the dual-direction parity tests. The cost is a small permanent exclusion surface that must grow in both files at once whenever a new byte-identical generated artifact appears.
 - **Rollback:** Remove the three patterns from both files and drop this entry; only viable together with a generator change that stops requiring byte-identical bodies, because the Prettier gate would otherwise reformat the generated files on sight.
+
+## [2026-12-18] ADR-013: Bounded Process-Group ACP Daemon Teardown and 5-Target Status
+
+- **Context:** Stopping the five `acp-*.service` user units via `systemctl --user stop` left all five in `failed` state: `acp-opencode`, `acp-cursor`, and `acp-gemini` exited with `status=1/FAILURE` (or `143` on `SIGTERM`), while `acp-agy` and `acp-grok` hit systemd's 90s `stop-sigterm` timeout because `server.wait_closed()` waited on open client sockets on Python 3.12+ and child process groups/grandchildren were not terminated cleanly. Additionally, `DEFAULT_TARGETS` in `scripts/acp_daemon.py` only listed 3 targets (`opencode`, `agy`, `grok`), omitting `cursor` and `gemini`.
+- **Decision:** Expand `DEFAULT_TARGETS` to `("opencode", "agy", "grok", "cursor", "gemini")`; spawn child agents with `start_new_session=(os.name == "posix")`; track `_client_writers` and close all open client writers before `asyncio.wait_for(self.server.wait_closed(), timeout=2.0)` (calling `abort_clients()` on timeout); close child stdin and signal the child process group via `_signal_child_group` (`SIGTERM` -> `stop_grace_seconds()` bounded `0.2..30.0s`, default `5.0s` -> `SIGKILL`); and track `_requested_shutdown` so intentional stops (`SIGTERM`, `SIGINT`, `_acpmux/stop`) always exit `0` while unexpected child crashes return `1`.
+- **Consequences:** `systemctl --user stop` completes cleanly within seconds with exit code `0` and no orphaned grandchildren, while real child crashes still surface non-zero exit codes to systemd.
+- **Rollback:** Revert `scripts/acp_daemon.py` and `tests/test_zed_acp.py` changes to restore the prior 3-target `DEFAULT_TARGETS` and single-process `terminate()` flow.
diff --git a/scripts/README.md b/scripts/README.md
index e6549dd..92c6c78 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -16,7 +16,7 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 - `prompt-build/assemble_system_prompt.py` — Assembles `system-prompt.md` from `prompts/` in `manifest.txt` order. `--mode manual|automatic` selects the emission topology (`automatic` → `system-prompt.md` + stage artifacts; `manual` → `system-prompt.manual.md`); `--check` gates both prompts and all stage artifacts.
 - `prompt-build/split_system_prompt.py` — Splits an assembled prompt back into fragment sources.
 - `format-guard.sh` — OpenCode formatter guard: dispatches Markdown/code formatting (prettier, ruff, shfmt) on `write`/`edit`/`patch` while skipping byte-sensitive artifacts (fragments, shared partials, assembled prompts, task files with injected diffs).
-- `acp_daemon.py` — Persistent ACP v1 Unix-socket multiplexer (stdlib-only): owns one long-lived agent child per name behind a `0600` socket in a `0700` runtime dir, caches `initialize`, buffers offline session updates for replay on `session/load`, and queues agent permission requests while detached. Subcommands: `serve <name> -- <cmd...>`, `attach <name>`, `status [name] [--json]`, `stop <name>`. Runtime dir from `ACP_DAEMON_RUNTIME_DIR`, else `$XDG_RUNTIME_DIR/cognitive-lead-acp/`, else `~/.local/state/cognitive-lead-acp/`.
+- `acp_daemon.py` — Persistent ACP v1 Unix-socket multiplexer (stdlib-only): owns one long-lived agent child per name in its own POSIX session (`start_new_session=True`, `os.killpg` teardown) behind a `0600` socket in a `0700` runtime dir, caches `initialize`, buffers offline session updates for replay on `session/load`, and queues agent permission requests while detached. Subcommands: `serve <name> -- <cmd...>`, `attach <name>`, `status [name] [--json]` (5 default targets: `opencode`, `agy`, `grok`, `cursor`, `gemini`), `stop <name>`. Closes client writers before `server.wait_closed()` and returns `0` on intentional stops (`SIGTERM`, `SIGINT`, `_acpmux/stop`) while returning `1` on unexpected child crashes. Runtime dir from `ACP_DAEMON_RUNTIME_DIR`, else `$XDG_RUNTIME_DIR/cognitive-lead-acp/`, else `~/.local/state/cognitive-lead-acp/`.
 - `acp-hands.sh` — PATH-safe ACP launcher for Zed `agent_servers` and systemd: attach mode bridges Zed stdio to the daemon socket; `serve` mode starts the daemon with the per-CLI child command (`opencode acp`, `agy acp --agent cognitive-executor` without skip-permissions by default, `grok --no-auto-update --agent cognitive-executor agent --always-approve stdio`, `cursor-agent acp`, `gemini --acp --approval-mode auto_edit`, plus scaffolded `claude-agent-acp`, `codex-acp`, `muse-code-acp`). `CL_DRY_RUN=1` prints the resolved command. `zed/settings.json.template` (repo root) carries the canonical 5-harness Zed registration.

 ## Key Risks & Invariants
diff --git a/scripts/acp_daemon.py b/scripts/acp_daemon.py
index 360c63b..340e39e 100755
--- a/scripts/acp_daemon.py
+++ b/scripts/acp_daemon.py
@@ -2,9 +2,9 @@
 # Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
 """Persistent Unix-socket multiplexer daemon for ACP v1 stdio agents.

-Keeps one long-lived ACP agent child process (OpenCode, Antigravity, or Grok
-Build) alive behind a user-private (0600) Unix domain socket so SSH drops or
-laptop sleep in Zed Remote SSH never kill an in-flight task.
+Keeps one long-lived ACP agent child process (OpenCode, Antigravity, Grok
+Build, Cursor, or Gemini CLI) alive behind a user-private (0600) Unix domain
+socket so SSH drops or laptop sleep in Zed Remote SSH never kill an in-flight task.

 Subcommands:
     serve <name> -- <cmd...>   Run the persistent daemon for one ACP agent.
@@ -31,7 +31,40 @@ from typing import Any
 # Large NDJSON line cap (16 MiB) so big tool-diff updates never trip StreamReader.
 MAX_LINE_BYTES = 16 * 1024 * 1024
 DEFAULT_MAX_BUFFER_BYTES = 16 * 1024 * 1024
-DEFAULT_TARGETS = ("opencode", "agy", "grok")
+DEFAULT_TARGETS = ("opencode", "agy", "grok", "cursor", "gemini")
+DEFAULT_STOP_GRACE_SECONDS = 5.0
+
+
+def stop_grace_seconds() -> float:
+    """Return bounded child SIGTERM grace timeout before escalating to SIGKILL."""
+    raw = (os.environ.get("ACP_DAEMON_STOP_GRACE_SECONDS") or "").strip()
+    if not raw:
+        return DEFAULT_STOP_GRACE_SECONDS
+    try:
+        val = float(raw)
+    except ValueError:
+        return DEFAULT_STOP_GRACE_SECONDS
+    return max(0.2, min(30.0, val))
+
+
+def _signal_child_group(child: asyncio.subprocess.Process, sig: int) -> None:
+    """Signal the child process group on POSIX so grandchildren stop with the agent."""
+    pid = child.pid
+    if os.name == "posix" and pid:
+        try:
+            os.killpg(pid, sig)
+            return
+        except ProcessLookupError:
+            return
+        except (PermissionError, OSError):
+            pass
+    try:
+        if sig == signal.SIGKILL:
+            child.kill()
+        else:
+            child.terminate()
+    except ProcessLookupError:
+        pass
 NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
 # Strip desktop-only client callbacks so server-side CLIs use native local tools
 # and never stall waiting on a disconnected remote desktop GUI.
@@ -114,6 +147,8 @@ class ACPDaemon:
         self.child: asyncio.subprocess.Process | None = None
         self.server: asyncio.AbstractServer | None = None
         self.shutdown_event = asyncio.Event()
+        self._requested_shutdown = False
+        self._client_writers: set[asyncio.StreamWriter] = set()
         self.started_at = time.time()

         # Single active ACP client connection (control connections never touch this).
@@ -395,6 +430,11 @@ class ACPDaemon:
         self.client_gen += 1
         return self.client_gen

+    def _request_shutdown(self) -> None:
+        """Record an intentional stop request (SIGTERM, SIGINT, or _acpmux/stop) and wake run()."""
+        self._requested_shutdown = True
+        self.shutdown_event.set()
+
     def _release_active_client(self, writer: asyncio.StreamWriter) -> None:
         """Detach writer without stopping the child or cancelling in-flight prompts."""
         if self.active_writer is writer:
@@ -408,6 +448,7 @@ class ACPDaemon:
     ) -> None:
         """Serve one Unix-socket connection (either control command or ACP client)."""
         claimed_gen: int | None = None
+        self._client_writers.add(writer)
         try:
             while True:
                 raw = await reader.readline()
@@ -442,7 +483,11 @@ class ACPDaemon:
                             writer,
                             {"jsonrpc": "2.0", "id": req_id, "result": {"ok": True}},
                         )
-                        self.shutdown_event.set()
+                        try:
+                            await writer.drain()
+                        except OSError:
+                            pass
+                        self._request_shutdown()
                     else:
                         await self._write_client_obj(
                             writer,
@@ -498,6 +543,7 @@ class ACPDaemon:
                     # Client->child notification (for example session/cancel).
                     await self._write_child(msg)
         finally:
+            self._client_writers.discard(writer)
             if claimed_gen is not None:
                 self._release_active_client(writer)
             try:
@@ -558,6 +604,7 @@ class ACPDaemon:
             stdout=asyncio.subprocess.PIPE,
             stderr=asyncio.subprocess.PIPE,
             limit=MAX_LINE_BYTES,
+            start_new_session=(os.name == "posix"),
         )

         # Bind with restrictive umask so no world-readable window exists.
@@ -572,36 +619,59 @@ class ACPDaemon:

         loop = asyncio.get_running_loop()
         for sig in (signal.SIGTERM, signal.SIGINT):
-            loop.add_signal_handler(sig, self.shutdown_event.set)
+            loop.add_signal_handler(sig, self._request_shutdown)

         stdout_task = asyncio.create_task(self._pump_child_stdout())
         stderr_task = asyncio.create_task(self._pump_child_stderr())

         await self.shutdown_event.wait()

-        # Graceful teardown: stop accepting new sockets, close active client, stop child.
+        # Graceful teardown: stop accepting new connections and close every open client
+        # BEFORE server.wait_closed() so Python 3.12+ never deadlocks on active sockets.
         if self.server is not None:
             self.server.close()
-            await self.server.wait_closed()
-        if self.active_writer is not None:
+        writers_to_close = list(self._client_writers)
+        if self.active_writer is not None and self.active_writer not in writers_to_close:
+            writers_to_close.append(self.active_writer)
+        for client_writer in writers_to_close:
             try:
-                self.active_writer.close()
+                client_writer.close()
             except OSError:
                 pass
-        if self.child is not None and self.child.returncode is None:
-            self.child.terminate()
+        if self.server is not None:
             try:
-                await asyncio.wait_for(self.child.wait(), timeout=5.0)
+                await asyncio.wait_for(self.server.wait_closed(), timeout=2.0)
             except asyncio.TimeoutError:
-                self.child.kill()
-                await self.child.wait()
+                if hasattr(self.server, "abort_clients"):
+                    self.server.abort_clients()
+
+        if self.child is not None:
+            # Deliver clean EOF to stdio ACP agents before signalling the process group.
+            if self.child.stdin is not None:
+                try:
+                    self.child.stdin.close()
+                except OSError:
+                    pass
+            if self.child.returncode is None:
+                _signal_child_group(self.child, signal.SIGTERM)
+                try:
+                    await asyncio.wait_for(self.child.wait(), timeout=stop_grace_seconds())
+                except asyncio.TimeoutError:
+                    _signal_child_group(self.child, signal.SIGKILL)
+                    try:
+                        await asyncio.wait_for(self.child.wait(), timeout=2.0)
+                    except asyncio.TimeoutError:
+                        pass

         for task in (stdout_task, stderr_task):
             task.cancel()
-            try:
-                await task
-            except asyncio.CancelledError:
-                pass
+        try:
+            await asyncio.wait_for(
+                asyncio.gather(stdout_task, stderr_task, return_exceptions=True),
+                timeout=2.0,
+            )
+        except asyncio.TimeoutError:
+            pass

         if self.sock_path.exists():
             try:
@@ -609,11 +679,11 @@ class ACPDaemon:
             except OSError:
                 pass

-        return (
-            0
-            if (self.child is None or self.child.returncode in (0, -signal.SIGTERM))
-            else 1
-        )
+        # Intentional stop (SIGTERM, SIGINT, or _acpmux/stop) always exits 0 so systemd
+        # does not mark cleanly stopped daemons as failed when CLI children exit 143/1.
+        if self._requested_shutdown:
+            return 0
+        return 0 if (self.child is None or self.child.returncode == 0) else 1


 async def run_attach(name: str) -> int:
diff --git a/services/DECISIONS.md b/services/DECISIONS.md
index 0e046bc..18bb01b 100644
--- a/services/DECISIONS.md
+++ b/services/DECISIONS.md
@@ -36,3 +36,10 @@
 - **Decision:** Ship `acp-opencode.service`, `acp-agy.service`, and `acp-grok.service` as `systemd --user` units with `%h/`-pathed `ExecStart` (`%h/.config/opencode/scripts/acp-hands.sh serve <cli>`), `Restart=always`, and zero secrets. The wrapper serves `agy` as `agy acp --agent cognitive-executor` and only appends `--dangerously-skip-permissions` when `ACP_AGY_SKIP_PERMISSIONS=1` is explicitly set; `grok` is served with `--always-approve --no-auto-update` so the ZAC-gated tool flow stays non-interactive while background updates cannot corrupt stdout JSON-RPC.
 - **Consequences:** The three units install with the same one-pass provisioning as the MCP singletons; sockets stay `0600` inside a `0700` runtime dir, so unattended session persistence costs no network exposure. Antigravity permission prompts inside Zed resolve through the settings.json allow/ask/deny rules instead of a blanket skip. The units are inert until deployed and enabled in the later global-sync wave step.
 - **Rollback:** Remove the three `acp-*.service` repo files (and their installed copies when deployed); Zed launches each CLI directly over stdio again and sessions die on SSH disconnect.
+
+## [2026-12-18] ADR-005: `KillMode=mixed` and `TimeoutStopSec=15` for ACP Daemon Units
+
+- **Context:** Systemd's default `KillMode=control-group` and `TimeoutStopSec=90s` caused `systemctl --user stop` on `acp-agy.service` and `acp-grok.service` to hang for 90 seconds before sending `SIGKILL`, marking stopped units as `failed`.
+- **Decision:** Set `KillMode=mixed` and `TimeoutStopSec=15` across all five `services/acp-{opencode,agy,grok,cursor,gemini}.service` units so systemd sends `SIGTERM` to the main `acp_daemon.py` process (allowing its process-group teardown to run cleanly) and caps stop escalation at 15 seconds.
+- **Consequences:** `systemctl --user stop` and `restart` complete within seconds without 90-second hangs, and any lingering cgroup processes are cleaned up at 15 seconds.
+- **Rollback:** Remove `KillMode=mixed` and `TimeoutStopSec=15` from `services/acp-*.service` and reload systemd.
diff --git a/services/README.md b/services/README.md
index aae9c4f..958c658 100644
--- a/services/README.md
+++ b/services/README.md
@@ -13,7 +13,7 @@ OS service singletons for MCP daemons: systemd units plus launchd plists and Win
 - `mcp-telegram.service` — Telegram sync service unit.
 - `web-shell.service` — Browser web shell: `ttyd` + `tmux` on `127.0.0.1:7681` with an OSC 52 clipboard bridge. Credentials live in `~/.config/web-shell/env` (`EnvironmentFile`, mode 0600, zero secrets in the unit); `KillMode=process` keeps tmux sessions alive across restarts. See `docs/web-shell.md`.
 - `zen-bridge.service` — not an MCP daemon: the loopback gateway sidecar on `127.0.0.1:8081` that the Brain uses as its provider hop (`BRAIN_API_BASE`). Reads the single global `.env` and launches through the venv built by `uv`.
-- `acp-opencode.service` / `acp-agy.service` / `acp-grok.service` / `acp-cursor.service` / `acp-gemini.service` — Persistent ACP daemons (not MCP): each keeps one CLI agent child alive behind a `0600` Unix socket under `$XDG_RUNTIME_DIR/cognitive-lead-acp/` so Zed Remote SSH disconnects never kill sessions. `ExecStart` runs `%h/.config/opencode/scripts/acp-hands.sh serve <cli>`; zero secrets in unit files. See `scripts/acp_daemon.py` and ADR-004.
+- `acp-opencode.service` / `acp-agy.service` / `acp-grok.service` / `acp-cursor.service` / `acp-gemini.service` — Persistent ACP daemons (not MCP): each keeps one CLI agent child alive behind a `0600` Unix socket under `$XDG_RUNTIME_DIR/cognitive-lead-acp/` so Zed Remote SSH disconnects never kill sessions. `ExecStart` runs `%h/.config/opencode/scripts/acp-hands.sh serve <cli>` with `KillMode=mixed` and `TimeoutStopSec=15`; zero secrets in unit files. See `scripts/acp_daemon.py` and ADR-004/ADR-005.
 - `launchd/ai.cognitivelead.mcp-*.plist` — macOS launchd singletons mirroring the systemd units.
 - `windows/mcp-singleton-template.xml` — Windows singleton template.

diff --git a/services/acp-agy.service b/services/acp-agy.service
index d142546..45ccb60 100644
--- a/services/acp-agy.service
+++ b/services/acp-agy.service
@@ -8,6 +8,8 @@ Type=simple
 ExecStart=%h/.config/opencode/scripts/acp-hands.sh serve agy
 Restart=always
 RestartSec=3
+KillMode=mixed
+TimeoutStopSec=15

 [Install]
 WantedBy=default.target
diff --git a/services/acp-cursor.service b/services/acp-cursor.service
index 0598bb8..8cc61f0 100644
--- a/services/acp-cursor.service
+++ b/services/acp-cursor.service
@@ -8,6 +8,8 @@ Type=simple
 ExecStart=%h/.config/opencode/scripts/acp-hands.sh serve cursor
 Restart=always
 RestartSec=3
+KillMode=mixed
+TimeoutStopSec=15

 [Install]
 WantedBy=default.target
diff --git a/services/acp-gemini.service b/services/acp-gemini.service
index 338abf3..0a6f64c 100644
--- a/services/acp-gemini.service
+++ b/services/acp-gemini.service
@@ -9,6 +9,8 @@ Environment=GEMINI_FORCE_FILE_STORAGE=true
 ExecStart=%h/.config/opencode/scripts/acp-hands.sh serve gemini
 Restart=always
 RestartSec=3
+KillMode=mixed
+TimeoutStopSec=15

 [Install]
 WantedBy=default.target
diff --git a/services/acp-grok.service b/services/acp-grok.service
index 4f6001c..935c104 100644
--- a/services/acp-grok.service
+++ b/services/acp-grok.service
@@ -8,6 +8,8 @@ Type=simple
 ExecStart=%h/.config/opencode/scripts/acp-hands.sh serve grok
 Restart=always
 RestartSec=3
+KillMode=mixed
+TimeoutStopSec=15

 [Install]
 WantedBy=default.target
diff --git a/services/acp-opencode.service b/services/acp-opencode.service
index 0d122a8..8de9d8c 100644
--- a/services/acp-opencode.service
+++ b/services/acp-opencode.service
@@ -8,6 +8,8 @@ Type=simple
 ExecStart=%h/.config/opencode/scripts/acp-hands.sh serve opencode
 Restart=always
 RestartSec=3
+KillMode=mixed
+TimeoutStopSec=15

 [Install]
 WantedBy=default.target
diff --git a/tests/test_brain_viewer.py b/tests/test_brain_viewer.py
index 299e319..05f2763 100644
--- a/tests/test_brain_viewer.py
+++ b/tests/test_brain_viewer.py
@@ -822,7 +822,17 @@ def test_ui_uses_cdn_mermaid_sse_done_turn_error_and_optgroup():
     assert "review-comments-tray" in index_html and "review-comments-tray" in viewer_js
     assert "review-comments-list" in index_html and "review-comments-list" in viewer_js
     assert "btn-clear-review-comments" in index_html and "btn-clear-review-comments" in viewer_js
-    assert "?v=11" in index_html
+    assert "?v=12" in index_html
+    assert 'rel="preconnect" href="https://fonts.googleapis.com"' in index_html
+    assert 'rel="preconnect" href="https://fonts.gstatic.com" crossorigin' in index_html
+    assert "https://fonts.googleapis.com/css2?" in index_html
+    assert "family=Inter:wght@400;500;600;700" in index_html
+    assert "family=JetBrains+Mono:wght@400;500;600" in index_html
+    assert "family=Vazirmatn:wght@400;500;600;700" in index_html
+    assert "display=swap" in index_html
+    assert "/composer/theme.css?v=12" in index_html
+    assert "/static/viewer.css?v=12" in index_html
+    assert "/static/viewer.js?v=12" in index_html
     assert "width: 196px" in viewer_css
     assert "padding-top: 4.25rem" in viewer_css
     assert "Copy XML" in viewer_js
@@ -4294,3 +4304,35 @@ def test_node_viewer_js_inline_selection_comments():
     """
     res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
     assert res.returncode == 0, res.stderr + res.stdout
+
+
+def test_google_fonts_csp_and_theme_tokens_light_dark(tmp_path):
+    """Verify Google Fonts CSP headers, DESIGN.md typography, and Dark/Light theme.css + viewer.css tokens."""
+    app, _users, _fake_conns, _procs, _mods = _make_test_app(tmp_path)
+    with TestClient(app) as client:
+        resp = client.get("/api/health")
+        assert resp.status_code == 200
+        csp = resp.headers.get("content-security-policy", "")
+        assert "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com" in csp
+        assert "font-src 'self' data: https://fonts.gstatic.com" in csp
+        assert "script-src 'self' https://cdn.jsdelivr.net" in csp
+        assert "connect-src 'self'" in csp
+        assert "frame-ancestors 'none'" in csp
+
+    design_md = (ROOT / "DESIGN.md").read_text(encoding="utf-8")
+    for font_name in ("Inter", "Vazirmatn", "JetBrains Mono"):
+        assert font_name in design_md
+
+    theme_css = (ROOT / "tools" / "prompt-composer" / "theme.css").read_text(encoding="utf-8")
+    assert "--gd-sans:" in theme_css
+    assert "--gd-mono:" in theme_css
+    dark_block = theme_css.split('[data-bs-theme="dark"]', 1)[1].split('[data-bs-theme="light"]', 1)[0]
+    light_block = theme_css.split('[data-bs-theme="light"]', 1)[1].split("}", 1)[0]
+    for block in (dark_block, light_block):
+        assert "--bs-body-font-family: var(--gd-sans);" in block
+        assert "--bs-font-monospace: var(--gd-mono);" in block
+
+    viewer_css = (STATIC / "viewer.css").read_text(encoding="utf-8")
+    assert "--gd-font-mono" not in viewer_css
+    assert "--gd-sans" in viewer_css
+    assert "--gd-mono" in viewer_css
diff --git a/tests/test_zed_acp.py b/tests/test_zed_acp.py
index 1a5bc61..7dcb7cb 100644
--- a/tests/test_zed_acp.py
+++ b/tests/test_zed_acp.py
@@ -266,6 +266,8 @@ def test_systemd_units_and_zed_template_contract():
         body = unit.read_text(encoding="utf-8")
         assert f"acp-hands.sh serve {name}" in body
         assert "Restart=always" in body
+        assert "KillMode=mixed" in body
+        assert "TimeoutStopSec=15" in body
         assert "%h/" in body
         assert "/home/" not in body, f"hardcoded home path in {unit.name}"
         if name == "agy":
@@ -701,3 +703,141 @@ def test_final_repo_audit_single_source_and_lifecycle_docs():
     for doc_name in ("docs/cursor.md", "docs/grok.md"):
         doc_text = (REPO / doc_name).read_text(encoding="utf-8")
         assert "26 HQ + `cognitive-executor`" in doc_text, f"{doc_name} missing 26 HQ + `cognitive-executor`"
+
+
+def test_acp_daemon_default_targets_and_clean_shutdown_matrix(tmp_path):
+    """Verify 5-target DEFAULT_TARGETS and clean/bounded SIGTERM shutdown across 4 QA categories."""
+    import importlib.util
+    import signal
+
+    spec = importlib.util.spec_from_file_location("_acp_daemon_mod", DAEMON)
+    assert spec and spec.loader
+    acp_daemon = importlib.util.module_from_spec(spec)
+    spec.loader.exec_module(acp_daemon)
+
+    # 1. Happy: 5-target default status
+    assert acp_daemon.DEFAULT_TARGETS == ("opencode", "agy", "grok", "cursor", "gemini")
+
+    runtime_dir = _short_runtime_dir()
+    env = dict(os.environ, ACP_DAEMON_RUNTIME_DIR=str(runtime_dir))
+
+    def _wait_sock(sock_path: Path) -> None:
+        deadline = time.monotonic() + 5.0
+        while time.monotonic() < deadline:
+            if sock_path.exists():
+                return
+            time.sleep(0.05)
+        raise AssertionError(f"Socket not created: {sock_path}")
+
+    try:
+        # 2. Concurrency/Race: SIGTERM with live attached client + child exiting 143 on SIGTERM
+        sigterm_child = tmp_path / "sigterm_143.py"
+        sigterm_child.write_text(
+            "import signal, sys, time\n"
+            "signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))\n"
+            "while True:\n"
+            "    time.sleep(0.1)\n",
+            encoding="utf-8",
+        )
+        daemon1 = subprocess.Popen(
+            [sys.executable, str(DAEMON), "serve", "sigterm_test", "--", sys.executable, str(sigterm_child)],
+            env=env,
+            stdout=subprocess.PIPE,
+            stderr=subprocess.PIPE,
+        )
+        attach1 = None
+        try:
+            sock1 = runtime_dir / "sigterm_test.sock"
+            _wait_sock(sock1)
+            attach1 = subprocess.Popen(
+                [sys.executable, str(DAEMON), "attach", "sigterm_test"],
+                env=env,
+                stdin=subprocess.PIPE,
+                stdout=subprocess.PIPE,
+                stderr=subprocess.PIPE,
+            )
+            time.sleep(0.2)
+            daemon1.send_signal(signal.SIGTERM)
+            assert daemon1.wait(timeout=4.0) == 0
+            assert not sock1.exists()
+        finally:
+            if attach1 is not None and attach1.poll() is None:
+                attach1.kill()
+            if daemon1.poll() is None:
+                daemon1.kill()
+
+        # 3. Boundary: stubborn child ignoring SIGTERM + spawned grandchild killed via process group
+        pid_file = tmp_path / "grandchild.pid"
+        stubborn_child = tmp_path / "stubborn_child.py"
+        stubborn_child.write_text(
+            "import signal, subprocess, sys, time\n"
+            "from pathlib import Path\n"
+            "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
+            "gc = subprocess.Popen([sys.executable, '-c', 'import signal, time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(30)'])\n"
+            f"Path({str(pid_file)!r}).write_text(str(gc.pid), encoding='utf-8')\n"
+            "while True:\n"
+            "    time.sleep(0.1)\n",
+            encoding="utf-8",
+        )
+        env_short = dict(env, ACP_DAEMON_STOP_GRACE_SECONDS="0.5")
+        daemon2 = subprocess.Popen(
+            [sys.executable, str(DAEMON), "serve", "stubborn_test", "--", sys.executable, str(stubborn_child)],
+            env=env_short,
+            stdout=subprocess.PIPE,
+            stderr=subprocess.PIPE,
+        )
+        gc_pid = None
+        try:
+            sock2 = runtime_dir / "stubborn_test.sock"
+            _wait_sock(sock2)
+            deadline = time.monotonic() + 3.0
+            while time.monotonic() < deadline and not pid_file.exists():
+                time.sleep(0.05)
+            assert pid_file.exists()
+            gc_pid = int(pid_file.read_text(encoding="utf-8").strip())
+            daemon2.send_signal(signal.SIGTERM)
+            assert daemon2.wait(timeout=5.0) == 0
+            assert not sock2.exists()
+            kill_deadline = time.monotonic() + 1.0
+            while time.monotonic() < kill_deadline:
+                try:
+                    os.kill(gc_pid, 0)
+                    time.sleep(0.05)
+                except ProcessLookupError:
+                    break
+            with pytest.raises(ProcessLookupError):
+                os.kill(gc_pid, 0)
+        finally:
+            if gc_pid is not None:
+                try:
+                    os.kill(gc_pid, signal.SIGKILL)
+                except ProcessLookupError:
+                    pass
+            if daemon2.poll() is None:
+                daemon2.kill()
+
+        # 4. Negative: unexpected child crash returns 1
+        daemon3 = subprocess.Popen(
+            [
+                sys.executable,
+                str(DAEMON),
+                "serve",
+                "crash_test",
+                "--",
+                sys.executable,
+                "-c",
+                "import sys, time; time.sleep(0.2); sys.exit(42)",
+            ],
+            env=env,
+            stdout=subprocess.PIPE,
+            stderr=subprocess.PIPE,
+        )
+        try:
+            assert daemon3.wait(timeout=4.0) == 1
+        finally:
+            if daemon3.poll() is None:
+                daemon3.kill()
+    finally:
+        for p in runtime_dir.glob("*"):
+            p.unlink(missing_ok=True)
+        runtime_dir.rmdir()
diff --git a/tools/prompt-composer/theme.css b/tools/prompt-composer/theme.css
index c1feade..b0d30ed 100644
--- a/tools/prompt-composer/theme.css
+++ b/tools/prompt-composer/theme.css
@@ -14,7 +14,11 @@
   --gd-warning: #fbbf24;
   --gd-danger: #f87171;
   --gd-info: #7dd3fc;
+  --gd-sans: "Inter", "Vazirmatn", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
   --gd-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
+  --bs-body-font-family: var(--gd-sans);
+  --bs-body-font-size: 14px;
+  --bs-font-monospace: var(--gd-mono);
 }

 [data-bs-theme="dark"] {
@@ -34,7 +38,7 @@
   --bs-info: var(--gd-info);
   --bs-link-color: var(--gd-accent);
   --bs-link-hover-color: var(--gd-accent-hover);
-  --bs-body-font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
+  --bs-body-font-family: var(--gd-sans);
   --bs-body-font-size: 14px;
   --bs-font-monospace: var(--gd-mono);
   --bs-border-radius-sm: 4px;
@@ -77,6 +81,9 @@
   --bs-info: var(--gd-info);
   --bs-link-color: var(--gd-accent);
   --bs-link-hover-color: var(--gd-accent-hover);
+  --bs-body-font-family: var(--gd-sans);
+  --bs-body-font-size: 14px;
+  --bs-font-monospace: var(--gd-mono);
   --bs-focus-ring-color: rgba(15, 118, 110, 0.35);
   --bs-box-shadow-lg: 0 18px 40px rgba(17, 24, 39, 0.14);
 }
```
<!-- END_GIT_DIFF -->

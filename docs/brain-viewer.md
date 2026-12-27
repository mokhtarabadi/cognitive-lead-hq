# Brain ACP Chat Operator Guide

`brain-viewer` serves the loopback ACP Brain chat bridge and authenticated multi-tab web UI on `127.0.0.1:8110` (replaces the removed Brain Viewer MCP server).

## Run

```bash
uv run --with 'agent-client-protocol>=0.6,<1.0' --with 'httpx>=0.27' --with 'starlette>=0.40' --with 'uvicorn>=0.30' python brain-viewer/server.py --host 127.0.0.1 --port 8110 --secure-cookies
```

Production runs via `services/brain-viewer.service` (user unit). Canonical state lives at `~/.local/state/brain-viewer/acp-chat.sqlite`. When only the legacy `~/.local/state/mcp-brain-viewer/acp-chat.sqlite` exists, `_default_db_path()` falls back to it automatically without dropping uncheckpointed WAL history.

Offline host cutover for existing installations:

```bash
set -euo pipefail
if systemctl --user is-active --quiet mcp-brain-viewer.service; then
  systemctl --user stop mcp-brain-viewer.service
fi
if systemctl --user is-enabled --quiet mcp-brain-viewer.service; then
  systemctl --user disable mcp-brain-viewer.service
fi
rm -f ~/.config/systemd/user/mcp-brain-viewer.service
mkdir -p ~/.local/state
mv ~/.local/state/mcp-brain-viewer ~/.local/state/brain-viewer
cp services/brain-viewer.service ~/.config/systemd/user/brain-viewer.service
systemctl --user daemon-reload
systemctl --user enable --now brain-viewer.service
```

## Auth & Security

- Login reuses `~/.config/opencode/planner-users.json` (PBKDF2). Missing file or `auth_enabled: false` fails closed with `401`.
- Disabling a user revokes active cookies, Bearer tokens created by that user, and SSE streams immediately.
- Cookie-authenticated `POST`/`PATCH`/`DELETE` routes reject cross-origin `Origin` or cross-site `Sec-Fetch-Site`. A `Host` header without an explicit port compares against the `Origin` scheme default port (`80` or `443`). `/api/tokens*` and `/api/sessions/{id}/relay/*` also require `X-Requested-With: brain-viewer`. `POST /api/login` rejects mismatched Origin or Sec-Fetch-Site with `403`. `POST /api/logout` still clears an expired `bv_session` cookie with `200` after the same-origin check, and rejects cross-origin logout with `403`.
- Loopback Bearer tokens (`Authorization: Bearer bv_tok_...`) work only on direct loopback requests. Any forwarded proxy header (`X-Forwarded-*`, `CF-Connecting-IP`, `Forwarded`, `X-Real-IP`) fails closed with `403`. Scopes are `read`, `chat`, and `relay`. Cookie sessions keep the full scope set. `/api/tokens*` is cookie-only.
- Mint a token with `POST /api/tokens` (browser) or `uv run python brain-viewer/server.py --create-token <label> --token-scopes read,chat,relay` (optional `--token-user` and `--out-file`). `--out-file` writes the raw token atomically with mode `0600` and refuses symlinks. Without `--out-file` the raw token is printed once to stdout. The CLI exits without starting Uvicorn.
- Zero-tool Brain isolation: `acp_bridge.py` spawns only zero-tool `cognitive-brain` profiles (`agy`, `opencode`, `gemini`, `grok`) with `mcp_servers=[]` and denies all ACP permission/filesystem/terminal requests. `cursor-agent acp` remains excluded until it supports server-side tool disabling.

## API v2, Project Binding, and Relay Inbox

- Bind a chat to an absolute worktree with `POST /api/sessions` or `PATCH /api/sessions/{id}` (`project_root`, optional `project_slug`, `relay_mode` `manual|assisted|auto`, `hands_target`, `force_rebind`). The root must exist, contain `tasks/`, and stay outside forbidden system directories. Empty `project_root` unbinds the session. A slug-only `PATCH` validates `project_slug` and returns `400` when the slug is invalid. A second active bind of the same canonical root returns `409` with `existing_session_id` unless `force_rebind` is true. Mutations on an archived session do not unbind or collide with the active owner of that root.
- Resolve a bound session with `GET /api/projects` or `GET /api/projects/resolve?project_root=...`. Inspect relay state with `GET /api/sessions/{id}/relay`. Poll a finished turn with `GET /api/sessions/{id}/turns/{turn_id}` or one message with `GET /api/sessions/{id}/messages/{message_id}`.
- `POST /api/sessions/{id}/prompt` returns `202` plus `turn_id`. SSE `done` includes a compact `classification` (`kind`, `handoff_kind`, `gate_required`, `gate_label`, `verdict`, `xml_count`, `xml_types`). Gate turns also publish `relay_gate`.
- `POST /api/sessions/{id}/relay/export` writes Hands XML to `tasks/.relay/inbox/<handoff_id>.xml` and returns `trigger_text` (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`). `tasks/.relay/` is gitignored. Delivery refuses symlink path components and payloads over `1 MiB`. `hands_target.driver` defaults to `inbox`. `driver="tmux"` still writes the inbox file, then pastes only that one-line pointer into a verified pane whose command is an allowlisted Hands CLI and whose cwd is inside `project_root`. `tmux_window` defaults to `hands`. `node` is accepted only inside that window. `auto_spawn` may start an allowlisted Hands CLI when the session or window is missing. Unsafe panes, paths, triggers, or tmux errors return `delivery_mode="inbox_fallback"` and keep the inbox file.
- `POST /api/sessions/{id}/relay/pause` and `POST /api/sessions/{id}/relay/resume` require relay scope, same-origin CSRF, and `X-Requested-With: brain-viewer`. Both publish SSE `relay_state`. Pause makes Bearer export return `409` and suppresses Manager-turn auto-delivery. Resume accepts optional `reset_loop: true`. In `auto` mode, hotfix export rounds 1 through 3 succeed and round 4 pauses the session, publishes `relay_gate`, and returns `409`.
- `POST /api/sessions/{id}/relay/ack` accepts optional `diff_hash` (non-empty, at most 128 chars). Three identical trailing hashes pause the session and publish `relay_state` plus `relay_gate`. Empty or longer hashes return `400`.
- In `assisted` or `auto`, a finished Manager turn may auto-deliver eligible Hands XML after provenance checks. `sender="hands"` turns never auto-deliver. Paused sessions skip auto-delivery. Successful delivery publishes SSE `relay_handoff`.
- Opt-in Telegram Human-Gate pings require `hands_target.telegram_ping=true` plus `BRAIN_VIEWER_TELEGRAM_BOT_TOKEN` and `BRAIN_VIEWER_TELEGRAM_CHAT_ID`. Optional `BRAIN_VIEWER_TELEGRAM_THREAD_ID` sets `message_thread_id`. Messages are HTML, omit prompts and diffs, and stay silent when unconfigured, cancelled, or inside the 30-second cooldown.
- Provenance gates: discovery and hotfix XML export without a new approval. Implementation XML requires the latest preceding user turn after any prior implementation or closure XML to be Manager `approved`. Closure XML requires a `PO_REVIEW_PENDING` assistant turn and a later Manager `Approved for closure` or `Close task` turn after the most recent preceding implementation or closure XML, both strictly before the exported closure XML. A later closure XML cannot reuse an earlier task approval. Unapproved export returns `409`. Hands-sent approval literals do not satisfy the Manager gate.
- `POST /api/sessions/{id}/relay/ack` records `acked` or `failed` for a handoff. The chat UI never auto-executes Hands XML. tmux paste sends only the inbox trigger pointer.

## Voice Recording & FFmpeg Transcoding

- **Browser capture (`#btn-record-voice`, `#voice-tray`):** Shown on sessions whose ACP harness advertises `prompt_capabilities.audio = true`. Requires HTTPS or `localhost` secure context (`navigator.mediaDevices.getUserMedia` + `MediaRecorder`), enforces a `3:00` (`180s`) clip ceiling, `10 MiB` per-clip cap, and combined `4`-item media cap with image attachments. Single clips render in the legacy `<audio controls>` `#voice-preview-audio` slot with `Download` (`brain-voice-YYYYMMDD-HHMMSS-N.<ext>` on `blob:` URL, zero network), `Delete`, `+ Add voice`, and `Send voice`; 2–4 clips render in `#voice-clips-list` with per-clip playback, `Download`, and `Remove`. Draft clips and pending attachments persist per session in memory and fail-soft `IndexedDB` (`bv_voice_drafts_v1`, 40 MiB cap), survive session switches, send failures, and page reloads, and are cleared/revoked on `202 Accepted` (scoped to sent clip IDs), session delete, or logout.
- **Server normalization (`brain-viewer/audio.py`):** `POST /api/sessions/{id}/prompt` validates `audio/*` MIME codec parameters (`normalize_media_mime`), fast-fails when `prompt_capabilities.audio` is `false`, passes clean canonical uploads (`audio/wav`, `audio/mpeg`, `audio/ogg`, `audio/flac`, `audio/aac` with `transcode=False`) through untouched, and normalizes browser recordings via FFmpeg to `audio/wav` (24 kHz mono PCM16, default) or `audio/mpeg` (192 kbps MP3 when `BRAIN_VIEWER_AUDIO_FORMAT=mp3`).
- **Hardening & errors:** Uses `asyncio.create_subprocess_exec` (no `shell=True`) with `-protocol_whitelist file` and magic-byte container demuxer allowlisting (`detect_audio_demuxer`) before `-i`, `-map 0:a:0 -vn -sn -dn -t 200` anti-bomb cap, `15s` timeout + `SIGKILL`, `asyncio.Semaphore(2)`, and `TemporaryDirectory` cleanup. Override binary path with `BRAIN_VIEWER_FFMPEG`. Surfaces HTTP `503` (missing FFmpeg), `422` (unrecognized/corrupt audio), `504` (timeout), and `413` (`> 10.5 MB` output).

## Focus Mode, Fullscreen & Sidebar Actions

- **Focus Mode (`#btn-focus-mode`, `Alt+Shift+F`):** Collapses `#inbox-sidebar`, `.app-header`, and `#acp-meta-bar` via `.chat-workspace.focus-mode`, expands `.feed` and `.composer-box` to `980px`, persists the preference in `localStorage` (`bv_focus_mode`), and keeps the floating `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`) pinned at the top-end corner so controls are always reachable.
- **Browser Fullscreen (`#btn-fullscreen-toggle`):** Pairs `.focus-mode` with `document.documentElement.requestFullscreen()` and syncs on `fullscreenchange`. If the Fullscreen API is unavailable or rejected, it falls back cleanly to CSS Focus Mode without throwing.
- **Unified sidebar:** Desktop uses a `260px` collapsible sidebar (`#btn-sidebar-toggle`, persisted as `bv_sidebar_collapsed`); mobile (`<= 859px`) uses a slide-over drawer with backdrop.
- **Escape & Shortcuts:** `Alt+Shift+F` toggles Focus Mode; `Alt+Shift+L` toggles Light/Dark theme (`bv_theme`); `Ctrl/Cmd+K` focuses session search (expanding/opening the sidebar when needed). `Escape` unwinds strictly in order: inline rename -> `#selection-comment-popover` -> `#relay-popover` -> `#notify-popover` -> `#phrases-menu` -> `#slash-menu` -> open sidebar row actions -> mobile sidebar drawer -> Focus Mode + Browser Fullscreen. The compact `#relay-status-bar` under the header shows the bound project, any active gate (`Plan ready`, `Clarification needed`, `PO closure pending`), `#relay-paused-badge`, and `#btn-relay-pause`. `#btn-relay-settings` opens `#relay-popover` to bind a project root, choose relay mode, delivery driver, tmux window, and mint a loopback API token. Every close of `#relay-popover` wipes the one-time token field. `GET /api/sessions/{id}` returns `active_gate` so switching chats hydrates only that session's gate pill.
- **Composer Paste (`#btn-paste-clipboard`):** Reads `navigator.clipboard.readText()` and inserts at the caret only for the session that started the read. Text under `4096` UTF-8 bytes flashes `Pasted`. Text of `4096` UTF-8 bytes or more becomes a `Pasted file` chip and flashes `Attached`. An empty clipboard flashes `Empty`. A denied or missing clipboard API shows an error that names `Ctrl+V` and returns focus to `#chat-input`.
- **Golden Phrases (`#btn-quick-phrases`, `#phrases-menu`):** Opens a curated insert-only menu. Clicking a phrase, including `Approved`, `Approved for closure`, and `Close task`, only fills `#chat-input`. Arrow keys, `Enter`, and `Tab` work while the trigger button is focused. Selection never submits the composer. The phrases menu and slash menu close each other.
- **Swipe-to-Reveal & `⋯` Row Actions:** Each sidebar session row exposes a `⋯` (`.session-more-btn`) toggle and supports horizontal touch swipe-left (open) / swipe-right (close) with a vertical-scroll guard (`|dx| > |dy| * 1.2`) and single-open exclusivity.

## Minimal Message Actions

- Assistant messages show compact actions: `Copy` (full response), `Copy fences` (when fenced blocks exist), `Expand all` / `Collapse all` (when two or more fenced blocks exist), and `Send to Hands` (`.btn-relay-export`) on bound sessions whose assistant card has `xml_count > 0`. A successful export copies the inbox trigger pointer and keeps XML copy available.
- User messages show `Copy` and `Reuse` (loads the prompt into the composer for editing without submitting).
- Messages with timestamps show a tabular `HH:MM` label; streaming placeholders hide actions until completion.

## Inline Selection Commenting (Markdown & OpenUI)

- **Floating trigger (`#selection-comment-popover`):** Selecting `>= 2` characters inside any rendered assistant `.msg-body` (Markdown, OpenUI, or Code fences) opens a floating `Comment` pill clamped to the viewport. Selections inside `.msg-user`, `.streaming-plain`, interactive controls, or spanning multiple message cards are ignored.
- **Location anchors & editor:** Clicking `Comment` opens `#selection-comment-editor` with the resolved location (`Msg #seq · OpenUI|Markdown|Code · <section>`), the quoted snippet (clipped at `1200` chars), and a comment textarea (`Enter` submits, `Shift+Enter` inserts newline, `Escape` closes).
- **Review tray (`#review-comments-tray`):** Comments accumulate per session in `localStorage` (`bv_review_comments:<session_id>`, up to `25` items / `64 KiB`), with `Jump` (scrolls and highlights the target message card), `Edit`, `×`, and `Clear all`.
- **Structured submission:** Submitting `#composer-form` formats queued comments into `### Manager Inline Review Comments` with `> **MANAGER REVIEW:**` lines (followed by `### Additional Notes` if composer text is present), restores comments on HTTP failure, and clears them on `202 Accepted`.

## Edge Routing

`brain.surfshield.org` proxies to `127.0.0.1:8110`. `/mcp` is removed (`404`).

## Typography & CSP

- **CDN-first webfonts (`display=swap`), icon-only buttons & PWA:** `brain-viewer` loads `Inter`, `Vazirmatn` (Persian/RTL), and `JetBrains Mono` from Google Fonts v2 CDN, Bootstrap 5.3.3 CSS, and `bootstrap-icons@1.11.3` CSS from pinned jsDelivr with verified SHA-384 SRI (`crossorigin="anonymous"`). Chrome/toolbar/action buttons use compact `.btn-icon-only` controls (`bi-*` + `.sr-only` + `aria-label` + `title`). Pure-stdlib `brain-viewer/pwa_icons.py` serves public `GET`-only `/manifest.webmanifest` (`id: "/?app=brain-acp-chat"`, `display: "standalone"`), `/icon.svg`, `/apple-touch-icon.png`, `/icon-192.png`, `/icon-512.png`, and `/icon-maskable-512.png`, paired with `#btn-install-app` (`beforeinstallprompt` / `appinstalled`). Zero vendored assets and zero offline caching in `/sw.js`. Chat prose defaults to `15.5px` (`12.5px` floor for labels/chips, `14px` mono) and can be zoomed via header `A-`/`100%`/`A+` controls (`bv_font_scale_v1`, `0.85..1.35`).
- **CSP allowlist (`brain-viewer/server.py`):** `_CSP` permits `style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com`, `font-src 'self' data: https://fonts.gstatic.com https://cdn.jsdelivr.net`, and `manifest-src 'self'`, while keeping `script-src 'self' https://cdn.jsdelivr.net`, `connect-src 'self'`, and `frame-ancestors 'none'`.

## Auto-RTL (Persian / Arabic / RTL Languages)

- `detectTextDirection()` in `brain-viewer/static/safe-markdown.js` scores strong RTL vs LTR characters after stripping fenced code, inline backticks, and URLs, so a Persian message that opens with an English path still renders RTL.
- Markdown blocks stamp `dir="rtl"` or `dir="ltr"` per paragraph, heading, list item, blockquote, and table cell; `sanitizeAttrs()` validates `dir` to `ltr|rtl|auto` only.
- Live streaming text and `#chat-input` update direction from the buffered value, while code blocks, fences, Mermaid diagrams, and timestamps stay strict `dir="ltr"` with `unicode-bidi: isolate`.

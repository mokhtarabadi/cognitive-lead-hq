# Slice: brain-workbench

## Duties

Loopback web UI for reviewing a prompt-only Brain. Login uses the planner user file. OpenCode and Grok run as `cognitive-brain-ui` with no tools. Antigravity resumes idle saved chats as `cognitive-brain`. The page is a chat layout: session list, transcript bubbles, and a fixed composer. Spacing, bubble shape, and the review drawer follow the Brain Review Workbench section in `DESIGN.md`. The Manager copies XML out by hand.

## Files

- `server.py` — Starlette app on `127.0.0.1:8110`. Strict CSP, HSTS on forwarded HTTPS, CSRF, SSE turns, a resume websocket at `/api/ws`, and an explicit loopback bind guard. A dropped browser does not cancel the CLI. The launch environment must carry a uvicorn websocket implementation (`wsproto`); without one every `/api/ws` upgrade is rejected.
- `auth.py` — PBKDF2-HMAC-SHA256 check aligned with `mcp-planner-server/manage_users.py`, plus a sliding login lockout.
- `allowlist.py` — Registered project directories. Symlinks and `..` never widen the set.
- `storage.py` — SQLite sessions, turns, review comments, and per-runner model prefs. Timestamps come from `clock.py`. `title_custom`, `cli_agent`, `model`, and `variant` are added with `ALTER TABLE` when an older file lacks them. The first user message names a "New session". A custom rename is kept.
- `parser.py` — Server twin of `static/segmenter.js` and `static/review-queue.js`.
- `runners/` — `opencode run` with cwd set to `brain-ui-profile`, `grok --prompt-file`, and `agy --print=<prompt>` with flags first. No `shell=True`. A fresh Grok turn passes `-s` with a new id. `agy_runner.py` refuses a live or malformed conversation id before spawn, rejects a prompt over the argv ceiling, and parses the real stream-json shape (`event`, `step_update.text_delta`, `result.response`).
- `cli_history.py` — Read-only transcripts for agy SQLite, grok `chat_history.jsonl`, and OpenCode session export. It does not start a TUI.
- `turn_hub.py` — In-memory turn log. Unsubscribe does not set cancel.
- `static/` — Zero-CDN chat shell. Session list on the left, bubbles in the center, composer docked at the bottom. A chat opens on the latest 12 turns. Load 12 earlier turns reveals the rest. Markdown longer than 4000 characters, OpenUI, and Mermaid stay collapsed until expanded. Import saved chat lists agy, OpenCode, and grok conversations and continues only idle agy chats. The review drawer shows quota, model, and variant. The websocket resumes a turn after reconnect. One socket keeps one subscription, and a new resume replaces the previous chat. Closing the socket does not cancel the turn. Colors come from `--gd-*` in `tools/prompt-composer/theme.css`. Bootstrap, theme, and `openui-preview.js` are served from `tools/prompt-composer/`.
- `README.md` — This contract.
- `DECISIONS.md` — Architectural decisions for the slice.

## Key Risks & Invariants

- `system-prompt.manual.md`, every `cognitive-brain` profile, `mcp-brain-bridge/`, and `zen-bridge/` stay unmodified.
- Missing, disabled, or empty user files reject every login.
- The process binds loopback unless `--allow-non-loopback` is passed. TLS is a reverse proxy in front.
- HTML from the model is escaped before Markdown parsing. OpenUI HTML passes a repeated allowlist, and protocol-relative URLs are dropped. CSP is `script-src 'self'` with no `unsafe-inline` and no `element.style` writes. The selection bar is a fixed dock.
- A disabled user, or `auth_enabled: false`, deletes the cookie session. Switching runners clears the CLI resume id. History sent to a runner excludes the turn that is still starting. A resumed CLI chat is not sent the hydrated transcript again.
- Closing the page does not stop a running turn. Only Stop does. Agy history is opened with SQLite `mode=ro`.
- A Brain subprocess starts only with a `project_id` that resolves inside the allowlist.

## Local startup

```bash
python3 mcp-planner-server/manage_users.py add --username manager --role admin --projects /home/mohammad/cognitive-lead-hq
uv run --with 'mcp[cli]>=1.0,<2.0' --with wsproto python tools/brain-workbench/server.py --projects /home/mohammad/cognitive-lead-hq
```

Open `http://127.0.0.1:8110`. See `docs/brain-workbench.md` for Caddy and cloudflared.

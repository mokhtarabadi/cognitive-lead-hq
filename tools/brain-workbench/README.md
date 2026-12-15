# Slice: brain-workbench

## Duties

Loopback web UI for reviewing a prompt-only Brain. Login uses the planner user file. OpenCode and Grok run as `cognitive-brain-ui` with no tools. The page renders sanitized Markdown, OpenUI, Mermaid source, and Hands XML. The Manager copies XML out by hand.

## Files

- `server.py` — Starlette app on `127.0.0.1:8110`. Strict CSP, CSRF, SSE turns, and an explicit loopback bind guard.
- `auth.py` — PBKDF2-HMAC-SHA256 check aligned with `mcp-planner-server/manage_users.py`, plus a sliding login lockout.
- `allowlist.py` — Registered project directories. Symlinks and `..` never widen the set.
- `storage.py` — SQLite sessions, turns, and review comments. Timestamps come from `clock.py`.
- `parser.py` — Server twin of `static/segmenter.js` and `static/review-queue.js`.
- `runners/` — `opencode run` with cwd set to `brain-ui-profile`, and `grok --prompt-file`. No `shell=True`. A fresh Grok turn passes `-s` with a new id.
- `static/` — Zero-CDN shell. Bootstrap, theme, and `openui-preview.js` are served from `tools/prompt-composer/`.
- `README.md` — This contract.
- `DECISIONS.md` — Architectural decisions for the slice.

## Key Risks & Invariants

- `system-prompt.manual.md`, every `cognitive-brain` profile, `mcp-brain-bridge/`, and `zen-bridge/` stay unmodified.
- Missing, disabled, or empty user files reject every login.
- The process binds loopback unless `--allow-non-loopback` is passed. TLS is a reverse proxy in front.
- HTML from the model is escaped before Markdown parsing. OpenUI HTML passes a repeated allowlist, and protocol-relative URLs are dropped. CSP is `script-src 'self'` with no `unsafe-inline` and no `element.style` writes. The selection bar is a fixed dock.
- A disabled user, or `auth_enabled: false`, deletes the cookie session. Switching runners clears the CLI resume id. History sent to a runner excludes the turn that is still starting.
- A Brain subprocess starts only with a `project_id` that resolves inside the allowlist.

## Local startup

```bash
python3 mcp-planner-server/manage_users.py add --username manager --role admin --projects /home/mohammad/cognitive-lead-hq
uv run --with 'mcp[cli]>=1.0,<2.0' python tools/brain-workbench/server.py --projects /home/mohammad/cognitive-lead-hq
```

Open `http://127.0.0.1:8110`. See `docs/brain-workbench.md` for Caddy and cloudflared.

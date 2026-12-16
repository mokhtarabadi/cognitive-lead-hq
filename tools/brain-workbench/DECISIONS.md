# Architectural Decisions: brain-workbench

## [2026-12-15] ADR-001: Starlette, SQLite, and zero-CDN Option O1

- **Context:** Phase 1 needs an authenticated browser in front of two local Brain CLIs. The repo has no FastAPI app and no Node bundler. Probes showed Starlette 1.10, Uvicorn 0.57, and httpx 0.29 via `uv run`.
- **Decision:** Ship a Starlette app, a SQLite file, and a static shell that reuses Prompt Composer Bootstrap, theme, and `openui-preview.js`. No CDN.
- **Consequences:** Tests run under `uv run --with 'mcp[cli]'`. The browser has no build step.
- **Rollback:** Delete `tools/brain-workbench/` and the workbench tests.

## [2026-12-15] ADR-002: cognitive-brain-ui profile isolation

- **Context:** The workbench prompt must include OpenUI Lang. Terminal Brain sessions must not.
- **Decision:** Generate `cognitive-brain-ui` beside `cognitive-brain`. OpenCode gets `brain-ui-profile/` with `default_agent` set to the UI agent. Grok gets `agents/cognitive-brain-ui.md` with `promptMode: full` and `tools: []`.
- **Consequences:** `oc-brain` and `grok-brain` shell aliases still launch `cognitive-brain`. Only the workbench runners point at the UI profile.
- **Rollback:** Stop emitting the UI agent and point the runners back at `cognitive-brain`.

## [2026-12-15] ADR-003: Fail-closed Markdown and CSP without unsafe-inline

- **Context:** Brain text can contain HTML. A single inline script would bypass the login boundary.
- **Decision:** Escape Markdown before parsing. Run OpenUI HTML through an allowlist that drops scripts, event handlers, and unsafe URLs. Serve a CSP of `script-src 'self'` and `frame-ancestors 'none'`.
- **Consequences:** The shell uses external script files and `addEventListener` only. The allowlist repeats so a nested tag cannot unwrap into `<script>`, and `//host` URLs are rejected. The selection bar is positioned in CSS, not with `element.style`. Rich HTML from the model renders as text.
- **Rollback:** Remove the allowlist and CSP middleware. Do not do that on a host that accepts logins.

## [2026-12-15] ADR-004: Loopback process and external TLS

- **Context:** Spawning a CLI from a web request is remote code execution if the bind address is public and auth is weak.
- **Decision:** Default `--host` is `127.0.0.1`. Any other host exits unless `--allow-non-loopback` is set. HTTPS is Caddy or cloudflared in front of the loopback port. Cookies gain `Secure` when `X-Forwarded-Proto` is `https` or `--secure-cookies` is set.
- **Consequences:** The workbench is not an edge server. The operator guide owns the TLS recipes.
- **Rollback:** Remove the bind guard. That reopens a public listener.

## [2026-12-16] ADR-005: agy resume is idle-only and legacy agent

- **Context:** The Manager wants saved agy chats, including old tmux sessions, inside the workbench. A live TUI cannot be attached. Those chats were started as `cognitive-brain`, not `cognitive-brain-ui`.
- **Decision:** `agy-brain` lists `agy conversations list` and imports an idle id with `cli_agent=cognitive-brain`. Ids in `WORKBENCH_AGY_DENY_CONVERSATIONS`, `AGY_CONVERSATION_ID`, or a running `agy` command line return 409 and never spawn. Fresh workbench turns use `cognitive-brain-ui` only when `WORKBENCH_AGY_UI_AGENT=1`. Otherwise they use `cognitive-brain`, which is what `agy agents` lists today. SQLite gains `title_custom` and `cli_agent` by idempotent `ALTER TABLE`.
- **Consequences:** The planning pane stays up. A resumed chat keeps its old agent. The systemd unit does not need a new flag because `agy` is already on `PATH` via `~/.local/bin`.
- **Rollback:** Drop the `agy-brain` runner and the import route. Existing sessions remain readable.

## [2026-12-16] ADR-006: Chat surface follows DESIGN.md

- **Context:** The workbench already used `--gd-*` tokens, but `DESIGN.md` did not describe the chat shell. A second palette would drift from Graphite Desk.
- **Decision:** Extend `DESIGN.md` with a Brain Review Workbench chat section and keep the YAML color block unchanged. Session rows, bubbles, the composer dock, and the review drawer in `static/` follow that section. `workbench.css` contains no hex colors.
- **Consequences:** Visual changes go through `DESIGN.md` first. The three runners and the review queue stay as they are.
- **Rollback:** Remove the chat section from `DESIGN.md` and revert the static polish. Behavior of import, rename, and turns is unchanged.

## [2026-12-16] ADR-007: Saved history, socket resume, and model choice

- **Context:** An imported chat stored only the CLI id, so the transcript was empty. A slow link dropped the SSE body and that used to cancel the CLI. The Manager also needs quota, the model, and its variant for grok, OpenCode, and agy.
- **Decision:** Read history from the CLI store without spawning a live TUI. Agy uses read-only SQLite. Grok uses `chat_history.jsonl`. OpenCode uses `session export`. The turn keeps running in a hub after the browser disconnects. `/api/ws` replays a snapshot and then live chunks. Closing the socket does not cancel. Stop is an explicit cancel. Model and variant are stored per session and can be copied onto every session for that runner. A context-window size is shown only when a CLI reports one.
- **Consequences:** The first open of a saved chat copies the last 60 turns into SQLite. Later opens read that copy. Account quota comes from `agy usage --json` and is cached for five minutes. Grok and OpenCode show token totals from the saved session file or export.
- **Rollback:** Stop hydrating on GET and point the client back at the SSE body. Existing copied turns remain in SQLite.

## [2026-12-16] ADR-008: Window the transcript so the browser can paint it

- **Context:** Chrome closed the workbench tab with SIGILL after a saved chat rendered every bubble, every long Markdown body, and every OpenUI block at once.
- **Decision:** Open a chat on the latest 12 turns. Each click loads 12 earlier turns. Markdown over 4000 characters, OpenUI, and Mermaid stay as a short placeholder until the user expands that block.
- **Consequences:** The first paint stays small. Quote and copy still use the stored text. The server still returns the saved turns.
- **Rollback:** Render the full `turns` array again and draw OpenUI on first paint.

## [2026-12-16] ADR-009: One websocket keeps one subscription

- **Context:** QA rejected the resume socket because each resume appended another queue. Switching back to a streaming chat delivered the same chunk twice.
- **Decision:** Before every resume, the socket drops its previous queue. Snapshot and subscribe stay synchronous. Closing the socket still only unsubscribes. It does not cancel the CLI.
- **Consequences:** One connection follows one chat. A turn that lost its browser keeps running until Stop.
- **Rollback:** Append every resume again. Duplicate frames return.

## [2026-12-16] ADR-010: Real transport, real agy shape, and HSTS on HTTPS

- **Context:** The live resume socket never connected: the launch environment carried uvicorn without a websocket implementation, so every upgrade was rejected and the browser retried forever. The test client transport hid this. Fresh agy-brain turns also finished empty: the runner put `--print` before its flags with the prompt on stdin, which the real CLI rejects, and the parser did not read the real stream-json shape (`event`, `step_update.text_delta`, `result.response`). HTTPS responses also lacked HSTS.
- **Decision:** Every launch environment (user unit, operator guide, slice README) adds `wsproto`, the maintained uvicorn websocket implementation. The agy runner sends flags first and the prompt as `--print=<prompt>`, rejects prompts over the single-argv ceiling before spawning, and the parser reads the verified stream-json shape while keeping the older delta shapes. Responses gain HSTS only when the effective scheme is HTTPS, direct or forwarded.
- **Consequences:** `/api/ws` upgrades succeed under a real uvicorn server, and a transport test fails when neither websocket implementation is installed. Agy replies stream and store as text. An oversized agy prompt gets an explicit error instead of an empty done turn.
- **Rollback:** Drop `wsproto` from the launch environments and the transport test, restore the stdin agy argv and parser, and remove the HSTS middleware. The broken resume socket and empty agy turns return.

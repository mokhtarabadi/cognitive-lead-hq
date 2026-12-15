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

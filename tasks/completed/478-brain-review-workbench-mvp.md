# Task 478: Simplified Brain Review Workbench (Phase 1 MVP)

**File:** `tasks/completed/478-brain-review-workbench-mvp.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-15T18:51:29Z
**Submitted:** 2026-12-15T17:35:35Z
**Started:** 2026-12-15T17:15:17Z
**Estimate:** 16h
**Deadline:** 2026-12-22

## Source Context

### Variant C: Manager (`**Source:** manager`)

## Goal

Build a lean, authenticated external web UI (`Brain Review Workbench`) where a Workbench-only `cognitive-brain-ui` profile outputs text, Markdown, and OpenUI blocks, the Manager reviews and attaches inline comments, sends collected feedback back to the Brain in one cohesive turn, and copies generated `<hands_*>` XML manually to the Hands.

## Manager's Notes

### Captured Session Decisions & Simplified Phase 1 Scope

- **Core workflow:** Provide a project-oriented external web interface (login-protected and HTTPS-ready) connected to the local prompt-only Brain CLI, so the Manager can brainstorm and review plans without copying raw Markdown files by hand.
- **Workbench-only OpenUI skill injection:** Keep `system-prompt.manual.md` (used in external web chats such as AI Studio) and terminal `cognitive-brain` profiles untouched. Generate a dedicated `cognitive-brain-ui` profile via `scripts/build_antigravity_plugin.py` that appends `skill-templates/openui/SKILL.md` plus a concise hybrid Markdown/OpenUI output rule onto the manual prompt body so the Workbench Brain knows exact OpenUI Lang 1.0 syntax with zero spelling errors.
- **Hybrid rendering:** Parse Brain output into sanitized Markdown prose, optional Mermaid diagrams, and OpenUI blocks (reusing `tools/prompt-composer/openui-preview.js` or `@openuidev/lang-core`, verified during pre-build discovery) without giving `cognitive-brain-ui` any MCP or file tools.
- **Inline quoting & batch reply:** Allow the Manager to highlight Markdown text or click a block-level quote button on OpenUI/chart blocks to attach inline comments into a persistent Review Queue Drawer, then send all pending comments back to the Brain in one structured `> MANAGER REVIEW` turn.
- **Manual XML handoff (Phase 1 boundary):** Display generated `<hands_discovery_task>`, `<hands_implementation_task>`, and `<hands_combined_task>` blocks cleanly with a **Copy XML** button so the Manager copies and pastes XML to the Hands manually.

### Explicitly Deferred / Out of Scope for Phase 1

- **No Phase 2 Hands automation:** Do NOT implement direct XML-to-Hands ACP dispatch (`scripts/acp_daemon.py`), Hands-initiated review interruptions, or one-click QA/Code Review chaining buttons in this phase.
- **No `mcp-brain-bridge` modifications:** Keep `mcp-brain-bridge` (`brain_turn`, port `8105`) and `zen-bridge` (`8081`) completely untouched.
- **No scope bloat:** No multi-user RBAC admin CRUD screens, no full 5-CLI runner matrix initially (start with 1–2 reliable Brain CLIs such as `oc-brain` / `grok-brain`), and no separate Kanban database duplicating `tasks/` or `mcp-planner-server`.

### Pre-Build Discovery & R&D Reminders

- Inspect `skill-templates/openui/SKILL.md`, `tools/prompt-composer/index.html`, `tools/prompt-composer/openui-preview.js`, `mcp-planner-server/manage_users.py`, and `scripts/shell-aliases.sh` before drafting the implementation blueprint.
- Verify exact streaming JSON/HTTP flags on the installed Brain CLI (`opencode serve` / `opencode run --attach --format json`, `grok -p --output-format streaming-json`) and reverse-proxy TLS termination (`cloudflared` / Caddy) so the loopback service is never exposed over plain HTTP.
- Enforce strict HTML sanitization (disable raw HTML in Markdown, strict CSP) and registered `project_root` allowlisting before exposing login over the internet.

## Phase 1: Generator and cognitive-brain-ui profile isolation

Brainstorm Reference: Option O1 selected via T1-T4.

- [x] Step 1: red tests for the Workbench profile and byte-immutability
- [x] Step 2: emit `cognitive-brain-ui` from the harness generator

## Phase 2: Loopback backend, auth, allowlist, and dual-CLI runner

- [x] Step 3: clock and SQLite store
- [x] Step 4: PBKDF2 auth, rate limiter, and project allowlist
- [x] Step 5: server-side segmenter and review-batch formatter
- [x] Step 6: OpenCode and Grok runners
- [x] Step 7: Starlette loopback server
- [x] Step 8: backend and security tests

## Phase 3: Hybrid zero-CDN frontend and review drawer

- [x] Step 9: safe Markdown and HTML allowlist
- [x] Step 10: browser segmenter and review-queue serializer
- [x] Step 11: Graphite Desk shell
- [x] Step 12: strict-CSP frontend controller
- [x] Step 13: frontend security and rendering tests

## Phase 4: Operator guide and verification

- [x] Step 14: living folder docs and operator guide
- [x] Step 15: changelog and execution log
- [x] Step 16: full verification gate and QA transition

## Local TODOs

- [x] Initial codebase exploration (`skill-templates/openui/SKILL.md`, `tools/prompt-composer/`, `mcp-planner-server/manage_users.py`, `scripts/build_antigravity_plugin.py`)
- [x] Extend `scripts/build_antigravity_plugin.py` to emit Workbench-only `cognitive-brain-ui` profile (appending `skill-templates/openui/SKILL.md`) while keeping `system-prompt.manual.md` untouched
- [x] Build authenticated loopback backend + project tabs/allowlist + single/two-CLI `BrainRunner` streaming endpoint
- [x] Build hybrid Markdown (XSS-sanitized) + OpenUI renderer, text/block inline comment drawer, batch reply formatter, and Copy XML card
- [x] Write operator setup & usage guide (`docs/brain-workbench.md`) and verification tests

## Acceptance Criteria

- [x] `cognitive-brain-ui` is generated by `scripts/build_antigravity_plugin.py` with `skill-templates/openui/SKILL.md` included ONLY in the Workbench profile; `system-prompt.manual.md` and terminal `cognitive-brain` profiles remain unchanged
- [x] Password-protected HTTPS-ready web interface supports project-scoped Brain sessions, streams text/Markdown/OpenUI output cleanly, and enforces registered `project_root` allowlisting plus strict XSS sanitization
- [x] Manager can highlight text or select rendered OpenUI/diagram blocks to attach inline comments, review drafts in a queue, and send them back to the Brain in one turn
- [x] Generated `<hands_*>` XML blocks render with a reliable one-click Copy XML control for manual Hands handoff; `mcp-brain-bridge` remains unmodified
- [x] Startup commands and a user guide are documented, and automated tests cover auth, path allowlisting, XSS neutralization, OpenUI block parsing, and batch comment serialization

## Verification Evidence

- **Test command:** rtk test uv run --with pytest --with 'mcp[cli]>=1.0,<2.0' --with pathspec --with pyyaml --with tree-sitter --with tree-sitter-python --with tree-sitter-javascript --with tree-sitter-typescript --with tree-sitter-go --with tree-sitter-java --with tree-sitter-rust --with tree-sitter-kotlin pytest tests/ -q
- **Expected result:** Exit code 0 with all unit/security tests and generator `--check` passing
- **Actual result:** Exit code 0. `1176 passed, 169 warnings in 120.96s`. `python3 scripts/build_antigravity_plugin.py --check` printed `plugin (all): in sync (242 generated files, 8 harnesses)`. `git diff` on `system-prompt.manual.md`, `mcp-brain-bridge/`, `harnesses/cognitive-lead-agy/`, both OpenCode `cognitive-brain.md` copies, and `harnesses/cognitive-lead-grok/agents/cognitive-brain.md` was empty. `node --check` on `safe-markdown.js`, `segmenter.js`, `review-queue.js`, and `app.js` exited 0.
- **Exit code:** 0
- **Stack skip:** repo root `/home/mohammad/cognitive-lead-hq`. Marker scan: no `build.gradle.kts`, no `pyproject.toml`, no app `package.json`, no `nest-cli.json`, no `prisma/schema.prisma`, no `vite.config.*`, no `nuxt.config.*`, no `next.config.*`. Matched skills: none. Reason: the workbench is Starlette plus vanilla browser JS, and no registry stack skill covers that pair.
- **QA hotfix round 1 command:** rtk test uv run --with pytest --with 'mcp[cli]>=1.0,<2.0' --with pathspec --with pyyaml --with tree-sitter --with tree-sitter-python --with tree-sitter-javascript --with tree-sitter-typescript --with tree-sitter-go --with tree-sitter-java --with tree-sitter-rust --with tree-sitter-kotlin pytest tests/ -q
- **QA hotfix expected result:** Exit code 0, all tests passing, builder `--check` in sync, protected-path diff empty, `node --check` exit 0
- **QA hotfix actual result:** Exit code 0. `1182 passed, 169 warnings in 114.06s`. `python3 scripts/build_antigravity_plugin.py --check` exited 0 and printed `plugin (all): in sync (242 generated files, 8 harnesses)`. `git diff` on `system-prompt.manual.md`, `mcp-brain-bridge/`, `harnesses/cognitive-lead-agy/`, `harnesses/cognitive-lead-opencode/agents/cognitive-brain.md`, `harnesses/cognitive-lead-opencode/brain-profile/`, and `harnesses/cognitive-lead-grok/agents/cognitive-brain.md` was empty and exited 0. `node --check` on `safe-markdown.js`, `segmenter.js`, `review-queue.js`, and `app.js` exited 0.
- **QA hotfix exit code:** 0
- **Diagnostic before the green run:** the same `rtk test` command exited 1 with 3 failed and 1173 passed (`test_loopback_guard_rejects_public_bind`, `test_auth_csrf_headers_and_sse`, `test_missing_user_file_is_fail_closed`). Those three passed in isolation. The workbench had inserted its directory on `sys.path` and imported `server`, which collided with `mcp-brain-bridge` `server`. `tools/brain-workbench/ns.py` now loads modules as `brain_workbench.*` and the suite above is the post-fix RTK run.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## QA Hotfix (Round 1)

- [x] V1: repeated HTML allowlist and protocol-relative URL rejection
- [x] V2: timeout, output cap, and pre-output cancel reap the child before joining readers
- [x] V3: OpenCode cwd is the UI profile, both runners drop metadata JSON, fresh Grok runs emit `-s`
- [x] V4: bad or foreign turns and non-integer block indexes return 400, and a sent comment PATCH returns 404
- [x] V5: runner history excludes the live turn, empty non-pending batches return 400, non-zero exits emit SSE error, and a runner switch clears the CLI session id
- [x] V6: a disabled user or `auth_enabled: false` revokes the cookie
- [x] V7: selection uses the markdown body under the pointer and the popover has no inline style
- [x] V8: abort, SSE error, and an empty review batch keep or skip the composer as specified
- [x] V9: CRLF input and an inner opening fence stay inside the open segment
- [x] M1–M6 regression tests and the static `.style.` check are in `tests/test_brain_workbench.py`
- [x] Hotfix verification commands recorded below and the diff re-injected

## Risk & Rollback

- **Risk:** Exposing a local CLI-spawning web server over the internet risks RCE or XSS if auth, CSP, or `project_root` allowlisting has gaps — mitigated by TLS-only reverse proxy/tunnel, hashed session auth + CSRF, strict `project_root` allowlist, HTML sanitization, and zero-tool Brain isolation.
- **Rollback plan:** Delete the new workbench module/docs, revert the `cognitive-brain-ui` generator addition in `scripts/build_antigravity_plugin.py`, and re-run `python3 scripts/build_antigravity_plugin.py --check`.

---

## Execution Log & Reasoning

Brainstorm: required — Option O1 selected via T1–T4 (loopback Starlette, SQLite, zero-CDN Graphite Desk shell, isolated `cognitive-brain-ui`).

Assumption A1: `planner.schedule_tasks` rejected estimate `L`. The legal form is a duration such as `16h`. Scheduled `478:16h:2026-12-22`.

The generator appends the OpenUI contract and `skill-templates/openui/SKILL.md` only inside `cognitive-brain-ui` (OpenCode `brain-ui-profile` and Grok `agents/cognitive-brain-ui.md`). Terminal `cognitive-brain` profiles and `system-prompt.manual.md` stay byte-identical. `mcp-brain-bridge` and `zen-bridge` were not edited.

`tools/brain-workbench/server.py` binds `127.0.0.1:8110` unless `--allow-non-loopback` is set. Sessions store a SHA-256 cookie, CSRF uses `X-CSRF-Token`, and five login failures inside 300 seconds return 429. Projects come from `WORKBENCH_PROJECTS` or the user allowlist. Symlinks are skipped. SQLite uses WAL and mode `0o600`. Turns are single-flight per session with a process semaphore of 2. The browser shell uses `--gd-*` tokens, external scripts only, and `script-src 'self'`.

Workbench modules load through `ns.py` as `brain_workbench.*`. That avoids claiming the top-level `server` name the brain-bridge tests already use. The hyphenated directory stays off `sys.path`.

Manual mode stayed locked. No `brain_turn`, no commit, no closure.

## QA Hotfix Round 1

QA rejected the first pass. The fixes stay inside the same task file.

V1 repeats the allowlist until a nested tag cannot unwrap into a live `<script>`, then escapes any leftover `<`. `sanitizeUrl` returns null for `//` URLs. V2 sets `terminated_early`, cancels unread pipe tasks, kills the process group, and only then joins those tasks. Idle and wall exits stay 124, the output cap stays 125, and cancel stays 130. V3 runs OpenCode with cwd `self.profile_dir` and yields only parsed events. A Grok turn with no CLI session id yields a session event and passes that id to `-s`. V4 checks `turn_belongs_to_session` and `int(block_index)` before insert. `update_comment_text` returns None unless one pending row changes. V5 snapshots turns before inserting the user row and the empty assistant placeholder. A runner change calls `update_session_runner` with a null CLI id. A non-zero `done` yields `event: error`. V6 treats a missing user, `enabled: false`, or `auth_enabled: false` as logged out and deletes that cookie row. V7 stores the selection on the nearest `.wb-markdown-body` and shows the dock with `show()` only. V8 keeps the draft after an SSE or network error, clears the abort controller after `AbortError`, and refuses an empty review batch. V9 normalizes CRLF and closes a fence only on a line of the same tick count.

The SSE watcher is the only `receive()` reader. `_SseResponse` sets ASGI spec 2.4 so Starlette does not also wait on that channel. `finally` joins the watcher with `asyncio.wait` so a cancelled watcher cannot skip the last SSE chunk. The conflict test waits until the fake runner enters `stream_turn`, because httpx ASGITransport does not deliver body bytes until the app returns.

Assumption A2: the disconnect watcher still calls `request.is_disconnected()` on a 0.2s loop, and the response class only removes the second waiter that deadlocked httpx.

External Brain on tmux session `web` returned `QA_PASSED` for the hotfix, citing the allowlist, runner reap, OpenCode profile cwd, comment checks, history snapshot, cookie revocation, selection dock, and fence matching. The same pane then returned technical `APPROVED` with `PO_REVIEW_PENDING`. Three `[NIT]` notes were recorded and none block closure. The file stays in `tasks/qa/` until the Manager says `Approved for closure` or `Close task`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `7565e1e0d8e6affb0a4d2ccafc52582e32bda175`
<!-- END_GIT_DIFF -->

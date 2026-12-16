# Task 483: Multi-project support in the Brain Viewer

**File:** `tasks/completed/483-brain-viewer-multi-project.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-16T13:41:13Z
**Submitted:** 2026-12-16T13:14:05Z
**Started:** 2026-12-16T13:01:54Z

## Source Context

### Variant C: Manager (`**Source:** manager`)

## Goal

Let one Brain Viewer on `127.0.0.1:8110` keep separate live feeds for more than one project, so a plan rendered for this repository does not mix with another project's brain output.

## Manager's Notes

- Today `mcp-brain-viewer/store.py` has one `messages` table. A row has `message_id`, `source`, `title`, and `content`. There is no project key. The browser shows one feed.
- The Manager needs multi-project support. The brain must propose the project identity (path, slug, or both), how `render_output` receives it, how the viewer switches projects, and how auth stays fail-closed.
- Keep the loopback-only MCP guard, named SSE `ping`, and immediate session revocation. Do not reopen the removed workbench.
- Pair this with the companion backlog task that puts the headless brain turn into the cognitive executor and the harnesses. The Manager approved the published plan on 2026-12-16. Do this task first.
- 2026-12-16: The Manager read card `msg_f2a8ce14b0e6` and reported that mermaid did not render. `mcp-brain-viewer/static/viewer.js` still shows a `mermaid` segment as escaped source with a copy button. This is a note only. It is not an Acceptance Criterion.
- Zero-Autonomous-Commit. No `git push`.

## Local TODOs

- [x] Initial codebase exploration
- [x] Read the store schema, `render_output`, and the viewer feed
- [x] Specify project isolation for store, SSE, and the browser
- [x] Verify functionality

## Acceptance Criteria

- [x] `render_output` accepts a project identity and stores rows so two projects never share one feed
- [x] The viewer can switch projects without dropping auth, and an unknown project does not leak another project's messages
- [x] SSE replay and `Last-Event-ID` stay correct inside the selected project
- [x] Existing single-project tests still pass, plus new tests for a second project

## Verification Evidence

- **Test command:** rtk test uv run --with pytest --with mcp==1.30.0 --with pathspec --with pyyaml --with tree-sitter --with tree-sitter-python --with tree-sitter-javascript --with tree-sitter-typescript --with tree-sitter-go --with tree-sitter-java --with tree-sitter-rust --with tree-sitter-kotlin pytest tests/test_brain_viewer.py -q
- **Expected result:** Exit code 0
- **Actual result:** rtk summary: 39 passed, 1 warning in 31.98s (re-run after QA Round 1 fixes; initial pre-fix run was 33 passed). `python3 -m py_compile` on all viewer Python modules and test file plus `node --check` on `viewer.js`, `safe-markdown.js`, and `segmenter.js` exited 0.
- **Exit code:** 0

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** A project filter bug can hide live output or show another project's plan in the open browser.
- **Rollback plan:** Revert the store and viewer changes and restart `mcp-brain-viewer.service`. The previous single-feed schema remains in git history.

---

## Execution Log & Reasoning

- 2026-12-16 Manager quote, after reading the viewer card: "i see the plan, marmaid does not rendred. add this as note to current task. approved". Normalized: mermaid did not render, record it on this task, and the plan is approved.
- The mermaid note is recorded under Manager's Notes. Acceptance Criteria stay the multi-project feed. Diagram rendering is not in scope for this task.
- Plan card `msg_f2a8ce14b0e6` on conversation `fe6c6a3d-76c7-43fa-98e6-f36f7594efbd`. Approved order is this task, then the headless-turn task. Implementation XML is card `msg_480b59ece525`.
- Assumption A1: project DDL lives in `mcp-brain-viewer/migrations/001_messages_project_up.sql` and the store applies that file. The local viewer database has no Alembic history. The HTTP app is Starlette plus FastMCP, so FastAPI routing rules were not applied.
- Assumption A2: the canonical SSE path stays `/api/events`. `/events` is an alias. The cursor accepts `since_seq` and `after_seq`. Tool transport comes from the FastMCP request context, because a ContextVar set on the ASGI guard is empty inside the session task.
- The store filters list and replay by project, rejects a cross-project append, and the hub delivers message frames only to the matching subscriber. Project summaries omit content. The browser aborts the fetch, closes EventSource, and ignores a mismatched project before painting.
- 2026-12-16 Autopilot locked. The Manager said to drive QA and review with `agy-hands` until `PO_REVIEW_PENDING`. Closure stays closed until a later exact approval phrase. `lint_task_file` passed on this file before that lock.
- 2026-12-16 **[QA Engineer — Round 1 Verdict: `QA_REJECTED`]** Ran the recorded test suite (`rtk test ... pytest tests/test_brain_viewer.py -q`, 33 passed, exit 0) and executed adversarial probes against `mcp-brain-viewer/` per `AGENTS.md` (Verification Mandate) and `mcp-brain-viewer/DECISIONS.md` (ADR-003). Six concrete defects reproduced:
  - F1 (`mcp-brain-viewer/store.py`, slug rejection): `normalize_project` used `raw.strip().lower()`, silently stripping leading/trailing ASCII control characters (`\n`, `\r\n`, `\t`, `\x0b`, `\x0c`, `\x1f`) so `normalize_project("alpha\n")` returned `"alpha"` instead of rejecting control characters.
  - F2 (`mcp-brain-viewer/hub.py`, `mcp-brain-viewer/server.py`, project isolation): `ViewerHub.publish` failed open on `message` frames lacking a `project` key (`if target and subscribed`), delivering unscoped frames to project-scoped subscribers; `api_events` also lacked a defense-in-depth `payload.get("project") == project` guard before yielding live `message` frames.
  - F3 (`mcp-brain-viewer/server.py`, `/events` alias headers): `_SecurityHeadersMiddleware` stamped `Cache-Control: no-store` on `/` and `/api/*`, omitting `/events` on 401/400 error responses.
  - F4 (`mcp-brain-viewer/static/viewer.js`, initial project selection & history navigation): both login and `/api/auth/me` called `getInitialProject(knownProjects)` before `loadProjects()` populated `knownProjects`, making the `projectsList[0]` selection unreachable and landing fresh browsers on an empty `default` feed when only another project exists; omitting `syncProjectUrl(..., true)` on initial load also broke browser Back (`popstate`) because `localStorage` overrode a bare `/` URL.
  - F5 (`mcp-brain-viewer/static/viewer.js`, project switch races & UI isolation): `switchProject` omitted `clearAllTimers()` and `updateSourceFilters()` (leaking prior project source labels into `#source-filters`); `es.onopen`, `es.onerror`, `reconnectNow`, and `resetWatchdog` lacked `streamGen === activeGeneration` / `eventSource === es` guards, allowing a stale `EventSource.onerror` to close the newly switched project's `EventSource`; incoming frame filtering used `normalizeProjectSlug` instead of strict slug parsing.
  - F6 (`mcp-brain-viewer/static/viewer.js`, logout & revocation hygiene): `showLogin()` left `#project-nav` buttons, `#source-filters`, `cardsById`, `feedEl`, `lastSeq`, and in-flight fetches intact on the unauthenticated login view, and `popstate` triggered `switchProject` while logged out.
  - Remediation started for F1–F6 plus targeted regression tests in `tests/test_brain_viewer.py`.
- 2026-12-16 **[QA Engineer — Round 2 Verdict: `QA_PASSED`]** Verified all F1–F6 fixes against `AGENTS.md` (Verification Mandate), `docs/conventions.md` (Universal DateTime Standard, Living Folder Docs), and `mcp-brain-viewer/DECISIONS.md` (ADR-003):
  - `store.py` rejects ASCII control characters before trimming spaces; `hub.py` and `server.py` fail closed on missing/mismatched `project` for live `message` frames; `_SecurityHeadersMiddleware` sets `Cache-Control: no-store` on `/events`; `viewer.js` loads `/api/projects` before choosing initial project and calling `syncProjectUrl(..., true)`, cancels timers and resets `#source-filters` on switch, guards `es.onopen`/`es.onerror`/`reconnectNow`/`resetWatchdog` by generation and active `EventSource`, validates frames with strict `parseProjectSlug`, and clears `#project-nav`, `#source-filters`, `feedEl`, and `lastSeq` on `showLogin()`.
  - Regression coverage added in `tests/test_brain_viewer.py` covering control-character slugs, fail-closed hub delivery, MCP cross-project append/replace immutability via header/query/default, interleaved SSE replay with `after_seq`/`Last-Event-ID`, unknown project isolation, `/events` `Cache-Control`, SSE revocation on logout/projects-only/TTL, down-to-up SQLite migration round-trip, and Node runtime execution of `viewer.js`.
  - Verification command: `rtk test uv run --with pytest --with mcp==1.30.0 --with pathspec --with pyyaml --with tree-sitter --with tree-sitter-python --with tree-sitter-javascript --with tree-sitter-typescript --with tree-sitter-go --with tree-sitter-java --with tree-sitter-rust --with tree-sitter-kotlin pytest tests/test_brain_viewer.py -q` -> `39 passed, 1 warning in 31.98s`, exit code `0`. `py_compile` and `node --check` exited `0`.
- 2026-12-16 **[Code Reviewer — Verdict: `APPROVED` / `PO_REVIEW_PENDING`]** Audited diff against task Acceptance Criteria, `AGENTS.md`, `DESIGN.md`, `docs/conventions.md`, `mcp-brain-viewer/README.md`, and `mcp-brain-viewer/DECISIONS.md` (ADR-003):
  - All four Acceptance Criteria are satisfied with direct automated verification (39 passed, exit code 0).
  - Loopback-only `/mcp` guard (IPv4/IPv6 loopback only, all proxy headers 403, stray WebSocket 1008), named `event: ping`, and immediate session revocation remain intact.
  - Scope discipline verified: `system-prompt.md`, `system-prompt.manual.md`, `mcp-brain-bridge/`, and backlog headless-turn task untouched; no mermaid renderer added; `DESIGN.md` tokens (`--gd-*`) and Living Folder Docs (`README.md`, `DECISIONS.md`, `CHANGELOG.md`) synchronized; Zero-Autonomous-Commit preserved.
  - Technical approval recorded: `PO_REVIEW_PENDING` — closure still requires explicit Manager approval ("Approved for closure" or "Close task"). Task file remains in `tasks/qa/`.
- Manager PO approval quote: "Approved for closure"
- Closure: PO approval received after QA_PASSED and PO_REVIEW_PENDING; moving task to tasks/completed/483-brain-viewer-multi-project.md, refreshing staged diff for QA fixes, and closing via custom_context_commit_and_clean_task.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `5ff2c321dabb43a9e2e0580711b7dcad3231897e`
<!-- END_GIT_DIFF -->

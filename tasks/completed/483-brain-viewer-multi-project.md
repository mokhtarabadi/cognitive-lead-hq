# Task 483: Multi-project support in the Brain Viewer

**File:** `tasks/completed/483-brain-viewer-multi-project.md`
**Source:** manager
**Type:** feature
**Status:** closed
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
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 794e54f..7fd32fd 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Task 483 — Multi-project Brain Viewer feeds (2026-12-16):** one viewer process keeps a separate live feed per project slug. `render_output` resolves project from the tool argument, then `X-Brain-Project`, then `/mcp?project=`, then `default`. Appends cannot move a card to another project. The browser switcher uses `?project=`, and SSE `event: projects` carries metadata only. Legacy SQLite files gain the column from `mcp-brain-viewer/migrations/001_messages_project_up.sql`. QA round 1 hardened slug validation against leading/trailing control characters, made hub message fan-out and SSE live delivery fail closed on missing project tags, added `Cache-Control: no-store` to `/events` error responses, and fixed browser initial project selection, history Back navigation, project-switch timer/EventSource races, and logout UI cleanup.
+
 - **Task 481 — Drop Brain Workbench and build `mcp-brain-viewer` (2026-12-16):** removed the workbench (Tasks 478-480) locally and from the host, salvaged its vetted clock, auth, and renderer modules into `mcp-brain-viewer/`, and shipped a loopback-only Streamable HTTP MCP singleton on `127.0.0.1:8110` (`render_output`, `viewer_status`) with an authenticated SSE live viewer and poll fallback. Every `*-brain` harness profile now carries the `<brain_viewer_output_contract>` with a brain-viewer-only tool surface; both system prompts and `mcp-brain-bridge/` stay byte-identical. QA round 1 replaced SSE comment heartbeats with named `event: ping` frames, closes revoked streams before the next push, rejects stray WebSocket upgrades with code 1008, and writes a concrete launcher id into each harness `source` attribute.

 - **Task 479 — Brain Workbench chat layout, session names, and `agy-brain` (2026-12-16):** the workbench shell is a session list, transcript bubbles, and a bottom composer. The first user message names a new session, and Rename keeps a custom title. `agy-brain` lists saved agy conversations and continues an idle one with agent `cognitive-brain`. Active ids are refused before spawn. The generator also emits `harnesses/cognitive-lead-agy/agents/cognitive-brain-ui.md`.
diff --git a/mcp-brain-viewer/DECISIONS.md b/mcp-brain-viewer/DECISIONS.md
index ef0f20e..e5b5e0a 100644
--- a/mcp-brain-viewer/DECISIONS.md
+++ b/mcp-brain-viewer/DECISIONS.md
@@ -13,3 +13,10 @@
 - **Decision:** `/api/events` emits `event: ping` on connect and on each heartbeat, and re-checks the live session before every replay row, heartbeat, and live push. The MCP guard closes every WebSocket with code 1008 and forwards only non-HTTP scopes such as lifespan. Each harness contract names its own launcher (`agy-brain`, `grok-brain`, `oc-brain`, `gemini-brain`, `claude-brain`).
 - **Consequences:** The browser marks the stream live on `onopen` and on `ping`. Logout and a disabled user end the stream before the next frame. Generated `harnesses/*/prompts/brain-viewer.md` stays in both formatter exclusion lists.
 - **Rollback:** Restore comment heartbeats, the single connect-time session check, and the `<harness-name>` placeholder, then regenerate the harnesses.
+
+## [2026-12-16] ADR-003: One process, one feed per project
+
+- **Context:** The viewer stored every card in one `messages` table and one browser feed. A plan for this repository could sit next to another project's output. The Manager approved separate live feeds without a second process, and noted that mermaid still renders as escaped source. That note is not part of this decision.
+- **Decision:** Keep the global monotonic `event_seq`. Add `project TEXT NOT NULL DEFAULT 'default'` through `migrations/001_messages_project_up.sql`, plus composite indexes on `(project, created_seq)` and `(project, event_seq)`. `render_output` resolves the slug as argument, then `X-Brain-Project`, then `/mcp?project=`, then `default`. The tool reads that from the FastMCP request context because the session task does not see an ASGI ContextVar. An existing `message_id` never changes project. SSE subscribers receive `message` events only for their project and `event: projects` metadata for every project. The browser bumps a generation counter, aborts the in-flight fetch, and closes `EventSource` before painting the next feed.
+- **Consequences:** Existing rows backfill to `default`. `/api/events` stays the canonical stream. `/events` is an alias. `since_seq` and `after_seq` share one cursor. Auth revocation still runs before every frame, including project summaries and pings. The HTTP stack remains Starlette plus FastMCP, not FastAPI.
+- **Rollback:** Run `migrations/001_messages_project_down.sql` on a stopped viewer, revert the store, server, hub, and static files, and restart `mcp-brain-viewer.service`. Down drops the project column and keeps message bodies.
diff --git a/mcp-brain-viewer/README.md b/mcp-brain-viewer/README.md
index 7342abb..4427ca9 100644
--- a/mcp-brain-viewer/README.md
+++ b/mcp-brain-viewer/README.md
@@ -4,8 +4,8 @@ Loopback Streamable HTTP MCP server plus bare live web viewer for prompt-only Br

 ## Files

-- `server.py` — FastMCP (`brain-viewer`) mounted at `/mcp` behind a loopback-only ASGI guard, plus zero-input HTTP routes: viewer shell, `/api/health`, PBKDF2 login against `planner-users.json`, `/api/messages`, and `/api/events` SSE with `Last-Event-ID` catch-up. Pure-ASGI security headers (CSP, HSTS on effective HTTPS); loopback bind guard in `main()`.
-- `store.py` — Single-table SQLite WAL ring store: monotonic `event_seq`, chunked append preserving `created_seq`, 512 KiB payload ceiling, bounded retention, auth sessions.
+- `server.py` — FastMCP (`brain-viewer`) mounted at `/mcp` behind a loopback-only ASGI guard, plus zero-input HTTP routes: viewer shell, `/api/health`, PBKDF2 login against `planner-users.json`, `/api/projects`, `/api/messages?project=`, and `/api/events` SSE (also mounted at `/events`) with `Last-Event-ID` / `since_seq` / `after_seq` catch-up. Pure-ASGI security headers (CSP, HSTS on effective HTTPS); loopback bind guard in `main()`.
+- `store.py` — Single-table SQLite WAL ring store: monotonic global `event_seq`, per-project feeds, chunked append preserving `created_seq` and the owning project, 512 KiB payload ceiling, bounded retention, auth sessions. Legacy files pick up the `project` column from `migrations/001_messages_project_up.sql`.
 - `hub.py` — In-memory async pub/sub fan-out to connected SSE viewers with bounded per-client queues.
 - `auth.py` — PBKDF2-HMAC-SHA256 login aligned with `mcp-planner-server/manage_users.py`, plus `UserStore.is_user_active` session revocation and a sliding login rate limiter. Salvaged from the removed workbench.
 - `clock.py` — Injectable UTC clock (`Clock`, `SystemClock`, `FixedClock`). Salvaged from the removed workbench.
@@ -16,4 +16,6 @@ Loopback Streamable HTTP MCP server plus bare live web viewer for prompt-only Br
 - `/mcp` is loopback-only: any non-loopback peer or any proxy-forwarding header (`X-Forwarded-*`, `CF-*`, `X-Real-IP`, `Forwarded`) gets `403 {"error": "forbidden"}`. The public tunnel route can serve the viewer shell and `/api/*` but never reaches MCP tools.
 - Auth fails closed: a missing `planner-users.json` or `auth_enabled: false` rejects every login, and disabling a user revokes live cookies immediately via `is_user_active`.
 - The viewer has zero prompt input, zero runner spawning, and zero comment storage. It only renders what `*-brain` agents push through `render_output`.
+- Project identity is a slug matching `^[a-z0-9][a-z0-9._-]{0,63}$` after trim and lowercase. `render_output` precedence is the `project` argument, then header `X-Brain-Project`, then `/mcp?project=`, then `default`. An append with no hint stays on the card's project. A different project is rejected and the row is unchanged.
+- `GET /api/projects` lists metadata (`project`, `message_count`, `latest_event_seq`, `latest_title`, `latest_updated_at`). `GET /api/messages?project=<slug>` and `GET /api/events?project=<slug>` (alias `GET /events`) return only that feed. A write also emits `event: projects` to every open stream with those metadata fields and no message body. A revoked `planner-users.json` session closes the stream before the next message, project summary, or ping. The browser stores `?project=` and drops a frame whose project does not match the open feed. Mermaid segments stay escaped source.
 - Port `8110` is reused from the removed workbench; the service unit is `services/mcp-brain-viewer.service`.
diff --git a/mcp-brain-viewer/hub.py b/mcp-brain-viewer/hub.py
index c711bcb..e68471c 100644
--- a/mcp-brain-viewer/hub.py
+++ b/mcp-brain-viewer/hub.py
@@ -13,16 +13,23 @@ class ViewerHub:
         """Initialize an empty subscriber set with per-client queue capacity."""
         self._max_queue_size = max(16, int(max_queue_size))
         self._subscribers: set[asyncio.Queue] = set()
+        self._projects: dict[asyncio.Queue, str | None] = {}

-    def subscribe(self) -> asyncio.Queue:
-        """Register one connected SSE browser and return its event queue."""
+    def subscribe(self, project: str | None = None) -> asyncio.Queue:
+        """Register one SSE browser and return its queue.
+
+        project scopes `message` events. None receives every project's messages.
+        `projects` metadata events are delivered to every subscriber.
+        """
         queue: asyncio.Queue = asyncio.Queue(maxsize=self._max_queue_size)
         self._subscribers.add(queue)
+        self._projects[queue] = project
         return queue

     def unsubscribe(self, queue: asyncio.Queue) -> None:
         """Remove a disconnected browser queue safely."""
         self._subscribers.discard(queue)
+        self._projects.pop(queue, None)

     def subscriber_count(self) -> int:
         """Return the number of currently connected SSE browser streams."""
@@ -31,7 +38,15 @@ class ViewerHub:
     def publish(self, event_name: str, payload: dict) -> None:
         """Broadcast one event to every active subscriber without blocking."""
         item = (event_name, payload)
+        # Message frames stay inside the owning project. Project summaries do not.
+        target = None
+        if event_name == "message" and isinstance(payload, dict):
+            raw_project = payload.get("project")
+            target = str(raw_project) if raw_project else None
         for queue in list(self._subscribers):
+            subscribed = self._projects.get(queue)
+            if event_name == "message" and subscribed is not None and target != subscribed:
+                continue
             if queue.full():
                 # Evict the oldest unread frame so live updates keep flowing; the
                 # client reconciles gaps via ?since_seq= on reconnect.
diff --git a/mcp-brain-viewer/migrations/001_messages_project_down.sql b/mcp-brain-viewer/migrations/001_messages_project_down.sql
new file mode 100644
index 0000000..e75ca87
--- /dev/null
+++ b/mcp-brain-viewer/migrations/001_messages_project_down.sql
@@ -0,0 +1,5 @@
+-- Down path. SQLite 3.35+ can drop the column. Message bodies stay.
+-- Project identity is lost. Do not run this against a shared database.
+DROP INDEX IF EXISTS idx_messages_project_created;
+DROP INDEX IF EXISTS idx_messages_project_event;
+ALTER TABLE messages DROP COLUMN project;
diff --git a/mcp-brain-viewer/migrations/001_messages_project_indexes.sql b/mcp-brain-viewer/migrations/001_messages_project_indexes.sql
new file mode 100644
index 0000000..2eda055
--- /dev/null
+++ b/mcp-brain-viewer/migrations/001_messages_project_indexes.sql
@@ -0,0 +1,5 @@
+-- Idempotent index ensure. Safe to run on every open after the column exists.
+CREATE INDEX IF NOT EXISTS idx_messages_project_created
+    ON messages(project, created_seq ASC);
+CREATE INDEX IF NOT EXISTS idx_messages_project_event
+    ON messages(project, event_seq ASC);
diff --git a/mcp-brain-viewer/migrations/001_messages_project_up.sql b/mcp-brain-viewer/migrations/001_messages_project_up.sql
new file mode 100644
index 0000000..93132e3
--- /dev/null
+++ b/mcp-brain-viewer/migrations/001_messages_project_up.sql
@@ -0,0 +1,8 @@
+-- Up path for the local Brain Viewer SQLite file.
+-- Data safety: additive column. Existing rows backfill to 'default'. No deletes.
+-- This file is the only place the project-column DDL is written.
+ALTER TABLE messages ADD COLUMN project TEXT NOT NULL DEFAULT 'default';
+CREATE INDEX IF NOT EXISTS idx_messages_project_created
+    ON messages(project, created_seq ASC);
+CREATE INDEX IF NOT EXISTS idx_messages_project_event
+    ON messages(project, event_seq ASC);
diff --git a/mcp-brain-viewer/server.py b/mcp-brain-viewer/server.py
index f8aa84a..b307d69 100644
--- a/mcp-brain-viewer/server.py
+++ b/mcp-brain-viewer/server.py
@@ -12,8 +12,11 @@ import argparse
 import asyncio
 import json
 import secrets
+from collections.abc import Mapping
 from contextlib import asynccontextmanager
+from contextvars import ContextVar
 from pathlib import Path
+from urllib.parse import parse_qs

 try:  # Package import (tests and the registered package alias).
     from .auth import (
@@ -25,7 +28,12 @@ try:  # Package import (tests and the registered package alias).
     )
     from .clock import Clock, SystemClock
     from .hub import ViewerHub
-    from .store import ViewerStore
+    from .store import (
+        DEFAULT_PROJECT,
+        ProjectMismatchError,
+        ViewerStore,
+        normalize_project,
+    )
 except ImportError:  # Script mode: `python mcp-brain-viewer/server.py`.
     import sys
     import types
@@ -43,9 +51,14 @@ except ImportError:  # Script mode: `python mcp-brain-viewer/server.py`.
     )
     from mcp_brain_viewer.clock import Clock, SystemClock  # noqa: E402
     from mcp_brain_viewer.hub import ViewerHub  # noqa: E402
-    from mcp_brain_viewer.store import ViewerStore  # noqa: E402
+    from mcp_brain_viewer.store import (  # noqa: E402
+        DEFAULT_PROJECT,
+        ProjectMismatchError,
+        ViewerStore,
+        normalize_project,
+    )

-from mcp.server.fastmcp import FastMCP
+from mcp.server.fastmcp import Context, FastMCP
 from starlette.applications import Starlette
 from starlette.responses import FileResponse, JSONResponse, StreamingResponse
 from starlette.routing import Mount, Route
@@ -64,6 +77,7 @@ _PROXY_HEADERS = {
     b"cf-ray",
 }
 _LOOPBACK_PEERS = {"127.0.0.1", "::1"}
+_MCP_HTTP: ContextVar[dict | None] = ContextVar("mcp_brain_viewer_http", default=None)
 _CSP = (
     "default-src 'none'; script-src 'self'; style-src 'self'; "
     "img-src 'self' data:; font-src 'self' data:; connect-src 'self'; "
@@ -126,7 +140,7 @@ class _SecurityHeadersMiddleware:
                             b"max-age=31536000; includeSubDomains",
                         )
                     )
-                if path == "/" or path.startswith("/api/"):
+                if path == "/" or path == "/events" or path.startswith("/api/"):
                     kept = [(k, v) for k, v in kept if k.lower() != b"cache-control"]
                     kept.append((b"cache-control", b"no-store"))
                 message = dict(message)
@@ -169,11 +183,97 @@ def _guarded_mcp_app(mcp_app, allow_testclient: bool = False):
             response = JSONResponse({"error": "forbidden"}, status_code=403)
             await response(scope, receive, send)
             return
-        await mcp_app(scope, receive, send)
+        # Tool handlers read this for X-Brain-Project and ?project= on /mcp.
+        token = _MCP_HTTP.set(_decode_mcp_scope(scope))
+        try:
+            await mcp_app(scope, receive, send)
+        finally:
+            _MCP_HTTP.reset(token)

     return guarded


+def _decode_mcp_scope(scope: dict) -> dict:
+    """Copy /mcp headers and the query string into plain strings for tool handlers."""
+    headers: dict[str, str] = {}
+    for key, value in scope.get("headers") or []:
+        headers[bytes(key).decode("latin1")] = bytes(value).decode("latin1")
+    parsed = parse_qs(scope.get("query_string") or b"", keep_blank_values=True)
+    query = {key: values[-1] for key, values in parsed.items()}
+    return {"headers": headers, "query": query}
+
+
+def _header_value(headers: Mapping[str, str], name: str) -> str | None:
+    """Return one header value with a case-insensitive name match."""
+    wanted = name.lower()
+    for key, value in headers.items():
+        if key.lower() == wanted:
+            return value
+    return None
+
+
+def resolve_mcp_project(
+    explicit_project: str | None,
+    headers: Mapping[str, str],
+    query_params: Mapping[str, str],
+    *,
+    is_append: bool = False,
+) -> str | None:
+    """Resolve the project slug for one /mcp tool call.
+
+    Precedence is the tool argument, then X-Brain-Project, then ?project=,
+    then 'default'. An append with no hint returns None so the store keeps
+    the message's existing project.
+    """
+    if explicit_project is not None:
+        return normalize_project(explicit_project, default=None)
+    header_value = _header_value(headers, "x-brain-project")
+    if header_value is not None:
+        return normalize_project(header_value, default=None)
+    if "project" in query_params:
+        return normalize_project(query_params.get("project"), default=None)
+    return None if is_append else DEFAULT_PROJECT
+
+
+def _mcp_transport() -> tuple[Mapping[str, str], Mapping[str, str]]:
+    """Return headers and query captured for the active /mcp request."""
+    current = _MCP_HTTP.get()
+    if not current:
+        return {}, {}
+    return current.get("headers") or {}, current.get("query") or {}
+
+
+def _transport_from_tool(ctx: Context | None) -> tuple[Mapping[str, str], Mapping[str, str]]:
+    """Read the Starlette request FastMCP attaches to the tool context.
+
+    The session task that runs the tool is not the ASGI task that entered
+    /mcp, so a ContextVar set on the guard is empty here. The request object
+    on the tool context is the one that carried the header and query string.
+    """
+    request = None
+    if ctx is not None:
+        try:
+            request = ctx.request_context.request
+        except (LookupError, AttributeError, ValueError):
+            request = None
+    if request is not None:
+        headers = {str(key): str(value) for key, value in request.headers.items()}
+        query = {str(key): str(value) for key, value in request.query_params.items()}
+        return headers, query
+    return _mcp_transport()
+
+
+def _project_meta(summary: dict) -> dict:
+    """Copy a project summary with metadata keys only."""
+    return {
+        "project": summary["project"],
+        "latest_event_seq": summary["latest_event_seq"],
+        "message_count": summary["message_count"],
+        "latest_title": summary["latest_title"],
+        "latest_updated_at": summary["latest_updated_at"],
+    }
+
+
 def create_app(
     store: ViewerStore,
     user_store: UserStore,
@@ -200,14 +300,26 @@ def create_app(
         message_id: str = "",
         mode: str = "replace",
         final: bool = True,
+        project: str | None = None,
+        ctx: Context | None = None,
     ) -> dict:
-        """Render one Brain output message into the live viewer.
+        """Render one Brain output message into one project's live feed.

         Call this for every substantive response. Use final=False for the
         first chunk of a long response, then mode="append" with the returned
         message_id for following chunks, finishing with final=True.
+
+        project wins over the X-Brain-Project header and the /mcp?project=
+        query. An append with no project hint stays on the message's project.
         """
+        headers, query = _transport_from_tool(ctx)
         try:
+            resolved = resolve_mcp_project(
+                project,
+                headers,
+                query,
+                is_append=(mode == "append"),
+            )
             record = store.push_message(
                 content,
                 title=title,
@@ -215,10 +327,22 @@ def create_app(
                 message_id=message_id,
                 mode=mode,
                 final=final,
+                project=resolved,
             )
-        except (ValueError, KeyError) as exc:
+        except (ValueError, KeyError, ProjectMismatchError) as exc:
             return {"ok": False, "error": str(exc)}
         hub.publish("message", record)
+        summary = next(
+            (
+                item
+                for item in store.list_projects()
+                if item["project"] == record["project"]
+            ),
+            None,
+        )
+        if summary is not None:
+            # Metadata only. Other projects must not see this card's content.
+            hub.publish("projects", _project_meta(summary))
         return {
             "ok": True,
             "message_id": record["message_id"],
@@ -226,16 +350,38 @@ def create_app(
             "status": record["status"],
             "chars": len(record["content"]),
             "viewers": hub.subscriber_count(),
+            "project": record["project"],
         }

     @mcp.tool()
-    async def viewer_status() -> dict:
-        """Report connected viewers, the latest event sequence, and supported formats."""
+    async def viewer_status(project: str | None = None, ctx: Context | None = None) -> dict:
+        """Report viewers, the latest sequence, formats, and project summaries.
+
+        An omitted project returns every project. An explicit project, header,
+        or query filters the summary list. It does not fall back to default.
+        """
+        headers, query = _transport_from_tool(ctx)
+        try:
+            if (
+                project is not None
+                or _header_value(headers, "x-brain-project") is not None
+                or "project" in query
+            ):
+                selected = resolve_mcp_project(project, headers, query, is_append=False)
+            else:
+                selected = None
+        except ValueError as exc:
+            return {"ok": False, "error": str(exc)}
+        projects = store.list_projects()
+        if selected is not None:
+            projects = [item for item in projects if item["project"] == selected]
         return {
             "ok": True,
             "connected_viewers": hub.subscriber_count(),
             "latest_seq": store.latest_seq(),
             "formats": ["markdown", "openui", "mermaid", "xml"],
+            "projects": projects,
+            "project": selected,
         }

     mcp_app = mcp.streamable_http_app()
@@ -347,56 +493,120 @@ def create_app(
             }
         )

+    def _feed_project(request):
+        """Resolve ?project= for browser routes. Omitted means the default feed."""
+        raw_project = request.query_params.get("project")
+        try:
+            if raw_project is None:
+                return DEFAULT_PROJECT, None
+            return normalize_project(raw_project, default=None), None
+        except ValueError as exc:
+            return None, JSONResponse({"error": str(exc)}, status_code=400)
+
+    def _feed_cursor(request):
+        """Parse since_seq / after_seq and merge Last-Event-ID. Negative is 400."""
+        raw_values = []
+        for key in ("since_seq", "after_seq"):
+            if key in request.query_params:
+                raw_values.append(request.query_params.get(key))
+        if not raw_values:
+            raw_values = ["0"]
+        cursor = 0
+        for raw_since in raw_values:
+            try:
+                parsed = int(raw_since)
+            except (TypeError, ValueError):
+                return None, JSONResponse(
+                    {"error": "invalid since_seq"}, status_code=400
+                )
+            if parsed < 0:
+                return None, JSONResponse(
+                    {"error": "invalid since_seq"}, status_code=400
+                )
+            cursor = max(cursor, parsed)
+        last_event_id = request.headers.get("last-event-id")
+        if last_event_id:
+            try:
+                cursor = max(cursor, int(last_event_id))
+            except (TypeError, ValueError):
+                pass
+        return cursor, None
+
+    def _authorized_sse_frame(request, event_name: str, data_json: str, event_id: int | None = None):
+        """Build one SSE frame, or return None when the session was revoked.
+
+        The check runs immediately before the frame is returned so a disabled
+        user never receives the next message, project summary, or ping.
+        """
+        if _active_session(request) is None:
+            return None
+        lines = []
+        if event_id is not None:
+            lines.append(f"id: {event_id}")
+        lines.append(f"event: {event_name}")
+        lines.append(f"data: {data_json}")
+        return "\n".join(lines) + "\n\n"
+
+    async def api_projects(request):
+        """List project summaries for the signed-in viewer."""
+        if _active_session(request) is None:
+            return _unauthenticated()
+        return JSONResponse(
+            {"projects": store.list_projects(), "default_project": DEFAULT_PROJECT}
+        )
+
     async def api_messages(request):
-        """Return messages created or updated after ?since_seq= (default 0)."""
+        """Return one project's messages created or updated after the cursor."""
         if _active_session(request) is None:
             return _unauthenticated()
-        raw_since = request.query_params.get("since_seq", "0")
-        try:
-            since_seq = int(raw_since)
-        except (TypeError, ValueError):
-            return JSONResponse({"error": "invalid since_seq"}, status_code=400)
-        if since_seq < 0:
-            return JSONResponse({"error": "invalid since_seq"}, status_code=400)
-        rows, latest = store.list_since(since_seq)
-        return JSONResponse({"messages": rows, "latest_seq": latest})
+        project, project_error = _feed_project(request)
+        if project_error is not None:
+            return project_error
+        since_seq, cursor_error = _feed_cursor(request)
+        if cursor_error is not None:
+            return cursor_error
+        rows, latest = store.list_since(since_seq, project=project)
+        return JSONResponse(
+            {
+                "messages": rows,
+                "latest_seq": latest,
+                "latest_event_seq": latest,
+                "project": project,
+            }
+        )

     async def api_events(request):
-        """SSE stream: replay missed records, then fan live pushes with ping keepalive."""
+        """SSE stream for one project: replay, live pushes, project summaries, ping."""
         if _active_session(request) is None:
             return _unauthenticated()
-        raw_since = request.query_params.get("since_seq", "0")
-        try:
-            since_seq = int(raw_since)
-        except (TypeError, ValueError):
-            return JSONResponse({"error": "invalid since_seq"}, status_code=400)
-        if since_seq < 0:
-            return JSONResponse({"error": "invalid since_seq"}, status_code=400)
-        last_event_id = request.headers.get("last-event-id")
-        if last_event_id:
-            try:
-                since_seq = max(since_seq, int(last_event_id))
-            except (TypeError, ValueError):
-                pass
+        project, project_error = _feed_project(request)
+        if project_error is not None:
+            return project_error
+        since_seq, cursor_error = _feed_cursor(request)
+        if cursor_error is not None:
+            return cursor_error
         # Subscribe BEFORE the replay read so no push can fall in the gap.
-        queue = hub.subscribe()
+        queue = hub.subscribe(project)

         async def generate():
-            """Yield named ping frames, replay, then live SSE. Stop when revoked."""
+            """Yield authorized frames only. Stop before the next frame when revoked."""
             try:
-                if _active_session(request) is None:
+                ping = _authorized_sse_frame(request, "ping", "{}")
+                if ping is None:
                     return
-                yield "event: ping\ndata: {}\n\n"
-                rows, _latest = store.list_since(since_seq)
+                yield ping
+                rows, _latest = store.list_since(since_seq, project=project)
                 sent_seq = since_seq
                 for row in rows:
-                    if _active_session(request) is None:
-                        return
-                    yield (
-                        f"id: {row['event_seq']}\n"
-                        f"event: message\n"
-                        f"data: {json.dumps(row)}\n\n"
+                    frame = _authorized_sse_frame(
+                        request,
+                        "message",
+                        json.dumps(row),
+                        int(row["event_seq"]),
                     )
+                    if frame is None:
+                        return
+                    yield frame
                     sent_seq = max(sent_seq, int(row["event_seq"]))
                 while True:
                     try:
@@ -404,21 +614,33 @@ def create_app(
                             queue.get(), timeout=heartbeat_seconds
                         )
                     except TimeoutError:
-                        if _active_session(request) is None:
+                        frame = _authorized_sse_frame(request, "ping", "{}")
+                        if frame is None:
                             return
-                        yield "event: ping\ndata: {}\n\n"
+                        yield frame
                         continue
-                    if _active_session(request) is None:
-                        return
+                    if event_name == "projects":
+                        # Summaries have no content key. They update every open switcher.
+                        frame = _authorized_sse_frame(
+                            request, "projects", json.dumps(payload)
+                        )
+                        if frame is None:
+                            return
+                        yield frame
+                        continue
+                    if event_name == "message":
+                        if not isinstance(payload, dict) or payload.get("project") != project:
+                            continue
                     seq = (
                         payload.get("event_seq") if isinstance(payload, dict) else None
                     )
                     if isinstance(seq, int) and seq > sent_seq:
-                        yield (
-                            f"id: {seq}\n"
-                            f"event: {event_name}\n"
-                            f"data: {json.dumps(payload)}\n\n"
+                        frame = _authorized_sse_frame(
+                            request, event_name, json.dumps(payload), seq
                         )
+                        if frame is None:
+                            return
+                        yield frame
                         sent_seq = seq
             finally:
                 hub.unsubscribe(queue)
@@ -464,8 +686,10 @@ def create_app(
         Route("/api/auth/login", api_login, methods=["POST"]),
         Route("/api/auth/logout", api_logout, methods=["POST"]),
         Route("/api/auth/me", api_me),
+        Route("/api/projects", api_projects),
         Route("/api/messages", api_messages),
         Route("/api/events", api_events),
+        Route("/events", api_events),
         Route("/static/{name}", static_file),
         Route("/composer/{name:path}", composer_file),
     ]
diff --git a/mcp-brain-viewer/static/index.html b/mcp-brain-viewer/static/index.html
index 3c5f778..f59ca9f 100644
--- a/mcp-brain-viewer/static/index.html
+++ b/mcp-brain-viewer/static/index.html
@@ -11,6 +11,8 @@
   <body>
     <header class="app-header">
       <h1>Brain Viewer</h1>
+      <nav id="project-nav" class="project-nav" aria-label="Projects" hidden></nav>
+      <p id="project-status" class="project-status" aria-live="polite"></p>
       <span id="conn-badge" class="badge badge-idle" aria-live="polite"
         >Offline</span
       >
@@ -54,6 +56,12 @@
       </section>

       <section id="viewer-view" hidden>
+        <div id="feed-error" class="feed-error" hidden>
+          <p id="feed-error-text">Could not load this project.</p>
+          <button type="button" id="feed-error-retry" class="btn btn-sm header-btn">
+            Retry
+          </button>
+        </div>
         <div id="waiting-state" class="waiting-state">
           <p>
             Waiting for Brain output. Terminal <code>*-brain</code> agents
diff --git a/mcp-brain-viewer/static/viewer.css b/mcp-brain-viewer/static/viewer.css
index 4fceb8b..2934910 100644
--- a/mcp-brain-viewer/static/viewer.css
+++ b/mcp-brain-viewer/static/viewer.css
@@ -260,6 +260,47 @@ a:focus-visible {
   z-index: 10;
 }

+.project-nav {
+  display: flex;
+  flex-wrap: wrap;
+  gap: 0.4rem;
+}
+
+.project-btn {
+  background: var(--gd-raised, #1b2430);
+  border: 1px solid var(--gd-border, #263141);
+  border-radius: 999px;
+  color: var(--gd-text, #e6ebf2);
+  cursor: pointer;
+  min-height: 24px;
+  min-width: 24px;
+  padding-block: 0.2rem;
+  padding-inline: 0.7rem;
+}
+
+.project-btn[aria-current="true"] {
+  border-color: var(--gd-accent, #5eead4);
+  color: var(--gd-accent, #5eead4);
+}
+
+.project-btn:focus-visible {
+  outline: 2px solid var(--gd-accent, #5eead4);
+  outline-offset: 2px;
+}
+
+.project-status {
+  position: absolute;
+  width: 1px;
+  height: 1px;
+  overflow: hidden;
+  clip: rect(0 0 0 0);
+}
+
+.feed-error {
+  color: var(--gd-muted, #8c99ab);
+  padding: 1.5rem;
+}
+
 @media (prefers-reduced-motion: reduce) {
   * {
     scroll-behavior: auto !important;
diff --git a/mcp-brain-viewer/static/viewer.js b/mcp-brain-viewer/static/viewer.js
index 2b3e3e9..13007ef 100644
--- a/mcp-brain-viewer/static/viewer.js
+++ b/mcp-brain-viewer/static/viewer.js
@@ -33,6 +33,17 @@
   var errorStreak = 0;
   var gotData = false;
   var authenticated = false;
+  var DEFAULT_PROJECT = "default";
+  var LAST_PROJECT_STORAGE_KEY = "brain_viewer_active_project";
+  var LAST_SEEN_STORAGE_KEY = "brain_viewer_last_seen_seq";
+  var activeProject = DEFAULT_PROJECT;
+  var activeGeneration = 0;
+  var activeFetchController = null;
+  var knownProjects = [];
+  var projectNavEl = document.getElementById("project-nav");
+  var projectStatusEl = document.getElementById("project-status");
+  var feedErrorEl = document.getElementById("feed-error");
+  var feedErrorTextEl = document.getElementById("feed-error-text");

   function setBadge(text, tone) {
     badgeEl.textContent = text;
@@ -54,7 +65,25 @@

   function showLogin() {
     authenticated = false;
+    activeGeneration += 1;
+    if (activeFetchController) {
+      activeFetchController.abort();
+      activeFetchController = null;
+    }
     clearAllTimers();
+    knownProjects = [];
+    cardsById.clear();
+    sourcesSeen.clear();
+    feedEl.replaceChildren();
+    lastSeq = 0;
+    clearedBeforeSeq = 0;
+    if (projectNavEl) {
+      projectNavEl.replaceChildren();
+      projectNavEl.hidden = true;
+    }
+    if (feedErrorEl) feedErrorEl.hidden = true;
+    jumpBtnEl.hidden = true;
+    updateSourceFilters();
     loginViewEl.hidden = false;
     viewerViewEl.hidden = true;
     setBadge("Offline", "idle");
@@ -214,6 +243,7 @@
       "msg-status badge-" + (msg.status === "streaming" ? "streaming" : "live");
     bodyEl.replaceChildren();
     renderSegments(msg.content || "", bodyEl);
+    if (feedErrorEl) feedErrorEl.hidden = true;
     updateWaiting();
     if (wasAtBottom) {
       scrollToBottom();
@@ -222,25 +252,230 @@
     }
   }

+  function safeStorageGet(key) {
+    try {
+      return window.localStorage.getItem(key);
+    } catch (err) {
+      return null;
+    }
+  }
+
+  function safeStorageSet(key, value) {
+    try {
+      window.localStorage.setItem(key, value);
+    } catch (err) {
+      // Ignore storage quota or private-mode restrictions.
+    }
+  }
+
+  function parseProjectSlug(raw) {
+    if (!raw || typeof raw !== "string") return null;
+    if (/[\x00-\x1f\x7f]/.test(raw)) return null;
+    var cleaned = raw.replace(/^ +| +$/g, "").toLowerCase();
+    return /^[a-z0-9][a-z0-9._-]{0,63}$/.test(cleaned) ? cleaned : null;
+  }
+
+  function normalizeProjectSlug(raw) {
+    return parseProjectSlug(raw) || DEFAULT_PROJECT;
+  }
+
+  function getInitialProject(projectsList) {
+    var params = new URLSearchParams(window.location.search);
+    var urlProject = params.get("project");
+    if (urlProject) return normalizeProjectSlug(urlProject);
+    var saved = safeStorageGet(LAST_PROJECT_STORAGE_KEY);
+    if (saved) return normalizeProjectSlug(saved);
+    if (projectsList && projectsList.length > 0) {
+      return normalizeProjectSlug(projectsList[0].project);
+    }
+    return DEFAULT_PROJECT;
+  }
+
+  function syncProjectUrl(project, replace) {
+    var url = new URL(window.location.href);
+    url.searchParams.set("project", project);
+    var method = replace ? "replaceState" : "pushState";
+    window.history[method]({ project: project }, "", url.toString());
+    safeStorageSet(LAST_PROJECT_STORAGE_KEY, project);
+  }
+
+  function loadLastSeenMap() {
+    try {
+      return JSON.parse(safeStorageGet(LAST_SEEN_STORAGE_KEY) || "{}");
+    } catch (err) {
+      return {};
+    }
+  }
+
+  function markProjectSeen(project, seq) {
+    var seen = loadLastSeenMap();
+    var prev = Number(seen[project] || 0);
+    if (Number(seq) > prev) {
+      seen[project] = Number(seq);
+      safeStorageSet(LAST_SEEN_STORAGE_KEY, JSON.stringify(seen));
+    }
+  }
+
+  function announceStatus(text) {
+    if (projectStatusEl) projectStatusEl.textContent = text;
+  }
+
+  function renderFeedLoadingState(project) {
+    if (feedErrorEl) feedErrorEl.hidden = true;
+    waitingEl.hidden = false;
+    waitingEl.textContent = "Loading project " + project;
+  }
+
+  function renderFeedEmptyState(project) {
+    if (feedErrorEl) feedErrorEl.hidden = true;
+    waitingEl.hidden = false;
+    waitingEl.textContent = "No output for project " + project;
+  }
+
+  function renderFeedErrorState(project) {
+    waitingEl.hidden = true;
+    if (!feedErrorEl) return;
+    feedErrorEl.hidden = false;
+    if (feedErrorTextEl) {
+      feedErrorTextEl.textContent = "Could not load project " + project;
+    }
+  }
+
+  function renderFeedAuthErrorState() {
+    showLogin();
+  }
+
+  function upsertProjectSummary(summary) {
+    if (!summary || !summary.project) return;
+    var slug = parseProjectSlug(summary.project);
+    if (!slug) return;
+    var next = knownProjects.filter(function (item) {
+      return parseProjectSlug(item.project) !== slug;
+    });
+    next.push(summary);
+    next.sort(function (a, b) {
+      return Number(b.latest_event_seq || 0) - Number(a.latest_event_seq || 0);
+    });
+    knownProjects = next;
+  }
+
+  function renderProjectSwitcher() {
+    if (!projectNavEl) return;
+    projectNavEl.replaceChildren();
+    if (!authenticated || !knownProjects.length) {
+      projectNavEl.hidden = true;
+      return;
+    }
+    projectNavEl.hidden = false;
+    var seen = loadLastSeenMap();
+    knownProjects.forEach(function (item) {
+      var slug = parseProjectSlug(item.project);
+      if (!slug) return;
+      var button = document.createElement("button");
+      button.type = "button";
+      button.className = "project-btn";
+      button.dataset.project = slug;
+      var unread = Number(item.latest_event_seq || 0) > Number(seen[slug] || 0);
+      var label = slug;
+      if (slug !== activeProject && unread) label += " new";
+      button.textContent = label;
+      if (slug === activeProject) button.setAttribute("aria-current", "true");
+      button.addEventListener("click", function () {
+        switchProject(slug, true);
+      });
+      projectNavEl.appendChild(button);
+    });
+  }
+
+  function loadProjects() {
+    var gen = activeGeneration;
+    return fetch("/api/projects", { credentials: "same-origin" })
+      .then(function (resp) {
+        if (!authenticated || gen !== activeGeneration) return [];
+        if (resp.status === 401 || resp.status === 403) {
+          renderFeedAuthErrorState();
+          return [];
+        }
+        if (!resp.ok) return [];
+        return resp.json();
+      })
+      .then(function (data) {
+        if (!authenticated || gen !== activeGeneration) return [];
+        if (data && data.projects) knownProjects = data.projects;
+        renderProjectSwitcher();
+        return knownProjects;
+      })
+      .catch(function () {
+        return [];
+      });
+  }
+
+  function switchProject(nextProject, pushHistory) {
+    if (!authenticated) return Promise.resolve();
+    var target = normalizeProjectSlug(nextProject);
+    var gen = ++activeGeneration;
+    if (activeFetchController) {
+      activeFetchController.abort();
+      activeFetchController = null;
+    }
+    clearAllTimers();
+    activeProject = target;
+    syncProjectUrl(target, pushHistory === false);
+    cardsById.clear();
+    feedEl.replaceChildren();
+    sourcesSeen.clear();
+    updateSourceFilters();
+    lastSeq = 0;
+    clearedBeforeSeq = 0;
+    renderFeedLoadingState(target);
+    renderProjectSwitcher();
+    announceStatus("Loading project " + target);
+    return catchUp().then(function () {
+      if (!authenticated || gen !== activeGeneration) return;
+      connectSse();
+    });
+  }
+
   function catchUp() {
-    return fetch("/api/messages?since_seq=" + lastSeq, { credentials: "same-origin" })
+    var gen = activeGeneration;
+    var project = activeProject;
+    if (activeFetchController) activeFetchController.abort();
+    var controller = new AbortController();
+    activeFetchController = controller;
+    return fetch(
+      "/api/messages?project=" + encodeURIComponent(project) + "&since_seq=" + lastSeq,
+      { credentials: "same-origin", signal: controller.signal }
+    )
       .then(function (resp) {
-        if (resp.status === 401) {
-          showLogin();
+        if (gen !== activeGeneration) return null;
+        if (resp.status === 401 || resp.status === 403) {
+          renderFeedAuthErrorState();
           return null;
         }
+        if (!resp.ok) throw new Error("HTTP " + resp.status);
         return resp.json();
       })
       .then(function (data) {
-        if (!data) return;
-        (data.messages || []).forEach(upsertMessage);
-        if (typeof data.latest_seq === "number") {
-          lastSeq = Math.max(lastSeq, data.latest_seq);
-        }
-        updateWaiting();
+        if (!data || gen !== activeGeneration || project !== activeProject) return;
+        if (feedErrorEl) feedErrorEl.hidden = true;
+        var messages = (data.messages || []).filter(function (msg) {
+          if (!msg || !msg.project) return true;
+          return parseProjectSlug(msg.project) === project;
+        });
+        messages.forEach(upsertMessage);
+        var seq = data.latest_event_seq;
+        if (typeof seq !== "number") seq = data.latest_seq;
+        if (typeof seq === "number") lastSeq = Math.max(lastSeq, seq);
+        markProjectSeen(project, lastSeq);
+        if (cardsById.size === 0) renderFeedEmptyState(project);
+        else updateWaiting();
+        renderProjectSwitcher();
+        announceStatus("Showing project " + project);
       })
-      .catch(function () {
-        // Poll/SSE retry paths recover transient network failures.
+      .catch(function (err) {
+        if (err && err.name === "AbortError") return;
+        if (gen !== activeGeneration) return;
+        renderFeedErrorState(project);
       });
   }

@@ -279,11 +514,14 @@

   function resetWatchdog() {
     if (watchdogTimer !== null) clearTimeout(watchdogTimer);
+    var gen = activeGeneration;
     watchdogTimer = setTimeout(function () {
+      if (!authenticated || gen !== activeGeneration) return;
       // Zombie socket: no heartbeat or message for ZOMBIE_TIMEOUT_MS.
       closeSse();
       setBadge("Reconnecting...", "warn");
       catchUp().then(function () {
+        if (!authenticated || gen !== activeGeneration) return;
         backoffMs = BACKOFF_START_MS;
         scheduleReconnect();
       });
@@ -304,7 +542,14 @@
     setBadge("Connecting...", "warn");
     // The browser replays with its Last-Event-ID header automatically on
     // reconnect; the explicit query keeps first-connect catch-up exact.
-    var es = new EventSource("/api/events?since_seq=" + lastSeq);
+    var streamProject = activeProject;
+    var streamGen = activeGeneration;
+    var es = new EventSource(
+      "/api/events?project=" +
+        encodeURIComponent(streamProject) +
+        "&since_seq=" +
+        lastSeq
+    );
     eventSource = es;

     function markLive() {
@@ -316,14 +561,41 @@
       setBadge("Live", "live");
     }

-    es.onopen = markLive;
-    es.addEventListener("ping", markLive);
+    es.onopen = function () {
+      if (streamGen !== activeGeneration || eventSource !== es) return;
+      markLive();
+    };
+    es.addEventListener("ping", function () {
+      if (streamGen !== activeGeneration || eventSource !== es) return;
+      markLive();
+    });
+    es.addEventListener("projects", function (evt) {
+      if (streamGen !== activeGeneration || eventSource !== es) return;
+      try {
+        var summary = JSON.parse(evt.data);
+        upsertProjectSummary(summary);
+        if (parseProjectSlug(summary.project) === activeProject) {
+          markProjectSeen(activeProject, Number(summary.latest_event_seq || 0));
+        }
+        renderProjectSwitcher();
+      } catch (err) {
+        // A bad summary must not replace the open feed.
+      }
+    });
     es.onmessage = function (evt) {
+      if (streamGen !== activeGeneration || eventSource !== es) return;
       markLive();
       try {
         var msg = JSON.parse(evt.data);
+        if (
+          msg.project &&
+          parseProjectSlug(msg.project) !== activeProject
+        ) {
+          return;
+        }
         if (typeof msg.event_seq === "number") {
           lastSeq = Math.max(lastSeq, msg.event_seq);
+          markProjectSeen(activeProject, lastSeq);
         }
         upsertMessage(msg);
       } catch (err) {
@@ -331,6 +603,7 @@
       }
     };
     es.onerror = function () {
+      if (streamGen !== activeGeneration || eventSource !== es) return;
       closeSse();
       if (!authenticated) return;
       if (!gotData) {
@@ -351,9 +624,11 @@

   function reconnectNow() {
     if (!authenticated) return;
+    var gen = activeGeneration;
     backoffMs = BACKOFF_START_MS;
     errorStreak = 0;
     catchUp().then(function () {
+      if (!authenticated || gen !== activeGeneration) return;
       connectSse();
     });
   }
@@ -376,11 +651,38 @@
   });
   jumpBtnEl.addEventListener("click", scrollToBottom);

+  window.addEventListener("popstate", function () {
+    if (!authenticated) return;
+    switchProject(getInitialProject(knownProjects), false);
+  });
+  var retryEl = document.getElementById("feed-error-retry");
+  if (retryEl) {
+    retryEl.addEventListener("click", function () {
+      switchProject(activeProject, false);
+    });
+  }
   window.addEventListener("online", reconnectNow);
   document.addEventListener("visibilitychange", function () {
     if (!document.hidden) reconnectNow();
   });

+  function startViewerSession() {
+    var gen = ++activeGeneration;
+    showViewer();
+    return loadProjects()
+      .then(function (projects) {
+        if (!authenticated || gen !== activeGeneration) return;
+        activeProject = getInitialProject(projects);
+        syncProjectUrl(activeProject, true);
+        renderProjectSwitcher();
+        return catchUp();
+      })
+      .then(function () {
+        if (!authenticated || gen !== activeGeneration) return;
+        connectSse();
+      });
+  }
+
   document.getElementById("login-form").addEventListener("submit", function (evt) {
     evt.preventDefault();
     var username = document.getElementById("login-username").value;
@@ -398,11 +700,7 @@
       .then(function (data) {
         csrfToken = data.csrf_token || "";
         loginErrorEl.hidden = true;
-        showViewer();
-        return catchUp();
-      })
-      .then(function () {
-        connectSse();
+        return startViewerSession();
       })
       .catch(function () {
         loginErrorEl.textContent = "Invalid username or password.";
@@ -417,11 +715,7 @@
     })
     .then(function (data) {
       csrfToken = data.csrf_token || "";
-      showViewer();
-      return catchUp();
-    })
-    .then(function () {
-      connectSse();
+      return startViewerSession();
     })
     .catch(function () {
       showLogin();
diff --git a/mcp-brain-viewer/store.py b/mcp-brain-viewer/store.py
index 7496dd6..81abe54 100644
--- a/mcp-brain-viewer/store.py
+++ b/mcp-brain-viewer/store.py
@@ -16,6 +16,54 @@ DEFAULT_MAX_MESSAGES = 200
 MAX_TITLE_CHARS = 140
 MAX_SOURCE_CHARS = 40
 MESSAGE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
+DEFAULT_PROJECT = "default"
+PROJECT_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{0,63}$")
+_MIGRATIONS = Path(__file__).resolve().parent / "migrations"
+
+
+class ProjectMismatchError(ValueError):
+    """Raised when an append or replace targets a message owned by another project."""
+
+
+def normalize_project(
+    raw: str | None,
+    *,
+    default: str | None = DEFAULT_PROJECT,
+) -> str | None:
+    """Validate and normalize a viewer project slug.
+
+    Strips whitespace and lowercases ASCII, then enforces
+    ^[a-z0-9][a-z0-9._-]{0,63}$. Dot segments, slashes, spaces, and
+    control characters are rejected so a project id cannot escape the feed.
+
+    Args:
+        raw: Caller-supplied project identifier, or None when omitted.
+        default: Value returned when raw is None. Pass None to tell an
+            omitted append from an explicit slug.
+
+    Returns:
+        The normalized slug, or None when raw is None and default is None.
+
+    Raises:
+        ValueError: raw is empty, not a string, or fails the slug rule.
+    """
+    if raw is None:
+        return default
+    if not isinstance(raw, str):
+        raise ValueError("project must be a string")
+    # Reject ASCII control characters before trimming spaces so leading/trailing
+    # newlines, tabs, or CR/LF cannot slip past validation.
+    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in raw):
+        raise ValueError(
+            "invalid project slug: control characters are not allowed"
+        )
+    candidate = raw.strip(" ").lower()
+    # Empty, dot, and non-slug values are rejected before any SQL bind.
+    if not candidate or candidate in {".", ".."} or not PROJECT_SLUG_RE.fullmatch(candidate):
+        raise ValueError(
+            "invalid project slug: must match ^[a-z0-9][a-z0-9._-]{0,63}$"
+        )
+    return candidate


 class ViewerStore:
@@ -64,7 +112,8 @@ class ViewerStore:
                     content TEXT NOT NULL,
                     status TEXT NOT NULL,
                     created_at_ms INTEGER NOT NULL,
-                    updated_at_ms INTEGER NOT NULL
+                    updated_at_ms INTEGER NOT NULL,
+                    project TEXT NOT NULL DEFAULT 'default'
                 );
                 CREATE INDEX IF NOT EXISTS idx_messages_event_seq
                     ON messages (event_seq);
@@ -81,6 +130,28 @@ class ViewerStore:
                 );
                 """
             )
+            self._apply_project_migration()
+
+    def _apply_project_migration(self) -> None:
+        """Apply the reviewed project-column migration file when the column is absent.
+
+        Fresh databases already create the column. Legacy files get the up
+        script once. Index creation is idempotent and runs on every open.
+        The DDL text lives only under migrations/.
+        """
+        columns = {
+            row[1] for row in self._conn.execute("PRAGMA table_info(messages)").fetchall()
+        }
+        if "project" not in columns:
+            up_sql = (_MIGRATIONS / "001_messages_project_up.sql").read_text(
+                encoding="utf-8"
+            )
+            self._conn.executescript(up_sql)
+            return
+        index_sql = (_MIGRATIONS / "001_messages_project_indexes.sql").read_text(
+            encoding="utf-8"
+        )
+        self._conn.executescript(index_sql)

     def close(self) -> None:
         """Close the underlying SQLite connection."""
@@ -113,11 +184,19 @@ class ViewerStore:
         message_id: str = "",
         mode: str = "replace",
         final: bool = True,
+        *,
+        project: str | None = None,
     ) -> dict:
         """Persist a new message or update/append an existing message_id atomically.

+        A new row uses project, or 'default' when project is omitted. An existing
+        message_id keeps its project. An explicit different project raises
+        ProjectMismatchError and does not change the row. mode='append' with
+        project=None inherits the stored project.
+
         Raises ValueError for invalid inputs or payloads over MAX_MESSAGE_BYTES,
-        and KeyError when mode='append' references an unknown message_id.
+        ProjectMismatchError on a cross-project write, and KeyError when
+        mode='append' references an unknown message_id.
         """
         if not isinstance(content, str) or not content.strip():
             raise ValueError("content must be a non-empty string")
@@ -125,6 +204,10 @@ class ViewerStore:
             raise ValueError("mode must be 'replace' or 'append'")
         if len(content.encode("utf-8")) > MAX_MESSAGE_BYTES:
             raise ValueError(f"content exceeds {MAX_MESSAGE_BYTES} byte limit")
+        # None means inherit on an existing row, or default on insert.
+        incoming_project = (
+            None if project is None else normalize_project(project, default=None)
+        )

         clean_title = str(title or "").strip()[:MAX_TITLE_CHARS]
         clean_source = str(source or "").strip()[:MAX_SOURCE_CHARS]
@@ -147,6 +230,16 @@ class ViewerStore:
                     ).fetchone()

                 if existing is not None:
+                    existing_project = str(existing["project"])
+                    # Project is immutable. A mismatched hint fails before any write.
+                    if (
+                        incoming_project is not None
+                        and incoming_project != existing_project
+                    ):
+                        raise ProjectMismatchError(
+                            f"message_id {clean_id!r} belongs to project "
+                            f"{existing_project!r}, not {incoming_project!r}"
+                        )
                     # Preserve original created_seq so the card stays in place while
                     # event_seq advances for ?since_seq= reconnect catch-up.
                     if mode == "append":
@@ -182,13 +275,14 @@ class ViewerStore:
                     if mode == "append":
                         raise KeyError(f"unknown message_id: {clean_id}")
                     target_id = clean_id or f"msg_{uuid.uuid4().hex[:12]}"
+                    bound_project = incoming_project or DEFAULT_PROJECT
                     next_seq = self._next_seq_locked()
                     self._conn.execute(
                         """
                         INSERT INTO messages (
                             message_id, created_seq, event_seq, source, title,
-                            content, status, created_at_ms, updated_at_ms
-                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
+                            content, status, created_at_ms, updated_at_ms, project
+                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                         """,
                         (
                             target_id,
@@ -200,6 +294,7 @@ class ViewerStore:
                             status,
                             now_ms,
                             now_ms,
+                            bound_project,
                         ),
                     )
                     # Enforce bounded ring retention inside the same transaction.
@@ -224,27 +319,101 @@ class ViewerStore:
                 self._conn.execute("ROLLBACK")
                 raise

-    def list_since(self, since_seq: int = 0) -> tuple[list[dict], int]:
-        """Return (messages, latest_seq). since_seq=0 returns full feed in creation order;
-        since_seq>0 returns messages created or updated after since_seq in event_seq order.
+    def list_since(
+        self, since_seq: int = 0, *, project: str | None = None
+    ) -> tuple[list[dict], int]:
+        """Return (messages, latest_seq).
+
+        since_seq=0 returns the feed in creation order. since_seq>0 returns
+        rows created or updated after that cursor in event_seq order. When
+        project is set, both queries stay inside that slug. latest_seq stays
+        the global counter so cursors remain comparable across projects.
         """
         cursor = int(since_seq)
+        project_slug = (
+            None if project is None else normalize_project(project, default=None)
+        )
         with self._lock:
             latest_row = self._conn.execute(
                 "SELECT last_seq FROM seq_counter WHERE id = 1"
             ).fetchone()
             latest = int(latest_row["last_seq"]) if latest_row else 0
             if cursor <= 0:
+                if project_slug is None:
+                    rows = self._conn.execute(
+                        "SELECT * FROM messages ORDER BY created_seq ASC"
+                    ).fetchall()
+                else:
+                    rows = self._conn.execute(
+                        "SELECT * FROM messages WHERE project = ? "
+                        "ORDER BY created_seq ASC",
+                        (project_slug,),
+                    ).fetchall()
+            elif project_slug is None:
                 rows = self._conn.execute(
-                    "SELECT * FROM messages ORDER BY created_seq ASC"
+                    "SELECT * FROM messages WHERE event_seq > ? ORDER BY event_seq ASC",
+                    (cursor,),
                 ).fetchall()
             else:
                 rows = self._conn.execute(
-                    "SELECT * FROM messages WHERE event_seq > ? ORDER BY event_seq ASC",
-                    (cursor,),
+                    "SELECT * FROM messages WHERE project = ? AND event_seq > ? "
+                    "ORDER BY event_seq ASC",
+                    (project_slug, cursor),
                 ).fetchall()
             return [dict(row) for row in rows], latest

+    def list_messages(
+        self, *, project: str | None = None, since_seq: int = 0
+    ) -> list[dict]:
+        """Return one project's messages, or every project when project is omitted."""
+        rows, _latest = self.list_since(since_seq, project=project)
+        return rows
+
+    def list_events_since(
+        self, *, project: str | None = None, after_seq: int = 0
+    ) -> list[dict]:
+        """Return replay rows after after_seq, scoped when project is set."""
+        rows, _latest = self.list_since(after_seq, project=project)
+        return rows
+
+    def list_projects(self) -> list[dict]:
+        """Return one summary per project, newest event_seq first.
+
+        Summaries are derived from messages so an empty project cannot linger.
+        The payload is metadata only: no message content.
+        """
+        sql = """
+            SELECT
+                m.project AS project,
+                COUNT(*) AS message_count,
+                MAX(m.event_seq) AS latest_event_seq,
+                MAX(m.updated_at_ms) AS latest_updated_at,
+                (
+                    SELECT m2.title
+                    FROM messages m2
+                    WHERE m2.project = m.project
+                    ORDER BY m2.event_seq DESC, m2.created_seq DESC
+                    LIMIT 1
+                ) AS latest_title
+            FROM messages m
+            GROUP BY m.project
+            ORDER BY latest_event_seq DESC, project ASC
+        """
+        with self._lock:
+            rows = self._conn.execute(sql).fetchall()
+        summaries = []
+        for row in rows:
+            summaries.append(
+                {
+                    "project": str(row["project"]),
+                    "message_count": int(row["message_count"]),
+                    "latest_event_seq": int(row["latest_event_seq"]),
+                    "latest_updated_at": int(row["latest_updated_at"]),
+                    "latest_title": str(row["latest_title"] or ""),
+                }
+            )
+        return summaries
+
     def create_auth_session(
         self,
         token_hash: str,
diff --git a/tests/test_brain_viewer.py b/tests/test_brain_viewer.py
index 5ee4898..f6d5497 100644
--- a/tests/test_brain_viewer.py
+++ b/tests/test_brain_viewer.py
@@ -387,20 +387,23 @@ def _mcp_open(client):
     return session_id


-def _mcp_call(client, session_id, name, arguments=None):
+def _mcp_call(client, session_id, name, arguments=None, *, extra_headers=None, path="/mcp"):
     """Call one MCP tool and return its structured result dict."""
+    headers = {
+        "Accept": "application/json, text/event-stream",
+        "mcp-session-id": session_id,
+    }
+    if extra_headers:
+        headers.update(extra_headers)
     response = client.post(
-        "/mcp",
+        path,
         json={
             "jsonrpc": "2.0",
             "id": 2,
             "method": "tools/call",
             "params": {"name": name, "arguments": arguments or {}},
         },
-        headers={
-            "Accept": "application/json, text/event-stream",
-            "mcp-session-id": session_id,
-        },
+        headers=headers,
     )
     assert response.status_code == 200, response.text
     for payload in _mcp_payloads(response.text):
@@ -937,3 +940,742 @@ def test_no_brain_ui_files_remain_in_harnesses():
         for path in (ROOT / "harnesses").rglob("*brain-ui*")
     ]
     assert leftovers == []
+
+
+def test_store_migrates_legacy_rows_to_default_project(tmp_path):
+    """A pre-project messages table gains the column, indexes, and default backfill."""
+    import sqlite3
+
+    mods = _load_viewer()
+    db_path = tmp_path / "legacy.sqlite"
+    conn = sqlite3.connect(db_path)
+    conn.executescript(
+        """
+        CREATE TABLE seq_counter (
+            id INTEGER PRIMARY KEY CHECK (id = 1),
+            last_seq INTEGER NOT NULL
+        );
+        INSERT INTO seq_counter (id, last_seq) VALUES (1, 2);
+        CREATE TABLE messages (
+            message_id TEXT PRIMARY KEY,
+            created_seq INTEGER NOT NULL,
+            event_seq INTEGER NOT NULL,
+            source TEXT NOT NULL,
+            title TEXT NOT NULL,
+            content TEXT NOT NULL,
+            status TEXT NOT NULL,
+            created_at_ms INTEGER NOT NULL,
+            updated_at_ms INTEGER NOT NULL
+        );
+        INSERT INTO messages VALUES
+            ('msg_old_a', 1, 1, 'agy-brain', 'A', 'alpha body', 'done', 1, 1),
+            ('msg_old_b', 2, 2, 'agy-brain', 'B', 'beta body', 'done', 2, 2);
+        """
+    )
+    conn.commit()
+    conn.close()
+    clock = mods["clock"].FixedClock(1_700_000_000_000)
+    first = mods["store"].ViewerStore(db_path, clock)
+    first.close()
+    store = mods["store"].ViewerStore(db_path, clock)
+    probe = sqlite3.connect(db_path)
+    columns = {row[1] for row in probe.execute("PRAGMA table_info(messages)")}
+    indexes = {row[1] for row in probe.execute("PRAGMA index_list(messages)")}
+    probe.close()
+    assert "project" in columns
+    assert "idx_messages_project_created" in indexes
+    assert "idx_messages_project_event" in indexes
+    rows = store.list_messages(project="default")
+    assert [row["message_id"] for row in rows] == ["msg_old_a", "msg_old_b"]
+    assert {row["project"] for row in rows} == {"default"}
+    store.close()
+
+
+def test_normalize_project_slug_matrix():
+    """Valid slugs normalize. Path, space, length, and control characters raise."""
+    import pytest
+
+    mods = _load_viewer()
+    normalize = mods["store"].normalize_project
+    assert normalize("cognitive-lead-hq") == "cognitive-lead-hq"
+    assert normalize("Alpha_01.beta") == "alpha_01.beta"
+    assert normalize("  My-Repo  ") == "my-repo"
+    assert normalize("a") == "a"
+    assert normalize("a" * 64) == "a" * 64
+    assert normalize(None) == "default"
+    assert normalize(None, default=None) is None
+    for raw in (
+        "",
+        "   ",
+        ".",
+        "..",
+        "../secret",
+        ".hidden",
+        "-dash",
+        "_under",
+        "a/b",
+        "a\\b",
+        "bad space",
+        "a" * 65,
+        "proj\nname",
+        "proj\x00name",
+        "alpha\n",
+        "alpha\r\n",
+        "\nalpha",
+        "\talpha",
+        "alpha\x0b",
+        "alpha\x1f",
+        "alpha\x7f",
+        "café",
+        "١٢٣",
+    ):
+        with pytest.raises(ValueError):
+            normalize(raw)
+
+
+def test_store_append_keeps_project_and_feeds_stay_disjoint(tmp_path):
+    """Append inherits the owning project. A foreign project does not change the row."""
+    import pytest
+
+    mods = _load_viewer()
+    clock = mods["clock"].FixedClock(1_700_000_000_000)
+    store = mods["store"].ViewerStore(tmp_path / "v.sqlite", clock)
+    alpha = store.push_message("A", message_id="mid_a", final=False, project="alpha")
+    beta = store.push_message("B", message_id="mid_b", project="beta")
+    with pytest.raises(mods["store"].ProjectMismatchError):
+        store.push_message(
+            "nope", message_id="mid_a", mode="append", project="beta"
+        )
+    kept = store.list_messages(project="alpha")
+    assert kept[0]["content"] == "A"
+    assert kept[0]["project"] == "alpha"
+    inherited = store.push_message("+", message_id="mid_a", mode="append")
+    assert inherited["content"] == "A+"
+    assert inherited["project"] == "alpha"
+    assert inherited["created_seq"] == alpha["created_seq"]
+    assert [row["message_id"] for row in store.list_messages(project="alpha")] == ["mid_a"]
+    assert [row["message_id"] for row in store.list_messages(project="beta")] == ["mid_b"]
+    assert beta["project"] == "beta"
+    store.close()
+
+
+def test_render_output_project_precedence_and_status(tmp_path):
+    """Tool argument beats header, header beats query, and omission uses default."""
+    from starlette.testclient import TestClient
+
+    app, store, _clock = _make_app(tmp_path)
+    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
+        session_id = _mcp_open(client)
+        explicit = _mcp_call(
+            client,
+            session_id,
+            "render_output",
+            {"content": "from arg", "project": "alpha"},
+            extra_headers={"X-Brain-Project": "beta"},
+            path="/mcp?project=gamma",
+        )
+        assert explicit["ok"] is True
+        assert explicit["project"] == "alpha"
+        header = _mcp_call(
+            client,
+            session_id,
+            "render_output",
+            {"content": "from header"},
+            extra_headers={"X-Brain-Project": "beta"},
+            path="/mcp?project=gamma",
+        )
+        assert header["project"] == "beta"
+        query = _mcp_call(
+            client,
+            session_id,
+            "render_output",
+            {"content": "from query"},
+            path="/mcp?project=gamma",
+        )
+        assert query["project"] == "gamma"
+        fallback = _mcp_call(
+            client, session_id, "render_output", {"content": "from default"}
+        )
+        assert fallback["project"] == "default"
+        status = _mcp_call(client, session_id, "viewer_status")
+        names = [item["project"] for item in status["projects"]]
+        assert names[0] == "default"
+        assert {"alpha", "beta", "gamma", "default"} <= set(names)
+        filtered = _mcp_call(
+            client, session_id, "viewer_status", {"project": "alpha"}
+        )
+        assert filtered["project"] == "alpha"
+        assert [item["project"] for item in filtered["projects"]] == ["alpha"]
+        assert filtered["projects"][0]["message_count"] == 1
+        bad = _mcp_call(
+            client, session_id, "render_output", {"content": "nope", "project": "../secret"}
+        )
+        assert bad["ok"] is False
+    store.close()
+
+
+def test_api_projects_and_messages_are_isolated(tmp_path):
+    """Authenticated project routes hide the other feed and reject a bad slug."""
+    app, store, _clock = _make_app(tmp_path)
+    store.push_message("alpha-only", project="alpha")
+    store.push_message("beta-only", project="beta")
+    client, _csrf = _authed_client(app)
+    denied = client.get("/api/projects")
+    assert denied.status_code == 200
+    listed = [item["project"] for item in denied.json()["projects"]]
+    assert listed[0] == "beta"
+    alpha = client.get("/api/messages?project=alpha")
+    assert [row["content"] for row in alpha.json()["messages"]] == ["alpha-only"]
+    assert "beta-only" not in alpha.text
+    assert client.get("/api/messages?project=../secret").status_code == 400
+    anon_app, anon_store, _clock2 = _make_app(tmp_path / "anon")
+    from starlette.testclient import TestClient as RawClient
+
+    with RawClient(anon_app) as anon:
+        assert anon.get("/api/projects").status_code == 401
+        assert anon.get("/events").status_code == 401
+    anon_store.close()
+    store.close()
+
+
+def test_sse_project_isolation_replay_and_named_ping(tmp_path):
+    """An alpha stream replays only alpha and learns about beta as metadata."""
+    from starlette.testclient import TestClient
+
+    app, store, _clock = _make_app(tmp_path, heartbeat=30.0)
+    client, _csrf = _authed_client(app)
+    client.__enter__()
+    store.push_message("alpha-replay", project="alpha")
+    store.push_message("beta-secret-body", project="beta")
+
+    def publish(project, text):
+        hub = app.state.hub
+
+        async def _publish():
+            record = store.push_message(text, project=project)
+            hub.publish("message", record)
+            summary = next(
+                item for item in store.list_projects() if item["project"] == project
+            )
+            hub.publish(
+                "projects",
+                {
+                    "project": summary["project"],
+                    "latest_event_seq": summary["latest_event_seq"],
+                    "message_count": summary["message_count"],
+                    "latest_title": summary["latest_title"],
+                    "latest_updated_at": summary["latest_updated_at"],
+                },
+            )
+            return record["event_seq"]
+
+        return client.portal.call(_publish)
+
+    with client.stream("GET", "/api/events?project=alpha&since_seq=0") as response:
+        assert response.status_code == 200
+        lines = response.iter_lines()
+        frames = _read_until_seq(lines, 1)
+        assert frames[0]["data"]["content"] == "alpha-replay"
+        publish("beta", "beta-live-secret")
+        seen = []
+        for line in lines:
+            if line.startswith("event:"):
+                current = line.split(":", 1)[1].strip()
+            elif line.startswith("data:"):
+                payload = json.loads(line.split(":", 1)[1].strip())
+                seen.append((current, payload))
+                if current == "projects":
+                    break
+        assert seen[-1][0] == "projects"
+        assert "content" not in seen[-1][1]
+        blob = json.dumps(seen)
+        assert "beta-live-secret" not in blob
+        assert "beta-secret-body" not in blob
+    with client.stream(
+        "GET",
+        "/events?project=alpha",
+        headers={"Last-Event-ID": "1"},
+    ) as response:
+        assert response.status_code == 200
+        lines = response.iter_lines()
+        seq = publish("alpha", "alpha-live")
+        frames = _read_until_seq(lines, seq)
+        assert frames[-1]["data"]["content"] == "alpha-live"
+        assert frames[-1]["event"] == "message"
+    client.__exit__(None, None, None)
+    store.close()
+
+
+def test_sse_revokes_before_message_projects_and_ping(tmp_path):
+    """A disabled user receives no later message, project summary, or ping."""
+    from starlette.testclient import TestClient
+
+    users_path = tmp_path / "planner-users.json"
+    app, store, _clock = _make_app(tmp_path, users_path=users_path, heartbeat=0.05)
+    with TestClient(app) as client:
+        assert _login(client).status_code == 200
+        with client.stream("GET", "/api/events?project=default&since_seq=0") as response:
+            lines = response.iter_lines()
+            seen = []
+            for line in lines:
+                if line.startswith("event:"):
+                    seen.append(line.split(":", 1)[1].strip())
+                elif line.startswith("data:") and seen:
+                    if len(seen) >= 1:
+                        break
+            assert seen == ["ping"]
+            # Flip enabled without a PBKDF rewrite so the next heartbeat sees it.
+            current = users_path.read_text(encoding="utf-8")
+            users_path.write_text(
+                current.replace('"enabled": true', '"enabled": false'),
+                encoding="utf-8",
+            )
+            hub = app.state.hub
+
+            async def _push():
+                record = store.push_message("secret-after-revoke", project="default")
+                hub.publish("message", record)
+                hub.publish(
+                    "projects",
+                    {
+                        "project": "default",
+                        "latest_event_seq": record["event_seq"],
+                        "message_count": 1,
+                        "latest_title": "",
+                        "latest_updated_at": 1,
+                    },
+                )
+
+            client.portal.call(_push)
+            remaining = "".join(lines)
+            assert "secret-after-revoke" not in remaining
+            assert "event: projects" not in remaining
+            assert "event: ping" not in remaining
+    store.close()
+
+
+def test_viewer_js_project_switch_contract():
+    """The shell switches projects without adding a mermaid renderer."""
+    viewer_js = (STATIC / "viewer.js").read_text(encoding="utf-8")
+    index_html = (STATIC / "index.html").read_text(encoding="utf-8")
+    for marker in (
+        "?project=",
+        "AbortController",
+        ".close()",
+        "activeGeneration",
+        'addEventListener("projects"',
+        "normalizeProjectSlug",
+        "popstate",
+    ):
+        assert marker in viewer_js, marker
+    assert 'aria-label="Projects"' in index_html
+    assert "mermaid.initialize" not in viewer_js
+    assert "mermaid.run" not in viewer_js
+
+
+def test_hub_fails_closed_on_unscoped_message():
+    """Project-scoped subscribers drop message frames without a matching project."""
+    mods = _load_viewer()
+    hub = mods["hub"].ViewerHub()
+    q_alpha = hub.subscribe("alpha")
+    q_all = hub.subscribe(None)
+    hub.publish("message", {"event_seq": 1, "content": "unscoped"})
+    hub.publish("message", {"event_seq": 2, "project": "", "content": "blank"})
+    hub.publish("message", {"event_seq": 3, "project": "beta", "content": "beta"})
+    assert q_alpha.empty()
+    assert q_all.qsize() == 3
+    hub.publish("projects", {"project": "beta", "latest_event_seq": 3})
+    assert q_alpha.qsize() == 1
+    assert q_alpha.get_nowait()[0] == "projects"
+
+
+def test_mcp_append_replace_immutability_and_bad_hints(tmp_path):
+    """Cross-project append/replace via header, query, or default fails without advancing seq."""
+    from starlette.testclient import TestClient
+
+    app, store, _clock = _make_app(tmp_path)
+    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
+        session_id = _mcp_open(client)
+        created = _mcp_call(
+            client,
+            session_id,
+            "render_output",
+            {"content": "A", "message_id": "mid_lock", "final": False, "project": "alpha"},
+        )
+        assert created["ok"] is True
+        seq_after_create = store.latest_seq()
+
+        bad_header = _mcp_call(
+            client,
+            session_id,
+            "render_output",
+            {"content": "X", "message_id": "mid_lock", "mode": "append"},
+            extra_headers={"X-Brain-Project": "beta"},
+        )
+        assert bad_header["ok"] is False
+
+        bad_query = _mcp_call(
+            client,
+            session_id,
+            "render_output",
+            {"content": "X", "message_id": "mid_lock", "mode": "append"},
+            path="/mcp?project=beta",
+        )
+        assert bad_query["ok"] is False
+
+        bad_default_replace = _mcp_call(
+            client,
+            session_id,
+            "render_output",
+            {"content": "X", "message_id": "mid_lock", "mode": "replace"},
+        )
+        assert bad_default_replace["ok"] is False
+        assert store.latest_seq() == seq_after_create
+        assert store.list_messages(project="alpha")[0]["content"] == "A"
+
+        inherited = _mcp_call(
+            client,
+            session_id,
+            "render_output",
+            {"content": "B", "message_id": "mid_lock", "mode": "append", "final": True},
+        )
+        assert inherited["ok"] is True
+        assert inherited["project"] == "alpha"
+        assert store.list_messages(project="alpha")[0]["content"] == "AB"
+
+        bad_ctrl = _mcp_call(
+            client,
+            session_id,
+            "render_output",
+            {"content": "nope", "project": "alpha\n"},
+        )
+        assert bad_ctrl["ok"] is False
+
+        assert (
+            _mcp_call(
+                client,
+                session_id,
+                "viewer_status",
+                extra_headers={"X-Brain-Project": "../bad"},
+            )["ok"]
+            is False
+        )
+        assert (
+            _mcp_call(client, session_id, "viewer_status", path="/mcp?project=../bad")[
+                "ok"
+            ]
+            is False
+        )
+        assert _mcp_call(client, session_id, "viewer_status", {"project": ""})["ok"] is False
+    store.close()
+
+
+def test_sse_interleaved_replay_unknown_project_and_events_headers(tmp_path):
+    """Interleaved replay stays scoped; unknown project is empty; /events sets no-store."""
+    from starlette.testclient import TestClient
+
+    app, store, _clock = _make_app(tmp_path, heartbeat=30.0)
+    store.push_message("a1", project="alpha")
+    store.push_message("b2", project="beta")
+    store.push_message("a3", project="alpha")
+    store.push_message("b4", project="beta")
+
+    with TestClient(app) as client:
+        res_401 = client.get("/events")
+        assert res_401.status_code == 401
+        assert res_401.headers.get("cache-control") == "no-store"
+
+        assert _login(client).status_code == 200
+        unknown = client.get("/api/messages?project=ghost")
+        assert unknown.status_code == 200
+        assert unknown.json()["messages"] == []
+        assert unknown.json()["project"] == "ghost"
+        assert client.get("/api/messages?project=alpha%0a").status_code == 400
+        assert client.get("/api/messages?project=alpha&after_seq=-1").status_code == 400
+
+        after = client.get("/api/messages?project=alpha&after_seq=1")
+        assert [row["content"] for row in after.json()["messages"]] == ["a3"]
+
+        with client.stream(
+            "GET", "/events?project=alpha", headers={"Last-Event-ID": "1"}
+        ) as response:
+            assert response.status_code == 200
+            frames = _read_until_seq(response.iter_lines(), 3)
+            assert [f["id"] for f in frames] == [3]
+            assert frames[0]["data"]["content"] == "a3"
+    store.close()
+
+
+def test_sse_revocation_on_projects_only_logout_and_ttl(tmp_path):
+    """Logout, disable before projects-only, and session TTL expiry all end SSE cleanly."""
+    from starlette.testclient import TestClient
+
+    users_path = tmp_path / "planner-users.json"
+    app, store, clock = _make_app(tmp_path, users_path=users_path, heartbeat=0.05)
+    with TestClient(app) as client:
+        # 1) Logout mid-stream prevents the next ping heartbeat.
+        login = _login(client)
+        assert login.status_code == 200
+        csrf = login.json()["csrf_token"]
+        with client.stream("GET", "/api/events?project=alpha&since_seq=999") as resp:
+            lines = resp.iter_lines()
+            for line in lines:
+                if line.startswith("data:"):
+                    break
+            assert (
+                client.post("/api/auth/logout", headers={"X-CSRF-Token": csrf}).status_code
+                == 200
+            )
+            assert "".join(lines) == ""
+
+        # 2) Disabled user stops before a projects-only summary from another project.
+        assert _login(client).status_code == 200
+        with client.stream("GET", "/api/events?project=alpha&since_seq=999") as resp:
+            lines = resp.iter_lines()
+            for line in lines:
+                if line.startswith("data:"):
+                    break
+            current = users_path.read_text(encoding="utf-8")
+            users_path.write_text(
+                current.replace('"enabled": true', '"enabled": false'),
+                encoding="utf-8",
+            )
+
+            async def _push_projects():
+                app.state.hub.publish(
+                    "projects",
+                    {
+                        "project": "beta",
+                        "latest_event_seq": 1000,
+                        "message_count": 1,
+                        "latest_title": "Hidden",
+                        "latest_updated_at": 1,
+                    },
+                )
+
+            client.portal.call(_push_projects)
+            assert "".join(lines) == ""
+
+        # 3) Session TTL expiration mid-stream closes before the next ping.
+        users_path.write_text(current, encoding="utf-8")
+        assert _login(client).status_code == 200
+        with client.stream("GET", "/api/events?project=alpha&since_seq=999") as resp:
+            lines = resp.iter_lines()
+            for line in lines:
+                if line.startswith("data:"):
+                    break
+            clock.advance(12 * 3600 + 5)
+            assert "".join(lines) == ""
+    store.close()
+
+
+def test_migration_down_and_reup_preserves_messages(tmp_path):
+    """Down migration drops the project column while keeping bodies; re-open re-migrates."""
+    import sqlite3
+
+    mods = _load_viewer()
+    db_path = tmp_path / "roundtrip.sqlite"
+    clock = mods["clock"].FixedClock(1_700_000_000_000)
+    store = mods["store"].ViewerStore(db_path, clock)
+    store.push_message("keep-me", message_id="m1", project="alpha")
+    store.close()
+
+    down_sql = (VIEWER_DIR / "migrations" / "001_messages_project_down.sql").read_text(
+        encoding="utf-8"
+    )
+    conn = sqlite3.connect(db_path)
+    conn.executescript(down_sql)
+    cols = {row[1] for row in conn.execute("PRAGMA table_info(messages)")}
+    bodies = conn.execute("SELECT message_id, content FROM messages").fetchall()
+    conn.close()
+    assert "project" not in cols
+    assert bodies == [("m1", "keep-me")]
+
+    reopened = mods["store"].ViewerStore(db_path, clock)
+    rows = reopened.list_messages(project="default")
+    assert [(r["message_id"], r["content"], r["project"]) for r in rows] == [
+        ("m1", "keep-me", "default")
+    ]
+    reopened.close()
+
+
+def test_node_viewer_js_project_switching_and_logout_behavior():
+    """Runtime simulation verifies initial load, project switch, Back nav, stale SSE, logout."""
+    node = shutil.which("node")
+    assert node, "node binary required"
+    script = textwrap.dedent(
+        """
+        const fs = require("fs");
+        const vm = require("vm");
+
+        function boot(setup) {
+          const elements = {};
+          function makeEl(id) {
+            return {
+              id, hidden: false, textContent: "", innerHTML: "", className: "",
+              value: "", dataset: {}, children: [], attrs: {}, listeners: {},
+              setAttribute(k, v) { this.attrs[k] = v; },
+              getAttribute(k) { return this.attrs[k]; },
+              appendChild(c) { this.children.push(c); return c; },
+              insertBefore(c, ref) {
+                const idx = this.children.indexOf(ref);
+                if (idx >= 0) this.children.splice(idx, 0, c); else this.children.push(c);
+                return c;
+              },
+              replaceChildren() { this.children = []; },
+              addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); },
+              querySelector(sel) {
+                const q = [...this.children];
+                while (q.length) {
+                  const cur = q.shift();
+                  if (sel === ".msg-body" && cur.className === "msg-body") return cur;
+                  const m = /\\[data-role="([^"]+)"\\]/.exec(sel);
+                  if (m && cur.dataset && cur.dataset.role === m[1]) return cur;
+                  if (cur.children) q.push(...cur.children);
+                }
+                return null;
+              },
+              click() { (this.listeners.click || []).forEach(fn => fn({ preventDefault() {} })); },
+            };
+          }
+          for (const id of [
+            "feed","conn-badge","waiting-state","login-view","viewer-view",
+            "login-error","jump-latest","source-filters","project-nav",
+            "project-status","feed-error","feed-error-text","feed-error-retry",
+            "btn-reconnect","btn-clear","btn-logout","login-form","login-username","login-password"
+          ]) elements[id] = makeEl(id);
+          elements["project-nav"].hidden = true;
+          elements["source-filters"].hidden = true;
+          elements["viewer-view"].hidden = true;
+
+          const storage = {};
+          const historyStack = [{ state: null, url: setup.initialUrl || "http://127.0.0.1:8110/" }];
+          let historyIdx = 0;
+          const esInstances = [];
+          const fetchCalls = [];
+          const winListeners = {};
+
+          class FakeEventSource {
+            constructor(url) { this.url = url; this.closed = false; this.listeners = {}; esInstances.push(this); }
+            addEventListener(name, fn) { (this.listeners[name] = this.listeners[name] || []).push(fn); }
+            close() { this.closed = true; }
+            emit(name, evt) {
+              if (name === "open" && this.onopen) this.onopen(evt);
+              if (name === "error" && this.onerror) this.onerror(evt);
+              if (name === "message" && this.onmessage) this.onmessage(evt);
+              (this.listeners[name] || []).forEach(fn => fn(evt));
+            }
+          }
+          class FakeAbortController {
+            constructor() { this.signal = { aborted: false }; }
+            abort() { this.signal.aborted = true; }
+          }
+          const sandbox = {
+            console, URL, URLSearchParams, Map, Set, Array, Number, String, JSON, Math, Error,
+            Promise, encodeURIComponent, AbortController: FakeAbortController, EventSource: FakeEventSource,
+            setTimeout: () => 1, clearTimeout: () => {}, setInterval: () => 1, clearInterval: () => {},
+            navigator: {},
+            document: {
+              hidden: false, documentElement: { scrollHeight: 100, scrollTop: 0 },
+              getElementById(id) { return elements[id] || null; },
+              createElement(tag) { return makeEl(tag); },
+              addEventListener() {},
+            },
+            fetch(url, opts) { fetchCalls.push({ url, opts }); return setup.fetch(url, opts); },
+            BrainViewerSegmenter: { segmentBrainOutput: (c) => [{ type: "markdown", raw: c }] },
+            BrainViewerMarkdown: { renderSafeMarkdown: (c) => c, sanitizeHtmlAllowlist: (c) => c },
+          };
+          sandbox.window = sandbox;
+          sandbox.globalThis = sandbox;
+          sandbox.innerHeight = 800;
+          sandbox.scrollTo = () => {};
+          sandbox.addEventListener = (ev, fn) => { (winListeners[ev] = winListeners[ev] || []).push(fn); };
+          sandbox.localStorage = {
+            getItem(k) { return Object.prototype.hasOwnProperty.call(storage, k) ? storage[k] : null; },
+            setItem(k, v) { storage[k] = String(v); },
+          };
+          Object.defineProperty(sandbox, "location", {
+            get() { const u = new URL(historyStack[historyIdx].url); return { href: u.toString(), search: u.search }; },
+          });
+          sandbox.history = {
+            pushState(state, _, url) { historyStack.splice(historyIdx + 1); historyStack.push({ state, url }); historyIdx = historyStack.length - 1; },
+            replaceState(state, _, url) { historyStack[historyIdx] = { state, url }; },
+          };
+          vm.runInNewContext(fs.readFileSync(process.argv[1], "utf8"), sandbox);
+          return { elements, esInstances, fetchCalls, winListeners, setHistoryIdx: (i) => { historyIdx = i; } };
+        }
+
+        async function flush() {
+          for (let i = 0; i < 30; i++) await new Promise(r => setImmediate(r));
+        }
+
+        (async () => {
+          // 1) Initial load picks first available project when URL/storage are empty.
+          const a = boot({
+            initialUrl: "http://127.0.0.1:8110/",
+            fetch(url) {
+              if (url === "/api/auth/me") return Promise.resolve({ status: 200, ok: true, json: () => Promise.resolve({ csrf_token: "t" }) });
+              if (url === "/api/projects") return Promise.resolve({ status: 200, ok: true, json: () => Promise.resolve({ projects: [{ project: "alpha", latest_event_seq: 3 }] }) });
+              return Promise.resolve({ status: 200, ok: true, json: () => Promise.resolve({ messages: [], latest_seq: 3, latest_event_seq: 3 }) });
+            },
+          });
+          await flush();
+          const fA = a.fetchCalls.find(c => c.url.startsWith("/api/messages"));
+          if (!fA || !fA.url.includes("project=alpha")) { console.error("expected alpha initial load", fA); process.exit(2); }
+          if (!a.esInstances[0] || !a.esInstances[0].url.includes("project=alpha")) { console.error("expected alpha SSE"); process.exit(3); }
+
+          // 2) Switch resets source-filters, Back returns to default, stale onerror does not kill new SSE, logout hides nav.
+          const b = boot({
+            initialUrl: "http://127.0.0.1:8110/",
+            fetch(url) {
+              if (url === "/api/auth/me") return Promise.resolve({ status: 200, ok: true, json: () => Promise.resolve({ csrf_token: "t" }) });
+              if (url === "/api/projects") return Promise.resolve({ status: 200, ok: true, json: () => Promise.resolve({ projects: [{ project: "default", latest_event_seq: 2 }, { project: "beta", latest_event_seq: 1 }] }) });
+              if (url.includes("project=default")) return Promise.resolve({ status: 200, ok: true, json: () => Promise.resolve({ messages: [
+                { message_id: "m1", created_seq: 1, event_seq: 1, source: "agy-brain", title: "T1", content: "d1", status: "done", project: "default" },
+                { message_id: "m2", created_seq: 2, event_seq: 2, source: "grok-brain", title: "T2", content: "d2", status: "done", project: "default" },
+              ], latest_seq: 2, latest_event_seq: 2 }) });
+              if (url.includes("project=beta")) return Promise.resolve({ status: 200, ok: true, json: () => Promise.resolve({ messages: [], latest_seq: 2, latest_event_seq: 2 }) });
+              if (url === "/api/auth/logout") return Promise.resolve({ status: 200, ok: true, json: () => Promise.resolve({ ok: true }) });
+            },
+          });
+          await flush();
+          if (b.elements["source-filters"].hidden) { console.error("expected 2 sources visible"); process.exit(4); }
+          const oldEs = b.esInstances[0];
+          b.elements["project-nav"].children.find(btn => btn.dataset.project === "beta").click();
+          await flush();
+          if (!b.elements["source-filters"].hidden) { console.error("source-filters leaked on switch"); process.exit(5); }
+          const newEs = b.esInstances[1];
+          oldEs.emit("error", {});
+          if (newEs.closed) { console.error("stale EventSource.onerror killed new EventSource"); process.exit(6); }
+          b.setHistoryIdx(0);
+          (b.winListeners.popstate || []).forEach(fn => fn());
+          await flush();
+          const lastFetch = b.fetchCalls.filter(c => c.url.startsWith("/api/messages")).pop();
+          if (!lastFetch.url.includes("project=default")) { console.error("popstate did not return to default", lastFetch); process.exit(7); }
+          b.elements["btn-logout"].click();
+          await flush();
+          if (!b.elements["project-nav"].hidden || b.elements["project-nav"].children.length !== 0) { console.error("logout leaked project-nav"); process.exit(8); }
+          if (!b.elements["source-filters"].hidden || b.elements["feed"].children.length !== 0) { console.error("logout leaked feed/sources"); process.exit(9); }
+
+          // 3) Unknown project URL stays isolated and shows zero cards from other projects.
+          const c = boot({
+            initialUrl: "http://127.0.0.1:8110/?project=ghost",
+            fetch(url) {
+              if (url === "/api/auth/me") return Promise.resolve({ status: 200, ok: true, json: () => Promise.resolve({ csrf_token: "t" }) });
+              if (url === "/api/projects") return Promise.resolve({ status: 200, ok: true, json: () => Promise.resolve({ projects: [{ project: "alpha", latest_event_seq: 5 }] }) });
+              return Promise.resolve({ status: 200, ok: true, json: () => Promise.resolve({ messages: [], latest_seq: 5, latest_event_seq: 5 }) });
+            },
+          });
+          await flush();
+          const fC = c.fetchCalls.find(x => x.url.startsWith("/api/messages"));
+          if (!fC || !fC.url.includes("project=ghost") || c.elements["feed"].children.length !== 0) { console.error("ghost isolation failed", fC); process.exit(10); }
+        })().catch(err => { console.error(err); process.exit(99); });
+        """
+    )
+    proc = subprocess.run(
+        ["node", "-e", script, str(STATIC / "viewer.js")],
+        capture_output=True,
+        text=True,
+        timeout=60,
+    )
+    assert proc.returncode == 0, proc.stderr + proc.stdout
```
<!-- END_GIT_DIFF -->

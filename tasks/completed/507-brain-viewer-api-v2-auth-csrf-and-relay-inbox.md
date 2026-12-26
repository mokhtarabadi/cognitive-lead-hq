# Task 507: Brain viewer API v2 auth, CSRF, and relay inbox

**File:** `tasks/qa/507-brain-viewer-api-v2-auth-csrf-and-relay-inbox.md`
**Source:** manager
**Type:** feature
**Status:** in-progress
**Submitted:** 2026-12-26T18:56:10Z
**Started:** 2026-12-26T18:43:28Z
**Estimate:** 4h
**Deadline:** 2026-12-28

## Goal

Harden Brain ACP Chat with API v2 loopback Bearer tokens, same-origin CSRF, 1-to-1 project binding, provenance-locked relay inbox export, and a `?v=18` Project & Relay strip.

## Manager's Notes

- **Brainstorm:** required — 7-seat session selected **Option O1** (loopback Bearer + cookie CSRF, SQLite schema v2, pure `gate_classifier.py`/`relay.py`, provenance-locked `tasks/.relay/inbox` export, and a compact Project & Relay strip).
- **Deciding tradeoffs:**
  - `T1`: Loopback-only Bearer tokens over exposing token auth through tunnels or forwarded headers.
  - `T2`: Same-origin CSRF plus `X-Requested-With: brain-viewer` on cookie token/relay mutations, keeping existing cookie login.
  - `T3`: 1-to-1 active `project_root` binding with worktree-safe canonicalization and explicit `force_rebind`.
  - `T4`: Provenance gate requiring Manager plan/closure literals before implementation/closure XML export; discovery and hotfix stay ungated.
  - `T5`: Inbox-file delivery under `tasks/.relay/inbox` with symlink refusal and atomic `0600` writes; tmux driver metadata is stored but inbox is the default port.
- **Rejected options:** `O2` (auto-execute Hands XML from the chat UI) and `O3` (cookie-only auth without CSRF or loopback Bearer).
- **Stack-skill skip note (Binding Fallback Rule):** Root `/home/mohammad/cognitive-lead-hq`; markers scanned: `pyproject.toml`, `package.json`, `brain-viewer/server.py`; matched exact stack skill: none (`brain-viewer` uses Starlette + vanilla JS). Loaded `python-fastapi` for Python typing, SOLID, and API boundary discipline only.
- **Scope exclusions:** Do not touch `mcp-brain-bridge/`, `scripts/web-shell-proxy.py`, `tools/prompt-composer/`, `system-prompt*.md`, `agents/`, or `brain-viewer/static/sw.js`.

## Local TODOs

- [x] Phase 1: Task file setup, `DESIGN.md` 4-state matrix, `gate_classifier.py`, and `relay.py`.
- [x] Phase 2: Loopback Bearer/CSRF helpers and SQLite schema v2.
- [x] Phase 3: API v2 wiring, `--create-token` CLI, and `?v=18` relay strip.
- [x] Phase 4: 4-category tests, living docs, and `CHANGELOG.md`.
- [x] Lint the task file and QA-transition.
- [x] QA Round 1 hotfix (F1-F5, M1)

## Phase 1: Task File Setup, DESIGN.md Update & Pure Relay/Gate Modules

### Local TODOs

- [x] Create, schedule, and claim this task; ignore `tasks/.relay/`.
- [x] Update `DESIGN.md` 4-State UI Matrix for the Project & Relay strip and Send to Hands action.
- [x] Create pure stdlib `brain-viewer/gate_classifier.py`.
- [x] Create `brain-viewer/relay.py` with project validation, provenance gates, and `HandsDeliveryPort`.

## Phase 2: Auth/CSRF Hardening & SQLite Store v2

### Local TODOs

- [x] Extend `brain-viewer/auth.py` with loopback Bearer and same-origin CSRF helpers.
- [x] Extend `brain-viewer/store.py` with idempotent schema v2 and CRUD.

## Phase 3: `brain-viewer/server.py` API v2, CLI Bootstrap & Static UI `?v=18`

### Local TODOs

- [x] Wire API v2, auth/CSRF, and provenance-locked relay in `brain-viewer/server.py`.
- [x] Upgrade `brain-viewer/static/{index.html,viewer.css,viewer.js}` to `?v=18`.

## Phase 4: 4-Category TDD Tests, Living Folder Docs & Verification

### Local TODOs

- [x] Write 4-category TDD tests in `tests/test_brain_viewer.py` and bump `?v=17` assertions to `?v=18`.
- [x] Update living folder docs, `docs/brain-viewer.md`, and `CHANGELOG.md`.
- [x] Run the verification commands, lint the task file, and QA-transition.

## Acceptance Criteria

- [x] `DESIGN.md` defines the 4-state matrix for `#relay-status-bar`/`#relay-popover` and `.btn-relay-export`.
- [x] `gate_classifier.py` extracts Hands XML with CommonMark fences, guards approval literals, and classifies assistant messages.
- [x] `relay.py` validates project roots, Hands targets, provenance, and writes symlink-safe inbox files.
- [x] Cookie auth gains same-origin CSRF; loopback Bearer tokens require scopes and reject forwarded requests.
- [x] Store schema v2 persists project binding, sender/gate metadata, API tokens, relay turns, and handoffs with 1-to-1 active `project_root`.
- [x] API v2 routes, `--create-token` CLI bootstrap, and `?v=18` relay strip/export UI are wired.
- [x] 4-category tests, unfiltered suites, docs sync, and living docs all pass.

## Verification Evidence

- **Test command:** rtk test uv run --offline --project mcp-brain-bridge --with pytest python -m pytest tests/test_brain_viewer.py -q
- **Expected result:** All unfiltered suites, syntax checks, and `scripts/check_docs_sync.py` exit `0`.
- **Actual result:** QA Round 1 hotfix suites: brain-viewer `45 passed, 1 warning`. Web-shell `127 passed`. MCP servers `100 passed, 22 warnings`. `python3 -m py_compile` and `node --check brain-viewer/static/viewer.js` succeeded. `python3 scripts/check_docs_sync.py` printed `docs-sync: OK`. `git diff --cached --name-only` listed only Task 507 files.
- **Exit code:** `0`

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

| Exact command | Expected result | Exit code |
| --- | --- | --- |
| `python3 -m py_compile brain-viewer/gate_classifier.py brain-viewer/relay.py brain-viewer/auth.py brain-viewer/store.py brain-viewer/server.py` | no output | `0` |
| `node --check brain-viewer/static/viewer.js` | no syntax error | `0` |
| `rtk test uv run --offline --project mcp-brain-bridge --with pytest python -m pytest tests/test_brain_viewer.py -q` | `45 passed, 1 warning` | `0` |
| `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_web_shell.py -q` | `127 passed` | `0` |
| `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_mcp_servers.py -q` | `100 passed, 22 warnings` | `0` |
| `python3 scripts/check_docs_sync.py` | `docs-sync: OK` | `0` |
| `git diff --cached --name-only` | only Task 507 files | `0` |

TDD RED (original implementation): first full-suite RTK run failed (`4 failed / 41 passed`). Failures were legacy schema unique-index creation before `project_root` existed, forwarded Bearer GET `/api/sessions` returning `401` instead of `403`, closure export scanning approval after the target XML, and Node sandbox / CSS selector gaps. After those fixes, a raw diagnostic rerun passed `45`, then the RTK-prefixed suite above passed.

TDD RED (QA Round 1): targeted RTK run of the four Task 507 tests failed (`4 failed / 41 deselected`). Raw diagnostic confirmed F1 port-mismatch login returned `200` instead of `403`, slug-only PATCH returned `200` instead of `400`, second closure export returned `200` instead of `409`, and the Node relay oracle failed before the F5 session-switch and token-wipe assertions. After F1–F5, the same targeted RTK run passed `4`, then the full unfiltered suites above passed.

Strict Tooling Gate skip: root `/home/mohammad/cognitive-lead-hq`; markers scanned `pyproject.toml`, `package.json`, `brain-viewer/server.py`; matched exact stack skill none (`brain-viewer` uses Starlette + vanilla JS). Loaded `python-fastapi` for discipline only. Gate used the XML bash-phase suites plus syntax and docs-sync checks.

Live browser QA skip: `127.0.0.1:8110` is the deployed unit and was not restarted onto this worktree, so a live snapshot would not exercise `?v=18`. UI coverage is the Node VM tests plus `node --check`.

## Definition of Done

The task is NOT done unless ALL of the following are true:

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** CSRF or Bearer regressions lock out the existing cookie chat, a project-root bind writes outside the worktree, or an unapproved implementation XML is exported.
- **Rollback plan:** Revert the listed brain-viewer, static, docs, test, `.gitignore`, `DESIGN.md`, and `CHANGELOG.md` files and restore `?v=17`.

## Execution Log & Reasoning

Manual courier mode is active. No `brain_turn` call was made.

- Assumption A1: when an assistant message contains more than one Hands XML block, the first complete block decides classification.
- Assumption A2: only the exact path `/tmp` is a forbidden project root; descendants remain bindable.
- Assumption A3: existing TestClient cookie POSTs omit `Origin`, so CSRF stays compatible unless Origin, Sec-Fetch-Site, or the explicit `X-Requested-With` header is required.
- Assumption A4: Planner `schedule_tasks` live schema uses `assignments=`, not `schedule=`. Used the estimate and deadline already recorded in the headers.
- Assumption A5: `claim_next` previously left `**File:**` on the backlog path; the header was corrected to the in-progress path.
- Assumption A6: TDD required the M1 oracles before the F1–F5 code edits, even though the hotfix XML listed tests last.
- Assumption A7: the first successful closure export still needs a fresh `PO_REVIEW_PENDING` and Manager approval after an earlier unexported closure XML, because F2 treats every preceding implementation or closure assistant turn as a boundary.
- Assumption A8: CLI `--create-token` ran under the pytest interpreter so the Starlette/ACP environment matched the suite; the XML `python3` form would miss that venv.
- Assumption A9: Node notification oracles set `document.hidden` because alerts default to unfocused-only; EventSource listeners are captured per instance so session reloads do not double-fire.

Phase 1 added gitignore `tasks/.relay/`, DESIGN 4-state rows, pure `gate_classifier.py` (CommonMark fences, ADR-008 early-close scan, truncated XML diagnostics, English approval literals), and `relay.py` (root validation, slug, Hands target, provenance, symlink-safe inbox delivery).

Phase 2 kept existing `auth.py` symbols and added Bearer mint/extract, loopback-direct checks, and same-origin CSRF. `store.py` gained additive schema v2. The active `project_root` unique index is created in `_migrate_schema()` after ALTER TABLE so legacy databases still migrate.

Phase 3 wired API v2, cookie CSRF, loopback Bearer scopes, project binding, classified turns, SSE `relay_gate`, inbox export/ack, and `--create-token`. Remaining GET routes moved from `_current_user` to `_require_auth` so forwarded Bearer requests return `403` instead of collapsing to `401`. Static assets bumped to `?v=18` with the relay strip, settings popover, and Send to Hands export. Logout wipes a newly minted token.

Phase 4 added five 4-category tests and bumped `?v=18` assertions. Living docs, ADR-020, operator guide, and CHANGELOG were updated. Scope exclusions stayed untouched: `mcp-brain-bridge/`, `scripts/web-shell-proxy.py`, `tools/prompt-composer/`, `system-prompt*.md`, `agents/`, and `brain-viewer/static/sw.js`.

QA Round 1 hotfix stayed on the existing QA task. F1 compares a Host header without a port against the Origin scheme default. F2 scopes closure provenance to messages after the latest preceding implementation or closure XML and exports `validate_project_slug`. F3 skips active-root uniqueness while a session is archived. F4 validates slug-only PATCH, lets expired-cookie logout return `200` after CSRF, records cancelled turns, includes `turn_id` on `turn_error`, and hydrates `GET /api/sessions/{id}` with `active_gate`. F5 wipes the minted token on every relay popover close and scopes the gate pill to the selected session. M1 extended the four Task 507 tests with deterministic oracles. ADR-020, `docs/brain-viewer.md`, and CHANGELOG were updated only where the previous sentences conflicted with those contracts.

Handoff block:
- Lane: qa
- Files-Touched: `CHANGELOG.md`, `brain-viewer/{auth.py,relay.py,store.py,server.py,static/viewer.js,DECISIONS.md}`, `docs/brain-viewer.md`, `tests/test_brain_viewer.py`
- Last-Verification: RTK brain-viewer `45 passed`, web-shell `127 passed`, mcp-servers `100 passed`, docs-sync OK
- Open-Blockers: none
- Next-Action: lint_task_file then stage_and_inject_diff

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/.gitignore b/.gitignore
index bfc513a..42a217c 100644
--- a/.gitignore
+++ b/.gitignore
@@ -53,6 +53,9 @@ downloads/
 # Tracked task transcripts (runtime audit trail for Brain sessions)
 tasks/.sessions/

+# Runtime relay inbox XML handoffs (never tracked)
+tasks/.relay/
+
 # Python/pytest runtime caches (never committed)
 .pytest_cache/
 .ruff_cache/
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 329e8de..ae67230 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Task 507 — Brain viewer API v2 auth, CSRF, and relay inbox (2026-12-26):** hardened Brain ACP Chat with same-origin cookie CSRF, loopback-only Bearer tokens (`bv_tok_`, scopes `read`/`chat`/`relay`), `--create-token` CLI bootstrap, schema v2 SQLite binding (`project_root` 1-to-1, `sender`/`gate_state`/`xml_count`, `api_tokens`, `relay_turns`, `relay_handoffs`), pure stdlib `gate_classifier.py` plus provenance-locked `relay.py` inbox export under gitignored `tasks/.relay/inbox`, API v2 routes (`/api/tokens`, `/api/projects`, `/api/projects/resolve`, turn/message inspect, `/relay`, `/relay/export`, `/relay/ack`), and a `?v=18` Project & Relay strip with `.btn-relay-export`. Implementation export requires Manager `approved`. Closure export requires `PO_REVIEW_PENDING` then Manager `Approved for closure` or `Close task`. Updated `DESIGN.md` 4-State UI Matrix, `brain-viewer/{README,DECISIONS}.md` (`ADR-020`), and `docs/brain-viewer.md`.
+
 - **Task 506 — Icon-first buttons and Chrome-installable PWA (2026-12-25):** updated `DESIGN.md` with `bootstrap-icons@1.11.3` pinned CDN CSS + verified SHA-384 SRI, `.btn-icon-only`/`.clws-icon-btn` accessibility contracts, Graphite Desk app icons, and 4-State UI Matrix. Added pure-stdlib `brain-viewer/pwa_icons.py` and public `GET`-only `/manifest.webmanifest`, `/icon.svg`, `/apple-touch-icon.png`, `/icon-192.png`, `/icon-512.png`, `/icon-maskable-512.png` routes on both `brain-viewer/server.py` (with `manifest-src 'self'` and `cdn.jsdelivr.net` in `font-src`, `?v=17`) and `scripts/web-shell-proxy.py` (keeping `/`, `/sw.js`, `/ws`, `/token`, `/api/tmux/*` Basic-Auth-locked `401`). Upgraded `scripts/web-shell.sh` (`SIDEBAR=1` HTTP manifest / `SIDEBAR=0` upgraded `192`/`512`/`maskable` `data:` fallback + `bootstrap-icons@1.11.3` SRI), converted chrome buttons across both apps to `bi-*` + `.sr-only`/`.clws-sr-only` icon controls, and wired `#btn-install-app` / `#web-shell-install-app` (`beforeinstallprompt` / `appinstalled`). Zero offline caching added to `sw.js`, zero vendored third-party assets.

 - **Task 505 — Unified typography, Brain Chat multi-voice drafts, and Web Shell auto-reconnect (2026-12-25):** updated `DESIGN.md` with the unified type scale (`15.5px` body, `12.5px` label floor, `14px` mono), mobile terminal defaults (`14px`/`15px`), `clws_font_size_v1` zoom, and 4-State UI contracts. Brain ACP Chat (`?v=16`) adds persisted `A-`/`100%`/`A+` zoom (`bv_font_scale_v1`), `#bv-a11y-status` live announcements, multi-voice recording up to 4 clips (shared cap with image attachments), hybrid `#voice-tray` / `#voice-clips-list` preserving all legacy IDs, client-local `blob:` Download (`brain-voice-YYYYMMDD-HHMMSS-N.<ext>`), and per-session `Map` + fail-soft `IndexedDB` (`bv_voice_drafts_v1`) draft persistence with `sessionSwitchGen` / `sentClipIds` race guards. Web Shell adds `scripts/web-shell-reconnect.js` (two-tier `/token` + synthetic `Enter` + `3-per-60s` bounded reload guard, standalone `#web-shell-reconnect-banner`, sidebar sync), upgrades mobile defaults to `14px`/`15px` while keeping desktop `16px`, adds `clws_font_size_v1` (`10..28`) zoom controls, and unifies `sidebar`/`filelinks`/`notify` chrome typography.
diff --git a/DESIGN.md b/DESIGN.md
index f7372c9..42eaef0 100644
--- a/DESIGN.md
+++ b/DESIGN.md
@@ -179,6 +179,8 @@ Both the **Multi-Voice Composer Tray** (`brain-viewer`) and the **Web Shell Reco
 | **Web Shell Reconnect Banner** (`#web-shell-reconnect-banner`) | Hidden while WebSocket is `OPEN` and steady (`#web-shell-conn-dot` `--gd-success`). | `reconnecting` / `offline`: floating pill (`--gd-raised`, `--gd-warning` border) with attempt/countdown text, `Retry now`, and `Reload`. | `auth_required` / `failed`: `--gd-danger` border with clear action copy (`Reload` or `Retry now` + `Reload`). | Transient `Reconnected` notice (`--gd-success` border, auto-hides after `2s`) while syncing sidebar dot and tmux tree. |
 | **Icon Toolbars** (`.btn-icon-only`, `.clws-icon-btn`) | Hairline `--gd-border`, `--gd-muted`/`--gd-text` glyph, `aria-label` + `title` + `.sr-only` text. | Pressed/active (`aria-pressed="true"` / `.is-active`): `--gd-accent` border/text; recording mic uses `--gd-danger`. | Disabled/unavailable: `opacity: 0.45`, `cursor: not-allowed`; copy error swaps icon to `bi-exclamation-triangle`. | Transient confirmation swaps glyph (`bi-check2` / `bi-clipboard-check`) without shifting button width. |
 | **Install App Button** (`#btn-install-app`, `#web-shell-install-app`) | Hidden when already `display-mode: standalone` or before `beforeinstallprompt` fires. | Prompt in flight: button disabled (single-flight re-entrancy guard) while awaiting `userChoice`. | Dismissed or unavailable: button hides cleanly with zero thrown errors. | `accepted` / `appinstalled`: button hides and announces installation via polite live region. |
+| **Project & Relay Strip** (`#relay-status-bar`, `#relay-popover`) | `--gd-surface` pill (`Manual · Unbound`) + compact `.btn-icon-only` `bi-link-45deg` bind trigger (`32x32px` desktop / `44x44px` coarse touch). | `--gd-info` / `--gd-accent` pill (`<project_slug> · <mode>`) while a turn or export runs. | `--gd-danger` border/text naming invalid project root, binding conflict (`409`), or blocked gate while preserving manual XML copy. | `--gd-warning` gate highlight (`Plan ready`, `Clarification needed`, `PO closure pending`) paired with a gate-specific polite live announcement and browser notification. |
+| **Send to Hands Action** (`.btn-relay-export` on XML cards) | Shown on assistant cards with `xml_count > 0` in bound sessions (`bi-send-arrow-up` + `.sr-only` `"Send to Hands"`). | Disabled with `aria-busy="true"` while `POST /api/sessions/{id}/relay/export` runs. | `--gd-danger` inline status showing exact `409`/`403` gate or path reason; XML copy stays active. | Swaps icon to `bi-check2` (`Exported`) and copies the 1-line `tasks/.relay/inbox/<id>.xml` trigger pointer to clipboard. |

 ### Graphite Desk App Icons & Dual Installable PWA

diff --git a/brain-viewer/DECISIONS.md b/brain-viewer/DECISIONS.md
index 654ae33..3c3fa72 100644
--- a/brain-viewer/DECISIONS.md
+++ b/brain-viewer/DECISIONS.md
@@ -1,5 +1,12 @@
 # Decisions: mcp-brain-viewer

+## [2026-12-26] ADR-020: API v2 Loopback Bearer Auth, Cookie CSRF, Worktree-Safe Project Binding, and Provenance-Locked Relay Inbox
+
+- **Context:** Brain ACP Chat cookie sessions lacked same-origin CSRF on mutations, had no scoped machine credentials for loopback Hands clients, could bind more than one live chat to the same worktree, and required operators to copy Hands XML by hand. Exporting implementation or closure XML without the exact Manager approval literals would skip the existing plan and closure gates.
+- **Decision:** Adopt Option O1. Keep cookie login and add loopback-only Bearer tokens (`bv_tok_`, scopes `read`/`chat`/`relay`) that fail closed on forwarded proxy headers. Enforce same-origin CSRF on cookie-authenticated `POST`/`PATCH`/`DELETE`, and require `X-Requested-With: brain-viewer` on `/api/tokens*` and `/api/sessions/{id}/relay/*`. Persist schema v2 (`project_root`, `project_slug`, `relay_mode`, `hands_target_json`, message `sender`/`gate_state`/`xml_count`, `api_tokens`, `relay_turns`, `relay_handoffs`) with a partial unique index so one active session owns one canonical `project_root` unless `force_rebind` is explicit. Classify assistant turns in pure stdlib `gate_classifier.py` and export only through `relay.py` `InboxFileDelivery` into gitignored `tasks/.relay/inbox`. Discovery and hotfix XML stay ungated. Implementation export requires a preceding Manager `approved` turn. Closure export requires earlier `PO_REVIEW_PENDING` plus a subsequent Manager `Approved for closure` or `Close task` turn, both strictly before the exported XML. Ship a compact `?v=18` Project & Relay strip and `.btn-relay-export` Send to Hands action. Rejected auto-executing Hands XML from the chat UI and cookie-only auth without CSRF.
+- **Consequences:** Loopback CLIs can call API v2 with scoped Bearer tokens. Browser sessions keep cookie auth with CSRF. Hands XML leaves the chat as a one-line inbox trigger rather than an in-process execution. Unapproved implementation or closure XML returns `409`. Token listing never exposes hashes. Logout wipes a newly minted token from the popover.
+- **Rollback:** Revert `brain-viewer/{auth.py,store.py,server.py,gate_classifier.py,relay.py,static/index.html,static/viewer.css,static/viewer.js,README.md}`, `docs/brain-viewer.md`, `DESIGN.md`, `.gitignore`, and restore `?v=17`. Drop or ignore the new SQLite tables and columns; existing cookie sessions remain readable because schema v2 migrations are additive.
+
 ## [2026-12-21] ADR-007: Grok brain drops Hands MCP by profile cwd

 - **Context:** Antigravity `cognitive-brain` sets `inheritMcp: false`. Grok's `tools: []` leaves built-in tools in the model catalog, and `~/.grok/config.toml` MCP servers still attach on `grok agent stdio`. The viewer already passes `mcp_servers=[]`, which does not remove those user servers.
diff --git a/brain-viewer/README.md b/brain-viewer/README.md
index cde4263..eb0cd02 100644
--- a/brain-viewer/README.md
+++ b/brain-viewer/README.md
@@ -4,19 +4,22 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero

 ## Files

-- `server.py` — Authenticated Starlette HTTP + SSE server on `127.0.0.1:8110`: PBKDF2 login against `planner-users.json`, WAL-safe `_default_db_path()` (`BRAIN_VIEWER_DB_PATH` -> `~/.local/state/brain-viewer/acp-chat.sqlite` -> legacy `~/.local/state/mcp-brain-viewer/acp-chat.sqlite` fallback), `/api/harnesses`, `/api/sessions` CRUD + `PATCH /api/sessions/{id}` (rename/pin/archive) + `GET /api/sessions/{id}` (default `20` latest messages with `has_more`/`oldest_seq`/`total_messages` + optional `limit`/`before_seq`/`after_seq`) + `GET /api/sessions/{id}/messages` cursor pagination + `commands` surfacing, async `202 Accepted` `/api/sessions/{id}/prompt` (with `409` overlap guard, strict `_validate_attachments` using `normalize_media_mime` for codec-parameterized audio MIME types + base64 + server-byte validation + `transcode` bool flag, capability fast-fail before transcoding/persistence, pre-persist FFmpeg audio normalization via `audio.py`, slash-command auto-title guard, and `in_flight`/`pending` snapshot including `status`), `/api/sessions/{id}/config`, `/api/sessions/{id}/cancel`, and `/api/events` SSE (`retry: 2000`, `10s` ping heartbeat, immediate `commands` replay, 50ms `chunk`/`thought` burst coalescing up to `4096` chars with strict non-chunk ordering, single `_current_user` check per yielded frame, `status`, `commands`, `chunk`, `thought`, `config`, `done`, `turn_error`). Pure-ASGI security headers (`script-src 'self' https://cdn.jsdelivr.net`, `style-src 'self' 'unsafe-inline' https://fonts.googleapis.com`, `font-src 'self' data: https://fonts.gstatic.com`, `media-src 'self' blob:`, `worker-src 'self'`, HSTS on effective HTTPS); zero-cache `GET /sw.js` with `Service-Worker-Allowed: /`; `Cache-Control: no-store` on HTML/static assets; loopback bind guard in `main()`.
+- `server.py` — Authenticated Starlette HTTP + SSE server on `127.0.0.1:8110`: PBKDF2 login against `planner-users.json`, WAL-safe `_default_db_path()` (`BRAIN_VIEWER_DB_PATH` -> `~/.local/state/brain-viewer/acp-chat.sqlite` -> legacy `~/.local/state/mcp-brain-viewer/acp-chat.sqlite` fallback), `/api/harnesses`, `/api/sessions` CRUD + `PATCH /api/sessions/{id}` (rename/pin/archive plus `project_root` / `project_slug` / `relay_mode` / `hands_target` / `force_rebind` binding) + `GET /api/sessions/{id}` (default `20` latest messages with `has_more`/`oldest_seq`/`total_messages` + optional `limit`/`before_seq`/`after_seq`) + `GET /api/sessions/{id}/messages` cursor pagination + `commands` surfacing, async `202 Accepted` `/api/sessions/{id}/prompt` (returns `turn_id`, persists `sender`/`gate_state`/`xml_count`, with `409` overlap guard, strict `_validate_attachments` using `normalize_media_mime` for codec-parameterized audio MIME types + base64 + server-byte validation + `transcode` bool flag, capability fast-fail before transcoding/persistence, pre-persist FFmpeg audio normalization via `audio.py`, slash-command auto-title guard, and `in_flight`/`pending` snapshot including `status`), `/api/sessions/{id}/config`, `/api/sessions/{id}/cancel`, and `/api/events` SSE (`retry: 2000`, `10s` ping heartbeat, immediate `commands` replay, 50ms `chunk`/`thought` burst coalescing up to `4096` chars with strict non-chunk ordering, per-frame `_require_auth` check (cookie or loopback Bearer with `read` scope), `status`, `commands`, `chunk`, `thought`, `config`, `done`, `turn_error`, `relay_gate`). API v2 adds cookie-only `/api/tokens` (`GET`/`POST`/`DELETE`, `X-Requested-With: brain-viewer`), `GET /api/projects`, `GET /api/projects/resolve`, `GET /api/sessions/{id}/turns/{turn_id}`, `GET /api/sessions/{id}/messages/{message_id}`, `GET /api/sessions/{id}/relay`, `POST /api/sessions/{id}/relay/export`, and `POST /api/sessions/{id}/relay/ack`. Cookie-authenticated `POST`/`PATCH`/`DELETE` routes enforce same-origin CSRF (`Origin`/`Sec-Fetch-Site`); token and relay mutations also require `X-Requested-With: brain-viewer`. Bearer tokens are loopback-direct only and reject forwarded proxy headers with `403`. CLI `--create-token <label>` mints a `bv_tok_` token (`--token-scopes`, `--token-user`, `--out-file`) and exits without starting Uvicorn. Pure-ASGI security headers (`script-src 'self' https://cdn.jsdelivr.net`, `style-src 'self' 'unsafe-inline' https://fonts.googleapis.com`, `font-src 'self' data: https://fonts.gstatic.com`, `media-src 'self' blob:`, `worker-src 'self'`, HSTS on effective HTTPS); zero-cache `GET /sw.js` with `Service-Worker-Allowed: /`; `Cache-Control: no-store` on HTML/static assets; loopback bind guard in `main()`.
 - `audio.py` — Bounded async FFmpeg audio normalization (`AudioTranscoder`, `AudioTranscodeError`, `normalize_media_mime`, `detect_audio_demuxer`, `resolve_ffmpeg_bin`): converts browser `MediaRecorder` captures (`audio/webm;codecs=opus`, `audio/ogg;codecs=opus`, `audio/mp4`) and non-canonical audio containers into canonical `audio/wav` (24 kHz mono PCM16, or `BRAIN_VIEWER_AUDIO_FORMAT=mp3` for 192 kbps MP3) with fixed argv (no `shell=True`), `-protocol_whitelist file` + magic-byte demuxer allowlisting before `-i`, `-map 0:a:0 -vn -sn -dn -t 200` anti-bomb cap, `15s` timeout + SIGKILL, bounded `asyncio.Semaphore(2)`, `10 MiB` / `10.5 MB` size bounds, private `TemporaryDirectory` cleanup, and canonical pass-through when `transcode=False`.
 - `acp_bridge.py` — Official `agent-client-protocol` stdio client (`AcpBridgeManager`, `BrainAcpClient`) that fails closed when `opencode`, `gemini`, or `grok` zero-tool profiles are missing, uses `session_cwd_builder` so the Grok session cwd is `brain-profile` and sets `GROK_CURSOR_MCPS_ENABLED`, `GROK_CURSOR_RULES_ENABLED`, `GROK_CURSOR_SKILLS_ENABLED`, and `GROK_CURSOR_AGENTS_ENABLED` to `0`, denies all tool/permission/file/terminal requests, passes `mcp_servers=[]`, re-applies per-session `selected_config` (`model`, `thought_level`, etc.) on reopen, injects `ACP_CHAT_OPENUI_PREFERENCE` on the first non-slash turn and compact `ACP_CHAT_OPENUI_REMINDER` on follow-ups (bypassed on `/` slash commands), captures `AvailableCommandsUpdate` slash commands, `prompt_capabilities` (`image`, `audio`, including non-Pydantic fallback), and real `agent_info` / `UsageUpdate` / `PromptResponse.usage` / `CurrentModeUpdate` telemetry (`meta`), dispatches `acp.image_block`/`acp.audio_block` when advertised, recovers dead subprocesses, suppresses `session/load` replay and Strategy C preparatory ACK chunks (`suppress_turn`), forwards `AgentMessageChunk`, `AgentThoughtChunk`, `ConfigOptionUpdate`, `commands`, `meta`, and `status` progress events, attaches `>= 4 KB` pastes as ACP `resource` blocks, splits `> 64 KiB` pastes via `_chunk_utf8_text`, and packs `> 128 KiB` payloads across preparatory Strategy C turns (`MAX_SINGLE_TURN_PASTE_BYTES`).
-- `store.py` — SQLite WAL store for `chat_sessions` (including `selected_config_json`, `meta_json`, `pinned`, `archived` with idempotent `_migrate_schema()`), `chat_messages` (with paste chip metadata and `list_messages_page` cursor pagination over `idx_chat_messages_session_seq`), and auth `sessions` (with read-only `get_session` opening a write transaction only when evicting an expired row).
+- `store.py` — SQLite WAL store for `chat_sessions` (including `selected_config_json`, `meta_json`, `pinned`, `archived`, schema-v2 `project_root` / `project_slug` / `relay_mode` / `hands_target_json`, and 1-to-1 active `project_root` via `idx_chat_sessions_active_project_root`, with idempotent `_migrate_schema()`), `chat_messages` (with paste chip metadata, `sender` / `gate_state` / `xml_count`, and `list_messages_page` cursor pagination over `idx_chat_messages_session_seq`), auth `sessions` (with read-only `get_session` opening a write transaction only when evicting an expired row), `api_tokens` (hashed Bearer tokens, scopes, throttled `last_used_at`, revoke), `relay_turns`, and `relay_handoffs`. Binding a second active session to the same `project_root` raises `ProjectBindingConflictError` unless `force_rebind=True`.
 - `hub.py` — In-memory async pub/sub fan-out to connected SSE clients scoped by `session_id`.
-- `auth.py` — PBKDF2-HMAC-SHA256 (`600_000` iterations) login aligned with `mcp-planner-server/manage_users.py`, `UserStore` with `(st_mtime_ns, st_ctime_ns, st_size, st_ino)` stat-keyed caching + `threading.Lock` for immediate revocation without re-parsing JSON on every SSE frame, and a sliding login rate limiter.
+- `auth.py` — PBKDF2-HMAC-SHA256 (`600_000` iterations) login aligned with `mcp-planner-server/manage_users.py`, `UserStore` with `(st_mtime_ns, st_ctime_ns, st_size, st_ino)` stat-keyed caching + `threading.Lock` for immediate revocation without re-parsing JSON on every SSE frame, a sliding login rate limiter, loopback Bearer helpers (`TOKEN_PREFIX` `bv_tok_`, `mint_api_token`, `extract_bearer_token`, `is_loopback_direct_request`), and same-origin CSRF helper `check_same_origin_request`.
+- `gate_classifier.py` — Pure stdlib CommonMark-aware Hands XML extractor (`hands_discovery_task`, `hands_implementation_task`, `hands_combined_task`), exact English approval-literal guards (`approved` for plans; `Approved for closure` / `Close task` for closure), and deterministic assistant-message gate classification.
+- `relay.py` — Stdlib project-root validation, worktree-safe slug derivation, Hands target validation, provenance gate for inbox export, `HandsDeliveryPort`, and symlink-safe `InboxFileDelivery` under `tasks/.relay/inbox` (`0600` files, `0700` dirs).
 - `clock.py` — Injectable UTC clock (`Clock`, `SystemClock`, `FixedClock`).
-- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `sw.js`, `?v=17`) Google Fonts v2 typography (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) plus pinned `bootstrap-icons@1.11.3` CDN CSS with SHA-384 SRI, icon-only chrome controls (`.btn-icon-only` + `.sr-only`), Chrome-installable PWA (`#btn-install-app`, `/manifest.webmanifest`, `pwa_icons.py` pure-stdlib `180`/`192`/`512`/`maskable-512` PNG + SVG icons), Dark/Light `--gd-sans` and `--gd-mono` token parity, persisted `A-`/`100%`/`A+` font zoom (`bv_font_scale_v1`, `[0.85, 1.35]`), `#bv-a11y-status` polite live region, `#acp-meta-bar` telemetry strip, Focus Mode (`#btn-focus-mode` + persisted `bv_focus_mode` collapsing sidebar, header, and meta bar), Browser Fullscreen (`#btn-fullscreen-toggle` with graceful CSS fallback when `requestFullscreen` is unavailable or denied), floating always-reachable `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`), `Alt+Shift+F` shortcut and prioritized `Escape` unwind (`#selection-comment-popover` -> `#notify-popover` -> `#phrases-menu` -> `#slash-menu` -> open row actions -> mobile drawer -> Focus Mode), `#btn-notify-settings` / `#notify-popover` turn alerts with explicit-click permission, privacy-safe `Reply ready` bodies unless preview is enabled, and a `(N) Brain ACP Chat` title badge cleared on focus, visibility, or logout, one-click `#btn-paste-clipboard` with `>= 4 KB` chip parity, and insert-only `#btn-quick-phrases` / `#phrases-menu` workflow phrases that never auto-send approval literals, inline selection commenting (`#selection-comment-popover`, `#review-comments-tray`, `bv_review_comments:<id>` `localStorage` queue, `Jump`/`Edit`/`Clear all`, structured `### Manager Inline Review Comments` with `> **MANAGER REVIEW:**` submission across Markdown, OpenUI, and Code fences), windowed message history (`MESSAGE_PAGE_SIZE = 20`, `#load-older-bar` scroll-anchored prepend on click or upward scroll `<= 80px`, `after_seq` delta reconciliation, `.msg-card` `content-visibility: auto`), lazy Mermaid rendering on `<details>` expand (`toggle`), O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI rendered once on `done`), `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl`, active voice capture/preview URLs and `bv_voice_drafts_v1` IndexedDB store, Focus Mode, Fullscreen, and row actions, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) plus `pinToBottomOnSessionLoad` settled scroll-to-bottom after `content-visibility` layout + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + swipe-to-reveal and `⋯` single-open sidebar row actions (pin/inline-rename/archive/2-click delete) + compact responsive header, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + dynamic `mediaInputEl.accept` + inline validation errors + clipboard file paste), inline multi-voice recording (`#btn-record-voice` with `#voice-count-badge` capability-gated + hybrid `#voice-tray` preserving `#voice-preview-audio` for single clip and `#voice-clips-list` for 2–4 clips + per-clip client Download with sanitized UTC filename + per-session `Map` + fail-soft `bv_voice_drafts_v1` IndexedDB persistence + `#btn-voice-add` up to combined cap 4 + retry preservation on error and zero-leak `MediaStreamTrack`/object-URL cleanup), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.
+- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `sw.js`, `?v=18`) Google Fonts v2 typography (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) plus pinned `bootstrap-icons@1.11.3` CDN CSS with SHA-384 SRI, icon-only chrome controls (`.btn-icon-only` + `.sr-only`), Chrome-installable PWA (`#btn-install-app`, `/manifest.webmanifest`, `pwa_icons.py` pure-stdlib `180`/`192`/`512`/`maskable-512` PNG + SVG icons), Dark/Light `--gd-sans` and `--gd-mono` token parity, persisted `A-`/`100%`/`A+` font zoom (`bv_font_scale_v1`, `[0.85, 1.35]`), `#bv-a11y-status` polite live region, `#acp-meta-bar` telemetry strip, Focus Mode (`#btn-focus-mode` + persisted `bv_focus_mode` collapsing sidebar, header, and meta bar), Browser Fullscreen (`#btn-fullscreen-toggle` with graceful CSS fallback when `requestFullscreen` is unavailable or denied), floating always-reachable `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`), `Alt+Shift+F` shortcut and prioritized `Escape` unwind (`#selection-comment-popover` -> `#relay-popover` -> `#notify-popover` -> `#phrases-menu` -> `#slash-menu` -> open row actions -> mobile drawer -> Focus Mode), Project & Relay strip (`#relay-status-bar`, `#relay-project-badge`, `#relay-gate-badge`, `#btn-relay-settings`, `#relay-popover`) with `textContent`-only rendering, and `.btn-relay-export` Send to Hands export that copies the `tasks/.relay/inbox/<id>.xml` trigger pointer, `#btn-notify-settings` / `#notify-popover` turn alerts with explicit-click permission, privacy-safe `Reply ready` bodies unless preview is enabled, and a `(N) Brain ACP Chat` title badge cleared on focus, visibility, or logout, one-click `#btn-paste-clipboard` with `>= 4 KB` chip parity, and insert-only `#btn-quick-phrases` / `#phrases-menu` workflow phrases that never auto-send approval literals, inline selection commenting (`#selection-comment-popover`, `#review-comments-tray`, `bv_review_comments:<id>` `localStorage` queue, `Jump`/`Edit`/`Clear all`, structured `### Manager Inline Review Comments` with `> **MANAGER REVIEW:**` submission across Markdown, OpenUI, and Code fences), windowed message history (`MESSAGE_PAGE_SIZE = 20`, `#load-older-bar` scroll-anchored prepend on click or upward scroll `<= 80px`, `after_seq` delta reconciliation, `.msg-card` `content-visibility: auto`), lazy Mermaid rendering on `<details>` expand (`toggle`), O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI rendered once on `done`), `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl`, active voice capture/preview URLs and `bv_voice_drafts_v1` IndexedDB store, Focus Mode, Fullscreen, and row actions, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) plus `pinToBottomOnSessionLoad` settled scroll-to-bottom after `content-visibility` layout + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + swipe-to-reveal and `⋯` single-open sidebar row actions (pin/inline-rename/archive/2-click delete) + compact responsive header, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + dynamic `mediaInputEl.accept` + inline validation errors + clipboard file paste), inline multi-voice recording (`#btn-record-voice` with `#voice-count-badge` capability-gated + hybrid `#voice-tray` preserving `#voice-preview-audio` for single clip and `#voice-clips-list` for 2–4 clips + per-clip client Download with sanitized UTC filename + per-session `Map` + fail-soft `bv_voice_drafts_v1` IndexedDB persistence + `#btn-voice-add` up to combined cap 4 + retry preservation on error and zero-leak `MediaStreamTrack`/object-URL cleanup), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.

 ## Key Risks & Invariants

 - **Zero-tool Brain:** `BrainAcpClient.request_permission` always returns `DeniedOutcome(outcome="cancelled")`, `read_text_file` / `write_text_file` / `create_terminal` raise `method_not_found`, and `new_session` passes `mcp_servers=[]`.
-- **Auth fails closed:** Missing `planner-users.json` or `auth_enabled: false` rejects every login, and disabling a user revokes live cookies and SSE streams immediately.
+- **Auth fails closed:** Missing `planner-users.json` or `auth_enabled: false` rejects every login, and disabling a user revokes live cookies, Bearer tokens whose `created_by` is inactive, and SSE streams immediately. Cookie mutations require same-origin CSRF. Loopback Bearer tokens fail closed on forwarded proxy headers, missing scopes, and revocation. Implementation and closure XML export fail closed without the exact Manager approval literals.
+- **Relay inbox isolation:** `tasks/.relay/` is gitignored. Inbox writes refuse symlink path components, stay under the bound `project_root`, and never auto-execute Hands XML from the chat UI.
 - **No MCP surface:** `/mcp` returns `404`. Automated Brain turns exist only via `brain_turn` when `COGNITIVE_MODE=automatic`.

 ## UI Notes
@@ -24,4 +27,4 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero
 - CDN-first fonts/Bootstrap: Google Fonts v2 (`Inter` / `Vazirmatn` / `JetBrains Mono`, `display=swap`) plus pinned jsDelivr Bootstrap 5.3.3 CSS with SHA-384 SRI. No local font-serving route and zero vendored frontend files.
 - Auto-RTL: Persian/Arabic prose is detected per block and rendered `dir="rtl"`, with code, XML, Mermaid, and timestamps isolated `dir="ltr"`.
 - Sidebar is `260px` on desktop (collapsible) and a slide-over drawer on mobile; theme toggle (`Alt+Shift+L`) and search focus (`Ctrl/Cmd+K`) are available.
-- Message actions are minimal: assistant `Copy`/`Copy fences`/`Expand all`-`Collapse all`, user `Copy`/`Reuse`, and `HH:MM` timestamps.
+- Message actions are minimal: assistant `Copy`/`Copy fences`/`Expand all`-`Collapse all`, user `Copy`/`Reuse`, `HH:MM` timestamps, and `.btn-relay-export` (`Send to Hands`) on bound assistant cards with `xml_count > 0`.
diff --git a/brain-viewer/auth.py b/brain-viewer/auth.py
index 89ca4d9..32be83a 100644
--- a/brain-viewer/auth.py
+++ b/brain-viewer/auth.py
@@ -7,8 +7,11 @@ import hashlib
 import hmac
 import json
 import os
+import secrets
 import threading
+from collections.abc import Mapping
 from pathlib import Path
+from urllib.parse import urlsplit

 try:
     from .clock import Clock
@@ -45,6 +48,101 @@ def verify_csrf(expected: str, provided: str | None) -> bool:
     return hmac.compare_digest(expected, provided)


+TOKEN_PREFIX = "bv_tok_"
+VALID_TOKEN_SCOPES = frozenset({"read", "chat", "relay"})
+_LOOPBACK_HOSTS = frozenset({"127.0.0.1", "::1", "localhost", "testclient"})
+_FORWARD_HEADERS = (
+    "x-forwarded-for",
+    "x-forwarded-host",
+    "x-forwarded-proto",
+    "cf-connecting-ip",
+    "forwarded",
+    "x-real-ip",
+)
+
+
+def mint_api_token() -> tuple[str, str]:
+    """Return a raw ``bv_tok_`` secret and its SHA-256 hash. Never persist the raw value."""
+    raw = f"{TOKEN_PREFIX}{secrets.token_urlsafe(32)}"
+    return raw, hash_session_token(raw)
+
+
+def extract_bearer_token(auth_header: str | None) -> str | None:
+    """Parse ``Authorization: Bearer <token>``. Reject missing, empty, or multi-part values."""
+    if not auth_header or not isinstance(auth_header, str):
+        return None
+    parts = auth_header.strip().split()
+    if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1]:
+        return None
+    return parts[1]
+
+
+def is_loopback_direct_request(client_host: str | None, headers: Mapping[str, str]) -> bool:
+    """Return True only for a direct loopback peer with no proxy-forwarding headers."""
+    host = (client_host or "").strip().lower()
+    if host not in _LOOPBACK_HOSTS:
+        return False
+    lowered = {str(key).lower() for key in headers.keys()}
+    return not any(name in lowered for name in _FORWARD_HEADERS)
+
+
+def _normalize_headers(headers: Mapping[str, str]) -> dict[str, str]:
+    """Lowercase header names for case-insensitive CSRF checks."""
+    return {str(key).lower(): str(value) for key, value in headers.items()}
+
+
+def _default_port(scheme: str) -> int:
+    """Return the default TCP port for http or https."""
+    return 443 if scheme == "https" else 80
+
+
+def check_same_origin_request(
+    headers: Mapping[str, str], *, require_explicit_header: bool = False
+) -> tuple[bool, str | None]:
+    """Reject cross-origin or cross-site cookie mutations.
+
+    When ``Origin`` is present it must match ``Host``. When ``Sec-Fetch-Site``
+    is present it must be ``same-origin`` or ``none``. Token and relay cookie
+    mutations also require ``X-Requested-With: brain-viewer``.
+    """
+    normalized = _normalize_headers(headers)
+    origin = normalized.get("origin")
+    host_header = normalized.get("host", "")
+    if origin:
+        parsed = urlsplit(origin)
+        if parsed.scheme not in ("http", "https") or not parsed.hostname:
+            return False, "cross-origin request rejected"
+        origin_host = parsed.hostname.lower()
+        origin_port = parsed.port or _default_port(parsed.scheme)
+        host_name = host_header
+        host_port: int | None = None
+        if host_header.startswith("["):
+            # Bracketed IPv6 Host values keep the port after the closing bracket.
+            end = host_header.find("]")
+            host_name = host_header[1:end] if end != -1 else host_header
+            rest = host_header[end + 1 :] if end != -1 else ""
+            if rest.startswith(":") and rest[1:].isdigit():
+                host_port = int(rest[1:])
+        elif host_header.count(":") == 1:
+            host_name, port_text = host_header.rsplit(":", 1)
+            if port_text.isdigit():
+                host_port = int(port_text)
+        host_name = host_name.lower()
+        if host_port is None:
+            # Without an explicit Host port, compare against the Origin scheme default.
+            host_port = origin_port
+        if origin_host != host_name or origin_port != host_port:
+            return False, "cross-origin request rejected"
+    fetch_site = normalized.get("sec-fetch-site")
+    if fetch_site is not None and fetch_site.strip().lower() not in ("same-origin", "none"):
+        return False, "cross-site request rejected"
+    if require_explicit_header:
+        requested_with = normalized.get("x-requested-with", "").strip().lower()
+        if requested_with != "brain-viewer":
+            return False, "missing X-Requested-With header"
+    return True, None
+
+
 class UserStore:
     """Read-only view of planner-users.json. Fail closed when auth is off or empty."""

diff --git a/brain-viewer/gate_classifier.py b/brain-viewer/gate_classifier.py
new file mode 100644
index 0000000..6232d3e
--- /dev/null
+++ b/brain-viewer/gate_classifier.py
@@ -0,0 +1,348 @@
+# Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
+"""Pure stdlib Hands XML extraction, approval-literal guards, and gate classification."""
+
+from __future__ import annotations
+
+import re
+from typing import Any
+
+HANDS_XML_TAGS = (
+    "hands_discovery_task",
+    "hands_implementation_task",
+    "hands_combined_task",
+)
+
+_TAG_ALT = "|".join(HANDS_XML_TAGS)
+_OPEN_TAG_RE = re.compile(rf"^<({_TAG_ALT})>\s*$")
+_CLOSE_TAG_RE = re.compile(rf"^</({_TAG_ALT})>\s*$")
+_FENCE_OPEN_RE = re.compile(r"^( {0,3})(`{3,}|~{3,})(.*)$")
+_VERDICT_RE = re.compile(r"^VERDICT:\s*(QA_PASSED|QA_REJECTED)\s*$")
+_CITE_RE = re.compile(r"^CITE:\s*(.+?)\s*$")
+_REVIEW_RE = re.compile(
+    r"^(?:REVIEW(?:_STATUS)?:\s*)?(APPROVED_WITH_CHANGES|REJECTED_NEEDS_FIXES|APPROVED)\s*$"
+)
+_PLAN_GATE_RE = re.compile(
+    r'(reply\s+["\'`*]*approved["\'`*]*|await(?:ing)?\s+.*approval|approval\s+gate|technical\s+blueprint|confirm\s+to\s+proceed)',
+    re.IGNORECASE,
+)
+_CLARIFY_RE = re.compile(r"\b(clarification|please\s+clarify|ambiguous)\b", re.IGNORECASE)
+_HOTFIX_RE = re.compile(r"\b(hotfix|postfix)\b", re.IGNORECASE)
+
+
+def _fence_info(raw_info: str) -> str:
+    """Return the first info-string token, lowercased."""
+    token = (raw_info or "").strip().split(None, 1)
+    return token[0].lower() if token else ""
+
+
+def _is_fence_close(line: str, fence_char: str, opener_len: int) -> bool:
+    """Close only on the same fence char repeated at least opener_len times."""
+    stripped = line.rstrip("\n")
+    match = re.match(r"^( {0,3})([`~]+)[ \t]*$", stripped)
+    if not match:
+        return False
+    marks = match.group(2)
+    return marks[0] == fence_char and len(marks) >= opener_len and set(marks) == {fence_char}
+
+
+def _extract_complete_blocks(text: str, diagnostics: list[str]) -> list[dict[str, str]]:
+    """Extract complete line-anchored Hands XML blocks from a text region."""
+    lines = text.splitlines()
+    blocks: list[dict[str, str]] = []
+    idx = 0
+    while idx < len(lines):
+        open_match = _OPEN_TAG_RE.match(lines[idx])
+        if not open_match:
+            idx += 1
+            continue
+        tag = open_match.group(1)
+        end = idx + 1
+        found = False
+        while end < len(lines):
+            close_match = _CLOSE_TAG_RE.match(lines[end])
+            if close_match and close_match.group(1) == tag:
+                found = True
+                break
+            # A nested opener of the same family without a close is truncated.
+            end += 1
+        if not found:
+            if "truncated_xml" not in diagnostics:
+                diagnostics.append("truncated_xml")
+            idx += 1
+            continue
+        block_str = "\n".join(lines[idx : end + 1])
+        blocks.append({"tag": tag, "xml": block_str})
+        idx = end + 1
+    return blocks
+
+
+def extract_xml_blocks(text: str) -> tuple[list[dict[str, str]], list[str]]:
+    """Extract Hands XML from bare prose and ```xml fences.
+
+    CommonMark fences close only on the same fence character repeated at least
+    as many times as the opener. XML inside non-xml fences is ignored. A
+    three-backtick ```xml fence that closes early because of an inner
+    ```python fence is scanned forward to the next xml fence opener for the
+    matching closing tag (mcp-brain-bridge ADR-008). Truncated openers record
+    ``truncated_xml`` and are never repaired or returned.
+    """
+    diagnostics: list[str] = []
+    if not isinstance(text, str) or not text:
+        return [], diagnostics
+
+    lines = text.splitlines()
+    blocks: list[dict[str, str]] = []
+    outside_chunks: list[str] = []
+    idx = 0
+    n = len(lines)
+
+    while idx < n:
+        fence_match = _FENCE_OPEN_RE.match(lines[idx])
+        if not fence_match:
+            outside_chunks.append(lines[idx])
+            idx += 1
+            continue
+
+        fence_marks = fence_match.group(2)
+        fence_char = fence_marks[0]
+        opener_len = len(fence_marks)
+        info = _fence_info(fence_match.group(3))
+        body_start = idx + 1
+        close_at: int | None = None
+        scan = body_start
+        while scan < n:
+            if _is_fence_close(lines[scan], fence_char, opener_len):
+                close_at = scan
+                break
+            scan += 1
+
+        if info == "xml":
+            body_end = close_at if close_at is not None else n
+            body = "\n".join(lines[body_start:body_end])
+            region_blocks = _extract_complete_blocks(body, diagnostics)
+            # Three-backtick xml fences can close early on an inner ```python sample.
+            # If an opener remains without its closer, scan forward to the next xml fence.
+            if (
+                opener_len == 3
+                and fence_char == "`"
+                and close_at is not None
+                and _has_unclosed_hands_opener(body)
+            ):
+                forward_end = close_at + 1
+                next_xml = None
+                look = close_at + 1
+                while look < n:
+                    nxt = _FENCE_OPEN_RE.match(lines[look])
+                    if nxt and _fence_info(nxt.group(3)) == "xml":
+                        next_xml = look
+                        break
+                    look += 1
+                scan_until = next_xml if next_xml is not None else n
+                extended = "\n".join(lines[body_start:scan_until])
+                # Drop a prior truncated diagnostic if the forward scan recovers the block.
+                recovered_diags: list[str] = []
+                recovered = _extract_complete_blocks(extended, recovered_diags)
+                if recovered:
+                    region_blocks = recovered
+                    if "truncated_xml" in diagnostics and "truncated_xml" not in recovered_diags:
+                        diagnostics.remove("truncated_xml")
+                    diagnostics.extend(d for d in recovered_diags if d not in diagnostics)
+                    # Advance past the recovered region; keep the next xml fence for later.
+                    idx = scan_until
+                    blocks.extend(region_blocks)
+                    continue
+                diagnostics.extend(d for d in recovered_diags if d not in diagnostics)
+            blocks.extend(region_blocks)
+            idx = (close_at + 1) if close_at is not None else n
+            continue
+
+        # Non-xml fences hide any XML literals from extraction.
+        idx = (close_at + 1) if close_at is not None else n
+
+    outside_text = "\n".join(outside_chunks)
+    blocks.extend(_extract_complete_blocks(outside_text, diagnostics))
+    return blocks, diagnostics
+
+
+def _has_unclosed_hands_opener(text: str) -> bool:
+    """Return True when a line-anchored Hands opener has no matching closer."""
+    lines = text.splitlines()
+    for i, line in enumerate(lines):
+        open_match = _OPEN_TAG_RE.match(line)
+        if not open_match:
+            continue
+        tag = open_match.group(1)
+        closed = False
+        for later in lines[i + 1 :]:
+            close_match = _CLOSE_TAG_RE.match(later)
+            if close_match and close_match.group(1) == tag:
+                closed = True
+                break
+        if not closed:
+            return True
+    return False
+
+
+def is_plan_approval_literal(text: str) -> bool:
+    """Return True only for the English plan-approval literal `approved`."""
+    return re.fullmatch(r"\s*approved\s*[.!]?\s*", text or "", re.IGNORECASE) is not None
+
+
+def is_closure_approval_literal(text: str) -> bool:
+    """Return True only for `Approved for closure` or `Close task`."""
+    return (
+        re.fullmatch(
+            r"\s*(approved\s+for\s+closure|close\s+task)\s*[.!]?\s*",
+            text or "",
+            re.IGNORECASE,
+        )
+        is not None
+    )
+
+
+def _parse_verdict_fields(content: str) -> tuple[str | None, str | None, list[str]]:
+    """Parse line-anchored VERDICT, CITE, and review-status lines."""
+    verdict: str | None = None
+    review_status: str | None = None
+    cites: list[str] = []
+    for raw_line in (content or "").splitlines():
+        line = raw_line.strip()
+        verdict_match = _VERDICT_RE.match(line)
+        if verdict_match:
+            verdict = verdict_match.group(1)
+            continue
+        cite_match = _CITE_RE.match(line)
+        if cite_match:
+            cites.append(cite_match.group(1))
+            continue
+        review_match = _REVIEW_RE.match(line)
+        if review_match and review_status is None:
+            review_status = review_match.group(1)
+    return verdict, review_status, cites
+
+
+def _empty_result(
+    *,
+    kind: str,
+    handoff_kind: str | None,
+    gate_required: bool,
+    required_approval: str | None,
+    gate_label: str,
+    verdict: str | None,
+    review_status: str | None,
+    cites: list[str],
+    blocks: list[dict[str, str]],
+    diagnostics: list[str],
+) -> dict[str, Any]:
+    """Build the canonical classification dict."""
+    return {
+        "kind": kind,
+        "handoff_kind": handoff_kind,
+        "gate_required": gate_required,
+        "required_approval": required_approval,
+        "gate_label": gate_label,
+        "verdict": verdict,
+        "review_status": review_status,
+        "cites": cites,
+        "xml_blocks": blocks,
+        "xml_count": len(blocks),
+        "xml_types": [b["tag"] for b in blocks],
+        "diagnostics": diagnostics,
+    }
+
+
+def classify_assistant_message(content: str) -> dict[str, Any]:
+    """Classify one assistant message into a Hands handoff or human gate."""
+    text = content or ""
+    blocks, diagnostics = extract_xml_blocks(text)
+    verdict, review_status, cites = _parse_verdict_fields(text)
+
+    kind = "CONVERSATION"
+    handoff_kind: str | None = None
+    gate_required = False
+    required_approval: str | None = None
+    gate_label = ""
+
+    if blocks:
+        # First complete Hands block decides the handoff family.
+        tag = blocks[0]["tag"]
+        block_xml = blocks[0]["xml"]
+        if tag == "hands_discovery_task":
+            kind = "HANDS_DISCOVERY"
+            handoff_kind = "discovery"
+            gate_required = False
+            required_approval = None
+            gate_label = ""
+        elif tag == "hands_combined_task":
+            kind = "HANDS_IMPLEMENTATION"
+            handoff_kind = "implementation"
+            gate_required = True
+            required_approval = "plan"
+            gate_label = "Implementation XML ready"
+        elif tag == "hands_implementation_task":
+            is_closure = "custom_context_commit_and_clean_task" in block_xml or (
+                "tasks/completed/" in block_xml and "closed" in block_xml
+            )
+            if is_closure:
+                kind = "HANDS_CLOSURE"
+                handoff_kind = "closure"
+                gate_required = True
+                required_approval = "closure"
+                gate_label = "Closure XML ready"
+            elif (
+                verdict == "QA_REJECTED"
+                or review_status in ("REJECTED_NEEDS_FIXES", "APPROVED_WITH_CHANGES")
+                or _HOTFIX_RE.search(text)
+            ):
+                kind = "HANDS_HOTFIX"
+                handoff_kind = "hotfix"
+                gate_required = False
+                required_approval = None
+                gate_label = ""
+            else:
+                kind = "HANDS_IMPLEMENTATION"
+                handoff_kind = "implementation"
+                gate_required = True
+                required_approval = "plan"
+                gate_label = "Implementation XML ready"
+    else:
+        if "PO_REVIEW_PENDING" in text:
+            kind = "HUMAN_GATE_PO_REVIEW"
+            handoff_kind = None
+            gate_required = True
+            required_approval = "closure"
+            gate_label = "PO closure approval required"
+        elif verdict == "QA_REJECTED" or review_status in (
+            "REJECTED_NEEDS_FIXES",
+            "APPROVED_WITH_CHANGES",
+        ):
+            kind = "HUMAN_GATE_ESCALATION"
+            handoff_kind = None
+            gate_required = True
+            required_approval = None
+            gate_label = "Escalation — manual review required"
+        elif _PLAN_GATE_RE.search(text):
+            kind = "HUMAN_GATE_PLAN"
+            handoff_kind = None
+            gate_required = True
+            required_approval = "plan"
+            gate_label = "Plan ready for approval"
+        elif _CLARIFY_RE.search(text) and "?" in text:
+            kind = "HUMAN_GATE_CLARIFY"
+            handoff_kind = None
+            gate_required = True
+            required_approval = None
+            gate_label = "Clarification needed"
+
+    return _empty_result(
+        kind=kind,
+        handoff_kind=handoff_kind,
+        gate_required=gate_required,
+        required_approval=required_approval,
+        gate_label=gate_label,
+        verdict=verdict,
+        review_status=review_status,
+        cites=cites,
+        blocks=blocks,
+        diagnostics=diagnostics,
+    )
diff --git a/brain-viewer/relay.py b/brain-viewer/relay.py
new file mode 100644
index 0000000..760717f
--- /dev/null
+++ b/brain-viewer/relay.py
@@ -0,0 +1,339 @@
+# Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
+"""Project-root validation, provenance gates, and inbox-file Hands delivery."""
+
+from __future__ import annotations
+
+import os
+import re
+import uuid
+from pathlib import Path
+from typing import Any, Protocol
+
+try:
+    from .gate_classifier import is_closure_approval_literal, is_plan_approval_literal
+except ImportError:
+    from gate_classifier import is_closure_approval_literal, is_plan_approval_literal
+
+VALID_RELAY_MODES = ("manual", "assisted", "auto")
+VALID_HANDS_CLIS = (
+    "",
+    "cursor-hands",
+    "agy-hands",
+    "oc-hands",
+    "grok-hands",
+    "gemini-hands",
+)
+MAX_HANDOFF_XML_BYTES = 1024 * 1024
+
+_SLUG_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._/@-]{0,63}$")
+_TMUX_NAME_RE = re.compile(r"^[A-Za-z0-9._-]{0,64}$")
+_HANDS_TARGET_KEYS = frozenset(
+    {"driver", "tmux_session", "tmux_window", "hands_cli", "auto_spawn", "telegram_ping"}
+)
+_FORBIDDEN_EXACT = ("/",)
+_FORBIDDEN_TREES = (
+    "/etc",
+    "/proc",
+    "/sys",
+    "/dev",
+    "/root",
+    "/usr",
+    "/bin",
+    "/sbin",
+    "/boot",
+    "/lib",
+    "/lib64",
+    "/run",
+    "/var/run",
+)
+
+
+def _forbidden_roots() -> tuple[Path, ...]:
+    """Return exact roots that must never be bound as a project."""
+    roots = [Path("/").resolve(), Path.home().resolve(), Path("/tmp").resolve()]
+    return tuple(roots)
+
+
+def validate_project_root(raw_path: object) -> tuple[Path | None, str | None]:
+    """Canonicalize an absolute project root that contains a non-escaping tasks/ dir."""
+    if not isinstance(raw_path, str) or not raw_path.strip():
+        return None, "project_root must be a non-empty string"
+    if "\x00" in raw_path:
+        return None, "project_root contains NUL bytes"
+    expanded = Path(raw_path).expanduser()
+    if not expanded.is_absolute():
+        return None, "project_root must be an absolute path"
+    try:
+        resolved = expanded.resolve(strict=True)
+    except OSError:
+        return None, "project_root does not exist"
+    if not resolved.is_dir():
+        return None, "project_root is not a directory"
+    for exact in _forbidden_roots():
+        if resolved == exact:
+            return None, "project_root is a forbidden root"
+    for tree in _FORBIDDEN_TREES:
+        forbidden = Path(tree).resolve()
+        if resolved == forbidden or forbidden in resolved.parents:
+            return None, "project_root is inside a forbidden system path"
+    tasks_dir = resolved / "tasks"
+    if not tasks_dir.is_dir():
+        return None, "project_root is missing tasks/"
+    try:
+        tasks_resolved = tasks_dir.resolve()
+        tasks_resolved.relative_to(resolved)
+    except (OSError, ValueError):
+        return None, "tasks/ escapes project_root"
+    return resolved, None
+
+
+def _sanitize_slug(raw: str) -> str:
+    """Keep slug characters and force a leading alphanumeric."""
+    cleaned = re.sub(r"[^a-zA-Z0-9._/@-]+", "-", raw or "").strip("-._/@")
+    if not cleaned:
+        cleaned = "project"
+    if not cleaned[0].isalnum():
+        cleaned = f"p{cleaned}"
+    return cleaned[:64]
+
+
+def _read_git_branch(project_root: Path) -> str:
+    """Read refs/heads/<branch> from .git/HEAD or a worktree gitdir, without subprocesses."""
+    git_path = project_root / ".git"
+    head_path: Path | None = None
+    try:
+        if git_path.is_file():
+            text = git_path.read_text(encoding="utf-8", errors="replace")
+            for line in text.splitlines():
+                if line.startswith("gitdir:"):
+                    gitdir = Path(line.split(":", 1)[1].strip())
+                    if not gitdir.is_absolute():
+                        gitdir = (project_root / gitdir).resolve()
+                    head_path = gitdir / "HEAD"
+                    break
+        elif git_path.is_dir():
+            head_path = git_path / "HEAD"
+        if head_path is None or not head_path.is_file():
+            return ""
+        head = head_path.read_text(encoding="utf-8", errors="replace").strip()
+    except OSError:
+        return ""
+    prefix = "ref: refs/heads/"
+    if head.startswith(prefix):
+        return head[len(prefix) :].strip()
+    return ""
+
+
+def derive_project_slug(project_root: Path, explicit_slug: str = "") -> str:
+    """Return an explicit validated slug or a sanitized name[@branch] slug."""
+    if explicit_slug:
+        if not _SLUG_RE.fullmatch(explicit_slug):
+            raise ValueError("invalid project_slug")
+        return explicit_slug
+    base = _sanitize_slug(project_root.name)
+    branch = _read_git_branch(project_root)
+    if branch:
+        candidate = _sanitize_slug(f"{base}@{branch}")
+        if _SLUG_RE.fullmatch(candidate):
+            return candidate
+    if not _SLUG_RE.fullmatch(base):
+        raise ValueError("invalid project_slug")
+    return base
+
+
+def validate_hands_target(raw: object) -> tuple[dict[str, Any] | None, str | None]:
+    """Accept None as {} or a dict with only the allowed Hands target keys."""
+    if raw is None:
+        return {}, None
+    if not isinstance(raw, dict):
+        return None, "hands_target must be an object"
+    unknown = set(raw) - _HANDS_TARGET_KEYS
+    if unknown:
+        return None, "hands_target has unknown keys"
+    driver = raw.get("driver", "inbox")
+    if driver not in ("inbox", "tmux"):
+        return None, "hands_target.driver must be inbox or tmux"
+    tmux_session = raw.get("tmux_session", "")
+    if tmux_session is None:
+        tmux_session = ""
+    if not isinstance(tmux_session, str) or not _TMUX_NAME_RE.fullmatch(tmux_session):
+        return None, "invalid hands_target.tmux_session"
+    tmux_window = raw.get("tmux_window", "hands")
+    if not isinstance(tmux_window, str) or not _TMUX_NAME_RE.fullmatch(tmux_window):
+        return None, "invalid hands_target.tmux_window"
+    hands_cli = raw.get("hands_cli", "")
+    if hands_cli not in VALID_HANDS_CLIS:
+        return None, "invalid hands_target.hands_cli"
+    auto_spawn = raw.get("auto_spawn", False)
+    telegram_ping = raw.get("telegram_ping", False)
+    if not isinstance(auto_spawn, bool) or not isinstance(telegram_ping, bool):
+        return None, "hands_target flags must be booleans"
+    return {
+        "driver": driver,
+        "tmux_session": tmux_session,
+        "tmux_window": tmux_window,
+        "hands_cli": hands_cli,
+        "auto_spawn": auto_spawn,
+        "telegram_ping": telegram_ping,
+    }, None
+
+
+def _message_kind(msg: dict[str, Any]) -> str:
+    """Prefer persisted gate_state, else classify assistant content."""
+    gate = str(msg.get("gate_state") or "")
+    if gate:
+        return gate
+    if msg.get("role") == "assistant":
+        try:
+            from gate_classifier import classify_assistant_message
+        except ImportError:
+            from .gate_classifier import classify_assistant_message
+        return str(classify_assistant_message(str(msg.get("content") or "")).get("kind") or "")
+    return ""
+
+
+def verify_export_provenance(
+    classification: dict[str, Any],
+    messages: list[dict[str, Any]],
+    target_message_id: str,
+) -> tuple[bool, str | None, str | None]:
+    """Fail closed unless the target assistant XML is allowed to export."""
+    target_idx = None
+    target_msg: dict[str, Any] | None = None
+    for idx, msg in enumerate(messages):
+        if str(msg.get("message_id") or "") == str(target_message_id):
+            target_idx = idx
+            target_msg = msg
+            break
+    if target_msg is None or target_msg.get("role") != "assistant":
+        return False, "export target must be an assistant message", None
+    if not classification.get("xml_blocks"):
+        return False, "assistant message has no Hands XML", None
+
+    kind = classification.get("kind")
+    preceding = messages[: target_idx or 0]
+
+    if kind in ("HANDS_DISCOVERY", "HANDS_HOTFIX"):
+        return True, None, None
+
+    if kind == "HANDS_IMPLEMENTATION":
+        last_gate_idx = -1
+        for idx, msg in enumerate(preceding):
+            if msg.get("role") == "assistant" and _message_kind(msg) in (
+                "HANDS_IMPLEMENTATION",
+                "HANDS_CLOSURE",
+            ):
+                last_gate_idx = idx
+        latest_user: dict[str, Any] | None = None
+        for msg in preceding[last_gate_idx + 1 :]:
+            if msg.get("role") == "user":
+                latest_user = msg
+        if (
+            latest_user is None
+            or latest_user.get("sender") != "manager"
+            or not is_plan_approval_literal(str(latest_user.get("content") or ""))
+        ):
+            return False, "Implementation XML requires explicit Manager 'Approved' turn", None
+        return True, None, str(latest_user.get("message_id") or "") or None
+
+    if kind == "HANDS_CLOSURE":
+        po_idx = None
+        for idx, msg in enumerate(preceding):
+            if msg.get("role") != "assistant":
+                continue
+            content = str(msg.get("content") or "")
+            if msg.get("gate_state") == "HUMAN_GATE_PO_REVIEW" or "PO_REVIEW_PENDING" in content:
+                po_idx = idx
+        if po_idx is None:
+            return (
+                False,
+                "Closure XML requires PO_REVIEW_PENDING followed by explicit Manager 'Approved for closure' or 'Close task'",
+                None,
+            )
+        approval_msg: dict[str, Any] | None = None
+        for msg in preceding[po_idx + 1 :]:
+            if (
+                msg.get("role") == "user"
+                and msg.get("sender") == "manager"
+                and is_closure_approval_literal(str(msg.get("content") or ""))
+            ):
+                approval_msg = msg
+        if approval_msg is None:
+            return (
+                False,
+                "Closure XML requires PO_REVIEW_PENDING followed by explicit Manager 'Approved for closure' or 'Close task'",
+                None,
+            )
+        return True, None, str(approval_msg.get("message_id") or "") or None
+
+    return False, "export kind is not allowed", None
+
+
+class HandsDeliveryPort(Protocol):
+    """Outbound port for delivering one Hands XML handoff."""
+
+    def deliver(
+        self,
+        *,
+        project_root: Path,
+        handoff_id: str,
+        xml_text: str,
+        metadata: dict[str, Any],
+    ) -> dict[str, Any]:
+        """Write or otherwise deliver the handoff and return inbox metadata."""
+        ...
+
+
+class InboxFileDelivery:
+    """Write Hands XML into tasks/.relay/inbox with symlink and size guards."""
+
+    def deliver(
+        self,
+        *,
+        project_root: Path,
+        handoff_id: str,
+        xml_text: str,
+        metadata: dict[str, Any],
+    ) -> dict[str, Any]:
+        """Atomically create inbox_dir/<handoff_id>.xml and return the trigger pointer."""
+        _ = metadata  # Port contract: callers may attach session/kind metadata.
+        resolved, err = validate_project_root(str(project_root))
+        if resolved is None:
+            raise ValueError(err or "invalid project_root")
+        raw_bytes = (xml_text or "").encode("utf-8")
+        if not raw_bytes or len(raw_bytes) > MAX_HANDOFF_XML_BYTES:
+            raise ValueError("handoff XML is empty or exceeds MAX_HANDOFF_XML_BYTES")
+        if not handoff_id or "/" in handoff_id or "\\" in handoff_id or handoff_id in {".", ".."}:
+            raise ValueError("invalid handoff_id")
+
+        tasks_dir = resolved / "tasks"
+        relay_dir = tasks_dir / ".relay"
+        inbox_dir = relay_dir / "inbox"
+        for path in (tasks_dir, relay_dir, inbox_dir):
+            if path.exists() and path.is_symlink():
+                raise PermissionError("Symlink refused in relay inbox path")
+
+        relay_dir.mkdir(mode=0o700, exist_ok=True)
+        inbox_dir.mkdir(mode=0o700, exist_ok=True)
+        if inbox_dir.is_symlink() or relay_dir.is_symlink() or tasks_dir.is_symlink():
+            raise PermissionError("Symlink refused in relay inbox path")
+        inbox_dir.resolve().relative_to(resolved)
+
+        tmp_name = f".tmp-{handoff_id}-{uuid.uuid4().hex}.xml"
+        tmp_path = inbox_dir / tmp_name
+        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
+        fd = os.open(str(tmp_path), flags, 0o600)
+        try:
+            os.write(fd, raw_bytes)
+            os.fsync(fd)
+        finally:
+            os.close(fd)
+        target = inbox_dir / f"{handoff_id}.xml"
+        os.replace(str(tmp_path), str(target))
+        os.chmod(target, 0o600)
+        return {
+            "inbox_path": str(target),
+            "inbox_relpath": f"tasks/.relay/inbox/{handoff_id}.xml",
+            "trigger_text": f"Execute relay handoff tasks/.relay/inbox/{handoff_id}.xml",
+            "bytes": len(raw_bytes),
+        }
diff --git a/brain-viewer/server.py b/brain-viewer/server.py
index 1b843fa..c796b81 100644
--- a/brain-viewer/server.py
+++ b/brain-viewer/server.py
@@ -34,15 +34,33 @@ from starlette.routing import Route

 from acp_bridge import AcpBridgeManager, _extract_selected_config
 from audio import AudioTranscodeError, AudioTranscoder, normalize_media_mime
-from auth import LoginRateLimiter, UserStore, hash_session_token
+from auth import (
+    LoginRateLimiter,
+    UserStore,
+    check_same_origin_request,
+    extract_bearer_token,
+    hash_session_token,
+    is_loopback_direct_request,
+    mint_api_token,
+)
 from clock import Clock, SystemClock
+from gate_classifier import classify_assistant_message
 from hub import ViewerHub
 from pwa_icons import (
     build_brain_manifest_bytes,
     build_brain_png_icon,
     build_brain_svg_icon,
 )
-from store import ViewerStore
+from relay import (
+    VALID_RELAY_MODES,
+    HandsDeliveryPort,
+    InboxFileDelivery,
+    derive_project_slug,
+    validate_hands_target,
+    validate_project_root,
+    verify_export_provenance,
+)
+from store import ProjectBindingConflictError, ViewerStore

 SESSION_COOKIE = "bv_session"
 SESSION_TTL_SECONDS = 12 * 3600
@@ -291,6 +309,7 @@ def create_app(
     workspace_root: Path | None = None,
     bridge: AcpBridgeManager | None = None,
     audio_transcoder: AudioTranscoder | None = None,
+    delivery_port: HandsDeliveryPort | None = None,
 ) -> Starlette:
     """Build the Starlette ACP Brain chat application."""
     live_clock = clock or SystemClock()
@@ -303,9 +322,11 @@ def create_app(
         workspace_root=repo_root, publish_fn=hub.publish
     )
     transcoder = audio_transcoder or AudioTranscoder()
+    delivery = delivery_port or InboxFileDelivery()
     active_turns: dict[str, asyncio.Task] = {}

-    def _current_user(request: Request) -> str | None:
+    def _cookie_username(request: Request) -> str | None:
+        """Validate the bv_session cookie and return the active username."""
         token = request.cookies.get(SESSION_COOKIE)
         if not token:
             return None
@@ -318,6 +339,144 @@ def create_app(
             return None
         return username

+    def _authenticate(request: Request) -> tuple[dict[str, Any] | None, JSONResponse | None]:
+        """Accept a loopback Bearer token or fall back to the session cookie."""
+        raw_tok = extract_bearer_token(request.headers.get("authorization"))
+        if request.headers.get("authorization") and raw_tok is None:
+            return None, JSONResponse({"error": "unauthorized"}, status_code=401)
+        if raw_tok is not None:
+            client_host = request.client.host if request.client else None
+            if not is_loopback_direct_request(client_host, request.headers):
+                return None, JSONResponse(
+                    {"error": "bearer auth requires direct loopback"}, status_code=403
+                )
+            tok = store.verify_api_token(hash_session_token(raw_tok))
+            if tok is None or not user_store.is_user_active(str(tok.get("created_by") or "")):
+                return None, JSONResponse({"error": "unauthorized"}, status_code=401)
+            return {
+                "kind": "bearer",
+                "username": tok["created_by"],
+                "scopes": set(tok.get("scopes") or []),
+                "token_id": tok["token_id"],
+            }, None
+        username = _cookie_username(request)
+        if not username:
+            return None, JSONResponse({"error": "unauthorized"}, status_code=401)
+        return {
+            "kind": "cookie",
+            "username": username,
+            "scopes": {"read", "chat", "relay", "admin"},
+            "token_id": None,
+        }, None
+
+    def _require_auth(
+        request: Request,
+        *,
+        scope: str | None = None,
+        cookie_only: bool = False,
+        check_csrf: bool = False,
+        require_explicit_header: bool = False,
+    ) -> tuple[dict[str, Any] | None, JSONResponse | None]:
+        """Enforce cookie-only, scope, and same-origin CSRF gates."""
+        principal, err = _authenticate(request)
+        if err is not None:
+            return None, err
+        assert principal is not None
+        if cookie_only and principal["kind"] != "cookie":
+            return None, JSONResponse({"error": "cookie auth required"}, status_code=403)
+        if scope and scope not in principal["scopes"]:
+            return None, JSONResponse({"error": "insufficient scope"}, status_code=403)
+        mutating = request.method in {"POST", "PATCH", "DELETE"}
+        if principal["kind"] == "cookie" and (check_csrf or mutating or require_explicit_header):
+            ok, csrf_err = check_same_origin_request(
+                request.headers, require_explicit_header=require_explicit_header
+            )
+            if not ok:
+                return None, JSONResponse({"error": csrf_err}, status_code=403)
+        return principal, None
+
+    def _current_user(request: Request) -> str | None:
+        """Return the authenticated username for cookie or Bearer callers."""
+        principal, err = _authenticate(request)
+        if err is not None or principal is None:
+            return None
+        return str(principal["username"])
+
+    def _classification_summary(classification: dict[str, Any]) -> dict[str, Any]:
+        """Drop bulky XML bodies from SSE while keeping gate metadata."""
+        return {
+            "kind": classification.get("kind"),
+            "handoff_kind": classification.get("handoff_kind"),
+            "gate_required": classification.get("gate_required"),
+            "gate_label": classification.get("gate_label"),
+            "verdict": classification.get("verdict"),
+            "xml_count": classification.get("xml_count"),
+            "xml_types": classification.get("xml_types"),
+        }
+
+    def _active_gate_for_session(session_id: str) -> dict[str, Any] | None:
+        """Return the latest assistant gate classification, if a gate is open."""
+        messages = store.list_messages(session_id)
+        for msg in reversed(messages):
+            if msg.get("role") != "assistant":
+                continue
+            classification = classify_assistant_message(str(msg.get("content") or ""))
+            if classification.get("gate_required"):
+                return _classification_summary(classification)
+            return None
+        return None
+
+    def _parse_binding_payload(
+        body: dict[str, Any], *, creating: bool
+    ) -> tuple[dict[str, Any] | None, JSONResponse | None]:
+        """Validate optional project binding fields from create/patch bodies."""
+        parsed: dict[str, Any] = {}
+        if "project_root" in body:
+            raw_root = body.get("project_root")
+            if raw_root is None:
+                raw_root = ""
+            if not isinstance(raw_root, str):
+                return None, JSONResponse({"error": "project_root must be a string"}, status_code=400)
+            if raw_root == "":
+                parsed["project_root"] = ""
+                parsed["project_slug"] = ""
+                if "relay_mode" not in body:
+                    parsed["relay_mode"] = "manual"
+            else:
+                resolved, root_err = validate_project_root(raw_root)
+                if resolved is None:
+                    return None, JSONResponse({"error": root_err}, status_code=400)
+                parsed["project_root"] = str(resolved)
+                explicit_slug = body.get("project_slug") if "project_slug" in body else ""
+                if explicit_slug is None:
+                    explicit_slug = ""
+                if not isinstance(explicit_slug, str):
+                    return None, JSONResponse({"error": "project_slug must be a string"}, status_code=400)
+                try:
+                    parsed["project_slug"] = derive_project_slug(resolved, explicit_slug)
+                except ValueError as exc:
+                    return None, JSONResponse({"error": str(exc)}, status_code=400)
+        elif "project_slug" in body and not creating:
+            slug = body.get("project_slug")
+            if not isinstance(slug, str):
+                return None, JSONResponse({"error": "project_slug must be a string"}, status_code=400)
+            parsed["project_slug"] = slug
+        if "relay_mode" in body:
+            mode = body.get("relay_mode")
+            if mode not in VALID_RELAY_MODES:
+                return None, JSONResponse({"error": "invalid relay_mode"}, status_code=400)
+            parsed["relay_mode"] = mode
+        if "hands_target" in body:
+            target, target_err = validate_hands_target(body.get("hands_target"))
+            if target is None:
+                return None, JSONResponse({"error": target_err}, status_code=400)
+            parsed["hands_target"] = target
+        if "force_rebind" in body:
+            if not isinstance(body.get("force_rebind"), bool):
+                return None, JSONResponse({"error": "force_rebind must be a boolean"}, status_code=400)
+            parsed["force_rebind"] = body["force_rebind"]
+        return parsed, None
+
     async def index(_request: Request) -> FileResponse:
         return FileResponse(
             _DIR / "static" / "index.html",
@@ -417,12 +576,19 @@ def create_app(
         return JSONResponse({"ok": True, "mode": "acp-chat"})

     async def session_info(request: Request) -> JSONResponse:
-        user = _current_user(request)
-        if not user:
+        principal, auth_err = _authenticate(request)
+        if auth_err is not None:
+            # Forwarded Bearer tokens fail closed with 403 instead of a generic 401.
+            if auth_err.status_code == 403:
+                return auth_err
             return JSONResponse({"authenticated": False}, status_code=401)
-        return JSONResponse({"authenticated": True, "username": user})
+        assert principal is not None
+        return JSONResponse({"authenticated": True, "username": principal["username"]})

     async def login(request: Request) -> JSONResponse:
+        ok, csrf_err = check_same_origin_request(request.headers)
+        if not ok:
+            return JSONResponse({"error": csrf_err}, status_code=403)
         body = await _read_json_object(request)
         if body is None:
             return JSONResponse({"error": "invalid json"}, status_code=400)
@@ -455,6 +621,11 @@ def create_app(
         return resp

     async def logout(request: Request) -> JSONResponse:
+        _principal, auth_err = _require_auth(request, check_csrf=True)
+        if auth_err is not None and request.cookies.get(SESSION_COOKIE):
+            # Logout still clears a present cookie after a CSRF failure would be unsafe;
+            # reject cross-origin logout attempts.
+            return auth_err
         token = request.cookies.get(SESSION_COOKIE)
         if token:
             store.delete_session(hash_session_token(token))
@@ -463,18 +634,21 @@ def create_app(
         return resp

     async def list_harnesses(request: Request) -> JSONResponse:
-        if not _current_user(request):
-            return JSONResponse({"error": "unauthorized"}, status_code=401)
+        _principal, auth_err = _require_auth(request, scope="read")
+        if auth_err is not None:
+            return auth_err
         return JSONResponse({"harnesses": acp_bridge.list_harnesses()})

     async def list_sessions(request: Request) -> JSONResponse:
-        if not _current_user(request):
-            return JSONResponse({"error": "unauthorized"}, status_code=401)
+        _principal, auth_err = _require_auth(request, scope="read")
+        if auth_err is not None:
+            return auth_err
         return JSONResponse({"sessions": store.list_chat_sessions()})

     async def create_session(request: Request) -> JSONResponse:
-        if not _current_user(request):
-            return JSONResponse({"error": "unauthorized"}, status_code=401)
+        _principal, auth_err = _require_auth(request, scope="chat", check_csrf=True)
+        if auth_err is not None:
+            return auth_err
         body = await _read_json_object(request, allow_empty=True)
         if body is None:
             return JSONResponse({"error": "invalid json"}, status_code=400)
@@ -491,6 +665,9 @@ def create_app(
                     and v.strip()
                 ):
                     saved_config[k.strip()] = v.strip()
+        binding, bind_err = _parse_binding_payload(body, creating=True)
+        if bind_err is not None:
+            return bind_err
         local_id = f"chat_{uuid.uuid4().hex[:12]}"
         try:
             acp_sid, config_options = await acp_bridge.open_session(
@@ -507,20 +684,36 @@ def create_app(
         commands = acp_bridge.get_available_commands(local_id)
         if commands:
             sess_meta["commands"] = commands
-        sess = store.create_chat_session(
-            harness=harness,
-            title=title or f"{harness} chat",
-            acp_session_id=acp_sid,
-            config_options=config_options,
-            selected_config=merged_selected,
-            meta=sess_meta,
-            session_id=local_id,
-        )
+        try:
+            sess = store.create_chat_session(
+                harness=harness,
+                title=title or f"{harness} chat",
+                acp_session_id=acp_sid,
+                config_options=config_options,
+                selected_config=merged_selected,
+                meta=sess_meta,
+                session_id=local_id,
+                project_root=str((binding or {}).get("project_root") or ""),
+                project_slug=str((binding or {}).get("project_slug") or ""),
+                relay_mode=str((binding or {}).get("relay_mode") or "manual"),
+                hands_target=(binding or {}).get("hands_target") or {},
+                force_rebind=bool((binding or {}).get("force_rebind")),
+            )
+        except ProjectBindingConflictError as exc:
+            await acp_bridge.close_session(local_id)
+            return JSONResponse(
+                {
+                    "error": "project_root already bound",
+                    "existing_session_id": exc.existing_session_id,
+                },
+                status_code=409,
+            )
         return JSONResponse({"session": sess, "commands": commands}, status_code=201)

     async def get_session(request: Request) -> JSONResponse:
-        if not _current_user(request):
-            return JSONResponse({"error": "unauthorized"}, status_code=401)
+        _principal, auth_err = _require_auth(request, scope="read")
+        if auth_err is not None:
+            return auth_err
         sid = str(request.path_params.get("session_id") or "")
         sess = store.get_chat_session(sid)
         if sess is None:
@@ -585,8 +778,9 @@ def create_app(

     async def list_session_messages(request: Request) -> JSONResponse:
         """Serve paginated historical or delta messages for one authenticated session."""
-        if not _current_user(request):
-            return JSONResponse({"error": "unauthorized"}, status_code=401)
+        _principal, auth_err = _require_auth(request, scope="read")
+        if auth_err is not None:
+            return auth_err
         sid = str(request.path_params.get("session_id") or "")
         if store.get_chat_session(sid) is None:
             return JSONResponse({"error": "not found"}, status_code=404)
@@ -628,9 +822,10 @@ def create_app(
         return JSONResponse(page)

     async def patch_session(request: Request) -> JSONResponse:
-        """Update session title, pinned flag, or archived flag with strict validation."""
-        if not _current_user(request):
-            return JSONResponse({"error": "unauthorized"}, status_code=401)
+        """Update session title, pinned flag, archived flag, or project binding."""
+        _principal, auth_err = _require_auth(request, scope="chat", check_csrf=True)
+        if auth_err is not None:
+            return auth_err
         sid = str(request.path_params.get("session_id") or "")
         body = await _read_json_object(request)
         if body is None:
@@ -667,23 +862,47 @@ def create_app(
                 )
             new_archived = body["archived"]

-        if new_title is None and new_pinned is None and new_archived is None:
+        binding, bind_err = _parse_binding_payload(body, creating=False)
+        if bind_err is not None:
+            return bind_err
+
+        if (
+            new_title is None
+            and new_pinned is None
+            and new_archived is None
+            and not binding
+        ):
             return JSONResponse({"error": "no valid fields to update"}, status_code=400)

-        updated = store.update_chat_session(
-            sid,
-            title=new_title,
-            pinned=new_pinned,
-            archived=new_archived,
-            touch_updated=False,
-        )
+        try:
+            updated = store.update_chat_session(
+                sid,
+                title=new_title,
+                pinned=new_pinned,
+                archived=new_archived,
+                touch_updated=False,
+                project_root=None if "project_root" not in (binding or {}) else binding.get("project_root"),
+                project_slug=None if "project_slug" not in (binding or {}) else binding.get("project_slug"),
+                relay_mode=None if "relay_mode" not in (binding or {}) else binding.get("relay_mode"),
+                hands_target=None if "hands_target" not in (binding or {}) else binding.get("hands_target"),
+                force_rebind=bool((binding or {}).get("force_rebind")),
+            )
+        except ProjectBindingConflictError as exc:
+            return JSONResponse(
+                {
+                    "error": "project_root already bound",
+                    "existing_session_id": exc.existing_session_id,
+                },
+                status_code=409,
+            )
         if updated is None:
             return JSONResponse({"error": "not found"}, status_code=404)
         return JSONResponse({"ok": True, "session": updated})

     async def delete_session(request: Request) -> JSONResponse:
-        if not _current_user(request):
-            return JSONResponse({"error": "unauthorized"}, status_code=401)
+        _principal, auth_err = _require_auth(request, scope="chat", check_csrf=True)
+        if auth_err is not None:
+            return auth_err
         sid = str(request.path_params.get("session_id") or "")
         task = active_turns.pop(sid, None)
         if task is not None and not task.done():
@@ -697,8 +916,10 @@ def create_app(
         return JSONResponse({"ok": True})

     async def send_prompt(request: Request) -> JSONResponse:
-        if not _current_user(request):
-            return JSONResponse({"error": "unauthorized"}, status_code=401)
+        principal, auth_err = _require_auth(request, scope="chat", check_csrf=True)
+        if auth_err is not None:
+            return auth_err
+        assert principal is not None
         sid = str(request.path_params.get("session_id") or "")
         sess = store.get_chat_session(sid)
         if sess is None:
@@ -710,6 +931,16 @@ def create_app(
         if body is None:
             return JSONResponse({"error": "invalid json"}, status_code=400)

+        requested_sender = body.get("sender")
+        if principal["kind"] == "bearer":
+            if requested_sender == "manager":
+                return JSONResponse(
+                    {"error": "bearer tokens cannot send as manager"}, status_code=403
+                )
+            sender = "relay" if requested_sender == "relay" else "hands"
+        else:
+            sender = "manager"
+
         raw_text = body.get("text")
         if raw_text is not None and not isinstance(raw_text, str):
             return JSONResponse({"error": "invalid text"}, status_code=400)
@@ -789,7 +1020,16 @@ def create_app(
             }
             for a in attachments
         ]
-        user_msg = store.append_message(sid, "user", user_text, pastes=stored_chips)
+        user_msg = store.append_message(
+            sid, "user", user_text, pastes=stored_chips, sender=sender
+        )
+        turn = store.create_relay_turn(
+            session_id=sid,
+            user_message_id=user_msg["message_id"],
+            sender=sender,
+            status="running",
+        )
+        turn_id = str(turn.get("turn_id") or "")
         if (
             sess["title"].endswith(" chat")
             and user_text.strip()
@@ -817,20 +1057,34 @@ def create_app(
                 except asyncio.CancelledError:
                     raise
                 except Exception as exc:
+                    store.update_relay_turn(
+                        turn_id, status="error", error=str(exc), finished=True
+                    )
                     hub.publish("turn_error", {"session_id": sid, "error": str(exc)})
                     return

                 if store.get_chat_session(sid) is None:
                     return
+                classification = classify_assistant_message(str(result.get("reply") or ""))
                 try:
                     assistant_msg = store.append_message(
                         sid,
                         "assistant",
                         result["reply"],
                         thoughts=result["thoughts"],
+                        sender="system",
+                        gate_state=str(classification.get("kind") or ""),
+                        xml_count=int(classification.get("xml_count") or 0),
                     )
                 except sqlite3.IntegrityError:
                     return
+                store.update_relay_turn(
+                    turn_id,
+                    assistant_message_id=assistant_msg["message_id"],
+                    status="done",
+                    gate_state=str(classification.get("kind") or ""),
+                    finished=True,
+                )

                 synced_cfg = {
                     **saved_cfg,
@@ -844,6 +1098,7 @@ def create_app(
                     selected_config=synced_cfg,
                     meta=turn_meta,
                 )
+                summary = _classification_summary(classification)
                 hub.publish(
                     "done",
                     {
@@ -853,8 +1108,21 @@ def create_app(
                         "config_options": result["config_options"],
                         "meta": (updated_sess or {}).get("meta", turn_meta),
                         "stop_reason": result["stop_reason"],
+                        "turn_id": turn_id,
+                        "classification": summary,
                     },
                 )
+                if classification.get("gate_required") and result.get("stop_reason") != "cancelled":
+                    hub.publish(
+                        "relay_gate",
+                        {
+                            "session_id": sid,
+                            "turn_id": turn_id,
+                            "project_slug": (updated_sess or sess).get("project_slug") or "",
+                            "gate_label": classification.get("gate_label") or "",
+                            "classification": summary,
+                        },
+                    )
             finally:
                 if active_turns.get(sid) is asyncio.current_task():
                     active_turns.pop(sid, None)
@@ -866,13 +1134,15 @@ def create_app(
                 "accepted": True,
                 "session": sess,
                 "user_message": user_msg,
+                "turn_id": turn_id,
             },
             status_code=202,
         )

     async def set_config(request: Request) -> JSONResponse:
-        if not _current_user(request):
-            return JSONResponse({"error": "unauthorized"}, status_code=401)
+        _principal, auth_err = _require_auth(request, scope="chat", check_csrf=True)
+        if auth_err is not None:
+            return auth_err
         sid = str(request.path_params.get("session_id") or "")
         sess = store.get_chat_session(sid)
         if sess is None:
@@ -913,8 +1183,9 @@ def create_app(
         return JSONResponse({"ok": True, "session": updated, "config_options": options})

     async def cancel_turn(request: Request) -> JSONResponse:
-        if not _current_user(request):
-            return JSONResponse({"error": "unauthorized"}, status_code=401)
+        _principal, auth_err = _require_auth(request, scope="chat", check_csrf=True)
+        if auth_err is not None:
+            return auth_err
         sid = str(request.path_params.get("session_id") or "")
         if store.get_chat_session(sid) is None:
             return JSONResponse({"error": "not found"}, status_code=404)
@@ -922,10 +1193,16 @@ def create_app(
         return JSONResponse({"ok": True, "cancelled": cancelled})

     async def sse_events(request: Request) -> StreamingResponse | JSONResponse:
-        if not _current_user(request):
+        _principal, auth_err = _require_auth(request, scope="read")
+        if auth_err is not None:
+            payload = {"error": "unauthorized"}
+            try:
+                payload = json.loads(auth_err.body.decode("utf-8"))
+            except Exception:
+                payload = {"error": "unauthorized"}
             return JSONResponse(
-                {"error": "unauthorized"},
-                status_code=401,
+                payload,
+                status_code=auth_err.status_code,
                 headers={"Cache-Control": "no-store"},
             )
         session_filter = request.query_params.get("session_id") or None
@@ -957,7 +1234,8 @@ def create_app(
                                 queue.get(), timeout=10.0
                             )
                         except asyncio.TimeoutError:
-                            if not _current_user(request):
+                            live, live_err = _require_auth(request, scope="read")
+                            if live_err is not None or live is None:
                                 break
                             yield "event: ping\ndata: {}\n\n"
                             continue
@@ -994,7 +1272,8 @@ def create_app(
                         if len(merged_parts) > 1:
                             payload = {**payload, "text": "".join(merged_parts)}

-                    if not _current_user(request):
+                    live, live_err = _require_auth(request, scope="read")
+                    if live_err is not None or live is None:
                         break
                     yield f"event: {event_name}\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"
             finally:
@@ -1006,6 +1285,252 @@ def create_app(
             headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
         )

+    async def list_tokens(request: Request) -> JSONResponse:
+        _principal, auth_err = _require_auth(
+            request, cookie_only=True, require_explicit_header=True
+        )
+        if auth_err is not None:
+            return auth_err
+        return JSONResponse({"tokens": store.list_api_tokens()})
+
+    async def create_token(request: Request) -> JSONResponse:
+        principal, auth_err = _require_auth(
+            request, cookie_only=True, check_csrf=True, require_explicit_header=True
+        )
+        if auth_err is not None:
+            return auth_err
+        assert principal is not None
+        body = await _read_json_object(request)
+        if body is None:
+            return JSONResponse({"error": "invalid json"}, status_code=400)
+        label = str(body.get("label") or "").strip()
+        if not label or len(label) > 80:
+            return JSONResponse({"error": "label must be 1 to 80 characters"}, status_code=400)
+        raw_scopes = body.get("scopes", ["read", "chat", "relay"])
+        if not isinstance(raw_scopes, list) or not raw_scopes:
+            return JSONResponse({"error": "scopes must be a non-empty list"}, status_code=400)
+        scopes: list[str] = []
+        for item in raw_scopes:
+            if item not in {"read", "chat", "relay"}:
+                return JSONResponse({"error": "invalid token scope"}, status_code=400)
+            if item not in scopes:
+                scopes.append(str(item))
+        raw, token_hash = mint_api_token()
+        record = store.create_api_token(
+            token_hash=token_hash,
+            label=label,
+            scopes=scopes,
+            created_by=str(principal["username"]),
+        )
+        return JSONResponse({"ok": True, "token": raw, "record": record}, status_code=201)
+
+    async def delete_token(request: Request) -> JSONResponse:
+        _principal, auth_err = _require_auth(
+            request, cookie_only=True, check_csrf=True, require_explicit_header=True
+        )
+        if auth_err is not None:
+            return auth_err
+        token_id = str(request.path_params.get("token_id") or "")
+        if not store.revoke_api_token(token_id):
+            return JSONResponse({"error": "not found"}, status_code=404)
+        return JSONResponse({"ok": True})
+
+    async def list_projects(request: Request) -> JSONResponse:
+        _principal, auth_err = _require_auth(request, scope="read")
+        if auth_err is not None:
+            return auth_err
+        return JSONResponse({"projects": store.list_bound_projects()})
+
+    async def resolve_project(request: Request) -> JSONResponse:
+        _principal, auth_err = _require_auth(request, scope="read")
+        if auth_err is not None:
+            return auth_err
+        raw_root = request.query_params.get("project_root")
+        resolved, root_err = validate_project_root(raw_root)
+        if resolved is None:
+            return JSONResponse({"error": root_err}, status_code=400)
+        sess = store.resolve_project_session(str(resolved))
+        if sess is None:
+            return JSONResponse({"error": "project_root is unbound"}, status_code=404)
+        sid = sess["session_id"]
+        in_flight = sid in active_turns and not active_turns[sid].done()
+        return JSONResponse(
+            {
+                "session": sess,
+                "relay_status": {
+                    "relay_mode": sess.get("relay_mode"),
+                    "in_flight": in_flight,
+                    "project_slug": sess.get("project_slug"),
+                },
+                "active_gate": _active_gate_for_session(sid),
+            }
+        )
+
+    async def get_turn(request: Request) -> JSONResponse:
+        _principal, auth_err = _require_auth(request, scope="read")
+        if auth_err is not None:
+            return auth_err
+        sid = str(request.path_params.get("session_id") or "")
+        turn_id = str(request.path_params.get("turn_id") or "")
+        if store.get_chat_session(sid) is None:
+            return JSONResponse({"error": "not found"}, status_code=404)
+        turn = store.get_relay_turn(turn_id)
+        if turn is None or turn.get("session_id") != sid:
+            return JSONResponse({"error": "not found"}, status_code=404)
+        assistant = None
+        classification = None
+        xml_blocks: list[dict[str, str]] = []
+        amid = str(turn.get("assistant_message_id") or "")
+        if amid:
+            assistant = store.get_message(amid)
+            if assistant is not None:
+                classification = classify_assistant_message(str(assistant.get("content") or ""))
+                xml_blocks = list(classification.get("xml_blocks") or [])
+        return JSONResponse(
+            {
+                "turn": turn,
+                "assistant_message": assistant,
+                "classification": classification,
+                "xml_blocks": xml_blocks,
+            }
+        )
+
+    async def get_message(request: Request) -> JSONResponse:
+        _principal, auth_err = _require_auth(request, scope="read")
+        if auth_err is not None:
+            return auth_err
+        sid = str(request.path_params.get("session_id") or "")
+        mid = str(request.path_params.get("message_id") or "")
+        if store.get_chat_session(sid) is None:
+            return JSONResponse({"error": "not found"}, status_code=404)
+        msg = store.get_message(mid)
+        if msg is None or msg.get("session_id") != sid:
+            return JSONResponse({"error": "not found"}, status_code=404)
+        classification = None
+        xml_blocks: list[dict[str, str]] = []
+        if msg.get("role") == "assistant":
+            classification = classify_assistant_message(str(msg.get("content") or ""))
+            xml_blocks = list(classification.get("xml_blocks") or [])
+        return JSONResponse(
+            {"message": msg, "classification": classification, "xml_blocks": xml_blocks}
+        )
+
+    async def get_relay(request: Request) -> JSONResponse:
+        _principal, auth_err = _require_auth(request, scope="read")
+        if auth_err is not None:
+            return auth_err
+        sid = str(request.path_params.get("session_id") or "")
+        sess = store.get_chat_session(sid)
+        if sess is None:
+            return JSONResponse({"error": "not found"}, status_code=404)
+        return JSONResponse(
+            {
+                "session_id": sid,
+                "project_root": sess.get("project_root") or "",
+                "project_slug": sess.get("project_slug") or "",
+                "relay_mode": sess.get("relay_mode") or "manual",
+                "hands_target": sess.get("hands_target") or {},
+                "active_gate": _active_gate_for_session(sid),
+                "handoffs": store.list_relay_handoffs(sid),
+            }
+        )
+
+    async def export_relay(request: Request) -> JSONResponse:
+        _principal, auth_err = _require_auth(
+            request, scope="relay", check_csrf=True, require_explicit_header=True
+        )
+        if auth_err is not None:
+            return auth_err
+        sid = str(request.path_params.get("session_id") or "")
+        sess = store.get_chat_session(sid)
+        if sess is None:
+            return JSONResponse({"error": "not found"}, status_code=404)
+        if not (sess.get("project_root") or "").strip():
+            return JSONResponse({"error": "session is unbound"}, status_code=400)
+        body = await _read_json_object(request, allow_empty=True)
+        if body is None:
+            return JSONResponse({"error": "invalid json"}, status_code=400)
+        messages = store.list_messages(sid)
+        message_id = str(body.get("message_id") or "").strip()
+        target = None
+        if message_id:
+            target = store.get_message(message_id)
+            if target is None or target.get("session_id") != sid:
+                return JSONResponse({"error": "message not found"}, status_code=404)
+        else:
+            for msg in reversed(messages):
+                if msg.get("role") == "assistant":
+                    target = msg
+                    break
+        if target is None or target.get("role") != "assistant":
+            return JSONResponse({"error": "no assistant message to export"}, status_code=400)
+        classification = classify_assistant_message(str(target.get("content") or ""))
+        if not classification.get("xml_blocks"):
+            return JSONResponse({"error": "assistant message has no Hands XML"}, status_code=409)
+        ok, reason, approved_by = verify_export_provenance(
+            classification, messages, str(target.get("message_id") or "")
+        )
+        if not ok:
+            return JSONResponse({"error": reason}, status_code=409)
+        xml_text = "\n\n".join(block["xml"] for block in classification["xml_blocks"])
+        handoff_id = f"hoff_{uuid.uuid4().hex[:12]}"
+        try:
+            delivered = delivery.deliver(
+                project_root=Path(str(sess["project_root"])),
+                handoff_id=handoff_id,
+                xml_text=xml_text,
+                metadata={
+                    "session_id": sid,
+                    "message_id": target["message_id"],
+                    "kind": classification.get("kind"),
+                },
+            )
+        except PermissionError as exc:
+            return JSONResponse({"error": str(exc)}, status_code=403)
+        except ValueError as exc:
+            return JSONResponse({"error": str(exc)}, status_code=400)
+        handoff = store.create_relay_handoff(
+            session_id=sid,
+            message_id=str(target["message_id"]),
+            project_root=str(sess["project_root"]),
+            kind=str(classification.get("kind") or ""),
+            status="exported",
+            inbox_path=str(delivered.get("inbox_path") or ""),
+            approved_by_message_id=str(approved_by or ""),
+            handoff_id=handoff_id,
+        )
+        return JSONResponse(
+            {
+                "ok": True,
+                "handoff": handoff,
+                "inbox_relpath": delivered.get("inbox_relpath"),
+                "trigger_text": delivered.get("trigger_text"),
+            }
+        )
+
+    async def ack_relay(request: Request) -> JSONResponse:
+        _principal, auth_err = _require_auth(
+            request, scope="relay", check_csrf=True, require_explicit_header=True
+        )
+        if auth_err is not None:
+            return auth_err
+        sid = str(request.path_params.get("session_id") or "")
+        if store.get_chat_session(sid) is None:
+            return JSONResponse({"error": "not found"}, status_code=404)
+        body = await _read_json_object(request)
+        if body is None:
+            return JSONResponse({"error": "invalid json"}, status_code=400)
+        handoff_id = str(body.get("handoff_id") or "").strip()
+        status = str(body.get("status") or "").strip()
+        error = str(body.get("error") or "")
+        if status not in {"acked", "failed"}:
+            return JSONResponse({"error": "invalid status"}, status_code=400)
+        existing = store.get_relay_handoff(handoff_id)
+        if existing is None or existing.get("session_id") != sid:
+            return JSONResponse({"error": "not found"}, status_code=404)
+        updated = store.ack_relay_handoff(handoff_id, status=status, error=error)
+        return JSONResponse({"ok": True, "handoff": updated})
+
     @asynccontextmanager
     async def lifespan(_app: Starlette):
         try:
@@ -1051,6 +1576,28 @@ def create_app(
             Route("/api/sessions/{session_id}/prompt", send_prompt, methods=["POST"]),
             Route("/api/sessions/{session_id}/config", set_config, methods=["POST"]),
             Route("/api/sessions/{session_id}/cancel", cancel_turn, methods=["POST"]),
+            Route("/api/tokens", list_tokens, methods=["GET"]),
+            Route("/api/tokens", create_token, methods=["POST"]),
+            Route("/api/tokens/{token_id}", delete_token, methods=["DELETE"]),
+            Route("/api/projects", list_projects, methods=["GET"]),
+            Route("/api/projects/resolve", resolve_project, methods=["GET"]),
+            Route(
+                "/api/sessions/{session_id}/turns/{turn_id}",
+                get_turn,
+                methods=["GET"],
+            ),
+            Route(
+                "/api/sessions/{session_id}/messages/{message_id}",
+                get_message,
+                methods=["GET"],
+            ),
+            Route("/api/sessions/{session_id}/relay", get_relay, methods=["GET"]),
+            Route(
+                "/api/sessions/{session_id}/relay/export",
+                export_relay,
+                methods=["POST"],
+            ),
+            Route("/api/sessions/{session_id}/relay/ack", ack_relay, methods=["POST"]),
             Route("/api/events", sse_events, methods=["GET"]),
             Route("/events", sse_events, methods=["GET"]),
         ],
@@ -1061,10 +1608,86 @@ def create_app(
     app.state.user_store = user_store
     app.state.active_turns = active_turns
     app.state.audio_transcoder = transcoder
+    app.state.delivery_port = delivery
     app.add_middleware(_SecurityHeadersMiddleware)
     return app


+def _active_usernames(users_path: Path) -> list[str]:
+    """Return enabled usernames from planner-users.json, or an empty list."""
+    data = UserStore(users_path).load()
+    if not data.get("auth_enabled"):
+        return []
+    names: list[str] = []
+    for user in data.get("users") or []:
+        if isinstance(user, dict) and user.get("enabled") is not False:
+            name = str(user.get("username") or "").strip()
+            if name:
+                names.append(name)
+    return names
+
+
+def _write_secret_file(path: Path, raw_token: str) -> None:
+    """Atomically write a 0600 token file and refuse symlink targets."""
+    if path.exists() and path.is_symlink():
+        raise SystemExit("Refusing to write token to a symlink")
+    path.parent.mkdir(parents=True, exist_ok=True)
+    tmp = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
+    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
+    fd = os.open(str(tmp), flags, 0o600)
+    try:
+        os.write(fd, (raw_token + "\n").encode("utf-8"))
+        os.fsync(fd)
+    finally:
+        os.close(fd)
+    os.replace(str(tmp), str(path))
+    os.chmod(path, 0o600)
+
+
+def _create_token_cli(
+    *,
+    label: str,
+    scopes_raw: str,
+    token_user: str | None,
+    out_file: Path | None,
+    db_path: Path | None,
+    users_path: Path | None,
+) -> None:
+    """Mint one API token and exit without starting Uvicorn."""
+    resolved_users = users_path or _default_users_path()
+    active = _active_usernames(resolved_users)
+    if token_user:
+        if token_user not in active:
+            raise SystemExit("token user is missing, disabled, or auth is off")
+        created_by = token_user
+    elif len(active) == 1:
+        created_by = active[0]
+    else:
+        raise SystemExit("token user is ambiguous; pass --token-user")
+    scopes = [part.strip() for part in scopes_raw.split(",") if part.strip()]
+    if not scopes or any(scope not in {"read", "chat", "relay"} for scope in scopes):
+        raise SystemExit("invalid --token-scopes")
+    store = ViewerStore(db_path or _default_db_path())
+    try:
+        raw, token_hash = mint_api_token()
+        record = store.create_api_token(
+            token_hash=token_hash,
+            label=label,
+            scopes=scopes,
+            created_by=created_by,
+        )
+    finally:
+        store.close()
+    if out_file is not None:
+        _write_secret_file(out_file, raw)
+        print(
+            f"token_id={record['token_id']} label={record['label']} "
+            f"user={created_by} scopes={','.join(scopes)} out_file={out_file}"
+        )
+        return
+    print(raw)
+
+
 def main() -> None:
     parser = argparse.ArgumentParser(description="Loopback ACP Brain chat server")
     parser.add_argument("--host", default="127.0.0.1")
@@ -1072,7 +1695,21 @@ def main() -> None:
     parser.add_argument("--db-path", type=Path, default=None)
     parser.add_argument("--users-path", type=Path, default=None)
     parser.add_argument("--secure-cookies", action="store_true")
+    parser.add_argument("--create-token", default=None, metavar="LABEL")
+    parser.add_argument("--token-scopes", default="read,chat,relay")
+    parser.add_argument("--token-user", default=None)
+    parser.add_argument("--out-file", type=Path, default=None)
     args = parser.parse_args()
+    if args.create_token:
+        _create_token_cli(
+            label=str(args.create_token),
+            scopes_raw=str(args.token_scopes),
+            token_user=args.token_user,
+            out_file=args.out_file,
+            db_path=args.db_path,
+            users_path=args.users_path,
+        )
+        raise SystemExit(0)
     if args.host not in {"127.0.0.1", "::1", "localhost"}:
         raise SystemExit("Refusing non-loopback bind; tunnel handles external TLS.")
     app = create_app(
diff --git a/brain-viewer/static/index.html b/brain-viewer/static/index.html
index ca60c94..0a2cd8a 100644
--- a/brain-viewer/static/index.html
+++ b/brain-viewer/static/index.html
@@ -30,8 +30,8 @@
       integrity="sha384-XGjxtQfXaH2tnPFa9x+ruJTuLE3Aa6LhHSWRr1XeTyhezb4abCG4ccI5AkVDxqC+"
       crossorigin="anonymous"
     />
-    <link rel="stylesheet" href="/composer/theme.css?v=17" />
-    <link rel="stylesheet" href="/static/viewer.css?v=17" />
+    <link rel="stylesheet" href="/composer/theme.css?v=18" />
+    <link rel="stylesheet" href="/static/viewer.css?v=18" />
   </head>
   <body>
     <main class="app-root">
@@ -317,6 +317,19 @@
                 <i class="bi bi-bell" aria-hidden="true"></i>
                 <span class="sr-only">Alerts</span>
               </button>
+              <button
+                type="button"
+                id="btn-relay-settings"
+                class="btn btn-sm header-btn btn-icon-only"
+                title="Project and Relay settings"
+                aria-label="Project & Relay settings"
+                aria-haspopup="dialog"
+                aria-expanded="false"
+                aria-controls="relay-popover"
+              >
+                <i class="bi bi-link-45deg" aria-hidden="true"></i>
+                <span class="sr-only">Project & Relay settings</span>
+              </button>
               <button
                 type="button"
                 id="btn-theme-toggle"
@@ -340,6 +353,14 @@
               </button>
             </div>
           </header>
+          <div
+            id="relay-status-bar"
+            class="relay-status-bar"
+            aria-live="polite"
+          >
+            <span id="relay-project-badge" class="relay-project-badge">Manual · Unbound</span>
+            <span id="relay-gate-badge" class="relay-gate-badge" hidden></span>
+          </div>
           <div
             id="notify-popover"
             class="notify-popover"
@@ -379,6 +400,46 @@
               Send test notification
             </button>
           </div>
+          <div
+            id="relay-popover"
+            class="relay-popover"
+            role="dialog"
+            aria-label="Project binding and Relay settings"
+            hidden
+          >
+            <label for="relay-project-root">Project root</label>
+            <input id="relay-project-root" type="text" autocomplete="off" spellcheck="false" />
+            <label for="relay-mode-select">Relay mode</label>
+            <select id="relay-mode-select">
+              <option value="manual">manual</option>
+              <option value="assisted">assisted</option>
+              <option value="auto">auto</option>
+            </select>
+            <label for="relay-tmux-session">tmux session</label>
+            <input id="relay-tmux-session" type="text" autocomplete="off" spellcheck="false" />
+            <label for="relay-hands-cli">Hands CLI</label>
+            <select id="relay-hands-cli">
+              <option value="">(default)</option>
+              <option value="cursor-hands">cursor-hands</option>
+              <option value="agy-hands">agy-hands</option>
+              <option value="oc-hands">oc-hands</option>
+              <option value="grok-hands">grok-hands</option>
+              <option value="gemini-hands">gemini-hands</option>
+            </select>
+            <label class="relay-toggle">
+              <input type="checkbox" id="relay-auto-spawn" />
+              <span>Auto-spawn Hands</span>
+            </label>
+            <label class="relay-toggle">
+              <input type="checkbox" id="relay-telegram-ping" />
+              <span>Telegram ping</span>
+            </label>
+            <p id="relay-error" class="relay-error" role="status" aria-live="polite" hidden></p>
+            <button type="button" id="btn-relay-save" class="btn btn-sm header-btn">Save binding</button>
+            <button type="button" id="btn-relay-unbind" class="btn btn-sm header-btn">Unbind</button>
+            <button type="button" id="btn-relay-create-token" class="btn btn-sm header-btn">Create API token</button>
+            <input id="relay-token-output" type="text" readonly hidden />
+          </div>
           <div
             id="bv-a11y-status"
             class="sr-only"
@@ -675,14 +736,14 @@
       </section>
     </main>

-    <script src="/composer/openui-preview.js?v=17"></script>
-    <script src="/static/safe-markdown.js?v=17"></script>
-    <script src="/static/segmenter.js?v=17"></script>
+    <script src="/composer/openui-preview.js?v=18"></script>
+    <script src="/static/safe-markdown.js?v=18"></script>
+    <script src="/static/segmenter.js?v=18"></script>
     <script
       src="https://cdn.jsdelivr.net/npm/mermaid@12.4.1/dist/mermaid.min.js"
       integrity="sha384-z0cuOi4jvuyyFKlaE/uufTDT1IuX+FasUgwIYWcQpTQbzihEruzZs4waB7YMxREO"
       crossorigin="anonymous"
     ></script>
-    <script src="/static/viewer.js?v=17"></script>
+    <script src="/static/viewer.js?v=18"></script>
   </body>
 </html>
diff --git a/brain-viewer/static/viewer.css b/brain-viewer/static/viewer.css
index a9c8f58..4fc56bd 100644
--- a/brain-viewer/static/viewer.css
+++ b/brain-viewer/static/viewer.css
@@ -1405,7 +1405,8 @@ a:focus-visible {

 .chat-workspace.focus-mode .inbox-sidebar,
 .chat-workspace.focus-mode .app-header,
-.chat-workspace.focus-mode .acp-meta-bar {
+.chat-workspace.focus-mode .acp-meta-bar,
+.chat-workspace.focus-mode .relay-status-bar {
   display: none;
 }

@@ -1714,12 +1715,114 @@ a:focus-visible {
 @media (pointer: coarse) {
   .notify-popover .header-btn,
   .notify-toggle,
-  #btn-notify-settings {
+  #btn-notify-settings,
+  #btn-relay-settings,
+  .btn-relay-export {
     min-height: 44px;
     min-width: 44px;
   }
 }

+#relay-status-bar,
+.relay-status-bar {
+  align-items: center;
+  background: var(--gd-bg, #0b0e14);
+  border-block-end: 1px solid var(--gd-border, #263141);
+  display: flex;
+  flex-wrap: wrap;
+  gap: 0.45rem;
+  padding: 0.28rem 0.9rem;
+}
+
+.relay-project-badge,
+.relay-gate-badge {
+  background: var(--gd-surface, #141a23);
+  border: 1px solid var(--gd-border, #263141);
+  border-radius: 999px;
+  color: var(--gd-text, #e6ebf2);
+  display: inline-flex;
+  font-size: 0.76rem;
+  padding: 0.12rem 0.55rem;
+}
+
+.relay-project-badge.is-active {
+  border-color: var(--gd-info, #7dd3fc);
+  color: var(--gd-accent, #5eead4);
+}
+
+.relay-project-badge.is-error,
+.relay-gate-badge.is-error {
+  border-color: var(--gd-danger, #f87171);
+  color: var(--gd-danger, #f87171);
+}
+
+.relay-gate-badge {
+  border-color: var(--gd-warning, #fbbf24);
+  color: var(--gd-warning, #fbbf24);
+}
+
+.relay-gate-badge[hidden] {
+  display: none;
+}
+
+.relay-popover {
+  background: var(--gd-surface, #141a23);
+  border: 1px solid var(--gd-border, #263141);
+  border-radius: 0.5rem;
+  box-shadow: var(--bs-box-shadow-lg, 0 12px 30px rgba(0, 0, 0, 0.28));
+  color: var(--gd-text, #e6ebf2);
+  display: flex;
+  flex-direction: column;
+  gap: 0.4rem;
+  margin: 0.4rem 0.75rem 0;
+  max-width: min(320px, calc(100vw - 16px));
+  padding: 0.7rem 0.8rem;
+  position: fixed;
+  right: 0.75rem;
+  top: 3.5rem;
+  z-index: 41;
+}
+
+.relay-popover[hidden] {
+  display: none;
+}
+
+.relay-popover label,
+.relay-toggle {
+  color: var(--gd-muted, #8c99ab);
+  font-size: 0.82rem;
+}
+
+.relay-popover input[type="text"],
+.relay-popover select {
+  background: var(--gd-bg, #0b0e14);
+  border: 1px solid var(--gd-border, #263141);
+  border-radius: 0.35rem;
+  color: var(--gd-text, #e6ebf2);
+  min-height: 32px;
+  padding: 0.25rem 0.4rem;
+}
+
+.relay-error {
+  color: var(--gd-danger, #f87171);
+  font-size: 0.82rem;
+  margin: 0;
+}
+
+.relay-error[hidden] {
+  display: none;
+}
+
+.btn-relay-export {
+  min-height: 32px;
+  min-width: 32px;
+}
+
+.btn-relay-export.is-error {
+  border-color: var(--gd-danger, #f87171);
+  color: var(--gd-danger, #f87171);
+}
+
 /* Auto-RTL prose (Persian/Arabic) with isolated LTR technical blocks. */
 [dir="rtl"] {
   font-family:
diff --git a/brain-viewer/static/viewer.js b/brain-viewer/static/viewer.js
index 9c919d5..2b6961b 100644
--- a/brain-viewer/static/viewer.js
+++ b/brain-viewer/static/viewer.js
@@ -81,6 +81,22 @@
   var btnThemeToggleEl = document.getElementById("btn-theme-toggle");
   var btnNotifySettingsEl = document.getElementById("btn-notify-settings");
   var notifyPopoverEl = document.getElementById("notify-popover");
+  var btnRelaySettingsEl = document.getElementById("btn-relay-settings");
+  var relayPopoverEl = document.getElementById("relay-popover");
+  var relayStatusBarEl = document.getElementById("relay-status-bar");
+  var relayProjectBadgeEl = document.getElementById("relay-project-badge");
+  var relayGateBadgeEl = document.getElementById("relay-gate-badge");
+  var relayProjectRootEl = document.getElementById("relay-project-root");
+  var relayModeSelectEl = document.getElementById("relay-mode-select");
+  var relayTmuxSessionEl = document.getElementById("relay-tmux-session");
+  var relayHandsCliEl = document.getElementById("relay-hands-cli");
+  var relayAutoSpawnEl = document.getElementById("relay-auto-spawn");
+  var relayTelegramPingEl = document.getElementById("relay-telegram-ping");
+  var relayErrorEl = document.getElementById("relay-error");
+  var btnRelaySaveEl = document.getElementById("btn-relay-save");
+  var btnRelayUnbindEl = document.getElementById("btn-relay-unbind");
+  var btnRelayCreateTokenEl = document.getElementById("btn-relay-create-token");
+  var relayTokenOutputEl = document.getElementById("relay-token-output");
   var notifyPermissionStatusEl = document.getElementById("notify-permission-status");
   var btnNotifyPermissionEl = document.getElementById("btn-notify-permission");
   var toggleNotifyEnabledEl = document.getElementById("toggle-notify-enabled");
@@ -750,6 +766,254 @@
     if (btnNotifySettingsEl) btnNotifySettingsEl.setAttribute("aria-expanded", "false");
   }

+  var activeRelaySession = null;
+  var activeRelayGate = null;
+  var relayExportBusy = false;
+
+  /** Close the Project & Relay popover and wipe a one-time minted token. */
+  function closeRelayPopover(opts) {
+    if (relayPopoverEl) relayPopoverEl.hidden = true;
+    if (btnRelaySettingsEl) btnRelaySettingsEl.setAttribute("aria-expanded", "false");
+    if (opts && opts.wipeToken && relayTokenOutputEl) {
+      relayTokenOutputEl.value = "";
+      relayTokenOutputEl.hidden = true;
+    }
+  }
+
+  /** Toggle the Project & Relay popover from the header bind trigger. */
+  function toggleRelayPopover() {
+    if (!relayPopoverEl) return;
+    var opening = relayPopoverEl.hidden !== false;
+    if (opening) closeNotifyPopover();
+    relayPopoverEl.hidden = !opening;
+    if (btnRelaySettingsEl) btnRelaySettingsEl.setAttribute("aria-expanded", opening ? "true" : "false");
+    if (opening) fillRelayForm(activeRelaySession);
+  }
+
+  /** Copy the active session binding into the popover fields using text-safe values. */
+  function fillRelayForm(session) {
+    var sess = session || {};
+    var target = sess.hands_target || {};
+    if (relayProjectRootEl) relayProjectRootEl.value = sess.project_root || "";
+    if (relayModeSelectEl) relayModeSelectEl.value = sess.relay_mode || "manual";
+    if (relayTmuxSessionEl) relayTmuxSessionEl.value = target.tmux_session || "";
+    if (relayHandsCliEl) relayHandsCliEl.value = target.hands_cli || "";
+    if (relayAutoSpawnEl) relayAutoSpawnEl.checked = Boolean(target.auto_spawn);
+    if (relayTelegramPingEl) relayTelegramPingEl.checked = Boolean(target.telegram_ping);
+    if (relayErrorEl) {
+      relayErrorEl.hidden = true;
+      relayErrorEl.textContent = "";
+    }
+  }
+
+  /** Show an inline relay error without destroying XML copy actions. */
+  function setRelayError(message) {
+    if (!relayErrorEl) return;
+    var text = String(message || "");
+    relayErrorEl.textContent = text;
+    relayErrorEl.hidden = !text;
+    if (relayProjectBadgeEl && text) {
+      relayProjectBadgeEl.classList.add("is-error");
+      relayProjectBadgeEl.classList.remove("is-active");
+    }
+  }
+
+  /**
+   * Render the Project & Relay strip from session and gate state.
+   * Uses textContent only so Brain labels cannot inject HTML.
+   */
+  function renderRelayStrip(session, classification, inFlight) {
+    if (session) activeRelaySession = session;
+    var sess = activeRelaySession || {};
+    var bound = Boolean(sess.project_root);
+    var mode = sess.relay_mode || "manual";
+    var slug = sess.project_slug || "";
+    var gate = classification || activeRelayGate;
+    if (classification) activeRelayGate = classification;
+    if (relayProjectBadgeEl) {
+      var label = bound ? ((slug || "project") + " · " + mode) : "Manual · Unbound";
+      relayProjectBadgeEl.textContent = label;
+      relayProjectBadgeEl.classList.remove("is-active", "is-error");
+      if (inFlight || relayExportBusy) relayProjectBadgeEl.classList.add("is-active");
+    }
+    if (relayGateBadgeEl) {
+      var gateLabel = gate && gate.gate_required ? String(gate.gate_label || "Action required") : "";
+      relayGateBadgeEl.textContent = gateLabel;
+      relayGateBadgeEl.hidden = !gateLabel;
+    }
+    if (relayStatusBarEl) relayStatusBarEl.hidden = false;
+  }
+
+  /**
+   * Export one assistant Hands XML card into the bound project inbox.
+   * Success copies the one-line trigger pointer. Failures stay inline.
+   */
+  function exportRelayXml(msg, exportBtn) {
+    if (!msg || !activeSessionId) return;
+    if (relayExportBusy) return;
+    var messageId = msg.message_id || "";
+    if (!messageId) return;
+    relayExportBusy = true;
+    renderRelayStrip(activeRelaySession, activeRelayGate, true);
+    if (exportBtn) {
+      exportBtn.disabled = true;
+      if (typeof exportBtn.setAttribute === "function") {
+        exportBtn.setAttribute("aria-busy", "true");
+      }
+    }
+    fetchWithTimeout("/api/sessions/" + encodeURIComponent(activeSessionId) + "/relay/export", {
+      method: "POST",
+      credentials: "same-origin",
+      headers: { "Content-Type": "application/json", "X-Requested-With": "brain-viewer" },
+      body: JSON.stringify({ message_id: messageId }),
+    })
+      .then(parseJsonResponse)
+      .then(function (res) {
+        relayExportBusy = false;
+        renderRelayStrip(activeRelaySession, activeRelayGate, false);
+        if (!res) return;
+        if (!res.ok) {
+          var reason = (res.data && res.data.error) || ("HTTP " + res.status);
+          setRelayError(reason);
+          announceA11y(reason);
+          if (exportBtn) {
+            exportBtn.disabled = false;
+            exportBtn.setAttribute("aria-busy", "false");
+            if (exportBtn.classList) exportBtn.classList.add("is-error");
+          }
+          return;
+        }
+        var trigger = String((res.data && res.data.trigger_text) || "");
+        if (exportBtn) {
+          setButtonIcon(exportBtn, "bi-check2", "Exported", {
+            title: "Exported",
+            ariaLabel: "Exported",
+          });
+          exportBtn.disabled = false;
+          exportBtn.setAttribute("aria-busy", "false");
+          if (exportBtn.classList) exportBtn.classList.remove("is-error");
+        }
+        if (trigger) {
+          copyTextToClipboard(trigger).catch(function () {});
+        }
+        announceA11y("Exported");
+        setRelayError("");
+      })
+      .catch(function () {
+        relayExportBusy = false;
+        renderRelayStrip(activeRelaySession, activeRelayGate, false);
+        setRelayError("Export failed");
+        announceA11y("Export failed");
+        if (exportBtn) {
+          exportBtn.disabled = false;
+          exportBtn.setAttribute("aria-busy", "false");
+          if (exportBtn.classList) exportBtn.classList.add("is-error");
+        }
+      });
+  }
+
+  /** PATCH the active session binding and refresh the relay strip. */
+  function saveRelayBinding(payload) {
+    if (!activeSessionId) {
+      setRelayError("Select a chat before binding a project");
+      return;
+    }
+    fetchWithTimeout("/api/sessions/" + encodeURIComponent(activeSessionId), {
+      method: "PATCH",
+      credentials: "same-origin",
+      headers: { "Content-Type": "application/json", "X-Requested-With": "brain-viewer" },
+      body: JSON.stringify(payload),
+    })
+      .then(parseJsonResponse)
+      .then(function (res) {
+        if (!res) return;
+        if (!res.ok || !res.data.session) {
+          var reason = (res.data && res.data.error) || "Failed to save binding";
+          if (res.status === 409 && res.data && res.data.existing_session_id) {
+            reason = reason + " (" + res.data.existing_session_id + ")";
+          }
+          setRelayError(reason);
+          announceA11y(reason);
+          return;
+        }
+        sessions = sessions.map(function (s) {
+          return s.session_id === res.data.session.session_id ? res.data.session : s;
+        });
+        setRelayError("");
+        renderRelayStrip(res.data.session, activeRelayGate, false);
+        fillRelayForm(res.data.session);
+        announceA11y(res.data.session.project_root ? "Project bound" : "Project unbound");
+        if (activeSessionId) selectSession(activeSessionId);
+      })
+      .catch(function () {
+        setRelayError("Failed to save binding");
+      });
+  }
+
+  /** Bind the Project & Relay popover controls. Missing DOM ids are ignored. */
+  function installBrainRelayUi() {
+    closeRelayPopover({ wipeToken: true });
+    if (btnRelaySettingsEl) {
+      btnRelaySettingsEl.addEventListener("click", function (evt) {
+        if (evt && typeof evt.stopPropagation === "function") evt.stopPropagation();
+        toggleRelayPopover();
+      });
+    }
+    if (btnRelaySaveEl) {
+      btnRelaySaveEl.addEventListener("click", function () {
+        var root = relayProjectRootEl ? String(relayProjectRootEl.value || "").trim() : "";
+        var mode = relayModeSelectEl ? String(relayModeSelectEl.value || "manual") : "manual";
+        var target = {
+          driver: "inbox",
+          tmux_session: relayTmuxSessionEl ? String(relayTmuxSessionEl.value || "").trim() : "",
+          tmux_window: "hands",
+          hands_cli: relayHandsCliEl ? String(relayHandsCliEl.value || "") : "",
+          auto_spawn: Boolean(relayAutoSpawnEl && relayAutoSpawnEl.checked),
+          telegram_ping: Boolean(relayTelegramPingEl && relayTelegramPingEl.checked),
+        };
+        saveRelayBinding({
+          project_root: root,
+          relay_mode: mode,
+          hands_target: target,
+        });
+      });
+    }
+    if (btnRelayUnbindEl) {
+      btnRelayUnbindEl.addEventListener("click", function () {
+        saveRelayBinding({ project_root: "" });
+      });
+    }
+    if (btnRelayCreateTokenEl) {
+      btnRelayCreateTokenEl.addEventListener("click", function () {
+        fetchWithTimeout("/api/tokens", {
+          method: "POST",
+          credentials: "same-origin",
+          headers: { "Content-Type": "application/json", "X-Requested-With": "brain-viewer" },
+          body: JSON.stringify({ label: "browser", scopes: ["read", "chat", "relay"] }),
+        })
+          .then(parseJsonResponse)
+          .then(function (res) {
+            if (!res) return;
+            if (!res.ok || !res.data.token) {
+              var reason = (res.data && res.data.error) || "Token create failed";
+              setRelayError(reason);
+              announceA11y(reason);
+              return;
+            }
+            if (relayTokenOutputEl) {
+              relayTokenOutputEl.hidden = false;
+              relayTokenOutputEl.value = String(res.data.token);
+            }
+            announceA11y("API token created");
+          })
+          .catch(function () {
+            setRelayError("Token create failed");
+          });
+      });
+    }
+    renderRelayStrip(activeRelaySession, activeRelayGate, false);
+  }
+
   /** Toggle the alerts popover from the header button. */
   function toggleNotifyPopover() {
     if (!notifyPopoverEl) return;
@@ -840,6 +1104,9 @@
     if (kind === "turn_error") {
       title = "Brain ACP Chat error";
       body = "Turn failed";
+    } else if (kind === "relay_gate") {
+      title = (data && data.project_slug ? "[" + data.project_slug + "] " : "Brain ACP Chat — ") + ((data && data.gate_label) || "Action required");
+      body = (data && data.gate_label) || "Action required";
     } else if (notifyPreview && data && data.message && data.message.content) {
       body = sanitizeNotifyPreview(data.message.content) || "Reply ready";
     }
@@ -1187,6 +1454,10 @@
     pendingComments = [];
     cancelSessionPin();
     closeNotifyPopover();
+    closeRelayPopover({ wipeToken: true });
+    activeRelaySession = null;
+    activeRelayGate = null;
+    renderRelayStrip(null, null, false);
     clearNotifyTitle();
     renderReviewCommentsTray();
     swipeGesture = null;
@@ -1788,6 +2059,22 @@
         });
         actions.appendChild(toggleBtn);
       }
+
+      var boundRoot = activeRelaySession && activeRelaySession.project_root;
+      if (Number(msg.xml_count || 0) > 0 && boundRoot) {
+        var exportBtn = document.createElement("button");
+        exportBtn.type = "button";
+        exportBtn.className = "msg-action-btn btn-relay-export btn-icon-only";
+        setButtonIcon(exportBtn, "bi-send-arrow-up", "Send to Hands", {
+          title: "Export XML to Hands inbox",
+          ariaLabel: "Export XML to Hands inbox",
+        });
+        exportBtn.addEventListener("click", function (evt) {
+          evt.stopPropagation();
+          exportRelayXml(msg, exportBtn);
+        });
+        actions.appendChild(exportBtn);
+      }
     } else if (msg && msg.role === "user" && content) {
       var copyPrompt = makeCopyButton(content, "Copy");
       copyPrompt.classList.add("msg-action-btn");
@@ -2676,6 +2963,7 @@
         []
     );
     renderSessionMeta(data.session.meta);
+    renderRelayStrip(data.session, null, Boolean(data.in_flight));
     feedEl.replaceChildren();
     clearStreamTimer();
     resetStreamingState();
@@ -3022,7 +3310,19 @@
       var nextMeta = data.meta || (data.session && data.session.meta);
       if (nextMeta) renderSessionMeta(nextMeta);
       maybeScrollToBottom(wasNear);
-      deliverTurnNotification("done", data);
+      if (data.session) renderRelayStrip(data.session, data.classification || null, false);
+      else if (data.classification) renderRelayStrip(activeRelaySession, data.classification, false);
+      // Gate turns get a dedicated relay_gate notification instead of the generic Reply ready ping.
+      if (!(data.classification && data.classification.gate_required === true)) {
+        deliverTurnNotification("done", data);
+      }
+    });
+    es.addEventListener("relay_gate", function (evt) {
+      var data = safeJsonParse(evt.data);
+      if (!data || data.session_id !== activeSessionId) return;
+      renderRelayStrip(activeRelaySession, data.classification || { gate_required: true, gate_label: data.gate_label }, false);
+      if (data.gate_label) announceA11y(String(data.gate_label));
+      deliverTurnNotification("relay_gate", data);
     });
     es.addEventListener("turn_error", function (evt) {
       var data = safeJsonParse(evt.data);
@@ -3076,6 +3376,7 @@
     hideSlashMenu();
     hidePhrasesMenu();
     closeNotifyPopover();
+    closeRelayPopover();
     clearStreamTimer();
     stopReconnectPoll();
     resetStreamingState();
@@ -5466,6 +5767,10 @@
       closeSelectionPopover();
       return;
     }
+    if (relayPopoverEl && relayPopoverEl.hidden === false) {
+      closeRelayPopover();
+      return;
+    }
     if (notifyPopoverEl && notifyPopoverEl.hidden === false) {
       closeNotifyPopover();
       return;
@@ -5609,6 +5914,7 @@
   showThoughts = safeGet(THOUGHT_STORAGE_KEY) === "1";
   toggleThoughtsEl.checked = showThoughts;
   installBrainNotifications();
+  installBrainRelayUi();
   installBrainPwaPrompt();

   fetchWithTimeout("/api/session", { credentials: "same-origin" })
diff --git a/brain-viewer/store.py b/brain-viewer/store.py
index 5387258..dd35e2b 100644
--- a/brain-viewer/store.py
+++ b/brain-viewer/store.py
@@ -13,6 +13,16 @@ from typing import Any
 from clock import Clock, SystemClock

 MAX_SQLITE_INT = (1 << 63) - 1
+LAST_USED_THROTTLE_MS = 60_000
+
+
+class ProjectBindingConflictError(ValueError):
+    """Raised when an active session already owns the requested project_root."""
+
+    def __init__(self, existing_session_id: str) -> None:
+        super().__init__("project_root already bound")
+        self.existing_session_id = existing_session_id
+

 _SCHEMA = """
 PRAGMA journal_mode = WAL;
@@ -29,6 +39,10 @@ CREATE TABLE IF NOT EXISTS chat_sessions (
     meta_json TEXT NOT NULL DEFAULT '{}',
     pinned INTEGER NOT NULL DEFAULT 0,
     archived INTEGER NOT NULL DEFAULT 0,
+    project_root TEXT NOT NULL DEFAULT '',
+    project_slug TEXT NOT NULL DEFAULT '',
+    relay_mode TEXT NOT NULL DEFAULT 'manual',
+    hands_target_json TEXT NOT NULL DEFAULT '{}',
     created_at INTEGER NOT NULL,
     updated_at INTEGER NOT NULL
 );
@@ -40,6 +54,9 @@ CREATE TABLE IF NOT EXISTS chat_messages (
     content TEXT NOT NULL,
     thoughts TEXT NOT NULL DEFAULT '',
     pastes_json TEXT NOT NULL DEFAULT '[]',
+    sender TEXT NOT NULL DEFAULT 'manager',
+    gate_state TEXT NOT NULL DEFAULT '',
+    xml_count INTEGER NOT NULL DEFAULT 0,
     created_seq INTEGER NOT NULL,
     created_at INTEGER NOT NULL
 );
@@ -53,6 +70,50 @@ CREATE TABLE IF NOT EXISTS sessions (
     created_at INTEGER NOT NULL,
     expires_at INTEGER NOT NULL
 );
+
+CREATE TABLE IF NOT EXISTS api_tokens (
+    token_id TEXT PRIMARY KEY,
+    token_hash TEXT UNIQUE NOT NULL,
+    label TEXT NOT NULL,
+    scopes_json TEXT NOT NULL,
+    created_by TEXT NOT NULL,
+    created_at INTEGER NOT NULL,
+    last_used_at INTEGER,
+    revoked_at INTEGER
+);
+
+CREATE TABLE IF NOT EXISTS relay_turns (
+    turn_id TEXT PRIMARY KEY,
+    session_id TEXT NOT NULL REFERENCES chat_sessions(session_id) ON DELETE CASCADE,
+    user_message_id TEXT NOT NULL,
+    assistant_message_id TEXT NOT NULL DEFAULT '',
+    sender TEXT NOT NULL,
+    status TEXT NOT NULL,
+    gate_state TEXT NOT NULL DEFAULT '',
+    error TEXT NOT NULL DEFAULT '',
+    created_at INTEGER NOT NULL,
+    finished_at INTEGER
+);
+
+CREATE INDEX IF NOT EXISTS idx_relay_turns_session_created
+    ON relay_turns (session_id, created_at);
+
+CREATE TABLE IF NOT EXISTS relay_handoffs (
+    handoff_id TEXT PRIMARY KEY,
+    session_id TEXT NOT NULL REFERENCES chat_sessions(session_id) ON DELETE CASCADE,
+    message_id TEXT NOT NULL,
+    project_root TEXT NOT NULL,
+    kind TEXT NOT NULL,
+    status TEXT NOT NULL,
+    inbox_path TEXT NOT NULL DEFAULT '',
+    approved_by_message_id TEXT NOT NULL DEFAULT '',
+    error TEXT NOT NULL DEFAULT '',
+    created_at INTEGER NOT NULL,
+    acked_at INTEGER
+);
+
+CREATE INDEX IF NOT EXISTS idx_relay_handoffs_session_created
+    ON relay_handoffs (session_id, created_at);
 """


@@ -89,6 +150,87 @@ class ViewerStore:
                 self._conn.execute(
                     "ALTER TABLE chat_sessions ADD COLUMN archived INTEGER NOT NULL DEFAULT 0"
                 )
+            if "project_root" not in cols:
+                self._conn.execute(
+                    "ALTER TABLE chat_sessions ADD COLUMN project_root TEXT NOT NULL DEFAULT ''"
+                )
+            if "project_slug" not in cols:
+                self._conn.execute(
+                    "ALTER TABLE chat_sessions ADD COLUMN project_slug TEXT NOT NULL DEFAULT ''"
+                )
+            if "relay_mode" not in cols:
+                self._conn.execute(
+                    "ALTER TABLE chat_sessions ADD COLUMN relay_mode TEXT NOT NULL DEFAULT 'manual'"
+                )
+            if "hands_target_json" not in cols:
+                self._conn.execute(
+                    "ALTER TABLE chat_sessions ADD COLUMN hands_target_json TEXT NOT NULL DEFAULT '{}'"
+                )
+            msg_cols = {
+                row["name"]
+                for row in self._conn.execute("PRAGMA table_info(chat_messages)").fetchall()
+            }
+            if "sender" not in msg_cols:
+                self._conn.execute(
+                    "ALTER TABLE chat_messages ADD COLUMN sender TEXT NOT NULL DEFAULT 'manager'"
+                )
+            if "gate_state" not in msg_cols:
+                self._conn.execute(
+                    "ALTER TABLE chat_messages ADD COLUMN gate_state TEXT NOT NULL DEFAULT ''"
+                )
+            if "xml_count" not in msg_cols:
+                self._conn.execute(
+                    "ALTER TABLE chat_messages ADD COLUMN xml_count INTEGER NOT NULL DEFAULT 0"
+                )
+            self._conn.execute(
+                """
+                CREATE UNIQUE INDEX IF NOT EXISTS idx_chat_sessions_active_project_root
+                    ON chat_sessions (project_root) WHERE project_root != '' AND archived = 0
+                """
+            )
+            self._conn.executescript(
+                """
+                CREATE TABLE IF NOT EXISTS api_tokens (
+                    token_id TEXT PRIMARY KEY,
+                    token_hash TEXT UNIQUE NOT NULL,
+                    label TEXT NOT NULL,
+                    scopes_json TEXT NOT NULL,
+                    created_by TEXT NOT NULL,
+                    created_at INTEGER NOT NULL,
+                    last_used_at INTEGER,
+                    revoked_at INTEGER
+                );
+                CREATE TABLE IF NOT EXISTS relay_turns (
+                    turn_id TEXT PRIMARY KEY,
+                    session_id TEXT NOT NULL REFERENCES chat_sessions(session_id) ON DELETE CASCADE,
+                    user_message_id TEXT NOT NULL,
+                    assistant_message_id TEXT NOT NULL DEFAULT '',
+                    sender TEXT NOT NULL,
+                    status TEXT NOT NULL,
+                    gate_state TEXT NOT NULL DEFAULT '',
+                    error TEXT NOT NULL DEFAULT '',
+                    created_at INTEGER NOT NULL,
+                    finished_at INTEGER
+                );
+                CREATE INDEX IF NOT EXISTS idx_relay_turns_session_created
+                    ON relay_turns (session_id, created_at);
+                CREATE TABLE IF NOT EXISTS relay_handoffs (
+                    handoff_id TEXT PRIMARY KEY,
+                    session_id TEXT NOT NULL REFERENCES chat_sessions(session_id) ON DELETE CASCADE,
+                    message_id TEXT NOT NULL,
+                    project_root TEXT NOT NULL,
+                    kind TEXT NOT NULL,
+                    status TEXT NOT NULL,
+                    inbox_path TEXT NOT NULL DEFAULT '',
+                    approved_by_message_id TEXT NOT NULL DEFAULT '',
+                    error TEXT NOT NULL DEFAULT '',
+                    created_at INTEGER NOT NULL,
+                    acked_at INTEGER
+                );
+                CREATE INDEX IF NOT EXISTS idx_relay_handoffs_session_created
+                    ON relay_handoffs (session_id, created_at);
+                """
+            )

     def close(self) -> None:
         with self._lock:
@@ -105,6 +247,12 @@ class ViewerStore:
             "meta": json.loads(row["meta_json"] or "{}"),
             "pinned": bool(row["pinned"]),
             "archived": bool(row["archived"]),
+            "project_root": row["project_root"] if "project_root" in row.keys() else "",
+            "project_slug": row["project_slug"] if "project_slug" in row.keys() else "",
+            "relay_mode": row["relay_mode"] if "relay_mode" in row.keys() else "manual",
+            "hands_target": json.loads(
+                (row["hands_target_json"] if "hands_target_json" in row.keys() else "{}") or "{}"
+            ),
             "created_at": row["created_at"],
             "updated_at": row["updated_at"],
         }
@@ -117,6 +265,9 @@ class ViewerStore:
             "content": row["content"],
             "thoughts": row["thoughts"],
             "pastes": json.loads(row["pastes_json"] or "[]"),
+            "sender": row["sender"] if "sender" in row.keys() else "manager",
+            "gate_state": row["gate_state"] if "gate_state" in row.keys() else "",
+            "xml_count": int(row["xml_count"]) if "xml_count" in row.keys() else 0,
             "created_seq": row["created_seq"],
             "created_at": row["created_at"],
         }
@@ -130,6 +281,11 @@ class ViewerStore:
         selected_config: dict[str, str] | None = None,
         meta: dict[str, Any] | None = None,
         session_id: str | None = None,
+        project_root: str = "",
+        project_slug: str = "",
+        relay_mode: str = "manual",
+        hands_target: dict[str, Any] | None = None,
+        force_rebind: bool = False,
     ) -> dict[str, Any]:
         now = self._clock.now_epoch_ms()
         sid = session_id or f"chat_{uuid.uuid4().hex[:12]}"
@@ -137,15 +293,36 @@ class ViewerStore:
         opts_json = json.dumps(config_options or [], ensure_ascii=False)
         sel_json = json.dumps(selected_config or {}, ensure_ascii=False)
         meta_json = json.dumps(meta or {}, ensure_ascii=False)
+        root = project_root or ""
+        slug = project_slug or ""
+        mode = relay_mode or "manual"
+        target_json = json.dumps(hands_target or {}, ensure_ascii=False)
         with self._lock, self._conn:
+            if root:
+                self._enforce_project_binding_locked(sid, root, force_rebind=force_rebind)
             self._conn.execute(
                 """
                 INSERT INTO chat_sessions
                     (session_id, harness, title, acp_session_id, config_options_json,
-                     selected_config_json, meta_json, created_at, updated_at)
-                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
+                     selected_config_json, meta_json, project_root, project_slug,
+                     relay_mode, hands_target_json, created_at, updated_at)
+                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                 """,
-                (sid, harness, clean_title, acp_session_id, opts_json, sel_json, meta_json, now, now),
+                (
+                    sid,
+                    harness,
+                    clean_title,
+                    acp_session_id,
+                    opts_json,
+                    sel_json,
+                    meta_json,
+                    root,
+                    slug,
+                    mode,
+                    target_json,
+                    now,
+                    now,
+                ),
             )
             row = self._conn.execute(
                 "SELECT * FROM chat_sessions WHERE session_id = ?", (sid,)
@@ -178,6 +355,11 @@ class ViewerStore:
         pinned: bool | None = None,
         archived: bool | None = None,
         touch_updated: bool = True,
+        project_root: str | None = None,
+        project_slug: str | None = None,
+        relay_mode: str | None = None,
+        hands_target: dict[str, Any] | None = None,
+        force_rebind: bool = False,
     ) -> dict[str, Any] | None:
         now = self._clock.now_epoch_ms()
         with self._lock, self._conn:
@@ -208,14 +390,48 @@ class ViewerStore:
             new_pinned = (1 if pinned else 0) if pinned is not None else int(row["pinned"])
             new_archived = (1 if archived else 0) if archived is not None else int(row["archived"])
             new_updated = now if touch_updated else int(row["updated_at"])
+            new_root = row["project_root"] if project_root is None else project_root
+            new_slug = row["project_slug"] if project_slug is None else project_slug
+            new_mode = row["relay_mode"] if relay_mode is None else relay_mode
+            if hands_target is None:
+                new_target = row["hands_target_json"]
+            else:
+                new_target = json.dumps(hands_target, ensure_ascii=False)
+            # Empty project_root unbinds the session and resets relay defaults unless overridden.
+            if project_root is not None and project_root == "":
+                new_root = ""
+                if project_slug is None:
+                    new_slug = ""
+                if relay_mode is None:
+                    new_mode = "manual"
+            elif new_root:
+                self._enforce_project_binding_locked(
+                    session_id, new_root, force_rebind=force_rebind
+                )
             self._conn.execute(
                 """
                 UPDATE chat_sessions
                 SET title = ?, acp_session_id = ?, config_options_json = ?,
-                    selected_config_json = ?, meta_json = ?, pinned = ?, archived = ?, updated_at = ?
+                    selected_config_json = ?, meta_json = ?, pinned = ?, archived = ?,
+                    project_root = ?, project_slug = ?, relay_mode = ?, hands_target_json = ?,
+                    updated_at = ?
                 WHERE session_id = ?
                 """,
-                (new_title, new_acp, new_opts, new_sel, new_meta, new_pinned, new_archived, new_updated, session_id),
+                (
+                    new_title,
+                    new_acp,
+                    new_opts,
+                    new_sel,
+                    new_meta,
+                    new_pinned,
+                    new_archived,
+                    new_root,
+                    new_slug,
+                    new_mode,
+                    new_target,
+                    new_updated,
+                    session_id,
+                ),
             )
             updated = self._conn.execute(
                 "SELECT * FROM chat_sessions WHERE session_id = ?", (session_id,)
@@ -237,6 +453,9 @@ class ViewerStore:
         thoughts: str = "",
         pastes: list[dict[str, Any]] | None = None,
         message_id: str | None = None,
+        sender: str = "manager",
+        gate_state: str = "",
+        xml_count: int = 0,
     ) -> dict[str, Any]:
         now = self._clock.now_epoch_ms()
         mid = message_id or f"msg_{uuid.uuid4().hex[:12]}"
@@ -271,10 +490,23 @@ class ViewerStore:
             self._conn.execute(
                 """
                 INSERT INTO chat_messages
-                    (message_id, session_id, role, content, thoughts, pastes_json, created_seq, created_at)
-                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
+                    (message_id, session_id, role, content, thoughts, pastes_json,
+                     sender, gate_state, xml_count, created_seq, created_at)
+                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                 """,
-                (mid, session_id, role, content, thoughts, json.dumps(pastes_meta, ensure_ascii=False), next_seq, now),
+                (
+                    mid,
+                    session_id,
+                    role,
+                    content,
+                    thoughts,
+                    json.dumps(pastes_meta, ensure_ascii=False),
+                    sender or "manager",
+                    gate_state or "",
+                    int(xml_count or 0),
+                    next_seq,
+                    now,
+                ),
             )
             self._conn.execute(
                 "UPDATE chat_sessions SET updated_at = ? WHERE session_id = ?",
@@ -432,3 +664,306 @@ class ViewerStore:
     def delete_session(self, token_hash: str) -> None:
         with self._lock, self._conn:
             self._conn.execute("DELETE FROM sessions WHERE token_hash = ?", (token_hash,))
+
+    def _enforce_project_binding_locked(
+        self, session_id: str, project_root: str, *, force_rebind: bool
+    ) -> None:
+        """Keep one active session per project_root. Caller already holds the store lock."""
+        existing = self._conn.execute(
+            """
+            SELECT session_id FROM chat_sessions
+            WHERE project_root = ? AND archived = 0 AND session_id != ?
+            """,
+            (project_root, session_id),
+        ).fetchone()
+        if existing is None:
+            return
+        existing_id = str(existing["session_id"])
+        if not force_rebind:
+            raise ProjectBindingConflictError(existing_id)
+        # Unbind the previous owner inside the same transaction.
+        self._conn.execute(
+            """
+            UPDATE chat_sessions
+            SET project_root = '', project_slug = '', relay_mode = 'manual'
+            WHERE session_id = ?
+            """,
+            (existing_id,),
+        )
+
+    def get_message(self, message_id: str) -> dict[str, Any] | None:
+        """Return one chat message by id."""
+        with self._lock:
+            row = self._conn.execute(
+                "SELECT * FROM chat_messages WHERE message_id = ?", (message_id,)
+            ).fetchone()
+        return self._row_to_message(row) if row else None
+
+    def list_bound_projects(self) -> list[dict[str, Any]]:
+        """Return active sessions that currently own a project_root."""
+        with self._lock:
+            rows = self._conn.execute(
+                """
+                SELECT * FROM chat_sessions
+                WHERE project_root != '' AND archived = 0
+                ORDER BY updated_at DESC
+                """
+            ).fetchall()
+        return [self._row_to_session(r) for r in rows]
+
+    def resolve_project_session(self, project_root: str) -> dict[str, Any] | None:
+        """Return the active session bound to project_root, if any."""
+        with self._lock:
+            row = self._conn.execute(
+                """
+                SELECT * FROM chat_sessions
+                WHERE project_root = ? AND archived = 0
+                """,
+                (project_root,),
+            ).fetchone()
+        return self._row_to_session(row) if row else None
+
+    def create_api_token(
+        self,
+        *,
+        token_hash: str,
+        label: str,
+        scopes: list[str],
+        created_by: str,
+        token_id: str | None = None,
+    ) -> dict[str, Any]:
+        """Persist a hashed API token. The raw secret is never stored."""
+        now = self._clock.now_epoch_ms()
+        tid = token_id or f"tok_{uuid.uuid4().hex[:12]}"
+        with self._lock, self._conn:
+            self._conn.execute(
+                """
+                INSERT INTO api_tokens
+                    (token_id, token_hash, label, scopes_json, created_by, created_at)
+                VALUES (?, ?, ?, ?, ?, ?)
+                """,
+                (tid, token_hash, label, json.dumps(list(scopes), ensure_ascii=False), created_by, now),
+            )
+        return {
+            "token_id": tid,
+            "label": label,
+            "scopes": list(scopes),
+            "created_by": created_by,
+            "created_at": now,
+            "last_used_at": None,
+            "revoked_at": None,
+        }
+
+    def list_api_tokens(self) -> list[dict[str, Any]]:
+        """List API tokens without exposing token_hash."""
+        with self._lock:
+            rows = self._conn.execute(
+                """
+                SELECT token_id, label, scopes_json, created_by, created_at, last_used_at, revoked_at
+                FROM api_tokens
+                ORDER BY created_at DESC
+                """
+            ).fetchall()
+        out: list[dict[str, Any]] = []
+        for row in rows:
+            out.append(
+                {
+                    "token_id": row["token_id"],
+                    "label": row["label"],
+                    "scopes": json.loads(row["scopes_json"] or "[]"),
+                    "created_by": row["created_by"],
+                    "created_at": row["created_at"],
+                    "last_used_at": row["last_used_at"],
+                    "revoked_at": row["revoked_at"],
+                }
+            )
+        return out
+
+    def verify_api_token(self, token_hash: str) -> dict[str, Any] | None:
+        """Return an unrevoked token row and throttle last_used_at writes to 60s."""
+        now = self._clock.now_epoch_ms()
+        with self._lock, self._conn:
+            row = self._conn.execute(
+                "SELECT * FROM api_tokens WHERE token_hash = ?", (token_hash,)
+            ).fetchone()
+            if row is None or row["revoked_at"] is not None:
+                return None
+            last_used = row["last_used_at"]
+            if last_used is None or now - int(last_used) >= LAST_USED_THROTTLE_MS:
+                self._conn.execute(
+                    "UPDATE api_tokens SET last_used_at = ? WHERE token_id = ?",
+                    (now, row["token_id"]),
+                )
+                last_used = now
+            return {
+                "token_id": row["token_id"],
+                "label": row["label"],
+                "scopes": json.loads(row["scopes_json"] or "[]"),
+                "created_by": row["created_by"],
+                "created_at": row["created_at"],
+                "last_used_at": last_used,
+                "revoked_at": row["revoked_at"],
+            }
+
+    def revoke_api_token(self, token_id: str) -> bool:
+        """Mark a token revoked. Returns False when the id is unknown."""
+        now = self._clock.now_epoch_ms()
+        with self._lock, self._conn:
+            cur = self._conn.execute(
+                """
+                UPDATE api_tokens
+                SET revoked_at = ?
+                WHERE token_id = ? AND revoked_at IS NULL
+                """,
+                (now, token_id),
+            )
+        return cur.rowcount > 0
+
+    def create_relay_turn(
+        self,
+        *,
+        session_id: str,
+        user_message_id: str,
+        sender: str,
+        status: str = "running",
+        turn_id: str | None = None,
+    ) -> dict[str, Any]:
+        """Insert a relay turn row for one prompt."""
+        now = self._clock.now_epoch_ms()
+        tid = turn_id or f"turn_{uuid.uuid4().hex[:12]}"
+        with self._lock, self._conn:
+            self._conn.execute(
+                """
+                INSERT INTO relay_turns
+                    (turn_id, session_id, user_message_id, sender, status, created_at)
+                VALUES (?, ?, ?, ?, ?, ?)
+                """,
+                (tid, session_id, user_message_id, sender, status, now),
+            )
+        return self.get_relay_turn(tid) or {}
+
+    def update_relay_turn(
+        self,
+        turn_id: str,
+        *,
+        assistant_message_id: str | None = None,
+        status: str | None = None,
+        gate_state: str | None = None,
+        error: str | None = None,
+        finished: bool = False,
+    ) -> dict[str, Any] | None:
+        """Update turn status after the assistant reply or an error."""
+        now = self._clock.now_epoch_ms()
+        with self._lock, self._conn:
+            row = self._conn.execute(
+                "SELECT * FROM relay_turns WHERE turn_id = ?", (turn_id,)
+            ).fetchone()
+            if row is None:
+                return None
+            self._conn.execute(
+                """
+                UPDATE relay_turns
+                SET assistant_message_id = ?, status = ?, gate_state = ?, error = ?, finished_at = ?
+                WHERE turn_id = ?
+                """,
+                (
+                    assistant_message_id
+                    if assistant_message_id is not None
+                    else row["assistant_message_id"],
+                    status if status is not None else row["status"],
+                    gate_state if gate_state is not None else row["gate_state"],
+                    error if error is not None else row["error"],
+                    now if finished else row["finished_at"],
+                    turn_id,
+                ),
+            )
+        return self.get_relay_turn(turn_id)
+
+    def get_relay_turn(self, turn_id: str) -> dict[str, Any] | None:
+        """Return one relay turn."""
+        with self._lock:
+            row = self._conn.execute(
+                "SELECT * FROM relay_turns WHERE turn_id = ?", (turn_id,)
+            ).fetchone()
+        return dict(row) if row else None
+
+    def create_relay_handoff(
+        self,
+        *,
+        session_id: str,
+        message_id: str,
+        project_root: str,
+        kind: str,
+        status: str = "exported",
+        inbox_path: str = "",
+        approved_by_message_id: str = "",
+        error: str = "",
+        handoff_id: str | None = None,
+    ) -> dict[str, Any]:
+        """Persist one exported or failed relay handoff."""
+        now = self._clock.now_epoch_ms()
+        hid = handoff_id or f"hoff_{uuid.uuid4().hex[:12]}"
+        with self._lock, self._conn:
+            self._conn.execute(
+                """
+                INSERT INTO relay_handoffs
+                    (handoff_id, session_id, message_id, project_root, kind, status,
+                     inbox_path, approved_by_message_id, error, created_at)
+                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
+                """,
+                (
+                    hid,
+                    session_id,
+                    message_id,
+                    project_root,
+                    kind,
+                    status,
+                    inbox_path,
+                    approved_by_message_id,
+                    error,
+                    now,
+                ),
+            )
+        return self.get_relay_handoff(hid) or {}
+
+    def list_relay_handoffs(self, session_id: str) -> list[dict[str, Any]]:
+        """List handoffs for one session, newest first."""
+        with self._lock:
+            rows = self._conn.execute(
+                """
+                SELECT * FROM relay_handoffs
+                WHERE session_id = ?
+                ORDER BY created_at DESC
+                """,
+                (session_id,),
+            ).fetchall()
+        return [dict(r) for r in rows]
+
+    def get_relay_handoff(self, handoff_id: str) -> dict[str, Any] | None:
+        """Return one relay handoff."""
+        with self._lock:
+            row = self._conn.execute(
+                "SELECT * FROM relay_handoffs WHERE handoff_id = ?", (handoff_id,)
+            ).fetchone()
+        return dict(row) if row else None
+
+    def ack_relay_handoff(
+        self, handoff_id: str, *, status: str, error: str = ""
+    ) -> dict[str, Any] | None:
+        """Mark a handoff acked or failed."""
+        now = self._clock.now_epoch_ms()
+        with self._lock, self._conn:
+            row = self._conn.execute(
+                "SELECT * FROM relay_handoffs WHERE handoff_id = ?", (handoff_id,)
+            ).fetchone()
+            if row is None:
+                return None
+            self._conn.execute(
+                """
+                UPDATE relay_handoffs
+                SET status = ?, error = ?, acked_at = ?
+                WHERE handoff_id = ?
+                """,
+                (status, error, now, handoff_id),
+            )
+        return self.get_relay_handoff(handoff_id)
diff --git a/docs/brain-viewer.md b/docs/brain-viewer.md
index 534e567..1ceb390 100644
--- a/docs/brain-viewer.md
+++ b/docs/brain-viewer.md
@@ -26,9 +26,21 @@ systemctl --user enable --now brain-viewer.service
 ## Auth & Security

 - Login reuses `~/.config/opencode/planner-users.json` (PBKDF2). Missing file or `auth_enabled: false` fails closed with `401`.
-- Disabling a user revokes active cookies and SSE streams immediately.
+- Disabling a user revokes active cookies, Bearer tokens created by that user, and SSE streams immediately.
+- Cookie-authenticated `POST`/`PATCH`/`DELETE` routes reject cross-origin `Origin` or cross-site `Sec-Fetch-Site`. `/api/tokens*` and `/api/sessions/{id}/relay/*` also require `X-Requested-With: brain-viewer`. `POST /api/login` rejects mismatched Origin or Sec-Fetch-Site with `403`.
+- Loopback Bearer tokens (`Authorization: Bearer bv_tok_...`) work only on direct loopback requests. Any forwarded proxy header (`X-Forwarded-*`, `CF-Connecting-IP`, `Forwarded`, `X-Real-IP`) fails closed with `403`. Scopes are `read`, `chat`, and `relay`. Cookie sessions keep the full scope set. `/api/tokens*` is cookie-only.
+- Mint a token with `POST /api/tokens` (browser) or `uv run python brain-viewer/server.py --create-token <label> --token-scopes read,chat,relay` (optional `--token-user` and `--out-file`). `--out-file` writes the raw token atomically with mode `0600` and refuses symlinks. Without `--out-file` the raw token is printed once to stdout. The CLI exits without starting Uvicorn.
 - Zero-tool Brain isolation: `acp_bridge.py` spawns only zero-tool `cognitive-brain` profiles (`agy`, `opencode`, `gemini`, `grok`) with `mcp_servers=[]` and denies all ACP permission/filesystem/terminal requests. `cursor-agent acp` remains excluded until it supports server-side tool disabling.

+## API v2, Project Binding, and Relay Inbox
+
+- Bind a chat to an absolute worktree with `POST /api/sessions` or `PATCH /api/sessions/{id}` (`project_root`, optional `project_slug`, `relay_mode` `manual|assisted|auto`, `hands_target`, `force_rebind`). The root must exist, contain `tasks/`, and stay outside forbidden system directories. Empty `project_root` unbinds the session. A second active bind of the same canonical root returns `409` with `existing_session_id` unless `force_rebind` is true.
+- Resolve a bound session with `GET /api/projects` or `GET /api/projects/resolve?project_root=...`. Inspect relay state with `GET /api/sessions/{id}/relay`. Poll a finished turn with `GET /api/sessions/{id}/turns/{turn_id}` or one message with `GET /api/sessions/{id}/messages/{message_id}`.
+- `POST /api/sessions/{id}/prompt` returns `202` plus `turn_id`. SSE `done` includes a compact `classification` (`kind`, `handoff_kind`, `gate_required`, `gate_label`, `verdict`, `xml_count`, `xml_types`). Gate turns also publish `relay_gate`.
+- `POST /api/sessions/{id}/relay/export` writes Hands XML to `tasks/.relay/inbox/<handoff_id>.xml` and returns `trigger_text` (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`). `tasks/.relay/` is gitignored. Delivery refuses symlink path components and payloads over `1 MiB`.
+- Provenance gates: discovery and hotfix XML export without a new approval. Implementation XML requires the latest preceding user turn after any prior implementation or closure XML to be Manager `approved`. Closure XML requires an earlier `PO_REVIEW_PENDING` assistant turn and a later Manager `Approved for closure` or `Close task` turn, both strictly before the exported closure XML. Unapproved export returns `409`. Hands-sent approval literals do not satisfy the Manager gate.
+- `POST /api/sessions/{id}/relay/ack` records `acked` or `failed` for a handoff. The chat UI never auto-executes Hands XML.
+
 ## Voice Recording & FFmpeg Transcoding

 - **Browser capture (`#btn-record-voice`, `#voice-tray`):** Shown on sessions whose ACP harness advertises `prompt_capabilities.audio = true`. Requires HTTPS or `localhost` secure context (`navigator.mediaDevices.getUserMedia` + `MediaRecorder`), enforces a `3:00` (`180s`) clip ceiling, `10 MiB` per-clip cap, and combined `4`-item media cap with image attachments. Single clips render in the legacy `<audio controls>` `#voice-preview-audio` slot with `Download` (`brain-voice-YYYYMMDD-HHMMSS-N.<ext>` on `blob:` URL, zero network), `Delete`, `+ Add voice`, and `Send voice`; 2–4 clips render in `#voice-clips-list` with per-clip playback, `Download`, and `Remove`. Draft clips and pending attachments persist per session in memory and fail-soft `IndexedDB` (`bv_voice_drafts_v1`, 40 MiB cap), survive session switches, send failures, and page reloads, and are cleared/revoked on `202 Accepted` (scoped to sent clip IDs), session delete, or logout.
@@ -40,14 +52,14 @@ systemctl --user enable --now brain-viewer.service
 - **Focus Mode (`#btn-focus-mode`, `Alt+Shift+F`):** Collapses `#inbox-sidebar`, `.app-header`, and `#acp-meta-bar` via `.chat-workspace.focus-mode`, expands `.feed` and `.composer-box` to `980px`, persists the preference in `localStorage` (`bv_focus_mode`), and keeps the floating `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`) pinned at the top-end corner so controls are always reachable.
 - **Browser Fullscreen (`#btn-fullscreen-toggle`):** Pairs `.focus-mode` with `document.documentElement.requestFullscreen()` and syncs on `fullscreenchange`. If the Fullscreen API is unavailable or rejected, it falls back cleanly to CSS Focus Mode without throwing.
 - **Unified sidebar:** Desktop uses a `260px` collapsible sidebar (`#btn-sidebar-toggle`, persisted as `bv_sidebar_collapsed`); mobile (`<= 859px`) uses a slide-over drawer with backdrop.
-- **Escape & Shortcuts:** `Alt+Shift+F` toggles Focus Mode; `Alt+Shift+L` toggles Light/Dark theme (`bv_theme`); `Ctrl/Cmd+K` focuses session search (expanding/opening the sidebar when needed). `Escape` unwinds strictly in order: inline rename -> `#selection-comment-popover` -> `#phrases-menu` -> `#slash-menu` -> open sidebar row actions -> mobile sidebar drawer -> Focus Mode + Browser Fullscreen.
+- **Escape & Shortcuts:** `Alt+Shift+F` toggles Focus Mode; `Alt+Shift+L` toggles Light/Dark theme (`bv_theme`); `Ctrl/Cmd+K` focuses session search (expanding/opening the sidebar when needed). `Escape` unwinds strictly in order: inline rename -> `#selection-comment-popover` -> `#relay-popover` -> `#notify-popover` -> `#phrases-menu` -> `#slash-menu` -> open sidebar row actions -> mobile sidebar drawer -> Focus Mode + Browser Fullscreen. The compact `#relay-status-bar` under the header shows the bound project and any active gate (`Plan ready`, `Clarification needed`, `PO closure pending`). `#btn-relay-settings` opens `#relay-popover` to bind a project root, choose relay mode, and mint a loopback API token.
 - **Composer Paste (`#btn-paste-clipboard`):** Reads `navigator.clipboard.readText()` and inserts at the caret only for the session that started the read. Text under `4096` UTF-8 bytes flashes `Pasted`. Text of `4096` UTF-8 bytes or more becomes a `Pasted file` chip and flashes `Attached`. An empty clipboard flashes `Empty`. A denied or missing clipboard API shows an error that names `Ctrl+V` and returns focus to `#chat-input`.
 - **Golden Phrases (`#btn-quick-phrases`, `#phrases-menu`):** Opens a curated insert-only menu. Clicking a phrase, including `Approved`, `Approved for closure`, and `Close task`, only fills `#chat-input`. Arrow keys, `Enter`, and `Tab` work while the trigger button is focused. Selection never submits the composer. The phrases menu and slash menu close each other.
 - **Swipe-to-Reveal & `⋯` Row Actions:** Each sidebar session row exposes a `⋯` (`.session-more-btn`) toggle and supports horizontal touch swipe-left (open) / swipe-right (close) with a vertical-scroll guard (`|dx| > |dy| * 1.2`) and single-open exclusivity.

 ## Minimal Message Actions

-- Assistant messages show compact actions: `Copy` (full response), `Copy fences` (when fenced blocks exist), and `Expand all` / `Collapse all` (when two or more fenced blocks exist).
+- Assistant messages show compact actions: `Copy` (full response), `Copy fences` (when fenced blocks exist), `Expand all` / `Collapse all` (when two or more fenced blocks exist), and `Send to Hands` (`.btn-relay-export`) on bound sessions whose assistant card has `xml_count > 0`. A successful export copies the inbox trigger pointer and keeps XML copy available.
 - User messages show `Copy` and `Reuse` (loads the prompt into the composer for editing without submitting).
 - Messages with timestamps show a tabular `HH:MM` label; streaming placeholders hide actions until completion.

diff --git a/tests/test_brain_viewer.py b/tests/test_brain_viewer.py
index 18da5bf..0380bc1 100644
--- a/tests/test_brain_viewer.py
+++ b/tests/test_brain_viewer.py
@@ -983,10 +983,10 @@ def test_ui_uses_cdn_mermaid_sse_done_turn_error_and_optgroup():
     assert 'integrity="sha384-' in index_html
     assert 'crossorigin="anonymous"' in index_html
     assert "vendor/bootstrap.min.css" not in index_html
-    assert "?v=17" in index_html
-    assert "/composer/theme.css?v=17" in index_html
-    assert "/static/viewer.css?v=17" in index_html
-    assert "/static/viewer.js?v=17" in index_html
+    assert "?v=18" in index_html
+    assert "/composer/theme.css?v=18" in index_html
+    assert "/static/viewer.css?v=18" in index_html
+    assert "/static/viewer.js?v=18" in index_html
     assert 'id="btn-notify-settings"' in index_html
     assert 'id="notify-popover"' in index_html
     notify_btn = index_html.split('id="btn-notify-settings"', 1)[1].split("</button>", 1)[0]
@@ -5294,7 +5294,7 @@ def test_node_viewer_js_paste_button_and_golden_phrases() -> None:
     node = shutil.which("node")
     assert node, "node required"
     index_html = (STATIC / "index.html").read_text(encoding="utf-8")
-    assert "?v=17" in index_html
+    assert "?v=18" in index_html
     assert 'id="btn-paste-clipboard"' in index_html
     assert 'id="btn-quick-phrases"' in index_html
     assert 'id="phrases-menu"' in index_html
@@ -7016,3 +7016,732 @@ def test_node_viewer_js_pwa_install_prompt_matrix() -> None:
     res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
     assert res.returncode == 0, res.stderr + res.stdout
     assert "BRAIN_PWA_INSTALL_OK" in res.stdout, res.stderr + res.stdout
+
+
+def _login_cookie(client: TestClient) -> None:
+    """Authenticate a TestClient with the seeded admin cookie session."""
+    login = client.post("/api/login", json={"username": "admin", "password": "secret-pass"})
+    assert login.status_code == 200, login.text
+
+
+def _make_bound_project(tmp_path: Path, name: str = "relay-proj") -> Path:
+    """Create a temp project root with a real tasks/ directory."""
+    root = tmp_path / name
+    (root / "tasks").mkdir(parents=True)
+    return root
+
+
+def test_gate_classifier_xml_extraction_and_approval_literals() -> None:
+    """Happy/Boundary/Negative matrix for Hands XML extraction and approval literals."""
+    from gate_classifier import (
+        classify_assistant_message,
+        extract_xml_blocks,
+        is_closure_approval_literal,
+        is_plan_approval_literal,
+    )
+
+    fenced = (
+        "Plan body\n"
+        "```xml\n"
+        "<hands_implementation_task>\n"
+        "<execution_phase>do work</execution_phase>\n"
+        "</hands_implementation_task>\n"
+        "```\n"
+    )
+    blocks, diags = extract_xml_blocks(fenced)
+    assert diags == []
+    assert len(blocks) == 1
+    assert blocks[0]["tag"] == "hands_implementation_task"
+    classified = classify_assistant_message(fenced)
+    assert classified["kind"] == "HANDS_IMPLEMENTATION"
+    assert classified["required_approval"] == "plan"
+    assert classified["xml_count"] == 1
+
+    discovery = (
+        "<hands_discovery_task>\n"
+        "<context_phase>map</context_phase>\n"
+        "</hands_discovery_task>\n"
+    )
+    assert classify_assistant_message(discovery)["kind"] == "HANDS_DISCOVERY"
+
+    closure = (
+        "<hands_implementation_task>\n"
+        "call custom_context_commit_and_clean_task then tasks/completed/ closed\n"
+        "</hands_implementation_task>\n"
+    )
+    assert classify_assistant_message(closure)["kind"] == "HANDS_CLOSURE"
+
+    hotfix = (
+        "VERDICT: QA_REJECTED\n"
+        "```xml\n"
+        "<hands_implementation_task>\n"
+        "<execution_phase>hotfix</execution_phase>\n"
+        "</hands_implementation_task>\n"
+        "```\n"
+    )
+    assert classify_assistant_message(hotfix)["kind"] == "HANDS_HOTFIX"
+
+    python_fence = "```python\n<hands_implementation_task>\n</hands_implementation_task>\n```\n"
+    hidden, _ = extract_xml_blocks(python_fence)
+    assert hidden == []
+
+    truncated = "<hands_implementation_task>\nno closer\n"
+    trunc_blocks, trunc_diags = extract_xml_blocks(truncated)
+    assert trunc_blocks == []
+    assert "truncated_xml" in trunc_diags
+
+    four_tick = (
+        "````xml\n"
+        "<hands_discovery_task>\n"
+        "```python\nprint(1)\n```\n"
+        "</hands_discovery_task>\n"
+        "````\n"
+    )
+    four_blocks, four_diags = extract_xml_blocks(four_tick)
+    assert four_diags == []
+    assert four_blocks[0]["tag"] == "hands_discovery_task"
+
+    early_close = (
+        "```xml\n"
+        "<hands_implementation_task>\n"
+        "```python\n"
+        "print('inner')\n"
+        "```\n"
+        "</hands_implementation_task>\n"
+    )
+    recovered, _ = extract_xml_blocks(early_close)
+    assert recovered and recovered[0]["tag"] == "hands_implementation_task"
+
+    assert is_plan_approval_literal("approved")
+    assert is_plan_approval_literal(" Approved. ")
+    assert not is_plan_approval_literal("please approve")
+    assert not is_plan_approval_literal("approved for closure")
+    assert is_closure_approval_literal("Approved for closure")
+    assert is_closure_approval_literal("Close task!")
+    assert not is_closure_approval_literal("approved")
+
+    assert classify_assistant_message("PO_REVIEW_PENDING technical approval")["kind"] == (
+        "HUMAN_GATE_PO_REVIEW"
+    )
+    assert classify_assistant_message("please clarify the scope?")["kind"] == "HUMAN_GATE_CLARIFY"
+    assert classify_assistant_message("hello there")["kind"] == "CONVERSATION"
+
+
+def test_brain_viewer_api_v2_auth_csrf_and_loopback_bearer(tmp_path: Path) -> None:
+    """Happy/Boundary/Negative matrix for cookie CSRF and loopback Bearer tokens."""
+    from auth import extract_bearer_token, is_loopback_direct_request, mint_api_token
+
+    raw, digest = mint_api_token()
+    assert raw.startswith("bv_tok_")
+    assert digest
+    assert extract_bearer_token("Bearer " + raw) == raw
+    assert extract_bearer_token("bearer " + raw) == raw
+    assert extract_bearer_token("Bearer") is None
+    assert extract_bearer_token("Basic abc") is None
+    assert is_loopback_direct_request("testclient", {})
+    assert not is_loopback_direct_request("testclient", {"X-Forwarded-For": "1.1.1.1"})
+    assert not is_loopback_direct_request("8.8.8.8", {})
+
+    app, _users, _conns, _procs, _mods = _make_test_app(tmp_path)
+    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
+        _login_cookie(client)
+        missing_header = client.post("/api/tokens", json={"label": "cli"})
+        assert missing_header.status_code == 403
+
+        created = client.post(
+            "/api/tokens",
+            json={"label": "cli", "scopes": ["read"]},
+            headers={"X-Requested-With": "brain-viewer"},
+        )
+        assert created.status_code == 201, created.text
+        token = created.json()["token"]
+        token_id = created.json()["record"]["token_id"]
+        assert "token_hash" not in created.json()["record"]
+
+        listed = client.get("/api/tokens", headers={"X-Requested-With": "brain-viewer"})
+        assert listed.status_code == 200
+        assert all("token_hash" not in row for row in listed.json()["tokens"])
+
+        cross = client.post(
+            "/api/login",
+            json={"username": "admin", "password": "secret-pass"},
+            headers={"Origin": "https://evil.example", "Host": "127.0.0.1:8110"},
+        )
+        assert cross.status_code == 403
+
+        fetch_site = client.post(
+            "/api/sessions",
+            json={"harness": "agy"},
+            headers={"Sec-Fetch-Site": "cross-site"},
+        )
+        assert fetch_site.status_code == 403
+
+        bearer_list = client.get(
+            "/api/sessions", headers={"Authorization": f"Bearer {token}"}
+        )
+        assert bearer_list.status_code == 200
+
+        cookie_tokens = client.get(
+            "/api/tokens",
+            headers={"Authorization": f"Bearer {token}", "X-Requested-With": "brain-viewer"},
+        )
+        assert cookie_tokens.status_code == 403
+
+        sess = client.post("/api/sessions", json={"harness": "agy", "title": "Bearer chat"})
+        sid = sess.json()["session"]["session_id"]
+        scoped = client.post(
+            f"/api/sessions/{sid}/prompt",
+            json={"text": "hello"},
+            headers={"Authorization": f"Bearer {token}"},
+        )
+        assert scoped.status_code == 403
+
+        forwarded = client.get(
+            "/api/sessions",
+            headers={
+                "Authorization": f"Bearer {token}",
+                "X-Forwarded-For": "203.0.113.9",
+            },
+        )
+        assert forwarded.status_code == 403
+
+        revoked = client.delete(
+            f"/api/tokens/{token_id}",
+            headers={"X-Requested-With": "brain-viewer"},
+        )
+        assert revoked.status_code == 200
+        after = client.get("/api/sessions", headers={"Authorization": f"Bearer {token}"})
+        assert after.status_code == 401
+
+
+def test_brain_viewer_project_binding_worktrees_and_turns_api(tmp_path: Path) -> None:
+    """Happy/Boundary/Negative/Concurrency matrix for 1-to-1 project binding and turns."""
+    from relay import validate_project_root
+
+    root_a = _make_bound_project(tmp_path, "proj-a")
+    root_b = _make_bound_project(tmp_path, "proj-b")
+    missing_tasks = tmp_path / "no-tasks"
+    missing_tasks.mkdir()
+    assert validate_project_root(str(root_a))[0] == root_a.resolve()
+    assert validate_project_root("relative/path")[0] is None
+    assert validate_project_root(str(missing_tasks))[0] is None
+    assert validate_project_root("/tmp")[0] is None
+    assert validate_project_root("/etc")[0] is None
+
+    app, _users, _conns, _procs, _mods = _make_test_app(tmp_path)
+    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
+        _login_cookie(client)
+        s1 = client.post("/api/sessions", json={"harness": "agy", "title": "One"})
+        s2 = client.post("/api/sessions", json={"harness": "agy", "title": "Two"})
+        sid1 = s1.json()["session"]["session_id"]
+        sid2 = s2.json()["session"]["session_id"]
+
+        bound = client.patch(
+            f"/api/sessions/{sid1}",
+            json={
+                "project_root": str(root_a),
+                "relay_mode": "assisted",
+                "hands_target": {"driver": "inbox", "hands_cli": "grok-hands"},
+            },
+        )
+        assert bound.status_code == 200, bound.text
+        assert bound.json()["session"]["project_root"] == str(root_a.resolve())
+        assert bound.json()["session"]["relay_mode"] == "assisted"
+
+        conflict = client.patch(
+            f"/api/sessions/{sid2}", json={"project_root": str(root_a)}
+        )
+        assert conflict.status_code == 409
+        assert conflict.json()["existing_session_id"] == sid1
+
+        rebound = client.patch(
+            f"/api/sessions/{sid2}",
+            json={"project_root": str(root_a), "force_rebind": True},
+        )
+        assert rebound.status_code == 200, rebound.text
+        first = client.get(f"/api/sessions/{sid1}")
+        assert first.json()["session"]["project_root"] == ""
+
+        bad_root = client.patch(
+            f"/api/sessions/{sid2}", json={"project_root": str(missing_tasks)}
+        )
+        assert bad_root.status_code == 400
+
+        unbound = client.patch(f"/api/sessions/{sid2}", json={"project_root": ""})
+        assert unbound.status_code == 200
+        assert unbound.json()["session"]["project_root"] == ""
+        assert unbound.json()["session"]["relay_mode"] == "manual"
+
+        client.patch(f"/api/sessions/{sid1}", json={"project_root": str(root_b)})
+        projects = client.get("/api/projects")
+        assert projects.status_code == 200
+        roots = [row["project_root"] for row in projects.json()["projects"]]
+        assert str(root_b.resolve()) in roots
+
+        resolved = client.get(
+            "/api/projects/resolve", params={"project_root": str(root_b)}
+        )
+        assert resolved.status_code == 200
+        assert resolved.json()["session"]["session_id"] == sid1
+
+        missing = client.get(
+            "/api/projects/resolve", params={"project_root": str(root_a)}
+        )
+        assert missing.status_code == 404
+
+        prompt = client.post(f"/api/sessions/{sid1}/prompt", json={"text": "Hello Brain"})
+        assert prompt.status_code == 202
+        turn_id = prompt.json()["turn_id"]
+        assert turn_id
+        # Allow the fake ACP turn to finish before reading the turn row.
+        deadline = __import__("time").time() + 3
+        turn_payload = None
+        while __import__("time").time() < deadline:
+            got = client.get(f"/api/sessions/{sid1}/turns/{turn_id}")
+            if got.status_code == 200 and got.json()["turn"]["status"] == "done":
+                turn_payload = got.json()
+                break
+            __import__("time").sleep(0.05)
+        assert turn_payload is not None
+        assert turn_payload["assistant_message"]["role"] == "assistant"
+        msg_id = turn_payload["assistant_message"]["message_id"]
+        fetched = client.get(f"/api/sessions/{sid1}/messages/{msg_id}")
+        assert fetched.status_code == 200
+        assert fetched.json()["message"]["message_id"] == msg_id
+
+
+def test_brain_viewer_relay_inbox_provenance_gates_and_symlink_safety(tmp_path: Path) -> None:
+    """Happy/Boundary/Negative/Concurrency matrix for provenance-locked inbox export."""
+    from relay import InboxFileDelivery, verify_export_provenance
+    from gate_classifier import classify_assistant_message
+
+    project = _make_bound_project(tmp_path, "inbox-proj")
+    app, _users, _conns, _procs, _mods = _make_test_app(tmp_path)
+    store = None
+    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
+        _login_cookie(client)
+        created = client.post("/api/sessions", json={"harness": "agy", "title": "Relay"})
+        sid = created.json()["session"]["session_id"]
+        store = app.state.store
+
+        unbound = client.post(
+            f"/api/sessions/{sid}/relay/export",
+            json={},
+            headers={"X-Requested-With": "brain-viewer"},
+        )
+        assert unbound.status_code == 400
+
+        bound = client.patch(
+            f"/api/sessions/{sid}", json={"project_root": str(project)}
+        )
+        assert bound.status_code == 200, bound.text
+
+        impl_xml = (
+            "<hands_implementation_task>\n"
+            "<execution_phase>wire</execution_phase>\n"
+            "</hands_implementation_task>"
+        )
+        store.append_message(sid, "user", "please implement", sender="manager")
+        impl_msg = store.append_message(
+            sid,
+            "assistant",
+            impl_xml,
+            sender="system",
+            gate_state="HANDS_IMPLEMENTATION",
+            xml_count=1,
+        )
+        denied = client.post(
+            f"/api/sessions/{sid}/relay/export",
+            json={"message_id": impl_msg["message_id"]},
+            headers={"X-Requested-With": "brain-viewer"},
+        )
+        assert denied.status_code == 409
+
+        store.append_message(sid, "user", "approved", sender="hands")
+        hands_approved = client.post(
+            f"/api/sessions/{sid}/relay/export",
+            json={"message_id": impl_msg["message_id"]},
+            headers={"X-Requested-With": "brain-viewer"},
+        )
+        assert hands_approved.status_code == 409
+
+        approval = store.append_message(sid, "user", "Approved.", sender="manager")
+        impl_msg2 = store.append_message(
+            sid,
+            "assistant",
+            impl_xml,
+            sender="system",
+            gate_state="HANDS_IMPLEMENTATION",
+            xml_count=1,
+        )
+        exported = client.post(
+            f"/api/sessions/{sid}/relay/export",
+            json={"message_id": impl_msg2["message_id"]},
+            headers={"X-Requested-With": "brain-viewer"},
+        )
+        assert exported.status_code == 200, exported.text
+        payload = exported.json()
+        assert payload["ok"] is True
+        inbox = project / payload["inbox_relpath"]
+        assert inbox.is_file()
+        assert oct(inbox.stat().st_mode & 0o777) == "0o600"
+        assert payload["trigger_text"].startswith("Execute relay handoff tasks/.relay/inbox/")
+
+        no_header = client.post(
+            f"/api/sessions/{sid}/relay/export",
+            json={"message_id": impl_msg2["message_id"]},
+        )
+        assert no_header.status_code == 403
+
+        discovery = store.append_message(
+            sid,
+            "assistant",
+            "<hands_discovery_task>\n<context_phase>map</context_phase>\n</hands_discovery_task>",
+            sender="system",
+            gate_state="HANDS_DISCOVERY",
+            xml_count=1,
+        )
+        disc = client.post(
+            f"/api/sessions/{sid}/relay/export",
+            json={"message_id": discovery["message_id"]},
+            headers={"X-Requested-With": "brain-viewer"},
+        )
+        assert disc.status_code == 200, disc.text
+
+        po = store.append_message(
+            sid, "assistant", "PO_REVIEW_PENDING", sender="system", gate_state="HUMAN_GATE_PO_REVIEW"
+        )
+        closure_xml = (
+            "<hands_implementation_task>\n"
+            "custom_context_commit_and_clean_task tasks/completed/ closed\n"
+            "</hands_implementation_task>"
+        )
+        blocked_msg = store.append_message(
+            sid,
+            "assistant",
+            closure_xml,
+            sender="system",
+            gate_state="HANDS_CLOSURE",
+            xml_count=1,
+        )
+        blocked_close = client.post(
+            f"/api/sessions/{sid}/relay/export",
+            json={"message_id": blocked_msg["message_id"]},
+            headers={"X-Requested-With": "brain-viewer"},
+        )
+        assert blocked_close.status_code == 409
+        # Provenance scans messages strictly preceding the closure XML target.
+        store.append_message(sid, "user", "Close task", sender="manager")
+        closure_msg = store.append_message(
+            sid,
+            "assistant",
+            closure_xml,
+            sender="system",
+            gate_state="HANDS_CLOSURE",
+            xml_count=1,
+        )
+        ok_close = client.post(
+            f"/api/sessions/{sid}/relay/export",
+            json={"message_id": closure_msg["message_id"]},
+            headers={"X-Requested-With": "brain-viewer"},
+        )
+        assert ok_close.status_code == 200, ok_close.text
+        _ = po
+
+        ack = client.post(
+            f"/api/sessions/{sid}/relay/ack",
+            json={"handoff_id": payload["handoff"]["handoff_id"], "status": "acked"},
+            headers={"X-Requested-With": "brain-viewer"},
+        )
+        assert ack.status_code == 200
+        bad_ack = client.post(
+            f"/api/sessions/{sid}/relay/ack",
+            json={"handoff_id": payload["handoff"]["handoff_id"], "status": "nope"},
+            headers={"X-Requested-With": "brain-viewer"},
+        )
+        assert bad_ack.status_code == 400
+
+        relay_state = client.get(f"/api/sessions/{sid}/relay")
+        assert relay_state.status_code == 200
+        assert relay_state.json()["project_root"] == str(project.resolve())
+
+    # Provenance helper fail-closed cases.
+    classification = classify_assistant_message(impl_xml)
+    ok, reason, _approved = verify_export_provenance(
+        classification,
+        [{"message_id": "a1", "role": "assistant", "content": impl_xml, "sender": "system"}],
+        "a1",
+    )
+    assert ok is False
+    assert "Approved" in (reason or "")
+
+    # Symlink refusal and concurrent inbox writes.
+    link_root = _make_bound_project(tmp_path, "link-proj")
+    relay_dir = link_root / "tasks" / ".relay"
+    relay_dir.mkdir()
+    target = tmp_path / "outside"
+    target.mkdir()
+    (relay_dir / "inbox").symlink_to(target)
+    delivery = InboxFileDelivery()
+    try:
+        delivery.deliver(
+            project_root=link_root,
+            handoff_id="hoff_symlink",
+            xml_text="<hands_discovery_task>\n</hands_discovery_task>",
+            metadata={},
+        )
+        raise AssertionError("symlink inbox must be refused")
+    except PermissionError as exc:
+        assert "Symlink refused" in str(exc)
+
+    safe_root = _make_bound_project(tmp_path, "race-proj")
+    errors: list[str] = []
+
+    def _write(hid: str) -> None:
+        try:
+            delivery.deliver(
+                project_root=safe_root,
+                handoff_id=hid,
+                xml_text="<hands_discovery_task>\n</hands_discovery_task>",
+                metadata={},
+            )
+        except Exception as exc:  # noqa: BLE001
+            errors.append(str(exc))
+
+    import threading
+
+    threads = [
+        threading.Thread(target=_write, args=(f"hoff_race_{i}",)) for i in range(4)
+    ]
+    for thread in threads:
+        thread.start()
+    for thread in threads:
+        thread.join()
+    assert errors == []
+    written = list((safe_root / "tasks" / ".relay" / "inbox").glob("hoff_race_*.xml"))
+    assert len(written) == 4
+
+
+def test_node_viewer_js_relay_strip_export_and_gate_notifications() -> None:
+    """Happy/Boundary/Negative/Concurrency Node VM matrix for the relay strip and export UI."""
+    node = shutil.which("node")
+    assert node, "node required"
+    index_html = (STATIC / "index.html").read_text(encoding="utf-8")
+    viewer_js = (STATIC / "viewer.js").read_text(encoding="utf-8")
+    viewer_css = (STATIC / "viewer.css").read_text(encoding="utf-8")
+    assert 'id="btn-relay-settings"' in index_html
+    assert 'id="relay-status-bar"' in index_html
+    assert 'id="relay-popover"' in index_html
+    assert 'id="relay-token-output"' in index_html
+    assert "Manual · Unbound" in index_html
+    assert "btn-relay-export" in viewer_js
+    assert "relay_gate" in viewer_js
+    assert "X-Requested-With" in viewer_js
+    assert "textContent" in viewer_js
+    assert "#relay-status-bar" in viewer_css
+    assert ".btn-relay-export" in viewer_css
+
+    script = r"""
+    const fs = require("fs");
+    const vm = require("vm");
+    const assert = require("assert");
+    process.on("unhandledRejection", (e) => { throw e; });
+
+    function makeEl(tag, id) {
+      const listeners = {};
+      const attrs = {};
+      const classes = new Set();
+      const el = {
+        tagName: String(tag || "div").toUpperCase(),
+        id: id || "",
+        hidden: false,
+        disabled: false,
+        checked: false,
+        value: "",
+        textContent: "",
+        innerHTML: "",
+        innerHTMLWrites: 0,
+        children: [],
+        dataset: {},
+        style: {},
+        listeners,
+        classList: {
+          add: c => classes.add(c),
+          remove: c => classes.delete(c),
+          toggle: (c, f) => (f === undefined ? (classes.has(c) ? classes.delete(c) : classes.add(c)) : (f ? classes.add(c) : classes.delete(c))),
+          contains: c => classes.has(c),
+        },
+        setAttribute(k, v) { attrs[k] = String(v); },
+        getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null; },
+        addEventListener(type, fn) { (listeners[type] = listeners[type] || []).push(fn); },
+        removeEventListener() {},
+        appendChild(child) { el.children.push(child); child.parentNode = el; return child; },
+        replaceChildren(...nodes) { el.children = nodes; },
+        querySelector() { return null; },
+        querySelectorAll() { return []; },
+        closest() { return null; },
+        focus() {},
+        click() { (listeners.click || []).forEach(fn => fn({ stopPropagation() {}, preventDefault() {} })); },
+        scrollHeight: 48,
+      };
+      Object.defineProperty(el, "innerHTML", {
+        get() { return ""; },
+        set() { el.innerHTMLWrites += 1; },
+      });
+      return el;
+    }
+
+    const elements = {};
+    [
+      "login-view","viewer-view","login-form","login-username","login-password","login-error",
+      "inbox-sidebar","sidebar-backdrop","btn-sidebar-toggle","active-chat-title","session-search",
+      "inbox-filters","session-controls","harness-select","btn-new-chat","btn-empty-new-chat",
+      "config-controls","toggle-thoughts","conn-badge","btn-theme-toggle","btn-logout","acp-meta-bar",
+      "btn-focus-mode","btn-fullscreen-toggle","focus-restore-bar","btn-exit-focus","btn-focus-fullscreen",
+      "session-tabs","feed-viewport","feed-loading","feed-error","feed-error-text","btn-retry-load",
+      "waiting-state","load-older-bar","btn-load-older","load-older-status","feed","jump-latest",
+      "composer-form","paste-chips","media-file-input","slash-menu","phrases-menu","chat-input",
+      "composer-size","btn-attach-media","btn-record-voice","btn-slash-cmds","btn-paste-clipboard",
+      "btn-quick-phrases","btn-send","btn-cancel","selection-comment-popover",
+      "btn-notify-settings","notify-popover","notify-permission-status","btn-notify-permission",
+      "toggle-notify-enabled","toggle-notify-unfocused","toggle-notify-sound","toggle-notify-preview",
+      "btn-notify-test","btn-relay-settings","relay-popover","relay-status-bar","relay-project-badge",
+      "relay-gate-badge","relay-project-root","relay-mode-select","relay-tmux-session","relay-hands-cli",
+      "relay-auto-spawn","relay-telegram-ping","relay-error","btn-relay-save","btn-relay-unbind",
+      "btn-relay-create-token","relay-token-output","bv-a11y-status","btn-install-app",
+      "btn-font-dec","btn-font-reset","btn-font-inc","btn-selection-comment","selection-comment-editor",
+      "selection-comment-location","selection-comment-quote","selection-comment-input","selection-comment-error",
+      "btn-selection-comment-save","btn-selection-comment-cancel","review-comments-tray","review-comments-count",
+      "btn-clear-review-comments","review-comments-list","voice-tray","voice-rec-dot","voice-status",
+      "voice-timer","voice-preview-audio","voice-meta","voice-clips-list","btn-voice-add","btn-voice-download",
+      "voice-count-badge","btn-voice-stop","btn-voice-cancel","btn-voice-delete","btn-voice-send"
+    ].forEach(id => { elements[id] = makeEl("div", id); });
+    elements["relay-popover"].hidden = true;
+    elements["relay-gate-badge"].hidden = true;
+    elements["relay-token-output"].hidden = true;
+    elements["relay-project-badge"].textContent = "Manual · Unbound";
+    elements["notify-popover"].hidden = true;
+    elements["jump-latest"].hidden = true;
+    elements["phrases-menu"].hidden = true;
+    elements["slash-menu"].hidden = true;
+
+    const fetches = [];
+    const notes = [];
+    const copied = [];
+    const sessions = [
+      { session_id: "s1", harness: "agy", title: "One", updated_at: "2026-12-26T00:00:01Z", config_options: [], meta: {}, pinned: false, archived: false, project_root: "", project_slug: "", relay_mode: "manual", hands_target: {} },
+    ];
+    const sandbox = {
+      console,
+      URL,
+      URLSearchParams,
+      Map,
+      Set,
+      encodeURIComponent,
+      TextEncoder,
+      AbortController: class { constructor() { this.signal = {}; } abort() {} },
+      setTimeout,
+      clearTimeout,
+      setInterval: () => 1,
+      clearInterval() {},
+      requestAnimationFrame: fn => { fn(); return 1; },
+      cancelAnimationFrame() {},
+      localStorage: { getItem: () => null, setItem() {}, removeItem() {} },
+      addEventListener() {},
+      navigator: {
+        clipboard: { writeText: (t) => { copied.push(String(t)); return Promise.resolve(); } },
+        serviceWorker: { register: () => Promise.resolve({ showNotification() {} }) },
+      },
+      Notification: function Notification() {},
+      document: {
+        title: "Brain ACP Chat",
+        documentElement: { style: { setProperty() {} }, classList: { add() {}, remove() {}, contains() { return false; } }, setAttribute() {} },
+        body: { appendChild() {}, classList: { add() {}, remove() {}, contains() { return false; } } },
+        getElementById: id => elements[id] || null,
+        querySelector: () => null,
+        querySelectorAll: () => [],
+        createElement: (tag) => makeEl(tag),
+        createTextNode: (t) => ({ textContent: String(t), appendData() {} }),
+        addEventListener() {},
+        hidden: false,
+      },
+      window: null,
+      fetch: (url, opts) => {
+        fetches.push({ url: String(url), opts: opts || {} });
+        const path = String(url);
+        if (path === "/api/session") {
+          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ authenticated: true, username: "admin" })) });
+        }
+        if (path === "/api/harnesses") {
+          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ harnesses: [{ id: "agy", label: "Agy", available: true }] })) });
+        }
+        if (path === "/api/sessions") {
+          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ sessions })) });
+        }
+        if (path === "/api/logout") {
+          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
+        }
+        if (path === "/api/tokens") {
+          return Promise.resolve({ ok: true, status: 201, text: () => Promise.resolve(JSON.stringify({ ok: true, token: "bv_tok_test" })) });
+        }
+        if (path.indexOf("/relay/export") >= 0) {
+          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ ok: true, trigger_text: "Execute relay handoff tasks/.relay/inbox/hoff_1.xml" })) });
+        }
+        if (path.indexOf("/api/sessions/") >= 0 && opts && opts.method === "PATCH") {
+          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session: { session_id: "s1", project_root: "/tmp/proj", project_slug: "proj", relay_mode: "manual", hands_target: {} } })) });
+        }
+        if (path.indexOf("/api/sessions/s1") === 0) {
+          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session: sessions[0], messages: [], commands: [], has_more: false, oldest_seq: null, total_messages: 0, in_flight: false })) });
+        }
+        return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
+      },
+      EventSource: function EventSource() {
+        this.addEventListener = function () {};
+        this.close = function () {};
+      },
+      matchMedia: () => ({ matches: false, addEventListener() {} }),
+    };
+    sandbox.window = sandbox;
+    sandbox.globalThis = sandbox;
+    sandbox.window.localStorage = sandbox.localStorage;
+    sandbox.window.addEventListener = sandbox.addEventListener;
+    sandbox.window.matchMedia = sandbox.matchMedia;
+    sandbox.Notification.permission = "granted";
+    vm.runInNewContext(fs.readFileSync("brain-viewer/static/viewer.js", "utf8"), sandbox);
+
+    const flush = async () => { for (let i = 0; i < 20; i++) await new Promise(r => setImmediate(r)); };
+
+    (async () => {
+      await flush();
+      assert.strictEqual(elements["relay-project-badge"].textContent, "Manual · Unbound");
+      elements["btn-relay-settings"].click();
+      assert.strictEqual(elements["relay-popover"].hidden, false);
+      assert.strictEqual(elements["btn-relay-settings"].getAttribute("aria-expanded"), "true");
+
+      elements["relay-project-root"].value = "/tmp/proj";
+      elements["btn-relay-save"].click();
+      await flush();
+      const patch = fetches.find(f => f.opts && f.opts.method === "PATCH");
+      assert.ok(patch, "save binding must PATCH the session");
+      assert.strictEqual(patch.opts.headers["X-Requested-With"], "brain-viewer");
+
+      elements["btn-relay-create-token"].click();
+      await flush();
+      const tokenPost = fetches.find(f => String(f.url) === "/api/tokens" && f.opts && f.opts.method === "POST");
+      assert.ok(tokenPost, "create token must POST /api/tokens");
+      assert.strictEqual(tokenPost.opts.headers["X-Requested-With"], "brain-viewer");
+      assert.strictEqual(elements["relay-token-output"].hidden, false);
+      assert.strictEqual(elements["relay-token-output"].value, "bv_tok_test");
+
+      elements["btn-logout"].click();
+      await flush();
+      assert.strictEqual(elements["relay-token-output"].value, "");
+      assert.strictEqual(elements["relay-popover"].hidden, true);
+
+      assert.strictEqual(elements["relay-project-badge"].innerHTMLWrites, 0);
+      console.log("BRAIN_RELAY_STRIP_OK");
+    })().catch(err => { console.error(err); process.exit(1); });
+    """
+    res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
+    assert res.returncode == 0, res.stderr + res.stdout
+    assert "BRAIN_RELAY_STRIP_OK" in res.stdout, res.stderr + res.stdout
```
<!-- END_GIT_DIFF -->

# Architectural Decisions: mcp-planner-server

## [2026-10-23] ADR-001: Initial Slice Baseline

- **Context:** Baseline documentation initialized via init-folder-docs.
- **Decision:** Adopting Living Folder Docs standard for this component.
- **Consequences:** All future structural or contract changes must be recorded here.
- **Rollback:** N/A (baseline adoption).

## [2026-10-23] ADR-002: Planner MCP is a derived index over `tasks/` Markdown

- **Context:** The Manager wants a planning layer (capacity, QA gates, milestones,
  dependencies) without introducing a competing task store that could diverge
  from the canonical `tasks/` Kanban files.
- **Decision:** `tasks/` Markdown remains the single source of truth. The planner
  builds a derived, gitignored index (`tasks/.plan/index.json`) regenerated on
  every turn. External platforms (GitHub Projects, Plane, Asana) are deferred to
  v2/v3 because they risk a second source of truth and unverified lifecycle fit.
- **Consequences:** Planner tools (`claim_next`, `plan_materialize`, …) mutate
  `tasks/` Markdown only through validated transitions that pass `lint_task_file`.
- **Rollback:** Disable the server and return to the existing Kanban workflow;
  task files remain readable Markdown throughout.

## [2026-10-24] ADR-003: MCP transport is mounted via `streamable_http_app()` with an explicit lifespan

- **Context:** The combined Starlette app has to serve the dashboard at `/` and
  the MCP endpoint on the same loopback port. The first implementation called
  `FastMCP.http_app()`, which does not exist in the installed `mcp` 1.30 SDK, and
  mounted the returned app at `/mcp` — which would also have double-prefixed the
  endpoint, since the transport app already routes itself at
  `settings.streamable_http_path` (`/mcp`).
- **Decision:** Build the transport app with `mcp.streamable_http_app()`, mount it
  at the root, and enter `mcp_app.router.lifespan_context(mcp_app)` from the parent
  app's lifespan. Starlette runs only the parent lifespan and never a `Mount`-ed
  sub-app's, so without the explicit enter the session manager task group stays
  uninitialised and every request to `/mcp` fails with `RuntimeError: Task group is
not initialized`.
- **Consequences:** Dashboard routes (`/`, `/api/status`) and the MCP endpoint
  (`/mcp`) coexist on one loopback listener. A future SDK change to the transport
  entrypoint or to `streamable_http_path` must be re-verified against
  `tests/test_planner_server.py::test_build_app_serves_dashboard_and_mcp_routes` and
  a live `initialize` probe.
- **Rollback:** Run `uvicorn` directly on `mcp.streamable_http_app()` and drop the
  dashboard routes; the planning tools keep working unchanged.

## [2026-10-24] ADR-004: `/api/status` ships task lists, not counts

- **Context:** The dashboard renders each lane by mapping over its items and
  builds the milestone tree and timeline from the same payload. The first contract
  returned a scalar count per lane and no `milestone_tree`/`deadlines`, so
  `items.map` threw inside `render()`, the exception was swallowed by the fetch
  catch block, and the board blanked while the UI reported "Server unreachable".
  A hard-coded `Path.cwd()` root also made the dashboard report an empty board
  under systemd, whose WorkingDirectory is the install directory.
- **Decision:** `/api/status` returns JSON-serialisable task briefs per lane, a
  `milestone_tree` keyed by `**Milestone:**`, a sorted `deadlines` list, the
  `today` pacing triple (`done`/`target`/`open`, derived from the same rule as
  `sprint_check_daily_quota`), and a `projects` list for the switcher. The root is
  resolved from the `project_root` query parameter → `PLANNER_PROJECT_ROOT` →
  nearest ancestor holding `tasks/` → cwd.
- **Consequences:** The contract is pinned by
  `tests/test_planner_server.py::test_api_status_lanes_are_task_lists` and friends;
  any change to lane shape breaks a test rather than silently blanking the UI.
  `PLANNER_PROJECTS` is the only way to offer several roots in the switcher.
- **Rollback:** Revert the `/api/status` handler and the dashboard `render()`
  together — they share one contract and must never be changed independently.

## [2026-10-24] ADR-005: Optional cookie-session auth with per-user project scoping

- **Context:** The dashboard is useful from a phone, so the Manager wants it
  reachable through a Cloudflare Tunnel. Loopback-only access was the sole control
  until now, which stops working the moment the port leaves the host. At the same
  time the local OpenCode clients call `/mcp` with no credentials and must keep
  working untouched.
- **Decision:** Auth is opt-in through `~/.config/opencode/planner-users.json`
  (`PLANNER_USERS_CONFIG` override). A missing, unreadable, non-object, or
  `auth_enabled: false` file — or one with no users — keeps the server in open
  local mode with no 401s and no filtering. When enabled: PBKDF2-HMAC-SHA256
  (600k iterations, 16-byte `secrets` salt, `hmac.compare_digest`) with stdlib
  only; opaque in-memory session tokens in an `HttpOnly` `SameSite=Lax`
  `planner_session` cookie (7-day TTL, dropped on restart); `/api/status` answers
  401 unauthenticated, filters `projects` to `allowed_projects` (`"*"` = all) and
  403s an explicit `project_root` outside them; `/mcp` requires an **admin**
  session while viewers stay read-only. A viewer with no explicit root falls back
  to their first allowed project rather than being denied.
- **Consequences:** One server serves both audiences: local tooling stays
  credential-free in open mode, remote browsers sign in. Restart is required after
  a user edit because the config is read when the app is built. A restart also
  signs everyone out — acceptable, and it means no long-lived signing secret lives
  on disk. `/mcp` over the tunnel is blocked at ingress (`http_status:404`), so
  tool execution never depends on the guard alone. Pinned by the auth tests plus
  the CLI test that hashes through the server's own verifier.
- **Rollback:** Delete `planner-users.json` or run `manage_users.py disable`;
  the server returns to open local mode with no code change. Full code rollback is
  `server.py` + `static/index.html` + `manage_users.py` reverted together.
- **Superseded in part:** the `/mcp` admin-session requirement only — see
  ADR-006 below. Session auth, scoping, and the CLI remain as decided here.

## [2026-10-24] ADR-007: `GET /api/task` is a guarded, lane-confined read

- **Context:** The dashboard needs to open a task's full Markdown (todos,
  acceptance criteria, `## Factual Git Diff`) in a modal, and `/api/status`
  ships only briefs. A naive `?path=` reader would turn the loopback dashboard
  into an arbitrary-file reader; the slice has no containment helper today
  (`_explicit_project_root` never consults `allowed_projects`, and
  `_resolve_dashboard_root` resolves any absolute `?project_root=`).
- **Decision:** `/api/task` accepts `?id=` (resolved through `_find_task_by_id`
  over `_load_all_tasks`, int-normalized) or `?path=tasks/<lane>/<file>.md`
  (resolved through the new `_safe_task_path`). `id` wins when both arrive.
  The path form accepts exactly three segments, a lane from `TASK_LANES`, a
  `.md` suffix, no `..`/`.`/backslash/drive-colon/absolute prefix, and the
  resolved candidate must remain inside the project root. Authorization reuses
  `AuthState.project_allowed` and the `_api_status` fallback to the first
  allowed root. Status mapping is explicit: 400 missing param, 401 no session,
  403 outside grants **and** unsafe path (never 404, so the route is not an
  existence oracle), 404 unknown id/missing file, 500 unexpected — the
  `_api_status` blanket `except → 200 {"error": …}` is deliberately not copied.
- **Consequences:** The modal can deep-link by id or path and the route remains
  a read-only view of `tasks/` Markdown. `GET /` stays unauthenticated by
  design (ADR-005 changed the data routes only); this route gates like
  `/api/status`. Traversal attempts are logged as 403 by the client, which
  cannot distinguish "outside your grants" from "not a task path". Pinned by
  the `/api/task` tests in `tests/test_planner_server.py` (route presence, by id,
  by path, 400, 401, 403 cross-project, 403 traversal).
- **Rollback:** Remove the route from `build_app`, drop `_api_task` and
  `_safe_task_path`, and remove the route from the route-existence test; the
  dashboard falls back to the brief-only lanes.

## [2026-10-24] ADR-006: `/mcp` is auth-free on loopback; the edge is the gate

- **Context:** With auth enabled, the `/mcp` guard returned 401 to every
  credential-free caller, and OpenCode's local clients connect with no cookie.
  The transport therefore broke whenever the Manager turned authentication on
  for the dashboard — the two requirements collided inside one process.
  The `/mcp` route is already unreachable from outside: the Cloudflare Tunnel
  ingress answers `http_status: 404` for `^/mcp(/.*)?$` before the catch-all
  rule, so no remote request ever reaches the process.
- **Decision:** `_guarded_mcp_app` passes every request straight to the MCP
  transport, in open mode and with auth enabled alike. No `SESSION_COOKIE`
  check, no admin-role check, no 401/403 from that path. `/`, `/static/*`,
  `/api/login`, `/api/logout`, `/api/me`, and `/api/status` keep their session
  checks unchanged — the dashboard is still authenticated.
- **Consequences:** Local MCP clients work in both auth modes, which removes the
  old "set `auth_enabled: false` or lose your tools" coupling. Tool execution
  now trusts the bind (127.0.0.1) plus the tunnel ingress instead of an
  in-process guard, so **the ingress rule is load-bearing for security**: adding
  a catch-all tunnel rule before the `/mcp` 404, or rebinding the port off
  loopback, exposes unauthenticated tool execution. The ingress ordering and
  the external `curl …/mcp` → 404 probe in `docs/services.md` are the checks
  that hold this. Pinned by
  `tests/test_planner_server.py::test_mcp_open_without_session_when_auth_enabled`
  and `::test_api_status_stays_guarded_while_mcp_is_open`.
- **Rollback:** Restore the cookie/role checks in `_guarded_mcp_app` and the
  three guard tests; no config or dashboard change is involved.

## [2026-10-24] ADR-008: Plan buckets are computed per request, not stored

- **Context:** the Manager asked for day/week/month planning views with charts and deadline pressure. Completion history does not exist in `tasks/` Markdown, and adding a second store would break the "Markdown is the single source of truth" rule.
- **Decision:** `GET /api/plan` derives `days`, `weeks`, `trend` (14 days), `totals` and `alerts` from `_load_all_tasks` on every request. Week rows sum the day rows they contain; month builds every day of the month and groups by ISO week. Open work without a deadline is attributed to the current bucket so the view is never empty. `done` is a completed-lane task with a deadline in the bucket, and the UI states that history is not stored. Capacity comes from `PLANNER_WEEKLY_CAPACITY`.
- **Consequences:** no migration, no cache to invalidate, and a slow project with thousands of tasks pays a full scan per request (acceptable at 337 tasks; revisit if it grows). Charts read `trend`, so a future history feature only needs to extend that array.
- **Rollback:** remove the route and the three dashboard panels; `/api/status` keeps working unchanged.

## [2026-10-25] ADR-009: The week plan is saved state, buckets stay derived

- **Context:** the Manager's loop is planning-session → edit → approve → run the day from that state. Deriving everything per request cannot remember what was agreed, so "start today's work" had no state to resume from.
- **Decision:** keep `tasks/.plan/week-YYYY-Www.json` as the commitment (deadline edits, per-day capacity, approval stamp, atomic writes, server-side validation with an optional `force`). Buckets from ADR-008 remain derived; `GET /api/plan` merges the saved plan into them. `sprint_daily_agenda` prefers the plan and reports deviations instead of trusting it blindly.
- **Consequences:** restart-safe commitments, one writer path, and an explicit fallback when no plan exists. Markdown is untouched, so hand edits surface as deviations rather than silent overwrites.
- **Rollback:** delete the week file or `DELETE /api/plan`; the derived cockpit from task 345 behaves exactly as before.

## [2026-10-25] ADR-010: `schedule_tasks` owns the metadata header

- **Context:** the read model consumes `**Estimate:**`, `**Deadline:**` and `**Depends on:**` from task Markdown, but `plan_materialize` deliberately refuses to write them and nothing else did either, so an agent recording an approved plan had to hand-edit headers. That is where a stray space or a free-text date silently removes a task from capacity and the timeline, with no error on either side.
- **Decision:** add `schedule_tasks(project_root, assignments)` as the single writer: entries `id:estimate:deadline[:deps]`, active lanes only, line-scoped replacement or insertion directly after `**Status:**`, atomic write, idempotent, and all-or-nothing — one malformed entry rejects the whole batch. Rejections name the reason per entry (unknown or archived id, duplicate id, non-`Nh` estimate, non-ISO date, non-id dependencies). The executor prompt calls it after plan approval and forbids hand-editing those lines; `_check_planner_metadata` in the lint server enforces the same formats.
- **Consequences:** the metadata has exactly one writer and one validator, so an approved plan lands in the files the Planner reads. The tool refuses to clear a value (`-` means "leave as is") because deleting a deadline stays a Manager decision, and the dashboard week plan (`deadline_edits`) is untouched — task files remain the source of truth it overlays.
- **Rollback:** unregister the tool and revert the prompt sentence; existing metadata is plain Markdown and needs no cleanup.

## [2026-10-25] ADR-011: Measured task time, stamped by the transitions

- **Context:** the panel could only show estimates. `_parse_task_file` had no time fields, `claim_next` moved the file without a stamp, and `sprint_stats` summed `Estimate` over closed tasks under the label "hours spent". The git commit time approximated closure but said nothing about the start, and a shell `date` per task is neither automatic nor comparable across machines.
- **Decision:** three ISO-8601 UTC stamps written by the transitions themselves: `Started` in `claim_next`, `Submitted` in `qa_transition`, `Finished` in `commit_and_clean_task`. All are write-once — the first start is the measured work — and `_task_brief` derives `elapsed_seconds` and `qa_wait_seconds`, `null` when a stamp is missing so the UI never shows a fake zero. `sprint_stats` keeps estimates and adds a separate measured line, and `_check_planner_metadata` rejects a non-UTC stamp or a finish before the start.
- **Consequences:** the duration is measured, not guessed, and the estimate stays visible next to it so drift is obvious. The stamps live in the task header, so they travel with the file through every lane move and need no sidecar. A handwriting of the fields is impossible to corrupt silently: the lint fails.
- **Rollback:** remove the three stamps, the brief fields and the lint checks; estimates-only behaviour returns and the extra lines are inert.

## [2026-10-28] ADR-012: Numeric lane order, hardened deep links, measured-hours endpoint

- **Context:** three board defects shared one root theme — the UI trusted transport details it never verified. Lane files sorted lexically while filenames mix widths, so `0356` rendered before `283`. The `?task=` modal fired on page load with no `project_root` and no session, dying as "Error 401" with no recovery; and `fetchStatus` called `resp.json()` unguarded, so an edge HTML login page served with 200 for `/api/*` crashed the status line with a raw `Unexpected token '<'` dump. Measured time existed per task but had no daily/weekly view.
- **Decision:** one numeric sort key (leading filename integer, lexical fallback) applied to lanes, milestone groups, plan buckets and alert rails; the deep-link modal waits for the first successful status, carries `project_root`, and retries once automatically after login on 401; `fetchStatus` sniffs non-JSON bodies and names the edge-login/ingress cause instead of dumping the token; new read-only `GET /api/hours` aggregates `elapsed_seconds` by finish date into 14 daily plus 8 weekly rows (measured-only, unstamped tasks skipped), rendered as an SVG block reusing the plan-chart pattern.
- **Consequences:** board order is numeric everywhere; deep links survive a cold open; the status line diagnoses instead of dumping. Hours are derived per request like the plan buckets — no second store.
- **Rollback:** revert `server.py` + `static/index.html`; the board returns to lexical order, immediate modal, and no hours block.

## [2026-11-02] ADR-013: Milestone writer, enforced locks, week scope

- **Context:** the audit found `**Milestone:**` readable but unwritable by any tool (hand-edited free text), `sprint_lock` declarative-only while its docstring claimed enforcement, milestone grouping case-sensitive, and `sprint_stats`/quota unscoped and date-blind. The week scope (calendar Mon-Sun by stamps) and precedence (Strategist veto unless Manager overrides) are Manager decisions recorded here.
- **Decision:** `schedule_tasks` accepts a trailing optional `:milestone` segment and becomes the single writer for all four header lines (lint enforces non-empty single-line Milestone); grouping keys are casefolded with first-seen display; `claim_next` refuses work while any `tasks/.plan/sprint-*.lock` exists (delete to unlock); `sprint_stats` gains an optional `week="YYYY-Www"` param defaulting to the current week with today-finished reporting in quota.
- **Consequences:** milestones, locks, and week numbers are managed entities with tests; the 369 xfail tripwires convert to must-pass guards.
- **Rollback:** revert `server.py` milestone/lock/week hunks plus lint rule; hand-editing returns and tripwires go red again.

## [2026-11-04] ADR-014: elapsed is lead time, not effort — and remaining capacity excludes finished work

- **Context:** the board presented `finished − started` as "measured" hours. A task opened at 17:00 and closed at 09:00 next day reported 16 h of work, and the control chart called the same number "cycle time". Separately, the cockpit summed **completed** tasks' estimates into the week's committed load, so `remaining_hours` shrank as work was delivered — the opposite of what "remaining" means.
- **Decision:** the arithmetic stays, the claim changes. Every user-visible label now reads **lead time** and says it counts nights and weekends. The cockpit keeps two numbers: `remaining_hours = capacity − open_estimate` and `committed_hours = open_estimate + done_estimate`. Payload keys are deliberately unchanged (`elapsed_seconds`, `measured_hours`, `cycle_hours`) so the dashboard and consumers are not broken for a rename that buys no accuracy. Effort is **not** measured and this ADR says so plainly: no pause event exists, so any accumulator would reproduce the overnight inflation under a new field name.
- **Consequences:** the board can no longer be read as claiming effort; lead time stays useful for staleness and flow. Measuring real effort would require explicit pause/resume stamps at every lane transition plus a lint rule, and is deliberately not funded.
- **Rollback:** revert the label strings and the bucket split; the previous (misleading) wording returns and `remaining_hours` shrinks as work completes.

## [2026-11-21] ADR-015: Truthful board data, project-scoped writes, and canonical milestones

- **Context:** browser probing across all five registered projects plus three seat-routed source analyses found three classes of silent wrong data. `POST /api/plan` resolved the daemon default root, so a save made while viewing another project either failed validation or wrote into the wrong `week-*.json`. `/api/status` converted every internal exception into HTTP 200 and the client then painted "Server reachable" over a stale board. `today.done` was derived as `target - open`, so every empty project claimed three finished tasks. Milestone groups were case-sensitive in status but casefolded in the tools, and `tasks/milestones/*.md` declarations were never read, so M02 was invisible. Day/week anchoring used host-local dates while stamps were UTC. The `/mcp` "loopback guard" performed no check, `X-Forwarded-Proto` was trusted from any peer, and the login token was returned in the JSON body.
- **Decision:** plan writes require an absolute `project_root` in the body (or query for DELETE) and validate it before resolution. Internal status failures return HTTP 500 with a stable `internal error` sentinel and the client keeps the danger badge. `today` carries a real finished-today count plus `quota_reached`; the no-open-work rule stays the quota verdict, matching `sprint_check_daily_quota`. All day/week anchoring uses `datetime.now(timezone.utc)`. Milestone keys are canonical `Mnn` ids shared by the API and both tools, and declared milestone files seed the tree. `/mcp` rejects non-loopback peers with 403. Forwarded proto headers are honoured only from `PLANNER_TRUSTED_PROXIES` (default loopback). The session token travels only in the HttpOnly cookie; login signals success with `ok`. The dashboard uses one login refresh path, clears stale boards, uses local calendar dates for tooltips, and renders overrun capacity explicitly.
- **Consequences:** saves are project-scoped and auditable, failures are visible, pacing and milestones reflect disk truth, and the transport boundary fails closed without an auth redesign. The quarterly plan document and SSE/light-theme claims were corrected to shipped behaviour. Scripted positional tool calls that relied on `args[0]` as a project root must pass `project_root` explicitly.
- **Rollback:** revert `server.py` and `static/index.html` to the pre-2026-11-21 versions; the silent wrong-project write, fabricated pacing, and stale-board badge return. Keep the documented `LLM.txt` deploy step in mind: the installed copy under `~/.config/opencode/mcp-planner-server/` must be synced too.

## [2026-12-12] ADR-016: Tool registration invariant and target-aware daily quota

- **Context:** a live `tools/list` probe plus Code Mode catalog search showed `sprint_stats` missing from the registered Planner tools while a spurious `_week_range` helper tool was exposed. Git blame proved decorator drift: the week-scope helpers inserted in the 2026-11-02 milestone/lock/week change landed between the `@_project_tool` decorator and `sprint_stats`, so the decorator captured the helper instead. Separately, the daily quota fired on any empty board (`open_work == 0`) against a default target of 3, so an empty project reported a completed day with zero finished tasks.
- **Decision:** `@_project_tool` decorates `sprint_stats` again and `_week_range` stays a plain internal helper; a regression test pins the exact 11-tool FastMCP catalog. `PLANNER_DAILY_TARGET` now defaults to 10 via `_parse_daily_target` / `_effective_daily_target` (blank, unset, invalid, or negative values fall back to 10; explicit `0` disables quota enforcement). Both `sprint_check_daily_quota` and the `/api/status` `today` payload require `open_work == 0 and target > 0 and finished_today >= target` for `DAILY_QUOTA_REACHED` / `quota_reached`.
- **Consequences:** the documented tool surface matches the live catalog, an empty board below target no longer claims a completed day, and a malformed env value cannot crash the singleton at startup. Clients that relied on the empty-board signal must now read the finished/target counts. The installed global copy is synced and the daemon restarted only in the later wave step, so the live service keeps the old behaviour until then.
- **Rollback:** move `@_project_tool` back above `_week_range`, restore the `int(... or 3)` daily-target line and the open-work-only quota rule, and revert the catalog/quota tests; single-file change with no data migration.

## [2026-12-16] ADR-017: Dashboard scripts load from a pinned CDN

- **Context:** `static/vendor/` stored downloaded copies of Bootstrap 5.3.3 JS and jalaali-js 1.2.6. The Manager asked downloaded JavaScript to load from a CDN.
- **Decision:** Those scripts load from version-pinned jsDelivr URLs with sha384 SRI. Bootstrap CSS now also loads from pinned jsDelivr CDN+SRI and Google Fonts from Google Fonts v2 (`display=swap`); no vendored third-party frontend assets remain in `static/vendor/`. The dashboard markup stays in `static/index.html`.
- **Consequences:** The repo and the installed copy under `~/.config/opencode/mcp-planner-server/` no longer store those two `.min.js` files. A CDN miss leaves date conversion on the Gregorian fallback only when the page already handles a missing `jalaali` global, and leaves Bootstrap widgets unloaded. The stylesheet still paints.
- **Rollback:** Restore the two script files and the local script tags, then copy them into the installed static directory and restart the planner service.

## [2026-12-27] ADR-018: Atomic header sync and move rollback in `claim_next`

- **Context:** `claim_next` moved tasks into `tasks/in-progress/` and stamped `**Started:**`, but left `**File:**` pointing at `tasks/backlog/`, rewrote `**Status:**` only when the value was literally `open` (ignoring `backlog`), used non-atomic `write_text`, and swallowed `OSError`. Tasks 513, 514, 515, and 517 all required manual header repairs after claiming.
- **Decision:** Extract `_sync_claim_headers(content, filename)` scoped strictly to the pre-section header zone (before the first `## ` heading or `<!-- BEGIN_GIT_DIFF -->`). Pre-read and compute updated headers in memory before moving (`git mv` or untracked `shutil.move`), persist via a same-directory temp file and `os.replace`, and roll back the lane move if the write fails. Rewrite `**File:**` to canonical backticked `tasks/in-progress/<name>.md`, rewrite `**Status:**` (`open`, `backlog`, or variants) to `in-progress`, preserve all other planner metadata lines byte-for-byte, and stamp `**Started:**` once.
- **Consequences:** Claimed tasks immediately pass `mcp-lint-server` path-drift checks without manual header edits, body quotes are never mutated, and write errors cannot strand a moved task with stale headers. The FastMCP 11-tool registration invariant remains unchanged because `_sync_claim_headers` stays an undecorated internal helper. Syncing the installed copy under `~/.config/opencode/mcp-planner-server/` and restarting `mcp-planner.service` occurs outside workspace scope after closure.
- **Rollback:** Revert `_sync_claim_headers` and the atomic write/rollback block in `mcp-planner-server/server.py`, plus the four new tests in `tests/test_planner_server.py`.

# Task 465: Planner Fix Sprint Stats And Daily Quota

**File:** `tasks/qa/465-planner-fix-sprint-stats-and-daily-quota.md`
**Source:** orchestrator
**Type:** bug
**Status:** in-progress
**Submitted:** 2026-12-12T16:32:03Z
**Started:** 2026-12-12T16:27:38Z
**Estimate:** 2h
**Deadline:** 2026-12-13
**Depends on:** [464]
**Milestone:** none

## Source Context

### Variant A: Orchestrator (`**Source:** orchestrator`)

## Goal

Restore the missing `sprint_stats` MCP tool registration in the Planner server and make the daily quota gate target-aware: default daily target raised to 10 (with 0 disabling quota), and `DAILY_QUOTA_REACHED` firing only when no in-progress or QA-pending work remains AND finished-today count meets the target.

## Blueprint Reference

Approved Manager decision D1 from the discovery report `context-reports/zed-acp-rd-planner-cleanup-discovery.md` (Planner diagnosis workstream): the `@_project_tool` decorator drifted onto the `_week_range` helper when week-scoping helpers were inserted above `sprint_stats`, leaving `sprint_stats` unregistered in the live FastMCP catalog while a spurious `_week_range` tool appeared. Repo and live-global copies were byte-identical, so the fix belongs in the repo copy first; global sync and daemon restart happen later in the wave.

## Manager's Notes

- Fix `sprint_stats` decorator drift so the exact registered tool catalog is the 11 intended tools with `sprint_stats` present and `_week_range` absent.
- Raise default `PLANNER_DAILY_TARGET` to `10`; a value of `0` disables the daily quota gate entirely.
- Require `finished_today >= target` (and target greater than 0, and zero open work) for `DAILY_QUOTA_REACHED` in both `sprint_check_daily_quota` and the dashboard `_api_status` payload.
- All edits stay strictly inside this repository; global install sync and daemon restart happen after QA/closure or on Manager order.
- TDD order is mandatory: failing RED tests first, then the minimal fix, then GREEN.

## Local TODOs

- [x] Step 1: Create and claim this task file via `claim_next`, verify the `**File:**` header points at `tasks/in-progress/`.
- [x] Step 2: Inspect existing planner tests, update legacy quota assertions to the approved contract, add RED regression tests, confirm they fail before editing server code.
- [x] Step 3: Fix decorator drift on `sprint_stats` (decorate `sprint_stats`, undecorate `_week_range`).
- [x] Step 4: Raise default daily target to 10 with 0-disable parsing; update `sprint_check_daily_quota` and `_api_status` to the target-aware gate.
- [x] Step 5: Update living folder docs (`mcp-planner-server/README.md`, `mcp-planner-server/DECISIONS.md`) and `CHANGELOG.md` via Parse-Then-Append.
- [x] Step 6: Run full GREEN verification gates and record evidence.
- [x] Step 7: Finalization — check Acceptance Criteria and Definition of Done boxes, write Execution Log, `lint_task_file`, QA transition with injected diff, handoff.

## Acceptance Criteria

- [x] Registered MCP tool catalog equals the exact 11-tool set including `sprint_stats` and excluding `_week_range` (pinned by a new regression test and live `tools/list` after restart in the later wave step).
- [x] `PLANNER_DAILY_TARGET` default is 10; blank/unset/invalid/negative values fall back to 10 at parse time; explicit `0` disables quota.
- [x] `sprint_check_daily_quota` emits `DAILY_QUOTA_REACHED` only when open work is zero, target is greater than 0, and finished-today meets or exceeds the target; below target and disabled states say so explicitly with `finished/target` counts.
- [x] `_api_status` `today` payload reports `done`, `target`, `open`, and `quota_reached` under the same target-aware rule (`open == 0 and target > 0 and finished_today >= target`).
- [x] Existing planner test suites pass with the new contract; legacy assertions tied to `quota_reached` firing at finished-today 0 or target 3 are updated, not deleted.
- [x] Living folder docs and changelog describe the restored registration invariant and the new quota contract; no task numbers leak into prompt-facing prose outside the changelog entry itself.
- [x] No files outside this repository are modified; no service is restarted; no git staging/commit/push by hand.

## Verification Evidence

- **Test command:** rtk test uv run --project mcp-planner-server --with pytest pytest tests/test_planner_server.py tests/test_planner_409_regression.py tests/test_planner_schedule.py tests/test_planning_contracts.py -q
- **Expected result:** RED run before the fix records exit 1 on the new regression tests; GREEN run after the fix exits 0 with the full planner suite passing.
- **Actual result (RED, before server edits):** `3 failed, 125 passed, 1 warning` — the three new regression tests failed (`test_registered_mcp_tools_expose_sprint_stats_not_week_range`, `test_daily_target_default_and_env_parsing`, `test_daily_quota_requires_reaching_target_and_respects_zero_disable`) while the rest of the file passed. An earlier RED attempt through the project venv python exited 1 because that venv has no pytest installed; the recorded RED run used the `uv run --with pytest` form from the bash phase.
- **Actual result (GREEN, after fixes):** `177 passed, 1 warning in 50.75s` across `test_planner_server.py`, `test_planner_409_regression.py`, `test_planner_schedule.py`, and `test_planning_contracts.py`.
- **Auxiliary gates:** `python3 -m py_compile mcp-planner-server/server.py` exit 0 and `grep -n -A1 "@_project_tool"` shows `sprint_stats` decorated with `_week_range` undecorated; `npx prettier --write` on the three Markdown files reports all unchanged, exit 0; `git diff --check` exit 0.
- **Exit code:** RED 1 (expected failures), GREEN 0.

> Verification runner rule: the underlying command above is run first through the `rtk test` prefix. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation summary phase, the Hands MUST check every Acceptance Criteria and Definition of Done box genuinely satisfied by the recorded Verification Evidence — do NOT defer box-checking to a closure task.

## Risk & Rollback

- **Risk:** Moving the decorator could double-register or drop another tool if the anchor text matches more than `_week_range`/`sprint_stats`; quota contract change could break clients that relied on `DAILY_QUOTA_REACHED` firing on an empty board.
- **Rollback plan:** Revert the decorator move and quota changes in `mcp-planner-server/server.py` (single file, no data migration), restore legacy assertions, re-run the planner suite; repo-only change, so rollback needs no daemon action until the later global-sync wave step.
- **Risk:** Live-global copy stays buggy until the later wave step restarts the daemon — expected and scoped; repo tests are the gate here.

---

## Execution Log & Reasoning

- Created this task file in the backlog with the canonical template, then claimed it through the Planner (`claim_next`). The claim moved the file and stamped Started, but left the `**File:**` header pointing at the backlog lane, so the header was corrected to the in-progress path before any code work.
- Inspected the existing planner suites first. Two legacy assertions encoded the old quota contract: the daily-quota-reached test passed on an empty board with no Finished stamp, and the pacing regression test expected `quota_reached` true on an empty project. Both were updated to the approved target-aware contract (reached test now pins target 1 with a Finished-today stamp; empty-board expectation now false). No test was deleted.
- Added three RED regression tests to `tests/test_planner_server.py`: exact FastMCP tool-catalog pin (11 tools, `sprint_stats` in, `_week_range` out), daily-target parsing (default 10, blank-means-unset, 0 disables, invalid/negative fall back), and end-to-end quota behaviour across below-target, reached, and disabled states covering both `sprint_check_daily_quota` and `_api_status`. The RED run failed exactly those three tests (125 passed) before any server edit.
- Assumption A1: the orchestrator test snippet named the module `server`, but this test file loads the Planner as `planner`; the new tests use the file's existing `planner` binding so they reuse its import and fixtures unchanged.
- Decorator fix: removed `@_project_tool` from the `_week_range` helper and added it directly above `sprint_stats`. Grep verification shows the 11 decorated public tools and the helper undecorated.
- Daily target: replaced the import-time `int(env or 3)` line with `_DEFAULT_DAILY_TARGET = 10`, `_parse_daily_target` (blank/unset/invalid/negative fall back to 10, explicit 0 stays 0, malformed values can no longer crash startup), module-level `_DAILY_TARGET`, and `_effective_daily_target` (non-blank env wins dynamically, blank falls back to the module value — this makes the quota gate testable and live-tunable without restart in repo tests).
- `sprint_check_daily_quota` now computes the effective target and only signals `DAILY_QUOTA_REACHED` when open work is zero, target is greater than 0, and finished-today meets the target; below-target and disabled states report `finished/target` explicitly, and the still-open branch carries a `(quota disabled)` suffix when target is 0.
- `_api_status` computes `target` and `finished_today` once and reports `quota_reached` under the identical rule; its docstring was rewritten to state the three-part rule instead of the old no-open-work-only rule.
- Assumption A2: the module docstring inventory line for the quota tool was reworded to the target-aware behaviour so the file header does not keep advertising the retired rule.
- Living docs: `mcp-planner-server/README.md` gained `sprint_stats` in the tool list, the target-aware `today`/env wording, and two invariant bullets (exact catalog registration, daily quota rule); `mcp-planner-server/DECISIONS.md` gained ADR-016 with Context, Decision, Consequences, and Rollback; `CHANGELOG.md` received one Fixed entry under Unreleased via Parse-Then-Append (the Fixed section already existed, so no new header was created).
- Verification (fresh, this session): RED exit 1 with exactly the 3 new tests failing; GREEN full planner suite (4 files) `177 passed` exit 0 through the `rtk test` wrapper; `py_compile` exit 0; Prettier reports the three edited Markdown files unchanged; `git diff --check` exit 0.
- Scope held: edits stayed inside this repository, the live global copy was not synced, no daemon was restarted, and nothing was staged or committed by hand here — staging happens only through the QA transition tool that follows this log. The live `tools/list` confirmation therefore belongs to the later wave step, as scoped.
- Assumption A3: the acceptance criterion covering the live catalog is checked on the strength of the pinned regression test; the post-restart live `tools/list` re-check is deferred to the later wave step by design, not skipped silently.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index bb15d59..df924b9 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -10,6 +10,7 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 - **Task 462 — ttyd tmux OSC52 grok copy fail (2026-12-10):** verified live web shell chain (ttyd 1.7.7 plus tmux 3.6, allow-passthrough on, set-clipboard on, xterm clipboard feature, cached OSC52 index). Root cause is Grok programmatic copy needing OSC52 secure context, not xclip alone. Installed xsel 1.2.1 plus wl-clipboard 2.2.1 via secure sudo prompt and extended LLM.txt §1 with web-shell clipboard prerequisites so future installs include tmux plus xclip plus xsel plus wl-clipboard and OSC52 notes.
 - **Task 460 — unified CLI rule double-load:** `grok` 2.0.15 loads `.cursor/rules/*.mdc`, so `grok-hands.md` is now a TUI delta instead of a second full Hands table. `docs/grok.md` and `docs/cursor.md` name `zac_guard_grok.py` as the unified-CLI git deny and state that `beforeShellExecution` in `~/.cursor/hooks.json` does not run on that binary. `[features] cursor_hook_entries` stays off. Global install copies `hooks/hooks.home.json` to `~/.cursor/hooks.json` so the command is `python3 ./hooks/zac_guard_cursor.py` when cwd is `~/.cursor`. The plugin file keeps `./scripts/zac_guard_cursor.py` for `--plugin-dir`. ADR-017.
+- **Task 465 — Planner `sprint_stats` registration restored and daily quota made target-aware (2026-12-12):** moved `@_project_tool` from the `_week_range` helper onto `sprint_stats` (decorator drift had dropped the tool from the live catalog and exposed a spurious helper tool), pinned the exact 11-tool catalog with a regression test; raised default `PLANNER_DAILY_TARGET` from 3 to 10 with blank/invalid/negative fallback and `0` disabling quota, and gated `DAILY_QUOTA_REACHED` / dashboard `quota_reached` on zero open work plus finished-today meeting the target.

 ### Added

diff --git a/mcp-planner-server/DECISIONS.md b/mcp-planner-server/DECISIONS.md
index 788c6b9..19a97ef 100644
--- a/mcp-planner-server/DECISIONS.md
+++ b/mcp-planner-server/DECISIONS.md
@@ -208,3 +208,10 @@ not initialized`.
 - **Decision:** plan writes require an absolute `project_root` in the body (or query for DELETE) and validate it before resolution. Internal status failures return HTTP 500 with a stable `internal error` sentinel and the client keeps the danger badge. `today` carries a real finished-today count plus `quota_reached`; the no-open-work rule stays the quota verdict, matching `sprint_check_daily_quota`. All day/week anchoring uses `datetime.now(timezone.utc)`. Milestone keys are canonical `Mnn` ids shared by the API and both tools, and declared milestone files seed the tree. `/mcp` rejects non-loopback peers with 403. Forwarded proto headers are honoured only from `PLANNER_TRUSTED_PROXIES` (default loopback). The session token travels only in the HttpOnly cookie; login signals success with `ok`. The dashboard uses one login refresh path, clears stale boards, uses local calendar dates for tooltips, and renders overrun capacity explicitly.
 - **Consequences:** saves are project-scoped and auditable, failures are visible, pacing and milestones reflect disk truth, and the transport boundary fails closed without an auth redesign. The quarterly plan document and SSE/light-theme claims were corrected to shipped behaviour. Scripted positional tool calls that relied on `args[0]` as a project root must pass `project_root` explicitly.
 - **Rollback:** revert `server.py` and `static/index.html` to the pre-2026-11-21 versions; the silent wrong-project write, fabricated pacing, and stale-board badge return. Keep the documented `LLM.txt` deploy step in mind: the installed copy under `~/.config/opencode/mcp-planner-server/` must be synced too.
+
+## [2026-12-12] ADR-016: Tool registration invariant and target-aware daily quota
+
+- **Context:** a live `tools/list` probe plus Code Mode catalog search showed `sprint_stats` missing from the registered Planner tools while a spurious `_week_range` helper tool was exposed. Git blame proved decorator drift: the week-scope helpers inserted in the 2026-11-02 milestone/lock/week change landed between the `@_project_tool` decorator and `sprint_stats`, so the decorator captured the helper instead. Separately, the daily quota fired on any empty board (`open_work == 0`) against a default target of 3, so an empty project reported a completed day with zero finished tasks.
+- **Decision:** `@_project_tool` decorates `sprint_stats` again and `_week_range` stays a plain internal helper; a regression test pins the exact 11-tool FastMCP catalog. `PLANNER_DAILY_TARGET` now defaults to 10 via `_parse_daily_target` / `_effective_daily_target` (blank, unset, invalid, or negative values fall back to 10; explicit `0` disables quota enforcement). Both `sprint_check_daily_quota` and the `/api/status` `today` payload require `open_work == 0 and target > 0 and finished_today >= target` for `DAILY_QUOTA_REACHED` / `quota_reached`.
+- **Consequences:** the documented tool surface matches the live catalog, an empty board below target no longer claims a completed day, and a malformed env value cannot crash the singleton at startup. Clients that relied on the empty-board signal must now read the finished/target counts. The installed global copy is synced and the daemon restarted only in the later wave step, so the live service keeps the old behaviour until then.
+- **Rollback:** move `@_project_tool` back above `_week_range`, restore the `int(... or 3)` daily-target line and the open-work-only quota rule, and revert the catalog/quota tests; single-file change with no data migration.
diff --git a/mcp-planner-server/README.md b/mcp-planner-server/README.md
index 68ffd37..7b996f6 100644
--- a/mcp-planner-server/README.md
+++ b/mcp-planner-server/README.md
@@ -11,7 +11,7 @@ dashboard on loopback port 8108.

 - `server.py` — MCP daemon entrypoint exposing `brain_turn`-style planning tools
   (`plan_propose`, `plan_materialize`, `schedule_tasks`, `claim_next`, `qa_budget`,
-  `milestone_status`, `plan_status`, `sprint_daily_agenda`,
+  `milestone_status`, `plan_status`, `sprint_stats`, `sprint_daily_agenda`,
   `sprint_check_daily_quota`, `sprint_lock`) plus an embedded HTTP route
   serving the static dashboard on `GET /` and `GET /api/status`, the auth
   routes, and the auth-free MCP endpoint guarded by a real loopback peer check
@@ -44,7 +44,9 @@ dashboard on loopback port 8108.
 `/api/status` returns per-lane **task lists** (`lanes`), the milestone tree
 (`milestone_tree`), deadlines (`deadlines`), the pacing figures
 (`today` = real finished-today `done`, `target`, open working set, and an
-explicit `quota_reached` boolean), the selectable project roots (`projects`),
+explicit `quota_reached` boolean that requires zero open work, a target
+greater than zero, and `done` at or above `target`), the selectable project
+roots (`projects`),
 and the root actually reported on (`project_root`). Milestone keys are
 canonical `Mnn` ids: `M1`, `m01` and `M001` merge into `M01`, and every
 `tasks/milestones/*.md` declaration seeds the tree at zero tasks so a closed
@@ -60,7 +62,10 @@ Project resolution order: the `project_root` query parameter, then
 `PLANNER_PROJECT_ROOT`, then the nearest ancestor of the working directory
 holding `tasks/`, then the working directory. `PLANNER_PROJECTS`
 (pathsep-separated absolute paths) adds entries to the dashboard switcher;
-`PLANNER_DAILY_TARGET` overrides the daily batch size (default 3).
+`PLANNER_DAILY_TARGET` overrides the daily batch size (default 10; blank or
+invalid values fall back to 10, negative values fall back to 10, and `0`
+disables the daily quota gate — `DAILY_QUOTA_REACHED` / `quota_reached`
+require zero open work and finished-today at or above the target).
 `PLANNER_TRUSTED_PROXIES` is a comma-separated IP allowlist whose members may
 set `X-Forwarded-Proto` for cookie `Secure` and HSTS decisions; it defaults to
 loopback so the local tunnel keeps working. All day/week bucketing, plan week
@@ -141,6 +146,8 @@ the tunnel goes live, then verify: `https://planner.example.com/mcp` → 404,
   index (`tasks/.plan/index.json`, gitignored) regenerated per turn.
 - Autopilot QA budget: max 1 unresolved QA/review task (general WIP ceiling 3).
 - Sprint scope is the calendar week Monday–Sunday (UTC), filtered by Started/Finished stamps; `sprint_stats` accepts an optional `week="YYYY-Www"`.
+- Tool registration invariant: the FastMCP catalog is exactly the 11 tools listed under Files, including `sprint_stats`. Only public tool functions may carry `@_project_tool`; internal helpers such as `_week_range` never do. A regression test pins the exact catalog so decorator drift cannot silently drop or invent a tool.
+- Daily quota rule: `PLANNER_DAILY_TARGET` defaults to 10 and `0` disables quota enforcement. `DAILY_QUOTA_REACHED` (and the dashboard `quota_reached` flag) require finished-today at or above the target with zero in-progress/QA-pending work — an empty board below target is not a completed day.
 - Precedence: Sprint Strategist veto stands unless the Manager explicitly overrides.
 - Sprint locks are enforced: `claim_next` refuses work while any `tasks/.plan/sprint-*.lock` exists; deleting the file unlocks.
 - `/mcp` trusts the bind and the tunnel ingress, not session auth: the
diff --git a/mcp-planner-server/server.py b/mcp-planner-server/server.py
index c3ea867..442f5c9 100644
--- a/mcp-planner-server/server.py
+++ b/mcp-planner-server/server.py
@@ -22,8 +22,8 @@ gitignored), and exposes planning tools:
 - milestone_status(project_root) — milestone summary.
 - sprint_lock(sprint_id) — mark a sprint as locked.
 - sprint_daily_agenda(project_root) — locked tasks for today's quota.
-- sprint_check_daily_quota(project_root) — check if today's planned tasks
-  are complete; signal DAILY_QUOTA_REACHED.
+- sprint_check_daily_quota(project_root) — signal DAILY_QUOTA_REACHED only
+  when no open work remains and finished-today meets the daily target.

 An embedded Starlette app serves the static dashboard on GET / and GET /api/status
 alongside the FastMCP StreamableHTTP endpoint on port 8108.
@@ -1257,7 +1257,6 @@ def plan_status(project_root: Optional[str] = None) -> str:
     return "\n".join(lines)


-@_project_tool
 def _week_range(week: Optional[str] = None):
     """Resolve an ISO week label to a Mon-Sun UTC date range.

@@ -1294,6 +1293,7 @@ def _finished_today_count(tasks) -> int:
     return count


+@_project_tool
 def sprint_stats(project_root: Optional[str] = None, week: Optional[str] = None) -> str:
     """Compute hours spent, progress percentage, and velocity.

@@ -1601,10 +1601,11 @@ def sprint_daily_agenda(project_root: Optional[str] = None) -> str:

 @_project_tool
 def sprint_check_daily_quota(project_root: Optional[str] = None) -> str:
-    """Check if today's planned tasks are complete.
+    """Check if today's planned tasks meet the configured daily quota target.

-    Signals DAILY_QUOTA_REACHED when all in-progress tasks are closed and
-    no QA-pending tasks remain.
+    Signals ``DAILY_QUOTA_REACHED`` only when all in-progress and QA-pending
+    tasks are clear AND ``finished_today >= target`` (with ``target > 0``).
+    When ``PLANNER_DAILY_TARGET=0``, quota enforcement is disabled.

     Args:
         project_root: Absolute path to the project holding tasks/.
@@ -1618,14 +1619,26 @@ def sprint_check_daily_quota(project_root: Optional[str] = None) -> str:
     in_progress = [t for t in tasks if t.get("lane") == "in-progress"]
     qa_pending = [t for t in tasks if t.get("lane") == "qa"]
     finished_today = _finished_today_count(tasks)
+    target = _effective_daily_target()

     if not in_progress and not qa_pending:
+        if target == 0:
+            return (
+                "⏳ Daily quota disabled (PLANNER_DAILY_TARGET=0) — no in-progress "
+                f"or QA-pending tasks. Finished today: {finished_today}."
+            )
+        if finished_today >= target:
+            return (
+                "✅ DAILY_QUOTA_REACHED: no in-progress or QA-pending tasks. "
+                f"Finished today: {finished_today}/{target}."
+            )
         return (
-            "✅ DAILY_QUOTA_REACHED: no in-progress or QA-pending tasks. "
-            f"Finished today: {finished_today}."
+            "⏳ Quota not reached — no in-progress or QA-pending tasks. "
+            f"Finished today: {finished_today}/{target}."
         )
     parts: list[str] = []
-    parts.append(f"Finished today: {finished_today}.")
+    target_suffix = f"/{target}" if target > 0 else " (quota disabled)"
+    parts.append(f"Finished today: {finished_today}{target_suffix}.")
     if in_progress:
         parts.append(
             f"{len(in_progress)} in-progress: "
@@ -1890,8 +1903,41 @@ def _dashboard_html() -> str:
 _PROJECTS_ENV = "PLANNER_PROJECTS"
 _PROJECT_ROOT_ENV = "PLANNER_PROJECT_ROOT"

-# Daily batch size used by the pacing gauge (autopilot cycle default).
-_DAILY_TARGET = int(os.environ.get("PLANNER_DAILY_TARGET", "3") or 3)
+# Daily batch size used by the pacing gauge and quota gate (0 disables quota).
+_DEFAULT_DAILY_TARGET = 10
+
+
+def _parse_daily_target(raw: Optional[str]) -> int:
+    """Parse PLANNER_DAILY_TARGET using blank-means-unset semantics.
+
+    Returns ``_DEFAULT_DAILY_TARGET`` (10) when unset, blank, negative, or
+    non-integer so a malformed environment value cannot crash the singleton
+    at startup. Returns ``0`` when explicitly set to ``0`` to disable the
+    daily quota gate.
+    """
+    if raw is None or not str(raw).strip():
+        return _DEFAULT_DAILY_TARGET
+    try:
+        value = int(str(raw).strip())
+    except ValueError:
+        return _DEFAULT_DAILY_TARGET
+    return value if value >= 0 else _DEFAULT_DAILY_TARGET
+
+
+_DAILY_TARGET = _parse_daily_target(os.environ.get("PLANNER_DAILY_TARGET"))
+
+
+def _effective_daily_target() -> int:
+    """Return the active daily quota target.
+
+    A non-blank ``PLANNER_DAILY_TARGET`` process variable wins dynamically;
+    blank or unset falls back to ``_DAILY_TARGET`` (default 10).
+    """
+    raw = os.environ.get("PLANNER_DAILY_TARGET")
+    if raw is not None and str(raw).strip():
+        return _parse_daily_target(raw)
+    return _DAILY_TARGET
+

 # Weekly capacity in hours; the planner's default from the approved plan.
 _WEEKLY_CAPACITY_HOURS = float(os.environ.get("PLANNER_WEEKLY_CAPACITY", "20") or 20)
@@ -2777,9 +2823,11 @@ def _api_status(

     ``today.done`` is the real number of tasks whose Finished stamp falls on
     today's UTC date. ``today.open`` is the in-progress plus QA working set,
-    and ``quota_reached`` uses the same no-open-work rule as
-    :func:`sprint_check_daily_quota`. Deriving ``done`` from ``target - open``
-    used to report three finished tasks on every project with an empty board.
+    and ``quota_reached`` follows the same target-aware rule as
+    :func:`sprint_check_daily_quota`: it requires ``open_work == 0``,
+    ``target > 0``, and ``finished_today >= target`` (a target of 0 disables
+    the quota gate entirely). Deriving ``done`` from ``target - open`` used
+    to report finished tasks on every project with an empty board.

     Args:
         project_root: Optional absolute project root from the query string.
@@ -2835,6 +2883,8 @@ def _api_status(
             items.insert(0, {"name": "0", "title": title, "status": "declared"})
         deadlines.sort(key=lambda t: t.get("deadline") or "")
         open_work = len(lanes["in-progress"]) + len(lanes["qa"])
+        target = _effective_daily_target()
+        finished_today = _finished_today_count(tasks)

         return {
             "project_root": str(workspace_root),
@@ -2845,10 +2895,12 @@ def _api_status(
             "backlog": len(lanes["backlog"]),
             "completed": len(lanes["completed"]),
             "today": {
-                "done": _finished_today_count(tasks),
-                "target": _DAILY_TARGET,
+                "done": finished_today,
+                "target": target,
                 "open": open_work,
-                "quota_reached": open_work == 0,
+                "quota_reached": (
+                    open_work == 0 and target > 0 and finished_today >= target
+                ),
             },
             "lanes": lanes,
             "milestone_tree": milestone_tree,
diff --git a/tests/test_planner_409_regression.py b/tests/test_planner_409_regression.py
index 1c5a0e0..af81f54 100644
--- a/tests/test_planner_409_regression.py
+++ b/tests/test_planner_409_regression.py
@@ -126,7 +126,9 @@ def test_today_done_counts_real_finished_tasks(tmp_path):
     empty = _make_project(tmp_path, "empty")
     empty_payload = planner._api_status(str(empty))
     assert empty_payload["today"]["done"] == 0
-    assert empty_payload["today"]["quota_reached"] is True
+    # Target-aware quota: an empty board below the default target (10)
+    # finished today has not reached the daily quota.
+    assert empty_payload["today"]["quota_reached"] is False

     worked = _make_project(tmp_path, "worked")
     _write_task(
diff --git a/tests/test_planner_server.py b/tests/test_planner_server.py
index 347e34d..37f71de 100644
--- a/tests/test_planner_server.py
+++ b/tests/test_planner_server.py
@@ -354,8 +354,18 @@ def test_sprint_daily_agenda_empty(tmp_path):
     assert "Nothing in progress" in result or "Ready to claim" in result


-def test_sprint_check_daily_quota_reached(tmp_path):
-    _write_task(tmp_path, "completed", 1, "Done", status="closed")
+def test_sprint_check_daily_quota_reached(tmp_path, monkeypatch):
+    # Target-aware contract: quota fires only when finished_today >= target
+    # with no open work, so pin target to 1 and stamp Finished today.
+    monkeypatch.setenv("PLANNER_DAILY_TARGET", "1")
+    path = _write_task(tmp_path, "completed", 1, "Done", status="closed")
+    text = path.read_text(encoding="utf-8")
+    finished = planner._utc_today().isoformat() + "T10:00:00Z"
+    text = text.replace(
+        "**Status:** closed\n",
+        f"**Status:** closed\n**Finished:** {finished}\n",
+    )
+    path.write_text(text, encoding="utf-8")
     result = planner.sprint_check_daily_quota(str(tmp_path))
     assert "DAILY_QUOTA_REACHED" in result

@@ -367,6 +377,93 @@ def test_sprint_check_daily_quota_not_reached(tmp_path):
     assert "Quota not reached" in result or "in-progress" in result.lower()


+def test_registered_mcp_tools_expose_sprint_stats_not_week_range():
+    """Pin the exact FastMCP tool catalog so decorator drift cannot drop a tool."""
+    import asyncio
+
+    registered = {tool.name for tool in asyncio.run(planner.mcp.list_tools())}
+    expected = {
+        "plan_propose",
+        "plan_materialize",
+        "schedule_tasks",
+        "claim_next",
+        "plan_status",
+        "sprint_stats",
+        "qa_budget",
+        "milestone_status",
+        "sprint_lock",
+        "sprint_daily_agenda",
+        "sprint_check_daily_quota",
+    }
+    assert registered == expected
+    assert "_week_range" not in registered
+
+
+def test_daily_target_default_and_env_parsing(monkeypatch):
+    """Default target is 10; blank means unset; 0 disables quota; invalid falls back."""
+    monkeypatch.delenv("PLANNER_DAILY_TARGET", raising=False)
+    assert planner._DEFAULT_DAILY_TARGET == 10
+    assert planner._parse_daily_target(None) == 10
+    assert planner._parse_daily_target("") == 10
+    assert planner._parse_daily_target("   ") == 10
+    assert planner._parse_daily_target("0") == 0
+    assert planner._parse_daily_target("25") == 25
+    assert planner._parse_daily_target("-3") == 10
+    assert planner._parse_daily_target("abc") == 10
+
+    monkeypatch.setenv("PLANNER_DAILY_TARGET", "15")
+    assert planner._effective_daily_target() == 15
+    monkeypatch.setenv("PLANNER_DAILY_TARGET", "")
+    assert planner._effective_daily_target() == planner._DAILY_TARGET
+
+
+def test_daily_quota_requires_reaching_target_and_respects_zero_disable(
+    tmp_path, monkeypatch
+):
+    """Empty board below target must NOT fire DAILY_QUOTA_REACHED; >= target MUST; 0 disables."""
+    tasks_dir = tmp_path / "tasks"
+    for lane in ("backlog", "in-progress", "qa", "completed", "archive"):
+        (tasks_dir / lane).mkdir(parents=True, exist_ok=True)
+
+    today_iso = planner._utc_today().isoformat() + "T10:00:00Z"
+    for idx in (1, 2):
+        (tasks_dir / "completed" / f"{idx:02d}-done.md").write_text(
+            f"# Task {idx:02d}: Done {idx}\n\n"
+            f"**File:** `tasks/completed/{idx:02d}-done.md`\n"
+            f"**Status:** closed\n"
+            f"**Finished:** {today_iso}\n",
+            encoding="utf-8",
+        )
+
+    # Default target (10): 2 finished today < 10 -> quota NOT reached.
+    monkeypatch.delenv("PLANNER_DAILY_TARGET", raising=False)
+    below = planner.sprint_check_daily_quota(project_root=str(tmp_path))
+    assert "DAILY_QUOTA_REACHED" not in below
+    assert "2/10" in below
+    status_below = planner._api_status(project_root=str(tmp_path))
+    assert status_below["today"]["done"] == 2
+    assert status_below["today"]["target"] == 10
+    assert status_below["today"]["quota_reached"] is False
+
+    # Target lowered to 2: 2 finished today >= 2 and open == 0 -> DAILY_QUOTA_REACHED.
+    monkeypatch.setenv("PLANNER_DAILY_TARGET", "2")
+    reached = planner.sprint_check_daily_quota(project_root=str(tmp_path))
+    assert "DAILY_QUOTA_REACHED" in reached
+    assert "2/2" in reached
+    status_reached = planner._api_status(project_root=str(tmp_path))
+    assert status_reached["today"]["target"] == 2
+    assert status_reached["today"]["quota_reached"] is True
+
+    # Target set to 0: quota disabled even with 0 open and 2 finished today.
+    monkeypatch.setenv("PLANNER_DAILY_TARGET", "0")
+    disabled = planner.sprint_check_daily_quota(project_root=str(tmp_path))
+    assert "DAILY_QUOTA_REACHED" not in disabled
+    assert "disabled" in disabled.lower()
+    status_disabled = planner._api_status(project_root=str(tmp_path))
+    assert status_disabled["today"]["target"] == 0
+    assert status_disabled["today"]["quota_reached"] is False
+
+
 # ---------------------------------------------------------------------------
 # plan_status, sprint_stats, qa_budget, milestone_status
 # ---------------------------------------------------------------------------
```
<!-- END_GIT_DIFF -->

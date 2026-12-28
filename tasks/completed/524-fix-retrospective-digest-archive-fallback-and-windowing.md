# Task 524: Fix retrospective digest archive fallback and windowing

**File:** `tasks/qa/524-fix-retrospective-digest-archive-fallback-and-windowing.md`
**Source:** manager
**Type:** bug
**Status:** in-progress
**Submitted:** 2026-12-28T07:14:45Z
**Started:** 2026-12-28T07:12:35Z
**Estimate:** 0.75h

## Goal

Update `mcp-context-server/friction_sensor.py` `build_retrospective_digest` so when `tasks/completed/` has fewer than `window_tasks` files, such as immediately after Archive-on-Release, it fills the window with the newest `tasks/archive/` tasks, resolves stored `evidence_ref` paths that moved from `tasks/completed/` to `tasks/archive/`, and bounds changelog scanning to the active session window.

## Manager's Notes

Evidence citation:

- `context-reports/session-retrospective-digest.md` (`Tasks 520 to 520` window gap, stale `tasks/completed/516-...md:137` citation, out-of-window Task `493` changelog hit)

`build_retrospective_digest` currently reads the completed lane only. After Archive-on-Release, a requested eight-task window collapsed to the single remaining completed task. Stored friction citations still named a pre-archive completed path. Changelog keyword hits included a task outside the active window.

## Local TODOs

- [x] Inspect digest window selection, evidence-path resolution, and changelog scanning in `mcp-context-server/friction_sensor.py`
- [x] Add RED-first tests in `tests/test_friction_sensor.py` for post-archive windowing
- [x] Fill a short completed-lane window from the newest archive tasks
- [x] Resolve moved `evidence_ref` paths from `tasks/completed/` to `tasks/archive/`
- [x] Bound changelog scanning to the active session window
- [x] Run the friction-sensor regression suite and record evidence

## Acceptance Criteria

- [x] RED-first tests in `tests/test_friction_sensor.py` cover post-archive windowing
- [x] When `tasks/completed/` is shorter than `window_tasks`, the digest fills the window from the newest `tasks/archive/` tasks
- [x] Stored `evidence_ref` paths that moved to `tasks/archive/` resolve to the live archive path
- [x] Changelog findings stay inside the active session window
- [x] Existing friction-sensor tests show zero regressions

## Verification Evidence

- **Test command:** rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_friction_sensor.py
- **Expected result:** RED first, then GREEN for archive fallback, moved-path resolution, and bounded changelog windowing
- **Actual result:** RED filter failed 3 tests before `friction_sensor.py` changed. After the fix, the same filter passed 3, the friction-sensor suite passed 21, and the post-doc friction plus server plus prompt-sync suite passed 227.
- **Exit code:** RED `1`, then GREEN and regression `0`
- RED command: `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_friction_sensor.py -k "fills_short_completed_window or resolves_moved_completed_evidence_ref or bounds_changelog_hits"` exited 1 with `3 failed, 18 deselected`. Raw diagnostic rerun exited 1 for the same 3 failures: session window stayed `Tasks 520 to 520`, the moved ref stayed `tasks/completed/516-moved.md:3`, and the changelog window also stayed `Tasks 520 to 520`.
- Syntax command: `python3 -m py_compile mcp-context-server/friction_sensor.py tests/test_friction_sensor.py` exited 0.
- GREEN command: same RED filter after implementation exited 0 with `3 passed, 18 deselected in 1.92s`.
- Backlog command: `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_friction_sensor.py` exited 0 with `21 passed in 15.97s`.
- Post-doc regression command: `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q tests/test_friction_sensor.py tests/test_mcp_servers.py tests/test_prompt_sync.py` exited 0 with `227 passed, 22 warnings in 31.94s`.
- Stack-skill skip: repo root `/home/mohammad/cognitive-lead-hq`, marker scan list `mcp-context-server/pyproject.toml`, matched stack skills list empty, reason phrase `FastMCP Python context server has no matching stack skill`.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Archive fallback could pull unrelated historical tasks into the digest or rewrite evidence paths incorrectly.
- **Rollback plan:** Revert the digest windowing patch and the new friction-sensor tests.

---

## Execution Log & Reasoning

- Claimed the backlog item with planner `claim_next`. Status became `in-progress` and Started was stamped `2026-12-28T07:12:35Z`. The File header stayed on the backlog path, so only that header was corrected to the in-progress path.
- Assumption A1: `_scan_completed_tasks_readonly` stays as a wrapper so existing callers keep the old return shape, while `_scan_closed_tasks_readonly` owns completed-first selection and archive top-up.
- Assumption A2: moved `evidence_ref` resolution is in-memory only. `friction-sensors.jsonl` is never rewritten, and an unmatched completed ref stays unchanged.
- RED tests were appended before production edits and failed for the collapsed completed-only window, the unresolved moved citation, and the unbounded changelog scan.
- The digest now fills remaining window slots from newest archive IDs, skips duplicate IDs and symlinks, resolves moved citations before passive dedup, and bounds changelog bullets to the scanned task window while keeping unnumbered Unreleased and headerless hits.
- `mcp-context-server/server.py` was left untouched. README, ADR-026, and the Unreleased Fixed changelog entry record the digest contract.
- No service restart, no `.opencode/cognitive-mode.json` edit, and no unrelated backlog file change.
- QA Round 1 `brain_turn` acknowledged handoff `hoff_9e60f5c7cd0b` with diff hash `9f059321489552c9850f761a496feb4e`. Recovered full output from `tasks/.sessions/3e3b5aaa-8c66-47f2-ae79-94bdba4b5bc0_2baf907e/brain_outputs/turn_9e3d9ebce14a_7b1c05ec7f504cbead5de4cb1a82bb62.json`. Machine verdict `VERDICT: QA_PASSED` with zero open defects.
- Code Review `brain_turn` turn `turn_e0ced6d1c9f5` recovered from `tasks/.sessions/3e3b5aaa-8c66-47f2-ae79-94bdba4b5bc0_2baf907e/brain_outputs/turn_e0ced6d1c9f5_16c17d1464e64bcdac22417660aea452.json`. Status `PO_REVIEW_PENDING` with zero blockers. Gate `PO closure approval required`. Hands idles for Manager `Approved for closure` in Brain ACP Chat.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index c068b6e..b2bc8e5 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -13,6 +13,7 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- Fixed retrospective digest windowing in `mcp-context-server/friction_sensor.py`: a short `tasks/completed/` lane now tops up from the newest `tasks/archive/` tasks, moved `tasks/completed/` evidence refs resolve to live archive paths in memory without rewriting `friction-sensors.jsonl`, and changelog hits stay inside the active session window (Task 524).
 - Isolated hybrid-graph `server` and `pathspec` loading, added an ABI-matched `tests/conftest.py` fallback, made the cognitive-mode default guard read the git index, and pinned the canonical `uv run` pytest runner in `AGENTS.md` and `tests/README.md` (Task 522).
 - Fixed relay double-delivery and long-turn hangs (Task 527): Bearer `POST /api/sessions/{sid}/relay/export` now defaults to inbox-only and reuses an existing `(session_id, message_id)` handoff without double-counting `auto_hotfix_rounds`, `relay_v2` re-polls a live turn every 15s during continuous SSE chunks and posts `deliver_tmux=false`, and the async MCP `brain_turn` wrapper emits a 15-second keepalive while synchronous `server.brain_turn` stays unchanged.
 - Fixed `mcp-planner-server` `claim_next` to atomically sync `**File:**` to `tasks/in-progress/<name>.md` and `**Status:**` (`open`/`backlog`) to `in-progress` alongside write-once `**Started:**` stamping, preserving planner metadata and rolling back the lane move on write failure.
diff --git a/mcp-context-server/DECISIONS.md b/mcp-context-server/DECISIONS.md
index c642d24..0e5a954 100644
--- a/mcp-context-server/DECISIONS.md
+++ b/mcp-context-server/DECISIONS.md
@@ -1,5 +1,14 @@
 # Architectural Decisions: mcp-context-server

+## [2026-12-28] ADR-026: Archive fallback, moved-citation resolution, and windowed changelog scan in retrospective digest
+
+- **Context:** `build_retrospective_digest` scanned only `tasks/completed/`. After Archive-on-Release the requested window collapsed to the few remaining completed files, stored `evidence_ref` values still cited pre-archive `tasks/completed/` paths, and `CHANGELOG.md` keyword hits included tasks outside the active session window.
+- **Decision:** Keep the digest read-only. Fill a short completed window from the newest `tasks/archive/` IDs, preferring live completed files on duplicate IDs and refusing symlinks. Resolve missing `tasks/completed/` citations to a unique live archive file in memory before dedup, and leave unmatched refs unchanged. Bound changelog bullets to the scanned task-id window while keeping unnumbered `Unreleased` and headerless hits.
+- **Consequences:** Retrospective windows stay full after archive moves, findings cite live archive paths, and out-of-window changelog bullets drop out. The 19-tool registry, `server.py` wrappers, and append-only JSONL log stay unchanged. Installed-copy sync and service restart remain outside workspace scope.
+- **Rollback:** Revert `mcp-context-server/friction_sensor.py` and the new tests in `tests/test_friction_sensor.py`.
+
+<!-- provenance: tasks/in-progress/524-fix-retrospective-digest-archive-fallback-and-windowing.md -->
+
 ## [2026-12-27] ADR-025: Pre-move validation and task-path remapping in `qa_transition`

 - **Context:** `qa_transition` moved `tasks/in-progress/<name>.md` to `tasks/qa/<name>.md` and rewrote headers before validating or staging `modified_files`. When callers included the pre-move `task_file_path` in `modified_files` (as observed in Task 520) or passed a nonexistent path, `git add` failed after the file had already vanished from `tasks/in-progress/`, leaving a partial transition requiring manual recovery via `stage_and_inject_diff`.
diff --git a/mcp-context-server/README.md b/mcp-context-server/README.md
index f10789c..201265f 100644
--- a/mcp-context-server/README.md
+++ b/mcp-context-server/README.md
@@ -20,7 +20,7 @@ Custom-context MCP daemon: directory trees, source reads, signature extraction,

 - ZAC enforcement point: staging goes through `stage_and_inject_diff`; never `git commit` directly.
 - QA transition atomicity: `qa_transition` pre-validates task markers and every `modified_files` entry (containment, flag refusal, existence or git-tracked deletion) BEFORE creating `tasks/qa/` or calling `git mv`, stripping/remapping only the active task path (`src`/`dest`) to its post-move `tasks/qa/<name>.md` path so missing inputs never leave a partial lane move. Untracked `.gitignore` entries are refused before the lane move, and already-staged deletions found only by `git diff --cached --no-renames --name-only` stay valid without being passed to `git add`.
-- Friction sensor: events append to `tasks/.sessions/friction-sensors.jsonl` with mode `0600` and symlink refusal. Secrets are redacted. Digest findings cap at 7. HQ export requires an explicit `hq_repo` or `CL_HQ_REPO`, `file:line` evidence, Manager approval, duplicate confirmation, workspace `--body-file`, at most 2 issues per retrospective, and at most 1 exporting batch per rolling 7-day UTC window. `qa_transition` and `commit_and_clean_task` record friction fail-soft and never fail the parent operation.
+- Friction sensor: events append to `tasks/.sessions/friction-sensors.jsonl` with mode `0600` and symlink refusal. Secrets are redacted. Digest findings cap at 7. `build_retrospective_digest` fills a short `tasks/completed/` window from the newest `tasks/archive/` tasks, skipping duplicate IDs and symlinks, resolves moved `tasks/completed/` `evidence_ref` paths to live `tasks/archive/` files in memory without mutating the JSONL log, and bounds `CHANGELOG.md` hits to the active session window. HQ export requires an explicit `hq_repo` or `CL_HQ_REPO`, `file:line` evidence, Manager approval, duplicate confirmation, workspace `--body-file`, at most 2 issues per retrospective, and at most 1 exporting batch per rolling 7-day UTC window. `qa_transition` and `commit_and_clean_task` record friction fail-soft and never fail the parent operation.
 - Path confinement: all scans stay inside project root; vendor dirs excluded.
 - Bundle lifecycle (META + supersede/archive) is the only writer of `tasks/archive/` moves.
 - Graph lite: deterministic build with a stdlib regex path and an opt-in tree-sitter AST path (files + symbols, contains/imports EXTRACTED, references INFERRED); caps files 600 / docs 600 / nodes 12000, all overridable per build; reports under `context-reports/` (gitignored).
diff --git a/mcp-context-server/friction_sensor.py b/mcp-context-server/friction_sensor.py
index 09be32c..d955f79 100644
--- a/mcp-context-server/friction_sensor.py
+++ b/mcp-context-server/friction_sensor.py
@@ -442,31 +442,98 @@ def _compute_rate_cap_status(
     }


-def _scan_completed_tasks_readonly(
-    project_root: Path, window_tasks: int
-) -> tuple[list[dict[str, Any]], list[int]]:
-    """Read the latest ``window_tasks`` closed task files above the diff marker."""
-    completed_dir = project_root / "tasks" / "completed"
-    if not completed_dir.is_dir() or completed_dir.is_symlink():
-        return [], []
+_COMPLETED_EVIDENCE_REF_RE = re.compile(
+    r"^(tasks/completed/([^/\\:]+\.md))(?::(\d+))?$"
+)
+_CHANGELOG_TASK_RANGE_RE = re.compile(
+    r"\btasks?\s+#?(\d+)\s*(?:[-–—]|\bto\b)\s*#?(\d+)\b",
+    re.IGNORECASE,
+)
+_CHANGELOG_TASK_LIST_RE = re.compile(
+    r"\btasks?\s+(#?\d+(?:\s*(?:,\s*\band\b|,|/|&|\band\b)\s*#?\d+)*)\b",
+    re.IGNORECASE,
+)
+_CHANGELOG_META_RE = re.compile(r"\bMETA\s+#?(\d+)\b")
+_CHANGELOG_TASK_PATH_RE = re.compile(
+    r"tasks/(?:backlog|in-progress|qa|completed|archive)/0*(\d+)-"
+)
+
+
+def _collect_lane_tasks(
+    project_root: Path, lane: str
+) -> list[tuple[int, str, Path]]:
+    """Collect numbered Markdown task files from one lane safely without symlinks.
+
+    Returns ``(numeric_id, lane, path)`` sorted newest-ID-first with deterministic
+    filename tie-breaking. Refuses symlinked ``tasks/``, lane dirs, or task files
+    and enforces workspace containment.
+    """
+    root = project_root.resolve()
+    tasks_dir = root / "tasks"
+    lane_dir = tasks_dir / lane
+    if tasks_dir.is_symlink() or lane_dir.is_symlink() or not lane_dir.is_dir():
+        return []
+    try:
+        lane_dir.resolve().relative_to(root)
+    except ValueError:
+        return []

-    numbered: list[tuple[int, Path]] = []
-    for path in completed_dir.glob("*.md"):
+    numbered: list[tuple[int, str, Path]] = []
+    for path in lane_dir.glob("*.md"):
         if path.is_symlink() or not path.is_file():
             continue
-        m = re.match(r"^(\d+)-", path.name)
-        if m:
-            numbered.append((int(m.group(1)), path))
-    numbered.sort(key=lambda item: item[0], reverse=True)
-    selected = numbered[:window_tasks]
+        try:
+            path.resolve().relative_to(root)
+        except ValueError:
+            continue
+        match = re.match(r"^(\d+)-", path.name)
+        if match:
+            numbered.append((int(match.group(1)), lane, path))
+    numbered.sort(key=lambda item: (item[0], item[2].name), reverse=True)
+    return numbered
+
+
+def _scan_closed_tasks_readonly(
+    project_root: Path, window_tasks: int
+) -> tuple[list[dict[str, Any]], list[int], int, int]:
+    """Read up to ``window_tasks`` newest closed tasks from completed, topping up from archive.
+
+    Prefers live ``tasks/completed/`` files first, then fills any remaining window
+    slots with the newest non-duplicate numeric IDs from ``tasks/archive/`` so
+    Archive-on-Release never collapses the retrospective window.
+    """
+    selected: list[tuple[int, str, Path]] = []
+    seen_ids: set[int] = set()
+    completed_count = 0
+    archive_count = 0
+
+    for tid, lane, path in _collect_lane_tasks(project_root, "completed"):
+        if tid in seen_ids:
+            continue
+        seen_ids.add(tid)
+        selected.append((tid, lane, path))
+        completed_count += 1
+        if len(selected) >= window_tasks:
+            break
+
+    if len(selected) < window_tasks:
+        for tid, lane, path in _collect_lane_tasks(project_root, "archive"):
+            if tid in seen_ids:
+                continue
+            seen_ids.add(tid)
+            selected.append((tid, lane, path))
+            archive_count += 1
+            if len(selected) >= window_tasks:
+                break

     events: list[dict[str, Any]] = []
     task_ids: list[int] = []
-    for tid, path in selected:
+    for tid, lane, path in selected:
         task_ids.append(tid)
         raw = path.read_text(encoding="utf-8", errors="replace")
         body = raw.split(_DIFF_START_MARKER, 1)[0]
-        rel = f"tasks/completed/{path.name}"
+        rel = f"tasks/{lane}/{path.name}"
+        source_name = "completed_task_scan" if lane == "completed" else "archive_task_scan"
         seen_cats: set[str] = set()
         for line_no, line in enumerate(body.splitlines(), start=1):
             for pattern, category, severity, summary in _TASK_FRICTION_RULES:
@@ -479,7 +546,7 @@ def _scan_completed_tasks_readonly(
                             "ts": "",
                             "category": category,
                             "severity": severity,
-                            "source": "completed_task_scan",
+                            "source": source_name,
                             "task_id": str(tid),
                             "evidence_ref": f"{rel}:{line_no}",
                             "summary": summary,
@@ -488,22 +555,187 @@ def _scan_completed_tasks_readonly(
                             ),
                         }
                     )
-    return events, sorted(task_ids)
+    return events, sorted(task_ids), completed_count, archive_count


-def _scan_changelog_readonly(project_root: Path) -> list[dict[str, Any]]:
-    """Scan the top 80 lines of CHANGELOG.md for fix/revert entries."""
+def _scan_completed_tasks_readonly(
+    project_root: Path, window_tasks: int
+) -> tuple[list[dict[str, Any]], list[int]]:
+    """Backward-compatible wrapper returning ``(events, sorted_task_ids)`` with archive fallback."""
+    events, task_ids, _completed_n, _archive_n = _scan_closed_tasks_readonly(
+        project_root, window_tasks
+    )
+    return events, task_ids
+
+
+def _resolve_moved_evidence_ref(project_root: Path, evidence_ref: str) -> str:
+    """Resolve a stored ``tasks/completed/<name>.md[:line]`` ref to ``tasks/archive/`` when moved.
+
+    Strictly read-only and fail-closed:
+    - Leaves non-completed refs untouched.
+    - Leaves live ``tasks/completed/`` files untouched.
+    - Refuses symlinks and workspace escapes.
+    - Matches exact basename in ``tasks/archive/`` first, then a unique numeric-ID
+      match if padding or slug changed; otherwise returns ``evidence_ref`` unchanged.
+    """
+    text = str(evidence_ref or "").strip()
+    match = _COMPLETED_EVIDENCE_REF_RE.match(text)
+    if not match:
+        return evidence_ref
+    basename = match.group(2)
+    line_suffix = f":{match.group(3)}" if match.group(3) else ""
+    if ".." in basename:
+        return evidence_ref
+
+    root = project_root.resolve()
+    tasks_dir = root / "tasks"
+    completed_dir = tasks_dir / "completed"
+    archive_dir = tasks_dir / "archive"
+    if tasks_dir.is_symlink():
+        return evidence_ref
+
+    # If the file is still live under tasks/completed/, keep the original reference.
+    if not completed_dir.is_symlink():
+        live_completed = completed_dir / basename
+        if not live_completed.is_symlink() and live_completed.is_file():
+            try:
+                live_completed.resolve().relative_to(root)
+                return evidence_ref
+            except ValueError:
+                pass
+
+    if archive_dir.is_symlink() or not archive_dir.is_dir():
+        return evidence_ref
+    try:
+        archive_dir.resolve().relative_to(root)
+    except ValueError:
+        return evidence_ref
+
+    # First check exact filename match in tasks/archive/.
+    exact_archive = archive_dir / basename
+    if not exact_archive.is_symlink() and exact_archive.is_file():
+        try:
+            exact_archive.resolve().relative_to(root)
+            return f"tasks/archive/{basename}{line_suffix}"
+        except ValueError:
+            return evidence_ref
+
+    # Fallback: resolve only when one unique numeric task ID exists in tasks/archive/.
+    id_match = re.match(r"^0*(\d+)-", basename)
+    if not id_match:
+        return evidence_ref
+    wanted_id = int(id_match.group(1))
+    id_matches = [
+        path for tid, _lane, path in _collect_lane_tasks(project_root, "archive") if tid == wanted_id
+    ]
+    if len(id_matches) == 1:
+        return f"tasks/archive/{id_matches[0].name}{line_suffix}"
+    return evidence_ref
+
+
+def _extract_changelog_task_spans(line: str) -> list[tuple[int, int]]:
+    """Extract task-anchored ``(start_id, end_id)`` spans from one CHANGELOG line.
+
+    Only matches explicit task references (``Task N``, ``Tasks A, B, and C``,
+    ``Tasks A-B`` / ``A–B`` / ``A to B``, ``META N``, ``tasks/<lane>/N-...``)
+    so dates, versions, and status codes are never mistaken for task IDs.
+    """
+    spans: list[tuple[int, int]] = []
+
+    def _consume_range(match: re.Match[str]) -> str:
+        a, b = int(match.group(1)), int(match.group(2))
+        spans.append((min(a, b), max(a, b)))
+        return " "
+
+    masked = _CHANGELOG_TASK_RANGE_RE.sub(_consume_range, line)
+    for match in _CHANGELOG_TASK_LIST_RE.finditer(masked):
+        for num in re.findall(r"\d+", match.group(1)):
+            tid = int(num)
+            spans.append((tid, tid))
+    for match in _CHANGELOG_META_RE.finditer(line):
+        tid = int(match.group(1))
+        spans.append((tid, tid))
+    for match in _CHANGELOG_TASK_PATH_RE.finditer(line):
+        tid = int(match.group(1))
+        spans.append((tid, tid))
+    return spans
+
+
+def _spans_overlap_window(
+    spans: Sequence[tuple[int, int]], min_id: int, max_id: int
+) -> bool:
+    """Return True in O(1) per span when any interval overlaps ``[min_id, max_id]``."""
+    return any(start <= max_id and end >= min_id for start, end in spans)
+
+
+def _scan_changelog_readonly(
+    project_root: Path,
+    *,
+    scanned_task_ids: Sequence[int] = (),
+) -> list[dict[str, Any]]:
+    """Scan the top 80 lines of CHANGELOG.md for fix/revert entries inside the active window."""
     changelog = project_root / "CHANGELOG.md"
     if not changelog.is_file() or changelog.is_symlink():
         return []
-    events: list[dict[str, Any]] = []
     lines = changelog.read_text(encoding="utf-8", errors="replace").splitlines()[:80]
     pattern = re.compile(r"\b(revert|hotfix|regression|fix:|fixed)\b", re.IGNORECASE)
+
+    # Partition top 80 lines into Keep-a-Changelog sections split on '## ' headings.
+    sections: list[tuple[str, list[tuple[int, str]]]] = []
+    current_heading = ""
+    current_rows: list[tuple[int, str]] = []
     for line_no, line in enumerate(lines, start=1):
-        stripped = line.strip()
-        if not stripped.startswith("-"):
+        if line.strip().startswith("## "):
+            if current_rows or current_heading:
+                sections.append((current_heading, current_rows))
+            current_heading = line.strip()
+            current_rows = []
             continue
-        if pattern.search(stripped):
+        current_rows.append((line_no, line))
+    if current_rows or current_heading:
+        sections.append((current_heading, current_rows))
+
+    has_window = bool(scanned_task_ids)
+    min_id = min(scanned_task_ids) if has_window else 0
+    max_id = max(scanned_task_ids) if has_window else 0
+    window_lower_bound_passed = False
+
+    events: list[dict[str, Any]] = []
+    for heading, rows in sections:
+        heading_lower = heading.lower()
+        is_headerless = not heading
+        is_unreleased = "unreleased" in heading_lower
+        section_spans: list[tuple[int, int]] = []
+        for _ln, raw_line in rows:
+            section_spans.extend(_extract_changelog_task_spans(raw_line))
+
+        if has_window and not is_headerless and not is_unreleased:
+            # Skip any older versioned release section whose cited tasks sit strictly below min_id.
+            if section_spans and max(end for _s, end in section_spans) < min_id:
+                continue
+            # Once a newer release above already reached <= min_id, skip older unnumbered releases too.
+            if window_lower_bound_passed and not _spans_overlap_window(
+                section_spans, min_id, max_id
+            ):
+                continue
+
+        for line_no, line in rows:
+            stripped = line.strip()
+            if not stripped.startswith("-"):
+                continue
+            if not pattern.search(stripped):
+                continue
+            bullet_spans = _extract_changelog_task_spans(stripped)
+            if has_window and bullet_spans:
+                if not _spans_overlap_window(bullet_spans, min_id, max_id):
+                    continue
+            single_tid = ""
+            if has_window and bullet_spans:
+                in_window_exact = {
+                    s for s, e in bullet_spans if s == e and min_id <= s <= max_id
+                }
+                if len(in_window_exact) == 1:
+                    single_tid = str(next(iter(in_window_exact)))
             summary = scrub_secrets(stripped.lstrip("- ").strip())[:MAX_SUMMARY_CHARS]
             events.append(
                 {
@@ -511,7 +743,7 @@ def _scan_changelog_readonly(project_root: Path) -> list[dict[str, Any]]:
                     "category": "workflow_friction",
                     "severity": "low",
                     "source": "changelog_scan",
-                    "task_id": "",
+                    "task_id": single_tid,
                     "evidence_ref": f"CHANGELOG.md:{line_no}",
                     "summary": summary,
                     "fingerprint": compute_fingerprint(
@@ -520,7 +752,17 @@ def _scan_changelog_readonly(project_root: Path) -> list[dict[str, Any]]:
                 }
             )
             if len(events) >= 5:
-                break
+                return events
+
+        if (
+            has_window
+            and not is_headerless
+            and not is_unreleased
+            and section_spans
+            and min(start for start, _e in section_spans) <= min_id
+        ):
+            window_lower_bound_passed = True
+
     return events


@@ -541,19 +783,40 @@ def build_retrospective_digest_data(
     export_records, corrupt_exports = _read_jsonl_tolerant(
         project_root, EXPORT_LOG_FILENAME
     )
-    task_events, scanned_task_ids = _scan_completed_tasks_readonly(
-        project_root, clamped_window
+    task_events, scanned_task_ids, completed_scanned, archive_scanned = (
+        _scan_closed_tasks_readonly(project_root, clamped_window)
     )
     changelog_events = (
-        _scan_changelog_readonly(project_root) if include_changelog else []
+        _scan_changelog_readonly(project_root, scanned_task_ids=scanned_task_ids)
+        if include_changelog
+        else []
     )

+    # Resolve moved citations in memory only. Never rewrite friction-sensors.jsonl.
+    normalized_passive: list[dict[str, Any]] = []
+    for ev in passive_events:
+        item = dict(ev)
+        orig_ref = str(item.get("evidence_ref") or "").strip()
+        if orig_ref:
+            resolved_ref = _resolve_moved_evidence_ref(project_root, orig_ref)
+            if resolved_ref != orig_ref:
+                item["evidence_ref"] = resolved_ref
+                summary_text = str(item.get("summary") or "").strip()
+                stored_fp = str(item.get("fingerprint") or "").strip()
+                if not stored_fp or stored_fp == compute_fingerprint(
+                    orig_ref, summary_text
+                ):
+                    item["fingerprint"] = compute_fingerprint(
+                        resolved_ref, summary_text
+                    )
+        normalized_passive.append(item)
+
     seen_passive_keys = {
         (str(e.get("category") or ""), str(e.get("evidence_ref") or ""))
-        for e in passive_events
+        for e in normalized_passive
         if e.get("evidence_ref")
     }
-    combined: list[dict[str, Any]] = list(passive_events)
+    combined: list[dict[str, Any]] = list(normalized_passive)
     for ev in task_events:
         key = (str(ev.get("category") or ""), str(ev.get("evidence_ref") or ""))
         if key not in seen_passive_keys:
@@ -640,6 +903,8 @@ def build_retrospective_digest_data(
         "date": now_utc.strftime("%Y-%m-%d"),
         "session_window": session_window,
         "window_tasks_scanned": len(scanned_task_ids),
+        "completed_tasks_scanned": completed_scanned,
+        "archive_tasks_scanned": archive_scanned,
         "passive_events_read": len(passive_events),
         "corrupt_lines_skipped": corrupt_friction,
         "corrupt_export_lines_skipped": corrupt_exports,
@@ -651,13 +916,21 @@ def build_retrospective_digest_data(
 def format_retrospective_digest(digest: Mapping[str, Any]) -> str:
     """Format a retrospective digest dictionary into the Markdown report schema."""
     cap = digest.get("export_cap_status") or {}
+    window_scanned = digest.get("window_tasks_scanned", 0)
+    completed_scanned = digest.get("completed_tasks_scanned", window_scanned)
+    archive_scanned = digest.get("archive_tasks_scanned", 0)
+    tasks_label = (
+        f"{window_scanned} tasks ({completed_scanned} completed, {archive_scanned} archived)"
+        if archive_scanned
+        else f"{window_scanned} completed tasks"
+    )
     lines = [
         f"### Retrospective Session Report: {digest.get('date', '')}",
         "",
         f"**Session Window:** {digest.get('session_window', 'N/A')}",
         (
             f"**Signals Read:** {digest.get('passive_events_read', 0)} passive events, "
-            f"{digest.get('window_tasks_scanned', 0)} completed tasks, "
+            f"{tasks_label}, "
             f"{digest.get('corrupt_lines_skipped', 0)} corrupt lines skipped"
         ),
         (
diff --git a/tests/test_friction_sensor.py b/tests/test_friction_sensor.py
index da064c9..ec3c31b 100644
--- a/tests/test_friction_sensor.py
+++ b/tests/test_friction_sensor.py
@@ -1241,3 +1241,200 @@ def test_context_server_friction_mcp_tool_wrappers_end_to_end(tmp_path: Path) ->
         project_root=str(tmp_path),
     )
     assert "[INVALID_PAYLOAD] (HQ_REPO_REQUIRED)" in exported
+
+
+def test_build_retrospective_digest_fills_short_completed_window_from_archive_and_skips_symlinks(
+    tmp_path: Path,
+) -> None:
+    """Short completed lanes top up from newest archive IDs, preferring completed on duplicate IDs and refusing symlinks."""
+    completed = tmp_path / "tasks" / "completed"
+    archive = tmp_path / "tasks" / "archive"
+    completed.mkdir(parents=True)
+    archive.mkdir(parents=True)
+
+    # Only 1 task remains in completed after Archive-on-Release; 8 tasks live in archive.
+    (completed / "520-release.md").write_text(
+        "# Task 520\n\nClean release close.\n\n<!-- BEGIN_GIT_DIFF -->\nclean\n<!-- END_GIT_DIFF -->\n",
+        encoding="utf-8",
+    )
+    # Duplicate ID 520 in archive must be skipped in favor of live completed/520.
+    (archive / "520-release.md").write_text(
+        "# Task 520 duplicate\n\nVERDICT: QA_REJECTED\n",
+        encoding="utf-8",
+    )
+    for tid in range(512, 520):
+        extra = "VERDICT: QA_REJECTED\n" if tid == 516 else "Clean archived close.\n"
+        (archive / f"{tid}-archived.md").write_text(
+            f"# Task {tid}\n\n{extra}\n<!-- BEGIN_GIT_DIFF -->\nclean\n<!-- END_GIT_DIFF -->\n",
+            encoding="utf-8",
+        )
+    # Symlinked high-ID archive file must be ignored safely.
+    outside = tmp_path / "outside-secret.md"
+    outside.write_text("# Task 999\n\nVERDICT: QA_REJECTED\n", encoding="utf-8")
+    (archive / "999-symlink.md").symlink_to(outside)
+
+    digest = fs.build_retrospective_digest_data(
+        tmp_path, window_tasks=8, include_changelog=False, clock=_Clock(FIXED_TS)
+    )
+    assert digest["session_window"] == "Tasks 513 to 520"
+    assert digest["window_tasks_scanned"] == 8
+    assert digest["completed_tasks_scanned"] == 1
+    assert digest["archive_tasks_scanned"] == 7
+    refs = [row["evidence_ref"] for row in digest["findings"]]
+    assert "tasks/archive/516-archived.md:3" in refs
+    assert all("999-symlink" not in r for r in refs)
+    assert all("tasks/archive/520-release.md" not in r for r in refs)
+
+    rendered = fs.format_retrospective_digest(digest)
+    assert "Tasks 513 to 520" in rendered
+    assert "8 tasks (1 completed, 7 archived)" in rendered
+
+    # Empty completed lane (missing directory) still fills cleanly from archive alone.
+    root_empty = tmp_path / "archive-only"
+    arch_only = root_empty / "tasks" / "archive"
+    arch_only.mkdir(parents=True)
+    for tid in (501, 502, 503):
+        (arch_only / f"{tid}-only.md").write_text(
+            f"# Task {tid}\n\nClean.\n", encoding="utf-8"
+        )
+    digest_only = fs.build_retrospective_digest_data(
+        root_empty, window_tasks=2, include_changelog=False, clock=_Clock(FIXED_TS)
+    )
+    assert digest_only["session_window"] == "Tasks 502 to 503"
+    assert digest_only["window_tasks_scanned"] == 2
+    assert digest_only["completed_tasks_scanned"] == 0
+    assert digest_only["archive_tasks_scanned"] == 2
+
+
+def test_build_retrospective_digest_resolves_moved_completed_evidence_ref_and_dedups_with_archive_scan(
+    tmp_path: Path,
+) -> None:
+    """Stored tasks/completed/ refs resolve to live tasks/archive/ in memory without mutating JSONL or duplicating findings."""
+    completed = tmp_path / "tasks" / "completed"
+    archive = tmp_path / "tasks" / "archive"
+    completed.mkdir(parents=True)
+    archive.mkdir(parents=True)
+
+    # Task 520 is still live in completed; Task 516 moved to archive.
+    (completed / "520-live.md").write_text(
+        "# Task 520\n\nVERDICT: QA_REJECTED\n", encoding="utf-8"
+    )
+    (archive / "516-moved.md").write_text(
+        "# Task 516\n\nVERDICT: QA_REJECTED\n", encoding="utf-8"
+    )
+
+    # Record passive events using pre-archive paths (exact same summary & line as task scan).
+    fs.record_friction_event_data(
+        tmp_path,
+        category="qa_rejection",
+        summary="QA rejection recorded in task execution log",
+        evidence_ref="tasks/completed/516-moved.md:3",
+        task_id="516",
+        severity="high",
+        source="commit_and_clean_task",
+        clock=_Clock(FIXED_TS),
+    )
+    fs.record_friction_event_data(
+        tmp_path,
+        category="qa_rejection",
+        summary="QA rejection recorded in task execution log",
+        evidence_ref="tasks/completed/520-live.md:3",
+        task_id="520",
+        severity="high",
+        source="commit_and_clean_task",
+        clock=_Clock(FIXED_TS),
+    )
+    # Stale ref with no live archive file must stay untouched (fail-closed).
+    fs.record_friction_event_data(
+        tmp_path,
+        category="tool_error",
+        summary="Missing file stayed unrewritten",
+        evidence_ref="tasks/completed/499-gone.md:10",
+        task_id="499",
+        severity="med",
+        source="hands",
+        clock=_Clock(FIXED_TS),
+    )
+
+    log_path = tmp_path / "tasks" / ".sessions" / "friction-sensors.jsonl"
+    raw_before = log_path.read_text(encoding="utf-8")
+
+    digest = fs.build_retrospective_digest_data(
+        tmp_path, window_tasks=5, include_changelog=False, clock=_Clock(FIXED_TS)
+    )
+    # Digest is strictly read-only: JSONL on disk must be byte-identical.
+    assert log_path.read_text(encoding="utf-8") == raw_before
+
+    refs = [row["evidence_ref"] for row in digest["findings"]]
+    assert "tasks/archive/516-moved.md:3" in refs
+    assert "tasks/completed/516-moved.md:3" not in refs
+    # Must deduplicate passive event + archive scan into exactly one finding for 516.
+    assert refs.count("tasks/archive/516-moved.md:3") == 1
+    # Live completed ref stays on tasks/completed/.
+    assert "tasks/completed/520-live.md:3" in refs
+    # Non-existent file without archive match stays untouched.
+    assert "tasks/completed/499-gone.md:10" in refs
+
+
+def test_build_retrospective_digest_bounds_changelog_hits_to_active_session_window(
+    tmp_path: Path,
+) -> None:
+    """Changelog scanning keeps in-window and Unreleased hits while excluding out-of-window tasks and older releases."""
+    completed = tmp_path / "tasks" / "completed"
+    archive = tmp_path / "tasks" / "archive"
+    completed.mkdir(parents=True)
+    archive.mkdir(parents=True)
+    (completed / "520-release.md").write_text("# Task 520\n\nClean.\n", encoding="utf-8")
+    for tid in range(514, 520):
+        (archive / f"{tid}-item.md").write_text(f"# Task {tid}\n\nClean.\n", encoding="utf-8")
+
+    (tmp_path / "CHANGELOG.md").write_text(
+        "\n".join(
+            [
+                "# Changelog",
+                "",
+                "## [Unreleased]",
+                "",
+                "### Fixed",
+                "- Fixed unnumbered live release blocker",
+                "",
+                "## [10.0.0] - 2026-12-27",
+                "",
+                "### Fixed",
+                "- **Task 520 — Fixed final release regression**",
+                "- **Tasks 515, 516, and 517 — Fixed relay hotfix loop**",
+                "- **Task 493 — Fixed out-of-window historical parser bug**",
+                "- **Task 530 — Fixed future post-window entry**",
+                "",
+                "## [9.58.0] - 2026-12-20",
+                "",
+                "### Fixed",
+                "- Fixed ancient unnumbered bug inside older release",
+                "- **Task 480 — Fixed ancient release regression**",
+                "",
+            ]
+        ),
+        encoding="utf-8",
+    )
+
+    digest = fs.build_retrospective_digest_data(
+        tmp_path, window_tasks=7, include_changelog=True, clock=_Clock(FIXED_TS)
+    )
+    assert digest["session_window"] == "Tasks 514 to 520"
+    summaries = [row["summary"] for row in digest["findings"]]
+    assert any("unnumbered live release blocker" in s for s in summaries)
+    assert any("Task 520" in s for s in summaries)
+    assert any("Tasks 515, 516, and 517" in s for s in summaries)
+    assert all("Task 493" not in s for s in summaries)
+    assert all("Task 530" not in s for s in summaries)
+    assert all("ancient unnumbered bug" not in s for s in summaries)
+    assert all("Task 480" not in s for s in summaries)
+
+    # Also verify through the MCP tool wrapper end-to-end.
+    mod = _load_context_server()
+    md = mod.build_retrospective_digest(
+        window_tasks=7, include_changelog=True, project_root=str(tmp_path)
+    )
+    assert "Tasks 514 to 520" in md
+    assert "7 tasks (1 completed, 6 archived)" in md
+    assert "Task 493" not in md
```
<!-- END_GIT_DIFF -->

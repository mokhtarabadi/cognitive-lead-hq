# Task 521: Fix planner claim_next header sync

**File:** `tasks/qa/521-fix-planner-claim-next-header-sync.md`
**Source:** manager
**Type:** bug
**Status:** in-progress
**Submitted:** 2026-12-27T20:41:50Z
**Started:** 2026-12-27T20:39:02Z
**Estimate:** 0.5h

## Goal

Update `mcp-planner-server/server.py` `claim_next` so claiming a task atomically rewrites `**File:**` from `tasks/backlog/<name>.md` to `tasks/in-progress/<name>.md` and `**Status:**` to `in-progress` alongside stamping `**Started:**`.

## Manager's Notes

Evidence citations:

- `tasks/archive/513-brain-viewer-httpx-unit-and-graceful-sse-shutdown.md:92`
- `tasks/archive/514-fix-closure-xml-classification-and-relay-observability.md:97`
- `tasks/archive/515-full-auto-relay-chaining-ui-feedback-and-test-parity.md:119`
- `tasks/archive/517-relay-human-gate-idle-and-closure-provenance.md:95`

`claim_next` currently moves the file and stamps `**Started:**`, but it can leave `**File:**` on the backlog path. It rewrites `**Status:**` only when the value is exactly `open`. Initial statuses `backlog` and `open` must both end as `in-progress`. Preserve `**Estimate:**` and `**Deadline:**` headers. Do not change WIP, dependency, or QA-budget gates.

## Local TODOs

- [x] Inspect `claim_next` header rewrite behavior in `mcp-planner-server/server.py`
- [x] Add RED-first tests in `tests/test_planner_server.py` for `backlog` and `open` initial statuses
- [x] Rewrite `**File:**` and `**Status:**` atomically with the lane move and `**Started:**` stamp
- [x] Confirm `**Estimate:**` and `**Deadline:**` stay unchanged
- [x] Run the planner regression suite and record evidence

## Acceptance Criteria

- [x] RED-first unit tests in `tests/test_planner_server.py` cover `backlog` and `open` initial statuses
- [x] After a successful claim, `**File:**` is `tasks/in-progress/<name>.md` and `**Status:**` is `in-progress`
- [x] `**Started:**` is stamped, and `**Estimate:**` plus `**Deadline:**` are preserved
- [x] Existing planner claim gates and unrelated tests show zero regressions

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_planner_server.py tests/test_task_timestamps.py
- **Expected result:** RED first, then GREEN with header rewrite assertions passing
- **Actual result:** RED filter exited 1 with 4 failed. After the patch, `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_planner_server.py` reported `134 passed, 1 warning`. The mandated combined command exited 2 because `mcp-brain-bridge/.venv` cannot import `pathspec` while collecting `tests/test_task_timestamps.py`. The same interpreter and modules with `PYTHONPATH` set to `mcp-context-server/.venv/lib/python3.13/site-packages` reported `153 passed, 1 warning`. `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_planner_server.py tests/test_task_timestamps.py` reported `153 passed, 2 warnings`. `py_compile` of the planner server and planner tests exited 0.
- **Exit code:** planner suite 0; mandated combined command 2 on missing `pathspec`; pathspec-visible rerun 0; collecting-interpreter combined suite 0

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** A header rewrite could drop planner metadata or leave the file moved while headers stay stale.
- **Rollback plan:** Revert the `claim_next` header patch and the new planner tests.

---

## Execution Log & Reasoning

- Step 1: `schedule_tasks` left estimate unchanged at `0.5h` on `tasks/backlog/521-fix-planner-claim-next-header-sync.md`. `claim_next` moved the file to `tasks/in-progress/` and returned success. The live planner left `**File:**` on the backlog path, set `**Status:** in-progress`, and stamped `**Started:** 2026-12-27T20:39:02Z`. Bootstrap corrected only the File header to `tasks/in-progress/521-fix-planner-claim-next-header-sync.md`. Started and Estimate were left untouched. `head -n 10` confirmed File, Status, Started, and Estimate `0.5h`.
- Step 2: `mcp-planner-server/server.py` imports `os` at line 55, `re` at 56, `secrets` at 57, `shutil` at 58, `subprocess` at 59, `Path` at 65, and `Optional` at 66. `_stamp_header_once` is defined at line 985 and called from `claim_next` at line 1131. `claim_next` is defined at line 1034. Current success path moves first, replaces only `**Status:** open`, stamps Started, and swallows `OSError`. Graph `context-reports/graph_20261227_213226_7570d61d.json` was complete (106/106 files, 819/819 docs) and not stale, but `explain_node` found no `sym:mcp-planner-server/server.py#claim_next` or `_stamp_header_once` node, so callers were confirmed by grep. In `mcp-planner-server/` and `tests/`, `claim_next` callers are the definition plus tests in `tests/test_planner_server.py`, `tests/test_task_timestamps.py`, and `tests/test_planning_contracts.py`. `_stamp_header_once` callers are its definition, the claim_next call, and `tests/test_task_timestamps.py`. Existing claim tests at `tests/test_planner_server.py` lines 313-354 do not assert File or Status rewrites. `_write_task` writes an unbackticked `**File:**` line and names files `{id:03d}-task.md`.
- Stack-skill skip: root `/home/mohammad/cognitive-lead-hq`, marker `mcp-planner-server/pyproject.toml`, matched stack skills empty, reason Python MCP Starlette/FastMCP service with no matching framework stack blueprint.
- Assumption A1: the live `mcp-planner.service` still runs the pre-change installed copy, so this task's own File header needed the authorized bootstrap edit.
- Step 3 RED: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_planner_server.py -k "rewrites_file_and_status or rewrites_backlog_status or rolls_back_move or tracked_git_mv_passes_lint"` exited 1. All 4 new tests failed: open and tracked claims left `**File:**` on the backlog path; backlog status stayed `backlog` and File stayed unbackticked; rollback claim still succeeded because current `claim_next` never calls `os.replace` and swallows header `OSError`. Full failure text recovered with `rtk recall 8eedcb33ddedeb92`.
- Step 4: Added undecorated `_sync_claim_headers` immediately above `@_project_tool` on `claim_next`. The helper rewrites only the pre-`##` header zone, stamps Started through `_stamp_header_once`, and leaves body quotes untouched. `claim_next` now pre-reads the source, moves with `git mv` or `shutil.move`, writes a same-directory temp file, replaces atomically, and rolls the lane move back on `OSError`. `py_compile` exited 0. The 11-tool catalog test remains in the planner suite.
- Step 5: First combined RTK run exited 2 during collection of `tests/test_task_timestamps.py` with `ModuleNotFoundError: pathspec` (`rtk recall f189ad0d644e34c0`). Planner suite on the mandated interpreter then reported `134 passed`. Timestamp tests on the context-server project interpreter reported `19 passed`. Combined suites reported `153 passed` both with the collecting interpreter and with the bridge interpreter plus context-server `site-packages` on `PYTHONPATH`.
- Step 6: README measured-time section, ADR-018, and `CHANGELOG.md` `[Unreleased]` / `### Fixed` were updated. Re-verification repeated the same exits: mandated combined command 2, planner 134 passed, collecting interpreter 153 passed, `PYTHONPATH` rerun 153 passed. `git status -sb` shows `.opencode/cognitive-mode.json` still dirty from the pre-existing local relay switch, plus this task's source and doc edits. The index was empty. No `.tmp*` leftovers were found. This task did not edit the cognitive-mode file.
- Assumption A2: the prescribed bridge interpreter cannot collect timestamp tests without `pathspec`. That split is pre-existing. The passing gates are the planner suite on that interpreter and the combined suite once `pathspec` is importable.
- Living docs: `mcp-planner-server/README.md` and `DECISIONS.md` now state the claim header-sync contract. `tests/README.md` and `tests/DECISIONS.md` were read; the new planner tests stay inside the existing offline planner contract, so those test-slice docs were not changed.
- Summary: `lint_task_file` on `tasks/in-progress/521-fix-planner-claim-next-header-sync.md` passed. Acceptance criteria and definition-of-done boxes were checked against the recorded evidence. `git diff --cached --name-only` was empty and did not include `.opencode/cognitive-mode.json`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index f2ab35c..633118f 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -6,6 +6,10 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ## [Unreleased]

+### Fixed
+
+- Fixed `mcp-planner-server` `claim_next` to atomically sync `**File:**` to `tasks/in-progress/<name>.md` and `**Status:**` (`open`/`backlog`) to `in-progress` alongside write-once `**Started:**` stamping, preserving planner metadata and rolling back the lane move on write failure.
+
 ## [10.0.0] - 2026-12-27

 ### Added
diff --git a/mcp-planner-server/DECISIONS.md b/mcp-planner-server/DECISIONS.md
index 5b2d57a..995901b 100644
--- a/mcp-planner-server/DECISIONS.md
+++ b/mcp-planner-server/DECISIONS.md
@@ -222,3 +222,10 @@ not initialized`.
 - **Decision:** Those scripts load from version-pinned jsDelivr URLs with sha384 SRI. Bootstrap CSS now also loads from pinned jsDelivr CDN+SRI and Google Fonts from Google Fonts v2 (`display=swap`); no vendored third-party frontend assets remain in `static/vendor/`. The dashboard markup stays in `static/index.html`.
 - **Consequences:** The repo and the installed copy under `~/.config/opencode/mcp-planner-server/` no longer store those two `.min.js` files. A CDN miss leaves date conversion on the Gregorian fallback only when the page already handles a missing `jalaali` global, and leaves Bootstrap widgets unloaded. The stylesheet still paints.
 - **Rollback:** Restore the two script files and the local script tags, then copy them into the installed static directory and restart the planner service.
+
+## [2026-12-27] ADR-018: Atomic header sync and move rollback in `claim_next`
+
+- **Context:** `claim_next` moved tasks into `tasks/in-progress/` and stamped `**Started:**`, but left `**File:**` pointing at `tasks/backlog/`, rewrote `**Status:**` only when the value was literally `open` (ignoring `backlog`), used non-atomic `write_text`, and swallowed `OSError`. Tasks 513, 514, 515, and 517 all required manual header repairs after claiming.
+- **Decision:** Extract `_sync_claim_headers(content, filename)` scoped strictly to the pre-section header zone (before the first `## ` heading or `<!-- BEGIN_GIT_DIFF -->`). Pre-read and compute updated headers in memory before moving (`git mv` or untracked `shutil.move`), persist via a same-directory temp file and `os.replace`, and roll back the lane move if the write fails. Rewrite `**File:**` to canonical backticked `tasks/in-progress/<name>.md`, rewrite `**Status:**` (`open`, `backlog`, or variants) to `in-progress`, preserve all other planner metadata lines byte-for-byte, and stamp `**Started:**` once.
+- **Consequences:** Claimed tasks immediately pass `mcp-lint-server` path-drift checks without manual header edits, body quotes are never mutated, and write errors cannot strand a moved task with stale headers. The FastMCP 11-tool registration invariant remains unchanged because `_sync_claim_headers` stays an undecorated internal helper. Syncing the installed copy under `~/.config/opencode/mcp-planner-server/` and restarting `mcp-planner.service` occurs outside workspace scope after closure.
+- **Rollback:** Revert `_sync_claim_headers` and the atomic write/rollback block in `mcp-planner-server/server.py`, plus the four new tests in `tests/test_planner_server.py`.
diff --git a/mcp-planner-server/README.md b/mcp-planner-server/README.md
index 45f6958..b567814 100644
--- a/mcp-planner-server/README.md
+++ b/mcp-planner-server/README.md
@@ -253,7 +253,7 @@ re-stage never rewrites the original start, because the first one is the
 reference point for lead time. `_task_brief` turns them into `elapsed_seconds`
 (finished − started) and `qa_wait_seconds` (submitted − started), both `null`
 rather than `0` when a stamp is missing, so the panel can tell "not stamped"
-from "instant".
+from "instant". `claim_next` atomically rewrites `**File:**` to `` `tasks/in-progress/<name>.md` `` and `**Status:**` (`open` or `backlog`) to `in-progress` alongside stamping `**Started:**`, preserving `**Estimate:**`/`**Deadline:**`/`**Depends on:**`/`**Milestone:**` and rolling back the lane move if the header write fails.

 **What those seconds mean matters.** `finished − started` is **lead time**: it
 counts nights, weekends and every hour a task sat untouched, so it answers "how
diff --git a/mcp-planner-server/server.py b/mcp-planner-server/server.py
index 442f5c9..c1507df 100644
--- a/mcp-planner-server/server.py
+++ b/mcp-planner-server/server.py
@@ -1030,6 +1030,112 @@ def _parse_utc(value: object) -> Optional[datetime]:
     return parsed.astimezone(timezone.utc)


+def _sync_claim_headers(content: str, filename: str) -> str:
+    """Synchronize task header lines for a backlog-to-in-progress claim.
+
+    Why a dedicated header-zone helper:
+    - `claim_next` moves a task file from `tasks/backlog/` to
+      `tasks/in-progress/`, so both `**File:**` and `**Status:**` must match
+      the new lane immediately to satisfy `mcp-lint-server`'s path-drift check
+      and the Planner read model.
+    - Operating strictly on lines before the first level-2 section (`## `) or
+      `<!-- BEGIN_GIT_DIFF -->` prevents mutating prose in `## Goal`,
+      `## Manager's Notes`, `## Execution Log & Reasoning`, or injected diffs
+      that quote `**File:**` or `**Status:**`.
+    - Preserves every sibling metadata line (`**Source:**`, `**Type:**`,
+      `**Estimate:**`, `**Deadline:**`, `**Depends on:**`, `**Milestone:**`,
+      `**Owner:**`) byte-for-byte, and delegates `**Started:**` to the
+      write-once `_stamp_header_once` helper.
+
+    Args:
+        content: Raw UTF-8 Markdown content of the task file.
+        filename: Basename of the task file (for example
+            `521-fix-planner-claim-next-header-sync.md`).
+
+    Returns:
+        Updated Markdown content with canonical backticked `**File:**`,
+        `**Status:** in-progress`, and a write-once `**Started:**` stamp,
+        preserving original trailing-newline semantics and untouched body lines.
+    """
+    trailing_newline = "\n" if content.endswith("\n") else ""
+    lines = content.splitlines()
+
+    # Partition into the metadata header zone (everything before the first
+    # level-2 section heading or diff marker) and the untouched body zone.
+    body_start = len(lines)
+    for idx, line in enumerate(lines):
+        stripped = line.strip()
+        if stripped.startswith("## ") or stripped == "<!-- BEGIN_GIT_DIFF -->":
+            body_start = idx
+            break
+
+    header_lines = list(lines[:body_start])
+    body_lines = lines[body_start:]
+
+    canonical_file_line = f"**File:** `tasks/in-progress/{filename}`"
+    canonical_status_line = "**Status:** in-progress"
+
+    file_re = re.compile(r"^\s*\*\*File:\*\*\s*.*$")
+    status_re = re.compile(r"^\s*\*\*Status:\*\*\s*.*$")
+
+    # 1. Rewrite the first **File:** header in place so backticked and
+    # unbackticked backlog paths both normalize to the canonical lint format.
+    file_idx: Optional[int] = None
+    for idx, line in enumerate(header_lines):
+        if file_re.match(line):
+            header_lines[idx] = canonical_file_line
+            file_idx = idx
+            break
+
+    # Fallback if a sparse task file lacked **File:** in the header zone:
+    # insert directly after the title heading (preserving any separating blank
+    # line) or at the top of the file.
+    if file_idx is None:
+        title_idx = next(
+            (
+                idx
+                for idx, line in enumerate(header_lines)
+                if line.lstrip().startswith("# ")
+            ),
+            None,
+        )
+        if title_idx is not None:
+            insert_at = title_idx + 1
+            if insert_at < len(header_lines) and header_lines[insert_at].strip() == "":
+                insert_at += 1
+            header_lines.insert(insert_at, canonical_file_line)
+            file_idx = insert_at
+        else:
+            header_lines.insert(0, canonical_file_line)
+            file_idx = 0
+
+    # 2. Rewrite the first **Status:** header in place regardless of whether
+    # the initial status was `open`, `backlog`, backticked, or mixed case.
+    status_idx: Optional[int] = None
+    for idx, line in enumerate(header_lines):
+        if status_re.match(line):
+            header_lines[idx] = canonical_status_line
+            status_idx = idx
+            break
+
+    # Fallback if **Status:** was omitted: insert immediately after **File:**
+    # so `_stamp_header_once` places **Started:** cleanly in the header block.
+    if status_idx is None:
+        header_lines.insert(file_idx + 1, canonical_status_line)
+
+    # 3. Stamp **Started:** once inside the header zone only, so body text
+    # mentioning `**Started:**` can never suppress or misplace the timestamp.
+    header_text = "\n".join(header_lines)
+    if header_lines:
+        header_text += "\n"
+    stamped_header = _stamp_header_once(header_text, "Started")
+    stamped_header_lines = stamped_header.splitlines()
+
+    # Reassemble header and untouched body with original trailing newline.
+    combined = stamped_header_lines + body_lines
+    return "\n".join(combined) + trailing_newline
+
+
 @_project_tool
 def claim_next(project_root: str, task_id: str) -> str:
     """Claim the next task: move it from backlog to in-progress.
@@ -1041,8 +1147,7 @@ def claim_next(project_root: str, task_id: str) -> str:
     - tasks/qa/ already has an unresolved task (QA budget exhausted).
     - tasks/in-progress/ already has 3 tasks (general WIP ceiling).

-    On success, updates the task's **Status:** header to in-progress and
-    moves the file via `git mv` (the only permitted autonomous git op).
+    On success, moves the file via `git mv` (with filesystem fallback for untracked files), atomically rewrites `**File:**` to `` `tasks/in-progress/<name>.md` `` and `**Status:**` (`open` or `backlog`) to `in-progress`, stamps `**Started:**` once, preserves planner metadata (`**Estimate:**`, `**Deadline:**`, `**Depends on:**`, `**Milestone:**`), and rolls back the lane move if the header write fails.

     Args:
         project_root: Absolute path to the project holding tasks/.
@@ -1099,11 +1204,22 @@ def claim_next(project_root: str, task_id: str) -> str:
             f"already in tasks/in-progress/. Complete one before claiming."
         )

-    # Perform the move.
+    # Pre-read and compute updated headers in memory BEFORE moving the file so
+    # an unreadable source aborts cleanly without touching Kanban lanes.
     src = Path(task["path"])
+    try:
+        original_content = src.read_text(encoding="utf-8")
+    except OSError as exc:
+        return f"❌ claim_next failed: could not read {task['name']}: {exc}."
+    updated_content = _sync_claim_headers(original_content, task["name"])
+
+    # Perform the lane move (`git mv` for tracked files, `shutil.move` fallback
+    # for untracked backlog files). Record which mechanism moved the file so an
+    # atomic header-write failure can roll back the exact inverse operation.
     dest_dir = workspace_root / "tasks" / "in-progress"
     dest_dir.mkdir(parents=True, exist_ok=True)
     dest = dest_dir / task["name"]
+    used_git_mv = False

     try:
         result = subprocess.run(
@@ -1112,7 +1228,9 @@ def claim_next(project_root: str, task_id: str) -> str:
             text=True,
             cwd=str(workspace_root),
         )
-        if result.returncode != 0:
+        if result.returncode == 0:
+            used_git_mv = True
+        else:
             # Fallback: filesystem mv for untracked files.
             if src.exists():
                 shutil.move(str(src), str(dest))
@@ -1124,14 +1242,42 @@ def claim_next(project_root: str, task_id: str) -> str:
     except Exception as exc:  # noqa: BLE001
         return f"❌ claim_next failed: {exc}."

-    # Update the Status header in the moved file, stamping the start time once.
+    # Persist the synchronized headers atomically via a same-directory temp file
+    # and `os.replace`. If the atomic write fails, clean up the temp file and
+    # roll back the lane move so the task is never left moved with stale headers.
+    tmp = dest.with_suffix(
+        dest.suffix + f".tmp{os.getpid()}.{secrets.token_hex(4)}"
+    )
     try:
-        content = dest.read_text(encoding="utf-8")
-        content = content.replace("**Status:** open", "**Status:** in-progress", 1)
-        content = _stamp_header_once(content, "Started")
-        dest.write_text(content, encoding="utf-8")
-    except OSError:
-        pass  # Header update is best-effort; the move itself succeeded.
+        tmp.write_text(updated_content, encoding="utf-8")
+        os.replace(tmp, dest)
+    except OSError as write_exc:
+        try:
+            if tmp.exists():
+                tmp.unlink()
+        except OSError:
+            pass
+        rollback_error = ""
+        try:
+            if used_git_mv:
+                rb = subprocess.run(
+                    ["git", "mv", str(dest), str(src)],
+                    capture_output=True,
+                    text=True,
+                    cwd=str(workspace_root),
+                )
+                if rb.returncode != 0:
+                    rollback_error = (
+                        f" (rollback failed: {rb.stderr.strip() or rb.stdout.strip()})"
+                    )
+            elif dest.exists():
+                shutil.move(str(dest), str(src))
+        except Exception as rb_exc:  # noqa: BLE001
+            rollback_error = f" (rollback failed: {rb_exc})"
+        return (
+            f"❌ claim_next failed: could not update headers for {task['name']}: "
+            f"{write_exc}{rollback_error}."
+        )

     overdue = []
     for candidate in _load_all_tasks(workspace_root):
diff --git a/tests/test_planner_server.py b/tests/test_planner_server.py
index dcbb4d1..332db64 100644
--- a/tests/test_planner_server.py
+++ b/tests/test_planner_server.py
@@ -354,6 +354,169 @@ def test_claim_next_wip_ceiling(tmp_path):
     assert "WIP ceiling reached" in result


+def test_claim_next_rewrites_file_and_status_for_open_preserves_metadata(tmp_path):
+    """Claiming an `open` backlog task syncs File, Status, and Started while preserving planner headers."""
+    task_path = _write_task(
+        tmp_path,
+        "backlog",
+        521,
+        "Header sync open",
+        status="open",
+        estimate="0.5",
+        deadline="2026-12-31",
+        milestone="M03",
+        depends_on="[520]",
+    )
+    _write_task(tmp_path, "completed", 520, "Done dep", status="closed")
+    # Ensure canonical backticked backlog header like real task files.
+    task_path.write_text(
+        task_path.read_text(encoding="utf-8").replace(
+            "**File:** tasks/backlog/521-task.md",
+            "**File:** `tasks/backlog/521-task.md`",
+            1,
+        ),
+        encoding="utf-8",
+    )
+
+    result = planner.claim_next(str(tmp_path), "521")
+    assert result.startswith("✅ claim_next succeeded"), result
+
+    moved = tmp_path / "tasks" / "in-progress" / "521-task.md"
+    assert moved.exists()
+    assert not task_path.exists()
+    text = moved.read_text(encoding="utf-8")
+    assert "**File:** `tasks/in-progress/521-task.md`" in text
+    assert "**File:** `tasks/backlog/521-task.md`" not in text
+    assert "**Status:** in-progress" in text
+    assert "**Started:** " in text
+    assert "**Estimate:** 0.5h" in text
+    assert "**Deadline:** 2026-12-31" in text
+    assert "**Milestone:** M03" in text
+    assert "**Depends on:** [520]" in text
+
+
+def test_claim_next_rewrites_backlog_status_and_preserves_body_quotes(tmp_path):
+    """Claiming a `backlog` status task syncs only header-zone File/Status and never mutates body quotes."""
+    task_path = _write_task(
+        tmp_path,
+        "backlog",
+        522,
+        "Header sync backlog",
+        status="backlog",
+        estimate="1.5",
+        deadline="2027-01-05",
+    )
+    original = task_path.read_text(encoding="utf-8").replace(
+        "Test-generated task file.",
+        "Quoted example:\n**File:** `tasks/backlog/522-task.md`\n**Status:** open",
+        1,
+    )
+    task_path.write_text(original, encoding="utf-8")
+
+    result = planner.claim_next(str(tmp_path), "522")
+    assert result.startswith("✅ claim_next succeeded"), result
+
+    moved = tmp_path / "tasks" / "in-progress" / "522-task.md"
+    text = moved.read_text(encoding="utf-8")
+    header, body = text.split("## Source Context", 1)
+    assert "**File:** `tasks/in-progress/522-task.md`" in header
+    assert "**Status:** in-progress" in header
+    assert "**Status:** backlog" not in header
+    assert "**Started:** " in header
+    assert "**Estimate:** 1.5h" in header
+    assert "**Deadline:** 2027-01-05" in header
+    # Quoted examples inside the body must remain verbatim.
+    assert "**File:** `tasks/backlog/522-task.md`" in body
+    assert "**Status:** open" in body
+
+
+def test_claim_next_rolls_back_move_when_atomic_header_write_fails(tmp_path, monkeypatch):
+    """If os.replace raises OSError during header sync, claim_next cleans tmp and restores backlog path."""
+    task_path = _write_task(
+        tmp_path,
+        "backlog",
+        523,
+        "Rollback on write failure",
+        status="backlog",
+        estimate="0.5",
+        deadline="2026-12-30",
+    )
+    original_text = task_path.read_text(encoding="utf-8")
+
+    def _boom(src, dst):
+        raise OSError("disk full")
+
+    monkeypatch.setattr(planner.os, "replace", _boom)
+
+    result = planner.claim_next(str(tmp_path), "523")
+    assert result.startswith("❌ claim_next failed"), result
+    assert "disk full" in result
+    assert task_path.exists()
+    assert task_path.read_text(encoding="utf-8") == original_text
+    in_progress_dir = tmp_path / "tasks" / "in-progress"
+    assert not (in_progress_dir / "523-task.md").exists()
+    assert list(in_progress_dir.glob("*.tmp*")) == []
+
+
+def test_claim_next_tracked_git_mv_passes_lint_path_drift(tmp_path):
+    """Tracked git mv claim rewrites File header so mcp-lint-server reports zero path-drift issues."""
+    import importlib.util
+    import subprocess
+
+    repo = tmp_path / "tracked_repo"
+    backlog = repo / "tasks" / "backlog"
+    backlog.mkdir(parents=True)
+    task = backlog / "524-lint-parity.md"
+    task.write_text(
+        "# Task 524: Lint parity\n\n"
+        "**File:** `tasks/backlog/524-lint-parity.md`\n"
+        "**Source:** manager\n"
+        "**Type:** bug\n"
+        "**Status:** backlog\n"
+        "**Estimate:** 0.5h\n"
+        "**Deadline:** 2026-12-31\n\n"
+        "## Goal\n\nVerify claim_next header sync.\n\n"
+        "## Manager's Notes\n\nNone.\n\n"
+        "## Local TODOs\n\n- [ ] Check\n\n"
+        "## Acceptance Criteria\n\n- [ ] Passes\n\n"
+        "## Verification Evidence\n\n- **Test command:** pytest\n\n"
+        "## Definition of Done\n\n- [ ] Done\n\n"
+        "## Risk & Rollback\n\n- **Risk:** Low.\n\n"
+        "## Execution Log & Reasoning\n\nPending.\n\n"
+        "## Factual Git Diff\n\n<!-- BEGIN_GIT_DIFF -->\n\n<!-- END_GIT_DIFF -->\n",
+        encoding="utf-8",
+    )
+    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
+    subprocess.run(["git", "add", "."], cwd=repo, check=True)
+    subprocess.run(
+        ["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "seed"],
+        cwd=repo,
+        check=True,
+    )
+
+    result = planner.claim_next(str(repo), "524")
+    assert result.startswith("✅ claim_next succeeded"), result
+
+    moved = repo / "tasks" / "in-progress" / "524-lint-parity.md"
+    assert moved.exists()
+    content = moved.read_text(encoding="utf-8")
+    assert "**File:** `tasks/in-progress/524-lint-parity.md`" in content
+    assert "**Status:** in-progress" in content
+    assert "**Started:** " in content
+    assert "**Estimate:** 0.5h" in content
+    assert "**Deadline:** 2026-12-31" in content
+
+    lint_path = Path(__file__).resolve().parent.parent / "mcp-lint-server" / "server.py"
+    spec = importlib.util.spec_from_file_location("mcp_lint_server_check", lint_path)
+    lint_mod = importlib.util.module_from_spec(spec)
+    assert spec and spec.loader
+    spec.loader.exec_module(lint_mod)
+    issues = lint_mod._check_task_file_structure(
+        content, "tasks/in-progress/524-lint-parity.md", root=repo
+    )
+    assert not [i for i in issues if "File path mismatch" in i or "Missing `**File:**`" in i], issues
+
+
 # ---------------------------------------------------------------------------
 # Daily agenda and quota
 # ---------------------------------------------------------------------------
```
<!-- END_GIT_DIFF -->

# Task 523: Harden QA transition modified-files handling

**File:** `tasks/qa/523-harden-qa-transition-modified-files-handling.md`
**Source:** manager
**Type:** bug
**Status:** in-progress
**Submitted:** 2026-12-27T20:58:28Z
**Started:** 2026-12-27T20:55:54Z
**Estimate:** 0.5h

## Goal

Harden `mcp-context-server/server.py` `custom_context_qa_transition` to pre-validate `modified_files` before moving the task file and automatically strip or remap the pre-move `task_file_path` if callers include it in `modified_files`, preventing partial-move staging failures.

## Manager's Notes

Evidence citation:

- `tasks/completed/520-final-cleanup-cwd-upgrade-workflow-and-v10-release.md:179`

The first QA transition moved the task file and then failed staging because `modified_files` still named the vanished in-progress path. Recovery used `stage_and_inject_diff`. The transition must stay atomic: validate paths first, remap the task file to its post-move path, and abort before any `git mv` when a listed path is missing.

## Local TODOs

- [x] Inspect `qa_transition` move and staging order in `mcp-context-server/server.py`
- [x] Add RED-first tests for a pre-move task path inside `modified_files`
- [x] Add RED-first tests that abort on a missing path before any lane move
- [x] Pre-validate `modified_files` and strip or remap the pre-move `task_file_path`
- [x] Run the context-server transition regression suite and record evidence

## Acceptance Criteria

- [x] RED-first tests prove passing `tasks/in-progress/<task>.md` inside `modified_files` succeeds atomically
- [x] After that call, the task file is in `tasks/qa/`, staged, and the factual diff is injected
- [x] Invalid missing paths abort cleanly BEFORE any `git mv` occurs
- [x] A failed pre-validation leaves the task file in its original lane

## Verification Evidence

- **Test command:** rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_friction_sensor.py tests/test_439_meta_contract.py tests/test_mcp_servers.py
- **Expected result:** Hotfix RED first, then GREEN for staged deletion, gitignore refusal, and task-file error prefix; 141 tests pass after the fix
- **Actual result:** Hotfix RED filter `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_friction_sensor.py -k "already_staged_deletion or untracked_gitignored or missing_markers"` exited 1 with 3 failed, 15 deselected. Full RED output: `rtk recall 8e409321dccf6395`. Failures were post-move `git add` exit 128 on `obsolete.py`, post-move ignored-file staging of `ignored.log`, and `invalid modified_files` wording on a malformed task file. After the patch, `python3 -m py_compile mcp-context-server/server.py tests/test_friction_sensor.py` exited 0. GREEN suite `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_friction_sensor.py tests/test_439_meta_contract.py tests/test_mcp_servers.py` reported 141 passed, 22 warnings in 22.75s. Stack-skill skip: root `/home/mohammad/cognitive-lead-hq`, marker `mcp-context-server/pyproject.toml`, matched stack skills empty, Python MCP FastMCP server with no matching framework stack blueprint. Prior implementation gate remains 138 passed before these three tests.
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

- **Risk:** Remapping the wrong path could stage an unrelated file or hide a missing-file error after the lane move.
- **Rollback plan:** Revert the `qa_transition` validation and remap patch plus the new tests.

---

## Execution Log & Reasoning

- Step 1: `schedule_tasks` left `**Estimate:** 0.5h` unchanged. `claim_next` moved the file to `tasks/in-progress/` and set `**Status:** in-progress` with `**Started:** 2026-12-27T20:55:54Z`. Live planner left `**File:**` on the backlog path, so only that header was corrected to `tasks/in-progress/523-harden-qa-transition-modified-files-handling.md`. `**Started:**` and `**Estimate:**` were left untouched.
- Step 2: `mcp-context-server/server.py` imports `os` at line 21, `re` at line 22, `shutil` at line 23, `subprocess` at line 24, and `Path` at line 28. `qa_transition` starts at line 1698, with `@_project_tool` on line 1697. `tests/test_friction_sensor.py` holds the existing QA caller at lines 564-604.
- Step 3 RED: `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_friction_sensor.py -k "remaps_relative_pre_move or remaps_absolute_and_dot or aborts_before_move_on_missing or allows_deleted_tracked or aborts_before_move_on_workspace or never_remaps_unrelated"` exited 1. Result: 5 failed, 1 passed, 9 deselected. Relative and absolute pre-move paths failed after the lane move with `fatal: pathspec ... did not match any files`. Missing, escape, flag, and unrelated task paths also failed only after the move, so the task had already left `tasks/in-progress/`. `test_qa_transition_allows_deleted_tracked_file_in_modified_files` already passed because current `git add` stages a deleted tracked path. Full RED output: `rtk recall 72cfe697dceaea2b`.
- Step 4: Added undecorated `_prepare_qa_modified_files` immediately above `@_project_tool` on `qa_transition` at `mcp-context-server/server.py` line 1697. `qa_transition` now resolves the repo root, checks `**File:**` and diff markers, and validates `modified_files` before creating `tasks/qa/` or calling `git mv`. Staging uses the validated repo-relative list plus the destination. The success text includes `Remapped task path` only when the active task path was stripped.
- Step 5 GREEN: `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_friction_sensor.py tests/test_439_meta_contract.py tests/test_mcp_servers.py` exited 0 with 138 passed, 22 warnings in 37.28s.
- Step 6: Prepended ADR-025 above ADR-024, added the README atomicity bullet after the ZAC bullet, and appended the Unreleased Fixed changelog line while preserving the planner bullet. Re-ran the same regression command: exit 0, 138 passed, 22 warnings in 31.98s. `py_compile` exited 0. Index was clean before QA transition. `.opencode/cognitive-mode.json` remains a pre-existing unstaged local diff and was not edited by this task.

### QA Round 1 Hotfix

- `VERDICT: QA_REJECTED` Round 1 cited three findings. `V1` (blocker): an already-staged deletion found only by `git diff --cached` was placed in `validated_files`, then `git add` exited 128 after the lane move. `V2` (blocker): an untracked `.gitignore` path passed the exists check, then `git add` exited 1 after the lane move. `V3` (minor): unreadable task files and missing `**File:**` or diff markers returned `invalid modified_files` instead of `invalid task file`.
- RED-first tests were inserted after `test_qa_transition_never_remaps_unrelated_missing_task_path`: `test_qa_transition_allows_already_staged_deletion_without_git_add_crash`, `test_qa_transition_aborts_before_move_on_untracked_gitignored_file`, and `test_qa_transition_reports_invalid_task_file_before_move_on_missing_markers`.
- `_prepare_qa_modified_files` now returns a 4-tuple. Untracked ignored paths abort before `git mv` via `git check-ignore`. Disk-absent paths still in the index enter `files_to_stage`. Paths absent from disk and index but present in `git diff --cached --no-renames --name-only` enter `already_staged_deletions` and are never passed to `git add`. Task-file read and marker failures now say `invalid task file`. The success `Staged files:` line includes already-staged deletions. The helper stays undecorated above `@_project_tool`, so the 19-tool registry pin is unchanged.
- Living docs updated: README atomicity bullet, ADR-025 Decision and Rollback, and the Unreleased Fixed changelog line. The task file stayed in `tasks/qa/`. `.opencode/cognitive-mode.json` was not edited or staged.
- Assumption A1: the live `stage_and_inject_diff` daemon opens `task_file_path` relative to its own cwd. The first relative call staged the hotfix files, then failed with `No such file or directory`. The retry used absolute workspace paths and injected the factual diff. Cached names remain the five modified files plus this QA task.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 633118f..0a227b2 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -9,6 +9,7 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
 ### Fixed

 - Fixed `mcp-planner-server` `claim_next` to atomically sync `**File:**` to `tasks/in-progress/<name>.md` and `**Status:**` (`open`/`backlog`) to `in-progress` alongside write-once `**Started:**` stamping, preserving planner metadata and rolling back the lane move on write failure.
+- Hardened `mcp-context-server` `qa_transition` to pre-validate `modified_files` (preserving tracked deletions, refusing untracked `.gitignore` paths, and accepting already-staged deletions without a second `git add`) and strip/remap the active pre-move task path before any `git mv`, preventing partial-move staging failures.

 ## [10.0.0] - 2026-12-27

diff --git a/mcp-context-server/DECISIONS.md b/mcp-context-server/DECISIONS.md
index afe3fc2..c642d24 100644
--- a/mcp-context-server/DECISIONS.md
+++ b/mcp-context-server/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: mcp-context-server

+## [2026-12-27] ADR-025: Pre-move validation and task-path remapping in `qa_transition`
+
+- **Context:** `qa_transition` moved `tasks/in-progress/<name>.md` to `tasks/qa/<name>.md` and rewrote headers before validating or staging `modified_files`. When callers included the pre-move `task_file_path` in `modified_files` (as observed in Task 520) or passed a nonexistent path, `git add` failed after the file had already vanished from `tasks/in-progress/`, leaving a partial transition requiring manual recovery via `stage_and_inject_diff`.
+- **Decision:** Add undecorated helper `_prepare_qa_modified_files(modified_files, workspace_root, src_resolved, dest_resolved)` above `@_project_tool` on `qa_transition` and invoke it alongside a pre-move `**File:**` / `BEGIN_GIT_DIFF` marker check BEFORE creating `tasks/qa/` or calling `git mv`. Reject empty, flag-like (`-...`), workspace-escaping, missing untracked paths, and untracked `.gitignore` entries via pre-move `git check-ignore` before any move; preserve legitimate tracked-file deletions via `git ls-files`; split already-staged deletions into a 4-tuple so paths found only by `git diff --cached --no-renames --name-only` are reported without being passed to `git add`; and strip/remap ONLY resolved matches of the active task file (`src_resolved` or `dest_resolved`) because `dest` is staged atomically after the move.
+- **Consequences:** Passing `tasks/in-progress/<name>.md` inside `modified_files` succeeds atomically without error, unrelated missing task paths are never remapped, invalid paths abort cleanly with the active task untouched in `tasks/in-progress/`, and the 19-tool FastMCP registry pin remains intact. Syncing the installed copy under `~/.config/opencode/mcp-context-server/` and restarting `mcp-context.service` occurs outside workspace scope after closure.
+- **Rollback:** Revert `_prepare_qa_modified_files`, the pre-move validation block in `mcp-context-server/server.py`, and the 9 total new tests in `tests/test_friction_sensor.py`.
+
 ## [2026-12-27] ADR-024: Passive friction sensor, retrospective digest, and Manager-gated HQ exporter

 - **Context:** Retrospective review previously depended on manual scanning of closed tasks and changelog lines. Downstream projects also needed a gated path to export systemic findings without hardcoding an HQ repository slug or writing issue bodies through inline `--body`.
diff --git a/mcp-context-server/README.md b/mcp-context-server/README.md
index 20836e3..f10789c 100644
--- a/mcp-context-server/README.md
+++ b/mcp-context-server/README.md
@@ -19,6 +19,7 @@ Custom-context MCP daemon: directory trees, source reads, signature extraction,
 ## Key Risks & Invariants

 - ZAC enforcement point: staging goes through `stage_and_inject_diff`; never `git commit` directly.
+- QA transition atomicity: `qa_transition` pre-validates task markers and every `modified_files` entry (containment, flag refusal, existence or git-tracked deletion) BEFORE creating `tasks/qa/` or calling `git mv`, stripping/remapping only the active task path (`src`/`dest`) to its post-move `tasks/qa/<name>.md` path so missing inputs never leave a partial lane move. Untracked `.gitignore` entries are refused before the lane move, and already-staged deletions found only by `git diff --cached --no-renames --name-only` stay valid without being passed to `git add`.
 - Friction sensor: events append to `tasks/.sessions/friction-sensors.jsonl` with mode `0600` and symlink refusal. Secrets are redacted. Digest findings cap at 7. HQ export requires an explicit `hq_repo` or `CL_HQ_REPO`, `file:line` evidence, Manager approval, duplicate confirmation, workspace `--body-file`, at most 2 issues per retrospective, and at most 1 exporting batch per rolling 7-day UTC window. `qa_transition` and `commit_and_clean_task` record friction fail-soft and never fail the parent operation.
 - Path confinement: all scans stay inside project root; vendor dirs excluded.
 - Bundle lifecycle (META + supersede/archive) is the only writer of `tasks/archive/` moves.
diff --git a/mcp-context-server/server.py b/mcp-context-server/server.py
index 165f4f2..8adc1f5 100755
--- a/mcp-context-server/server.py
+++ b/mcp-context-server/server.py
@@ -1694,6 +1694,174 @@ def unstage_files(files: list[str], project_root: str | None = None) -> str:
         return f"❌ Error unstaging files: {str(e)}"


+def _prepare_qa_modified_files(
+    modified_files: list[str] | None,
+    workspace_root: Path,
+    src_resolved: Path,
+    dest_resolved: Path,
+) -> tuple[list[str], list[str], list[str], list[str]]:
+    """Validate and normalize ``modified_files`` for ``qa_transition`` before any lane move.
+
+    Enforces workspace containment, refuses empty/non-string or flag-like (``-...``)
+    entries, strips/remaps ONLY resolved matches of the active task file
+    (``src_resolved`` or ``dest_resolved``), rejects untracked gitignored paths before
+    ``git mv`` so ``git add`` cannot fail mid-transition, and separates disk-absent
+    tracked deletions into two distinct git states:
+
+    - ``files_to_stage``: disk-existing non-ignored entries plus unstaged deletions
+      still present in the git index (``git ls-files``), which ``git add --`` must stage.
+    - ``already_staged_deletions``: disk-absent paths removed from the index but still
+      deleted relative to ``HEAD`` (``git diff --cached --no-renames --name-only``).
+      Passing those paths to ``git add --`` exits 128 because git finds them in neither
+      the worktree nor the index, so they pass validation without entering ``git add``.
+
+    Args:
+        modified_files: Caller-supplied list of paths to stage alongside the moved task.
+        workspace_root: Resolved absolute path to the git repository root.
+        src_resolved: Resolved path of the active ``tasks/in-progress/<name>.md`` file.
+        dest_resolved: Resolved path of the destination ``tasks/qa/<name>.md`` file.
+
+    Returns:
+        Tuple of ``(files_to_stage, already_staged_deletions, remapped_task_paths,
+        validation_errors)``.
+    """
+    if not modified_files:
+        return [], [], [], []
+
+    existing_candidates: list[str] = []
+    missing_candidates: list[tuple[str, str]] = []
+    remapped_task_paths: list[str] = []
+    validation_errors: list[str] = []
+    seen_existing: set[str] = set()
+    seen_missing: set[str] = set()
+    seen_remapped: set[str] = set()
+
+    for raw in modified_files:
+        # Reject non-string or blank inputs before any Path construction.
+        if not isinstance(raw, str) or not raw.strip():
+            validation_errors.append(f"{raw!r} (empty path)")
+            continue
+        cleaned = raw.strip()
+        # Refuse flag-like values defensively even though git commands pass `--`.
+        if cleaned.startswith("-"):
+            validation_errors.append(f"{cleaned} (flag-like path refused)")
+            continue
+
+        raw_path = Path(cleaned)
+        candidate = raw_path if raw_path.is_absolute() else workspace_root / raw_path
+
+        # Containment check runs on the resolved path so symlinks and `..` cannot escape.
+        try:
+            resolved = candidate.resolve()
+            resolved.relative_to(workspace_root)
+        except ValueError:
+            validation_errors.append(f"{cleaned} (escapes workspace)")
+            continue
+        except OSError as exc:
+            validation_errors.append(f"{cleaned} (invalid path: {exc})")
+            continue
+
+        # Strip/remap ONLY resolved matches of the active task file (pre- or post-move).
+        if resolved == src_resolved or resolved == dest_resolved:
+            if cleaned not in seen_remapped:
+                seen_remapped.add(cleaned)
+                remapped_task_paths.append(cleaned)
+            continue
+
+        # Preserve lexical repo-relative path for in-repo symlinks so git stages the link.
+        if candidate.is_symlink():
+            try:
+                lexical_path = candidate.parent.resolve() / candidate.name
+                rel_str = lexical_path.relative_to(workspace_root).as_posix()
+            except ValueError:
+                rel_str = resolved.relative_to(workspace_root).as_posix()
+            if rel_str not in seen_existing:
+                seen_existing.add(rel_str)
+                existing_candidates.append(rel_str)
+            continue
+
+        rel_str = resolved.relative_to(workspace_root).as_posix()
+        if candidate.exists():
+            if rel_str not in seen_existing:
+                seen_existing.add(rel_str)
+                existing_candidates.append(rel_str)
+        else:
+            if rel_str not in seen_missing:
+                seen_missing.add(rel_str)
+                missing_candidates.append((cleaned, rel_str))
+
+    # Reject untracked gitignored paths before any move so `git add --` cannot fail post-move.
+    # Without `--no-index`, `git check-ignore` automatically skips already-tracked files.
+    files_to_stage: list[str] = []
+    if existing_candidates:
+        ignore_proc = subprocess.run(
+            ["git", "-c", "core.quotepath=false", "check-ignore", "--"]
+            + existing_candidates,
+            capture_output=True,
+            text=True,
+            cwd=str(workspace_root),
+        )
+        ignored_set = (
+            set(ignore_proc.stdout.splitlines())
+            if ignore_proc.returncode == 0
+            else set()
+        )
+        for rel_str in existing_candidates:
+            if rel_str in ignored_set:
+                validation_errors.append(f"{rel_str} (ignored by .gitignore)")
+            else:
+                files_to_stage.append(rel_str)
+
+    # Batch git queries ONLY for disk-absent paths to preserve both deletion states.
+    already_staged_deletions: list[str] = []
+    if missing_candidates:
+        rel_missing = [rel for _, rel in missing_candidates]
+        ls_proc = subprocess.run(
+            ["git", "-c", "core.quotepath=false", "ls-files", "--"] + rel_missing,
+            capture_output=True,
+            text=True,
+            cwd=str(workspace_root),
+        )
+        tracked_in_index = (
+            set(ls_proc.stdout.splitlines()) if ls_proc.returncode == 0 else set()
+        )
+
+        # Query staged deletions with `--no-renames` so staged `git mv` old paths stay visible.
+        not_in_index = [rel for rel in rel_missing if rel not in tracked_in_index]
+        staged_deleted_set: set[str] = set()
+        if not_in_index:
+            diff_proc = subprocess.run(
+                [
+                    "git",
+                    "-c",
+                    "core.quotepath=false",
+                    "diff",
+                    "--cached",
+                    "--no-renames",
+                    "--name-only",
+                    "--",
+                ]
+                + not_in_index,
+                capture_output=True,
+                text=True,
+                cwd=str(workspace_root),
+            )
+            if diff_proc.returncode == 0:
+                staged_deleted_set = set(diff_proc.stdout.splitlines())
+
+        for cleaned, rel_str in missing_candidates:
+            if rel_str in tracked_in_index:
+                # Unstaged worktree deletion: still in index, so `git add --` must stage it.
+                files_to_stage.append(rel_str)
+            elif rel_str in staged_deleted_set:
+                # Already staged deletion (`git rm` or prior stage): valid, never pass to `git add`.
+                already_staged_deletions.append(rel_str)
+            else:
+                validation_errors.append(f"{cleaned} (file not found)")
+
+    return files_to_stage, already_staged_deletions, remapped_task_paths, validation_errors
+
+
 @_project_tool
 def qa_transition(
     task_file_path: str, modified_files: list[str] = [], project_root: str | None = None
@@ -1701,15 +1869,18 @@ def qa_transition(
     """
     Atomically transitions a task from tasks/in-progress/ to tasks/qa/:
     1. Validates path and ensures task resides in tasks/in-progress/
-    2. Moves task file to tasks/qa/ via git mv (fallback to shutil.move + git add)
-    3. Rewrites the **File:** metadata header to tasks/qa/<filename>
-    4. Stages modified_files + destination task file (explicit staging)
-    5. Extracts staged diff excluding tasks/ (:!tasks/)
-    6. Injects diff block between <!-- BEGIN_GIT_DIFF --> and <!-- END_GIT_DIFF -->
-    7. Validates header consistency and returns confirmation
+    2. Pre-validates **File:** and diff markers, then every modified_files entry
+       (containment, flag refusal, existence or git-tracked deletion) BEFORE git mv,
+       stripping or remapping only the active task path to the post-move dest
+    3. Moves task file to tasks/qa/ via git mv (fallback to shutil.move + git add)
+    4. Rewrites the **File:** metadata header to tasks/qa/<filename>
+    5. Stages validated modified files + destination task file (explicit staging)
+    6. Extracts staged diff excluding tasks/ (:!tasks/)
+    7. Injects diff block between <!-- BEGIN_GIT_DIFF --> and <!-- END_GIT_DIFF -->
+    8. Validates header consistency and returns confirmation
     """
     try:
-        workspace_root = _repo_root(task_file_path, project_root)
+        workspace_root = _repo_root(task_file_path, project_root).resolve()
         src = Path(task_file_path)
         src = src if src.is_absolute() else workspace_root / src

@@ -1743,7 +1914,44 @@ def qa_transition(
             )

         dest = workspace_root / "tasks" / "qa" / task_name
+        dest_resolved = dest.resolve()
         expected_header = f"tasks/qa/{task_name}"
+
+        # Pre-move content gate: abort before creating tasks/qa/ or calling git mv.
+        try:
+            src_content = src_resolved.read_text(encoding="utf-8")
+        except Exception as e:
+            return (
+                f"❌ Error: invalid task file (aborted before lane move): "
+                f"could not read task file {src_resolved}: {e}"
+            )
+        if not re.search(r"\*\*File:\*\*\s*`[^`]+`", src_content):
+            return (
+                "❌ Error: invalid task file (aborted before lane move): "
+                f"missing **File:** header in {src_resolved}"
+            )
+        if not re.search(
+            r"<!-- BEGIN_GIT_DIFF -->.*<!-- END_GIT_DIFF -->", src_content, re.DOTALL
+        ):
+            return (
+                "❌ Error: invalid task file (aborted before lane move): "
+                f"missing BEGIN_GIT_DIFF/END_GIT_DIFF markers in {src_resolved}"
+            )
+
+        (
+            validated_files,
+            already_staged_deletions,
+            remapped_task_paths,
+            validation_errors,
+        ) = _prepare_qa_modified_files(
+            modified_files, workspace_root, src_resolved, dest_resolved
+        )
+        if validation_errors:
+            return (
+                "❌ Error: invalid modified_files (aborted before lane move): "
+                + "; ".join(validation_errors)
+            )
+
         dest.parent.mkdir(parents=True, exist_ok=True)

         # 2. Move task file to tasks/qa/ via git mv (fallback to shutil.move + git add)
@@ -1809,7 +2017,7 @@ def qa_transition(
             return f"❌ Error writing header update to {dest}: {e}"

         # 4. Stages modified_files + destination task file (explicit staging)
-        files_to_stage = list(modified_files) + [str(dest)]
+        files_to_stage = list(validated_files) + [str(dest)]
         try:
             subprocess.run(
                 ["git", "add", "--"] + files_to_stage,
@@ -1898,15 +2106,22 @@ def qa_transition(
         except Exception as e:
             return f"❌ Error validating header: {e}"

+        reported_files = list(validated_files) + list(already_staged_deletions)
         files_str = (
-            ", ".join(modified_files)
-            if modified_files
+            ", ".join(reported_files)
+            if reported_files
             else "(no code files — diff will be sentinel)"
         )
+        remap_note = (
+            f"\n   Remapped task path in modified_files → {expected_header}"
+            if remapped_task_paths
+            else ""
+        )
         return (
             f"✅ QA transition complete: {task_file_path} → {expected_header}\n"
             f"   Staged files: {files_str}\n"
             f"   Header synced and diff injected into {expected_header}"
+            f"{remap_note}"
         )

     except Exception as e:
diff --git a/tests/test_friction_sensor.py b/tests/test_friction_sensor.py
index eaaa423..da064c9 100644
--- a/tests/test_friction_sensor.py
+++ b/tests/test_friction_sensor.py
@@ -604,6 +604,304 @@ def test_qa_transition_records_rework_bounce_only_on_resubmission(tmp_path: Path
     assert "re-entered QA after prior submission" in stored


+def test_qa_transition_remaps_relative_pre_move_task_path_in_modified_files(
+    tmp_path: Path,
+) -> None:
+    """Passing tasks/in-progress/<task>.md in modified_files succeeds atomically."""
+    import subprocess
+
+    mod = _load_context_server()
+    _git_repo(tmp_path)
+    (tmp_path / "feature.py").write_text("x = 1\n", encoding="utf-8")
+    task = tmp_path / "tasks" / "in-progress" / "523-demo.md"
+    task.parent.mkdir(parents=True)
+    task.write_text(_task_body("523"), encoding="utf-8")
+    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
+    subprocess.run(["git", "commit", "-qm", "chore: seed"], cwd=tmp_path, check=True)
+
+    (tmp_path / "feature.py").write_text("x = 2\n", encoding="utf-8")
+    result = mod.qa_transition(
+        "tasks/in-progress/523-demo.md",
+        modified_files=["feature.py", "tasks/in-progress/523-demo.md"],
+        project_root=str(tmp_path),
+    )
+    assert "QA transition complete" in result, result
+    assert "Remapped task path" in result, result
+
+    qa_file = tmp_path / "tasks" / "qa" / "523-demo.md"
+    assert qa_file.exists()
+    assert not task.exists()
+    qa_text = qa_file.read_text(encoding="utf-8")
+    assert "**File:** `tasks/qa/523-demo.md`" in qa_text
+    assert "+x = 2" in qa_text
+    staged = subprocess.run(
+        ["git", "diff", "--cached", "--name-only"],
+        cwd=tmp_path,
+        capture_output=True,
+        text=True,
+        check=True,
+    ).stdout.splitlines()
+    assert "feature.py" in staged
+    assert "tasks/qa/523-demo.md" in staged
+
+
+def test_qa_transition_remaps_absolute_and_dot_prefixed_pre_move_task_paths(
+    tmp_path: Path,
+) -> None:
+    """Absolute and ./-prefixed pre-move task paths inside modified_files remap cleanly."""
+    import subprocess
+
+    mod = _load_context_server()
+    _git_repo(tmp_path)
+    (tmp_path / "app.py").write_text("v = 1\n", encoding="utf-8")
+    task = tmp_path / "tasks" / "in-progress" / "524-abs.md"
+    task.parent.mkdir(parents=True)
+    task.write_text(_task_body("524"), encoding="utf-8")
+    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
+    subprocess.run(["git", "commit", "-qm", "chore: seed"], cwd=tmp_path, check=True)
+
+    (tmp_path / "app.py").write_text("v = 2\n", encoding="utf-8")
+    result = mod.qa_transition(
+        str(task),
+        modified_files=[
+            "app.py",
+            str(task),
+            "./tasks/in-progress/524-abs.md",
+        ],
+        project_root=str(tmp_path),
+    )
+    assert "QA transition complete" in result, result
+    qa_file = tmp_path / "tasks" / "qa" / "524-abs.md"
+    assert qa_file.exists()
+    assert not task.exists()
+    assert "+v = 2" in qa_file.read_text(encoding="utf-8")
+
+
+def test_qa_transition_aborts_before_move_on_missing_modified_file(
+    tmp_path: Path,
+) -> None:
+    """A missing path in modified_files aborts BEFORE any git mv, leaving task untouched."""
+    import subprocess
+
+    mod = _load_context_server()
+    _git_repo(tmp_path)
+    (tmp_path / "feature.py").write_text("x = 1\n", encoding="utf-8")
+    task = tmp_path / "tasks" / "in-progress" / "525-missing.md"
+    task.parent.mkdir(parents=True)
+    original_body = _task_body("525")
+    task.write_text(original_body, encoding="utf-8")
+    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
+    subprocess.run(["git", "commit", "-qm", "chore: seed"], cwd=tmp_path, check=True)
+
+    (tmp_path / "feature.py").write_text("x = 2\n", encoding="utf-8")
+    result = mod.qa_transition(
+        "tasks/in-progress/525-missing.md",
+        modified_files=["feature.py", "does_not_exist.py"],
+        project_root=str(tmp_path),
+    )
+    assert "aborted before lane move" in result, result
+    assert "does_not_exist.py" in result, result
+    assert task.exists()
+    assert task.read_text(encoding="utf-8") == original_body
+    assert not (tmp_path / "tasks" / "qa" / "525-missing.md").exists()
+    staged = subprocess.run(
+        ["git", "diff", "--cached", "--name-only"],
+        cwd=tmp_path,
+        capture_output=True,
+        text=True,
+        check=True,
+    ).stdout.strip()
+    assert staged == "", staged
+
+
+def test_qa_transition_allows_deleted_tracked_file_in_modified_files(
+    tmp_path: Path,
+) -> None:
+    """A tracked file deleted from the worktree passes pre-validation and stages deletion."""
+    import subprocess
+
+    mod = _load_context_server()
+    _git_repo(tmp_path)
+    obsolete = tmp_path / "obsolete.py"
+    obsolete.write_text("legacy = True\n", encoding="utf-8")
+    task = tmp_path / "tasks" / "in-progress" / "526-delete.md"
+    task.parent.mkdir(parents=True)
+    task.write_text(_task_body("526"), encoding="utf-8")
+    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
+    subprocess.run(["git", "commit", "-qm", "chore: seed"], cwd=tmp_path, check=True)
+
+    obsolete.unlink()
+    result = mod.qa_transition(
+        "tasks/in-progress/526-delete.md",
+        modified_files=["obsolete.py"],
+        project_root=str(tmp_path),
+    )
+    assert "QA transition complete" in result, result
+    qa_file = tmp_path / "tasks" / "qa" / "526-delete.md"
+    assert qa_file.exists()
+    assert "-legacy = True" in qa_file.read_text(encoding="utf-8")
+
+
+def test_qa_transition_aborts_before_move_on_workspace_escape_or_flag_path(
+    tmp_path: Path,
+) -> None:
+    """Workspace-escaping and flag-like entries in modified_files abort BEFORE git mv."""
+    import subprocess
+
+    mod = _load_context_server()
+    _git_repo(tmp_path)
+    task = tmp_path / "tasks" / "in-progress" / "527-guard.md"
+    task.parent.mkdir(parents=True)
+    task.write_text(_task_body("527"), encoding="utf-8")
+    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
+    subprocess.run(["git", "commit", "-qm", "chore: seed"], cwd=tmp_path, check=True)
+
+    escaped = mod.qa_transition(
+        "tasks/in-progress/527-guard.md",
+        modified_files=["../outside.py"],
+        project_root=str(tmp_path),
+    )
+    assert "aborted before lane move" in escaped, escaped
+    assert "escapes workspace" in escaped, escaped
+    assert task.exists()
+    assert not (tmp_path / "tasks" / "qa" / "527-guard.md").exists()
+
+    flagged = mod.qa_transition(
+        "tasks/in-progress/527-guard.md",
+        modified_files=["--all"],
+        project_root=str(tmp_path),
+    )
+    assert "aborted before lane move" in flagged, flagged
+    assert "flag-like" in flagged, flagged
+    assert task.exists()
+    assert not (tmp_path / "tasks" / "qa" / "527-guard.md").exists()
+
+
+def test_qa_transition_never_remaps_unrelated_missing_task_path(
+    tmp_path: Path,
+) -> None:
+    """Another missing task path in modified_files is never remapped and aborts before move."""
+    import subprocess
+
+    mod = _load_context_server()
+    _git_repo(tmp_path)
+    task = tmp_path / "tasks" / "in-progress" / "528-active.md"
+    task.parent.mkdir(parents=True)
+    task.write_text(_task_body("528"), encoding="utf-8")
+    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
+    subprocess.run(["git", "commit", "-qm", "chore: seed"], cwd=tmp_path, check=True)
+
+    result = mod.qa_transition(
+        "tasks/in-progress/528-active.md",
+        modified_files=["tasks/in-progress/999-other.md"],
+        project_root=str(tmp_path),
+    )
+    assert "aborted before lane move" in result, result
+    assert "999-other.md" in result, result
+    assert task.exists()
+    assert not (tmp_path / "tasks" / "qa" / "528-active.md").exists()
+
+
+def test_qa_transition_allows_already_staged_deletion_without_git_add_crash(
+    tmp_path: Path,
+) -> None:
+    """An already-staged deletion (git rm) passes pre-validation without crashing git add."""
+    import subprocess
+
+    mod = _load_context_server()
+    _git_repo(tmp_path)
+    (tmp_path / "feature.py").write_text("x = 1\n", encoding="utf-8")
+    obsolete = tmp_path / "obsolete.py"
+    obsolete.write_text("legacy = True\n", encoding="utf-8")
+    task = tmp_path / "tasks" / "in-progress" / "529-staged-del.md"
+    task.parent.mkdir(parents=True)
+    task.write_text(_task_body("529"), encoding="utf-8")
+    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
+    subprocess.run(["git", "commit", "-qm", "chore: seed"], cwd=tmp_path, check=True)
+
+    # Remove from both worktree and index so the path exists only in HEAD vs index diff.
+    subprocess.run(["git", "rm", "-q", "obsolete.py"], cwd=tmp_path, check=True)
+    (tmp_path / "feature.py").write_text("x = 2\n", encoding="utf-8")
+
+    result = mod.qa_transition(
+        "tasks/in-progress/529-staged-del.md",
+        modified_files=["feature.py", "obsolete.py"],
+        project_root=str(tmp_path),
+    )
+    assert "QA transition complete" in result, result
+    assert "obsolete.py" in result, result
+    qa_file = tmp_path / "tasks" / "qa" / "529-staged-del.md"
+    assert qa_file.exists()
+    assert not task.exists()
+    qa_text = qa_file.read_text(encoding="utf-8")
+    assert "+x = 2" in qa_text
+    assert "-legacy = True" in qa_text
+
+
+def test_qa_transition_aborts_before_move_on_untracked_gitignored_file(
+    tmp_path: Path,
+) -> None:
+    """An untracked gitignored file in modified_files aborts BEFORE git mv."""
+    import subprocess
+
+    mod = _load_context_server()
+    _git_repo(tmp_path)
+    (tmp_path / ".gitignore").write_text("ignored.log\n", encoding="utf-8")
+    task = tmp_path / "tasks" / "in-progress" / "530-ignored.md"
+    task.parent.mkdir(parents=True)
+    original_body = _task_body("530")
+    task.write_text(original_body, encoding="utf-8")
+    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
+    subprocess.run(["git", "commit", "-qm", "chore: seed"], cwd=tmp_path, check=True)
+
+    (tmp_path / "ignored.log").write_text("noise\n", encoding="utf-8")
+    result = mod.qa_transition(
+        "tasks/in-progress/530-ignored.md",
+        modified_files=["ignored.log"],
+        project_root=str(tmp_path),
+    )
+    assert "aborted before lane move" in result, result
+    assert "ignored by .gitignore" in result, result
+    assert task.exists()
+    assert task.read_text(encoding="utf-8") == original_body
+    assert not (tmp_path / "tasks" / "qa" / "530-ignored.md").exists()
+    staged = subprocess.run(
+        ["git", "diff", "--cached", "--name-only"],
+        cwd=tmp_path,
+        capture_output=True,
+        text=True,
+        check=True,
+    ).stdout.strip()
+    assert staged == "", staged
+
+
+def test_qa_transition_reports_invalid_task_file_before_move_on_missing_markers(
+    tmp_path: Path,
+) -> None:
+    """Missing task markers abort before lane move with invalid task file wording."""
+    import subprocess
+
+    mod = _load_context_server()
+    _git_repo(tmp_path)
+    task = tmp_path / "tasks" / "in-progress" / "531-malformed.md"
+    task.parent.mkdir(parents=True)
+    bad_body = "# Task 531: Bad\n\nNo File header or diff markers.\n"
+    task.write_text(bad_body, encoding="utf-8")
+    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
+    subprocess.run(["git", "commit", "-qm", "chore: seed"], cwd=tmp_path, check=True)
+
+    result = mod.qa_transition(
+        "tasks/in-progress/531-malformed.md",
+        modified_files=[],
+        project_root=str(tmp_path),
+    )
+    assert "invalid task file (aborted before lane move)" in result, result
+    assert "invalid modified_files" not in result, result
+    assert task.exists()
+    assert task.read_text(encoding="utf-8") == bad_body
+    assert not (tmp_path / "tasks" / "qa" / "531-malformed.md").exists()
+
+
 def test_commit_and_clean_task_scans_pre_diff_friction_and_fails_soft(
     tmp_path: Path,
 ) -> None:
```
<!-- END_GIT_DIFF -->

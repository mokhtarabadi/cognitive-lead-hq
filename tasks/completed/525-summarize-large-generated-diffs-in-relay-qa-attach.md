# Task 525: Summarize large generated diffs in relay QA attach

**File:** `tasks/qa/525-summarize-large-generated-diffs-in-relay-qa-attach.md`
**Source:** manager
**Type:** refactor
**Status:** in-progress
**Submitted:** 2026-12-28T06:54:24Z
**Started:** 2026-12-28T06:51:59Z
**Estimate:** 1.0h

## Goal

Update `mcp-brain-bridge/server.py` `build_diff_attach` and `_failsafe_qa_attach` to auto-summarize lockfiles (`uv.lock`), generated `harnesses/` copies, and rename-only (`R098`/`R099`) `tasks/archive/` moves as compact `--name-status` / `--stat` summaries while keeping hand-authored code, doc, and test hunks verbatim, preventing 400k relay truncation on large tasks.

## Manager's Notes

Evidence citations: Tasks `518`, `519`, and `520` compact QA pack workarounds.

Large release tasks attached full raw diffs for `uv.lock`, generated harness files, and archive renames. Those payloads approached the 400k relay cap and forced compact QA packs. Summaries must not drop hand-authored hunks.

## Local TODOs

- [x] Inspect `build_diff_attach` and `_failsafe_qa_attach` in `mcp-brain-bridge/server.py`
- [x] Add RED-first tests for lockfile, generated harness, and rename-only archive diffs
- [x] Summarize those generated or rename-only paths as `--name-status` / `--stat` lines
- [x] Keep hand-authored code, doc, and test hunks verbatim
- [x] Run the brain-bridge diff-attach regression suite and record evidence

## Acceptance Criteria

- [x] RED-first tests prove large lockfile, harness, and archive diffs stay well below the 400k cap
- [x] `uv.lock`, generated `harnesses/` copies, and rename-only `tasks/archive/` moves attach as compact summaries
- [x] Hand-authored code, doc, and test hunks remain verbatim
- [x] Existing QA and review diff-attach tests show zero regressions

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_diff_attach.py
- **Expected result:** RED first, then GREEN with summarized generated diffs and intact hand-authored hunks
- **Actual result:** RED filter failed 4 tests before `server.py` changed. After the summarizer landed, the same filter passed 4, the backlog diff-attach suite passed 23, and the post-doc bridge plus prompt-sync suite passed 214.
- **Exit code:** RED `1`, then GREEN and regression `0`
- RED command: `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q tests/test_brain_diff_attach.py tests/test_brain_relay_v2.py -k "summarize_generated_diff or well_below_400k or relay_compose_summarizes_large_generated_diff"` exited 1 with `4 failed, 44 deselected`. Raw diagnostic rerun exited 1 for the same 4 failures: missing summary header, raw large attach length 200489, `summarize_generated_diff` absent, and relay prompt truncated near the 400k cap.
- Syntax command: `python3 -m py_compile mcp-brain-bridge/server.py tests/test_brain_diff_attach.py tests/test_brain_relay_v2.py` exited 0.
- GREEN command: same RED filter after implementation exited 0 with `4 passed, 44 deselected in 2.34s`.
- Backlog command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_diff_attach.py` exited 0 with `23 passed in 1.94s`.
- Relay plus attach command: `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q tests/test_brain_diff_attach.py tests/test_brain_relay_v2.py` exited 0 with `48 passed, 2 warnings in 8.75s`.
- Full suite command: `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q tests/test_brain_diff_attach.py tests/test_brain_relay_v2.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_preflight.py tests/test_raw_output_recovery.py tests/test_prompt_sync.py` exited 0 with `214 passed, 2 warnings in 22.50s`.
- Stack-skill skip: repo root `/home/mohammad/cognitive-lead-hq`, marker scan list `mcp-brain-bridge/pyproject.toml`, matched stack skills list empty, reason phrase `FastMCP Python bridge service has no matching stack skill`.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Over-summarizing could hide a hand-authored hunk, or under-summarizing could still truncate the relay payload.
- **Rollback plan:** Revert the diff-attach summarizer and the new bridge tests.

---

## Execution Log & Reasoning

- Claimed the backlog item with planner `claim_next`. Status became `in-progress` and Started was stamped `2026-12-28T06:51:59Z`. The File header stayed on the backlog path, so only that header was corrected to the in-progress path.
- Assumption A1: live Relay attach uses `_diff_candidate`, while direct QA attach and `_failsafe_qa_attach` use `build_diff_attach`. Both call sites now run `summarize_generated_diff` after extraction and before cap or fence handling.
- Assumption A2: the on-disk Factual Git Diff stays verbatim. Summaries exist only on the Brain attach path, and each summarized section carries a 16-hex raw SHA-256 so an equal-delta lockfile edit still changes `diff_hash`.
- RED tests were appended before production edits and failed for missing summarization. The parser summarizes lockfile basenames, paths entirely under `harnesses/`, and `R098`-`R100` renames into `tasks/archive/`. Hand-authored hunks, direct archive edits, low-similarity renames, and moves out of `harnesses/` stay verbatim.
- `BRAIN_DIFF_SUMMARIZE_GENERATED=0` restores the raw attach. README, ADR-026, and the Unreleased Changed changelog entry record the attach contract.
- No service restart, no `.opencode/cognitive-mode.json` edit, and no unrelated backlog file change.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 6adcda9..c068b6e 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,7 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Changed

+- Summarized large generated diffs on Brain QA and Relay attach in `mcp-brain-bridge`: lockfiles, generated `harnesses/` copies, and `R098`-`R100` `tasks/archive/` renames now attach as compact `--name-status` / `--stat` lines with 16-hex raw section digests, while hand-authored code, doc, and test hunks stay verbatim and the on-disk Factual Git Diff is unchanged. `BRAIN_DIFF_SUMMARIZE_GENERATED=0` restores the raw attach (Task 525).
 - Deduplicated unchanged QA-to-review relay payloads in `mcp-brain-bridge`: after `QA_PASSED` in the same Brain session, a Code Reviewer turn sends compact hash-match references for an unchanged diff, task file, and `context_paths`, while the real 32-hex `diff_hash` still reaches `/relay/ack`. Full re-attach happens on a diff or file edit, session or ACP switch, compaction or usage drop, prior truncation, rejected QA, corrupt state, or `force_attach` / `BRAIN_RELAY_FORCE_ATTACH` (Task 528).

 ### Fixed
diff --git a/mcp-brain-bridge/DECISIONS.md b/mcp-brain-bridge/DECISIONS.md
index 7813d51..5cfb78e 100644
--- a/mcp-brain-bridge/DECISIONS.md
+++ b/mcp-brain-bridge/DECISIONS.md
@@ -1,5 +1,14 @@
 # Architectural Decisions: mcp-brain-bridge

+## [2026-12-28] ADR-026: Pure generated-diff summarization on Brain QA and Relay attach
+
+- **Context:** Large release diffs attached full lockfile, generated `harnesses/` copies, and archive-rename hunks to QA and review turns. Those payloads approached the 400k relay cap and truncated hand-authored hunks that the Brain still had to judge.
+- **Decision:** Add a pure stdlib `summarize_generated_diff` parser in `server.py` and call it from `build_diff_attach` and `_diff_candidate` before cap and fence guards. Summarize only lockfile basenames, paths entirely under `harnesses/`, and `R098`-`R100` renames into `tasks/archive/`. Keep every other hunk verbatim. Embed a 16-hex SHA-256 of each summarized raw section so `diff_hash` and QA-to-review dedup stay sensitive to a one-character generated edit. Leave the on-disk Factual Git Diff unchanged. Honor `BRAIN_DIFF_SUMMARIZE_GENERATED=0` as a raw-attach opt-out.
+- **Consequences:** Generated bloat no longer crowds hand-authored hunks out of the 400k attach. A changed summarized section still changes the relay hash. Direct archive edits, low-similarity renames, and moves out of `harnesses/` stay verbatim.
+- **Rollback:** Remove the summarizer helpers and the two call sites, and restore the previous verbatim attach path.
+
+<!-- provenance: tasks/in-progress/525-summarize-large-generated-diffs-in-relay-qa-attach.md -->
+
 ## [2026-12-28] ADR-025: Hash-gated QA-to-Review relay payload deduplication

 - **Context:** Chaining `QA_PASSED` into a Code Reviewer turn in the same Brain ACP Chat session re-uploaded the same staged diff, task file, and `context_paths`, even when nothing had changed.
diff --git a/mcp-brain-bridge/README.md b/mcp-brain-bridge/README.md
index 0578faf..2f1cfdf 100644
--- a/mcp-brain-bridge/README.md
+++ b/mcp-brain-bridge/README.md
@@ -44,6 +44,7 @@ Retired with the automatic provider path: `jev_adapter.py`, `jev_live.py`, `loop
 - `relay["hands_action"]` is `execute_handoff` when executable XML is returned, `idle_wait_for_brain_chat` when `gate_required` is true, and `idle` otherwise. Human-gate, paused, and export-refusal outputs end with an instruction to stop, go idle, and not invoke the shell question tool. Human-gate text keeps the raw Brain reply and does not add withheld-XML wording.
 - Follow-up turns that echo `Handoff-ID: <handoff_id>` on the raw caller prompt post `/relay/ack` before `/prompt`. The ack carries the staged 32-hex `diff_hash` when `include_diff` produced a non-empty diff. A spin or pause ack returns `RELAY_PAUSED` and never submits the prompt. Ack `404` and transport errors stay fail-soft in `ack_warning`, with the Bearer token redacted.
 - After a completed `QA_PASSED` turn, a Code Reviewer turn in the same Brain session may send compact hash-match references instead of re-uploading an unchanged diff, task file, and `context_paths`. The real 32-hex `diff_hash` is still computed from the full diff and still posted on `/relay/ack`. Hash-only reuse state lives at `tasks/.sessions/relay-payload-state.json` with mode `0600`, symlink refusal, and no raw diff or file bodies. The full payload is re-attached when the diff or an attached file changes, the Brain `session_id` or `acp_session_id` switches, a compaction marker or usage drop appears, the prior diff was truncated, the prior turn was not `QA_PASSED`, or `force_attach=True` / `BRAIN_RELAY_FORCE_ATTACH` is set. Corrupt or unreadable state falls back to a full upload and never fails the turn.
+- `summarize_generated_diff` shortens Brain attach payloads in `build_diff_attach`, `_failsafe_qa_attach`, and `_diff_candidate`. Lockfiles (`uv.lock`, `package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`), generated `harnesses/` copies, and `R098`-`R100` `tasks/archive/` renames attach as compact `--name-status` / `--stat` lines with 16-hex raw section digests. Hand-authored code, doc, and test hunks stay verbatim. `BRAIN_DIFF_SUMMARIZE_GENERATED=0` disables summarization. The raw Factual Git Diff on disk is unchanged.
 - Passive relay friction is fail-soft. Ack warnings, relay pauses, relay timeouts, and paused export turns append one JSONL record to `tasks/.sessions/friction-sensors.jsonl` with mode `0600`, symlink refusal, and token redaction. A sensor write never fails a relay turn. The helper stays stdlib-only and does not import `mcp-context-server`.
 - Post-deploy cutover: copy the updated bridge into the `mcp-brain.service` install, mint the `0600` token against the live brain-viewer database, and restart only when the Manager orders that cutover. This slice does not restart the unit.

diff --git a/mcp-brain-bridge/server.py b/mcp-brain-bridge/server.py
index 5937fcc..6763fe4 100644
--- a/mcp-brain-bridge/server.py
+++ b/mcp-brain-bridge/server.py
@@ -1021,19 +1021,296 @@ def extract_task_diff(text: str) -> str:
     return "\n".join(bodies)


+_GENERATED_LOCKFILE_NAMES = frozenset(
+    {"uv.lock", "package-lock.json", "pnpm-lock.yaml", "yarn.lock"}
+)
+_ARCHIVE_RENAME_MIN_SIMILARITY = 98
+_DIFF_OPEN_FENCE_RE = re.compile(r"^(`{3,})(?:diff)?\s*$")
+_DIFF_CLOSE_FENCE_RE = re.compile(r"^(`{3,})\s*$")
+_SIMILARITY_INDEX_RE = re.compile(r"^similarity index (\d+)%\s*$")
+
+
+def _diff_summarize_enabled() -> bool:
+    """Return True unless BRAIN_DIFF_SUMMARIZE_GENERATED explicitly disables summarization.
+
+    Allows an operator to request raw unsummarized lockfile/harness/archive hunks
+    without changing code or tool signatures.
+    """
+    raw = os.environ.get("BRAIN_DIFF_SUMMARIZE_GENERATED")
+    if raw is None or not raw.strip():
+        return True
+    return raw.strip().lower() not in {"0", "false", "no", "off"}
+
+
+def _unwrap_diff_fence(text: str) -> tuple[str, str, str]:
+    """Detach one outer `````diff ... ````` wrapper written by stage_and_inject_diff.
+
+    Returns ``(prefix, inner, suffix)`` with ``prefix + inner + suffix == text``.
+    Leaves multi-block or non-outer fences untouched so embedded diff text is safe.
+    """
+    lines = text.splitlines(keepends=True)
+    first_idx = next((i for i, ln in enumerate(lines) if ln.strip()), None)
+    last_idx = next((i for i in range(len(lines) - 1, -1, -1) if lines[i].strip()), None)
+    if first_idx is None or last_idx is None or first_idx >= last_idx:
+        return "", text, ""
+    m_open = _DIFF_OPEN_FENCE_RE.match(lines[first_idx].rstrip("\r\n"))
+    m_close = _DIFF_CLOSE_FENCE_RE.match(lines[last_idx].rstrip("\r\n"))
+    if not m_open or not m_close or len(m_close.group(1)) < len(m_open.group(1)):
+        return "", text, ""
+    # Refuse to unwrap when an interior column-0 closing fence exists (multiple blocks).
+    for mid in lines[first_idx + 1 : last_idx]:
+        if _DIFF_CLOSE_FENCE_RE.match(mid.rstrip("\r\n")):
+            return "", text, ""
+    prefix = "".join(lines[: first_idx + 1])
+    inner = "".join(lines[first_idx + 1 : last_idx])
+    suffix = "".join(lines[last_idx:])
+    return prefix, inner, suffix
+
+
+def _unquote_git_path(raw: str) -> str:
+    """Unwrap optional git C-style surrounding quotes without raising."""
+    cleaned = raw.strip().rstrip("\t")
+    if len(cleaned) >= 2 and cleaned[0] == '"' and cleaned[-1] == '"':
+        cleaned = cleaned[1:-1].replace('\\"', '"').replace("\\\\", "\\")
+    return cleaned
+
+
+def _strip_git_ab_prefix(raw: str, side: str) -> Optional[str]:
+    """Normalize one git diff path header, returning None for /dev/null."""
+    cleaned = _unquote_git_path(raw)
+    if not cleaned or cleaned == "/dev/null":
+        return None
+    prefix = f"{side}/"
+    if cleaned.startswith(prefix):
+        cleaned = cleaned[len(prefix) :]
+    return cleaned or None
+
+
+def _parse_diff_git_header_paths(header_line: str) -> tuple[Optional[str], Optional[str]]:
+    """Extract (old_path, new_path) from a column-0 ``diff --git`` header line."""
+    rest = header_line[len("diff --git ") :].rstrip("\r\n")
+    # Handle quoted git paths first (e.g. '"a/foo bar" "b/foo bar"').
+    if rest.startswith('"'):
+        parts = re.findall(r'"(?:\\.|[^"\\])*"', rest)
+        if len(parts) >= 2:
+            return (
+                _strip_git_ab_prefix(parts[0], "a"),
+                _strip_git_ab_prefix(parts[1], "b"),
+            )
+    # Standard unquoted form: a/<old> b/<new>.
+    marker = " b/"
+    idx = rest.rfind(marker)
+    if idx > 0 and rest.startswith("a/"):
+        old_raw = rest[:idx]
+        new_raw = rest[idx + 1 :]
+        return (
+            _strip_git_ab_prefix(old_raw, "a"),
+            _strip_git_ab_prefix(new_raw, "b"),
+        )
+    tokens = rest.split()
+    if len(tokens) >= 2:
+        return (
+            _strip_git_ab_prefix(tokens[0], "a"),
+            _strip_git_ab_prefix(tokens[1], "b"),
+        )
+    return None, None
+
+
+def _split_git_diff_sections(text: str) -> tuple[str, list[str]]:
+    """Split unified diff text on column-0 ``diff --git `` lines only.
+
+    Hunk body lines always carry a ``+``, ``-``, or leading space prefix, so
+    embedded ``diff --git`` text inside source or test files never triggers a split.
+    """
+    lines = text.splitlines(keepends=True)
+    preamble_lines: list[str] = []
+    sections: list[list[str]] = []
+    current: Optional[list[str]] = None
+    for line in lines:
+        if line.startswith("diff --git "):
+            if current is not None:
+                sections.append(current)
+            current = [line]
+        elif current is None:
+            preamble_lines.append(line)
+        else:
+            current.append(line)
+    if current is not None:
+        sections.append(current)
+    return "".join(preamble_lines), ["".join(sec) for sec in sections]
+
+
+def _parse_git_diff_section(section: str) -> dict[str, Any]:
+    """Parse headers, status, line counts, and raw 16-hex SHA-256 for one file section."""
+    lines = section.splitlines()
+    old_path, new_path = (
+        _parse_diff_git_header_paths(lines[0]) if lines else (None, None)
+    )
+    rename_from: Optional[str] = None
+    rename_to: Optional[str] = None
+    similarity: Optional[int] = None
+    is_new = False
+    is_deleted = False
+    is_binary = False
+    added = 0
+    removed = 0
+    in_hunk = False
+
+    for line in lines[1:]:
+        if not in_hunk:
+            if line.startswith("@@ "):
+                in_hunk = True
+                continue
+            if line.startswith("new file mode "):
+                is_new = True
+            elif line.startswith("deleted file mode "):
+                is_deleted = True
+            elif line.startswith("rename from "):
+                rename_from = _unquote_git_path(line[len("rename from ") :])
+            elif line.startswith("rename to "):
+                rename_to = _unquote_git_path(line[len("rename to ") :])
+            elif line.startswith("Binary files ") or line == "GIT binary patch":
+                is_binary = True
+            elif line.startswith("--- "):
+                old_path = _strip_git_ab_prefix(line[4:], "a")
+            elif line.startswith("+++ "):
+                new_path = _strip_git_ab_prefix(line[4:], "b")
+            else:
+                m_sim = _SIMILARITY_INDEX_RE.match(line)
+                if m_sim:
+                    similarity = int(m_sim.group(1))
+        else:
+            # Count only real hunk additions and removals; ignore hunk markers and no-newline notes.
+            if line.startswith("@@ "):
+                continue
+            if line.startswith("+"):
+                added += 1
+            elif line.startswith("-"):
+                removed += 1
+
+    is_rename = bool(rename_from and rename_to)
+    if is_rename:
+        old_path = rename_from
+        new_path = rename_to
+    if is_rename and similarity is not None:
+        status = f"R{similarity:03d}"
+    elif is_new or old_path is None:
+        status = "A"
+    elif is_deleted or new_path is None:
+        status = "D"
+    else:
+        status = "M"
+
+    return {
+        "old_path": old_path,
+        "new_path": new_path,
+        "is_rename": is_rename,
+        "similarity": similarity,
+        "is_binary": is_binary,
+        "status": status,
+        "added": added,
+        "removed": removed,
+        "sha256": hashlib.sha256(section.encode("utf-8")).hexdigest()[:16],
+    }
+
+
+def _classify_generated_section(info: dict[str, Any]) -> Optional[str]:
+    """Return a summary category only for approved generated or rename-only archive paths.
+
+    Fail-closed: hand-authored code, docs, tests, direct edits under tasks/archive/,
+    low-similarity (<98%) renames, and moves out of harnesses/ always return None.
+    """
+    old_path = info.get("old_path")
+    new_path = info.get("new_path")
+    active_paths = [p for p in (old_path, new_path) if isinstance(p, str) and p]
+    if not active_paths:
+        return None
+    if any(".." in PurePosixPath(p).parts for p in active_paths):
+        return None
+    if all(PurePosixPath(p).name in _GENERATED_LOCKFILE_NAMES for p in active_paths):
+        return "lockfile"
+    if all(p.startswith("harnesses/") for p in active_paths):
+        return "generated-harness"
+    if (
+        info.get("is_rename")
+        and isinstance(new_path, str)
+        and new_path.startswith("tasks/archive/")
+        and isinstance(info.get("similarity"), int)
+        and info["similarity"] >= _ARCHIVE_RENAME_MIN_SIMILARITY
+    ):
+        return "archive-rename"
+    return None
+
+
+def summarize_generated_diff(diff: str) -> str:
+    """Summarize lockfiles, generated harnesses/ copies, and R098-R100 archive renames.
+
+    Pure stdlib helper: operates directly on extracted Factual Git Diff text with
+    zero subprocess calls. Keeps all hand-authored code, doc, and test hunks
+    verbatim. Embeds a 16-hex SHA-256 of each summarized section so any edit
+    changes relay diff_hash and prevents false spin-pauses or false dedup.
+    Returns ``diff`` byte-for-byte unchanged when no generated section matches
+    or when ``BRAIN_DIFF_SUMMARIZE_GENERATED`` disables summarization.
+    """
+    if not diff or not _diff_summarize_enabled():
+        return diff
+    fence_prefix, inner, fence_suffix = _unwrap_diff_fence(diff)
+    preamble, sections = _split_git_diff_sections(inner)
+    if not sections:
+        return diff
+
+    summary_lines: list[str] = []
+    summarized_raw_chars = 0
+    verbatim_sections: list[str] = []
+
+    for section in sections:
+        info = _parse_git_diff_section(section)
+        category = _classify_generated_section(info)
+        if category is None:
+            verbatim_sections.append(section)
+            continue
+        summarized_raw_chars += len(section)
+        if info["is_rename"]:
+            path_display = f"{info['old_path']} -> {info['new_path']}"
+        else:
+            path_display = str(info["new_path"] or info["old_path"] or "unknown")
+        stat_part = "binary" if info["is_binary"] else f"+{info['added']}/-{info['removed']} lines"
+        summary_lines.append(
+            f"{info['status']}\t{path_display} | {stat_part} | sha256={info['sha256']} | {category}"
+        )
+
+    if not summary_lines:
+        return diff
+
+    summary_body = "\n".join(summary_lines)
+    header = (
+        f"[generated-diff-summary: {len(summary_lines)} file(s) summarized "
+        f"({summarized_raw_chars} -> {len(summary_body)} chars); "
+        "hand-authored hunks below remain verbatim; full raw hunks stay on disk in the task file]\n"
+    )
+    summary_block = header + summary_body + "\n"
+    if verbatim_sections:
+        assembled = preamble + summary_block + "\n" + "".join(verbatim_sections)
+    else:
+        assembled = preamble + summary_block
+    return fence_prefix + assembled + fence_suffix
+
+
 def build_diff_attach(task_id: str, project_root: Optional[str] = None) -> str:
     """Assemble the labeled changed-hunks block.

-    Contains the task file's Factual Git Diff content verbatim so QA and
-    reviewer turns judge the actual changes, never a summary. Content
-    caps at _TASK_DIFF_CAP chars with a truncation note that orders
-    UNVERIFIABLE-not-REJECTED for unseen scope (the Brain has no file
-    tools, so the note addresses pulls to the Hands, never to the Brain). When the hunks
-    cannot attach, an inline UNAVAILABLE/EMPTY note is returned INSTEAD
-    of "" — stderr is invisible to the model, so a silent "" made the
-    Brain reject blind ("no diff present, cannot judge"); the inline
-    note tells it WHY (unresolvable file vs empty diff block) and the
-    remedy (pass project_root, or paste hunks inline). Never raises.
+    Hand-authored hunks stay verbatim. Lockfiles, generated ``harnesses/``
+    copies, and ``R098``-``R100`` ``tasks/archive/`` renames attach as
+    compact ``--name-status`` / ``--stat`` summaries with raw section
+    digests. Content caps at _TASK_DIFF_CAP chars with a truncation note
+    that orders UNVERIFIABLE-not-REJECTED for unseen scope (the Brain has
+    no file tools, so the note addresses pulls to the Hands, never to the
+    Brain). When the hunks cannot attach, an inline UNAVAILABLE/EMPTY note
+    is returned INSTEAD of "" — stderr is invisible to the model, so a
+    silent "" made the Brain reject blind ("no diff present, cannot
+    judge"); the inline note tells it WHY (unresolvable file vs empty
+    diff block) and the remedy (pass project_root, or paste hunks inline).
+    Never raises.
     """
     try:
         tid = task_id.strip() if isinstance(task_id, str) else "task"
@@ -1066,6 +1343,9 @@ def build_diff_attach(task_id: str, project_root: Optional[str] = None) -> str:
                 f"(stage_and_inject_diff), then re-run this turn. "
                 f"Do NOT reject blind on missing hunks."
             )
+        # Summarize lockfiles, generated harnesses/ copies, and R098-R100 archive renames
+        # before cap enforcement so generated bloat never truncates hand-authored hunks.
+        diff = summarize_generated_diff(diff)
         try:
             rel = path.resolve().relative_to(_workspace_root().resolve()).as_posix()
         except (OSError, ValueError):
@@ -1674,6 +1954,9 @@ def _diff_candidate(task_id: object, project_root: Optional[str] = None) -> dict
                 "text": "",
                 "inline": True,
             }
+        # Apply the same generated-diff summarization on the live Relay v2 candidate path
+        # so compose_relay_prompt stays well under the 400k prompt cap.
+        diff = summarize_generated_diff(diff)
         try:
             rel = path.resolve().relative_to(_workspace_root().resolve()).as_posix()
         except (OSError, ValueError):
diff --git a/tests/test_brain_diff_attach.py b/tests/test_brain_diff_attach.py
index 184635c..1f209c8 100644
--- a/tests/test_brain_diff_attach.py
+++ b/tests/test_brain_diff_attach.py
@@ -248,3 +248,220 @@ def test_build_diff_attach_empty_diff_says_so(monkeypatch, tmp_path, capsys):
     out = bridge.build_diff_attach("99")
     assert "EMPTY" in out  # inline note for the model, not ""
     assert "no Factual Git Diff block" in capsys.readouterr().err
+
+
+def _git_section(
+    path: str,
+    *,
+    added_lines: list[str] | None = None,
+    removed_lines: list[str] | None = None,
+    new_file: bool = False,
+    deleted_file: bool = False,
+    binary: bool = False,
+) -> str:
+    """Build one synthetic unified git diff section for attach tests."""
+    lines = [f"diff --git a/{path} b/{path}"]
+    if new_file:
+        lines.append("new file mode 100644")
+    if deleted_file:
+        lines.append("deleted file mode 100644")
+    lines.append("index 1111111..2222222 100644")
+    if binary:
+        lines.append(f"Binary files /dev/null and b/{path} differ")
+        return "\n".join(lines) + "\n"
+    lines.append("--- /dev/null" if new_file else f"--- a/{path}")
+    lines.append("+++ /dev/null" if deleted_file else f"+++ b/{path}")
+    lines.append("@@ -1,1 +1,1 @@")
+    for line in removed_lines or []:
+        lines.append(f"-{line}")
+    for line in added_lines or []:
+        lines.append(f"+{line}")
+    return "\n".join(lines) + "\n"
+
+
+def _git_rename_section(
+    old_path: str,
+    new_path: str,
+    *,
+    similarity: int,
+    added_lines: list[str] | None = None,
+    removed_lines: list[str] | None = None,
+) -> str:
+    """Build one synthetic git rename section with explicit similarity index."""
+    lines = [
+        f"diff --git a/{old_path} b/{new_path}",
+        f"similarity index {similarity}%",
+        f"rename from {old_path}",
+        f"rename to {new_path}",
+    ]
+    if added_lines or removed_lines:
+        lines.extend(
+            [
+                "index 1111111..2222222 100644",
+                f"--- a/{old_path}",
+                f"+++ b/{new_path}",
+                "@@ -1,1 +1,1 @@",
+            ]
+        )
+        for line in removed_lines or []:
+            lines.append(f"-{line}")
+        for line in added_lines or []:
+            lines.append(f"+{line}")
+    return "\n".join(lines) + "\n"
+
+
+def test_summarize_generated_diff_summarizes_lockfile_harness_and_archive_renames_keeping_code_verbatim(
+    monkeypatch, tmp_path
+):
+    """Lockfiles, harnesses/ copies, and R098-R100 archive renames summarize while code/docs/tests stay verbatim."""
+    raw_diff = (
+        _git_section(
+            "mcp-brain-bridge/uv.lock",
+            added_lines=[f'package = "dep-{i}"' for i in range(40)],
+            removed_lines=[f'package = "old-{i}"' for i in range(10)],
+        )
+        + _git_section(
+            "harnesses/codex/skills/code-search/SKILL.md",
+            added_lines=[f"generated harness line {i}" for i in range(30)],
+            new_file=True,
+        )
+        + _git_rename_section(
+            "tasks/completed/510-old.md",
+            "tasks/archive/510-old.md",
+            similarity=98,
+            added_lines=["**File:** `tasks/archive/510-old.md`"],
+            removed_lines=["**File:** `tasks/completed/510-old.md`"],
+        )
+        + _git_rename_section(
+            "tasks/completed/511-exact.md",
+            "tasks/archive/511-exact.md",
+            similarity=100,
+        )
+        + _git_section(
+            "mcp-brain-bridge/server.py",
+            added_lines=["HAND_AUTHORED_CODE_SENTINEL = True"],
+        )
+        + _git_section(
+            "docs/architecture.md",
+            added_lines=["HAND_AUTHORED_DOC_SENTINEL"],
+        )
+        + _git_section(
+            "tests/test_sample.py",
+            added_lines=["assert HAND_AUTHORED_TEST_SENTINEL"],
+        )
+    )
+    target = tmp_path / "525-sample.md"
+    target.write_text(_injected_task_text(raw_diff), encoding="utf-8")
+    monkeypatch.setattr(bridge, "_resolve_task_file", lambda tid, project_root=None: target)
+    monkeypatch.setattr(bridge, "_workspace_root", lambda: tmp_path)
+
+    attached = bridge.build_diff_attach("525")
+    failsafe = bridge._failsafe_qa_attach("[QA Engineer], adversarial testing", "525")
+    cand = bridge._diff_candidate("525")
+
+    for surface in (attached, failsafe, cand["text"]):
+        assert "[generated-diff-summary: 4 file(s) summarized" in surface
+        assert "M\tmcp-brain-bridge/uv.lock | +40/-10 lines | sha256=" in surface
+        assert "A\tharnesses/codex/skills/code-search/SKILL.md | +30/-0 lines | sha256=" in surface
+        assert "R098\ttasks/completed/510-old.md -> tasks/archive/510-old.md | +1/-1 lines | sha256=" in surface
+        assert "R100\ttasks/completed/511-exact.md -> tasks/archive/511-exact.md | +0/-0 lines | sha256=" in surface
+        # Summarized bodies must not leak raw generated lines.
+        assert 'package = "dep-39"' not in surface
+        assert "generated harness line 29" not in surface
+        # Hand-authored code, docs, and tests stay verbatim.
+        assert "HAND_AUTHORED_CODE_SENTINEL = True" in surface
+        assert "HAND_AUTHORED_DOC_SENTINEL" in surface
+        assert "assert HAND_AUTHORED_TEST_SENTINEL" in surface
+
+
+def test_large_generated_diff_stays_well_below_400k_cap_without_truncating_hand_code(
+    monkeypatch, tmp_path
+):
+    """A >450k raw diff of lockfile, harnesses, and archive moves shrinks well below 400k."""
+    big_lock = _git_section(
+        "uv.lock",
+        added_lines=[f'sha256 = "{"a" * 80}-{i}"' for i in range(2500)],
+    )
+    big_harness = _git_section(
+        "harnesses/claude/AGENTS.md",
+        added_lines=[f"generated prompt line {i:04d} " + ("x" * 90) for i in range(2200)],
+    )
+    big_archive = _git_rename_section(
+        "tasks/completed/519-release.md",
+        "tasks/archive/519-release.md",
+        similarity=99,
+        added_lines=["archive header line " + ("y" * 80) for _ in range(10)],
+        removed_lines=["completed header line " + ("z" * 80) for _ in range(10)],
+    )
+    hand_code = _git_section(
+        "mcp-brain-bridge/server.py",
+        added_lines=["CRITICAL_HAND_EDIT_AFTER_GENERATED_FILES = 42"],
+    )
+    raw_diff = big_lock + big_harness + big_archive + hand_code
+    assert len(raw_diff) > 450_000
+
+    target = tmp_path / "525-large.md"
+    target.write_text(_injected_task_text(raw_diff), encoding="utf-8")
+    monkeypatch.setattr(bridge, "_resolve_task_file", lambda tid, project_root=None: target)
+    monkeypatch.setattr(bridge, "_workspace_root", lambda: tmp_path)
+
+    attached = bridge.build_diff_attach("525")
+    cand = bridge._diff_candidate("525")
+    assert len(attached) < 20_000
+    assert len(cand["text"]) < 20_000
+    assert "truncated" not in attached.lower()
+    assert "CRITICAL_HAND_EDIT_AFTER_GENERATED_FILES = 42" in attached
+    assert "CRITICAL_HAND_EDIT_AFTER_GENERATED_FILES = 42" in cand["text"]
+
+
+def test_summarize_generated_diff_guards_non_rename_archive_embedded_diff_hash_sensitivity_and_opt_out(
+    monkeypatch, tmp_path
+):
+    """Non-rename or <98% archive edits stay verbatim, embedded diff --git never splits, equal-delta hash changes, and env opt-out restores raw."""
+    # Direct edit and low-similarity rename under tasks/archive/ MUST stay verbatim.
+    archive_edit = _git_section(
+        "tasks/archive/100-old.md",
+        added_lines=["DIRECT_ARCHIVE_EDIT_SENTINEL"],
+    )
+    low_sim_rename = _git_rename_section(
+        "tasks/completed/101-old.md",
+        "tasks/archive/101-old.md",
+        similarity=95,
+        added_lines=["LOW_SIM_ARCHIVE_SENTINEL"],
+    )
+    # Move OUT of harnesses/ into hand-authored agents/ MUST stay verbatim.
+    harness_escape = _git_rename_section(
+        "harnesses/codex/prompt.md",
+        "agents/prompt.md",
+        similarity=99,
+        added_lines=["HARNESS_ESCAPE_SENTINEL"],
+    )
+    # Embedded 'diff --git' text inside a code hunk must not confuse the splitter.
+    embedded_hunk = _git_section(
+        "mcp-brain-bridge/server.py",
+        added_lines=[
+            'SAMPLE = "diff --git a/uv.lock b/uv.lock"',
+            "EMBEDDED_HUNK_TAIL_SENTINEL = True",
+        ],
+    )
+    unmatched_raw = archive_edit + low_sim_rename + harness_escape + embedded_hunk
+    assert bridge.summarize_generated_diff(unmatched_raw) == unmatched_raw
+
+    # Two uv.lock patches with identical +1/-1 counts must yield distinct summary digests.
+    lock_v1 = _git_section("uv.lock", added_lines=['version = "1.0.1"'], removed_lines=['version = "1.0.0"'])
+    lock_v2 = _git_section("uv.lock", added_lines=['version = "1.0.2"'], removed_lines=['version = "1.0.0"'])
+    sum_v1 = bridge.summarize_generated_diff(lock_v1)
+    sum_v2 = bridge.summarize_generated_diff(lock_v2)
+    assert sum_v1 != sum_v2
+    assert "sha256=" in sum_v1 and "sha256=" in sum_v2
+
+    # Env opt-out BRAIN_DIFF_SUMMARIZE_GENERATED=0 restores raw unsummarized diff.
+    target = tmp_path / "525-optout.md"
+    target.write_text(_injected_task_text(lock_v1), encoding="utf-8")
+    monkeypatch.setattr(bridge, "_resolve_task_file", lambda tid, project_root=None: target)
+    monkeypatch.setattr(bridge, "_workspace_root", lambda: tmp_path)
+    monkeypatch.setenv("BRAIN_DIFF_SUMMARIZE_GENERATED", "0")
+    raw_attached = bridge.build_diff_attach("525")
+    assert "[generated-diff-summary:" not in raw_attached
+    assert 'version = "1.0.1"' in raw_attached
+
diff --git a/tests/test_brain_relay_v2.py b/tests/test_brain_relay_v2.py
index 317b3cb..efe1bfe 100644
--- a/tests/test_brain_relay_v2.py
+++ b/tests/test_brain_relay_v2.py
@@ -2817,3 +2817,138 @@ def test_review_fails_closed_on_vanished_diff_acp_reset_unavailable_non_qa_and_t
     assert saved is False
     assert list((root_e / "tasks" / ".sessions").glob("*.tmp")) == []

+
+def test_relay_compose_summarizes_large_generated_diff_and_preserves_dedup_hash_sensitivity(
+    tmp_path,
+):
+    """compose_relay_prompt keeps >450k generated diffs below 400k, preserves dedup, and invalidates on equal-delta lock edits."""
+    root = tmp_path / "relay-525"
+    (root / "tasks" / "qa").mkdir(parents=True)
+    big_lock_lines = "\n".join(f'+sha256 = "{"b" * 80}-{i}"' for i in range(2500))
+    big_harness_lines = "\n".join(
+        f"+generated line {i:04d} " + ("c" * 90) for i in range(2200)
+    )
+    diff_v1 = (
+        "diff --git a/uv.lock b/uv.lock\n"
+        "index 1111111..2222222 100644\n"
+        "--- a/uv.lock\n"
+        "+++ b/uv.lock\n"
+        "@@ -1,1 +1,2500 @@\n"
+        '-version = "1.0.0"\n'
+        '+version = "1.0.1"\n'
+        + big_lock_lines
+        + "\n"
+        "diff --git a/harnesses/codex/AGENTS.md b/harnesses/codex/AGENTS.md\n"
+        "new file mode 100644\n"
+        "index 0000000..3333333\n"
+        "--- /dev/null\n"
+        "+++ b/harnesses/codex/AGENTS.md\n"
+        "@@ -0,0 +1,2200 @@\n"
+        + big_harness_lines
+        + "\n"
+        "diff --git a/mcp-brain-bridge/server.py b/mcp-brain-bridge/server.py\n"
+        "index 4444444..5555555 100644\n"
+        "--- a/mcp-brain-bridge/server.py\n"
+        "+++ b/mcp-brain-bridge/server.py\n"
+        "@@ -10,1 +10,2 @@\n"
+        "+RELAY_HAND_CODE_SENTINEL_525 = True\n"
+    )
+    assert len(diff_v1) > 450_000
+    task_file = root / "tasks" / "qa" / "525-sample.md"
+    task_file.write_text(
+        "# Task 525: sample\n\n## Goal\n\nGoal body.\n\n## Factual Git Diff\n\n"
+        f"<!-- BEGIN_GIT_DIFF -->\n\n```diff\n{diff_v1}\n```\n<!-- END_GIT_DIFF -->\n",
+        encoding="utf-8",
+    )
+
+    qa_prompt, qa_meta = relay_v2.compose_relay_prompt(
+        user_prompt="[QA Engineer], please perform adversarial testing.",
+        project_root=str(root),
+        task_id="525",
+        include_bundle=True,
+        include_diff=True,
+        context_paths=None,
+        max_prompt_chars=400_000,
+        task_candidate_fn=bridge._task_candidate,
+        diff_candidate_fn=bridge._diff_candidate,
+        path_candidates_fn=bridge._path_candidates,
+        qa_like_fn=bridge._qa_like_prompt,
+        stage="qa",
+    )
+    assert len(qa_prompt) < 30_000
+    assert qa_meta["truncated_count"] == 0
+    assert "[generated-diff-summary: 2 file(s) summarized" in qa_prompt
+    assert "RELAY_HAND_CODE_SENTINEL_525 = True" in qa_prompt
+    assert qa_meta["payload_manifest"]["diff"]["truncated"] is False
+    hash_v1 = qa_meta["diff_hash"]
+    assert isinstance(hash_v1, str) and len(hash_v1) == 32
+
+    prior_state = {
+        "session_id": "sess_525",
+        "acp_session_id": "acp_1",
+        "task_id": "525",
+        "turn_id": "turn_qa_525",
+        "qa_passed": True,
+        "usage_used": 50000,
+        "compaction_marker": "",
+        "diff": qa_meta["payload_manifest"]["diff"],
+        "task": qa_meta["payload_manifest"]["task"],
+        "paths": qa_meta["payload_manifest"]["paths"],
+    }
+    rev_prompt, rev_meta = relay_v2.compose_relay_prompt(
+        user_prompt="[Code Reviewer], please perform the final review.",
+        project_root=str(root),
+        task_id="525",
+        include_bundle=True,
+        include_diff=True,
+        context_paths=None,
+        max_prompt_chars=400_000,
+        task_candidate_fn=bridge._task_candidate,
+        diff_candidate_fn=bridge._diff_candidate,
+        path_candidates_fn=bridge._path_candidates,
+        qa_like_fn=bridge._qa_like_prompt,
+        stage="review",
+        prior_payload_state=prior_state,
+        current_session={
+            "session_id": "sess_525",
+            "acp_session_id": "acp_1",
+            "meta": {"usage": {"used": 50000}},
+        },
+    )
+    assert rev_meta["dedup"]["applied"] is True
+    assert "[diff-unchanged]" in rev_prompt
+    assert rev_meta["diff_hash"] == hash_v1
+
+    # Equal-delta 1-char edit inside uv.lock MUST change diff_hash and invalidate review dedup.
+    diff_v2 = diff_v1.replace('+version = "1.0.1"', '+version = "1.0.2"', 1)
+    task_file.write_text(
+        "# Task 525: sample\n\n## Goal\n\nGoal body.\n\n## Factual Git Diff\n\n"
+        f"<!-- BEGIN_GIT_DIFF -->\n\n```diff\n{diff_v2}\n```\n<!-- END_GIT_DIFF -->\n",
+        encoding="utf-8",
+    )
+    rev_changed, rev_changed_meta = relay_v2.compose_relay_prompt(
+        user_prompt="[Code Reviewer], please perform the final review.",
+        project_root=str(root),
+        task_id="525",
+        include_bundle=True,
+        include_diff=True,
+        context_paths=None,
+        max_prompt_chars=400_000,
+        task_candidate_fn=bridge._task_candidate,
+        diff_candidate_fn=bridge._diff_candidate,
+        path_candidates_fn=bridge._path_candidates,
+        qa_like_fn=bridge._qa_like_prompt,
+        stage="review",
+        prior_payload_state=prior_state,
+        current_session={
+            "session_id": "sess_525",
+            "acp_session_id": "acp_1",
+            "meta": {"usage": {"used": 50000}},
+        },
+    )
+    assert rev_changed_meta["diff_hash"] != hash_v1
+    assert rev_changed_meta["dedup"]["applied"] is False
+    assert rev_changed_meta["dedup"]["reason"] == "diff_changed"
+    assert "RELAY_HAND_CODE_SENTINEL_525 = True" in rev_changed
+
+
```
<!-- END_GIT_DIFF -->

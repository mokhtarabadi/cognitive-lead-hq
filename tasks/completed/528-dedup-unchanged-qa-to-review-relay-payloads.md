# Task 528: Dedup unchanged QA to review relay payloads

**File:** `tasks/qa/528-dedup-unchanged-qa-to-review-relay-payloads.md`
**Source:** manager
**Type:** improvement
**Status:** in-progress
**Submitted:** 2026-12-28T06:10:29Z
**Started:** 2026-12-28T06:06:20Z
**Estimate:** 0.75h

## Goal

Prevent redundant re-upload of unchanged staged diffs and attached task payloads in `mcp-brain-bridge/relay_v2.py` (`compose_relay_prompt`) when chaining `QA_PASSED` directly into `[Code Reviewer]` within the same Brain ACP Chat session; re-attach immediately whenever the diff hash changes after any edit, the Brain session switches, a compaction boundary occurs, or an explicit force-attach flag is set.

## Manager's Notes

Queued follow-up. Leave this task in backlog until the relay hang fix is closed. Do not claim it with that fix.

## Local TODOs

- [x] Inspect `compose_relay_prompt` attachment and diff-hash handling
- [x] Add RED-first tests for unchanged QA-to-review payload reuse
- [x] Send a compact hash-match reference when the staged diff and attachments are unchanged
- [x] Re-attach on diff change, session switch, compaction, or an explicit force-attach flag
- [x] Run the relay prompt suite and record evidence

## Acceptance Criteria

- [x] An unchanged `QA_PASSED` to Code Reviewer chain in the same session sends a compact hash-match reference instead of re-uploading the identical diff and attachments
- [x] Any file or diff edit, Brain session switch, compaction boundary, or explicit force-attach flag re-attaches the full payload
- [x] Existing relay prompt composition tests show zero regressions

## Verification Evidence

- **Test command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q tests/test_brain_relay_v2.py tests/test_brain_diff_attach.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_preflight.py tests/test_raw_output_recovery.py tests/test_prompt_sync.py`
- **Expected result:** RED first, then GREEN with unchanged payload reuse and full re-attach on invalidation
- **Actual result:** RED filter `6 failed, 16 deselected in 1.93s`. Raw diagnostic: missing `relay-payload-state.json`, missing `payload_dedup`, and unexpected `force_attach`. After implementation, targeted GREEN `6 passed, 16 deselected in 1.54s`. Pre-doc suite `102 passed, 2 warnings in 13.24s`. Post-doc suite with `tests/test_prompt_sync.py`: `208 passed, 2 warnings in 14.76s`. `python3 -m py_compile mcp-brain-bridge/relay_v2.py mcp-brain-bridge/server.py tests/test_brain_relay_v2.py` exited 0.
- **QA Round 1 hotfix RED command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q tests/test_brain_relay_v2.py -k "truncation_isolated_per_slot or vanished_diff_acp_reset"`
- **QA Round 1 hotfix RED result:** `2 failed, 22 deselected in 2.46s`. Raw diagnostic: shared-path diff truncation recorded as true, and vanished diff still applied dedup.
- **QA Round 1 hotfix syntax command:** `python3 -m py_compile mcp-brain-bridge/relay_v2.py mcp-brain-bridge/server.py tests/test_brain_relay_v2.py`
- **QA Round 1 hotfix GREEN command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q tests/test_brain_relay_v2.py -k "truncation_isolated_per_slot or vanished_diff_acp_reset"`
- **QA Round 1 hotfix GREEN result:** `2 passed, 22 deselected in 0.75s`.
- **QA Round 1 hotfix suite command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q tests/test_brain_relay_v2.py tests/test_brain_diff_attach.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_preflight.py tests/test_raw_output_recovery.py tests/test_prompt_sync.py`
- **QA Round 1 hotfix suite result:** `210 passed, 2 warnings in 15.29s`. Syntax check exited 0 after the hotfix.
- **Exit code:** RED `1`, then GREEN `0`
- **Stack-skill skip:** repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `mcp-brain-bridge/pyproject.toml`; matched stack skills list empty; reason phrase `FastMCP Python bridge service has no matching stack skill`.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** A stale hash match could hide a changed diff from the reviewer.
- **Rollback plan:** Revert the relay prompt dedup change and its tests. Full payload attach remains the fallback.

---

## Execution Log & Reasoning

- Claimed the task with `claim_next`. The live planner set `**Status:**` to `in-progress` and stamped `**Started:**`, but left `**File:**` on the backlog path. Corrected only that header.
- Assumption A1: `_sha256_short` uses the existing 32-hex `diff_hash` width so `/relay/ack` and the compact references share one digest.
- Assumption A2: payload state is keyed by Brain `session_id`. A session switch therefore loads no prior snapshot and falls back to a full upload with `applied` false. An ACP switch stays on the same session and reports `acp_session_switched`.
- RED tests were appended to `tests/test_brain_relay_v2.py` before production edits. The first RED run failed only because the helper always passed `force_attach`. The helper now passes that keyword only when the force case needs it, and the recorded RED run then failed for the missing state file, missing `payload_dedup`, and missing `force_attach`.
- `mcp-brain-bridge/relay_v2.py` now stores hash-only reuse state at `tasks/.sessions/relay-payload-state.json`, refuses symlink components, writes mode `0600` through an atomic replace, and deduplicates only a Code Reviewer turn after `QA_PASSED` in the same session. `diff_hash` is still computed from the full explicit diff. `compose_relay_prompt` runs only after `resolve_project` succeeds and the session is not busy. Existing unbound and busy tests did not assert `prompt_meta`.
- `mcp-brain-bridge/server.py` threads optional `force_attach=False` through `_brain_turn_impl`, `brain_turn`, and `_brain_turn_mcp`. `ctx` stays hidden and the tool description remains `brain_turn.__doc__`.
- Living docs: `mcp-brain-bridge/README.md` records the reuse rule and invalidation triggers. `mcp-brain-bridge/DECISIONS.md` prepends ADR-025. `CHANGELOG.md` gained one Unreleased Changed entry.
- GREEN evidence is recorded above. QA transition follows lint.
- QA Round 1 hotfix: V1 records truncation by `(slot, path)` and treats a dropped attachment as truncated. V2 skips unavailable stubs from hashing and dedup, including inline notices that arrive in `open_line` with an empty body. V3 persists `qa_passed` only for a QA-eligible stage. V4 unlinks a temp state file when the atomic replace fails. Review also fails closed when the prior diff vanishes, or when the current Brain or ACP identity clears.
- Assumption A3: live `_path_candidates` stores an unavailable notice in `open_line` and leaves `text` empty. Compose copies that notice into the attachment body so the required review prompt still shows `[unavailable:` and the stub is never hashed.
- QA Round 1 RED: `2 failed`, exit `1`. Targeted GREEN: `2 passed`, exit `0`. Full relay and sync suite after the final docstring sync: `210 passed`, exit `0`. `lint_task_file` passed.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 8ee07e6..6adcda9 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -6,6 +6,10 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ## [Unreleased]

+### Changed
+
+- Deduplicated unchanged QA-to-review relay payloads in `mcp-brain-bridge`: after `QA_PASSED` in the same Brain session, a Code Reviewer turn sends compact hash-match references for an unchanged diff, task file, and `context_paths`, while the real 32-hex `diff_hash` still reaches `/relay/ack`. Full re-attach happens on a diff or file edit, session or ACP switch, compaction or usage drop, prior truncation, rejected QA, corrupt state, or `force_attach` / `BRAIN_RELAY_FORCE_ATTACH` (Task 528).
+
 ### Fixed

 - Isolated hybrid-graph `server` and `pathspec` loading, added an ABI-matched `tests/conftest.py` fallback, made the cognitive-mode default guard read the git index, and pinned the canonical `uv run` pytest runner in `AGENTS.md` and `tests/README.md` (Task 522).
diff --git a/mcp-brain-bridge/DECISIONS.md b/mcp-brain-bridge/DECISIONS.md
index 421a485..7813d51 100644
--- a/mcp-brain-bridge/DECISIONS.md
+++ b/mcp-brain-bridge/DECISIONS.md
@@ -1,5 +1,14 @@
 # Architectural Decisions: mcp-brain-bridge

+## [2026-12-28] ADR-025: Hash-gated QA-to-Review relay payload deduplication
+
+- **Context:** Chaining `QA_PASSED` into a Code Reviewer turn in the same Brain ACP Chat session re-uploaded the same staged diff, task file, and `context_paths`, even when nothing had changed.
+- **Decision:** Keep hash-only per-session reuse state in `tasks/.sessions/relay-payload-state.json` (`0600`, symlink-refusing, atomic replace). On a review turn after `QA_PASSED`, replace unchanged attachments with compact hash-match references. Re-attach the full payload when the diff or an attached file changes, the Brain session or ACP session switches, a compaction boundary or usage drop occurs, the prior diff was truncated, `force_attach` or `BRAIN_RELAY_FORCE_ATTACH` is set, or the saved state is missing or corrupt. Always keep the real 32-hex `diff_hash` for `/relay/ack`.
+- **Consequences:** An unchanged QA-to-review chain sends a smaller prompt without hiding a changed diff. A stale or unsafe state file fails closed to a full upload and does not fail the turn.
+- **Rollback:** Remove the dedup helpers and state file, restore unconditional attachment in `compose_relay_prompt`, and drop the optional `force_attach` parameter.
+
+<!-- provenance: tasks/in-progress/528-dedup-unchanged-qa-to-review-relay-payloads.md -->
+
 ## [2026-12-28] ADR-024: Streaming turn poll and async brain_turn keepalive

 - **Context:** A continuous SSE chunk stream could finish a Brain turn without a `ping` or `done` frame, so `wait_for_turn` kept reading until the idle window expired. A long synchronous MCP `brain_turn` could also sit silent past the client idle timeout. Bearer export that also pasted a tmux pointer doubled Hands delivery while the caller was still waiting.
diff --git a/mcp-brain-bridge/README.md b/mcp-brain-bridge/README.md
index 517d815..0578faf 100644
--- a/mcp-brain-bridge/README.md
+++ b/mcp-brain-bridge/README.md
@@ -6,7 +6,7 @@ Brain Bridge MCP daemon: single-tool (`brain_turn`) path for planning, QA, and r

 ## Files

-- `server.py` — MCP daemon entrypoint exposing `brain_turn` (only automation path). Public parameters stay unchanged. Synchronous `server.brain_turn` remains a plain function. FastMCP registers an async `brain_turn` wrapper that runs the turn in `asyncio.to_thread` and emits a fail-soft keepalive every `MCP_KEEPALIVE_INTERVAL_S` (`15.0`) while the call is in flight. `ctx` stays hidden from the tool input schema. `relay` dispatches to `relay_v2.py`; every other resolved mode returns `MODE_LOCKED_MANUAL`.
+- `server.py` — MCP daemon entrypoint exposing `brain_turn` (only automation path). Public parameters include the optional trailing `force_attach` flag. Synchronous `server.brain_turn` remains a plain function. FastMCP registers an async `brain_turn` wrapper that runs the turn in `asyncio.to_thread` and emits a fail-soft keepalive every `MCP_KEEPALIVE_INTERVAL_S` (`15.0`) while the call is in flight. `ctx` stays hidden from the tool input schema. `relay` dispatches to `relay_v2.py`; every other resolved mode returns `MODE_LOCKED_MANUAL`.
 - `parse_brain_output.py` — Shared deterministic Hands helper for inspecting and validating one persisted artifact without executing its XML.
 - `capability.py` — Capability preflight mapping required tools to AVAILABLE/UNAVAILABLE. Surviving tests still import this module.
 - `preflight.py` — Request validation (project_root must hold `tasks/`, memory binding) and cognitive-mode resolution (`manual`, `relay`; retired `automatic` fails closed to `manual`).
@@ -43,6 +43,7 @@ Retired with the automatic provider path: `jev_adapter.py`, `jev_live.py`, `loop
 - `/relay/export` provenance: `HANDS_DISCOVERY` and `HANDS_HOTFIX` may export from a `sender="hands"` turn. `HANDS_IMPLEMENTATION` and `HANDS_CLOSURE` export only when the assistant XML directly follows the Manager approval turn in Brain ACP Chat. A later `sender="hands"` prompt does not unlock that gate. Unapproved export withholds `xml_blocks`, returns `REPORT` with `RELAY_APPROVAL_REQUIRED`, and still persists the raw reply. Paused or capped export `409` responses return `RELAY_PAUSED` instead.
 - `relay["hands_action"]` is `execute_handoff` when executable XML is returned, `idle_wait_for_brain_chat` when `gate_required` is true, and `idle` otherwise. Human-gate, paused, and export-refusal outputs end with an instruction to stop, go idle, and not invoke the shell question tool. Human-gate text keeps the raw Brain reply and does not add withheld-XML wording.
 - Follow-up turns that echo `Handoff-ID: <handoff_id>` on the raw caller prompt post `/relay/ack` before `/prompt`. The ack carries the staged 32-hex `diff_hash` when `include_diff` produced a non-empty diff. A spin or pause ack returns `RELAY_PAUSED` and never submits the prompt. Ack `404` and transport errors stay fail-soft in `ack_warning`, with the Bearer token redacted.
+- After a completed `QA_PASSED` turn, a Code Reviewer turn in the same Brain session may send compact hash-match references instead of re-uploading an unchanged diff, task file, and `context_paths`. The real 32-hex `diff_hash` is still computed from the full diff and still posted on `/relay/ack`. Hash-only reuse state lives at `tasks/.sessions/relay-payload-state.json` with mode `0600`, symlink refusal, and no raw diff or file bodies. The full payload is re-attached when the diff or an attached file changes, the Brain `session_id` or `acp_session_id` switches, a compaction marker or usage drop appears, the prior diff was truncated, the prior turn was not `QA_PASSED`, or `force_attach=True` / `BRAIN_RELAY_FORCE_ATTACH` is set. Corrupt or unreadable state falls back to a full upload and never fails the turn.
 - Passive relay friction is fail-soft. Ack warnings, relay pauses, relay timeouts, and paused export turns append one JSONL record to `tasks/.sessions/friction-sensors.jsonl` with mode `0600`, symlink refusal, and token redaction. A sensor write never fails a relay turn. The helper stays stdlib-only and does not import `mcp-context-server`.
 - Post-deploy cutover: copy the updated bridge into the `mcp-brain.service` install, mint the `0600` token against the live brain-viewer database, and restart only when the Manager orders that cutover. This slice does not restart the unit.

diff --git a/mcp-brain-bridge/relay_v2.py b/mcp-brain-bridge/relay_v2.py
index 7535df8..e1c63ad 100644
--- a/mcp-brain-bridge/relay_v2.py
+++ b/mcp-brain-bridge/relay_v2.py
@@ -22,9 +22,11 @@ import os
 from pathlib import Path
 import re
 import stat
+import threading
 import time
 from typing import Any, Callable, Iterable, Iterator, Mapping, Optional
 from urllib.parse import urlsplit
+import uuid

 import httpx

@@ -37,6 +39,19 @@ SSE_STREAM_POLL_INTERVAL_S = 15.0
 POLL_BACKOFF_INITIAL_S = 0.5
 POLL_BACKOFF_MAX_S = 2.0
 TERMINAL_TURN_STATUSES = frozenset({"done", "cancelled", "error"})
+PAYLOAD_STATE_FILENAME = "relay-payload-state.json"
+PAYLOAD_STATE_SCHEMA_VERSION = 1
+PAYLOAD_STATE_MAX_SESSIONS = 16
+PAYLOAD_STATE_MAX_PATHS = 64
+PAYLOAD_STATE_MAX_BYTES = 262_144
+COMPACTION_USAGE_DROP_RATIO = 0.85
+COMPACTION_USAGE_DROP_MIN_TOKENS = 2000
+_PAYLOAD_STATE_LOCK = threading.RLock()
+_VERDICT_LINE_RE = re.compile(r"^\s*VERDICT:\s*(QA_PASSED|QA_REJECTED)\s*$")
+_FENCE_LINE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
+_TASK_PATH_SEGMENT_RE = re.compile(
+    r"^tasks/(?:backlog|in-progress|qa|completed|archive)/0*(\d+)(?:-|\.)"
+)


 class RelayConfigError(RuntimeError):
@@ -352,6 +367,295 @@ def extract_handoff_id(user_prompt: str) -> Optional[str]:
     return match.group(1) if match else None


+def _sha256_short(text: str) -> str:
+    """Return the first 32 hex chars of SHA-256 for one attachment body.
+
+    Matches the existing relay ``diff_hash`` width used by ``/relay/ack``.
+    """
+    return hashlib.sha256(str(text or "").encode("utf-8")).hexdigest()[:32]
+
+
+def _env_truthy(raw: Optional[str]) -> bool:
+    """Return True for common truthy environment spellings."""
+    return str(raw or "").strip().lower() in {"1", "true", "yes", "on"}
+
+
+def _is_review_turn(user_prompt: str, stage: Optional[str]) -> bool:
+    """Return True only when this turn targets the Code Reviewer seat.
+
+    An explicit ``stage`` is authoritative so a QA or planning prompt that
+    casually mentions Code Reviewer can never trigger review deduplication.
+    """
+    clean_stage = str(stage or "").strip().lower()
+    if clean_stage:
+        return clean_stage == "review"
+    lowered = str(user_prompt or "").lower()
+    if "[code reviewer]" in lowered:
+        return "[qa engineer]" not in lowered
+    return (
+        "code reviewer" in lowered
+        and "qa engineer" not in lowered
+        and "adversarial" not in lowered
+    )
+
+
+def _is_unavailable_candidate(path: str, text: str) -> bool:
+    """Return True when either the path label or body is an unavailable stub.
+
+    ``_path_candidates`` keeps the requested path in ``path``. The
+    ``[unavailable: ...]`` notice may sit in ``text`` or, for inline stubs,
+    in ``open_line`` while ``text`` is empty. Compose copies that notice into
+    the attachment body, so both path and body must be checked before hashing
+    or deduplicating any attachment.
+    """
+    return (
+        str(path or "").lstrip().startswith("[unavailable:")
+        or str(text or "").lstrip().startswith("[unavailable:")
+    )
+
+
+def _is_qa_stage_eligible(user_prompt: str, stage: Optional[str]) -> bool:
+    """Return True when a turn may persist ``qa_passed=True`` for review reuse.
+
+    An explicit non-QA ``stage`` (such as ``plan`` or ``closure``) must never
+    arm QA-to-review deduplication even if its reply quotes ``VERDICT: QA_PASSED``.
+    """
+    clean_stage = str(stage or "").strip().lower()
+    if clean_stage:
+        return clean_stage == "qa"
+    return not _is_review_turn(user_prompt, stage)
+
+
+def _reply_has_qa_passed(reply_text: str) -> bool:
+    """Return True when the final non-fenced VERDICT line is QA_PASSED.
+
+    Ignores VERDICT literals inside fenced code examples and checks only the
+    last verdict line so prose quoting a prior rejection cannot misclassify.
+    """
+    in_fence = False
+    fence_char = ""
+    fence_len = 0
+    last_verdict = ""
+    for line in str(reply_text or "").splitlines():
+        m_fence = _FENCE_LINE_RE.match(line)
+        if m_fence:
+            run = m_fence.group(1)
+            if not in_fence:
+                in_fence = True
+                fence_char = run[0]
+                fence_len = len(run)
+            elif run[0] == fence_char and len(run) >= fence_len and not line[m_fence.end():].strip():
+                in_fence = False
+            continue
+        if in_fence:
+            continue
+        m_verdict = _VERDICT_LINE_RE.match(line)
+        if m_verdict:
+            last_verdict = m_verdict.group(1)
+    return last_verdict == "QA_PASSED"
+
+
+def _extract_session_signals(
+    session_doc: Optional[Mapping[str, Any]],
+) -> dict[str, Any]:
+    """Extract session identity, usage token count, and compaction markers."""
+    doc = session_doc if isinstance(session_doc, Mapping) else {}
+    meta = doc.get("meta") if isinstance(doc.get("meta"), Mapping) else {}
+    usage = meta.get("usage") if isinstance(meta.get("usage"), Mapping) else {}
+    raw_used = usage.get("used")
+    usage_used = (
+        int(raw_used)
+        if isinstance(raw_used, int) and not isinstance(raw_used, bool) and raw_used > 0
+        else None
+    )
+    compaction_fields = {
+        key: meta.get(key)
+        for key in ("compaction_epoch", "compaction_count", "compacted_at", "context_reset_at")
+        if meta.get(key) is not None
+    }
+    compaction_marker = (
+        json.dumps(compaction_fields, sort_keys=True, ensure_ascii=True)
+        if compaction_fields
+        else ""
+    )
+    return {
+        "session_id": str(doc.get("session_id") or "").strip(),
+        "acp_session_id": str(doc.get("acp_session_id") or "").strip(),
+        "usage_used": usage_used,
+        "compaction_marker": compaction_marker,
+    }
+
+
+def _is_active_task_context_path(path_label: str, task_id: Optional[str]) -> bool:
+    """Return True when a context path names the active task working file."""
+    path_part = str(path_label or "").split("#L", 1)[0]
+    match = _TASK_PATH_SEGMENT_RE.match(path_part)
+    if not match:
+        return False
+    wanted = str(task_id or "").strip().lstrip("0") or "0"
+    found = match.group(1).lstrip("0") or "0"
+    return found == wanted
+
+
+def _payload_path_has_symlink(project_root: Path) -> bool:
+    """Return True when any payload-state path component is a symlink."""
+    tasks_dir = project_root / "tasks"
+    sessions_dir = tasks_dir / ".sessions"
+    state_path = sessions_dir / PAYLOAD_STATE_FILENAME
+    for candidate in (tasks_dir, sessions_dir, state_path):
+        if candidate.is_symlink():
+            return True
+    return False
+
+
+def _safe_payload_state_path(project_root: Path) -> Optional[Path]:
+    """Return the payload-state path, or None when a symlink would be followed."""
+    try:
+        root = Path(project_root)
+        if _payload_path_has_symlink(root):
+            return None
+        tasks_dir = root / "tasks"
+        if not tasks_dir.is_dir():
+            return None
+        return tasks_dir / ".sessions" / PAYLOAD_STATE_FILENAME
+    except OSError:
+        return None
+
+
+def _load_payload_document(project_root: Path) -> Optional[dict[str, Any]]:
+    """Read the hash-only payload document, or None when it is unsafe or corrupt."""
+    state_path = _safe_payload_state_path(project_root)
+    if state_path is None or not state_path.exists():
+        return None
+    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
+    try:
+        fd = os.open(str(state_path), flags)
+    except OSError:
+        return None
+    try:
+        chunks: list[bytes] = []
+        remaining = PAYLOAD_STATE_MAX_BYTES + 1
+        while remaining > 0:
+            piece = os.read(fd, min(65536, remaining))
+            if not piece:
+                break
+            chunks.append(piece)
+            remaining -= len(piece)
+        raw = b"".join(chunks)
+    except OSError:
+        return None
+    finally:
+        os.close(fd)
+    if len(raw) > PAYLOAD_STATE_MAX_BYTES:
+        return None
+    try:
+        doc = json.loads(raw.decode("utf-8"))
+    except (UnicodeDecodeError, ValueError):
+        return None
+    if not isinstance(doc, dict):
+        return None
+    if doc.get("schema_version") != PAYLOAD_STATE_SCHEMA_VERSION:
+        return None
+    sessions = doc.get("sessions")
+    if not isinstance(sessions, dict):
+        return None
+    return doc
+
+
+def _load_payload_state(project_root: Path, session_id: str) -> Optional[dict[str, Any]]:
+    """Load one session's hash-only payload snapshot. Never raises."""
+    try:
+        doc = _load_payload_document(Path(project_root))
+        if doc is None:
+            return None
+        entry = doc.get("sessions", {}).get(str(session_id))
+        return entry if isinstance(entry, dict) else None
+    except (OSError, ValueError, TypeError):
+        return None
+
+
+def _prune_payload_entry(entry: dict[str, Any]) -> dict[str, Any]:
+    """Bound one session entry so the state file cannot grow without limit."""
+    cleaned = dict(entry)
+    paths = cleaned.get("paths")
+    if isinstance(paths, dict) and len(paths) > PAYLOAD_STATE_MAX_PATHS:
+        kept = list(paths.items())[:PAYLOAD_STATE_MAX_PATHS]
+        cleaned["paths"] = dict(kept)
+    return cleaned
+
+
+def _save_payload_state(project_root: Path, session_id: str, entry: dict[str, Any]) -> bool:
+    """Atomically persist one session snapshot. Fail-soft and never raises."""
+    try:
+        root = Path(project_root)
+        with _PAYLOAD_STATE_LOCK:
+            # Refuse symlink components before creating or replacing the state file.
+            if _payload_path_has_symlink(root):
+                return False
+            tasks_dir = root / "tasks"
+            if not tasks_dir.is_dir() or tasks_dir.is_symlink():
+                return False
+            sessions_dir = tasks_dir / ".sessions"
+            sessions_dir.mkdir(mode=0o700, exist_ok=True)
+            if _payload_path_has_symlink(root):
+                return False
+            state_path = sessions_dir / PAYLOAD_STATE_FILENAME
+            doc = _load_payload_document(root)
+            sessions: dict[str, Any] = {}
+            if isinstance(doc, dict) and isinstance(doc.get("sessions"), dict):
+                sessions = dict(doc["sessions"])
+            stored = _prune_payload_entry(dict(entry))
+            stored["session_id"] = str(session_id)
+            stored["updated_at_ms"] = int(time.time() * 1000)
+            sessions[str(session_id)] = stored
+            if len(sessions) > PAYLOAD_STATE_MAX_SESSIONS:
+                ordered = sorted(
+                    sessions.items(),
+                    key=lambda item: int(item[1].get("updated_at_ms") or 0)
+                    if isinstance(item[1], dict)
+                    else 0,
+                )
+                sessions = dict(ordered[-PAYLOAD_STATE_MAX_SESSIONS:])
+            payload = json.dumps(
+                {"schema_version": PAYLOAD_STATE_SCHEMA_VERSION, "sessions": sessions},
+                ensure_ascii=True,
+                sort_keys=True,
+            ).encode("utf-8")
+            if len(payload) > PAYLOAD_STATE_MAX_BYTES:
+                return False
+            tmp_path = sessions_dir / f".{PAYLOAD_STATE_FILENAME}.{uuid.uuid4().hex}.tmp"
+            flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
+            fd = os.open(str(tmp_path), flags, 0o600)
+            try:
+                try:
+                    try:
+                        os.fchmod(fd, 0o600)
+                    except OSError:
+                        pass
+                    view = memoryview(payload)
+                    written = 0
+                    while written < len(view):
+                        written += os.write(fd, view[written:])
+                    os.fsync(fd)
+                finally:
+                    os.close(fd)
+                os.replace(str(tmp_path), str(state_path))
+            except Exception:
+                # Remove any partially written temp file so tasks/.sessions/ never accumulates orphans.
+                try:
+                    tmp_path.unlink(missing_ok=True)
+                except OSError:
+                    pass
+                return False
+            try:
+                os.chmod(str(state_path), 0o600)
+            except OSError:
+                pass
+            return True
+    except Exception:
+        return False
+
+
 def compose_relay_prompt(
     *,
     user_prompt: str,
@@ -365,6 +669,11 @@ def compose_relay_prompt(
     diff_candidate_fn: Callable[..., Optional[dict[str, Any]]],
     path_candidates_fn: Callable[..., list[dict[str, Any]]],
     qa_like_fn: Callable[[object], bool],
+    stage: Optional[str] = None,
+    prior_payload_state: Optional[Mapping[str, Any]] = None,
+    current_session: Optional[Mapping[str, Any]] = None,
+    force_attach: bool = False,
+    compacted: bool = False,
 ) -> tuple[str, dict[str, Any]]:
     """Build the outbound Brain ACP Chat prompt without legacy bundle spam.

@@ -373,10 +682,17 @@ def compose_relay_prompt(
     2. Factual Git Diff (explicit ``include_diff=True`` or QA/review failsafe)
     3. Explicitly requested ``context_paths``
     4. Task working file (when ``include_bundle=True`` and ``task_id`` is set)
+
+    On a Code Reviewer turn that follows ``QA_PASSED`` in the same session,
+    unchanged attachments are replaced by compact hash-match references.
+    Any invalidation falls back to the full payload. ``diff_hash`` is always
+    computed from the real explicit diff body so ``/relay/ack`` stays stable.
     """
     base_prompt = str(user_prompt or "")
     candidates: list[dict[str, Any]] = []
     diff_hash: Optional[str] = None
+    actual_diff_hash: Optional[str] = None
+    diff_text = ""

     # Priority 1: Factual Git Diff for QA/Review turns or explicit include_diff.
     if task_id:
@@ -394,17 +710,30 @@ def compose_relay_prompt(
                 )
                 # Hash only the explicit include_diff body; whitespace-only diffs stay unhashed.
                 if include_diff and diff_text.strip():
-                    diff_hash = hashlib.sha256(diff_text.encode("utf-8")).hexdigest()[:32]
+                    diff_hash = _sha256_short(diff_text)
+                # Hash only a real diff body. An unavailable path label or body must not become a reuse key.
+                if diff_text.strip() and not _is_unavailable_candidate(
+                    str(diff_cand.get("path") or ""), diff_text
+                ):
+                    actual_diff_hash = _sha256_short(diff_text)

     # Priority 2: Server-injected explicit context_paths slices/files.
     if context_paths:
         try:
             for pcand in path_candidates_fn(context_paths, project_root=project_root):
+                path_label = str(pcand.get("path") or "context")
+                path_text = str(pcand.get("text") or "")
+                # Inline unavailable candidates keep the notice in open_line and leave text empty.
+                # Surface that notice so the stub is visible and never hashed as a real file body.
+                if not path_text.strip():
+                    open_line = str(pcand.get("open_line") or "")
+                    if _is_unavailable_candidate(path_label, open_line):
+                        path_text = open_line
                 candidates.append(
                     {
                         "slot": "paths",
-                        "path": str(pcand.get("path") or "context"),
-                        "text": str(pcand.get("text") or ""),
+                        "path": path_label,
+                        "text": path_text,
                     }
                 )
         except OSError:
@@ -424,6 +753,141 @@ def compose_relay_prompt(
                     }
                 )

+    dedup_applied = False
+    dedup_reason = "not_review_turn"
+    deduped_slots: list[str] = []
+    chars_saved = 0
+    prior = prior_payload_state if isinstance(prior_payload_state, Mapping) else None
+
+    # Fail-closed invalidation order. Any hit keeps the full payload.
+    if force_attach:
+        dedup_reason = "force_attach"
+    elif not _is_review_turn(base_prompt, stage):
+        dedup_reason = "not_review_turn"
+    elif compacted:
+        dedup_reason = "explicit_compaction_boundary"
+    elif prior is None or not prior.get("qa_passed"):
+        dedup_reason = "no_prior_qa_passed"
+    elif not task_id or str(prior.get("task_id") or "").strip() != str(task_id).strip():
+        dedup_reason = "task_mismatch"
+    else:
+        cur = _extract_session_signals(current_session)
+        prior_sid = str(prior.get("session_id") or "").strip()
+        prior_acp = str(prior.get("acp_session_id") or "").strip()
+        # Fail closed when the current Brain or ACP identity clears or changes.
+        if prior_sid and cur["session_id"] != prior_sid:
+            dedup_reason = "session_switched"
+        elif prior_acp != cur["acp_session_id"]:
+            dedup_reason = "acp_session_switched"
+        elif str(prior.get("compaction_marker") or "") != cur["compaction_marker"]:
+            dedup_reason = "compaction_boundary"
+        elif (
+            isinstance(prior.get("usage_used"), int)
+            and cur["usage_used"] is not None
+            and (
+                cur["usage_used"] < int(prior["usage_used"] * COMPACTION_USAGE_DROP_RATIO)
+                or (prior["usage_used"] - cur["usage_used"]) >= COMPACTION_USAGE_DROP_MIN_TOKENS
+            )
+        ):
+            dedup_reason = "usage_drop_compaction"
+        else:
+            prior_diff = prior.get("diff") if isinstance(prior.get("diff"), Mapping) else None
+            diff_invalid = False
+            if actual_diff_hash:
+                if prior_diff is None or not prior_diff.get("hash"):
+                    dedup_reason = "diff_changed"
+                    diff_invalid = True
+                elif prior_diff.get("truncated"):
+                    dedup_reason = "prior_truncated"
+                    diff_invalid = True
+                elif prior_diff.get("hash") != actual_diff_hash:
+                    dedup_reason = "diff_changed"
+                    diff_invalid = True
+            elif prior_diff and prior_diff.get("hash"):
+                # Prior QA turn saw a real diff, but the current review turn has no diff body.
+                dedup_reason = "diff_changed"
+                diff_invalid = True
+            if not diff_invalid:
+                prior_paths = prior.get("paths") if isinstance(prior.get("paths"), Mapping) else {}
+                file_changed = False
+                for cand in candidates:
+                    if cand["slot"] != "paths":
+                        continue
+                    path = str(cand["path"])
+                    # Unavailable stubs are notices, not reusable file bodies.
+                    if _is_unavailable_candidate(path, cand["text"]) or _is_active_task_context_path(path, task_id):
+                        continue
+                    prior_path = prior_paths.get(path) if isinstance(prior_paths.get(path), Mapping) else None
+                    if prior_path is None:
+                        continue
+                    if prior_path.get("hash") != _sha256_short(cand["text"]):
+                        dedup_reason = "file_changed"
+                        file_changed = True
+                        break
+                if not file_changed:
+                    dedup_reason = "unchanged_qa_passed_to_review"
+                    prior_turn_id = str(prior.get("turn_id") or "")
+                    prior_task = prior.get("task") if isinstance(prior.get("task"), Mapping) else None
+                    for cand in candidates:
+                        body = str(cand.get("text") or "")
+                        if not body:
+                            continue
+                        current_hash = _sha256_short(body)
+                        replacement = ""
+                        slot_name = ""
+                        if cand["slot"] in {"diff", "failsafe"} and actual_diff_hash:
+                            if (
+                                prior_diff is not None
+                                and not prior_diff.get("truncated")
+                                and prior_diff.get("hash") == actual_diff_hash
+                            ):
+                                slot_name = "diff"
+                                cand["slot"] = "diff-unchanged"
+                                replacement = (
+                                    f"[unchanged-diff: sha256={actual_diff_hash}, {len(diff_text)} chars "
+                                    f"— identical to QA_PASSED turn {prior_turn_id} in this session; "
+                                    "judge the already-uploaded diff from that turn verbatim.]"
+                                )
+                        elif cand["slot"] == "paths":
+                            path = str(cand["path"])
+                            prior_path = (
+                                prior_paths.get(path)
+                                if isinstance(prior_paths.get(path), Mapping)
+                                else None
+                            )
+                            if (
+                                prior_path is not None
+                                and not prior_path.get("truncated")
+                                and prior_path.get("hash") == current_hash
+                                and not _is_unavailable_candidate(path, body)
+                            ):
+                                slot_name = "paths"
+                                cand["slot"] = "paths-unchanged"
+                                replacement = (
+                                    f"[unchanged-path: sha256={current_hash}, {len(body)} chars "
+                                    f"— identical to QA_PASSED turn {prior_turn_id} in this session.]"
+                                )
+                        elif cand["slot"] == "task" and prior_task is not None:
+                            if (
+                                not prior_task.get("truncated")
+                                and prior_task.get("hash") == current_hash
+                            ):
+                                slot_name = "task"
+                                cand["slot"] = "task-unchanged"
+                                replacement = (
+                                    f"[unchanged-task: sha256={current_hash}, {len(body)} chars "
+                                    f"— identical to QA_PASSED turn {prior_turn_id} in this session.]"
+                                )
+                        if replacement:
+                            chars_saved += max(len(body) - len(replacement), 0)
+                            cand["text"] = replacement
+                            if slot_name and slot_name not in deduped_slots:
+                                deduped_slots.append(slot_name)
+                    if deduped_slots:
+                        dedup_applied = True
+                    else:
+                        dedup_reason = "no_matching_attachments"
+
     # Allocate remaining character budget after user_prompt.
     remaining = max(max_prompt_chars - len(base_prompt), 0)
     sections: list[str] = [base_prompt] if base_prompt else []
@@ -465,6 +929,40 @@ def compose_relay_prompt(
             )

     composed = "".join(sections)
+    # Record truncation truth for the next review turn. Deduped bodies are
+    # references, not a fresh upload, so they stay out of this manifest.
+    payload_manifest: dict[str, Any] = {"diff": None, "task": None, "paths": {}}
+    # Key attachment results by (slot, path) because diff and task share the task filename.
+    # Candidates absent from attachment_parts were dropped by max_prompt_chars and must be
+    # treated as truncated so a review turn never deduplicates content QA did not receive.
+    attached_by_slot_path: dict[tuple[str, str], dict[str, Any]] = {}
+    for part in attachment_parts:
+        part_key = (str(part.get("slot") or ""), str(part.get("path") or ""))
+        attached_by_slot_path[part_key] = part
+    for cand in candidates:
+        slot = str(cand.get("slot") or "")
+        path = str(cand.get("path") or "")
+        body = str(cand.get("text") or "")
+        # Skip empty bodies and unavailable stubs so neither is hashed for later reuse.
+        if not body or _is_unavailable_candidate(path, body):
+            continue
+        # Deduped slots are compact references, not a fresh upload, so they stay out of the manifest.
+        if slot in {"diff-unchanged", "paths-unchanged", "task-unchanged"}:
+            continue
+        part = attached_by_slot_path.get((slot, path))
+        was_truncated = (part is None) or bool(part.get("truncated"))
+        record = {
+            "path": path,
+            "hash": _sha256_short(body),
+            "chars": len(body),
+            "truncated": was_truncated,
+        }
+        if slot in {"diff", "failsafe"}:
+            payload_manifest["diff"] = record
+        elif slot == "task":
+            payload_manifest["task"] = record
+        elif slot == "paths":
+            payload_manifest["paths"][path] = record
     meta = {
         "attachment_parts": attachment_parts,
         "attachments_truncated": attachments_truncated,
@@ -474,6 +972,13 @@ def compose_relay_prompt(
         "attachment_chars_remaining": remaining,
         "budget_chars": len(composed),
         "diff_hash": diff_hash,
+        "dedup": {
+            "applied": dedup_applied,
+            "reason": dedup_reason,
+            "chars_saved": chars_saved,
+            "deduped_slots": deduped_slots,
+        },
+        "payload_manifest": payload_manifest,
     }
     return composed, meta

@@ -984,6 +1489,7 @@ def run_relay_turn(
     sleep_fn: Callable[[float], None] = time.sleep,
     gmtime_fn: Callable[..., Any] = time.gmtime,
     on_progress: Optional[Callable[[int, str], None]] = None,
+    force_attach: bool = False,
 ) -> dict[str, Any]:
     """Execute one clean-room brain_turn v2 round-trip over brain-viewer API v2.

@@ -995,7 +1501,6 @@ def run_relay_turn(
       ``xml_blocks`` and returns a structured ``REPORT`` with raw text preserved.
     """
     environ = os.environ if env is None else env
-    _ = stage  # Preserved in signature for future telemetry/routing hooks.
     # Raw caller prompt only: attached task/diff bodies must not trigger ack.
     handoff_id = extract_handoff_id(user_prompt)

@@ -1023,19 +1528,8 @@ def run_relay_turn(
             mode_source=mode_source,
         )

-    composed_prompt, prompt_meta = compose_relay_prompt(
-        user_prompt=user_prompt,
-        project_root=str(effective_root),
-        task_id=getattr(pre, "task_id", None),
-        include_bundle=include_bundle,
-        include_diff=include_diff,
-        context_paths=context_paths,
-        max_prompt_chars=config.max_prompt_chars,
-        task_candidate_fn=task_candidate_fn,
-        diff_candidate_fn=diff_candidate_fn,
-        path_candidates_fn=path_candidates_fn,
-        qa_like_fn=qa_like_fn,
-    )
+    composed_prompt = ""
+    prompt_meta: dict[str, Any] = {}

     with RelayV2Client(
         config,
@@ -1051,7 +1545,6 @@ def run_relay_turn(
                 message=msg,
                 mode_source=mode_source,
                 relay_meta={"project_root": str(effective_root)},
-                prompt_meta=prompt_meta,
             )

         session_doc = resolved_data.get("session") or {}
@@ -1073,7 +1566,6 @@ def run_relay_turn(
                 message="brain-viewer /api/projects/resolve omitted session_id",
                 mode_source=mode_source,
                 relay_meta=base_relay_meta,
-                prompt_meta=prompt_meta,
             )

         if relay_status.get("in_flight"):
@@ -1085,9 +1577,29 @@ def run_relay_turn(
                 ),
                 mode_source=mode_source,
                 relay_meta=base_relay_meta,
-                prompt_meta=prompt_meta,
             )

+        # Compose only after the bound session is live so dedup can see session signals.
+        force_full = bool(force_attach) or _env_truthy(environ.get("BRAIN_RELAY_FORCE_ATTACH"))
+        composed_prompt, prompt_meta = compose_relay_prompt(
+            user_prompt=user_prompt,
+            project_root=str(effective_root),
+            task_id=getattr(pre, "task_id", None),
+            include_bundle=include_bundle,
+            include_diff=include_diff,
+            context_paths=context_paths,
+            max_prompt_chars=config.max_prompt_chars,
+            task_candidate_fn=task_candidate_fn,
+            diff_candidate_fn=diff_candidate_fn,
+            path_candidates_fn=path_candidates_fn,
+            qa_like_fn=qa_like_fn,
+            stage=stage,
+            prior_payload_state=_load_payload_state(effective_root, session_id),
+            current_session=session_doc if isinstance(session_doc, Mapping) else {},
+            force_attach=force_full,
+        )
+        base_relay_meta["payload_dedup"] = dict(prompt_meta.get("dedup") or {})
+
         if handoff_id:
             ack_diff_hash = prompt_meta.get("diff_hash")
             if not isinstance(ack_diff_hash, str):
@@ -1210,6 +1722,47 @@ def run_relay_turn(
         assistant_msg = turn_data.get("assistant_message") or {}
         assistant_message_id = str(assistant_msg.get("message_id") or "")
         raw_output = str(assistant_msg.get("content") or "")
+        if turn_status == "done":
+            # Persist hash-only reuse state after a completed turn. A later
+            # non-QA_PASSED turn clears qa_passed so a stale snapshot cannot be reused.
+            signal_doc = turn_data.get("session") if isinstance(turn_data.get("session"), Mapping) else session_doc
+            signals = _extract_session_signals(signal_doc if isinstance(signal_doc, Mapping) else {})
+            if not signals["session_id"]:
+                signals["session_id"] = session_id
+            if signals["usage_used"] is None and isinstance(turn_data.get("usage"), Mapping):
+                raw_used = turn_data["usage"].get("used")
+                if isinstance(raw_used, int) and not isinstance(raw_used, bool) and raw_used > 0:
+                    signals["usage_used"] = raw_used
+            task_key = getattr(pre, "task_id", None)
+            is_qa_passed = _is_qa_stage_eligible(user_prompt, stage) and _reply_has_qa_passed(raw_output)
+            if is_qa_passed and task_key:
+                manifest = prompt_meta.get("payload_manifest") if isinstance(prompt_meta.get("payload_manifest"), Mapping) else {}
+                _save_payload_state(
+                    effective_root,
+                    session_id,
+                    {
+                        "session_id": session_id,
+                        "acp_session_id": signals["acp_session_id"],
+                        "task_id": str(task_key),
+                        "turn_id": turn_id,
+                        "qa_passed": True,
+                        "usage_used": signals["usage_used"],
+                        "compaction_marker": signals["compaction_marker"],
+                        "diff": manifest.get("diff"),
+                        "task": manifest.get("task"),
+                        "paths": manifest.get("paths") if isinstance(manifest.get("paths"), Mapping) else {},
+                    },
+                )
+            else:
+                _save_payload_state(
+                    effective_root,
+                    session_id,
+                    {
+                        "session_id": session_id,
+                        "qa_passed": False,
+                        "turn_id": turn_id,
+                    },
+                )
         classification = turn_data.get("classification") or {}
         raw_blocks = turn_data.get("xml_blocks") or []
         extracted_xml = [
diff --git a/mcp-brain-bridge/server.py b/mcp-brain-bridge/server.py
index ad8040e..5937fcc 100644
--- a/mcp-brain-bridge/server.py
+++ b/mcp-brain-bridge/server.py
@@ -1907,6 +1907,7 @@ def _brain_turn_impl(
     kanban_path: Optional[str] = None,
     required_tools: Optional[list[str]] = None,
     _on_progress: Optional[Callable[[int, str], None]] = None,
+    force_attach: bool = False,
 ) -> dict[str, Any]:
     """Send one Brain turn.

@@ -1979,6 +1980,9 @@ def _brain_turn_impl(
         required_tools: Optional list of tool names the turn's stage
             requires (e.g. ["default.question"]). Shape is validated
             before mode dispatch.
+        force_attach: When True, skip QA-to-review payload deduplication
+            and re-attach the full diff, context paths, and task file.
+            ``BRAIN_RELAY_FORCE_ATTACH`` has the same effect. Default False.

     Returns:
         {"status": "XML_EXTRACTED"|"REPORT", "xml_blocks": [...],
@@ -2032,6 +2036,7 @@ def _brain_turn_impl(
             persist_fn=persist_brain_turn_output,
             shape_fn=_shape_oversized_result,
             on_progress=_on_progress,
+            force_attach=force_attach,
         )
     retired_note = ""
     if _mode_source == "deprecated:automatic->manual":
@@ -2083,6 +2088,7 @@ def brain_turn(
     stage: Optional[str] = None,
     kanban_path: Optional[str] = None,
     required_tools: Optional[list[str]] = None,
+    force_attach: bool = False,
 ) -> dict[str, Any]:
     """Send one Brain turn.

@@ -2155,6 +2161,9 @@ def brain_turn(
         required_tools: Optional list of tool names the turn's stage
             requires (e.g. ["default.question"]). Shape is validated
             before mode dispatch.
+        force_attach: When True, skip QA-to-review payload deduplication
+            and re-attach the full diff, context paths, and task file.
+            ``BRAIN_RELAY_FORCE_ATTACH`` has the same effect. Default False.

     Returns:
         {"status": "XML_EXTRACTED"|"REPORT", "xml_blocks": [...],
@@ -2180,6 +2189,7 @@ def brain_turn(
         stage=stage,
         kanban_path=kanban_path,
         required_tools=required_tools,
+        force_attach=force_attach,
     )


@@ -2226,6 +2236,7 @@ async def _brain_turn_mcp(
     stage: Optional[str] = None,
     kanban_path: Optional[str] = None,
     required_tools: Optional[list[str]] = None,
+    force_attach: bool = False,
     *,
     ctx: Context,
 ) -> dict[str, Any]:
@@ -2268,6 +2279,7 @@ async def _brain_turn_mcp(
             stage=stage,
             kanban_path=kanban_path,
             required_tools=required_tools,
+            force_attach=force_attach,
             _on_progress=_track_stage,
         )
     finally:
diff --git a/tests/test_brain_relay_v2.py b/tests/test_brain_relay_v2.py
index 27a9eba..317b3cb 100644
--- a/tests/test_brain_relay_v2.py
+++ b/tests/test_brain_relay_v2.py
@@ -1962,3 +1962,858 @@ def test_brain_turn_mcp_async_keepalive_preserves_sync_and_cleans_up_on_error(mo
     assert len(info_ctx.calls) >= 2
     assert all(call[0] == "info" for call in info_ctx.calls)
     assert info_pending == []
+
+
+def _short_hash(text: str) -> str:
+    """Return the same 32-hex digest the relay ack already uses."""
+    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:32]
+
+
+def _build_qa_task_workspace(tmp_path: Path) -> Path:
+    """Create a QA task file and one attached source file for dedup tests."""
+    root = tmp_path
+    (root / "tasks" / "qa").mkdir(parents=True)
+    (root / "src").mkdir()
+    diff_body = ("UNIQUE_DIFF_MARKER_528\n" * 40)[:800]
+    (root / "tasks" / "qa" / "528-sample.md").write_text(
+        "\n".join(
+            [
+                "# Task 528: sample",
+                "",
+                "## Goal",
+                "",
+                "UNIQUE_TASK_GOAL_528",
+                "",
+                "## Execution Log & Reasoning",
+                "",
+                "QA workspace fixture.",
+                "",
+                "## Factual Git Diff",
+                "",
+                "<!-- BEGIN_GIT_DIFF -->",
+                diff_body,
+                "<!-- END_GIT_DIFF -->",
+                "",
+            ]
+        ),
+        encoding="utf-8",
+    )
+    (root / "src" / "app.py").write_text(
+        "UNIQUE_SOURCE_MARKER_528 = True\n",
+        encoding="utf-8",
+    )
+    return root
+
+
+class _DedupRecorder:
+    """Capture submitted prompts, ack hashes, and the next Brain reply."""
+
+    def __init__(self) -> None:
+        self.session = {
+            "session_id": "sess_528",
+            "acp_session_id": "acp_1",
+            "harness": "agy",
+            "meta": {"usage": {"used": 50000}},
+        }
+        self.reply = "VERDICT: QA_PASSED"
+        self.prompts: list[str] = []
+        self.acks: list[dict] = []
+        self.turn_seq = 0
+
+    def handler(self, request: httpx.Request) -> httpx.Response:
+        body = None
+        if request.content:
+            body = json.loads(request.content.decode("utf-8"))
+        if request.url.path == "/api/projects/resolve":
+            return _json_response(
+                200,
+                {
+                    "session": dict(self.session),
+                    "relay_status": {"in_flight": False},
+                },
+            )
+        if request.url.path.endswith("/relay/ack"):
+            self.acks.append(body or {})
+            return _json_response(200, {"ok": True})
+        if request.url.path.endswith("/prompt"):
+            self.prompts.append(str((body or {}).get("text") or ""))
+            self.turn_seq += 1
+            return _json_response(
+                202,
+                {
+                    "turn_id": f"turn_{self.turn_seq}",
+                    "user_message": {"message_id": f"user_{self.turn_seq}"},
+                },
+            )
+        if "/turns/" in request.url.path:
+            turn_id = f"turn_{self.turn_seq}"
+            payload = _turn_payload("done", self.reply, message_id=f"msg_{self.turn_seq}")
+            payload["turn"]["turn_id"] = turn_id
+            return _json_response(200, payload)
+        return _json_response(500, {"error": "unexpected"})
+
+
+def _run_dedup_turn(
+    root: Path,
+    recorder: _DedupRecorder,
+    *,
+    user_prompt: str,
+    stage: str | None,
+    force_attach: bool = False,
+    env: dict | None = None,
+) -> dict:
+    """Run one mocked relay turn against the dedup workspace."""
+    clock = _Clock()
+    transport = httpx.MockTransport(recorder.handler)
+    client = httpx.Client(transport=transport, base_url="http://127.0.0.1:8110")
+    environ = {
+        "BRAIN_VIEWER_URL": "http://127.0.0.1:8110",
+        "BRAIN_VIEWER_TOKEN": TOKEN,
+        "BRAIN_RELAY_TIMEOUT_S": "5.0",
+    }
+    if env:
+        environ.update(env)
+    call_kwargs = {}
+    if force_attach:
+        call_kwargs["force_attach"] = True
+    try:
+        return relay_v2.run_relay_turn(
+            user_prompt=user_prompt,
+            pre=_pre(root, task_id="528"),
+            requested_root=str(root),
+            mode_source="test",
+            include_bundle=True,
+            include_diff=True,
+            context_paths=["src/app.py"],
+            stage=stage,
+            task_candidate_fn=bridge._task_candidate,
+            diff_candidate_fn=bridge._diff_candidate,
+            path_candidates_fn=bridge._path_candidates,
+            qa_like_fn=bridge._qa_like_prompt,
+            persist_fn=bridge.persist_brain_turn_output,
+            shape_fn=lambda _result: None,
+            env=environ,
+            http_client=client,
+            monotonic_fn=clock.monotonic,
+            sleep_fn=clock.sleep,
+            gmtime_fn=time.gmtime,
+            **call_kwargs,
+        )
+    finally:
+        client.close()
+
+
+def _qa_then_ready(root: Path, recorder: _DedupRecorder) -> dict:
+    """Complete one QA_PASSED turn and return its relay result."""
+    recorder.reply = "adversarial notes\nVERDICT: QA_PASSED"
+    return _run_dedup_turn(
+        root,
+        recorder,
+        user_prompt="[QA Engineer], please perform adversarial testing.",
+        stage="qa",
+    )
+
+
+def test_qa_passed_to_review_reuses_unchanged_diff_and_attachments_while_keeping_ack_diff_hash(
+    tmp_path,
+):
+    """Unchanged QA_PASSED to review reuses attachments and keeps the ack hash."""
+    root = _build_qa_task_workspace(tmp_path)
+    recorder = _DedupRecorder()
+    qa = _qa_then_ready(root, recorder)
+    assert "UNIQUE_DIFF_MARKER_528" in recorder.prompts[0]
+    assert "UNIQUE_SOURCE_MARKER_528" in recorder.prompts[0]
+    assert "UNIQUE_TASK_GOAL_528" in recorder.prompts[0]
+    state_path = root / "tasks" / ".sessions" / "relay-payload-state.json"
+    assert state_path.is_file()
+    assert stat.S_IMODE(state_path.stat().st_mode) == 0o600
+    stored = state_path.read_text(encoding="utf-8")
+    assert "UNIQUE_DIFF_MARKER_528" not in stored
+    assert "UNIQUE_SOURCE_MARKER_528" not in stored
+
+    recorder.reply = "review notes\nPO_REVIEW_PENDING"
+    review = _run_dedup_turn(
+        root,
+        recorder,
+        user_prompt="Handoff-ID: hoff_aabbccddeeff\n[Code Reviewer], please perform the final review.",
+        stage="review",
+    )
+    review_prompt = recorder.prompts[1]
+    diff_text = str(bridge._diff_candidate("528", project_root=str(root)).get("text") or "")
+    expected_hash = _short_hash(diff_text)
+    assert "UNIQUE_DIFF_MARKER_528" not in review_prompt
+    assert "UNIQUE_SOURCE_MARKER_528" not in review_prompt
+    assert "[diff-unchanged]" in review_prompt
+    assert "[paths-unchanged]" in review_prompt
+    assert "[task-unchanged]" in review_prompt
+    assert expected_hash in review_prompt
+    assert qa["relay"]["turn_id"] in review_prompt
+    dedup = review["relay"]["payload_dedup"]
+    assert dedup["applied"] is True
+    assert dedup["reason"] == "unchanged_qa_passed_to_review"
+    assert dedup["chars_saved"] > 0
+    assert recorder.acks[-1]["diff_hash"] == expected_hash
+
+    recorder.reply = "second review\nPO_REVIEW_PENDING"
+    again = _run_dedup_turn(
+        root,
+        recorder,
+        user_prompt="[Code Reviewer], please perform the final review.",
+        stage="review",
+    )
+    assert "UNIQUE_DIFF_MARKER_528" in recorder.prompts[2]
+    assert again["relay"]["payload_dedup"]["applied"] is False
+    assert again["relay"]["payload_dedup"]["reason"] == "no_prior_qa_passed"
+
+
+def test_review_reattaches_full_payload_after_diff_file_or_task_edit(tmp_path):
+    """Diff, source, or task-only edits change what the review turn re-attaches."""
+    # Sub-case A: edited diff forces a full re-attach.
+    root_a = _build_qa_task_workspace(tmp_path / "diff-edit")
+    rec_a = _DedupRecorder()
+    _qa_then_ready(root_a, rec_a)
+    task_a = root_a / "tasks" / "qa" / "528-sample.md"
+    task_a.write_text(
+        task_a.read_text(encoding="utf-8").replace(
+            "UNIQUE_DIFF_MARKER_528", "UNIQUE_DIFF_EDITED_528"
+        ),
+        encoding="utf-8",
+    )
+    rec_a.reply = "PO_REVIEW_PENDING"
+    edited = _run_dedup_turn(
+        root_a,
+        rec_a,
+        user_prompt="[Code Reviewer], please perform the final review.",
+        stage="review",
+    )
+    assert "UNIQUE_DIFF_EDITED_528" in rec_a.prompts[-1]
+    assert "UNIQUE_SOURCE_MARKER_528" in rec_a.prompts[-1]
+    assert "UNIQUE_TASK_GOAL_528" in rec_a.prompts[-1]
+    assert edited["relay"]["payload_dedup"]["applied"] is False
+    assert edited["relay"]["payload_dedup"]["reason"] == "diff_changed"
+
+    # Sub-case B: edited source file forces a full re-attach.
+    root_b = _build_qa_task_workspace(tmp_path / "file-edit")
+    rec_b = _DedupRecorder()
+    _qa_then_ready(root_b, rec_b)
+    (root_b / "src" / "app.py").write_text(
+        "UNIQUE_SOURCE_EDITED_528 = True\n",
+        encoding="utf-8",
+    )
+    rec_b.reply = "PO_REVIEW_PENDING"
+    file_edit = _run_dedup_turn(
+        root_b,
+        rec_b,
+        user_prompt="[Code Reviewer], please perform the final review.",
+        stage="review",
+    )
+    assert "UNIQUE_DIFF_MARKER_528" in rec_b.prompts[-1]
+    assert "UNIQUE_SOURCE_EDITED_528" in rec_b.prompts[-1]
+    assert "UNIQUE_TASK_GOAL_528" in rec_b.prompts[-1]
+    assert file_edit["relay"]["payload_dedup"]["applied"] is False
+    assert file_edit["relay"]["payload_dedup"]["reason"] == "file_changed"
+
+    # Sub-case C: only the task working body changed.
+    root_c = _build_qa_task_workspace(tmp_path / "task-edit")
+    rec_c = _DedupRecorder()
+    _qa_then_ready(root_c, rec_c)
+    task_c = root_c / "tasks" / "qa" / "528-sample.md"
+    task_c.write_text(
+        task_c.read_text(encoding="utf-8").replace(
+            "QA workspace fixture.",
+            "QA workspace fixture.\nQA Round 1: QA_PASSED",
+        ),
+        encoding="utf-8",
+    )
+    rec_c.reply = "PO_REVIEW_PENDING"
+    task_edit = _run_dedup_turn(
+        root_c,
+        rec_c,
+        user_prompt="[Code Reviewer], please perform the final review.",
+        stage="review",
+    )
+    prompt_c = rec_c.prompts[-1]
+    assert "QA Round 1: QA_PASSED" in prompt_c
+    assert "UNIQUE_DIFF_MARKER_528" not in prompt_c
+    assert "UNIQUE_SOURCE_MARKER_528" not in prompt_c
+    dedup_c = task_edit["relay"]["payload_dedup"]
+    assert dedup_c["applied"] is True
+    assert "diff" in dedup_c["deduped_slots"]
+    assert "task" not in dedup_c["deduped_slots"]
+
+
+def test_review_reattaches_full_payload_on_session_or_acp_session_switch(tmp_path):
+    """A Brain session or ACP session switch re-attaches the full payload."""
+    root = _build_qa_task_workspace(tmp_path / "session")
+    recorder = _DedupRecorder()
+    recorder.session["session_id"] = "sess_A"
+    _qa_then_ready(root, recorder)
+    recorder.session["session_id"] = "sess_B"
+    recorder.reply = "PO_REVIEW_PENDING"
+    switched = _run_dedup_turn(
+        root,
+        recorder,
+        user_prompt="[Code Reviewer], please perform the final review.",
+        stage="review",
+    )
+    assert "UNIQUE_DIFF_MARKER_528" in recorder.prompts[-1]
+    assert switched["relay"]["payload_dedup"]["applied"] is False
+
+    root_acp = _build_qa_task_workspace(tmp_path / "acp")
+    rec_acp = _DedupRecorder()
+    rec_acp.session["session_id"] = "sess_A"
+    rec_acp.session["acp_session_id"] = "acp_1"
+    _qa_then_ready(root_acp, rec_acp)
+    rec_acp.session["acp_session_id"] = "acp_2"
+    rec_acp.reply = "PO_REVIEW_PENDING"
+    acp_switch = _run_dedup_turn(
+        root_acp,
+        rec_acp,
+        user_prompt="[Code Reviewer], please perform the final review.",
+        stage="review",
+    )
+    assert "UNIQUE_DIFF_MARKER_528" in rec_acp.prompts[-1]
+    assert acp_switch["relay"]["payload_dedup"]["applied"] is False
+    assert acp_switch["relay"]["payload_dedup"]["reason"] == "acp_session_switched"
+
+
+def test_review_reattaches_full_payload_on_compaction_boundary_or_usage_drop(tmp_path):
+    """Usage drop, compaction marker change, or explicit compacted flag re-attaches."""
+    root = _build_qa_task_workspace(tmp_path / "usage")
+    recorder = _DedupRecorder()
+    recorder.session["meta"] = {"usage": {"used": 80000}}
+    _qa_then_ready(root, recorder)
+    recorder.session["meta"] = {"usage": {"used": 20000}}
+    recorder.reply = "PO_REVIEW_PENDING"
+    dropped = _run_dedup_turn(
+        root,
+        recorder,
+        user_prompt="[Code Reviewer], please perform the final review.",
+        stage="review",
+    )
+    assert "UNIQUE_DIFF_MARKER_528" in recorder.prompts[-1]
+    assert dropped["relay"]["payload_dedup"]["applied"] is False
+    assert dropped["relay"]["payload_dedup"]["reason"] == "usage_drop_compaction"
+
+    root_epoch = _build_qa_task_workspace(tmp_path / "epoch")
+    rec_epoch = _DedupRecorder()
+    rec_epoch.session["meta"] = {"compaction_epoch": 1}
+    _qa_then_ready(root_epoch, rec_epoch)
+    rec_epoch.session["meta"] = {"compaction_epoch": 2}
+    rec_epoch.reply = "PO_REVIEW_PENDING"
+    epoch = _run_dedup_turn(
+        root_epoch,
+        rec_epoch,
+        user_prompt="[Code Reviewer], please perform the final review.",
+        stage="review",
+    )
+    assert "UNIQUE_DIFF_MARKER_528" in rec_epoch.prompts[-1]
+    assert epoch["relay"]["payload_dedup"]["applied"] is False
+    assert epoch["relay"]["payload_dedup"]["reason"] == "compaction_boundary"
+
+    root_direct = _build_qa_task_workspace(tmp_path / "direct")
+    diff_cand = bridge._diff_candidate("528", project_root=str(root_direct))
+    task_cand = bridge._task_candidate("528", project_root=str(root_direct))
+    path_cand = bridge._path_candidates(["src/app.py"], project_root=str(root_direct))[0]
+    valid_state = {
+        "session_id": "sess_528",
+        "acp_session_id": "acp_1",
+        "task_id": "528",
+        "turn_id": "turn_qa",
+        "qa_passed": True,
+        "usage_used": 50000,
+        "compaction_marker": "",
+        "diff": {
+            "path": str(diff_cand.get("path") or ""),
+            "hash": _short_hash(str(diff_cand.get("text") or "")),
+            "chars": len(str(diff_cand.get("text") or "")),
+            "truncated": False,
+        },
+        "task": {
+            "path": str(task_cand.get("path") or ""),
+            "hash": _short_hash(str(task_cand.get("text") or "")),
+            "chars": len(str(task_cand.get("text") or "")),
+            "truncated": False,
+        },
+        "paths": {
+            str(path_cand.get("path") or "src/app.py"): {
+                "hash": _short_hash(str(path_cand.get("text") or "")),
+                "chars": len(str(path_cand.get("text") or "")),
+                "truncated": False,
+            }
+        },
+    }
+    composed, meta = relay_v2.compose_relay_prompt(
+        user_prompt="[Code Reviewer], please perform the final review.",
+        project_root=str(root_direct),
+        task_id="528",
+        include_bundle=True,
+        include_diff=True,
+        context_paths=["src/app.py"],
+        max_prompt_chars=400_000,
+        task_candidate_fn=bridge._task_candidate,
+        diff_candidate_fn=bridge._diff_candidate,
+        path_candidates_fn=bridge._path_candidates,
+        qa_like_fn=bridge._qa_like_prompt,
+        stage="review",
+        prior_payload_state=valid_state,
+        current_session={
+            "session_id": "sess_528",
+            "acp_session_id": "acp_1",
+            "meta": {"usage": {"used": 50000}},
+        },
+        compacted=True,
+    )
+    assert "UNIQUE_DIFF_MARKER_528" in composed
+    assert meta["dedup"]["applied"] is False
+    assert meta["dedup"]["reason"] == "explicit_compaction_boundary"
+
+
+def test_review_reattaches_on_force_attach_env_qa_rejected_truncated_and_mcp_schema(
+    tmp_path,
+):
+    """Force attach, rejected QA, prior truncation, and the MCP schema stay fail-closed."""
+    import inspect
+
+    root = _build_qa_task_workspace(tmp_path / "force")
+    recorder = _DedupRecorder()
+    _qa_then_ready(root, recorder)
+    recorder.reply = "PO_REVIEW_PENDING"
+    forced = _run_dedup_turn(
+        root,
+        recorder,
+        user_prompt="[Code Reviewer], please perform the final review.",
+        stage="review",
+        force_attach=True,
+    )
+    assert "UNIQUE_DIFF_MARKER_528" in recorder.prompts[-1]
+    assert forced["relay"]["payload_dedup"]["applied"] is False
+    assert forced["relay"]["payload_dedup"]["reason"] == "force_attach"
+
+    root_env = _build_qa_task_workspace(tmp_path / "env")
+    rec_env = _DedupRecorder()
+    _qa_then_ready(root_env, rec_env)
+    rec_env.reply = "PO_REVIEW_PENDING"
+    env_forced = _run_dedup_turn(
+        root_env,
+        rec_env,
+        user_prompt="[Code Reviewer], please perform the final review.",
+        stage="review",
+        env={"BRAIN_RELAY_FORCE_ATTACH": "1"},
+    )
+    assert "UNIQUE_DIFF_MARKER_528" in rec_env.prompts[-1]
+    assert env_forced["relay"]["payload_dedup"]["applied"] is False
+    assert env_forced["relay"]["payload_dedup"]["reason"] == "force_attach"
+
+    root_rej = _build_qa_task_workspace(tmp_path / "rejected")
+    rec_rej = _DedupRecorder()
+    rec_rej.reply = "```\nVERDICT: QA_PASSED\n```\nVERDICT: QA_REJECTED"
+    _run_dedup_turn(
+        root_rej,
+        rec_rej,
+        user_prompt="[QA Engineer], please perform adversarial testing.",
+        stage="qa",
+    )
+    rec_rej.reply = "PO_REVIEW_PENDING"
+    rejected = _run_dedup_turn(
+        root_rej,
+        rec_rej,
+        user_prompt="[Code Reviewer], please perform the final review.",
+        stage="review",
+    )
+    assert "UNIQUE_DIFF_MARKER_528" in rec_rej.prompts[-1]
+    assert rejected["relay"]["payload_dedup"]["applied"] is False
+    assert rejected["relay"]["payload_dedup"]["reason"] == "no_prior_qa_passed"
+
+    root_trunc = _build_qa_task_workspace(tmp_path / "trunc")
+    diff_cand = bridge._diff_candidate("528", project_root=str(root_trunc))
+    task_cand = bridge._task_candidate("528", project_root=str(root_trunc))
+    path_cand = bridge._path_candidates(["src/app.py"], project_root=str(root_trunc))[0]
+    prior = {
+        "session_id": "sess_528",
+        "acp_session_id": "acp_1",
+        "task_id": "528",
+        "turn_id": "turn_qa",
+        "qa_passed": True,
+        "usage_used": None,
+        "compaction_marker": "",
+        "diff": {
+            "path": str(diff_cand.get("path") or ""),
+            "hash": _short_hash(str(diff_cand.get("text") or "")),
+            "chars": len(str(diff_cand.get("text") or "")),
+            "truncated": True,
+        },
+        "task": {
+            "path": str(task_cand.get("path") or ""),
+            "hash": _short_hash(str(task_cand.get("text") or "")),
+            "chars": len(str(task_cand.get("text") or "")),
+            "truncated": False,
+        },
+        "paths": {
+            str(path_cand.get("path") or "src/app.py"): {
+                "hash": _short_hash(str(path_cand.get("text") or "")),
+                "chars": len(str(path_cand.get("text") or "")),
+                "truncated": False,
+            }
+        },
+    }
+    composed, meta = relay_v2.compose_relay_prompt(
+        user_prompt="[Code Reviewer], please perform the final review.",
+        project_root=str(root_trunc),
+        task_id="528",
+        include_bundle=True,
+        include_diff=True,
+        context_paths=["src/app.py"],
+        max_prompt_chars=400_000,
+        task_candidate_fn=bridge._task_candidate,
+        diff_candidate_fn=bridge._diff_candidate,
+        path_candidates_fn=bridge._path_candidates,
+        qa_like_fn=bridge._qa_like_prompt,
+        stage="review",
+        prior_payload_state=prior,
+        current_session={
+            "session_id": "sess_528",
+            "acp_session_id": "acp_1",
+            "meta": {},
+        },
+    )
+    assert "UNIQUE_DIFF_MARKER_528" in composed
+    assert meta["dedup"]["applied"] is False
+    assert meta["dedup"]["reason"] == "prior_truncated"
+
+    assert inspect.iscoroutinefunction(bridge.brain_turn) is False
+    tool = bridge.mcp._tool_manager.get_tool("brain_turn")
+    assert tool is not None
+    assert "force_attach" in tool.parameters["properties"]
+    assert "ctx" not in tool.parameters["properties"]
+    assert tool.description == bridge.brain_turn.__doc__
+
+
+def test_relay_payload_state_fails_closed_on_corrupt_json_or_symlink(tmp_path):
+    """Corrupt or symlinked payload state falls back to a full review attach."""
+    root = _build_qa_task_workspace(tmp_path / "corrupt")
+    recorder = _DedupRecorder()
+    _qa_then_ready(root, recorder)
+    state_path = root / "tasks" / ".sessions" / "relay-payload-state.json"
+    state_path.write_text("{corrupt-json", encoding="utf-8")
+    recorder.reply = "PO_REVIEW_PENDING"
+    corrupt = _run_dedup_turn(
+        root,
+        recorder,
+        user_prompt="[Code Reviewer], please perform the final review.",
+        stage="review",
+    )
+    assert "UNIQUE_DIFF_MARKER_528" in recorder.prompts[-1]
+    assert corrupt["relay"]["payload_dedup"]["applied"] is False
+
+    root_link = _build_qa_task_workspace(tmp_path / "symlink")
+    sessions = root_link / "tasks" / ".sessions"
+    sessions.mkdir(parents=True)
+    outside = root_link / "outside.txt"
+    outside.write_text("sentinel", encoding="utf-8")
+    (sessions / "relay-payload-state.json").symlink_to(outside)
+    rec_link = _DedupRecorder()
+    qa = _qa_then_ready(root_link, rec_link)
+    assert qa["status"] == "REPORT"
+    assert outside.read_text(encoding="utf-8") == "sentinel"
+    rec_link.reply = "PO_REVIEW_PENDING"
+    linked = _run_dedup_turn(
+        root_link,
+        rec_link,
+        user_prompt="[Code Reviewer], please perform the final review.",
+        stage="review",
+    )
+    assert "UNIQUE_DIFF_MARKER_528" in rec_link.prompts[-1]
+    assert linked["relay"]["payload_dedup"]["applied"] is False
+    assert outside.read_text(encoding="utf-8") == "sentinel"
+
+
+def test_payload_manifest_truncation_isolated_per_slot_on_shared_task_path(tmp_path):
+    """Shared diff/task filenames must track truncation per (slot, path) and dropped slots."""
+    root = _build_qa_task_workspace(tmp_path / "slot-isolation")
+    task_file = root / "tasks" / "qa" / "528-sample.md"
+    large_goal = "GOAL_PADDING_BLOCK_528 " * 220
+    diff_body = ("UNIQUE_DIFF_MARKER_528\n" * 12)[:260]
+    task_file.write_text(
+        "\n".join(
+            [
+                "# Task 528: sample",
+                "",
+                "## Goal",
+                "",
+                large_goal,
+                "",
+                "## Factual Git Diff",
+                "",
+                "<!-- BEGIN_GIT_DIFF -->",
+                diff_body,
+                "<!-- END_GIT_DIFF -->",
+                "",
+            ]
+        ),
+        encoding="utf-8",
+    )
+    qa_prompt = "[QA Engineer], please perform adversarial testing."
+    diff_cand = bridge._diff_candidate("528", project_root=str(root))
+    assert diff_cand is not None
+    # Budget fits base prompt + full diff, but forces the shared-path task slot to truncate or drop.
+    tight_budget = len(qa_prompt) + len(str(diff_cand.get("text") or "")) + 220
+    _, qa_meta = relay_v2.compose_relay_prompt(
+        user_prompt=qa_prompt,
+        project_root=str(root),
+        task_id="528",
+        include_bundle=True,
+        include_diff=True,
+        context_paths=None,
+        max_prompt_chars=tight_budget,
+        task_candidate_fn=bridge._task_candidate,
+        diff_candidate_fn=bridge._diff_candidate,
+        path_candidates_fn=bridge._path_candidates,
+        qa_like_fn=bridge._qa_like_prompt,
+        stage="qa",
+    )
+    manifest = qa_meta["payload_manifest"]
+    assert manifest["diff"]["truncated"] is False
+    assert manifest["task"]["truncated"] is True
+
+    prior_state = {
+        "session_id": "sess_528",
+        "acp_session_id": "acp_1",
+        "task_id": "528",
+        "turn_id": "turn_qa_1",
+        "qa_passed": True,
+        "usage_used": 50000,
+        "compaction_marker": "",
+        "diff": manifest["diff"],
+        "task": manifest["task"],
+        "paths": manifest["paths"],
+    }
+    review_prompt, review_meta = relay_v2.compose_relay_prompt(
+        user_prompt="[Code Reviewer], please perform the final review.",
+        project_root=str(root),
+        task_id="528",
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
+            "session_id": "sess_528",
+            "acp_session_id": "acp_1",
+            "meta": {"usage": {"used": 50000}},
+        },
+    )
+    assert review_meta["dedup"]["applied"] is True
+    assert "[diff-unchanged]" in review_prompt
+    assert "[task-unchanged]" not in review_prompt
+    assert "GOAL_PADDING_BLOCK_528" in review_prompt
+
+    # Case 2: diff itself is truncated while a smaller same-path task body fits or drops.
+    root_diff_trunc = _build_qa_task_workspace(tmp_path / "diff-truncated")
+    task_file_2 = root_diff_trunc / "tasks" / "qa" / "528-sample.md"
+    huge_diff = ("HUGE_DIFF_LINE_528\n" * 400)
+    task_file_2.write_text(
+        "\n".join(
+            [
+                "# Task 528: sample",
+                "",
+                "## Goal",
+                "",
+                "SHORT_GOAL_528",
+                "",
+                "## Factual Git Diff",
+                "",
+                "<!-- BEGIN_GIT_DIFF -->",
+                huge_diff,
+                "<!-- END_GIT_DIFF -->",
+                "",
+            ]
+        ),
+        encoding="utf-8",
+    )
+    _, qa_meta_2 = relay_v2.compose_relay_prompt(
+        user_prompt=qa_prompt,
+        project_root=str(root_diff_trunc),
+        task_id="528",
+        include_bundle=True,
+        include_diff=True,
+        context_paths=None,
+        max_prompt_chars=1200,
+        task_candidate_fn=bridge._task_candidate,
+        diff_candidate_fn=bridge._diff_candidate,
+        path_candidates_fn=bridge._path_candidates,
+        qa_like_fn=bridge._qa_like_prompt,
+        stage="qa",
+    )
+    manifest_2 = qa_meta_2["payload_manifest"]
+    assert manifest_2["diff"]["truncated"] is True
+    prior_state_2 = {
+        "session_id": "sess_528",
+        "acp_session_id": "acp_1",
+        "task_id": "528",
+        "turn_id": "turn_qa_2",
+        "qa_passed": True,
+        "usage_used": 50000,
+        "compaction_marker": "",
+        "diff": manifest_2["diff"],
+        "task": manifest_2["task"],
+        "paths": manifest_2["paths"],
+    }
+    review_prompt_2, review_meta_2 = relay_v2.compose_relay_prompt(
+        user_prompt="[Code Reviewer], please perform the final review.",
+        project_root=str(root_diff_trunc),
+        task_id="528",
+        include_bundle=True,
+        include_diff=True,
+        context_paths=None,
+        max_prompt_chars=400_000,
+        task_candidate_fn=bridge._task_candidate,
+        diff_candidate_fn=bridge._diff_candidate,
+        path_candidates_fn=bridge._path_candidates,
+        qa_like_fn=bridge._qa_like_prompt,
+        stage="review",
+        prior_payload_state=prior_state_2,
+        current_session={
+            "session_id": "sess_528",
+            "acp_session_id": "acp_1",
+            "meta": {"usage": {"used": 50000}},
+        },
+    )
+    assert review_meta_2["dedup"]["applied"] is False
+    assert review_meta_2["dedup"]["reason"] == "prior_truncated"
+    assert "HUGE_DIFF_LINE_528" in review_prompt_2
+
+
+def test_review_fails_closed_on_vanished_diff_acp_reset_unavailable_non_qa_and_tmp_cleanup(
+    tmp_path, monkeypatch
+):
+    """Vanished diff, cleared ACP ID, unavailable stubs, non-QA stage, and failed saves stay safe."""
+    # Sub-case A: diff block emptied between QA_PASSED and review forces full re-attach.
+    root_a = _build_qa_task_workspace(tmp_path / "vanished-diff")
+    rec_a = _DedupRecorder()
+    _qa_then_ready(root_a, rec_a)
+    task_a = root_a / "tasks" / "qa" / "528-sample.md"
+    task_a.write_text(
+        "# Task 528: sample\n\n## Goal\n\nUNIQUE_TASK_GOAL_528\n\n"
+        "## Factual Git Diff\n\n<!-- BEGIN_GIT_DIFF -->\n<!-- END_GIT_DIFF -->\n",
+        encoding="utf-8",
+    )
+    rec_a.reply = "PO_REVIEW_PENDING"
+    vanished = _run_dedup_turn(
+        root_a,
+        rec_a,
+        user_prompt="[Code Reviewer], please perform the final review.",
+        stage="review",
+    )
+    assert vanished["relay"]["payload_dedup"]["applied"] is False
+    assert vanished["relay"]["payload_dedup"]["reason"] == "diff_changed"
+    assert "UNIQUE_SOURCE_MARKER_528" in rec_a.prompts[-1]
+
+    # Sub-case B: ACP session reset from acp_1 to empty fails closed.
+    root_b = _build_qa_task_workspace(tmp_path / "acp-reset")
+    rec_b = _DedupRecorder()
+    rec_b.session["acp_session_id"] = "acp_1"
+    _qa_then_ready(root_b, rec_b)
+    rec_b.session["acp_session_id"] = ""
+    rec_b.reply = "PO_REVIEW_PENDING"
+    acp_reset = _run_dedup_turn(
+        root_b,
+        rec_b,
+        user_prompt="[Code Reviewer], please perform the final review.",
+        stage="review",
+    )
+    assert acp_reset["relay"]["payload_dedup"]["applied"] is False
+    assert acp_reset["relay"]["payload_dedup"]["reason"] == "acp_session_switched"
+    assert "UNIQUE_DIFF_MARKER_528" in rec_b.prompts[-1]
+
+    # Sub-case C: unavailable context_paths entry is never hashed or deduplicated.
+    root_c = _build_qa_task_workspace(tmp_path / "unavailable-path")
+    _, qa_meta_c = relay_v2.compose_relay_prompt(
+        user_prompt="[QA Engineer], please perform adversarial testing.",
+        project_root=str(root_c),
+        task_id="528",
+        include_bundle=True,
+        include_diff=True,
+        context_paths=["src/app.py", "src/missing.py"],
+        max_prompt_chars=400_000,
+        task_candidate_fn=bridge._task_candidate,
+        diff_candidate_fn=bridge._diff_candidate,
+        path_candidates_fn=bridge._path_candidates,
+        qa_like_fn=bridge._qa_like_prompt,
+        stage="qa",
+    )
+    manifest_c = qa_meta_c["payload_manifest"]
+    assert "src/app.py" in manifest_c["paths"]
+    assert "src/missing.py" not in manifest_c["paths"]
+    prior_c = {
+        "session_id": "sess_528",
+        "acp_session_id": "acp_1",
+        "task_id": "528",
+        "turn_id": "turn_qa_c",
+        "qa_passed": True,
+        "usage_used": 50000,
+        "compaction_marker": "",
+        "diff": manifest_c["diff"],
+        "task": manifest_c["task"],
+        "paths": manifest_c["paths"],
+    }
+    rev_c, rev_meta_c = relay_v2.compose_relay_prompt(
+        user_prompt="[Code Reviewer], please perform the final review.",
+        project_root=str(root_c),
+        task_id="528",
+        include_bundle=True,
+        include_diff=True,
+        context_paths=["src/app.py", "src/missing.py"],
+        max_prompt_chars=400_000,
+        task_candidate_fn=bridge._task_candidate,
+        diff_candidate_fn=bridge._diff_candidate,
+        path_candidates_fn=bridge._path_candidates,
+        qa_like_fn=bridge._qa_like_prompt,
+        stage="review",
+        prior_payload_state=prior_c,
+        current_session={
+            "session_id": "sess_528",
+            "acp_session_id": "acp_1",
+            "meta": {"usage": {"used": 50000}},
+        },
+    )
+    assert rev_meta_c["dedup"]["applied"] is True
+    assert "UNIQUE_SOURCE_MARKER_528" not in rev_c
+    assert "[unavailable:" in rev_c
+    assert "[paths-unchanged] src/missing.py" not in rev_c
+
+    # Sub-case D: explicit non-QA stage cannot arm qa_passed dedup.
+    root_d = _build_qa_task_workspace(tmp_path / "non-qa-stage")
+    rec_d = _DedupRecorder()
+    rec_d.reply = "Plan summary quoting prior verdict.\nVERDICT: QA_PASSED"
+    _run_dedup_turn(
+        root_d,
+        rec_d,
+        user_prompt="Review the architectural plan before implementation.",
+        stage="plan",
+    )
+    rec_d.reply = "PO_REVIEW_PENDING"
+    after_plan = _run_dedup_turn(
+        root_d,
+        rec_d,
+        user_prompt="[Code Reviewer], please perform the final review.",
+        stage="review",
+    )
+    assert after_plan["relay"]["payload_dedup"]["applied"] is False
+    assert after_plan["relay"]["payload_dedup"]["reason"] == "no_prior_qa_passed"
+    assert "UNIQUE_DIFF_MARKER_528" in rec_d.prompts[-1]
+
+    # Sub-case E: failed os.replace cleans up its temp file in tasks/.sessions/.
+    root_e = _build_qa_task_workspace(tmp_path / "tmp-cleanup")
+    def _boom_replace(_src, _dst):
+        raise OSError("simulated replace failure")
+    monkeypatch.setattr(relay_v2.os, "replace", _boom_replace)
+    saved = relay_v2._save_payload_state(root_e, "sess_528", {"qa_passed": True})
+    assert saved is False
+    assert list((root_e / "tasks" / ".sessions").glob("*.tmp")) == []
+
```
<!-- END_GIT_DIFF -->

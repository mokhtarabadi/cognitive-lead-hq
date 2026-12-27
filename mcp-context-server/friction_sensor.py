# Sibling Docs: mcp-context-server/README.md | Decisions: mcp-context-server/DECISIONS.md
"""Passive friction sensor, opt-in retrospective digest, and Manager-gated HQ exporter.

Stores per-project passive friction events under
``<project_root>/tasks/.sessions/friction-sensors.jsonl`` and append-only export
audit entries under ``<project_root>/tasks/.sessions/hq-sensor-exports.jsonl``.

Security and governance invariants:
- Single-governed HQ repository slug rule: this module NEVER hardcodes any HQ
  repository slug; callers must pass ``hq_repo`` explicitly or supply
  ``CL_HQ_REPO`` in the runtime environment.
- Symlink-safe ``0600`` workspace-only file writes (``os.O_NOFOLLOW`` +
  ``resolve().relative_to(project_root)``).
- Mandatory workspace-relative ``--body-file`` for ``gh issue create`` (never
  inline ``--body``, never ``shell=True``), deleted in ``finally:``.
- Injected UTC ``Clock`` and ``GhRunner`` ports for deterministic offline tests.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from typing import Any, Callable, Mapping, Optional, Sequence
import urllib.parse
import uuid

SESSIONS_REL_DIR = Path("tasks") / ".sessions"
FRICTION_LOG_FILENAME = "friction-sensors.jsonl"
EXPORT_LOG_FILENAME = "hq-sensor-exports.jsonl"

MAX_SUMMARY_CHARS = 280
MAX_TITLE_CHARS = 200
MAX_DIGEST_FINDINGS = 7
MAX_ISSUES_PER_RETRO = 2
MAX_EXPORT_BATCHES_PER_WINDOW = 1
ROLLING_WINDOW_SECONDS = 7 * 86400
DEFAULT_GH_TIMEOUT_S = 30.0

VALID_CATEGORIES = frozenset(
    {
        "qa_rejection",
        "review_rejection",
        "rework_bounce",
        "rule_violation",
        "relay_pause",
        "relay_timeout",
        "ack_warning",
        "clarification_halt",
        "tool_error",
        "workflow_friction",
    }
)
SYSTEMIC_CATEGORIES = frozenset(
    {
        "rule_violation",
        "relay_pause",
        "relay_timeout",
        "ack_warning",
        "tool_error",
        "workflow_friction",
    }
)
VALID_SEVERITIES = frozenset({"low", "med", "high"})
SEVERITY_WEIGHT = {"low": 1, "med": 2, "high": 3}
VALID_RISK_LEVELS = frozenset({"Low", "Med", "High"})

# Require alphanumeric first characters on both owner and repo to reject flag-like (-...) or dot-prefixed slugs.
_REPO_SLUG_RE = re.compile(
    r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,99}/[A-Za-z0-9][A-Za-z0-9_.-]{0,99}$"
)
_PROJECT_SLUG_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
_RETRO_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,79}$")
_EVIDENCE_REF_RE = re.compile(r"^[^\s:`'\"<>|]+:\d+(?:-\d+)?$")
_ISO_UTC_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|\+00:00)$"
)
_DIFF_START_MARKER = "<!-- BEGIN_GIT_DIFF -->"

_SECRET_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"bv_tok_[A-Za-z0-9._-]+"), "[REDACTED]"),
    (re.compile(r"gh[pousr]_[A-Za-z0-9_]+"), "[REDACTED]"),
    (re.compile(r"github_pat_[A-Za-z0-9_]+"), "[REDACTED]"),
    (re.compile(r"sk-[A-Za-z0-9._-]{8,}"), "[REDACTED]"),
    (re.compile(r"(?i)(Bearer\s+)[A-Za-z0-9._~+/=-]{8,}"), r"\1[REDACTED]"),
    (
        re.compile(
            r"(?i)((?:token|secret|password|api[_-]?key)\s*[:=]\s*['\"]?)[^\s'\",;}{]{6,}"
        ),
        r"\1[REDACTED]",
    ),
)

_TASK_FRICTION_RULES: tuple[tuple[re.Pattern[str], str, str, str], ...] = (
    (
        re.compile(r"VERDICT:\s*QA_REJECTED"),
        "qa_rejection",
        "high",
        "Task recorded VERDICT: QA_REJECTED during QA audit",
    ),
    (
        re.compile(r"\bREJECTED_NEEDS_FIXES\b"),
        "review_rejection",
        "high",
        "Task recorded REJECTED_NEEDS_FIXES during code review",
    ),
    (
        re.compile(r"RULE VIOLATION WARNING"),
        "rule_violation",
        "high",
        "Task recorded RULE VIOLATION WARNING during validation",
    ),
    (
        re.compile(r"\bRELAY_PAUSED\b|diff hash spin", re.IGNORECASE),
        "relay_pause",
        "high",
        "Task recorded RELAY_PAUSED or diff-hash spin halt",
    ),
)

Clock = Callable[[], datetime]
GhRunner = Callable[[Sequence[str], Path, float], tuple[int, str, str]]


def default_utc_clock() -> datetime:
    """Return the current timezone-aware UTC datetime."""
    return datetime.now(timezone.utc)


def default_gh_runner(
    argv: Sequence[str], cwd: Path, timeout_s: float
) -> tuple[int, str, str]:
    """Execute one GitHub CLI subprocess without a shell and return (rc, out, err)."""
    try:
        proc = subprocess.run(
            list(argv),
            cwd=str(cwd),
            capture_output=True,
            text=True,
            timeout=timeout_s,
            shell=False,
        )
        return proc.returncode, proc.stdout or "", proc.stderr or ""
    except FileNotFoundError:
        return 127, "", "gh CLI binary not found on PATH"
    except subprocess.TimeoutExpired:
        return 124, "", f"gh CLI timed out after {timeout_s:.1f}s"
    except OSError as exc:
        return 1, "", f"gh CLI execution failed: {exc}"


def format_utc_iso(dt: datetime) -> str:
    """Serialize a timezone-aware datetime as canonical UTC ISO-8601 seconds."""
    if dt.tzinfo is None:
        raise ValueError("Clock datetime must be timezone-aware UTC")
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_utc_iso(raw: str) -> Optional[datetime]:
    """Parse a strict UTC ISO-8601 timestamp string, returning None when invalid."""
    if not isinstance(raw, str):
        return None
    text = raw.strip()
    if not _ISO_UTC_RE.match(text):
        return None
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


def scrub_secrets(text: str) -> str:
    """Scrub common API tokens, GitHub PATs, and Bearer headers from free text."""
    cleaned = str(text or "")
    for pattern, repl in _SECRET_PATTERNS:
        cleaned = pattern.sub(repl, cleaned)
    return cleaned


def _scrub_mapping(raw: Optional[Mapping[str, Any]], *, depth: int = 0) -> dict[str, Any]:
    """Return a bounded, secret-scrubbed shallow/nested dictionary safe for JSONL."""
    if not isinstance(raw, Mapping) or depth > 3:
        return {}
    out: dict[str, Any] = {}
    for idx, (k, v) in enumerate(raw.items()):
        if idx >= 20:
            break
        key = str(k)[:64]
        if isinstance(v, str):
            out[key] = scrub_secrets(v)[:300]
        elif isinstance(v, (int, float, bool)) or v is None:
            out[key] = v
        elif isinstance(v, Mapping):
            out[key] = _scrub_mapping(v, depth=depth + 1)
        elif isinstance(v, (list, tuple)):
            out[key] = [
                scrub_secrets(item)[:160] if isinstance(item, str) else item
                for item in list(v)[:10]
                if isinstance(item, (str, int, float, bool)) or item is None
            ]
        else:
            out[key] = scrub_secrets(str(v))[:160]
    return out


def compute_fingerprint(evidence_ref: str, summary: str) -> str:
    """Build a deterministic 12-hex finding fingerprint from evidence + summary."""
    norm_ref = " ".join(str(evidence_ref or "").strip().split()).lower()
    norm_summary = " ".join(
        re.sub(r"[^a-z0-9/_.:-]+", " ", str(summary or "").lower()).split()
    )
    seed = f"{norm_ref}|{norm_summary}"
    digest = hashlib.sha256(seed.encode("utf-8")).hexdigest()[:12]
    return f"fp_{digest}"


def _validate_sessions_path(project_root: Path, *, create: bool) -> Path:
    """Validate and optionally create ``<project_root>/tasks/.sessions`` without symlinks."""
    root = project_root.resolve()
    tasks_dir = root / "tasks"
    sessions_dir = tasks_dir / ".sessions"
    for candidate in (tasks_dir, sessions_dir):
        if candidate.is_symlink():
            raise PermissionError(f"Symlink refused in sensor path: {candidate}")
    if create:
        tasks_dir.mkdir(exist_ok=True)
        sessions_dir.mkdir(mode=0o700, exist_ok=True)
        try:
            os.chmod(sessions_dir, 0o700)
        except OSError:
            pass
    for candidate in (tasks_dir, sessions_dir):
        if candidate.is_symlink():
            raise PermissionError(f"Symlink refused in sensor path: {candidate}")
    if sessions_dir.exists():
        sessions_dir.resolve().relative_to(root)
    return sessions_dir


def _append_jsonl_secure(
    project_root: Path, filename: str, record: Mapping[str, Any]
) -> Path:
    """Append one JSONL record inside ``tasks/.sessions`` using O_NOFOLLOW and 0600."""
    sessions_dir = _validate_sessions_path(project_root, create=True)
    target = sessions_dir / filename
    if target.is_symlink():
        raise PermissionError(f"Symlink refused for sensor log: {target}")
    payload = (json.dumps(dict(record), ensure_ascii=False) + "\n").encode("utf-8")
    flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW
    fd = os.open(str(target), flags, 0o600)
    try:
        try:
            os.fchmod(fd, 0o600)
        except OSError:
            pass
        view = memoryview(payload)
        written = 0
        while written < len(view):
            written += os.write(fd, view[written:])
    finally:
        os.close(fd)
    return target


def _read_jsonl_tolerant(
    project_root: Path, filename: str
) -> tuple[list[dict[str, Any]], int]:
    """Read a JSONL file inside ``tasks/.sessions``, skipping corrupt lines safely."""
    sessions_dir = _validate_sessions_path(project_root, create=False)
    target = sessions_dir / filename
    if target.is_symlink():
        raise PermissionError(f"Symlink refused for sensor log: {target}")
    if not target.is_file():
        return [], 0
    target.resolve().relative_to(project_root.resolve())
    records: list[dict[str, Any]] = []
    corrupt = 0
    with target.open("r", encoding="utf-8", errors="replace") as handle:
        for raw_line in handle:
            line = raw_line.strip()
            if not line:
                continue
            try:
                parsed = json.loads(line)
            except json.JSONDecodeError:
                corrupt += 1
                continue
            if isinstance(parsed, dict):
                records.append(parsed)
            else:
                corrupt += 1
    return records, corrupt


def record_friction_event_data(
    project_root: Path,
    *,
    category: str,
    summary: str,
    evidence_ref: str = "",
    task_id: str = "",
    severity: str = "med",
    source: str = "hands",
    details: Optional[Mapping[str, Any]] = None,
    clock: Clock = default_utc_clock,
) -> dict[str, Any]:
    """Validate, scrub, fingerprint, and append one friction event record."""
    clean_cat = str(category or "").strip().lower()
    if clean_cat not in VALID_CATEGORIES:
        raise ValueError(
            f"Unsupported friction category {category!r}; expected one of {sorted(VALID_CATEGORIES)}"
        )
    clean_sev = str(severity or "med").strip().lower()
    if clean_sev not in VALID_SEVERITIES:
        raise ValueError(
            f"Unsupported friction severity {severity!r}; expected one of {sorted(VALID_SEVERITIES)}"
        )
    clean_summary = " ".join(scrub_secrets(str(summary or "")).split())
    if not clean_summary:
        raise ValueError("Friction summary must be non-empty")
    clean_summary = clean_summary[:MAX_SUMMARY_CHARS]
    clean_ref = " ".join(scrub_secrets(str(evidence_ref or "")).split())[:200]
    clean_task_id = re.sub(r"[^0-9]", "", str(task_id or ""))[:12]
    clean_source = re.sub(r"[^a-zA-Z0-9_.-]", "", str(source or "hands"))[:40] or "hands"

    record: dict[str, Any] = {
        "ts": format_utc_iso(clock()),
        "event_id": f"fric_{uuid.uuid4().hex[:12]}",
        "category": clean_cat,
        "severity": clean_sev,
        "source": clean_source,
        "task_id": clean_task_id,
        "evidence_ref": clean_ref,
        "summary": clean_summary,
        "fingerprint": compute_fingerprint(clean_ref or clean_cat, clean_summary),
        "details": _scrub_mapping(details),
    }
    _append_jsonl_secure(project_root, FRICTION_LOG_FILENAME, record)
    return record


def scan_task_execution_log_for_friction(
    project_root: Path,
    task_path: Path,
    *,
    source: str = "commit_and_clean_task",
    clock: Clock = default_utc_clock,
) -> list[dict[str, Any]]:
    """Scan a task file above ``<!-- BEGIN_GIT_DIFF -->`` and append passive friction events."""
    if not task_path.is_file() or task_path.is_symlink():
        return []
    raw = task_path.read_text(encoding="utf-8", errors="replace")
    body = raw.split(_DIFF_START_MARKER, 1)[0]
    try:
        rel_path = task_path.resolve().relative_to(project_root.resolve()).as_posix()
    except ValueError:
        rel_path = task_path.name
    m_id = re.match(r"^(\d+)-", task_path.name)
    task_id = m_id.group(1) if m_id else ""

    seen_categories: set[str] = set()
    recorded: list[dict[str, Any]] = []
    for line_no, line in enumerate(body.splitlines(), start=1):
        for pattern, category, severity, summary in _TASK_FRICTION_RULES:
            if category in seen_categories:
                continue
            if pattern.search(line):
                seen_categories.add(category)
                recorded.append(
                    record_friction_event_data(
                        project_root,
                        category=category,
                        summary=summary,
                        evidence_ref=f"{rel_path}:{line_no}",
                        task_id=task_id,
                        severity=severity,
                        source=source,
                        details={"matched_line": line.strip()[:160]},
                        clock=clock,
                    )
                )
    return recorded


def _compute_rate_cap_status(
    export_records: Sequence[Mapping[str, Any]],
    *,
    now_utc: datetime,
    retrospective_id: str = "",
) -> dict[str, Any]:
    """Compute per-retrospective and rolling 7-day UTC export cap status."""
    cutoff = now_utc - timedelta(seconds=ROLLING_WINDOW_SECONDS)
    created = [r for r in export_records if r.get("action") == "created"]

    retro_created = 0
    if retrospective_id:
        retro_created = sum(
            1 for r in created if str(r.get("retrospective_id") or "") == retrospective_id
        )

    batches_in_window: dict[str, datetime] = {}
    created_in_window = 0
    for rec in created:
        parsed = parse_utc_iso(str(rec.get("ts") or ""))
        if parsed is None or parsed < cutoff:
            continue
        created_in_window += 1
        rid = str(rec.get("retrospective_id") or "") or f"unknown:{rec.get('ts')}"
        prev = batches_in_window.get(rid)
        if prev is None or parsed > prev:
            batches_in_window[rid] = parsed

    other_batches = {
        rid: ts for rid, ts in batches_in_window.items() if rid != retrospective_id
    }
    cooldown_until_utc = ""
    if batches_in_window:
        latest_ts = max(batches_in_window.values())
        cooldown_until_utc = format_utc_iso(
            latest_ts + timedelta(seconds=ROLLING_WINDOW_SECONDS)
        )

    return {
        "max_issues_per_retro": MAX_ISSUES_PER_RETRO,
        "max_batches_per_7d": MAX_EXPORT_BATCHES_PER_WINDOW,
        "retro_created": retro_created,
        "retro_remaining": max(0, MAX_ISSUES_PER_RETRO - retro_created),
        "batches_in_last_7d": len(batches_in_window),
        "other_batches_in_last_7d": len(other_batches),
        "created_in_last_7d": created_in_window,
        "remaining_batches_7d": max(
            0, MAX_EXPORT_BATCHES_PER_WINDOW - len(batches_in_window)
        ),
        "cooldown_until_utc": cooldown_until_utc,
    }


def _scan_completed_tasks_readonly(
    project_root: Path, window_tasks: int
) -> tuple[list[dict[str, Any]], list[int]]:
    """Read the latest ``window_tasks`` closed task files above the diff marker."""
    completed_dir = project_root / "tasks" / "completed"
    if not completed_dir.is_dir() or completed_dir.is_symlink():
        return [], []

    numbered: list[tuple[int, Path]] = []
    for path in completed_dir.glob("*.md"):
        if path.is_symlink() or not path.is_file():
            continue
        m = re.match(r"^(\d+)-", path.name)
        if m:
            numbered.append((int(m.group(1)), path))
    numbered.sort(key=lambda item: item[0], reverse=True)
    selected = numbered[:window_tasks]

    events: list[dict[str, Any]] = []
    task_ids: list[int] = []
    for tid, path in selected:
        task_ids.append(tid)
        raw = path.read_text(encoding="utf-8", errors="replace")
        body = raw.split(_DIFF_START_MARKER, 1)[0]
        rel = f"tasks/completed/{path.name}"
        seen_cats: set[str] = set()
        for line_no, line in enumerate(body.splitlines(), start=1):
            for pattern, category, severity, summary in _TASK_FRICTION_RULES:
                if category in seen_cats:
                    continue
                if pattern.search(line):
                    seen_cats.add(category)
                    events.append(
                        {
                            "ts": "",
                            "category": category,
                            "severity": severity,
                            "source": "completed_task_scan",
                            "task_id": str(tid),
                            "evidence_ref": f"{rel}:{line_no}",
                            "summary": summary,
                            "fingerprint": compute_fingerprint(
                                f"{rel}:{line_no}", summary
                            ),
                        }
                    )
    return events, sorted(task_ids)


def _scan_changelog_readonly(project_root: Path) -> list[dict[str, Any]]:
    """Scan the top 80 lines of CHANGELOG.md for fix/revert entries."""
    changelog = project_root / "CHANGELOG.md"
    if not changelog.is_file() or changelog.is_symlink():
        return []
    events: list[dict[str, Any]] = []
    lines = changelog.read_text(encoding="utf-8", errors="replace").splitlines()[:80]
    pattern = re.compile(r"\b(revert|hotfix|regression|fix:|fixed)\b", re.IGNORECASE)
    for line_no, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped.startswith("-"):
            continue
        if pattern.search(stripped):
            summary = scrub_secrets(stripped.lstrip("- ").strip())[:MAX_SUMMARY_CHARS]
            events.append(
                {
                    "ts": "",
                    "category": "workflow_friction",
                    "severity": "low",
                    "source": "changelog_scan",
                    "task_id": "",
                    "evidence_ref": f"CHANGELOG.md:{line_no}",
                    "summary": summary,
                    "fingerprint": compute_fingerprint(
                        f"CHANGELOG.md:{line_no}", summary
                    ),
                }
            )
            if len(events) >= 5:
                break
    return events


def build_retrospective_digest_data(
    project_root: Path,
    *,
    window_tasks: int = 7,
    include_changelog: bool = True,
    clock: Clock = default_utc_clock,
) -> dict[str, Any]:
    """Aggregate passive sensor JSONL, closed tasks, CHANGELOG, and export caps."""
    now_utc = clock().astimezone(timezone.utc)
    clamped_window = max(1, min(int(window_tasks), 20))

    passive_events, corrupt_friction = _read_jsonl_tolerant(
        project_root, FRICTION_LOG_FILENAME
    )
    export_records, corrupt_exports = _read_jsonl_tolerant(
        project_root, EXPORT_LOG_FILENAME
    )
    task_events, scanned_task_ids = _scan_completed_tasks_readonly(
        project_root, clamped_window
    )
    changelog_events = (
        _scan_changelog_readonly(project_root) if include_changelog else []
    )

    seen_passive_keys = {
        (str(e.get("category") or ""), str(e.get("evidence_ref") or ""))
        for e in passive_events
        if e.get("evidence_ref")
    }
    combined: list[dict[str, Any]] = list(passive_events)
    for ev in task_events:
        key = (str(ev.get("category") or ""), str(ev.get("evidence_ref") or ""))
        if key not in seen_passive_keys:
            combined.append(ev)
    combined.extend(changelog_events)

    grouped: dict[str, dict[str, Any]] = {}
    for ev in combined:
        cat = str(ev.get("category") or "workflow_friction")
        summary = str(ev.get("summary") or "").strip()
        ref = str(ev.get("evidence_ref") or "").strip()
        fp = str(ev.get("fingerprint") or "").strip() or compute_fingerprint(
            ref or cat, summary
        )
        sev = str(ev.get("severity") or "med").lower()
        sev_w = SEVERITY_WEIGHT.get(sev, 2)
        ts = str(ev.get("ts") or "")
        tid = str(ev.get("task_id") or "")

        bucket = grouped.get(fp)
        if bucket is None:
            grouped[fp] = {
                "fingerprint": fp,
                "category": cat,
                "severity": sev,
                "severity_weight": sev_w,
                "count": 1,
                "latest_ts": ts,
                "evidence_ref": ref,
                "summary": summary,
                "task_ids": [tid] if tid else [],
                "scope_hint": (
                    "systemic_candidate" if cat in SYSTEMIC_CATEGORIES else "local"
                ),
            }
        else:
            bucket["count"] += 1
            if sev_w > bucket["severity_weight"]:
                bucket["severity_weight"] = sev_w
                bucket["severity"] = sev
            if ts and ts > bucket["latest_ts"]:
                bucket["latest_ts"] = ts
            if not bucket["evidence_ref"] and ref:
                bucket["evidence_ref"] = ref
            if tid and tid not in bucket["task_ids"]:
                bucket["task_ids"].append(tid)

    ranked = sorted(
        grouped.values(),
        key=lambda item: (
            item["severity_weight"],
            item["count"],
            item["latest_ts"],
            item["fingerprint"],
        ),
        reverse=True,
    )[:MAX_DIGEST_FINDINGS]

    findings: list[dict[str, Any]] = []
    for idx, item in enumerate(ranked, start=1):
        findings.append(
            {
                "id": f"F{idx}",
                "fingerprint": item["fingerprint"],
                "category": item["category"],
                "severity": item["severity"],
                "count": item["count"],
                "evidence_ref": item["evidence_ref"],
                "summary": item["summary"],
                "task_ids": sorted(item["task_ids"]),
                "scope_hint": item["scope_hint"],
                "latest_ts": item["latest_ts"],
            }
        )

    session_window = (
        f"Tasks {scanned_task_ids[0]} to {scanned_task_ids[-1]}"
        if scanned_task_ids
        else "No completed tasks scanned"
    )
    cap_status = _compute_rate_cap_status(export_records, now_utc=now_utc)
    return {
        "generated_at_utc": format_utc_iso(now_utc),
        "date": now_utc.strftime("%Y-%m-%d"),
        "session_window": session_window,
        "window_tasks_scanned": len(scanned_task_ids),
        "passive_events_read": len(passive_events),
        "corrupt_lines_skipped": corrupt_friction,
        "corrupt_export_lines_skipped": corrupt_exports,
        "findings": findings,
        "export_cap_status": cap_status,
    }


def format_retrospective_digest(digest: Mapping[str, Any]) -> str:
    """Format a retrospective digest dictionary into the Markdown report schema."""
    cap = digest.get("export_cap_status") or {}
    lines = [
        f"### Retrospective Session Report: {digest.get('date', '')}",
        "",
        f"**Session Window:** {digest.get('session_window', 'N/A')}",
        (
            f"**Signals Read:** {digest.get('passive_events_read', 0)} passive events, "
            f"{digest.get('window_tasks_scanned', 0)} completed tasks, "
            f"{digest.get('corrupt_lines_skipped', 0)} corrupt lines skipped"
        ),
        (
            f"**HQ Export Budget (7d rolling):** "
            f"{cap.get('batches_in_last_7d', 0)}/{cap.get('max_batches_per_7d', MAX_EXPORT_BATCHES_PER_WINDOW)} "
            f"batches used ({cap.get('created_in_last_7d', 0)} issues created, "
            f"cap {cap.get('max_issues_per_retro', MAX_ISSUES_PER_RETRO)}/retro)"
            + (
                f"; cooldown until {cap['cooldown_until_utc']}"
                if cap.get("cooldown_until_utc") and cap.get("remaining_batches_7d", 0) == 0
                else ""
            )
        ),
        "",
    ]
    findings = digest.get("findings") or []
    if not findings:
        lines.append("No friction signals found in the current window.")
        return "\n".join(lines)

    lines.extend(
        [
            "| ID | Fingerprint | Category | Severity | Count | Scope Hint | Evidence Citation | Summary |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for row in findings:
        ref = row.get("evidence_ref") or "(none)"
        summary = str(row.get("summary") or "").replace("|", "/")
        lines.append(
            f"| {row['id']} | `{row['fingerprint']}` | `{row['category']}` | "
            f"{row['severity']} | {row['count']} | `{row['scope_hint']}` | "
            f"`{ref}` | {summary} |"
        )
    lines.append("")
    lines.append(
        "Propose only: review findings with the Manager before creating backlog tasks "
        "or calling `export_hq_sensor_issue`."
    )
    return "\n".join(lines)


def _render_issue_body(
    *,
    evidence_ref: str,
    fingerprint: str,
    downstream_project: str,
    session_window: str,
    downstream_version: str,
    retrospective_id: str,
    refinement_sketch: str,
    expected_impact: str,
    risk_level: str,
    dedup_search_url: str,
    manager_approved: bool,
    approval_timestamp: str,
    duplicate_check_confirmed: bool,
) -> str:
    """Render the mandatory 5-section HQ sensor issue Markdown body."""
    return "\n".join(
        [
            "## 1. Root-Cause Evidence",
            f"- **Evidence Citation:** `{evidence_ref}`",
            f"- **Fingerprint:** `{fingerprint}`",
            "",
            "## 2. Session Window & Downstream Version",
            f"- **Downstream Project:** `{downstream_project}`",
            f"- **Session Window:** {session_window}",
            f"- **Downstream Version:** `{downstream_version}`",
            f"- **Retrospective ID:** `{retrospective_id}`",
            "",
            "## 3. Proposed Refinement (Before -> After)",
            refinement_sketch,
            "",
            "## 4. Expected Impact & Risk Level",
            f"- **Expected Impact:** {expected_impact}",
            f"- **Risk Level:** {risk_level}",
            "",
            "## 5. Dedup Verification & Downstream Manager Approval",
            f"- **Dedup Search Link:** {dedup_search_url}",
            f"- **Duplicate Check Confirmed:** `{str(bool(duplicate_check_confirmed)).lower()}`",
            f"- **Downstream Manager Approved:** `{str(bool(manager_approved)).lower()}`",
            f"- **Approval Timestamp (UTC):** `{approval_timestamp or 'pending'}`",
            "",
        ]
    )


def _write_temp_body_file(
    project_root: Path, fingerprint: str, body: str
) -> tuple[Path, str]:
    """Create a unique 0600 workspace-local temp Markdown file for ``gh --body-file``."""
    sessions_dir = _validate_sessions_path(project_root, create=True)
    tmp_path = sessions_dir / f".tmp-hq-sensor-{fingerprint}-{uuid.uuid4().hex[:8]}.md"
    if tmp_path.is_symlink():
        raise PermissionError(f"Symlink refused for temp body file: {tmp_path}")
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    fd = os.open(str(tmp_path), flags, 0o600)
    try:
        try:
            os.fchmod(fd, 0o600)
        except OSError:
            pass
        data = body.encode("utf-8")
        view = memoryview(data)
        written = 0
        while written < len(view):
            written += os.write(fd, view[written:])
    finally:
        os.close(fd)
    rel_path = tmp_path.resolve().relative_to(project_root.resolve()).as_posix()
    return tmp_path, rel_path


def export_hq_sensor_issue_data(
    project_root: Path,
    *,
    hq_repo: str,
    downstream_project: str,
    retrospective_id: str,
    evidence_ref: str,
    short_finding: str,
    session_window: str,
    downstream_version: str,
    refinement_sketch: str,
    expected_impact: str,
    risk_level: str,
    manager_approved: bool = False,
    approval_timestamp: str = "",
    duplicate_check_confirmed: bool = False,
    dry_run: bool = True,
    env: Optional[Mapping[str, str]] = None,
    clock: Clock = default_utc_clock,
    gh_runner: GhRunner = default_gh_runner,
    timeout_s: float = DEFAULT_GH_TIMEOUT_S,
) -> dict[str, Any]:
    """Validate, dedup, rate-limit, and optionally export one HQ sensor GitHub issue."""
    environ = os.environ if env is None else env
    now_utc = clock().astimezone(timezone.utc)
    now_iso = format_utc_iso(now_utc)

    # 1. Single-governed HQ slug rule: never default to any hardcoded repository.
    target_repo = str(hq_repo or "").strip() or str(environ.get("CL_HQ_REPO") or "").strip()
    if not target_repo or not _REPO_SLUG_RE.match(target_repo) or ".." in target_repo:
        return {
            "status": "INVALID_PAYLOAD",
            "code": "HQ_REPO_REQUIRED",
            "message": "Provide a valid owner/repo target via hq_repo or CL_HQ_REPO.",
        }

    clean_project = str(downstream_project or "").strip()
    if not _PROJECT_SLUG_RE.match(clean_project):
        return {
            "status": "INVALID_PAYLOAD",
            "code": "INVALID_PROJECT_SLUG",
            "message": "downstream_project must match [A-Za-z0-9][A-Za-z0-9._-]{0,63}.",
        }

    clean_retro_id = str(retrospective_id or "").strip()
    if not _RETRO_ID_RE.match(clean_retro_id):
        return {
            "status": "INVALID_PAYLOAD",
            "code": "INVALID_RETROSPECTIVE_ID",
            "message": "retrospective_id must be a non-empty identifier.",
        }

    clean_ref = str(evidence_ref or "").strip()
    if not _EVIDENCE_REF_RE.match(clean_ref):
        return {
            "status": "INVALID_PAYLOAD",
            "code": "EVIDENCE_REF_REQUIRED",
            "message": "Bare reports are rejected: evidence_ref must be a concrete file:line citation.",
        }

    clean_finding = " ".join(scrub_secrets(str(short_finding or "")).split())
    clean_window = " ".join(scrub_secrets(str(session_window or "")).split())
    clean_version = " ".join(scrub_secrets(str(downstream_version or "")).split())
    clean_sketch = scrub_secrets(str(refinement_sketch or "")).strip()
    clean_impact = " ".join(scrub_secrets(str(expected_impact or "")).split())
    clean_risk = str(risk_level or "").strip()
    if (
        not clean_finding
        or not clean_window
        or not clean_version
        or not clean_sketch
        or not clean_impact
        or clean_risk not in VALID_RISK_LEVELS
    ):
        return {
            "status": "INVALID_PAYLOAD",
            "code": "TEMPLATE_FIELDS_REQUIRED",
            "message": (
                "All required template fields must be non-empty and risk_level "
                "must be one of Low, Med, High."
            ),
        }

    fingerprint = compute_fingerprint(clean_ref, clean_finding)
    title_prefix = f"[sensor:{clean_project}] {fingerprint} "
    max_finding_len = max(16, MAX_TITLE_CHARS - len(title_prefix))
    title = (title_prefix + clean_finding[:max_finding_len]).strip()
    query = urllib.parse.quote(f"is:issue is:open {fingerprint}")
    dedup_search_url = f"https://github.com/{target_repo}/issues?q={query}"

    clean_approval_ts = str(approval_timestamp or "").strip()
    approval_valid = bool(manager_approved is True) and (
        parse_utc_iso(clean_approval_ts) is not None
    )

    # 2. Enforce explicit downstream Manager approval before any non-dry-run action.
    if not dry_run and not approval_valid:
        return {
            "status": "GATE_BLOCKED",
            "code": "MANAGER_APPROVAL_REQUIRED",
            "message": (
                "Export blocked: downstream Manager approval (manager_approved=True "
                "and UTC ISO-8601 approval_timestamp) is required."
            ),
            "fingerprint": fingerprint,
            "dedup_search_url": dedup_search_url,
        }

    # 3. Read local export log first (refuses symlinks early before calling gh).
    export_records, corrupt_exports = _read_jsonl_tolerant(
        project_root, EXPORT_LOG_FILENAME
    )
    cap_status = _compute_rate_cap_status(
        export_records, now_utc=now_utc, retrospective_id=clean_retro_id
    )

    # 4. Run open-issue dedup search via injected GhRunner (fixed argv, shell=False).
    dedup_argv = [
        "gh",
        "issue",
        "list",
        "--repo",
        target_repo,
        "--state",
        "open",
        "--search",
        fingerprint,
        "--json",
        "number,title",
    ]
    dedup_rc, dedup_out, dedup_err = gh_runner(
        dedup_argv, project_root.resolve(), timeout_s
    )
    if dedup_rc != 0:
        err_msg = scrub_secrets((dedup_err or dedup_out or "gh issue list failed").strip())[:300]
        if not dry_run:
            _append_jsonl_secure(
                project_root,
                EXPORT_LOG_FILENAME,
                {
                    "ts": now_iso,
                    "action": "error",
                    "retrospective_id": clean_retro_id,
                    "hq_repo": target_repo,
                    "downstream_project": clean_project,
                    "fingerprint": fingerprint,
                    "title": title,
                    "evidence_ref": clean_ref,
                    "issue_url": "",
                    "existing_issue_number": None,
                    "reason": f"dedup_failed: {err_msg}",
                    "manager_approved": approval_valid,
                    "approval_timestamp": clean_approval_ts,
                    "duplicate_check_confirmed": bool(duplicate_check_confirmed),
                },
            )
        return {
            "status": "ERROR",
            "code": "GH_DEDUP_FAILED",
            "message": f"Dedup search failed (exit {dedup_rc}): {err_msg}",
            "fingerprint": fingerprint,
            "dedup_search_url": dedup_search_url,
        }

    try:
        parsed_matches = json.loads(dedup_out or "[]")
    except json.JSONDecodeError:
        parsed_matches = None
    if not isinstance(parsed_matches, list):
        return {
            "status": "ERROR",
            "code": "GH_DEDUP_INVALID_JSON",
            "message": "gh issue list returned non-list JSON.",
            "fingerprint": fingerprint,
            "dedup_search_url": dedup_search_url,
        }

    valid_matches = [m for m in parsed_matches if isinstance(m, dict)]
    if valid_matches:
        first = valid_matches[0]
        existing_num = first.get("number")
        existing_title = str(first.get("title") or "")
        existing_url = (
            f"https://github.com/{target_repo}/issues/{existing_num}"
            if existing_num is not None
            else dedup_search_url
        )
        if not dry_run:
            _append_jsonl_secure(
                project_root,
                EXPORT_LOG_FILENAME,
                {
                    "ts": now_iso,
                    "action": "skipped_duplicate",
                    "retrospective_id": clean_retro_id,
                    "hq_repo": target_repo,
                    "downstream_project": clean_project,
                    "fingerprint": fingerprint,
                    "title": title,
                    "evidence_ref": clean_ref,
                    "issue_url": existing_url,
                    "existing_issue_number": existing_num,
                    "reason": f"open issue #{existing_num} matched fingerprint",
                    "manager_approved": approval_valid,
                    "approval_timestamp": clean_approval_ts,
                    "duplicate_check_confirmed": bool(duplicate_check_confirmed),
                },
            )
        return {
            "status": "SKIPPED_DUPLICATE",
            "code": "OPEN_DUPLICATE_FOUND",
            "message": f"Skipped creation: open HQ issue #{existing_num} already matches {fingerprint}.",
            "fingerprint": fingerprint,
            "existing_issue_number": existing_num,
            "existing_issue_title": existing_title,
            "existing_issue_url": existing_url,
            "dedup_search_url": dedup_search_url,
        }

    # 5. Enforce local rate caps (<= 2 per retrospective, <= 1 exporting batch per 7d per project).
    if cap_status["retro_created"] >= MAX_ISSUES_PER_RETRO:
        if not dry_run:
            _append_jsonl_secure(
                project_root,
                EXPORT_LOG_FILENAME,
                {
                    "ts": now_iso,
                    "action": "skipped_rate_cap",
                    "retrospective_id": clean_retro_id,
                    "hq_repo": target_repo,
                    "downstream_project": clean_project,
                    "fingerprint": fingerprint,
                    "title": title,
                    "evidence_ref": clean_ref,
                    "issue_url": "",
                    "existing_issue_number": None,
                    "reason": "retro_cap_reached",
                    "manager_approved": approval_valid,
                    "approval_timestamp": clean_approval_ts,
                    "duplicate_check_confirmed": bool(duplicate_check_confirmed),
                },
            )
        return {
            "status": "RATE_CAP_REACHED",
            "code": "RETRO_CAP_REACHED",
            "message": (
                f"Retrospective {clean_retro_id} already exported "
                f"{cap_status['retro_created']}/{MAX_ISSUES_PER_RETRO} issues."
            ),
            "fingerprint": fingerprint,
            "rate_cap_status": cap_status,
        }

    if cap_status["other_batches_in_last_7d"] >= MAX_EXPORT_BATCHES_PER_WINDOW:
        if not dry_run:
            _append_jsonl_secure(
                project_root,
                EXPORT_LOG_FILENAME,
                {
                    "ts": now_iso,
                    "action": "skipped_rate_cap",
                    "retrospective_id": clean_retro_id,
                    "hq_repo": target_repo,
                    "downstream_project": clean_project,
                    "fingerprint": fingerprint,
                    "title": title,
                    "evidence_ref": clean_ref,
                    "issue_url": "",
                    "existing_issue_number": None,
                    "reason": "project_7day_cap_reached",
                    "manager_approved": approval_valid,
                    "approval_timestamp": clean_approval_ts,
                    "duplicate_check_confirmed": bool(duplicate_check_confirmed),
                },
            )
        return {
            "status": "RATE_CAP_REACHED",
            "code": "PROJECT_7DAY_CAP_REACHED",
            "message": (
                "Project already exported a retrospective batch within the rolling "
                f"7-day window (cooldown until {cap_status['cooldown_until_utc']})."
            ),
            "fingerprint": fingerprint,
            "rate_cap_status": cap_status,
        }

    body = _render_issue_body(
        evidence_ref=clean_ref,
        fingerprint=fingerprint,
        downstream_project=clean_project,
        session_window=clean_window,
        downstream_version=clean_version,
        retrospective_id=clean_retro_id,
        refinement_sketch=clean_sketch,
        expected_impact=clean_impact,
        risk_level=clean_risk,
        dedup_search_url=dedup_search_url,
        manager_approved=approval_valid,
        approval_timestamp=clean_approval_ts,
        duplicate_check_confirmed=bool(duplicate_check_confirmed),
    )

    # 6. Return full preview on dry_run=True without creating or mutating export history.
    if dry_run:
        return {
            "status": "DRY_RUN_READY",
            "code": "DRY_RUN_PREVIEW",
            "message": "Dry-run preview passed validation, dedup, and rate-cap checks.",
            "hq_repo": target_repo,
            "title": title,
            "fingerprint": fingerprint,
            "dedup_search_url": dedup_search_url,
            "approval_valid": approval_valid,
            "duplicate_check_confirmed": bool(duplicate_check_confirmed),
            "corrupt_export_lines_skipped": corrupt_exports,
            "rate_cap_status": cap_status,
            "body_preview": body,
        }

    # 7. Require explicit Manager confirmation of provisional zero-match dedup search.
    if duplicate_check_confirmed is not True:
        return {
            "status": "GATE_BLOCKED",
            "code": "DUPLICATE_CONFIRMATION_REQUIRED",
            "message": (
                "Zero open matches is provisional due to GitHub search index delay; "
                "downstream Manager must confirm duplicate_check_confirmed=True."
            ),
            "fingerprint": fingerprint,
            "dedup_search_url": dedup_search_url,
            "title": title,
        }

    # 8. Write workspace-local 0600 temp --body-file, invoke gh issue create, clean up in finally.
    tmp_path, rel_body_file = _write_temp_body_file(project_root, fingerprint, body)
    try:
        create_argv = [
            "gh",
            "issue",
            "create",
            "--repo",
            target_repo,
            "--title",
            title,
            "--body-file",
            rel_body_file,
        ]
        create_rc, create_out, create_err = gh_runner(
            create_argv, project_root.resolve(), timeout_s
        )
    finally:
        if tmp_path.exists() and not tmp_path.is_symlink():
            tmp_path.unlink()

    if create_rc != 0:
        err_msg = scrub_secrets(
            (create_err or create_out or "gh issue create failed").strip()
        )[:300]
        _append_jsonl_secure(
            project_root,
            EXPORT_LOG_FILENAME,
            {
                "ts": now_iso,
                "action": "error",
                "retrospective_id": clean_retro_id,
                "hq_repo": target_repo,
                "downstream_project": clean_project,
                "fingerprint": fingerprint,
                "title": title,
                "evidence_ref": clean_ref,
                "issue_url": "",
                "existing_issue_number": None,
                "reason": f"create_failed: {err_msg}",
                "manager_approved": True,
                "approval_timestamp": clean_approval_ts,
                "duplicate_check_confirmed": True,
            },
        )
        return {
            "status": "ERROR",
            "code": "GH_CREATE_FAILED",
            "message": f"gh issue create failed (exit {create_rc}): {err_msg}",
            "fingerprint": fingerprint,
            "title": title,
        }

    url_match = re.search(r"https://github\.com/\S+", create_out or "")
    issue_url = url_match.group(0) if url_match else (create_out or "").strip()
    _append_jsonl_secure(
        project_root,
        EXPORT_LOG_FILENAME,
        {
            "ts": now_iso,
            "action": "created",
            "retrospective_id": clean_retro_id,
            "hq_repo": target_repo,
            "downstream_project": clean_project,
            "fingerprint": fingerprint,
            "title": title,
            "evidence_ref": clean_ref,
            "issue_url": issue_url,
            "existing_issue_number": None,
            "reason": "created",
            "manager_approved": True,
            "approval_timestamp": clean_approval_ts,
            "duplicate_check_confirmed": True,
        },
    )
    return {
        "status": "CREATED",
        "code": "ISSUE_CREATED",
        "message": f"Created HQ sensor issue: {issue_url}",
        "hq_repo": target_repo,
        "title": title,
        "fingerprint": fingerprint,
        "issue_url": issue_url,
        "dedup_search_url": dedup_search_url,
    }


def format_export_result(result: Mapping[str, Any]) -> str:
    """Render a deterministic string response for the MCP tool caller."""
    status = str(result.get("status") or "ERROR")
    code = str(result.get("code") or "")
    message = str(result.get("message") or "")
    lines = [f"[{status}] ({code}) {message}"]
    if result.get("fingerprint"):
        lines.append(f"Fingerprint: `{result['fingerprint']}`")
    if result.get("title"):
        lines.append(f"Title: `{result['title']}`")
    if result.get("issue_url"):
        lines.append(f"Issue URL: {result['issue_url']}")
    if result.get("existing_issue_url"):
        lines.append(f"Existing Issue: {result['existing_issue_url']}")
    if result.get("dedup_search_url"):
        lines.append(f"Dedup Search: {result['dedup_search_url']}")
    if result.get("body_preview"):
        lines.append("")
        lines.append("--- Body Preview ---")
        lines.append(str(result["body_preview"]))
    return "\n".join(lines)

"""Clean-room brain_turn v2 relay client over brain-viewer API v2.

Routes ``brain_turn`` when ``mode == "relay"`` directly to the live loopback
``brain-viewer`` daemon (default ``http://127.0.0.1:8110``) using Bearer
token authentication, SSE streaming at ``GET /api/events?session_id=...``,
authoritative turn polling at ``GET /api/sessions/{sid}/turns/{turn_id}``,
and server-side provenance-gated handoff export at
``POST /api/sessions/{sid}/relay/export``.

This module is intentionally decoupled from the retired automatic provider
path, JEV routing, Responses API replay, and JSONL conversation transcripts.
All network and time primitives are injectable for offline deterministic
testing.
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import threading
import time
from typing import Any, Callable, Iterable, Iterator, Mapping, Optional
from urllib.parse import urlsplit
import uuid

import httpx

DEFAULT_BRAIN_VIEWER_URL = "http://127.0.0.1:8110"
DEFAULT_RELAY_TIMEOUT_S = 900.0
DEFAULT_RELAY_MAX_PROMPT_CHARS = 400_000
LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})
SSE_READ_TIMEOUT_CAP_S = 25.0
SSE_STREAM_POLL_INTERVAL_S = 15.0
POLL_BACKOFF_INITIAL_S = 0.5
POLL_BACKOFF_MAX_S = 2.0
TERMINAL_TURN_STATUSES = frozenset({"done", "cancelled", "error"})
PAYLOAD_STATE_FILENAME = "relay-payload-state.json"
PAYLOAD_STATE_SCHEMA_VERSION = 1
PAYLOAD_STATE_MAX_SESSIONS = 16
PAYLOAD_STATE_MAX_PATHS = 64
PAYLOAD_STATE_MAX_BYTES = 262_144
COMPACTION_USAGE_DROP_RATIO = 0.85
COMPACTION_USAGE_DROP_MIN_TOKENS = 2000
_PAYLOAD_STATE_LOCK = threading.RLock()
_VERDICT_LINE_RE = re.compile(r"^\s*VERDICT:\s*(QA_PASSED|QA_REJECTED)\s*$")
_FENCE_LINE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
_TASK_PATH_SEGMENT_RE = re.compile(
    r"^tasks/(?:backlog|in-progress|qa|completed|archive)/0*(\d+)(?:-|\.)"
)


class RelayConfigError(RuntimeError):
    """Raised when relay configuration fails closed before network I/O."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass(frozen=True)
class RelayConfig:
    """Validated loopback configuration for one brain_turn v2 relay call."""

    base_url: str
    token: str
    token_source: str
    timeout_s: float
    max_prompt_chars: int


def _default_token_path() -> Path:
    """Return the default 0600 token path under the current user's config dir."""
    return Path.home() / ".config" / "opencode" / "brain-viewer-relay.token"


def validate_loopback_base_url(raw_url: str) -> str:
    """Validate that the brain-viewer URL points strictly to local loopback.

    Refuses non-loopback hosts, malformed ports/IPv6 brackets, embedded
    credentials, non-HTTP(S) schemes, query strings, or fragments so
    Bearer secrets can never leave localhost or leak via error messages.
    """
    cleaned = (raw_url or "").strip().rstrip("/")
    if not cleaned:
        cleaned = DEFAULT_BRAIN_VIEWER_URL
    try:
        parsed = urlsplit(cleaned)
        host = (parsed.hostname or "").lower()
        port = parsed.port
    except ValueError as exc:
        raise RelayConfigError(
            "RELAY_NON_LOOPBACK_URL",
            "BRAIN_VIEWER_URL is malformed; expected a direct loopback http(s) origin.",
        ) from exc
    bad_port = port is not None and not (1 <= port <= 65535)
    if (
        parsed.scheme not in {"http", "https"}
        or parsed.username is not None
        or parsed.password is not None
        or host not in LOOPBACK_HOSTS
        or bad_port
        or parsed.query
        or parsed.fragment
    ):
        safe_desc = f"{parsed.scheme or '<no-scheme>'}://{host or '<no-host>'}"
        raise RelayConfigError(
            "RELAY_NON_LOOPBACK_URL",
            (
                "BRAIN_VIEWER_URL must be a direct loopback http(s) origin "
                f"(127.0.0.1, localhost, or ::1); refused: {safe_desc}"
            ),
        )
    return cleaned


def load_relay_token(env: Mapping[str, str]) -> tuple[str, str]:
    """Resolve the Bearer token from env or a 0600 non-symlink file.

    Precedence: ``BRAIN_VIEWER_TOKEN`` env var, then
    ``BRAIN_VIEWER_TOKEN_FILE`` (or default
    ``~/.config/opencode/brain-viewer-relay.token``). Fails closed on
    missing files, symlinks, or group/world-readable POSIX modes.
    """
    raw_env = (env.get("BRAIN_VIEWER_TOKEN") or "").strip()
    if raw_env:
        return raw_env, "env:BRAIN_VIEWER_TOKEN"

    raw_path = (env.get("BRAIN_VIEWER_TOKEN_FILE") or "").strip()
    token_path = Path(raw_path).expanduser() if raw_path else _default_token_path()

    # Refuse symlinks before stat/open so an attacker cannot redirect reads.
    if token_path.is_symlink():
        raise RelayConfigError(
            "RELAY_TOKEN_PERMISSIONS",
            f"Refusing symlink relay token file: {token_path}",
        )
    if not token_path.exists() or not token_path.is_file():
        raise RelayConfigError(
            "RELAY_TOKEN_MISSING",
            (
                f"Relay Bearer token file not found at {token_path}. Mint one with: "
                "uv run python brain-viewer/server.py --create-token brain-bridge-v2 "
                f"--token-scopes read,chat,relay --out-file {token_path}"
            ),
        )
    try:
        st = os.stat(token_path)
    except OSError as exc:
        raise RelayConfigError(
            "RELAY_TOKEN_MISSING",
            f"Unable to stat relay token file {token_path}: {exc}",
        ) from exc

    # Require owner-only access (no group or other read/write/exec bits).
    if stat.S_IMODE(st.st_mode) & 0o077 != 0:
        raise RelayConfigError(
            "RELAY_TOKEN_PERMISSIONS",
            (
                f"Relay token file {token_path} has overly permissive mode "
                f"{oct(stat.S_IMODE(st.st_mode))}; chmod 600 required."
            ),
        )

    try:
        secret = token_path.read_text(encoding="utf-8").strip()
    except (OSError, UnicodeDecodeError) as exc:
        raise RelayConfigError(
            "RELAY_TOKEN_MISSING",
            f"Unable to read relay token file {token_path}: {exc}",
        ) from exc

    if not secret:
        raise RelayConfigError(
            "RELAY_TOKEN_MISSING",
            f"Relay token file {token_path} is empty.",
        )
    return secret, f"file:{token_path}"


def _parse_positive_float(raw: Optional[str], default: float, env_name: str) -> float:
    """Parse a positive finite float env var, failing closed on bad values."""
    if raw is None or not str(raw).strip():
        return default
    try:
        val = float(str(raw).strip())
    except ValueError as exc:
        raise RelayConfigError(
            "RELAY_CONFIG_INVALID", f"{env_name} must be a positive number"
        ) from exc
    if not (val > 0.0) or val == float("inf"):
        raise RelayConfigError(
            "RELAY_CONFIG_INVALID", f"{env_name} must be a positive finite number"
        )
    return val


def _parse_positive_int(raw: Optional[str], default: int, env_name: str) -> int:
    """Parse a positive integer env var, failing closed on bad values."""
    if raw is None or not str(raw).strip():
        return default
    try:
        val = int(str(raw).strip())
    except ValueError as exc:
        raise RelayConfigError(
            "RELAY_CONFIG_INVALID", f"{env_name} must be a positive integer"
        ) from exc
    if val <= 0:
        raise RelayConfigError(
            "RELAY_CONFIG_INVALID", f"{env_name} must be a positive integer"
        )
    return val


def load_relay_config(env: Optional[Mapping[str, str]] = None) -> RelayConfig:
    """Load and validate all relay v2 settings from environment and disk."""
    environ = os.environ if env is None else env
    base_url = validate_loopback_base_url(
        environ.get("BRAIN_VIEWER_URL", DEFAULT_BRAIN_VIEWER_URL)
    )
    token, token_source = load_relay_token(environ)
    timeout_s = _parse_positive_float(
        environ.get("BRAIN_RELAY_TIMEOUT_S"),
        DEFAULT_RELAY_TIMEOUT_S,
        "BRAIN_RELAY_TIMEOUT_S",
    )
    max_prompt_chars = _parse_positive_int(
        environ.get("BRAIN_RELAY_MAX_PROMPT_CHARS"),
        DEFAULT_RELAY_MAX_PROMPT_CHARS,
        "BRAIN_RELAY_MAX_PROMPT_CHARS",
    )
    return RelayConfig(
        base_url=base_url,
        token=token,
        token_source=token_source,
        timeout_s=timeout_s,
        max_prompt_chars=max_prompt_chars,
    )


def iter_sse_events(lines: Iterable[str]) -> Iterator[tuple[str, str]]:
    """Parse WHATWG text/event-stream lines into (event_name, data) pairs.

    Comments (leading ':') are ignored, multi-line ``data:`` fields join
    with ``\\n``, and blank lines dispatch each buffered event.
    """
    event_name = "message"
    data_lines: list[str] = []
    for raw_line in lines:
        line = raw_line.rstrip("\r\n")
        if not line:
            if data_lines:
                yield event_name, "\n".join(data_lines)
            event_name = "message"
            data_lines = []
            continue
        if line.startswith(":"):
            continue
        field, sep, value = line.partition(":")
        if sep and value.startswith(" "):
            value = value[1:]
        if field == "event":
            event_name = value or "message"
        elif field == "data":
            data_lines.append(value)
    if data_lines:
        yield event_name, "\n".join(data_lines)


def _redact_secret(text: str, secret: Optional[str]) -> str:
    """Ensure a raw Bearer token never leaks into diagnostics or output."""
    if not secret or not text:
        return text
    return text.replace(secret, "[REDACTED_TOKEN]")


def _record_passive_relay_friction(
    project_root: Optional[Path],
    *,
    category: str,
    summary: str,
    task_id: Optional[str] = None,
    token: Optional[str] = None,
    gmtime_fn: Callable[[], time.struct_time] = time.gmtime,
) -> None:
    """Append one fail-soft relay friction event under tasks/.sessions.

    Never raises. Refuses symlink escapes, writes the JSONL log with
    ``O_NOFOLLOW`` and mode ``0600``, and redacts the relay Bearer token
    from the stored summary before fingerprinting.
    """
    try:
        if project_root is None:
            return
        root = Path(project_root).resolve()
        tasks_dir = root / "tasks"
        sessions_dir = tasks_dir / ".sessions"
        log_path = sessions_dir / "friction-sensors.jsonl"
        # Refuse any symlink in the sensor path before creating or opening files.
        for candidate in (tasks_dir, sessions_dir, log_path):
            if candidate.is_symlink():
                return
        if not tasks_dir.is_dir():
            return
        sessions_dir.mkdir(mode=0o700, exist_ok=True)
        for candidate in (tasks_dir, sessions_dir, log_path):
            if candidate.is_symlink():
                return
        sessions_dir.resolve().relative_to(root)
        cleaned = _redact_secret(str(summary or ""), token)
        cleaned = " ".join(cleaned.split())[:280]
        if not cleaned:
            return
        clean_task = re.sub(r"[^0-9]", "", str(task_id or ""))[:12]
        digest = hashlib.sha256(cleaned.encode("utf-8")).hexdigest()[:12]
        record = {
            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", gmtime_fn()),
            "event_id": f"fric_{digest}",
            "category": str(category or "workflow_friction"),
            "severity": "high" if category in {"relay_pause", "relay_timeout"} else "med",
            "source": "relay_v2",
            "task_id": clean_task,
            "evidence_ref": "",
            "summary": cleaned,
            "fingerprint": f"fp_{digest}",
            "details": {},
        }
        payload = (json.dumps(record, ensure_ascii=False) + "\n").encode("utf-8")
        flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW
        fd = os.open(str(log_path), flags, 0o600)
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
    except Exception:
        return


# Strict line-anchored handoff pointer header echoed by Hands on follow-up turns.
_HANDOFF_ID_RE = re.compile(
    r"(?mi)^[ \t]*Handoff-ID:[ \t]*(hoff_[A-Za-z0-9_-]{1,64})[ \t]*$"
)


def extract_handoff_id(user_prompt: str) -> Optional[str]:
    """Extract a validated relay handoff_id from the raw caller user_prompt.

    Inspects ONLY the raw caller prompt (before task/context attachments) so
    historical Handoff-ID lines quoted inside task files or diffs never fire
    accidental /relay/ack calls.
    """
    if not isinstance(user_prompt, str) or not user_prompt:
        return None
    match = _HANDOFF_ID_RE.search(user_prompt)
    return match.group(1) if match else None


def _sha256_short(text: str) -> str:
    """Return the first 32 hex chars of SHA-256 for one attachment body.

    Matches the existing relay ``diff_hash`` width used by ``/relay/ack``.
    """
    return hashlib.sha256(str(text or "").encode("utf-8")).hexdigest()[:32]


def _env_truthy(raw: Optional[str]) -> bool:
    """Return True for common truthy environment spellings."""
    return str(raw or "").strip().lower() in {"1", "true", "yes", "on"}


def _is_review_turn(user_prompt: str, stage: Optional[str]) -> bool:
    """Return True only when this turn targets the Code Reviewer seat.

    An explicit ``stage`` is authoritative so a QA or planning prompt that
    casually mentions Code Reviewer can never trigger review deduplication.
    """
    clean_stage = str(stage or "").strip().lower()
    if clean_stage:
        return clean_stage == "review"
    lowered = str(user_prompt or "").lower()
    if "[code reviewer]" in lowered:
        return "[qa engineer]" not in lowered
    return (
        "code reviewer" in lowered
        and "qa engineer" not in lowered
        and "adversarial" not in lowered
    )


def _is_unavailable_candidate(path: str, text: str) -> bool:
    """Return True when either the path label or body is an unavailable stub.

    ``_path_candidates`` keeps the requested path in ``path``. The
    ``[unavailable: ...]`` notice may sit in ``text`` or, for inline stubs,
    in ``open_line`` while ``text`` is empty. Compose copies that notice into
    the attachment body, so both path and body must be checked before hashing
    or deduplicating any attachment.
    """
    return (
        str(path or "").lstrip().startswith("[unavailable:")
        or str(text or "").lstrip().startswith("[unavailable:")
    )


def _is_qa_stage_eligible(user_prompt: str, stage: Optional[str]) -> bool:
    """Return True when a turn may persist ``qa_passed=True`` for review reuse.

    An explicit non-QA ``stage`` (such as ``plan`` or ``closure``) must never
    arm QA-to-review deduplication even if its reply quotes ``VERDICT: QA_PASSED``.
    """
    clean_stage = str(stage or "").strip().lower()
    if clean_stage:
        return clean_stage == "qa"
    return not _is_review_turn(user_prompt, stage)


def _reply_has_qa_passed(reply_text: str) -> bool:
    """Return True when the final non-fenced VERDICT line is QA_PASSED.

    Ignores VERDICT literals inside fenced code examples and checks only the
    last verdict line so prose quoting a prior rejection cannot misclassify.
    """
    in_fence = False
    fence_char = ""
    fence_len = 0
    last_verdict = ""
    for line in str(reply_text or "").splitlines():
        m_fence = _FENCE_LINE_RE.match(line)
        if m_fence:
            run = m_fence.group(1)
            if not in_fence:
                in_fence = True
                fence_char = run[0]
                fence_len = len(run)
            elif run[0] == fence_char and len(run) >= fence_len and not line[m_fence.end():].strip():
                in_fence = False
            continue
        if in_fence:
            continue
        m_verdict = _VERDICT_LINE_RE.match(line)
        if m_verdict:
            last_verdict = m_verdict.group(1)
    return last_verdict == "QA_PASSED"


def _extract_session_signals(
    session_doc: Optional[Mapping[str, Any]],
) -> dict[str, Any]:
    """Extract session identity, usage token count, and compaction markers."""
    doc = session_doc if isinstance(session_doc, Mapping) else {}
    meta = doc.get("meta") if isinstance(doc.get("meta"), Mapping) else {}
    usage = meta.get("usage") if isinstance(meta.get("usage"), Mapping) else {}
    raw_used = usage.get("used")
    usage_used = (
        int(raw_used)
        if isinstance(raw_used, int) and not isinstance(raw_used, bool) and raw_used > 0
        else None
    )
    compaction_fields = {
        key: meta.get(key)
        for key in ("compaction_epoch", "compaction_count", "compacted_at", "context_reset_at")
        if meta.get(key) is not None
    }
    compaction_marker = (
        json.dumps(compaction_fields, sort_keys=True, ensure_ascii=True)
        if compaction_fields
        else ""
    )
    return {
        "session_id": str(doc.get("session_id") or "").strip(),
        "acp_session_id": str(doc.get("acp_session_id") or "").strip(),
        "usage_used": usage_used,
        "compaction_marker": compaction_marker,
    }


def _is_active_task_context_path(path_label: str, task_id: Optional[str]) -> bool:
    """Return True when a context path names the active task working file."""
    path_part = str(path_label or "").split("#L", 1)[0]
    match = _TASK_PATH_SEGMENT_RE.match(path_part)
    if not match:
        return False
    wanted = str(task_id or "").strip().lstrip("0") or "0"
    found = match.group(1).lstrip("0") or "0"
    return found == wanted


def _payload_path_has_symlink(project_root: Path) -> bool:
    """Return True when any payload-state path component is a symlink."""
    tasks_dir = project_root / "tasks"
    sessions_dir = tasks_dir / ".sessions"
    state_path = sessions_dir / PAYLOAD_STATE_FILENAME
    for candidate in (tasks_dir, sessions_dir, state_path):
        if candidate.is_symlink():
            return True
    return False


def _safe_payload_state_path(project_root: Path) -> Optional[Path]:
    """Return the payload-state path, or None when a symlink would be followed."""
    try:
        root = Path(project_root)
        if _payload_path_has_symlink(root):
            return None
        tasks_dir = root / "tasks"
        if not tasks_dir.is_dir():
            return None
        return tasks_dir / ".sessions" / PAYLOAD_STATE_FILENAME
    except OSError:
        return None


def _load_payload_document(project_root: Path) -> Optional[dict[str, Any]]:
    """Read the hash-only payload document, or None when it is unsafe or corrupt."""
    state_path = _safe_payload_state_path(project_root)
    if state_path is None or not state_path.exists():
        return None
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(str(state_path), flags)
    except OSError:
        return None
    try:
        chunks: list[bytes] = []
        remaining = PAYLOAD_STATE_MAX_BYTES + 1
        while remaining > 0:
            piece = os.read(fd, min(65536, remaining))
            if not piece:
                break
            chunks.append(piece)
            remaining -= len(piece)
        raw = b"".join(chunks)
    except OSError:
        return None
    finally:
        os.close(fd)
    if len(raw) > PAYLOAD_STATE_MAX_BYTES:
        return None
    try:
        doc = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return None
    if not isinstance(doc, dict):
        return None
    if doc.get("schema_version") != PAYLOAD_STATE_SCHEMA_VERSION:
        return None
    sessions = doc.get("sessions")
    if not isinstance(sessions, dict):
        return None
    return doc


def _load_payload_state(project_root: Path, session_id: str) -> Optional[dict[str, Any]]:
    """Load one session's hash-only payload snapshot. Never raises."""
    try:
        doc = _load_payload_document(Path(project_root))
        if doc is None:
            return None
        entry = doc.get("sessions", {}).get(str(session_id))
        return entry if isinstance(entry, dict) else None
    except (OSError, ValueError, TypeError):
        return None


def _prune_payload_entry(entry: dict[str, Any]) -> dict[str, Any]:
    """Bound one session entry so the state file cannot grow without limit."""
    cleaned = dict(entry)
    paths = cleaned.get("paths")
    if isinstance(paths, dict) and len(paths) > PAYLOAD_STATE_MAX_PATHS:
        kept = list(paths.items())[:PAYLOAD_STATE_MAX_PATHS]
        cleaned["paths"] = dict(kept)
    return cleaned


def _save_payload_state(project_root: Path, session_id: str, entry: dict[str, Any]) -> bool:
    """Atomically persist one session snapshot. Fail-soft and never raises."""
    try:
        root = Path(project_root)
        with _PAYLOAD_STATE_LOCK:
            # Refuse symlink components before creating or replacing the state file.
            if _payload_path_has_symlink(root):
                return False
            tasks_dir = root / "tasks"
            if not tasks_dir.is_dir() or tasks_dir.is_symlink():
                return False
            sessions_dir = tasks_dir / ".sessions"
            sessions_dir.mkdir(mode=0o700, exist_ok=True)
            if _payload_path_has_symlink(root):
                return False
            state_path = sessions_dir / PAYLOAD_STATE_FILENAME
            doc = _load_payload_document(root)
            sessions: dict[str, Any] = {}
            if isinstance(doc, dict) and isinstance(doc.get("sessions"), dict):
                sessions = dict(doc["sessions"])
            stored = _prune_payload_entry(dict(entry))
            stored["session_id"] = str(session_id)
            stored["updated_at_ms"] = int(time.time() * 1000)
            sessions[str(session_id)] = stored
            if len(sessions) > PAYLOAD_STATE_MAX_SESSIONS:
                ordered = sorted(
                    sessions.items(),
                    key=lambda item: int(item[1].get("updated_at_ms") or 0)
                    if isinstance(item[1], dict)
                    else 0,
                )
                sessions = dict(ordered[-PAYLOAD_STATE_MAX_SESSIONS:])
            payload = json.dumps(
                {"schema_version": PAYLOAD_STATE_SCHEMA_VERSION, "sessions": sessions},
                ensure_ascii=True,
                sort_keys=True,
            ).encode("utf-8")
            if len(payload) > PAYLOAD_STATE_MAX_BYTES:
                return False
            tmp_path = sessions_dir / f".{PAYLOAD_STATE_FILENAME}.{uuid.uuid4().hex}.tmp"
            flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
            fd = os.open(str(tmp_path), flags, 0o600)
            try:
                try:
                    try:
                        os.fchmod(fd, 0o600)
                    except OSError:
                        pass
                    view = memoryview(payload)
                    written = 0
                    while written < len(view):
                        written += os.write(fd, view[written:])
                    os.fsync(fd)
                finally:
                    os.close(fd)
                os.replace(str(tmp_path), str(state_path))
            except Exception:
                # Remove any partially written temp file so tasks/.sessions/ never accumulates orphans.
                try:
                    tmp_path.unlink(missing_ok=True)
                except OSError:
                    pass
                return False
            try:
                os.chmod(str(state_path), 0o600)
            except OSError:
                pass
            return True
    except Exception:
        return False


def compose_relay_prompt(
    *,
    user_prompt: str,
    project_root: str,
    task_id: Optional[str],
    include_bundle: bool,
    include_diff: bool,
    context_paths: Optional[list[str]],
    max_prompt_chars: int,
    task_candidate_fn: Callable[..., Optional[dict[str, Any]]],
    diff_candidate_fn: Callable[..., Optional[dict[str, Any]]],
    path_candidates_fn: Callable[..., list[dict[str, Any]]],
    qa_like_fn: Callable[[object], bool],
    stage: Optional[str] = None,
    prior_payload_state: Optional[Mapping[str, Any]] = None,
    current_session: Optional[Mapping[str, Any]] = None,
    force_attach: bool = False,
    compacted: bool = False,
) -> tuple[str, dict[str, Any]]:
    """Build the outbound Brain ACP Chat prompt without legacy bundle spam.

    Priority order under ``max_prompt_chars``:
    1. ``user_prompt`` (always preserved first)
    2. Factual Git Diff (explicit ``include_diff=True`` or QA/review failsafe)
    3. Explicitly requested ``context_paths``
    4. Task working file (when ``include_bundle=True`` and ``task_id`` is set)

    On a Code Reviewer turn that follows ``QA_PASSED`` in the same session,
    unchanged attachments are replaced by compact hash-match references.
    Any invalidation falls back to the full payload. ``diff_hash`` is always
    computed from the real explicit diff body so ``/relay/ack`` stays stable.
    """
    base_prompt = str(user_prompt or "")
    candidates: list[dict[str, Any]] = []
    diff_hash: Optional[str] = None
    actual_diff_hash: Optional[str] = None
    diff_text = ""

    # Priority 1: Factual Git Diff for QA/Review turns or explicit include_diff.
    if task_id:
        failsafe = (not include_diff) and bool(qa_like_fn(base_prompt))
        if include_diff or failsafe:
            diff_cand = diff_candidate_fn(task_id, project_root=project_root)
            if diff_cand is not None:
                diff_text = str(diff_cand.get("text") or "")
                candidates.append(
                    {
                        "slot": "failsafe" if failsafe else "diff",
                        "path": str(diff_cand.get("path") or f"task-{task_id}-diff"),
                        "text": diff_text,
                    }
                )
                # Hash only the explicit include_diff body; whitespace-only diffs stay unhashed.
                if include_diff and diff_text.strip():
                    diff_hash = _sha256_short(diff_text)
                # Hash only a real diff body. An unavailable path label or body must not become a reuse key.
                if diff_text.strip() and not _is_unavailable_candidate(
                    str(diff_cand.get("path") or ""), diff_text
                ):
                    actual_diff_hash = _sha256_short(diff_text)

    # Priority 2: Server-injected explicit context_paths slices/files.
    if context_paths:
        try:
            for pcand in path_candidates_fn(context_paths, project_root=project_root):
                path_label = str(pcand.get("path") or "context")
                path_text = str(pcand.get("text") or "")
                # Inline unavailable candidates keep the notice in open_line and leave text empty.
                # Surface that notice so the stub is visible and never hashed as a real file body.
                if not path_text.strip():
                    open_line = str(pcand.get("open_line") or "")
                    if _is_unavailable_candidate(path_label, open_line):
                        path_text = open_line
                candidates.append(
                    {
                        "slot": "paths",
                        "path": path_label,
                        "text": path_text,
                    }
                )
        except OSError:
            pass

    # Priority 3: Task working file (stripped of diff) when include_bundle is True.
    if include_bundle and task_id:
        task_cand = task_candidate_fn(task_id, project_root=project_root)
        if task_cand is not None:
            marker_hint = f"[task-file {str(task_id).strip()}:"
            if marker_hint not in base_prompt:
                candidates.append(
                    {
                        "slot": "task",
                        "path": str(task_cand.get("path") or f"task-{task_id}"),
                        "text": str(task_cand.get("text") or ""),
                    }
                )

    dedup_applied = False
    dedup_reason = "not_review_turn"
    deduped_slots: list[str] = []
    chars_saved = 0
    prior = prior_payload_state if isinstance(prior_payload_state, Mapping) else None

    # Fail-closed invalidation order. Any hit keeps the full payload.
    if force_attach:
        dedup_reason = "force_attach"
    elif not _is_review_turn(base_prompt, stage):
        dedup_reason = "not_review_turn"
    elif compacted:
        dedup_reason = "explicit_compaction_boundary"
    elif prior is None or not prior.get("qa_passed"):
        dedup_reason = "no_prior_qa_passed"
    elif not task_id or str(prior.get("task_id") or "").strip() != str(task_id).strip():
        dedup_reason = "task_mismatch"
    else:
        cur = _extract_session_signals(current_session)
        prior_sid = str(prior.get("session_id") or "").strip()
        prior_acp = str(prior.get("acp_session_id") or "").strip()
        # Fail closed when the current Brain or ACP identity clears or changes.
        if prior_sid and cur["session_id"] != prior_sid:
            dedup_reason = "session_switched"
        elif prior_acp != cur["acp_session_id"]:
            dedup_reason = "acp_session_switched"
        elif str(prior.get("compaction_marker") or "") != cur["compaction_marker"]:
            dedup_reason = "compaction_boundary"
        elif (
            isinstance(prior.get("usage_used"), int)
            and cur["usage_used"] is not None
            and (
                cur["usage_used"] < int(prior["usage_used"] * COMPACTION_USAGE_DROP_RATIO)
                or (prior["usage_used"] - cur["usage_used"]) >= COMPACTION_USAGE_DROP_MIN_TOKENS
            )
        ):
            dedup_reason = "usage_drop_compaction"
        else:
            prior_diff = prior.get("diff") if isinstance(prior.get("diff"), Mapping) else None
            diff_invalid = False
            if actual_diff_hash:
                if prior_diff is None or not prior_diff.get("hash"):
                    dedup_reason = "diff_changed"
                    diff_invalid = True
                elif prior_diff.get("truncated"):
                    dedup_reason = "prior_truncated"
                    diff_invalid = True
                elif prior_diff.get("hash") != actual_diff_hash:
                    dedup_reason = "diff_changed"
                    diff_invalid = True
            elif prior_diff and prior_diff.get("hash"):
                # Prior QA turn saw a real diff, but the current review turn has no diff body.
                dedup_reason = "diff_changed"
                diff_invalid = True
            if not diff_invalid:
                prior_paths = prior.get("paths") if isinstance(prior.get("paths"), Mapping) else {}
                file_changed = False
                for cand in candidates:
                    if cand["slot"] != "paths":
                        continue
                    path = str(cand["path"])
                    # Unavailable stubs are notices, not reusable file bodies.
                    if _is_unavailable_candidate(path, cand["text"]) or _is_active_task_context_path(path, task_id):
                        continue
                    prior_path = prior_paths.get(path) if isinstance(prior_paths.get(path), Mapping) else None
                    if prior_path is None:
                        continue
                    if prior_path.get("hash") != _sha256_short(cand["text"]):
                        dedup_reason = "file_changed"
                        file_changed = True
                        break
                if not file_changed:
                    dedup_reason = "unchanged_qa_passed_to_review"
                    prior_turn_id = str(prior.get("turn_id") or "")
                    prior_task = prior.get("task") if isinstance(prior.get("task"), Mapping) else None
                    for cand in candidates:
                        body = str(cand.get("text") or "")
                        if not body:
                            continue
                        current_hash = _sha256_short(body)
                        replacement = ""
                        slot_name = ""
                        if cand["slot"] in {"diff", "failsafe"} and actual_diff_hash:
                            if (
                                prior_diff is not None
                                and not prior_diff.get("truncated")
                                and prior_diff.get("hash") == actual_diff_hash
                            ):
                                slot_name = "diff"
                                cand["slot"] = "diff-unchanged"
                                replacement = (
                                    f"[unchanged-diff: sha256={actual_diff_hash}, {len(diff_text)} chars "
                                    f"— identical to QA_PASSED turn {prior_turn_id} in this session; "
                                    "judge the already-uploaded diff from that turn verbatim.]"
                                )
                        elif cand["slot"] == "paths":
                            path = str(cand["path"])
                            prior_path = (
                                prior_paths.get(path)
                                if isinstance(prior_paths.get(path), Mapping)
                                else None
                            )
                            if (
                                prior_path is not None
                                and not prior_path.get("truncated")
                                and prior_path.get("hash") == current_hash
                                and not _is_unavailable_candidate(path, body)
                            ):
                                slot_name = "paths"
                                cand["slot"] = "paths-unchanged"
                                replacement = (
                                    f"[unchanged-path: sha256={current_hash}, {len(body)} chars "
                                    f"— identical to QA_PASSED turn {prior_turn_id} in this session.]"
                                )
                        elif cand["slot"] == "task" and prior_task is not None:
                            if (
                                not prior_task.get("truncated")
                                and prior_task.get("hash") == current_hash
                            ):
                                slot_name = "task"
                                cand["slot"] = "task-unchanged"
                                replacement = (
                                    f"[unchanged-task: sha256={current_hash}, {len(body)} chars "
                                    f"— identical to QA_PASSED turn {prior_turn_id} in this session.]"
                                )
                        if replacement:
                            chars_saved += max(len(body) - len(replacement), 0)
                            cand["text"] = replacement
                            if slot_name and slot_name not in deduped_slots:
                                deduped_slots.append(slot_name)
                    if deduped_slots:
                        dedup_applied = True
                    else:
                        dedup_reason = "no_matching_attachments"

    # Allocate remaining character budget after user_prompt.
    remaining = max(max_prompt_chars - len(base_prompt), 0)
    sections: list[str] = [base_prompt] if base_prompt else []
    attachment_parts: list[dict[str, Any]] = []
    attachments_truncated: list[str] = []
    chars_used = 0

    for cand in candidates:
        body = cand["text"]
        if not body:
            continue
        header = f"\n\n--- [{cand['slot']}] {cand['path']} ---\n"
        needed = len(header) + len(body)
        if needed <= remaining:
            sections.append(header + body)
            remaining -= needed
            chars_used += needed
            attachment_parts.append(
                {"slot": cand["slot"], "path": cand["path"], "chars": len(body), "truncated": False}
            )
        elif remaining > len(header) + 64:
            keep = remaining - len(header) - 64
            clipped = (
                body[:keep]
                + f"\n[...truncated at {keep} chars for relay prompt cap...]"
            )
            sections.append(header + clipped)
            used_here = len(header) + len(clipped)
            remaining = max(remaining - used_here, 0)
            chars_used += used_here
            attachments_truncated.append(cand["path"])
            attachment_parts.append(
                {"slot": cand["slot"], "path": cand["path"], "chars": keep, "truncated": True}
            )
        else:
            attachments_truncated.append(cand["path"])
            attachment_parts.append(
                {"slot": cand["slot"], "path": cand["path"], "chars": 0, "truncated": True}
            )

    composed = "".join(sections)
    # Record truncation truth for the next review turn. Deduped bodies are
    # references, not a fresh upload, so they stay out of this manifest.
    payload_manifest: dict[str, Any] = {"diff": None, "task": None, "paths": {}}
    # Key attachment results by (slot, path) because diff and task share the task filename.
    # Candidates absent from attachment_parts were dropped by max_prompt_chars and must be
    # treated as truncated so a review turn never deduplicates content QA did not receive.
    attached_by_slot_path: dict[tuple[str, str], dict[str, Any]] = {}
    for part in attachment_parts:
        part_key = (str(part.get("slot") or ""), str(part.get("path") or ""))
        attached_by_slot_path[part_key] = part
    for cand in candidates:
        slot = str(cand.get("slot") or "")
        path = str(cand.get("path") or "")
        body = str(cand.get("text") or "")
        # Skip empty bodies and unavailable stubs so neither is hashed for later reuse.
        if not body or _is_unavailable_candidate(path, body):
            continue
        # Deduped slots are compact references, not a fresh upload, so they stay out of the manifest.
        if slot in {"diff-unchanged", "paths-unchanged", "task-unchanged"}:
            continue
        part = attached_by_slot_path.get((slot, path))
        was_truncated = (part is None) or bool(part.get("truncated"))
        record = {
            "path": path,
            "hash": _sha256_short(body),
            "chars": len(body),
            "truncated": was_truncated,
        }
        if slot in {"diff", "failsafe"}:
            payload_manifest["diff"] = record
        elif slot == "task":
            payload_manifest["task"] = record
        elif slot == "paths":
            payload_manifest["paths"][path] = record
    meta = {
        "attachment_parts": attachment_parts,
        "attachments_truncated": attachments_truncated,
        "truncated_count": len(attachments_truncated),
        "attachment_budget_chars": max(max_prompt_chars - len(base_prompt), 0),
        "attachment_chars_used": chars_used,
        "attachment_chars_remaining": remaining,
        "budget_chars": len(composed),
        "diff_hash": diff_hash,
        "dedup": {
            "applied": dedup_applied,
            "reason": dedup_reason,
            "chars_saved": chars_saved,
            "deduped_slots": deduped_slots,
        },
        "payload_manifest": payload_manifest,
    }
    return composed, meta


def _extract_error_detail(resp: httpx.Response, secret: str) -> str:
    """Extract a concise redacted error message from a JSON or text response."""
    # Streaming responses (e.g. non-200 /api/events) must be read before
    # accessing .json() or .text to avoid httpx.ResponseNotRead.
    try:
        if not getattr(resp, "is_stream_consumed", True):
            resp.read()
    except Exception:
        pass
    try:
        payload = resp.json()
        if isinstance(payload, dict) and payload.get("error"):
            return _redact_secret(str(payload["error"]), secret)
    except Exception:
        pass
    try:
        snippet = (resp.text or "").strip()[:240]
    except Exception:
        snippet = ""
    return _redact_secret(snippet or f"HTTP {resp.status_code}", secret)


class RelayV2Client:
    """Synchronous loopback HTTP + SSE client for brain-viewer API v2.

    Uses ``trust_env=False`` and ``follow_redirects=False`` when owning the
    ``httpx.Client`` so ambient proxy variables can never intercept loopback
    traffic or attach forwarded headers that brain-viewer rejects with 403.
    """

    def __init__(
        self,
        config: RelayConfig,
        *,
        http_client: Optional[httpx.Client] = None,
        monotonic_fn: Callable[[], float] = time.monotonic,
        sleep_fn: Callable[[float], None] = time.sleep,
    ) -> None:
        self.config = config
        self._monotonic = monotonic_fn
        self._sleep = sleep_fn
        self._owns_client = http_client is None
        if http_client is None:
            self._client = httpx.Client(
                base_url=config.base_url,
                headers={"Authorization": f"Bearer {config.token}"},
                trust_env=False,
                follow_redirects=False,
                timeout=httpx.Timeout(connect=10.0, read=30.0, write=15.0, pool=10.0),
            )
        else:
            self._client = http_client

    def close(self) -> None:
        """Close the underlying httpx.Client if owned by this instance."""
        if self._owns_client:
            self._client.close()

    def __enter__(self) -> "RelayV2Client":
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()

    def _auth_headers(self, *, explicit: bool = False) -> dict[str, str]:
        """Build per-request loopback Bearer headers (zero forwarded headers)."""
        headers = {"Authorization": f"Bearer {self.config.token}"}
        if explicit:
            headers["X-Requested-With"] = "brain-viewer"
        return headers

    def _classify_http_error(
        self, resp: httpx.Response, *, not_found_code: str = "RELAY_NOT_FOUND"
    ) -> tuple[str, str]:
        """Map non-2xx HTTP status codes to stable machine diagnostic codes."""
        detail = _extract_error_detail(resp, self.config.token)
        if resp.status_code == 401:
            return "RELAY_AUTH_FAILED", f"brain-viewer authentication failed (401): {detail}"
        if resp.status_code == 403:
            return "RELAY_FORBIDDEN", f"brain-viewer rejected request (403): {detail}"
        if resp.status_code == 404:
            return not_found_code, detail
        if resp.status_code == 409:
            return "RELAY_SESSION_BUSY", f"brain-viewer session busy (409): {detail}"
        if resp.status_code == 400:
            return "RELAY_BAD_REQUEST", f"brain-viewer rejected payload (400): {detail}"
        return (
            "RELAY_HTTP_ERROR",
            f"brain-viewer returned HTTP {resp.status_code}: {detail}",
        )

    def resolve_project(
        self, project_root: str
    ) -> tuple[Optional[dict[str, Any]], Optional[tuple[str, str]]]:
        """Resolve a bound Brain ACP Chat session for ``project_root``."""
        try:
            resp = self._client.get(
                "/api/projects/resolve",
                params={"project_root": project_root},
                headers=self._auth_headers(),
            )
        except httpx.HTTPError as exc:
            return None, (
                "RELAY_CONNECTION_ERROR",
                _redact_secret(
                    f"Could not reach brain-viewer at {self.config.base_url}: {exc}",
                    self.config.token,
                ),
            )
        if resp.status_code != 200:
            return None, self._classify_http_error(
                resp, not_found_code="RELAY_PROJECT_UNBOUND"
            )
        try:
            data = resp.json()
        except ValueError:
            return None, ("RELAY_PROTOCOL_ERROR", "Invalid JSON from /api/projects/resolve")
        return data, None

    def submit_prompt(
        self, session_id: str, text: str
    ) -> tuple[Optional[dict[str, Any]], Optional[tuple[str, str]]]:
        """Submit one Hands-originated prompt to the bound Brain ACP Chat."""
        try:
            resp = self._client.post(
                f"/api/sessions/{session_id}/prompt",
                json={"text": text, "sender": "hands"},
                headers=self._auth_headers(),
            )
        except httpx.HTTPError as exc:
            return None, (
                "RELAY_CONNECTION_ERROR",
                _redact_secret(f"Prompt submission failed: {exc}", self.config.token),
            )
        if resp.status_code != 202:
            return None, self._classify_http_error(resp)
        try:
            data = resp.json()
        except ValueError:
            return None, ("RELAY_PROTOCOL_ERROR", "Invalid JSON from /prompt")
        return data, None

    def get_turn(
        self, session_id: str, turn_id: str
    ) -> tuple[Optional[dict[str, Any]], Optional[tuple[str, str]]]:
        """Fetch the authoritative persisted turn, message, and classification."""
        try:
            resp = self._client.get(
                f"/api/sessions/{session_id}/turns/{turn_id}",
                headers=self._auth_headers(),
            )
        except httpx.HTTPError as exc:
            return None, (
                "RELAY_CONNECTION_ERROR",
                _redact_secret(f"Turn poll failed: {exc}", self.config.token),
            )
        if resp.status_code != 200:
            return None, self._classify_http_error(resp)
        try:
            data = resp.json()
        except ValueError:
            return None, ("RELAY_PROTOCOL_ERROR", "Invalid JSON from /turns/{turn_id}")
        return data, None

    def wait_for_turn(
        self,
        session_id: str,
        turn_id: str,
        *,
        on_progress: Optional[Callable[[int, str], None]] = None,
    ) -> tuple[Optional[dict[str, Any]], Optional[tuple[str, str]]]:
        """Wait for ``turn_id`` to reach a terminal status via SSE + poll fallback.

        Eliminates fast-turn races by checking ``GET /turns/{turn_id}`` both
        before opening SSE and immediately upon receiving the first post-subscribe
        SSE frame. Continuous ``chunk`` or ``thought`` frames also re-poll every
        ``SSE_STREAM_POLL_INTERVAL_S`` so a finished turn is not missed when the
        stream never emits ``ping`` or ``done``. Any SSE disconnect degrades
        seamlessly to bounded exponential polling up to ``config.timeout_s``.
        ``on_progress`` is optional and fail-soft: a callback error never aborts
        the wait.
        """
        deadline = self._monotonic() + self.config.timeout_s
        progress_ticks = 0

        def _notify_progress(stage: str) -> None:
            """Record one wait tick and ignore callback failures."""
            nonlocal progress_ticks
            progress_ticks += 1
            if on_progress is None:
                return
            try:
                on_progress(progress_ticks, stage)
            except Exception:
                # Progress sinks must not cancel an otherwise healthy Brain wait.
                pass

        def _turn_is_terminal(snap: Optional[dict[str, Any]]) -> bool:
            """Return True when the persisted turn status is done, cancelled, or error."""
            if not snap:
                return False
            status = str((snap.get("turn") or {}).get("status") or "")
            return status in TERMINAL_TURN_STATUSES

        # Fast-turn check before opening an SSE stream.
        initial, init_err = self.get_turn(session_id, turn_id)
        last_poll_at = self._monotonic()
        if init_err is not None:
            if init_err[0] in {"RELAY_AUTH_FAILED", "RELAY_FORBIDDEN", "RELAY_NOT_FOUND"}:
                return None, init_err
        elif _turn_is_terminal(initial):
            return initial, None

        backoff = POLL_BACKOFF_INITIAL_S
        while self._monotonic() < deadline:
            remaining = deadline - self._monotonic()
            if remaining <= 0.0:
                break
            read_timeout = min(SSE_READ_TIMEOUT_CAP_S, max(remaining, 0.1))
            sse_timeout = httpx.Timeout(
                connect=min(10.0, max(remaining, 0.1)),
                read=read_timeout,
                write=10.0,
                pool=10.0,
            )
            try:
                with self._client.stream(
                    "GET",
                    "/api/events",
                    params={"session_id": session_id},
                    headers=self._auth_headers(),
                    timeout=sse_timeout,
                ) as resp:
                    if resp.status_code != 200:
                        try:
                            resp.read()
                        except httpx.HTTPError:
                            pass
                        err = self._classify_http_error(resp)
                        if err[0] in {"RELAY_AUTH_FAILED", "RELAY_FORBIDDEN", "RELAY_NOT_FOUND"}:
                            return None, err
                    else:
                        checked_post_subscribe = False
                        for event_name, raw_data in iter_sse_events(resp.iter_lines()):
                            if self._monotonic() >= deadline:
                                break
                            # Re-poll on the first post-subscribe frame and on every
                            # ping heartbeat so a silent cancel is never missed.
                            if (not checked_post_subscribe) or event_name == "ping":
                                checked_post_subscribe = True
                                if event_name == "ping":
                                    _notify_progress("waiting_ping")
                                snap, snap_err = self.get_turn(session_id, turn_id)
                                last_poll_at = self._monotonic()
                                if snap_err is not None and snap_err[0] in {
                                    "RELAY_AUTH_FAILED",
                                    "RELAY_FORBIDDEN",
                                    "RELAY_NOT_FOUND",
                                }:
                                    return None, snap_err
                                if _turn_is_terminal(snap):
                                    return snap, None
                            elif event_name == "status":
                                _notify_progress("status")

                            # Continuous chunk/thought streams can outlive a finished
                            # turn without a ping. Re-poll on the stream interval.
                            if event_name not in {"done", "turn_error"}:
                                now = self._monotonic()
                                if (now - last_poll_at) >= SSE_STREAM_POLL_INTERVAL_S:
                                    last_poll_at = now
                                    _notify_progress("streaming_poll")
                                    polled_stream, stream_err = self.get_turn(
                                        session_id, turn_id
                                    )
                                    last_poll_at = self._monotonic()
                                    if stream_err is not None and stream_err[0] in {
                                        "RELAY_AUTH_FAILED",
                                        "RELAY_FORBIDDEN",
                                        "RELAY_NOT_FOUND",
                                    }:
                                        return None, stream_err
                                    if _turn_is_terminal(polled_stream):
                                        return polled_stream, None

                            if event_name in {"done", "turn_error"}:
                                try:
                                    payload = json.loads(raw_data)
                                except ValueError:
                                    payload = {}
                                if isinstance(payload, dict) and payload.get("turn_id") == turn_id:
                                    return self.get_turn(session_id, turn_id)
            except httpx.HTTPError:
                # Mid-stream drop or read timeout falls through to authoritative poll.
                pass

            _notify_progress("polling")
            polled, poll_err = self.get_turn(session_id, turn_id)
            last_poll_at = self._monotonic()
            if poll_err is not None:
                if poll_err[0] in {"RELAY_AUTH_FAILED", "RELAY_FORBIDDEN", "RELAY_NOT_FOUND"}:
                    return None, poll_err
            elif _turn_is_terminal(polled):
                return polled, None

            remaining_after = deadline - self._monotonic()
            if remaining_after <= 0.0:
                break
            self._sleep(min(backoff, remaining_after))
            backoff = min(backoff * 2.0, POLL_BACKOFF_MAX_S)

        # Final authoritative check right at deadline before declaring timeout.
        final_snap, _final_err = self.get_turn(session_id, turn_id)
        if (
            final_snap
            and str((final_snap.get("turn") or {}).get("status") or "") in TERMINAL_TURN_STATUSES
        ):
            return final_snap, None
        return None, (
            "RELAY_TIMEOUT",
            (
                f"Timed out after {self.config.timeout_s:.1f}s waiting for "
                f"turn {turn_id} on session {session_id}. The live Brain turn "
                "was left running in Brain ACP Chat."
            ),
        )

    def export_handoff(
        self,
        session_id: str,
        message_id: str,
        *,
        deliver_tmux: bool = False,
    ) -> tuple[Optional[dict[str, Any]], Optional[tuple[str, str]]]:
        """Export a provenanced relay handoff without tmux double-delivery by default.

        Bearer callers already receive the handoff in this HTTP response, so
        ``deliver_tmux`` defaults to ``False``. The live return shape stays the
        existing ``(payload, error)`` tuple.
        """
        payload = {
            "message_id": message_id,
            "deliver_tmux": bool(deliver_tmux),
        }
        try:
            resp = self._client.post(
                f"/api/sessions/{session_id}/relay/export",
                json=payload,
                headers=self._auth_headers(explicit=True),
            )
        except httpx.HTTPError as exc:
            return None, (
                "RELAY_EXPORT_FAILED",
                _redact_secret(f"Relay export request failed: {exc}", self.config.token),
            )
        if resp.status_code == 200:
            try:
                return resp.json(), None
            except ValueError:
                return None, ("RELAY_EXPORT_FAILED", "Invalid JSON from /relay/export")
        detail = _extract_error_detail(resp, self.config.token)
        if resp.status_code == 409:
            paused = False
            try:
                err_payload = resp.json()
                if isinstance(err_payload, dict) and err_payload.get("relay_paused") is True:
                    paused = True
            except ValueError:
                err_payload = None
            if paused or "relay is paused" in detail.lower():
                return None, ("RELAY_PAUSED", detail)
            return None, ("RELAY_APPROVAL_REQUIRED", detail)
        if resp.status_code == 403:
            return None, ("RELAY_EXPORT_FORBIDDEN", detail)
        return None, ("RELAY_EXPORT_FAILED", f"Export failed (HTTP {resp.status_code}): {detail}")

    def ack_handoff(
        self,
        session_id: str,
        handoff_id: str,
        *,
        status: str = "acked",
        diff_hash: Optional[str] = None,
        error: str = "",
    ) -> tuple[Optional[dict[str, Any]], Optional[tuple[str, str]]]:
        """Acknowledge one exported inbox handoff and optionally report the staged diff hash."""
        payload: dict[str, Any] = {"handoff_id": handoff_id, "status": status}
        # Omit blank hashes so the viewer never stores an empty spin-guard value.
        if isinstance(diff_hash, str) and diff_hash.strip():
            payload["diff_hash"] = diff_hash.strip()[:128]
        if error:
            payload["error"] = str(error)[:500]
        try:
            resp = self._client.post(
                f"/api/sessions/{session_id}/relay/ack",
                json=payload,
                headers=self._auth_headers(explicit=True),
            )
        except httpx.HTTPError as exc:
            return None, (
                "RELAY_ACK_FAILED",
                _redact_secret(f"Relay ack request failed: {exc}", self.config.token),
            )
        if resp.status_code == 200:
            try:
                data = resp.json()
            except ValueError:
                return None, ("RELAY_ACK_FAILED", "Invalid JSON from /relay/ack")
            if isinstance(data, dict):
                return data, None
            return None, ("RELAY_ACK_FAILED", "Invalid JSON from /relay/ack")
        detail = _extract_error_detail(resp, self.config.token)
        return None, (
            "RELAY_ACK_FAILED",
            f"Ack failed (HTTP {resp.status_code}): {detail}",
        )


def _resolve_effective_project_root(
    *,
    pre_project_root: Optional[Path],
    requested_root: Optional[str],
    env: Mapping[str, str],
) -> Optional[Path]:
    """Resolve a canonical project directory holding tasks/ for relay lookup."""
    candidates: list[Path] = []
    if pre_project_root is not None:
        candidates.append(Path(pre_project_root))
    if requested_root and str(requested_root).strip():
        candidates.append(Path(str(requested_root).strip()))
    for key in ("BRAIN_PROJECT_ROOT", "BRAIN_WORKSPACE_ROOT"):
        raw = (env.get(key) or "").strip()
        if raw:
            candidates.append(Path(raw))
    for cand in candidates:
        try:
            resolved = cand.expanduser().resolve()
        except OSError:
            continue
        if resolved.is_dir() and (resolved / "tasks").is_dir():
            return resolved
    return None


def _error_report(
    *,
    code: str,
    message: str,
    mode_source: str,
    relay_meta: Optional[dict[str, Any]] = None,
    prompt_meta: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """Build a canonical brain_turn REPORT payload for any fail-closed path."""
    pmeta = prompt_meta or {}
    return {
        "status": "REPORT",
        "xml_blocks": [],
        "output": f"[{code}] {message}",
        "output_address": None,
        "block_count": 0,
        "diagnostics": {
            "code": code,
            "withheld_chars": 0,
            "raw_bytes": 0,
            "raw_persisted": False,
        },
        "model": "brain-viewer-relay",
        "mode": "relay",
        "mode_source": mode_source,
        "relay": relay_meta or {},
        "history_turns_dropped": 0,
        "truncated_count": int(pmeta.get("truncated_count", 0)),
        "attachments_truncated": list(pmeta.get("attachments_truncated", [])),
        "attachment_parts": list(pmeta.get("attachment_parts", [])),
        "attachment_budget_chars": int(pmeta.get("attachment_budget_chars", 0)),
        "attachment_chars_used": int(pmeta.get("attachment_chars_used", 0)),
        "attachment_chars_remaining": int(pmeta.get("attachment_chars_remaining", 0)),
        "budget_chars": int(pmeta.get("budget_chars", 0)),
        "retry_count": 0,
        "prompt_cache_split": None,
        "tool_calls": [],
    }


def run_relay_turn(
    *,
    user_prompt: str,
    pre: Any,
    requested_root: Optional[str],
    mode_source: str,
    include_bundle: bool,
    include_diff: bool,
    context_paths: Optional[list[str]],
    stage: Optional[str],
    task_candidate_fn: Callable[..., Optional[dict[str, Any]]],
    diff_candidate_fn: Callable[..., Optional[dict[str, Any]]],
    path_candidates_fn: Callable[..., list[dict[str, Any]]],
    qa_like_fn: Callable[[object], bool],
    persist_fn: Callable[..., Optional[str]],
    shape_fn: Callable[[dict[str, Any]], None],
    env: Optional[Mapping[str, str]] = None,
    http_client: Optional[httpx.Client] = None,
    monotonic_fn: Callable[[], float] = time.monotonic,
    sleep_fn: Callable[[float], None] = time.sleep,
    gmtime_fn: Callable[..., Any] = time.gmtime,
    on_progress: Optional[Callable[[int, str], None]] = None,
    force_attach: bool = False,
) -> dict[str, Any]:
    """Execute one clean-room brain_turn v2 round-trip over brain-viewer API v2.

    Guarantees:
    - Zero retired-provider, JEV, or legacy JSONL transcript side effects.
    - Raw provider reply persisted before oversized pointer shaping.
    - Executable ``xml_blocks`` returned ONLY after ``/relay/export`` succeeds
      with HTTP 200; any ``409`` approval block or ``403`` scope error withholds
      ``xml_blocks`` and returns a structured ``REPORT`` with raw text preserved.
    """
    environ = os.environ if env is None else env
    # Raw caller prompt only: attached task/diff bodies must not trigger ack.
    handoff_id = extract_handoff_id(user_prompt)

    effective_root = _resolve_effective_project_root(
        pre_project_root=getattr(pre, "project_root", None),
        requested_root=requested_root,
        env=environ,
    )
    if effective_root is None:
        return _error_report(
            code="RELAY_PROJECT_ROOT_REQUIRED",
            message=(
                "Relay mode requires an explicit project_root containing tasks/ "
                "(or BRAIN_PROJECT_ROOT) to resolve the bound Brain ACP Chat session."
            ),
            mode_source=mode_source,
        )

    try:
        config = load_relay_config(environ)
    except RelayConfigError as exc:
        return _error_report(
            code=exc.code,
            message=exc.message,
            mode_source=mode_source,
        )

    composed_prompt = ""
    prompt_meta: dict[str, Any] = {}

    with RelayV2Client(
        config,
        http_client=http_client,
        monotonic_fn=monotonic_fn,
        sleep_fn=sleep_fn,
    ) as client:
        resolved_data, resolve_err = client.resolve_project(str(effective_root))
        if resolve_err is not None or not resolved_data:
            code, msg = resolve_err or ("RELAY_PROJECT_UNBOUND", "Project is unbound")
            return _error_report(
                code=code,
                message=msg,
                mode_source=mode_source,
                relay_meta={"project_root": str(effective_root)},
            )

        session_doc = resolved_data.get("session") or {}
        relay_status = resolved_data.get("relay_status") or {}
        session_id = str(session_doc.get("session_id") or "")
        project_slug = str(session_doc.get("project_slug") or "")
        relay_mode = str(session_doc.get("relay_mode") or "manual")
        base_relay_meta: dict[str, Any] = {
            "session_id": session_id,
            "project_root": str(effective_root),
            "project_slug": project_slug,
            "relay_mode": relay_mode,
            "harness": str(session_doc.get("harness") or ""),
        }

        if not session_id:
            return _error_report(
                code="RELAY_PROTOCOL_ERROR",
                message="brain-viewer /api/projects/resolve omitted session_id",
                mode_source=mode_source,
                relay_meta=base_relay_meta,
            )

        if relay_status.get("in_flight"):
            return _error_report(
                code="RELAY_SESSION_BUSY",
                message=(
                    f"Bound Brain ACP Chat session {session_id} already has a turn "
                    "in progress. Wait for completion before retrying."
                ),
                mode_source=mode_source,
                relay_meta=base_relay_meta,
            )

        # Compose only after the bound session is live so dedup can see session signals.
        force_full = bool(force_attach) or _env_truthy(environ.get("BRAIN_RELAY_FORCE_ATTACH"))
        composed_prompt, prompt_meta = compose_relay_prompt(
            user_prompt=user_prompt,
            project_root=str(effective_root),
            task_id=getattr(pre, "task_id", None),
            include_bundle=include_bundle,
            include_diff=include_diff,
            context_paths=context_paths,
            max_prompt_chars=config.max_prompt_chars,
            task_candidate_fn=task_candidate_fn,
            diff_candidate_fn=diff_candidate_fn,
            path_candidates_fn=path_candidates_fn,
            qa_like_fn=qa_like_fn,
            stage=stage,
            prior_payload_state=_load_payload_state(effective_root, session_id),
            current_session=session_doc if isinstance(session_doc, Mapping) else {},
            force_attach=force_full,
        )
        base_relay_meta["payload_dedup"] = dict(prompt_meta.get("dedup") or {})

        if handoff_id:
            ack_diff_hash = prompt_meta.get("diff_hash")
            if not isinstance(ack_diff_hash, str):
                ack_diff_hash = None
            ack_data, ack_err = client.ack_handoff(
                session_id,
                handoff_id,
                status="acked",
                diff_hash=ack_diff_hash,
            )
            base_relay_meta["acked_handoff_id"] = handoff_id
            if ack_diff_hash:
                base_relay_meta["ack_diff_hash"] = ack_diff_hash
            if ack_err is not None or not ack_data:
                ack_msg = (
                    ack_err[1]
                    if ack_err is not None
                    else "Relay ack returned an empty response"
                )
                base_relay_meta["ack_warning"] = _redact_secret(str(ack_msg), config.token)
                _record_passive_relay_friction(
                    effective_root,
                    category="ack_warning",
                    summary=base_relay_meta["ack_warning"],
                    task_id=getattr(pre, "task_id", None),
                    token=config.token,
                    gmtime_fn=gmtime_fn,
                )
            else:
                base_relay_meta["ack_ok"] = True
                if ack_data.get("spin_detected") or ack_data.get("relay_paused"):
                    base_relay_meta["spin_detected"] = bool(ack_data.get("spin_detected"))
                    base_relay_meta["relay_paused"] = True
                    _record_passive_relay_friction(
                        effective_root,
                        category="relay_pause",
                        summary=str(ack_data.get("reason") or "Relay session paused on ack"),
                        task_id=getattr(pre, "task_id", None),
                        token=config.token,
                        gmtime_fn=gmtime_fn,
                    )
                    return _error_report(
                        code="RELAY_PAUSED",
                        message=str(
                            ack_data.get("reason") or "Relay session is paused."
                        ),
                        mode_source=mode_source,
                        relay_meta=base_relay_meta,
                        prompt_meta=prompt_meta,
                    )

        submit_data, submit_err = client.submit_prompt(session_id, composed_prompt)
        if submit_err is not None or not submit_data:
            code, msg = submit_err or ("RELAY_HTTP_ERROR", "Prompt submission failed")
            return _error_report(
                code=code,
                message=msg,
                mode_source=mode_source,
                relay_meta=base_relay_meta,
                prompt_meta=prompt_meta,
            )

        turn_id = str(submit_data.get("turn_id") or "")
        if not turn_id:
            return _error_report(
                code="RELAY_PROTOCOL_ERROR",
                message="brain-viewer /prompt omitted turn_id",
                mode_source=mode_source,
                relay_meta=base_relay_meta,
                prompt_meta=prompt_meta,
            )
        user_message_id = str((submit_data.get("user_message") or {}).get("message_id") or "")
        base_relay_meta["turn_id"] = turn_id
        base_relay_meta["user_message_id"] = user_message_id

        turn_data, wait_err = client.wait_for_turn(
            session_id, turn_id, on_progress=on_progress
        )
        if wait_err is not None or not turn_data:
            code, msg = wait_err or ("RELAY_TIMEOUT", "Turn did not complete")
            if code == "RELAY_TIMEOUT":
                _record_passive_relay_friction(
                    effective_root,
                    category="relay_timeout",
                    summary=msg,
                    task_id=getattr(pre, "task_id", None),
                    token=config.token,
                    gmtime_fn=gmtime_fn,
                )
            return _error_report(
                code=code,
                message=msg,
                mode_source=mode_source,
                relay_meta=base_relay_meta,
                prompt_meta=prompt_meta,
            )

        turn_row = turn_data.get("turn") or {}
        turn_status = str(turn_row.get("status") or "")
        if turn_status == "error":
            return _error_report(
                code="RELAY_TURN_ERROR",
                message=_redact_secret(
                    str(turn_row.get("error") or "Brain turn failed"),
                    config.token,
                ),
                mode_source=mode_source,
                relay_meta=base_relay_meta,
                prompt_meta=prompt_meta,
            )
        if turn_status == "cancelled":
            return _error_report(
                code="RELAY_TURN_CANCELLED",
                message="Brain turn was cancelled in Brain ACP Chat.",
                mode_source=mode_source,
                relay_meta=base_relay_meta,
                prompt_meta=prompt_meta,
            )

        assistant_msg = turn_data.get("assistant_message") or {}
        assistant_message_id = str(assistant_msg.get("message_id") or "")
        raw_output = str(assistant_msg.get("content") or "")
        if turn_status == "done":
            # Persist hash-only reuse state after a completed turn. A later
            # non-QA_PASSED turn clears qa_passed so a stale snapshot cannot be reused.
            signal_doc = turn_data.get("session") if isinstance(turn_data.get("session"), Mapping) else session_doc
            signals = _extract_session_signals(signal_doc if isinstance(signal_doc, Mapping) else {})
            if not signals["session_id"]:
                signals["session_id"] = session_id
            if signals["usage_used"] is None and isinstance(turn_data.get("usage"), Mapping):
                raw_used = turn_data["usage"].get("used")
                if isinstance(raw_used, int) and not isinstance(raw_used, bool) and raw_used > 0:
                    signals["usage_used"] = raw_used
            task_key = getattr(pre, "task_id", None)
            is_qa_passed = _is_qa_stage_eligible(user_prompt, stage) and _reply_has_qa_passed(raw_output)
            if is_qa_passed and task_key:
                manifest = prompt_meta.get("payload_manifest") if isinstance(prompt_meta.get("payload_manifest"), Mapping) else {}
                _save_payload_state(
                    effective_root,
                    session_id,
                    {
                        "session_id": session_id,
                        "acp_session_id": signals["acp_session_id"],
                        "task_id": str(task_key),
                        "turn_id": turn_id,
                        "qa_passed": True,
                        "usage_used": signals["usage_used"],
                        "compaction_marker": signals["compaction_marker"],
                        "diff": manifest.get("diff"),
                        "task": manifest.get("task"),
                        "paths": manifest.get("paths") if isinstance(manifest.get("paths"), Mapping) else {},
                    },
                )
            else:
                _save_payload_state(
                    effective_root,
                    session_id,
                    {
                        "session_id": session_id,
                        "qa_passed": False,
                        "turn_id": turn_id,
                    },
                )
        classification = turn_data.get("classification") or {}
        raw_blocks = turn_data.get("xml_blocks") or []
        extracted_xml = [
            str(b.get("xml") or "")
            for b in raw_blocks
            if isinstance(b, dict) and b.get("xml")
        ]

        base_relay_meta["assistant_message_id"] = assistant_message_id
        base_relay_meta["classification"] = {
            "kind": classification.get("kind"),
            "handoff_kind": classification.get("handoff_kind"),
            "gate_required": bool(classification.get("gate_required")),
            "required_approval": classification.get("required_approval"),
            "gate_label": str(classification.get("gate_label") or ""),
            "verdict": classification.get("verdict"),
            "review_status": classification.get("review_status"),
            "xml_count": len(extracted_xml),
        }
        base_relay_meta["gate_required"] = bool(classification.get("gate_required"))
        base_relay_meta["gate_label"] = str(classification.get("gate_label") or "")

        final_xml_blocks: list[str] = []
        inline_text = raw_output
        diag_code: Optional[str] = None

        # Provenance lock: any executable XML MUST clear brain-viewer /relay/export.
        if extracted_xml and assistant_message_id:
            export_data, export_err = client.export_handoff(session_id, assistant_message_id)
            if export_err is None and export_data and export_data.get("ok"):
                final_xml_blocks = extracted_xml
                handoff = export_data.get("handoff") or {}
                base_relay_meta["handoff_id"] = str(handoff.get("handoff_id") or "")
                base_relay_meta["inbox_relpath"] = str(export_data.get("inbox_relpath") or "")
                base_relay_meta["trigger_text"] = str(export_data.get("trigger_text") or "")
                base_relay_meta["gate_required"] = False
            else:
                # Fail closed: withhold executable xml_blocks while preserving raw output.
                err_code, err_msg = export_err or (
                    "RELAY_EXPORT_FAILED",
                    "Relay export refused",
                )
                diag_code = err_code
                final_xml_blocks = []
                base_relay_meta["gate_required"] = True
                base_relay_meta["gate_label"] = err_msg
                if err_code == "RELAY_PAUSED":
                    _record_passive_relay_friction(
                        effective_root,
                        category="relay_pause",
                        summary=err_msg,
                        task_id=getattr(pre, "task_id", None),
                        token=config.token,
                        gmtime_fn=gmtime_fn,
                    )
                    inline_text = (
                        f"[{err_code}] {err_msg}\n\n"
                        "Executable Hands XML was withheld because the relay session "
                        "is paused. Resume the session in Brain ACP Chat before continuing."
                        " Stop now and go idle; do not invoke the shell question tool."
                    )
                else:
                    inline_text = (
                        f"[{err_code}] {err_msg}\n\n"
                        "Executable Hands XML was withheld until Manager approval is "
                        "recorded in Brain ACP Chat."
                        " Stop now and go idle; do not invoke the shell question tool or relay approvals from the terminal."
                    )
        elif bool(classification.get("gate_required")):
            diag_code = "HUMAN_GATE_REQUIRED"
            base_relay_meta["gate_required"] = True
            gate_label = str(
                classification.get("gate_label") or "Manager action required"
            ).strip()
            # Keep raw Brain prose intact and avoid "withheld" / "Executable Hands XML"
            # so plan/review gates preserve their human-readable contract while
            # stopping Hands from invoking the shell question tool.
            idle_notice = (
                f"[HUMAN_GATE_REQUIRED] {gate_label}. "
                "Stop now and go idle; do not invoke the shell question tool. "
                "Wait for the Manager to reply in Brain ACP Chat and deliver the next inbox handoff."
            )
            inline_text = (
                f"{inline_text.rstrip()}\n\n{idle_notice}"
                if inline_text.strip()
                else idle_notice
            )

        # Hands action is derived after export and gate handling so callers can idle without a shell prompt.
        if final_xml_blocks:
            base_relay_meta["hands_action"] = "execute_handoff"
        elif bool(base_relay_meta.get("gate_required")):
            base_relay_meta["hands_action"] = "idle_wait_for_brain_chat"
        else:
            base_relay_meta["hands_action"] = "idle"

    raw_bytes = len(raw_output.encode("utf-8"))
    diagnostics = {
        "code": diag_code,
        "withheld_chars": max(len(raw_output) - len(inline_text), 0),
        "raw_bytes": raw_bytes,
        "raw_persisted": False,
    }
    artifact_diagnostics = dict(diagnostics)
    artifact_diagnostics["raw_persisted"] = True

    # Persist full immutable raw output before oversized pointer shaping.
    history_key = f"relay_{session_id}"
    if hasattr(pre, "history_key"):
        # ValidatedRequest.history_key is a method; test doubles may
        # expose either a callable or an already-resolved string.
        candidate_key = pre.history_key
        resolved_key = candidate_key() if callable(candidate_key) else candidate_key
        if resolved_key:
            history_key = str(resolved_key)
    output_address: Optional[str] = None
    try:
        output_address = persist_fn(
            str(effective_root),
            history_key,
            getattr(pre, "task_id", None),
            turn_id,
            final_xml_blocks,
            raw_output,
            False,
            clock=gmtime_fn,
            block_count=len(final_xml_blocks),
            raw_bytes=raw_bytes,
            diagnostics=artifact_diagnostics,
        )
        if output_address:
            diagnostics["raw_persisted"] = True
    except OSError:
        output_address = None

    if diag_code and diag_code != "HUMAN_GATE_REQUIRED" and output_address:
        inline_text += (
            f"\n[brain-output] Raw Brain reply preserved at {output_address}. "
            "Read it with native file tools; do not execute withheld XML."
        )

    result: dict[str, Any] = {
        "status": "XML_EXTRACTED" if final_xml_blocks else "REPORT",
        "xml_blocks": final_xml_blocks,
        "output": inline_text,
        "output_address": output_address,
        "block_count": len(final_xml_blocks),
        "diagnostics": diagnostics,
        "model": f"brain-viewer:{base_relay_meta.get('harness') or 'acp'}",
        "mode": "relay",
        "mode_source": mode_source,
        "relay": base_relay_meta,
        "history_turns_dropped": 0,
        "truncated_count": int(prompt_meta["truncated_count"]),
        "attachments_truncated": list(prompt_meta["attachments_truncated"]),
        "attachment_parts": list(prompt_meta["attachment_parts"]),
        "attachment_budget_chars": int(prompt_meta["attachment_budget_chars"]),
        "attachment_chars_used": int(prompt_meta["attachment_chars_used"]),
        "attachment_chars_remaining": int(prompt_meta["attachment_chars_remaining"]),
        "budget_chars": int(prompt_meta["budget_chars"]),
        "retry_count": 0,
        "prompt_cache_split": None,
        "tool_calls": [],
    }
    shape_fn(result)
    return result

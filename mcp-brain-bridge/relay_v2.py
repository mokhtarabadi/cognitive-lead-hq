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
import time
from typing import Any, Callable, Iterable, Iterator, Mapping, Optional
from urllib.parse import urlsplit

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
) -> tuple[str, dict[str, Any]]:
    """Build the outbound Brain ACP Chat prompt without legacy bundle spam.

    Priority order under ``max_prompt_chars``:
    1. ``user_prompt`` (always preserved first)
    2. Factual Git Diff (explicit ``include_diff=True`` or QA/review failsafe)
    3. Explicitly requested ``context_paths``
    4. Task working file (when ``include_bundle=True`` and ``task_id`` is set)
    """
    base_prompt = str(user_prompt or "")
    candidates: list[dict[str, Any]] = []
    diff_hash: Optional[str] = None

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
                    diff_hash = hashlib.sha256(diff_text.encode("utf-8")).hexdigest()[:32]

    # Priority 2: Server-injected explicit context_paths slices/files.
    if context_paths:
        try:
            for pcand in path_candidates_fn(context_paths, project_root=project_root):
                candidates.append(
                    {
                        "slot": "paths",
                        "path": str(pcand.get("path") or "context"),
                        "text": str(pcand.get("text") or ""),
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
    meta = {
        "attachment_parts": attachment_parts,
        "attachments_truncated": attachments_truncated,
        "truncated_count": len(attachments_truncated),
        "attachment_budget_chars": max(max_prompt_chars - len(base_prompt), 0),
        "attachment_chars_used": chars_used,
        "attachment_chars_remaining": remaining,
        "budget_chars": len(composed),
        "diff_hash": diff_hash,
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
    _ = stage  # Preserved in signature for future telemetry/routing hooks.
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
    )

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
                prompt_meta=prompt_meta,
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
                prompt_meta=prompt_meta,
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
                prompt_meta=prompt_meta,
            )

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

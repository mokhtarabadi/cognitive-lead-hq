#!/usr/bin/env -S uv run
# Sibling Docs: mcp-brain-bridge/README.md | Decisions: mcp-brain-bridge/DECISIONS.md
# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "mcp[cli]>=1.0,<2.0",
#     "httpx>=0.27",
# ]
# ///

"""Brain ACP Chat relay bridge: one ``brain_turn`` tool, locked to manual or relay.

``manual`` returns ``MODE_LOCKED_MANUAL`` and never opens a provider call.
``relay`` dispatches to ``relay_v2.run_relay_turn`` against the loopback
brain-viewer API. Legacy ``automatic`` mode is retired and fails closed to
``manual``. Raw relay output is persisted before oversized pointer shaping,
and ``parse_brain_output.py`` reuses this module's XML extractor.
"""

from __future__ import annotations

import asyncio
import hashlib
import os
import re
import sys
import json
import tempfile
import threading
import time
import unicodedata
import uuid
from pathlib import Path, PurePosixPath
from typing import Any, Callable, Optional

from mcp.server.fastmcp import Context, FastMCP

# Shared env loader lives in mcp-common. Prefer the installed package;
# fall back to the sibling source tree so plain `uv run <path>` and
# direct test imports keep working without a workspace install.
try:
    from mcp_common.env import load_env_files as _shared_load_env_files
except ImportError:
    _COMMON_SRC = Path(__file__).resolve().parent.parent / "mcp-common" / "src"
    if _COMMON_SRC.is_dir():
        sys.path.insert(0, str(_COMMON_SRC))
    from mcp_common.env import load_env_files as _shared_load_env_files


def _load_env_files(server_dir: Optional[Path] = None) -> Optional[str]:
    """Load `.env` files via the shared loader. Empty values count as
    unset, so blank `{env:…}` injections never shadow file values."""
    return _shared_load_env_files(
        server_dir if server_dir is not None else Path(__file__).resolve().parent
    )


def _debug_enabled() -> bool:
    """True when ``BRAIN_DEBUG`` is truthy; per-turn chatter defaults off."""
    return os.environ.get("BRAIN_DEBUG", "").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


class _SilentStream:
    """Write sink used when ``BRAIN_DEBUG`` is off."""

    def write(self, *_args: Any, **_kwargs: Any) -> int:
        return 0

    def flush(self) -> None:
        return None


_SILENT_STREAM = _SilentStream()


def _debug_stream() -> Any:
    """Current debug sink: real stderr when enabled, a silent sink otherwise.

    Resolved per call so a test or a long-lived process can toggle
    ``BRAIN_DEBUG`` without restarting the server.
    """
    return sys.stderr if _debug_enabled() else _SILENT_STREAM


_loaded_from = _load_env_files()
if _loaded_from is not None:
    print(f"brain-bridge: loaded env from {_loaded_from}", file=_debug_stream())

# Request preflight lives in preflight (stdlib-only, zero coupling back
# to this module). Installed package first, sibling source tree second.
# The import is REQUIRED — without it brain_turn cannot validate, so both
# names failing raises ImportError loudly instead of running unguarded.
try:
    from mcp_brain_bridge.preflight import (  # type: ignore[import-not-found]
        resolve_cognitive_mode as _resolve_cognitive_mode,
        resolve_project_root as _resolve_project_root,
        validate_request as _validate_request,
    )
except ImportError:
    from preflight import (  # type: ignore[import-not-found]
        resolve_cognitive_mode as _resolve_cognitive_mode,
        resolve_project_root as _resolve_project_root,
        validate_request as _validate_request,
    )

# Clean-room relay client: same guarded import as preflight. Required so
# mode ``relay`` can dispatch to the loopback brain-viewer API.
try:
    from mcp_brain_bridge.relay_v2 import (  # type: ignore[import-not-found]
        run_relay_turn as _run_relay_v2_turn,
    )
except ImportError:
    from relay_v2 import (  # type: ignore[import-not-found]
        run_relay_turn as _run_relay_v2_turn,
    )

mcp = FastMCP("BrainBridge", host="127.0.0.1", port=8105)

# Streamable HTTP clients can idle out while a relay turn is still running.
# The async MCP wrapper emits one keepalive at this interval.
MCP_KEEPALIVE_INTERVAL_S: float = 15.0

# XML blocks the Brain may emit. Hands executes these; everything else
# is conversation. Kept as plain names (no angle brackets) for the regex.
# ``hotfix`` added per Task 215: the Code Reviewer emits hotfix instruction
# blocks on REJECTED_NEEDS_FIXES, and the old allowlist silently dropped
# them to REPORT.
XML_BLOCK_TAGS = (
    "hands_discovery_task",
    "hands_implementation_task",
    "hands_combined_task",
    "failure_report",
    "hotfix",
)

# Tolerance (Task 238 fix loop, Manager order: extraction must handle every
# operative tag form): real model output varies — attributes
# (``<hotfix id="1">``), any case (``<HOTFIX>``), whitespace
# (``<hotfix >``). All still mean the same instruction, so the matcher
# tolerates them instead of silently dropping to REPORT. Non-allowlisted
# tags (``reasoning_log`` etc.) never extract, in any case or form.
_XML_RE = re.compile(
    r"<(" + "|".join(XML_BLOCK_TAGS) + r")(?:\s[^>]*)?>.*?</\1\s*>",
    re.DOTALL | re.IGNORECASE,
)

# Truncation fallback: a transport cut can leave the trailing block without
# its close tag. A line-start allowlisted opener with no matching close is
# surfaced (opener onward, trailing prose cut at the first blank line
# followed by a non-XML line) instead of dropped — the Hands then sees
# broken XML and re-prompts rather than silently ignoring instructions.
# Line-start required so mid-sentence prose mentions never trigger it.
_XML_UNCLOSED_RE = re.compile(
    r"(?m)^[ \t]*<(" + "|".join(XML_BLOCK_TAGS) + r")(?:\s[^>]*)?>",
    re.IGNORECASE,
)

# Explicit ```xml fences hold REAL xml, not documentation — the info string
# is the author's own language tag. Only this fence type feeds the
# extraction fallback (Task 215); json/bare/tilde fences stay stripped.
# Line based, not a regex: CommonMark closes a fence only with a bare run of
# at least the opener's length, so a four-backtick ````xml body may safely
# contain three-backtick samples (the canonical way to wrap a Hands XML block
# that carries code), and a three-backtick body is closed by the first inner
# bare run — the case the rescue pass below repairs.
_XML_FENCE_OPEN_RE = re.compile(r"^[ \t]*(`{3,})xml[ \t]*$", re.IGNORECASE)
_FENCE_BARE_RE = re.compile(r"^[ \t]*(`{3,}|~{3,})[ \t]*$")
# Line-start allowlisted opener, used by the rescue scan. Anchoring matters:
# a literal ``<hotfix>`` inside a code sample sits mid-line, so the rescue
# picks the real control block instead of the sample.
_XML_START_RE = re.compile(
    r"(?m)^[ \t]*<(" + "|".join(XML_BLOCK_TAGS) + r")(?:\s[^>]*)?>",
    re.IGNORECASE,
)
# Fenced code blocks are documentation, not instructions — strip them
# before scanning, or a pasted XML example would false-positive.
# Covers ``` fences (any length 3+, closed OR unclosed to EOF) and
# ~~~ fences. Each pattern runs to the next matching close or \Z so an
# unclosed fence still strips to EOF instead of leaking.
_FENCE_RES = (
    re.compile(r"`{3,}[\s\S]*?(?:`{3,}|\Z)"),
    re.compile(r"~{3,}[\s\S]*?(?:~{3,}|\Z)"),
)

# Drops from the most recent _strip_fences call (first-200-char snippets).
# Informational only — lets brain_turn report fence-only output via debug.
_last_fence_drops: list[str] = []


def _strip_fences(text: str) -> tuple[str, list[str]]:
    """Remove ALL fenced blocks; record each dropped block's first 200 chars."""
    global _last_fence_drops
    dropped: list[str] = []
    clean = text
    for pat in _FENCE_RES:

        def _collect(m: re.Match) -> str:
            dropped.append(m.group(0)[:200])
            return ""

        clean = pat.sub(_collect, clean)
    _last_fence_drops = list(dropped)
    return clean, dropped


# Line-accurate fence recognition for the bare-block scan. `_strip_fences`
# removes spans with a non-nesting regex, so a fenced body that carries its
# own fenced samples is sliced mid-body and the leftover fragment reads like
# bare prose — an operator-shaped tag parked in a documentation sample then
# extracted as a real instruction. This scanner only drops what CommonMark
# treats as a fence: an opener line (run of 3+ backticks or tildes with an
# optional info string) through the next bare run of at least the same
# character and length.
_FENCE_OPEN_RE = re.compile(r"^[ \t]*(`{3,}|~{3,})(.*)$")


def _mask_fenced_code(text: str) -> str:
    """Return the text with every fenced code block dropped, line-accurately.

    Only used to decide whether a *bare* (unfenced) control block exists, so
    dropping the masked lines instead of replacing them is fine: the caller
    re-scans the result and needs no offsets.
    """
    kept: list[str] = []
    fence_char = ""
    fence_len = 0
    for line in text.splitlines():
        if fence_char:
            stripped = line.strip()
            if (
                stripped
                and set(stripped) == {fence_char}
                and len(stripped) >= fence_len
            ):
                fence_char = ""
                fence_len = 0
            continue
        opener = _FENCE_OPEN_RE.match(line)
        if opener:
            run = opener.group(1)
            fence_char = run[0]
            fence_len = len(run)
            continue
        kept.append(line)
    return "\n".join(kept)


def _xml_fence_segments(output: str) -> list[tuple[int, int, int, str]]:
    """Locate every ```xml fence and return its slices, in document order.

    Line based on purpose: a fence closes only on a bare run of the same
    character at least as long as the opener, which is what lets a
    four-backtick ``xml fence carry three-backtick code samples. A
    three-backtick body that contains its own bare fence closes early, which
    the caller repairs with the forward rescue scan.

    Returns:
        ``(opener_start, body_start, body_end, body)`` per fence, where the
        offsets index ``output`` and ``body`` is the fenced text itself. An
        unclosed fence yields a body that runs to EOF.
    """
    lines = output.splitlines(keepends=True)
    offsets: list[int] = []
    cursor = 0
    for line in lines:
        offsets.append(cursor)
        cursor += len(line)

    segments: list[tuple[int, int, int, str]] = []
    index = 0
    while index < len(lines):
        opener = _XML_FENCE_OPEN_RE.match(lines[index].rstrip("\r\n"))
        if not opener:
            index += 1
            continue
        run = len(opener.group(1))
        scan = index + 1
        while scan < len(lines):
            closer = _FENCE_BARE_RE.match(lines[scan].rstrip("\r\n"))
            if closer and closer.group(1)[0] == "`" and len(closer.group(1)) >= run:
                break
            scan += 1
        if scan < len(lines):
            body_end = offsets[scan]
            body = "".join(lines[index + 1 : scan])
            next_index = scan + 1
        else:
            body_end = len(output)
            body = "".join(lines[index + 1 :])
            next_index = len(lines)
        segments.append(
            (offsets[index], offsets[index] + len(lines[index]), body_end, body)
        )
        index = next_index
    return segments


def _rescue_fenced_block(fragment: str) -> list[str]:
    """Recover the block a truncated fence body was wrapping.

    A three-backtick fence whose body carries its own fenced samples is closed
    early, so the complete block lives past the body. Take the first
    line-start allowlisted opener in the fragment and the first matching close
    tag after it. Line-start anchoring keeps operator-shaped literals inside
    code samples from winning the race.

    Args:
        fragment: Raw text from the fence opener to the next opener or EOF.

    Returns:
        A one-item list with the recovered block, or an empty list when no
        complete block exists (a genuinely truncated turn still rejects).
    """
    opener = _XML_START_RE.search(fragment)
    if not opener:
        return []
    return _extract_complete_blocks(fragment)[:1]


def _bare_blocks(text: str) -> list[str]:
    """Return bare blocks, skipping literals quoted inside an inline code span.

    The bare path tolerates a control block that starts mid-line (pinned by
    ``test_extract_multiple_blocks_in_order``). That tolerance also made a
    *quoted* sample extract as an instruction: a QA reply containing
    ``sample = "<hotfix>…</hotfix>"`` came back as ``XML_EXTRACTED`` with the
    fragment as its block. An odd number of backticks earlier on the same line
    means the match sits inside an inline code span, so it is prose, not an
    instruction; fenced code never reaches here (it is masked out first).
    """
    blocks: list[str] = []
    for match in _XML_RE.finditer(text):
        line_start = text.rfind("\n", 0, match.start()) + 1
        if text[line_start : match.start()].count("`") % 2 == 1:
            continue
        blocks.append(match.group(0))
    return blocks


def _extract_complete_blocks(text: str) -> list[str]:
    """Return complete allowlisted blocks whose opener starts a line.

    The fence path uses this instead of the mid-line tolerant ``_XML_RE``
    because a fenced body can hold code samples that mention an operator tag
    as a literal (``sample = "<hotfix>…</hotfix>"``): line-start anchoring
    keeps those samples out while every real block still matches, since the
    templates always start the root element at a line start.

    Args:
        text: A fence body or a forward rescue fragment.

    Returns:
        Verbatim blocks in document order.
    """
    blocks: list[str] = []
    cursor = 0
    while True:
        opener = _XML_START_RE.search(text, cursor)
        if not opener:
            return blocks
        tag = opener.group(1)
        closer = re.search(
            rf"</\s*{re.escape(tag)}\s*>", text[opener.end() :], re.IGNORECASE
        )
        if not closer:
            cursor = opener.end()
            continue
        end = opener.end() + closer.end()
        blocks.append(text[opener.start() : end])
        cursor = end


# Task ids become directory names. Strict allowlist: anything else
# (``..``, separators, empty) raises instead of being mangled.
_TASK_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")

# Text extensions readable for server-side path injection (task 0372:
# docs/reports AND source files — the Brain plans/reviews code, so code
# suffixes must inject; binaries stay rejected).
_ALLOWED_READ_SUFFIXES = frozenset(
    {
        # Docs / data (original task-210 scope).
        ".md",
        ".txt",
        ".json",
        ".yaml",
        ".yml",
        ".toml",
        # Source (task 0372): JVM, JS/TS, Python, Go, Apple, C/C++, misc.
        ".java",
        ".kt",
        ".kts",
        ".js",
        ".jsx",
        ".mjs",
        ".cjs",
        ".ts",
        ".tsx",
        ".py",
        ".pyi",
        ".go",
        ".swift",
        ".m",
        ".mm",
        ".c",
        ".h",
        ".hpp",
        ".cpp",
        ".cc",
        ".cxx",
        ".cs",
        ".rb",
        ".php",
        ".scala",
        ".rs",
        ".dart",
        ".lua",
        ".r",
        ".ex",
        ".exs",
        ".sql",
        ".sh",
        ".bash",
        ".zsh",
        ".xml",
        ".gradle",
        ".css",
        ".scss",
        ".less",
        ".html",
        ".htm",
        # Config / data (skill-template sweep, task 0378 follow-up).
        ".properties",
        ".ini",
        ".cfg",
        ".conf",
        # Mobile resources (iOS skill).
        ".plist",
        ".strings",
        ".xcconfig",
        # Go modules (go skills reference go.mod/go.sum by name).
        ".mod",
        ".sum",
        # SQLDelight (android-kotlin skill).
        ".sqm",
        # Web / docs extras referenced across skills.
        ".mdx",
        ".csv",
        ".rst",
        ".fish",
        ".ejs",
        ".vue",
        ".svelte",
    }
)

#: Suffixes that are never sniffed for text, even when undecodable-safe:
#: known binary containers where content sniffing would only waste I/O.
#: Everything else unlisted falls through to the UTF-8/NUL sniff below.
_UNREADABLE_SUFFIXES = frozenset(
    {
        ".exe",
        ".dll",
        ".so",
        ".dylib",
        ".bin",
        ".zip",
        ".tar",
        ".gz",
        ".tgz",
        ".rar",
        ".7z",
        ".png",
        ".jpg",
        ".jpeg",
        ".gif",
        ".bmp",
        ".webp",
        ".ico",
        ".mp3",
        ".mp4",
        ".pdf",
        ".aar",
        ".keystore",
        ".jks",
    }
)


def _sniff_text_file(resolved: "Path") -> Optional[str]:
    """Best-effort bounded text read for paths with unlisted suffixes.

    Dotfiles, extensionless files, and other unlisted names may contain
    plain text. Read at most one byte beyond the configured cap so an
    oversized file can be rejected without reading its full contents.
    Return ``None`` for oversized, NUL-containing, unreadable, or
    non-UTF-8 content so the caller labels the path unavailable.
    """
    try:
        with resolved.open("rb") as stream:
            raw = stream.read(_READ_MAX_BYTES + 1)
    except OSError:
        return None
    if len(raw) > _READ_MAX_BYTES or b"\x00" in raw:
        return None
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return None
    # Reject binary-like control payloads that are valid UTF-8 and contain
    # no NUL. Preserve the whitespace controls routinely used in text files.
    if any(
        unicodedata.category(character) == "Cc" and character not in "\t\n\r\f"
        for character in text
    ):
        return None
    return text


# Per-turn Brain-output persistence (Task: brain-output-persistence).
# Every brain_turn writes one JSON artifact holding its extracted
# xml_blocks plus the full raw output, and the turn result carries the
# artifact's relative address as ``output_address`` so the Hands can
# read the tail with native tools when the inline payload is truncated.
# Directory is per-session scratch under the project's sessions root
# (regenerable, never source of truth). Retention is enforced at write
# time: at most BRAIN_OUTPUTS_MAX_FILES artifacts and
# BRAIN_OUTPUTS_MAX_BYTES total per session, oldest-first by mtime.
# The just-written file is never pruned by its own write. Temp files
# (``.tmp-`` prefix) never count toward the caps and are removed on
# any write failure, so a crash cannot leave a half-written artifact
# that a later read mistakes for a complete one.
BRAIN_OUTPUTS_MAX_FILES = 50
BRAIN_OUTPUTS_MAX_BYTES = 5242880

_BRAIN_OUTPUTS_LOCK = threading.RLock()


def _brain_outputs_dir(project_root, session_key):
    """Resolve (creating) the per-session brain-outputs directory.

    Deliberately narrower than the transcript resolver: ONLY the turn's
    explicit ``project_root`` is honored — never ambient env vars and
    never a cwd walk-up. That keeps unit tests (cwd = repo root) and
    stray environments from ever writing into a real ``tasks/`` tree,
    and it keeps persistence scoped to the project the turn declared.
    Raises OSError when no explicit root holding ``tasks/`` is given;
    the caller degrades to ``output_address = None`` instead of failing
    the turn.
    """
    key = str(session_key) if session_key else "unknown"
    # Collision-resistant: sanitize for filesystem safety AND append a short
    # hash of the original key so distinct keys that sanitize identically
    # (e.g. "ses/a" vs "ses?a") can never alias into one directory.
    safe_key = "".join(c if (c.isalnum() or c in ("-", "_")) else "_" for c in key)
    safe_key = safe_key.strip("_") or "unknown"
    try:
        digest = hashlib.sha256(key.encode("utf-8")).hexdigest()[:8]
    except (UnicodeEncodeError, UnicodeDecodeError):
        raise OSError("brain-output session key is not encodable")
    safe_key = f"{safe_key}_{digest}"
    base = None
    if project_root:
        try:
            cand = Path(project_root).expanduser().resolve()
        except (OSError, RuntimeError):
            cand = None
        if cand is not None and (cand / "tasks").is_dir():
            base = cand / "tasks" / ".sessions"
    if base is None:
        raise OSError(
            "brain-output persistence needs an explicit project_root holding tasks/"
        )
    out_dir = base / safe_key / "brain_outputs"
    # Security: reject if the resolved path escapes project_root (symlink
    # escape). The resolved out_dir must stay under the resolved root.
    try:
        root_resolved = Path(project_root).expanduser().resolve()
        out_resolved = out_dir.resolve()
        out_resolved.relative_to(root_resolved)
    except (OSError, RuntimeError, ValueError):
        raise OSError("brain-output path escapes project_root (symlink or traversal)")
    out_dir.mkdir(parents=True, exist_ok=True)
    return out_dir


def _sanitize_response_id(response_id):
    """Filesystem-safe prefix from a provider response id (or fallback)."""
    text = str(response_id or "noresp")
    safe = "".join(c if c.isalnum() else "_" for c in text)
    return safe[:32] or "noresp"


def persist_brain_turn_output(
    project_root,
    session_key,
    task_id,
    response_id,
    xml_blocks,
    full_output,
    truncated,
    clock,
    block_count=None,
    raw_bytes=None,
    diagnostics=None,
):
    """Serialize each process-local artifact write and retention pass.

    The lock prevents concurrent bridge turns from pruning against stale
    directory snapshots. The private helper retains atomic temp-file
    replacement and the existing result-address contract.
    """
    with _BRAIN_OUTPUTS_LOCK:
        return _persist_brain_turn_output_locked(
            project_root=project_root,
            session_key=session_key,
            task_id=task_id,
            response_id=response_id,
            xml_blocks=xml_blocks,
            full_output=full_output,
            truncated=truncated,
            clock=clock,
            block_count=block_count,
            raw_bytes=raw_bytes,
            diagnostics=diagnostics,
        )


def _persist_brain_turn_output_locked(
    project_root,
    session_key,
    task_id,
    response_id,
    xml_blocks,
    full_output,
    truncated,
    clock,
    block_count=None,
    raw_bytes=None,
    diagnostics=None,
):
    """Write one per-turn artifact atomically and enforce retention.

    Writes JSON via temp file plus ``os.replace`` (readers never see a
    partial file; ``uuid`` filenames keep concurrent turns collision-free),
    prunes oldest-first to the file/byte caps without ever deleting the
    just-written file, and returns the repo-relative POSIX address string
    stored as ``output_address``. Persistence is best-effort for the turn
    itself: callers must never let a persistence failure fail the turn —
    wrap the call so an OSError degrades to ``output_address = None``
    instead of raising.
    """
    out_dir = _brain_outputs_dir(project_root, session_key)
    for stale_temp in out_dir.glob(".tmp-*.json"):
        try:
            stale_temp.unlink()
        except FileNotFoundError:
            continue
    safe = _sanitize_response_id(response_id)
    filename = safe + "_" + uuid.uuid4().hex + ".json"
    target = out_dir / filename
    created = time.strftime("%Y-%m-%dT%H:%M:%SZ", clock())
    full_text = str(full_output or "")
    blocks = list(xml_blocks or [])
    # Byte counts use strict encoding; compute them inside the guard
    # below so a lone surrogate raises OSError instead of escaping.
    try:
        output_byte_count = len(full_text.encode("utf-8"))
        xml_byte_count = len(json.dumps(blocks).encode("utf-8"))
    except (TypeError, ValueError):
        raise OSError("brain-output artifact contains non-encodable text")
    payload = {
        "task_id": str(task_id or ""),
        "session_key": str(session_key or ""),
        "response_id": str(response_id or ""),
        "created_at_utc": created,
        "truncated": bool(truncated),
        "byte_counts": {
            "output": output_byte_count,
            "xml_blocks": xml_byte_count,
        },
        "xml_blocks": blocks,
        "full_output": full_text,
        "block_count": (block_count if block_count is not None else len(blocks)),
        "raw_bytes": (raw_bytes if raw_bytes is not None else output_byte_count),
        "diagnostics": diagnostics,
    }
    # Address is repo-relative POSIX so the Hands can open it from the
    # project root with native tools; never an absolute path (no leak
    # of machine layout into results or transcripts). project_root is
    # guaranteed truthy here: _brain_outputs_dir above raised otherwise.
    try:
        rel = target.relative_to(Path(project_root).expanduser().resolve())
        payload["address"] = str(rel).replace(os.sep, "/")
    except (OSError, RuntimeError, ValueError, TypeError):
        payload["address"] = str(
            Path("tasks")
            / ".sessions"
            / out_dir.parent.name
            / "brain_outputs"
            / filename
        ).replace(os.sep, "/")
    try:
        serialized_payload = json.dumps(payload, ensure_ascii=False)
        serialized_bytes = serialized_payload.encode("utf-8")
    except (TypeError, ValueError):
        raise OSError("brain-output artifact contains non-encodable text")
    if len(serialized_bytes) > BRAIN_OUTPUTS_MAX_BYTES:
        raise OSError("brain-output artifact exceeds the per-session byte cap")

    fd, tmp_name = tempfile.mkstemp(dir=str(out_dir), prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(serialized_bytes)
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    try:
        entries = [
            p
            for p in out_dir.iterdir()
            if p.is_file() and p.suffix == ".json" and not p.name.startswith(".tmp-")
        ]
        entries.sort(key=lambda p: p.stat().st_mtime)
        total = sum(p.stat().st_size for p in entries)
        while (
            len(entries) > BRAIN_OUTPUTS_MAX_FILES or total > BRAIN_OUTPUTS_MAX_BYTES
        ) and len(entries) > 1:
            # Never remove the just-written file, even if it sorts oldest
            # by mtime (clock skew, explicit utime in tests). Pick the
            # oldest *other* entry; if the only candidate is the target
            # itself, stop rather than delete it or miscount the cap.
            try:
                target_resolved = target.resolve()
            except (OSError, RuntimeError):
                target_resolved = None
            candidate = None
            for entry in entries:
                if entry == target:
                    continue
                if target_resolved is not None:
                    try:
                        if entry.resolve() == target_resolved:
                            continue
                    except (OSError, RuntimeError):
                        pass
                candidate = entry
                break
            if candidate is None:
                # Only the target remains; cannot prune further.
                break
            entries.remove(candidate)
            try:
                total -= candidate.stat().st_size
                candidate.unlink()
            except OSError:
                break
    except OSError:
        pass
    return payload["address"]


# Guardrail for path injection (state-machine hotfix round).
_READ_MAX_BYTES = 2_000_000  # oversized files are refused outright


def _workspace_root() -> Path:
    """Repo root for context reads; override via ``BRAIN_WORKSPACE_ROOT``.

    Resolution order (issue #24): an explicit ``BRAIN_WORKSPACE_ROOT``
    override wins outright; otherwise auto-resolve the ACTIVE project root
    (``BRAIN_PROJECT_ROOT``, then a cwd ``tasks/`` walk-up) so the bundle and
    the file-pull tools read the project the turn actually runs in, never the
    directory this bridge happens to be installed into. Only when both fail
    does it fall back to the install dir, with a loud stderr note naming the
    remedy.
    """
    override = os.environ.get("BRAIN_WORKSPACE_ROOT", "").strip()
    if override:
        return Path(override).expanduser().resolve()
    try:
        return _resolve_project_root(None, env=os.environ, cwd=Path.cwd()).resolve()
    except Exception as exc:  # defensive last resort: never break a read
        install_root = Path(__file__).resolve().parent.parent
        print(
            "brain-bridge: could not resolve the active project root "
            f"({exc}); falling back to the bridge install dir {install_root}. "
            "Set BRAIN_PROJECT_ROOT (or BRAIN_WORKSPACE_ROOT) to silence this.",
            file=_debug_stream(),
        )
        return install_root


def _resolve_under_root(rel: str, root: Optional[Path] = None) -> Path:
    """Resolve ``rel`` under the workspace root; raise ValueError on escape."""
    base = (root if root is not None else _workspace_root()).resolve()
    candidate = (base / rel).resolve()  # realpath: kills symlink escape
    if candidate != base and base not in candidate.parents:
        raise ValueError(f"path outside workspace root: {rel!r}")
    return candidate


def _explicit_root(project_root: Optional[str]) -> Optional[Path]:
    """Coerce an optional project-root string to a resolved Path.

    ``None`` stays ``None`` so callers fall back to ``_workspace_root()``;
    this is the shared coercion for the file-pull tools so an explicitly
    passed root always beats ambient resolution (issue #24).
    """
    if project_root is None:
        return None
    return Path(project_root).expanduser().resolve()


_TASK_DIFF_BEGIN = "<!-- BEGIN_GIT_DIFF -->"
_TASK_DIFF_END = "<!-- END_GIT_DIFF -->"
_TASK_FILE_MARKER = "[task-file:"
_TASK_KANBAN_DIRS = ("in-progress", "qa", "backlog", "completed", "archive")
# Defaults only — both are overridable at runtime via environment
# variables (see _task_attach_cap / _task_diff_cap below). These caps
# bound a single attachment; the shared allocator bounds the whole turn.
_TASK_ATTACH_CAP = 60000
_TASK_DIFF_CAP = 200000


def _task_id_ok(tid: object) -> bool:
    """Allowlist for task ids: letters, digits,
    underscore, hyphen; must start alnum; max 64 chars. Blocks
    traversal (../), separators (/), and glob metacharacters (*?[]).
    Uses the module-level compiled _TASK_ID_RE (shared with the
    history-path sanitizer — do NOT redefine it here)."""
    return isinstance(tid, str) and bool(_TASK_ID_RE.match(tid))


def _resolve_task_file(task_id: str, project_root: Optional[str] = None) -> Path | None:
    """Resolve a Brain task_id to its task file (None when unresolvable).

    Tries `<task_id>-*.md` in each Kanban dir (lane order: in-progress,
    qa, backlog, completed, archive — first match wins; active work
    beats backlog), then
    progressively strips one known lane suffix (`-qa`, `-backlog`,
    `-in-progress`, `-completed`, `-archive`) so session id `194-qa`
    finds task file `194-*.md`, then falls back to the leading numeric
    id (`200-foo` → `200`) because task ids in this repo are numeric
    while callers often pass the full filename stem including the
    slug; hyphenated ids without a lane suffix or numeric head never
    over-strip. The allowlist rejects traversal,
    separators, and glob metacharacters before any filesystem touch.
    Roots tried in order: explicit ``project_root`` (when it holds a
    ``tasks/`` dir — the sessions resolver already honors it, the task
    resolver must too), then the workspace root. Never raises —
    returns None instead.
    """
    try:
        if not _task_id_ok(task_id):
            return None
        tid = task_id.strip()
        roots: list[Path] = []
        if project_root:
            _pr = Path(project_root).expanduser()
            try:
                if (_pr / "tasks").is_dir():
                    roots.append(_pr / "tasks")
            except OSError:
                pass
        roots.append(_workspace_root() / "tasks")
        candidates = [tid]
        for _suffix in ("-qa", "-backlog", "-in-progress", "-completed", "-archive"):
            if candidates[-1].endswith(_suffix) and len(candidates[-1]) > len(_suffix):
                candidates.append(candidates[-1][: -len(_suffix)])
        _head = candidates[-1].split("-", 1)[0]
        if _head.isdigit() and _head != candidates[-1]:
            candidates.append(_head)
        for cand in candidates:
            for root in roots:
                for lane in _TASK_KANBAN_DIRS:
                    matches = sorted((root / lane).glob(cand + "-*.md"))
                    if matches:
                        return matches[0]
        return None
    except Exception:
        return None


def _diff_block_end(tail: str) -> int:
    """Index of the closing marker in ``tail`` (the text after BEGIN).

    The marker string can appear INSIDE a diff body — a task that edits
    this very module defines ``_TASK_DIFF_END`` in its own source — so
    the FIRST occurrence is not reliably the block end. That made the
    diff attach stop a few lines into ``server.py`` and left the seat
    judging a change set it could not see.

    The injected shape is a fenced ```diff body followed by the marker,
    so when the body opens a fence the block ends at the first marker
    AFTER that fence closes. Blocks without a fence (hand-written, or
    the template placeholder) fall back to the first marker.
    """
    lead = len(tail) - len(tail.lstrip())
    body = tail[lead:]
    if body.startswith("```"):
        open_end = body.find("\n")
        if open_end >= 0:
            close = body.find("\n```", open_end)
            if close >= 0:
                line_end = body.find("\n", close + 1)
                if line_end < 0:
                    line_end = len(body)
                marker = tail.find(_TASK_DIFF_END, lead + line_end)
                if marker >= 0:
                    return marker
    return tail.find(_TASK_DIFF_END)


def _strip_task_diff(text: str, rel: str) -> tuple[str, int, bool]:
    """Cut ALL Factual Git Diff blocks; return (cleaned, omitted, truncated).

    An unclosed BEGIN (no END after it) cuts to EOF and sets
    truncated=True; a lone END marker is left untouched.
    """
    parts: list[str] = []
    rest = text
    omitted = 0
    truncated = False
    while True:
        start = rest.find(_TASK_DIFF_BEGIN)
        if start < 0:
            parts.append(rest)
            break
        parts.append(rest[:start])
        tail = rest[start + len(_TASK_DIFF_BEGIN) :]
        end = _diff_block_end(tail)
        if end < 0:
            omitted += tail.count("\n") + 1
            truncated = True
            break
        omitted += tail.count("\n", 0, end) + 1
        rest = tail[end + len(_TASK_DIFF_END) :]
    if not omitted:
        return text, 0, False
    note = (
        f"[Factual Git Diff omitted — {omitted} lines. You have no file "
        + "tools in this turn: quote the paths you need in your verdict "
        + "and the Hands will feed them as fed-context under the same "
        + "task_id.]"
    )
    if truncated:
        note += (
            " [diff truncated: unclosed block cut to EOF — scope past "
            "the cut is UNVERIFIABLE, never REJECTED]"
        )
    return "".join(parts) + note, omitted, truncated


def _build_task_attach(task_id: str, project_root: Optional[str] = None) -> str:
    """Assemble the labeled task-file block ('' when unresolvable).

    Contains the task file's working content (Goal/Notes/TODOs/AC/
    evidence/log) minus the Factual Git Diff block, fenced so the
    XML extractor never mistakes task prose for Brain output blocks.
    Content caps at _TASK_ATTACH_CAP chars. Never raises.
    """
    try:
        path = _resolve_task_file(task_id, project_root=project_root)
        if path is None:
            return ""
        text = path.read_text(encoding="utf-8", errors="replace")
        # Resolve attachment labels against the caller's project_root first so
        # multi-project relay turns preserve relative paths instead of falling
        # back to bare filenames when project_root != _workspace_root().
        base_root = (Path(project_root) if project_root else _workspace_root()).resolve()
        try:
            rel = path.resolve().relative_to(base_root).as_posix()
        except (OSError, ValueError):
            rel = path.name
        cleaned, _omitted, _truncated = _strip_task_diff(text, rel)
        _cap = _task_attach_cap()
        if len(cleaned) > _cap:
            cleaned = (
                cleaned[:_cap]
                + "\n[...truncated — remainder NOT sent. Judge visible "
                + "only; mark unseen UNVERIFIABLE, NEVER REJECTED. You "
                + "have no file tools: quote needed paths and the Hands "
                + "will feed them as fed-context under the same task_id.]"
            )
        tid = task_id.strip() if isinstance(task_id, str) else "task"
        # V1 guard: break fence parsing invisibly so embedded fences in
        # task content cannot close our block early.
        cleaned = cleaned.replace(chr(96) * 3, chr(96) * 2 + chr(8203) + chr(96))
        return (
            f"{_TASK_FILE_MARKER}{tid}: {rel}]\n" + "```markdown\n" + cleaned + "\n```"
        )
    except Exception as exc:  # never fail a turn on attach problems
        print(f"brain-bridge: task attach skipped ({exc})", file=_debug_stream())
        return ""


def extract_task_diff(text: str) -> str:
    """Return the raw Factual Git Diff block bodies, joined ('' when none).

    Pure: no filesystem touch. An unclosed BEGIN cuts to EOF.
    """
    bodies: list[str] = []
    rest = text
    while True:
        start = rest.find(_TASK_DIFF_BEGIN)
        if start < 0:
            break
        tail = rest[start + len(_TASK_DIFF_BEGIN) :]
        end = _diff_block_end(tail)
        if end < 0:
            bodies.append(tail)
            break
        bodies.append(tail[:end])
        rest = tail[end + len(_TASK_DIFF_END) :]
    return "\n".join(bodies)


_GENERATED_LOCKFILE_NAMES = frozenset(
    {"uv.lock", "package-lock.json", "pnpm-lock.yaml", "yarn.lock"}
)
_ARCHIVE_RENAME_MIN_SIMILARITY = 98
_DIFF_OPEN_FENCE_RE = re.compile(r"^(`{3,})(?:diff)?\s*$")
_DIFF_CLOSE_FENCE_RE = re.compile(r"^(`{3,})\s*$")
_SIMILARITY_INDEX_RE = re.compile(r"^similarity index (\d+)%\s*$")


def _diff_summarize_enabled() -> bool:
    """Return True unless BRAIN_DIFF_SUMMARIZE_GENERATED explicitly disables summarization.

    Allows an operator to request raw unsummarized lockfile/harness/archive hunks
    without changing code or tool signatures.
    """
    raw = os.environ.get("BRAIN_DIFF_SUMMARIZE_GENERATED")
    if raw is None or not raw.strip():
        return True
    return raw.strip().lower() not in {"0", "false", "no", "off"}


def _unwrap_diff_fence(text: str) -> tuple[str, str, str]:
    """Detach one outer `````diff ... ````` wrapper written by stage_and_inject_diff.

    Returns ``(prefix, inner, suffix)`` with ``prefix + inner + suffix == text``.
    Leaves multi-block or non-outer fences untouched so embedded diff text is safe.
    """
    lines = text.splitlines(keepends=True)
    first_idx = next((i for i, ln in enumerate(lines) if ln.strip()), None)
    last_idx = next((i for i in range(len(lines) - 1, -1, -1) if lines[i].strip()), None)
    if first_idx is None or last_idx is None or first_idx >= last_idx:
        return "", text, ""
    m_open = _DIFF_OPEN_FENCE_RE.match(lines[first_idx].rstrip("\r\n"))
    m_close = _DIFF_CLOSE_FENCE_RE.match(lines[last_idx].rstrip("\r\n"))
    if not m_open or not m_close or len(m_close.group(1)) < len(m_open.group(1)):
        return "", text, ""
    # Refuse to unwrap when an interior column-0 closing fence exists (multiple blocks).
    for mid in lines[first_idx + 1 : last_idx]:
        if _DIFF_CLOSE_FENCE_RE.match(mid.rstrip("\r\n")):
            return "", text, ""
    prefix = "".join(lines[: first_idx + 1])
    inner = "".join(lines[first_idx + 1 : last_idx])
    suffix = "".join(lines[last_idx:])
    return prefix, inner, suffix


def _unquote_git_path(raw: str) -> str:
    """Unwrap optional git C-style surrounding quotes without raising."""
    cleaned = raw.strip().rstrip("\t")
    if len(cleaned) >= 2 and cleaned[0] == '"' and cleaned[-1] == '"':
        cleaned = cleaned[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    return cleaned


def _strip_git_ab_prefix(raw: str, side: str) -> Optional[str]:
    """Normalize one git diff path header, returning None for /dev/null."""
    cleaned = _unquote_git_path(raw)
    if not cleaned or cleaned == "/dev/null":
        return None
    prefix = f"{side}/"
    if cleaned.startswith(prefix):
        cleaned = cleaned[len(prefix) :]
    return cleaned or None


def _parse_diff_git_header_paths(header_line: str) -> tuple[Optional[str], Optional[str]]:
    """Extract (old_path, new_path) from a column-0 ``diff --git`` header line."""
    rest = header_line[len("diff --git ") :].rstrip("\r\n")
    # Handle quoted git paths first (e.g. '"a/foo bar" "b/foo bar"').
    if rest.startswith('"'):
        parts = re.findall(r'"(?:\\.|[^"\\])*"', rest)
        if len(parts) >= 2:
            return (
                _strip_git_ab_prefix(parts[0], "a"),
                _strip_git_ab_prefix(parts[1], "b"),
            )
    # Standard unquoted form: a/<old> b/<new>.
    marker = " b/"
    idx = rest.rfind(marker)
    if idx > 0 and rest.startswith("a/"):
        old_raw = rest[:idx]
        new_raw = rest[idx + 1 :]
        return (
            _strip_git_ab_prefix(old_raw, "a"),
            _strip_git_ab_prefix(new_raw, "b"),
        )
    tokens = rest.split()
    if len(tokens) >= 2:
        return (
            _strip_git_ab_prefix(tokens[0], "a"),
            _strip_git_ab_prefix(tokens[1], "b"),
        )
    return None, None


def _split_git_diff_sections(text: str) -> tuple[str, list[str]]:
    """Split unified diff text on column-0 ``diff --git `` lines only.

    Hunk body lines always carry a ``+``, ``-``, or leading space prefix, so
    embedded ``diff --git`` text inside source or test files never triggers a split.
    """
    lines = text.splitlines(keepends=True)
    preamble_lines: list[str] = []
    sections: list[list[str]] = []
    current: Optional[list[str]] = None
    for line in lines:
        if line.startswith("diff --git "):
            if current is not None:
                sections.append(current)
            current = [line]
        elif current is None:
            preamble_lines.append(line)
        else:
            current.append(line)
    if current is not None:
        sections.append(current)
    return "".join(preamble_lines), ["".join(sec) for sec in sections]


def _parse_git_diff_section(section: str) -> dict[str, Any]:
    """Parse headers, status, line counts, and raw 16-hex SHA-256 for one file section."""
    lines = section.splitlines()
    old_path, new_path = (
        _parse_diff_git_header_paths(lines[0]) if lines else (None, None)
    )
    rename_from: Optional[str] = None
    rename_to: Optional[str] = None
    similarity: Optional[int] = None
    is_new = False
    is_deleted = False
    is_binary = False
    added = 0
    removed = 0
    in_hunk = False

    for line in lines[1:]:
        if not in_hunk:
            if line.startswith("@@ "):
                in_hunk = True
                continue
            if line.startswith("new file mode "):
                is_new = True
            elif line.startswith("deleted file mode "):
                is_deleted = True
            elif line.startswith("rename from "):
                rename_from = _unquote_git_path(line[len("rename from ") :])
            elif line.startswith("rename to "):
                rename_to = _unquote_git_path(line[len("rename to ") :])
            elif line.startswith("Binary files ") or line == "GIT binary patch":
                is_binary = True
            elif line.startswith("--- "):
                old_path = _strip_git_ab_prefix(line[4:], "a")
            elif line.startswith("+++ "):
                new_path = _strip_git_ab_prefix(line[4:], "b")
            else:
                m_sim = _SIMILARITY_INDEX_RE.match(line)
                if m_sim:
                    similarity = int(m_sim.group(1))
        else:
            # Count only real hunk additions and removals; ignore hunk markers and no-newline notes.
            if line.startswith("@@ "):
                continue
            if line.startswith("+"):
                added += 1
            elif line.startswith("-"):
                removed += 1

    is_rename = bool(rename_from and rename_to)
    if is_rename:
        old_path = rename_from
        new_path = rename_to
    if is_rename and similarity is not None:
        status = f"R{similarity:03d}"
    elif is_new or old_path is None:
        status = "A"
    elif is_deleted or new_path is None:
        status = "D"
    else:
        status = "M"

    return {
        "old_path": old_path,
        "new_path": new_path,
        "is_rename": is_rename,
        "similarity": similarity,
        "is_binary": is_binary,
        "status": status,
        "added": added,
        "removed": removed,
        "sha256": hashlib.sha256(section.encode("utf-8")).hexdigest()[:16],
    }


def _classify_generated_section(info: dict[str, Any]) -> Optional[str]:
    """Return a summary category only for approved generated or rename-only archive paths.

    Fail-closed: hand-authored code, docs, tests, direct edits under tasks/archive/,
    low-similarity (<98%) renames, and moves out of harnesses/ always return None.
    """
    old_path = info.get("old_path")
    new_path = info.get("new_path")
    active_paths = [p for p in (old_path, new_path) if isinstance(p, str) and p]
    if not active_paths:
        return None
    if any(".." in PurePosixPath(p).parts for p in active_paths):
        return None
    if all(PurePosixPath(p).name in _GENERATED_LOCKFILE_NAMES for p in active_paths):
        return "lockfile"
    if all(p.startswith("harnesses/") for p in active_paths):
        return "generated-harness"
    if (
        info.get("is_rename")
        and isinstance(new_path, str)
        and new_path.startswith("tasks/archive/")
        and isinstance(info.get("similarity"), int)
        and info["similarity"] >= _ARCHIVE_RENAME_MIN_SIMILARITY
    ):
        return "archive-rename"
    return None


def summarize_generated_diff(diff: str) -> str:
    """Summarize lockfiles, generated harnesses/ copies, and R098-R100 archive renames.

    Pure stdlib helper: operates directly on extracted Factual Git Diff text with
    zero subprocess calls. Keeps all hand-authored code, doc, and test hunks
    verbatim. Embeds a 16-hex SHA-256 of each summarized section so any edit
    changes relay diff_hash and prevents false spin-pauses or false dedup.
    Returns ``diff`` byte-for-byte unchanged when no generated section matches
    or when ``BRAIN_DIFF_SUMMARIZE_GENERATED`` disables summarization.
    """
    if not diff or not _diff_summarize_enabled():
        return diff
    fence_prefix, inner, fence_suffix = _unwrap_diff_fence(diff)
    preamble, sections = _split_git_diff_sections(inner)
    if not sections:
        return diff

    summary_lines: list[str] = []
    summarized_raw_chars = 0
    verbatim_sections: list[str] = []

    for section in sections:
        info = _parse_git_diff_section(section)
        category = _classify_generated_section(info)
        if category is None:
            verbatim_sections.append(section)
            continue
        summarized_raw_chars += len(section)
        if info["is_rename"]:
            path_display = f"{info['old_path']} -> {info['new_path']}"
        else:
            path_display = str(info["new_path"] or info["old_path"] or "unknown")
        stat_part = "binary" if info["is_binary"] else f"+{info['added']}/-{info['removed']} lines"
        summary_lines.append(
            f"{info['status']}\t{path_display} | {stat_part} | sha256={info['sha256']} | {category}"
        )

    if not summary_lines:
        return diff

    summary_body = "\n".join(summary_lines)
    header = (
        f"[generated-diff-summary: {len(summary_lines)} file(s) summarized "
        f"({summarized_raw_chars} -> {len(summary_body)} chars); "
        "hand-authored hunks below remain verbatim; full raw hunks stay on disk in the task file]\n"
    )
    summary_block = header + summary_body + "\n"
    if verbatim_sections:
        assembled = preamble + summary_block + "\n" + "".join(verbatim_sections)
    else:
        assembled = preamble + summary_block
    return fence_prefix + assembled + fence_suffix


def build_diff_attach(task_id: str, project_root: Optional[str] = None) -> str:
    """Assemble the labeled changed-hunks block.

    Hand-authored hunks stay verbatim. Lockfiles, generated ``harnesses/``
    copies, and ``R098``-``R100`` ``tasks/archive/`` renames attach as
    compact ``--name-status`` / ``--stat`` summaries with raw section
    digests. Content caps at _TASK_DIFF_CAP chars with a truncation note
    that orders UNVERIFIABLE-not-REJECTED for unseen scope (the Brain has
    no file tools, so the note addresses pulls to the Hands, never to the
    Brain). When the hunks cannot attach, an inline UNAVAILABLE/EMPTY note
    is returned INSTEAD of "" — stderr is invisible to the model, so a
    silent "" made the Brain reject blind ("no diff present, cannot
    judge"); the inline note tells it WHY (unresolvable file vs empty
    diff block) and the remedy (pass project_root, or paste hunks inline).
    Never raises.
    """
    try:
        tid = task_id.strip() if isinstance(task_id, str) else "task"
        path = _resolve_task_file(task_id, project_root=project_root)
        if path is None:
            print(
                f"brain-bridge: diff attach skipped "
                f"(task file unresolvable for {task_id!r})",
                file=_debug_stream(),
            )
            return (
                f"[changed-hunks:{tid}: UNAVAILABLE — task file "
                f"unresolvable for {task_id!r}. The server could not "
                f"find the task file (wrong project_root, or the task "
                f"lives in another install). Remedy: retry with the "
                f"correct project_root, or paste the Factual Git Diff "
                f"hunks inline. Do NOT reject blind on missing hunks."
            )
        text = path.read_text(encoding="utf-8", errors="replace")
        diff = extract_task_diff(text)
        if not diff.strip():
            print(
                f"brain-bridge: diff attach skipped "
                f"(no Factual Git Diff block in {path.name})",
                file=_debug_stream(),
            )
            return (
                f"[changed-hunks:{tid}: EMPTY — no Factual Git Diff "
                f"block in {path.name} yet. Stage the diff first "
                f"(stage_and_inject_diff), then re-run this turn. "
                f"Do NOT reject blind on missing hunks."
            )
        # Summarize lockfiles, generated harnesses/ copies, and R098-R100 archive renames
        # before cap enforcement so generated bloat never truncates hand-authored hunks.
        diff = summarize_generated_diff(diff)
        # Resolve attachment labels against the caller's project_root first so
        # multi-project relay turns preserve relative paths instead of falling
        # back to bare filenames when project_root != _workspace_root().
        base_root = (Path(project_root) if project_root else _workspace_root()).resolve()
        try:
            rel = path.resolve().relative_to(base_root).as_posix()
        except (OSError, ValueError):
            rel = path.name
        _cap = _task_diff_cap()
        if len(diff) > _cap:
            diff = (
                diff[:_cap]
                + f"\n[...diff truncated at {_cap} chars — "
                + "hunks past this point were NOT sent. Judge only what "
                + "is visible above: pass visible scope, mark the unseen "
                + "remainder UNVERIFIABLE, and NEVER emit REJECTED on "
                + "evidence past the truncation point. You have no file "
                + "tools in this turn, so do NOT attempt to pull the "
                + "remainder yourself. If you need specific paths to "
                + "finish, quote them in your verdict and the Hands will "
                + "pull them via read_file and re-run QA.]"
            )
        # Same V1 guard as the task attach: break fence parsing invisibly
        # so embedded fences in diff content cannot close our block early.
        diff = diff.replace(chr(96) * 3, chr(96) * 2 + chr(8203) + chr(96))
        return f"[changed-hunks:{tid}: {rel}]\n" + "```diff\n" + diff + "\n```"
    except Exception as exc:  # never fail a turn on attach problems
        print(f"brain-bridge: diff attach skipped ({exc})", file=_debug_stream())
        tid = task_id.strip() if isinstance(task_id, str) else "task"
        return (
            f"[changed-hunks:{tid}: UNAVAILABLE — attach raised "
            f"({exc}). Retry the turn; if it persists, paste the "
            f"Factual Git Diff hunks inline. Do NOT reject blind "
            f"on missing hunks."
        )


def _failsafe_qa_attach(
    user_prompt: object,
    task_id: object,
    project_root: Optional[str] = None,
) -> str:
    """Return the diff-attach block for QA-like prompts ('' otherwise).

    Keyword gate only: fires when the prompt reads like a QA/reviewer
    turn ("qa engineer", "code reviewer", "adversarial"). Lets QA turns
    carry the changed hunks even when the caller forgot include_diff.
    Never raises (build_diff_attach never raises).
    """
    if _qa_like_prompt(user_prompt):
        return build_diff_attach(
            task_id.strip() if isinstance(task_id, str) else "",
            project_root=project_root,
        )
    return ""


def _extract_unclosed_tail(text: str) -> str | None:
    """Return the truncated trailing block for the first line-start
    allowlisted opener with no matching close tag after it, else None.
    Pure helper for the truncation fallback in ``extract_xml_blocks``.

    Two QA-hotfix guards keep broken output from becoming live
    instructions. First, the tag NAME alone decides allowlist membership:
    it is lowercased before the close-tag check, and attributes never
    participate (the opener regex already captures only the name). Second,
    trailing PROSE is cut: a blank line followed by a line that does not
    open XML ends the block, because prose after a broken block is
    conversation, not instructions — the Hands executes whatever lands in
    ``xml_blocks``. Pretty-printed XML (blank line followed by another
    ``<`` line) passes through untouched. Empty remainder means None.
    """
    for m in _XML_UNCLOSED_RE.finditer(text):
        # Lowercase: the close-tag search below is case-insensitive, and
        # the allowlist match above already ignored case — the name, not
        # its surface form or attributes, carries the decision.
        name = m.group(1).lower()
        close_re = re.compile(r"</" + name + r"\s*>", re.IGNORECASE)
        if close_re.search(text, m.end()):
            continue
        lines = text[m.start() :].split("\n")
        cut = len(lines)
        for i, line in enumerate(lines):
            if line.strip():
                continue
            # Blank line: peek at the next non-blank line. XML continues
            # only when it opens another tag; prose ends the block here.
            for nxt in lines[i + 1 :]:
                if not nxt.strip():
                    continue
                if not nxt.lstrip().startswith("<"):
                    cut = i
                break
            if cut != len(lines):
                break
        tail = "\n".join(lines[:cut]).rstrip()
        if tail:
            return tail
    return None


#: Strict XML reject codes. Bare unclosed trailing blocks and truncated
#: ```xml fences (no closed block inside) raise instead of extracting.
#: Non-string input raises the contract code. Explicit ```xml fences
#: holding complete allowlisted blocks extract via the fallback below
#: (manual copy-paste mode); other fences stay documentation-only.
STRICT_XML_FENCE_FALLBACK_CODE = "XML_STRICT_REJECT_FENCE_FALLBACK"
STRICT_XML_UNCLOSED_CODE = "XML_STRICT_REJECT_UNCLOSED_TAIL"
STRICT_XML_CONTRACT_CODE = "XML_STRICT_REJECT_CONTRACT"


def _strict_reject(code: str, msg: str) -> None:
    """Fail closed on lenient XML input with an explicit code.

    Never returns: raises ValueError carrying the code so the caller
    reports instead of executing repaired instructions.
    """
    raise ValueError(f"{code}: {msg}")


def extract_xml_blocks(output: str) -> list[str]:
    """Return verbatim XML control blocks in document order. Bare
    unfenced blocks extract first (automatic mode); when none exist,
    allowlisted blocks inside explicit ```xml fences extract as the
    manual copy-paste fallback (other fences stay documentation-only).
    Bare unclosed trailing openers are rejected, never repaired.
    Empty list means plain conversation — the Hands takes the whole
    output. Input contract is ``str``: non-string input raises
    ``ValueError`` with a strict code instead of a bare ``TypeError``."""
    if not isinstance(output, str):
        _strict_reject(
            STRICT_XML_CONTRACT_CODE,
            f"expected str input, got {type(output).__name__}",
        )
    _strip_fences(output)  # diagnostics only: populates _last_fence_drops
    # The bare scan runs on the line-accurate mask, never on the regex strip:
    # the strip mis-slices nested fences and would let a documentation sample
    # extract as a real block.
    clean = _mask_fenced_code(output)
    blocks = _bare_blocks(clean)
    if blocks:
        return blocks
    tail = _extract_unclosed_tail(clean)
    if tail:
        _strict_reject(
            STRICT_XML_UNCLOSED_CODE,
            "unclosed trailing block: re-emit the complete block bare or inside a four-backtick ```xml fence",
        )
    fence_blocks: list[str] = []
    segments = _xml_fence_segments(output)
    for index, (opener_start, body_start, body_end, body) in enumerate(segments):
        found = _extract_complete_blocks(body)
        if not found:
            # Rescue: a three-backtick fence cannot hold a body with its own
            # fenced samples (the inner bare run closes it), so the complete
            # block sits past the truncated body and the turn used to be
            # rejected outright (whole answer withheld, forcing a costly full
            # re-emit). Look forward from the opener, bounded by the next one;
            # a genuinely truncated block finds nothing and still falls
            # through to the strict reject.
            scan_end = (
                segments[index + 1][0] if index + 1 < len(segments) else len(output)
            )
            found = _rescue_fenced_block(output[opener_start:scan_end])
        fence_blocks.extend(found)
    if fence_blocks:
        return fence_blocks
    for _opener_start, _body_start, _body_end, body in segments:
        if _extract_unclosed_tail(body):
            _strict_reject(
                STRICT_XML_FENCE_FALLBACK_CODE,
                "truncated fenced block: re-emit the complete block bare or inside a four-backtick ```xml fence",
            )
    return []


#: Required phase markers per Hands block type (Task 245: semantic gate).
#: Mirrors the templates in ``prompts/fragments/09-hands_protocols.md``.
#: ``failure_report``/``hotfix`` are free-form — only non-empty bodies
#: are required. Matching is word-bound (like ``validate_plan_verdict``)
#: so prose mentions count and only genuinely phaseless blocks fail.
_HANDS_REQUIRED_PHASES = {
    "hands_discovery_task": (
        "validation_phase",
        "context_phase",
        "execution_phase",
        "summary_phase",
    ),
    "hands_implementation_task": (
        "validation_phase",
        "context_phase",
        "execution_phase",
        "bash_phase",
        "documentation_phase",
        "summary_phase",
    ),
    "hands_combined_task": ("validation_phase", "discovery_phase"),
    "failure_report": (),
    "hotfix": (),
}

_ROOT_RE = re.compile(r"\s*<\s*([A-Za-z_][\w.-]*)")

_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)


def _phase_element_present(body: str, phase: str) -> bool:
    """True when ``body`` holds ``phase`` as an opening element.

    Bare words, HTML comments, closing tags, and text outside the root
    body never satisfy the gate — only ``<phase>`` or ``<phase ...>``
    inside the root counts.
    """
    return bool(re.search(rf"<\s*{re.escape(phase)}(?:\s[^>]*)?>", body, re.IGNORECASE))


def validate_hands_xml_blocks(blocks: object) -> list[str]:
    """Check extracted Brain XML against the Hands contract (pure, offline).

    Returns problem strings; empty means semantically valid. The tolerant
    syntax parser (``extract_xml_blocks``) stays unchanged — this runs
    after it and rejects only blocks that are structurally incomplete:
    unknown roots, missing close tags (truncation), empty bodies, or
    missing required phase markers. Valid existing outputs always pass.
    """
    if not isinstance(blocks, (list, tuple)) or not blocks:
        return ["no xml blocks to validate"]
    problems: list[str] = []
    for i, block in enumerate(blocks):
        if not isinstance(block, str) or not block.strip():
            problems.append(f"block {i}: empty block")
            continue
        m = _ROOT_RE.match(block)
        root = m.group(1).lower() if m else ""
        if root not in _HANDS_REQUIRED_PHASES:
            problems.append(f"block {i}: unexpected root <{root or '?'}>")
            continue
        tag = m.group(1) if m else root
        close_m = re.search(rf"</\s*{re.escape(tag)}\s*>", block, re.IGNORECASE)
        if not close_m:
            problems.append(f"block {i} <{root}>: missing close tag (truncated?)")
            continue
        open_m = re.search(rf"<\s*{re.escape(tag)}(?:\s[^>]*)?>", block, re.IGNORECASE)
        raw_body = (
            block[open_m.end() : close_m.start()]
            if open_m and close_m.start() >= open_m.end()
            else ""
        )
        body = _COMMENT_RE.sub("", raw_body)
        if not body.strip():
            problems.append(f"block {i} <{root}>: empty body")
            continue
        for phase in _HANDS_REQUIRED_PHASES[root]:
            if not _phase_element_present(body, phase):
                problems.append(
                    f"block {i} <{root}>: missing required <{phase}> element"
                )
    return problems

# --- Configurable caps (blank-means-unset, mirrors mcp_common.env) ---

# Every reader below resolves the module global AT CALL TIME so tests
# (and callers) can monkeypatch the constant, and a blank env var means
# "use the documented default" — never zero, never a crash at import.


def _env_positive_int(name: str, default: int) -> int:
    """Read a positive integer env var; blank/unset yields ``default``.

    A malformed or non-positive value is a configuration error the
    operator must see, never a silently clamped cap.
    """
    raw = os.environ.get(name, "")
    if not raw.strip():
        return default
    try:
        value = int(raw.strip())
    except ValueError:
        raise ValueError(
            f"{name}={raw.strip()!r} is not an integer; set a positive "
            "integer or leave it blank"
        ) from None
    if value <= 0:
        raise ValueError(f"{name}={value} must be positive")
    return value


def _task_attach_cap() -> int:
    """Configured task-attachment cap (chars)."""
    return _env_positive_int("BRAIN_TASK_ATTACH_CAP", _TASK_ATTACH_CAP)


def _task_diff_cap() -> int:
    """Configured diff-attachment cap (chars)."""
    return _env_positive_int("BRAIN_TASK_DIFF_CAP", _TASK_DIFF_CAP)


def _ctx_paths_per_file_cap() -> int:
    """Configured per-file cap for ``context_paths`` (chars)."""
    return _env_positive_int("BRAIN_CTX_PER_FILE_CAP", _CTX_PATHS_PER_FILE)


def _ctx_paths_total_cap() -> int:
    """Configured total cap across ``context_paths`` (chars)."""
    return _env_positive_int("BRAIN_CTX_TOTAL_CAP", _CTX_PATHS_TOTAL)


#: Default inline cap (chars) for the brain_turn result payload (output +

#: xml_blocks). The local agent cuts tool results past roughly 2000 lines
#: or 50KB, so an oversized inline payload silently loses its tail —
#: this default keeps the common turn whole and stubs only genuinely
#: huge ones. Override via BRAIN_OUTPUT_INLINE_MAX: blank/unset =
#: default, malformed or non-positive fails loud (shared reader).
_OUTPUT_INLINE_MAX_DEFAULT = 50000


def _output_inline_cap() -> int:
    """Configured inline-output cap (chars) for the turn result."""
    return _env_positive_int("BRAIN_OUTPUT_INLINE_MAX", _OUTPUT_INLINE_MAX_DEFAULT)


def _shape_oversized_result(result: dict) -> None:
    """Stub oversized inline fields in place; no-op when small or unaddressed.

    Why this exists: the local transport truncates big tool results
    mid-payload, so a large Brain REPORT lost its tail and an extracted
    XML block could arrive cut in half. The per-turn artifact under
    brain_outputs already holds the complete output plus xml_blocks, so
    an oversized result keeps its small control fields (status,
    output_address, block_count) inline and replaces the bulky strings
    with pointer lines the Hands reads with native file tools. Small
    results are untouched and byte-identical to the old contract —
    every existing caller and test keeps working unchanged. When
    persistence degraded and no address exists, stubbing would destroy
    the only copy of the text, so inline output stays.
    """
    cap = _output_inline_cap()
    output_text = result.get("output") or ""
    blocks = result.get("xml_blocks") or []
    result["block_count"] = len(blocks)
    # Measure against the same bytes the artifact counted for this turn.
    inline_chars = len(output_text) + len(json.dumps(blocks, ensure_ascii=False))
    address = result.get("output_address")
    if inline_chars <= cap or not address:
        return
    # Pointer stub replaces the inline full text (marker is contract,
    # matching the [brain-output] / [xml] prefix tests and docs).
    result["output"] = (
        "[brain-output] Full Brain output written to "
        + str(address)
        + ". Read it with native file tools; the inline copy is "
        + "omitted to avoid transport truncation."
    )
    if blocks:
        # Extracted XML moves to the artifact; block_count keeps the
        # extractor contract visible so the Hands goes to read it.
        result["block_count"] = len(blocks)
        result["xml"] = (
            "[xml] Extracted XML saved at "
            + str(address)
            + " under key 'xml_blocks'. Read the XML with native file "
            + "tools and execute only the extracted blocks."
        )
        result["xml_blocks"] = []
    else:
        result["block_count"] = 0


#: Default per-file cap for path-injected context (chars). Overridable via

#: ``BRAIN_CTX_PER_FILE_CAP``. Rendering truncates with a resume marker.
#: Raised 60k -> 150k (task 0375): the largest observed single artifact
#: (~181 KB context report) was cut to 60 KB; 150 KB covers that class with
#: headroom while staying a fraction of the 1M input budget.
_CTX_PATHS_PER_FILE = 150000

#: Default total cap across all path-injected files per turn (chars).
#: Overridable via ``BRAIN_CTX_TOTAL_CAP``. Files past the total are
#: skipped with an explicit skipped note — stacked files must never
#: overflow the turn budget on their own. Raised 200k -> 400k alongside
#: the per-file cap so two large files plus the task attach fit one turn.
_CTX_PATHS_TOTAL = 400000


def _paths_base(project_root: Optional[str] = None) -> Path:
    """Base dir for ``context_paths`` reads (cross-install fix).

    An explicit ``project_root`` pointing at an existing directory wins;
    otherwise the workspace root applies. This mirrors the task-file
    resolver's root order (``_resolve_task_file``) so path injection and
    task attach agree on the project instead of diverging when the
    server runs from another install. Invalid values fall back silently
    to the workspace root — resolution failure is reported per file,
    never raised.
    """
    if project_root:
        try:
            if not isinstance(project_root, (str, os.PathLike)):
                raise TypeError(
                    f"project_root is not path-like: {type(project_root)!r}"
                )
            pr = Path(project_root).expanduser()
            if pr.is_dir():
                return pr.resolve()
        except (OSError, TypeError):
            pass
    return _workspace_root()


def build_paths_attach(paths: object, project_root: Optional[str] = None) -> str:
    """Read workspace files for path injection ('' when none).

    Relative paths resolve under the explicit ``project_root`` when one
    is supplied, else under the workspace root (escapes, missing files,
    and unsupported suffixes become explicit ``[unavailable: ...]``
    labels, never silent drops). Files truncate at ``_CTX_PATHS_PER_FILE``
    chars; injection stops at ``_CTX_PATHS_TOTAL`` with a skipped note.
    Pure apart from disk reads; never raises.
    """
    if not isinstance(paths, (list, tuple)):
        return ""
    wanted = [p for p in paths if isinstance(p, str) and p.strip()]
    if not wanted:
        return ""
    blocks: list[str] = []
    used = 0
    base = _paths_base(project_root)
    for rel in wanted:
        # Same range handling as the allocator path (_path_candidates): strip
        # `#Lstart[-end]` before resolution so the fragment breaks neither the
        # root check nor the suffix allowlist. Both entry points share
        # _split_line_range/_slice_text_lines so they cannot drift apart.
        path_part, range_start, range_end, range_error = _split_line_range(rel)
        if range_error is not None:
            blocks.append(f"[unavailable: {rel.strip()} — bad range]")
            continue
        try:
            resolved = _resolve_under_root(path_part, root=base)
        except ValueError:
            blocks.append(f"[unavailable: {rel.strip()} — outside workspace]")
            continue
        sniffed: Optional[str] = None
        sniff_note = ""
        if resolved.suffix.lower() not in _ALLOWED_READ_SUFFIXES:
            # Unlisted suffix (dotfiles like `.env.example`, extensionless
            # files like `Dockerfile`): sniff for plain text instead of
            # refusing outright. Known binaries skip the sniff.
            if resolved.suffix.lower() in _UNREADABLE_SUFFIXES:
                blocks.append(f"[unavailable: {rel.strip()} — unsupported extension]")
                continue
            sniffed = _sniff_text_file(resolved)
            if sniffed is None:
                blocks.append(f"[unavailable: {rel.strip()} — unsupported extension]")
                continue
            sniff_note = " — sniffed text, unlisted extension"
        try:
            if sniffed is None:
                if resolved.stat().st_size > _READ_MAX_BYTES:
                    blocks.append(f"[unavailable: {rel.strip()} — file too large]")
                    continue
                text = resolved.read_text(encoding="utf-8", errors="replace")
            else:
                text = sniffed
        except OSError:
            blocks.append(f"[unavailable: {rel.strip()} — unreadable]")
            continue
        if not text.strip():
            blocks.append(f"[unavailable: {rel.strip()} — empty file]")
            continue
        open_line = f"[path-injected: {rel.strip()}{sniff_note}]"
        if range_start is not None:
            sliced, lo, hi, total = _slice_text_lines(text, range_start, range_end)
            # Empty-selection sentinel is lo == 0: a valid slice can itself
            # be blank (sliced == ""), which must still inject.
            if lo == 0:
                blocks.append(f"[unavailable: {rel.strip()} — empty range]")
                continue
            text = sliced
            open_line = f"[path-injected: {rel.strip()}{sniff_note} — lines {lo}-{hi} of {total}]"
        _per_file = _ctx_paths_per_file_cap()
        _total_cap = _ctx_paths_total_cap()
        if len(text) > _per_file:
            text = text[:_per_file] + f"\n[...truncated at {_per_file} chars]"
        if used + len(text) > _total_cap:
            blocks.append(
                f"[skipped: {rel.strip()} — total budget {_total_cap} chars reached]"
            )
            continue
        used += len(text)
        blocks.append(f"{open_line}\n{text}")
    if not blocks:
        return ""
    return "\n\n---\n\n".join(blocks)


# --- Direct attachment rendering ------------------------------------
# No allocator, no chunking, no part markers: every attachment enters
# whole, bounded only by its own configured cap. Caps still apply
# (task/diff per-attachment caps, ``context_paths`` per-file + shared
# total caps) with an inline truncation note — the Brain judges visible
# scope only and quotes needed paths for follow-ups.


def _fence_guard(text: str) -> str:
    """Break embedded fences invisibly so content cannot close our block."""
    return text.replace(chr(96) * 3, chr(96) * 2 + chr(8203) + chr(96))


def _qa_like_prompt(user_prompt: object) -> bool:
    """Keyword gate for QA/reviewer-shaped prompts (never raises)."""
    lowered = user_prompt.lower() if isinstance(user_prompt, str) else ""
    return (
        "qa engineer" in lowered
        or "code reviewer" in lowered
        or "adversarial" in lowered
    )


def _task_candidate(
    task_id: object, project_root: Optional[str] = None
) -> Optional[dict]:
    """Full task-file attachment candidate (diff stripped).

    ``None`` when the task file is unresolvable — the caller then sends no
    task attachment, exactly as before. Raises ``ValueError`` when the
    configured cap environment value is malformed: a bad configuration
    must fail loudly, never be reported as an unavailable attachment.
    """
    # Read the configured cap OUTSIDE the try: a malformed environment
    # value is a configuration error and must propagate out of the turn.
    cap = _task_attach_cap()
    try:
        path = _resolve_task_file(task_id, project_root=project_root)
        if path is None:
            return None
        text = path.read_text(encoding="utf-8", errors="replace")
        # Resolve attachment labels against the caller's project_root first so
        # multi-project relay turns preserve relative paths instead of falling
        # back to bare filenames when project_root != _workspace_root().
        base_root = (Path(project_root) if project_root else _workspace_root()).resolve()
        try:
            rel = path.resolve().relative_to(base_root).as_posix()
        except (OSError, ValueError):
            rel = path.name
        cleaned, _omitted, _truncated = _strip_task_diff(text, rel)
        tid = task_id.strip() if isinstance(task_id, str) else "task"
        return {
            "kind": "task",
            "path": rel,
            "open_line": f"{_TASK_FILE_MARKER}{tid}: {rel}]",
            "fence_lang": "markdown",
            "text": _fence_guard(cleaned),
            "cap": cap,
        }
    except Exception as exc:  # never fail a turn on attach problems
        print(f"brain-bridge: task attach skipped ({exc})", file=_debug_stream())
        return None


def _diff_candidate(task_id: object, project_root: Optional[str] = None) -> dict:
    """Full changed-hunks candidate; an inline note when unresolved/empty.

    The inline notes matter: stderr is invisible to the model, so a silent
    "" made the Brain reject blind. ``inline`` marks an unbreakable label
    whose text lives in ``open_line``. Raises ``ValueError`` when the
    configured cap environment value is malformed; otherwise never raises.
    """
    tid = task_id.strip() if isinstance(task_id, str) else "task"
    # Same rule as _task_candidate: a malformed cap env value is a
    # configuration error and must propagate out of the turn.
    cap = _task_diff_cap()
    try:
        path = _resolve_task_file(task_id, project_root=project_root)
        if path is None:
            print(
                f"brain-bridge: diff attach skipped "
                f"(task file unresolvable for {task_id!r})",
                file=_debug_stream(),
            )
            return {
                "kind": "diff",
                "path": str(task_id),
                "open_line": (
                    f"[changed-hunks:{tid}: UNAVAILABLE — task file "
                    f"unresolvable for {task_id!r}. The server could not "
                    "find the task file (wrong project_root, or the task "
                    "lives in another install). Remedy: retry with the "
                    "correct project_root, or paste the Factual Git Diff "
                    "hunks inline. Do NOT reject blind on missing hunks."
                ),
                "fence_lang": None,
                "text": "",
                "inline": True,
            }
        text = path.read_text(encoding="utf-8", errors="replace")
        diff = extract_task_diff(text)
        if not diff.strip():
            print(
                f"brain-bridge: diff attach skipped "
                f"(no Factual Git Diff block in {path.name})",
                file=_debug_stream(),
            )
            return {
                "kind": "diff",
                "path": path.name,
                "open_line": (
                    f"[changed-hunks:{tid}: EMPTY — no Factual Git Diff "
                    f"block in {path.name} yet. Stage the diff first "
                    "(stage_and_inject_diff), then re-run this turn. "
                    "Do NOT reject blind on missing hunks."
                ),
                "fence_lang": None,
                "text": "",
                "inline": True,
            }
        # Apply the same generated-diff summarization on the live Relay v2 candidate path
        # so compose_relay_prompt stays well under the 400k prompt cap.
        diff = summarize_generated_diff(diff)
        # Resolve attachment labels against the caller's project_root first so
        # multi-project relay turns preserve relative paths instead of falling
        # back to bare filenames when project_root != _workspace_root().
        base_root = (Path(project_root) if project_root else _workspace_root()).resolve()
        try:
            rel = path.resolve().relative_to(base_root).as_posix()
        except (OSError, ValueError):
            rel = path.name
        return {
            "kind": "diff",
            "path": rel,
            "open_line": f"[changed-hunks:{tid}: {rel}]",
            "fence_lang": "diff",
            "text": _fence_guard(diff),
            "cap": cap,
        }
    except Exception as exc:  # never fail a turn on attach problems
        print(f"brain-bridge: diff attach skipped ({exc})", file=_debug_stream())
        return {
            "kind": "diff",
            "path": str(task_id),
            "open_line": (
                f"[changed-hunks:{tid}: UNAVAILABLE — attach raised "
                f"({exc}). Retry the turn; if it persists, paste the "
                "Factual Git Diff hunks inline. Do NOT reject blind "
                "on missing hunks."
            ),
            "fence_lang": None,
            "text": "",
            "inline": True,
        }


def _inline_path_candidate(rel: str, note: str) -> dict:
    """An unbreakable one-line label candidate for ``context_paths``."""
    return {
        "kind": "context_path",
        "path": rel.strip(),
        "open_line": note,
        "fence_lang": None,
        "text": "",
        "inline": True,
    }


def _split_line_range(rel: str) -> tuple[str, object, object, object]:
    """Split a trailing ``#L<start>[-<end>]`` range off a context path.

    Returns ``(path_part, start, end, error)`` where ``start``/``end`` are
    1-based ints (``end`` is None for the open-ended ``#Lstart-`` form and
    ``None``/``None`` when no range suffix is present). ``error`` is a short
    label fragment (``"bad range"``) when the fragment looks like a range
    but does not parse — the caller turns it into an explicit unavailable
    label, never a silent drop.

    Only a *trailing* ``#L<digits>`` pattern is treated as a range, so a
    literal ``#`` anywhere else in a filename flows through untouched.
    A trailing ``#L`` fragment that does not parse (e.g. ``code.py#Lbad``)
    on a path with a supported readable extension is a caller error and
    returns the ``"bad range"`` error instead of falling through to path
    resolution — the caller labels it explicitly, never silently drops
    it. The same malformed fragment on an unsupported extension flows
    through unchanged so the existing unsupported-extension label wins.
    """
    match = re.search(r"#L(\d+)(?:-(\d*))?$", rel)
    if not match:
        malformed = re.search(r"#L[^/]*$", rel)
        if malformed:
            from pathlib import PurePath as _PurePath

            if (
                _PurePath(rel[: malformed.start()]).suffix.lower()
                in _ALLOWED_READ_SUFFIXES
            ):
                return rel, None, None, "bad range"
        return rel, None, None, None
    try:
        start = int(match.group(1))
    except (TypeError, ValueError):
        return rel, None, None, "bad range"
    end_raw = match.group(2)
    if end_raw is None:
        return rel[: match.start()], start, start, None
    if end_raw == "":
        return rel[: match.start()], start, None, None
    try:
        end = int(end_raw)
    except (TypeError, ValueError):
        return rel, None, None, "bad range"
    return rel[: match.start()], start, end, None


def _slice_text_lines(text: str, start: int, end: object) -> tuple[str, int, int, int]:
    """Slice ``text`` to 1-based ``[start, end]`` (``end=None`` means EOF).

    Clamps out-of-range ends to the file instead of failing, so a stale line
    number from an older revision still yields the nearest content. Returns
    ``(sliced, start, end, total)`` with the *effective* bounds, or
    ``("", 0, 0, total)`` when the range selects nothing (start > end, or
    start past EOF) — the caller turns that into an explicit empty-range
    label, never a silent drop.
    """
    lines = text.splitlines()
    total = len(lines)
    lo = max(start, 1)
    hi = total if end is None else min(end, total)
    if lo > hi or lo > total:
        return "", 0, 0, total
    return "\n".join(lines[lo - 1 : hi]), lo, hi, total


def _path_candidates(paths: object, project_root: Optional[str] = None) -> list[dict]:
    """Full-text candidates for ``context_paths`` ('' labels kept explicit).

    Escapes, missing files, and unsupported suffixes become explicit
    ``[unavailable: ...]`` labels, never silent drops. Raises
    ``ValueError`` when a configured cap environment value is malformed;
    otherwise never raises.
    """
    if not isinstance(paths, (list, tuple)):
        return []
    wanted = [p for p in paths if isinstance(p, str) and p.strip()]
    if not wanted:
        return []
    # Configuration is read once, OUTSIDE the per-file I/O handling: a
    # malformed or non-positive cap must fail loudly, never be reported
    # as an unavailable attachment.
    per_file = _ctx_paths_per_file_cap()
    total_cap = _ctx_paths_total_cap()
    out: list[dict] = []
    base = _paths_base(project_root)
    for rel in wanted:
        # Line-range suffix: strip `#Lstart[-end]` BEFORE workspace resolution,
        # otherwise the fragment breaks both the root check and the suffix
        # allowlist (`file.py#L10-20` has no recognized extension).
        path_part, range_start, range_end, range_error = _split_line_range(rel)
        if range_error is not None:
            out.append(
                _inline_path_candidate(rel, f"[unavailable: {rel.strip()} — bad range]")
            )
            continue
        try:
            resolved = _resolve_under_root(path_part, root=base)
        except ValueError:
            out.append(
                _inline_path_candidate(
                    rel, f"[unavailable: {rel.strip()} — outside workspace]"
                )
            )
            continue
        sniffed: Optional[str] = None
        sniff_note = ""
        if resolved.suffix.lower() not in _ALLOWED_READ_SUFFIXES:
            # Same sniff fallback as the helper path: dotfiles and
            # extensionless text inject; known binaries stay rejected.
            if resolved.suffix.lower() not in _UNREADABLE_SUFFIXES:
                sniffed = _sniff_text_file(resolved)
            if sniffed is None:
                out.append(
                    _inline_path_candidate(
                        rel, f"[unavailable: {rel.strip()} — unsupported extension]"
                    )
                )
                continue
            sniff_note = " — sniffed text, unlisted extension"
        try:
            if sniffed is None:
                if resolved.stat().st_size > _READ_MAX_BYTES:
                    out.append(
                        _inline_path_candidate(
                            rel, f"[unavailable: {rel.strip()} — file too large]"
                        )
                    )
                    continue
                text = resolved.read_text(encoding="utf-8", errors="replace")
            else:
                text = sniffed
        except OSError:
            out.append(
                _inline_path_candidate(
                    rel, f"[unavailable: {rel.strip()} — unreadable]"
                )
            )
            continue
        if not text.strip():
            out.append(
                _inline_path_candidate(
                    rel, f"[unavailable: {rel.strip()} — empty file]"
                )
            )
            continue
        open_line = f"[path-injected: {rel.strip()}{sniff_note}]"
        if range_start is not None:
            sliced, lo, hi, total = _slice_text_lines(text, range_start, range_end)
            # Same sentinel as the helper path above: lo == 0 means no
            # selection; a blank but valid slice still injects.
            if lo == 0:
                out.append(
                    _inline_path_candidate(
                        rel, f"[unavailable: {rel.strip()} — empty range]"
                    )
                )
                continue
            text = sliced
            open_line = f"[path-injected: {rel.strip()}{sniff_note} — lines {lo}-{hi} of {total}]"
        out.append(
            {
                "kind": "context_path",
                "path": rel.strip(),
                "open_line": open_line,
                "fence_lang": None,
                "text": text,
                "cap": per_file,
                # Every context_paths file shares one configured total budget;
                # the allocator enforces the aggregate because the candidates
                # are allocated independently.
                "group": "context_path",
                "group_cap": total_cap,
            }
        )
    return out


def _brain_turn_impl(
    user_prompt: str,
    task_id: Optional[str] = None,
    system_prompt_path: Optional[str] = None,
    include_bundle: bool = True,
    include_diff: bool = False,
    context_paths: Optional[list[str]] = None,
    project_root: Optional[str] = None,
    risk_tier: Optional[str] = None,
    session_id: Optional[str] = None,
    stage: Optional[str] = None,
    kanban_path: Optional[str] = None,
    required_tools: Optional[list[str]] = None,
    _on_progress: Optional[Callable[[int, str], None]] = None,
    force_attach: bool = False,
) -> dict[str, Any]:
    """Send one Brain turn.

    Args:
        user_prompt: Built by the Hands from its current machine state
            (instruction + task file content + prior answers).
        task_id: The BARE task number (digits only, e.g. "215") — never
            a slug, never a suffixed variant like "215qa", "215rev",
            or "215plan". When given, the task file is resolved for the
            task attach and the diff attach (see ``include_bundle`` /
            ``include_diff``). Non-numeric input is rejected before
            anything runs. Omit for one-off turns with no memory.
        system_prompt_path: Ignored legacy kwarg kept for backward
            compatibility with older callers and test fixtures.
        include_bundle: When True (default), prepend the small-file
            context bundle unless the prompt already carries its marker,
            plus the task file's working content (Goal/Notes/TODOs/AC/
            evidence/log minus the Factual Git Diff block, with a
            quoted-paths follow-up) whenever task_id resolves to a file.
            Pass False for tiny calls. The system prompt is untouched.
        include_diff: When True, append the task file's changed hunks
            (Factual Git Diff content, verbatim, capped) whenever
            task_id resolves to a file that carries a diff block.
            Stands alone: honored even on lean turns with
            include_bundle=False (the EMPTY_OUTPUT_RETRY shape) — the
            old bundle gate silently dropped QA diffs on every lean
            retry. When True but nothing attaches, a stderr reason
            says why (unresolvable file vs empty diff block).
            QA and reviewer turns MUST pass True — the Brain judges
            the actual changes, never a summary. Fail-safe: when the
            flag is False but the prompt reads like a QA/reviewer turn
            ("qa engineer", "code reviewer", "adversarial"), the hunks
            still auto-attach with a stderr warning.
        context_paths: Optional workspace file paths to inject server-side
            (e.g. context/tree/signature reports). Each path resolves
            under the workspace root with the read suffix allowlist;
            per-file cap plus total budget apply, problems become explicit
            unavailable labels. Default off. Small pulls stay inline.
        project_root: Optional project dir holding ``tasks/``. Its
            ``tasks/.sessions/`` stores this turn's history (per-project
            sessions), and its ``tasks/`` lanes resolve the task file
            for the task attach and the diff attach. An EXPLICIT root
            must hold ``tasks/`` — otherwise preflight raises instead of
            silently falling back to the workspace root (that silent
            substitution failed whole sagas as "unavailable"). When
            omitted the resolver tries ``BRAIN_PROJECT_ROOT`` /
            ``BRAIN_WORKSPACE_ROOT`` / cwd walk-up; exhaustion raises
            with ``project_root=`` as the remedy. One-off turns (no
            task_id, no session_id) need no root.
        risk_tier: Ignored legacy kwarg kept for backward compatibility
            (legacy risk routing is retired).
        session_id: Optional session key (e.g. "cando-828") — the
            PRIMARY history key (session-first). Pass it alongside
            ``task_id`` so one thread spans every task in the work
            session; pass it alone for taskless turns. When omitted, the
            bridge auto-detects ambient ``OPENCODE_SESSION_ID`` from the
            environment (explicit wins); with neither explicit nor
            ambient session id, a lone ``task_id`` falls back to the
            task-keyed transcript for backward compatibility. Omit both
            (and unset the env var) for one-off turns with no memory.
        stage: Optional turn stage, one of plan / implement / qa /
            review / closure / brainstorm. Unknown stages are rejected so
            a typo can never run as an unscoped turn.
        kanban_path: Optional task-file path under
            ``<project_root>/tasks/`` (e.g. "tasks/qa/257-x.md").
            Paths escaping the tasks/ lanes are rejected.
        required_tools: Optional list of tool names the turn's stage
            requires (e.g. ["default.question"]). Shape is validated
            before mode dispatch.
        force_attach: When True, skip QA-to-review payload deduplication
            and re-attach the full diff, context paths, and task file.
            ``BRAIN_RELAY_FORCE_ATTACH`` has the same effect. Default False.

    Returns:
        {"status": "XML_EXTRACTED"|"REPORT", "xml_blocks": [...],
         "output": <full text>, "model": <model id>}.
        Hands rule: take ``xml_blocks`` when non-empty, else ``output``.
        Questions for the admin travel inside ``output`` — relay them to
        the Manager and feed the answer back as the next ``user_prompt``
        (with the same ``task_id`` so history continues).
        ``relay`` forwards the turn to the Brain ACP Chat relay.
        ``manual`` and retired ``automatic`` return ``MODE_LOCKED_MANUAL``.
    """
    # Request preflight FIRST (GitHub issue 18): local validation before
    # any load, attach, import, or model call. An explicit project_root
    # without tasks/ raises here instead of silently substituting the
    # workspace root; suffixed task_ids are rejected; session_id is the
    # primary history key and coexists with task_id (session-first:
    # history continues under the session while the task file and diff
    # still resolve from task_id); neither id means a one-off turn.
    # The resolved root feeds every downstream resolver so attaches and
    # history share one root.
    _requested_root = project_root
    _pre = _validate_request(
        project_root=project_root,
        task_id=task_id,
        session_id=session_id,
        kanban_path=kanban_path,
        stage=stage,
        include_bundle=include_bundle,
        include_diff=include_diff,
        required_tools=required_tools,
    )
    # Mode lock: resolve BEFORE any attach or relay dispatch. Only relay
    # opens a transport. Manual, retired automatic, unset, and fallback
    # sources all fail closed to MODE_LOCKED_MANUAL.
    _mode_root = _explicit_root(_requested_root)
    _active_mode, _mode_source = _resolve_cognitive_mode(_mode_root)
    if _active_mode == "relay":
        return _run_relay_v2_turn(
            user_prompt=user_prompt,
            pre=_pre,
            requested_root=_requested_root,
            mode_source=_mode_source,
            include_bundle=include_bundle,
            include_diff=include_diff,
            context_paths=context_paths,
            stage=stage,
            task_candidate_fn=_task_candidate,
            diff_candidate_fn=_diff_candidate,
            path_candidates_fn=_path_candidates,
            qa_like_fn=_qa_like_prompt,
            persist_fn=persist_brain_turn_output,
            shape_fn=_shape_oversized_result,
            on_progress=_on_progress,
            force_attach=force_attach,
        )
    retired_note = ""
    if _mode_source == "deprecated:automatic->manual":
        retired_note = (
            " Legacy automatic mode was retired and now fails closed to manual."
        )
    return {
        "status": "REPORT",
        "xml_blocks": [],
        "output": (
            f"[mode-locked] Project is locked to manual mode ({_mode_source}); "
            "brain_turn is disabled. Set .opencode/cognitive-mode.json to "
            '"mode": "relay" or COGNITIVE_MODE=relay to enable Brain ACP Chat Relay.'
            + retired_note
        ),
        "model": "manual-locked",
        "block_count": 0,
        "diagnostics": {
            "code": "MODE_LOCKED_MANUAL",
            "withheld_chars": 0,
            "raw_bytes": 0,
            "raw_persisted": False,
        },
        "mode": "manual",
        "mode_source": _mode_source,
        "history_turns_dropped": 0,
        "truncated_count": 0,
        "attachments_truncated": [],
        "attachment_parts": [],
        "attachment_budget_chars": 0,
        "attachment_chars_used": 0,
        "attachment_chars_remaining": 0,
        "budget_chars": 0,
        "retry_count": 0,
        "prompt_cache_split": None,
    }


def brain_turn(
    user_prompt: str,
    task_id: Optional[str] = None,
    system_prompt_path: Optional[str] = None,
    include_bundle: bool = True,
    include_diff: bool = False,
    context_paths: Optional[list[str]] = None,
    project_root: Optional[str] = None,
    risk_tier: Optional[str] = None,
    session_id: Optional[str] = None,
    stage: Optional[str] = None,
    kanban_path: Optional[str] = None,
    required_tools: Optional[list[str]] = None,
    force_attach: bool = False,
) -> dict[str, Any]:
    """Send one Brain turn.

    Args:
        user_prompt: Built by the Hands from its current machine state
            (instruction + task file content + prior answers).
        task_id: The BARE task number (digits only, e.g. "215") — never
            a slug, never a suffixed variant like "215qa", "215rev",
            or "215plan". When given, the task file is resolved for the
            task attach and the diff attach (see ``include_bundle`` /
            ``include_diff``). Non-numeric input is rejected before
            anything runs. Omit for one-off turns with no memory.
        system_prompt_path: Ignored legacy kwarg kept for backward
            compatibility with older callers and test fixtures.
        include_bundle: When True (default), prepend the small-file
            context bundle unless the prompt already carries its marker,
            plus the task file's working content (Goal/Notes/TODOs/AC/
            evidence/log minus the Factual Git Diff block, with a
            quoted-paths follow-up) whenever task_id resolves to a file.
            Pass False for tiny calls. The system prompt is untouched.
        include_diff: When True, append the task file's changed hunks
            (Factual Git Diff content, verbatim, capped) whenever
            task_id resolves to a file that carries a diff block.
            Stands alone: honored even on lean turns with
            include_bundle=False (the EMPTY_OUTPUT_RETRY shape) — the
            old bundle gate silently dropped QA diffs on every lean
            retry. When True but nothing attaches, a stderr reason
            says why (unresolvable file vs empty diff block).
            QA and reviewer turns MUST pass True — the Brain judges
            the actual changes, never a summary. Fail-safe: when the
            flag is False but the prompt reads like a QA/reviewer turn
            ("qa engineer", "code reviewer", "adversarial"), the hunks
            still auto-attach with a stderr warning.
        context_paths: Optional workspace file paths to inject server-side
            (e.g. context/tree/signature reports). Each path resolves
            under the workspace root with the read suffix allowlist;
            per-file cap plus total budget apply, problems become explicit
            unavailable labels. Default off. Small pulls stay inline.
        project_root: Optional project dir holding ``tasks/``. Its
            ``tasks/.sessions/`` stores this turn's history (per-project
            sessions), and its ``tasks/`` lanes resolve the task file
            for the task attach and the diff attach. An EXPLICIT root
            must hold ``tasks/`` — otherwise preflight raises instead of
            silently falling back to the workspace root (that silent
            substitution failed whole sagas as "unavailable"). When
            omitted the resolver tries ``BRAIN_PROJECT_ROOT`` /
            ``BRAIN_WORKSPACE_ROOT`` / cwd walk-up; exhaustion raises
            with ``project_root=`` as the remedy. One-off turns (no
            task_id, no session_id) need no root.
        risk_tier: Ignored legacy kwarg kept for backward compatibility
            (legacy risk routing is retired).
        session_id: Optional session key (e.g. "cando-828") — the
            PRIMARY history key (session-first). Pass it alongside
            ``task_id`` so one thread spans every task in the work
            session; pass it alone for taskless turns. When omitted, the
            bridge auto-detects ambient ``OPENCODE_SESSION_ID`` from the
            environment (explicit wins); with neither explicit nor
            ambient session id, a lone ``task_id`` falls back to the
            task-keyed transcript for backward compatibility. Omit both
            (and unset the env var) for one-off turns with no memory.
        stage: Optional turn stage, one of plan / implement / qa /
            review / closure / brainstorm. Unknown stages are rejected so
            a typo can never run as an unscoped turn.
        kanban_path: Optional task-file path under
            ``<project_root>/tasks/`` (e.g. "tasks/qa/257-x.md").
            Paths escaping the tasks/ lanes are rejected.
        required_tools: Optional list of tool names the turn's stage
            requires (e.g. ["default.question"]). Shape is validated
            before mode dispatch.
        force_attach: When True, skip QA-to-review payload deduplication
            and re-attach the full diff, context paths, and task file.
            ``BRAIN_RELAY_FORCE_ATTACH`` has the same effect. Default False.

    Returns:
        {"status": "XML_EXTRACTED"|"REPORT", "xml_blocks": [...],
         "output": <full text>, "model": <model id>}.
        Hands rule: take ``xml_blocks`` when non-empty, else ``output``.
        Questions for the admin travel inside ``output`` — relay them to
        the Manager and feed the answer back as the next ``user_prompt``
        (with the same ``task_id`` so history continues).
        ``relay`` forwards the turn to the Brain ACP Chat relay.
        ``manual`` and retired ``automatic`` return ``MODE_LOCKED_MANUAL``.
    """
    # Synchronous callers and unit tests keep the original public function.
    return _brain_turn_impl(
        user_prompt,
        task_id=task_id,
        system_prompt_path=system_prompt_path,
        include_bundle=include_bundle,
        include_diff=include_diff,
        context_paths=context_paths,
        project_root=project_root,
        risk_tier=risk_tier,
        session_id=session_id,
        stage=stage,
        kanban_path=kanban_path,
        required_tools=required_tools,
        force_attach=force_attach,
    )


async def _emit_mcp_keepalive(
    ctx: Context,
    tick: int,
    stage: str,
    elapsed_s: int,
) -> None:
    """Send one fail-soft MCP Streamable HTTP keepalive during a long relay turn.

    Uses ``ctx.report_progress`` when the client provided a ``progressToken``.
    When that token is absent, ``report_progress`` returns immediately, so this
    helper falls back to ``ctx.info`` and keeps the idle stream alive.
    Transport errors are swallowed so a keepalive failure cannot abort the turn.
    """
    message = f"Brain relay turn active ({stage}, {elapsed_s}s)"
    try:
        req_ctx = getattr(ctx, "request_context", None)
        meta = getattr(req_ctx, "meta", None) if req_ctx is not None else None
        has_token = getattr(meta, "progressToken", None) is not None
        # The fallback calls ctx.info, so the guard must check for info rather than log.
        if has_token or not hasattr(ctx, "info"):
            await ctx.report_progress(progress=float(tick), total=None, message=message)
        else:
            # Installed FastMCP Context.info emits a Streamable HTTP log notification.
            await ctx.info(message)
    except Exception:
        # Fail-soft: keepalive transport errors must never abort a running Brain turn.
        pass


@mcp.tool(name="brain_turn", description=brain_turn.__doc__)
async def _brain_turn_mcp(
    user_prompt: str,
    task_id: Optional[str] = None,
    system_prompt_path: Optional[str] = None,
    include_bundle: bool = True,
    include_diff: bool = False,
    context_paths: Optional[list[str]] = None,
    project_root: Optional[str] = None,
    risk_tier: Optional[str] = None,
    session_id: Optional[str] = None,
    stage: Optional[str] = None,
    kanban_path: Optional[str] = None,
    required_tools: Optional[list[str]] = None,
    force_attach: bool = False,
    *,
    ctx: Context,
) -> dict[str, Any]:
    """Run ``brain_turn`` off the event loop and emit a keepalive while it waits.

    ``ctx`` is injected by FastMCP and stays hidden from the client input schema.
    The keepalive task is always cancelled in ``finally`` so a finished or failed
    turn leaves no pending heartbeat behind.
    """
    stage_state = {"stage": "submitting"}

    def _track_stage(_ticks: int, stage_name: str) -> None:
        """Remember the latest relay wait stage for the keepalive message."""
        stage_state["stage"] = stage_name

    async def _keepalive_loop() -> None:
        """Sleep, then emit keepalives until the wrapper cancels this task."""
        tick = 0
        started = asyncio.get_running_loop().time()
        while True:
            await asyncio.sleep(MCP_KEEPALIVE_INTERVAL_S)
            tick += 1
            elapsed_s = max(1, int(asyncio.get_running_loop().time() - started))
            await _emit_mcp_keepalive(ctx, tick, stage_state["stage"], elapsed_s)

    keepalive_task = asyncio.create_task(_keepalive_loop())
    try:
        # The Brain turn is synchronous and may block for many minutes.
        return await asyncio.to_thread(
            _brain_turn_impl,
            user_prompt,
            task_id=task_id,
            system_prompt_path=system_prompt_path,
            include_bundle=include_bundle,
            include_diff=include_diff,
            context_paths=context_paths,
            project_root=project_root,
            risk_tier=risk_tier,
            session_id=session_id,
            stage=stage,
            kanban_path=kanban_path,
            required_tools=required_tools,
            force_attach=force_attach,
            _on_progress=_track_stage,
        )
    finally:
        keepalive_task.cancel()
        try:
            await keepalive_task
        except asyncio.CancelledError:
            pass


if __name__ == "__main__":
    _transport = os.environ.get("MCP_TRANSPORT", "streamable-http")
    # Singleton default (Task 279 V3): all callers consume these servers as
    # remote http singletons, so an unset MCP_TRANSPORT must not silently
    # drop into stdio while the unit reports active. Explicit "stdio"
    # still works for local debugging.
    mcp.run(transport=_transport)

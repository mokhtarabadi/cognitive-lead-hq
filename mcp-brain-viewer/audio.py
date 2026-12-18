# Sibling Docs: mcp-brain-viewer/README.md | Decisions: mcp-brain-viewer/DECISIONS.md
"""Bounded async FFmpeg audio normalization for BrainViewer HTTP/ACP audio blocks.

Converts browser MediaRecorder captures (typically audio/webm;codecs=opus,
audio/ogg;codecs=opus, or audio/mp4) into high-quality canonical audio/wav
(24 kHz 16-bit mono PCM, universal across ACP harnesses) with strict duration,
output-size, timeout, concurrency, and temp-directory cleanup bounds.
"""

from __future__ import annotations

import asyncio
import base64
import binascii
import os
import re
import shutil
import tempfile
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path
from typing import Any

# Mirror browser upload ceiling (10 MiB) and server base64 ceiling (14_000_000 chars -> 10.5 MB raw).
MAX_AUDIO_INPUT_BYTES = 10 * 1024 * 1024
MAX_AUDIO_OUTPUT_BYTES = 10_500_000
DEFAULT_FFMPEG_TIMEOUT_SECONDS = 15.0
# 200s * 48,000 B/s (24 kHz mono PCM16) = 9.6 MB + 44 B RIFF header, safely under 10.5 MB.
DEFAULT_MAX_AUDIO_DURATION_SECONDS = 200
DEFAULT_MAX_CONCURRENCY = 2

# Clean ACP-ready audio MIME types that pass through untouched unless transcode=True is requested.
CANONICAL_AUDIO_MIMES: frozenset[str] = frozenset(
    {
        "audio/wav",
        "audio/mpeg",
        "audio/mp3",
        "audio/ogg",
        "audio/flac",
        "audio/aac",
    }
)

_MIME_PARAM_SPACE_RE = re.compile(r";\s+")
_MEDIA_MIME_RE = re.compile(
    r"^(?P<kind>image|audio)/[a-z0-9][a-z0-9.+-]{0,63}"
    r"(?:;codecs=[a-z0-9.,\"+-]{1,48})?$"
)


class AudioTranscodeError(RuntimeError):
    """Typed transcoding failure carrying a safe HTTP status code and user message."""

    def __init__(self, message: str, *, status_code: int = 422) -> None:
        """Store a sanitized client-safe message and HTTP status code.

        Args:
            message: Safe human-readable error description (never includes server temp paths).
            status_code: HTTP status code (e.g. 400, 413, 422, 503, 504).
        """
        super().__init__(message)
        self.message = message
        self.status_code = int(status_code)


@dataclass(frozen=True)
class AudioTargetProfile:
    """Immutable FFmpeg encoding target for canonical ACP audio delivery."""

    key: str
    mime_type: str
    extension: str
    ffmpeg_args: tuple[str, ...]


# Default to lossless 24 kHz mono PCM16 WAV for 100% ACP/provider compatibility and zero MIME ambiguity.
TARGET_PROFILES: dict[str, AudioTargetProfile] = {
    "wav": AudioTargetProfile(
        key="wav",
        mime_type="audio/wav",
        extension=".wav",
        ffmpeg_args=("-ac", "1", "-ar", "24000", "-c:a", "pcm_s16le", "-f", "wav"),
    ),
    "mp3": AudioTargetProfile(
        key="mp3",
        mime_type="audio/mpeg",
        extension=".mp3",
        ffmpeg_args=("-ac", "1", "-ar", "48000", "-c:a", "libmp3lame", "-b:a", "192k", "-f", "mp3"),
    ),
}


def normalize_media_mime(kind: str, raw_mime: str) -> str | None:
    """Validate and canonicalize an image or audio MIME string safely.

    Accepts optional RFC codec parameters on audio types (for example,
    ``audio/webm; codecs=opus`` -> ``audio/webm;codecs=opus``) while rejecting
    control characters, arbitrary whitespace, header-injection tokens, and
    parameters on image MIME types.

    Args:
        kind: Expected media kind (``"image"`` or ``"audio"``).
        raw_mime: Unvalidated client MIME string.

    Returns:
        Canonical lowercase MIME string, or ``None`` if invalid.
    """
    if kind not in ("image", "audio") or not isinstance(raw_mime, str):
        return None
    # Reject CR/LF/TAB anywhere in the raw header before trimming.
    if "\r" in raw_mime or "\n" in raw_mime or "\t" in raw_mime:
        return None
    trimmed = raw_mime.strip().lower()
    if not trimmed or len(trimmed) > 128:
        return None
    # Collapse standard optional whitespace directly following the parameter semicolon.
    candidate = _MIME_PARAM_SPACE_RE.sub(";", trimmed)
    if any(ch.isspace() for ch in candidate):
        return None
    # Only audio MIME types may carry a codec parameter (e.g. MediaRecorder output).
    if kind == "image" and ";" in candidate:
        return None
    match = _MEDIA_MIME_RE.match(candidate)
    if match is None or match.group("kind") != kind:
        return None
    return candidate


def select_target_profile(requested: str | None = None) -> AudioTargetProfile:
    """Resolve the FFmpeg target profile honoring the blank-means-unset env convention.

    Args:
        requested: Explicit profile key (``"wav"`` or ``"mp3"``), or ``None`` to inspect
            ``BRAIN_VIEWER_AUDIO_FORMAT`` and default to ``"wav"``.

    Returns:
        Frozen ``AudioTargetProfile`` instance.

    Raises:
        ValueError: If a non-empty target format key is unsupported.
    """
    raw_choice = requested if (requested is not None and requested.strip()) else os.environ.get("BRAIN_VIEWER_AUDIO_FORMAT")
    key = (raw_choice or "").strip().lower() or "wav"
    profile = TARGET_PROFILES.get(key)
    if profile is None:
        raise ValueError(f"Unsupported BRAIN_VIEWER_AUDIO_FORMAT: {key!r}; expected one of {sorted(TARGET_PROFILES)}")
    return profile


def resolve_ffmpeg_bin(explicit_bin: str | None = None) -> str | None:
    """Locate an executable ``ffmpeg`` binary across env override, PATH, and standard user dirs.

    Matches ``acp_bridge._resolve_command`` so systemd services with minimal PATH still
    locate ``~/.local/bin/ffmpeg``. When an explicit path or ``BRAIN_VIEWER_FFMPEG`` is set,
    this function fails closed if that path is missing or non-executable.

    Args:
        explicit_bin: Optional explicit executable path override.

    Returns:
        Absolute/resolved executable path string, or ``None`` if unavailable.
    """
    override = (explicit_bin if explicit_bin is not None else os.environ.get("BRAIN_VIEWER_FFMPEG") or "").strip()
    if override:
        override_path = Path(override)
        if override_path.is_file() and os.access(override_path, os.X_OK):
            return str(override_path)
        return None

    found = shutil.which("ffmpeg")
    if found:
        return found

    candidates = (
        Path.home() / ".local" / "bin" / "ffmpeg",
        Path("/usr/local/bin/ffmpeg"),
        Path("/usr/bin/ffmpeg"),
    )
    for path in candidates:
        if path.is_file() and os.access(path, os.X_OK):
            return str(path)
    return None


def rewrite_audio_filename(name: str, extension: str) -> str:
    """Strip any directory components and replace the audio filename suffix safely.

    Args:
        name: Client-supplied display filename.
        extension: Target file extension including leading dot (e.g. ``".wav"``).

    Returns:
        Sanitized basename ending with ``extension``.
    """
    base = Path(str(name or "voice")).name.strip() or "voice"
    stem = Path(base).stem.strip() or "voice"
    ext = extension if extension.startswith(".") else f".{extension}"
    return f"{stem}{ext}"


def detect_audio_demuxer(raw_bytes: bytes) -> str | None:
    """Identify an allowlisted FFmpeg audio container demuxer from raw magic bytes.

    Rejects text playlists (such as HLS ``#EXTM3U``, ``ffconcat``, and SDP) and
    unknown binary blobs BEFORE spawning FFmpeg, neutralizing demuxer/protocol
    SSRF and local-file-read vectors.

    Args:
        raw_bytes: Decoded raw input audio bytes.

    Returns:
        FFmpeg ``-f`` demuxer name (``matroska``, ``ogg``, ``mov``, ``wav``,
        ``flac``, ``mp3``, ``aac``, ``aiff``, or ``amr``), or ``None`` if unrecognized.
    """
    if len(raw_bytes) < 4:
        return None
    # WebM / Matroska (EBML header) — Chrome, Edge, Android MediaRecorder.
    if raw_bytes[:4] == b"\x1a\x45\xdf\xa3":
        return "matroska"
    # Ogg container (Opus/Vorbis) — Firefox MediaRecorder.
    if raw_bytes[:4] == b"OggS":
        return "ogg"
    # ISO BMFF (MP4 / M4A / 3GP / MOV) — Safari / iOS MediaRecorder.
    if len(raw_bytes) >= 8 and raw_bytes[4:8] == b"ftyp":
        return "mov"
    # RIFF / WAVE PCM.
    if len(raw_bytes) >= 12 and raw_bytes[:4] == b"RIFF" and raw_bytes[8:12] == b"WAVE":
        return "wav"
    # Native FLAC stream.
    if raw_bytes[:4] == b"fLaC":
        return "flac"
    # AIFF / AIFC.
    if len(raw_bytes) >= 12 and raw_bytes[:4] == b"FORM" and raw_bytes[8:12] in (b"AIFF", b"AIFC"):
        return "aiff"
    # AMR-NB / AMR-WB voice containers.
    if raw_bytes[:6] == b"#!AMR\n" or raw_bytes[:9] == b"#!AMR-WB\n":
        return "amr"
    # MP3 with ID3v2 header.
    if raw_bytes[:3] == b"ID3":
        return "mp3"
    # Raw ADTS AAC (layer bits == 0) vs raw MPEG audio frames (MP3/MP2, layer bits != 0).
    if raw_bytes[0] == 0xFF and (raw_bytes[1] & 0xF6) == 0xF0:
        return "aac"
    if raw_bytes[0] == 0xFF and (raw_bytes[1] & 0xE0) == 0xE0 and ((raw_bytes[1] >> 1) & 0x03) != 0:
        return "mp3"
    return None


class AudioTranscoder:
    """Concurrency-bounded async FFmpeg transcoder for BrainViewer audio attachments."""

    def __init__(
        self,
        *,
        ffmpeg_bin: str | None = None,
        target_format: str | None = None,
        max_concurrency: int = DEFAULT_MAX_CONCURRENCY,
        timeout_seconds: float = DEFAULT_FFMPEG_TIMEOUT_SECONDS,
        max_duration_seconds: int = DEFAULT_MAX_AUDIO_DURATION_SECONDS,
        max_input_bytes: int = MAX_AUDIO_INPUT_BYTES,
        max_output_bytes: int = MAX_AUDIO_OUTPUT_BYTES,
    ) -> None:
        """Configure FFmpeg execution limits and target encoding profile.

        Args:
            ffmpeg_bin: Optional explicit path to ``ffmpeg`` (``None`` checks env/PATH/user bin).
            target_format: Optional target format override (``"wav"`` or ``"mp3"``).
            max_concurrency: Maximum simultaneous FFmpeg subprocesses per event loop.
            timeout_seconds: Hard wall-clock timeout per FFmpeg subprocess before SIGKILL.
            max_duration_seconds: Hard ``-t`` output cap blocking audio decompression bombs.
            max_input_bytes: Maximum accepted decoded input payload size in bytes.
            max_output_bytes: Maximum accepted transcoded output payload size in bytes.
        """
        self._ffmpeg_bin = ffmpeg_bin
        self._target_format = target_format
        self._max_concurrency = max(1, int(max_concurrency))
        self._timeout_seconds = max(0.1, float(timeout_seconds))
        self._max_duration_seconds = max(1, int(max_duration_seconds))
        self._max_input_bytes = max(1, int(max_input_bytes))
        self._max_output_bytes = max(1, int(max_output_bytes))
        self._sem_loop: asyncio.AbstractEventLoop | None = None
        self._semaphore: asyncio.Semaphore | None = None

    def _get_semaphore(self) -> asyncio.Semaphore:
        """Return an asyncio.Semaphore bound to the active running event loop."""
        loop = asyncio.get_running_loop()
        if self._semaphore is None or self._sem_loop is not loop:
            self._sem_loop = loop
            self._semaphore = asyncio.Semaphore(self._max_concurrency)
        return self._semaphore

    def needs_transcode(self, att: dict[str, Any]) -> bool:
        """Return True when an audio attachment requires FFmpeg normalization.

        Browser voice recordings explicitly set ``transcode: True``. Uploaded files
        with non-canonical container/codec MIME types (such as ``audio/webm``,
        ``audio/webm;codecs=opus``, or ``audio/mp4``) also require transcoding.
        Clean canonical audio uploads (e.g. ``audio/wav`` without ``transcode=True``)
        pass through untouched.
        """
        if str(att.get("kind") or "").lower() != "audio":
            return False
        if att.get("transcode") is True:
            return True
        mime_type = str(att.get("mime_type") or "").strip().lower()
        return mime_type not in CANONICAL_AUDIO_MIMES

    async def transcode_bytes(self, raw_bytes: bytes) -> tuple[bytes, AudioTargetProfile]:
        """Transcode raw audio bytes into the configured high-quality ACP target format.

        Uses seekable temp files inside a private TemporaryDirectory so container
        probing (WebM/MP4) and RIFF/WAVE header lengths are always exact, with
        deterministic cleanup across success, failure, timeout, and cancellation.

        Args:
            raw_bytes: Decoded source audio bytes.

        Returns:
            Tuple of ``(transcoded_bytes, target_profile)``.

        Raises:
            AudioTranscodeError: On empty/oversized input, missing FFmpeg (503),
                timeout (504), decode/encode failure (422), or oversized output (413).
        """
        if not raw_bytes:
            raise AudioTranscodeError("Empty audio attachment.", status_code=400)
        if len(raw_bytes) > self._max_input_bytes:
            raise AudioTranscodeError("Audio attachment exceeds the 10 MB size limit.", status_code=413)

        try:
            profile = select_target_profile(self._target_format)
        except ValueError as exc:
            raise AudioTranscodeError(str(exc), status_code=500) from exc

        ffmpeg_path = resolve_ffmpeg_bin(self._ffmpeg_bin)
        if ffmpeg_path is None:
            raise AudioTranscodeError("FFmpeg is not installed on the server host.", status_code=503)

        input_demuxer = detect_audio_demuxer(raw_bytes)
        if input_demuxer is None:
            raise AudioTranscodeError("Unsupported or unrecognized audio container.", status_code=422)

        async with self._get_semaphore():
            with tempfile.TemporaryDirectory(prefix="bv-audio-") as tmp_dir:
                in_path = Path(tmp_dir) / "input.bin"
                out_path = Path(tmp_dir) / f"output{profile.extension}"
                in_path.write_bytes(raw_bytes)

                # Fixed argv list (no shell=True), allowlist file protocol + magic-byte demuxer before -i, cap duration.
                cmd = [
                    ffmpeg_path,
                    "-nostdin",
                    "-hide_banner",
                    "-loglevel",
                    "error",
                    "-y",
                    "-protocol_whitelist",
                    "file",
                    "-f",
                    input_demuxer,
                    "-i",
                    str(in_path),
                    "-map",
                    "0:a:0",
                    "-vn",
                    "-sn",
                    "-dn",
                    "-t",
                    str(self._max_duration_seconds),
                    *profile.ffmpeg_args,
                    str(out_path),
                ]

                try:
                    proc = await asyncio.create_subprocess_exec(
                        *cmd,
                        stdin=asyncio.subprocess.DEVNULL,
                        stdout=asyncio.subprocess.PIPE,
                        stderr=asyncio.subprocess.PIPE,
                    )
                except (FileNotFoundError, PermissionError, OSError) as exc:
                    raise AudioTranscodeError("FFmpeg executable could not be started.", status_code=503) from exc

                try:
                    _stdout, _stderr = await asyncio.wait_for(
                        proc.communicate(),
                        timeout=self._timeout_seconds,
                    )
                except asyncio.TimeoutError as exc:
                    # Kill and reap before TemporaryDirectory cleans up temp files.
                    with suppress(ProcessLookupError):
                        proc.kill()
                    await proc.wait()
                    raise AudioTranscodeError("Audio transcoding timed out.", status_code=504) from exc
                except asyncio.CancelledError:
                    with suppress(ProcessLookupError):
                        proc.kill()
                    await proc.wait()
                    raise

                if proc.returncode != 0:
                    raise AudioTranscodeError("Could not decode or transcode audio attachment.", status_code=422)
                if not out_path.is_file():
                    raise AudioTranscodeError("FFmpeg produced no audio output.", status_code=422)

                out_size = out_path.stat().st_size
                if out_size <= 0:
                    raise AudioTranscodeError("FFmpeg produced empty audio output.", status_code=422)
                if out_size > self._max_output_bytes:
                    raise AudioTranscodeError(
                        "Transcoded audio exceeds the 10 MB limit. Record a shorter clip.",
                        status_code=413,
                    )
                return out_path.read_bytes(), profile

    async def transcode_attachment(self, att: dict[str, Any]) -> dict[str, Any]:
        """Normalize one validated attachment dict via FFmpeg and strip internal flags.

        Args:
            att: Attachment dict produced by ``server._validate_attachments``.

        Returns:
            Clean attachment dict ready for SQLite chip persistence and ACP dispatch.
        """
        if not self.needs_transcode(att):
            return {k: v for k, v in att.items() if k != "transcode"}

        try:
            raw_bytes = base64.b64decode(str(att.get("data_b64") or ""), validate=True)
        except (binascii.Error, ValueError) as exc:
            raise AudioTranscodeError("Invalid base64 audio payload.", status_code=400) from exc

        out_bytes, profile = await self.transcode_bytes(raw_bytes)
        out_b64 = base64.b64encode(out_bytes).decode("ascii")
        return {
            "id": str(att.get("id") or ""),
            "kind": "audio",
            "name": rewrite_audio_filename(str(att.get("name") or "voice"), profile.extension),
            "mime_type": profile.mime_type,
            "data_b64": out_b64,
            "bytes": len(out_bytes),
        }

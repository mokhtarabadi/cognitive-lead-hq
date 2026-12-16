# Sibling Docs: tools/brain-workbench/README.md | Decisions: tools/brain-workbench/DECISIONS.md
"""Headless agy adapter. Resume only idle conversation ids. Never uses shell=True."""

from __future__ import annotations

import asyncio
import json
import os
import re
import shutil
import signal
import sys
import tempfile
from collections.abc import AsyncIterator
from pathlib import Path

from .base import (
    RunnerContext,
    RunnerEvent,
    build_bounded_transcript_prompt,
    stream_subprocess_lines,
)

# Flag-like, empty, and path-like ids are rejected before they reach argv.
CONVERSATION_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{7,127}$")
# Linux caps one argv string at 128 KiB; stay below it with margin.
_MAX_ARGV_PROMPT_BYTES = 100_000
_LIST_ROW = re.compile(
    r"^(?P<conversation_id>[A-Za-z0-9][A-Za-z0-9._-]{7,127})\s+"
    r"(?P<size>\d+(?:\.\d+)?\s*[KMGT]?B)\s+"
    r"(?P<updated_at>\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2})\s+"
    r"(?P<status>\S+)\s+"
    r"(?P<title>.*)$"
)
_DEFAULT_BIN = "/home/mohammad/.local/bin/agy"
_LEGACY_AGENT = "cognitive-brain"
_UI_AGENT = "cognitive-brain-ui"


def validate_conversation_id(conversation_id: str) -> bool:
    """Return True when the id is safe to pass as a single argv token."""
    return bool(CONVERSATION_ID_RE.fullmatch(conversation_id or ""))


def default_denied_conversation_ids() -> set[str]:
    """Ids the operator marked live, plus the current agy conversation env."""
    denied: set[str] = set()
    raw = os.environ.get("WORKBENCH_AGY_DENY_CONVERSATIONS") or ""
    denied.update(part.strip() for part in raw.split(",") if part.strip())
    current = (os.environ.get("AGY_CONVERSATION_ID") or "").strip()
    if current:
        denied.add(current)
    return denied


def scan_active_agy_process_args() -> list[str]:
    """Read running agy command lines. Missing /proc returns an empty list."""
    if not sys.platform.startswith("linux"):
        return []
    found: list[str] = []
    try:
        entries = Path("/proc").iterdir()
    except OSError:
        return []
    for entry in entries:
        if not entry.name.isdigit():
            continue
        try:
            raw = (entry / "cmdline").read_bytes()
        except OSError:
            continue
        text = raw.replace(b"\x00", b" ").decode("utf-8", "replace").strip()
        if not text:
            continue
        parts = text.split()
        if any(part == "agy" or part.endswith("/agy") for part in parts):
            found.append(text)
    return found


def is_conversation_active(
    conversation_id: str,
    denied_ids: set[str] | None = None,
    process_args: list[str] | None = None,
) -> bool:
    """True when the id is denied or appears on a live agy command line."""
    denied = default_denied_conversation_ids() if denied_ids is None else denied_ids
    if conversation_id in denied:
        return True
    lines = scan_active_agy_process_args() if process_args is None else process_args
    return any(conversation_id and conversation_id in line for line in lines)


def _row_from_mapping(item: dict) -> dict | None:
    conversation_id = str(
        item.get("conversation_id")
        or item.get("conversationId")
        or item.get("id")
        or item.get("session_id")
        or ""
    ).strip()
    if not validate_conversation_id(conversation_id):
        return None
    title = str(item.get("title") or item.get("name") or conversation_id)
    updated = str(
        item.get("updated_at") or item.get("modified") or item.get("updated") or ""
    )
    agent = str(item.get("agent") or _LEGACY_AGENT)
    return {
        "conversation_id": conversation_id,
        "title": title,
        "updated_at": updated,
        "agent": agent,
    }


def parse_agy_conversations_output(raw_text: str) -> list[dict]:
    """Parse `agy conversations list` text, or a JSON array when one is provided."""
    stripped = (raw_text or "").strip()
    if not stripped:
        return []
    if stripped[0] in "[{":
        try:
            payload = json.loads(stripped)
        except json.JSONDecodeError:
            payload = None
        if isinstance(payload, dict):
            payload = payload.get("conversations") or payload.get("items") or []
        if isinstance(payload, list):
            rows = []
            for item in payload:
                if isinstance(item, dict):
                    row = _row_from_mapping(item)
                    if row is not None:
                        rows.append(row)
            return rows
    rows = []
    for line in raw_text.splitlines():
        match = _LIST_ROW.match(line.strip())
        if match is None:
            continue
        rows.append(
            {
                "conversation_id": match.group("conversation_id"),
                "title": match.group("title").strip() or match.group("conversation_id"),
                "updated_at": match.group("updated_at"),
                "agent": _LEGACY_AGENT,
            }
        )
    return rows


async def list_saved_agy_conversations(
    executable: str,
    denied_ids: set[str] | None = None,
    process_args: list[str] | None = None,
    timeout_s: float = 10.0,
) -> list[dict]:
    """List saved conversations. The child is killed if it exceeds timeout_s."""
    proc = await asyncio.create_subprocess_exec(
        executable,
        "conversations",
        "list",
        "--limit",
        "0",
        "--sort",
        "age",
        stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        start_new_session=True,
    )
    try:
        stdout, _stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout_s)
    except asyncio.TimeoutError:
        if proc.pid is not None:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        raise
    if proc.returncode not in (0, None):
        raise RuntimeError(f"agy conversations list exited {proc.returncode}")
    raw = stdout[: 2 * 1024 * 1024].decode("utf-8", "replace")
    rows = parse_agy_conversations_output(raw)
    for item in rows:
        item["active"] = is_conversation_active(
            item["conversation_id"], denied_ids, process_args
        )
    return rows


class AgyEventParser:
    """Keep incremental text and drop a later echo of the same assistant message."""

    def __init__(self) -> None:
        self.saw_delta = False
        self.accumulated = ""

    def feed(self, obj: dict) -> list[RunnerEvent]:
        """Convert one stream-json object into session and text events."""
        events: list[RunnerEvent] = []
        session_id = (
            obj.get("conversation_id")
            or obj.get("conversationId")
            or obj.get("session_id")
            or obj.get("sessionId")
        )
        # Fall back to nested stream-json objects when top-level id is absent or empty.
        if not (isinstance(session_id, str) and session_id):
            session_id = None
            for key in ("step_update", "result", "init"):
                nested = obj.get(key)
                if isinstance(nested, dict):
                    candidate = nested.get("conversation_id")
                    if isinstance(candidate, str) and candidate:
                        session_id = candidate
                        break
        if isinstance(session_id, str) and session_id:
            events.append(RunnerEvent(kind="session", cli_session_id=session_id))
        texts = _extract_texts(obj)
        kind = str(obj.get("type") or obj.get("event") or "")
        # Suppress final summary echoes already delivered via streamed deltas,
        # including trailing-newline differences between step_update and result.response.
        if self.saw_delta and kind in {"result", "assistant", "message"}:
            joined = "".join(texts)
            if (
                not joined
                or joined == self.accumulated
                or joined.strip() == self.accumulated.strip()
            ):
                return events
            if kind == "result":
                return events
        for text in texts:
            self.saw_delta = True
            self.accumulated += text
            events.append(RunnerEvent(kind="chunk", text=text))
        return events


def _extract_texts(obj: dict) -> list[str]:
    found: list[str] = []
    delta = obj.get("delta")
    if isinstance(delta, dict) and isinstance(delta.get("text"), str):
        found.append(delta["text"])
    block = obj.get("content_block_delta")
    if isinstance(block, dict) and isinstance(block.get("text"), str):
        found.append(block["text"])
    part = obj.get("part")
    if isinstance(part, dict) and isinstance(part.get("text"), str):
        found.append(part["text"])
    step = obj.get("step_update")
    if isinstance(step, dict):
        # Ignore empty proto3 string defaults on status-only step_update frames.
        text_delta = step.get("text_delta")
        if isinstance(text_delta, str) and text_delta:
            found.append(text_delta)
    content = obj.get("content")
    if isinstance(content, list):
        for item in content:
            if isinstance(item, dict) and isinstance(item.get("text"), str):
                found.append(item["text"])
    message = obj.get("message")
    if isinstance(message, dict):
        found.extend(_extract_texts(message))
    if isinstance(obj.get("text"), str) and not found:
        found.append(obj["text"])
    result = obj.get("result")
    if isinstance(result, dict) and not found:
        response_text = result.get("response")
        if isinstance(response_text, str) and response_text:
            found.append(response_text)
    elif isinstance(result, str) and result and not found:
        found.append(result)
    return found


def parse_agy_line(line: str, parser: AgyEventParser) -> list[RunnerEvent]:
    """Parse one stream-json line. Plain lines pass through as text."""
    stripped = line.strip()
    if not stripped:
        return []
    try:
        obj = json.loads(stripped)
    except json.JSONDecodeError:
        return [
            RunnerEvent(kind="chunk", text=line if line.endswith("\n") else line + "\n")
        ]
    if isinstance(obj, list):
        return []
    if not isinstance(obj, dict):
        return []
    return parser.feed(obj)


def resolve_agy_executable(executable: str | None = None) -> str:
    """Prefer an explicit binary, then WORKBENCH_AGY_BIN, then the known path."""
    if executable:
        return executable
    env_bin = os.environ.get("WORKBENCH_AGY_BIN")
    if env_bin:
        return env_bin
    default = Path(_DEFAULT_BIN)
    if default.is_file() and os.access(default, os.X_OK):
        return str(default)
    return shutil.which("agy") or "agy"


class AgyBrainRunner:
    """Spawn agy in print mode. An active conversation id never reaches the process."""

    name = "agy-brain"

    def __init__(
        self,
        executable: str | None = None,
        ui_agent_available: bool | None = None,
        repo_root: Path | None = None,
    ) -> None:
        """repo_root is accepted for the same constructor shape as the other runners."""
        del repo_root
        self.executable = resolve_agy_executable(executable)
        if ui_agent_available is None:
            ui_agent_available = os.environ.get("WORKBENCH_AGY_UI_AGENT") == "1"
        self.ui_agent_available = bool(ui_agent_available)

    def resolve_agent(self, context: RunnerContext) -> str:
        """Old chats stay on cognitive-brain. Fresh chats use the UI agent when installed."""
        if context.cli_agent:
            return context.cli_agent
        if context.cli_session_id:
            return _LEGACY_AGENT
        if self.ui_agent_available:
            return _UI_AGENT
        return _LEGACY_AGENT

    def build_argv(self, context: RunnerContext, prompt: str = "") -> list[str]:
        """Headless argv. The real CLI takes its prompt from --print=<prompt>."""
        argv = [
            self.executable,
            "--output-format",
            "stream-json",
            "--agent",
            self.resolve_agent(context),
        ]
        if context.cli_session_id:
            argv.extend(["--conversation", context.cli_session_id])
        if context.model:
            argv.extend(["--model", context.model])
        if context.variant:
            argv.extend(["--effort", context.variant])
        argv.append(f"--print={prompt}")
        return argv

    async def stream_turn(
        self, prompt: str, context: RunnerContext, cancel_event: asyncio.Event
    ) -> AsyncIterator[RunnerEvent]:
        """Refuse a live or malformed resume id, then stream parsed events."""
        if context.cli_session_id:
            if not validate_conversation_id(
                context.cli_session_id
            ) or is_conversation_active(context.cli_session_id):
                yield RunnerEvent(
                    kind="error",
                    text="conversation is active or invalid; resume only idle conversations",
                    exit_code=16,
                )
                return
        payload = prompt
        if not context.cli_session_id and context.history:
            payload = build_bounded_transcript_prompt(context.history, prompt)
        # POSIX argv entries are NUL-terminated C strings; fail cleanly before execve.
        if "\x00" in payload:
            yield RunnerEvent(
                kind="error",
                text="prompt contains a NUL byte and cannot be passed to agy",
                exit_code=22,
            )
            return
        if len(payload.encode("utf-8")) > _MAX_ARGV_PROMPT_BYTES:
            yield RunnerEvent(
                kind="error",
                text="prompt exceeds the agy argv limit; shorten the message and retry",
                exit_code=22,
            )
            return
        parser = AgyEventParser()
        async for event in stream_subprocess_lines(
            self.build_argv(context, payload),
            Path(tempfile.gettempdir()),
            dict(os.environ),
            cancel_event,
        ):
            if event.kind != "chunk":
                yield event
                continue
            for item in parse_agy_line(event.text, parser):
                yield item

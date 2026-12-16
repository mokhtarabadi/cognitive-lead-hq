# Sibling Docs: tools/brain-workbench/README.md | Decisions: tools/brain-workbench/DECISIONS.md
"""Grok headless adapter. The prompt is a 0o600 file so it never lands in argv."""

from __future__ import annotations

import asyncio
import json
import os
import tempfile
import uuid
from collections.abc import AsyncIterator
from pathlib import Path

from .base import (
    RunnerContext,
    RunnerEvent,
    build_bounded_transcript_prompt,
    stream_subprocess_lines,
)

_REPO = Path(__file__).resolve().parents[3]


class GrokEventParser:
    """Keep incremental deltas and skip a later full-message echo of the same text."""

    def __init__(self) -> None:
        self.saw_delta = False

    def feed(self, obj: dict) -> list[RunnerEvent]:
        """Convert one JSON object into session and text events."""
        events: list[RunnerEvent] = []
        session_id = obj.get("session_id") or obj.get("sessionId")
        if isinstance(session_id, str) and session_id:
            events.append(RunnerEvent(kind="session", cli_session_id=session_id))
        delta = obj.get("delta")
        if isinstance(delta, dict) and isinstance(delta.get("text"), str):
            self.saw_delta = True
            events.append(RunnerEvent(kind="chunk", text=delta["text"]))
            return events
        block = obj.get("content_block_delta") or obj.get("delta")
        if isinstance(block, dict):
            text = block.get("text")
            if isinstance(text, str):
                self.saw_delta = True
                events.append(RunnerEvent(kind="chunk", text=text))
                return events
        if isinstance(obj.get("text"), str) and not self.saw_delta:
            events.append(RunnerEvent(kind="chunk", text=obj["text"]))
        return events


def parse_grok_line(line: str, parser: GrokEventParser) -> list[RunnerEvent]:
    """Parse one streaming-json line. Non-JSON lines are plain text chunks."""
    stripped = line.strip()
    if not stripped:
        return []
    try:
        obj = json.loads(stripped)
    except json.JSONDecodeError:
        return [RunnerEvent(kind="chunk", text=line if line.endswith("\n") else line + "\n")]
    if not isinstance(obj, dict):
        return []
    return parser.feed(obj)


class GrokBrainRunner:
    """Spawn grok with the cognitive-brain-ui agent file and stream JSON events."""

    name = "grok-brain"

    def __init__(
        self,
        agent_file: Path | None = None,
        executable: str = "grok",
        repo_root: Path | None = None,
    ) -> None:
        """Default the agent file to the generated Grok harness copy."""
        root = repo_root or _REPO
        self.agent_file = agent_file or (
            root / "harnesses" / "cognitive-lead-grok" / "agents" / "cognitive-brain-ui.md"
        )
        self.executable = executable

    def build_argv(
        self,
        prompt_file: Path,
        cli_session_id: str | None,
        fresh_session_id: str | None = None,
        model: str | None = None,
        variant: str | None = None,
    ) -> list[str]:
        """Headless argv. A missing resume id gets a fresh session UUID."""
        argv = [
            self.executable,
            "--agent",
            str(self.agent_file),
            "--no-subagents",
            "--no-memory",
            "--disable-web-search",
            "--output-format",
            "streaming-json",
            "--include-partial-messages",
        ]
        if cli_session_id:
            argv.extend(["-r", cli_session_id])
        else:
            argv.extend(["-s", fresh_session_id or str(uuid.uuid4())])
        argv.extend(["--prompt-file", str(prompt_file)])
        if model:
            argv.extend(["--model", model])
        if variant:
            argv.extend(["--reasoning-effort", variant])
        return argv

    async def stream_turn(
        self, prompt: str, context: RunnerContext, cancel_event: asyncio.Event
    ) -> AsyncIterator[RunnerEvent]:
        """Write the prompt to a temp file, stream, and unlink the file in finally."""
        payload = prompt
        if not context.cli_session_id and context.history:
            payload = build_bounded_transcript_prompt(context.history, prompt)
        handle = tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            prefix="wb-grok-",
            suffix=".txt",
            delete=False,
        )
        tmp_path = Path(handle.name)
        try:
            handle.write(payload)
            handle.close()
            os.chmod(tmp_path, 0o600)
            parser = GrokEventParser()
            fresh_session_id = None
            argv_session = context.cli_session_id
            if context.cli_session_id is None:
                fresh_session_id = str(uuid.uuid4())
                yield RunnerEvent(kind="session", cli_session_id=fresh_session_id)
            async for event in stream_subprocess_lines(
                self.build_argv(
                    tmp_path,
                    argv_session,
                    fresh_session_id=fresh_session_id,
                    model=context.model,
                    variant=context.variant,
                ),
                context.project_root,
                dict(os.environ),
                cancel_event,
            ):
                if event.kind != "chunk":
                    yield event
                    continue
                parsed = parse_grok_line(event.text, parser)
                for item in parsed:
                    yield item
        finally:
            tmp_path.unlink(missing_ok=True)

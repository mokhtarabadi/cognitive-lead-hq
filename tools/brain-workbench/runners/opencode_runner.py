# Sibling Docs: tools/brain-workbench/README.md | Decisions: tools/brain-workbench/DECISIONS.md
"""OpenCode run adapter. The profile directory forces cognitive-brain-ui and denies tools."""

from __future__ import annotations

import asyncio
import json
import os
from collections.abc import AsyncIterator
from pathlib import Path

from .base import (
    RunnerContext,
    RunnerEvent,
    build_bounded_transcript_prompt,
    stream_subprocess_lines,
)

_REPO = Path(__file__).resolve().parents[3]


def _text_from_object(obj: dict) -> str:
    """Pull a text delta from the shapes OpenCode has used in NDJSON."""
    part = obj.get("part")
    if isinstance(part, dict) and isinstance(part.get("text"), str):
        return part["text"]
    for key in ("delta", "text", "content"):
        value = obj.get(key)
        if isinstance(value, str) and value:
            return value
    return ""


def parse_opencode_line(line: str) -> list[RunnerEvent]:
    """Turn one stdout line into session and chunk events. Plain text still passes through."""
    stripped = line.strip()
    if not stripped:
        return []
    try:
        obj = json.loads(stripped)
    except json.JSONDecodeError:
        return [RunnerEvent(kind="chunk", text=line if line.endswith("\n") else line + "\n")]
    if not isinstance(obj, dict):
        return []
    events: list[RunnerEvent] = []
    session_id = obj.get("sessionID") or obj.get("session_id")
    if isinstance(session_id, str) and session_id:
        events.append(RunnerEvent(kind="session", cli_session_id=session_id))
    text = _text_from_object(obj)
    if text:
        events.append(RunnerEvent(kind="chunk", text=text))
    return events


class OpenCodeBrainRunner:
    """Spawn `opencode run` against the workbench profile and stream NDJSON."""

    name = "oc-brain"

    def __init__(
        self,
        profile_dir: Path | None = None,
        executable: str = "opencode",
        repo_root: Path | None = None,
    ) -> None:
        """Prefer ~/.config/opencode-brain-ui when that directory exists."""
        home_profile = Path.home() / ".config" / "opencode-brain-ui"
        default_profile = (repo_root or _REPO) / "harnesses" / "cognitive-lead-opencode" / "brain-ui-profile"
        if profile_dir is not None:
            self.profile_dir = profile_dir
        elif home_profile.is_dir():
            self.profile_dir = home_profile
        else:
            self.profile_dir = default_profile
        self.executable = executable

    def build_argv(
        self,
        prompt_payload: str,
        cli_session_id: str | None,
        model: str | None = None,
        variant: str | None = None,
    ) -> list[str]:
        """Argv for one headless OpenCode turn. The prompt is a single argument after --."""
        argv = [self.executable, "run", "--standalone", "--format", "json", "--archived"]
        if cli_session_id:
            argv.extend(["--session", cli_session_id])
        if model:
            spec = f"{model}#{variant}" if variant else model
            argv.extend(["--model", spec])
        argv.extend(["--", prompt_payload])
        return argv

    async def stream_turn(
        self, prompt: str, context: RunnerContext, cancel_event: asyncio.Event
    ) -> AsyncIterator[RunnerEvent]:
        """Stream one turn. Without a CLI session id, prior turns are folded into the prompt."""
        payload = prompt
        if not context.cli_session_id and context.history:
            payload = build_bounded_transcript_prompt(context.history, prompt)
        env = {
            **os.environ,
            "OPENCODE_DISABLE_PROJECT_CONFIG": "1",
            "OPENCODE_CONFIG_DIR": str(self.profile_dir),
        }
        exit_code = 0
        async for event in stream_subprocess_lines(
            self.build_argv(payload, context.cli_session_id, context.model, context.variant),
            self.profile_dir,
            env,
            cancel_event,
        ):
            if event.kind != "chunk":
                if event.kind == "done":
                    exit_code = event.exit_code if event.exit_code is not None else 0
                    yield event
                else:
                    yield event
                continue
            parsed = parse_opencode_line(event.text)
            for item in parsed:
                yield item
        if exit_code and not cancel_event.is_set():
            return

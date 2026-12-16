# Sibling Docs: tools/brain-workbench/README.md | Decisions: tools/brain-workbench/DECISIONS.md
"""Shared runner protocol and a bounded subprocess reader. Never uses shell=True."""

from __future__ import annotations

import asyncio
import os
import signal
import sys
import time
from collections.abc import AsyncIterator
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


@dataclass(frozen=True)
class RunnerEvent:
    """One item from a Brain CLI stream."""

    kind: str
    text: str = ""
    cli_session_id: str | None = None
    exit_code: int | None = None


@dataclass(frozen=True)
class RunnerContext:
    """Identity of the workbench session that owns this turn."""

    session_id: str
    project_name: str
    project_root: Path
    cli_session_id: str | None
    history: list[dict]
    cli_agent: str | None = None
    model: str | None = None
    variant: str | None = None


class BrainRunner(Protocol):
    """Streams one prompt and yields chunk, session, done, or error events."""

    name: str

    def stream_turn(
        self, prompt: str, context: RunnerContext, cancel_event: asyncio.Event
    ) -> AsyncIterator[RunnerEvent]:
        """Yield events until the CLI exits, the wall clock ends, or cancel_event is set."""


def build_bounded_transcript_prompt(
    history: list[dict], new_prompt: str, max_chars: int = 32_000
) -> str:
    """Rebuild a prompt from stored turns when the CLI has no resume id."""
    parts: list[str] = []
    for turn in history:
        role = str(turn.get("role") or "user")
        text = str(turn.get("raw_text") or "")
        parts.append(f"{role}:\n{text}")
    parts.append(f"user:\n{new_prompt}")
    joined = "\n\n".join(parts)
    if len(joined) <= max_chars:
        return joined
    return joined[-max_chars:]


async def terminate_process_group(proc: asyncio.subprocess.Process, grace_seconds: float = 3.0) -> None:
    """SIGTERM the process group, then SIGKILL if it is still alive."""
    if proc.returncode is not None or proc.pid is None:
        return
    try:
        os.killpg(proc.pid, signal.SIGTERM)
    except ProcessLookupError:
        return
    try:
        await asyncio.wait_for(proc.wait(), timeout=grace_seconds)
    except asyncio.TimeoutError:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            return
        await proc.wait()


def _log(event: str, **fields: object) -> None:
    """Send a runner line through logutil when the workbench package is loaded."""
    module = sys.modules.get("brain_workbench.logutil")
    if module is None:
        ns = sys.modules.get("brain_workbench.ns")
        if ns is not None:
            module = ns.load("logutil")
    if module is None:
        return
    module.log(event, **fields)


async def stream_subprocess_lines(
    argv: list[str],
    cwd: Path,
    env: dict[str, str],
    cancel_event: asyncio.Event,
    wall_timeout_s: float = 300.0,
    idle_timeout_s: float = 120.0,
    max_output_bytes: int = 2 * 1024 * 1024,
    stdin_bytes: bytes | None = None,
) -> AsyncIterator[RunnerEvent]:
    """Read stdout line by line. The finally block always reaps the process group."""
    try:
        proc = await asyncio.create_subprocess_exec(
            *argv,
            cwd=str(cwd),
            env=env,
            stdin=asyncio.subprocess.PIPE if stdin_bytes is not None else asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            start_new_session=True,
        )
    except FileNotFoundError:
        _log("runner_missing", argv0=argv[0], cwd=str(cwd))
        yield RunnerEvent(
            kind="error",
            text=f"{argv[0]} was not found on PATH",
            exit_code=127,
        )
        return
    _log("runner_start", argv0=argv[0], cwd=str(cwd), pid=proc.pid, argc=len(argv))
    total = 0
    deadline = time.monotonic() + wall_timeout_s
    terminated_early = False
    orphans: list[asyncio.Task] = []
    try:
        if stdin_bytes is not None and proc.stdin is not None:
            proc.stdin.write(stdin_bytes)
            await proc.stdin.drain()
            proc.stdin.close()
        assert proc.stdout is not None
        while True:
            if cancel_event.is_set():
                terminated_early = True
                yield RunnerEvent(kind="error", text="cancelled", exit_code=130)
                break
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                terminated_early = True
                yield RunnerEvent(kind="error", text="wall timeout", exit_code=124)
                break
            read_task = asyncio.create_task(proc.stdout.readline())
            cancel_task = asyncio.create_task(cancel_event.wait())
            done, _pending = await asyncio.wait(
                {read_task, cancel_task},
                timeout=min(idle_timeout_s, remaining),
                return_when=asyncio.FIRST_COMPLETED,
            )
            for task in (read_task, cancel_task):
                if not task.done():
                    task.cancel()
                    orphans.append(task)
            if cancel_task in done or cancel_event.is_set():
                terminated_early = True
                yield RunnerEvent(kind="error", text="cancelled", exit_code=130)
                break
            if not done:
                terminated_early = True
                reason = "idle timeout" if remaining > idle_timeout_s else "wall timeout"
                yield RunnerEvent(kind="error", text=reason, exit_code=124)
                break
            line = read_task.result()
            if not line:
                break
            total += len(line)
            if total > max_output_bytes:
                terminated_early = True
                yield RunnerEvent(kind="error", text="output cap", exit_code=125)
                break
            yield RunnerEvent(kind="chunk", text=line.decode("utf-8", "replace"))
        if not terminated_early and not cancel_event.is_set() and proc.returncode is None:
            code = await proc.wait()
            err = b""
            if proc.stderr is not None:
                try:
                    err = await asyncio.wait_for(proc.stderr.read(), timeout=1)
                except asyncio.TimeoutError:
                    err = b""
            text = err.decode("utf-8", "replace")[-4000:]
            _log("runner_done", argv0=argv[0], pid=proc.pid, exit_code=code, stderr=text[-500:])
            yield RunnerEvent(
                kind="done",
                text=text,
                exit_code=code,
            )
    except Exception as exc:
        _log("runner_exception", argv0=argv[0], error=f"{type(exc).__name__}: {exc}")
        yield RunnerEvent(kind="error", text=f"{type(exc).__name__}: {exc}", exit_code=1)
    finally:
        await terminate_process_group(proc)
        if orphans:
            await asyncio.gather(*orphans, return_exceptions=True)

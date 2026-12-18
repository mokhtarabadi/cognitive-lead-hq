#!/usr/bin/env python3
# Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
"""Persistent Unix-socket multiplexer daemon for ACP v1 stdio agents.

Keeps one long-lived ACP agent child process (OpenCode, Antigravity, Grok
Build, Cursor, or Gemini CLI) alive behind a user-private (0600) Unix domain
socket so SSH drops or laptop sleep in Zed Remote SSH never kill an in-flight task.

Subcommands:
    serve <name> -- <cmd...>   Run the persistent daemon for one ACP agent.
    attach <name>              Bridge stdin/stdout NDJSON to the daemon socket.
    status [name] [--json]     Query running daemon status without evicting clients.
    stop <name>                Gracefully stop the daemon and its child agent.
"""

from __future__ import annotations

import asyncio
from collections import deque
import json
import os
from pathlib import Path
import re
import signal
import socket
import sys
import threading
import time
from typing import Any

# Large NDJSON line cap (16 MiB) so big tool-diff updates never trip StreamReader.
MAX_LINE_BYTES = 16 * 1024 * 1024
DEFAULT_MAX_BUFFER_BYTES = 16 * 1024 * 1024
DEFAULT_TARGETS = ("opencode", "agy", "grok", "cursor", "gemini")
DEFAULT_STOP_GRACE_SECONDS = 5.0


def stop_grace_seconds() -> float:
    """Return bounded child SIGTERM grace timeout before escalating to SIGKILL."""
    raw = (os.environ.get("ACP_DAEMON_STOP_GRACE_SECONDS") or "").strip()
    if not raw:
        return DEFAULT_STOP_GRACE_SECONDS
    try:
        val = float(raw)
    except ValueError:
        return DEFAULT_STOP_GRACE_SECONDS
    return max(0.2, min(30.0, val))


def _signal_child_group(child: asyncio.subprocess.Process, sig: int) -> None:
    """Signal the child process group on POSIX so grandchildren stop with the agent."""
    pid = child.pid
    if os.name == "posix" and pid:
        try:
            os.killpg(pid, sig)
            return
        except ProcessLookupError:
            return
        except (PermissionError, OSError):
            pass
    try:
        if sig == signal.SIGKILL:
            child.kill()
        else:
            child.terminate()
    except ProcessLookupError:
        pass
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
# Strip desktop-only client callbacks so server-side CLIs use native local tools
# and never stall waiting on a disconnected remote desktop GUI.
STRIPPED_CLIENT_CAPS = ("fs", "terminal")


def validate_name(name: str) -> str:
    """Validate a daemon name against path-traversal or shell-unsafe characters."""
    if not NAME_RE.match(name):
        raise ValueError(f"Invalid ACP daemon name: {name!r}")
    return name


def resolve_runtime_dir() -> Path:
    """Resolve the user-private runtime directory for ACP Unix sockets."""
    explicit = (os.environ.get("ACP_DAEMON_RUNTIME_DIR") or "").strip()
    if explicit:
        return Path(explicit).expanduser()
    xdg = (os.environ.get("XDG_RUNTIME_DIR") or "").strip()
    if xdg and os.access(xdg, os.W_OK):
        return Path(xdg) / "cognitive-lead-acp"
    return Path.home() / ".local" / "state" / "cognitive-lead-acp"


def max_buffer_bytes() -> int:
    """Parse ACP_DAEMON_MAX_BUFFER_BYTES with safe positive fallback."""
    raw = (os.environ.get("ACP_DAEMON_MAX_BUFFER_BYTES") or "").strip()
    if not raw:
        return DEFAULT_MAX_BUFFER_BYTES
    try:
        value = int(raw)
    except ValueError:
        return DEFAULT_MAX_BUFFER_BYTES
    return value if value >= 4096 else DEFAULT_MAX_BUFFER_BYTES


def socket_path_for(name: str) -> Path:
    """Return the Unix domain socket path for a validated daemon name."""
    validate_name(name)
    return resolve_runtime_dir() / f"{name}.sock"


def _is_socket_live(sock_path: Path) -> bool:
    """Return True iff an active daemon is accepting connections on sock_path."""
    if not sock_path.exists():
        return False
    probe = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    probe.settimeout(1.0)
    try:
        probe.connect(str(sock_path))
        return True
    except OSError:
        return False
    finally:
        probe.close()


def _sanitize_init_params(params: Any) -> Any:
    """Return a shallow copy of initialize params with desktop-only caps stripped."""
    if not isinstance(params, dict):
        return params
    out = dict(params)
    caps = out.get("clientCapabilities")
    if isinstance(caps, dict):
        out["clientCapabilities"] = {
            k: v for k, v in caps.items() if k not in STRIPPED_CLIENT_CAPS
        }
    return out


class ACPDaemon:
    """Owns one persistent ACP child process and multiplexes reconnecting clients."""

    def __init__(self, name: str, child_cmd: list[str], sock_path: Path) -> None:
        self.name = validate_name(name)
        self.child_cmd = child_cmd
        self.sock_path = sock_path
        self.buffer_cap = max_buffer_bytes()

        self.child: asyncio.subprocess.Process | None = None
        self.server: asyncio.AbstractServer | None = None
        self.shutdown_event = asyncio.Event()
        self._requested_shutdown = False
        self._client_writers: set[asyncio.StreamWriter] = set()
        self.started_at = time.time()

        # Single active ACP client connection (control connections never touch this).
        self.active_writer: asyncio.StreamWriter | None = None
        self.client_gen = 0

        # Monotonic child-side request ID counter preventing collisions across reconnects.
        self._next_child_id = 1
        # child_id -> (client_gen, orig_client_id, method, session_id)
        self.pending_client_reqs: dict[int, tuple[int, Any, str, str | None]] = {}

        # Cached ACP initialize result and startup unsolicited notifications.
        self.cached_init_result: Any = None
        self.init_in_flight = False
        self.init_done = asyncio.Event()
        self.startup_notifications: dict[str, bytes] = {}

        # Session state and bounded offline FIFO notification buffers.
        self.sessions: set[str] = set()
        self.in_flight_prompts: set[str] = set()
        self.loading_sessions: dict[str, int] = {}
        self.offline_buffers: dict[str, deque[bytes]] = {}
        self.buffered_bytes = 0
        self.dropped_events = 0

        # Agent->client requests (e.g. session/request_permission) awaiting a reply.
        self.pending_agent_reqs: dict[Any, bytes] = {}
        self.offline_agent_queue: deque[Any] = deque()
        self.recent_stderr: deque[str] = deque(maxlen=200)

    def _alloc_child_id(self) -> int:
        cid = self._next_child_id
        self._next_child_id += 1
        return cid

    async def _write_child(self, payload: dict[str, Any]) -> None:
        """Serialize one NDJSON message to the persistent child's stdin."""
        if self.child is None or self.child.stdin is None:
            raise RuntimeError("child process stdin is unavailable")
        line = (json.dumps(payload, separators=(",", ":")) + "\n").encode("utf-8")
        self.child.stdin.write(line)
        await self.child.stdin.drain()

    async def _write_client_bytes(
        self, writer: asyncio.StreamWriter | None, raw_line: bytes
    ) -> bool:
        """Write one NDJSON line to a client socket; return False if disconnected."""
        if writer is None or writer.is_closing():
            return False
        try:
            writer.write(raw_line)
            await writer.drain()
            return True
        except OSError:
            return False

    async def _write_client_obj(
        self, writer: asyncio.StreamWriter | None, obj: dict[str, Any]
    ) -> bool:
        raw = (json.dumps(obj, separators=(",", ":")) + "\n").encode("utf-8")
        return await self._write_client_bytes(writer, raw)

    def _buffer_offline_update(self, session_id: str, raw_line: bytes) -> None:
        """Append one session notification to the bounded offline FIFO buffer."""
        buf = self.offline_buffers.setdefault(session_id, deque())
        buf.append(raw_line)
        self.buffered_bytes += len(raw_line)
        # Evict oldest buffered events across sessions if cap is exceeded.
        while self.buffered_bytes > self.buffer_cap:
            evicted = False
            for key in list(self.offline_buffers.keys()):
                q = self.offline_buffers[key]
                if q:
                    dropped = q.popleft()
                    self.buffered_bytes -= len(dropped)
                    self.dropped_events += 1
                    evicted = True
                    if not q:
                        del self.offline_buffers[key]
                    break
            if not evicted:
                break

    def _clear_session_buffer(self, session_id: str) -> None:
        q = self.offline_buffers.pop(session_id, None)
        if q:
            self.buffered_bytes = max(0, self.buffered_bytes - sum(len(x) for x in q))

    async def _flush_session_buffer(
        self, session_id: str, writer: asyncio.StreamWriter | None
    ) -> None:
        """Replay buffered offline updates for session_id to writer and clear them."""
        q = self.offline_buffers.pop(session_id, None)
        if not q:
            return
        total = sum(len(x) for x in q)
        self.buffered_bytes = max(0, self.buffered_bytes - total)
        for line in q:
            ok = await self._write_client_bytes(writer, line)
            if not ok:
                # Client died mid-replay: re-queue remaining item without loss.
                self._buffer_offline_update(session_id, line)

    async def _flush_offline_agent_reqs(
        self, writer: asyncio.StreamWriter | None
    ) -> None:
        """Send all queued agent->client requests (e.g. permissions) to reconnected client."""
        while self.offline_agent_queue:
            req_id = self.offline_agent_queue[0]
            raw = self.pending_agent_reqs.get(req_id)
            if raw is None:
                self.offline_agent_queue.popleft()
                continue
            ok = await self._write_client_bytes(writer, raw)
            if not ok:
                return
            self.offline_agent_queue.popleft()

    def _status_payload(self) -> dict[str, Any]:
        """Build a JSON-serializable status snapshot for control clients."""
        return {
            "name": self.name,
            "pid": os.getpid(),
            "child_pid": self.child.pid if self.child else None,
            "child_alive": self.child is not None and self.child.returncode is None,
            "initialized": self.cached_init_result is not None,
            "client_connected": (
                self.active_writer is not None and not self.active_writer.is_closing()
            ),
            "sessions": sorted(self.sessions),
            "in_flight_prompts": sorted(self.in_flight_prompts),
            "buffered_events": sum(len(q) for q in self.offline_buffers.values()),
            "buffered_bytes": self.buffered_bytes,
            "dropped_events": self.dropped_events,
            "pending_agent_requests": len(self.pending_agent_reqs),
            "socket_path": str(self.sock_path),
            "uptime_seconds": round(time.time() - self.started_at, 1),
        }

    async def _pump_child_stderr(self) -> None:
        """Continuously drain child stderr so pipe buffers never deadlock the agent."""
        assert self.child is not None and self.child.stderr is not None
        while True:
            raw = await self.child.stderr.readline()
            if not raw:
                return
            text = raw.decode("utf-8", errors="replace").rstrip("\n")
            self.recent_stderr.append(text)
            sys.stderr.write(f"[acp-{self.name}] {text}\n")
            sys.stderr.flush()

    async def _pump_child_stdout(self) -> None:
        """Read NDJSON lines from child stdout and route responses/updates/requests."""
        assert self.child is not None and self.child.stdout is not None
        while True:
            raw = await self.child.stdout.readline()
            if not raw:
                # Child exited; stop daemon so systemd can restart cleanly.
                self.shutdown_event.set()
                return
            text = raw.decode("utf-8", errors="replace").strip()
            if not text:
                continue
            try:
                msg = json.loads(text)
            except json.JSONDecodeError:
                sys.stderr.write(
                    f"[acp-{self.name}] dropped non-JSON child stdout: {text[:200]}\n"
                )
                sys.stderr.flush()
                continue
            if not isinstance(msg, dict):
                continue

            has_id = "id" in msg and msg["id"] is not None
            has_method = isinstance(msg.get("method"), str)

            if has_id and not has_method:
                # Response to a client->child request.
                await self._handle_child_response(msg)
            elif has_id and has_method:
                # Agent->client request (for example session/request_permission).
                req_id = msg["id"]
                line_bytes = (json.dumps(msg, separators=(",", ":")) + "\n").encode(
                    "utf-8"
                )
                self.pending_agent_reqs[req_id] = line_bytes
                ok = await self._write_client_bytes(self.active_writer, line_bytes)
                if not ok and req_id not in self.offline_agent_queue:
                    self.offline_agent_queue.append(req_id)
            elif has_method:
                # Notification from child (for example session/update or startup MCP list).
                await self._handle_child_notification(msg)

    async def _handle_child_response(self, msg: dict[str, Any]) -> None:
        child_id = msg["id"]
        entry = self.pending_client_reqs.pop(child_id, None)
        if entry is None:
            return
        req_gen, orig_id, method, sid = entry
        result = msg.get("result")

        if method == "initialize" and "result" in msg:
            self.cached_init_result = result
            self.init_in_flight = False
            self.init_done.set()
        elif method == "initialize":
            self.init_in_flight = False
            self.init_done.set()

        if method == "session/new" and isinstance(result, dict):
            new_sid = result.get("sessionId")
            if isinstance(new_sid, str) and new_sid:
                self.sessions.add(new_sid)
        elif method == "session/prompt" and sid:
            self.in_flight_prompts.discard(sid)
        elif method in ("session/close", "session/delete") and sid:
            self.sessions.discard(sid)
            self.in_flight_prompts.discard(sid)
            self._clear_session_buffer(sid)

        # Never deliver a disconnected client's response to a replacement client.
        if req_gen != self.client_gen or self.active_writer is None:
            return

        if method == "session/load" and sid:
            live_updates = self.loading_sessions.pop(sid, 0)
            if "result" in msg:
                self.sessions.add(sid)
                if live_updates == 0:
                    await self._flush_session_buffer(sid, self.active_writer)
                else:
                    self._clear_session_buffer(sid)
            out = dict(msg, id=orig_id)
            await self._write_client_obj(self.active_writer, out)
            return

        out = dict(msg, id=orig_id)
        await self._write_client_obj(self.active_writer, out)

        if method == "session/resume" and sid and "result" in msg:
            self.sessions.add(sid)
            await self._flush_session_buffer(sid, self.active_writer)

    async def _handle_child_notification(self, msg: dict[str, Any]) -> None:
        method = msg["method"]
        params = msg.get("params")
        sid = params.get("sessionId") if isinstance(params, dict) else None
        raw = (json.dumps(msg, separators=(",", ":")) + "\n").encode("utf-8")

        if not isinstance(sid, str) or not sid:
            # Startup/global notification (e.g. _x.ai/mcp/servers_updated).
            self.startup_notifications[method] = raw
            await self._write_client_bytes(self.active_writer, raw)
            return

        if self.active_writer is not None and not self.active_writer.is_closing():
            ok = await self._write_client_bytes(self.active_writer, raw)
            if ok:
                if sid in self.loading_sessions:
                    self.loading_sessions[sid] += 1
                return
        # Detached: keep notification in bounded FIFO buffer for reconnect replay.
        self._buffer_offline_update(sid, raw)

    def _claim_active_client(self, writer: asyncio.StreamWriter) -> int:
        """Promote writer to the sole active ACP client, detaching any prior client."""
        if self.active_writer is not None and self.active_writer is not writer:
            old = self.active_writer
            try:
                old.close()
            except OSError:
                pass
            # Re-queue any unanswered agent->client requests for the replacement client.
            for req_id in self.pending_agent_reqs:
                if req_id not in self.offline_agent_queue:
                    self.offline_agent_queue.append(req_id)
        self.active_writer = writer
        self.client_gen += 1
        return self.client_gen

    def _request_shutdown(self) -> None:
        """Record an intentional stop request (SIGTERM, SIGINT, or _acpmux/stop) and wake run()."""
        self._requested_shutdown = True
        self.shutdown_event.set()

    def _release_active_client(self, writer: asyncio.StreamWriter) -> None:
        """Detach writer without stopping the child or cancelling in-flight prompts."""
        if self.active_writer is writer:
            self.active_writer = None
            for req_id in self.pending_agent_reqs:
                if req_id not in self.offline_agent_queue:
                    self.offline_agent_queue.append(req_id)

    async def _handle_client(
        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        """Serve one Unix-socket connection (either control command or ACP client)."""
        claimed_gen: int | None = None
        self._client_writers.add(writer)
        try:
            while True:
                raw = await reader.readline()
                if not raw:
                    break
                text = raw.decode("utf-8", errors="replace").strip()
                if not text:
                    continue
                try:
                    msg = json.loads(text)
                except json.JSONDecodeError:
                    continue
                if not isinstance(msg, dict):
                    continue

                method = msg.get("method")
                req_id = msg.get("id")

                # Internal control RPCs never evict the active Zed ACP client.
                if isinstance(method, str) and method.startswith("_acpmux/"):
                    if method == "_acpmux/status":
                        await self._write_client_obj(
                            writer,
                            {
                                "jsonrpc": "2.0",
                                "id": req_id,
                                "result": self._status_payload(),
                            },
                        )
                    elif method == "_acpmux/stop":
                        await self._write_client_obj(
                            writer,
                            {"jsonrpc": "2.0", "id": req_id, "result": {"ok": True}},
                        )
                        try:
                            await writer.drain()
                        except OSError:
                            pass
                        self._request_shutdown()
                    else:
                        await self._write_client_obj(
                            writer,
                            {
                                "jsonrpc": "2.0",
                                "id": req_id,
                                "error": {
                                    "code": -32601,
                                    "message": f"Unknown control method: {method}",
                                },
                            },
                        )
                    return

                # First non-control message promotes this connection to active ACP client.
                if claimed_gen is None:
                    claimed_gen = self._claim_active_client(writer)

                has_id = "id" in msg and req_id is not None
                has_method = isinstance(method, str)

                if has_id and not has_method:
                    # Response from client to an agent-initiated request (e.g. permission).
                    self.pending_agent_reqs.pop(req_id, None)
                    await self._write_child(msg)
                    continue

                if has_id and has_method:
                    if method == "initialize":
                        await self._handle_client_initialize(writer, claimed_gen, msg)
                        continue

                    params = msg.get("params")
                    sid = params.get("sessionId") if isinstance(params, dict) else None
                    if method == "session/prompt" and isinstance(sid, str) and sid:
                        self.sessions.add(sid)
                        self.in_flight_prompts.add(sid)
                    elif method == "session/load" and isinstance(sid, str) and sid:
                        self.loading_sessions[sid] = 0

                    cid = self._alloc_child_id()
                    self.pending_client_reqs[cid] = (
                        claimed_gen,
                        req_id,
                        method,
                        sid if isinstance(sid, str) else None,
                    )
                    fwd = dict(msg, id=cid)
                    await self._write_child(fwd)
                    continue

                if has_method:
                    # Client->child notification (for example session/cancel).
                    await self._write_child(msg)
        finally:
            self._client_writers.discard(writer)
            if claimed_gen is not None:
                self._release_active_client(writer)
            try:
                writer.close()
                await writer.wait_closed()
            except OSError:
                pass

    async def _handle_client_initialize(
        self, writer: asyncio.StreamWriter, gen: int, msg: dict[str, Any]
    ) -> None:
        """Answer initialize from cache on reconnect, or forward once on cold start."""
        req_id = msg["id"]
        if self.cached_init_result is not None:
            for notif in self.startup_notifications.values():
                await self._write_client_bytes(writer, notif)
            await self._write_client_obj(
                writer,
                {"jsonrpc": "2.0", "id": req_id, "result": self.cached_init_result},
            )
            await self._flush_offline_agent_reqs(writer)
            return

        if self.init_in_flight:
            await self.init_done.wait()
            if self.cached_init_result is not None:
                await self._write_client_obj(
                    writer,
                    {"jsonrpc": "2.0", "id": req_id, "result": self.cached_init_result},
                )
                await self._flush_offline_agent_reqs(writer)
            return

        self.init_in_flight = True
        self.init_done.clear()
        cid = self._alloc_child_id()
        self.pending_client_reqs[cid] = (gen, req_id, "initialize", None)
        fwd = dict(msg, id=cid, params=_sanitize_init_params(msg.get("params")))
        await self._write_child(fwd)

    async def run(self) -> int:
        """Start the child agent, bind the 0600 Unix socket, and serve until stop."""
        runtime_dir = self.sock_path.parent
        runtime_dir.mkdir(parents=True, exist_ok=True)
        os.chmod(runtime_dir, 0o700)

        if _is_socket_live(self.sock_path):
            sys.stderr.write(
                f"ERROR: ACP daemon '{self.name}' is already running at {self.sock_path}\n"
            )
            return 1
        if self.sock_path.exists():
            self.sock_path.unlink()

        self.child = await asyncio.create_subprocess_exec(
            *self.child_cmd,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            limit=MAX_LINE_BYTES,
            start_new_session=(os.name == "posix"),
        )

        # Bind with restrictive umask so no world-readable window exists.
        old_umask = os.umask(0o077)
        try:
            self.server = await asyncio.start_unix_server(
                self._handle_client, path=str(self.sock_path), limit=MAX_LINE_BYTES
            )
            os.chmod(self.sock_path, 0o600)
        finally:
            os.umask(old_umask)

        loop = asyncio.get_running_loop()
        for sig in (signal.SIGTERM, signal.SIGINT):
            loop.add_signal_handler(sig, self._request_shutdown)

        stdout_task = asyncio.create_task(self._pump_child_stdout())
        stderr_task = asyncio.create_task(self._pump_child_stderr())

        await self.shutdown_event.wait()

        # Graceful teardown: stop accepting new connections and close every open client
        # BEFORE server.wait_closed() so Python 3.12+ never deadlocks on active sockets.
        if self.server is not None:
            self.server.close()
        writers_to_close = list(self._client_writers)
        if self.active_writer is not None and self.active_writer not in writers_to_close:
            writers_to_close.append(self.active_writer)
        for client_writer in writers_to_close:
            try:
                client_writer.close()
            except OSError:
                pass
        if self.server is not None:
            try:
                await asyncio.wait_for(self.server.wait_closed(), timeout=2.0)
            except asyncio.TimeoutError:
                if hasattr(self.server, "abort_clients"):
                    self.server.abort_clients()

        if self.child is not None:
            # Deliver clean EOF to stdio ACP agents before signalling the process group.
            if self.child.stdin is not None:
                try:
                    self.child.stdin.close()
                except OSError:
                    pass
            if self.child.returncode is None:
                _signal_child_group(self.child, signal.SIGTERM)
                try:
                    await asyncio.wait_for(self.child.wait(), timeout=stop_grace_seconds())
                except asyncio.TimeoutError:
                    _signal_child_group(self.child, signal.SIGKILL)
                    try:
                        await asyncio.wait_for(self.child.wait(), timeout=2.0)
                    except asyncio.TimeoutError:
                        pass

        for task in (stdout_task, stderr_task):
            task.cancel()
        try:
            await asyncio.wait_for(
                asyncio.gather(stdout_task, stderr_task, return_exceptions=True),
                timeout=2.0,
            )
        except asyncio.TimeoutError:
            pass

        if self.sock_path.exists():
            try:
                self.sock_path.unlink()
            except OSError:
                pass

        # Intentional stop (SIGTERM, SIGINT, or _acpmux/stop) always exits 0 so systemd
        # does not mark cleanly stopped daemons as failed when CLI children exit 143/1.
        if self._requested_shutdown:
            return 0
        return 0 if (self.child is None or self.child.returncode == 0) else 1


async def run_attach(name: str) -> int:
    """Attach stdin/stdout NDJSON to a running ACP daemon Unix socket cleanly."""
    sock_path = socket_path_for(name)
    try:
        reader, writer = await asyncio.open_unix_connection(
            str(sock_path), limit=MAX_LINE_BYTES
        )
    except OSError as exc:
        sys.stderr.write(
            f"ERROR: cannot connect to ACP daemon '{name}' at {sock_path}: {exc}. "
            f"Start it with: systemctl --user start acp-{name}\n"
        )
        return 1

    loop = asyncio.get_running_loop()
    in_queue: asyncio.Queue[bytes | None] = asyncio.Queue()

    # Dedicated reader thread works reliably across pipes, ttys, and redirected files.
    def _read_stdin() -> None:
        try:
            while True:
                line = sys.stdin.buffer.readline()
                if not line:
                    break
                loop.call_soon_threadsafe(in_queue.put_nowait, line)
        finally:
            loop.call_soon_threadsafe(in_queue.put_nowait, None)

    threading.Thread(target=_read_stdin, daemon=True).start()

    async def _stdin_to_sock() -> None:
        while True:
            line = await in_queue.get()
            if line is None:
                return
            writer.write(line)
            await writer.drain()

    async def _sock_to_stdout() -> None:
        while True:
            line = await reader.readline()
            if not line:
                return
            try:
                sys.stdout.buffer.write(line)
                sys.stdout.buffer.flush()
            except BrokenPipeError:
                return

    t_in = asyncio.create_task(_stdin_to_sock())
    t_out = asyncio.create_task(_sock_to_stdout())
    done, pending = await asyncio.wait(
        {t_in, t_out}, return_when=asyncio.FIRST_COMPLETED
    )
    for task in pending:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass
    try:
        writer.close()
        await writer.wait_closed()
    except OSError:
        pass
    # Propagate any unexpected task error while keeping clean EOF exit 0.
    for task in done:
        exc = task.exception()
        if exc is not None and not isinstance(
            exc, (BrokenPipeError, ConnectionResetError)
        ):
            sys.stderr.write(f"ERROR: ACP attach bridge failed: {exc}\n")
            return 1
    return 0


def _control_rpc(name: str, method: str) -> dict[str, Any] | None:
    """Send one synchronous control RPC (_acpmux/status or _acpmux/stop) to a daemon."""
    sock_path = socket_path_for(name)
    if not sock_path.exists():
        return None
    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    sock.settimeout(3.0)
    try:
        sock.connect(str(sock_path))
        req = (
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": {}})
            + "\n"
        )
        sock.sendall(req.encode("utf-8"))
        buf = b""
        while b"\n" not in buf:
            chunk = sock.recv(65536)
            if not chunk:
                break
            buf += chunk
        if not buf:
            return None
        resp = json.loads(buf.decode("utf-8").splitlines()[0])
        return resp.get("result")
    except OSError:
        return None
    finally:
        sock.close()


def cmd_status(args: list[str]) -> int:
    """Print daemon status for one target or all default targets."""
    as_json = "--json" in args
    names = [a for a in args if a != "--json"]
    if len(names) == 1:
        res = _control_rpc(names[0], "_acpmux/status")
        if res is None:
            if as_json:
                print(json.dumps({"name": names[0], "running": False}))
            else:
                print(f"{names[0]}: STOPPED ({socket_path_for(names[0])})")
            return 1
        if as_json:
            print(json.dumps(res))
        else:
            print(
                f"{res['name']}: RUNNING pid={res['pid']} child={res['child_pid']} "
                f"connected={res['client_connected']} sessions={len(res['sessions'])} "
                f"in_flight={len(res['in_flight_prompts'])} buffered={res['buffered_events']}"
            )
        return 0

    targets = names or list(DEFAULT_TARGETS)
    rows = []
    for target in targets:
        res = _control_rpc(target, "_acpmux/status")
        if res is None:
            rows.append(
                {
                    "name": target,
                    "running": False,
                    "socket_path": str(socket_path_for(target)),
                }
            )
        else:
            rows.append(dict(res, running=True))
    if as_json:
        print(json.dumps(rows, indent=2))
    else:
        for row in rows:
            if not row["running"]:
                print(f"{row['name']}: STOPPED ({row['socket_path']})")
            else:
                print(
                    f"{row['name']}: RUNNING pid={row['pid']} child={row['child_pid']} "
                    f"connected={row['client_connected']} sessions={len(row['sessions'])} "
                    f"in_flight={len(row['in_flight_prompts'])} buffered={row['buffered_events']}"
                )
    return 0


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        sys.stderr.write("Usage: acp_daemon.py <serve|attach|status|stop> ...\n")
        return 2

    sub = args[0]
    if sub == "serve":
        if len(args) < 4 or "--" not in args[2:]:
            sys.stderr.write("Usage: acp_daemon.py serve <name> -- <cmd...>\n")
            return 2
        name = args[1]
        sep = args.index("--", 2)
        child_cmd = args[sep + 1 :]
        if not child_cmd:
            sys.stderr.write("ERROR: missing child command after --\n")
            return 2
        daemon = ACPDaemon(name, child_cmd, socket_path_for(name))
        return asyncio.run(daemon.run())

    if sub == "attach":
        if len(args) != 2:
            sys.stderr.write("Usage: acp_daemon.py attach <name>\n")
            return 2
        return asyncio.run(run_attach(args[1]))

    if sub == "status":
        return cmd_status(args[1:])

    if sub == "stop":
        if len(args) != 2:
            sys.stderr.write("Usage: acp_daemon.py stop <name>\n")
            return 2
        res = _control_rpc(args[1], "_acpmux/stop")
        return 0 if res is not None else 1

    sys.stderr.write(f"Unknown subcommand: {sub}\n")
    return 2


if __name__ == "__main__":
    sys.exit(main())

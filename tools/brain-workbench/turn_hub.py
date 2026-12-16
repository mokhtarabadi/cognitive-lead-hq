# Sibling Docs: tools/brain-workbench/README.md | Decisions: tools/brain-workbench/DECISIONS.md
"""In-memory turn log so a dropped websocket can resume the same stream."""

from __future__ import annotations

import asyncio
from collections import deque


class TurnHub:
    """Append-only event log per workbench session. A disconnect does not cancel the turn."""

    def __init__(self, limit: int = 2000) -> None:
        self._limit = limit
        self._logs: dict[str, deque[dict]] = {}
        self._queues: dict[str, list[asyncio.Queue]] = {}
        self._cancel: dict[str, asyncio.Event] = {}
        self._clients: dict[str, str] = {}

    def publish(self, session_id: str, payload: dict) -> dict:
        """Store one event and fan it out to current subscribers."""
        bucket = self._logs.setdefault(session_id, deque(maxlen=self._limit))
        seq = (bucket[-1]["seq"] if bucket else 0) + 1
        item = {"seq": seq, "session_id": session_id, **payload}
        bucket.append(item)
        for queue in list(self._queues.get(session_id, [])):
            queue.put_nowait(dict(item))
        return item

    def snapshot(self, session_id: str) -> dict:
        """Full text of the live turn. The browser replaces its bubble with this."""
        bucket = self._logs.get(session_id) or deque()
        text = "".join(str(item.get("text") or "") for item in bucket if item.get("type") == "chunk")
        status = "idle"
        turn_id = ""
        for item in bucket:
            if item.get("type") == "meta":
                turn_id = str(item.get("turn_id") or turn_id)
                status = "streaming"
            elif item.get("type") in {"done", "error", "cancelled"}:
                status = str(item["type"])
        seq = bucket[-1]["seq"] if bucket else 0
        return {
            "type": "snapshot",
            "session_id": session_id,
            "seq": seq,
            "turn_id": turn_id,
            "text": text,
            "status": status,
        }

    def subscribe(self, session_id: str) -> asyncio.Queue:
        """Register a queue. Call snapshot first, then subscribe, so nothing is missed twice."""
        queue: asyncio.Queue = asyncio.Queue()
        self._queues.setdefault(session_id, []).append(queue)
        return queue

    def unsubscribe(self, session_id: str, queue: asyncio.Queue) -> None:
        """Drop a socket queue. The turn keeps running."""
        queues = self._queues.get(session_id, [])
        if queue in queues:
            queues.remove(queue)

    def subscriber_count(self, session_id: str) -> int:
        """How many sockets are still listening to this session."""
        return len(self._queues.get(session_id, []))

    def cancel_event(self, session_id: str) -> asyncio.Event:
        """One cancel flag per running turn. Closing a socket does not set it."""
        event = self._cancel.get(session_id)
        if event is None:
            event = asyncio.Event()
            self._cancel[session_id] = event
        return event

    def request_cancel(self, session_id: str) -> None:
        """Stop button. The runner watches the same event."""
        self.cancel_event(session_id).set()

    def clear_turn(self, session_id: str) -> None:
        """Drop the cancel flag after the turn task finishes."""
        self._cancel.pop(session_id, None)

    def remember_client(self, client_id: str, session_id: str) -> bool:
        """Return True when this client id already started a turn."""
        if not client_id:
            return False
        if client_id in self._clients:
            return True
        if len(self._clients) > 400:
            self._clients.pop(next(iter(self._clients)))
        self._clients[client_id] = session_id
        return False

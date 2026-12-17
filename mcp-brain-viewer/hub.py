# Sibling Docs: mcp-brain-viewer/README.md | Decisions: mcp-brain-viewer/DECISIONS.md
"""In-memory async pub/sub hub fanning out ACP stream chunks and session updates to SSE clients."""

from __future__ import annotations

import asyncio


class ViewerHub:
    """Bounded per-connection queues so slow browsers never block ACP streaming."""

    def __init__(self, max_queue_size: int = 512) -> None:
        """Initialize an empty subscriber set with per-client queue capacity."""
        self._max_queue_size = max(16, int(max_queue_size))
        self._subscribers: set[asyncio.Queue] = set()
        self._sessions: dict[asyncio.Queue, str | None] = {}

    def subscribe(self, session_id: str | None = None) -> asyncio.Queue:
        """Register one SSE browser and return its queue.

        session_id scopes session-specific events when non-None; None receives all events.
        """
        queue: asyncio.Queue = asyncio.Queue(maxsize=self._max_queue_size)
        self._subscribers.add(queue)
        self._sessions[queue] = session_id
        return queue

    def unsubscribe(self, queue: asyncio.Queue) -> None:
        """Remove a disconnected browser queue safely."""
        self._subscribers.discard(queue)
        self._sessions.pop(queue, None)

    def subscriber_count(self) -> int:
        """Return the number of currently connected SSE browser streams."""
        return len(self._subscribers)

    def publish(self, event_name: str, payload: dict) -> None:
        """Broadcast one event to every matching subscriber without blocking."""
        item = (event_name, payload)
        target = str(payload.get("session_id") or "") if isinstance(payload, dict) else ""
        for queue in list(self._subscribers):
            subscribed = self._sessions.get(queue)
            if subscribed is not None and target and target != subscribed:
                continue
            if queue.full():
                try:
                    queue.get_nowait()
                except asyncio.QueueEmpty:
                    pass
            try:
                queue.put_nowait(item)
            except asyncio.QueueFull:
                pass

# Sibling Docs: mcp-brain-viewer/README.md | Decisions: mcp-brain-viewer/DECISIONS.md
"""In-memory async pub/sub hub fanning out pushed messages to connected SSE viewers."""

from __future__ import annotations

import asyncio


class ViewerHub:
    """Bounded per-connection queues so slow browsers never block MCP tool writes."""

    def __init__(self, max_queue_size: int = 256) -> None:
        """Initialize an empty subscriber set with per-client queue capacity."""
        self._max_queue_size = max(16, int(max_queue_size))
        self._subscribers: set[asyncio.Queue] = set()
        self._projects: dict[asyncio.Queue, str | None] = {}

    def subscribe(self, project: str | None = None) -> asyncio.Queue:
        """Register one SSE browser and return its queue.

        project scopes `message` events. None receives every project's messages.
        `projects` metadata events are delivered to every subscriber.
        """
        queue: asyncio.Queue = asyncio.Queue(maxsize=self._max_queue_size)
        self._subscribers.add(queue)
        self._projects[queue] = project
        return queue

    def unsubscribe(self, queue: asyncio.Queue) -> None:
        """Remove a disconnected browser queue safely."""
        self._subscribers.discard(queue)
        self._projects.pop(queue, None)

    def subscriber_count(self) -> int:
        """Return the number of currently connected SSE browser streams."""
        return len(self._subscribers)

    def publish(self, event_name: str, payload: dict) -> None:
        """Broadcast one event to every active subscriber without blocking."""
        item = (event_name, payload)
        # Message frames stay inside the owning project. Project summaries do not.
        target = None
        if event_name == "message" and isinstance(payload, dict):
            raw_project = payload.get("project")
            target = str(raw_project) if raw_project else None
        for queue in list(self._subscribers):
            subscribed = self._projects.get(queue)
            if event_name == "message" and subscribed is not None and target != subscribed:
                continue
            if queue.full():
                # Evict the oldest unread frame so live updates keep flowing; the
                # client reconciles gaps via ?since_seq= on reconnect.
                try:
                    queue.get_nowait()
                except asyncio.QueueEmpty:
                    pass
            try:
                queue.put_nowait(item)
            except asyncio.QueueFull:
                pass

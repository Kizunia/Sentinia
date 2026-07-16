"""In-process event bus that bridges :class:`TraceEvent`s to WebSocket subscribers.

Nodes append :class:`~engine.models.events.TraceEvent`s to ``TurnContext.trace``;
the pipeline also publishes them here so the dashboard's ``WS /sentinia/events``
stream (client/proxy_api/routes/sentinia.py) can render them live.

Feature-agnostic on purpose: this module knows about a generic ``payload`` dict,
not about entities or lanes. The proxy layer decides what to publish.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from typing import Any


class EventBus:
    """A tiny fan-out bus. Each subscriber gets its own bounded queue.

    Publishing never blocks on slow subscribers: if a subscriber's queue is full,
    its oldest event is dropped (the dashboard is a live view, not an audit log —
    the authoritative record is ``TurnContext.trace``).
    """

    def __init__(self, max_queue: int = 256) -> None:
        self._max_queue = max_queue
        self._subscribers: set[asyncio.Queue[dict[str, Any]]] = set()

    def publish(self, payload: dict[str, Any]) -> None:
        for queue in self._subscribers:
            if queue.full():
                queue.get_nowait()
            queue.put_nowait(payload)

    async def subscribe(self) -> AsyncIterator[dict[str, Any]]:
        queue: asyncio.Queue[dict[str, Any]] = asyncio.Queue(maxsize=self._max_queue)
        self._subscribers.add(queue)
        try:
            while True:
                yield await queue.get()
        finally:
            self._subscribers.discard(queue)

    @property
    def subscriber_count(self) -> int:
        return len(self._subscribers)

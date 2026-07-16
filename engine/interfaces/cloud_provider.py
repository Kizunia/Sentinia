"""``BaseCloudProvider`` — the only place outbound cloud calls may originate
(besides attackers). Safety invariant #9: no cloud calls, telemetry, or analytics
anywhere else.

Adapters translate the neutral :class:`ProviderRequest` to each vendor's wire
format and normalize the reply. Retries/timeouts belong in the adapter.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

from engine.models.provider import ProviderChunk, ProviderRequest, ProviderResponse


class BaseCloudProvider(ABC):
    #: provider id, e.g. "openai" | "mock".
    name: str = "provider"

    @abstractmethod
    async def complete(self, request: ProviderRequest) -> ProviderResponse:
        """Non-streaming completion."""
        raise NotImplementedError

    @abstractmethod
    def stream(self, request: ProviderRequest) -> AsyncIterator[ProviderChunk]:
        """Streaming completion as an async iterator of deltas."""
        raise NotImplementedError

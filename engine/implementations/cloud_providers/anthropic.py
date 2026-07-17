"""Anthropic (Claude) cloud adapter. **Stub (Phase 1+).**

Import-safe: the ``anthropic`` SDK is imported lazily. Install the ``providers``
extra and set ``SENTINIA_ANTHROPIC_API_KEY`` to implement. Note Anthropic's
Messages API separates the system prompt from ``messages`` — handle that in the
mapping.
"""

from __future__ import annotations

from collections.abc import AsyncIterator

from engine.interfaces.cloud_provider import BaseCloudProvider
from engine.models.provider import ProviderChunk, ProviderRequest, ProviderResponse


class AnthropicProvider(BaseCloudProvider):
    name = "anthropic"

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    async def complete(self, request: ProviderRequest) -> ProviderResponse:  # pragma: no cover
        raise NotImplementedError("Anthropic adapter is a stub; scaffold default is 'mock'.")

    def stream(self, request: ProviderRequest) -> AsyncIterator[ProviderChunk]:  # pragma: no cover
        raise NotImplementedError("Anthropic streaming adapter is a stub.")

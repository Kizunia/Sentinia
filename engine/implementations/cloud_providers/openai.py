"""OpenAI cloud adapter. **Stub (Phase 1+).**

Maps :class:`ProviderRequest` to the OpenAI Chat Completions wire format and back.
Import-safe: the ``openai`` SDK is imported lazily. Install the ``providers`` extra
and set ``SENTINIA_OPENAI_API_KEY`` to implement.
"""

from __future__ import annotations

from collections.abc import AsyncIterator

from engine.interfaces.cloud_provider import BaseCloudProvider
from engine.models.provider import ProviderChunk, ProviderRequest, ProviderResponse


class OpenAIProvider(BaseCloudProvider):
    name = "openai"

    def __init__(self, api_key: str, base_url: str | None = None) -> None:
        self._api_key = api_key
        self._base_url = base_url

    async def complete(self, request: ProviderRequest) -> ProviderResponse:  # pragma: no cover
        # TODO(Phase 1+): AsyncOpenAI(...).chat.completions.create(...) -> ProviderResponse.
        raise NotImplementedError("OpenAI adapter is a stub; scaffold default is 'mock'.")

    def stream(self, request: ProviderRequest) -> AsyncIterator[ProviderChunk]:  # pragma: no cover
        raise NotImplementedError("OpenAI streaming adapter is a stub.")

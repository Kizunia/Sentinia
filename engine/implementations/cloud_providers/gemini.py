"""Google Gemini cloud adapter. **Stub (Phase 1+).**

Import-safe: ``google.generativeai`` is imported lazily. Install the ``providers``
extra and set ``SENTINIA_GEMINI_API_KEY`` to implement.
"""

from __future__ import annotations

from collections.abc import AsyncIterator

from engine.interfaces.cloud_provider import BaseCloudProvider
from engine.models.provider import ProviderChunk, ProviderRequest, ProviderResponse


class GeminiProvider(BaseCloudProvider):
    name = "gemini"

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    async def complete(self, request: ProviderRequest) -> ProviderResponse:  # pragma: no cover
        raise NotImplementedError("Gemini adapter is a stub; scaffold default is 'mock'.")

    def stream(self, request: ProviderRequest) -> AsyncIterator[ProviderChunk]:  # pragma: no cover
        raise NotImplementedError("Gemini streaming adapter is a stub.")

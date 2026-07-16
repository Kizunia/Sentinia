"""Mock/echo cloud provider — the keyless default for the hello-world path.

Returns a deterministic canned completion with no network call, so the RAW lane
works end-to-end and CI needs no API key. Real adapters (openai/gemini/groq/
anthropic) are stubs in this scaffold.
"""

from __future__ import annotations

from collections.abc import AsyncIterator

from engine.interfaces.cloud_provider import BaseCloudProvider
from engine.models.provider import ProviderChunk, ProviderRequest, ProviderResponse


class MockCloudProvider(BaseCloudProvider):
    name = "mock"

    def _answer(self, request: ProviderRequest) -> str:
        last_user = next(
            (m.content for m in reversed(request.messages) if m.role == "user"), ""
        )
        preview = (last_user[:160] + "…") if len(last_user) > 160 else last_user
        return (
            f"[mock:{request.model}] Received your message: \"{preview}\". "
            "This is a canned reply from the mock cloud provider — configure a real "
            "provider adapter to get an actual model response."
        )

    async def complete(self, request: ProviderRequest) -> ProviderResponse:
        text = self._answer(request)
        return ProviderResponse(
            text=text,
            model=request.model,
            prompt_tokens=sum(len(m.content) for m in request.messages) // 4,
            completion_tokens=len(text) // 4,
        )

    async def stream(self, request: ProviderRequest) -> AsyncIterator[ProviderChunk]:
        # Chunk the canned answer into word-ish deltas to exercise the SSE path.
        words = self._answer(request).split(" ")
        for i, word in enumerate(words):
            yield ProviderChunk(delta=word if i == 0 else " " + word)
        yield ProviderChunk(delta="", finish_reason="stop")

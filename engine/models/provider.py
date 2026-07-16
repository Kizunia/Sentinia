"""Cloud-provider wire contract (P6 egress). Frozen — data only.

Provider-neutral request/response/chunk shapes so every adapter behind
:class:`~engine.interfaces.cloud_provider.BaseCloudProvider` looks identical to
the engine. The OpenAI wire format is mapped to/from these in
``client/proxy_api/schemas_openai.py``.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from engine.models.turn import Message


class ProviderRequest(BaseModel):
    """A normalised chat-completion request handed to a cloud adapter."""

    model: str
    messages: list[Message]
    temperature: float = 1.0
    max_tokens: int | None = None
    stream: bool = False
    extra: dict[str, object] = Field(default_factory=dict)   # provider-specific passthrough


class ProviderResponse(BaseModel):
    """A non-streaming completion returned by a cloud adapter."""

    text: str
    model: str
    finish_reason: str = "stop"
    prompt_tokens: int = 0
    completion_tokens: int = 0


class ProviderChunk(BaseModel):
    """One streaming delta from a cloud adapter."""

    delta: str = ""
    finish_reason: str | None = None

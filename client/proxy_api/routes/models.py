"""GET /v1/models — lists models Sentinia will proxy to (OpenAI-compatible)."""

from __future__ import annotations

from fastapi import APIRouter, Request

from client.proxy_api.schemas_openai import ModelCard, ModelsResponse

router = APIRouter()


@router.get("/v1/models")
async def list_models(request: Request) -> ModelsResponse:
    provider = request.app.state.engine.provider.name
    # The proxy is model-agnostic; advertise a couple of common ids plus the active
    # provider so existing clients populate their model pickers.
    ids = [f"sentinia-{provider}", "gpt-4o-mini", "gpt-4o"]
    return ModelsResponse(data=[ModelCard(id=i, owned_by=provider) for i in ids])

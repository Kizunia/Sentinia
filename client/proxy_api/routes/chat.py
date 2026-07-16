"""POST /v1/chat/completions — the primary surface (SSE + non-streaming).

The handler contains no decisions: parse OpenAI schema -> build TurnContext ->
invoke the pipeline -> map back -> attach X-Sentinia-* headers. All lane logic lives
in the engine (docs/fastapi/00-proxy-api.md).
"""

from __future__ import annotations

import json
from collections.abc import AsyncIterator

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse, StreamingResponse

from client.proxy_api.headers import build_headers
from client.proxy_api.schemas_openai import (
    ChatCompletionChunk,
    ChatCompletionRequest,
    ChatCompletionResponse,
    ChatMessageOut,
    Choice,
    ChunkChoice,
    Delta,
    Usage,
)
from engine.exceptions.errors import SentiniaError
from engine.models.turn import Message, TurnContext
from engine.pipelines.graph import run_turn
from engine.services import ledger
from engine.services.session import SessionService

router = APIRouter()

# OpenAI-style error code -> HTTP status.
_STATUS = {
    "budget_exhausted": 403,
    "audit_failed": 422,
    "vault_unavailable": 503,
    "model_host_down": 503,
    "calibration_invalid": 500,
}


@router.post("/v1/chat/completions")
async def chat_completions(payload: ChatCompletionRequest, request: Request):
    engine = request.app.state.engine
    graph = request.app.state.graph

    first_user = next((m.content for m in payload.messages if m.role == "user"), "")
    session_id = SessionService.resolve_id(payload.user, first_user)
    ctx = TurnContext(
        session_id=session_id,
        provider=engine.provider.name,
        model=payload.model,
        raw_messages=[Message(role=m.role, content=m.content) for m in payload.messages],
    )

    try:
        if payload.stream:
            return StreamingResponse(
                _stream(engine, graph, ctx, payload.model),
                media_type="text/event-stream",
            )
        result = await run_turn(graph, ctx)
    except SentiniaError as exc:
        return JSONResponse(status_code=_STATUS.get(exc.code, 400), content=exc.to_openai_error())

    bits_total = ledger.read_budget(engine.store, ctx.provider, engine.config.ledger).bits_total
    content = result.response.content if result.response else ""
    body = ChatCompletionResponse(
        model=payload.model,
        choices=[Choice(message=ChatMessageOut(content=content))],
        usage=Usage(completion_tokens=len(content) // 4),
    )
    return JSONResponse(content=body.model_dump(), headers=build_headers(result, bits_total))


async def _stream(engine, graph, ctx: TurnContext, model: str) -> AsyncIterator[str]:
    """Scaffold SSE: run the pipeline, then emit the final answer as OpenAI chunks.

    True token-streaming through the re-hydration overlap buffer is Phase-3 work
    (docs/fastapi/01-streaming.md); both paths go through the same pipeline.
    """
    try:
        result = await run_turn(graph, ctx)
    except SentiniaError as exc:
        yield f"data: {json.dumps(exc.to_openai_error())}\n\n"
        yield "data: [DONE]\n\n"
        return

    content = result.response.content if result.response else ""
    cid = f"chatcmpl-{ctx.session_id[:8]}-{ctx.turn}"

    def chunk(delta: Delta, finish: str | None = None) -> str:
        payload = ChatCompletionChunk(
            id=cid,
            model=model,
            choices=[ChunkChoice(delta=delta, finish_reason=finish)],
        )
        return f"data: {payload.model_dump_json()}\n\n"

    yield chunk(Delta(role="assistant", content=""))
    words = content.split(" ")
    for i, word in enumerate(words):
        yield chunk(Delta(content=word if i == 0 else " " + word))
    yield chunk(Delta(), finish="stop")
    yield "data: [DONE]\n\n"

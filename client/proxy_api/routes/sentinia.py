"""Sentinia-native surface under /sentinia/* — never pollutes the OpenAI surface.

  GET /sentinia/ledger         — per-provider bit budgets
  GET /sentinia/session/{id}   — lane/turn history, entity TYPES (never values)
  WS  /sentinia/events         — live TraceEvent stream -> dashboard
"""

from __future__ import annotations

from fastapi import APIRouter, Request, WebSocket, WebSocketDisconnect

from engine.services import ledger

router = APIRouter(prefix="/sentinia")


@router.get("/ledger")
async def get_ledger(request: Request) -> dict:
    engine = request.app.state.engine
    provider = engine.provider.name
    budget = ledger.read_budget(engine.store, provider, engine.config.ledger)
    return {
        "provider": provider,
        "bits_total": budget.bits_total,
        "budget_bits": budget.budget_bits,
        "remaining_bits": budget.remaining_bits,
        "over_budget": budget.over_budget,
    }


@router.get("/session/{session_id}")
async def get_session(session_id: str, request: Request) -> dict:
    engine = request.app.state.engine
    row = engine.store.get("sessions", session_id)
    if row is None:
        return {"session_id": session_id, "found": False}
    # Entity types / turn counts only — never raw values or history content.
    return {
        "session_id": session_id,
        "found": True,
        "provider": row.get("provider"),
        "turn_count": row.get("turn_count", 0),
    }


@router.websocket("/events")
async def events(websocket: WebSocket) -> None:
    await websocket.accept()
    engine = websocket.app.state.engine
    try:
        async for event in engine.event_bus.subscribe():
            await websocket.send_json(event)
    except WebSocketDisconnect:
        return

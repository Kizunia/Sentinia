"""Pipeline nodes — thin, pure-ish functions over ``TurnContext`` that wrap services.

Every node appends a :class:`TraceEvent` (entity TYPES and metrics only, never raw
values). Nodes contain **no business logic** themselves — they orchestrate services
and record a trace. Dependencies are closed over from the injected :class:`Engine`.

Nodes return *partial* state updates (dicts); LangGraph merges them into the
``TurnContext``. ``trace`` is returned in full each time (no reducer needed).
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from engine.factories import Engine
from engine.models.detectors import FusedEvidence
from engine.models.events import TraceEvent
from engine.models.provider import ProviderRequest
from engine.models.turn import Lane, Message, TurnContext
from engine.services import (
    aggregation,
    ledger,
    local_answer,
    rehydration,
    routing,
    value_dependence,
    vault,
)
from engine.services.audit import run_audit
from shared.logger import get_logger

_log = get_logger("pipeline")

Node = Callable[[TurnContext], dict[str, Any] | Awaitable[dict[str, Any]]]


def _event(
    node: str, *, entity_types: list[str] | None = None, metrics: dict[str, float] | None = None
) -> TraceEvent:
    return TraceEvent(node=node, entity_types=entity_types or [], metrics=metrics or {})


def _trace(state: TurnContext, *events: TraceEvent) -> list[TraceEvent]:
    return [*state.trace, *events]


def make_nodes(engine: Engine) -> dict[str, Node]:
    """Build the named node callables, each closed over ``engine``."""

    def ingest(state: TurnContext) -> dict[str, Any]:
        turn = engine.sessions.begin_turn(state.session_id, state.provider)
        return {"turn": turn, "trace": _trace(state, _event("ingest"))}

    def detect(state: TurnContext) -> dict[str, Any]:
        text = state.last_user_text()
        outputs = [d.detect(text, state) for d in engine.detectors]
        evidence = routing.fuse(outputs)
        entities = value_dependence.annotate(evidence.entities)
        evidence = evidence.model_copy(update={"entities": entities})
        return {
            "entities": entities,
            "evidence": evidence,
            "trace": _trace(
                state,
                _event(
                    "detect",
                    entity_types=evidence.entity_types,
                    metrics={"n_entities": float(len(entities)), "fired": float(evidence.fired)},
                ),
            ),
        }

    def route(state: TurnContext) -> dict[str, Any]:
        evidence = state.evidence or FusedEvidence()
        ideal = routing.route(evidence, engine.thresholds)
        lane = routing.downgrade_unavailable(ideal, engine.enabled_lanes)
        events = [
            _event("route", entity_types=[lane.value], metrics={"severity": evidence.severity})
        ]
        if lane != ideal:
            _log.info(
                "lane %s unavailable -> downgraded to %s (fail-closed)", ideal.value, lane.value
            )
            events.append(_event("lane_downgrade", entity_types=[ideal.value, lane.value]))
        return {"lane": lane, "trace": _trace(state, *events)}

    async def local_answer_node(state: TurnContext) -> dict[str, Any]:
        message = await local_answer.answer(state, engine.backend)
        return {
            "response": message,
            "outbound_messages": None,
            "trace": _trace(state, _event("local_answer")),
        }

    async def egress(state: TurnContext) -> dict[str, Any]:
        outbound = state.outbound_messages or state.raw_messages
        request = ProviderRequest(model=state.model or "sentinia", messages=outbound)
        response = await engine.provider.complete(request)
        message = Message(role="assistant", content=response.text)
        return {
            "outbound_messages": outbound,
            "response": message,
            "trace": _trace(
                state,
                _event("egress", metrics={"completion_tokens": float(response.completion_tokens)}),
            ),
        }

    def rehydrate(state: TurnContext) -> dict[str, Any]:
        text = state.response.content if state.response else ""
        # Scaffold: no decoy map yet (RAW/LOCAL). Vault populates this in Phase 3.
        new_text = rehydration.rehydrate(text, {})
        return {
            "response": Message(role="assistant", content=new_text),
            "trace": _trace(state, _event("rehydrate")),
        }

    def aggregate(state: TurnContext) -> dict[str, Any]:
        text = state.response.content if state.response else ""
        merged = aggregation.aggregate(state, text)
        return {
            "response": Message(role="assistant", content=merged),
            "trace": _trace(state, _event("aggregate")),
        }

    def ledger_commit(state: TurnContext) -> dict[str, Any]:
        # PHASE 2 of the two-phase ledger — reached only after a successful egress.
        ledger.commit(engine.store, state, engine.config.ledger)
        return {
            "trace": _trace(
                state, _event("ledger_commit", metrics={"bits_delta": state.bits_delta})
            )
        }

    def respond(state: TurnContext) -> dict[str, Any]:
        for event in state.trace:
            engine.event_bus.publish(event.model_dump())
        return {}

    # --- DECOY/ABSTRACT nodes: wired for graph fidelity, inactive in the scaffold ---
    # (runtime.enabled_lanes gates these off; the router downgrades to LOCAL.)
    def transform(state: TurnContext) -> dict[str, Any]:  # pragma: no cover
        new_ctx = vault.substitute(
            state, generators=[], store=engine.store, user_key=engine.user_key
        )
        return {
            "outbound_messages": new_ctx.outbound_messages,
            "trace": _trace(state, _event("transform")),
        }

    async def audit(state: TurnContext) -> dict[str, Any]:  # pragma: no cover
        verdict = await run_audit(
            state,
            probers=engine.probers,
            sweep=engine.sweep,
            probes_enabled=engine.config.audit.probes_enabled,
            sweep_enabled=engine.config.audit.sweep_enabled,
        )
        return {"audit": verdict, "trace": _trace(state, _event("audit"))}

    def ledger_gate(state: TurnContext) -> dict[str, Any]:  # pragma: no cover
        projected = ledger.project_bits(state, engine.config.ledger)
        return {
            "bits_delta": projected,
            "trace": _trace(state, _event("ledger_gate", metrics={"projected_bits": projected})),
        }

    def abstract(state: TurnContext) -> dict[str, Any]:  # pragma: no cover
        raise NotImplementedError("ABSTRACT lane is a Phase-6 stub (lane disabled).")

    return {
        "ingest": ingest,
        "detect": detect,
        "route": route,
        "local_answer": local_answer_node,
        "egress": egress,
        "rehydrate": rehydrate,
        "aggregate": aggregate,
        "ledger_commit": ledger_commit,
        "respond": respond,
        "transform": transform,
        "audit": audit,
        "ledger_gate": ledger_gate,
        "abstract": abstract,
    }


def select_lane(state: TurnContext) -> str:
    """Conditional-edge selector: the (already capability-gated) lane name."""
    return (state.lane or Lane.LOCAL).value

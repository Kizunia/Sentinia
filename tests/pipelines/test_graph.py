"""End-to-end graph paths per lane. RAW and LOCAL run; DECOY fails closed to LOCAL."""

from __future__ import annotations

from engine.models.turn import Lane, Message, TurnContext
from engine.pipelines.graph import run_turn


def _ctx(content: str, session: str) -> TurnContext:
    return TurnContext(
        session_id=session,
        provider="mock",
        model="gpt-4o-mini",
        raw_messages=[Message(role="user", content=content)],
    )


async def test_raw_lane_reaches_egress(graph):
    result = await run_turn(graph, _ctx("explain how B-trees work", "t-raw"))
    assert result.lane is Lane.RAW
    assert result.response is not None and result.response.content
    assert result.outbound_messages is not None  # RAW sends the raw messages
    nodes = [e.node for e in result.trace]
    assert "egress" in nodes and "ledger_commit" in nodes


async def test_local_lane_uses_the_backend(graph):
    result = await run_turn(graph, _ctx("password = hunter2000000000", "t-local"))
    assert result.lane is Lane.LOCAL
    assert result.response is not None
    assert "local-mock" in result.response.content
    assert result.outbound_messages is None  # nothing crosses the wire


async def test_pii_downgrades_to_local_fail_closed(graph):
    # DECOY is disabled in the default config -> the router downgrades to LOCAL.
    result = await run_turn(graph, _ctx("email me at bob@example.com", "t-pii"))
    assert result.lane is Lane.LOCAL
    assert "lane_downgrade" in [e.node for e in result.trace]


async def test_trace_carries_types_not_values(graph):
    result = await run_turn(graph, _ctx("email me at carol@example.com", "t-types"))
    blob = " ".join(f"{e.node}{e.entity_types}" for e in result.trace)
    assert "carol@example.com" not in blob  # invariant #4: types only, never values

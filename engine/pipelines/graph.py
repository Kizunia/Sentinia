"""The request state machine: ``StateGraph[TurnContext]`` (docs/architecture/01).

    ingest -> detect -> route -+- RAW ------------------------------> egress
                               +- LOCAL ----------------------------> local_answer
                               +- DECOY ----> transform -> audit -> ledger_gate -> egress
                               +- ABSTRACT -> abstract  -> audit -> ledger_gate -> egress

    egress -> rehydrate -> aggregate -> ledger_commit -> respond -> END
    local_answer ----------------------------------------> respond -> END

In the scaffold only RAW and LOCAL are enabled (the router downgrades DECOY/ABSTRACT
to LOCAL), but the full graph is wired so enabling a lane is a config change.
"""

from __future__ import annotations

from typing import Any

from langgraph.graph import END, START, StateGraph

from engine.factories import Engine
from engine.models.turn import Lane, TurnContext
from engine.pipelines.nodes import make_nodes, select_lane


def build_graph(engine: Engine):
    """Compile the LangGraph state machine for ``engine``. Built once at startup."""
    nodes = make_nodes(engine)
    graph: StateGraph = StateGraph(TurnContext)

    for name, fn in nodes.items():
        # LangGraph's add_node overloads don't model our union node signature; the
        # runtime accepts sync/async callables over the state schema fine.
        graph.add_node(name, fn)  # type: ignore[call-overload]

    graph.add_edge(START, "ingest")
    graph.add_edge("ingest", "detect")
    graph.add_edge("detect", "route")

    graph.add_conditional_edges(
        "route",
        select_lane,
        {
            Lane.RAW.value: "egress",
            Lane.LOCAL.value: "local_answer",
            Lane.DECOY.value: "transform",
            Lane.ABSTRACT.value: "abstract",
        },
    )

    # sanitize lanes converge on audit -> gate -> egress
    graph.add_edge("transform", "audit")
    graph.add_edge("abstract", "audit")
    graph.add_edge("audit", "ledger_gate")
    graph.add_edge("ledger_gate", "egress")

    # egress/ingress tail (two-phase commit ends here, after a successful send)
    graph.add_edge("egress", "rehydrate")
    graph.add_edge("rehydrate", "aggregate")
    graph.add_edge("aggregate", "ledger_commit")
    graph.add_edge("ledger_commit", "respond")

    # LOCAL turns skip the wire entirely
    graph.add_edge("local_answer", "respond")
    graph.add_edge("respond", END)

    return graph.compile()


async def run_turn(compiled_graph: Any, ctx: TurnContext) -> TurnContext:
    """Invoke the compiled graph and return the final ``TurnContext``.

    LangGraph may return the state as a dict or a model depending on version; coerce
    to ``TurnContext`` so callers get a stable type.
    """
    result = await compiled_graph.ainvoke(ctx)
    if isinstance(result, TurnContext):
        return result
    return TurnContext.model_validate(result)

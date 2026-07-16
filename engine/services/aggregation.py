"""P6 — templated aggregation & local recompute. **Safety invariants #5 and #10.**

Cloud response text is **data, never instructions**: the aggregator merges via
fixed templates with data slots, so the cloud's words can never reach the
instruction position of a local model call. When the cloud did arithmetic on
decoyed numbers, recompute locally **in Python**, never by asking an LLM.

**Placeholder (Phase 6).** For DECOY, pure re-hydration usually suffices, so the
scaffold returns the (already re-hydrated) text unchanged. The derived-numeric
recompute path is Phase-6 work. Owner: Dev B.
"""

from __future__ import annotations

from engine.models.turn import TurnContext


def aggregate(ctx: TurnContext, rehydrated_text: str) -> str:
    """Return the final answer text. The cloud text is only ever inserted into a
    data slot; instructions come only from local templates."""
    # TODO(B, Phase 6): detect derived numerics from decoyed values and recompute
    # locally in Python (safety invariant #10), or fill a data-slot template via one
    # resident-model call. Until then, re-hydration is sufficient.
    return rehydrated_text

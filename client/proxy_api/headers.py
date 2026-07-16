"""``X-Sentinia-*`` response headers — the layer's work, visible without a dashboard.

These make lane/bits/margin inspectable at ``curl`` level (docs/fastapi/00-proxy-api.md).
"""

from __future__ import annotations

from engine.config.constants import (
    HEADER_BITS_DELTA,
    HEADER_BITS_TOTAL,
    HEADER_LANE,
    HEADER_PROBE_MARGIN,
    HEADER_REWRITES,
)
from engine.models.turn import Lane, TurnContext


def build_headers(ctx: TurnContext, bits_total: float) -> dict[str, str]:
    rewrites = ctx.audit.rewrites_used if ctx.audit else 0
    margin = ctx.audit.max_margin if ctx.audit else 0.0
    return {
        HEADER_LANE: (ctx.lane or Lane.LOCAL).value,
        HEADER_BITS_DELTA: f"{ctx.bits_delta:.3f}",
        HEADER_BITS_TOTAL: f"{bits_total:.3f}",
        HEADER_PROBE_MARGIN: f"{margin:.3f}",
        HEADER_REWRITES: str(rewrites),
    }

"""Trace/event contract. Frozen — data only.

**A TraceEvent may never carry raw values** (safety invariant #4). There is no
field for values by construction — only entity *types* and metrics.
"""

from __future__ import annotations

import time

from pydantic import BaseModel, Field


class TraceEvent(BaseModel):
    """One pipeline-node observation — the dashboard feed and the paper's per-turn
    evidence. Entity TYPES only, never raw values."""

    node: str
    entity_types: list[str] = Field(default_factory=list)   # TYPES ONLY
    metrics: dict[str, float] = Field(default_factory=dict)
    ts: float = Field(default_factory=time.time)

"""Accounting-plane contracts (P5). Frozen — data only.

``bits(g) = -log2(prevalence / population)``. See docs/storage/02-ledger.md.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

DisclosureSource = Literal["raw-lane", "decoy-residual", "sweep-estimate"]


class DisclosureRecord(BaseModel):
    """A single committed disclosure. Inserted only after successful egress
    (two-phase commit, safety invariant #2)."""

    provider: str
    session_id: str
    turn: int
    attribute: str
    granularity: str                         # node in the hierarchy, e.g. "metro"
    bits: float
    source: DisclosureSource


class BudgetState(BaseModel):
    """The per-provider cumulative bit budget — the mosaic gate's state."""

    provider: str
    budget_bits: float
    bits_total: float = 0.0
    records: list[DisclosureRecord] = Field(default_factory=list)

    @property
    def remaining_bits(self) -> float:
        return self.budget_bits - self.bits_total

    @property
    def over_budget(self) -> bool:
        return self.bits_total > self.budget_bits

"""P5 — bits-of-identity ledger: projection, gate, two-phase commit. **Invariant #2.**

Two-phase, always: PROJECT bits -> gate -> send -> COMMIT only after successful
egress. A network failure must never record a phantom disclosure. See
docs/storage/02-ledger.md.

**Placeholder bit math.** ``bits(g) = -log2(prevalence/population)`` over attribute
hierarchies is Phase-5 work (Dev A); here projection returns 0.0 and commit records
a disclosure with placeholder bits so the two-phase *ordering* is real and testable
now. Owner: Dev A.
"""

from __future__ import annotations

from engine.config.loader import LedgerConfig
from engine.interfaces.store import BaseEncryptedStore
from engine.models.ledger import BudgetState, DisclosureRecord, DisclosureSource
from engine.models.turn import Lane, TurnContext

_TABLE = "disclosures"


def project_bits(ctx: TurnContext, config: LedgerConfig) -> float:
    """PHASE 1: what would this turn disclose? Computed pre-send; not yet committed.

    Placeholder: 0.0. TODO(A, Phase 5): sum marginal surprisal over disclosed
    attributes at their granularity, applying the correlation cap.
    """
    if not config.enabled:
        return 0.0
    # TODO(A, Phase 5): real bits math over configs/hierarchies.yaml.
    return 0.0


def read_budget(store: BaseEncryptedStore, provider: str, config: LedgerConfig) -> BudgetState:
    """Current per-provider budget state (decay applied lazily at read time)."""
    rows = store.query(_TABLE, provider=provider)
    records = [DisclosureRecord.model_validate(r) for r in rows]
    # TODO(A, Phase 5): apply exponential decay (half-life) before summing.
    total = sum(r.bits for r in records)
    return BudgetState(
        provider=provider,
        budget_bits=config.budget_bits_per_provider,
        bits_total=total,
        records=records,
    )


def would_exceed(
    store: BaseEncryptedStore, provider: str, projected: float, config: LedgerConfig
) -> bool:
    """Gate check: would committing ``projected`` bits cross the budget?"""
    if not config.enabled:
        return False
    budget = read_budget(store, provider, config)
    return (budget.bits_total + projected) > budget.budget_bits


def commit(store: BaseEncryptedStore, ctx: TurnContext, config: LedgerConfig) -> None:
    """PHASE 2: record the disclosure — **only call after a confirmed successful
    egress.** For LOCAL turns nothing crossed the wire, so nothing is recorded."""
    if not config.enabled or ctx.lane == Lane.LOCAL:
        return
    source: DisclosureSource = "raw-lane" if ctx.lane == Lane.RAW else "decoy-residual"
    record = DisclosureRecord(
        provider=ctx.provider,
        session_id=ctx.session_id,
        turn=ctx.turn,
        attribute="turn",  # TODO(A): per-attribute records
        granularity="turn",
        bits=ctx.bits_delta,
        source=source,
    )
    key = f"{ctx.provider}:{ctx.session_id}:{ctx.turn}"
    store.put(_TABLE, key, record.model_dump())

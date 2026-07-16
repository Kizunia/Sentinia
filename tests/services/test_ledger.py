"""Two-phase ledger ordering (safety invariant #2): commit only after egress; a
LOCAL turn (nothing sent) commits nothing; projection is side-effect free."""

from __future__ import annotations

from engine.config.loader import LedgerConfig
from engine.implementations.storage import MemoryStore
from engine.models.turn import Lane, Message, TurnContext
from engine.services import ledger


def _ctx(lane: Lane) -> TurnContext:
    return TurnContext(
        session_id="s",
        provider="mock",
        raw_messages=[Message(role="user", content="hi")],
        lane=lane,
        turn=1,
    )


def test_projection_does_not_write():
    store, cfg = MemoryStore(), LedgerConfig()
    ledger.project_bits(_ctx(Lane.RAW), cfg)  # PHASE 1 — must not commit
    assert ledger.read_budget(store, "mock", cfg).records == []


def test_local_turn_commits_nothing():
    store, cfg = MemoryStore(), LedgerConfig()
    ledger.commit(store, _ctx(Lane.LOCAL), cfg)
    assert ledger.read_budget(store, "mock", cfg).records == []


def test_raw_turn_commits_one_record():
    store, cfg = MemoryStore(), LedgerConfig()
    ledger.commit(store, _ctx(Lane.RAW), cfg)
    budget = ledger.read_budget(store, "mock", cfg)
    assert len(budget.records) == 1
    assert budget.records[0].source == "raw-lane"


def test_disabled_ledger_is_a_noop():
    store, cfg = MemoryStore(), LedgerConfig(enabled=False)
    ledger.commit(store, _ctx(Lane.RAW), cfg)
    assert ledger.read_budget(store, "mock", cfg).records == []

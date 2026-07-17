"""Golden-set routing accuracy gate (docs/engineering/05-testing.md).

Runs the **ideal** lane decision (detectors -> fuse -> value-dependence -> route),
not the capability-gated lane, so this measures routing quality independent of which
lanes are wired. If a change drops this accuracy, the change is wrong, not the gate.

This scaffold set is small (~15) and patterns-only; it grows to ~200 hand-labeled
queries (incl. Hinglish/code-mixed, hard negatives) as Detectors A/B land.
"""

from __future__ import annotations

import json
from pathlib import Path

from engine.implementations.detectors import PatternDetector
from engine.models.detectors import RoutingThresholds
from engine.models.turn import Lane, Message, TurnContext
from engine.services import routing, value_dependence

_ACCURACY_GATE = 0.90
_QUERIES = Path(__file__).parent / "queries.jsonl"
_detector = PatternDetector()
_thresholds = RoutingThresholds()


def _ideal_lane(text: str) -> Lane:
    ctx = TurnContext(
        session_id="golden", provider="mock", raw_messages=[Message(role="user", content=text)]
    )
    evidence = routing.fuse([_detector.detect(text, ctx)])
    annotated = value_dependence.annotate(evidence.entities)
    evidence = evidence.model_copy(update={"entities": annotated})
    return routing.route(evidence, _thresholds)


def _load() -> list[dict]:
    return [
        json.loads(line)
        for line in _QUERIES.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def test_golden_routing_accuracy_meets_gate():
    cases = _load()
    correct = sum(_ideal_lane(c["query"]).value == c["lane"] for c in cases)
    accuracy = correct / len(cases)
    misses = [
        (c["query"], c["lane"], _ideal_lane(c["query"]).value)
        for c in cases
        if _ideal_lane(c["query"]).value != c["lane"]
    ]
    assert (
        accuracy >= _ACCURACY_GATE
    ), f"routing accuracy {accuracy:.2%} < {_ACCURACY_GATE:.0%}; misses={misses}"

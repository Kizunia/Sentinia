"""Routing = the fail-closed safety core (safety invariant #1). These are mandatory
and must never be weakened (docs/engineering/05-testing.md)."""

from __future__ import annotations

from engine.models.detectors import DetectorOutput, RoutingThresholds
from engine.models.entities import DetectedEntity
from engine.models.turn import Lane
from engine.services import routing

T = RoutingThresholds()


def _entity(label: str, **kw) -> DetectedEntity:
    return DetectedEntity(span=(0, 4), label=label, value="x", confidence=1.0, **kw)


def test_no_detector_fires_is_raw():
    ev = routing.fuse([DetectorOutput(detector="patterns", fired=False)])
    assert routing.route(ev, T) is Lane.RAW


def test_detector_timeout_is_treated_as_fired():
    # ANY-FIRE fail-closed: a timeout must NOT route to RAW.
    ev = routing.fuse([DetectorOutput(detector="patterns", timed_out=True)])
    assert ev.fired
    assert routing.route(ev, T) is not Lane.RAW


def test_detector_error_is_treated_as_fired():
    ev = routing.fuse([DetectorOutput(detector="patterns", errored=True)])
    assert ev.fired


def test_credentials_always_local():
    ev = routing.fuse([DetectorOutput(detector="patterns", fired=True, credentials=True)])
    assert routing.route(ev, T) is Lane.LOCAL


def test_extreme_severity_is_local():
    ev = routing.fuse([DetectorOutput(detector="deberta", fired=True, severity=0.95)])
    assert routing.route(ev, T) is Lane.LOCAL


def test_plain_pii_entity_is_decoy():
    ev = routing.fuse(
        [DetectorOutput(detector="patterns", fired=True, entities=[_entity("email")])]
    )
    assert routing.route(ev, T) is Lane.DECOY


def test_value_dependent_not_generalizable_is_abstract_or_local():
    entity = _entity("dosage", value_dependent=True, generalizable=False)
    ev = routing.fuse([DetectorOutput(detector="gliner", fired=True, entities=[entity])])
    assert routing.route(ev, T) in (Lane.ABSTRACT, Lane.LOCAL)


def test_fuse_unions_evidence_and_max_severity():
    ev = routing.fuse(
        [
            DetectorOutput(detector="patterns", fired=True, entities=[_entity("email")]),
            DetectorOutput(detector="deberta", fired=True, severity=0.4, labels=["identity"]),
        ]
    )
    assert ev.fired and ev.severity == 0.4
    assert "email" in ev.entity_types and "identity" in ev.labels


def test_downgrade_unavailable_lane_fails_closed_to_local():
    enabled = {Lane.RAW, Lane.LOCAL}
    assert routing.downgrade_unavailable(Lane.DECOY, enabled) is Lane.LOCAL
    assert routing.downgrade_unavailable(Lane.ABSTRACT, enabled) is Lane.LOCAL
    assert routing.downgrade_unavailable(Lane.RAW, enabled) is Lane.RAW

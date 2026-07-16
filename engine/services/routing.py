"""P2 — fusion, ANY-FIRE fail-closed routing, lane logic. **Safety invariant #1.**

This is the **only** place lane decisions are made. Detectors return evidence;
``fuse`` unions it (treating any timeout/error as FIRED), and ``route`` maps it to a
lane. Because every input is a classifier/extractor output, there is no
instruction-following surface here — the router is injection-immune by construction.

Do not move fusion or lane logic into a detector implementation (docs/ml/01-router.md).
"""

from __future__ import annotations

from engine.models.detectors import DetectorOutput, FusedEvidence, RoutingThresholds
from engine.models.entities import DetectedEntity
from engine.models.turn import Lane


def fuse(outputs: list[DetectorOutput]) -> FusedEvidence:
    """Union all detector evidence. A timed-out/errored detector is treated as
    FIRED (fail-closed) and contributes no false negatives."""
    fired = False
    severity = 0.0
    credentials = False
    entities: list[DetectedEntity] = []
    labels: set[str] = set()

    for out in outputs:
        if out.fired or out.timed_out or out.errored:
            fired = True
        severity = max(severity, out.severity)
        credentials = credentials or out.credentials
        entities.extend(out.entities)
        labels.update(out.labels)

    return FusedEvidence(
        fired=fired,
        severity=severity,
        credentials=credentials,
        entities=entities,
        labels=sorted(labels),
    )


def route(evidence: FusedEvidence, thresholds: RoutingThresholds) -> Lane:
    """Map fused evidence to a lane. Mirrors docs/ml/01-router.md exactly.

    Credentials and extreme severity never leave the device. ANY-FIRE routes to a
    sanitize lane; value-dependent-and-not-generalizable entities cannot be decoyed
    (safety invariant #7), so they take ABSTRACT or LOCAL.
    """
    if evidence.credentials or evidence.severity > thresholds.t_hard:
        return Lane.LOCAL  # safety invariant #6: credentials never leave the device

    if not evidence.fired:
        return Lane.RAW

    if any(e.value_dependent and not e.generalizable for e in evidence.entities):
        return Lane.LOCAL if evidence.severity > thresholds.t_med else Lane.ABSTRACT

    return Lane.DECOY


def downgrade_unavailable(lane: Lane, enabled_lanes: set[Lane]) -> Lane:
    """Fail-closed capability gate: if the ideal lane's machinery is not available,
    degrade to LOCAL — never leak by falling through to a raw/echo send.

    This is how the scaffold runs with only RAW/LOCAL wired while keeping the
    routing decision itself pure and honest. As DECOY/ABSTRACT land, enable them in
    ``configs/sentinia.yaml`` (runtime.enabled_lanes) and this becomes a no-op.
    """
    return lane if lane in enabled_lanes else Lane.LOCAL

"""Decision-plane evidence contracts (P2). Frozen — data only.

Detectors emit :class:`DetectorOutput` (*evidence*). ``services/routing.py`` fuses
them into :class:`FusedEvidence` and applies the ANY-FIRE fail-closed rules — the
*only* place lane decisions are made (safety invariant #1). No decision logic
lives on these models.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from engine.models.entities import DetectedEntity


class DetectorOutput(BaseModel):
    """What a single detector reports about a piece of text.

    ``timed_out`` is first-class because a detector timeout must be treated as
    FIRED by the router (fail-closed), never silently dropped.
    """

    detector: str  # "patterns" | "deberta" | "gliner"
    fired: bool = False
    timed_out: bool = False  # -> treated as FIRED by routing
    errored: bool = False  # -> treated as FIRED by routing
    severity: float = Field(default=0.0, ge=0.0, le=1.0)
    labels: list[str] = Field(default_factory=list)  # sensitivity categories
    entities: list[DetectedEntity] = Field(default_factory=list)
    credentials: bool = False  # credential/API-key-like content seen
    metrics: dict[str, float] = Field(default_factory=dict)


class ClassifierOutput(BaseModel):
    """Detector A (DeBERTa) view — multi-label sensitivity + severity head."""

    labels: list[str] = Field(default_factory=list)
    severity: float = Field(default=0.0, ge=0.0, le=1.0)

    @property
    def any_label(self) -> bool:
        return len(self.labels) > 0


class PatternOutput(BaseModel):
    """Detector C (regex bank) view — deterministic PII/credential recognisers."""

    matches: list[DetectedEntity] = Field(default_factory=list)
    credentials: bool = False

    @property
    def any(self) -> bool:
        return bool(self.matches) or self.credentials


class FusedEvidence(BaseModel):
    """The union of all detector evidence for a turn — the input to ``route()``."""

    fired: bool = False
    severity: float = Field(default=0.0, ge=0.0, le=1.0)
    credentials: bool = False
    labels: list[str] = Field(default_factory=list)
    entities: list[DetectedEntity] = Field(default_factory=list)

    @property
    def entity_types(self) -> list[str]:
        """Entity TYPES only — safe to log / put on a TraceEvent."""
        return sorted({e.label for e in self.entities})


class RoutingThresholds(BaseModel):
    """Lane thresholds, loaded from ``configs/sentinia.yaml`` (router.*)."""

    t_hard: float = 0.90  # severity above this -> LOCAL
    t_med: float = 0.60  # value-dependent split: LOCAL vs ABSTRACT
    fail_closed_on_timeout: bool = True  # NEVER false (safety invariant #1)

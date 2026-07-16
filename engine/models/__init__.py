"""Data contracts (Pydantic v2). **FROZEN CONTRACT — data only, no logic.**

Every plane reads/writes these types, so changes are API changes: they require an
Issue, team review, and an ADR if structural. Adding an *optional* field with a
default is a minor change; removing/renaming a field is breaking.
See docs/engineering/02-frozen-contracts.md.
"""

from engine.models.audit import AuditVerdict, ProbeResult, SweepFinding
from engine.models.decoys import DecoyMapping, SurfaceForm
from engine.models.detectors import (
    ClassifierOutput,
    DetectorOutput,
    FusedEvidence,
    PatternOutput,
    RoutingThresholds,
)
from engine.models.entities import DetectedEntity, EntityConstraints
from engine.models.events import TraceEvent
from engine.models.ledger import BudgetState, DisclosureRecord
from engine.models.provider import ProviderChunk, ProviderRequest, ProviderResponse
from engine.models.turn import Lane, Message, TurnContext

__all__ = [
    "AuditVerdict",
    "BudgetState",
    "ClassifierOutput",
    "DecoyMapping",
    "DetectedEntity",
    "DetectorOutput",
    "DisclosureRecord",
    "EntityConstraints",
    "FusedEvidence",
    "Lane",
    "Message",
    "PatternOutput",
    "ProbeResult",
    "ProviderChunk",
    "ProviderRequest",
    "ProviderResponse",
    "RoutingThresholds",
    "SurfaceForm",
    "SweepFinding",
    "TraceEvent",
    "TurnContext",
]

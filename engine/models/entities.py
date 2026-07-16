"""Detected-entity contracts (P2/P3). Frozen — data only."""

from __future__ import annotations

from pydantic import BaseModel, Field


class EntityConstraints(BaseModel):
    """The properties a correct answer's reasoning depends on.

    These drive constraint-matched decoy generation (docs/storage/01-vault.md):
    a decoy must preserve the magnitude bucket / jurisdiction class / role so task
    semantics survive. Shape varies by entity type; common fields are named,
    everything else goes in ``extra``.
    """

    magnitude_bucket: str | None = None      # e.g. "10k-100k" for numbers
    jurisdiction_class: str | None = None    # e.g. "IN-metro-tier1" for locations
    role: str | None = None                  # salary | price | dosage | ...
    sector: str | None = None                # for orgs
    culture_pool: str | None = None          # for person names
    extra: dict[str, str] = Field(default_factory=dict)


class DetectedEntity(BaseModel):
    """A span flagged by a detector as potentially sensitive.

    Detectors emit *evidence*; they never decide the lane. ``value_dependent`` and
    ``generalizable`` are populated by the value-dependence service, biased
    conservative (uncertain -> value-dependent). See docs/ml/01-router.md.
    """

    span: tuple[int, int]
    label: str                               # detector label, e.g. gliner "city"
    value: str
    confidence: float = Field(ge=0.0, le=1.0)
    value_dependent: bool | None = None
    generalizable: bool | None = None
    constraints: EntityConstraints | None = None

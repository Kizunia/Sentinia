"""Assurance-plane contracts (P4). Frozen — data only.

See docs/ml/02-probes.md (the novel core). ``margin = p_true - 1/(k+1)``.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class ProbeResult(BaseModel):
    """Outcome of one MCQ logprob probe for one protected attribute."""

    attribute: str
    p_true: float = Field(ge=0.0, le=1.0)
    margin: float                            # p_true - 1/(k+1); distance above chance
    rank: int = Field(ge=1)                  # rank of the true value among candidates
    flagged: bool


class SweepFinding(BaseModel):
    """One attribute the open-ended sweep (or a red-team attacker) inferred."""

    attribute: str
    value_guess: str
    confidence: float = Field(ge=0.0, le=1.0)


class AuditVerdict(BaseModel):
    """The full pre-send audit result for a turn."""

    probes: list[ProbeResult] = Field(default_factory=list)
    sweep: list[SweepFinding] = Field(default_factory=list)
    rewrites_used: int = Field(default=0, ge=0)
    passed: bool = True

    @property
    def max_margin(self) -> float:
        """Max probe margin observed — the dashboard/header number."""
        return max((p.margin for p in self.probes), default=0.0)

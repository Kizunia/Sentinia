"""P2 — the decoy-vs-keep decision. **Safety invariant #7.**

Answers "does a correct answer depend on the *exact* value of entity e?" **Biased
conservative: uncertain -> value-dependent** (correctness beats decoy usage; decoy
pollution is a silent wrong answer, worse than a leak for medical/financial queries).

**Placeholder.** The real signal is a second head on the DeBERTa encoder
(docs/ml/01-router.md); here we apply a conservative label heuristic so the frozen
contract fields are populated and the router behaves safely.
"""

from __future__ import annotations

from engine.models.entities import DetectedEntity

# Labels whose exact value the answer (almost) always depends on -> never decoy.
_ALWAYS_VALUE_DEPENDENT = frozenset(
    {"dosage", "medication", "medical_condition", "legal", "jurisdiction", "date_of_birth"}
)


def annotate(entities: list[DetectedEntity]) -> list[DetectedEntity]:
    """Return copies of ``entities`` with value_dependent/generalizable filled in
    conservatively where a detector left them unset."""
    result: list[DetectedEntity] = []
    for entity in entities:
        value_dependent = entity.value_dependent
        generalizable = entity.generalizable
        if value_dependent is None:
            value_dependent = entity.label in _ALWAYS_VALUE_DEPENDENT
        if generalizable is None:
            # Locations/orgs generalize (city -> state); numerics/ids usually don't.
            generalizable = entity.label in {"city", "location", "gpe", "org", "employer"}
        result.append(
            entity.model_copy(
                update={"value_dependent": value_dependent, "generalizable": generalizable}
            )
        )
    return result

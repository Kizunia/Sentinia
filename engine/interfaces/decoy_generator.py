"""``BaseDecoyGenerator`` — per-entity-type surrogate generation (P3).

One implementation per broad type (person / location / org / numeric). Each
produces a format-preserving, constraint-matched decoy plus its surface forms, so
re-hydration is a dictionary lookup. See docs/storage/01-vault.md, ADR-0001.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from engine.models.decoys import DecoyMapping
from engine.models.entities import DetectedEntity, EntityConstraints


class BaseDecoyGenerator(ABC):
    #: entity labels this generator handles, e.g. {"city", "location"}.
    labels: frozenset[str] = frozenset()

    def handles(self, label: str) -> bool:
        return label in self.labels

    @abstractmethod
    def generate(
        self,
        entity: DetectedEntity,
        constraints: EntityConstraints,
        *,
        user_key: bytes,
    ) -> DecoyMapping:
        """Deterministic per (user, entity): the same real value maps to the same
        decoy every session, via ``HMAC(user_key, entity_id)`` — no extra state."""
        raise NotImplementedError

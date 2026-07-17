"""Person-name decoys. **Placeholder (Phase 3).**

The HMAC pick is real; culture-consistent pools, gender preservation, and surface
forms (possessives, transliterations) are Phase-3 work. See docs/storage/01-vault.md.
"""

from __future__ import annotations

from engine.implementations.decoys.pools import hmac_pick, load_pool
from engine.interfaces.decoy_generator import BaseDecoyGenerator
from engine.models.decoys import DecoyMapping
from engine.models.entities import DetectedEntity, EntityConstraints
from engine.utils.text import entity_id


class PersonDecoyGenerator(BaseDecoyGenerator):
    labels = frozenset({"person", "name"})

    def generate(
        self, entity: DetectedEntity, constraints: EntityConstraints, *, user_key: bytes
    ) -> DecoyMapping:
        eid = entity_id(entity.value, entity.label)
        pool = load_pool("person") or ("Rahul", "Priya", "Arjun", "Neha")
        decoy = hmac_pick(pool, user_key, eid)
        # TODO(B, Phase 3): reject real-value/collisions; precompute surface forms.
        return DecoyMapping(
            entity_id=eid, label=entity.label, real_value=entity.value, decoy_value=decoy
        )

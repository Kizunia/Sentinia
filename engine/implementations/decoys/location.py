"""Location decoys. **Placeholder (Phase 3).**

Must preserve ``{country, tier, cost-class, jurisdiction}`` so cost-of-living and
jurisdiction reasoning transfers (docs/storage/01-vault.md). The HMAC pick is real;
constraint-class matching and surface forms are Phase-3 work.
"""

from __future__ import annotations

from engine.implementations.decoys.pools import hmac_pick, load_pool
from engine.interfaces.decoy_generator import BaseDecoyGenerator
from engine.models.decoys import DecoyMapping
from engine.models.entities import DetectedEntity, EntityConstraints
from engine.utils.text import entity_id


class LocationDecoyGenerator(BaseDecoyGenerator):
    labels = frozenset({"city", "location", "gpe"})

    def generate(
        self, entity: DetectedEntity, constraints: EntityConstraints, *, user_key: bytes
    ) -> DecoyMapping:
        eid = entity_id(entity.value, entity.label)
        pool = load_pool("location") or ("Nagpur", "Indore", "Surat", "Bhopal")
        decoy = hmac_pick(pool, user_key, eid)
        # TODO(B, Phase 3): match jurisdiction class; reject implausible pairings.
        return DecoyMapping(
            entity_id=eid, label=entity.label, real_value=entity.value, decoy_value=decoy
        )

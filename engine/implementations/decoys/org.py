"""Organization decoys. **Placeholder (Phase 3).**

Preserve ``{sector, size-class}``. HMAC pick is real; the rest is Phase-3 work.
"""

from __future__ import annotations

from engine.implementations.decoys.pools import hmac_pick, load_pool
from engine.interfaces.decoy_generator import BaseDecoyGenerator
from engine.models.decoys import DecoyMapping
from engine.models.entities import DetectedEntity, EntityConstraints
from engine.utils.text import entity_id


class OrgDecoyGenerator(BaseDecoyGenerator):
    labels = frozenset({"org", "organization", "company", "employer"})

    def generate(
        self, entity: DetectedEntity, constraints: EntityConstraints, *, user_key: bytes
    ) -> DecoyMapping:
        eid = entity_id(entity.value, entity.label)
        pool = load_pool("org") or ("Zentech", "Nova Systems", "Kalpa Labs")
        decoy = hmac_pick(pool, user_key, eid)
        return DecoyMapping(
            entity_id=eid, label=entity.label, real_value=entity.value, decoy_value=decoy
        )

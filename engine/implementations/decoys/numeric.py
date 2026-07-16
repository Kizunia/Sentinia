"""Numeric decoys. **Placeholder (Phase 3).**

Scale by a session-stable factor within the same magnitude bucket so ratio
reasoning transfers, rounding to natural values. **Dosage-like numerics are always
value-dependent and must never be decoyed** (safety invariant #7) — that gate lives
in ``services/value_dependence.py``; this generator is only ever called for numerics
already cleared as decoyable.
"""

from __future__ import annotations

import re

from engine.implementations.decoys.pools import hmac_pick
from engine.interfaces.decoy_generator import BaseDecoyGenerator
from engine.models.decoys import DecoyMapping
from engine.models.entities import DetectedEntity, EntityConstraints
from engine.utils.text import entity_id

_NUM = re.compile(r"-?\d[\d,]*\.?\d*")
# Session-stable factors in [0.85, 1.2] (docs/storage/01-vault.md).
_FACTORS = ("0.88", "0.94", "1.07", "1.15")


class NumericDecoyGenerator(BaseDecoyGenerator):
    labels = frozenset({"salary", "amount", "price", "number", "money"})

    def generate(
        self, entity: DetectedEntity, constraints: EntityConstraints, *, user_key: bytes
    ) -> DecoyMapping:
        eid = entity_id(entity.value, entity.label)
        decoy_value = self._scale(entity.value, hmac_pick(_FACTORS, user_key, eid))
        # TODO(B, Phase 3): magnitude-bucket rounding to natural values.
        return DecoyMapping(
            entity_id=eid, label=entity.label, real_value=entity.value, decoy_value=decoy_value
        )

    @staticmethod
    def _scale(value: str, factor: str) -> str:
        match = _NUM.search(value)
        if not match:
            return value
        try:
            number = float(match.group(0).replace(",", ""))
        except ValueError:
            return value
        scaled = round(number * float(factor))
        return value[: match.start()] + str(scaled) + value[match.end() :]

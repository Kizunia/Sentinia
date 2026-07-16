"""Transformation-plane contracts (P3). Frozen — data only.

``real_value`` is an encrypted column at rest. See docs/storage/01-vault.md.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class SurfaceForm(BaseModel):
    """A morphological variant of an entity/decoy pair, precomputed at
    substitution time so re-hydration is an O(1) dictionary lookup, never runtime
    fuzzy matching (docs/fastapi/01-streaming.md)."""

    entity_id: str
    form: str                                # real surface form,  e.g. "Pune's"
    decoy_form: str                          # decoy surface form, e.g. "Nagpur's"


class DecoyMapping(BaseModel):
    """A real<->decoy mapping for one entity, deterministic per user+entity."""

    entity_id: str                           # sha256(normalized_value || label)
    label: str
    real_value: str                          # ENCRYPTED COLUMN at rest
    decoy_value: str
    constraints: dict[str, str] = Field(default_factory=dict)
    surface_forms: list[SurfaceForm] = Field(default_factory=list)

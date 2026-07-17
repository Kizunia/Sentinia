"""P3 — decoy vault: entity map, consistency, surface forms. **Placeholder (Phase 3).**

Replaces replaceable entities with format-preserving, constraint-matched decoys and
persists the real<->decoy mapping (encrypted at rest) so re-hydration is a
dictionary lookup. Owner: Dev B. See docs/storage/01-vault.md, ADR-0001.

DECOY is not enabled in the scaffold (``runtime.enabled_lanes``), so this is not on
the running path — the router downgrades DECOY to LOCAL. It raises rather than
silently passing text through, so enabling DECOY before implementing this fails
closed (a crash) instead of leaking un-decoyed text.
"""

from __future__ import annotations

from engine.interfaces.decoy_generator import BaseDecoyGenerator
from engine.interfaces.store import BaseEncryptedStore
from engine.models.turn import TurnContext


def substitute(
    ctx: TurnContext,
    *,
    generators: list[BaseDecoyGenerator],
    store: BaseEncryptedStore,
    user_key: bytes,
) -> TurnContext:
    """Replace decoyable entities in ``ctx`` with surrogates and record the mapping.

    Returns a new ``TurnContext`` with ``outbound_messages`` decoy-substituted.
    """
    # TODO(B, Phase 3): for each decoyable entity pick a generator, generate the
    # DecoyMapping (+ surface forms), persist to entity_map/surface_forms, and build
    # outbound_messages with substitutions. Value-dependent entities are kept as-is.
    raise NotImplementedError("vault.substitute is a Phase-3 stub (DECOY lane disabled).")

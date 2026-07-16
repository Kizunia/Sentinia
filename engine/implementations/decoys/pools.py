"""Decoy pool loading and the HMAC-deterministic pick.

    decoy = pool[HMAC(user_key, entity_id) mod |pool|]

Deterministic per (user, entity) -> the same real value maps to the same decoy
every session, with zero extra state to store or leak (docs/storage/00-encryption.md,
docs/storage/01-vault.md). The pick is real; pool *curation* and plausibility
rejection are Phase-3 work (scripts/build_pools.py).
"""

from __future__ import annotations

import hashlib
import hmac
from functools import lru_cache
from pathlib import Path

import yaml

_POOLS_DIR = Path("configs/pools")


@lru_cache(maxsize=64)
def load_pool(name: str, pools_dir: str | None = None) -> tuple[str, ...]:
    """Load ``configs/pools/<name>.yaml`` -> tuple of candidate values."""
    directory = Path(pools_dir) if pools_dir else _POOLS_DIR
    path = directory / f"{name}.yaml"
    if not path.exists():
        return ()
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return tuple(str(v) for v in data.get("values", []))


def hmac_pick(pool: tuple[str, ...], user_key: bytes, entity_id: str) -> str:
    """Deterministically select a decoy from ``pool`` for ``entity_id``."""
    if not pool:
        raise ValueError("cannot pick a decoy from an empty pool")
    digest = hmac.new(user_key, entity_id.encode("utf-8"), hashlib.sha256).digest()
    index = int.from_bytes(digest[:8], "big") % len(pool)
    return pool[index]

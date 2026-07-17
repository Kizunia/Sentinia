"""Text normalization, span arithmetic, entity hashing, token estimation.

Pure functions only. The entity id derivation is a frozen convention shared by the
vault and the ledger: ``entity_id = sha256(normalized_value || label)``
(docs/storage/01-vault.md, docs/storage/03-schema.md).
"""

from __future__ import annotations

import hashlib
import re

_WS = re.compile(r"\s+")


def normalize(value: str) -> str:
    """Casefold + collapse whitespace. The canonical form used for entity ids."""
    return _WS.sub(" ", value.strip()).casefold()


def entity_id(value: str, label: str) -> str:
    """``sha256(normalized_value || label)`` — deterministic, stable across sessions."""
    digest = hashlib.sha256()
    digest.update(normalize(value).encode("utf-8"))
    digest.update(b"\x00")
    digest.update(label.encode("utf-8"))
    return digest.hexdigest()


def spans_overlap(a: tuple[int, int], b: tuple[int, int]) -> bool:
    """True if two ``[start, end)`` spans intersect."""
    return a[0] < b[1] and b[0] < a[1]


def approx_token_count(text: str) -> int:
    """Rough token estimate (~4 chars/token). Good enough for budget math; a real
    tokenizer belongs behind the LLM backend."""
    return max(1, len(text) // 4)

"""In-memory store — the keyless default for the scaffold and for tests.

⚠️ **Not encrypted and not persistent.** It exists so the pipeline and unit tests
run without SQLCipher/keyring. The production store is ``sqlcipher_store.py``
(encrypted at rest, key from OS keyring). Never use this for real user data.
"""

from __future__ import annotations

import copy
from typing import Any

from engine.interfaces.store import BaseEncryptedStore


class MemoryStore(BaseEncryptedStore):
    def __init__(self) -> None:
        self._tables: dict[str, dict[str, dict[str, Any]]] = {}

    def get(self, table: str, key: str) -> dict[str, Any] | None:
        row = self._tables.get(table, {}).get(key)
        return copy.deepcopy(row) if row is not None else None

    def put(self, table: str, key: str, value: dict[str, Any]) -> None:
        self._tables.setdefault(table, {})[key] = copy.deepcopy(value)

    def query(self, table: str, **filters: Any) -> list[dict[str, Any]]:
        rows = self._tables.get(table, {}).values()
        matched = [r for r in rows if all(r.get(k) == v for k, v in filters.items())]
        return copy.deepcopy(matched)

    def close(self) -> None:
        self._tables.clear()

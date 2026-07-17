"""``BaseEncryptedStore`` — the encrypted persistence contract (vault + ledger + sessions).

A small row/KV surface over the tables in ``engine/storage/schema.sql``. The real
implementation is SQLCipher (encrypted at rest, key from OS keyring); the scaffold
default is an in-memory store. If the store or its key is unavailable, callers must
hard-fail (``VaultError``) — never fall back to plaintext. See docs/storage/.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class BaseEncryptedStore(ABC):
    @abstractmethod
    def get(self, table: str, key: str) -> dict[str, Any] | None:
        """Fetch one row by primary key, or ``None``."""
        raise NotImplementedError

    @abstractmethod
    def put(self, table: str, key: str, value: dict[str, Any]) -> None:
        """Insert or replace one row."""
        raise NotImplementedError

    @abstractmethod
    def query(self, table: str, **filters: Any) -> list[dict[str, Any]]:
        """Return rows matching equality ``filters`` (all rows if none)."""
        raise NotImplementedError

    def close(self) -> None:  # noqa: B027 - optional lifecycle hook, no-op by default
        """Release resources. Default no-op (in-memory stores need nothing)."""

"""SQLCipher-encrypted SQLite store. **Stub (Phase 3+).**

The production ``BaseEncryptedStore``: one encrypted DB for sessions, entity_map,
surface_forms, and disclosures (schema in ``engine/storage/schema.sql``), key from
the OS keyring. Import-safe: the SQLCipher driver is imported lazily.

Rules (docs/storage/00-encryption.md): **never** fall back to an unencrypted DB or
a default key — raise :class:`VaultError` instead.
"""

from __future__ import annotations

from typing import Any

from engine.exceptions.errors import VaultError
from engine.interfaces.store import BaseEncryptedStore


class SQLCipherStore(BaseEncryptedStore):
    def __init__(self, db_path: str, key: bytes) -> None:
        if not key:
            raise VaultError("refusing to open the vault without an encryption key")
        try:
            import sqlcipher3  # noqa: F401  (lazy; only when configured)
        except ImportError as exc:  # pragma: no cover - optional extra
            raise VaultError(
                "SQLCipher unavailable: install the 'storage' extra."
            ) from exc
        self.db_path = db_path
        # TODO(B, Phase 3): open connection, PRAGMA key, apply schema.sql/migrations.

    def get(self, table: str, key: str) -> dict[str, Any] | None:  # pragma: no cover
        raise NotImplementedError("SQLCipher store is a Phase-3 stub.")

    def put(self, table: str, key: str, value: dict[str, Any]) -> None:  # pragma: no cover
        raise NotImplementedError("SQLCipher store is a Phase-3 stub.")

    def query(self, table: str, **filters: Any) -> list[dict[str, Any]]:  # pragma: no cover
        raise NotImplementedError("SQLCipher store is a Phase-3 stub.")

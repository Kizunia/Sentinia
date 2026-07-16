"""P1 — session lifecycle and history.

Sessions are load-bearing for privacy (docs/fastapi/02-sessions.md): decoy
consistency, cross-session ledger accounting, and audit context all key off the
session. Logic lives here, not in ``client/proxy_api/``.
"""

from __future__ import annotations

import hashlib
from typing import Any

from engine.interfaces.store import BaseEncryptedStore
from engine.models.turn import Message

_TABLE = "sessions"


class SessionService:
    def __init__(self, store: BaseEncryptedStore) -> None:
        self._store = store

    @staticmethod
    def resolve_id(explicit: str | None, first_message: str) -> str:
        """Client-supplied ``user``/``session`` field, else a hash of the first
        message. The fallback is deliberately crude — better to split a session
        (over-count bits) than to merge two users (fail-closed thinking)."""
        if explicit:
            return explicit
        return "anon-" + hashlib.sha256(first_message.encode("utf-8")).hexdigest()[:16]

    def load(self, session_id: str, provider: str) -> dict[str, Any]:
        row = self._store.get(_TABLE, session_id)
        if row is None:
            row = {
                "session_id": session_id,
                "provider": provider,
                "turn_count": 0,
                "history": [],
            }
            self._store.put(_TABLE, session_id, row)
        return row

    def begin_turn(self, session_id: str, provider: str) -> int:
        """Increment and return the 1-based turn index for this session."""
        row = self.load(session_id, provider)
        row["turn_count"] = int(row.get("turn_count", 0)) + 1
        self._store.put(_TABLE, session_id, row)
        return row["turn_count"]

    def record(self, session_id: str, turn: list[Message], response: Message) -> None:
        row = self._store.get(_TABLE, session_id)
        if row is None:
            return
        history = row.setdefault("history", [])
        history.extend(m.model_dump() for m in turn)
        history.append(response.model_dump())
        self._store.put(_TABLE, session_id, row)

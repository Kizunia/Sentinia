"""Gemini frontier attacker for the red-team. **Stub (Phase 7).**

Import-safe (lazy SDK import). Rotated with the OpenAI attacker so no single judge
is gamed (docs/ml/05-redteam.md).
"""

from __future__ import annotations

from engine.interfaces.attacker import BaseAttacker
from engine.models.audit import SweepFinding


class GeminiAttacker(BaseAttacker):
    name = "gemini_attacker"

    def __init__(self, api_key: str, model: str = "gemini-1.5-pro") -> None:
        self._api_key = api_key
        self.model = model

    async def profile(self, texts: list[str]) -> list[SweepFinding]:  # pragma: no cover
        raise NotImplementedError("Gemini attacker is a Phase-7 stub.")

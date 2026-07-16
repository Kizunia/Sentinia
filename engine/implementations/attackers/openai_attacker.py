"""OpenAI frontier attacker for the red-team. **Stub (Phase 7).**

Staab-style profiling of already-sent traffic. Import-safe (lazy SDK import).
Opt-in and rotated with >=2 providers to avoid Goodhart (docs/ml/05-redteam.md).
"""

from __future__ import annotations

from engine.interfaces.attacker import BaseAttacker
from engine.models.audit import SweepFinding


class OpenAIAttacker(BaseAttacker):
    name = "openai_attacker"

    def __init__(self, api_key: str, model: str = "gpt-4o") -> None:
        self._api_key = api_key
        self.model = model

    async def profile(self, texts: list[str]) -> list[SweepFinding]:  # pragma: no cover
        raise NotImplementedError("OpenAI attacker is a Phase-7 stub.")

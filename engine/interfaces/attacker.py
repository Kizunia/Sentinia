"""``BaseAttacker`` — a frontier profiler used only by the offline red-team (P7).

Replays already-sent traffic against a rotating frontier model to measure realized
leakage. This and ``cloud_providers`` are the *only* modules that may call a
frontier API (safety invariant #9). See docs/ml/05-redteam.md.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from engine.models.audit import SweepFinding


class BaseAttacker(ABC):
    #: attacker id, e.g. "openai_attacker".
    name: str = "attacker"

    @abstractmethod
    async def profile(self, texts: list[str]) -> list[SweepFinding]:
        """Staab-style profiling: infer personal attributes from the texts alone."""
        raise NotImplementedError

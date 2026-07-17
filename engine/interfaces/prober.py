"""``BaseProber`` — the verification-asymmetry audit primitive (P4a).

The defender knows the ground truth, so leakage checking is *candidate ranking*,
not open-ended inference. Implementations: MCQ logprob probe (the novel core) and
the GBNF sweep. See docs/ml/02-probes.md and ADR-0004.

⚠️ The MCQ implementation is Om's research contribution — scaffold and test, but
do not rewrite the probe logic wholesale.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from engine.models.audit import ProbeResult


class BaseProber(ABC):
    @abstractmethod
    async def probe(
        self,
        text: str,
        attribute: str,
        candidates: list[str],
        *,
        true_value: str,
    ) -> ProbeResult:
        """Score how strongly ``text`` points at ``true_value`` among ``candidates``
        (the true value + same-class distractors) for one protected attribute."""
        raise NotImplementedError

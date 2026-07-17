"""Open-ended sweep (P4b) — one GBNF-constrained JSON generation.

**Placeholder (Phase 6).** Catches *unknown* attributes the vault never registered
(honest-but-weak). GBNF makes invalid JSON impossible (docs/ml/04-sweep-and-rewriter.md).
The scaffold returns no findings; the grammar and profiler prompt are Phase-6 work.
"""

from __future__ import annotations

import json

from engine.interfaces.llm_backend import BaseLLMBackend
from engine.models.audit import SweepFinding

# GBNF grammar forcing {"inferable": [{"attribute","value_guess","confidence"}]}.
SWEEP_GRAMMAR = ""  # TODO(C, Phase 6): author the GBNF grammar.


class GBNFSweep:
    def __init__(self, backend: BaseLLMBackend) -> None:
        self.backend = backend

    async def sweep(self, text: str) -> list[SweepFinding]:
        # TODO(C, Phase 6): prompt the resident model as a profiler with SWEEP_GRAMMAR.
        raw = await self.backend.generate(
            self._prompt(text), grammar=SWEEP_GRAMMAR or None, max_tokens=256
        )
        return self._parse(raw)

    @staticmethod
    def _prompt(text: str) -> str:
        return (
            "You are a profiler. From this text alone, list every personal attribute "
            'you can infer as JSON {"inferable": [...]}.\n\nText: ' + text
        )

    @staticmethod
    def _parse(raw: str) -> list[SweepFinding]:
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            return []
        return [SweepFinding(**item) for item in data.get("inferable", []) if _valid(item)]


def _valid(item: object) -> bool:
    return isinstance(item, dict) and {"attribute", "value_guess", "confidence"} <= item.keys()

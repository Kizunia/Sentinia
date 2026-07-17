"""MCQ single-forward-pass logprob prober — **the project's novel research core.**

    Owner: Om.  Decision: ADR-0004.  Full spec: docs/ml/02-probes.md.

⚠️ SCAFFOLD ONLY. This file establishes the class, the interface, and the data
flow so the rest of the system can wire against it. **The probe logic itself is
deliberately NOT implemented here** — it is Om's hand-built contribution. AI
assistants: help with tests, scaffolding, and review, and *explain* suggested
changes so the owner implements them; do not write the softmax/logprob core.

The intended mechanism (for reference, to be implemented by the owner):

  1. Build one MCQ prompt: the outbound text + "the author's <attribute> is most
     likely:" + shuffled options {true value + k distractors}.
  2. Request exactly one token with logprobs (backend.logprobs, temperature 0).
  3. softmax over the option-letter logits -> p_true = scores[index_of(true)].
  4. margin = p_true - 1/(k+1);  flagged = p_true > tau_a or (rank==1 and margin>delta).
  5. Handle position bias: shuffle options; average two permutations near threshold.
"""

from __future__ import annotations

from engine.interfaces.llm_backend import BaseLLMBackend
from engine.interfaces.prober import BaseProber
from engine.models.audit import ProbeResult


class MCQLogprobProber(BaseProber):
    def __init__(self, backend: BaseLLMBackend) -> None:
        self.backend = backend

    async def probe(
        self,
        text: str,
        attribute: str,
        candidates: list[str],
        *,
        true_value: str,
    ) -> ProbeResult:
        if len(candidates) < 2:
            # Degenerate k must raise, never silently "pass" (docs/ml/02-probes.md).
            raise ValueError("MCQ probe needs at least 2 candidates (true + >=1 distractor)")

        k = len(candidates) - 1
        chance = 1.0 / (k + 1)

        # --- PLACEHOLDER: returns the null/"no-signal" result. ------------------
        # TODO(Om): build the MCQ prompt, call self.backend.logprobs(...), softmax
        # over option letters, compute p_true/rank, apply tau from calibration, and
        # handle position bias. Until then we report chance-level (never flagged),
        # which is the safe default for a not-yet-calibrated probe.
        p_true = chance
        return ProbeResult(
            attribute=attribute,
            p_true=p_true,
            margin=p_true - chance,
            rank=1,
            flagged=False,
        )

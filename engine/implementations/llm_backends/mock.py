"""Mock local model backend — the keyless default that makes the LOCAL lane run.

Deterministic and offline: no llama-server, no GPU. Good enough to prove the
pipeline end-to-end and to unit-test services that depend on ``BaseLLMBackend``.
Real inference lives in ``llamacpp_server.py``.
"""

from __future__ import annotations

import math

from engine.interfaces.llm_backend import BaseLLMBackend


class MockLLMBackend(BaseLLMBackend):
    """Canned logprobs + canned generations."""

    name = "mock"

    async def logprobs(self, prompt: str, top_k: int = 10) -> dict[str, float]:
        # Near-uniform over MCQ option letters — a probe against this backend sees
        # "no signal" (p_true ~= 1/(k+1)), which is the correct placeholder default.
        letters = "ABCDE"[: max(2, min(5, top_k))]
        uniform = math.log(1.0 / len(letters))
        return dict.fromkeys(letters, uniform)

    async def generate(self, prompt: str, grammar: str | None = None, max_tokens: int = 256) -> str:
        if grammar is not None:
            # The sweep expects valid JSON; return an empty finding set.
            return '{"inferable": []}'
        return (
            "[local-mock] This is a placeholder answer from the resident local model. "
            "Swap in the llama.cpp backend (configs/sentinia.yaml: models.llm_backend: "
            "llamacpp) for real Qwen2.5-3B output."
        )

    async def health(self) -> bool:
        return True

"""``BaseLLMBackend`` — the resident local model host (llama.cpp today).

Two operations only: single-token logprobs (probes — no generation) and
grammar-constrained generation (sweep / rewrite / local answers). Swappable to
Ollama/vLLM later without touching ``services/``. See docs/ml/00-local-model-host.md.
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class BaseLLMBackend(ABC):
    #: backend id, e.g. "mock" | "llamacpp".
    name: str = "backend"

    @abstractmethod
    async def logprobs(self, prompt: str, top_k: int = 10) -> dict[str, float]:
        """Top-``k`` next-token logprobs for a single forward pass — the entire
        mechanism behind the MCQ probes."""
        raise NotImplementedError

    @abstractmethod
    async def generate(self, prompt: str, grammar: str | None = None, max_tokens: int = 256) -> str:
        """Generate text, optionally constrained by a GBNF grammar (valid JSON for
        the sweep)."""
        raise NotImplementedError

    async def health(self) -> bool:
        """True if the model host is reachable. Checked at startup; if False the
        LOCAL lane is unavailable and we fail loudly rather than degrade."""
        return True

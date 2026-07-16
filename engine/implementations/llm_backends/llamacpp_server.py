"""llama.cpp ``llama-server`` backend (Qwen2.5-3B-Instruct Q4_K_M), resident.

**Placeholder / stub (Phase 4).** Talks to a localhost ``llama-server`` over HTTP:
``POST /completion`` with ``logprobs`` for probes, and ``grammar`` (GBNF) for the
sweep (docs/ml/00-local-model-host.md). Import-safe: ``httpx`` is imported lazily,
so this module imports fine without it; the scaffold default backend is the mock.
"""

from __future__ import annotations

from engine.exceptions.errors import BackendError
from engine.interfaces.llm_backend import BaseLLMBackend


class LlamaCppBackend(BaseLLMBackend):
    """Implements ``BaseLLMBackend`` against a resident llama-server."""

    name = "llamacpp"

    def __init__(self, base_url: str = "http://127.0.0.1:8080") -> None:
        self.base_url = base_url.rstrip("/")

    def _client(self):  # pragma: no cover - requires httpx + running server
        try:
            import httpx
        except ImportError as exc:
            raise BackendError(
                "llama.cpp backend unavailable: install httpx (providers/ml extra)."
            ) from exc
        return httpx.AsyncClient(base_url=self.base_url, timeout=30.0)

    async def logprobs(self, prompt: str, top_k: int = 10) -> dict[str, float]:  # pragma: no cover
        # TODO(Om, Phase 4): POST /completion {n_predict:1, logprobs:top_k, temperature:0}
        #   and parse the single-token top-k logprobs. See docs/ml/02-probes.md.
        raise NotImplementedError("llama.cpp logprobs is a Phase-4 stub.")

    async def generate(  # pragma: no cover
        self, prompt: str, grammar: str | None = None, max_tokens: int = 256
    ) -> str:
        # TODO(Om, Phase 4/6): POST /completion {prompt, grammar, n_predict:max_tokens}.
        raise NotImplementedError("llama.cpp generate is a Phase-4/6 stub.")

    async def health(self) -> bool:  # pragma: no cover
        try:
            async with self._client() as client:
                resp = await client.get("/health")
                return resp.status_code == 200
        except Exception:
            return False

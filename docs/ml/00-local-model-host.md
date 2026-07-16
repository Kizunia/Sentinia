# Local Model Host

> *Living document — continuously updated. Last updated: 2026-07*
>
> Runtime foundation for P4 (probes, sweep, rewriter) and the `LOCAL` lane.

---

## What it is

A separate OS process running `llama-server` (llama.cpp), hosting
**Qwen2.5-3B-Instruct Q4_K_M** with continuous batching, bound to **localhost
only**.

The engine talks to it through `BaseLLMBackend` →
`implementations/llm_backends/llamacpp_server.py`. **No `llama_cpp` import exists
anywhere else** ([safety invariant #8](../engineering/03-safety-invariants.md)).

---

## Why these choices

| Choice | Reason |
|---|---|
| **llama.cpp server** (not in-process) | process isolation; models stay warm across core restarts; continuous batching gives us cheap probe batching |
| **Qwen2.5-3B-Instruct** | best instruction-following in the ≤3B class that fits alongside GLiNER |
| **Q4_K_M** | ~2.1 GB — the largest quantization that leaves headroom on a 6 GB 3050 |
| **Resident, never swapped** | v1 swapped models per request → 15–60 s/turn. See [ADR-0002](../architecture/adr/0002-classifiers-not-llms.md) |

### Concepts you need

- **Quantization** — compressing weights to ~4 bits. Q4_K_M ≈ 2.1 GB for a 3B model.
- **KV cache** — cached attention keys/values for generated tokens. At 4k context,
  q8 cache ≈ 0.4 GB. It grows with context — **cap context, or the budget breaks**.
- **GGUF** — llama.cpp's model file format.
- **Continuous batching** — the server interleaves concurrent requests. This is
  what lets all probe attributes go out as one batch.

---

## VRAM budget (RTX 3050 6 GB)

| Component | VRAM |
|---|---|
| Qwen2.5-3B-Instruct Q4_K_M | ~2.1 GB |
| KV cache (4k ctx, q8) | ~0.4 GB |
| GLiNER-medium | ~0.5 GB |
| CUDA/driver | ~0.6 GB |
| **Total** | **~3.6 GB** (headroom ~2.4 GB) |

DeBERTa runs on **CPU** (ONNX int8) *by design* — it protects this headroom and
removes any temptation to swap.

---

## The two APIs the engine uses

### 1. Logprobs (probes — no generation)

```
POST /completion
{ "prompt": "...", "n_predict": 1, "logprobs": 10, "temperature": 0 }
```

Returns the top-k token logprobs for the **single** next token. This is the
entire mechanism behind [`02-probes.md`](02-probes.md).

> **This is the cheapest possible model interaction.** One forward pass, one
> token, no decoding loop.

### 2. Constrained generation (sweep)

```
POST /completion
{ "prompt": "...", "grammar": "<GBNF>", "n_predict": 256 }
```

GBNF grammar forces syntactically valid JSON — no parse failures, no retries.
See [`04-sweep-and-rewriter.md`](04-sweep-and-rewriter.md).

---

## Interface

```python
class BaseLLMBackend(ABC):
    @abstractmethod
    async def logprobs(self, prompt: str, top_k: int = 10) -> dict[str, float]: ...

    @abstractmethod
    async def generate(self, prompt: str, grammar: str | None = None,
                       max_tokens: int = 256) -> str: ...
```

Swappable to Ollama/vLLM later without touching `services/`.

---

## Deployment

`docker/compose.yml` brings up `llama-server` + `sentinia-core` together — this is
what makes the demo reproducible on someone else's machine.

**Health check on startup:** if the model host is unreachable, the `LOCAL` lane is
unavailable → hard fail with a clear error. Never silently degrade.

---

## Related pages

- [Probes](02-probes.md)
- [Latency budget](../architecture/03-latency-budget.md)
- [ADR-0002](../architecture/adr/0002-classifiers-not-llms.md)

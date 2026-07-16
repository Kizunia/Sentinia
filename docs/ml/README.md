# ML Layer — Index

> *Living directory — continuously updated. Last updated: 2026-07*

Everything about the models: the local host, the router, the probes (the novel
core), the sweep/rewriter, and the red-team loop.

| Page | Plane | Contains |
|---|---|---|
| [`00-local-model-host.md`](00-local-model-host.md) | runtime | llama.cpp, quantization, VRAM, logprob API |
| [`01-router.md`](01-router.md) | P2 | DeBERTa + GLiNER + patterns, training data, ONNX |
| [`02-probes.md`](02-probes.md) | P4 | ★ **the novel core** — MCQ logprob probes |
| [`03-calibration.md`](03-calibration.md) | P4 | distractors, τ thresholds — *where the paper lives or dies* |
| [`04-sweep-and-rewriter.md`](04-sweep-and-rewriter.md) | P4 | GBNF-constrained sweep, capped rewriter |
| [`05-redteam.md`](05-redteam.md) | P7 | offline frontier replay, recalibration, anti-Goodhart |

---

## Model inventory

| Model | Role | Where it runs | VRAM |
|---|---|---|---|
| Qwen2.5-3B-Instruct Q4_K_M | probes, sweep, rewriter, local answers | llama.cpp server, GPU | ~2.1 GB (+0.4 KV) |
| DeBERTa-v3-small (fine-tuned) | sensitivity classifier + value-dependence head | ONNX int8, **CPU** | 0 (CPU) |
| GLiNER-medium-v2.1 | zero-shot entity extraction | GPU | ~0.5 GB |
| Frontier models (rotating) | red-team attacker only | cloud, async | — |

**Two rules that shape everything here:**

1. **No model swapping, ever.** All resident (~3.6 GB of 6 GB). [ADR-0002](../architecture/adr/0002-classifiers-not-llms.md)
2. **Classification/logprobs over generation, wherever possible.** Only the sweep
   and rewriter generate.

---

## Ownership

`02-probes.md`, `03-calibration.md`, `05-redteam.md` describe **Om's hand-built
research core**. AI assistants: scaffold, test, and review — **explain suggested
changes rather than rewriting the probe logic wholesale.**

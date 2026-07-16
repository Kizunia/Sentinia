# Latency & Complexity Budget

> *Living document — continuously updated. Last updated: 2026-07*
>
> **These are targets, and regressions against them are bugs.** The `@timed`
> decorator in `shared/timing.py` feeds real measurements to the dashboard.

---

## p50 budget — sanitize (`DECOY`) lane

| Stage | Target | Notes |
|---|---|---|
| Detect (A ∥ B ∥ C) | **80 ms** | DeBERTa ≤50 ms on CPU; runs parallel with GLiNER + regex |
| Decoy substitution | **50 ms** | dictionary + HMAC pick |
| Probes (batched) | **0.3–0.8 s** | one forward pass per attribute, batched |
| Sweep | **~1.5 s** | one GBNF-constrained generation |
| Rewrite | **~3 s** | **only if flagged**; max 2 |
| Ledger | **10 ms** | SQLite + arithmetic |
| Cloud RTT | 1–3 s | not ours |
| Re-hydration | **≈0** | one-token overlap buffer |

**Totals:**

| Case | Overhead |
|---|---|
| `RAW` lane | **≤ 0.2 s** |
| `DECOY`, unflagged | **~3.5 s** + cloud |
| `DECOY`, one rewrite | **~7 s** + cloud |
| Worst case | ≤ 3 generative calls, hard-capped |

---

## Complexity per turn

| Resource | Complexity |
|---|---|
| Generative calls | **O(1)** — hard-capped at 3 |
| Logprob calls | **O(a · k)** — a = tracked attributes, k = distractors; batched into ~1 pass |
| Ledger updates | **O(a)** |
| Re-hydration | **O(n)** in response length (Aho-Corasick) |
| Detector pass | **O(n)** in prompt length |

---

## Why the budget holds — the two rules

1. **No model swapping, ever.** All models are resident (~3.6 GB of 6 GB). The v1
   design swapped models per request and cost 15–60 s/turn. See
   [ADR-0002](adr/0002-classifiers-not-llms.md).
2. **Classification, not generation, wherever possible.** The router and probes
   are non-generative. Only the sweep and rewriter generate.

---

## VRAM budget (RTX 3050 6 GB)

| Component | VRAM |
|---|---|
| Qwen2.5-3B-Instruct Q4_K_M | ~2.1 GB |
| KV cache (4k ctx, q8) | ~0.4 GB |
| GLiNER-medium | ~0.5 GB |
| CUDA/driver | ~0.6 GB |
| **Total** | **~3.6 GB** (headroom ~2.4 GB) |

DeBERTa runs on **CPU** by design — protects the headroom.

---

## Related pages

- [High-level architecture](00-high-level.md)
- [Local model host](../ml/00-local-model-host.md)

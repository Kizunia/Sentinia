# Problem Statement

> *Living document — continuously updated. Last updated: 2026-07*

---

## The tension

To do complex reasoning you need **powerful cloud models**. Local/on-device
models are not capable enough for the hardest tasks. But sending data to the
cloud creates privacy exposure: financial details, health information, identity
data, workplace context — all of it lands in a third party's logs.

**The goal:** let users benefit from cloud-model capability without exposing
their raw sensitive data to the cloud provider.

## Why the obvious solutions fail

### "Just redact the PII"

This is the industry default (Presidio-style NER + regex). It fails for a
documented reason: **PII ≠ privacy**.

Staab et al. (ICLR 2024, *Beyond Memorization*) showed LLMs infer personal
attributes — location, income, sex — from ordinary Reddit text at up to ~85%
top-1 / ~95% top-3 accuracy, at ~100× lower cost and ~240× less time than human
profilers. Critically: **text anonymization and model alignment are currently
ineffective defenses**. After commercial anonymizers removed direct identifiers,
LLMs still inferred private details from context more than half the time.

Scrubbing `Om, VIT Pune, +91-...` is not privacy. Writing style, idioms, context
clues and implicit signals leak attributes. **Any system whose threat model is
only explicit PII is already broken.**

### "Just add differential privacy noise"

InferDPT (IEEE TDSC 2025) perturbs token embeddings with a formal DP guarantee,
then extracts coherent text locally. It is the only text-level approach with a
*formal* guarantee. But a follow-up paper **proves a no-free-lunch trade-off**
between privacy leakage and utility loss: a strong privacy budget destroys
meaning. Token-level replacement also ignores semantics and context, and has no
strategy for consistency across multi-turn sessions.

### "Just use cryptography"

The gold-standard threat model — the provider computes on data it mathematically
cannot read. The numbers kill it:

| System | Model | Cost |
|---|---|---|
| PUMA (MPC) | LLaMA-7B | **~200 s/token**, 1.79 GB comms |
| BumbleBee | LLaMA-7B | ~832 s |
| Cachemir (FHE, 2026) | Llama-3-8B | ~100 s/token on GPU |
| BERT-base under SMPC | — | 71 s/sample vs <1 s plaintext |

Structural bottleneck: non-linear ops (GELU, Softmax, LayerNorm) are mismatched
with MPC/HE, and autoregressive decoding multiplies the cost per token. **Cite as
related work; do not build.**

### "Just use TEEs / confidential computing"

Performance is genuinely solved (H100 CC mode: <~7% throughput loss). But:

- You **shift** trust rather than eliminate it (chip vendor, attestation chain, provider deployment).
- Side channels remain open (predictable autoregressive memory-access patterns; a Feb 2026 attack undermined partial TEE shielding via a crypto design flaw).
- **It requires provider cooperation.** A user-side layer cannot impose it unilaterally.

## The gap Sentinia targets

| Requirement | Redaction | DP | Crypto | TEE | **Sentinia** |
|---|---|---|---|---|---|
| Client-side, unilateral | ✓ | ✓ | ~ | ✗ | **✓** |
| Interactive latency | ✓ | ✓ | ✗ | ✓ | **✓** |
| Stops inferential leakage | ✗ | ~ | ✓ | ✓ | **✓** |
| Multi-turn / mosaic defense | ✗ | ✗ | ✓ | ✓ | **✓** |
| Preserves utility | ~ | ✗ | ✓ | ✓ | **~** |
| Formal guarantee | ✗ | ✓ | ✓ | ~ | **✗ (empirical)** |

Sentinia deliberately trades **formality** for **deployability + utility** —
the no-free-lunch result says there is no third option.

## Cross-cutting failure modes we designed against

1. **PII ≠ privacy** — every redaction system dies to inferential attacks.
2. **Guarantee vs. utility is bimodal** — DP has proofs but wrecks utility;
   LLM-rewriting (PAPILLON) keeps utility but has no metric, just judge scores.
   Nothing offered a *measurable, per-query* leakage number.
3. **Everything is single-turn** — small disclosures across 10 turns aggregate
   into full profiles (the mosaic effect).
4. **Binary routing** — systems sanitize everything or nothing; no
   sensitivity-adaptive routing.
5. **Crypto is unusable; TEEs need provider buy-in** — the only deployable
   *user-side* layer today is redaction/DP/hybrid-delegation.

---

## Related pages

- [Solution](02-solution.md)
- [Threat model](../research/00-threat-model.md)
- [Related work](../research/01-related-work.md)
- [Limitations](04-limitations.md)

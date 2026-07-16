# Related Work

> *Living document — continuously updated. Last updated: 2026-07*
>
> ⚠️ **Re-run a novelty check before every submission.** This field moves in ~90-day
> cycles; two of the papers below appeared *during* this project.

---

## The five families

**A.** Sanitization/redaction · **B.** DP text perturbation · **C.** Hybrid
local/cloud delegation · **D.** Trusted hardware (TEEs) · **E.** Cryptographic
inference (MPC/HE)

Sentinia lives in **family C**, with mechanisms borrowed from A.

---

## 📄 Staab et al. — *Beyond Memorization* (ICLR 2024)

**The attack paper that breaks everyone. Cite it first.**

Using real Reddit profiles, LLMs inferred personal attributes at up to **85%
top-1 / 95.8% top-3**, at ~100× lower cost and ~240× less time than human
profilers. **Text anonymization and model alignment are currently ineffective
defenses** — after commercial anonymizers removed direct identifiers, LLMs still
inferred private details from context more than half the time.

**Implication:** any system whose threat model is only explicit PII is **already
broken**.

**Follow-up — *LLMs are Advanced Anonymizers* (ICLR 2025):** an adversarial
framework where an LLM iteratively anonymizes text against a competing attacker
LLM, outperforming industry anonymizers on both privacy and utility.
**→ This is the seed of our auditor**, turned into a runtime egress filter.

---

## 📄 PAPILLON (NAACL 2025) — closest prior work

"Privacy-Conscious Delegation": chain API-based and local models. A local model
rewrites the query into a privacy-preserving prompt; the cloud answers; a local
aggregator merges. Best pipeline: **85.5% response quality, 7.5% leakage** on
**PUPA** (real PII-bearing user queries).

**Cons:** leakage is non-zero; LLM-based redaction **over-redacts**; the pipeline
sometimes **injects extraneous information contradicting the original query**; a
large quality gap to frontier LLMs remains; **no formal metric** — privacy is
judged by an LLM; **single-turn only**.

**Sentinia's delta:** quantified per-turn metric, multi-turn accounting, adaptive
routing, decoys instead of rewriting-to-vagueness.

---

## 📄 InferDPT + RANTEXT (IEEE TDSC 2025)

Perturbation module applies DP to generate a perturbed prompt for the black-box
LLM; an extraction module uses a local model to recover coherent text. **The only
text-level approach with a formal DP guarantee.**

**Cons:** a follow-up **proves a no-free-lunch trade-off** between privacy leakage
and utility loss — strong ε destroys meaning. Token-level replacement ignores
semantics and context (DYNTEXT, ACL 2025 partially fixes this). Precision suffers
from privacy-induced generalization. **No strategy for obfuscation consistency
across multi-turn sessions.**

**Sentinia's delta:** we take the other side of the trade — audit-and-rewrite
instead of noise; empirical metric instead of ε.

---

## 📄 CAMP (2026) — ⚠️ CONCURRENT WORK

Formalizes **Cumulative PII Exposure** as a session-level risk metric: gradual
accumulation of individually innocuous PII fragments across turns creates
re-identifiable profiles that **stateless masking cannot detect**. Intervenes via
retroactive pseudonymization of conversation history with **consistent synthetic
substitutes**, plus a de-masking layer restoring real identities in the response.

**This is a co-occurrence-graph version of our ledger + our decoy vault + our
re-hydration**, published months ago.

> ❌ **We may NOT claim "first multi-turn leakage budgeting."**
> ✅ We claim a **surprisal-calibrated, interpretable bits** formulation, and we
> **compare against CAMP's CPE score**.

---

## 📄 OCELOT (2026) — ⚠️ CONCURRENT WORK

Defines the **privacy-mediation problem** for LLM agents with **inference-leakage
budgets**, built on the observation that leakage is cumulative: individual releases
carry no explicit identifier, yet several weak releases let a sink (or colluding
sinks) infer a protected secret — **per-release filters cannot detect this**.

---

## 📄 Presidio — the industry baseline

Rule- and NER-based detection replaces sensitive spans with placeholders. Fast,
deterministic, deployable today.

**Cons:** struggles with implicit disclosures; per Staab, does **nothing** about
inferential leakage; placeholders break tasks that need entity semantics.

---

## 📄 TEEs / Confidential Computing (NVIDIA H100 CC, Intel TDX, Apple PCC)

Performance is genuinely solved: H100 TEE mode → **<~7% end-to-end throughput
loss**; CPU TEEs → <10% throughput, <20% latency overhead for Llama2 7B–70B.

**Cons:** you **shift** trust (chip vendor, attestation chain, provider
deployment). Side channels persist: autoregressive generation produces predictable
memory-access patterns observable by co-tenants; a **Feb 2026 attack undermined
partial TEE shielding via a crypto design flaw**; LLM-specific side-channel
analysis (attention patterns, KV-cache access) is open. **Requires provider
cooperation** → fails our deployability constraint.

---

## 📄 MPC / FHE — PUMA, BOLT, BumbleBee, SIGMA, Cachemir

The gold-standard threat model. **The numbers kill it:**

| System | Model | Cost |
|---|---|---|
| PUMA | LLaMA-7B | **~200 s/token**, 1.794 GB comms |
| BumbleBee | LLaMA-7B | ~832 s |
| PUMA / Ditto | GPT2-base | ~15–20 s/token |
| BERT-base (SMPC) | — | 71 s/sample vs <1 s plaintext |
| **Cachemir (2026, FHE)** | Llama-3-8B | **~100 s/token on GPU** |

Structural: non-linear ops (GELU, Softmax, LayerNorm) mismatch MPC/HE;
autoregressive decoding multiplies per-token cost. **Cite; do not build.**

### 📄 Zhang, Zheng & Bao (2025) — FHE + LoRA split inference

Splits the model at the **trust** boundary: client runs the open-source base model
in plaintext; server holds only the **private LoRA** matrices; FHE covers just that
linear slice. Adds a **Private Linear Layer (PLL)** whose extraction reduces to
LWE. **1.61 s/token** on ChatGLM2-6B — claimed 127× faster than PUMA.

**Our reading (important for the paper):**

- The **elegant insight**: don't make FHE faster — **make the encrypted region
  smaller and strictly linear**. This validates our thesis *from the crypto side*:
  **minimize what crosses the trust boundary.**
- **But the comparison is not apples-to-apples**: PUMA runs the *entire*
  transformer under MPC; this runs ~0.1% of weights under FHE while the client does
  everything else in plaintext.
- **It assumes away our problem**: the client must host the whole 6B base model
  (their test client is an A6000/4090). It protects a **LoRA delta**, not access to
  **frontier capability**.
- The 1.61 s/token is **amortized over 1000-token batches** via CKKS SIMD — that
  works for bulk/encoder workloads, not autoregressive chat.
- The LWE reduction requires `γ/q ≥ 2√m`, but they concede convergence isn't
  guaranteed in that regime and fall back to a CLWE variant whose hardness "needs
  further studies." **The proof is conditional.**
- PLL stops **weight extraction**, not **knowledge extraction** — distillation
  walks in the front door.

**One-sentence framing for related work:**

> *Split-compute FHE schemes achieve practicality by restricting encrypted
> computation to small linear adapters, but require the client to host the base
> model — inapplicable when the goal is private access to models exceeding local
> hardware.*

---

## 📄 Honorable mentions

- **Agentic-PPML (2025)** — decouples intent parsing (cleartext LLM) from
  privacy-critical computation (specialist models under MPC/HE). Architecturally
  validates our "give it only what it needs" instinct.
- ***Need to Know* (2026)** — contextual-integrity-grounded query rewriting for
  privacy-conscious delegation.
- **ObfusLM (ACL 2025)** — defends against embedding-inversion attacks.
- **EmojiPrompt (NAACL 2025)** — generative prompt obfuscation.
- **DYNTEXT (ACL 2025)** — semantic-aware dynamic sanitization.

---

## Cross-cutting gaps we designed against

1. **PII ≠ privacy** — every redaction system dies to inferential attacks.
2. **Guarantee vs. utility is bimodal** — DP has proofs but wrecks utility;
   LLM-rewriting keeps utility but has no metric.
3. **Everything was single-turn** — *(CAMP/OCELOT now partially address this)*.
4. **Binary routing** — no sensitivity-adaptive lanes.
5. **Crypto unusable; TEEs need provider buy-in.**

---

## Our position

| Claim | Status |
|---|---|
| **Verification-asymmetry auditing** (MCQ logprob probes vs. known secrets as a pre-send filter) | ✅ **primary claim** — no prior work found |
| **Bits-of-identity budgeting** | ⚠️ **differentiated, not first** — compare CAMP's CPE |
| **Decoy delegation with measured pollution rates** | ✅ CAMP uses synthetic substitutes but doesn't quantify answer corruption |
| Offline frontier red-team recalibration (anti-Goodhart) | ✅ smaller contribution |
| Fail-closed tri-detector under 6 GB consumer hardware | ✅ systems contribution |
| **Multi-turn mosaic benchmark** | ✅ still no public benchmark; releasing one is a citable artifact |

---

## Related pages

- [Threat model](00-threat-model.md)
- [Evaluation plan](02-evaluation-plan.md)
- [Publication strategy](03-publication-strategy.md)

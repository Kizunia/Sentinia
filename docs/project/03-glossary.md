# Glossary

> *Living document — continuously updated. Last updated: 2026-07*
>
> Every term below appears in the code, the docs, or the paper. If you meet a
> term in the codebase that isn't here, **add it**.

---

## Sentinia-specific terms

**Plane (P1–P7)** — a functional stage of the system (Interception, Decision,
Transformation, Assurance, Accounting, Egress/Ingress, Async Assurance). Planes
map to files in `engine/services/`.

**Lane** — the routing outcome for one turn: `RAW`, `DECOY`, `ABSTRACT`, `LOCAL`.
Decided in `services/routing.py`.

**Fail-closed / ANY-FIRE** — if *any* detector fires (or times out), the turn
takes the sanitize path. Errors must never default to "send it raw."

**Decoy** — a format-preserving, type-and-constraint-matched replacement for a
real entity ("Pune" → "Nagpur"). Not a placeholder; the cloud can't tell it's fake.

**Decoy pollution** — when a decoy causes a *factually wrong answer* (cost-of-living
advice tuned to the decoy city). A silent correctness failure — the most dangerous
failure class in the system.

**Value-dependent entity** — an entity whose *exact* value the answer depends on
(a drug dosage, a legal jurisdiction). Must never be decoyed.

**Surface form** — a morphological variant of a decoy ("Rahul's", "Puṇe") that
re-hydration must recognize. Precomputed, stored in the vault.

**Re-hydration** — replacing decoys with real values in the cloud's response,
locally, via an Aho-Corasick automaton over surface forms.

**Vault** — the encrypted local store of real↔decoy mappings.

**Probe (MCQ logprob probe)** — the novel core. Scores `P(true value | outbound text)`
against `k` distractors in a **single forward pass** using logprobs, no generation.

**Verification asymmetry** — the founding insight: the defender knows the ground
truth, so leakage checking is *candidate ranking* (cheap, 3B-feasible), while
attack is *open-ended discovery* (frontier-scale).

**Distractor** — a plausible same-class alternative to the true value in a probe
(`Pune` vs `Nagpur, Indore, Surat, Bhopal`). **Distractor quality determines probe
validity** — implausible distractors give false confidence.

**Probe margin** — `p(true) − 1/(k+1)`. How far above chance the true value ranks.

**τ (tau)** — the per-attribute flag threshold, produced by calibration.

**Sweep** — the open-ended, grammar-constrained generative audit pass that catches
attributes the vault doesn't know about.

**Bits-of-identity** — `−log₂(prevalence)`; how much a disclosure narrows down
who you are. ~33 bits ≈ uniquely identifying a human.

**Ledger** — the per-provider, cross-session store of cumulative disclosures in bits.

**Mosaic effect** — individually innocent disclosures across turns combining into
a re-identifiable profile. The thing the ledger exists to stop.

**Granularity hierarchy** — the generalization chain for an attribute
(`continent → country → state → metro → neighborhood`). Coarsening moves up it.

**Red-team replayer** — the async job that replays *already-sent* traffic against
a frontier attacker to measure realized leakage and recalibrate τ. Anti-Goodhart.

**Goodhart's law (here)** — a rewriter iterating against a *fixed* attacker learns
to fool that attacker specifically, not attackers in general.

---

## ML / systems terms

**Logprob** — the log-probability the model assigns to a token. Sentinia reads
these instead of generating text. Read [`../ml/02-probes.md`](../ml/02-probes.md).

**Forward pass** — one run of the model over the input. Probes need exactly one.

**Quantization (Q4_K_M)** — compressing model weights to ~4 bits so a 3B model
fits in ~2.1 GB VRAM.

**KV cache** — cached attention keys/values for generated tokens; the other big
VRAM consumer.

**Encoder model (DeBERTa/BERT)** — classifies text. Used for the router.

**Decoder model (Qwen/GPT)** — generates text. Used for the auditor/rewriter.

**GGUF** — the llama.cpp model file format.

**GBNF** — llama.cpp's grammar format; forces the sweep to emit valid JSON.

**ONNX** — a portable model format; we export DeBERTa to it and run int8 on CPU.

**NER** — Named Entity Recognition. GLiNER does zero-shot NER.

**Aho-Corasick** — a multi-pattern string matching automaton; O(n) re-hydration.

**SSE (Server-Sent Events)** — how streaming chat completions are delivered.

**SQLCipher** — encrypted SQLite.

**HMAC** — keyed hash; gives deterministic decoy selection without storing extra state.

---

## Research / related work

**Staab et al.** — *Beyond Memorization* (ICLR 2024): LLMs infer attributes at
~85% top-1. The attack paper that invalidates naive redaction. Also *LLMs are
Advanced Anonymizers* (ICLR 2025): adversarial anonymization.

**PAPILLON** (NAACL 2025) — privacy-conscious delegation: local model rewrites the
query, cloud answers, local model aggregates. 85.5% quality, 7.5% leakage. No
formal metric, single-turn.

**PUPA** — PAPILLON's benchmark of real PII-containing user queries. We train and
evaluate on it.

**InferDPT** — DP perturbation for black-box LLMs. Formal ε guarantee; utility
collapses. A follow-up proves the no-free-lunch trade-off.

**CAMP** (2026) — **concurrent work.** Cumulative PII Exposure metric +
retroactive pseudonymization. Overlaps our ledger + decoy vault. *We must cite it
and compare — we may not claim "first multi-turn budgeting."*

**OCELOT** (2026) — **concurrent work.** Privacy-mediation with inference-leakage
budgets for LLM agents.

**Presidio** — Microsoft's NER+regex redaction. Our industry baseline.

**PUMA / BumbleBee / Cachemir** — MPC/FHE secure inference. ~200 s/token. Cited,
never built.

**TEE / Confidential Computing** — hardware-isolated execution. Needs provider
cooperation → fails our deployability constraint.

**No-free-lunch (privacy–utility)** — the proven trade-off: at the text layer,
you cannot have both the exact sensitive value's utility and its privacy.

**Honest-but-curious** — our adversary model: the provider follows the protocol
but logs and analyzes everything.

---

## Related pages

- [Overview](00-overview.md)
- [Threat model](../research/00-threat-model.md)
- [Related work](../research/01-related-work.md)

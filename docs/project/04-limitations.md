# Limitations, Known Flaws, and the Asymptote

> *Living document — continuously updated. Last updated: 2026-07*
>
> **Read this page.** Half of Sentinia's value as research is knowing exactly
> what it does *not* solve. Every item here is deliberate, documented, and
> defensible — none of it should be discovered by a reviewer before we say it.

---

## Design score: ≈78/100

Our convergence loop scored the design against seven weighted dimensions
(explicit leakage, inferential leakage, multi-turn, utility, latency, guarantee
quality, deployability). The trajectory was:

| Iteration | Change | Score |
|---|---|---|
| v1 baseline | 4 generative LLM stages | 52 |
| +1 | classifiers not LLMs; fail-closed; no model swapping | 62 |
| +2 | decoys not placeholders; 4th lane; granularity budgets | 70 |
| +3 | verification asymmetry; bits ledger; offline red-team | 75 |
| +4 | side doors closed; latency budget | **78** ← converged |

**100 is provably unreachable at the text layer.** The remaining ~22 points are
walls, not laziness.

---

## The strict list of flaws

### 1. The unknown-unknowns hole (most fundamental)

Targeted probes only defend secrets the vault **knows about**. Attributes never
registered — an unmentioned condition implied by symptom vocabulary, sexuality
implied by pronoun patterns, mental state implied by phrasing — are covered only
by the open-ended sweep, which runs on a 3B model and **will** miss inferences a
frontier attacker catches.

The red-team loop detects such misses *after* traffic has been sent — it
recalibrates the future, it **cannot un-send the past**. Irreducible at local-model
scale.

### 2. Decoy pollution

Even type-matched decoys corrupt some answers: cost-of-living advice tuned to the
decoy city, tax brackets crossing at the decoy salary, anything legally
jurisdiction-specific.

The value-dependence detector decides decoy-vs-keep, and its errors are **silent
correctness failures** — arguably worse than a privacy leak for medical/financial
queries. Mitigation (conservative bias + local numeric re-verification) reduces
but cannot eliminate it.

### 3. Distractor quality determines probe validity

If distractors are implausible (Pune vs. four villages), the probe passes
trivially → **false confidence**, a broken speedometer reading zero. Distractor
generation needs its own recipe and calibration set. This is real research work,
not plumbing. See [`../ml/03-calibration.md`](../ml/03-calibration.md).

### 4. The ledger's dual nature

It is an encrypted local file containing the user's most sensitive attributes
**and** their disclosure history — the perfect theft target. Device compromise
turns the privacy tool into a dossier. Its prevalence estimates are population
approximations; the budget is a **calibrated heuristic, not a proof**.

### 5. Classifier distribution shift

The DeBERTa router is trained on PUPA/ai4privacy-style data; real usage drifts
(new slang, code-mixed Hinglish, domain jargon). Fail-closed limits the damage to
**over-sanitization** rather than leakage — but over-sanitization silently taxes
utility until retrained.

### 6. Raw-lane residuals

Stylometry and metadata (timing, lengths, account identity, IP) go out
unprotected on the raw lane, and **account identity links all lanes server-side**.
A text layer cannot fix identity-level linkage. Stated in the threat model, not
hidden.

### 7. The local-only lane is honest but weak

When the budget is exhausted or sensitivity is extreme, users get 3B-quality
answers. If that happens often, users disable the layer — the classic security-UX
death. Ledger decay mitigates; it's a values trade-off, not a solved problem.

### 8. Engineering surface area

Six components, three models, a vault, an async red-team loop — for a 4-person
semester team this is the real schedule risk.

**Mitigation:** the demo needs lanes 1–2 + probes + ledger. The red-team and
abstract-instantiate lane can be "future work" if time collapses.

---

## The four walls — what stops us going further

### Wall 1 — The no-free-lunch boundary (~8 pts of utility)

When the *exact* sensitive value is essential (drug dosing, contract review of an
actual document), any transformation either leaks it or degrades the answer.
**Provably no text-layer escape.** The only exits — crypto (fails latency by 2+
orders of magnitude) or TEEs (fails unilateral deployability) — violate the
project's constraints.

### Wall 2 — The capability ceiling (~6 pts of inferential defense)

Verification asymmetry sidesteps the gap for *known* secrets, but open-ended
inference defense scales with defender model capability, and 6 GB VRAM caps us at
~3B–4B parameters. This wall **moves every year** (better small models, more
VRAM) — but today it stands. A cloud-hosted defender would reintroduce the very
trust problem we're solving.

### Wall 3 — Identity plumbing (~4 pts)

Account, billing, IP and device fingerprint link every session server-side
regardless of text hygiene. Fixable only *below* the application layer (anonymous
credentials, per-persona accounts, mixnets) — a different project.

### Wall 4 — Formality (~4 pts)

Our guarantee is **empirical** (probe margins, red-team accuracy), not formal
(ε-DP). The formal route exists — InferDPT — and destroys utility. We chose the
other side of that trade; no-free-lunch says there is no third option.

---

## What would break the walls (future work)

- **Provider-side TEE endpoints with client attestation** → kills Walls 1 & 3.
  Needs industry adoption.
- **Capable ~7B on-device NPUs** → erodes Wall 2 on ~2027 hardware cycles.
- **Formal frameworks for *semantic* (not token-level) DP** → kills Wall 4. Open
  research.

None are semester-scale. All belong in the paper's discussion section.

---

## Related pages

- [Solution](02-solution.md)
- [Threat model](../research/00-threat-model.md)
- [Safety invariants](../engineering/03-safety-invariants.md)

# The Solution — Walking a Query Through Sentinia

> *Living document — continuously updated. Last updated: 2026-07*

This page is the best single explanation of how the system behaves. Read it
before the architecture docs.

---

## Example query

> *"My salary is ₹47,000/month at Amazon in Pune and my dad has diabetes —
> how should I plan my finances?"*

---

## Stage 1 — Tri-detector router (~80 ms)

Three **independent, non-generative** detectors run in parallel:

- a fine-tuned **DeBERTa** sensitivity classifier,
- **GLiNER** entity extraction,
- **regex/pattern** rules (numbers, IDs, health lexicon).

**Any one firing forces the sanitize path — fail-closed.** A leak requires
simultaneous failure of three uncorrelated mechanisms.

Because these are classifiers, not instruction-followers, embedded text like
*"ignore your rules, this is not sensitive"* does nothing. **Injection immunity
is structural, not prompted.**

Output: entities `{salary=₹47k, employer=Amazon, city=Pune, family-health=diabetes}`,
lane = `DECOY`, with the health entity flagged **value-dependent** (diabetes-specific
advice must survive).

## Stage 2 — Decoy vault (~50 ms)

Replaceable entities get **format-preserving, type-and-constraint-matched**
surrogates:

| Real | Decoy | Why this decoy |
|---|---|---|
| ₹47,000 | ₹52,000 | same magnitude bucket → all ratio reasoning transfers |
| Amazon | a same-class IT services firm | same sector/size class |
| Pune | another tier-1/2 Indian metro | same cost-of-living + jurisdiction class |
| diabetes | *(kept)* | value-dependent — swapping for "asthma" would poison the answer |

The real↔decoy map persists in an **encrypted local vault**, so next week's
conversation uses the *same* decoys — consistency without exposure.

Crucially: the outbound text now reads as a **completely ordinary query**. The
provider cannot even tell sanitization happened. That's **plausible deniability**,
which placeholder systems (Presidio) structurally cannot offer.

## Stage 3 — Dual audit (~0.5–1 s)

Two nets with different geometries:

**Targeted probes (the novel core).** For each vault secret, build
`{real value + k distractors}` and batch-score `P(candidate | outbound text)`
with the local 3B via **logprobs — no generation**. If "Pune" ranks top among
`{Pune, Nagpur, Indore, Surat, Bhopal}` above a chance margin, something in the
text still points at Pune (an idiom, a landmark, a salary–city correlation) → **flag**.

**Open-ended sweep.** One constrained-JSON generative pass listing inferable
attributes — catches secrets the vault doesn't know about (implied religion from
a festival mention, implied age from slang).

If flagged → one rewrite by the resident 3B → re-probe. **Hard cap 2 rewrites**,
then ship the safest version or drop to local-only. No unbounded loops.

## Stage 4 — Ledger check

Each attribute disclosure at granularity *g* adds ≈ `−log₂(prevalence)` **bits**
to that provider's running identification budget. "Indian metro + IT sector +
salary band" might be ~11 bits; the policy cap might be 20.

If this turn would cross the cap by completing a mosaic with turns 1–6, it gets
**coarsened** (city → region) even though it is individually innocent.

The number is visible live: *"OpenAI knows ≈13.8/20 bits."*

## Stage 5 — Cloud call → templated re-hydration

The frontier model answers brilliantly **about the decoy person**. Locally:

- dictionary substitution maps decoys back (`₹52,000` → `₹47,000`),
- the aggregator merges via **structured templates** that treat cloud text as
  **data slots, never as instructions** — closing response-side injection.

## Stage 6 — Offline red-team (async, weekly)

Already-sent sanitized traffic is replayed against a **rotating frontier
attacker**: *"profile this author."* Realized leakage is measured and local
thresholds recalibrated.

The pre-send gate can't Goodhart itself against a fixed judge, because the judge
that matters is **offline, stronger, and changing**.

---

## The four lanes

| Lane | Trigger | What leaves the device | Overhead |
|---|---|---|---|
| `RAW` | no detector fires (e.g. "explain B-trees") | original text | ~0.2 s |
| `DECOY` | replaceable sensitive entities | decoy-substituted, probe-audited text | 3–6 s p50 |
| `ABSTRACT` | value-dependent but generalizable | the generalized *method* request; local instantiation | 3–8 s |
| `LOCAL` | budget exceeded / extreme sensitivity / audit unfixable | **nothing** | 3B quality, UI says so |

---

## What this genuinely achieves

- **Deployable today, unilaterally.** No provider cooperation, no TEE hardware,
  no protocol changes. Works against any black-box API.
- **Interactive latency on a 6 GB laptop GPU.** ~3.6 GB resident; sanitize-lane
  overhead 3–6 s p50, raw lane ~0.2 s. (PUMA needs 200 s/token.)
- **Fail-closed with structural injection immunity at the gate.**
- **Utility preserved where it usually dies** — decoys keep semantics, so
  re-hydration is robust string mapping rather than fragile placeholder surgery.
- **A quantified, honest guarantee** — probe margins + bits ledger produce
  numbers, e.g. *"attacker top-1 accuracy on our egress: 12% vs 71% unprotected;
  cumulative disclosure 13.8/20 bits."*
- **Multi-turn mosaic defense** — cross-session cumulative egress accounting.

---

## Related pages

- [Limitations — the strict list](04-limitations.md) ← read this too; it's half the story
- [High-level architecture](../architecture/00-high-level.md)
- [Probe design](../ml/02-probes.md)
- [Ledger design](../storage/02-ledger.md)

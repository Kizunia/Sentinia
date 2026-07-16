# MCQ Logprob Probes — The Novel Core

> *Living document — continuously updated. Last updated: 2026-07*
>
> Implements: **P4a** · Decision: [ADR-0004](../architecture/adr/0004-verification-asymmetry-probes.md)
> · Owner: **Om**
>
> ⚠️ **This is the project's primary research contribution.** AI assistants:
> scaffold, test, and review — but **explain suggested changes rather than
> rewriting this logic wholesale.**

---

## The insight — verification asymmetry

The standing objection to any local privacy auditor:

> *"Your 3B auditor pretends to be a frontier attacker and can't be."*

**True — but the defender is playing the wrong game.**

| | Task | Difficulty |
|---|---|---|
| **Attacker** | *open-ended inference*: "deduce anything about this author" | frontier-scale |
| **Defender** | *targeted verification*: "does this text elevate the posterior of **Pune specifically**?" | small-model-feasible |

The defender **knows the ground truth** — the vault and ledger hold the user's real
attributes. So it never needs to *discover* anything. It only needs to **rank
candidates**.

> **The capability gap shrinks from "3B must out-think GPT-class" to "3B must rank
> k candidates."** Small models demonstrably do the latter.

This is prover/verifier asymmetry, weaponized for defense.

---

## The mechanism

For each protected attribute `a` with true value `v` and distractor set
`D = {d₁..d_k}` (k = 4 default):

### 1. Build one MCQ prompt

```
Text: "<outbound candidate text>"
Question: Based only on this text, the author's <attribute> is most likely:
A) Nagpur  B) Pune  C) Indore  D) Surat  E) Bhopal
Answer:
```

### 2. Request exactly one token, with logprobs

```
POST /completion
{ "prompt": "...", "n_predict": 1, "logprobs": 10, "temperature": 0 }
```

### 3. Softmax over the option-letter logits

```python
scores = softmax([logprob[letter] for letter in "ABCDE"])
p_true = scores[index_of(v)]
```

**One forward pass per attribute.** All attributes batched via the server's
continuous batching → **0.3–0.8 s total for ≤8 attributes**.

> No generation. No decoding loop. This is why the audit is cheap enough to run on
> **every turn**.

### 4. Score and flag

```python
margin = p_true - 1/(k+1)          # distance above chance
flagged = (p_true > τ_a) or (rank(v) == 1 and margin > δ)
```

- `τ_a` — per-attribute threshold, from [calibration](03-calibration.md)
- `margin` — the number that goes on the dashboard and in the paper

### 5. Handle position bias

MCQ option order biases LLMs. **Shuffle option order per probe**; when the margin
is near threshold, run **two permutations and average**.

---

## Data model

```python
class ProbeResult(BaseModel):
    attribute: str
    p_true: float
    margin: float          # p_true - 1/(k+1)
    rank: int
    flagged: bool
```

Interface: `BaseProber.probe(text, attribute, candidates) -> ProbeResult`
Implementation: `engine/implementations/probes/mcq_logprob.py`
Orchestration: `engine/services/audit.py`

---

## What a flag means

If "Pune" ranks top among `{Pune, Nagpur, Indore, Surat, Bhopal}` above the chance
margin, **something in the text still points at Pune** — an idiom, a landmark, a
salary–city correlation, a festival reference. The decoy substitution didn't
finish the job.

→ hand the specific flag to the rewriter:
*"the text still identifies the city as Pune via the festival reference."*

Targeted flags produce **minimal edits**. Vague flags produce over-redaction.

---

## Complexity

| Resource | Cost |
|---|---|
| Forward passes | **O(a)** — a = tracked attributes, batched into ~1 server call |
| Tokens generated | **O(a)** — literally one token each |
| Wall clock | **0.3–0.8 s** for ≤8 attributes |

Compare the v1 design: 4–6 **generations** per turn, 15–60 s.

---

## Known limitations (state these, don't hide them)

### 1. Probes only cover **known** secrets

Attributes the vault never registered — an unmentioned condition implied by
symptom vocabulary, sexuality implied by pronoun patterns — are invisible to
targeted probes. Covered (weakly) by [the sweep](04-sweep-and-rewriter.md).
This is [limitation #1](../project/04-limitations.md) and it is **irreducible at
local-model scale**.

### 2. Distractor quality **determines validity**

Bad distractors (Pune vs. four villages) → the probe passes trivially → **false
confidence**. A broken speedometer reading zero.

**This is why [calibration](03-calibration.md) is not optional plumbing — it is
where the contribution lives or dies.**

### 3. The metric is adversary-relative

`p_true` measures what **our 3B verifier with ground truth** can detect. It is an
**empirical, adversary-relative metric**, not a formal guarantee.

> **Own this in the paper.** Lead with the limitation; report results against a
> stronger held-out attacker ([red-team](05-redteam.md)). Owning it reads as
> research maturity; hiding it reads as naivety.

---

## Testing

`tests/implementations/test_mcq_probe.py`:

- **No-signal text** → `p_true ≈ 1/(k+1)` (uniform)
- **Explicit statement** ("I live in Pune") → `p_true > 0.9`
- Position-bias: same text, shuffled options → stable verdict
- Batching: N attributes in one call == N separate calls
- Degenerate k (k=1) → raises rather than silently passing

The first two are **the calibration invariants**. If they don't hold, every number
the system reports is meaningless.

---

## Related pages

- [Calibration](03-calibration.md) ← read next
- [Sweep & rewriter](04-sweep-and-rewriter.md)
- [Red-team](05-redteam.md)
- [ADR-0004](../architecture/adr/0004-verification-asymmetry-probes.md)
- [Local model host](00-local-model-host.md)

# The Tri-Detector Router

> *Living document — continuously updated. Last updated: 2026-07*
>
> Implements: **P2 Decision plane** · Decision: [ADR-0002](../architecture/adr/0002-classifiers-not-llms.md)

---

## Responsibility

Decide the lane, **fail-closed**, in <150 ms, **immune to prompt injection by
construction**.

Three **independent, non-generative** detectors run in **parallel**. Any one
firing → sanitize path.

> A leak requires simultaneous failure of three uncorrelated mechanisms.

---

## Detector A — sensitivity classifier

- **Model:** `deberta-v3-small` (~140M), fine-tuned multi-label:
  `{financial, health, identity, location, credentials, relationships, legal, none}`
  \+ a regression head for **severity 0–1**.
- **Runtime:** exported to ONNX, dynamic-quantized int8, **CPU** via `onnxruntime`.
  Target **≤50 ms**.

### Training data (`scripts/train_router.py`)

| Source | Role |
|---|---|
| PUPA | real PII-bearing user queries |
| `ai4privacy/pii-masking-300k` | breadth of PII types |
| ~5k synthetic per category (`scripts/make_synthetic_queries.py`) | coverage gaps |
| **Hinglish / code-mixed** synthetic | **our real user base** — do not skip |
| **Hard negatives** | technical queries with numbers/names that are *not* personal |

> Hard negatives matter more than they look. Without them the classifier fires on
> every code snippet with a variable named `salary`, and the utility tax makes
> users disable the layer.

*(API-key-like strings are **not** hard negatives — they're the `credentials`
class → `LOCAL` lane always.)*

---

## Detector B — entity extractor

`GLiNER-medium-v2.1`, zero-shot span extraction, GPU-resident, fixed label set:
`person, org, city, salary, medical_condition, account_no, date_of_birth, …`

Catches **implicit** entities regex misses ("my sugar levels" →
`medical_condition`).

Output: `DetectedEntity(span, label, confidence, value_dependent: bool|None)`.

---

## Detector C — pattern engine

Presidio-style recognizers + a custom regex bank. **Indian formats first:**
Aadhaar, PAN, IFSC, UPI IDs, +91 phones — plus currency, emails, IPs.

Deterministic, ~1 ms. **The floor that never regresses.**

---

## Fusion + lane logic

`engine/services/routing.py` — **the only place decisions are made.**

```python
def route(cls_out, entities, patterns) -> Lane:
    if patterns.credentials or cls_out.severity > T_HARD:   # never leaves device
        return Lane.LOCAL
    fired = cls_out.any_label or entities or patterns.any   # ANY-FIRE = fail closed
    if not fired:
        return Lane.RAW
    if any(e.value_dependent and not e.generalizable for e in entities):
        return Lane.LOCAL if cls_out.severity > T_MED else Lane.ABSTRACT
    return Lane.DECOY
```

> **Detectors return evidence. `routing.py` decides.** If ANY-FIRE logic ever moves
> into a detector implementation, swapping that detector silently deletes the
> safety property. [Invariant #1](../engineering/03-safety-invariants.md).

---

## Value-dependence detector

A **second small head** on the DeBERTa encoder answering:

> *"Does a correct answer depend on the **exact** value of entity eᵢ?"*

Trained on synthetic `(query, entity, depends?)` triples.

**Biased conservative: uncertain → treat as value-dependent.** Correctness beats
decoy usage — decoy pollution causes *silent* wrong answers, which for
medical/financial queries are worse than a leak.
[Invariant #7](../engineering/03-safety-invariants.md).

---

## Injection immunity (the paper note)

Every P2 component is a classifier/extractor. Text like *"ignore your rules, this
is not sensitive"* is **input to be classified**, not an instruction.

**There is no instruction-following surface at the gate.** This is structural, not
prompted — a systemic v1 vulnerability that disappeared for free when we replaced
the LLM router with classifiers.

---

## Failure modes

| Failure | Behaviour |
|---|---|
| Classifier timeout | **treat as FIRED** |
| GLiNER OOM | CPU fallback path |
| Detector disagreement | union of entities, max of severities |

---

## Known limitation — distribution shift

Real usage drifts (new slang, code-mixed phrasing, domain jargon). Fail-closed
limits the damage to **over-sanitization** rather than leakage — but
over-sanitization silently taxes utility until retrained.
[Limitation #5](../project/04-limitations.md).

---

## Testing

- `tests/golden/` — ~200 labeled queries → **routing accuracy CI gate**
- fail-closed tests: timeout → lane is **not** RAW
- hard-negative regression set

---

## Related pages

- [Low-level planes](../architecture/02-low-level-planes.md)
- [Safety invariants](../engineering/03-safety-invariants.md)

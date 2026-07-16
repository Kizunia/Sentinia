# The Decoy Vault

> *Living document — continuously updated. Last updated: 2026-07*
>
> Implements: **P3 Transformation plane** · Decision: [ADR-0001](../architecture/adr/0001-decoys-over-placeholders.md)
> · Owner: **Dev B**

---

## Responsibility

Replace replaceable entities with **format-preserving, type-and-constraint-matched
decoys**; guarantee session/user-level **consistency**; make re-hydration a
**dictionary operation**.

---

## Why decoys, not placeholders

| | Placeholder `[PERSON_1]` | Decoy `Rahul` |
|---|---|---|
| Cloud inflects it correctly | ❌ mangles it | ✅ natural language |
| Re-hydration | ❌ brittle surgery | ✅ dictionary lookup |
| Signals "redacted here" | ❌ screams it | ✅ **plausible deniability** |
| Task semantics survive | ❌ a city stops behaving like a city | ✅ transfers |
| Leaks types | ❌ `[PERSON_1, male, 19]` **is** disclosure | ✅ no marker at all |

Full rationale: [ADR-0001](../architecture/adr/0001-decoys-over-placeholders.md).

---

## Decoy generation algorithm

### 1. Normalize
Casing, currency parsing, geocoding city → class.

### 2. Extract constraints — *the properties reasoning depends on*

| Entity type | Constraints preserved |
|---|---|
| numbers | order-of-magnitude bucket + **role** (salary / price / **dosage**) |
| cities | `{country, tier, cost-class, jurisdiction}` |
| orgs | `{sector, size-class}` |
| persons | `{gender-if-relevant, culture-consistent name pool}` |

> **Dosage is always value-dependent → never decoyed.**
> [Safety invariant #7](../engineering/03-safety-invariants.md).

### 3. Sample from a curated same-class pool

`configs/pools/*.yaml`, rejecting:

- collisions with other session entities
- the real value itself
- **statistically implausible pairings** (salary–city mismatch) ← the
  anti-detectability constraint

> A decoy that is *individually* plausible but *jointly* implausible is a signal.
> "₹4,00,000/month in a tier-3 town" tells the provider something is fake.

### 4. Deterministic pick

```
decoy = pool[HMAC(user_key, entity_id) mod |pool|]
entity_id = sha256(normalized_value || label)
```

Same decoy every session — **without storing extra state**.

### 5. Precompute surface forms

Possessive, plural, abbreviations, transliterations (`Pune` → `Puṇe`).
Stored in the `surface_forms` table → ingress replacement becomes **O(1)
lookups**, never runtime fuzzy matching.

→ [Streaming re-hydration](../fastapi/01-streaming.md)

---

## Numeric decoys

- Scaled by a **session-stable factor** `f ∈ [0.85, 1.2]`, rounded to natural
  values (₹47,000 → ₹52,000, not ₹47,213.44 → ₹51,934.72).
- Same magnitude bucket → **all ratio reasoning transfers**.
- If the cloud performs **arithmetic** on a decoyed number, the aggregator
  **recomputes locally in Python** — never by asking an LLM to redo the math.
  [Safety invariant #10](../engineering/03-safety-invariants.md).

---

## Known limitation — decoy pollution

Even type-matched decoys corrupt some answers: cost-of-living advice tuned to the
decoy city, tax brackets crossing at the decoy salary, jurisdiction-specific law.

The [value-dependence detector](../ml/01-router.md#value-dependence-detector)
decides decoy-vs-keep, and **its errors are silent correctness failures** — for
medical/financial queries, arguably worse than a privacy leak.

Mitigations: conservative bias + local numeric re-verification. **Reduces, does not
eliminate.** [Limitation #2](../project/04-limitations.md).

> Decoy-pollution rate is a **headline evaluation metric** — we measure the cost of
> our own mechanism. See [evaluation plan](../research/02-evaluation-plan.md).

---

## Testing

`tests/services/test_vault.py`, `tests/implementations/test_decoys.py`:

- constraint matcher: magnitude bucket / jurisdiction class preserved
- HMAC pick: deterministic per (user, entity), stable across sessions
- collision rejection; real-value rejection
- implausible-pairing rejection
- surface forms: possessives, plurals, transliterations all generated
- dosage-like numerics → **never** decoyed

---

## Related pages

- [Encryption](00-encryption.md)
- [Schema](03-schema.md)
- [Streaming re-hydration](../fastapi/01-streaming.md)
- [ADR-0001](../architecture/adr/0001-decoys-over-placeholders.md)

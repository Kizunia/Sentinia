# Safety Invariants

> *Living document — but these rules are **non-negotiable**. Last updated: 2026-07*
>
> ⚠️ **Read this before writing any code.** Each invariant has exactly **one home**,
> so no refactor or implementation-swap can silently delete a safety property.
> Weakening any of these requires an ADR and team approval — never a casual PR.

---

## 1. ANY-FIRE fail-closed routing

**Where:** `engine/services/routing.py` — **only**.

Detectors return **evidence**; they **never decide**. If *any* detector fires, the
turn takes the sanitize path. **If a detector times out or errors, treat it as
FIRED.**

Rationale: a leak should require simultaneous failure of three uncorrelated
mechanisms. Redaction errors must fail *closed*, never *open*.

❌ Never put fusion or lane logic inside a detector implementation.

## 2. Two-phase ledger — commit only after successful egress

**Where:** edge ordering in `engine/pipelines/graph.py` + two-phase methods in
`engine/services/ledger.py`.

```
project bits → gate → send → (200 OK?) → commit
```

A network failure must never record a phantom disclosure.

## 3. MAX_REWRITES = 2

**Where:** `engine/config/constants.py`, honored in `engine/services/audit.py`.

After 2 failed rewrite iterations: downgrade the lane (`ABSTRACT` if
generalizable, else `LOCAL`). **Never ship a failing prompt.** No unbounded loops.

## 4. Raw user text never appears in logs

**Where:** `shared/logger.py` — a redaction **filter class**, applied globally in
the FastAPI lifespan.

Log entity **types** and metrics only. Never values. `TraceEvent.entity_types`
carries types; there is no field for values.

**There is a test for this** (`tests/services/test_logging.py`). Do not weaken it.

## 5. Cloud response text is data, never instructions

**Where:** `engine/services/aggregation.py`.

The aggregator merges via **fixed templates with data slots**. Cloud text is
inserted as a quoted variable; instructions come only from the local template.

Rationale: closes response-side prompt injection. The cloud's words must never
reach the instruction position of a local model call.

## 6. Credentials never leave the device

**Where:** `engine/services/routing.py`.

API-key-like / credential entities → `Lane.LOCAL`, **always**. Never decoyed,
never sent, no exceptions.

## 7. Value-dependent entities are never decoyed

**Where:** `engine/services/value_dependence.py` + `engine/services/vault.py`.

Dosage-like numerics and jurisdiction-critical values are **always**
value-dependent. The detector is **biased conservative**: uncertain → treat as
value-dependent.

Rationale: decoy pollution causes **silent correctness failures**, which for
medical/financial queries are worse than a privacy leak.

## 8. External libraries only inside `implementations/`

**Where:** enforced by `import-linter` in CI.

`services/` must not import `transformers`, `onnxruntime`, provider SDKs, or
`llama_cpp`. Dependencies point **downward only**.

## 9. No cloud calls outside the adapters

**Where:** `engine/implementations/cloud_providers/` and
`engine/implementations/attackers/` — nowhere else.

**No telemetry. No analytics. No exceptions.** This is a privacy tool; outbound
network calls from anywhere else are a contradiction in terms.

## 10. Arithmetic on re-hydrated values happens in Python, not in an LLM

**Where:** `engine/services/aggregation.py`.

When the cloud performs arithmetic on decoyed numbers, recompute locally with
real values in Python. Never ask a model to "redo the math with the real number."

---

## Checklist for reviewers

Before approving any PR, verify:

- [ ] No decision logic moved into a detector
- [ ] No ledger commit before a confirmed successful send
- [ ] Rewrite cap intact
- [ ] No raw values in any log, trace, or exception message
- [ ] No cloud text placed in an instruction position
- [ ] No new external import inside `services/`
- [ ] No new outbound network call outside the adapters

---

## Related pages

- [Project structure](00-project-structure.md)
- [Frozen contracts](02-frozen-contracts.md)
- [Threat model](../research/00-threat-model.md)
- [Limitations](../project/04-limitations.md)

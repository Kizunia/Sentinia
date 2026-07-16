# Low-Level Design — Plane by Plane

> *Living document — continuously updated. Last updated: 2026-07*
>
> This is the implementation-level spec. Deep-dive pages for individual
> subsystems live in `docs/fastapi/`, `docs/ml/`, and `docs/storage/`.

---

## P1 — Interception plane (API Gateway)

**Responsibility:** be a faithful OpenAI-compatible proxy; own sessions; never
log raw text.

- FastAPI + Uvicorn. Endpoints: `POST /v1/chat/completions`, `GET /v1/models`,
  plus native `GET /sentinia/session/{id}`, `GET /sentinia/ledger`,
  `WS /sentinia/events`.
- **Session manager:** conversation keyed by client-supplied `user`/`session`
  field (fallback: hash of first message). Holds message history, active decoy
  map reference, per-session audit cache. Persisted in SQLite (`sessions.db`).
- **Streaming:** supported end-to-end. The cloud response streams through the
  re-hydrator token-buffer; the client sees normal SSE chunks.
- **Privacy of the layer itself:** structured logs contain entity *type* tags and
  metrics only — never raw values. Enforced in a logging **filter class**, not by
  convention.

→ Details: [`../fastapi/00-proxy-api.md`](../fastapi/00-proxy-api.md), [`../fastapi/02-sessions.md`](../fastapi/02-sessions.md)

---

## P2 — Decision plane (Tri-Detector Router)

**Responsibility:** decide the lane, fail-closed, in <150 ms, immune to prompt
injection by construction.

**Detector A — sensitivity classifier**
- `deberta-v3-small` (~140M) fine-tuned multi-label:
  `{financial, health, identity, location, credentials, relationships, legal, none}`
  \+ a regression head for severity 0–1.
- Training data: PUPA + `ai4privacy/pii-masking-300k` + ~5k synthetic queries per
  category (**include Hinglish/code-mixed** — our real user base). Hard negatives:
  technical queries with numbers/names that are *not* personal.
- Export to ONNX, dynamic-quantize int8, run on CPU. Target ≤50 ms.

**Detector B — entity extractor**
- `GLiNER-medium-v2.1` zero-shot span extraction with a fixed label set
  (person, org, city, salary, medical_condition, account_no, date_of_birth, …).
  GPU-resident. Catches implicit entities regex misses ("my sugar levels").
- Output: `DetectedEntity(span, label, confidence, value_dependent: bool|None)`.

**Detector C — pattern engine**
- Presidio-style recognizers + custom regex bank: **Indian formats first**
  (Aadhaar, PAN, IFSC, UPI IDs, +91 phones), currency, emails, IPs.
  Deterministic, ~1 ms. The floor that never regresses.

**Fusion + lane logic** (`services/routing.py`):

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

**Value-dependence detector:** a second small head on the DeBERTa encoder
answering *"does a correct answer depend on the exact value of entity eᵢ?"*
Trained on synthetic `(query, entity, depends?)` triples. **Biased conservative:**
uncertain → treat as value-dependent (correctness over decoy usage).

> **Injection immunity (paper note):** every P2 component is a
> classifier/extractor. There is **no instruction-following surface at the gate**.

→ Details: [`../ml/01-router.md`](../ml/01-router.md)

---

## P3 — Transformation plane (Decoy Vault + Surrogate Engine)

**Responsibility:** replace replaceable entities with format-preserving,
type-and-constraint-matched decoys; guarantee session/user-level consistency;
make re-hydration a dictionary operation.

**Decoy generation algorithm:**

1. **Normalize** the real value (casing, currency parsing, geocoding city→class).
2. **Extract constraints** — the properties reasoning depends on:
   - numbers → order-of-magnitude bucket + role (salary/price/**dosage — always value-dependent, never decoyed**)
   - cities → `{country, tier, cost-class, jurisdiction}`
   - orgs → `{sector, size-class}`
   - persons → `{gender-if-relevant, culture-consistent name pool}`
3. **Sample decoy** from a curated same-class pool (`configs/pools/*.yaml`),
   rejecting: collisions with other session entities, the real value itself, and
   **statistically implausible pairings** (salary–city mismatch check) — the
   anti-detectability constraint.
4. **Deterministic per user+entity:** `decoy = pool[HMAC(user_key, entity_id) mod |pool|]`
   → same decoy every session, without storing extra state.
5. **Precompute surface forms:** possessive, plural, abbreviations,
   transliterations ("Pune"→"Puṇe") → ingress replacement becomes O(1) lookups.

**Numeric decoys:** amounts scaled by a session-stable factor `f ∈ [0.85, 1.2]`,
rounded to natural values. If the cloud performs arithmetic on a decoyed number,
the aggregator **recomputes locally** (P6).

→ Details: [`../storage/01-vault.md`](../storage/01-vault.md)

---

## P4 — Assurance plane (Dual Auditor)

**Responsibility:** before anything leaves, (a) verify known secrets don't leak
via targeted probes, (b) sweep for unknown inferences, (c) rewrite at most twice,
then degrade the lane. Produce the per-turn leakage metric.

**4a. Probe engine (the novel core)** — MCQ single-forward-pass logprob probes.
**4b. Open-ended sweep** — one GBNF-constrained JSON generation.
**4c. Rewriter** — capped at 2 iterations; never ships a failing prompt.

→ Full spec: [`../ml/02-probes.md`](../ml/02-probes.md), [`../ml/03-calibration.md`](../ml/03-calibration.md), [`../ml/04-sweep-and-rewriter.md`](../ml/04-sweep-and-rewriter.md)

---

## P5 — Accounting plane (Bits-of-Identity Ledger)

**Responsibility:** cross-session, per-provider cumulative disclosure accounting;
the mosaic gate; the number on the dashboard.

→ Full spec: [`../storage/02-ledger.md`](../storage/02-ledger.md)

---

## P6 — Egress/Ingress plane

**Egress adapters.** Thin async clients per provider behind one interface
`CloudAdapter.send(messages, stream) → AsyncIterator[chunk]`. Retries/timeouts
here; provider choice per request via gateway header or config.

**Re-hydrator (ingress).**
- Streaming-safe **Aho-Corasick** automaton built from all
  `surface_forms.decoy_form` of the session (`pyahocorasick`).
- A small **overlap buffer** (max pattern length − 1) is held back per SSE chunk
  so matches split across chunks are caught; worst-case added latency ≈ one token.
- Case/inflection matching via the precomputed surface-form table — **deterministic
  and testable, no runtime fuzzy matching**.

**Templated aggregator.**
- For `DECOY`: usually pure re-hydration suffices. The aggregator engages only
  when the response contains **derived numerics** from decoyed values → local
  recompute (Python arithmetic, **never by an LLM**) or, if not extractable, one
  resident-model call in a **data-slot template**.
- For `ABSTRACT`: the returned *method* is instantiated locally; the resident
  model fills real values into the procedure; arithmetic executes in Python.
- **The cloud's words are never in the instruction position.** This is the
  response-side injection defense — structural, again.

---

## P7 — Async assurance plane (Red-Team Replayer)

**Responsibility:** measure *realized* leakage with an attacker stronger than the
on-device auditor; recalibrate thresholds; kill Goodhart.

- APScheduler weekly job in `sentinia-core` (opt-in, needs an API key).
- Input: the last N **already-sent** outbound texts (replaying them leaks nothing
  new); sent **without linkage metadata**, shuffled, over a separate API account
  if available.
- Attacker: Staab-style profiler on a frontier model, **rotating between ≥2
  providers** so no single judge is gamed.
- **Scoring:** compare guesses against vault ground truth → `realized_leakage@k`
  per attribute class. Frontier succeeds but P4 didn't flag → a **miss record**.
- **Recalibration:** miss records adjust per-attribute τ and add the missed
  pattern to the sweep's few-shot examples. Recalibration is a **config PR the
  user approves**, not silent mutation.
- Every miss record is also a labeled example for the benchmark — **the eval set
  builds itself from operation**.

→ Details: [`../ml/05-redteam.md`](../ml/05-redteam.md)

---

## Related pages

- [High-level architecture](00-high-level.md)
- [Request lifecycle](01-request-lifecycle.md)
- [Safety invariants](../engineering/03-safety-invariants.md)

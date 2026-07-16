# Request Lifecycle

> *Living document — continuously updated. Last updated: 2026-07*

---

## Sequence

```
Client ──► P1 Gateway: session lookup, history load
        ──► P2 Router: DeBERTa ∥ GLiNER ∥ patterns  (parallel, ~80 ms)
              │  any-fire → sensitive path; else L-RAW
        ──► P3 Vault: entity → decoy substitution (~50 ms), value-dep entities kept
        ──► P4 Audit: batched logprob probes (~0.3–0.8 s)
              │        + open-ended sweep (1 constrained-JSON call)
              │  flagged → rewrite (max 2) → re-probe → else lane downgrade
        ──► P5 Ledger: compute Δbits; if budget crossed → coarsen or downgrade lane
        ──► P6 Egress: provider adapter call ──► CLOUD ──► response
        ──► P6 Ingress: dictionary re-hydration + templated aggregation
        ──► P5 Ledger: commit disclosure record (only after successful send)
        ──► Client (with X-Sentinia-* headers)
```

---

## The LangGraph state machine

The request path is a `StateGraph[TurnContext]` in `engine/pipelines/graph.py`.

```
ingest ─► detect(∥ A,B,C) ─► route ─┬─ RAW ──────────────────────────► egress
                                    ├─ DECOY ─► transform ─► audit ─► ledger_gate ─► egress
                                    ├─ ABSTRACT ─► abstract ─► audit ─► ledger_gate ─► egress
                                    └─ LOCAL ─► local_answer ─────────────────────► respond

egress ─► rehydrate ─► aggregate? ─► ledger_commit ─► respond

audit(fail > 2 rewrites) ─► lane_downgrade (conditional edge back into route table)
```

**Rules:**

- Nodes are **pure functions over `TurnContext`** (`engine/pipelines/nodes.py`).
- Every node appends a `TraceEvent` to `ctx.trace` — **entity-type-level only,
  never raw values**. This trace *is* the dashboard feed and the paper's per-turn
  evidence.
- Nodes wrap services. Nodes contain **no business logic** themselves.
- **Do not build a second workflow abstraction on top of LangGraph.**

---

## `TurnContext` — the state object

```python
class TurnContext(BaseModel):
    session_id: str
    provider: str                  # "openai" | "gemini" | "groq" | ...
    raw_messages: list[Message]    # never leaves the process
    entities: list[DetectedEntity] = []
    lane: Lane | None = None
    outbound_messages: list[Message] | None = None
    audit: AuditVerdict | None = None
    bits_delta: float = 0.0
    trace: list[TraceEvent] = []
```

Defined in `engine/models/turn.py`. **Frozen contract — changes require team
review.** See [`../engineering/02-frozen-contracts.md`](../engineering/02-frozen-contracts.md).

---

## Two-phase ledger (critical ordering)

The ledger must **never** record a disclosure that didn't actually happen.

```
ledger_gate   →  PROJECT bits (what would this turn disclose?)
              →  if over budget: coarsen attribute → re-audit, or downgrade lane
egress        →  send to cloud
              →  if network failure / non-200: NO commit
ledger_commit →  COMMIT the disclosure record  ← only reached on success
```

Enforced by edge ordering in `graph.py` **and** two-phase methods in
`services/ledger.py`. See [safety invariant #2](../engineering/03-safety-invariants.md).

---

## Response headers

Every response exposes the layer's work for that turn:

| Header | Meaning |
|---|---|
| `X-Sentinia-Lane` | which lane the turn took |
| `X-Sentinia-Bits-Delta` | bits disclosed this turn |
| `X-Sentinia-Bits-Total` | cumulative bits for this provider |
| `X-Sentinia-Probe-Margin` | max probe margin observed |
| `X-Sentinia-Rewrites` | number of rewrite iterations used (0–2) |

Built in `client/proxy_api/headers.py`.

---

## Failure handling

| Failure | Behaviour |
|---|---|
| Classifier timeout | **treat as FIRED** (fail-closed) |
| GLiNER OOM | CPU fallback path |
| Detector disagreement | union of entities, max of severities |
| Audit still failing after 2 rewrites | `ABSTRACT` if generalizable, else `LOCAL` — **never ship a failing prompt** |
| Cloud non-200 / timeout | no ledger commit; surface error to client |

---

## Related pages

- [High-level architecture](00-high-level.md)
- [Low-level planes](02-low-level-planes.md)
- [Latency budget](03-latency-budget.md)
- [Safety invariants](../engineering/03-safety-invariants.md)

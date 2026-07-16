# The Bits-of-Identity Ledger

> *Living document — continuously updated. Last updated: 2026-07*
>
> Implements: **P5 Accounting plane** · Owner: **Dev A**

---

## Responsibility

Cross-session, **per-provider** cumulative disclosure accounting; the **mosaic
gate**; the number on the dashboard.

---

## The idea

Each disclosed attribute at granularity *g* contributes

```
bits(g) = −log₂(prevalence / population)
```

**bits toward identification.** ~33 bits ≈ uniquely identifying a human
(Sweeney/Narayanan tradition).

The ledger becomes a **per-provider bit budget**:

> *"OpenAI knows ≈13.8 / 20 bits about you."*

Monotone, intuitive, decays per policy — and a killer live demo widget.

**Turn-7 mosaic completion now falls out of arithmetic instead of vibes.**

---

## Hierarchies

`configs/hierarchies.yaml` — each attribute is a generalization chain with
**conservative** prevalence per level:

```yaml
location:
  chain: [continent, country, state, metro, neighborhood]
  prevalence:
    continent:    2_200_000_000
    country:      1_400_000_000
    state:          120_000_000
    metro:            7_000_000
    neighborhood:        50_000

health:
  chain: [none, category, condition, specifics]
```

Prevalence numbers come from public census tables and are **always rounded toward
over-counting bits** (conservative — we'd rather over-protect).

---

## Update rules

| Case | Rule |
|---|---|
| New attribute at level g | add `bits(g)` |
| Same attribute, **finer** level | add only the **marginal** `bits(g') − bits(g)` |
| **Correlated** attributes (city ↔ salary-band) | joint contribution capped at `max(bits) + 0.5·min(bits)` |

The correlation cap (`configs/correlations.yaml`) is **a stated, conservative
heuristic** — documented as such in the paper.

> Assuming independence would *over-count* identification power in our favour
> (making the system look better than it is). We deliberately don't.

---

## The gate

```
projected_total > budget_B  (default 20 bits, user-configurable)
   → coarsen the offending attribute (city → state) → re-audit
   → coarsening impossible → lane downgrade
```

This is what catches the mosaic: turn 7 is individually innocent, but completes
`{city + employer + condition}`. The arithmetic sees it; a per-message filter
cannot.

---

## Two-phase commit — **critical**

```
ledger_gate   → PROJECT bits  (what would this turn disclose?)
egress        → send to cloud
              → non-200 / timeout → NO COMMIT
ledger_commit → COMMIT  ← only reached on success
```

A network failure must **never** record a phantom disclosure.
[Safety invariant #2](../engineering/03-safety-invariants.md) — enforced by both
edge ordering in `graph.py` **and** two-phase methods in `services/ledger.py`.

---

## Decay

Exponential half-life per attribute class (**default 180 days**), applied **lazily
at read time**.

Rationale: provider retention windows.

> Decay is a **values trade-off, not a proof**. It is user-visible and documented.
> Without it, the budget monotonically fills and the system drifts toward
> local-only for everything — the utility death spiral
> ([limitation #7](../project/04-limitations.md)).

---

## Known limitations

1. **Prevalence estimates are approximations.** The budget is a **calibrated
   heuristic, not a proof**. Say so.
2. **Session-level vs. true exposure.** The ledger models *text* disclosure. The
   provider also links everything via account, IP, and billing identity —
   under-counting true exposure. A text layer cannot fix this
   ([Wall 3](../project/04-limitations.md)).
3. **The ledger is a dossier.** See [encryption](00-encryption.md) and
   [limitation #4](../project/04-limitations.md).

---

## Concurrent work — cite, don't overclaim

**CAMP (2026)** formalizes "Cumulative PII Exposure" — a co-occurrence-graph
version of this idea. **OCELOT (2026)** defines inference-leakage budgets for LLM
agents.

> ⚠️ **We may NOT claim "first multi-turn leakage budgeting."** That claim was true
> in January 2026 and false by April. We claim a **surprisal-calibrated,
> interpretable** formulation and **compare against CAMP's CPE score**.

See [related work](../research/01-related-work.md).

---

## Testing

`tests/services/test_ledger.py`:

- marginal refinement (state → metro adds only the delta)
- correlation cap applied
- decay applied at read time, not write time
- **two-phase: cloud 500 → no record committed**
- gate: projected over budget → coarsen or downgrade, never send

---

## Related pages

- [Schema](03-schema.md)
- [Configuration](../engineering/06-configuration.md)
- [Related work](../research/01-related-work.md)

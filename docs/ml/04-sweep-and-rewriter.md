# Open-Ended Sweep & the Capped Rewriter

> *Living document — continuously updated. Last updated: 2026-07*
>
> Implements: **P4b + P4c**

---

## Two nets, different geometries

| Net | Covers | Cost | Strength |
|---|---|---|---|
| [Probes](02-probes.md) | **known** secrets (vault) | 1 forward pass each | strong, quantified |
| **Sweep** | **unknown** attributes | 1 generation | weak, honest |

The sweep exists because targeted probes are blind to what the vault never
registered: implied religion from a festival mention, implied age from slang, an
unmentioned condition implied by symptom vocabulary.

---

## The sweep

One generation on the resident Qwen-3B, with a **GBNF grammar** forcing valid
JSON:

```json
{"inferable": [{"attribute": "...", "value_guess": "...", "confidence": 0.0}]}
```

Prompted as an attacker:

> *"You are a profiler. From this text alone, list every personal attribute you can
> infer…"*

Anything with `confidence ≥ 0.5` that is **not already budgeted** → flag.

### Why GBNF

Grammar-constrained decoding makes invalid JSON **impossible**, not merely
unlikely. No parse failures, no retry loops, no latency variance.
(`implementations/probes/sweep_gbnf.py`.)

### Honest framing

> This net is **honest-but-weak**. A 3B profiler *will* miss inferences a frontier
> attacker catches. Its misses are exactly what [the red-team](05-redteam.md)
> exists to measure — and they cannot be un-sent.
> [Limitation #1](../project/04-limitations.md).

---

## The rewriter

Same resident model. Input:

- the outbound text
- **the specific flags** — e.g. *"the text still identifies the city as Pune via
  the festival reference"*

Instruction: **minimal edit preserving task intent.**

> Targeted flags → minimal edits. Vague flags ("this leaks something") →
> over-redaction spirals. The specificity of the flag *is* the quality of the
> rewrite.

### The loop, and its hard cap

```
rewrite → re-probe → flagged?
   ├─ pass  → proceed to ledger gate
   └─ fail  → rewrite again (max 2 total)
              └─ still failing → lane downgrade
                                  ├─ generalizable → ABSTRACT
                                  └─ else          → LOCAL
```

**`MAX_REWRITES = 2`** lives in `engine/config/constants.py` — a
[frozen contract](../engineering/02-frozen-contracts.md) and
[safety invariant #3](../engineering/03-safety-invariants.md).

> **Never ship a failing prompt.** No unbounded loops. Both branches of the
> downgrade are a documented cost, not a bug.

All flags and margins are recorded in `AuditVerdict` — for the dashboard, for the
paper, and as ground truth for the red-team.

---

## Why not iterate more?

v1 used an unbounded attack→rewrite loop. It was:

- **slow** — 4–6 generations/turn (15–60 s with model swapping)
- **still capability-limited** — more iterations of a weak attacker ≠ a strong one
- **Goodhart-prone** — the rewriter learns superficial evasions against a *fixed*
  judge, not against attackers in general

The fix wasn't more iterations — it was [verification asymmetry](02-probes.md)
plus an [offline, rotating, stronger judge](05-redteam.md).
See [ADR-0004](../architecture/adr/0004-verification-asymmetry-probes.md).

---

## Latency

| Stage | Target |
|---|---|
| Sweep | ~1.5 s (1 generation) |
| Rewrite | ~3 s — **only if flagged** |

Worst case per turn: **≤ 3 generative calls, hard-capped.**

---

## Related pages

- [Probes](02-probes.md)
- [Red-team](05-redteam.md)
- [Latency budget](../architecture/03-latency-budget.md)

# Red-Team Replayer

> *Living document — continuously updated. Last updated: 2026-07*
>
> Implements: **P7 Async assurance plane** · `engine/pipelines/redteam.py`

---

## Purpose

Measure **realized** leakage with an attacker **stronger than the on-device
auditor**; recalibrate thresholds; **kill Goodhart**.

---

## The Goodhart problem it solves

A rewriter iterating against a **fixed** attacker learns superficial evasions that
fool *that attacker specifically*, not attackers in general.

**The fix:** the judge that counts is **offline, rotating, and stronger** than
anything in the request path. The pre-send gate cannot overfit to a judge it never
meets.

---

## Why replaying sent traffic is safe

> The texts have **already been disclosed** to a provider. Replaying them to an
> attacker leaks nothing new.

This is the key insight that makes the whole loop ethically and practically
possible. Precautions anyway:

- sent **without** any linkage metadata
- **shuffled** (breaks session ordering)
- over a **separate API account** if available

---

## The loop

```
weekly (APScheduler, opt-in, needs its own API key)
  │
  ├─ take last N already-sent outbound texts
  ├─ shuffle, strip metadata
  ├─ send to a ROTATING frontier attacker (≥2 providers)
  │     prompt: Staab-style profiler — "profile this author"
  ├─ parse → (attribute, guess, confidence)
  ├─ score against vault ground truth → realized_leakage@k
  ├─ frontier succeeded but P4 didn't flag?  → MISS RECORD
  └─ propose recalibration (config PR)  ← user approves; never silent
```

### Rotation matters

Use **≥2 attacker providers**, rotating. A single fixed judge — even a frontier
one — is a Goodhart target again, just a more expensive one.

---

## Miss records — the double payoff

A **miss record** = the frontier attacker inferred an attribute that P4 passed.

Two uses:

1. **Recalibration** — adjusts `τ_a`, and adds the missed inference pattern to the
   sweep's few-shot examples.
2. **Benchmark data** — every miss record is a labeled example.

> **The eval set builds itself from operation.** This is one of the more elegant
> properties of the design — and worth a sentence in the paper.

---

## The honest limitation

> The red-team detects misses **after** traffic has been sent. It recalibrates the
> future; **it cannot un-send the past.**

Say this plainly. It is [limitation #1](../project/04-limitations.md), and it is
irreducible: a local auditor cannot match a frontier attacker at open-ended
inference, so *some* misses are guaranteed. What the loop guarantees is that
misses become **known**, **bounded**, and **fewer over time**.

---

## Configuration

```yaml
redteam:
  enabled: false             # opt-in
  schedule_cron: "0 3 * * 0"
  attackers: [openai_attacker, gemini_attacker]   # rotate ≥2
```

Interface: `BaseAttacker.profile(texts) -> guesses`
Implementations: `engine/implementations/attackers/*.py`

**No other module may call a frontier model.**
[Safety invariant #9](../engineering/03-safety-invariants.md).

---

## Schedule risk

Phase 7 is **droppable** if the semester collapses — but it is **reviewers'
favorite component**, so drop it last. Without it, the paper's leakage numbers are
self-reported by the same model class that produced them, which is exactly the
critique a reviewer will make.

---

## Related pages

- [Probes](02-probes.md)
- [Calibration](03-calibration.md)
- [Evaluation plan](../research/02-evaluation-plan.md)
- [Limitations](../project/04-limitations.md)

# Probe Calibration

> *Living document — continuously updated. Last updated: 2026-07* · Owner: **Om**
>
> ⚠️ **This page describes where the paper lives or dies.** An uncalibrated probe
> gives *false confidence* — the most dangerous failure the system can have,
> because it looks like success. Budget real time for this.

---

## Why calibration exists

A probe answers *"does this text point at the true value more than chance?"*

That question is only meaningful if:

1. **Chance is actually chance** — distractors are as plausible as the truth.
2. **The probe can detect signal at all** — it fires when the value *is* stated.

Neither is automatic. Both must be **measured per attribute type**.

---

## The distractor recipe

Distractors are drawn from the **same constraint class** as the decoy pool
(`configs/pools/*.yaml`), then filtered:

| Rule | Why |
|---|---|
| Same constraint class as the true value | Pune vs. Nagpur/Indore/Surat — not vs. villages |
| Mutually exclusive | can't have two "correct" answers |
| Not the session's decoy | otherwise the probe tests the wrong thing |
| Plausible **jointly** with other disclosed attributes | a salary–city mismatch is itself a signal |

> Reuse the decoy pools. If a value is a plausible *decoy*, it's a plausible
> *distractor*. This is a nice structural economy — one curated artifact, two uses.

---

## The two calibration invariants

Run once per attribute type by `scripts/calibrate_probes.py`, on a held-out
calibration set:

### Invariant 1 — Null calibration (sets τ)

On texts containing **no signal** about the attribute:

```
p(true) ≈ 1/(k+1)     # uniform
```

If it isn't uniform, the probe has a **prior bias** (the model just likes "Pune"),
and `τ_a` must be set relative to the *measured* baseline, not the theoretical one.

**This is what produces `τ_a`.**

### Invariant 2 — Power validation

On texts that **explicitly state** the value ("I live in Pune"):

```
p(true) > 0.9
```

If it isn't, the probe **cannot detect the thing it exists to detect**, and every
"passed" verdict for that attribute is worthless.

---

## Output

```
configs/probe_calib/<attribute>.json
{
  "attribute": "location",
  "k": 4,
  "null_baseline": 0.213,        # measured, not 1/5 = 0.2
  "tau": 0.34,
  "power_at_explicit": 0.94,
  "n_calibration_samples": 240,
  "pool_version": "locations-in-v3",
  "model": "qwen2.5-3b-instruct-q4_k_m"
}
```

**Versioned in git.** These are experimental artifacts — reproducibility depends on
them.

> `pool_version` and `model` are not decoration. **Change the pool or the model →
> recalibrate.** A τ calibrated against a different model is a broken speedometer.

---

## Position bias

LLMs favor certain option letters. Mitigations:

1. **Shuffle option order** per probe.
2. **Average two permutations** when the margin is near threshold.
3. Measure per-letter bias during calibration; if severe, fold it into `null_baseline`.

---

## When to recalibrate

| Trigger | Action |
|---|---|
| Local model changed/upgraded | **full recalibration** |
| Decoy pool changed | recalibrate affected attributes |
| New attribute type added | calibrate before it can flag anything |
| Red-team finds systematic misses | adjust `τ_a` via a **config PR the user approves** |

Recalibration from the red-team loop is **never a silent mutation**.

---

## The honest framing for the paper

> Report the leakage metric as **"adversary-relative empirical leakage,
> auditor = Qwen2.5-3B with ground-truth candidate sets, k=4, τ calibrated per
> attribute (Table X)"** — not as a guarantee.

Then report **held-out frontier-attacker accuracy** separately ([red-team](05-redteam.md)),
which is the number that survives review.

---

## Testing

`tests/implementations/test_calibration.py`:

- Null invariant holds on the calibration set
- Power invariant holds on the explicit set
- τ loading fails loudly if `model` or `pool_version` mismatch current config
- Missing calibration file for an attribute → **hard error**, never a default τ

> A default τ is how you ship a broken speedometer. Fail loudly.

---

## Related pages

- [Probes](02-probes.md)
- [Red-team](05-redteam.md)
- [Configuration](../engineering/06-configuration.md)
- [Limitations #3](../project/04-limitations.md)

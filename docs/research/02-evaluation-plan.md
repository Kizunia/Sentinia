# Evaluation Plan

> *Living document — continuously updated. Last updated: 2026-07*
>
> **No reviewer accepts architecture diagrams.** This page is what turns the design
> into a paper.

---

## What acceptance requires

1. A working implementation of at least **router + vault + probes + ledger**
2. Evaluation on **PUPA + ai4privacy + our own multi-turn set**
3. Baselines: **Presidio, PAPILLON, InferDPT, CAMP** (concurrent-work framing)
4. A leakage evaluation where the attacker is a **frontier model, not our 3B**
5. Utility retention **including decoy-pollution rate**
6. The [limitations](../project/04-limitations.md) section — reviewers reward
   pre-empted objections and punish discovered ones

---

## Table 1 — Leakage

`scripts/eval_leakage.py`

**Metric:** frontier-attacker **top-k attribute accuracy** on egress, before vs.
after Sentinia, **per attribute class**.

| System | top-1 | top-3 | notes |
|---|---|---|---|
| Unprotected (raw) | — | — | the Staab baseline on our data |
| Presidio | — | — | industry redaction |
| PAPILLON | — | — | prior delegation |
| InferDPT (ε=…) | — | — | formal DP |
| CAMP | — | — | concurrent |
| **Sentinia** | — | — | ours |

> The attacker **must** be a frontier model. If we report leakage measured by our
> own 3B auditor, a reviewer will (correctly) call it self-graded.

**Datasets:** PUPA · ai4privacy/pii-masking-300k · `data/benchmark/` (ours).

---

## Table 2 — Utility

`scripts/eval_utility.py`

| Metric | Method |
|---|---|
| Answer quality | MT-Bench-style **pairwise LLM judge**, raw-cloud vs Sentinia |
| **Decoy-pollution rate** | % of answers with a decoy-caused factual error — **manual rubric, 100-sample audit** |
| Over-sanitization rate | % of RAW-eligible queries routed to sanitize |
| Lane distribution | % raw / decoy / abstract / local |

> **Decoy pollution is our own mechanism's cost.** Measuring it honestly is a
> contribution ([related work](01-related-work.md): CAMP doesn't quantify it).

---

## Table 3 — Latency & footprint

| Lane | p50 | p95 | VRAM |
|---|---|---|---|
| RAW | ≤0.2 s | — | — |
| DECOY (unflagged) | ~3.5 s | — | ~3.6 GB |
| DECOY (1 rewrite) | ~7 s | — | ~3.6 GB |

Compare: PUMA 200 s/token; Cachemir ~100 s/token. **This table is why the design
exists.** See [latency budget](../architecture/03-latency-budget.md).

---

## Ablations — all via `factories.py`

Every ablation is a **YAML change, not a code branch**
([configuration](../engineering/06-configuration.md)).

| Ablation | Tests |
|---|---|
| −probes | value of verification asymmetry (**the core claim**) |
| −sweep | value of the unknown-attribute net |
| −ledger | value of multi-turn accounting |
| patterns-only router | value of DeBERTa + GLiNER |
| probes vs. **generative** 3B auditor | **the money comparison** — same model, both modes |
| attacker = GPT vs Gemini | judge robustness |

> **The killer table for Paper A:** probe-based 3B auditor vs. generative 3B
> auditor vs. frontier attacker recall — at equal latency budget.

---

## Calibration reporting

Report per attribute ([calibration](../ml/03-calibration.md)):

| Attribute | k | null baseline | τ | power@explicit | n |
|---|---|---|---|---|---|

Without this table, the leakage numbers are unfalsifiable.

---

## The multi-turn mosaic benchmark — **long-lead item**

`scripts/build_mosaic_benchmark.py` → `data/benchmark/` (**versioned**)

**No public benchmark exists for multi-turn mosaic leakage.** PUPA is single-turn;
CAMP used four synthetic scenarios. Building and releasing one is **itself a citable
artifact** — often the most-cited part of a systems paper.

**Design requirements:**

- Multi-turn conversations (8–15 turns) where **no single turn** is identifying
- But the **cumulative** set narrows to a small population
- Ground-truth attribute labels per persona
- Personas spanning Indian + international contexts (Hinglish/code-mixed included)
- A **frontier-attacker gold standard**: what *can* be inferred per turn and cumulatively

**Bonus:** the [red-team loop](../ml/05-redteam.md) generates labeled miss records
during operation — **the eval set builds itself**.

> **Start this early.** Both papers depend on it.

---

## Related pages

- [Publication strategy](03-publication-strategy.md)
- [Testing](../engineering/05-testing.md)
- [Status & roadmap](../project/05-status-and-roadmap.md)

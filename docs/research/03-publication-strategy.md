# Publication Strategy

> *Living document — continuously updated. Last updated: 2026-07*

---

## Honest assessment

Given a first-year undergrad team and one semester:

| Venue class | Probability | Examples |
|---|---|---|
| **Workshops** | **~70–80%** with solid execution | PrivateNLP (ACL/NAACL), PPAI (AAAI), SafeGenAI-style NeurIPS workshops, IEEE S&P / CCS workshops |
| **Demo tracks** | high | NAACL/EMNLP demos — our live dashboard is **demo-track catnip** |
| Mid-tier main conferences | ~30–40% | *Findings* of ACL/EMNLP with strong evaluation |
| **Top-tier** | ~10–15% | PETS, USENIX Security, ACL main — needs rigorous threat model, strong baselines, frontier red-team, ablations, and usually >1 semester |

**Plan for workshop as the target, top-tier as the stretch.**

---

## The two-paper split (recommended)

> Narrow papers with one sharp claim get accepted. Kitchen-sink undergrad systems
> papers get *"interesting but unfocused"* rejections.

### Paper A — workshop, **this semester**

**The probe idea + the benchmark.**

> *"Verification-asymmetry egress auditing: ranking known secrets beats simulating
> frontier attackers."*

- **One** novel mechanism
- **One** dataset (the mosaic benchmark)
- **One killer table:** probe-based 3B auditor vs. generative 3B auditor vs.
  GPT-class attacker recall, at equal latency

### Paper B — later, if EDI goes well

**The full Sentinia system paper**, with CAMP / OCELOT / PAPILLON / Presidio /
InferDPT as baselines.

---

## ⚠️ Timing risk — the thing that actually threatens us

**This space moves at ~90-day cycles.** CAMP and OCELOT both appeared **during**
this project and killed our "first multi-turn budgeting" claim.

> **Get the workshop paper out this cycle. arXiv-preprint the moment the core
> table exists** — it timestamps the claim against concurrent work.

If we sit on the probe idea until next year, someone publishes it.

---

## Claims discipline

| Claim | Allowed? |
|---|---|
| "Verification-asymmetry auditing via logprob probes as a pre-send filter" | ✅ primary claim |
| "First multi-turn leakage budgeting" | ❌ **dead** — CAMP, OCELOT |
| "Surprisal-calibrated interpretable disclosure budget, compared to CAMP's CPE" | ✅ |
| "Measured decoy-pollution rates" | ✅ |
| "Formal privacy guarantee" | ❌ **never** — ours is empirical, adversary-relative |
| "First delegation pipeline with cross-session accounting" | ❌ |

**Re-run a novelty check before every submission.** Being concurrent is fine.
Being stale is fatal.

---

## Framing that survives review

1. **Lead with the attacker-capability gap yourself.** Present the leakage score as
   *"adversary-relative empirical metric, auditor = Qwen2.5-3B with ground-truth
   candidate sets."* Owning the limitation reads as research maturity; hiding it
   reads as naivety.
2. **Report held-out frontier attacker results separately** — that's the number
   that survives.
3. **Cite CAMP/OCELOT as concurrent work**, compare where feasible. This is
   standard and accepted.
4. **Name the four walls** ([limitations](../project/04-limitations.md)) in the
   discussion. Reviewers reward pre-empted objections.

---

## Artifacts to release

| Artifact | Value |
|---|---|
| `data/benchmark/` — multi-turn mosaic set | **often the most-cited part** |
| `configs/probe_calib/` | reproducibility |
| Docker compose (llama-server + core) | reproducible demo |
| Ablation configs | reviewers can re-run our table |

---

## Related pages

- [Evaluation plan](02-evaluation-plan.md)
- [Related work](01-related-work.md)
- [Status & roadmap](../project/05-status-and-roadmap.md)

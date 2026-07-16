# Threat Model

> *Living document — continuously updated. Last updated: 2026-07*
>
> Every claim Sentinia makes is relative to this page. **Nothing here is hidden in
> the paper** — we state our scope before a reviewer finds it.

---

## The adversary

**Honest-but-curious cloud provider.** It follows the protocol (returns correct
answers) but **logs and analyzes everything sent to it**, including via
frontier-scale inference.

This is not paranoia. Staab et al. (ICLR 2024) demonstrated LLMs infer personal
attributes — location, income, sex — from ordinary text at up to **~85% top-1 /
~95% top-3** accuracy, at ~100× lower cost and ~240× less time than human
profilers. And **text anonymization and model alignment are currently ineffective
defenses.**

### Adversary capabilities

| Capability | Assumed? |
|---|---|
| Read every prompt sent | ✅ yes |
| Store prompts indefinitely | ✅ yes |
| Run frontier attribute-inference on them | ✅ yes |
| Link all requests from one account | ✅ yes |
| Correlate across sessions and time | ✅ yes |
| Know that Sentinia exists and how it works | ✅ yes (**no security through obscurity**) |
| Return maliciously crafted responses | ✅ yes (→ invariant #5) |
| Modify our local code / models | ❌ no |
| Access the local device | ❌ no |

---

## What we protect

| Asset | Protected against |
|---|---|
| Explicit PII in prompts | egress to provider |
| **Inferable attributes** (location, income, health…) | frontier inference on egress |
| **Cumulative profile** across turns/sessions | mosaic aggregation |
| Real values in responses | never leave local re-hydration |
| Credentials | **never sent at all** |

---

## In scope

- Text prompts and responses
- Any black-box chat-completion API (OpenAI, Gemini, Claude, Groq)
- Single-user, single-machine deployment
- Interactive latency on consumer hardware (RTX 3050 6 GB)

## Out of scope — stated, not hidden

| Excluded | Why | Ref |
|---|---|---|
| **Account / IP / billing linkage** | a text layer cannot fix identity-level linkage; needs anonymous credentials, per-persona accounts, mixnets | [Wall 3](../project/04-limitations.md) |
| **Device compromise** | malware running as the user while Sentinia runs holds the key in memory | [encryption](../storage/00-encryption.md) |
| **Malicious local models** | we trust our own weights | — |
| **Stylometry (raw lane)** | writing style leaks; sanitize-lane traffic is style-laundered for free (the rewriter's voice goes out), raw lane is not | [limitation #6](../project/04-limitations.md) |
| **Timing / length side channels** | metadata, not text | [limitation #6](../project/04-limitations.md) |
| **Images / audio / screenshots** | text layer only | scope |
| **Provider-side changes (TEEs)** | violates the unilateral-deployability constraint | [Wall 1](../project/04-limitations.md) |

---

## Guarantee — stated honestly

> Sentinia provides an **empirical, adversary-relative** reduction in inferable
> attributes, **not a formal guarantee**.

The metric:

- **Per-turn:** probe margin — `p(true) − 1/(k+1)` against a calibrated auditor
- **Cumulative:** bits-of-identity per provider
- **Validation:** held-out **frontier** attacker top-k accuracy ([red-team](../ml/05-redteam.md))

We chose empirical-with-utility over formal-without-utility. The no-free-lunch
result says there is no third option at the text layer.

**Pseudonymized data is still "personal data" under GDPR/DPDP.** Sentinia improves
privacy; it does **not** confer legal anonymity. Say this in the paper.

---

## Non-goals

- We do not claim to defeat a provider that colludes with our device.
- We do not claim formal DP.
- We do not claim the user is anonymous — only that the **text** discloses less.

---

## Related pages

- [Problem statement](../project/01-problem-statement.md)
- [Limitations](../project/04-limitations.md)
- [Safety invariants](../engineering/03-safety-invariants.md)

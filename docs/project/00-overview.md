# Project Overview

> *Living document — continuously updated. Last updated: 2026-07 · Status: architecture converged, implementation starting.*

---

## What Sentinia is

A **local proxy** that sits between any chat client and any cloud LLM API. It
lets you use frontier cloud models while controlling what those providers can
learn about you.

```
You ──► your chat app ──► Sentinia (localhost) ──► OpenAI / Gemini / Claude / Groq
                              │
                     everything sensitive
                        stays this side
```

The client points its `base_url` at `http://localhost:8776/v1` and needs **zero
other changes** — Sentinia speaks the OpenAI API format.

## The core idea, in one paragraph

You cannot stop a frontier model from reasoning about whatever you send it. So
the layer's job is to control **what crosses the wire**: send enough for the
cloud to do the intelligent work, send it in a form that looks natural (so
nothing signals "redacted here"), verify *before sending* that the text doesn't
betray your known secrets, keep arithmetic on the cumulative story you've told
the provider over time, and reassemble the truth locally.

Every design decision follows from one asymmetry:

> **The defender knows the ground truth. The attacker doesn't.**
> So defense can be *verification* (easy, small-model-feasible) while attack
> requires *discovery* (hard, frontier-scale).

## Why it matters

Frontier models can infer personal attributes (location, income, sex) from
ordinary text at up to ~85% top-1 accuracy — far beyond the PII you explicitly
type. Existing defenses either:

- redact only explicit PII (useless against inference), or
- add noise and destroy the answer (differential privacy), or
- use cryptography and destroy the latency (~200 s/token), or
- require the provider to cooperate (TEEs).

Sentinia is the only approach in the **client-side, unilateral, interactive,
consumer-hardware** corner of the design space.

## What makes it novel (the research claims)

1. **Verification-asymmetry auditing** — the novel core. Instead of a weak local
   model trying to *out-think* a frontier attacker, we only *verify* against
   secrets we already know, via single-forward-pass MCQ logprob probes.
2. **Bits-of-identity ledger** — per-provider, cross-session cumulative
   disclosure budgeting using surprisal over attribute hierarchies.
3. **Decoy delegation with measured pollution** — format-preserving surrogates
   instead of placeholders, with the utility cost actually quantified.

See [`../research/01-related-work.md`](../research/01-related-work.md) for how these
differ from PAPILLON, CAMP, OCELOT, InferDPT and Presidio.

## Scope

**In scope:** text prompts and responses; any black-box chat-completion API;
single-user, single-machine deployment; interactive latency.

**Out of scope (documented, not hidden):** account/IP/billing metadata linkage;
device compromise; malicious local models; images/audio; provider-side changes.

## Honest self-assessment

Our own convergence analysis scores the design at **≈78/100** against the ideal
("frontier capability, zero disclosure, instant, free"). The missing ~22 points
are structural and named explicitly in
[`04-limitations.md`](04-limitations.md). Knowing precisely which points are
unreachable — and why — is what makes this research rather than a demo.

## Current status

See [`05-status-and-roadmap.md`](05-status-and-roadmap.md) — that page is the
single source of truth for what exists vs. what is planned.

---

## Related pages

- [Problem statement](01-problem-statement.md)
- [Solution walkthrough](02-solution.md)
- [Glossary](03-glossary.md) ← read this before the architecture docs
- [High-level architecture](../architecture/00-high-level.md)

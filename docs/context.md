# Sentinia — project context

> **This file used to be the monolithic project spec. It has been split into the
> structured, per-topic documentation tree under `docs/`.**
>
> The tree is now the **single, living source of truth** (see
> [`docs/README.md`](README.md)). This page is only a redirect + one-screen
> summary so that old links and tools that expected `docs/context.md` still land
> somewhere useful. **Do not add detail here** — put it in the authoritative
> page and link to it. If this page and a tree page disagree, the tree wins.
>
> *Last updated: 2026-07 · Status: redirect stub*

---

## What Sentinia is (30 seconds)

A local, client-side privacy proxy between any chat client and any cloud LLM
API. Each user turn is routed through one of four lanes
(`RAW` / `DECOY` / `ABSTRACT` / `LOCAL`); sensitive entities are replaced with
format-preserving decoys; outbound text is **verified before sending** against
the user's known secrets via logprob probes; cumulative disclosure is tracked in
a bits-of-identity ledger; and real values are re-hydrated into the response
locally. The cloud gets enough to do intelligent work; it never gets the user's
real data profile.

**Mental model:** control *what crosses the wire*; verify against ground truth
(which only the defender has); account for the mosaic over time.

**Novel research core:** verification-asymmetry auditing — single-forward-pass
MCQ logprob probes. Owner: Om. Assistants scaffold/test/review; do not redesign.

EDI semester project · 4-person team · VIT Pune · 2026.

---

## Start here

New to the project? Read [`README.md`](README.md), then follow its "Where to
start" path (`project/00-overview.md` → `project/02-solution.md` →
`architecture/00-high-level.md` → `team/00-onboarding.md`).

About to write code? Read, in order:
[`engineering/00-project-structure.md`](engineering/00-project-structure.md) →
[`engineering/01-modular-architecture.md`](engineering/01-modular-architecture.md) →
[`engineering/03-safety-invariants.md`](engineering/03-safety-invariants.md)
(the last is non-negotiable).

---

## Where the old sections went

| Was in this monolith | Now authoritative at |
|---|---|
| Problem / solution / one-liner | [`project/01-problem-statement.md`](project/01-problem-statement.md), [`project/02-solution.md`](project/02-solution.md), [`project/00-overview.md`](project/00-overview.md) |
| Threat model & scope | [`research/00-threat-model.md`](research/00-threat-model.md), [`project/04-limitations.md`](project/04-limitations.md) |
| Research contributions & related work | [`ml/02-probes.md`](ml/02-probes.md), [`storage/02-ledger.md`](storage/02-ledger.md), [`research/01-related-work.md`](research/01-related-work.md), [`research/03-publication-strategy.md`](research/03-publication-strategy.md) |
| The four lanes | [`architecture/00-high-level.md`](architecture/00-high-level.md) |
| Seven planes → services | [`architecture/00-high-level.md`](architecture/00-high-level.md), [`architecture/02-low-level-planes.md`](architecture/02-low-level-planes.md) |
| Request lifecycle | [`architecture/01-request-lifecycle.md`](architecture/01-request-lifecycle.md) |
| Tech stack (fixed decisions) | [`README.md`](README.md) "Quick facts", [`ml/00-local-model-host.md`](ml/00-local-model-host.md), [`ml/01-router.md`](ml/01-router.md), [`storage/00-encryption.md`](storage/00-encryption.md) |
| Repository structure | [`engineering/00-project-structure.md`](engineering/00-project-structure.md) |
| Dependency direction | [`engineering/00-project-structure.md`](engineering/00-project-structure.md), [`engineering/01-modular-architecture.md`](engineering/01-modular-architecture.md) |
| Safety invariants | [`engineering/03-safety-invariants.md`](engineering/03-safety-invariants.md) |
| MCQ probe algorithm | [`ml/02-probes.md`](ml/02-probes.md), [`ml/03-calibration.md`](ml/03-calibration.md) |
| Sweep & rewriter | [`ml/04-sweep-and-rewriter.md`](ml/04-sweep-and-rewriter.md) |
| Decoy generation | [`storage/01-vault.md`](storage/01-vault.md) |
| Bits ledger | [`storage/02-ledger.md`](storage/02-ledger.md) |
| Streaming re-hydration & aggregation | [`fastapi/01-streaming.md`](fastapi/01-streaming.md), [`architecture/02-low-level-planes.md`](architecture/02-low-level-planes.md) |
| Proxy / sessions / errors | [`fastapi/00-proxy-api.md`](fastapi/00-proxy-api.md), [`fastapi/02-sessions.md`](fastapi/02-sessions.md), [`fastapi/03-error-handling.md`](fastapi/03-error-handling.md) |
| Red-team pipeline | [`ml/05-redteam.md`](ml/05-redteam.md) |
| Latency budget | [`architecture/03-latency-budget.md`](architecture/03-latency-budget.md) |
| Evaluation plan | [`research/02-evaluation-plan.md`](research/02-evaluation-plan.md) |
| Storage schema & encryption | [`storage/03-schema.md`](storage/03-schema.md), [`storage/00-encryption.md`](storage/00-encryption.md) |
| Frozen data contracts | [`engineering/02-frozen-contracts.md`](engineering/02-frozen-contracts.md) |
| Build order & ownership | [`project/05-status-and-roadmap.md`](project/05-status-and-roadmap.md), [`team/01-ownership.md`](team/01-ownership.md) |
| Conventions / testing / git / config | [`engineering/04-git-workflow.md`](engineering/04-git-workflow.md), [`engineering/05-testing.md`](engineering/05-testing.md), [`engineering/06-configuration.md`](engineering/06-configuration.md) |
| Current status | [`project/05-status-and-roadmap.md`](project/05-status-and-roadmap.md) |
| ADRs (design decisions) | [`architecture/adr/`](architecture/adr/) |
| Glossary | [`project/03-glossary.md`](project/03-glossary.md) |

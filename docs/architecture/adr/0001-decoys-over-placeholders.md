# ADR-0001 — Decoys over placeholders

Status: Accepted
Date: 2026-07
Deciders: team

## Context

The v1 design replaced sensitive entities with typed placeholders like
`[PERSON_1, male, 19]`. Three problems emerged:

1. Cloud models mangle placeholders (possessives, inflection, paraphrase,
   translation) → re-hydration by string replacement becomes brittle.
2. Placeholders **scream "something is hidden here"** — the provider learns that
   redaction occurred, and roughly where.
3. Typed placeholders *are themselves attribute disclosure* — exactly the data
   Staab-style attacks infer.

## Decision

Replace entities with **format-preserving, type-and-constraint-matched decoys**:
"Om" → "Rahul", "Pune" → a same-class metro, "₹47,000" → "₹52,000".

Decoys are chosen deterministically per user+entity via
`HMAC(user_key, entity_id)`, from curated same-class pools, rejecting
statistically implausible pairings.

## Consequences

**Good**
- The cloud inflects decoys naturally → re-hydration becomes robust dictionary
  substitution.
- **Plausible deniability**: the provider can't tell sanitization happened, or
  which entities were real.
- Task semantics survive (a city behaves like a city; magnitudes transfer).

**Bad**
- Introduces **decoy pollution**: answers correct for the decoy, wrong for the
  real value. Mitigated by the value-dependence detector + local numeric
  recompute — but not eliminated. This is a named limitation and a headline
  evaluation metric.
- Requires curated pools and plausibility checks (real work, `scripts/build_pools.py`).

## Alternatives considered

- **Presidio-style placeholders** — rejected: brittle, detectable, still leaks types.
- **Deletion/blackout** — rejected: destroys task semantics entirely.
- **DP noise (InferDPT)** — rejected: proven no-free-lunch utility collapse.

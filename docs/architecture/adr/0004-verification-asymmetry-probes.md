# ADR-0004 — Verification-asymmetry probes over adversarial rewrite loops

Status: Accepted
Date: 2026-07
Deciders: team

## Context

The standing objection to any local privacy auditor: **your 3B auditor pretends
to be a frontier attacker and can't be.** An attacker solves *open-ended
inference* ("deduce anything about the author") — genuinely frontier-scale.

The v1 design answered this with an iterative attack→rewrite→attack loop, which
was (a) slow (4–6 generations/turn) and (b) still capability-limited, and (c)
Goodhart-prone against a fixed judge.

## Decision

**Reframe the defender's job.** The defender *knows the ground truth* (vault +
ledger hold the user's real attributes). So it doesn't need inference — it needs
**targeted verification**: *"does this text elevate the posterior of Pune
specifically?"*

Implementation: **masked-candidate MCQ logprob probes.** For each protected
attribute, build `{true value + k same-class distractors}`, format as a 5-option
multiple-choice question, request **one token with logprobs**, softmax over
option-letter logits. Flag if `p(true) > τ_a` or rank-1 with margin > δ.

Retain the open-ended sweep as a complementary coarse net for *unknown* attributes.
Add an **offline frontier red-team** to measure realized leakage and recalibrate τ.

## Consequences

**Good**
- The capability gap shrinks from *"3B must out-think GPT-class"* to *"3B must
  rank k candidates"* — which small models demonstrably do.
- **One forward pass per attribute**, all batched → 0.3–0.8 s, cheap enough to run
  every turn.
- Produces a **quantitative margin** — the paper's metric and the dashboard number.
- Goodhart is killed by an offline, rotating, stronger judge.

**Bad**
- **Probes only cover known secrets** — the unknown-unknowns hole remains (named
  limitation #1).
- **Distractor quality determines probe validity.** Bad distractors → false
  confidence. Requires a calibration harness (`scripts/calibrate_probes.py`) —
  this is where the contribution lives or dies.
- Position bias in MCQ options must be handled (shuffle + average permutations).

## Alternatives considered

- **Iterative adversarial rewriting** — rejected: 4–6 generations/turn, still
  capability-limited, Goodhart-prone.
- **Cloud-hosted auditor** — rejected: reintroduces the trust problem.
- **Formal DP** — rejected: proven utility collapse (no-free-lunch).

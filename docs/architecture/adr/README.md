# Architecture Decision Records (ADRs)

> *Living directory — continuously updated.*

An ADR captures **one significant decision**: the context, the choice, and the
consequences. They are append-only history: superseded ADRs stay, marked
`Superseded by ADR-XXXX`.

## When you must write one

- Adding or replacing an external dependency
- Changing anything in `engine/models/` (frozen contracts)
- Changing a safety invariant
- Changing a model, threshold policy, or lane definition
- Any decision a future teammate would otherwise ask "why on earth is this like this?"

## Format

```markdown
# ADR-XXXX — Title
Status: Proposed | Accepted | Superseded by ADR-YYYY
Date: YYYY-MM-DD
Deciders: names

## Context
What forced the decision.

## Decision
What we chose.

## Consequences
Good, bad, and what it costs us.

## Alternatives considered
What we rejected and why.
```

## Index

| ADR | Title | Status |
|---|---|---|
| [0001](0001-decoys-over-placeholders.md) | Decoys over placeholders | Accepted |
| [0002](0002-classifiers-not-llms.md) | Classifiers, not LLMs, at the gate | Accepted |
| [0003](0003-openai-compatible-proxy.md) | OpenAI-compatible proxy as the front door | Accepted |
| [0004](0004-verification-asymmetry-probes.md) | Verification-asymmetry probes over adversarial loops | Accepted |

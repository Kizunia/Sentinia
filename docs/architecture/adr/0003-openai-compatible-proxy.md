# ADR-0003 — OpenAI-compatible proxy as the front door

Status: Accepted
Date: 2026-07
Deciders: team

## Context

Sentinia must be adoptable. A bespoke SDK or custom protocol means every client
needs integration work — and for a semester project, means we'd have to build our
own chat UI just to demo it.

## Decision

Expose `POST /v1/chat/completions` (plus `GET /v1/models`) speaking the **OpenAI
wire format**, on `http://localhost:8776/v1`. Clients change only `base_url`.

Sentinia-native endpoints live under `/sentinia/*` and don't pollute the
compatible surface.

## Consequences

**Good**
- **Zero client-side changes.** Any existing chat app, script, or agent works.
- The demo is trivially convincing: point a real app at it live.
- It's the product/startup story: a drop-in privacy SDK, not an app.
- Provider-agnostic by construction (adapters behind `BaseCloudProvider`).

**Bad**
- We must faithfully implement OpenAI's schema quirks, including SSE streaming
  and error shapes.
- Some provider-specific features (native tool formats) may not map cleanly.
  Acceptable: out of scope for the semester.

## Alternatives considered

- **Custom SDK** — rejected: adoption cost, and we'd have to build a client.
- **Browser extension** — rejected: fragile, per-site work, no API coverage.

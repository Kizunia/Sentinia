# Onboarding

> *Living document — continuously updated. Last updated: 2026-07*
>
> Welcome. This page gets you from zero to your first PR.

---

## Day 1 — Understand what we're building

Read, in this order (~90 minutes):

1. [`project/00-overview.md`](../project/00-overview.md) — what Sentinia is
2. [`project/01-problem-statement.md`](../project/01-problem-statement.md) — why it's hard
3. [`project/02-solution.md`](../project/02-solution.md) — the query walkthrough ← **the best single explanation**
4. [`project/03-glossary.md`](../project/03-glossary.md) — every term in the codebase
5. [`project/04-limitations.md`](../project/04-limitations.md) — **read this too**; half our value is knowing what we don't solve

**Checkpoint:** you can explain, out loud, *"the defender knows the ground truth,
so defense is verification, not discovery"* — and why that makes a 3B model enough.

---

## Day 2 — Understand how it's built

6. [`architecture/00-high-level.md`](../architecture/00-high-level.md) — planes & lanes
7. [`architecture/01-request-lifecycle.md`](../architecture/01-request-lifecycle.md) — the LangGraph state machine
8. [`engineering/00-project-structure.md`](../engineering/00-project-structure.md) — the tree
9. [`engineering/01-modular-architecture.md`](../engineering/01-modular-architecture.md) — the org standard
10. [`engineering/03-safety-invariants.md`](../engineering/03-safety-invariants.md) — ⚠️ **non-negotiable**
11. [`architecture/adr/`](../architecture/adr/) — the four big decisions and *why*

**Checkpoint:** you know why the router is a classifier and not an LLM, and why
nothing is ever loaded/unloaded per request.

---

## Day 3 — Set up

```bash
git clone <repo> && cd sentinia
cp .env.example .env            # add your provider API key

# bring up llama-server + core
docker compose -f docker/compose.yml up -d

# python env
python3.11 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# verify
pytest
python -m client.proxy_api        # → http://localhost:8776/v1
```

Smoke test:

```python
from openai import OpenAI
c = OpenAI(base_url="http://localhost:8776/v1", api_key="test")
r = c.chat.completions.create(model="gpt-4o-mini",
        messages=[{"role":"user","content":"explain B-trees"}])
# check the response headers: X-Sentinia-Lane should be "raw"
```

---

## Day 4–5 — Your first contribution

1. Read [`engineering/04-git-workflow.md`](../engineering/04-git-workflow.md)
2. Pick an Issue labeled `good-first-issue`, assign it to yourself
3. Branch from latest `main`: `feat/<short-description>`
4. Read the doc for **your plane** (see [ownership](01-ownership.md))
5. Write the test first where you can
6. PR: **what changed / why / how to test** + the safety-invariant checklist

---

## The rules that catch new people out

| Rule | Where |
|---|---|
| **Docs ship with code** — a behaviour change without a doc update is an incomplete PR | [git workflow](../engineering/04-git-workflow.md) |
| **`engine/models/` is frozen** — changes are API changes, tag the team | [frozen contracts](../engineering/02-frozen-contracts.md) |
| **No external imports in `services/`** — CI enforces it | [safety #8](../engineering/03-safety-invariants.md) |
| **No cloud calls outside the adapters** — no telemetry, ever | [safety #9](../engineering/03-safety-invariants.md) |
| **Never log raw values** — types only, including in exceptions | [safety #4](../engineering/03-safety-invariants.md) |
| **Structural decisions need an ADR *before* implementation** | [ADRs](../architecture/adr/) |

---

## If you're new to the tech

That's expected. See [`02-learning-path.md`](02-learning-path.md) — it maps every
technology to what you actually need to know and where to learn it.

**You do not need to learn everything before starting.** You need Tier 0 + Tier 1,
then learn each layer as the build reaches it.

---

## Related pages

- [Ownership](01-ownership.md)
- [Learning path](02-learning-path.md)
- [Status & roadmap](../project/05-status-and-roadmap.md)

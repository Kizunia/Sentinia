# Ownership Map

> *Living document — continuously updated. Last updated: 2026-07*

---

## Team

3 execution + 1 light-work.

| Dev | Owns | Docs to master | First deliverable |
|---|---|---|---|
| **A** | `services/routing.py`, `value_dependence.py`, `ledger.py`, `scripts/train_router.py` | [router](../ml/01-router.md), [ledger](../storage/02-ledger.md) | proxy passes golden-set routing |
| **B** | `services/vault.py`, `rehydration.py`, `aggregation.py`, `implementations/decoys/` | [vault](../storage/01-vault.md), [streaming](../fastapi/01-streaming.md) | decoy round-trip demo (**milestone 1**) |
| **C (Om)** | `services/audit.py`, `calibration.py`, `local_answer.py`, `implementations/probes/`, `pipelines/redteam.py` | [probes](../ml/02-probes.md), [calibration](../ml/03-calibration.md), [red-team](../ml/05-redteam.md) | calibrated MCQ probe + margin metric |
| **D (light)** | `client/dashboard/`, `client/cli/`, `configs/`, `docs/`, ADRs, `scripts/build_pools.py` | [configuration](../engineering/06-configuration.md) | bits meter live on WS events |

**Shared / frozen** (week-1 contract review, team approval to change):
`engine/models/`, `engine/factories.py`, `shared/logger.py`,
`engine/config/constants.py`.

---

## Rules of ownership

- A branch belongs to the contributor assigned to the Issue. **Collaborate via PRs,
  not direct edits.**
- Owning a module means owning its **docs**, its **tests**, and its **invariants** —
  not just its code.
- Touching someone else's plane? Open an Issue and tag them first.
- Touching a **frozen contract**? Tag the whole team; flag as breaking.

---

## The research core

> `services/audit.py`, `services/calibration.py`, and `implementations/probes/`
> are **Om's hand-built research core** — the project's primary contribution.

**For AI coding assistants:** assist with tests, scaffolding, and review here.
**Do not rewrite the probe logic wholesale** — explain suggested changes so the
owner implements them.

This is deliberate. The contribution must be understood by the person defending it.

---

## Why interfaces make this work

Because every module communicates through `engine/interfaces/` and
`engine/models/`, B can build the vault while C builds probes — **minimal merge
conflicts**.

> But the real merge-conflict killer is the **frozen contract**, not the folder
> structure. Freeze `engine/models/` in week 1 and the parallel-work promise
> actually holds. See [frozen contracts](../engineering/02-frozen-contracts.md).

---

## Related pages

- [Onboarding](00-onboarding.md)
- [Status & roadmap](../project/05-status-and-roadmap.md)
- [Git workflow](../engineering/04-git-workflow.md)

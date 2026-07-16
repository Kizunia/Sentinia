# Status & Roadmap

> *Living document — **update this page whenever a phase completes**. This is the
> single source of truth for what exists vs. what is planned. AI coding
> assistants: read this before assuming a module exists.*
>
> *Last updated: 2026-07*

---

## Status

- [x] Architecture converged (v2, score ≈78/100)
- [x] Project structure finalized
- [x] Documentation baseline (this tree)
- [ ] Repo scaffolding + CI (import-linter, ruff, pytest, golden gate)
- [ ] **Phase 1** — proxy + pattern detector + RAW/LOCAL lanes
- [ ] **Phase 2** — DeBERTa + GLiNER router, golden set
- [ ] **Phase 3** — vault + decoys + streaming re-hydration ← *demo milestone 1*
- [ ] **Phase 4** — probe engine + calibration ← *the paper's core*
- [ ] **Phase 5** — ledger + hierarchies + dashboard bits meter ← *demo milestone 2*
- [ ] **Phase 6** — sweep + rewriter + abstract lane
- [ ] **Phase 7** — red-team replayer + recalibration

---

## Build order (authoritative)

Each phase must leave the system **working end-to-end**. Never build a component
that can't be demoed the day it merges.

| # | Phase | Deliverable | Owner |
|---|---|---|---|
| 1 | `client/proxy_api` + `implementations/detectors/patterns.py` + RAW/LOCAL lanes | end-to-end proxy on day one | All |
| 2 | Detector A/B + `services/routing.py` + golden set | golden-set routing accuracy gate green | A |
| 3 | Vault + decoys + streaming re-hydration | **demo milestone 1**: decoy round-trip | B |
| 4 | Probe engine + calibration harness | calibrated MCQ probe + margin metric | C (Om) |
| 5 | Ledger + hierarchies + dashboard bits meter | **demo milestone 2**: live bits meter | A + D |
| 6 | Sweep + rewriter + abstract lane | full 4-lane pipeline | C |
| 7 | Red-team replayer | recalibration loop | C |

**Phase 7 is droppable** if the schedule collapses — but it is reviewers' favorite
component, so drop it last.

---

## Research milestones

| Milestone | Depends on | Notes |
|---|---|---|
| Multi-turn mosaic benchmark | Phase 3 | **Long-lead item** — both papers depend on it. Start early. |
| Table 1 (leakage) | Phases 4–5 + benchmark | frontier-attacker top-k before/after |
| Table 2 (utility) | Phase 3 + 6 | pairwise judge + decoy-pollution rate |
| Ablations | `factories.py` | −probes, −sweep, −ledger, patterns-only |
| arXiv preprint | Table 1 | **timestamps our claim against concurrent work** |
| Workshop paper (Paper A) | Tables 1–2 | the probe idea + benchmark |
| Systems paper (Paper B) | full pipeline | later; CAMP/OCELOT/PAPILLON as baselines |

See [`../research/03-publication-strategy.md`](../research/03-publication-strategy.md).

⚠️ **This field moves in ~90-day cycles.** CAMP and OCELOT both appeared *during*
this project. Ship the preprint as soon as the core table exists.

---

## Team ownership

| Dev | Owns | First deliverable |
|---|---|---|
| **A** | routing, value_dependence, ledger, `train_router.py` | proxy passes golden-set routing |
| **B** | vault, decoys, rehydration, aggregation | decoy round-trip demo |
| **C (Om)** | audit, probes, calibration, redteam, local_answer | calibrated MCQ probe + margin metric |
| **D (light)** | dashboard, CLI, configs, docs/ADRs, `build_pools.py` | bits meter live on WS events |

Frozen early (week 1, team review to change): `engine/models/`, `factories.py`,
`shared/logger.py`.

---

## Related pages

- [Onboarding](../team/00-onboarding.md)
- [Ownership map](../team/01-ownership.md)
- [Project structure](../engineering/00-project-structure.md)

# scripts/ — offline / one-shot tools

**Never imported by `engine/`.** These consume the same `engine/factories.py`
spine as the runtime, so research and engineering share one code path
(docs/engineering/00-project-structure.md). All are **stubs** in this scaffold;
each names its phase.

| Script | Purpose | Phase |
|---|---|---|
| `train_router.py` | Fine-tune DeBERTa (PUPA + ai4privacy + synthetic) | 2 |
| `make_synthetic_queries.py` | Generate synthetic + Hinglish/code-mixed queries | 2 |
| `build_pools.py` | Curate decoy pools from public lists | 3 |
| `calibrate_probes.py` | Produce `configs/probe_calib/*.json` | 4 |
| `eval_leakage.py` | Attacker top-k before/after → paper Table 1 | 4–5 |
| `eval_utility.py` | Pairwise judge + decoy-pollution → Table 2 | 3, 6 |
| `build_mosaic_benchmark.py` | Multi-turn mosaic benchmark generator | 3 |

# Testing Strategy

> *Living document — continuously updated. Last updated: 2026-07*

---

## Structure

`tests/` **mirrors** `engine/`. Tests stay close to the code they validate.

```
tests/
├── services/          # routing fail-closed, ledger math, vault consistency, logging redaction
├── implementations/   # probe calibration invariants, pattern bank, decoy constraints
├── pipelines/         # graph path tests per lane, downgrade edges, two-phase ledger ordering
└── golden/            # ~200 labeled queries → routing accuracy CI gate
```

---

## Layers

### Unit tests

| Target | What to assert |
|---|---|
| Decoy constraint matcher | same magnitude bucket / jurisdiction class preserved |
| Surface-form generator | possessives, plurals, transliterations all produced |
| Bits arithmetic | marginal refinement, correlation cap, decay at read time |
| Aho-Corasick streaming | **boundary cases**: match split across SSE chunks |
| HMAC decoy pick | deterministic per (user, entity); stable across sessions |

### Safety-invariant tests (mandatory, never weaken)

| Invariant | Test |
|---|---|
| ANY-FIRE fail-closed | detector timeout → lane is **not** RAW |
| Two-phase ledger | cloud 500 → **no** disclosure record committed |
| MAX_REWRITES | 3rd rewrite never attempted; lane downgrades instead |
| Log redaction | raw values never appear in captured log output |
| No cloud text as instruction | aggregation template escapes/slots cloud output |

### Golden set (CI gate)

~200 hand-labeled queries per lane → **routing accuracy gate**.

> If your change drops the golden-set accuracy, **the change is wrong, not the
> gate.**

Include: Hinglish/code-mixed queries, technical queries with numbers that are
*not* personal (hard negatives), credential-bearing queries.

### Leakage harness (research)

`scripts/eval_leakage.py` — PUPA + ai4privacy + the multi-turn mosaic benchmark;
attacker = **frontier API**. Reported as attacker top-k **before vs after**.
→ the paper's **Table 1**.

### Utility harness (research)

`scripts/eval_utility.py` — MT-Bench-style pairwise judge, raw-cloud vs Sentinia
answers. **Decoy-pollution rate** = % of answers with a decoy-caused factual
error (manual rubric on a 100-sample audit). → the paper's **Table 2**.

---

## CI pipeline

| Stage | Tool | Gate |
|---|---|---|
| Lint / format | `ruff`, `black` | must pass |
| Types | full type hints; Pydantic v2 | must pass |
| Architecture | **`import-linter`** contracts | dependency direction never points upward |
| Unit + invariants | `pytest` | must pass |
| Golden set | `pytest tests/golden` | routing accuracy threshold |

Set up `import-linter` on **day one** — it's a 20-minute task that makes the
architecture self-defending.

---

## Related pages

- [Safety invariants](03-safety-invariants.md)
- [Evaluation plan](../research/02-evaluation-plan.md)

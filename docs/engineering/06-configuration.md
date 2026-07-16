# Configuration

> *Living document — continuously updated. Last updated: 2026-07*

---

## Principle

**Configuration is never hardcoded.** Everything the paper calls a "knob" lives in
`configs/`, versioned, so results are reproducible and ablations are a YAML edit.

---

## Files

| File | Contains |
|---|---|
| `configs/sentinia.yaml` | budgets, thresholds, active provider, model paths, red-team schedule |
| `configs/hierarchies.yaml` | attribute generalization chains + prevalence (→ bits) |
| `configs/correlations.yaml` | joint-disclosure caps (city↔salary, …) |
| `configs/pools/*.yaml` | decoy pools per entity type |
| `configs/probe_calib/*.json` | per-attribute τ curves (**generated** by `scripts/calibrate_probes.py`, versioned) |
| `.env` | secrets only: provider API keys (never committed; see `.env.example`) |

Loaded and validated at startup by `engine/config/loader.py`.
Environment/ports/keys via `pydantic-settings` in `engine/config/settings.py`.
Hard caps (safety-relevant, e.g. `MAX_REWRITES = 2`) live in
`engine/config/constants.py` — **frozen contract**.

---

## `sentinia.yaml` — shape

```yaml
proxy:
  host: 127.0.0.1
  port: 8776

provider:
  default: openai            # openai | gemini | groq | anthropic

models:
  llm_backend: llamacpp
  llamacpp_url: http://127.0.0.1:8080
  router_onnx: models/deberta-router-int8.onnx
  gliner: urchade/gliner_medium-v2.1

router:
  t_hard: 0.90               # → LOCAL lane
  t_med: 0.60                # → ABSTRACT vs LOCAL for value-dependent
  fail_closed_on_timeout: true   # NEVER set false (safety invariant #1)

audit:
  probes_enabled: true       # ablation switch
  sweep_enabled: true        # ablation switch
  distractors_k: 4
  permutation_average_near_threshold: true

ledger:
  enabled: true              # ablation switch
  budget_bits_per_provider: 20
  decay_half_life_days: 180

redteam:
  enabled: false             # opt-in; needs its own API key
  schedule_cron: "0 3 * * 0"
  attackers: [openai_attacker, gemini_attacker]   # rotate ≥2
```

---

## Ablation switchboard

Because `engine/factories.py` is config-driven, every paper ablation is a YAML
change:

| Ablation | Change |
|---|---|
| −probes | `audit.probes_enabled: false` |
| −sweep | `audit.sweep_enabled: false` |
| −ledger | `ledger.enabled: false` |
| patterns-only router | `models.router_onnx: null`, `models.gliner: null` |
| attacker = Gemini | `redteam.attackers: [gemini_attacker]` |

`scripts/eval_*.py` consume the same factories — the research and the engineering
share one spine.

---

## Rules

- **Never commit `.env`.** `.env.example` documents required keys.
- Generated configs (`probe_calib/`) **are** versioned — they're experimental
  artifacts.
- Recalibration from the red-team loop lands as a **config PR the user approves**,
  never a silent mutation.
- `fail_closed_on_timeout` is not a real knob. It exists to be explicit; setting
  it false violates [safety invariant #1](03-safety-invariants.md).

---

## Related pages

- [Project structure](00-project-structure.md)
- [Ledger](../storage/02-ledger.md)
- [Calibration](../ml/03-calibration.md)

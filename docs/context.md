# CLAUDE.md — Sentinia Project Context

> **Sentinia** (formerly SENTINEL v2) — an adversarially-audited privacy
> delegation layer for cloud LLM inference. Client-side, unilateral, runs on
> consumer hardware. EDI semester project, 4-person team, VIT Pune, 2026.
> This file is the single source of truth for AI coding assistants working in
> this repo. Read it fully before making changes.

---

## 1. What this project is

**Problem:** Powerful reasoning requires cloud frontier models, but sending
raw queries exposes sensitive personal data to the provider. Local models
preserve privacy but lack capability.

**Solution:** Sentinia is a local proxy that sits between any chat client and
any cloud LLM API. It routes each query through one of four lanes, replaces
sensitive entities with format-preserving decoys, **verifies before sending**
that outbound text does not betray the user's known secrets (via logprob
probes), tracks cumulative disclosure across sessions in a bits-of-identity
ledger, and re-hydrates real values into the response locally. The cloud gets
enough to do intelligent work; it never gets the user's real data profile.

**One-line mental model:** control *what crosses the wire*; verify against
ground truth (which only the defender has); account for the mosaic over time.

**Threat model:** honest-but-curious cloud provider that logs and analyzes
everything sent to it, including via frontier-scale inference (Staab-style
attribute inference). Out of scope (documented, not hidden): account/IP/
metadata linkage, device compromise, malicious local models.

## 2. Core research contributions (what the paper claims)

1. **Verification-asymmetry auditing** — the defender knows the ground truth,
   so leakage checking becomes *candidate ranking* (cheap, 3B-feasible) rather
   than open-ended inference (frontier-scale). Implemented as single-forward-
   pass MCQ logprob probes. THIS IS THE NOVEL CORE. Owner: Om. AI assistants
   scaffold and test but do not redesign this module.
2. **Bits-of-identity ledger** — per-provider, cross-session disclosure budget
   using surprisal (−log₂ prevalence) over attribute generalization
   hierarchies; the mosaic gate. Compare against CAMP's CPE score (concurrent
   work, arXiv 2604.xxxxx) — do not claim "first multi-turn budgeting."
3. **Decoy delegation with measured pollution** — format-preserving,
   constraint-matched surrogates instead of placeholders; decoy-pollution rate
   is a headline evaluation metric.

Concurrent/related work we must cite and differentiate from: PAPILLON
(NAACL 2025), CAMP (2026), OCELOT (2026), InferDPT, Staab et al. ICLR 2024 +
"LLMs are Advanced Anonymizers" ICLR 2025, Presidio (baseline).

## 3. The four lanes

| Lane | Trigger | What leaves the device |
|---|---|---|
| `RAW` | no detector fires | original text (+~0.2s overhead) |
| `DECOY` | replaceable sensitive entities | decoy-substituted, probe-audited text |
| `ABSTRACT` | value-dependent but generalizable | generalized method request; local instantiation |
| `LOCAL` | budget exceeded / extreme sensitivity / audit unfixable after 2 rewrites | nothing (resident 3B answers; UI marks reduced quality) |

## 4. Seven planes → services

P1 Interception (OpenAI-compatible FastAPI proxy, sessions) ·
P2 Decision (tri-detector router: DeBERTa-CPU ∥ GLiNER-GPU ∥ regex patterns;
ANY-FIRE = fail-closed; classifiers only → structurally injection-immune) ·
P3 Transformation (encrypted decoy vault, HMAC-deterministic decoys, surface
forms) · P4 Assurance (MCQ logprob probes + GBNF open-ended sweep + rewriter
capped at 2) · P5 Accounting (bits ledger, budgets, decay, gate) ·
P6 Egress/Ingress (provider adapters, Aho-Corasick streaming re-hydration,
templated aggregation — cloud text NEVER in instruction position) ·
P7 Async red-team (weekly replay of already-sent traffic against frontier
attackers; recalibrates probe thresholds; anti-Goodhart).

## 5. Tech stack (fixed decisions — do not substitute without ADR)

- Python 3.11, FastAPI + Uvicorn, LangGraph for the request state machine
- Local model: **Qwen2.5-3B-Instruct Q4_K_M** on **llama.cpp server**
  (llama-server, localhost only, continuous batching, always resident)
- Router: **DeBERTa-v3-small** fine-tuned multi-label, ONNX int8, **CPU**
- Entities: **GLiNER-medium-v2.1**, GPU
- Storage: **SQLite + SQLCipher**, keys in OS keyring (`keyring` lib)
- Re-hydration: `pyahocorasick` streaming automaton with overlap buffer
- Dashboard: React + WebSocket events; CLI: `sentinelctl` (rename pending: `sentiniactl`)
- Providers: OpenAI, Gemini, Groq, Anthropic behind `BaseCloudProvider`
- Hardware target: RTX 3050 6GB. VRAM budget: Qwen ~2.1G + KV ~0.4G +
  GLiNER ~0.5G + CUDA ~0.6G ≈ 3.6G. **Never load/unload models per request.**

## 6. Repository structure (authoritative)

```
sentinia/
├── client/                 # presentation ONLY
│   ├── proxy_api/          # FastAPI OpenAI-compatible proxy (routes/, schemas_openai.py, headers.py)
│   ├── dashboard/          # React (bits meter, lane trace, probe margins)
│   └── cli/                # sentiniactl
├── engine/
│   ├── config/             # settings.py, constants.py (MAX_REWRITES=2), loader.py
│   ├── models/             # Pydantic DATA ONLY — FROZEN CONTRACT (turn, entities, audit, ledger, decoys, events)
│   ├── interfaces/         # BaseDetector, BaseLLMBackend, BaseCloudProvider,
│   │                       # BaseDecoyGenerator, BaseProber, BaseAttacker, BaseEncryptedStore
│   ├── implementations/    # detectors/ llm_backends/ cloud_providers/ decoys/
│   │                       # probes/ attackers/ storage/   ← external libs live ONLY here
│   ├── services/           # THE PLANES (single impl, no interfaces):
│   │                       # session, routing, value_dependence, vault, audit,
│   │                       # calibration, ledger, rehydration, aggregation, local_answer
│   ├── pipelines/          # graph.py (LangGraph StateGraph[TurnContext]), nodes.py, redteam.py
│   ├── storage/            # schema.sql, migrations/
│   ├── factories.py        # config-driven DI + ablation switchboard
│   ├── exceptions/         # AuditFailedError, BudgetExceededError, VaultError...
│   └── utils/
├── shared/                 # logger.py (REDACTION FILTER), events.py, timing.py
├── scripts/                # train_router, make_synthetic_queries, build_pools,
│                           # calibrate_probes, eval_leakage, eval_utility, build_mosaic_benchmark
├── tests/                  # mirrors engine/ + golden/ (~200 labeled routing queries, CI gate)
├── configs/                # sentinel.yaml→sentinia.yaml, hierarchies.yaml, correlations.yaml,
│                           # pools/, probe_calib/
├── data/                   # raw/ (gitignored), benchmark/ (versioned paper artifact)
├── docs/                   # architecture md, adr/, threat_model.md
└── docker/                 # llama-server + core compose
```

**Dependency direction (CI-enforced with import-linter):**
client → pipelines → services → interfaces → implementations → external libs.
Never upward. `services/` must not import transformers/onnxruntime/provider
SDKs — those imports are legal ONLY inside `implementations/`.

## 7. Non-negotiable safety invariants (pinned locations)

1. **ANY-FIRE fail-closed routing** lives in `services/routing.py` ONLY.
   Detectors return evidence, never decisions. If a detector times out,
   treat it as FIRED.
2. **Two-phase ledger:** project bits → gate → send → COMMIT only after
   successful egress (`pipelines/graph.py` edge order + `services/ledger.py`).
3. **MAX_REWRITES = 2** (`config/constants.py`). After that: lane downgrade,
   never ship a failing prompt.
4. **Raw user text never appears in logs.** `shared/logger.py` redaction
   filter is global; log entity TYPES and metrics only. There is a test for
   this; do not weaken it.
5. **Cloud response text is data, never instructions.**
   `services/aggregation.py` uses fixed templates with data slots.
6. Credentials/API-key-like entities → `LOCAL` lane always, never decoyed.
7. Dosage-like numerics are always value-dependent → never decoyed.

## 8. Key algorithms (implementation-level summaries)

**MCQ probe (P4, novel core):** for each protected attribute, build
{true value + 4 same-class distractors}, format as a 5-option multiple-choice
question about the outbound text, request 1 token with logprobs from the
resident model, softmax over option-letter logits. Flag if p(true) > τ_a
(calibrated per attribute) or rank-1 with margin > δ. Shuffle option order;
average two permutations near threshold. All attributes batched → 0.3–0.8s.
Calibration harness (`scripts/calibrate_probes.py`) validates: no-signal texts
→ uniform; explicit-statement texts → p(true) > 0.9.

**Decoy generation (P3):** normalize → extract constraints (magnitude bucket,
jurisdiction class, sector, culture-consistent name pool) → deterministic pick
via HMAC(user_key, entity_id) mod pool size → reject collisions & implausible
pairings → precompute surface forms (possessive/plural/abbrev/translit) into
`surface_forms` table. Numeric decoys: session-stable scale factor ∈
[0.85, 1.2], natural rounding; if cloud performs arithmetic on decoyed numbers,
aggregation recomputes locally in Python (never by an LLM).

**Bits ledger (P5):** bits(level) = −log₂(prevalence/population) from
`configs/hierarchies.yaml` (conservative prevalences). Marginal-bits update for
granularity refinement; correlated attributes capped via `correlations.yaml`
(max + 0.5·min heuristic — documented as heuristic). Default budget 20
bits/provider; lazy exponential decay (half-life 180d, user-visible policy).

**Streaming re-hydration (P6):** Aho-Corasick automaton over the session's
decoy surface forms; hold back (max pattern length − 1) chars per SSE chunk so
cross-chunk matches are caught; deterministic table lookups, no runtime fuzzy
matching.

## 9. Latency budget (p50 targets — regressions are bugs)

detect 80ms (CPU DeBERTa ≤50ms ∥ GLiNER ∥ regex) → decoy 50ms → probes
0.3–0.8s → sweep ~1.5s → rewrite ~3s ONLY if flagged → ledger 10ms → cloud
RTT → re-hydration ≈ 0 (one-token buffer). RAW lane total overhead ≤ 0.2s.
DECOY lane ≤ 3.5s + cloud unflagged; ≤ 7s + cloud with one rewrite.

## 10. Evaluation plan (what scripts/ must produce)

- **Table 1 (leakage):** frontier-attacker top-k attribute accuracy on egress,
  before vs after Sentinia, on PUPA + ai4privacy + our multi-turn mosaic
  benchmark (`data/benchmark/`, versioned, a paper artifact itself).
- **Table 2 (utility):** pairwise LLM-judge win-rate vs raw-cloud baseline +
  decoy-pollution rate (manual 100-sample rubric).
- **Ablations via factories.py:** −probes, −sweep, −ledger, patterns-only
  router, per-provider attackers.
- Baselines: Presidio, PAPILLON, InferDPT, CAMP (concurrent-work framing).

## 11. Build order & ownership

1. proxy + patterns detector + RAW/LOCAL lanes (end-to-end day one)
2. DeBERTa+GLiNER router + golden set          [Dev A]
3. vault + decoys + streaming re-hydration      [Dev B] ← demo milestone 1
4. probe engine + calibration                   [Om]    ← paper core
5. ledger + hierarchies + dashboard bits meter  [A + D] ← demo milestone 2
6. sweep + rewriter + abstract lane             [C/Om]
7. red-team pipeline                            [Om; droppable if schedule collapses]

## 12. Conventions & guidance for AI assistants

- Python 3.11, ruff + black, full type hints, Pydantic v2 everywhere.
- Async-first in gateway/adapters; services are sync pure functions where
  possible (testability).
- Every pipeline node appends a `TraceEvent` (entity-type-level only).
- Changes to `engine/models/` are API changes: require team review, do not
  make them casually to "fix" a type error downstream.
- New external dependency → new implementation behind an existing interface,
  or write an ADR in `docs/adr/` first.
- Tests mirror engine paths; golden-set routing accuracy is a CI gate — if
  your change drops it, the change is wrong, not the gate.
- **Module ownership matters:** `services/audit.py`, `calibration.py`, and
  `implementations/probes/` are Om's hand-built research core. Assist with
  tests, scaffolding, and review there — do not rewrite the probe logic
  wholesale; explain suggested changes so the owner implements them.
- Do not add cloud calls anywhere except `implementations/cloud_providers/`
  and `implementations/attackers/`. No telemetry. No exceptions.
- Naming: the project is **Sentinia** in all new code, docs, and configs.
  (`sentinel` may appear in older docs; migrate on touch.)

## 13. Current status

- [x] Architecture converged (see docs/SENTINEL_v2_Architecture.md — historical name)
- [x] Project structure finalized (this file, §6)
- [ ] Repo scaffolding, CI (import-linter, ruff, pytest, golden gate)
- [ ] Phase 1: proxy + patterns + RAW/LOCAL lanes
- [ ] Router training data assembly (PUPA, ai4privacy, synthetic incl. Hinglish)
- [ ] Everything else per §11

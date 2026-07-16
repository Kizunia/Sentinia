# Project Structure

> *Living document — continuously updated. Last updated: 2026-07*
>
> **This tree is authoritative.** If code and this page disagree, one of them is
> a bug — raise an Issue.

Follows the org's [Generic Modular Project Architecture](01-modular-architecture.md):
client / engine / shared, interface-before-implementation, factory pattern,
downward dependencies.

Mapping: **planes → services**, **LangGraph → pipelines**, **every external
dependency → implementations behind an interface**.

---

## Full tree

```
sentinia/
│
├── client/                            # PRESENTATION ONLY — no business logic
│   ├── proxy_api/                     # ★ the product's main "UI": OpenAI-compatible proxy
│   │   ├── app.py                     # FastAPI factory, lifespan (warm models via engine)
│   │   ├── routes/
│   │   │   ├── chat.py                # POST /v1/chat/completions (SSE + non-stream)
│   │   │   ├── models.py              # GET /v1/models
│   │   │   └── sentinia.py            # /sentinia/ledger, /sentinia/session/{id}, WS /events
│   │   ├── schemas_openai.py          # OpenAI wire format (request/response/chunk)
│   │   └── headers.py                 # X-Sentinia-* response header builder
│   ├── dashboard/                     # React app (read-only view over WS events + REST)
│   │   └── src/...                    # bits meter, lane trace, probe margins, red-team diffs
│   └── cli/
│       └── sentiniactl.py             # status | ledger show | session inspect | config set
│
├── engine/                            # ALL system logic — reusable by all three clients
│   │
│   ├── config/
│   │   ├── settings.py                # pydantic-settings (env, ports, provider keys)
│   │   ├── constants.py               # lane enums, defaults, hard caps (MAX_REWRITES=2)
│   │   └── loader.py                  # loads/validates configs/*.yaml at startup
│   │
│   ├── models/                        # DATA ONLY (Pydantic). FROZEN CONTRACT.
│   │   ├── turn.py                    # TurnContext, Message, Lane
│   │   ├── entities.py                # DetectedEntity, EntityConstraints
│   │   ├── audit.py                   # ProbeResult, SweepFinding, AuditVerdict
│   │   ├── ledger.py                  # DisclosureRecord, BudgetState
│   │   ├── decoys.py                  # DecoyMapping, SurfaceForm
│   │   └── events.py                  # TraceEvent (dashboard/event-bus payloads)
│   │
│   ├── interfaces/                    # CONTRACTS — no implementation code
│   │   ├── detector.py                # BaseDetector.detect(text, ctx) -> DetectorOutput
│   │   ├── llm_backend.py             # BaseLLMBackend.generate/.logprobs (local model host)
│   │   ├── cloud_provider.py          # BaseCloudProvider.send(messages, stream) -> chunks
│   │   ├── decoy_generator.py         # BaseDecoyGenerator.generate(entity, constraints)
│   │   ├── prober.py                  # BaseProber.probe(text, attribute, candidates)
│   │   ├── attacker.py                # BaseAttacker.profile(texts) -> guesses   (P7 judges)
│   │   └── store.py                   # BaseEncryptedStore.get/put/query (vault+ledger DB)
│   │
│   ├── implementations/               # external tech isolated here — each swappable
│   │   ├── detectors/
│   │   │   ├── deberta_onnx.py        # Detector A: ONNX int8, CPU
│   │   │   ├── gliner_gpu.py          # Detector B: GLiNER-medium, GPU
│   │   │   └── patterns.py            # Detector C: regex bank (Aadhaar/PAN/UPI/…)
│   │   ├── llm_backends/
│   │   │   └── llamacpp_server.py     # HTTP client to llama-server (Qwen2.5-3B Q4)
│   │   ├── cloud_providers/
│   │   │   ├── openai.py │ gemini.py │ groq.py │ anthropic.py
│   │   ├── decoys/
│   │   │   ├── person.py │ location.py │ org.py │ numeric.py
│   │   │   └── pools.py               # loads configs/pools/*.yaml, HMAC-deterministic pick
│   │   ├── probes/
│   │   │   ├── mcq_logprob.py         # single-forward-pass MCQ prober (the novel core)
│   │   │   └── sweep_gbnf.py          # open-ended sweep, grammar-constrained JSON
│   │   ├── attackers/
│   │   │   ├── openai_attacker.py │ gemini_attacker.py
│   │   └── storage/
│   │       ├── sqlcipher_store.py     # encrypted SQLite impl of BaseEncryptedStore
│   │       └── keyring_keys.py        # OS keyring key management
│   │
│   ├── services/                      # BUSINESS LOGIC = THE PLANES (one impl, no interfaces)
│   │   ├── session.py                 # P1: session lifecycle, history          [owner: D]
│   │   ├── routing.py                 # P2: fusion, ANY-FIRE fail-closed, lanes [owner: A]
│   │   ├── value_dependence.py        # P2: decoy-vs-keep decision              [owner: A]
│   │   ├── vault.py                   # P3: entity map, consistency, surface forms [owner: B]
│   │   ├── audit.py                   # P4: probe orchestration, capped rewrite [owner: C]
│   │   ├── calibration.py             # P4: distractor validation, τ thresholds [owner: C]
│   │   ├── ledger.py                  # P5: bits math, budgets, decay, gate     [owner: A]
│   │   ├── rehydration.py             # P6: Aho-Corasick streaming replace      [owner: B]
│   │   ├── aggregation.py             # P6: templated merge, local recompute    [owner: B]
│   │   └── local_answer.py            # L-LOCAL lane: resident-model answer     [owner: C]
│   │
│   ├── pipelines/                     # WORKFLOWS = LangGraph (no second abstraction!)
│   │   ├── graph.py                   # StateGraph[TurnContext] wiring + conditional edges
│   │   ├── nodes.py                   # thin node fns wrapping services (pure, traced)
│   │   └── redteam.py                 # P7: async weekly replay → score → recalib proposal
│   │
│   ├── storage/                       # schemas & migrations (impl code is in implementations/)
│   │   ├── schema.sql                 # sessions, entity_map, surface_forms, disclosures
│   │   └── migrations/
│   │
│   ├── factories.py                   # get_detectors() get_provider() get_backend()
│   │                                  # get_probers() get_attackers() — all config-driven
│   │                                  # ★ this is also the ablation switchboard for the paper
│   ├── exceptions/
│   │   └── errors.py                  # AuditFailedError, BudgetExceededError, VaultError…
│   └── utils/
│       └── text.py                    # normalization, span math, token counting
│
├── shared/                            # cross-cutting, feature-agnostic
│   ├── logger.py                      # ★ redaction filter: entity-TYPE-only logging, enforced
│   ├── events.py                      # in-process event bus → WS bridge
│   └── timing.py                      # @timed decorator feeding the latency budget dashboard
│
├── scripts/                           # offline / one-shot (never imported by engine)
│   ├── train_router.py                # DeBERTa fine-tune (PUPA + ai4privacy + synthetic)
│   ├── make_synthetic_queries.py      # incl. Hinglish/code-mixed generation
│   ├── build_pools.py                 # decoy pool curation from public lists
│   ├── calibrate_probes.py            # produces configs/probe_calib/*.json
│   ├── eval_leakage.py                # attacker top-k before/after → paper Table 1
│   ├── eval_utility.py                # pairwise judge + decoy-pollution rubric → Table 2
│   └── build_mosaic_benchmark.py      # multi-turn benchmark generator
│
├── tests/                             # mirrors engine/
│   ├── services/                      # routing fail-closed, ledger math, vault consistency
│   ├── implementations/               # probe calibration invariants, pattern bank
│   ├── pipelines/                     # graph path tests per lane, downgrade edges
│   └── golden/                        # ~200 labeled queries → routing accuracy CI gate
│
├── configs/
│   ├── sentinia.yaml                  # budgets, thresholds, provider, model paths, schedule
│   ├── hierarchies.yaml               # attribute generalization chains + prevalence (bits)
│   ├── correlations.yaml              # joint-disclosure caps (city↔salary…)
│   ├── pools/                         # decoy pools per entity type
│   └── probe_calib/                   # per-attribute τ curves (generated, versioned)
│
├── data/                              # gitignored except benchmark/
│   ├── raw/                           # PUPA, ai4privacy dumps
│   └── benchmark/                     # ★ the multi-turn mosaic set (versioned — paper artifact)
│
├── docs/                              # ← you are here
├── docker/                            # llama-server + core compose (demo reproducibility)
├── .env.example
└── README.md
```

---

## Dependency direction (CI-enforced)

```
client (proxy_api / dashboard / cli)
  ↓
engine.pipelines (LangGraph)
  ↓
engine.services (planes / business rules)
  ↓
engine.interfaces (contracts)
  ↓
engine.implementations (DeBERTa, GLiNER, llama.cpp, SQLCipher, provider SDKs)
  ↓
external libraries
```

**Never upward.** `services/` imports `interfaces/` + `models/` only — no
`transformers`, no `onnxruntime`, no provider SDK imports outside
`implementations/`. Enforced with **`import-linter` contracts in CI**, not by
convention.

---

## Where interfaces exist — and where they deliberately don't

> The template's main failure mode is **abstraction ceremony**. Rule: an
> interface exists only where a second implementation exists *or is planned this
> semester*.

| Behind an interface (≥2 impls real/planned) | Single impl in services (no interface) |
|---|---|
| detectors (3) | routing fusion & lane logic (**fail-closed rules live HERE**) |
| cloud providers (4) | ledger bits arithmetic, budget gate |
| LLM backend (llama.cpp → Ollama later) | vault consistency logic |
| decoy generators (per type) | rehydration, aggregation |
| probes (MCQ, sweep) | session management |
| attackers (≥2 judges) | |
| encrypted store | |

---

## `factories.py` — DI *and* the ablation switchboard

The engine never constructs implementations directly:

```python
get_detectors()   get_provider()   get_backend()
get_probers()     get_attackers()  get_store()
```

Because everything is config-driven, **every ablation in the paper is a YAML
change, not a code branch**: `−probes`, `−sweep`, `−ledger`, patterns-only
router, attacker = GPT vs Gemini. The `scripts/eval_*.py` harnesses consume the
same factories. The research and the engineering share one spine.

---

## Related pages

- [Modular architecture (org standard)](01-modular-architecture.md)
- [Frozen contracts](02-frozen-contracts.md)
- [Safety invariants](03-safety-invariants.md)
- [Testing strategy](05-testing.md)

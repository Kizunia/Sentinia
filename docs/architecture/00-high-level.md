# High-Level Architecture

> *Living document — continuously updated. Last updated: 2026-07*

---

## System context (C4 Level 1)

```
┌──────────────┐         ┌─────────────────────────────┐         ┌──────────────────┐
│              │  HTTP   │                             │  HTTPS  │  Cloud LLM APIs  │
│  User / Any  │◄───────►│   Sentinia (local host)     │◄───────►│  (OpenAI, Gemini,│
│  Chat Client │         │   trust boundary ends here  │         │   Groq, Claude)  │
└──────────────┘         └─────────────────────────────┘         └──────────────────┘
                                       │
                              ┌────────▼────────┐
                              │ Encrypted local │
                              │ storage (vault, │
                              │ ledger, config) │
                              └─────────────────┘
```

**The single most important architectural decision:** Sentinia exposes an
**OpenAI-compatible proxy endpoint** (`POST /v1/chat/completions`). Any existing
client — a chat UI, a script, another agent — points its `base_url` at
`http://localhost:8776/v1` and gets privacy protection with **zero client-side
changes**. This makes the layer a true drop-in SDK, which is also the startup
story.

Everything left of the cloud arrow runs on the user's machine.

---

## Plane view (C4 Level 2)

Seven **planes**. P1–P6 are synchronous (in the request path); P7 is async.

```
                                  SENTINIA CORE
 ┌────────────────────────────────────────────────────────────────────────────┐
 │  P1 INTERCEPTION      P2 DECISION           P3 TRANSFORMATION              │
 │  ┌──────────────┐    ┌──────────────────┐   ┌──────────────────────┐       │
 │  │ API Gateway  │    │ Tri-Detector     │   │ Decoy Vault          │       │
 │  │ (FastAPI     │───►│ Router           │──►│ + Surrogate Engine   │       │
 │  │ OpenAI-compat│    │ DeBERTa ∥ GLiNER │   │ (SQLCipher store)    │       │
 │  │ + sessions)  │    │ ∥ Patterns       │   └──────────┬───────────┘       │
 │  └──────────────┘    │ → 4 lanes        │              │                   │
 │                      └──────────────────┘              ▼                   │
 │  P6 EGRESS/INGRESS    P5 ACCOUNTING         P4 ASSURANCE                   │
 │  ┌──────────────┐    ┌──────────────────┐   ┌──────────────────────┐       │
 │  │ Provider     │    │ Bits-of-Identity │   │ Dual Auditor         │       │
 │  │ Adapters +   │◄───│ Ledger           │◄──│ • Logprob probes     │       │
 │  │ Re-hydrator +│    │ (per-provider    │   │ • Open-ended sweep   │       │
 │  │ Templated    │    │  budgets, decay) │   │ • Capped rewriter    │       │
 │  │ Aggregator   │    └──────────────────┘   └──────────────────────┘       │
 │  └──────────────┘                                                          │
 │                                                                            │
 │  P7 ASYNC ASSURANCE (off the request path)                                 │
 │  ┌──────────────────────────────────────────────────────────────────┐      │
 │  │ Red-Team Replayer (weekly) → frontier attacker → recalibration    │      │
 │  └──────────────────────────────────────────────────────────────────┘      │
 │                                                                            │
 │  SHARED RUNTIME                                                            │
 │  ┌──────────────────────────────────────────────────────────────────┐      │
 │  │ Model Host (llama.cpp server: Qwen2.5-3B-Instruct Q4, resident)   │      │
 │  │ ONNX Runtime (DeBERTa, CPU int8) · GLiNER (GPU) · Event Bus       │      │
 │  └──────────────────────────────────────────────────────────────────┘      │
 └────────────────────────────────────────────────────────────────────────────┘
```

### Plane → code mapping

| Plane | Responsibility | Lives in |
|---|---|---|
| P1 Interception | OpenAI-compatible proxy, sessions | `client/proxy_api/`, `engine/services/session.py` |
| P2 Decision | tri-detector router, lanes, value-dependence | `engine/services/routing.py`, `value_dependence.py` |
| P3 Transformation | decoy vault, surrogates, surface forms | `engine/services/vault.py` |
| P4 Assurance | probes, sweep, capped rewriter, calibration | `engine/services/audit.py`, `calibration.py` |
| P5 Accounting | bits ledger, budgets, decay, gate | `engine/services/ledger.py` |
| P6 Egress/Ingress | provider adapters, re-hydration, aggregation | `engine/services/rehydration.py`, `aggregation.py` |
| P7 Async assurance | red-team replay, recalibration | `engine/pipelines/redteam.py` |

---

## The four lanes

| Lane | Trigger | What crosses the wire | Overhead |
|---|---|---|---|
| `RAW` | no detector fires | original text | ~0.2 s |
| `DECOY` | replaceable sensitive entities | decoy-substituted, audited text | 3–6 s p50 |
| `ABSTRACT` | value-dependent + generalizable | generalized problem (method request) | 3–8 s |
| `LOCAL` | budget exhausted / extreme sensitivity / audit unfixable | **nothing** | local 3B quality |

---

## Deployment view

Single machine, **three OS processes**:

1. **`sentinia-core`** — Python 3.11, FastAPI + LangGraph orchestrator +
   detectors (ONNX/CPU + GLiNER/GPU). Owns the SQLite databases.
2. **`model-host`** — `llama.cpp` server (`llama-server`) hosting
   Qwen2.5-3B-Instruct Q4_K_M with continuous batching. **Localhost only.**
3. **`sentinia-dash`** (optional) — React dashboard, static; live updates over
   WebSocket from core.

### VRAM budget (RTX 3050 6GB)

| Resident component | VRAM |
|---|---|
| Qwen2.5-3B-Instruct Q4_K_M weights | ~2.1 GB |
| KV cache (4k ctx, q8) | ~0.4 GB |
| GLiNER-medium | ~0.5 GB |
| CUDA/driver overhead | ~0.6 GB |
| **Total / headroom** | **~3.6 GB / ~2.4 GB** |

The DeBERTa router runs **CPU-side** (ONNX int8, ~30–50 ms) *deliberately* — it
keeps GPU memory free and removes the temptation to swap models (the v1 latency
killer).

> **Nothing is ever loaded/unloaded per request.** This is an architectural rule,
> not an optimization. See [ADR-0002](adr/0002-classifiers-not-llms.md).

---

## Related pages

- [Request lifecycle](01-request-lifecycle.md)
- [Low-level design per plane](02-low-level-planes.md)
- [Latency budget](03-latency-budget.md)
- [ADRs](adr/)

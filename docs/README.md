# Sentinia — Documentation

> **Sentinia** is an adversarially-audited privacy delegation layer for cloud LLM
> inference. It runs entirely on the user's machine, sits between any chat client
> and any cloud LLM API, and controls what crosses the wire.
>
> EDI semester project · 4-person team · VIT Pune · 2026

For build/run instructions and the repository layout, see the top-level
[`../README.md`](../README.md). This tree is the authoritative project spec.

---

## ⚠️ These docs are living documents

**This documentation is continuously updated.** The project is under active
research and development; architecture decisions, thresholds, model choices and
schedules change as we learn. Treat every page here as *current best knowledge*,
not as frozen truth.

Rules for everyone (humans and AI coding assistants):

- If you change behaviour, **update the doc in the same Pull Request**.
- If a doc contradicts the code, the doc is a **bug** — fix it or raise an Issue.
- Significant design changes require an ADR in `architecture/adr/`.
- Each page carries a **Last updated** and **Status** marker. Keep them honest.

---

## Where to start

**New to the project? Read in this order:**

1. [`project/00-overview.md`](project/00-overview.md) — what we're building, in 5 minutes
2. [`project/01-problem-statement.md`](project/01-problem-statement.md) — why this problem is hard
3. [`project/02-solution.md`](project/02-solution.md) — how Sentinia solves it
4. [`project/03-glossary.md`](project/03-glossary.md) — every term you'll see in the code
5. [`architecture/00-high-level.md`](architecture/00-high-level.md) — the planes and lanes
6. [`team/00-onboarding.md`](team/00-onboarding.md) — your first week

**About to write code?** Read [`engineering/00-project-structure.md`](engineering/00-project-structure.md),
[`engineering/01-modular-architecture.md`](engineering/01-modular-architecture.md), and
[`engineering/03-safety-invariants.md`](engineering/03-safety-invariants.md) — in that order. The last one is
non-negotiable.

---

## Map of this directory

| Folder | Contains |
|---|---|
| `project/` | Problem, solution, scope, glossary, status, roadmap |
| `architecture/` | High-level design, low-level per-plane design, request lifecycle, ADRs |
| `engineering/` | Project structure, modular architecture rules, git workflow, safety invariants, testing, config |
| `fastapi/` | The proxy layer: OpenAI-compatible API, streaming, sessions |
| `ml/` | Local model host, router training, probes, sweep, red-team |
| `storage/` | Vault, ledger, encrypted SQLite schema |
| `research/` | Threat model, related work, evaluation plan, publication strategy |
| `team/` | Onboarding, ownership map, learning path |

---

## Quick facts

| | |
|---|---|
| **Language / runtime** | Python 3.11 |
| **Proxy** | FastAPI (OpenAI-compatible, `POST /v1/chat/completions`) |
| **Orchestration** | LangGraph `StateGraph[TurnContext]` |
| **Local LLM** | Qwen2.5-3B-Instruct Q4_K_M on llama.cpp server |
| **Router** | DeBERTa-v3-small (ONNX int8, CPU) + GLiNER-medium (GPU) + regex |
| **Storage** | SQLite + SQLCipher, keys in OS keyring |
| **Hardware target** | RTX 3050 6GB (~3.6 GB resident) |
| **Novel core** | MCQ logprob probes (verification-asymmetry auditing) |

---

*Last updated: 2026-07 · Status: living document*

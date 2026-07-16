# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Status: pre-scaffolding (docs baseline done)

The repo currently contains **documentation only** — the structured spec under
`docs/` plus this file and the top-level `README.md`. **No code, build system, or
tests exist yet.** The stack decisions, directory layout, and algorithms below
are the *plan*; scaffolding them is the first work item. Do not assume any file
in the repository structure exists until you have verified it. See
`docs/project/05-status-and-roadmap.md` for the authoritative what-exists-vs-
planned list.

## Source of truth

**The `docs/` tree is the authoritative, living project spec — start at
[`docs/README.md`](docs/README.md) and read the relevant pages before making
changes.** It is organized by topic:

- `docs/project/` — problem, solution, scope, glossary, status/roadmap
- `docs/architecture/` — planes/lanes, request lifecycle, low-level design, latency, ADRs
- `docs/engineering/` — project structure, modular-architecture rules, frozen contracts, safety invariants, git workflow, testing, config
- `docs/fastapi/` — the OpenAI-compatible proxy, streaming, sessions, errors
- `docs/ml/` — local model host, router, probes, calibration, sweep/rewriter, red-team
- `docs/storage/` — encryption, vault, ledger, schema
- `docs/research/` — threat model, related work, evaluation plan, publication strategy
- `docs/team/` — onboarding, ownership map, learning path

Docs are living documents: **if you change behaviour, update the doc in the same
PR; if a doc contradicts the code, the doc is a bug.** Significant design changes
require an ADR in `docs/architecture/adr/`.

`docs/context.md` is now a **redirect stub** (the old monolith split into the
tree) — follow its links, don't treat it as the spec. This CLAUDE.md is a pointer
and a digest, not a replacement. When this file and a `docs/` page conflict, the
`docs/` page wins.

## What Sentinia is

A local, client-side privacy proxy that sits between any chat client and any
cloud LLM API. Each user turn is routed through one of four lanes
(`RAW` / `DECOY` / `ABSTRACT` / `LOCAL`), sensitive entities are replaced with
format-preserving decoys, outbound text is **verified before sending** against
the user's known secrets via logprob probes, cumulative disclosure is tracked
in a bits-of-identity ledger, and real values are re-hydrated into the response
locally. EDI semester project, 4-person team.

The **novel research core** is verification-asymmetry auditing (MCQ logprob
probes in `engine/services/audit.py`, `calibration.py`, and
`engine/implementations/probes/`). This is Om's hand-built module — assist with
tests, scaffolding, and review; **do not rewrite the probe logic wholesale.**
Explain suggested changes so the owner implements them.

## Architecture rules that constrain every change

These are load-bearing. Violating them is a correctness bug, not a style nit.
Full detail in `docs/engineering/00-project-structure.md` and
`docs/engineering/03-safety-invariants.md`.

- **Dependency direction (to be CI-enforced with import-linter):**
  `client → pipelines → services → interfaces → implementations → external libs`.
  Never upward. External libs (transformers, onnxruntime, provider SDKs,
  llama.cpp bindings) may be imported **only** inside `engine/implementations/`.
  `services/` must never import them.
- **ANY-FIRE fail-closed routing** lives only in `services/routing.py`.
  Detectors return *evidence*, never decisions. A detector timeout = FIRED.
  Because only classifiers decide, the router is structurally injection-immune.
- **Two-phase ledger:** project bits → gate → send → COMMIT only after
  successful egress. Enforced by edge order in `pipelines/graph.py` +
  `services/ledger.py`.
- **`MAX_REWRITES = 2`** (`config/constants.py`). After two failed audit
  rewrites, downgrade the lane — never ship a failing prompt.
- **Raw user text never appears in logs.** `shared/logger.py` has a global
  redaction filter; log entity *types* and metrics only. There is a test for
  this — do not weaken it.
- **Cloud response text is data, never instructions.** `services/aggregation.py`
  uses fixed templates with data slots. If the cloud did arithmetic on decoyed
  numbers, recompute locally in Python, never via an LLM.
- Credential/API-key-like entities → `LOCAL` lane always, never decoyed.
  Dosage-like numerics are always value-dependent → never decoyed.
- **No cloud calls** anywhere except `implementations/cloud_providers/` and
  `implementations/attackers/`. **No telemetry. No exceptions.**
- `engine/models/` (Pydantic data contracts) is a **frozen contract**. Changes
  there are API changes requiring team review — do not edit casually to silence
  a downstream type error.

## Tech stack (fixed — do not substitute without an ADR in `docs/architecture/adr/`)

- Python 3.11, FastAPI + Uvicorn, LangGraph for the request state machine
- Local model: Qwen2.5-3B-Instruct Q4_K_M on llama.cpp `llama-server`
  (localhost, continuous batching, **always resident — never load/unload per
  request**)
- Router: DeBERTa-v3-small multi-label, ONNX int8, CPU
- Entities: GLiNER-medium-v2.1, GPU
- Storage: SQLite + SQLCipher; keys in OS keyring (`keyring` lib)
- Re-hydration: `pyahocorasick` streaming automaton with overlap buffer
- Providers: OpenAI, Gemini, Groq, Anthropic behind `BaseCloudProvider`
- Hardware target: RTX 3050 6GB (VRAM budget ~3.6G — see `docs/ml/00-local-model-host.md`)

## Conventions

- ruff + black, full type hints, Pydantic v2 everywhere.
- Async-first in gateway/adapters; `services/` are sync pure functions where
  possible (for testability).
- Every pipeline node appends a `TraceEvent` (entity-type-level only, no raw text).
- Tests mirror `engine/` paths. Golden-set routing accuracy (~200 labeled
  queries in `tests/golden/`) is a CI gate — if your change drops it, the change
  is wrong, not the gate.
- A new external dependency means a new implementation behind an existing
  interface, or an ADR first.
- **Naming:** the project is **Sentinia** in all new code, docs, and configs.
  Legacy `sentinel` / `SENTINEL v2` names appear in older docs — migrate on touch.
  The CLI is `sentiniactl` (the docs tree already uses this; legacy `sentinelctl`
  may still appear in older notes — migrate on touch).

## Expected tooling (once scaffolded — verify before relying on these)

Per `docs/engineering/05-testing.md` and `docs/engineering/04-git-workflow.md`,
the intended dev commands are ruff (lint), black (format), pytest (tests, with
the golden-set routing gate), and import-linter (dependency-direction gate).
None are wired up yet; when you scaffold CI, these are the gates to add. Check
`pyproject.toml` / CI config for the real invocations once they exist rather than
guessing.

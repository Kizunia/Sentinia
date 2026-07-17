# Sentinia

> An adversarially-audited **privacy delegation layer** for cloud LLM inference. It
> runs entirely on your machine, sits between any chat client and any cloud LLM
> API, and controls *what crosses the wire* — sensitive entities become
> format-preserving decoys, outbound text is verified against your known secrets
> *before* sending, cumulative disclosure is tracked in a bits-of-identity ledger,
> and real values are re-hydrated into the response locally.
>
> EDI semester project · 4-person team · VIT Pune · 2026

📚 **The full spec lives in [`docs/`](docs/README.md).** Start there. This file is
the build/run entry point.

---

## Status: Phase-0 scaffold

The professional modular skeleton is wired end-to-end. **Every contract and folder
from [`docs/engineering/00-project-structure.md`](docs/engineering/00-project-structure.md)
exists**; the `RAW` and `LOCAL` lanes run through the real pipeline. Everything
sensitive is a typed placeholder that **fails closed**:

| Area | Scaffold | Production target |
|---|---|---|
| Cloud provider | `mock` echo (keyless) | OpenAI / Gemini / Groq / Anthropic adapters (stubs) |
| Local model | `mock` backend (canned) | llama.cpp server, Qwen2.5-3B Q4_K_M (stub) |
| Store | in-memory | SQLCipher + OS keyring (stub) |
| Router | regex pattern detector (real) | + DeBERTa (ONNX/CPU) + GLiNER (GPU) (stubs) |
| DECOY / ABSTRACT lanes | disabled → downgrade to LOCAL | vault + audit + ledger (stubs) |
| MCQ probes (novel core) | placeholder, **not** implemented | Om's hand-built research core |

Unavailable lanes downgrade to `LOCAL` rather than leak (safety invariant #1). See
[`docs/project/05-status-and-roadmap.md`](docs/project/05-status-and-roadmap.md).

---

## Getting started

Prereqs: **Python 3.11** and [**uv**](https://docs.astral.sh/uv/). A `.python-version`
pins the interpreter; uv fetches it if missing.

```bash
# 1. install dependencies (creates .venv, writes uv.lock)
uv sync --extra dev

# 2. run the tests + the golden-set routing gate
uv run pytest

# 3. start the proxy (keyless mock provider — no API key needed)
uv run sentinia-proxy            # -> http://127.0.0.1:8776/v1
```

Point any OpenAI client at it — zero code changes beyond `base_url`:

```python
from openai import OpenAI

client = OpenAI(base_url="http://127.0.0.1:8776/v1", api_key="whatever")
r = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "explain B-trees"}],
)
print(r.choices[0].message.content)
# Inspect the layer's work in the response headers: X-Sentinia-Lane == "raw"
```

Or with `curl` (note the `X-Sentinia-*` headers):

```bash
curl -i http://127.0.0.1:8776/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{"model":"gpt-4o-mini","messages":[{"role":"user","content":"explain B-trees"}]}'
```

The **CLI**:

```bash
uv run sentiniactl status        # active provider / backend / lanes / detectors
uv run sentiniactl config show   # resolved configuration
```

---

## Developer workflow

```bash
uv run ruff check .        # lint
uv run black --check .     # format check  (uv run black . to apply)
uv run lint-imports        # architecture: dependency direction (import-linter)
uv run mypy                # types
uv run pytest              # unit + safety invariants + golden gate
```

All five are CI gates (`.github/workflows/ci.yml`). `lint-imports` makes the
architecture self-defending: services may not import implementations or external
tech (safety invariant #8).

---

## Repository layout

```
client/            presentation only — no business logic
  proxy_api/       ★ OpenAI-compatible proxy (FastAPI): routes, schemas, headers
  cli/             sentiniactl
  dashboard/       React (future)
engine/            all system logic, reusable by every client
  config/          settings (env), constants (hard caps), YAML loader
  models/          Pydantic data contracts — FROZEN
  interfaces/      abstract base classes — no implementation
  implementations/ external tech isolated here (detectors, providers, backends, …)
  services/        business logic = the 7 planes (routing, vault, audit, ledger, …)
  pipelines/       workflows = LangGraph StateGraph + nodes
  storage/         schema.sql + migrations
  factories.py     DI spine + ablation switchboard
shared/            logger (redaction filter), event bus, timing
configs/           sentinia.yaml, hierarchies, correlations, pools, probe_calib
scripts/           offline/one-shot tools (never imported by engine)
tests/             mirrors engine/ + golden routing gate
docs/              the authoritative living spec  ← read this
```

Dependency direction (CI-enforced): `client → pipelines → services → interfaces →
implementations → external`. Never upward.

---

## Configuration

- Runtime knobs: [`configs/sentinia.yaml`](configs/sentinia.yaml) (provider, lanes,
  thresholds, ablation switches). Because `factories.py` is config-driven, ablations
  are YAML edits, not code branches.
- Secrets: `.env` (copy from [`.env.example`](.env.example)) — **never committed**.

---

## License

TBD (semester project).

# STARTUP.md — running Sentinia

Everything you need to get Sentinia running from a fresh clone. The scaffold runs
**keyless**: the default provider is a `mock` echo, the local model is a `mock`
backend, and the store is in-memory — so the hello-world path works with **no API
keys and no external services**.

> This is the operational quick-start. The authoritative spec lives in
> [`docs/`](docs/README.md); the "what runs vs. what's a stub" table is in
> [`README.md`](README.md) and [`docs/project/05-status-and-roadmap.md`](docs/project/05-status-and-roadmap.md).

---

## 1. Prerequisites

| Tool | Version | Notes |
|---|---|---|
| **Python** | **3.11** | Pinned by [`.python-version`](.python-version). `uv` fetches it if missing — you don't have to install it yourself. |
| **uv** | latest | The only package/venv manager we use. See below. |
| **git** | any | To clone. |

**Install `uv`:**

```powershell
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Verify: `uv --version`.

> We use `uv` for **all** dependency and virtualenv management — do not
> `pip install` or create a venv by hand. `uv` reads `pyproject.toml`, resolves
> against the committed `uv.lock`, and manages `.venv/` for you.

---

## 2. First-time setup

```bash
# from the repo root: C:\Om\Engineering\SEM3\EDI\project\Sentinia
uv sync --extra dev
```

That one command creates `.venv/`, installs the runtime + the dev toolchain
(pytest, ruff, black, mypy, import-linter), and pins Python 3.11.

**Secrets file** (optional for the mock path — only needed for real providers):

```powershell
Copy-Item .env.example .env      # Windows PowerShell
```

```bash
cp .env.example .env             # macOS / Linux
```

`.env` is **never committed**. For the default `mock` provider you can skip this
entirely.

---

## 3. Run it

### Start the proxy

```bash
uv run sentinia-proxy
```

Serves the OpenAI-compatible API at **http://127.0.0.1:8776/v1**.
(Equivalent: `uv run python -m client.proxy_api`.)

Host/port/log-level come from env (`SENTINIA_HOST`, `SENTINIA_PORT`,
`SENTINIA_LOG_LEVEL`) — defaults `127.0.0.1:8776`, `INFO`.

### Smoke-test it

With `curl` — note the `X-Sentinia-*` response headers that show the layer's work:

```bash
curl -i http://127.0.0.1:8776/v1/chat/completions \
  -H "content-type: application/json" \
  -d "{\"model\":\"gpt-4o-mini\",\"messages\":[{\"role\":\"user\",\"content\":\"explain B-trees\"}]}"
# look for:  X-Sentinia-Lane: raw
```

With any OpenAI client — the only change is `base_url`:

```python
from openai import OpenAI

client = OpenAI(base_url="http://127.0.0.1:8776/v1", api_key="whatever")
r = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "explain B-trees"}],
)
print(r.choices[0].message.content)
```

### API surface

| Method | Path | Purpose |
|---|---|---|
| POST | `/v1/chat/completions` | OpenAI-compatible chat (streaming + non-streaming) |
| GET  | `/v1/models` | OpenAI-compatible model list |
| GET  | `/sentinia/ledger` | live per-provider bits-of-identity budget |
| GET  | `/sentinia/session/{id}` | lane/turn history — entity **types** only, never values |
| WS   | `/sentinia/events` | live `TraceEvent` stream (for the dashboard) |

---

## 4. Operator CLI (`sentiniactl`)

Inspect config and state without hitting the HTTP API:

```bash
uv run sentiniactl status          # active provider / backend / detectors / lanes / probers
uv run sentiniactl config show     # full resolved configuration (JSON)
uv run sentiniactl ledger show     # per-provider bit budgets
uv run sentiniactl session <id>    # turn count / provider for a session
```

> `sentiniactl ledger show` uses a fresh in-memory store; for **live** totals
> query the running proxy at `GET /sentinia/ledger`.

---

## 5. Developer workflow — the CI gates

These five commands are exactly what CI runs
([`.github/workflows/ci.yml`](.github/workflows/ci.yml)). Run them before pushing;
if any fails, the PR fails.

```bash
uv run ruff check .        # 1. lint
uv run black --check .     # 2. format check   (drop --check to auto-apply)
uv run lint-imports        # 3. architecture: dependency-direction gate (import-linter)
uv run mypy                # 4. types
uv run pytest              # 5. unit tests + safety invariants + golden routing gate
```

Golden-set routing gate on its own (a CI step of its own too):

```bash
uv run pytest tests/golden -q
```

Run everything in one line:

```bash
uv run ruff check . && uv run black --check . && uv run lint-imports && uv run mypy && uv run pytest
```

> `lint-imports` enforces the load-bearing rule
> `client → pipelines → services → interfaces → implementations → external`.
> `services/` importing an external lib or an implementation is a **build
> failure**, not a style nit (safety invariant #8).

---

## 6. Configuration & secrets

- **Runtime knobs** — [`configs/sentinia.yaml`](configs/sentinia.yaml): active
  provider, enabled lanes, thresholds, and ablation switches. Because
  `engine/factories.py` is config-driven, ablations are YAML edits, not code
  branches.
- **Secrets** — `.env` (copy of [`.env.example`](.env.example)). All variables are
  `SENTINIA_`-prefixed and consumed by `engine/config/settings.py`. Provider API
  keys only matter once you switch `SENTINIA_PROVIDER` off `mock`.

Switch to a real cloud provider (stubs in this scaffold): set
`SENTINIA_PROVIDER=openai` (or `gemini` / `groq` / `anthropic`) and the matching
`SENTINIA_<PROVIDER>_API_KEY` in `.env`.

---

## 7. Troubleshooting

| Symptom | Fix |
|---|---|
| `uv: command not found` | Restart your shell after installing uv (PATH update), or re-run the install command from §1. |
| Wrong Python / build errors | `uv python install 3.11`, then `uv sync --extra dev` again. |
| `Address already in use` on start | Something is on port 8776. Set `SENTINIA_PORT=8777` in `.env` (or your env) and restart. |
| Log warns "local model host is unreachable" | Expected on the scaffold — the `LOCAL` lane uses a mock backend; this is a warning, not an error. |
| `keyring not installed -> using an EPHEMERAL dev key` | Expected on the scaffold — the store is in-memory and `keyring` is an optional `storage` extra. Harmless. |
| Import/lint failures after adding a dependency | New external libs may be imported **only** inside `engine/implementations/`. See [`docs/engineering/01-modular-architecture.md`](docs/engineering/01-modular-architecture.md). |
| Tests pass locally but golden gate is flaky | The golden set (`tests/golden/queries.jsonl`) is a hard CI gate — if your change drops routing accuracy, the change is wrong, not the gate. |

---

## TL;DR

```bash
uv sync --extra dev        # once
uv run pytest              # verify everything is green
uv run sentinia-proxy      # -> http://127.0.0.1:8776/v1
```

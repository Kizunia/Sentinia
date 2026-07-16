# The Proxy API

> *Living document — continuously updated. Last updated: 2026-07*
>
> Implements: **P1 Interception plane** · Decision: [ADR-0003](../architecture/adr/0003-openai-compatible-proxy.md)

---

## Why OpenAI-compatible

The single most important architectural decision in the project. Any existing
client — a chat UI, a script, another agent — points its `base_url` at
`http://localhost:8776/v1` and gets privacy protection with **zero client-side
changes**.

```python
# The entire integration cost for a user:
client = OpenAI(base_url="http://localhost:8776/v1", api_key="whatever")
```

This makes Sentinia a **drop-in SDK**, not an app — which is also the product and
demo story.

---

## Endpoints

### OpenAI-compatible surface

| Method | Path | Notes |
|---|---|---|
| `POST` | `/v1/chat/completions` | primary; streaming (SSE) + non-streaming |
| `GET` | `/v1/models` | lists models Sentinia will proxy to |

### Sentinia-native surface

Kept under `/sentinia/*` so it never pollutes the compatible surface.

| Method | Path | Notes |
|---|---|---|
| `GET` | `/sentinia/session/{id}` | lane history, entity types (never values) |
| `GET` | `/sentinia/ledger` | per-provider bits budgets |
| `WS` | `/sentinia/events` | live `TraceEvent` stream → dashboard |

---

## App factory

`client/proxy_api/app.py`

```python
def create_app() -> FastAPI:
    app = FastAPI(lifespan=lifespan)
    install_redaction_filter()        # safety invariant #4 — global, at startup
    app.include_router(chat.router)
    app.include_router(models.router)
    app.include_router(sentinia.router)
    return app
```

**Lifespan responsibilities:**

- warm the engine (models resident — never load/unload per request; [ADR-0002](../architecture/adr/0002-classifiers-not-llms.md))
- open the encrypted store (key from OS keyring)
- build the LangGraph `StateGraph` once
- install the logging redaction filter **before anything can log**

---

## Request flow through the client layer

```
route handler (chat.py)
  → parse OpenAI schema (schemas_openai.py)
  → build TurnContext                       ← engine/models/turn.py
  → invoke pipeline                         ← engine/pipelines/graph.py
  → map result back to OpenAI schema
  → attach X-Sentinia-* headers             ← headers.py
```

The handler contains **no decisions**. If you find yourself writing `if lane ==`
in `client/`, it belongs in `engine/services/`.

---

## Response headers

`client/proxy_api/headers.py`

| Header | Meaning |
|---|---|
| `X-Sentinia-Lane` | `raw` \| `decoy` \| `abstract` \| `local` |
| `X-Sentinia-Bits-Delta` | bits disclosed this turn |
| `X-Sentinia-Bits-Total` | cumulative bits for this provider |
| `X-Sentinia-Probe-Margin` | max probe margin observed |
| `X-Sentinia-Rewrites` | rewrite iterations used (0–2) |

These make the layer's work **visible without a dashboard** — useful for the demo
and for `curl`-level debugging.

---

## Privacy of the layer itself

Structured logs contain entity **type** tags and metrics only — **never raw
values**. Enforced by a **logging filter class** in `shared/logger.py`, installed
globally in the lifespan.

> This is not a convention. It is [safety invariant #4](../engineering/03-safety-invariants.md),
> and it has a test.

---

## Scope notes

Some provider-specific features (native tool-calling formats, JSON-mode quirks)
may not map cleanly onto the OpenAI schema. **Acceptable — out of scope for the
semester.** Document, don't hack.

---

## Related pages

- [Streaming](01-streaming.md)
- [Sessions](02-sessions.md)
- [Request lifecycle](../architecture/01-request-lifecycle.md)

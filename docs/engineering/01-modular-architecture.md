# Modular Architecture — Organization Standard

> *Living document — continuously updated. Last updated: 2026-07*
>
> This is the org-wide architecture standard, restated with **Sentinia's concrete
> mapping**. The generic principles apply to every repo; the right-hand column is
> how they land here.

---

## Purpose

A scalable, modular, collaborative architecture usable as the foundation for any
project. Goals:

- High maintainability
- Clear separation of responsibilities
- Easy collaboration among multiple developers
- Technology independence
- Replaceable implementations
- Simple testing and future scalability

> Rather than organizing the project around **technologies** (React, FastAPI,
> MongoDB), this architecture organizes the project around **responsibilities**.

---

## Design principles

### 1. Separation of concerns

Each module has a **single responsibility**: configuration, business logic,
storage, AI, authentication, networking. Each module solves one problem only.

*Sentinia:* each **plane** (P1–P7) is one service file. `routing.py` decides
lanes; it does not detect entities, and it does not talk to models.

### 2. Interface before implementation

Business logic should never depend directly on external libraries.

```
Instead of:  Business Logic → Sentence Transformers
Use:         Business Logic → Embedder Interface → Sentence Transformers
```

*Sentinia:* `services/audit.py` depends on `BaseProber`, not on
`llama_cpp` or `requests`. Swapping the probe implementation changes nothing
upstream.

### 3. Replaceable components

Every external dependency should be replaceable. Business logic should not know
which implementation is in use.

*Sentinia's real variation points:*

| Interface | Implementations |
|---|---|
| `BaseDetector` | DeBERTa-ONNX, GLiNER, regex patterns |
| `BaseCloudProvider` | OpenAI, Gemini, Groq, Anthropic |
| `BaseLLMBackend` | llama.cpp server (→ Ollama/vLLM later) |
| `BaseProber` | MCQ logprob, GBNF sweep |
| `BaseAttacker` | OpenAI attacker, Gemini attacker |
| `BaseDecoyGenerator` | person, location, org, numeric |
| `BaseEncryptedStore` | SQLCipher |

**Research bonus the generic standard doesn't mention:** swappable
implementations = **free ablation studies**. Every paper ablation becomes a
config change. See [`00-project-structure.md`](00-project-structure.md#factoriespy--di-and-the-ablation-switchboard).

### 4. Feature independence

A developer working on Authentication should rarely modify Retrieval. This
minimizes merge conflicts.

*Sentinia:* planes map to owners (A/B/C/D). B can build the vault while C builds
probes, because both talk through `engine/models/` and interfaces.

> ⚠️ **The real merge-conflict killer is a frozen contract, not folders.** See
> [`02-frozen-contracts.md`](02-frozen-contracts.md).

---

## The layers

### `client/`
Any user-facing application: React, Next.js, Flutter, Android, iOS, desktop,
Electron, CLI, TUI, Discord/Telegram bot.

Responsibilities: UI, navigation, forms, API calls, local state.
**It should never contain business logic.**

*Sentinia:* three clients — `proxy_api/` (the OpenAI-compatible proxy **is** a
client: a transport adapter over the engine), `dashboard/`, `cli/`. All three
consume the same engine.

### `engine/`
The actual system logic. Everything important happens here. Reusable by multiple
clients.

```
Web App → Engine ← CLI
```

Sub-layers:

| Folder | Contains | Rule |
|---|---|---|
| `config/` | settings, constants, feature flags, defaults | no business logic |
| `models/` | shared data models (User, Message, Chunk…) | **data only**, no logic |
| `interfaces/` | contracts (`BaseEmbedder`, `BaseStorage`…) | **no implementation** |
| `implementations/` | concrete impls of interfaces | **external libs live only here** |
| `services/` | business logic; "how should the system behave?" | no UI, no infrastructure |
| `pipelines/` | workflows orchestrating services | *Sentinia: LangGraph, and only LangGraph* |
| `storage/` | database / vector / cache / filesystem | each type has its own interface |
| `utils/`, `exceptions/` | helpers, error types | |

### `shared/`
Reusable, **not tied to a specific feature**: logger, helpers, validators,
decorators, common types.

*Sentinia:* `logger.py` (the redaction filter — a safety invariant lives here),
`events.py`, `timing.py`.

### `tests/`
Mirror the engine structure. Tests stay close to the code they validate.

---

## Dependency direction

```
Client → Pipelines → Services → Interfaces → Implementations → External Libraries
```

**Dependencies never point upward.**

Example flow:

```
User → Client → API/Controller → Pipeline → Service → Interface → Implementation → DB / AI Model / External API
```

---

## Factory pattern

The engine never directly constructs implementations:

```
get_embedder() → SentenceTransformer | Gemini | OpenAI
```

The rest of the project simply *asks for* an embedder. It doesn't know which
provider is being used. This keeps the system configurable.

*Sentinia:* `engine/factories.py`.

---

## Sentinia-specific cautions on this template

These are deliberate deviations/warnings, learned while mapping the standard onto
this project:

1. **Don't interface everything.** Applied dogmatically, the template produces
   abstraction ceremony that kills velocity. Interface only where a second
   implementation exists or is planned this semester.
2. **Pipelines = LangGraph, full stop.** `pipelines/` contains the `StateGraph`
   wiring and node functions. **Do not invent a second workflow abstraction on
   top of it** — a classic trap when following this template.
3. **Safety rules live in services, never in implementations.** If ANY-FIRE logic
   sat inside a detector, swapping that detector could silently delete the safety
   property. Detectors return **evidence**; `routing.py` **decides**.
4. **Freeze the contract in week 1.** `engine/models/` is what every plane
   touches; treat changes as team-reviewed API changes.

---

## Benefits

Modular · maintainable · testable · replaceable external services · multiple
clients · scalable · clear ownership · better onboarding · fewer merge conflicts
· reusable code.

## Development guidelines

- Every feature has a single responsibility.
- Depend on interfaces, not implementations.
- Business logic in services. Workflows in pipelines. Models are data only.
- Clients hold presentation logic only.
- External libraries isolated inside implementations.
- Configuration is never hardcoded.
- Shared utilities belong in `shared/`.
- Write code that can be replaced without affecting unrelated modules.

## Long-term vision

Build a **reusable engineering foundation** rather than a collection of individual
projects. Every future application — AI, web, mobile, desktop, automation,
backend — shares the same architectural principles. Consistency reduces
onboarding time, improves code quality, and lets the organization build reliable
systems collaboratively while remaining flexible enough to adopt new technologies.

---

## Related pages

- [Project structure](00-project-structure.md)
- [Frozen contracts](02-frozen-contracts.md)
- [Safety invariants](03-safety-invariants.md)

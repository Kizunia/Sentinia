# Learning Path

> *Living document — continuously updated. Last updated: 2026-07*
>
> **You do not need to learn all of this before starting.** You need Tier 0 + Tier
> 1, and enough of Tier 2 to build slice 1. Then learn each layer as the build
> reaches it. Front-loading everything is how projects never start.

---

## Tier 0 — Mental foundation · **must-know** · ~1 week

Before any code, you need the *shape* of the problem in your head.

### a) How LLM inference works — tokens, logprobs, the forward pass

**Non-negotiable.** The novel core (MCQ probes) is *built* on logprobs. If you
don't deeply get what a logprob is, you cannot build or defend the contribution.

| Resource | Why |
|---|---|
| **Andrej Karpathy — "Intro to LLMs" (1 hr talk)** + **"Let's build the GPT Tokenizer"** (YouTube) | free, the best that exists |
| **Jay Alammar — "The Illustrated Transformer"**, **"The Illustrated GPT-2"** | visual, gentle |

**Goal:** explain *"what is the model outputting at each step, and what does a
probability over the next token mean?"*

### b) What a threat model is

Read the intro of **Staab et al., *Beyond Memorization*** (skim the attack, not
the math). **Goal:** articulate "honest-but-curious provider" in your own words.

→ then read [`research/00-threat-model.md`](../research/00-threat-model.md)

---

## Tier 1 — Python + service backbone · **must-know** · ~2 weeks

### a) Modern Python
Type hints, `async`/`await`, **Pydantic v2** (all of `engine/models/` is Pydantic).

- **Pydantic docs** (their tutorial is excellent)
- **FastAPI "Tutorial – User Guide"** — teaches async + Pydantic *together*, which
  is exactly our stack

### b) FastAPI
Our proxy is a FastAPI app pretending to be OpenAI's API. Read the tutorial, then
specifically **streaming responses (SSE)**.

> **Weekend project = literally slice 1:** build a toy proxy that forwards a
> request to OpenAI and streams it back. This is how the project becomes real.

### c) SQLite
Our vault and ledger are SQLite tables. You know Prisma/MySQL — SQLite is simpler.
Skim a "SQLite in 1 hour" guide. SQLCipher is a config detail: learn-as-you-build.

---

## Tier 2 — The ML layer · **concepts must-know**, code as-you-build

### a) Running local models with llama.cpp
- **llama.cpp GitHub README**, "llama.cpp server guide", `llama-cpp-python` tutorials
- Concepts to nail: **quantization** (why Q4_K_M fits 6 GB) and **KV cache** (why it
  eats VRAM). **Maarten Grootendorst's visual guide to quantization** is superb.

> **Milestone that proves the hardware works:** get *any* GGUF model answering on
> the 3050 via `llama-server`.

### b) Text classification / fine-tuning — for the DeBERTa router
- **Hugging Face NLP Course** (free, official) — transformers + fine-tuning a
  classifier. Single best resource; directly teaches what we need.
- Concept: **encoder (BERT/DeBERTa) vs decoder (GPT/Qwen)** — one classifies, one
  generates. Our router uses the first, our auditor the second. **Understanding
  *why* matters for the paper.**

### c) Embeddings + NER concepts
GLiNER usage is just its README — learn-as-you-build.

### d) ONNX Runtime
Pure learn-as-you-build; it's an export step.

---

## Tier 3 — Orchestration · **must-know** · ~days

**LangGraph** — our request path is a `StateGraph`. Read the docs' "Low Level" +
"StateGraph" sections with [our node graph](../architecture/01-request-lifecycle.md)
in mind.

---

## Tier 4 — The math you actually need · **understand, don't master**

Small, and you've done multivariable calculus — you're fine.

### a) Logprobs, softmax, basic probability
The probe scores candidates by likelihood. You need: what softmax does, what
"probability of the true answer above chance" means.
→ **StatQuest (Josh Starmer)** on softmax + cross-entropy. Painless.

### b) Surprisal / bits of information
The **entire ledger** is `−log₂(prevalence)`.
→ **3Blue1Brown** or **StatQuest** on information entropy. One evening.
**Intuition needed:** *rarer fact = more bits = more identifying.* Nothing heavier.

### c) What you do **NOT** need
❌ Homomorphic encryption math · ❌ LWE · ❌ differential privacy proofs.

We **cite** those as related work. Know what each *does* in one sentence; skip the
math entirely.

---

## Tier 5 — Learn-as-you-build · **don't pre-study**

Aho-Corasick (a library call) · GBNF grammars (a config string) · SQLCipher ·
Docker · React dashboard.

---

## Suggested sequencing

| When | What |
|---|---|
| **Weeks 1–2** | Tier 0 + build the toy streaming proxy (Tier 1b) → *the project becomes real, and it's shippable slice 1* |
| **Weeks 3–4** | HF NLP Course (Tier 2b) + get a local model running on the 3050 (Tier 2a) → *both "brains" now work on our hardware* |
| **Week 5+** | Logprobs deeply (Tier 0a + Tier 4a) → **then build the probe** |

Everything else slots in as you hit each layer in the
[build order](../project/05-status-and-roadmap.md).

---

## Where to focus deepest

The genuinely new muscles for this team are:

1. **Logprob-level model interaction** (the probe — no substitute for understanding it)
2. **Fine-tuning a classifier** (the router)

Prior experience with local STT/TTS models, LangGraph, RAG, and embeddings means
nobody is starting cold.

---

## Related pages

- [Onboarding](00-onboarding.md)
- [Probes](../ml/02-probes.md)
- [Local model host](../ml/00-local-model-host.md)

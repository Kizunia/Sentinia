# Streaming & the Re-hydration Buffer

> *Living document — continuously updated. Last updated: 2026-07*

---

## Why this page exists

Streaming is where the proxy gets genuinely hard. The cloud streams tokens
containing **decoys**; the user must see **real values**; and the typing effect
must survive.

---

## The problem

Aho-Corasick matches patterns in a stream — but SSE delivers arbitrary chunks. A
decoy can be **split across chunk boundaries**:

```
chunk 1: "...you should move to Nag"
chunk 2: "pur next year..."
```

A naive per-chunk replace misses `Nagpur` entirely and leaks the decoy to the
user (a correctness bug, not a privacy bug — but it destroys trust in the demo).

## The fix — overlap buffer

Hold back `(max_pattern_length − 1)` characters at the tail of each chunk; prepend
them to the next chunk before matching.

```
buffer = ""
for chunk in cloud_stream:
    text = buffer + chunk
    matched, buffer = automaton.replace_prefix(text, holdback=MAX_LEN-1)
    yield sse(matched)
yield sse(automaton.replace(buffer))   # flush at stream end
```

**Cost:** worst-case added latency ≈ one token. **Benefit:** deterministic,
testable, no runtime fuzzy matching.

> `MAX_LEN` is the longest surface form in the session's decoy map — computed once
> when the automaton is built (`engine/services/rehydration.py`).

---

## Why surface forms are precomputed

The cloud will inflect decoys naturally — that's the *point* of decoys ([ADR-0001](../architecture/adr/0001-decoys-over-placeholders.md)).
So the automaton must already know about `Rahul's`, `Puṇe`, `Nagpur's`.

These are generated at **substitution time** (P3, `vault.py`) and stored in the
`surface_forms` table — **not** discovered at runtime. Deterministic table
lookups, never fuzzy matching.

---

## Non-streaming path

Same automaton, one pass, no buffer. Keep both paths going through the **same**
`rehydration.py` function so they cannot diverge.

---

## Testing

Mandatory cases in `tests/services/test_rehydration.py`:

- decoy split across two chunks
- decoy split across **three** chunks (short chunks)
- decoy at the very end of the stream (flush path)
- possessive/inflected form spanning a boundary
- overlapping decoys (`Nag` and `Nagpur` both in the pool)
- stream with no decoys (must be a no-op, zero latency added)

---

## Related pages

- [Proxy API](00-proxy-api.md)
- [Vault](../storage/01-vault.md)
- [Latency budget](../architecture/03-latency-budget.md)

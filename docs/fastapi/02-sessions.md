# Sessions

> *Living document — continuously updated. Last updated: 2026-07*

---

## Why sessions matter here

Sessions are not a convenience feature in Sentinia — they are **load-bearing for
privacy**:

- **Decoy consistency** — the same real entity must map to the same decoy across
  turns, or the cloud sees a contradictory story (and the mosaic gets *worse*, not
  better).
- **Ledger accounting** — bits accumulate per provider **across** sessions; the
  mosaic gate needs history.
- **Audit context** — a turn is audited against what has already been disclosed,
  not in isolation.

---

## Identity

Keyed by the client-supplied `user`/`session` field in the OpenAI request.
**Fallback:** hash of the first message.

> The fallback is deliberately crude. It's better to occasionally split a session
> (over-counting bits, over-sanitizing) than to merge two users' contexts.
> Fail-closed thinking applies here too.

---

## What a session holds

| Field | Purpose |
|---|---|
| message history | audit + abstraction context |
| decoy map reference | consistency across turns (the map itself lives in the vault) |
| per-session audit cache | avoid re-probing unchanged attributes |
| turn counter | ledger records |

Persisted in SQLite (`sessions.db`). Logic lives in `engine/services/session.py`
— **not** in `client/proxy_api/`.

---

## Cross-session vs in-session

| Scope | Store | Lifetime |
|---|---|---|
| Message history | `sessions.db` | session |
| Decoy mappings | vault (`entity_map`) | **permanent, per user+entity** (HMAC-deterministic) |
| Disclosure bits | ledger (`disclosures`) | **permanent, per provider**, with decay |

This split is why decoys stay stable "next week" while sessions come and go.

---

## Related pages

- [Proxy API](00-proxy-api.md)
- [Vault](../storage/01-vault.md)
- [Ledger](../storage/02-ledger.md)

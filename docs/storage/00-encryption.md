# Encryption & Key Management

> *Living document — continuously updated. Last updated: 2026-07*

---

## What's encrypted

**Everything.** One SQLCipher-encrypted SQLite database holds sessions, the entity
map, surface forms, and disclosures.

| Data | Sensitivity |
|---|---|
| `entity_map.real_value` | **maximum** — the user's actual secrets |
| `entity_map.decoy_value` | high — reveals the mapping if paired with real_value |
| `disclosures` | **maximum** — the complete profile + who knows what |
| `sessions` | high — conversation history |
| `surface_forms` | high — derived from real values |

> There is no "low sensitivity" table here. Treat the whole DB as crown jewels.

---

## Key management

- Key material lives in the **OS keyring** (`keyring` library) — never on disk in
  plaintext, never in `.env`, never in a config file.
- `engine/implementations/storage/keyring_keys.py` is the **only** module that
  touches keys.
- If the keyring is unavailable → `VaultError` → **hard fail the request.**

> **Never** fall back to an unencrypted DB. Never fall back to a default key.
> A privacy layer that silently degrades its own storage is worse than no layer.

---

## The HMAC user key

Decoy selection is deterministic:

```
decoy = pool[HMAC(user_key, entity_id) mod |pool|]
```

`user_key` is a per-install secret in the keyring. This gives **stable decoys with
zero extra state** — no "decoy assignment table" to sync or leak.

Consequence: **losing the key loses decoy consistency**, not just DB access. Back
up the keyring, or accept that old sessions become inconsistent.

---

## What encryption does *not* protect against

Be honest in the threat model:

| Threat | Protected? |
|---|---|
| Stolen laptop, powered off | ✅ yes |
| Someone copying the `.db` file | ✅ yes |
| **Malware running as your user while Sentinia runs** | ❌ **no** — key is in memory |
| Memory dump / cold boot | ❌ no |
| A compromised local model | ❌ no |

**Device compromise is out of scope** ([threat model](../research/00-threat-model.md)).
Encryption at rest raises the bar; it does not eliminate
[limitation #4](../project/04-limitations.md).

---

## Related pages

- [Vault](01-vault.md)
- [Ledger](02-ledger.md)
- [Threat model](../research/00-threat-model.md)

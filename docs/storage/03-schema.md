# Database Schema

> *Living document — continuously updated. Last updated: 2026-07*
>
> Source of truth: `engine/storage/schema.sql` · Migrations: `engine/storage/migrations/`

---

## Engine

**SQLite + SQLCipher** (encrypted at rest), key from OS keyring.
Implementation behind `BaseEncryptedStore` →
`engine/implementations/storage/sqlcipher_store.py`.

---

## Tables

### `entity_map` — the vault (P3)

```sql
CREATE TABLE entity_map (
  entity_id     TEXT PRIMARY KEY,       -- sha256(normalized_value || label)
  label         TEXT NOT NULL,          -- gliner label
  real_value    TEXT NOT NULL,          -- ENCRYPTED COLUMN
  decoy_value   TEXT NOT NULL,
  constraints   JSON,                   -- {magnitude_bucket, jurisdiction_class, ...}
  created_at    INTEGER,
  last_used_at  INTEGER
);
```

### `surface_forms` — morphological variants for re-hydration (P3/P6)

```sql
CREATE TABLE surface_forms (
  entity_id  TEXT,
  form       TEXT,          -- real surface form   ("Pune's")
  decoy_form TEXT,          -- decoy surface form  ("Nagpur's")
  PRIMARY KEY (entity_id, form)
);
```

Precomputed at substitution time → the Aho-Corasick automaton is built from
`decoy_form`. See [streaming](../fastapi/01-streaming.md).

### `disclosures` — the ledger (P5)

```sql
CREATE TABLE disclosures (
  id          INTEGER PRIMARY KEY,
  provider    TEXT,
  session_id  TEXT,
  turn        INTEGER,
  ts          INTEGER,
  attribute   TEXT,          -- 'location', 'employer_sector', ...
  granularity TEXT,          -- node in the hierarchy, e.g. 'metro'
  bits        REAL,          -- surprisal at that granularity
  source      TEXT           -- 'raw-lane' | 'decoy-residual' | 'sweep-estimate'
);
```

> Rows are inserted **only after successful egress** — two-phase commit,
> [safety invariant #2](../engineering/03-safety-invariants.md).

### `sessions` — P1

```sql
CREATE TABLE sessions (
  session_id  TEXT PRIMARY KEY,
  provider    TEXT,
  history     JSON,          -- ENCRYPTED COLUMN
  turn_count  INTEGER,
  created_at  INTEGER,
  last_seen_at INTEGER
);
```

---

## Lifetime & scope

| Data | Scope | Lifetime |
|---|---|---|
| `sessions` | per conversation | session (prunable) |
| `entity_map`, `surface_forms` | **per user + entity** | **permanent** (HMAC-deterministic) |
| `disclosures` | **per provider** | **permanent**, with lazy decay at read |

This split is why decoys stay stable "next week" while sessions come and go.

---

## Migrations

- Forward-only, numbered, in `engine/storage/migrations/`.
- A schema change is a **breaking change** → flag it in the PR
  ([git workflow](../engineering/04-git-workflow.md)).
- Never write a migration that copies `real_value` into an unencrypted temp table.

---

## Related pages

- [Encryption](00-encryption.md)
- [Vault](01-vault.md)
- [Ledger](02-ledger.md)

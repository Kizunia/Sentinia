# Storage Layer — Index

> *Living directory — continuously updated. Last updated: 2026-07*

Everything persisted on disk. **All of it is sensitive** — this is the layer where
a privacy tool can become a surveillance artifact if we get it wrong.

| Page | Plane | Contains |
|---|---|---|
| [`00-encryption.md`](00-encryption.md) | — | SQLCipher, keyring, threat notes |
| [`01-vault.md`](01-vault.md) | P3 | entity map, decoy generation, surface forms |
| [`02-ledger.md`](02-ledger.md) | P5 | bits arithmetic, budgets, decay, the mosaic gate |
| [`03-schema.md`](03-schema.md) | — | full SQL schema + migrations |

**Code:** schemas in `engine/storage/`, implementation in
`engine/implementations/storage/sqlcipher_store.py` behind `BaseEncryptedStore`,
business logic in `engine/services/vault.py` and `engine/services/ledger.py`.

---

## The uncomfortable truth

> The vault and ledger together contain the user's **most sensitive attributes and
> their complete disclosure history** — the perfect theft target. Device compromise
> turns the privacy tool into a dossier.

We mitigate (encryption at rest, OS keyring, no plaintext columns) but **we do not
solve this**. It is [limitation #4](../project/04-limitations.md), stated openly
in the paper. Reviewers will note the irony; we note it first.

# Error Handling & Failure Semantics

> *Living document — continuously updated. Last updated: 2026-07*
>
> **Core principle: every failure path must fail *closed*.** In a privacy layer,
> an error that results in raw data being sent is the worst possible outcome —
> worse than an error the user sees.

---

## Failure table

| Failure | Behaviour | Invariant |
|---|---|---|
| Classifier timeout / crash | **treat as FIRED** → sanitize path | [#1](../engineering/03-safety-invariants.md) |
| GLiNER OOM | CPU fallback; if that fails → treat as fired | #1 |
| Detector disagreement | union of entities, max of severities | #1 |
| Audit still failing after 2 rewrites | `ABSTRACT` if generalizable, else `LOCAL` — **never ship a failing prompt** | [#3](../engineering/03-safety-invariants.md) |
| Vault unavailable / key missing | **hard fail the request** — never send un-decoyed text | #6, #7 |
| Ledger read failure | treat budget as **exhausted** → `LOCAL` | [#2](../engineering/03-safety-invariants.md) |
| Cloud non-200 / timeout | **no ledger commit**; surface error to client | #2 |
| Cloud stream truncated | re-hydrate what arrived; flush buffer; no commit | #2 |
| Re-hydration mismatch | log the *type*, return the safest form, raise for review | #4 |
| Model host down | `LOCAL` lane unavailable → hard fail with clear error | — |

---

## Error shape

Errors are returned in **OpenAI's error format** so clients handle them natively:

```json
{"error": {"message": "...", "type": "sentinia_error", "code": "budget_exhausted"}}
```

Sentinia-specific codes (all documented in `engine/exceptions/errors.py`):

| Code | Exception | Meaning |
|---|---|---|
| `budget_exhausted` | `BudgetExceededError` | provider bits budget crossed; lane forced LOCAL |
| `audit_failed` | `AuditFailedError` | 2 rewrites exhausted; downgraded or refused |
| `vault_unavailable` | `VaultError` | encrypted store or keyring inaccessible |
| `model_host_down` | `BackendError` | llama-server unreachable |

---

## What error messages may contain

**Never raw user values.** Not in the message, not in the `code`, not in the
stack trace, not in the log line. Entity **types** only.

```python
# ❌ raise VaultError(f"no decoy for 'Pune'")
# ✅ raise VaultError("no decoy for entity of type 'city'")
```

This is [safety invariant #4](../engineering/03-safety-invariants.md) and it
applies to exceptions, which developers forget. There is a test.

---

## Degradation is visible, not silent

When a turn downgrades to `LOCAL`, the user gets a 3B answer. **The UI must say
so** (`X-Sentinia-Lane: local` + a dashboard indicator).

Silent quality loss is how users lose trust and disable the layer — the
security-UX death described in [limitations #7](../project/04-limitations.md).

---

## Related pages

- [Safety invariants](../engineering/03-safety-invariants.md)
- [Request lifecycle](../architecture/01-request-lifecycle.md)

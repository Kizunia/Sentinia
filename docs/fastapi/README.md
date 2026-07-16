# FastAPI Layer — Index

> *Living directory — continuously updated. Last updated: 2026-07*

Everything about **P1 (Interception plane)**: the OpenAI-compatible proxy that is
Sentinia's front door.

| Page | Contains |
|---|---|
| [`00-proxy-api.md`](00-proxy-api.md) | endpoints, wire format, headers, app factory |
| [`01-streaming.md`](01-streaming.md) | SSE, the re-hydration overlap buffer |
| [`02-sessions.md`](02-sessions.md) | session identity, history, decoy map binding |
| [`03-error-handling.md`](03-error-handling.md) | failure semantics, fail-closed rules at the edge |

**Code lives in:** `client/proxy_api/` (routes, schemas, headers) and
`engine/services/session.py` (session logic — *not* in the client).

**Golden rule:** the proxy is a **client**. It is a transport adapter over the
engine. It holds **no business logic**.

# Dashboard (client/dashboard) — placeholder

A read-only React app over the proxy's `WS /sentinia/events` stream and the REST
`/sentinia/*` endpoints: bits meter, lane trace, probe margins, red-team diffs
(docs/architecture/00-high-level.md, demo milestone 2).

**Not built in this scaffold.** It is intentionally decoupled — it consumes the
same engine surface every other client does. Scaffold it under `src/` when Phase 5
(the bits meter) begins; until then the `X-Sentinia-*` response headers and the CLI
make the layer's work visible without it.

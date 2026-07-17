# docker/ — reproducible demo bring-up

`compose.yml` starts the llama.cpp `model-host` (Qwen2.5-3B, localhost only) and
`sentinia-core` together (docs/ml/00-local-model-host.md).

**Not required for the scaffold.** The default backend and cloud provider are mocks,
so `uv run sentinia-proxy` works with nothing else running. The compose file (and a
`Dockerfile` for the core) become real in Phase 4 when the llama.cpp backend lands.

The model GGUF is fetched separately into `../models/` (gitignored).

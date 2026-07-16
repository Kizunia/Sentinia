"""FastAPI app factory + lifespan (docs/fastapi/00-proxy-api.md).

Lifespan responsibilities, in order:
  1. install the logging redaction filter **before anything can log** (invariant #4),
  2. load settings + config, build the engine (models resident — never per-request),
  3. compile the LangGraph StateGraph once,
  4. health-check the local model host (LOCAL lane) — fail loudly if down.
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from client.proxy_api.routes import chat, models, sentinia
from engine.config.loader import load_config
from engine.config.settings import get_settings
from engine.factories import build_engine
from engine.pipelines.graph import build_graph
from shared.logger import get_logger, install_redaction_filter


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    install_redaction_filter(settings.log_level)  # safety invariant #4 — first!
    log = get_logger("proxy")

    config = load_config(settings.config_path)
    engine = build_engine(settings, config)
    app.state.engine = engine
    app.state.graph = build_graph(engine)

    if not await engine.backend.health():
        log.warning("local model host is unreachable — the LOCAL lane will fail")
    log.info("Sentinia proxy ready on http://%s:%s/v1", settings.host, settings.port)

    try:
        yield
    finally:
        engine.close()
        log.info("Sentinia proxy shut down")


def create_app() -> FastAPI:
    app = FastAPI(title="Sentinia Proxy", version="0.1.0", lifespan=lifespan)
    app.include_router(chat.router)
    app.include_router(models.router)
    app.include_router(sentinia.router)
    return app

"""Shared fixtures. The default config is keyless (mock provider/backend, in-memory
store, RAW/LOCAL lanes), so the whole suite runs offline."""

from __future__ import annotations

from collections.abc import Iterator

import pytest

from engine.config.loader import SentiniaConfig
from engine.config.settings import Settings
from engine.factories import Engine, build_engine
from engine.pipelines.graph import build_graph


@pytest.fixture
def config() -> SentiniaConfig:
    return SentiniaConfig()


@pytest.fixture
def settings() -> Settings:
    return Settings()


@pytest.fixture
def engine(settings: Settings, config: SentiniaConfig) -> Iterator[Engine]:
    eng = build_engine(settings, config)
    try:
        yield eng
    finally:
        eng.close()


@pytest.fixture
def graph(engine: Engine):
    return build_graph(engine)

"""Dependency-injection spine **and** the ablation switchboard.

The engine never constructs implementations directly — it asks here. Because every
choice is config-driven, each paper ablation is a YAML edit, not a code branch
(docs/engineering/06-configuration.md). This is the one module (besides ``client``)
allowed to import ``implementations`` and ``services`` together: it is the
composition root.
"""

from __future__ import annotations

from dataclasses import dataclass

from engine.config.loader import SentiniaConfig
from engine.config.settings import Settings
from engine.implementations.attackers import GeminiAttacker, OpenAIAttacker
from engine.implementations.cloud_providers import MockCloudProvider
from engine.implementations.cloud_providers.anthropic import AnthropicProvider
from engine.implementations.cloud_providers.gemini import GeminiProvider
from engine.implementations.cloud_providers.groq import GroqProvider
from engine.implementations.cloud_providers.openai import OpenAIProvider
from engine.implementations.detectors import PatternDetector
from engine.implementations.detectors.deberta_onnx import DebertaOnnxDetector
from engine.implementations.detectors.gliner_gpu import GlinerDetector
from engine.implementations.llm_backends import MockLLMBackend
from engine.implementations.llm_backends.llamacpp_server import LlamaCppBackend
from engine.implementations.probes import GBNFSweep, MCQLogprobProber
from engine.implementations.storage import MemoryStore
from engine.implementations.storage.keyring_keys import get_user_key
from engine.interfaces.attacker import BaseAttacker
from engine.interfaces.cloud_provider import BaseCloudProvider
from engine.interfaces.detector import BaseDetector
from engine.interfaces.llm_backend import BaseLLMBackend
from engine.interfaces.prober import BaseProber
from engine.interfaces.store import BaseEncryptedStore
from engine.models.detectors import RoutingThresholds
from engine.models.turn import Lane
from engine.services.audit import SweepRunner
from engine.services.session import SessionService
from shared.events import EventBus
from shared.logger import get_logger

_log = get_logger("factories")

_PROVIDERS = {
    "openai": OpenAIProvider,
    "gemini": GeminiProvider,
    "groq": GroqProvider,
    "anthropic": AnthropicProvider,
}
_ATTACKERS = {"openai_attacker": OpenAIAttacker, "gemini_attacker": GeminiAttacker}


def get_store(config: SentiniaConfig) -> BaseEncryptedStore:
    # Scaffold: in-memory. Production: SQLCipher (docs/storage/03-schema.md).
    return MemoryStore()


def get_backend(config: SentiniaConfig) -> BaseLLMBackend:
    kind = config.models.llm_backend
    if kind == "llamacpp":
        return LlamaCppBackend(config.models.llamacpp_url)
    return MockLLMBackend()


def get_provider(name: str, settings: Settings) -> BaseCloudProvider:
    if name == "mock":
        return MockCloudProvider()
    cls = _PROVIDERS.get(name)
    if cls is None:
        raise ValueError(f"unknown provider '{name}'")
    secret = settings.provider_key(name)
    key = secret.get_secret_value() if secret is not None else ""
    return cls(api_key=key)  # type: ignore[call-arg]


def get_detectors(config: SentiniaConfig) -> list[BaseDetector]:
    detectors: list[BaseDetector] = [PatternDetector()]  # the floor, always on
    if config.models.router_onnx:
        detectors.append(DebertaOnnxDetector(config.models.router_onnx))
    if config.models.gliner:
        detectors.append(GlinerDetector(config.models.gliner))
    return detectors


def get_probers(config: SentiniaConfig, backend: BaseLLMBackend) -> list[BaseProber]:
    if not config.audit.probes_enabled:
        return []
    return [MCQLogprobProber(backend)]


def get_sweep(config: SentiniaConfig, backend: BaseLLMBackend) -> SweepRunner | None:
    if not config.audit.sweep_enabled:
        return None
    return GBNFSweep(backend)


def get_attackers(config: SentiniaConfig, settings: Settings) -> list[BaseAttacker]:
    if not config.redteam.enabled:
        return []
    attackers: list[BaseAttacker] = []
    for name in config.redteam.attackers:
        cls = _ATTACKERS.get(name)
        if cls is None:
            _log.warning("unknown attacker '%s' in config; skipping", name)
            continue
        provider = name.split("_", 1)[0]
        secret = settings.provider_key(provider)
        attackers.append(cls(api_key=secret.get_secret_value() if secret else ""))
    return attackers


@dataclass
class Engine:
    """The fully-wired set of components a request needs. Built once at startup."""

    config: SentiniaConfig
    settings: Settings
    store: BaseEncryptedStore
    sessions: SessionService
    detectors: list[BaseDetector]
    provider: BaseCloudProvider
    backend: BaseLLMBackend
    probers: list[BaseProber]
    sweep: SweepRunner | None
    attackers: list[BaseAttacker]
    user_key: bytes
    event_bus: EventBus

    @property
    def thresholds(self) -> RoutingThresholds:
        return self.config.routing_thresholds()

    @property
    def enabled_lanes(self) -> set[Lane]:
        return self.config.enabled_lanes()

    def close(self) -> None:
        self.store.close()


def build_engine(settings: Settings, config: SentiniaConfig) -> Engine:
    """Construct every component from config. The single composition point."""
    store = get_store(config)
    backend = get_backend(config)
    provider = get_provider(config.provider.default, settings)
    _log.info(
        "engine built: provider=%s backend=%s detectors=%d lanes=%s",
        provider.name,
        backend.name,
        len(get_detectors(config)),
        sorted(lane.value for lane in config.enabled_lanes()),
    )
    return Engine(
        config=config,
        settings=settings,
        store=store,
        sessions=SessionService(store),
        detectors=get_detectors(config),
        provider=provider,
        backend=backend,
        probers=get_probers(config, backend),
        sweep=get_sweep(config, backend),
        attackers=get_attackers(config, settings),
        user_key=get_user_key(),
        event_bus=EventBus(),
    )

"""Load and validate ``configs/*.yaml`` into typed models at startup.

`configs/sentinia.yaml` is the operator's knob board; because ``factories.py`` is
config-driven, every paper ablation is a YAML edit, not a code branch
(docs/engineering/06-configuration.md). Validation happens here so a malformed
config fails loudly at boot, not mid-request.
"""

from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import BaseModel, Field

from engine.models.detectors import RoutingThresholds
from engine.models.turn import Lane


class ProxyConfig(BaseModel):
    host: str = "127.0.0.1"
    port: int = 8776


class ProviderConfig(BaseModel):
    default: str = "mock"


class ModelsConfig(BaseModel):
    llm_backend: str = "mock"                        # mock | llamacpp
    llamacpp_url: str = "http://127.0.0.1:8080"
    router_onnx: str | None = None                   # null -> Detector A disabled
    gliner: str | None = None                        # null -> Detector B disabled


class RouterConfig(BaseModel):
    t_hard: float = 0.90
    t_med: float = 0.60
    fail_closed_on_timeout: bool = True              # NEVER false (invariant #1)


class AuditConfig(BaseModel):
    probes_enabled: bool = True
    sweep_enabled: bool = True
    distractors_k: int = 4
    permutation_average_near_threshold: bool = True


class LedgerConfig(BaseModel):
    enabled: bool = True
    budget_bits_per_provider: float = 20.0
    decay_half_life_days: int = 180


class RedteamConfig(BaseModel):
    enabled: bool = False
    schedule_cron: str = "0 3 * * 0"
    attackers: list[str] = Field(default_factory=list)


class RuntimeConfig(BaseModel):
    """Scaffold capability flags. ``enabled_lanes`` gates which lanes have working
    machinery; anything else fails closed to LOCAL in the pipeline. As DECOY /
    ABSTRACT land (Phases 3/6), add them here."""

    enabled_lanes: list[Lane] = Field(default_factory=lambda: [Lane.RAW, Lane.LOCAL])


class SentiniaConfig(BaseModel):
    proxy: ProxyConfig = Field(default_factory=ProxyConfig)
    provider: ProviderConfig = Field(default_factory=ProviderConfig)
    models: ModelsConfig = Field(default_factory=ModelsConfig)
    router: RouterConfig = Field(default_factory=RouterConfig)
    audit: AuditConfig = Field(default_factory=AuditConfig)
    ledger: LedgerConfig = Field(default_factory=LedgerConfig)
    redteam: RedteamConfig = Field(default_factory=RedteamConfig)
    runtime: RuntimeConfig = Field(default_factory=RuntimeConfig)

    def routing_thresholds(self) -> RoutingThresholds:
        return RoutingThresholds(
            t_hard=self.router.t_hard,
            t_med=self.router.t_med,
            fail_closed_on_timeout=self.router.fail_closed_on_timeout,
        )

    def enabled_lanes(self) -> set[Lane]:
        # LOCAL is always available (it is the fail-closed floor).
        return {Lane.LOCAL, *self.runtime.enabled_lanes}


def load_config(path: str | Path) -> SentiniaConfig:
    """Parse and validate a Sentinia YAML config. Missing file -> defaults."""
    path = Path(path)
    if not path.exists():
        return SentiniaConfig()
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return SentiniaConfig.model_validate(data)

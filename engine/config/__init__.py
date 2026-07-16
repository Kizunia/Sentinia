"""Configuration: settings (env), constants (hard caps), loader (YAML)."""

from engine.config.constants import (
    BITS_UNIQUELY_IDENTIFYING,
    DEFAULT_BUDGET_BITS,
    DEFAULT_DISTRACTORS_K,
    DEFAULT_PROXY_PORT,
    MAX_GENERATIVE_CALLS,
    MAX_REWRITES,
)
from engine.config.loader import SentiniaConfig, load_config
from engine.config.settings import Settings, get_settings

__all__ = [
    "MAX_REWRITES",
    "MAX_GENERATIVE_CALLS",
    "DEFAULT_BUDGET_BITS",
    "DEFAULT_DISTRACTORS_K",
    "DEFAULT_PROXY_PORT",
    "BITS_UNIQUELY_IDENTIFYING",
    "SentiniaConfig",
    "load_config",
    "Settings",
    "get_settings",
]

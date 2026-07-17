"""Runtime settings from the environment (``pydantic-settings``).

Secrets (provider API keys) live here, sourced from ``.env`` / real env vars —
never from a committed config file. Everything is prefixed ``SENTINIA_``.
"""

from __future__ import annotations

import functools
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Environment-sourced settings. See ``.env.example``."""

    model_config = SettingsConfigDict(
        env_prefix="SENTINIA_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Proxy
    host: str = "127.0.0.1"
    port: int = 8776
    log_level: str = "INFO"

    # Active provider (mock | openai | gemini | groq | anthropic)
    provider: str = "mock"

    # Config file
    config_path: Path = Path("configs/sentinia.yaml")

    # Provider API keys (secrets)
    openai_api_key: SecretStr | None = None
    gemini_api_key: SecretStr | None = None
    groq_api_key: SecretStr | None = None
    anthropic_api_key: SecretStr | None = None

    def provider_key(self, provider: str) -> SecretStr | None:
        return {
            "openai": self.openai_api_key,
            "gemini": self.gemini_api_key,
            "groq": self.groq_api_key,
            "anthropic": self.anthropic_api_key,
        }.get(provider)


@functools.lru_cache
def get_settings() -> Settings:
    """Process-wide settings singleton."""
    return Settings()

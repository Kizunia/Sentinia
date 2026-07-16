"""P1 — the OpenAI-compatible proxy (Sentinia's front door). See docs/fastapi/."""

from client.proxy_api.app import create_app

__all__ = ["create_app"]

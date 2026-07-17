"""Presentation layer — transport adapters over the engine. **No business logic.**

Three clients share one engine: the OpenAI-compatible ``proxy_api`` (the product's
main surface), the ``cli`` (sentiniactl), and the ``dashboard`` (React, future). If
you find yourself writing ``if lane ==`` here, it belongs in ``engine/services/``.
"""

"""Local model host implementations: mock (default) + llama.cpp (stub)."""

from engine.implementations.llm_backends.mock import MockLLMBackend

__all__ = ["MockLLMBackend"]

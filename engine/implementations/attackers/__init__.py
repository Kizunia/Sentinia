"""Red-team attacker adapters (P7). Stubs — require a frontier API key."""

from engine.implementations.attackers.gemini_attacker import GeminiAttacker
from engine.implementations.attackers.openai_attacker import OpenAIAttacker

__all__ = ["GeminiAttacker", "OpenAIAttacker"]

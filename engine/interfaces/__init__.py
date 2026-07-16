"""Contracts — abstract base classes only, **no implementation code**.

An interface exists only where a second implementation exists or is planned this
semester (docs/engineering/00-project-structure.md). Concrete classes live in
``engine/implementations/`` and are wired by ``engine/factories.py``.
"""

from engine.interfaces.attacker import BaseAttacker
from engine.interfaces.cloud_provider import BaseCloudProvider
from engine.interfaces.decoy_generator import BaseDecoyGenerator
from engine.interfaces.detector import BaseDetector
from engine.interfaces.llm_backend import BaseLLMBackend
from engine.interfaces.prober import BaseProber
from engine.interfaces.store import BaseEncryptedStore

__all__ = [
    "BaseAttacker",
    "BaseCloudProvider",
    "BaseDecoyGenerator",
    "BaseDetector",
    "BaseLLMBackend",
    "BaseProber",
    "BaseEncryptedStore",
]

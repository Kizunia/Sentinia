"""Concrete implementations of the interfaces. **External tech lives ONLY here.**

Everything above this layer (services/interfaces/models) must remain free of
``transformers``/``onnxruntime``/provider SDKs/``llama_cpp`` (safety invariant #8,
CI-enforced). Each module is swappable via ``engine/factories.py``.
"""

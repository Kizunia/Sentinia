"""Detector A — DeBERTa-v3-small sensitivity classifier (ONNX int8, CPU).

**Placeholder / stub (Phase 2).** Multi-label sensitivity + a severity head, run on
CPU via onnxruntime to protect the GPU VRAM budget (docs/ml/01-router.md).

Import-safe: onnxruntime is imported lazily inside ``__init__`` so this module can
be imported without the ``ml`` extra installed. ``factories.get_detectors`` only
constructs it when ``models.router_onnx`` is set (it is null in the scaffold), so
the missing dependency never affects the hello-world path.
"""

from __future__ import annotations

from engine.exceptions.errors import BackendError
from engine.interfaces.detector import BaseDetector
from engine.models.detectors import DetectorOutput
from engine.models.turn import TurnContext


class DebertaOnnxDetector(BaseDetector):
    name = "deberta"

    def __init__(self, model_path: str) -> None:
        try:
            import onnxruntime  # noqa: F401  (lazy; only when configured)
        except ImportError as exc:  # pragma: no cover - depends on optional extra
            raise BackendError(
                "DeBERTa detector unavailable: install the 'ml' extra and build the "
                "int8 ONNX router (scripts/train_router.py)."
            ) from exc
        self.model_path = model_path
        # TODO(A, Phase 2): load the ONNX session + tokenizer here.

    def detect(self, text: str, ctx: TurnContext) -> DetectorOutput:  # pragma: no cover
        # TODO(A, Phase 2): tokenize -> run session -> map logits to labels+severity.
        raise NotImplementedError("DeBERTa detector is a Phase-2 stub.")

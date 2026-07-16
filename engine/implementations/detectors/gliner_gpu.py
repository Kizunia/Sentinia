"""Detector B — GLiNER-medium zero-shot entity extractor (GPU-resident).

**Placeholder / stub (Phase 2).** Catches implicit entities regex misses ("my sugar
levels" -> medical_condition). Import-safe: ``gliner`` is imported lazily. Only
constructed by ``factories.get_detectors`` when ``models.gliner`` is set (null in
the scaffold). See docs/ml/01-router.md.
"""

from __future__ import annotations

from engine.exceptions.errors import BackendError
from engine.interfaces.detector import BaseDetector
from engine.models.detectors import DetectorOutput
from engine.models.turn import TurnContext

_DEFAULT_LABELS = (
    "person",
    "org",
    "city",
    "salary",
    "medical_condition",
    "account_no",
    "date_of_birth",
)


class GlinerDetector(BaseDetector):
    name = "gliner"

    def __init__(self, model_name: str, labels: tuple[str, ...] = _DEFAULT_LABELS) -> None:
        try:
            import gliner  # noqa: F401  (lazy; only when configured)
        except ImportError as exc:  # pragma: no cover - depends on optional extra
            raise BackendError(
                "GLiNER detector unavailable: install the 'ml' extra."
            ) from exc
        self.model_name = model_name
        self.labels = labels
        # TODO(A/B, Phase 2): load GLiNER model onto GPU here.

    def detect(self, text: str, ctx: TurnContext) -> DetectorOutput:  # pragma: no cover
        # TODO(A/B, Phase 2): model.predict_entities(text, self.labels) -> DetectedEntity.
        raise NotImplementedError("GLiNER detector is a Phase-2 stub.")

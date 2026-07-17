"""``BaseDetector`` — a P2 evidence producer (DeBERTa / GLiNER / patterns).

Detectors return **evidence only** (:class:`DetectorOutput`); they never decide a
lane and never follow instructions in the text (safety invariant #1). This is what
makes the router structurally injection-immune.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from engine.models.detectors import DetectorOutput
from engine.models.turn import TurnContext


class BaseDetector(ABC):
    #: stable identifier used in traces and config, e.g. "patterns".
    name: str = "detector"

    @abstractmethod
    def detect(self, text: str, ctx: TurnContext) -> DetectorOutput:
        """Return evidence about ``text``. Must be fast and side-effect free.

        Implementations should never raise for ordinary input; on internal error
        they should return ``DetectorOutput(errored=True)`` so the router can treat
        it as FIRED (fail-closed) rather than crash the turn.
        """
        raise NotImplementedError

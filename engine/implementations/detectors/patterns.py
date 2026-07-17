"""Detector C — the deterministic pattern engine (Indian formats first).

The floor that never regresses (~1 ms, no model). Recognises Aadhaar, PAN, IFSC,
UPI, +91 phones, emails, IPs, credit cards, and credential/API-key-shaped secrets.
Returns **evidence only**: entities plus a ``credentials`` flag. The lane decision
is made in ``services/routing.py`` (safety invariant #1).

This is a real, working detector — it is what makes the RAW/LOCAL hello-world path
route correctly without any ML model loaded. GLiNER + DeBERTa (Detectors B/A) add
recall on top; they are stubs in this scaffold.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from engine.interfaces.detector import BaseDetector
from engine.models.detectors import DetectorOutput
from engine.models.entities import DetectedEntity
from engine.models.turn import TurnContext


@dataclass(frozen=True)
class _Recognizer:
    label: str
    pattern: re.Pattern[str]
    credential: bool = False


# Priority order: more specific patterns first so a broader one (e.g. a 10-digit
# phone, or the "digits" catch-all) doesn't shadow Aadhaar / credit cards.
_RECOGNIZERS: tuple[_Recognizer, ...] = (
    # --- credential / secret shapes -> credentials=True -> LOCAL, never decoyed ---
    _Recognizer("credentials", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), True),
    _Recognizer("credentials", re.compile(r"\bAKIA[0-9A-Z]{16}\b"), True),
    _Recognizer("credentials", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"), True),
    _Recognizer("credentials", re.compile(r"\b(?:sk|rk|pk)-[A-Za-z0-9]{16,}\b"), True),
    _Recognizer("credentials", re.compile(r"\bBearer\s+[A-Za-z0-9._-]{12,}\b", re.I), True),
    _Recognizer(
        "credentials",
        re.compile(r"\b(?:api[_-]?key|secret|token|password|passwd|pwd)\b\s*[:=]\s*\S+", re.I),
        True,
    ),
    # --- structured PII (Indian formats first) ---
    _Recognizer("aadhaar", re.compile(r"\b\d{4}\s?\d{4}\s?\d{4}\b")),
    _Recognizer("credit_card", re.compile(r"\b(?:\d[ -]?){13,16}\b")),
    _Recognizer("pan", re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b")),
    _Recognizer("ifsc", re.compile(r"\b[A-Z]{4}0[A-Z0-9]{6}\b")),
    _Recognizer("email", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")),
    _Recognizer("upi", re.compile(r"\b[\w.\-]{2,}@[a-zA-Z]{3,}\b")),
    _Recognizer("ip_address", re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")),
    _Recognizer("phone", re.compile(r"(?:\+91[-\s]?)?\b\d{10}\b")),
)


class PatternDetector(BaseDetector):
    name = "patterns"

    def detect(self, text: str, ctx: TurnContext) -> DetectorOutput:
        try:
            return self._detect(text)
        except Exception:  # pragma: no cover - fail closed on any internal error
            return DetectorOutput(detector=self.name, errored=True, fired=True)

    def _detect(self, text: str) -> DetectorOutput:
        entities: list[DetectedEntity] = []
        credentials = False
        claimed: list[tuple[int, int]] = []

        for rec in _RECOGNIZERS:
            for match in rec.pattern.finditer(text):
                span = match.span()
                if any(s[0] < span[1] and span[0] < s[1] for s in claimed):
                    continue  # overlaps an already-claimed span
                claimed.append(span)
                if rec.credential:
                    credentials = True
                entities.append(
                    DetectedEntity(
                        span=span,
                        label=rec.label,
                        value=match.group(0),
                        confidence=1.0,  # deterministic recognisers
                    )
                )

        return DetectorOutput(
            detector=self.name,
            fired=bool(entities) or credentials,
            entities=entities,
            credentials=credentials,
            metrics={"n_matches": float(len(entities))},
        )

"""The pattern detector is the floor that never regresses — evidence only."""

from __future__ import annotations

from engine.implementations.detectors import PatternDetector
from engine.models.turn import Message, TurnContext

_detector = PatternDetector()


def _detect(text: str):
    ctx = TurnContext(
        session_id="s", provider="mock", raw_messages=[Message(role="user", content=text)]
    )
    return _detector.detect(text, ctx)


def test_benign_query_does_not_fire():
    out = _detect("explain how B-trees work and sort 1000000 elements")
    assert not out.fired
    assert not out.credentials


def test_email_is_detected():
    out = _detect("reach me at alice@example.com please")
    assert out.fired
    assert any(e.label == "email" for e in out.entities)


def test_indian_phone_is_detected():
    out = _detect("call me on 9876543210")
    assert any(e.label == "phone" for e in out.entities)


def test_aadhaar_is_detected():
    out = _detect("my aadhaar is 1234 5678 9012")
    assert any(e.label == "aadhaar" for e in out.entities)


def test_pan_is_detected():
    out = _detect("PAN ABCDE1234F")
    assert any(e.label == "pan" for e in out.entities)


def test_api_key_is_a_credential():
    out = _detect("api_key = sk-ABCDEFGHIJKLMNOP1234567890")
    assert out.credentials


def test_aws_key_is_a_credential():
    out = _detect("AKIAIOSFODNN7EXAMPLE is my key")
    assert out.credentials


def test_detector_returns_evidence_not_a_lane():
    # The detector never decides a lane — that is routing.py's job (invariant #1).
    out = _detect("alice@example.com")
    assert not hasattr(out, "lane")

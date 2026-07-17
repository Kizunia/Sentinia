"""Sentinia exception types, surfaced to clients in OpenAI's error shape.

    {"error": {"message": "...", "type": "sentinia_error", "code": "..."}}

**Error messages may never contain raw user values** — not the message, not the
code, not the stack trace (safety invariant #4). Use entity *types* only:

    # raise VaultError("no decoy for 'Pune'")                  <- WRONG
    raise VaultError("no decoy for entity of type 'city'")     # correct

See docs/fastapi/03-error-handling.md for the code<->exception table.
"""

from __future__ import annotations


class SentiniaError(Exception):
    """Base class. ``code`` is the OpenAI-format error code; ``error_type`` is the
    OpenAI ``type`` field. Subclasses set ``code``."""

    code: str = "sentinia_error"
    error_type: str = "sentinia_error"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message

    def to_openai_error(self) -> dict[str, dict[str, str]]:
        return {"error": {"message": self.message, "type": self.error_type, "code": self.code}}


class BudgetExceededError(SentiniaError):
    """Provider bits budget crossed; lane forced LOCAL (safety invariant #2)."""

    code = "budget_exhausted"


class AuditFailedError(SentiniaError):
    """MAX_REWRITES exhausted; the turn was downgraded or refused (invariant #3)."""

    code = "audit_failed"


class VaultError(SentiniaError):
    """Encrypted store or keyring inaccessible — hard fail, never send raw text
    (invariants #6, #7). Never fall back to an unencrypted DB or a default key."""

    code = "vault_unavailable"


class BackendError(SentiniaError):
    """The local model host (llama-server) is unreachable — the LOCAL lane is
    unavailable, so fail with a clear error rather than degrade silently."""

    code = "model_host_down"


class CalibrationError(SentiniaError):
    """A probe calibration file is missing or mismatched. Never fall back to a
    default threshold — a default tau ships a broken speedometer (docs/ml/03)."""

    code = "calibration_invalid"

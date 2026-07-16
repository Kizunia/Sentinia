"""Typed error hierarchy. Import from here: ``from engine.exceptions import ...``."""

from engine.exceptions.errors import (
    AuditFailedError,
    BackendError,
    BudgetExceededError,
    CalibrationError,
    SentiniaError,
    VaultError,
)

__all__ = [
    "SentiniaError",
    "AuditFailedError",
    "BackendError",
    "BudgetExceededError",
    "CalibrationError",
    "VaultError",
]

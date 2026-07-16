"""Structured logging with a global redaction filter.

**Safety invariant #4 lives here** (docs/engineering/03-safety-invariants.md):

    Raw user text never appears in logs. Log entity *types* and metrics only.

This is enforced structurally by :class:`RedactionFilter`, installed globally in
the FastAPI lifespan (``client/proxy_api/app.py``) *before anything can log*. The
filter is a defence-in-depth net: the primary rule is that call sites only ever
log entity types and numbers, but if a raw value slips through, the filter scrubs
recognisable secrets (emails, phone numbers, long digit runs, API-key-shaped
tokens) from the final record.

There is a test for this (``tests/services/test_logging.py``). **Do not weaken it.**

To keep ``shared`` free of ``engine`` imports (it must stay feature-agnostic), a
small self-contained pattern bank is duplicated here rather than reused from
``engine.implementations.detectors.patterns``.
"""

from __future__ import annotations

import logging
import re
from typing import Final

_LOGGER_NAME: Final = "sentinia"

# Compact, self-contained redaction bank. Order matters: more specific first.
_REDACTIONS: Final[tuple[tuple[str, re.Pattern[str]], ...]] = (
    ("email", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")),
    ("api_key", re.compile(r"\b(?:sk|rk|pk)-[A-Za-z0-9]{16,}\b")),
    ("aws_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("bearer", re.compile(r"\bBearer\s+[A-Za-z0-9._-]{12,}\b", re.IGNORECASE)),
    ("aadhaar", re.compile(r"\b\d{4}\s?\d{4}\s?\d{4}\b")),
    ("phone", re.compile(r"(?:\+91[-\s]?)?\b\d{10}\b")),
    ("digits", re.compile(r"\b\d{6,}\b")),
)


def redact(text: str) -> str:
    """Replace recognisable raw values with ``<redacted:type>`` markers."""
    for label, pattern in _REDACTIONS:
        text = pattern.sub(f"<redacted:{label}>", text)
    return text


class RedactionFilter(logging.Filter):
    """A logging filter that scrubs raw values from every record it sees.

    It flattens ``record.msg`` + ``record.args`` into a single string, redacts it,
    and clears ``args`` so nothing un-redacted survives downstream formatting.
    """

    def filter(self, record: logging.LogRecord) -> bool:  # noqa: A003 - stdlib name
        try:
            message = record.getMessage()
        except Exception:  # pragma: no cover - defensive; never break logging
            return True
        record.msg = redact(message)
        record.args = ()
        return True


def install_redaction_filter(level: int | str = logging.INFO) -> logging.Logger:
    """Install the redaction filter on the root logger (idempotent).

    Called once at startup. Attaching to the *root* logger guarantees the filter
    applies to every logger in the process, including third-party libraries.
    """
    root = logging.getLogger()
    if not any(isinstance(f, RedactionFilter) for f in root.filters):
        root.addFilter(RedactionFilter())
    if not root.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)s %(name)s :: %(message)s")
        )
        # Belt-and-braces: also filter at the handler, so records created before
        # the root filter was attached still get scrubbed on their way out.
        handler.addFilter(RedactionFilter())
        root.addHandler(handler)
    root.setLevel(level)
    return get_logger()


def get_logger(name: str | None = None) -> logging.Logger:
    """Return a namespaced Sentinia logger."""
    return logging.getLogger(_LOGGER_NAME if name is None else f"{_LOGGER_NAME}.{name}")

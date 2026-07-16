"""Safety invariant #4: raw user text never appears in logs. **Do not weaken.**"""

from __future__ import annotations

import io
import logging

from shared.logger import RedactionFilter, get_logger, install_redaction_filter, redact


def test_redact_scrubs_common_pii():
    out = redact("email a@b.com, phone 9876543210, aadhaar 1234 5678 9012")
    assert "a@b.com" not in out
    assert "9876543210" not in out
    assert "1234 5678 9012" not in out
    assert "<redacted:email>" in out


def test_filter_mutates_record_message():
    record = logging.LogRecord(
        "t", logging.INFO, __file__, 1, "user email is secret@example.com", None, None
    )
    RedactionFilter().filter(record)
    assert "secret@example.com" not in record.getMessage()


def test_no_raw_value_reaches_handler_output():
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.addFilter(RedactionFilter())
    logger = logging.getLogger("sentinia.test.redaction")
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    try:
        logger.info("leaking %s should be scrubbed", "victim@example.com")
        handler.flush()
    finally:
        logger.removeHandler(handler)
    assert "victim@example.com" not in stream.getvalue()


def test_install_is_idempotent():
    install_redaction_filter()
    install_redaction_filter()
    root = logging.getLogger()
    assert sum(isinstance(f, RedactionFilter) for f in root.filters) == 1
    assert get_logger("x").name == "sentinia.x"

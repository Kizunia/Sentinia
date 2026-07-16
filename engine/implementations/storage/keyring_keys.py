"""OS-keyring key management — the ONLY module that touches key material.

The per-install ``user_key`` drives both DB encryption and HMAC decoy selection.
Losing it loses decoy consistency, not just DB access (docs/storage/00-encryption.md).

**Scaffold behaviour:** if the ``keyring`` library isn't installed we generate an
*ephemeral* per-process key and log a loud warning — decoys won't be stable across
restarts. This is a dev-only convenience; production requires the real keyring and
must never silently use a default key.
"""

from __future__ import annotations

import os

from shared.logger import get_logger

_log = get_logger("keyring")
_SERVICE = "sentinia"
_USERNAME = "user_key"
_EPHEMERAL_KEY: bytes | None = None


def get_user_key() -> bytes:
    """Return the per-install HMAC/encryption key as bytes."""
    try:
        import keyring
    except ImportError:
        _log.warning("keyring not installed -> using an EPHEMERAL dev key (decoys unstable)")
        return _ephemeral_key()

    stored = keyring.get_password(_SERVICE, _USERNAME)
    if stored is not None:
        return bytes.fromhex(stored)

    key = os.urandom(32)
    keyring.set_password(_SERVICE, _USERNAME, key.hex())
    _log.info("provisioned a new per-install user key in the OS keyring")
    return key


def _ephemeral_key() -> bytes:
    # Stable within a process so decoys are consistent for the lifetime of the run.
    global _EPHEMERAL_KEY
    if _EPHEMERAL_KEY is None:
        _EPHEMERAL_KEY = os.urandom(32)
    return _EPHEMERAL_KEY

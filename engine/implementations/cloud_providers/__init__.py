"""Cloud provider adapters (P6). Mock (default) + real vendor stubs.

The only place outbound cloud calls may originate, besides attackers (safety
invariant #9).
"""

from engine.implementations.cloud_providers.mock import MockCloudProvider

__all__ = ["MockCloudProvider"]

"""Hard caps and defaults. **FROZEN CONTRACT — safety-relevant.**

Some of these encode safety invariants (docs/engineering/03-safety-invariants.md)
and must not be changed without an ADR and team review.
"""

from __future__ import annotations

from typing import Final

# --- Safety invariant #3: bounded rewriting ---------------------------------
# After this many failed audit-rewrite iterations, downgrade the lane — never
# ship a failing prompt, never loop unbounded. Honored in services/audit.py.
MAX_REWRITES: Final[int] = 2

# Worst-case generative calls per turn (sweep + up to 2 rewrites). O(1) by design;
# see docs/architecture/03-latency-budget.md.
MAX_GENERATIVE_CALLS: Final[int] = 3

# --- Ledger defaults (docs/storage/02-ledger.md) ----------------------------
DEFAULT_BUDGET_BITS: Final[float] = 20.0
BITS_UNIQUELY_IDENTIFYING: Final[float] = 33.0   # ~uniquely identifies a human
DEFAULT_DECAY_HALF_LIFE_DAYS: Final[int] = 180

# --- Audit defaults (docs/ml/02-probes.md) ----------------------------------
DEFAULT_DISTRACTORS_K: Final[int] = 4             # 5-option MCQ (true + 4)

# --- Proxy defaults (docs/fastapi/00-proxy-api.md) --------------------------
DEFAULT_PROXY_HOST: Final[str] = "127.0.0.1"
DEFAULT_PROXY_PORT: Final[int] = 8776

# Response headers exposing per-turn work (docs/architecture/01-request-lifecycle.md).
HEADER_LANE: Final[str] = "X-Sentinia-Lane"
HEADER_BITS_DELTA: Final[str] = "X-Sentinia-Bits-Delta"
HEADER_BITS_TOTAL: Final[str] = "X-Sentinia-Bits-Total"
HEADER_PROBE_MARGIN: Final[str] = "X-Sentinia-Probe-Margin"
HEADER_REWRITES: Final[str] = "X-Sentinia-Rewrites"

"""Produce per-attribute probe calibration -> configs/probe_calib/<attr>.json.

**Stub (Phase 4). Owner: Om.** Runs the two calibration invariants on a held-out
set: null calibration (no-signal texts -> p(true) ~= 1/(k+1), sets tau) and power
validation (explicit texts -> p(true) > 0.9). See docs/ml/03-calibration.md.
"""

from __future__ import annotations

import argparse


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--attribute", required=True)
    parser.add_argument("--out", default="configs/probe_calib")
    args = parser.parse_args()
    raise SystemExit(
        f"calibrate_probes is a Phase-4 stub (attribute={args.attribute}, out={args.out})."
    )


if __name__ == "__main__":
    main()

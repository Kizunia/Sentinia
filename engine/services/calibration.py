"""P4 — probe calibration loading & validation. Owner: Om.

Distractor quality and per-attribute tau determine whether a probe measures
anything at all. This module loads the versioned ``configs/probe_calib/<attr>.json``
artifacts and **fails loudly** if one is missing or was calibrated against a
different model/pool — a default tau ships a broken speedometer (docs/ml/03).
"""

from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel

from engine.exceptions.errors import CalibrationError

_CALIB_DIR = Path("configs/probe_calib")


class Calibration(BaseModel):
    """One attribute's calibration artifact (docs/ml/03-calibration.md)."""

    attribute: str
    k: int
    null_baseline: float          # measured chance level (not the theoretical 1/(k+1))
    tau: float                    # per-attribute flag threshold
    power_at_explicit: float      # p(true) when the value is explicitly stated (>0.9)
    n_calibration_samples: int
    pool_version: str
    model: str


def load_calibration(
    attribute: str,
    *,
    model: str,
    pool_version: str,
    calib_dir: str | Path = _CALIB_DIR,
) -> Calibration:
    """Load and validate the calibration for ``attribute``. Raises
    :class:`CalibrationError` if missing or mismatched — never returns a default."""
    path = Path(calib_dir) / f"{attribute}.json"
    if not path.exists():
        raise CalibrationError(f"missing calibration for attribute '{attribute}'")

    calib = Calibration.model_validate_json(path.read_text(encoding="utf-8"))
    if calib.model != model:
        raise CalibrationError(
            f"calibration for '{attribute}' was made for model '{calib.model}', "
            f"current model is '{model}' — recalibrate"
        )
    if calib.pool_version != pool_version:
        raise CalibrationError(
            f"calibration for '{attribute}' used pool '{calib.pool_version}', "
            f"current pool is '{pool_version}' — recalibrate"
        )
    return calib

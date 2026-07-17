# configs/probe_calib/ — per-attribute calibration artifacts

**Generated** by `scripts/calibrate_probes.py`, but **versioned in git** — they are
experimental artifacts and reproducibility depends on them (docs/ml/03-calibration.md).

Each `<attribute>.json` carries `null_baseline` (measured chance level, sets `tau`),
`power_at_explicit` (must be > 0.9), and the `model` + `pool_version` it was
calibrated against. **Change the model or the pool → recalibrate.** A missing file
for an attribute is a hard error at load time — never a default `tau`.

`location.json` here is a **sample shape**, not a real calibration.

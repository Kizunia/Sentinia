"""Fine-tune the DeBERTa sensitivity classifier + value-dependence head, export ONNX int8.

**Stub (Phase 2). Owner: Dev A.** Data: PUPA + ai4privacy/pii-masking-300k + synthetic
(incl. Hinglish) + hard negatives. See docs/ml/01-router.md.
"""

from __future__ import annotations

import argparse


def main() -> None:
    argparse.ArgumentParser(description=__doc__).parse_args()
    raise SystemExit("train_router is a Phase-2 stub.")


if __name__ == "__main__":
    main()

"""P6 — re-hydration: replace decoys with real values in the cloud response.

**Placeholder (Phase 3).** The production path is a streaming-safe Aho-Corasick
automaton over precomputed surface forms, with an overlap buffer so matches split
across SSE chunks are caught (docs/fastapi/01-streaming.md). Both the streaming and
non-streaming paths must go through this one function so they cannot diverge.

The scaffold uses a simple longest-first string replacement, which is correct for
the non-streaming case and a no-op when there are no decoys (the RAW/LOCAL path).
"""

from __future__ import annotations


def rehydrate(text: str, decoy_to_real: dict[str, str]) -> str:
    """Replace decoy surface forms with real values. Longest keys first so a
    longer form (``Nagpur's``) wins over a shorter one (``Nagpur``)."""
    if not decoy_to_real:
        return text  # no decoys -> zero-cost no-op
    for decoy in sorted(decoy_to_real, key=len, reverse=True):
        text = text.replace(decoy, decoy_to_real[decoy])
    return text

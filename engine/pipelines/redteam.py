"""P7 — async red-team replayer. **Placeholder (Phase 7).**

A weekly (APScheduler) job that replays already-sent outbound texts against a
rotating frontier attacker to measure *realized* leakage, then proposes a
recalibration as a config PR the user approves — never a silent mutation. Owner: Om.
See docs/ml/05-redteam.md.

Off the request path; opt-in (``redteam.enabled``); needs its own API key. Droppable
if the semester collapses — but drop it last (reviewers' favourite component).
"""

from __future__ import annotations

from engine.factories import Engine
from engine.models.audit import SweepFinding
from shared.logger import get_logger

_log = get_logger("redteam")


async def replay_once(engine: Engine, texts: list[str]) -> list[SweepFinding]:
    """Replay ``texts`` against each configured attacker (rotated) and aggregate the
    inferred attributes. Scoring against vault ground truth -> miss records is
    Phase-7 work."""
    if not engine.attackers:
        _log.info("red-team disabled or no attackers configured; skipping replay")
        return []
    findings: list[SweepFinding] = []
    for attacker in engine.attackers:
        # TODO(Om, Phase 7): shuffle/strip metadata; score guesses vs vault ground
        # truth; emit miss records; propose a recalibration config PR.
        findings.extend(await attacker.profile(texts))
    return findings

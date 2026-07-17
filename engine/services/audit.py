"""P4 — assurance orchestration: probes + sweep + capped rewrite. Owner: Om.

Before anything leaves, verify known secrets don't leak (targeted probes), sweep
for unknown inferences, and rewrite **at most ``MAX_REWRITES`` times** before
downgrading the lane — never ship a failing prompt (safety invariant #3).

**Placeholder.** The probe/sweep primitives are injected (interfaces / structural
``SweepRunner``), so this file never imports implementations. The scaffold has no
registered secrets to probe, so the audit passes; the capped-rewrite loop structure
is documented below and honored via ``MAX_REWRITES``.
"""

from __future__ import annotations

from typing import Protocol

from engine.config.constants import MAX_REWRITES
from engine.interfaces.prober import BaseProber
from engine.models.audit import AuditVerdict, ProbeResult, SweepFinding
from engine.models.turn import TurnContext


class SweepRunner(Protocol):
    """Structural type for the GBNF sweep — avoids importing the implementation."""

    async def sweep(self, text: str) -> list[SweepFinding]: ...


async def run_audit(
    ctx: TurnContext,
    *,
    probers: list[BaseProber],
    sweep: SweepRunner | None,
    probes_enabled: bool = True,
    sweep_enabled: bool = True,
) -> AuditVerdict:
    """Audit the outbound text once (no rewrite). Returns the verdict.

    The rewrite loop lives in the pipeline: on ``not verdict.passed`` the audit node
    calls the rewriter and re-audits, up to ``MAX_REWRITES`` (this constant is the
    single source of truth), then downgrades the lane.
    """
    text = _outbound_text(ctx)
    probes: list[ProbeResult] = []
    findings: list[SweepFinding] = []

    # TODO(Om, Phase 4): for each registered secret attribute, build candidates
    # (true value + calibrated distractors) and call prober.probe(...). The scaffold
    # registers no secrets, so this loop is empty and the audit passes.
    _ = (probers, probes_enabled)

    if sweep_enabled and sweep is not None:
        findings = await sweep.sweep(text)

    flagged = any(p.flagged for p in probes) or bool(findings)
    return AuditVerdict(probes=probes, sweep=findings, rewrites_used=0, passed=not flagged)


# Exposed so the pipeline and tests share one definition of the cap.
REWRITE_CAP = MAX_REWRITES


def _outbound_text(ctx: TurnContext) -> str:
    messages = ctx.outbound_messages or ctx.raw_messages
    return "\n".join(m.content for m in messages if m.role == "user")

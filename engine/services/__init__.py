"""Business logic — the seven planes (P1-P7). One implementation each, no interfaces.

Safety rules live HERE, never in implementations, so no implementation-swap can
delete a safety property (docs/engineering/03-safety-invariants.md). Services are
sync pure functions where possible (for testability) and depend only on
``interfaces`` + ``models`` + ``config`` — never on ``implementations`` or external
tech (CI-enforced).
"""

# Frozen Contracts

> *Living document — continuously updated. Last updated: 2026-07*

---

## What "frozen" means

Some modules are touched by **every plane and every developer**. If they churn,
parallel work collapses into merge conflicts and broken assumptions.

Frozen ≠ immutable. Frozen means: **changes are API changes** — they require an
Issue, a team review, and an ADR if the change is structural.

## The frozen set

| Module | Why | Changed by |
|---|---|---|
| `engine/models/` | every plane reads/writes `TurnContext` and friends | team review + ADR if structural |
| `engine/factories.py` | DI spine + ablation switchboard | team review |
| `shared/logger.py` | holds a safety invariant (redaction filter) | team review; never weaken |
| `engine/interfaces/` | contracts all implementations satisfy | team review |
| `engine/config/constants.py` | hard caps (e.g. `MAX_REWRITES=2`) are safety-relevant | team review |

**Freeze deadline: week 1.** The contract review meeting happens before parallel
feature work begins.

---

## The core data models

Defined in `engine/models/`. This is the shared vocabulary of the whole system.

```python
# models/turn.py
class Lane(str, Enum):
    RAW = "raw"
    DECOY = "decoy"
    ABSTRACT = "abstract"
    LOCAL = "local"

class Message(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str

class TurnContext(BaseModel):
    session_id: str
    provider: str
    raw_messages: list[Message]        # never leaves the process
    entities: list[DetectedEntity] = []
    lane: Lane | None = None
    outbound_messages: list[Message] | None = None
    audit: AuditVerdict | None = None
    bits_delta: float = 0.0
    trace: list[TraceEvent] = []
    # pipeline-carried extensions (optional, defaulted — the sanctioned minor change):
    model: str = ""                    # client-requested model, forwarded at egress
    evidence: FusedEvidence | None = None   # fused detector evidence -> route input
    response: Message | None = None    # final assistant message returned to the client
    turn: int = 0                      # per-session turn index (for the ledger)

# models/entities.py
class DetectedEntity(BaseModel):
    span: tuple[int, int]
    label: str                          # gliner label
    value: str
    confidence: float
    value_dependent: bool | None = None
    generalizable: bool | None = None
    constraints: EntityConstraints | None = None

# models/audit.py
class ProbeResult(BaseModel):
    attribute: str
    p_true: float
    margin: float                       # p_true - 1/(k+1)
    rank: int
    flagged: bool

class SweepFinding(BaseModel):
    attribute: str
    value_guess: str
    confidence: float

class AuditVerdict(BaseModel):
    probes: list[ProbeResult] = []
    sweep: list[SweepFinding] = []
    rewrites_used: int = 0
    passed: bool

# models/ledger.py
class DisclosureRecord(BaseModel):
    provider: str
    session_id: str
    turn: int
    attribute: str
    granularity: str
    bits: float
    source: Literal["raw-lane", "decoy-residual", "sweep-estimate"]

# models/decoys.py
class DecoyMapping(BaseModel):
    entity_id: str                      # sha256(normalized_value || label)
    label: str
    real_value: str                     # encrypted column at rest
    decoy_value: str
    constraints: dict

# models/events.py
class TraceEvent(BaseModel):
    node: str
    entity_types: list[str] = []        # TYPES ONLY — never raw values
    metrics: dict[str, float] = {}
    ts: float
```

> **Note for AI coding assistants:** do **not** casually modify these models to
> "fix" a type error downstream. Fix the caller, or raise an Issue.

---

## Rules

1. Models describe **data only**. No business logic, no I/O, no model calls.
2. Adding an **optional** field with a default is a minor change (still needs a PR
   note). Removing or renaming a field is a **breaking change** → ADR.
3. `TraceEvent` may never carry raw values. This is enforced by
   [safety invariant #4](03-safety-invariants.md).
4. Pydantic v2 everywhere, full type hints.

---

## Related pages

- [Project structure](00-project-structure.md)
- [Safety invariants](03-safety-invariants.md)
- [Request lifecycle](../architecture/01-request-lifecycle.md)

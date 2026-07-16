"""The central state object: :class:`TurnContext`. **Frozen contract.**

This is the shared vocabulary of the whole system and the LangGraph state schema
(docs/architecture/01-request-lifecycle.md). Every pipeline node is a pure
function over it.

Fields marked *(pipeline extension)* below are optional additions (with defaults)
beyond the illustrative snippet in docs/engineering/02-frozen-contracts.md; they
carry results between nodes and are the sanctioned kind of "minor change" (an
optional field with a default). They are kept in sync with the doc snippet.
"""

from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field

from engine.models.audit import AuditVerdict
from engine.models.detectors import FusedEvidence
from engine.models.entities import DetectedEntity
from engine.models.events import TraceEvent


class Lane(str, Enum):
    """The routing outcome for one turn (docs/architecture/00-high-level.md)."""

    RAW = "raw"
    DECOY = "decoy"
    ABSTRACT = "abstract"
    LOCAL = "local"


class Message(BaseModel):
    """One chat message in OpenAI role/content shape."""

    role: Literal["system", "user", "assistant"]
    content: str


class TurnContext(BaseModel):
    """All state for a single user turn as it flows through the pipeline."""

    session_id: str
    provider: str                            # "mock" | "openai" | "gemini" | ...
    raw_messages: list[Message]              # never leaves the process
    entities: list[DetectedEntity] = Field(default_factory=list)
    lane: Lane | None = None
    outbound_messages: list[Message] | None = None   # what actually crosses the wire
    audit: AuditVerdict | None = None
    bits_delta: float = 0.0
    trace: list[TraceEvent] = Field(default_factory=list)

    # --- pipeline extensions (optional, defaulted) ---
    model: str = ""                          # client-requested model, forwarded at egress
    evidence: FusedEvidence | None = None    # fused detector evidence -> route input
    response: Message | None = None          # final assistant message to the client
    turn: int = 0                            # per-session turn index (for the ledger)

    def last_user_text(self) -> str:
        """The most recent user message's content, or ``""`` if none."""
        for message in reversed(self.raw_messages):
            if message.role == "user":
                return message.content
        return ""

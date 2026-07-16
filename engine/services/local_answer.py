"""LOCAL lane — answer entirely on the resident local model. Owner: Om.

Nothing crosses the wire. Used when budget is exhausted, sensitivity is extreme, or
the audit is unfixable — degradation is **visible** (``X-Sentinia-Lane: local``),
never silent (docs/fastapi/03-error-handling.md).

This is a real, working service: with the mock backend it returns a canned local
answer, which is what makes the LOCAL lane run end-to-end in the scaffold.
"""

from __future__ import annotations

from engine.interfaces.llm_backend import BaseLLMBackend
from engine.models.turn import Message, TurnContext


async def answer(ctx: TurnContext, backend: BaseLLMBackend) -> Message:
    """Generate an assistant reply locally from the conversation so far."""
    prompt = _build_prompt(ctx)
    text = await backend.generate(prompt, max_tokens=512)
    return Message(role="assistant", content=text)


def _build_prompt(ctx: TurnContext) -> str:
    lines = [f"{m.role}: {m.content}" for m in ctx.raw_messages]
    lines.append("assistant:")
    return "\n".join(lines)

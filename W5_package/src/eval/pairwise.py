"""W5 REFERENCE — src/eval/pairwise.py

Pairwise comparison — show two candidate answers, ask the judge which is
better and why. Less biased than absolute scoring (W5 deck slide 22).

Always position-flip to mitigate the position bias the judge has (see
slide 23). One question → two judge calls: A-then-B and B-then-A. If the
judge picks the same answer both times, the verdict is robust. If it
flips, you have evidence of position bias on this question.
"""
from __future__ import annotations

import json
import logging
from typing import Literal

from openai import AsyncOpenAI
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


# ─── Output schema ──────────────────────────────────────────────────────────
class PairwiseVerdict(BaseModel):
    """One pairwise judgement on one (question, A, B) triple."""

    winner: Literal["A", "B", "tie"]
    reasoning: str = Field(..., min_length=1)


class PairwiseResult(BaseModel):
    """Result after both position orderings have been judged."""

    question: str
    forward_winner: Literal["A", "B", "tie"]   # judged A-then-B
    reverse_winner: Literal["A", "B", "tie"]   # judged B-then-A
    overall: Literal["A", "B", "tie", "ambiguous"]
    forward_reasoning: str
    reverse_reasoning: str

    @property
    def position_bias_detected(self) -> bool:
        """True if the forward and reverse runs disagree on the winner."""
        return self.forward_winner != self.reverse_winner


# ─── Rubric prompt ──────────────────────────────────────────────────────────
PAIRWISE_PROMPT: str = """\
You are a senior evaluator. You're shown a question and TWO candidate answers
(Answer A and Answer B). Decide which is better, or call a tie if they're
roughly equivalent.

Consider all of: accuracy, groundedness in the source, format/length appropriate
to the question, and clarity. Length alone is not quality — prefer the
genuinely-better answer regardless of which is longer.

Be honest about ties. If both answers are equivalently good or equivalently
weak, say "tie". Forcing a winner when there isn't one teaches the judge to
guess.

ALWAYS call the pairwise_verdict tool. Never reply in plain text. The reasoning
field should be 2-3 sentences naming the deciding factor.
"""


# ─── Tool schema ────────────────────────────────────────────────────────────
PAIRWISE_TOOL: dict = {
    "type": "function",
    "function": {
        "name": "pairwise_verdict",
        "description": "Pick the better of two answers, or call a tie.",
        "parameters": {
            "type": "object",
            "properties": {
                "winner": {
                    "type": "string",
                    "enum": ["A", "B", "tie"],
                    "description": "The better answer, or 'tie' if equivalent.",
                },
                "reasoning": {
                    "type": "string",
                    "description": "2-3 sentences naming the deciding factor.",
                },
            },
            "required": ["winner", "reasoning"],
        },
    },
}


# ─── Single pairwise judge call ─────────────────────────────────────────────
async def _judge_once(
    question: str,
    answer_first: str,
    answer_second: str,
    *,
    judge_model: str,
    api_key: str | None,
) -> PairwiseVerdict:
    """Internal — one judge call with answers in the given order."""
    client = AsyncOpenAI(api_key=api_key)

    user_msg = (
        f"QUESTION:\n{question}\n\n"
        f"ANSWER A:\n{answer_first}\n\n"
        f"ANSWER B:\n{answer_second}\n\n"
        "Call pairwise_verdict to pick the winner (or 'tie')."
    )

    resp = await client.chat.completions.create(
        model=judge_model,
        messages=[
            {"role": "system", "content": PAIRWISE_PROMPT},
            {"role": "user",   "content": user_msg},
        ],
        tools=[PAIRWISE_TOOL],
        tool_choice={"type": "function", "function": {"name": "pairwise_verdict"}},
    )

    tool_calls = resp.choices[0].message.tool_calls or []
    if not tool_calls:
        raise RuntimeError("Judge did not call the pairwise_verdict tool.")
    args = json.loads(tool_calls[0].function.arguments)
    return PairwiseVerdict.model_validate(args)


# ─── Pairwise with position-flip ────────────────────────────────────────────
async def pairwise_compare(
    question: str,
    answer_a: str,
    answer_b: str,
    *,
    judge_model: str = "gpt-4o",
    api_key: str | None = None,
) -> PairwiseResult:
    """Compare A vs B by running the judge twice with positions flipped.

    Forward pass: A in first slot, B in second.
    Reverse pass: B in first slot, A in second.

    If both runs agree, the overall result is the agreed winner.
    If they disagree, overall is 'ambiguous' — position bias is biting this question.
    """
    forward = await _judge_once(
        question, answer_a, answer_b,
        judge_model=judge_model, api_key=api_key,
    )
    reverse = await _judge_once(
        question, answer_b, answer_a,
        judge_model=judge_model, api_key=api_key,
    )

    # Reverse used B in slot A — translate the verdict back to A/B in the
    # original ordering.
    if reverse.winner == "A":
        reverse_in_ab = "B"
    elif reverse.winner == "B":
        reverse_in_ab = "A"
    else:
        reverse_in_ab = "tie"

    if forward.winner == reverse_in_ab:
        overall = forward.winner
    else:
        overall = "ambiguous"

    return PairwiseResult(
        question=question,
        forward_winner=forward.winner,
        reverse_winner=reverse_in_ab,   # already translated
        overall=overall,                 # type: ignore[arg-type]
        forward_reasoning=forward.reasoning,
        reverse_reasoning=reverse.reasoning,
    )

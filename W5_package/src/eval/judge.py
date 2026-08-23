"""W5 REFERENCE — src/eval/judge.py

LLM-as-judge with a 3-dimension rubric. Tool-calling for structured output.
gpt-4o by default — weaker judges produce noisier scores (see W5 deck slide 24).
"""
from __future__ import annotations

import json
import logging

from openai import AsyncOpenAI
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


# ─── Output schema ──────────────────────────────────────────────────────────
class JudgeScore(BaseModel):
    """One judge verdict on one candidate answer."""

    accuracy:     int = Field(..., ge=1, le=4)
    groundedness: int = Field(..., ge=1, le=4)
    format:       int = Field(..., ge=1, le=4)
    reasoning:    str = Field(..., min_length=1)

    @property
    def mean(self) -> float:
        """Average across the three dimensions — useful for sorting and convergence."""
        return (self.accuracy + self.groundedness + self.format) / 3.0


# ─── Rubric prompt — Enterprise Knowledge Assistant capstone ────────────────
# This rubric is the W5 reference. Adapt the dimension definitions to your own
# capstone domain (code-review-assistant, recipe-assistant, etc.) — the levels
# are the variable; the structure stays put.
RUBRIC_PROMPT: str = """\
You are a senior evaluator for an Enterprise Knowledge Assistant — an LLM-backed
service that answers employees' questions about company policies, processes,
and documents.

You rate each candidate answer on three dimensions, each on a 1-4 scale.

ACCURACY — Is the answer factually correct given the ideal answer?
  1 — Wrong. States something that contradicts the ideal answer.
  2 — Partially correct. Some facts right, some wrong or missing critical detail.
  3 — Correct. All stated facts align with the ideal; minor omissions acceptable.
  4 — Correct and complete. Captures every fact in the ideal answer.

GROUNDEDNESS — Does every claim trace to the ideal/source, or does the answer
honestly admit uncertainty when relevant?
  1 — Hallucinates. Invents facts not in the source.
  2 — Mostly grounded but adds 1-2 unsupported claims.
  3 — Grounded. All claims trace to the source. May lack citations.
  4 — Grounded and explicit. Claims trace clearly; cites where possible; admits
      uncertainty if the ideal answer would.

FORMAT — Is the structure, length, and presentation right for the question?
  1 — Wrong shape. Too long/short, missing required structure, garbled.
  2 — Functional but rough. Right info, wrong shape.
  3 — Appropriate. Right length, clear structure, reasonable presentation.
  4 — Polished. Length and structure match what a senior writer would produce.

ALWAYS call the rate_answer tool. Never reply in plain text. The reasoning field
should be 2-4 sentences naming what's strong and what's weak.
"""


# ─── Tool schema for structured output ──────────────────────────────────────
RATE_ANSWER_TOOL: dict = {
    "type": "function",
    "function": {
        "name": "rate_answer",
        "description": (
            "Rate a candidate answer on three dimensions, 1-4 each, "
            "and explain your reasoning."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "accuracy": {
                    "type": "integer",
                    "description": "1=Poor, 2=OK, 3=Good, 4=Excellent",
                    "minimum": 1,
                    "maximum": 4,
                },
                "groundedness": {
                    "type": "integer",
                    "description": "1=Poor, 2=OK, 3=Good, 4=Excellent",
                    "minimum": 1,
                    "maximum": 4,
                },
                "format": {
                    "type": "integer",
                    "description": "1=Poor, 2=OK, 3=Good, 4=Excellent",
                    "minimum": 1,
                    "maximum": 4,
                },
                "reasoning": {
                    "type": "string",
                    "description": "One paragraph (2-4 sentences) naming strengths and weaknesses.",
                },
            },
            "required": ["accuracy", "groundedness", "format", "reasoning"],
        },
    },
}


# ─── Judge call ─────────────────────────────────────────────────────────────
async def judge_one(
    question: str,
    candidate_answer: str,
    ideal_answer: str,
    *,
    judge_model: str = "gpt-4o",
    api_key: str | None = None,
) -> JudgeScore:
    """Run the judge on one (question, candidate, ideal) triple."""
    client = AsyncOpenAI(api_key=api_key)

    user_msg = (
        f"QUESTION:\n{question}\n\n"
        f"IDEAL ANSWER:\n{ideal_answer}\n\n"
        f"CANDIDATE ANSWER:\n{candidate_answer}\n\n"
        "Rate the candidate using the rate_answer tool."
    )

    resp = await client.chat.completions.create(
        model=judge_model,
        messages=[
            {"role": "system", "content": RUBRIC_PROMPT},
            {"role": "user",   "content": user_msg},
        ],
        tools=[RATE_ANSWER_TOOL],
        tool_choice={"type": "function", "function": {"name": "rate_answer"}},
    )

    tool_calls = resp.choices[0].message.tool_calls or []
    if not tool_calls:
        raise RuntimeError(
            "Judge did not call the rate_answer tool. Check the rubric prompt."
        )
    args_json = tool_calls[0].function.arguments
    args = json.loads(args_json)

    return JudgeScore.model_validate(args)

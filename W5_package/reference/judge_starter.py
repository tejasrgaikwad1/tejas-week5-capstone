"""W5 STARTER — src/eval/judge.py

LLM-as-judge: scores a candidate answer against an ideal answer on three
rubric dimensions (accuracy, groundedness, format) on a 1-4 scale.

You'll fill three TODOs in this file across Lab Step 3:
  3a — write the RUBRIC_PROMPT (the most important 200 words of the week).
  3b — make the OpenAI tool-calling call.
  3c — parse the tool_call into a JudgeScore.

The W4 lessons apply: tool-calling for structured output, json.loads on
function.arguments, defensive parsing. The W4 pattern is the W5 pattern —
only the schema and the prompt change.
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


# ─── Rubric prompt (Lab Step 3a) ────────────────────────────────────────────
# TODO Step 3a — write the rubric prompt below.
#
# Three sections — keep them tight and specific:
#   1) Frame the judge as an expert evaluator. One sentence.
#   2) Define each dimension precisely. What does "accuracy" mean for YOUR
#      capstone? What counts as a 1 vs a 3 vs a 4? Don't leave the LLM to
#      guess — anchor the levels.
#   3) Tell the judge to ALWAYS call the rate_answer tool. Never reply in
#      plain text.
#
# Reference: AI-RAG_W5_judge_reference.py shows a worked rubric prompt for
# the Enterprise Knowledge Assistant capstone. Use it as a model; sharpen
# the dimensions for your own domain.
RUBRIC_PROMPT: str = """\
TODO Step 3a — replace this string with your rubric prompt.
"""


# ─── Tool schema for structured output ─────────────────────────────────────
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
                    "description": "How factually correct is the answer? 1=Poor, 4=Excellent",
                    "minimum": 1,
                    "maximum": 4,
                },
                "groundedness": {
                    "type": "integer",
                    "description": (
                        "Does the answer trace to the ideal/source, or honestly "
                        "admit uncertainty? 1=Poor, 4=Excellent"
                    ),
                    "minimum": 1,
                    "maximum": 4,
                },
                "format": {
                    "type": "integer",
                    "description": "Is it the right length, structure, citation style? 1=Poor, 4=Excellent",
                    "minimum": 1,
                    "maximum": 4,
                },
                "reasoning": {
                    "type": "string",
                    "description": (
                        "One paragraph (2-4 sentences) explaining the scores. "
                        "Name what's strong and what's weak."
                    ),
                },
            },
            "required": ["accuracy", "groundedness", "format", "reasoning"],
        },
    },
}


# ─── Judge call (Lab Step 3b + 3c) ──────────────────────────────────────────
async def judge_one(
    question: str,
    candidate_answer: str,
    ideal_answer: str,
    *,
    judge_model: str = "gpt-4o",
    api_key: str | None = None,
) -> JudgeScore:
    """Run the judge on one (question, candidate, ideal) triple.

    Uses gpt-4o by default. Pushing back on a weaker judge is the right
    instinct — see W5 deck slide 24 (mitigations).
    """
    client = AsyncOpenAI(api_key=api_key)

    user_msg = (
        f"QUESTION:\n{question}\n\n"
        f"IDEAL ANSWER:\n{ideal_answer}\n\n"
        f"CANDIDATE ANSWER:\n{candidate_answer}\n\n"
        "Rate the candidate using the rate_answer tool."
    )

    # TODO Step 3b — call client.chat.completions.create with:
    #   model=judge_model,
    #   messages=[
    #       {"role": "system", "content": RUBRIC_PROMPT},
    #       {"role": "user",   "content": user_msg},
    #   ],
    #   tools=[RATE_ANSWER_TOOL],
    #   tool_choice={"type": "function", "function": {"name": "rate_answer"}},
    resp = None  # TODO replace

    # TODO Step 3c — parse the tool_call into JudgeScore.
    # The shape is the same as W4 tool-calling — function.arguments is a
    # JSON string; json.loads it; pass to JudgeScore.model_validate.
    raise NotImplementedError("Steps 3b + 3c — fill these in")

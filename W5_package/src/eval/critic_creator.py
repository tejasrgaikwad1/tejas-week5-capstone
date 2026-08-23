"""W5 REFERENCE — src/eval/critic_creator.py

The first systematic prompting tool in the programme — and the shape of every
reflection pattern you'll see again in W17, W22, W28.

Creator drafts an answer.
Critic critiques with the rubric.
Creator revises using the critique.
Loop for up to MAX_ROUNDS — or stop early on convergence.

Each round costs ~2 API calls (creator + critic). At default settings that's
~6 calls for 3 rounds — about $0.01 per question using the judge model.
"""
from __future__ import annotations

import logging
from typing import Any

from openai import AsyncOpenAI
from pydantic import BaseModel, Field

from .judge import JudgeScore, judge_one

logger = logging.getLogger(__name__)


# ─── Output shapes ──────────────────────────────────────────────────────────
class Round(BaseModel):
    """One round of the Critic-Creator loop."""

    round_n: int
    draft: str
    critique: JudgeScore
    converged: bool = False


class CriticCreatorTrace(BaseModel):
    """The full trace of one Critic-Creator run."""

    question: str
    ideal_answer: str
    rounds: list[Round]
    final_answer: str
    converged_at: int | None = None  # the round_n where convergence fired
    total_calls: int = 0             # rough accounting — 2 per round


# ─── Creator prompts ────────────────────────────────────────────────────────
CREATOR_INITIAL_PROMPT: str = """\
You are an expert writing answers for an Enterprise Knowledge Assistant. Given
a question, draft the best possible answer using the source material implicit
in the ideal answer.

Aim for:
  • Accuracy — every factual claim should be defensible.
  • Groundedness — claims trace to the source; admit uncertainty if you must.
  • Format — appropriate length and structure for the question.

Return only the answer text. No preamble. No meta-commentary.
"""

CREATOR_REVISION_PROMPT: str = """\
You are revising an answer based on a critic's feedback. The critic has scored
your previous draft on three dimensions and explained their reasoning.

Address the critic's specific concerns. Keep what's strong; fix what's weak.

Return only the revised answer. No preamble. No meta-commentary about what you
changed — just the better answer.
"""


# ─── Creator call ───────────────────────────────────────────────────────────
async def _creator(
    question: str,
    ideal_answer: str,
    *,
    previous_draft: str | None = None,
    previous_critique: JudgeScore | None = None,
    model: str,
    api_key: str | None,
) -> str:
    """One creator call. Returns the draft text."""
    client = AsyncOpenAI(api_key=api_key)

    if previous_draft is None:
        user_msg = (
            f"QUESTION:\n{question}\n\n"
            f"SOURCE (ideal answer for reference):\n{ideal_answer}\n\n"
            "Draft the best possible answer."
        )
        system = CREATOR_INITIAL_PROMPT
    else:
        assert previous_critique is not None
        user_msg = (
            f"QUESTION:\n{question}\n\n"
            f"SOURCE (ideal answer for reference):\n{ideal_answer}\n\n"
            f"YOUR PREVIOUS DRAFT:\n{previous_draft}\n\n"
            f"CRITIC'S FEEDBACK:\n"
            f"  accuracy={previous_critique.accuracy}, "
            f"groundedness={previous_critique.groundedness}, "
            f"format={previous_critique.format}\n"
            f"  reasoning: {previous_critique.reasoning}\n\n"
            "Revise to address the critic's concerns."
        )
        system = CREATOR_REVISION_PROMPT

    resp = await client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user",   "content": user_msg},
        ],
    )
    return resp.choices[0].message.content or ""


# ─── Loop ───────────────────────────────────────────────────────────────────
async def run_critic_creator(
    question: str,
    ideal_answer: str,
    *,
    creator_model: str = "gpt-4o-mini",
    judge_model: str = "gpt-4o",
    max_rounds: int = 3,
    convergence_threshold: float = 3.5,
    api_key: str | None = None,
) -> CriticCreatorTrace:
    """Run the Critic-Creator loop on one question.

    Stops on convergence (mean score >= threshold) OR max_rounds.
    Returns the full trace — every round, the final answer, where it converged.

    Default convergence threshold is 3.5/4 — high enough to mean "really good",
    low enough that 2-3 rounds usually reach it.
    """
    rounds: list[Round] = []
    draft = await _creator(
        question, ideal_answer,
        model=creator_model, api_key=api_key,
    )
    total_calls = 1

    for round_n in range(1, max_rounds + 1):
        critique = await judge_one(
            question, draft, ideal_answer,
            judge_model=judge_model, api_key=api_key,
        )
        total_calls += 1

        converged = critique.mean >= convergence_threshold
        rounds.append(Round(
            round_n=round_n,
            draft=draft,
            critique=critique,
            converged=converged,
        ))

        if converged:
            logger.info("Converged at round %d (mean=%.2f)", round_n, critique.mean)
            return CriticCreatorTrace(
                question=question,
                ideal_answer=ideal_answer,
                rounds=rounds,
                final_answer=draft,
                converged_at=round_n,
                total_calls=total_calls,
            )

        if round_n < max_rounds:
            draft = await _creator(
                question, ideal_answer,
                previous_draft=draft,
                previous_critique=critique,
                model=creator_model, api_key=api_key,
            )
            total_calls += 1

    # Max rounds reached without convergence.
    return CriticCreatorTrace(
        question=question,
        ideal_answer=ideal_answer,
        rounds=rounds,
        final_answer=draft,
        converged_at=None,
        total_calls=total_calls,
    )

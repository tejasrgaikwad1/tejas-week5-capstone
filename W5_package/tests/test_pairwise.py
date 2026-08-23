"""W5 — tests/test_pairwise.py

Pure unit tests for the pairwise module. Mocks the OpenAI client.
"""
import asyncio
import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.eval.pairwise import (
    PAIRWISE_PROMPT,
    PAIRWISE_TOOL,
    PairwiseResult,
    PairwiseVerdict,
    pairwise_compare,
)


# ─── PairwiseVerdict + PairwiseResult shapes ────────────────────────────────
class TestPairwiseShapes:

    def test_verdict_constructs(self):
        v = PairwiseVerdict(winner="A", reasoning="A is more grounded.")
        assert v.winner == "A"

    def test_verdict_winner_must_be_a_b_or_tie(self):
        with pytest.raises(Exception):
            PairwiseVerdict(winner="C", reasoning="r")
        with pytest.raises(Exception):
            PairwiseVerdict(winner="winner", reasoning="r")

    def test_result_position_bias_detected(self):
        # forward picked A, reverse picked B (in original A/B orientation)
        r = PairwiseResult(
            question="q",
            forward_winner="A",
            reverse_winner="B",
            overall="ambiguous",
            forward_reasoning="f",
            reverse_reasoning="r",
        )
        assert r.position_bias_detected is True

    def test_result_no_position_bias_when_agree(self):
        r = PairwiseResult(
            question="q",
            forward_winner="A",
            reverse_winner="A",
            overall="A",
            forward_reasoning="f",
            reverse_reasoning="r",
        )
        assert r.position_bias_detected is False


# ─── Pairwise prompt + tool schema ──────────────────────────────────────────
class TestPairwisePromptAndTool:

    def test_prompt_mentions_tie(self):
        assert "tie" in PAIRWISE_PROMPT.lower()

    def test_prompt_warns_about_length(self):
        """The pairwise prompt should explicitly warn the judge not to use
        length as a proxy for quality — one of the three biases from slide 23."""
        assert "length" in PAIRWISE_PROMPT.lower()

    def test_tool_function_name(self):
        assert PAIRWISE_TOOL["function"]["name"] == "pairwise_verdict"

    def test_tool_winner_enum(self):
        props = PAIRWISE_TOOL["function"]["parameters"]["properties"]
        assert set(props["winner"]["enum"]) == {"A", "B", "tie"}

    def test_tool_required_fields(self):
        required = PAIRWISE_TOOL["function"]["parameters"]["required"]
        assert set(required) == {"winner", "reasoning"}


# ─── Pairwise with position-flip ────────────────────────────────────────────
class TestPairwiseCompareMocked:

    def _mock_response(self, winner: str, reasoning: str) -> MagicMock:
        """Build a mock OpenAI response with a pairwise_verdict tool-call."""
        tool_call = MagicMock()
        tool_call.function.arguments = json.dumps(
            {"winner": winner, "reasoning": reasoning}
        )
        msg = MagicMock(); msg.tool_calls = [tool_call]
        choice = MagicMock(); choice.message = msg
        resp = MagicMock(); resp.choices = [choice]
        return resp

    def test_both_agree_a_wins(self):
        """Forward A-then-B picks A. Reverse B-then-A picks B (in reverse slot
        = A in original)."""
        forward_resp = self._mock_response("A", "A is better forward")
        reverse_resp = self._mock_response("B", "B-slot (= original A) is better")

        with patch("src.eval.pairwise.AsyncOpenAI") as mock_cls:
            mock_client = MagicMock()
            mock_client.chat.completions.create = AsyncMock(
                side_effect=[forward_resp, reverse_resp],
            )
            mock_cls.return_value = mock_client

            result = asyncio.run(pairwise_compare(
                "What is RAG?", "Answer A", "Answer B", api_key="sk-fake",
            ))

        assert result.forward_winner == "A"
        assert result.reverse_winner == "A"   # reverse slot B translated → original A
        assert result.overall == "A"
        assert result.position_bias_detected is False

    def test_both_agree_b_wins(self):
        forward_resp = self._mock_response("B", "B is better forward")
        reverse_resp = self._mock_response("A", "A-slot (= original B) is better")

        with patch("src.eval.pairwise.AsyncOpenAI") as mock_cls:
            mock_client = MagicMock()
            mock_client.chat.completions.create = AsyncMock(
                side_effect=[forward_resp, reverse_resp],
            )
            mock_cls.return_value = mock_client

            result = asyncio.run(pairwise_compare(
                "q", "Answer A", "Answer B", api_key="sk-fake",
            ))

        assert result.forward_winner == "B"
        assert result.reverse_winner == "B"
        assert result.overall == "B"

    def test_disagreement_is_ambiguous(self):
        """If forward picks A but reverse picks A too (= same slot, different
        original), the judge is position-biased on this question."""
        forward_resp = self._mock_response("A", "A wins forward")
        reverse_resp = self._mock_response("A", "A-slot (= original B) wins")

        with patch("src.eval.pairwise.AsyncOpenAI") as mock_cls:
            mock_client = MagicMock()
            mock_client.chat.completions.create = AsyncMock(
                side_effect=[forward_resp, reverse_resp],
            )
            mock_cls.return_value = mock_client

            result = asyncio.run(pairwise_compare(
                "q", "Answer A", "Answer B", api_key="sk-fake",
            ))

        # Forward picked A (= original A). Reverse picked A (= reverse slot A
        # which is original B). So they disagree on the underlying winner.
        assert result.forward_winner == "A"
        assert result.reverse_winner == "B"
        assert result.overall == "ambiguous"
        assert result.position_bias_detected is True

    def test_tie_then_winner_is_ambiguous(self):
        """If forward calls a tie and reverse picks a winner (or vice-versa),
        the overall verdict is ambiguous — the runs disagree."""
        forward_resp = self._mock_response("tie", "they're equivalent")
        reverse_resp = self._mock_response("A", "A-slot (= original B) wins")

        with patch("src.eval.pairwise.AsyncOpenAI") as mock_cls:
            mock_client = MagicMock()
            mock_client.chat.completions.create = AsyncMock(
                side_effect=[forward_resp, reverse_resp],
            )
            mock_cls.return_value = mock_client

            result = asyncio.run(pairwise_compare(
                "q", "Answer A", "Answer B", api_key="sk-fake",
            ))

        assert result.forward_winner == "tie"
        assert result.reverse_winner == "B"  # reverse slot A → original B
        assert result.overall == "ambiguous"

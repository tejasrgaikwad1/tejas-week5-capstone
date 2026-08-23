"""W5 — tests/test_judge.py

Pure unit tests for the judge module. Mocks the OpenAI client so no network
or API key is needed.
"""
import asyncio
import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.eval.judge import (
    RATE_ANSWER_TOOL,
    RUBRIC_PROMPT,
    JudgeScore,
    judge_one,
)


# ─── JudgeScore shape ───────────────────────────────────────────────────────
class TestJudgeScoreShape:

    def test_constructs_with_valid_levels(self):
        s = JudgeScore(accuracy=3, groundedness=4, format=3, reasoning="solid answer")
        assert s.accuracy == 3
        assert s.groundedness == 4
        assert s.format == 3
        assert s.reasoning == "solid answer"

    def test_mean_property(self):
        s = JudgeScore(accuracy=4, groundedness=3, format=2, reasoning="r")
        assert s.mean == pytest.approx(3.0)

    def test_mean_with_uniform_scores(self):
        s = JudgeScore(accuracy=4, groundedness=4, format=4, reasoning="r")
        assert s.mean == 4.0

    def test_accuracy_must_be_in_range(self):
        with pytest.raises(Exception):
            JudgeScore(accuracy=0, groundedness=3, format=3, reasoning="r")
        with pytest.raises(Exception):
            JudgeScore(accuracy=5, groundedness=3, format=3, reasoning="r")

    def test_groundedness_must_be_in_range(self):
        with pytest.raises(Exception):
            JudgeScore(accuracy=3, groundedness=0, format=3, reasoning="r")

    def test_format_must_be_in_range(self):
        with pytest.raises(Exception):
            JudgeScore(accuracy=3, groundedness=3, format=5, reasoning="r")

    def test_reasoning_must_be_non_empty(self):
        with pytest.raises(Exception):
            JudgeScore(accuracy=3, groundedness=3, format=3, reasoning="")


# ─── Rubric prompt + tool schema ────────────────────────────────────────────
class TestRubricAndTool:

    def test_rubric_prompt_is_substantive(self):
        """The W5 rubric prompt should be at least 100 words.
        Shorter prompts produce noisier scores — push back on anyone with a
        50-word rubric in their judge.py."""
        assert len(RUBRIC_PROMPT.split()) > 100, (
            "Rubric prompt is too short. See deck slide 21 + reference judge.py."
        )

    def test_rubric_names_three_dimensions(self):
        text = RUBRIC_PROMPT.upper()
        assert "ACCURACY" in text
        assert "GROUNDEDNESS" in text
        assert "FORMAT" in text

    def test_rubric_anchors_1_to_4(self):
        """The rubric must explicitly anchor the 1-4 levels — otherwise the
        judge anchors high (every answer = 4)."""
        assert "1" in RUBRIC_PROMPT
        assert "4" in RUBRIC_PROMPT

    def test_tool_function_name(self):
        assert RATE_ANSWER_TOOL["type"] == "function"
        assert RATE_ANSWER_TOOL["function"]["name"] == "rate_answer"

    def test_tool_required_fields(self):
        required = RATE_ANSWER_TOOL["function"]["parameters"]["required"]
        assert set(required) == {"accuracy", "groundedness", "format", "reasoning"}

    def test_tool_property_types(self):
        props = RATE_ANSWER_TOOL["function"]["parameters"]["properties"]
        assert props["accuracy"]["type"] == "integer"
        assert props["groundedness"]["type"] == "integer"
        assert props["format"]["type"] == "integer"
        assert props["reasoning"]["type"] == "string"

    def test_score_dimensions_constrained_1_to_4(self):
        props = RATE_ANSWER_TOOL["function"]["parameters"]["properties"]
        for dim in ("accuracy", "groundedness", "format"):
            assert props[dim]["minimum"] == 1
            assert props[dim]["maximum"] == 4


# ─── judge_one with mocked client ───────────────────────────────────────────
class TestJudgeOneMocked:

    def _mock_response_with_args(self, args: dict) -> MagicMock:
        """Build a mock OpenAI ChatCompletion response shape."""
        tool_call = MagicMock()
        tool_call.function.arguments = json.dumps(args)

        msg = MagicMock()
        msg.tool_calls = [tool_call]

        choice = MagicMock()
        choice.message = msg

        resp = MagicMock()
        resp.choices = [choice]
        return resp

    def test_judge_one_parses_valid_args(self):
        """The happy path: tool-call returns well-formed args → JudgeScore."""
        fake_args = {
            "accuracy": 3,
            "groundedness": 4,
            "format": 3,
            "reasoning": "Clear answer, grounded in source.",
        }
        mock_resp = self._mock_response_with_args(fake_args)

        with patch("src.eval.judge.AsyncOpenAI") as mock_client_cls:
            mock_client = MagicMock()
            mock_client.chat.completions.create = AsyncMock(return_value=mock_resp)
            mock_client_cls.return_value = mock_client

            result = asyncio.run(judge_one(
                "What is RAG?",
                "Retrieval-augmented generation.",
                "RAG combines retrieval with generation.",
                api_key="sk-fake",
            ))

        assert isinstance(result, JudgeScore)
        assert result.accuracy == 3
        assert result.groundedness == 4
        assert result.format == 3
        assert result.mean == pytest.approx(10 / 3)

    def test_judge_one_raises_when_no_tool_call(self):
        """If the judge replies in text instead of calling the tool, fail loudly."""
        msg = MagicMock()
        msg.tool_calls = []  # no tool call
        choice = MagicMock(); choice.message = msg
        resp = MagicMock(); resp.choices = [choice]

        with patch("src.eval.judge.AsyncOpenAI") as mock_client_cls:
            mock_client = MagicMock()
            mock_client.chat.completions.create = AsyncMock(return_value=resp)
            mock_client_cls.return_value = mock_client

            with pytest.raises(RuntimeError, match="did not call"):
                asyncio.run(judge_one(
                    "q", "candidate", "ideal", api_key="sk-fake",
                ))

    def test_judge_one_validates_range(self):
        """If the judge returns out-of-range scores, Pydantic raises."""
        bad_args = {
            "accuracy": 5,   # invalid — 5 is out of [1, 4]
            "groundedness": 3,
            "format": 3,
            "reasoning": "x",
        }
        mock_resp = self._mock_response_with_args(bad_args)

        with patch("src.eval.judge.AsyncOpenAI") as mock_client_cls:
            mock_client = MagicMock()
            mock_client.chat.completions.create = AsyncMock(return_value=mock_resp)
            mock_client_cls.return_value = mock_client

            with pytest.raises(Exception):
                asyncio.run(judge_one(
                    "q", "candidate", "ideal", api_key="sk-fake",
                ))

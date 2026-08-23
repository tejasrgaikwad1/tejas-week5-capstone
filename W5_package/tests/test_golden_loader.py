"""W5 — tests/test_golden_loader.py

Pure unit tests for the golden-set loader and validator. No API key needed.
"""
import json
import tempfile
from pathlib import Path

import pytest

from src.eval.golden import GoldenEntry, load_golden_set, validate_golden_set


# ─── GoldenEntry shape ──────────────────────────────────────────────────────
class TestGoldenEntryShape:

    def test_valid_entry_constructs(self):
        e = GoldenEntry(
            id="g001",
            question="What is RAG?",
            ideal_answer="Retrieval-augmented generation combines retrieval with an LLM.",
            notes="happy-path",
        )
        assert e.id == "g001"
        assert e.ideal_answer.startswith("Retrieval")

    def test_id_must_match_pattern(self):
        with pytest.raises(Exception):
            GoldenEntry(id="bad", question="q", ideal_answer="a", notes="n")
        with pytest.raises(Exception):
            GoldenEntry(id="g1", question="q", ideal_answer="a", notes="n")
        with pytest.raises(Exception):
            GoldenEntry(id="G001", question="q", ideal_answer="a", notes="n")

    def test_ideal_answer_can_be_dict(self):
        """For open-ended questions, ideal_answer may be a properties dict."""
        e = GoldenEntry(
            id="g010",
            question="Open-ended question",
            ideal_answer={"must_mention": ["x", "y"], "max_words": 100},
            notes="happy-path",
        )
        assert isinstance(e.ideal_answer, dict)
        assert "must_mention" in e.ideal_answer

    def test_question_is_required(self):
        with pytest.raises(Exception):
            GoldenEntry(id="g001", question="", ideal_answer="a", notes="n")


# ─── load_golden_set ────────────────────────────────────────────────────────
class TestLoadGoldenSet:

    def _write_jsonl(self, lines: list[dict]) -> Path:
        f = tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False)
        for line in lines:
            f.write(json.dumps(line) + "\n")
        f.close()
        return Path(f.name)

    def test_loads_three_entries(self):
        p = self._write_jsonl([
            {"id": "g001", "question": "q1", "ideal_answer": "a1", "notes": "happy"},
            {"id": "g002", "question": "q2", "ideal_answer": "a2", "notes": "happy"},
            {"id": "g003", "question": "q3", "ideal_answer": "a3", "notes": "edge"},
        ])
        entries = load_golden_set(p)
        assert len(entries) == 3
        assert [e.id for e in entries] == ["g001", "g002", "g003"]

    def test_skips_blank_lines_and_comments(self):
        p = tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False)
        p.write('{"id": "g001", "question": "q", "ideal_answer": "a", "notes": "n"}\n')
        p.write("\n")
        p.write("// a comment\n")
        p.write('{"id": "g002", "question": "q", "ideal_answer": "a", "notes": "n"}\n')
        p.close()
        entries = load_golden_set(Path(p.name))
        assert len(entries) == 2

    def test_raises_on_malformed_json(self):
        p = tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False)
        p.write('{"id": "g001", BROKEN\n')
        p.close()
        with pytest.raises(ValueError, match="malformed JSON"):
            load_golden_set(Path(p.name))

    def test_raises_when_file_missing(self):
        with pytest.raises(FileNotFoundError):
            load_golden_set("/tmp/does-not-exist.jsonl")


# ─── validate_golden_set ────────────────────────────────────────────────────
class TestValidateGoldenSet:

    def _write_jsonl(self, lines: list[dict]) -> Path:
        f = tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False)
        for line in lines:
            f.write(json.dumps(line) + "\n")
        f.close()
        return Path(f.name)

    def test_passes_on_valid_set(self):
        p = self._write_jsonl([
            {"id": "g001", "question": "q", "ideal_answer": "a", "notes": "happy"},
            {"id": "g002", "question": "q", "ideal_answer": "a", "notes": "happy"},
            {"id": "g003", "question": "q", "ideal_answer": "a", "notes": "edge"},
        ])
        result = validate_golden_set(p)
        assert result["n"] == 3
        assert set(result["ids"]) == {"g001", "g002", "g003"}

    def test_raises_on_duplicate_ids(self):
        p = self._write_jsonl([
            {"id": "g001", "question": "q", "ideal_answer": "a", "notes": "n"},
            {"id": "g001", "question": "q", "ideal_answer": "a", "notes": "n"},
        ])
        with pytest.raises(ValueError, match="Duplicate"):
            validate_golden_set(p)

    def test_coverage_buckets(self):
        p = self._write_jsonl([
            *[{"id": f"g{i:03d}", "question": "q", "ideal_answer": "a", "notes": "happy"} for i in range(1, 15)],
            *[{"id": f"g{i:03d}", "question": "q", "ideal_answer": "a", "notes": "harder · multi"} for i in range(15, 19)],
            *[{"id": f"g{i:03d}", "question": "q", "ideal_answer": "a", "notes": "edge"} for i in range(19, 21)],
        ])
        result = validate_golden_set(p)
        assert result["n"] == 20
        assert result["coverage"] == {"happy": 14, "harder": 4, "edge": 2}

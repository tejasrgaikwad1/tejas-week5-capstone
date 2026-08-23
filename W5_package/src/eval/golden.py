"""W5 REFERENCE — src/eval/golden.py

Loader and validator for `data/golden_set.jsonl`. The golden set is the
ground truth that every later week's KPI is computed against. Treat it as
infrastructure, not as a one-off test fixture.

A golden entry has four fields:
  • id            — stable identifier (g001..g020). Used in eval_runs and
                    referenced across docs.
  • question      — exactly as a real user would phrase it.
  • ideal_answer  — full text the judge uses as reference. For open-ended
                    questions, this can be a properties dict instead.
  • notes         — category, source doc reference, why this question is
                    interesting. Drives spot-check decisions later.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, field_validator


_ID_PATTERN = re.compile(r"^g\d{3}$")


class GoldenEntry(BaseModel):
    """One row of the golden set."""

    id: str = Field(..., description="Stable identifier g001..g020")
    question: str = Field(..., min_length=1)
    ideal_answer: str | dict[str, Any] = Field(...)
    notes: str = Field(default="", description="Category, source, why this matters")

    @field_validator("id")
    @classmethod
    def _id_shape(cls, v: str) -> str:
        if not _ID_PATTERN.match(v):
            raise ValueError(
                f"id must match the pattern g001..g999; got {v!r}"
            )
        return v


def load_golden_set(path: str | Path) -> list[GoldenEntry]:
    """Read a .jsonl file. Each line is one entry. Returns the list."""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Golden set not found at {p}")
    entries: list[GoldenEntry] = []
    with p.open() as f:
        for lineno, raw in enumerate(f, start=1):
            line = raw.strip()
            if not line or line.startswith("//"):
                continue
            try:
                data = json.loads(line)
            except json.JSONDecodeError as e:
                raise ValueError(
                    f"{p}:{lineno} — malformed JSON: {e.msg}"
                ) from e
            entries.append(GoldenEntry.model_validate(data))
    return entries


def validate_golden_set(path: str | Path) -> dict[str, Any]:
    """Validate the file. Returns a summary dict; raises on errors.

    Checks:
      • All entries load and parse.
      • ids are unique.
      • Each id matches the g\\d{3} pattern.
      • Aggregate coverage: counts by note prefix (happy/harder/edge).

    Use this from a CI check or before committing.
    """
    entries = load_golden_set(path)

    ids = [e.id for e in entries]
    if len(ids) != len(set(ids)):
        seen = set()
        dupes = [i for i in ids if i in seen or seen.add(i)]  # noqa: B015
        raise ValueError(f"Duplicate ids in {path}: {sorted(set(dupes))}")

    # Coverage signal — relies on notes starting with a category keyword.
    def _bucket(note: str) -> str:
        low = note.lower()
        if low.startswith("happy"):
            return "happy"
        if low.startswith("harder") or low.startswith("multi"):
            return "harder"
        if low.startswith("edge"):
            return "edge"
        return "uncategorised"

    counts: dict[str, int] = {}
    for e in entries:
        counts[_bucket(e.notes)] = counts.get(_bucket(e.notes), 0) + 1

    return {
        "path": str(path),
        "n": len(entries),
        "ids": ids,
        "coverage": counts,
    }

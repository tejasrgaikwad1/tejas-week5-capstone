"""W5 REFERENCE — src/pipeline/store.py (extended from W4)

Adds the eval_runs table to the W4 store. The migration is idempotent — safe
to run on a fresh db, a W4-shape db, or an already-W5-shape db.

The eval_runs table is the M1 evaluation baseline. Every later week's KPI
trend chart is computed from rows here.
"""
from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


# ─── Schema ─────────────────────────────────────────────────────────────────
_BASE_ANSWERS_SCHEMA = """
CREATE TABLE IF NOT EXISTS answers (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    question        TEXT NOT NULL,
    content         TEXT NOT NULL,
    retries         INTEGER DEFAULT 0,
    cost_usd        REAL DEFAULT 0.0,
    created_at      TEXT DEFAULT CURRENT_TIMESTAMP
);
"""

_W4_NEW_ANSWERS_COLUMNS = [
    ("model",          "TEXT"),
    ("confidence",     "REAL"),
    ("sources_json",   "TEXT"),
    ("schema_version", "TEXT DEFAULT 'v1'"),
]

_W5_EVAL_RUNS_SCHEMA = """
CREATE TABLE IF NOT EXISTS eval_runs (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    golden_id         TEXT NOT NULL,
    question          TEXT NOT NULL,
    candidate_answer  TEXT NOT NULL,
    ideal_answer      TEXT NOT NULL,
    candidate_model   TEXT NOT NULL,
    judge_model       TEXT NOT NULL,
    accuracy          INTEGER NOT NULL,
    groundedness      INTEGER NOT NULL,
    format            INTEGER NOT NULL,
    reasoning         TEXT NOT NULL,
    eval_run_label    TEXT DEFAULT 'eval-run-001',
    created_at        TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


def ensure_schema(db_path: str | Path) -> None:
    """Create tables if missing, then add any missing W4/W5 columns. Idempotent."""
    conn = sqlite3.connect(str(db_path))
    try:
        # answers table (from W2/W3/W4)
        conn.executescript(_BASE_ANSWERS_SCHEMA)
        cur = conn.execute("PRAGMA table_info(answers)")
        existing = {row[1] for row in cur.fetchall()}
        for col_name, col_def in _W4_NEW_ANSWERS_COLUMNS:
            if col_name not in existing:
                conn.execute(f"ALTER TABLE answers ADD COLUMN {col_name} {col_def}")
        # eval_runs table (new in W5)
        conn.executescript(_W5_EVAL_RUNS_SCHEMA)
        conn.commit()
    finally:
        conn.close()


@contextmanager
def connect(db_path: str | Path) -> Iterator[sqlite3.Connection]:
    ensure_schema(db_path)
    conn = sqlite3.connect(str(db_path))
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


# ─── answers (unchanged from W4) ────────────────────────────────────────────
def save_answer(
    conn: sqlite3.Connection,
    *,
    question: str,
    content: str,
    retries: int,
    cost_usd: float,
    model: str,
    confidence: float,
    sources: list[str],
    schema_version: str = "v1",
) -> int:
    cur = conn.execute(
        """
        INSERT INTO answers (
            question, content, retries, cost_usd, model,
            confidence, sources_json, schema_version
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            question, content, retries, cost_usd, model,
            confidence, json.dumps(sources), schema_version,
        ),
    )
    return cur.lastrowid


def query_answers(conn: sqlite3.Connection, model: str | None = None) -> list[dict]:
    if model is None:
        cur = conn.execute("SELECT * FROM answers ORDER BY id")
    else:
        cur = conn.execute("SELECT * FROM answers WHERE model = ? ORDER BY id", (model,))
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, row)) for row in cur.fetchall()]


# ─── eval_runs (new in W5) ──────────────────────────────────────────────────
def save_eval_run(
    conn: sqlite3.Connection,
    *,
    golden_id: str,
    question: str,
    candidate_answer: str,
    ideal_answer: str,
    candidate_model: str,
    judge_model: str,
    accuracy: int,
    groundedness: int,
    format: int,
    reasoning: str,
    eval_run_label: str = "eval-run-001",
) -> int:
    cur = conn.execute(
        """
        INSERT INTO eval_runs (
            golden_id, question, candidate_answer, ideal_answer,
            candidate_model, judge_model,
            accuracy, groundedness, format, reasoning, eval_run_label
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            golden_id, question, candidate_answer, ideal_answer,
            candidate_model, judge_model,
            accuracy, groundedness, format, reasoning, eval_run_label,
        ),
    )
    return cur.lastrowid


def query_eval_runs(
    conn: sqlite3.Connection,
    eval_run_label: str | None = None,
) -> list[dict]:
    if eval_run_label is None:
        cur = conn.execute("SELECT * FROM eval_runs ORDER BY id")
    else:
        cur = conn.execute(
            "SELECT * FROM eval_runs WHERE eval_run_label = ? ORDER BY id",
            (eval_run_label,),
        )
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, row)) for row in cur.fetchall()]


def eval_run_aggregates(
    conn: sqlite3.Connection,
    eval_run_label: str = "eval-run-001",
) -> dict:
    """Compute averages and distribution counts for one eval run."""
    cur = conn.execute(
        """
        SELECT
            COUNT(*)                                    AS n,
            ROUND(AVG(accuracy), 2)                     AS avg_accuracy,
            ROUND(AVG(groundedness), 2)                 AS avg_groundedness,
            ROUND(AVG(format), 2)                       AS avg_format,
            SUM(CASE WHEN accuracy = 4 THEN 1 ELSE 0 END)     AS accuracy_4,
            SUM(CASE WHEN accuracy = 3 THEN 1 ELSE 0 END)     AS accuracy_3,
            SUM(CASE WHEN accuracy = 2 THEN 1 ELSE 0 END)     AS accuracy_2,
            SUM(CASE WHEN accuracy = 1 THEN 1 ELSE 0 END)     AS accuracy_1
        FROM eval_runs
        WHERE eval_run_label = ?
        """,
        (eval_run_label,),
    )
    row = cur.fetchone()
    cols = [d[0] for d in cur.description]
    return dict(zip(cols, row))

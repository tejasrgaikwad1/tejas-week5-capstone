"""W5 ACTIVITY — scripts/compute_calibration.py

Helper for the W5 take-home activity (Activity A — Judge Calibration).

Reads your `docs/judge-calibration.md` — specifically the "My scores"
markdown table — and computes agreement against the judge's verdicts
stored in the `eval_runs` table.

Usage:
    python scripts/compute_calibration.py \\
        --calibration-file docs/judge-calibration.md \\
        --db               data/answers.db \\
        --label            eval-run-001

Outputs an agreement summary to stdout and (optionally) appends an
"Agreement" section to the calibration file.
"""
from __future__ import annotations

import argparse
import re
import sqlite3
from pathlib import Path


# ─── Parse the markdown table ───────────────────────────────────────────────
_ROW_RE = re.compile(
    r"^\|\s*(g\d{3})\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|"
)


def parse_human_scores(path: Path) -> dict[str, tuple[int, int, int]]:
    """Extract the human scores from the markdown table.

    Expects rows in the shape:
        | g001 | 3 | 4 | 3 | one-line note |
    Skips rows where any of a/g/f is still `_` (unfilled).
    """
    if not path.exists():
        raise FileNotFoundError(f"Calibration file not found: {path}")

    scores: dict[str, tuple[int, int, int]] = {}
    for line in path.read_text().splitlines():
        m = _ROW_RE.match(line)
        if not m:
            continue
        golden_id = m.group(1)
        a, g, f = int(m.group(2)), int(m.group(3)), int(m.group(4))
        if not all(1 <= v <= 4 for v in (a, g, f)):
            raise ValueError(
                f"Row {golden_id} has a score outside [1,4]: a={a} g={g} f={f}"
            )
        scores[golden_id] = (a, g, f)
    return scores


# ─── Pull the judge scores ──────────────────────────────────────────────────
def load_judge_scores(
    db: Path, label: str, golden_ids: list[str],
) -> dict[str, tuple[int, int, int]]:
    if not db.exists():
        raise FileNotFoundError(f"Database not found: {db}")

    conn = sqlite3.connect(str(db))
    placeholders = ",".join("?" for _ in golden_ids)
    cur = conn.execute(
        f"""
        SELECT golden_id, accuracy, groundedness, format
        FROM eval_runs
        WHERE eval_run_label = ?
          AND golden_id IN ({placeholders})
        """,
        (label, *golden_ids),
    )
    rows = cur.fetchall()
    conn.close()

    judge: dict[str, tuple[int, int, int]] = {}
    for golden_id, a, g, f in rows:
        judge[golden_id] = (a, g, f)
    return judge


# ─── Compute the metrics ────────────────────────────────────────────────────
def compute_agreement(
    human: dict[str, tuple[int, int, int]],
    judge: dict[str, tuple[int, int, int]],
) -> dict:
    """Compute exact + within-1 agreement across all entries × dimensions."""
    dims = ("accuracy", "groundedness", "format")
    common_ids = sorted(set(human) & set(judge))

    if not common_ids:
        raise ValueError(
            "No overlapping golden_ids between human scores and judge scores. "
            "Are you reading the right eval_run_label?"
        )

    total_dims = 0
    exact = 0
    within_1 = 0
    per_dim_exact = {d: [0, 0] for d in dims}  # [matched, total]
    large_disagreements: list[tuple[str, str, int, int]] = []

    for gid in common_ids:
        h = human[gid]
        j = judge[gid]
        for i, dim in enumerate(dims):
            total_dims += 1
            per_dim_exact[dim][1] += 1
            diff = abs(h[i] - j[i])
            if diff == 0:
                exact += 1
                per_dim_exact[dim][0] += 1
            if diff <= 1:
                within_1 += 1
            if diff > 1:
                large_disagreements.append((gid, dim, h[i], j[i]))

    return {
        "n_entries": len(common_ids),
        "n_dimension_scores": total_dims,
        "exact": exact,
        "within_1": within_1,
        "per_dim_exact": per_dim_exact,
        "large_disagreements": large_disagreements,
    }


# ─── CLI ────────────────────────────────────────────────────────────────────
def render(report: dict) -> str:
    lines = []
    lines.append("Calibration summary")
    lines.append("-" * 40)
    n = report["n_dimension_scores"]
    lines.append(f"  n entries           : {report['n_entries']}")
    lines.append(f"  n dimension-scores  : {n}")
    pct = lambda x: f"{x} / {n}  ({100 * x / n:.0f}%)" if n else "0 / 0"
    lines.append(f"  exact agreement     : {pct(report['exact'])}")
    lines.append(f"  within-1 agreement  : {pct(report['within_1'])}")
    lines.append(f"  per-dimension exact :")
    for dim, (matched, total) in report["per_dim_exact"].items():
        lines.append(f"    {dim:<18}: {matched} / {total}")
    lines.append(f"  disagreements > 1   : {len(report['large_disagreements'])}")
    for gid, dim, h, j in report["large_disagreements"]:
        delta = h - j
        direction = "higher" if delta > 0 else "lower"
        lines.append(
            f"    {gid}: I scored {dim}={h} / judge={j} "
            f"(Δ={abs(delta)}). I rated {direction}."
        )
    return "\n".join(lines)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="W5 Activity A — compute judge calibration agreement"
    )
    p.add_argument(
        "--calibration-file",
        default="docs/judge-calibration.md",
        help="Path to the markdown file containing your scores table",
    )
    p.add_argument(
        "--db", default="data/answers.db",
        help="SQLite database containing the eval_runs table",
    )
    p.add_argument(
        "--label", default="eval-run-001",
        help="The eval_run_label whose judge verdicts you're comparing against",
    )
    return p.parse_args(argv)


def main() -> int:
    args = parse_args()
    human = parse_human_scores(Path(args.calibration_file))
    if not human:
        print(
            "No human scores found in the markdown table. "
            "Did you fill the table with integers (1-4) in each row?"
        )
        return 2
    judge = load_judge_scores(Path(args.db), args.label, list(human.keys()))
    report = compute_agreement(human, judge)
    print(render(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

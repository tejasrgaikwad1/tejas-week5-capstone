"""W5 — scripts/run_eval.py

Lab Step 3 — run the judge against your full 20-entry golden set.

For each entry:
  1) Call the cohort's /ask_batched endpoint to get a candidate answer.
  2) Call src.eval.judge.judge_one with the ideal answer as reference.
  3) Persist the verdict to the eval_runs table in data/answers.db.

At the end, print aggregate stats — avg accuracy / groundedness / format,
distribution counts. Write the summary to docs/eval-run-001.md as well.

Cost: at gpt-4o judge, 20 entries × 1 call each ≈ $0.20–0.40 per run.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
import time
from pathlib import Path

import httpx

# Make the `src` package reachable when invoked as `python scripts/X.py`.
# Without this, Python's sys.path[0] is `scripts/` (the script's directory),
# not the project root, so `from src...` raises ModuleNotFoundError.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.eval.golden import load_golden_set
from src.eval.judge import judge_one
from src.pipeline.store import connect, eval_run_aggregates, save_eval_run


async def fetch_candidate(api_url: str, question: str, timeout_s: float = 30) -> dict:
    """Call the cohort's /ask_batched endpoint. Returns the full Answer dict."""
    async with httpx.AsyncClient(timeout=timeout_s) as client:
        resp = await client.post(
            f"{api_url}/ask_batched",
            json={"question": question},
        )
        resp.raise_for_status()
        return resp.json()


async def run_eval(args: argparse.Namespace) -> int:
    db_path = Path(args.db)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    entries = load_golden_set(args.golden_set)
    print(f"Loaded {len(entries)} golden entries from {args.golden_set}")
    print(f"Candidate source : {args.api_url}/ask_batched")
    print(f"Judge model      : {args.judge_model}")
    print(f"Persisting to    : {db_path}  ·  label={args.label}")
    print()

    start = time.perf_counter()

    with connect(db_path) as conn:
        for i, entry in enumerate(entries, start=1):
            ideal_text = (
                entry.ideal_answer
                if isinstance(entry.ideal_answer, str)
                else json.dumps(entry.ideal_answer)
            )

            print(f"  {i:>2}/{len(entries)}  {entry.id}  {entry.question[:60]}")

            # 1) fetch candidate
            try:
                ans = await fetch_candidate(args.api_url, entry.question)
                candidate_text = ans["content"]
                candidate_model = ans.get("model") or args.candidate_model_fallback
            except Exception as exc:
                print(f"      candidate fetch failed: {exc}")
                continue

            # 2) judge
            try:
                verdict = await judge_one(
                    entry.question,
                    candidate_text,
                    ideal_text,
                    judge_model=args.judge_model,
                )
            except Exception as exc:
                print(f"      judge call failed: {exc}")
                continue

            # 3) persist
            save_eval_run(
                conn,
                golden_id=entry.id,
                question=entry.question,
                candidate_answer=candidate_text,
                ideal_answer=ideal_text,
                candidate_model=candidate_model,
                judge_model=args.judge_model,
                accuracy=verdict.accuracy,
                groundedness=verdict.groundedness,
                format=verdict.format,
                reasoning=verdict.reasoning,
                eval_run_label=args.label,
            )
            print(
                f"      accuracy={verdict.accuracy}  "
                f"groundedness={verdict.groundedness}  "
                f"format={verdict.format}  "
                f"mean={verdict.mean:.2f}"
            )

        elapsed = time.perf_counter() - start

    # 4) aggregate
    with connect(db_path) as conn:
        agg = eval_run_aggregates(conn, eval_run_label=args.label)

    print()
    print("=" * 60)
    print(f"Aggregate for label={args.label!r}")
    print("-" * 60)
    print(f"  n entries scored   : {agg['n']}")
    print(f"  avg accuracy       : {agg['avg_accuracy']}")
    print(f"  avg groundedness   : {agg['avg_groundedness']}")
    print(f"  avg format         : {agg['avg_format']}")
    print(f"  accuracy 4 / 3 / 2 / 1 : "
          f"{agg['accuracy_4']} / {agg['accuracy_3']} / "
          f"{agg['accuracy_2']} / {agg['accuracy_1']}")
    print(f"  wall-clock         : {elapsed:.1f}s")
    print()
    print(
        "Write a 1-page summary in docs/eval-run-001.md — the template is in "
        "the bundle. This is your M1 eval baseline."
    )
    return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="W5 Lab Step 3 — run LLM-as-judge")
    p.add_argument("--golden-set", default="data/golden_set.jsonl")
    p.add_argument("--db",         default="data/answers.db")
    p.add_argument("--api-url",    default="http://localhost:8000",
                   help="Your cohort /ask_batched server (uvicorn from W3/W4)")
    p.add_argument("--judge-model", default="gpt-4o",
                   help="The judge model — gpt-4o or a strong Claude. NOT gpt-4o-mini.")
    p.add_argument("--candidate-model-fallback", default="gpt-4o-mini",
                   help="If /ask_batched response lacks a model field")
    p.add_argument("--label",      default="eval-run-001",
                   help="Tag this run in the eval_runs table for later grouping")
    return p.parse_args(argv)


def main() -> int:
    args = parse_args()
    return asyncio.run(run_eval(args))


if __name__ == "__main__":
    raise SystemExit(main())

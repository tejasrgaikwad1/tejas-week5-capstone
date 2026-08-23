"""W5 — scripts/run_pairwise.py

Lab Step 4 — pairwise comparison between two prompt variants.

You pass two prompts (v1 = your current /ask system prompt, v2 = a variation
you'd like to compare). The script:

  1) Reads the 20 golden entries.
  2) For each entry, calls /ask_batched twice — once with system_prompt=v1,
     once with v2. (Requires your /ask_batched to accept a system_prompt
     override; if it doesn't, override Settings.system_prompt locally.)
  3) Calls pairwise_compare on each (question, v1_answer, v2_answer) with
     position-flip enabled.
  4) Aggregates: how many times did v1 win, v2 win, tie, or ambiguous?
  5) Writes findings to docs/prompt-pairwise-001.md (template prefilled).

Cost: ~$0.40-0.80 per run (40 candidate calls + 40 judge calls at gpt-4o).
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
import time
from collections import Counter
from pathlib import Path

import httpx

# Make the `src` package reachable when invoked as `python scripts/X.py`.
# Without this, Python's sys.path[0] is `scripts/` (the script's directory),
# not the project root, so `from src...` raises ModuleNotFoundError.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.eval.golden import load_golden_set
from src.eval.pairwise import pairwise_compare


async def fetch_with_prompt(
    api_url: str,
    question: str,
    system_prompt: str,
    timeout_s: float = 30,
) -> str:
    """Call /ask_batched with a system-prompt override.

    If the cohort's /ask_batched doesn't accept system_prompt, override
    Settings.system_prompt locally before launching uvicorn — same effect.
    """
    async with httpx.AsyncClient(timeout=timeout_s) as client:
        resp = await client.post(
            f"{api_url}/ask_batched",
            json={"question": question, "system_prompt": system_prompt},
        )
        resp.raise_for_status()
        return resp.json()["content"]


def load_prompt(path: str | Path) -> str:
    """Read a prompt from a .txt or .md file; strip whitespace."""
    return Path(path).read_text().strip()


async def run_pairwise(args: argparse.Namespace) -> int:
    entries = load_golden_set(args.golden_set)
    prompt_v1 = load_prompt(args.prompt_v1)
    prompt_v2 = load_prompt(args.prompt_v2)

    print(f"Loaded {len(entries)} golden entries")
    print(f"Prompt v1 : {args.prompt_v1}  ({len(prompt_v1.split())} words)")
    print(f"Prompt v2 : {args.prompt_v2}  ({len(prompt_v2.split())} words)")
    print(f"Judge     : {args.judge_model}")
    print()

    start = time.perf_counter()
    results: list[dict] = []
    overall_counter: Counter[str] = Counter()
    bias_count = 0

    for i, entry in enumerate(entries, start=1):
        print(f"  {i:>2}/{len(entries)}  {entry.id}  {entry.question[:50]}")
        try:
            v1_answer = await fetch_with_prompt(args.api_url, entry.question, prompt_v1)
            v2_answer = await fetch_with_prompt(args.api_url, entry.question, prompt_v2)
        except Exception as exc:
            print(f"      candidate fetch failed: {exc}")
            continue

        try:
            result = await pairwise_compare(
                entry.question,
                v1_answer, v2_answer,
                judge_model=args.judge_model,
            )
        except Exception as exc:
            print(f"      pairwise judge failed: {exc}")
            continue

        # A = v1, B = v2 — translate to v1/v2/tie/ambiguous
        winner_map = {"A": "v1", "B": "v2", "tie": "tie", "ambiguous": "ambiguous"}
        overall = winner_map[result.overall]
        overall_counter[overall] += 1
        if result.position_bias_detected:
            bias_count += 1

        results.append({
            "id": entry.id,
            "question": entry.question,
            "v1_answer": v1_answer,
            "v2_answer": v2_answer,
            "winner": overall,
            "forward_winner": winner_map[result.forward_winner],
            "reverse_winner": winner_map[result.reverse_winner],
            "forward_reasoning": result.forward_reasoning,
            "reverse_reasoning": result.reverse_reasoning,
        })
        print(f"      forward={winner_map[result.forward_winner]}  "
              f"reverse={winner_map[result.reverse_winner]}  "
              f"overall={overall}")

    elapsed = time.perf_counter() - start

    print()
    print("=" * 60)
    print("Pairwise summary")
    print("-" * 60)
    print(f"  v1 wins      : {overall_counter['v1']}")
    print(f"  v2 wins      : {overall_counter['v2']}")
    print(f"  tie          : {overall_counter['tie']}")
    print(f"  ambiguous    : {overall_counter['ambiguous']}  "
          f"(forward/reverse disagreed — position bias on these)")
    print(f"  position-bias rate : "
          f"{bias_count}/{len(results)}  =  "
          f"{(bias_count / len(results) * 100) if results else 0:.0f}%")
    print(f"  wall-clock   : {elapsed:.1f}s")
    print()

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(results, indent=2))
    print(f"Per-question results saved to {out_path}")
    print()
    print("Write your 2-paragraph reflection in docs/prompt-pairwise-001.md")
    print("(template prefilled in the bundle).")
    return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="W5 Lab Step 4 — pairwise prompt comparison")
    p.add_argument("--prompt-v1", required=True,
                   help="Path to a .txt or .md file with the v1 system prompt")
    p.add_argument("--prompt-v2", required=True,
                   help="Path to a .txt or .md file with the v2 system prompt")
    p.add_argument("--golden-set", default="data/golden_set.jsonl")
    p.add_argument("--api-url",    default="http://localhost:8000")
    p.add_argument("--judge-model", default="gpt-4o")
    p.add_argument("--output",     default="data/pairwise-001-results.json",
                   help="Where to write per-question results (machine-readable)")
    return p.parse_args(argv)


def main() -> int:
    args = parse_args()
    return asyncio.run(run_pairwise(args))


if __name__ == "__main__":
    raise SystemExit(main())

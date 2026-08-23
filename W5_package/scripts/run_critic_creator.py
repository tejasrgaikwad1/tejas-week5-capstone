"""W5 — scripts/run_critic_creator.py

Lab Step 5 — run the Critic-Creator loop on one hard golden question and
save the round-by-round trace as markdown.

The trace shows the answer getting better over rounds — what the critic
caught, how the creator responded. This is the round-by-round artefact you
write up; it's also a useful spot-check on your judge prompt.

Cost: ~$0.01-0.03 per run (2 calls per round × 3 rounds × gpt-4o judge).
"""
from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

# Make the `src` package reachable when invoked as `python scripts/X.py`.
# Without this, Python's sys.path[0] is `scripts/` (the script's directory),
# not the project root, so `from src...` raises ModuleNotFoundError.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.eval.critic_creator import run_critic_creator
from src.eval.golden import load_golden_set


def trace_to_markdown(trace, golden_id: str) -> str:
    """Render the trace as a human-readable Markdown document."""
    lines: list[str] = []
    lines.append(f"# Critic-Creator Trace — {golden_id}")
    lines.append("")
    lines.append(f"**Question:** {trace.question}")
    lines.append("")
    lines.append(f"**Ideal answer (reference):** {trace.ideal_answer}")
    lines.append("")
    lines.append(f"**Rounds run:** {len(trace.rounds)}  ·  "
                 f"**Converged at:** {trace.converged_at or 'max-rounds'}  ·  "
                 f"**Total API calls:** {trace.total_calls}")
    lines.append("")
    lines.append("---")
    lines.append("")
    for r in trace.rounds:
        lines.append(f"## Round {r.round_n}")
        lines.append("")
        lines.append("**Draft:**")
        lines.append("")
        lines.append("> " + r.draft.replace("\n", "\n> "))
        lines.append("")
        lines.append(f"**Critic verdict:** "
                     f"accuracy={r.critique.accuracy} · "
                     f"groundedness={r.critique.groundedness} · "
                     f"format={r.critique.format} · "
                     f"mean={r.critique.mean:.2f}"
                     f"{'  ·  ✓ CONVERGED' if r.converged else ''}")
        lines.append("")
        lines.append("**Critic reasoning:**")
        lines.append("")
        lines.append("> " + r.critique.reasoning.replace("\n", "\n> "))
        lines.append("")
        lines.append("---")
        lines.append("")
    lines.append("## Final answer")
    lines.append("")
    lines.append(trace.final_answer)
    lines.append("")
    lines.append("## Reflection")
    lines.append("")
    lines.append("*Write 3-5 sentences here:* "
                 "Did the answer materially improve? Where did the critic catch "
                 "real problems? Anywhere the critic flagged something that "
                 "wasn't actually wrong?")
    return "\n".join(lines)


async def run(args: argparse.Namespace) -> int:
    entries = load_golden_set(args.golden_set)
    entry = next((e for e in entries if e.id == args.golden_id), None)
    if entry is None:
        ids = ", ".join(e.id for e in entries[:5]) + ", ..."
        raise SystemExit(
            f"Golden id {args.golden_id!r} not found. Available ids: {ids}"
        )

    ideal = (
        entry.ideal_answer
        if isinstance(entry.ideal_answer, str)
        else str(entry.ideal_answer)
    )

    print(f"Running Critic-Creator on {entry.id}")
    print(f"  question      : {entry.question}")
    print(f"  creator model : {args.creator_model}")
    print(f"  judge model   : {args.judge_model}")
    print(f"  max rounds    : {args.max_rounds}")
    print(f"  convergence   : mean >= {args.threshold}")
    print()

    trace = await run_critic_creator(
        entry.question,
        ideal,
        creator_model=args.creator_model,
        judge_model=args.judge_model,
        max_rounds=args.max_rounds,
        convergence_threshold=args.threshold,
    )

    for r in trace.rounds:
        marker = "  ·  ✓ CONVERGED" if r.converged else ""
        print(
            f"  Round {r.round_n}: "
            f"a={r.critique.accuracy} g={r.critique.groundedness} f={r.critique.format} "
            f"(mean={r.critique.mean:.2f}){marker}"
        )

    print()
    print(f"Final answer:\n  {trace.final_answer[:200]}...")
    print()

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(trace_to_markdown(trace, entry.id))
    print(f"Trace written to {out}")
    return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="W5 Lab Step 5 — Critic-Creator on one question")
    p.add_argument("--golden-id", required=True,
                   help="The id of the golden entry to run (e.g. g015)")
    p.add_argument("--golden-set", default="data/golden_set.jsonl")
    p.add_argument("--creator-model", default="gpt-4o-mini")
    p.add_argument("--judge-model",   default="gpt-4o")
    p.add_argument("--max-rounds",    type=int, default=3)
    p.add_argument("--threshold",     type=float, default=3.5,
                   help="Mean score threshold for convergence (default 3.5/4)")
    p.add_argument("--output",        default="docs/critic-creator-trace.md")
    return p.parse_args(argv)


def main() -> int:
    return asyncio.run(run(parse_args()))


if __name__ == "__main__":
    raise SystemExit(main())

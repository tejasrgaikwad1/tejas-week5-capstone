# ADR 0001 — Capstone framing

**Status:** v1 (Locked) — Defended at DR #1
**Date locked:** _<dd/mm/yyyy — Week 5>_
**Defended by:** _<your name>_
**Last updated:** _<dd/mm/yyyy — most recent ADR edit>_

This is the **v1 Locked** version of the ADR you drafted in W1 and refined
across W2–W4. After DR #1 it gains a row in the change log; from W6 onwards
it evolves through Phase 2.

---

## 1. Context

_2-3 sentences. What problem are you solving, for whom, and why does it need
an LLM-backed solution?_

> _<your context>_

---

## 2. Locked use case (from Stakeholder Map, Lab Step 1)

**Primary user:** _<one specific role with context>_

**Sponsor:** _<who pays / approves>_

**Before-AI workflow:** _<one paragraph — how it's done today>_

**Desired after-state:** _<one paragraph — what changes>_

---

## 3. Architecture (as of end of Phase 1)

```
Documents (corpus)                          ← W1 — chosen
       ↓
   [W6+ — retrieval]                        ← Phase 2 work
       ↓
Question  ──>  FastAPI /ask                 ← W3
            ──>  /ask_batched               ← W3
               (tool-calling, real cost)    ← W4
               (W5 eval baseline)           ← W5
            ──>  /health                    ← W3
       ↓
   Streamlit UI                             ← W3
```

_If you have a clearer diagram, drop it in `docs/diagrams/` and reference here._

---

## 4. Decisions locked at M1

| Decision | Choice | Reason | Set in |
|---|---|---|---|
| Default model | `gpt-4o-mini` | Identical answers on 8/10 questions vs gpt-4o at ~16× lower cost (Lab 4 comparison) | W4 |
| Judge model | `gpt-4o` | Strong judge needed; weak judge anchors high (W5 deck slide 24) | W5 |
| Structured output | Tool-calling | Provider-enforced schema; lowest breakage risk (W4 deck slide 18) | W4 |
| API contract | `Answer{content, cost_usd, retries, confidence, sources, schema_version}` | W3 contract preserved through W4 additive change | W3 + W4 |
| Schema versioning | v1 today; bump on breaking changes; parallel for ≥2 weeks | ADR 0002 § Schema versioning rule | W4 |
| Cost budget | ≤ _<your number, e.g. $0.002>_/answer average; hard guard rail at $0.05/answer single-call | Step 3 comparison run showed avg gpt-4o-mini at ~$0.00008/answer | W4 |
| Persistence | SQLite (`data/answers.db`) — `answers` + `eval_runs` tables | Adequate for capstone scale; Postgres only when needed | W2 + W5 |
| Streaming | Real OpenAI `stream=True` via `StreamingResponse` | TTFT < 1s for users; W3 contract preserved | W4 |

---

## 5. Sponsor KPIs (top 3 — chosen from the 8)

_From your Stakeholder Map. These are what the sponsor measures._

| # | KPI | Today's baseline | M1 measurement | Target by W12 (M2) |
|---|---|---|---|---|
| 1 | _<KPI name>_ | _<baseline number, or "N/A">_ | _<current — from eval-run-001>_ | _<target>_ |
| 2 | _<KPI name>_ | _<baseline>_ | _<current>_ | _<target>_ |
| 3 | _<KPI name>_ | _<baseline>_ | _<current>_ | _<target>_ |

---

## 6. Evaluation baseline (M1)

**Golden set:** 20 entries in `data/golden_set.jsonl` (14 happy-path / 4 harder / 2 edges).
**Judge:** `gpt-4o`, rubric defined in `src/eval/judge.py`.
**Baseline run:** `eval-run-001` (see `docs/eval-run-001.md`).

```
n entries scored   : 20
avg accuracy       : _<your number>_  /  4
avg groundedness   : _<your number>_  /  4
avg format         : _<your number>_  /  4
```

**Eval trajectory:** measure monthly through Phase 2. Re-run with the same
golden set + judge after every significant prompt or retrieval change.

---

## 7. Consequences

**Positive**
- Downstream consumers of the API (UI, future agents, eval harness) can rely on the W3 contract through Phase 2.
- The cost budget gives observability a fail-loud signal if costs regress.
- The golden set is the ground truth for every Phase 2 retrieval-quality measure.

**Negative**
- Supporting parallel schema versions (when v2 ships) will require code branching for 2+ weeks per bump.
- The 20-entry golden set is small enough that it could miss real-world distributions — expand to 50 by M2 if practical.
- Tool-calling assumes the model supports it — locks us to capable models. Smaller/open models would need a JSON-mode or Pydantic+parse fallback.

---

## 8. Alternatives considered

- _<2-3 alternatives you considered but rejected, with one-line reasons. Examples:>_
- _Anthropic Claude as the default model — rejected because OpenAI's tool-calling SDK is what the programme standardises on; revisit post-M2._
- _A vector DB instead of SQLite for answers — rejected as premature; SQLite is adequate at capstone scale and Postgres can replace it later via a one-week migration._

---

## 9. Open questions

_What you don't know yet. These become DR #3 (W15) discussion topics if not
resolved sooner._

1. _<e.g. "Does the cost budget hold once retrieval lands in W6+? Likely doubles per call. Need to re-baseline after W7.">_
2. _<your open question>_
3. _<your open question>_

---

## 10. DR #1 defence — what reviewers asked

_Filled in **live** at the end of DR #1, before the slot closes._

| Reviewer | Question | My answer |
|---|---|---|
| _<peer 1>_ | _<the question>_ | _<my answer or "follow-up needed">_ |
| _<peer 2>_ | _<the question>_ | _<my answer>_ |
| _<instructor>_ | _<the question>_ | _<my answer>_ |

**Live ADR update committed at DR #1:** _<one-line change you made in the room>_

---

## 11. Change log

| Date | Week | What changed | Why |
|---|---|---|---|
| _<W1 date>_ | W1 | v0 draft — initial framing | Onboarding |
| _<W4 date>_ | W4 | Added cost budget + chosen model + schema-versioning rule | Real cost numbers from Lab 4 comparison |
| _<W5 date>_ | W5 | Locked use case; added KPIs, eval baseline, DR #1 defence row | M1 milestone |
| _<future>_ | _W6+_ | _<next change>_ | _<reason>_ |

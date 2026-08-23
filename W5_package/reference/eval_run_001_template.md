# Eval Run 001 — M1 baseline

**Cohort member:** _<your name>_
**Capstone:** _<one-line description>_
**Date of run:** _<dd/mm/yyyy>_
**Candidate model:** `gpt-4o-mini`
**Judge model:** `gpt-4o`
**Golden set size:** 20

This is your **M1 evaluation baseline.** Every later week's KPI trend is
measured against this number.

---

## Aggregate stats

Filled in by `scripts/run_eval.py` — paste the summary output here.

```
n entries scored   : 20
avg accuracy       : _<fill in>_
avg groundedness   : _<fill in>_
avg format         : _<fill in>_
accuracy 4 / 3 / 2 / 1 : _<fill in>_ / _<fill in>_ / _<fill in>_ / _<fill in>_
wall-clock         : _<fill in>_s
```

You can also pull these with SQL:

```bash
sqlite3 data/answers.db <<'SQL'
SELECT
  COUNT(*)                AS n,
  ROUND(AVG(accuracy), 2) AS avg_accuracy,
  ROUND(AVG(groundedness), 2) AS avg_groundedness,
  ROUND(AVG(format), 2)   AS avg_format
FROM eval_runs
WHERE eval_run_label = 'eval-run-001';
SQL
```

---

## Per-entry breakdown

| Golden id | a | g | f | mean | Notes |
|---|---|---|---|---|---|
| g001 | _<a>_ | _<g>_ | _<f>_ | _<mean>_ | _<one-line — what stood out>_ |
| g002 | _<a>_ | _<g>_ | _<f>_ | _<mean>_ | _ |
| g003 | _<a>_ | _<g>_ | _<f>_ | _<mean>_ | _ |
| ... | ... | ... | ... | ... | ... |
| g020 | _<a>_ | _<g>_ | _<f>_ | _<mean>_ | _ |

Pull it from SQLite:

```bash
sqlite3 -header -column data/answers.db <<'SQL'
SELECT
  golden_id AS id,
  accuracy AS a,
  groundedness AS g,
  format AS f,
  ROUND((accuracy + groundedness + format) / 3.0, 2) AS mean,
  substr(reasoning, 1, 60) AS snippet
FROM eval_runs
WHERE eval_run_label = 'eval-run-001'
ORDER BY golden_id;
SQL
```

---

## Three things you found

*This is the most important section of this document — it's what gets
discussed at DR #1.*

### 1. Where your assistant is strong

_Identify 2-3 golden entries where you scored 4/4 across the board. Are they
all from one category (happy-path, easy retrieval)? What does that tell you?_

> _<your paragraph — 3-5 sentences>_

### 2. Where your assistant is weak

_Identify 2-3 golden entries where you scored 2 or below on at least one
dimension. What pattern do you see? Is it the harder questions failing?
The edge cases failing in a specific way?_

> _<your paragraph — 3-5 sentences>_

### 3. Where you disagree with the judge

_Spot-check at least 5 entries manually. For each, do you agree with the
judge's score? Where you disagree, what's the reason — was your ideal
answer too vague? Was the rubric too lenient? Were you wrong?_

> _<your paragraph — 3-5 sentences>_

---

## What you'll change before DR #1

*Concrete next actions. At most 3.*

1. _<e.g. "Tighten the rubric definition of 'groundedness' — the judge gave 4s
   to 3 answers that didn't actually cite the source.">_
2. _<e.g. "Add 2 more edge cases to the golden set — my 2 are both 'topic not
   in docs'; I need one 'topic adjacent to docs but out of scope'.">_
3. _<e.g. "Run a second eval with the v2 prompt from Step 4 to compare.">_

---

## Sign-off

- [ ] All 20 entries scored and persisted to `eval_runs` table.
- [ ] Aggregate stats filled in above.
- [ ] Three sections (strong / weak / disagree) written with concrete examples.
- [ ] 3 next-actions listed.

**Commit message suggestion:** `M1 prep — eval-run-001 baseline; avg accuracy <X.XX>`

# Prompt Pairwise 001 — v1 vs v2 comparison

**Cohort member:** _<your name>_
**Capstone:** _<one-line description>_
**Date of run:** _<dd/mm/yyyy>_
**Candidate model:** `gpt-4o-mini` (same for both prompts)
**Judge model:** `gpt-4o`

This document captures the result of one A/B test between two answer-generation
prompts.

---

## What changed between v1 and v2

### v1 (your current prompt)

_Paste the system prompt you've been using up to W4. Or summarise the key
characteristics in 3-5 sentences._

> ```
> _<v1 prompt text or summary>_
> ```

### v2 (the variant)

_Paste the v2 prompt OR describe what you changed in 3-5 sentences. Make
**one** specific change at a time — comparing multiple changes at once
makes attribution impossible._

> ```
> _<v2 prompt text>_
> ```

**The one change you're testing:**

> _e.g. "Added a 'cite the source section number when available' instruction
> at the end of the system prompt."_

---

## Aggregate result

Filled in by `scripts/run_pairwise.py`:

```
v1 wins      : _<N>_
v2 wins      : _<N>_
tie          : _<N>_
ambiguous    : _<N>_  (forward/reverse disagreed — position bias)
position-bias rate : _<X>_ / 20  =  _<XX>_%
```

---

## Per-question breakdown

| Golden id | Forward winner | Reverse winner | Overall | Notes |
|---|---|---|---|---|
| g001 | _v1/v2/tie_ | _v1/v2/tie_ | _v1/v2/tie/ambiguous_ | _<one-line — what tipped it>_ |
| g002 | _ | _ | _ | _ |
| ... | ... | ... | ... | ... |
| g020 | _ | _ | _ | _ |

---

## Findings

### 1. Did v2 win overall?

_Cite the aggregate. If v2 won 12 of 20, that's clear. If 9 of 20, it's not.
If 3 of 20 ended up ambiguous, your judge has position bias on those
questions — investigate._

> _<paragraph — 3-5 sentences>_

### 2. Where did v2 outperform v1?

_Identify 2-3 specific questions where v2 beat v1 clearly. Read both answers
and the judge's reasoning. What did v2 do better?_

> _<paragraph — 3-5 sentences>_

### 3. Where did v1 outperform v2?

_Equally important — sometimes the "improvement" makes things worse on some
questions. Identify 1-2 questions where v1 won. What got lost in v2?_

> _<paragraph — 3-5 sentences>_

### 4. Position bias

_What's your position-bias rate? If it's >20%, your judge is unreliable
for pairwise on these questions — consider strengthening the pairwise
prompt or using a different judge. If <10%, you have a usable signal._

> _<paragraph — 2-3 sentences>_

---

## Decision

*One paragraph. Will you ship v2, keep v1, or run a third iteration?*

> _e.g. "Shipping v2. Won 13/20 (65%); 2 of the 7 v1-wins were on edge cases
> where v2's citation requirement caused it to add a fake citation —
> a regression I want to fix before round 2. Will iterate on v2 to
> handle the 'no citation available' case explicitly."_

**Your decision:**

> _<your paragraph>_

---

## Sign-off

- [ ] Both prompts run against all 20 golden entries.
- [ ] Per-question results saved to `data/pairwise-001-results.json`.
- [ ] Position-bias rate computed.
- [ ] 2-paragraph reflection (above) written with concrete examples.

**Commit message suggestion:** `Pairwise 001 — v2 prompt wins <N>/20; shipping <v1|v2>`

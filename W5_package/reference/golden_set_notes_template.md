# Golden Set — Notes

**Cohort member:** _<your name>_
**Capstone:** _<one-line description>_
**Date:** _<dd/mm/yyyy>_
**Golden set file:** `data/golden_set.jsonl` (20 entries)

The 20 questions in your golden set become every later week's KPI baseline.
This file documents how you chose them.

---

## Coverage mix

The W5 lesson plan specifies **14 happy-path + 4 harder + 2 edges**. Confirm
yours by running:

```bash
python -c "from src.eval.golden import validate_golden_set; r = validate_golden_set('data/golden_set.jsonl'); print(r['coverage'])"
```

| Bucket | Target | Yours |
|---|---|---|
| Happy-path | 14 | _<fill in>_ |
| Harder / multi-hop | 4 | _<fill in>_ |
| Edge (answer-not-in-docs, refusals) | 2 | _<fill in>_ |

---

## Sourcing

*Where did each bucket of questions come from? Be honest. Real users beats
made-up.*

### Happy-path (14)

- _e.g. 8 from real Slack #help-hr questions in the past 90 days (anonymised)_
- _e.g. 4 from the HR helpdesk's top-FAQ list_
- _e.g. 2 written by me, based on questions I've asked HR myself_

### Harder (4)

- _e.g. 2 from real questions that ended up needing two policy sections to answer_
- _e.g. 2 I constructed by combining two existing policies in plausible ways_

### Edge (2)

- _e.g. 1 from a real Slack question that turned out to be outside policy scope_
- _e.g. 1 constructed — adjacent to a real policy but clearly out of scope_

---

## Hard questions to write — what was hard

*Reflective paragraph. Where did you struggle? Which bucket was hardest?*

> _Most learners say the **edge** cases are hardest — it's hard to construct
> a question that's clearly out of scope without making it feel
> artificial. The trick is to pick a question that sounds reasonable on
> first read but actually doesn't have an answer in your docs._

**Your reflection:**

> _<your paragraph>_

---

## Validation

- [ ] `validate_golden_set('data/golden_set.jsonl')` passes (no duplicate ids, all match `g\d{3}`).
- [ ] Coverage is 14/4/2 (or close — 13/5/2 or 14/3/3 is fine).
- [ ] Each entry has a populated `notes` field starting with the bucket name (`happy`, `harder`, or `edge`).
- [ ] At least 12 of the 20 entries are from real user sources (not made up by you).

**Commit message suggestion:** `M1 prep — golden_set.jsonl with 20 entries + coverage notes`

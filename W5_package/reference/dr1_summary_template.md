# DR #1 — 1-pager

**Learner:** _<your name>_
**Capstone:** _<one-line description>_
**DR #1 slot:** _<date + time>_
**Peer reviewers:** _<peer 1>_, _<peer 2>_
**Repo:** _<URL>_

Share this 1-pager with your two peer reviewers and the instructor at least
**48 hours before your DR #1 slot.** The reviewers will read this, the ADR,
and the eval-run-001 — and come to your slot with questions.

Aim for **one page printed** — about 400-500 words. Resist the temptation to
write more.

---

## What you built (3-4 sentences)

> _What is the capstone? Who is it for? What's the one-sentence story of how
> it produces value? End with the current state — "By M1 I have <X, Y, Z>."_

_<your paragraph>_

---

## What you measured (2-3 sentences + the numbers)

> _What's your golden set size? Your judge model? Your baseline numbers? Be
> specific._

_<your paragraph>_

```
Eval baseline (eval-run-001):
  n entries scored   : 20
  avg accuracy       : _<X.XX>_  /  4
  avg groundedness   : _<X.XX>_  /  4
  avg format         : _<X.XX>_  /  4
  candidate model    : gpt-4o-mini
  judge model        : gpt-4o
  cost per answer    : ~$_<X.XXXX>_  (avg, gpt-4o-mini)
```

---

## Top 3 things you want to discuss

> _Three specific questions or concerns you want the peer reviewers' help
> on. Resist generic "any feedback welcome" — peers help most when you point
> them at a specific question._

1. _<e.g. "My judge gives 4/4 to 14 of 20 answers — is this a too-easy golden set or a too-lenient rubric? I genuinely can't tell.">_
2. _<e.g. "My cost budget says $0.002/answer, but I don't know whether to tighten it before W6 retrieval lands and likely doubles the per-call cost.">_
3. _<e.g. "Two of my edge cases (g019, g020) got accuracy=2 because the assistant tried to invent an answer instead of refusing. Should I fix this with prompting (cheap) or wait until I have retrieval (W6+)?">_

---

## What you'll defend if asked

> _Three short bullets — the questions you've prepared answers for. Reviewers
> often go here; have crisp answers ready._

- _**Why `gpt-4o-mini` over `gpt-4o`?**  Answered in the model-comparison note (`docs/lab4-model-comparison.md`): 8 of 10 identical at 16× lower cost. Escape hatch wired in Settings._
- _**Why this specific user (not a broader one)?**  Specific user = specific workflow = measurable success. The HR Director (sponsor) cares about helpdesk ticket volume, not generic "satisfaction."_
- _**Why only 20 golden entries?**  20 is the floor for learning anything (W5 lesson plan). Quality beats quantity at this stage. Plan to grow to 50 by M2 (W12)._

---

## Open questions you're sitting with

> _What you don't yet know. Be honest — DR #1 isn't the moment to project
> false confidence. The reviewers help most when they see where you're
> uncertain._

1. _<e.g. "Whether the golden set will hold up once retrieval changes the candidate-answer distribution in W7-W8.">_
2. _<e.g. "Whether to ship Streamlit forever or move to Chainlit when chat-shape becomes useful (W19+).">_

---

## After DR #1 — what you'll commit live (last 2 minutes of the slot)

> _Leave this blank when you submit the 1-pager. You'll fill it in **at the
> end of the DR #1 slot**, after the instructor's synthesis, as the live
> ADR update._

_<filled in live during the DR slot — one-line ADR change you commit in the room>_

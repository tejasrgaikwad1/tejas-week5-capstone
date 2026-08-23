# DR #1 — Peer Review Form

**Reviewer:** _<your name — you, the peer>_
**Reviewing:** _<learner's name>_
**DR slot date:** _<date>_
**Repo reviewed:** _<learner's repo URL>_

You've been assigned as a peer reviewer for this learner's DR #1. **Read this
form before reading their materials.** Then read:

1. Their DR #1 1-pager (`docs/dr/dr1-summary.md`) — 5 minutes
2. Their ADR (`docs/adr/0001-capstone-framing.md`) — 10 minutes
3. Their eval baseline (`docs/eval-run-001.md`) — 10 minutes
4. Optionally: `curl` their `/ask_batched` once with a question from their golden set — 2 minutes

Come to the DR slot with this form filled in. **You'll have ~2 minutes during
the peer-challenge phase** — that's enough for 2-3 questions, not 10. Pick
the sharpest ones.

**Peers help, don't attack.** Your job is to ask the question the learner
hasn't asked themselves. The questions you ask are the ones they won't get
blindsided by later. Be sharp; be kind.

---

## Part 1 — Clarifying questions (ask before challenging)

> _2-3 questions you genuinely want to understand. These open the conversation
> and often resolve themselves with one sentence from the learner. Ask
> these **first** in the peer-challenge phase._

1. _<e.g. "What was the key change between v1 and v2 of your prompt?">_
2. _<e.g. "How did you choose your 20 golden entries — real users or
   constructed?">_
3. _<e.g. "What's your judge model? gpt-4o or mini?">_

---

## Part 2 — Hard questions (where you'd push)

> _2-3 questions that probe a decision, an assumption, or a missing piece.
> These are the ones that earn the design review its name. Hard but
> respectful — you're not attacking the work; you're stress-testing it._

> **Good shape:** "I noticed _<specific observation from the materials>_ —
> what's the reasoning behind that?" or "How would your decision change
> if _<scenario>_?"

> **Bad shape:** "Why didn't you use _<thing I prefer>_?" (an attack masking
> as a question). "Have you considered everything?" (vague, useless).

1. _<e.g. "Your eval-run-001 shows avg accuracy of 3.4 — but two of your edge
   cases scored accuracy=2 because the assistant invented an answer. Are
   you treating that as a prompting fix or waiting for W6 retrieval?
   The reasoning matters because it affects your DR #2 trajectory.">_
2. _<your hard question>_
3. _<your hard question>_

---

## Part 3 — Rubric self-score (your read of their work)

> _Score the learner on each dimension based on the materials you reviewed.
> Use the canonical rubric (`docs/design-review-rubric.md`). Your scores
> stay private to you and the instructor — they're not shown to the
> learner during the slot. They feed the trajectory tracking._

| Dimension | Your score | One-line reason |
|---|---|---|
| Problem framing | _1-4_ | _<why this score>_ |
| Trade-off articulation | _1-4_ | _<why>_ |
| KPI reporting | _1-4_ | _<why>_ |
| Failure handling | _1-4_ | _<why>_ |
| ADR quality | _1-4_ | _<why>_ |

> *Level 3 is genuinely strong work for a DR #1. Don't push everyone to 2 to
> "be tough" — the rubric is for trajectory, not gatekeeping. Be honest.*

---

## Part 4 — One thing the learner is doing better than you expected

> _One sentence. Something genuinely strong about their work that's worth
> calling out. The peer-challenge phase often leans negative — adding one
> positive is what keeps the cohort culture healthy._

> _<your one sentence>_

---

## Part 5 — One thing for the learner to focus on between now and DR #2

> _One sentence. The single most important thing you'd suggest they sharpen
> between DR #1 and DR #2 (W12, after Phase 2)._

> _<your one sentence>_

---

## Submitting this form

- **Before the slot:** keep this form in your own notes; don't share it with the learner.
- **During the slot:** ask 2-3 questions from Parts 1 and 2. Stay in your 2-minute slot.
- **After the slot:** hand this completed form to the instructor (or drop in the shared DR folder).

The trajectory tracking across the 7 DRs is what your peer reviews feed.

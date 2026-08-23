# DR #1 — Facilitator Script (instructor only)

**Do not share with learners.** This is your private runbook for each
15-minute DR #1 slot.

---

## Before the slot (15 min)

- [ ] Confirm the learner's repo is current and reachable.
- [ ] Read their 1-pager + ADR + eval-run-001 in order. ~10 minutes.
- [ ] Note 1-2 questions you'd ask if the peers don't get there.
- [ ] Open this script in a side tab — you'll use the timer + rubric grid below.
- [ ] Verify the two assigned peers are present and have their forms ready.

---

## The slot (15 min — strict timing)

### 0:00 — 5:00 · Present
**Learner speaks.** Their 1-pager + a 60-second live demo (`curl /ask_batched`).

**You do:**
- Watch the clock. Most learners over-run; cut them off at 4:30 if needed (*"I'm going to pause you here so we can hit the peer-challenge phase"*).
- Note one strength + one gap. You'll use these in the synthesis.

**Cohort-watchable signal:** is the demo live (good) or a screenshot (bad)?

### 5:00 — 10:00 · Peer challenge
**Two assigned peers ask questions.** Roughly 2 minutes each.

**You do:**
- Stay quiet unless: (a) a peer asks an attack-shaped question (redirect to a question shape), (b) the room derails into a tangent, (c) you're under 1 minute left and only one peer has spoken.
- Note: which questions does the learner answer crisply? Where do they hedge?
- If both peers' questions resolve in <3 minutes, ask one of your own from your pre-read notes.

**Cohort-watchable signal:** does the learner welcome challenge or defend hard? The welcome-pattern is the Level 4 behaviour from the rubric's defensibility row.

### 10:00 — 13:00 · Synthesis (you speak)
**You give 3 minutes of synthesis.** Stick to the structure:

- **Two things that worked:** ~30 seconds each. Name specifics from their materials. *"Your stakeholder map is unusually specific — naming the mid-level engineering managers vs 'employees' is exactly the Level 3 framing."*
- **Two things to sharpen by DR #2 (W12):** ~30 seconds each. Be concrete. *"Your eval baseline is solid but your golden set leans easy — by DR #2 I'd want to see 4 of your 20 entries on real edge cases, not 2."*
- **Reference the rubric explicitly.** *"By the rubric, you're at Level 3 on framing and ADR quality, Level 2-3 on KPIs (you don't have all 8 yet — that's W6 work). That's a strong DR #1."*

**Don't:**
- Teach. Resist the urge to explain a concept. They'll work it out in the next phase or in the lab.
- Run over 3 minutes. The next phase needs the time.

### 13:00 — 15:00 · ADR update committed live
**Learner commits one change.** They open their ADR in their editor, type one sentence, save, `git commit`, `git push`. You watch.

**You do:**
- Confirm the commit exists. The point is the *habit*, not the size of the change.
- The commit can be as small as: *"DR #1 feedback: tighten the cost budget defence — measure after W7 retrieval lands."* That counts.

---

## Rubric scoring (filled in during the slot — for your records)

Score 1-4 on each dimension. These scores are confidential — they feed the
trajectory tracking across DR #1 → DR #7.

| Dimension | Score (1-4) | Quick note |
|---|---|---|
| Problem framing | _ | _ |
| Trade-off articulation | _ | _ |
| KPI reporting | _ | _ |
| Failure handling | _ | _ |
| ADR quality | _ | _ |
| **Average** | **_** | — |

> Realistic DR #1 average: 2.5-3.0. Anything above 3.0 is strong; anything
> below 2.0 means schedule a 1:1 with the learner before W6 — they're at risk
> in Phase 2.

---

## Common challenges to watch for

### The learner has nothing to defend

Symptoms: 1-pager is short or vague; ADR is mostly the template; eval-run-001 missing or has 5 entries.

**Action:** complete the slot kindly (don't punish in front of peers). Then schedule a 1:1 within 48 hours. The cohort tracker should flag this learner as at-risk for Phase 2.

### The learner is anxious and over-presents

Symptoms: 5-minute presentation goes to 7. Detail overload. Peers can't get questions in.

**Action:** cut them off at 5:00 sharp the next time. After the slot, send a kind Slack DM — *"DR #2 will land easier if you trust the 1-pager to carry 80% of the framing. The 5 minutes is for the 20% the page can't show."*

### The peers attack instead of challenge

Symptoms: a peer's "question" is actually a critique with a question mark at the end.

**Action:** redirect in real-time. *"Let's reshape that — what question are you asking?"* Move on; address with the peer later in Slack DM if it's a pattern.

### The learner refuses challenge

Symptoms: every peer question gets a defensive answer ("I considered that and decided not to") with no engagement.

**Action:** note for the rubric (Defensibility = 1-2). Synthesis section: *"One pattern I want to flag — every challenge today got a defensive answer. Welcome the challenge by DR #2; the rubric's top level rewards welcoming questions, not fending them off."*

### The cohort is at the slot but disengaged

Symptoms: peers ask perfunctory questions; the learner gets light scrutiny.

**Action:** you ask the sharp questions yourself. Don't let the slot become a rubber-stamp.

---

## After the slot (10 min — before the next learner)

- [ ] Save your rubric scores to the cohort tracker.
- [ ] Note any 1:1 follow-ups required (at-risk learners, sharp questions to revisit).
- [ ] Confirm the learner's ADR commit landed.
- [ ] Drop a brief Slack message to the learner thanking them for the defence (~1 line).

---

## After the whole DR #1 round (end of day)

- [ ] Update the cohort tracker with all rubric scores.
- [ ] Note 2-3 trends across the cohort (e.g. "5 learners had golden sets that leaned easy — flag for W6 retrieval planning").
- [ ] Identify the 2-3 strongest learners on golden-set quality — useful for peer-review pairings in W12 (DR #2).
- [ ] Schedule any 1:1s required for at-risk learners before W6 Saturday.

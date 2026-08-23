# Design Review Rubric

**Reference:** extracted from the canonical workbook (`AI-RAG_Curriculum_W1_to_W30_COMPLETE.xlsx` → "Design Review Rubric" sheet).

This is the rubric instructors use to score every design review across the 30-week programme. There are **7 design reviews**: DR #1 (W5), DR #2 (W12), DR #3 (W18), DR #4 (W22), DR #5 (W24), DR #6 (W27), DR #7 (W30).

Each design review scores **5 dimensions on a 1–4 scale.** Your trajectory across the seven DRs is what matters, not any single score.

---

## The five dimensions

| Dimension | 1 — Weak | 2 | 3 | 4 — Strong |
|---|---|---|---|---|
| **Problem framing** | Unclear what problem is solved | Problem stated but no context | Problem + context + constraints | Problem + context + constraints + why this approach wins |
| **Trade-off articulation** | No trade-offs acknowledged | Trade-offs mentioned, not justified | Trade-offs weighed with evidence | Trade-offs weighed with KPI data + alternatives considered |
| **KPI reporting** | KPIs missing or wrong | Some KPIs reported | All 8 KPIs reported | All 8 KPIs reported with trend vs last review |
| **Failure handling** | No failure modes considered | Obvious failures handled | Multiple failure modes + defenses | Failure-Oriented Design framework applied |
| **ADR quality** | Missing or stale | Exists, low detail | Detailed and current | Living artifact with evolution visible |

---

## Passing bars

| Checkpoint | Requirement |
|---|---|
| **By DR #3 (Week 18)** | Average score ≥ 2.5 |
| **By DR #5 (Week 24)** | Average score ≥ 3.0 |
| **By DR #7 (Week 30)** | Average score ≥ 3.5 |

> **DR #1 framing:** there is no passing bar at DR #1. Level 2-3 across the dimensions is a strong first review. Level 4 is for DR #5 onwards. Don't punish yourself for not hitting Level 4 on Friday.

---

## Review structure (15 minutes per learner)

| Time | Activity |
|---|---|
| 0:00 – 5:00 | Learner presents architecture, trade-offs, KPIs |
| 5:00 – 10:00 | Two assigned peer reviewers challenge decisions |
| 10:00 – 13:00 | Instructor synthesis: strengths, weaknesses, changes |
| 13:00 – 15:00 | ADR update committed to learner's repo (live) |

---

## What "Level 3" looks like — examples for DR #1

Use these as anchors when self-assessing.

### Problem framing — Level 3

> "The capstone is an Enterprise Knowledge Assistant for mid-level engineering
> managers running 1:1s with reports. The problem is that ~40% of 1:1s have a
> policy question; today the manager either guesses, Slacks HR (1.5-day
> turnaround), or kills momentum reading the policy portal. Constraint: HR-PII
> not in the corpus; only public-to-internal policies."

> *Why this is Level 3:* problem named, user is specific, constraint stated.
> What it's missing for Level 4: "why this approach wins" — a sentence on why
> an LLM with RAG beats a search interface or a chatbot built on rules.

### Trade-off articulation — Level 3

> "Chose `gpt-4o-mini` over `gpt-4o` because the Lab 4 comparison showed
> identical answers on 8 of 10 questions at ~16× lower cost. The escape hatch
> is wired — `Settings.model = 'gpt-4o'` is a one-line change."

> *Why this is Level 3:* trade-off named, evidence provided.
> What it's missing for Level 4: KPI data showing the choice held under the
> eval baseline (the W5 numbers will give you this for DR #2).

### ADR quality — Level 3

> "ADR 0001 is current and at v1 (Locked). It captures the use case, the
> architecture, the model choice, cost budget, KPIs, and the W4
> schema-versioning rule. The change log shows three updates over W1-W5."

> *Why this is Level 3:* current, detailed, has change log.
> What it's missing for Level 4: visible evolution — by DR #3 the change log
> should show 6-8 entries with real iteration, not just initial setup.

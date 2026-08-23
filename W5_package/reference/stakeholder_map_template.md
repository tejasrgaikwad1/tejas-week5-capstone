# Stakeholder Map — Capstone

**Cohort member:** _<your name>_
**Capstone:** _<one-line description, e.g. "HR-policy Q&A assistant for internal employees">_
**Date:** _<dd/mm/yyyy>_

This worksheet LOCKS your use case for M1. Fill the five prompts below. Be
specific — *"employees"* is not a primary user; *"engineering managers who
need to answer HR questions during 1:1s"* is.

After committing this file, also commit your `docs/adr/0001-capstone-framing.md`
with the same use case stated at the top.

---

## 1. Primary user — who exactly?

*Who is the person whose problem you're solving? Name a role, a team, a
context where they have the problem. One paragraph.*

> _Example: "Mid-level engineering managers (5-12 reports each). They run
> weekly 1:1s where reports ask about company policy — leave, expenses,
> remote work. Today they Slack HR for every question; the average
> turnaround is 1.5 working days, which kills 1:1 momentum."_

**Your answer:**

> _<your paragraph>_

---

## 2. Secondary stakeholders — who else has skin in this?

*List 2-4 secondary stakeholders. For each: their role + what they care about.
Common ones: sponsors / budget holders, ops or platform team, security or
compliance, the team whose work the assistant replaces or augments.*

| Stakeholder | Role | What they care about |
|---|---|---|
| _e.g. HR Director_ | _sponsor / budget_ | _reduced load on the HR helpdesk; no policy leakage; auditability_ |
| _e.g. IT Security_ | _gatekeeper_ | _PII not stored / not sent to third-party LLMs without DPA in place_ |
| _e.g. HR team_ | _whose-work-augmented_ | _they're not being replaced; the assistant deflects easy questions so they can focus on edge cases_ |
| _e.g. Engineering managers_ | _primary users_ | _fast, accurate answers in 1:1 context; trust that escalation works when needed_ |

---

## 3. Before-AI workflow — how is this solved today?

*Describe the current workflow in concrete steps. What does the user do today
when they have this problem? Where does the time go? What's the failure mode?*

> _Example: "Manager runs 1:1 → report asks 'what's the parental-leave
> allowance?' → manager either (a) guesses, (b) Slacks HR (1.5-day
> turnaround), or (c) opens the HR portal and reads through PDF sections
> for ~5 minutes. About 40% of 1:1s have at least one such question."_

**Your answer:**

> _<your paragraph>_

---

## 4. Desired after-state — what changes?

*With your assistant working, what does the workflow look like? Where is the
time saved? What does the user say out loud after using it?*

> _Example: "Manager types the question in a Slack-integrated assistant in
> the middle of the 1:1; gets an accurate answer in <5 seconds with a
> citation to the source policy section. 1:1 stays on topic. Report walks
> out with a clear answer instead of a 'I'll get back to you'."_

**Your answer:**

> _<your paragraph>_

---

## 5. Top 3 sponsor metrics — what does the sponsor measure?

*Three measurable things your sponsor (HR Director, VP Engineering,
whichever) would track to decide whether this is working. Each should be
specific enough that you could compute it next month.*

> _Resist vague metrics like "user satisfaction" without a measurement.
> Better: "median time-to-answer for in-1:1 policy questions, measured via
> the assistant's logged response time + a quarterly 1-question survey."_

| # | Metric | How it would be measured | Baseline today |
|---|---|---|---|
| 1 | _e.g. Median time-to-answer for policy questions_ | _Assistant's response time + manual sample of 20 1:1s_ | _90 minutes (HR Slack avg)_ |
| 2 | _e.g. HR helpdesk volume on top-10 questions_ | _Helpdesk ticketing system filter by topic_ | _~200 tickets/month_ |
| 3 | _e.g. Accuracy of answers (judged)_ | _LLM-as-judge over 20 golden questions, monthly_ | _N/A — no current measurement_ |

---

## Sign-off

Once this file is committed, you have locked the use case for M1.

- [ ] I have a specific primary user named (not a generic role).
- [ ] I have 2-4 secondary stakeholders listed.
- [ ] I have a concrete before-AI workflow.
- [ ] I have a concrete after-state.
- [ ] I have 3 measurable sponsor metrics.

**Commit message suggestion:** `M1 prep — stakeholder map locked for <one-line capstone>`

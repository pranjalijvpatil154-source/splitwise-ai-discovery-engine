# Problem Statement — APM one-pager

**Product:** Splitwise · **Metric:** % of shared expenses fully settled within 7 days of being added
**Status:** final with the evidence available (2026-12-29): survey n = 17 + 2 interviews. Descriptive only — **nothing statistically validated**.
**Full definition with all labels:** [`PROBLEM_DEFINITION.md`](PROBLEM_DEFINITION.md) §1 · **Simple walkthrough:** [`PLAIN_LANGUAGE_FLOW.md`](PLAIN_LANGUAGE_FLOW.md) §3

---

## 1. The problem in three lines

1. **Goal:** Splitwise wants more shared expenses fully settled within 7 days of being added.
2. **Reality:** users can see who owes what and can pay easily (UPI), yet expenses stay open past 7 days. The gap sits between **added** and **settled**.
3. **Problem:** at the moment an expense is added, the obligation is often not **clear, fair and time-bound** — no settle-by date is agreed, knowing what is owed does not lead to same-day action, and asking for money feels awkward — so the only thing left to close it is a personally costly ask.

**How might we** make each shared expense clear, fair and time-bound **at the moment it is added**, so the group settles it within 7 days — **without reminders, rewards or payment changes**?

**One-line statement:** *A shared expense stays open past 7 days when the record is unclear, no date to settle is agreed, and asking feels awkward — so we make the obligation clear and time-bound at the moment it is added.*

---

## 2. Definition (who · when · what · why · fix · measure)

| Part | Definition | Evidence and strength |
|---|---|---|
| **Who (primary)** | The recurring payer/tracker in **friends meals/outings** and **flatmate/hostel** groups — the person who usually pays first and logs who owes what. | Survey: 14/16 had paid first or "both"; 2/16 purely owed money [weak signal, n = 17] · public evidence: recurring payers are the likely adopters [hypothesis] |
| **Who (secondary)** | **Trips** — defined end point, larger balances, logging backlog. Kept in scope: largest group type in our survey (7/17). | Survey 7/17 · public evidence |
| **Must also work for** | The **late payer / quiet member**. If the card feels like pressure to them, it fails the group. | **Not tested** — no late payer interviewed; only 2/16 survey respondents owed money |
| **Not for** | Couples (debt framing rejected); chronic free-riders; groups whose deliberate norm is month-end clearing are valid users and must not be judged as failing. | Public evidence [hypothesis] |
| **When** | At the moment the expense is **written down / added** — deciding who owes what, for what, and by when. | Metric clock starts at "added" (Part 2) |
| **What goes wrong 1 — no clear date** | The group often has no agreed date to settle; the balance just drifts. | Survey: **11/17 (64.7%)** had no clear date/time ("later" 4, nothing said 7); 6/17 agreed one. Link to late payment **not tested** |
| **What goes wrong 2 — knowing ≠ acting** | Even when people know what is owed, they do not pay or ask the same day. | Survey: **12/17 (70.6%)** did not pay or ask same day (planned later 5, waited for the other person 3, waited to adjust 2, forgot 1, paid 1–2 days & waited 1) |
| **What goes wrong 3 — awkward ask** | Asking a friend for money feels awkward, so often nobody asks. | **Anecdotal:** 2 of 8 usable survey comments + 1 weak interview (P2, interviewer paraphrase, not a verbatim quote) |
| **What goes wrong 4 — unclear record** | The note or record is often messy: who is included, what is shared, what is personal. | **Hypothesis only** — public complaints; not asked in our survey or 2 interviews |
| **Root cause (hypothesis)** | Even when the balance is visible and paying is easy, an expense stays open past 7 days when the obligation is not clear, fair and time-bound at the moment it is recorded — so the group has no shared rule to close it, and the only remaining mechanism is a personally costly ask that payers avoid. | Consistent with public evidence + partially supported by survey + 2 weak interviews; **not proven** |
| **Why it matters — user** | Less awkward chasing; a number people trust; a fair expectation based on the group's own habit; protects the friendship (avoids avoidance and write-offs). | Public evidence + survey comments / interview [anecdotal] |
| **Why it matters — Splitwise** | Moves the stated business metric directly. Settlement is all-or-nothing: the slowest participant decides whether the expense counts — so leaving this gap open keeps the % low even when balances are visible and payments are easy. | Part 2 metric breakdown [logic]; survey baseline proxy 11/17 (64.7%) within 7 days |
| **Fix (hypothesis)** | **ClearBy clarity card** at the moment of adding: plain restatement · who owes what in exact paise · open questions with options · stated assumptions · a **clear-by date taken from the group's own habit** · neutral copyable summary. No reminders, no rewards, no payments. | **Untested** — prototype live; 3-user test not run |
| **How we measure success** | Primary: **% of shared expenses fully settled within 7 days of being added**. Leading: clarity, first-time acceptance, clearing-point coverage, ask rate & comfort, closure recording. Guardrails: comfort, privacy, no reminders/money/incentives, balance correctness; quality: Q-1…Q-8. | [`SUCCESS_METRICS.md`](SUCCESS_METRICS.md) |

---

## 3. What is evidence, what is still a guess

| Claim | Label |
|---|---|
| No clear agreed date (11/17), knowing ≠ acting (12/17), self-reported 7-day settlement 11/17 (proxy), paid first/both 14/16, group types trip 7 / flat 4 / food 4 / family 1 / other 1 | Survey, n = 17, convenience, self-reported, aggregates only — **descriptive, not validated** |
| Paid outside the app, then checked Google Pay history + date to confirm (P1) | **1 direct interview account** (P1 of 2) |
| "Adjust next time in Splitwise" workaround | **Weak** — 1 interview (P2) + 2/17 survey |
| Awkward ask / follow-up burden | **Anecdotal** — 2 of 8 usable survey comments + 1 weak interview |
| Two comments say an app made settling quick | Anecdotal, **positive** — suggestive only |
| Record ambiguity (who is in, what is shared), trust in the balance | **Guess** — public complaints only, not asked in survey or interviews |
| Late payers accept the card; the card increases clarity or speeds settlement | **Untested** — card never shown |
| Link between "no clear date" and late payment | **Not tested** — aggregates only, no crosstabs |

**Survey limits:** n = 17 convenience sample; 2 screener fails ("No" in Q1) cannot be removed (screener-pass range 9–11/15 = 60.0–73.3% within 7 days); Q9 is a proxy not anchored at "added"; one question on role was skipped by 1 (n = 16); open text skipped by 5 (12 replies, 8 usable). **Interview limits:** 2 unique respondents of 5–6 planned (third transcript was a duplicate; no more people available); leading questions in places; no timeline/role/group-type data; no late payer; card idea never shown. Brief allows "a survey **and/or** 5–6 interviews" — the survey is the primary instrument.

---

## 4. Scope boundaries

- **Not** about unwillingness: late payment is often timing or cash flow; a deliberate month-end norm is not a failure.
- **Not** reminders, nudges or messages to people who owe (brief ban).
- **Not** rewards, rankings, scores or gamification (brief ban; interviewee suggestion excluded).
- **Not** payments, UPI or settlement-speed changes (brief ban; outside product reach).
- **Not** a full Splitwise replacement or couples' money redesign.
- **Not** a proven cause or a proven fix — the root cause is a hypothesis and ClearBy's effect is untested.

---

## 5. What would prove this statement wrong

- Most respondents say the share is never ambiguous and the rules are clear.
- Asking for money is not awkward for most people — and most delays are deliberate monthly batching.
- A clear-by card adds no clarity over the plain net balance, or late payers find it intrusive.
- Liquidity or payment friction explains almost all delay. *(With n = 17 and 2 interviews these cannot be ruled out.)*

---

## 6. Sources

[`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md) (survey, n = 17, updated from 13 on 2026-12-29) · [`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md) (2 unique, P1–P2) · [`BUSINESS_METRIC_DECOMPOSITION.md`](BUSINESS_METRIC_DECOMPOSITION.md) · [`PROBLEM_DEFINITION.md`](PROBLEM_DEFINITION.md) §§1–7 · [`SUCCESS_METRICS.md`](SUCCESS_METRICS.md)

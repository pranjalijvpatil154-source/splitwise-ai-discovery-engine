# Part 4 — Problem Definition

**Status:** **final with the evidence available on 2026-12-29; survey updated from 13 to 17 responses on 2026-12-29.** Primary research for Part 3 closed with what could be collected: **a survey of 17 responses** ([`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md); earlier reviewed at 13 responses, now updated to 17 — same survey, 4 more responses, treated as an updated export) and **2 unique interview transcripts** ([`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md)) — of 5–6 interviews planned; no more people were available. The brief asks for "a survey **and/or** 5 to 6 user interviews", so the survey is the primary instrument and the 2 interviews supplement it. **The evidence base is still small and descriptive (convenience sample of 17; 2 interviews with leading questions in places).** The root cause below stays a **hypothesis consistent with the evidence** — not a proven cause. Nothing here may be presented as statistically validated in the deck; §7 gives the exact label for every claim. The direction of every claim is unchanged from the 13-response snapshot.
**Built from:** [`BUSINESS_METRIC_DECOMPOSITION.md`](BUSINESS_METRIC_DECOMPOSITION.md) (Part 2), [`RESEARCH_FINDINGS_INITIAL.md`](RESEARCH_FINDINGS_INITIAL.md) (KF1–KF8, §4.9, H1–H12), [`SAMPLE_REPORT.md`](SAMPLE_REPORT.md) §7, survey + interviews.
**Labels:** **[E]** direct evidence (`RE-…`/`RS…`), **[I]** AI interpretation, **[SR]** self-reported survey (descriptive, n = 17), **[IV]** interview (2 respondents), **[H]** hypothesis.
**Shorter forms of this document:** [`PART_4_ANSWER.md`](PART_4_ANSWER.md) — the brief's Part 4 questions answered in order (includes the engine-vs-primary-research validation table) · [`PROBLEM_STATEMENT.md`](PROBLEM_STATEMENT.md) — APM one-pager.

---

## 1. The problem in one paragraph (final, with evidence labels)

> Splitwise users in India can see who owes what and can pay easily — yet shared expenses stay open past seven days. The evidence points to a post-recording gap: the record is often ambiguous (who is included, what is shared, which rule applies) **[H — public evidence only]**, the group's clearing point is unstated or falls beyond seven days **[SR: 11/17 had no clear agreed date/time — descriptive]**, and the only thing left to close an open balance is a personally costly ask that payers avoid **[SR: 2 of 8 usable open-text comments; IV: 1 weak account]**. **What primary research added:** knowing what is owed does not mean acting on it (12/17 did not pay or ask the same day **[SR]**); at least one person has paid by UPI/cash outside the app and then checked Google Pay history and the date to confirm it was settled **[IV, 1 direct account]**; and "I'll add it next time in Splitwise" is a workaround that replaces a direct payment **[IV weak + SR: 2/17 waited to adjust]**. Two self-selected survey comments also say an app made settlement quick (Google Pay split; Splitwise) **[SR, qualitative — suggestive only]**.
>
> **Who we solve for:** the recurring payer/tracker in friends-meal, flatmate and trip groups (must also work for the late payer). **When:** at the moment an expense is recorded. **The move:** turn a messy note into a clear, fair, auditable obligation with an explicit clearing date from the group's own habit and flagged open questions — without reminders, rewards or payments.
>
> **In one line:** *A shared expense stays open past 7 days when the record is unclear, no date to settle is agreed, and asking feels awkward — so we make the obligation clear and time-bound at the moment it is added.*
>
> **Confidence:** the root cause is a **hypothesis** supported by public evidence and **partially** by a 17-person survey and 2 interviews. It is **not proven**; the clarity card's effect is **untested** (3-user test not yet run).

---

## 2. Target user segment (final, with evidence status)

| Element | Choice | Evidence / hypothesis | Status |
|---|---|---|---|
| **Primary role** | The **recurring payer / tracker** in a group — the person who fronts money and/or logs it (Splitwise's active user) | H7: recurring payers are the most willing adopters; chasing/logging evidence is largely from this role [E: RE-429c2385, RS070; RE-71f9d7eb, RS041]. **Survey: 14/16 had paid first (4) or "both" (10); only 2 owed money (n = 16, one skipped).** Interviews: payers/participants, no late-payer voice | **[E/I + SR]** — reasonable target; **late payer not tested** |
| **Groups (primary)** | **Friends / meals / outings** and **flatmates / hostel** — recurring, ongoing groups | KF4: small, frequent, face-to-face expenses are the awkward core; flatmates carry the richest recurring-living evidence (§4.8). **Survey coverage:** Trip 7, Flat rent/bill 4, Food/outing 4, Family 1, Other 1 (unclear text); 14/17 were groups of 3+; interviews: friends/family (P2), duties not recorded (P1) | **[E/I + SR]** |
| **Groups (secondary)** | **Trips** — defined end-point, larger balances, logging backlog | KF4: trips settle better when logged on time; backlog at trip end [E: RE-73c140e3, RS055]. Trips are the **largest single group type in our survey (7/17, 41.2%)** — keep trips in scope | **[E/I + SR]** |
| **Excluded / not target** | **Couples** (debt framing rejected, KF5); **chronic free-riders** (constraints forbid the levers that would move them, H12); **groups whose deliberate norm is month-end clearing** are in scope as users but must not be judged as failing | KF5 [E: RE-a38796d2, RS062; RE-be903164, RS053]; KF2 | **[E/H]** |
| **Must also work for** | The **late payer / quiet member** — if late payers find it useless or intrusive the product fails the group | H7 | **[H]** — **not tested:** only 2/16 survey respondents were purely "owed money" (1 open-text entry says they paid someone back quickly), no late payer interviewed; check in the 3-user test |
| **Geography / context** | India, urban, English/Hinglish; public corpus is tech-skewed and urban; non-metro voice not verified in our sample | §9 findings; KF8; survey did not ask city | **[E/I]** — non-metro coverage **unknown** |
| **Age / income** | **Unknown** — public evidence gives no reliable basis; do not invent a persona age/income in the deck | KF8; survey did not ask | Unknown |

---

## 3. Scenario in the group-expense journey

**The moment we are solving for:** the expense has just been added (or is about to be added from a messy record), and the group is deciding *who owes what, for what, and by when* — the stretch between **"added"** and the group's **clearing point**.

Why there **[I]**:
- The app's job so far stops at keeping count — "the app has done its job of keeping count" (brief). What happens between added and settled is where the 7-day metric is decided **[E/I: KF1]**.
- The record is often created late and in an ambiguous form: trip logs added two days after return [E: RE-73c140e3, RS055], "too lazy to actually calculate and add" [E: RE-7511f73f, RS050], personal items and subgroups in trips [E: RE-88ef63d9, RS011; RE-436321c6, RS069], "settle up" not understood [E: RE-a6814c1c, RS006].
- People check and doubt the numbers [E: RE-87b8207a, RS072; RE-37df56b6, RS006]; unclear rules and unstated norms push the close past a week [H; H3, H11].

---

## 4. Product outcome we intend to influence (from Part 2)

Move the gates the product can actually touch:

| Gate | Product outcome | From Part 2 |
|---|---|---|
| G1 Logged clearly | **Clear first draft** — who paid, for whom, split rule, personal items excluded, ambiguity flagged | High influence |
| G2 Seen & accepted | **Trusted share** — plain restatement, auditable trail, no shame language | High influence |
| G3 Triggered | **Visible clearing expectation** — group states its clearing point; if none, can pick one inside 7 days | Partial influence |
| G4 Acted on (clarity half) | **Lower social cost of the ask** — neutral record, explicit shared rule; never a reminder or message | Partial influence |
| G6 Recorded as closed | **Recorded closure** — settlement status visible and persistent | Medium/high influence |

**Business metric:** `% of shared expenses fully settled within 7 days of being added` (definition and edge cases in Part 2 §1).

---

## 5. Root cause (hypothesis consistent with the evidence)

**Root cause (hypothesis):** *Even when everyone can see the balance and paying is easy, an expense stays open past seven days when the obligation is not clear, fair and time-bound at the moment it is recorded — so the group has no shared rule to close it, and the only remaining mechanism is a personally costly chase that payers avoid.*

Three failures make it up, with the evidence strength each actually has:

1. **Ambiguity of the obligation (G1–G2) — [H] public evidence only; not tested in primary research.** Who is in, what is shared, and which rule applies is often unclear or disputed — common vs personal, fixed vs usage, guests, leavers, part payments, personal items in trip notes [E: RE-9bda74f4, RS072; RE-702dbb3a, RS067; RE-436321c6, RS069; RE-88ef63d9, RS011]. People keep parallel proof to check the number: pen + bill initials [E: RE-87b8207a, RS072], bills attached [E: RE-0c42687b, RS069]; simplified debt is doubted [E: RE-37df56b6, RS006]. **Our survey did not ask about this; neither interviewee raised it unprompted → keep as hypothesis.**
2. **No shared trigger within seven days (G3) — [SR] partial descriptive support.** Where a natural closing point exists (trip end, weekly in a house) it settles; elsewhere the group's rhythm may be monthly/salary-day or absent [E: RE-b08c07fc, RS066; RE-71f9d7eb, RS041; RE-850cbdfa, RS072], and the balance drifts until someone acts [E: RE-7511f73f, RS050]. **Our survey: 11/17 (64.7%) had no clear agreed date/time ("later" 4, nothing said 7); only 6/17 (35.3%) agreed a clear date/time — but the link between "no date" and late payment was not tested (aggregates only).**
3. **The ask is the only closing mechanism — and it is socially expensive (G4) — [SR] anecdotal + [IV] weak.** Payers avoid chasing: the bill "just sits on the table", chasing is "which I absolutely hate doing" [E: RE-429c2385, RS070]; asking gets you labelled "miser" [E: RE-69fd8996, RS045], "I dont want to look cheap" [E: RE-9584df9e, RS049]; being asked offends [E: RE-31e84c27, RS041]. **Our survey: 2 of 8 usable open-text comments** (had to follow up; "all are friends and it embrassing to ask your friend about money" [sic]); 1 asks for reminders. **Interviews: 1 of 2 weak** (P2 — interviewer paraphrase "most of the time you don't ping them… it's awkward to ask"; respondent's own words not captured). Automated nudges are ignored [E: RE-9584df9e, RS049] **and are banned by the brief**.

**What primary research added beyond the public evidence:**
- **Knowing what is owed ≠ acting on it (G4):** 12/17 (70.6%) did not pay or ask the same day when they knew what was owed — planned later 5, waited for the other person 3, waited to adjust 2, forgot 1, paid in 1–2 days and waited for the receivable 1 **[SR, descriptive]**.
- **Paid outside the app, then checked it was recorded (G6):** P1 has paid via UPI/cash and forgotten to update the app; "I would check the Google Pay transaction history and the date" **[IV, 1 direct account]**.
- **Adjust next time:** "I'll add it in Splitwise next time and it will settle up" — a workaround that replaces a direct payment **[IV weak + SR: 2/17 waited to adjust]**.
- **App features helped two people (positive signal):** "Quick, Cz Gpay split adjust' accordingly"; "Splitwise app made it quick." **[SR, 2 of 8 usable comments — self-selected, suggestive only]**
- **Payment ease is still a wish for one person:** "I think making payments easier" **[IV, 1 respondent]** — outside the brief (no payment/UPI changes), recorded as nuance.
- **Reminders/notifications:** mixed, but the questions were leading → **not usable as a finding**; and reminders/rewards conflict with the brief.

**What it is not [E/I, KF2]:** delay is not automatically unwillingness. Waiting for salary or next month is a stated, functional timing norm [E: RE-022da486, RS069; RE-850cbdfa, RS072]; a deliberate monthly cycle is not a failure of the group; some people forget or avoid, and a few exploit the gap [E: RE-2003955f, RS070; RE-8c60e707, RS070] — public data cannot tell us the shares, and we must not treat delay as unwillingness. Our survey adds one "temporary fund crunch" comment and one "otherwise I tend to forget quickly"; the interviews add no clear reason.

**Alternative explanations still on the table [H]:** the ask is *not* the problem and people simply prefer monthly batching (H3); liquidity explains most delay (H4); people do not want a neutral record at all (H1 false); ambiguity in the split is not a real pain (H11 false). **With 17 survey responses and 2 interviews these cannot be ruled out — the statement is a hypothesis, not a proven cause.**

---

## 6. Existing user workarounds (evidence)

| Workaround | What people do | Evidence |
|---|---|---|
| **Paper / spreadsheet records** | Pen + bill with initials; Excel/Numbers; custom-built tools | [E: RE-87b8207a, RS072; RE-14ed0501, RS069; RE-df94465c, RS056; RE-9941b0c7, RS056] |
| **Proof attachments** | Retain bills, attach receipts, audit trip expenses, UPI screenshots with remarks | [E: RE-0c42687b, RS069; RE-378a8fce, RS069] |
| **Netting / cycling / turn-taking** | Simplify-debt with quarterly leftovers; most-negative pays next bill; take turns; cycle payments | [E: RE-89c47f9c, RS070; RE-2566f0d2, RS069; RE-1d1d4646, RS066; RE-e553e6f9, RS042] |
| **Pools / kitty / advances** | Cash pool on trips; each sends ₹2,000 to one person; flatmates pool ~₹5k each for rent | [E: RE-97866c35, RS066; RE-bc2bfea2, RS061; RE-9bda74f4, RS072] |
| **Informal chasing** | WhatsApp reminders, group banter, chasing in person | [E: RE-b365db60, RS049; RE-65b34bcb, RS042; RE-850cbdfa, RS072] |
| **Avoidance / write-off** | Stop going out, stop paying first, write off ₹25k, block the person | [E: RE-429c2385, RS070; RE-7ee9491b, RS041; RE-38c352a8, RS059; RE-0139fd63, RS059] |
| **Checking payment history** | After paying by UPI/cash outside the app, check Google Pay transaction history and the date to confirm it went through / was recorded | [IV: P1 direct: "I know I have done it. I would check the Google Pay transaction history and the date."] |
| **Adjust next time / wait** | "I'll add it in Splitwise next time and it will settle up"; wait for the other person; plan it for later; forget | [IV weak: P2; SR: Q8 — waited to adjust 2/17, planned later 5/17, waited for the other person 3/17, forgot 1/17] |

**[I]** None of these workarounds gives the group a *shared, neutral, time-bound* record. Paper/spreadsheets are private; proof attachments are detective work; netting needs trust in the algorithm; chasing is personal; avoidance loses the friendship.

---

## 7. Validation status — primary research (final with available evidence: survey n = 17 + 2 interviews)

**Evidence collection for Part 3 closed on 2026-12-29 with what was available:** a 10-question survey (**17 responses**; earlier reviewed at 13, updated to 17 on 2026-12-29 — treated as the same survey with 4 more responses; convenience; self-reported; aggregates only) and **2 unique interview transcripts (P1, P2)** — of 5–6 interviews planned, because no more people could be recruited. The brief asks for "a survey **and/or** 5 to 6 user interviews"; the survey is the primary instrument and the 2 interviews supplement it. The third transcript received was a duplicate of P1.

**Limits to state in the deck:** convenience sample (n = 17), descriptive only, no crosstabs, Q9 is a proxy not anchored at "added"; **2 screener-fail respondents cannot be removed** from aggregates (screener-pass range **9–11/15 = 60.0–73.3%** within 7 days); interviews were **leading in places**, had no timeline/role/group-type data, **never showed the card idea**, and **no late payer** was interviewed; the "awkward ask" interview evidence is the interviewer's paraphrase, not a verbatim quote. Full survey: [`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md); interviews: [`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md).

**Verdict: nothing is statistically validated.** The statement rests on public evidence + a partially supporting small survey + 2 weak interviews. No evidence contradicts it.

| Root-cause claim | What would **validate** it | What would **challenge** it | Survey (n = 17) | Interviews (2 unique, P1–P2) | Final label |
|---|---|---|---|---|---|
| Ambiguity in the record is common and matters (G1–G2, H11) | Respondents describe unclear participants/split/personal items in their most recent shared expense; had to ask what an item was | Most say the share is never ambiguous; rules are clear; only repayment speed matters | **Not tested** — no question asked | **Not asked / not raised** (not a contradiction) | ⬜ **Untested in primary research** — hypothesis from public evidence only |
| Clearing points are often unstated or beyond 7 days (G3, H3) | Expected clearing point varies (month-end / salary day / end of trip / whenever); many did not clear by it | Fixed 7-day expectation dominates regardless of norm | **Partially supported (descriptive):** 11/17 (64.7%) had no clear agreed date/time ("later" 4, nothing said 7); only 6/17 (35.3%) agreed a clear date/time. Link to lateness **not tested** (aggregates only; norm type not asked) | **Not asked** | 🟨 **Partially supported (descriptive survey only)** |
| The ask is the binding social cost (G4, H10) | The ask is avoided, resented or felt awkward; respondents prefer not to chase; a neutral record feels safer | Respondents find asking fine; they want demand-like messaging or public visibility | **Anecdotal only:** 2 of 8 usable open-text comments — "I had to follow up with a few people and wait for them to transfer the money"; "all are friends and it embrassing to ask your friend about money" [sic]; 1 asks for reminders. No direct question on asking, comfort or avoidance | **Weak support, 1 of 2:** P2 — interviewer's summary "most of the time you don't ping them… it's awkward to ask"; respondent's own words not captured, speaker partly unclear | 🟨 **Anecdotal** — not validated |
| Delay is often timing/liquidity, not unwillingness (KF2, H4) | Slow settlers cite salary/cash-flow timing; they pay when it arrives | Most delays have no timing reason; attributed to forgetting/unwillingness | **Not tested:** one comment "Slower sometimes due to temporary fund crunch with friends"; another "otherwise I tend to forget quickly"; no reason question for slow settlers | **Not tested:** P1 "maybe because of time constraints or other things" (vague); P2 no clear reason; **no evidence of unwillingness** | ⬜ **Untested** — keep as a principle: delay ≠ unwillingness |
| A neutral, auditable, time-bound record increases clarity (H9, H12) | Pre/post clarity rating rises with the card; users accept the share first time | Users only want the net number; breakdown adds noise; card adds no clarity | **Not tested** — no concept probe | **Not tested — card idea not shown** | ⬜ **Untested** — the next test is the 3-user test |
| Late payers would not find the card intrusive (H7) | Late payers rate it neutral/useful | Late payers find it useless or intrusive | **Not tested:** only 2/16 respondents were purely "owed money" (10/16 "both", 4/16 "paid first"; n = 16) | **Not tested:** no late payer interviewed | ⬜ **Untested** — include a late payer in the 3-user test if possible |
| *(new)* Knowing what is owed ≠ acting on it (G4) | People who know the balance still delay acting (plan later, wait, forget, wait to adjust) | Almost everyone pays or asks the same day once they know | **Supported (descriptive):** 12/17 (70.6%) did not pay or ask the same day when they knew what was owed | **Illustrated by P2:** "I'll add it in Splitwise next time and it will settle up" (interviewer restated; respondent agreed — weak) | 🟨 **Partially supported (descriptive survey + 1 weak interview)** |
| *(new)* Paid outside the app but not recorded / unsure it is settled (G6) | Respondents describe paying via UPI/cash and forgetting to update the app, or checking whether it was paid | Respondents say they always record/settle in the app | **Not asked** | **Supported by 1 direct account (P1):** "I know I have done it. I would check the Google Pay transaction history and the date." | 🟨 **Emerging** — 1 direct interview account + public evidence |
| *(new)* App features can make settlement feel quick (positive signal) | Respondents name a specific app or feature that made paying/settling quick | Respondents say apps made no difference | **2 of 8 usable comments:** "Quick, Cz Gpay split adjust' accordingly"; "Splitwise app made it quick." | **Not asked** | 🟨 **Anecdotal, positive** — self-selected, suggestive only |
| *(new)* Reminder / notification tolerance | Respondents say they want reminders (outside the brief) | Respondents find reminders irritating | 1 open-text asks for reminders | **Mixed, but questions were leading** (P1: "it depends on the person… other transactions as well"; P2 agreed they would be irritating after the interviewer proposed it) | ⬜ **Not usable** — do not cite as a finding; outside the brief anyway |

**Survey facts that bear on the statement but do not validate the root cause (all descriptive, n = 17 unless noted):** self-reported 7-day full settlement **11/17 (64.7%)** (proxy: time for everyone to pay; added-date not asked; screener-pass range 9–11/15 = 60.0–73.3% if the 2 screener-fails are excluded); 10/17 tracked in a payment app (Google Pay 8, PhonePe 2) vs 5/17 Splitwise (1 NEFT, 1 none); 14/16 had paid first (4/16) or "both" (10/16), 2/16 "owed money"; group types Trip 7, Flat rent/bill 4, Food/outing 4, Family 1, Other 1 (unclear text); 14/17 were groups of 3+. One interviewee's wish, "making payments easier" (P1), hints that paying is not equally easy for everyone — recorded as nuance, outside the brief (no payment changes). One interviewee suggested a rewards/ranking/"civil score" system (P2) — conflicts with the brief (no incentives/rewards/gamification) and is excluded (§11).

**How the statement will be worded in the deck:** each part carried by the survey gets **"in our survey of 17 respondents…"**; the interview evidence gets **"one of two interviewees…"**; ambiguity gets **"public complaints suggest…"** (hypothesis); and the card's effect is **"to be tested"** (3-user test not yet run). **Where primary research speaks, it overrides this draft.**

---

## 8. Why solving it creates user value

- **Lowers the social cost of the ask** — the record, the rule and the date do the explaining instead of the payer chasing [E/I: KF3; RE-429c2385, RS070; RE-69fd8996, RS045].
- **Makes the number trustworthy** — an auditable restatement and flagged assumptions answer "what is this for / is this right?" before it becomes a dispute [E/I: KF6; RE-37df56b6, RS006].
- **Makes the expectation fair and visible** — respects the group's own norm (same day, week, month-end, trip end) instead of imposing a deadline [E/I: KF2; RE-850cbdfa, RS072].
- **Protects the relationship** — less avoidance (not going out, not paying first, writing off, blocking) [E: RE-429c2385, RS070; RE-7ee9491b, RS041; RE-38c352a8, RS059; RE-0139fd63, RS059].
- **Respects what people asked for and what the brief forbids** — no reminders, no rewards, no payment changes; the user keeps control of what they share [I; Part 2 §3].

---

## 9. Why solving it makes business sense for Splitwise

- **Directly serves the stated goal** — the percentage of shared expenses fully settled within 7 days is the business objective; everything in §4 maps to a gate in that metric [Part 2].
- **Closes the loop the product exists for** — "a group-expense product exists to close the loop between spending together and squaring up" (brief); a record that stalls before settlement leaves the core job half-done.
- **Removes the need for the workaround that damages the product** — the chase happens in WhatsApp or not at all; a payer who dreads the ask ends up avoiding going out with friends [E: RE-429c2385, RS070].
- **Does not ask Splitwise to change payments or send nudges** — it is a clarity layer on the recording-to-clearing hand-off, compatible with the brief's constraints [I].
- **What we cannot claim:** no revenue, retention or market-share uplift is measured in a 3-user test; the business case is the metric logic plus hypothesis (H12).

---

## 10. How the thinking evolved (chain)

| Stage | What we learned | What changed |
|---|---|---|
| **Business metric** | `% of shared expenses fully settled within 7 days of being added`; all-or-nothing per expense; clock starts at added | Defined six gates; weakest-link insight; no public baseline possible |
| **Product outcomes** | Product can move G1, G2, G6 and half of G3/G4; G5 (rails/liquidity) is out of reach; deliberate monthly cycles must not be read as failure | Shortlisted in-scope opportunity cluster: clear + fair + time-bound + auditable + recorded closure |
| **AI discovery** | KF1–KF8: recording ≠ settling; delay ≠ unwillingness; the ask is the binding social cost; meals are the awkward core; trips settle at the endpoint; trust needs audit trail; public data is complaint-skewed | Root-cause hypothesis (§5); opportunity shortlist (Part 2 §6); hypotheses H1–H12 for primary research |
| **Primary research** | **Survey (final, n = 17 convenience; updated 2026-12-29 from 13 responses):** self-reported 7-day settlement 11/17 (64.7%); no clear agreed payment date 11/17 (64.7%); did not pay/ask same day 12/17 (70.6%); 2 of 8 usable open-text comments on follow-up burden and awkwardness of asking; 2 say an app made it quick; ambiguity, trust, concept and late-payer view not asked. **Interviews (final, 2 unique of 5–6; the third transcript was a duplicate):** P1 has paid outside the app and checked Google Pay history + date to confirm; P2 (interviewer paraphrase) avoids pinging because asking is awkward and described adjusting next time in Splitwise; questions were leading in places; no timeline/role/group-type data; card idea never shown; no late payer. | §7 updated: nothing validated; direction unchanged from the 13-response snapshot; **new emerging finding** (paid outside the app / closure gap, 1 direct account), weak support for the awkward ask and the adjust-next-time workaround; ambiguity, clearing-point norm, trust, concept and late-payer view still untested. **Evidence collection closed 2026-12-29** with survey (17 responses) + 2 interviews (no more people available; brief allows survey and/or interviews) |
| **Problem definition (this version)** | **Evidence collection closed with what was available (2026-12-29):** survey 17 responses (updated from 13) + 2 unique interviews (of 5–6 planned — no more people available; the brief allows survey and/or interviews). Nothing statistically validated; no evidence contradicts the statement. | **Final statement with evidence labels (§1, §5, §7).** Next: re-check ClearBy against this statement, then the 3-user test (interventions on H9/H12 and the late-payer view remain untested). |

---

## 11. What we are not solving (scope boundary)

- We cannot and do not change payment rails, UPI, credit or settlement speed (brief; G5).
- We do not send, schedule, draft or automate reminders or messages to people who owe (brief; G4's "pressure" half).
- We do not chase chronic free-riders or make unwilling people pay (H12).
- We do not re-design couples' shared-money model (KF5); we do not claim to improve groups whose deliberate norm is monthly clearing — we only make the norm visible and the record clear.
- We do not build a full Splitwise replacement; ClearBy is a clarity card prototype for one note at a time.
- We do not build rewards, rankings, scores or any "civil score"-type feature (suggested by one interviewee) — the brief forbids incentives/gamification, and scoring people who owe would be a new pressure mechanism.

---

## 12. Evidence cited

KF1–KF8, §4.8–4.9, H1–H12 in [`RESEARCH_FINDINGS_INITIAL.md`](RESEARCH_FINDINGS_INITIAL.md); Part 2 in [`BUSINESS_METRIC_DECOMPOSITION.md`](BUSINESS_METRIC_DECOMPOSITION.md); the evidence IDs quoted above resolve in `data/research_corpus.json` (index in Appendix A of the findings doc). Survey results in [`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md) (final survey evidence, n = 17; updated from 13 responses on 2026-12-29). Interviews in [`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md) (2 unique of 5–6 planned; evidence collection closed 2026-12-29 — no more people available; brief allows survey and/or interviews). **Remaining unknown:** whether the card changes clarity or settlement behaviour — the 3-user test (`MVP_USER_TEST_SCRIPT.md`, not yet run).

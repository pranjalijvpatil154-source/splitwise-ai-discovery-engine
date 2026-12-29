# Part 4 — Problem Definition (draft 1)

**Status:** draft 3, 2026-12-29 — built from the discovery engine (public evidence) + the Part 2 metric decomposition. **Primary research is partial and interim: the survey (13 responses) is reviewed — [`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md); the first 2 unique interview transcripts (of 5–6 planned) are reviewed — [`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md).** Every "root cause / why it stays open" sentence below remains a *labelled hypothesis*; §7 shows what the survey and the first interviews partially support and what is still untested. Do not present this as validated in the deck.
**Built from:** [`BUSINESS_METRIC_DECOMPOSITION.md`](BUSINESS_METRIC_DECOMPOSITION.md) (Part 2), [`RESEARCH_FINDINGS_INITIAL.md`](RESEARCH_FINDINGS_INITIAL.md) (KF1–KF8, §4.9, H1–H12), [`SAMPLE_REPORT.md`](SAMPLE_REPORT.md) §7.
**Labels:** **[E]** direct evidence (`RE-…`/`RS…`), **[I]** AI interpretation, **[H]** unvalidated hypothesis.

---

## 1. The problem in one paragraph (draft)

> Splitwise users in India can see who owes what and can pay easily — yet many shared expenses stay open past seven days. The discovery engine points to a post-recording gap **[I]**: the record is often ambiguous (who is included, what is shared, which rule applies), the group's clearing point is unstated or falls beyond seven days, and the only thing left to close an open balance is a personally costly ask that payers avoid. We target the recurring payer/tracker in friends-meal, flatmate and trip groups, at the moment an expense is recorded, and turn a messy note into a clear, fair, auditable obligation with an explicit clearing date and flagged open questions — without reminders, rewards or payments.

---

## 2. Target user segment (draft — to validate in primary research)

| Element | Draft choice | Evidence / hypothesis | Status |
|---|---|---|---|
| **Primary role** | The **recurring payer / tracker** in a group — the person who fronts money and/or logs it (Splitwise's active user) | H7: recurring payers are the most willing adopters; evidence on chasing and logging is largely written from this role [E: RE-429c2385, RS070; RE-71f9d7eb, RS041]; H1: they log to make the claim impersonal and fair | **[H]** — validate in survey/interviews |
| **Groups (primary)** | **Friends / meals / outings** and **flatmates / hostel** — recurring, ongoing groups | KF4: small, frequent, face-to-face expenses are the awkward core; flatmates carry the richest recurring-living evidence (§4.8) | **[E/I]** |
| **Groups (secondary)** | **Trips** — defined end-point, larger balances, logging backlog | KF4: trips settle better when logged on time; backlog at trip end [E: RE-73c140e3, RS055] | **[E/I]** |
| **Excluded / not target** | **Couples** (debt framing rejected, KF5); **chronic free-riders** (constraints forbid the levers that would move them, H12); **groups whose deliberate norm is month-end clearing** are in scope as users but must not be judged as failing | KF5 [E: RE-a38796d2, RS062; RE-be903164, RS053]; KF2 | **[E/H]** |
| **Must also work for** | The **late payer / quiet member** — if late payers find it useless or intrusive the product fails the group | H7 | **[H]** — recruit ≥1 late payer in interviews and MVP test |
| **Geography / context** | India, urban, English/Hinglish; public corpus is tech-skewed and urban, so non-metro and non-Reddit voices must be recruited deliberately | §9 findings; KF8 | **[E/I]** |
| **Age / income** | **Unknown** — public evidence gives no reliable basis; do not invent a persona age/income in the deck | KF8 | Unknown |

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

## 5. Root cause (hypothesis — must be validated or challenged in Part 3)

**Root cause (draft):** *Even when everyone can see the balance and paying is easy, an expense stays open past seven days when the obligation is not clear, fair and time-bound at the moment it is recorded — so the group has no shared rule to close it, and the only remaining mechanism is a personally costly chase that payers avoid.*

Breaking it into the three failures the evidence supports:

1. **Ambiguity of the obligation (G1–G2).** Who is in, what is shared, and which rule applies is often unclear or disputed — common vs personal, fixed vs usage, guests, leavers, part payments, personal items in trip notes [E: RE-9bda74f4, RS072; RE-702dbb3a, RS067; RE-436321c6, RS069; RE-88ef63d9, RS011]. People keep parallel proof to check the number: pen + bill initials [E: RE-87b8207a, RS072], bills attached [E: RE-0c42687b, RS069]; simplified debt is doubted [E: RE-37df56b6, RS006].
2. **No shared trigger within seven days (G3).** Where a natural closing point exists (trip end, weekly in a house) it settles; elsewhere the group's rhythm may be monthly/salary-day or absent [E: RE-b08c07fc, RS066; RE-71f9d7eb, RS041; RE-850cbdfa, RS072], and the balance drifts until someone acts [E: RE-7511f73f, RS050].
3. **The ask is the only closing mechanism — and it is socially expensive (G4).** Payers avoid chasing: the bill "just sits on the table", chasing is "which I absolutely hate doing" [E: RE-429c2385, RS070]; asking gets you labelled "miser" [E: RE-69fd8996, RS045], "I dont want to look cheap" [E: RE-9584df9e, RS049]; being asked offends [E: RE-31e84c27, RS041]. Automated nudges are ignored [E: RE-9584df9e, RS049] **and are banned by the brief**.

**What it is not [E/I, KF2]:** delay is not automatically unwillingness. Waiting for salary or next month is a stated, functional timing norm [E: RE-022da486, RS069; RE-850cbdfa, RS072]; a deliberate monthly cycle is not a failure of the group; some people forget or avoid, and a few exploit the gap [E: RE-2003955f, RS070; RE-8c60e707, RS070] — public data cannot tell us the shares, and we must not treat delay as unwillingness.

**Alternative explanations still on the table [H]:** the ask is *not* the problem and people simply prefer monthly batching (H3); liquidity explains most delay (H4); people do not want a neutral record at all (H1 false). Primary research must be able to knock the root cause down, not just confirm it.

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

**[I]** None of these workarounds gives the group a *shared, neutral, time-bound* record. Paper/spreadsheets are private; proof attachments are detective work; netting needs trust in the algorithm; chasing is personal; avoidance loses the friendship.

---

## 7. Validation status — primary research (interim: survey in; 2 of 5–6 interviews in)

**Survey (n = 13, convenience, self-report, aggregates only) + first 2 unique interview transcripts (P1, P2; the third transcript received was a duplicate of P1).** Nothing is validated yet. The survey gives partial descriptive support for G3 and anecdotal support for G4; the first interviews add a weak second mention of the awkward ask (P2), a direct example of checking Google Pay history after paying outside the app (P1), and the "adjust next time in Splitwise" workaround (P2). Interviews were **leading** in places, had no timeline/role/group-type data, **never showed the card idea**, and **no late payer was interviewed**. Full survey: [`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md); interviews: [`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md).

| Root-cause claim | What would **validate** it | What would **challenge** it | Survey (n = 13) | Interviews (2 unique, P1–P2) | Status now |
|---|---|---|---|---|---|
| Ambiguity in the record is common and matters (G1–G2, H11) | Respondents describe unclear participants/split/personal items in their most recent shared expense; had to ask what an item was | Most say the share is never ambiguous; rules are clear; only repayment speed matters | **Not tested** — no question asked | **Not asked / not raised** (not a contradiction) | ⬜ **Untested** — interviews needed |
| Clearing points are often unstated or beyond 7 days (G3, H3) | Expected clearing point varies (month-end / salary day / end of trip / whenever); many did not clear by it | Fixed 7-day expectation dominates regardless of norm | **Partially supported (descriptive):** 8/13 (61.5%) had no clear agreed date/time ("later" 3, nothing said 5); only 5/13 (38.5%) agreed a clear date/time. Link to lateness **not tested** (aggregates only; norm type not asked) | **Not asked** | 🟨 **Survey partial only** — interviews needed |
| The ask is the binding social cost (G4, H10) | The ask is avoided, resented or felt awkward; respondents prefer not to chase; a neutral record feels safer | Respondents find asking fine; they want demand-like messaging or public visibility | **Anecdotal only:** 2 of 5 usable open-text comments — "I had to follow up with a few people and wait for them to transfer the money"; "all are friends and it embrassing to ask your friend about money" [sic]; 1 asks for reminders. No direct question on asking, comfort or avoidance | **Weak support, 1 of 2:** P2 — interviewer's summary "most of the time you don't ping them… it's awkward to ask"; respondent's own words not captured, speaker partly unclear | 🟨 **Anecdotal / emerging only** — not validated |
| Delay is often timing/liquidity, not unwillingness (KF2, H4) | Slow settlers cite salary/cash-flow timing; they pay when it arrives | Most delays have no timing reason; attributed to forgetting/unwillingness | **Not tested:** one comment "Slower sometimes due to temporary fund crunch with friends"; another "otherwise I tend to forget quickly"; no reason question for slow settlers | **Not tested:** P1 "maybe because of time constraints or other things" (vague); P2 no clear reason; **no evidence of unwillingness** | ⬜ **Untested** — interviews needed |
| A neutral, auditable, time-bound record increases clarity (H9, H12) | Pre/post clarity rating rises with the card; users accept the share first time | Users only want the net number; breakdown adds noise; card adds no clarity | **Not tested** — no concept probe | **Not tested — card idea not shown** | ⬜ **Untested** — interviews + 3-user test |
| Late payers would not find the card intrusive (H7) | Late payers rate it neutral/useful | Late payers find it useless or intrusive | **Not tested:** only 1/12 respondents was purely "owed money" (7/12 "both", 4/12 "paid first") | **Not tested:** no late payer interviewed | ⬜ **Untested** — need ≥2 slow settlers incl. ≥1 late payer |
| *(new)* Knowing what is owed ≠ acting on it (G4) | People who know the balance still delay acting (plan later, wait, forget, wait to adjust) | Almost everyone pays or asks the same day once they know | **Supported (descriptive):** 8/13 (61.5%) did not pay or ask the same day when they knew what was owed | **Illustrated by P2:** "I'll add it in Splitwise next time and it will settle up" (interviewer restated; respondent agreed — weak) | 🟨 **Partial** — survey + 1 weak interview |
| *(new)* Paid outside the app but not recorded / unsure it is settled (G6) | Respondents describe paying via UPI/cash and forgetting to update the app, or checking whether it was paid | Respondents say they always record/settle in the app | **Not asked** | **Supported by 1 direct account (P1):** "I know I have done it. I would check the Google Pay transaction history and the date." | 🟨 **Emerging** — 1 respondent; interviews needed |
| *(new)* Reminder / notification tolerance | Respondents say they want reminders (outside the brief) | Respondents find reminders irritating | 1 open-text asks for reminders | **Mixed, but questions were leading** (P1: "it depends on the person… other transactions as well"; P2 agreed they would be irritating after the interviewer proposed it) | ⬜ **Not usable** — do not cite as a finding; outside the brief anyway |

**Survey facts that bear on the draft but do not validate the root cause (all descriptive, n = 13):** self-reported 7-day full settlement **8/13 (61.5%)** (proxy: time for everyone to pay; added-date not asked); 8/13 tracked in a payment app (Google Pay 6, PhonePe 2) vs 4/13 Splitwise; 11/12 had paid first (4) or "both" (7); group types Trip 5, Flat rent/bill 4, Food/outing 3, Other 1. **Neither the survey nor the first interviews directly challenge the draft; most claims remain untested.** One interviewee's wish, "making payments easier" (P1), hints that paying is not equally easy for everyone — recorded as nuance, outside the brief (no payment changes). One interviewee suggested a rewards/ranking/"civil score" system (P2) — conflicts with the brief (no incentives/rewards/gamification) and is excluded (§11).

**Where primary research speaks, it overrides this draft.** Record contradictions in the deck rather than smoothing them over.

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
| **Primary research** | **Survey (interim, n = 13 convenience):** self-reported 7-day settlement 8/13 (61.5%); no clear agreed payment date 8/13 (61.5%); did not pay/ask same day 8/13 (61.5%); 2 open-text comments on follow-up burden and awkwardness of asking; ambiguity, trust, concept and late-payer view not asked. **Interviews (interim, 2 unique of 5–6; the third transcript was a duplicate):** P1 has paid outside the app and checked Google Pay history + date to confirm; P2 (interviewer paraphrase) avoids pinging because asking is awkward and described adjusting next time in Splitwise; questions were leading in places; no timeline/role/group-type data; card idea never shown; no late payer. | §7 updated: nothing validated; **new emerging finding** (paid outside the app / closure gap, 1 direct account), weak support for the awkward ask and the adjust-next-time workaround; ambiguity, clearing-point norm, trust, concept and late-payer view still untested. Still need 3–4 interviews with the right mix and open questions |
| **Problem definition** | This document, draft 2 (Draft 1 → survey review → these first interviews) | Final wording after §7 is filled (interviews + follow-up survey) |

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

KF1–KF8, §4.8–4.9, H1–H12 in [`RESEARCH_FINDINGS_INITIAL.md`](RESEARCH_FINDINGS_INITIAL.md); Part 2 in [`BUSINESS_METRIC_DECOMPOSITION.md`](BUSINESS_METRIC_DECOMPOSITION.md); the evidence IDs quoted above resolve in `data/research_corpus.json` (index in Appendix A of the findings doc). Survey results in [`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md) (interim, n = 13). First interviews in [`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md) (interim, 2 unique of 5–6). **Open placeholder:** the remaining interviews (need 3–4 more, incl. a late payer) + follow-up survey — they decide the final validated / challenged wording of §7 and §10.

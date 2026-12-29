# Part 4 — Problem Definition (final with the evidence we have, in simple words)

**Status:** final with the evidence available on 2026-12-29 — survey **n = 17** (convenience, self-reported, aggregates only) + **2 unique interviews** (of 5–6 planned; the third transcript was a duplicate of P1; no more people were available — the brief allows "a survey **and/or** 5–6 interviews", so the survey is the main evidence). **Descriptive only: nothing is statistically validated; no evidence contradicts the statement.**
**Labels:** **[E]** public evidence (`RE-…`/`RS…` IDs in `data/research_corpus.json`) · **[SR]** self-reported survey (n = 17, descriptive) · **[IV]** interview (2 people) · **[H]** hypothesis.
**Companions:** survey [`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md) · interviews [`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md) · metric [`BUSINESS_METRIC_DECOMPOSITION.md`](BUSINESS_METRIC_DECOMPOSITION.md) · success metrics [`SUCCESS_METRICS.md`](SUCCESS_METRICS.md) · simple walkthrough [`PLAIN_LANGUAGE_FLOW.md`](PLAIN_LANGUAGE_FLOW.md)

---

## 1. The problem in short

1. **Goal:** Splitwise wants more shared expenses fully settled within 7 days of being added.
2. **Reality:** users can see who owes what and paying is easy (UPI), yet expenses stay open past 7 days. The gap sits between **added** and **settled**.
3. **Problem:** at the moment an expense is added, the note is often messy, no date to pay by is agreed, knowing what is owed does not lead to same-day action, and asking a friend for money feels awkward — so the only closer is an awkward personal ask that payers avoid.

**One-line statement:** *A shared expense stays open past 7 days when the record is unclear, no date to settle is agreed, and asking feels awkward — so we make the obligation clear and time-bound at the moment it is added.*

**How might we** make each shared expense clear, fair and time-bound **at the moment it is added**, so the group settles it within 7 days — **without reminders, rewards or payment changes**?

**Confidence:** the root cause is a **hypothesis** consistent with public evidence and partially supported by a 17-person survey and 2 weak interviews. **Not proven.** The card's effect is **untested** (3-user test not run).

## 2. Target user segment

| | Who | What we know |
|---|---|---|
| **Main** | The person in a **friends' meal / outing group** or a **flatmates / hostel group** (India, city, English or Hinglish) who usually pays first and keeps track of who owes what. | Public evidence: the paying, logging and chasing fall to this role [KF3, KF4; E: RE-429c2385, RS070]. Survey: paid first or both **14/16**, purely owed **2/16**; groups: trip 7, flat rent/bill 4, food/outing 4, family 1, other 1 |
| **Also** | **Trips** — they have an end date, bigger amounts, and notes are often added late. | Survey: biggest single group type (**7/17, 41.2%**); public evidence: trips settle at the end point when logged on time [KF4] |
| **Must also work for** | The person who **pays late** / stays quiet. If the card feels like pressure to them, it fails the group. | **Not tested yet** [H7] — only 2/16 owed money; no late payer was interviewed |
| **Not for** | Couples (public posts say they reject "you owe me" framing, KF5); people who never intend to pay (H12). Groups that pay at month end on purpose are normal users, not failures (KF2). | Public evidence [H] |
| **Not known** | Age, income, small-town users | Not asked |

**Why this person:** they write the note, feel the awkwardness of asking, and hold the phone when the expense is added — so they have the pain *and* can act on the fix. Survey: groups of 3+ in **14/17 (82.4%)**; share of ₹2,000+ in **10/17 (58.8%)**; 10/17 use a payment app (Google Pay 8, PhonePe 2), only 5/17 use Splitwise (1 NEFT, 1 none). The survey is trip-heavy; the 2 interviews have no timeline/role/group-type data.

## 3. Scenario in the group-expense journey

**From the moment an expense is written down ("added") to the day it is fully settled.** At that moment the group has to answer: **who owes what, for what, and by when?**

- The 7-day clock starts when the expense is **added**. If even one person has not paid, the expense does not count as settled.
- The app stops at keeping count. The rest happens elsewhere: chasing on WhatsApp, paying by UPI/cash, then remembering to mark it settled.
- Notes are often written late or messy: trip logs added days after return [E: RE-73c140e3, RS055]; "too lazy to actually calculate and add" [E: RE-7511f73f, RS050]; personal items and subgroups in trips [E: RE-88ef63d9, RS011; RE-436321c6, RS069]; "settle up" not understood [E: RE-a6814c1c, RS006]; people keep proof to check numbers [E: RE-87b8207a, RS072].
- From our survey: **11/17** had no clear date to settle; **12/17** did not pay or ask the same day; **11/17** self-reported everyone paid within 7 days (a rough proxy — see §7).

## 4. Product outcome we intend to influence

| Step | What we want to improve | Can our product move it? |
|---|---|---|
| **G1 Written clearly** | First draft is clear — who paid, for whom, how it is split, what is personal, what is still unclear | High |
| **G2 Seen and accepted** | Everyone trusts the share — plain words, can check it, no blaming language | High |
| **G3 Acted on within 7 days** | A date to pay by is visible — the group's own habit; if there is none, pick one within 7 days | Partial |
| **G4 Acted on** (clarity part) | Asking feels less awkward — the card does the explaining; never a reminder or message | Partial |
| **G5 Paid** | Payment apps / UPI | **Not us — unchanged** |
| **G6 Marked as settled** | "Settled" is recorded and stays visible | Medium / high |

**Business metric:** *% of shared expenses fully settled within 7 days of being added* (Part 2 §1). We work on clarity and a shared date, not on payment speed. Leading indicators and guardrails: [`SUCCESS_METRICS.md`](SUCCESS_METRICS.md).

## 5. Root cause (hypothesis consistent with the evidence)

### 5.1 The hypothesis

> **Even when everyone can see the balance and paying is easy, an expense stays open past 7 days when three things are missing at the moment it is written down: a clear record, an agreed date to pay by, and a way to close it that does not feel like chasing a friend.**

### 5.2 The three reasons

| Reason | What happens | How strong the evidence is |
|---|---|---|
| **1. The record is unclear** (G1–G2) | Who is in, what is shared, which rule applies is often messy or disputed — common vs personal, guests, leavers, part payments | **[H] guess** — public posts only (KF6, H11); **not asked** in our survey or interviews |
| **2. No agreed date** (G3) | The group says "later" or nothing; the clearing point drifts or falls beyond 7 days; nothing marks day 7 as the deadline | **[SR] survey, a bit:** no clear date **11/17 (64.7%)** ("later" 4, nothing said 7); clear date 6/17. Link to late payment not tested |
| **3. Asking feels awkward** (G4) | The only way to close it is to ask a friend for money; payers avoid chasing; asking gets you labelled "miser" or "cheap" [E: RE-429c2385, RS070; RE-69fd8996, RS045; RE-9584df9e, RS049] | **[SR + IV] a few voices:** 2 of 8 usable survey comments + 1 weak interview (P2, interviewer paraphrase) |

### 5.3 What primary research added beyond the engine

- **Knowing is not doing:** **12/17 (70.6%)** did not pay or ask the same day — planned later 5, waited for the other person 3, waited to adjust 2, forgot 1, paid in 1–2 days and waited 1 [SR].
- **Paying outside the app (closure gap, G6):** P1 has paid by UPI/cash, then checked Google Pay history and the date to be sure it went through — *"I know I have done it. I would check the Google Pay transaction history and the date."* [IV, 1 direct account].
- **"Adjust it next time":** P2 (weakly) says they add it in Splitwise next time instead of paying now; 2/17 survey replies said they waited to adjust [IV weak + SR].
- **Positive:** 2 survey comments say an app made settling quick (Google Pay split; Splitwise) [SR, self-selected — only a hint, not proof].
- **Not usable:** reminders/notifications (questions were leading in both interviews; and banned by the brief); rewards/ranking/"civil score" (P2 suggested it; banned by the brief — excluded).

### 5.4 Why the expense stays open even when everyone can see the balance and paying is easy

1. **Seeing the balance is not the same as having a date.** **11/17** had no clear date to pay by, so nothing makes day 7 feel like a deadline [SR].
2. **Knowing is not doing.** **12/17** knew what they owed and still did not pay or ask the same day — they planned for later, waited, or forgot [SR].
3. **The only closer is an awkward ask.** And asking a friend for money feels awkward (2 comments + 1 weak interview), so the balance just sits there.
4. **People may not trust the record.** Unclear participants, shared vs personal, doubted simplified balances — public posts (not tested in our research). P1 checks Google Pay history + date to be sure a payment is done [IV].
5. **The app stops at keeping count.** Real paying happens on UPI/cash, real talking on WhatsApp; no tool owns the gap between the note and the close. That is where ClearBy sits: a clear, fair record with a clear-by date from the group's own habit — no reminders, no rewards, no payment changes.

### 5.5 What it is not — and what is still possible

- **Late payment does not mean the person is unwilling** [KF2]: waiting for salary or month end is a stated timing norm [E: RE-022da486, RS069; RE-850cbdfa, RS072]; a deliberate monthly cycle is not a failure. Our survey adds one "temporary fund crunch" comment and one "I tend to forget quickly"; the interviews add no clear reason. Some people avoid or exploit the gap [E: RE-2003955f, RS070; RE-8c60e707, RS070], but public data cannot tell us the shares.
- **Other reasons still possible [H]:** people like paying at month end (H3); they are short of money (H4); they don't want a neutral record (H1 false); an unclear record is not really a pain (H11 false). With 17 people + 2 interviews these cannot be ruled out.

## 6. Existing user workarounds

| What people do | How | Where we saw it |
|---|---|---|
| Paper / spreadsheet | Bill with initials; Excel/Numbers; custom tools | [E: RE-87b8207a, RS072; RE-14ed0501, RS069; RE-df94465c, RS056] |
| Keep proof | Bills, receipts, UPI screenshots | [E: RE-0c42687b, RS069; RE-378a8fce, RS069] |
| Net it out / take turns | Simplify debts, most-negative pays next bill, cycle payments | [E: RE-89c47f9c, RS070; RE-2566f0d2, RS069; RE-1d1d4646, RS066] |
| Pool money in advance | Cash pool on trips; flatmates put in ~₹5,000 each for rent | [E: RE-97866c35, RS066; RE-bc2bfea2, RS061; RE-9bda74f4, RS072] |
| Chase on WhatsApp / in person | Reminders in the group, group banter | [E: RE-b365db60, RS049; RE-65b34bcb, RS042; RE-850cbdfa, RS072] |
| Avoid or write off | Stop going out, stop paying first, write off ₹25k, block the person | [E: RE-429c2385, RS070; RE-7ee9491b, RS041; RE-38c352a8, RS059] |
| Check Google Pay history | Pay by UPI/cash, then check the date to confirm | [IV: P1 direct] |
| Adjust next time / wait | Add it in Splitwise later; wait for the other person; forget | [IV weak: P2; SR: 2/17 waited to adjust, 5/17 planned later, 3/17 waited, 1/17 forgot] |

**None of these gives the whole group one shared, neutral record with a date.** Paper and spreadsheets are private; proof is detective work; netting needs trust; chasing is personal; avoidance loses the friendship.

## 7. Validation status — what the engine found vs what users said

### 7.1 Limits to state in the deck

Survey: convenience sample (n = 17), self-reported, aggregates only (no crosstabs); **2 screener fails ("No" in Q1) cannot be removed** — screener-pass range **9–11/15 = 60.0–73.3%** within 7 days; Q9 is a **proxy** (time to pay, not anchored at "added"); one question skipped by 1 (n = 16); open text skipped by 5 (12 replies, 8 usable). Interviews: **2 unique of 5–6 planned**; leading questions in places; no timeline/role/group-type data; **no late payer**; the card idea was never shown; P2's "awkward" is the interviewer's paraphrase, not a quote; the third transcript was a duplicate of P1. Real names from the raw transcripts are not stored.

### 7.2 Engine vs primary research

| The engine found (public posts) | What the survey + interviews said | Verdict |
|---|---|---|
| Keeping count is not settling; notes are often written late [KF1] | 12/17 did not pay or ask the same day; 11/17 had no clear date; P1 pays outside the app and checks Google Pay history | **A bit supported** (descriptive). Late notes not tested |
| Groups have different pay-by habits — 7 days is not everyone's rule [KF1/KF2, H3] | 11/17 had no clear date; 6/17 had one. Link to late payment not tested | **A bit supported** (survey only); interviews did not cover it |
| Late payment is often about timing or money, not unwillingness [KF2, H4] | 1 comment on fund crunch; 1 on forgetting; P1 vague "time constraints"; no sign of unwillingness | **Not tested** — keep as a rule |
| Asking for money is the hardest part [KF3, H10] | 2 of 8 usable comments (follow-up burden; "embarrassing to ask"); P2 weak paraphrase; 1 wants reminders (banned) | **Only a few voices** — not proven |
| Meals are the awkward case; trips settle at the end [KF4] | Survey is trip-heavy (trip 7, flat 4, food 4, family 1, other 1); no data on how long each type takes | **Not tested** |
| Couples reject "you owe me" framing [KF5] | 0 couples in the survey; not asked in interviews | **Not tested** — excluded on public evidence only |
| People doubt the number; unclear split is common [KF6, H9, H11] | Not asked in the survey; not raised unprompted in interviews; P1 checks Google Pay history | **Not tested** — not a contradiction. P1 shows a new "paid but not sure it is recorded" signal |
| Netting / adjusting is common [H6] | 2/17 waited to adjust; P2 (weak) says adjust next time | **Weak signal** |
| A neutral, time-bound record adds clarity [H9, H12] | Not asked in the survey; the card idea was never shown in the interviews | **Not tested** — the next step is the 3-user test |
| Late payers would not find the card intrusive [H7] | Not tested: only 2/16 owed money; no late payer interviewed | **Not tested** — include a late payer in the 3-user test if possible |
| *(new)* Paid, but not sure it is recorded (G6) | P1 direct account; survey did not ask | **New, from 1 person** |
| *(new)* An app made it quick | 2 self-selected comments: "Quick, Cz Gpay split adjust' accordingly"; "Splitwise app made it quick." | **Anecdotal, positive** — only a hint |
| Reminders / notifications | Mixed — but the questions were leading | **Not usable** — and banned by the brief |

### 7.3 What would prove this statement wrong

- Most respondents say the share is never ambiguous and the rules are clear.
- Asking for money is not awkward for most people — and most delays are deliberate monthly batching.
- A clear-by card adds no clarity over the plain net balance, or late payers find it intrusive.
- Liquidity or payment friction explains almost all delay.

### 7.4 Bottom line

**Nothing in the survey or interviews contradicts the engine.** Some parts are a bit supported, asking is only a few voices, and unclear record, trust, clearing norm, the card idea and the late payer are still untested. **Nothing is proven.** Public posts cannot give a rate (they are mostly complaints, KF8), so the survey gives our first baseline — as a rough proxy only.

## 8. Why solving it creates meaningful user value

- **Less awkward:** the card explains who owes what and by when — not the person [public posts + survey comments].
- **A number you can trust:** plain summary, you can check it [KF6; hypothesis].
- **A fair date:** taken from the group's own habit, not forced by the app [KF2].
- **Protects the friendship:** less avoiding, less writing off [E: RE-429c2385, RS070; RE-7ee9491b, RS041].
- **Fits the rules:** no reminders, no rewards, no payment changes; the user keeps control of what they share.

## 9. Why solving it makes business sense for Splitwise

- **It moves the exact business goal.** Settlement is all-or-nothing: the slowest person keeps the whole expense from counting — the weakest link (Part 2).
- **It finishes the job the app exists for:** spend together → square up. A record that stalls before settlement leaves the core job half done.
- **It fixes a bad workaround:** today the chase happens on WhatsApp or not at all; some people stop going out with friends [E: RE-429c2385, RS070].
- **It fits the rules:** a clarity layer on the recording-to-clearing hand-off — no payment/UPI change, no nudges.
- **What we cannot claim:** a 3-user test cannot show money or retention gains. Survey baseline **11/17 (64.7%)** paid within 7 days is a rough proxy only, not a market number.

## 10. How the thinking evolved

`Business goal → What the product can change → What the engine found → What users said → The problem`

| Step | What we learned | What changed |
|---|---|---|
| **1. Business goal** | *% of shared expenses fully settled within 7 days of being added.* The clock starts at "added". If one person is slow, the expense fails. No public baseline | Stopped asking "why don't people pay?" and broke it into 6 steps from added to settled; payments (G5) are outside product reach |
| **2. What the product can change** | The product can strongly change clear writing, trust and marking settled; partly the date and the awkwardness; not payments. Monthly cycles are normal, not failure | Chose clarity + a date + a neutral record. Ruled out reminders, rewards and payment changes |
| **3. What the engine found** | 2,229 public posts from 73 sources; KF1–KF8: keeping count is not settling; late ≠ unwilling; asking is the hard part (and reminders are banned); meals are the awkward case; trips settle at the end; people doubt numbers; public posts are mostly complaints | Made our first guess at the cause, picked the best chance, wrote H1–H12 to test with users |
| **4. What users said** | Survey 17: 11/17 no clear date; 12/17 not the same day; 11/17 paid within 7 days (self-reported); 2 of 8 comments on awkward asking; 2 say an app made it quick. 2 interviews: P1 checks Google Pay history; P2 (weak) avoids asking + adjusts next time | Some parts supported a little; asking is only a few voices; unclear record, trust, norm, the card idea and the late payer not tested. Added "knowing is not doing" and "paid but not sure it is recorded" (G6) |
| **5. The problem** | Evidence closed: 17 survey replies + 2 interviews (of 5–6 planned). Nothing proven; nothing contradicts it | Problem fixed on the payer/tracker at the moment of adding. Fix = ClearBy card with a clear-by date from the group's own habit. Next: 3-user test |

## 11. What we are not solving (scope boundary)

- We cannot and do not change payment rails, UPI, credit or settlement speed (brief; G5).
- We do not send, schedule, draft or automate reminders or messages to people who owe (brief; G4's "pressure" half).
- We do not chase chronic free-riders or make unwilling people pay (H12).
- We do not re-design couples' shared-money model (KF5); groups whose deliberate norm is monthly clearing are not failures — we only make the norm visible and the record clear.
- We do not build a full Splitwise replacement; ClearBy is a clarity card prototype for one note at a time.
- We do not build rewards, rankings, scores or any "civil score"-type feature (suggested by P2) — the brief forbids incentives/gamification.

## 12. Evidence cited

KF1–KF8, §4.8–4.9 and H1–H12 in [`RESEARCH_FINDINGS_INITIAL.md`](RESEARCH_FINDINGS_INITIAL.md); evidence IDs resolve in `data/research_corpus.json` (index in Appendix A of the findings doc); metric breakdown in [`BUSINESS_METRIC_DECOMPOSITION.md`](BUSINESS_METRIC_DECOMPOSITION.md); survey tables in [`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md) (n = 17, updated from 13 on 2026-12-29); interviews in [`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md) (2 unique of 5–6 planned; closed 2026-12-29). **Remaining unknown:** whether the card changes clarity or settlement behaviour — the 3-user test ([`MVP_USER_TEST_SCRIPT.md`](MVP_USER_TEST_SCRIPT.md), **not yet run**).

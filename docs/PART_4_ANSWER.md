# Part 4 — Problem definition in simple words

**Where we are:** final with the evidence we have (29 Dec 2026): a survey of **17 people** + **2 interviews** (we planned 5–6). These are small numbers and self-reported. **Nothing is proven.**
**More detail:** [`PROBLEM_DEFINITION.md`](PROBLEM_DEFINITION.md) (full) · [`PROBLEM_STATEMENT.md`](PROBLEM_STATEMENT.md) (one page) · Survey: [`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md) · Interviews: [`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md)

---

## The answer in 3 lines

1. Splitwise shows who owes what. UPI makes paying easy.
2. But nobody agrees a date to pay by. The note is often messy. Knowing what you owe does not mean you pay or ask that day. And asking a friend for money feels awkward.
3. So the expense stays open past 7 days. **The fix belongs at the moment the expense is added — not in reminders or payments.**

---

## 1. Who we are solving for

| | Who | What we know |
|---|---|---|
| **Main** | The person in a **friends' meal / outing group** or a **flatmates / hostel group** (India, city, English or Hinglish) who usually pays first and keeps track of who owes what. | Survey: 14 of 16 had paid first or both; only 2 of 16 only owed money. Groups: trip 7, flat rent/bill 4, food/outing 4, family 1, other 1 |
| **Also** | **Trips** — they have an end date, bigger amounts, and notes are often added late. | Survey: biggest single group type (7 of 17 = 41.2%) |
| **Must also work for** | The person who **pays late**. If the card feels like pressure to them, it fails the group. | **Not tested yet** — only 2 of 16 owed money; no late payer was interviewed |
| **Not for** | Couples (public posts say they don't like "you owe me" framing); people who never intend to pay. Groups that pay at month end on purpose are normal users, not failures. | Public posts only |
| **Not known** | Age, income, small-town users | Not asked |

**Why this person:** they write the note, they feel the awkwardness of asking, and they are the one holding the phone when the expense is added. Survey: 14 of 17 were in groups of 3 or more; 10 of 17 had a share of ₹2,000 or more.

## 2. When and where in the journey

**From the moment an expense is written down ("added") to the day it is fully settled.**

At that moment the group has to answer: **who owes what, for what, and by when?**

- The 7-day clock starts when the expense is **added**. If even one person has not paid, the expense does not count as settled.
- Today the app stops at keeping count. The rest happens on WhatsApp and UPI: chasing, paying, then trying to remember to mark it settled.
- Notes are often written late or messy: trip notes added days after return, "too lazy to calculate and add", personal items mixed into group trips.
- From our survey: **11 of 17** had no clear date to settle; **12 of 17** did not pay or ask the same day; 10 of 17 use a payment app (Google Pay 8, PhonePe 2), only 5 of 17 use Splitwise.

## 3. What we want to change

| Step | What we want to improve | Can our product move it? |
|---|---|---|
| **G1 Written clearly** | First draft is clear — who paid, for whom, how it is split, what is personal, what is still unclear | Yes, a lot |
| **G2 Seen and accepted** | Everyone trusts the share — plain words, can check it, no blaming language | Yes, a lot |
| **G3 Acted on within 7 days** | A date to pay by is visible — the group's own habit; if there is none, pick one within 7 days | Some |
| **G4 Acted on** (clarity part) | Asking feels less awkward — the card does the explaining; never a reminder or message | Some |
| **G5 Paid** | Payment apps / UPI | **Not us — unchanged** |
| **G6 Marked as settled** | "Settled" is recorded and stays visible | Yes, a fair amount |

**Business goal:** *% of shared expenses fully settled within 7 days of being added.*
We work on clarity and a shared date, not on payment speed. How we measure it: [`SUCCESS_METRICS.md`](SUCCESS_METRICS.md).

## 4. Why expenses stay open (our best explanation — not proven)

> **Even when everyone can see the balance and paying is easy, an expense stays open past 7 days when three things are missing at the moment it is written down: a clear record, an agreed date to pay by, and a way to close it that does not feel like chasing a friend.**

| Reason | What happens | How strong the evidence is |
|---|---|---|
| **1. The record is unclear** | Who is in, what is shared, what is personal — it is often messy or disputed | **Guess** — public posts only; not asked in our survey or interviews |
| **2. No agreed date** | The group says "later" or nothing. Nothing marks day 7 as the deadline | **Survey, a bit:** 11 of 17 had no clear date ("later" 4, nothing said 7); 6 of 17 had one. Link to late payment not tested |
| **3. Asking feels awkward** | The only way to close it is to ask a friend for money. People avoid that | **A few people:** 2 of 8 usable survey comments + 1 weak interview (P2) |

**What the survey and interviews added:**
- **Knowing is not doing:** **12 of 17** did not pay or ask the same day — planned later 5, waited for the other person 3, waited to adjust 2, forgot 1, paid in 1–2 days and waited 1.
- **Paying outside the app:** P1 has paid by UPI or cash, then checked Google Pay history and the date to be sure it went through — *"I know I have done it. I would check the Google Pay transaction history and the date."*
- **"Adjust it next time":** P2 (weakly) says they add it in Splitwise next time instead of paying now; 2 of 17 survey replies said they waited to adjust.
- **Positive:** 2 survey comments say an app made settling quick (Google Pay split; Splitwise). Only a hint, not proof.

**Other reasons still possible:** people like paying at month end; they are short of money; they don't want a neutral record; an unclear record is not really a pain. With 17 people + 2 interviews we cannot rule these out. **Paying late does not mean the person is unwilling.**

## 5. What people do today instead

| What they do | How | Where we saw it |
|---|---|---|
| Pen and paper, Excel | Bill with initials, spreadsheets | Public posts |
| Keep proof | Bills, receipts, UPI screenshots | Public posts |
| Net it out / take turns | "You pay next time", simplify debts | Public posts |
| Pool money in advance | Cash pool on trips; flatmates put in ~₹5,000 each | Public posts |
| Chase on WhatsApp | Reminders in the group, asking in person | Public posts |
| Avoid or write off | Stop going out, stop paying first, block the person | Public posts |
| Check Google Pay history | Pay by UPI/cash, then check the date | Interview P1 |
| Adjust next time | Add it in Splitwise later; wait for the other person; forget | P2 (weak) + survey: 2 of 17 waited to adjust |

**None of these gives the whole group one shared, neutral record with a date.**

## 6. Why it helps users

- **Less awkward:** the card explains who owes what and by when — not the person.
- **A number you can trust:** plain summary, you can check it.
- **A fair date:** taken from the group's own habit, not forced by the app.
- **Protects the friendship:** less avoiding, less writing off.
- **Fits the rules:** no reminders, no rewards, no payment changes.

## 7. Why it helps Splitwise

- **It moves the exact business goal.** One slow person keeps the whole expense from counting — so this is the weakest link.
- **It finishes the job the app exists for:** spend together → square up.
- **It fixes a bad workaround:** today the chase happens on WhatsApp or not at all; some people stop going out with friends.
- **It fits the rules:** no payment or UPI change, no nudges.
- **What we cannot claim:** a 3-user test cannot show money or retention gains. Our survey baseline — 11 of 17 (64.7%) paid within 7 days — is a rough proxy only, not a real market number.

## 8. How our thinking changed

`Business goal → What the product can change → What the engine found → What users said → The problem`

| Step | What we learned | What changed |
|---|---|---|
| **1. Business goal** | *% of shared expenses fully settled within 7 days of being added.* The clock starts at "added". If one person is slow, the expense fails | Stopped asking "why don't people pay?" and broke it into 6 steps from added to settled |
| **2. What the product can change** | The product can strongly change clear writing, trust and marking settled; partly the date and the awkwardness; not payments | Chose clarity + a date + a neutral record. Ruled out reminders, rewards, payment changes |
| **3. What the engine found** | 2,229 public posts from 73 sources: keeping count is not settling; late ≠ unwilling; asking is the hard part (and reminders are banned); meals are the awkward case; trips settle at the end; people doubt numbers; public posts are mostly complaints | Made our first guess at the cause, picked the best chance, wrote 12 things to test with users |
| **4. What users said** | Survey 17: 11/17 no clear date; 12/17 not the same day; 11/17 paid within 7 days (self-reported); 2 of 8 comments on awkward asking; 2 say an app made it quick. 2 interviews: P1 checks Google Pay history; P2 (weak) avoids asking + adjusts next time | Some parts supported a little; asking is only a few voices; unclear record, trust, the card idea and the late payer not tested. Added "knowing is not doing" and "paid but not sure it is recorded" |
| **5. The problem** | Evidence closed: 17 survey replies + 2 interviews (of 5–6 planned). Nothing proven; nothing contradicts it | Problem fixed on the payer/tracker at the moment of adding. Fix = ClearBy card with a clear-by date from the group's own habit. Next: 3-user test |

## 9. What the engine found vs what users told us

| The engine found (public posts) | What the survey + interviews said | Verdict |
|---|---|---|
| Keeping count is not settling; notes are often written late | 12 of 17 did not pay or ask the same day; 11 of 17 had no clear date; P1 pays outside the app and checks Google Pay history | **A bit supported** (descriptive). Late notes not tested |
| Groups have different pay-by habits — 7 days is not everyone's rule | 11 of 17 had no clear date; 6 of 17 had one. Link to late payment not tested | **A bit supported** (survey only) |
| Late payment is often about timing or money, not unwillingness | 1 comment on fund crunch; 1 on forgetting; P1 vague "time constraints"; no sign of unwillingness | **Not tested** — keep as a rule |
| Asking for money is the hardest part | 2 of 8 usable comments; P2 weak paraphrase; 1 wants reminders (banned) | **Only a few voices** — not proven |
| Meals are the awkward case; trips settle at the end | Survey is trip-heavy (7 of 17); no data on how long each type takes | **Not tested** |
| Couples don't like "you owe me" framing | 0 couples in the survey; not asked in interviews | **Not tested** |
| People doubt the number; unclear split is common | Not asked in the survey; not raised unprompted in interviews; P1 checks Google Pay history | **Not tested** — not a contradiction. P1 does show a new "paid but not sure it is recorded" signal |
| Netting / adjusting is common | 2 of 17 waited to adjust; P2 (weak) says adjust next time | **Weak signal** |
| *(new)* Paid, but not sure it is recorded | P1 direct account; survey did not ask | **New, from 1 person** |
| *(new)* An app made it quick | 2 self-selected comments: "Quick, Cz Gpay split adjust' accordingly"; "Splitwise app made it quick." | **Anecdotal, positive** — only a hint |
| Reminders / notifications | Mixed — but the questions were leading | **Not usable** — and banned by the brief |

**Bottom line:** nothing in the survey or interviews contradicts the engine. Some parts are a bit supported, asking is only a few voices, and unclear record, trust, the card idea and the late payer are still untested. **Nothing is proven.** Public posts cannot give a rate (they are mostly complaints), so the survey gives our first baseline — as a rough proxy only.

## 10. Why the expense stays open even when everyone can see the balance and paying is easy

1. **Seeing the balance is not the same as having a date.** 11 of 17 had no clear date to pay by — so nothing makes day 7 feel like a deadline.
2. **Knowing is not doing.** 12 of 17 knew what they owed and still did not pay or ask the same day — they planned for later, waited, or forgot.
3. **The only way to close it is to ask.** And asking a friend for money feels awkward (2 comments + 1 weak interview). So the balance just sits there.
4. **People may not trust the record.** Who is in, what is shared, what is personal — public posts say this gets messy (not tested in our research). P1 checks Google Pay history and the date to be sure a payment is done.
5. **The app stops at keeping count.** Real paying happens on UPI or cash, and real talking happens on WhatsApp. No tool owns the gap between the note and the close — **that is where ClearBy sits: a clear, fair record with a clear-by date from the group's own habit. No reminders, no rewards, no payment changes.**

---

*Sources: [`BUSINESS_METRIC_DECOMPOSITION.md`](BUSINESS_METRIC_DECOMPOSITION.md) · [`RESEARCH_FINDINGS_INITIAL.md`](RESEARCH_FINDINGS_INITIAL.md) (KF1–KF8, H1–H12) · [`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md) · [`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md) · [`PROBLEM_DEFINITION.md`](PROBLEM_DEFINITION.md) · [`SUCCESS_METRICS.md`](SUCCESS_METRICS.md) · [`RISKS_AND_MITIGATIONS.md`](RISKS_AND_MITIGATIONS.md)*

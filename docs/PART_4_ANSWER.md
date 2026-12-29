# Part 4 — Problem Definition: the brief's questions answered in order

**Status:** final with the evidence available on 2026-12-29 — survey n = 17 (convenience, self-reported, aggregates only) + 2 unique interviews (of 5–6 planned). **Descriptive only; nothing is statistically validated.**
**Backing detail with every label:** [`PROBLEM_DEFINITION.md`](PROBLEM_DEFINITION.md) · **APM one-pager:** [`PROBLEM_STATEMENT.md`](PROBLEM_STATEMENT.md) · **Survey:** [`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md) · **Interviews:** [`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md)

---

## The answer in one breath

Splitwise shows who owes what, and UPI makes paying easy — but neither creates a shared, time-bound obligation. At the moment an expense is written down, the record is often messy, no settle-by date is agreed, and knowing what is owed rarely leads to same-day action. That leaves the only closing move as an awkward personal ask that payers avoid. **That is why expenses stay open past 7 days, and why the fix belongs at the moment of adding — not in reminders or payments.**

---

## 1. Target user segment

| | Segment | Evidence / status |
|---|---|---|
| **Primary** | The **recurring payer / tracker** in **friends meals & outings** and **flatmates / hostel** groups — India, urban, English/Hinglish. The person who usually pays first and logs who owes what. | Public evidence: the paying, logging and chasing fall to this role [KF3, KF4; RE-429c2385, RS070]; survey: paid first or both **14/16**, purely owed **2/16**; group types: Trip 7, Flat rent/bill 4, Food/outing 4, Family 1, Other 1 |
| **Secondary** | **Trips** — defined end point, bigger balances, logging backlog. | Survey: largest single group type (**7/17, 41.2%**); public evidence: trips settle at the end point when logged on time [KF4] |
| **Must also work for** | The **late payer / quiet member** — if the card feels like pressure to them, it fails the group. | H7; **not tested** — only 2/16 survey respondents owed money; no late payer interviewed |
| **Not target** | Couples (debt framing rejected, KF5); chronic free-riders (H12). Groups whose deliberate norm is month-end clearing are valid users and must not be judged as failing (KF2). | Public evidence [hypothesis] |
| **Unknown** | Age, income, non-metro voice | Not asked / not verified |

**Why this segment:** they do the work of recording, carry the social cost of chasing, and decide what gets written in the app at the moment an expense is added — so they have the pain *and* can act on the fix. Survey context: groups of 3+ in **14/17 (82.4%)**; per-person share ₹2,000+ in **10/17 (58.8%)**; 10/17 tracked in a payment app (Google Pay 8, PhonePe 2), 5/17 in Splitwise. The survey is trip-heavy; the 2 interviews have no timeline/role/group-type data.

## 2. Scenario in the group-expense journey

**The stretch between "added" and "settled":** the expense has just been written down (or is about to be, often from a messy note hours or days later), and the group has to answer — *who owes what, for what, and by when?*

- The metric clock starts at **added**; the expense only counts if **every** participant's share is paid and recorded within 7 days (Part 2).
- The app stops at keeping count. The closing conversation happens elsewhere: chasing on WhatsApp, paying by UPI/cash, then remembering to mark it settled.
- Evidence: trip logs added days after return [E: RE-73c140e3, RS055]; "too lazy to actually calculate and add" [E: RE-7511f73f, RS050]; personal items and subgroups in trips [E: RE-88ef63d9, RS011; RE-436321c6, RS069]; people keep parallel proof to check numbers [E: RE-87b8207a, RS072]; "settle up" misunderstood [E: RE-a6814c1c, RS006].
- Primary research: **11/17** had no clear date to settle; **12/17** did not pay or ask the same day even when they knew what was owed. One interviewee paid outside the app and checked Google Pay history + date to confirm [P1].

## 3. Product outcome we intend to influence

| Gate | Product outcome | Product influence |
|---|---|---|
| **G1 Logged clearly** | **Clear first draft** — who paid, for whom, split rule, personal items excluded, ambiguity flagged | High |
| **G2 Seen & accepted** | **Trusted share** — plain restatement, auditable trail, no shame language | High |
| **G3 Triggered ≤7 days** | **Visible clearing expectation** — group's own clearing point stated; if none, pick one inside 7 days | Partial |
| **G4 Acted on** (clarity half) | **Lower social cost of the ask** — neutral record, explicit shared rule; never a reminder or message | Partial |
| **G5 Paid** | Payment rails / payment steps | **Out of scope** — unchanged |
| **G6 Recorded as closed** | **Recorded closure** — settlement status visible and persistent | Medium / high |

**Business metric:** *% of shared expenses fully settled within 7 days of being added* (Part 2 §1). The card targets G1–G3, the clarity half of G4, and G6 — clarity and a shared date, not payment speed. Leading indicators and guardrails: [`SUCCESS_METRICS.md`](SUCCESS_METRICS.md).

## 4. Root cause (hypothesis consistent with the evidence)

> **Even when the balance is visible and paying is easy, an expense stays open past 7 days when the obligation is not clear, fair and time-bound at the moment it is recorded — so the group has no shared rule to close it, and the only remaining mechanism is a personally costly ask that payers avoid.**

| Failure | What happens | Evidence strength |
|---|---|---|
| **1. Ambiguous obligation** (G1–G2) | Who is in, what is shared, which rule applies is unclear or disputed — common vs personal, guests, leavers, part payments | **[H]** public evidence only (KF6, H11); **not asked** in survey or interviews |
| **2. No shared trigger within 7 days** (G3) | Clearing point is unstated, drifts, or falls beyond 7 days; the balance sits until someone acts | **[SR] partial:** no clear date **11/17 (64.7%)** ("later" 4, nothing said 7); clear date 6/17. Link to late payment not tested |
| **3. The ask is the only closing mechanism — and it is socially expensive** (G4) | Payers avoid chasing; being asked offends; asking gets you labelled "miser" or "cheap" | **[SR + IV] anecdotal:** 2 of 8 usable survey comments + 1 weak interview (P2, interviewer paraphrase) |

**What primary research added beyond the engine:**
- **Knowing what is owed ≠ acting on it:** **12/17 (70.6%)** did not pay or ask the same day — planned later 5, waited for the other person 3, waited to adjust 2, forgot 1, paid in 1–2 days and waited 1 [SR].
- **Closure gap:** P1 has paid by UPI/cash outside the app and checks Google Pay history + date to confirm — *"I know I have done it. I would check the Google Pay transaction history and the date."* [IV, 1 direct account].
- **"Adjust next time":** "I'll add it in Splitwise next time and it will settle" — replaces a direct payment [IV weak, P2 + SR: waited to adjust 2/17].
- **Positive signal:** 2 self-selected comments say an app made settling quick (Google Pay split; Splitwise) [SR, suggestive only].
- **Not a finding:** reminders/notifications (leading questions; and banned by the brief); rewards/ranking/"civil score" (P2; banned by the brief).

**Still on the table [H]:** deliberate monthly batching (H3), liquidity/cash flow (H4), no desire for a neutral record (H1 false), ambiguity is not a real pain (H11 false). With 17 responses + 2 interviews these cannot be ruled out. **Delay is not unwillingness** (KF2): no evidence of unwillingness appeared; one survey comment cites "temporary fund crunch".

## 5. Existing user workarounds

| Workaround | What people do | Evidence |
|---|---|---|
| Paper / spreadsheet records | Pen + bill with initials; Excel/Numbers; custom tools | [E: RE-87b8207a, RS072; RE-14ed0501, RS069; RE-df94465c, RS056] |
| Proof attachments | Keep bills, attach receipts, audit trip expenses, UPI screenshots | [E: RE-0c42687b, RS069; RE-378a8fce, RS069] |
| Netting / cycling / turn-taking | Simplify-debt, most-negative pays next bill, take turns | [E: RE-89c47f9c, RS070; RE-2566f0d2, RS069; RE-1d1d4646, RS066] |
| Pools / kitty / advances | Cash pool on trips; flatmates pool ~₹5k each for rent | [E: RE-97866c35, RS066; RE-bc2bfea2, RS061; RE-9bda74f4, RS072] |
| Informal chasing | WhatsApp reminders, group banter, chasing in person | [E: RE-b365db60, RS049; RE-65b34bcb, RS042; RE-850cbdfa, RS072] |
| Avoidance / write-off | Stop going out, stop paying first, write off ₹25k, block the person | [E: RE-429c2385, RS070; RE-7ee9491b, RS041; RE-38c352a8, RS059] |
| Checking payment history | After paying by UPI/cash, check Google Pay history and date to confirm it was recorded | [IV: P1 direct] |
| Adjust next time / wait | "Add it in Splitwise next time"; wait for the other person; plan for later; forget | [IV weak: P2; SR: 2/17 waited to adjust, 5/17 planned later, 3/17 waited, 1/17 forgot] |

**None of these gives the group a shared, neutral, time-bound record.** Paper and spreadsheets are private; proof attachments are detective work; netting needs trust in the algorithm; chasing is personal; avoidance loses the friendship.

## 6. Why solving it creates meaningful user value

- **Lowers the social cost of the ask** — the record, the rule and the date do the explaining instead of the payer chasing [public evidence + survey comments].
- **Makes the number trustworthy** — an auditable restatement and flagged assumptions answer "what is this for / is this right?" before it becomes a dispute [KF6; hypothesis].
- **Makes the expectation fair and visible** — respects the group's own norm (same day, week, month-end, trip end) instead of imposing a deadline [KF2].
- **Protects the relationship** — less avoidance (not going out, not paying first, writing off) [public evidence].
- **Respects what users asked for and what the brief forbids** — no reminders, no rewards, no payment changes; the user keeps control of what they share.

## 7. Why solving it makes business sense for Splitwise

- **Directly serves the stated goal:** the % of shared expenses fully settled within 7 days of being added is the business metric; settlement is **all-or-nothing** — the slowest participant decides whether the expense counts (weakest-link, Part 2).
- **Closes the loop the product exists for:** "a group-expense product exists to close the loop between spending together and squaring up" (brief). A record that stalls before settlement leaves the core job half done.
- **Removes the workaround that damages the product:** the chase happens in WhatsApp or not at all; a payer who dreads the ask stops going out with friends [E: RE-429c2385, RS070].
- **Fits the constraints:** a clarity layer on the recording-to-clearing hand-off — no payment/UPI change, no nudges.
- **What we cannot claim:** no revenue, retention or market-share uplift from a 3-user test; the business case is metric logic + hypothesis (H12). Survey baseline is a **proxy**: 11/17 (64.7%) self-reported settled within 7 days — convenience sample, not a population rate.

## 8. How the thinking evolved

`Business Metric → Product Outcomes → AI Discovery → Primary Research → Problem Definition`

| Stage | What we learned | What changed in our thinking |
|---|---|---|
| **1. Business metric** | `% of shared expenses fully settled within 7 days of being added`; all-or-nothing per expense; clock starts at *added*; slowest participant decides; no public baseline | Stopped asking "why don't people pay?" and started mapping the **6 gates** between added and settled; payment rails (G5) are outside product reach |
| **2. Product outcomes** | Product can move G1, G2, G6 strongly; G3 and the clarity half of G4 partly; G5 not at all; monthly cycles are functional, not failure | Narrowed the target to **clear + fair + time-bound + auditable + recorded closure**; ruled out reminders, incentives and payment changes |
| **3. AI discovery** | 2,229 public items / 73 sources; KF1–KF8: recording ≠ settling; delay ≠ unwillingness; the ask is the binding constraint (and nudges are banned); meals are the awkward core, trips settle at the end point; trust needs an audit trail; public data is complaint-skewed | Formed the **first root-cause hypothesis** (obligation not clear/fair/time-bound at recording); shortlisted opportunity; wrote H1–H12 to test with users |
| **4. Primary research** | Survey n = 17: 11/17 no clear date; 12/17 not same day; 11/17 self-reported ≤7 days (proxy); 2 of 8 comments on awkward ask/follow-up; 2 say an app made it quick. 2 interviews: P1 checks Google Pay history + date to confirm; P2 (weak) avoids pinging + adjusts next time | Parts **partially supported**, ask only anecdotal, ambiguity/trust/norm/card/late payer **untested**; added **"knowing ≠ acting"** and the **closure gap (G6)**; dropped reminders/rewards as findings; direction unchanged |
| **5. Problem definition** | Evidence closed with 17 survey responses + 2 unique interviews (of 5–6 planned); nothing validated; no evidence contradicts | Statement narrowed to the **recurring payer/tracker at the moment of adding**; fix = ClearBy clarity card with a clear-by date from the group's own habit; next test = 3-user test |

## 9. What the Discovery Engine surfaced vs what primary research said

| What the engine surfaced (public evidence) | What primary research found | Verdict |
|---|---|---|
| **KF1: recording ≠ settling** — the 7-day metric is decided after logging; logging is often late | **12/17** did not pay or ask the same day; **11/17** no clear date; P1 pays outside the app and checks Google Pay history to confirm | 🟨 **Post-recording gap partially supported** (descriptive). Logging lag itself not tested (added-date not asked) |
| **KF1/KF2/H3: clearing norm varies — no universal 7-day trigger** | **11/17** had no clear date/time; 6/17 clear. Link between "no date" and late payment not tested (aggregates only) | 🟨 **Partially supported (survey only)**; interviews did not cover it |
| **KF2/H4: "not paid yet" is often timing or liquidity, not unwillingness** | 1 comment "temporary fund crunch"; 1 "I tend to forget"; P1 "time constraints" (vague); no evidence of unwillingness | ⬜ **Untested** — keep as a principle, do not assume unwillingness |
| **KF3/H10: the social cost of asking is the binding constraint** | 2 of 8 usable comments (follow-up burden; "embarrassing to ask"); P2 weak paraphrase "awkward to ask"; 1 asks for reminders (banned) | 🟨 **Anecdotal only** — not validated |
| **KF4: meals/outings are the awkward core; trips settle at the end point** | Sample is trip-heavy (Trip 7, Flat 4, Food 4, Family 1, Other 1); no timeline-to-settle data to compare group types | ⬜ **Not tested** — sample does not allow the comparison |
| **KF5: couples reject the debt frame** | Couple = 0 in the survey; not asked in interviews | ⬜ **Not tested** — excluded on public evidence only |
| **KF6/H9/H11: trust needs an audit trail; record ambiguity is common** | Survey did not ask; neither interviewee raised it unprompted; P1 checks Google Pay history to confirm a payment | ⬜ **Untested** — not a contradiction; P1 adds a **new closure-gap** signal |
| **H6: offsets/netting are common** | 2/17 "waited to adjust"; P2 describes adjusting next time in Splitwise (weak) | 🟨 **Weak signal** — workaround exists, share unknown |
| **New — closure recording (G6): paid but not sure it is recorded** | P1 direct account; survey did not ask | 🟨 **Emerging** — 1 direct interview account + public evidence |
| **New — app made it quick** (positive, from survey) | 2 self-selected comments: "Quick, Cz Gpay split adjust' accordingly"; "Splitwise app made it quick." | 🟨 **Anecdotal, positive** — suggestive only |
| **Reminder/notification tolerance** | Mixed, but questions were leading in both interviews | ⬜ **Not usable** — do not cite; outside the brief anyway |

**Bottom line:** nothing in primary research contradicts the discovery-engine hypothesis; several parts are partially supported (descriptively), the ask is only anecdotal, and ambiguity, trust, clearing norm, the card idea and the late payer remain untested. **Nothing is statistically validated.** The engine could not (and does not) estimate rates — public data is complaint-skewed (KF8); the survey gives the first baseline, as a labelled proxy only.

## 10. Why expenses stay open for this segment, even when everyone can see the balance and paying is easy

1. **Visibility ends at "who owes what".** It does not create an agreed time to pay. **11/17** had no clear settle-by date — "later" (4) or nothing said (7) — so nothing marks day 7 as a deadline (survey, descriptive).
2. **Knowing is not acting.** **12/17** knew what was owed and still did not pay or ask the same day — they planned for later, waited for the other person, waited to adjust next time, or forgot. A visible balance does not trigger action (survey, descriptive; H5 untested).
3. **The only closer is an awkward ask.** The payer must personally chase, and 2 of 8 usable comments + 1 weak interview say that feels awkward; public evidence adds the "miser/cheap" label fear. So the balance sits (anecdotal).
4. **The record itself may be doubted.** Unclear who is in, what is shared, what is personal, and doubts about simplified balances are documented in public complaints (hypothesis; not tested in our survey or interviews). P1's habit of checking Google Pay history + date shows people verify a payment separately to be sure it is settled (1 direct account).
5. **The app's job stops at keeping count.** Actual clearing happens in UPI/cash and WhatsApp; 10/17 track in a payment app, only 5/17 in Splitwise. So the gap between the record and the close belongs to no tool — that is the moment ClearBy targets: a **clear, fair, time-bound record at the moment of adding**, with a clear-by date from the group's own habit, and **no reminders, rewards or payment changes**.

---

*Sources: [`BUSINESS_METRIC_DECOMPOSITION.md`](BUSINESS_METRIC_DECOMPOSITION.md) · [`RESEARCH_FINDINGS_INITIAL.md`](RESEARCH_FINDINGS_INITIAL.md) (KF1–KF8, H1–H12) · [`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md) · [`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md) · [`PROBLEM_DEFINITION.md`](PROBLEM_DEFINITION.md) · [`SUCCESS_METRICS.md`](SUCCESS_METRICS.md) · [`RISKS_AND_MITIGATIONS.md`](RISKS_AND_MITIGATIONS.md)*

# Part 3 — Primary Research Plan, Survey Checklist & Interview Guide

**Status:** plan, 2026-12-26; **evidence closed 2026-12-29.** **Survey received and reviewed** — 10 questions, **17 responses** (updated from 13 on 2026-12-29; [`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md)); **interviews closed at 2 unique transcripts** of 5–6 planned ([`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md)) — no more people available; the brief allows survey **and/or** 5–6 interviews. This document is the plan and checklist; the results live in the results files.
**Target opportunity:** from [`PROBLEM_DEFINITION.md`](PROBLEM_DEFINITION.md) and [`BUSINESS_METRIC_DECOMPOSITION.md`](BUSINESS_METRIC_DECOMPOSITION.md) — recurring payer/tracker in friends-meal, flatmate and trip groups; the clarity-to-trigger gap at the moment a shared expense is recorded.
**What this must do (brief, Part 3):** test whether the AI-discovered opportunity is real with people who actually shared an expense; cover both fast settlers and slow settlers, and more than one group type; understand the journey from "expense happened" to today; and show how primary research validated or challenged the engine.

---

## 1. What the brief requires (the bar to hit)

- **Survey and/or 5–6 user interviews** with respondents from the chosen segment.
- Every respondent **shared at least one expense with a group in the last 3 months**.
- Include **both** people whose balances usually settle quickly **and** people whose balances tend to stay open.
- Cover **more than one kind of group** (friends/meals/outings, flatmates/hostel, trip).
- Under cover: how the recent shared expense came about and who paid; what happened between added and today; what they did or did not do and why; what they check, trust or doubt; how settling happened or what stood in the way; what they say to the group and what they leave unsaid; what would make settling happen sooner.
- **Never collect:** UPI IDs, bank details, payment screenshots, phone numbers, or names of people in respondents' groups.

---

## 2. Who we recruit

| Dimension | Requirement for this study | Why |
|---|---|---|
| **Screener** | Shared ≥1 expense with a group (≥1 other person) in the last 3 months | Brief requirement |
| **Settlement pattern** | Deliberately recruit **both**: (a) respondents whose most recent shared expense was fully settled **within 7 days of being added**, and (b) respondents whose most recent shared expense was **not fully settled within 7 days** (stayed open, partly paid, or cleared later) | Brief requirement; H3, H4; avoids only fast-settler bias |
| **Group types** | More than one; aim to cover **friends/meals/outings**, **flatmates/hostel/PG**, and **trip**. Take colleague/family respondents if they come, but do not claim coverage on thin evidence | Brief requirement; KF4, §4.8 |
| **Role mix** | At least one **recurring payer/tracker**, one occasional payer, and one person who has been **asked to pay** or was the late settler | H7; public posts are written mostly from the payer's side |
| **Not a target** | Couples as a primary group type (debt framing rejected, KF5); chronic free-riders only | H12; scope |
| **Context** | India, English/Hinglish; try to include at least one non-metro / non-tech voice because the public corpus is urban and tech-skewed | §9 findings; KF8 |
| **Planned numbers** | **Interviews: 5–6** (brief). Survey: whatever is collected by the field close — report actual n; no target invented here | Brief says "survey and/or 5–6 interviews" |
| **How they're found** | Personal networks and snowballing — convenience sample, stated as such. No paid panel claim unless actually used | Honesty about method |

---

## 3. Consent, privacy and safety rules (apply to survey and interviews)

**Never collect or write down:** UPI IDs, bank details or account numbers, payment screenshots or proof, phone numbers, e-mail addresses, home addresses, names of people in the respondent's groups (use "my flatmate", "A", "B"), full names of respondents (use a pseudonym / participant code P1…P6), or screenshots of chats/ledgers.

| Rule | How it is applied |
|---|---|
| Use initials or letters only | "Member A paid for the cab" — never real names |
| Amounts | Bands in the survey; approximate amounts in interviews only if the respondent offers them; no payment records, no screenshots |
| Recording | Written notes by default; audio only with explicit recorded consent; stop/pause any time; delete on request |
| Voluntary | No obligation to answer any question; can withdraw up to the analysis date; no incentives |
| Quote use | Short anonymised quotes (≤25 words) with participant code only; consented at the start |
| Accidental PII | If it is said or typed anyway, do not write it down; leave it out of notes and analysis |
| Storage | Notes in a single file keyed by participant code, no contact details in the same file |
| Survey intro | One paragraph: purpose (student PM case study on shared expenses), voluntary, anonymous, "please don't type names, UPI IDs or phone numbers", data used only in aggregate / short anonymised quotes, contact for withdrawal (the Fellow — not the name; use a field alias) |

**Consent script (interviews, ~30 seconds):** "Thanks for helping with a student PM case study on how groups split and settle shared expenses. This is a 30-minute chat, voluntary — skip any question, stop any time. I'll take notes under a code, not your name. Please don't share UPI IDs, phone numbers, bank details or screenshots, and use initials for people in your group. Is it okay if I quote you briefly and anonymously in my write-up? Do you have any questions before we start?"

---

## 4. Survey — review checklist for the existing survey

Check the user's survey against each row. **Essential** rows must be present (or covered in interviews); **recommended** rows strengthen the analysis. Do not add leading or judgemental options; keep the "prefer not to say" option.

| # | Block | What the question must capture | Example wording (adapt) | Why / maps to | Priority |
|---|---|---|---|---|---|
| **S0a** | Screener | Shared ≥1 expense with a group in the last 3 months (with another person) | "In the last 3 months, have you shared an expense (meal, trip, rent, bill, outing) with at least one other person that had to be paid back or split?" | Brief | **Essential** |
| **S0b** | Screener | Group type(s) | "Which kind of group was this? Friends/meals/outings · Flatmates/hostel/PG · Trip · Colleagues/office · Family · Partner/spouse · Other (please specify)" | Brief; report by group | **Essential** |
| **S1a** | Anchor — most recent shared expense | What it was and when | "Think about your most recent shared expense in the last 3 months. What was it for?" (short text) + "Roughly when was it paid, and when was it added/recorded?" (same day / 1–2 days later / 3–7 days later / more than a week later / not recorded) | KF1, H2; logging lag diagnostic | **Essential** |
| **S1b** | Anchor | Who paid, group size, amount band, how it was tracked | "Who paid? (me / another person)" · "How many people were in the group, including you? (2–3 / 4–6 / 7+)" · "Approximately how much was the expense? (<₹500 / ₹500–2,000 / ₹2,000–10,000 / ₹10,000+ / prefer not to say)" · "Where was it recorded? (Splitwise / Google Pay or PhonePe split / spreadsheet / memory or paper / not recorded)" | Segment cuts; Part 2 §5 | **Essential** |
| **S2a** | Clearing timing | When the group expected it to be settled when the expense was added | "When was the group expecting this to be settled, if at all? Same day · Within a week · Month-end or salary day · End of the trip · Whenever we next settle up · No expectation · Not sure" | G3; H3 | **Essential** |
| **S2b** | Clearing timing | When it was actually fully settled | "By what point was every person's share paid? Same day · 2–7 days later · 8–30 days later · More than a month later · Some shares still unpaid · Not yet settled" | LI-7; baseline | **Essential** |
| **S2c** | Clearing timing | Cleared by the group's own expected point? | "Did it clear by the point you expected?" (yes / no / partly / no expectation) | LI-4; H3 | Recommended |
| **S3a** | How it was settled | Mode of settlement | "How was the last share cleared? Settled in the app · UPI transfer · Cash · Adjusted against another expense · Waived/written off · Still open · Other" | H6; offsets count only if recorded | **Essential** |
| **S3b** | Closure recording | Was the payment marked settled / did the balance remain visible? | "After the last share was paid, was the expense marked as settled (in the app/record)? Same day · Later · Still showing as open · It was never recorded · Not sure" | G6; KF6 | Recommended |
| **S4** | Why it stayed open (or would have) | Reasons for delay — multi-select + open text | "What, if anything, held it up? Nothing — it cleared on time · Waiting for salary · Cash was tight that week · Forgot · Assumed we'd settle all together · Nobody raised it · Asking felt awkward · Wasn't sure how to split/settle it · Disagreement about the amount · Other (please specify)" | G4/G5; H4; never treat as unwillingness | **Essential** |
| **S5a** | The ask | Did anyone have to ask for the money? Who? | "Did anyone have to ask for the money? No — it cleared without asking · Yes — the person who paid · Yes — someone else · Not cleared yet" + "If you asked, how did it feel?" (comfortable 1–5) + optional text | G4; H10 | **Essential** |
| **S5b** | The ask (reverse) | Has the respondent been asked to pay — how did it feel? | "Has someone ever asked you to pay them back for a shared expense? How did it feel?" (open, optional) | Captures the late-settler / debtor side (H7) | Recommended |
| **S6a** | Ambiguity | What, if anything, was unclear about the expense | "Was anything unclear about this expense? Who was included · Who paid for what · How it was split · Which items were personal · Who had already paid · Nothing was unclear" | G1; H11 | **Essential** |
| **S6b** | Trust | Did they accept the share first time; did they check/doubt the number; trust rating | "Did you accept your share as correct first time? (yes / no — why?)" · "Did you check the balance?" (didn't check / checked lightly / checked carefully / disputed it) · "How much do you trust that the balance shown is right?" (1–5) | G2; H9 | **Essential** |
| **S7a** | Norms & roles | Group's usual clearing rhythm; who pays first; who settles last | "In this group, when do people usually settle? (same day / within a week / month-end / salary day / end of trip / mixed / other)" · "Who usually pays first?" (me / rotates / same person / varies) · "Who usually settles last?" (me / another person / varies / no pattern) | H3, H8, target segment | Recommended |
| **S7b** | Improvement | What would make settling happen sooner for them | "What would make it easier or faster for your group to settle? (choose up to 2 + open)": a clear rule/date at the time of adding · clearer record of who owes what · more reminders (note: product can't do this) · easier payment · lower amount/other · nothing | Part 4 §6; interview probe; also tests constraint tension | Recommended |
| **S7c** | Concept probe (optional in survey) | Reaction to a neutral restatement + agreed clear-by date | Show a 3-line description: "A card restates what the note says, shows who owes what and by when your group normally clears, and flags unclear lines as questions — no reminders, no payments." · Would this help you? (yes/no/not sure) · Would a clear-by date from your group's own norm feel helpful or imposed? (1–5) | H5, H9, H10 | Optional |
| **S8** | Context/demographics (keep minimal) | City type; age band; gender — optional | Metro / non-metro; age band; prefer not to say | Coverage check; no persona invention | Optional |
| **S9** | Interview invite | Separate opt-in without mixing into anonymous survey data | A separate form/field collecting only an alias + contact, stored separately, with consent | Recruiting interviews | Optional |

**Survey review outcome (reviewed 2026-12-26; counts updated 2026-12-29 to 17 responses — full detail in [`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md) §5):**

| Check | Result |
|---|---|
| Source / link / number of responses | User-supplied response summary (10 questions, **17 responses**, updated from 13); fielding dates/channel/platform **not supplied**; treated as convenience sample |
| Which rows above it covers | **Covered:** S0a (Q1: 15/17 pass), S0b (Q2: Trip 7, Flat rent/bill 4, Food/outing 4, Family 1, Other 1 unclear), S1b (Q5 role, Q3 size, Q4 amount band, Q6 tracking), S2b (Q9: ≤7 days 11/17 = 64.7%). **Partial:** S1a (what only — no when/added-date), S2a (Q7 agreement yes/later/nothing — no norm type), S4 (Q10 open text only, 12 replies, 8 usable comments), S7a (Q5 role, Q7 only). **Missing:** S2c, S3a, S3b, S5a, S5b, S6a, S6b, S7b, S7c, S8, S9 |
| Rows still uncovered (optional future interviews only) | S6a ambiguity, S6b trust/checking, S5a/S5b the ask (incl. late payers), S2a norm type + S2c cleared by expectation, S3a settlement mode, S3b closure recording, S1a logging lag (when added/recorded), S7c concept probe, S7b improvement wish; if 3–4 more people become available: ≥2 slow settlers incl. ≥1 late payer, flatmates + friends/meals, ≥1 non-metro. Not a blocker — evidence closed with 2 interviews |
| Any PII-collecting or leading questions | **None found.** No names/UPI/phone/bank/screenshot questions; wording neutral; Q10 open. No PII in the data shared |
| Ready to field? | Already fielded (17 responses) — safe to report as-is. Optional follow-up wave or raw anonymised response sheet would add crosstabs (Q9 × Q7/Q2/Q5/Q8/Q6) |

---

## 5. Interview guide (5–6 interviews, 30–35 minutes)

**Interviewer rules:** ask about *the most recent shared expense* and let the respondent talk; ask open questions, then probe; **never suggest** that late payment means unwillingness; do not argue or judge; don't name the product idea until the concept probe; silence is fine; write short verbatim fragments, not whole sentences.

| Section | Time | Questions |
|---|---|---|
| **0. Intro & consent** | 2′ | Consent script (§3). Reminder: initials only, no UPI/phone/bank/screenshots. |
| **1. Warm-up — the groups** | 3′ | "Which groups do you share expenses with most often? (flatmates, friends, trips, family…)" · "How does your group usually keep track — app, spreadsheet, memory?" · "Who usually ends up paying first? Who usually settles last?" |
| **2. Anchor — most recent shared expense** | 8′ | "Tell me about the last shared expense you had with a group — what was it, who paid, who was included, roughly how much?" · "When did it happen, and when was it added or recorded (if at all)?" · "What happened next?" · "When did you expect it to be settled — same day, a week, month-end, end of trip, whenever?" · "When was every person's share finally paid? How was it paid?" · "If it is still open, what has happened so far?" |
| **3. Why it settled then (or stayed open)** | 5′ | "What made it settle quickly / what slowed it down?" · "Was it ever discussed? Who raised it, what was said, what was left unsaid?" · "Has anyone ever asked you to pay — how did that feel?" · (If they have another expense that went differently) "Think of one that stayed open longer — what was different?" |
| **4. Ambiguity & fairness rules** | 5′ | "In that expense, was anything unclear — who was in, who paid for what, how it was split, personal items, someone who joined late or left early?" · "Tell me about the last time someone disagreed about a split — how was it resolved?" · "What counts as shared and what is personal in your group?" (H11) |
| **5. Trust & checking** | 4′ | "Do you check the balance/amount? What do you check?" · "Has a balance ever looked wrong to you? What did you do?" · "What makes you trust the number — or doubt it?" (H9) |
| **6. The ask, and the workarounds** | 4′ | "When someone owes you, what do you do? What do you avoid doing?" · "Have you ever let a small amount go? Why?" · "Have reminders/nudges ever worked on you?" (listening only — product cannot use them) |
| **7. Concept probe (only after 2–6)** | 3′ | Show or read a real ClearBy card (e.g., Trip sample) **or** the 3-line description: "A card restates your note, lists open questions, shows who owes what and by when your group normally clears — no reminders, no payments." · "What do you make of this?" · "Would it have helped with the expense you described? How?" · "Would anything about it feel awkward or unnecessary to you or your group?" · "If the group agreed a clear-by date, would that feel helpful or imposed?" · "What should it never do?" (H5, H9, H10, H12) |
| **8. What would make settling sooner** | 2′ | "If you could change one thing so your group settles sooner — without reminders or rewards — what would it be?" · "Anything else I should have asked?" |
| **9. Close** | 1′ | "Is it okay to quote a short anonymised line?" · Thanks; confirm participant code and no PII in notes. |

**After the interview (10 min):** fill the record sheet below the same day. Do not record audio/notes with names; key everything by participant code.

---

## 6. Interview record sheet (one per participant, no PII)

| Field | Value |
|---|---|
| Participant code (P1…P6) | |
| Group type (friends/meals · flatmates · trip · colleagues · family · other) | |
| Role (recurring payer/tracker · occasional payer · was asked to pay · other) | |
| Fast or slow (most recent shared expense settled ≤7 days of being added? yes / no) | |
| Who paid / group size / amount band (if offered) | |
| Was it added same day, later, or never? | |
| Expected clearing point (same day · week · month-end · salary day · trip end · none · unsure) | |
| Actual clearing (fully settled ≤7 days · later · partly · still open) | |
| If open: what did they do / not do, and why? | |
| Trust: checked? accepted first time? doubt? why? | |
| The ask: did anyone ask, who, how, how it felt; being asked | |
| Ambiguity / rules that came up | |
| Quote (≤25 words, verbatim, anonymised, consented) | |
| Supports / challenges which hypothesis (H1–H12) and which Part 2 gate (G1–G6) | |
| Surprise / contradiction / interviewer note | |

---

## 7. Analysis and write-up plan

1. **Within 24 h** per interview: fill §6; store in `docs/PRIMARY_RESEARCH_RESULTS.md` (to be created) with the survey analysis once in.
2. **Survey tabulation:** count of respondents; n per question; counts and % with n shown (no inferential claims — convenience sample); baseline LI-7 (self-reported 7-day full settlement); cuts by group type, fast vs slow, role; open-text themes.
3. **Interview analysis:** descriptive themes anchored to the Part 2 gates (G1–G6) and hypotheses H1–H12; a hypothesis is marked **validated** only if several participants give direct accounts supporting it; **challenged** if accounts contradict it; otherwise **mixed/inconclusive**. Write the contrary cases down.
4. **Update [`PROBLEM_DEFINITION.md`](PROBLEM_DEFINITION.md) §7 and §10:** validated / challenged / not tested; change the problem definition if the evidence demands it.
5. **Feed the deck:** one slide on primary research (method, n, who, what validated/challenged); honest limitations (convenience sample, self-report, small n).
6. **Never:** quote without consent; attribute a view to more people than said it; generalise to "Indian users"; convert "no data" into a finding.

---

## 8. Status

| Item | Status |
|---|---|
| Consent script, privacy rules | ✅ drafted here |
| Survey review checklist | ✅ drafted; ✅ survey reviewed 2026-12-26, **counts updated 2026-12-29 to 17 responses** — see [`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md) |
| Interview guide 5–6 | ✅ drafted; 🟨 **2 unique interviews conducted** (of 5–6 planned) — evidence closed 2026-12-29; see [`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md) |
| Record sheet | ✅ drafted |
| Baseline and validation results | ✅ **final with available evidence:** survey tabulated (**n = 17**): self-reported 7-day settlement 11/17 (64.7%); clear agreed date 6/17 (35.3%); did not pay/ask same day 12/17 (70.6%); 2 interviews analysed in [`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md); validation labels in [`PROBLEM_DEFINITION.md`](PROBLEM_DEFINITION.md) §7 |

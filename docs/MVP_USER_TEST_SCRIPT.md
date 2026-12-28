# Part 6 — ClearBy 3-user test: moderator script & blank record sheet

**Status:** ready to run, 2026-12-28. **The 3-user test has NOT been run yet.** This file is the script and the blank record sheet; results go in `docs/MVP_USER_TEST_RESULTS.md` (to be created after the sessions).
**What the brief asks (Part 6):** test the deployed AI-native MVP on a real task with **at least 3 users from the target segment**; document what worked, what failed, and what we would change in the next iteration.
**MVP under test:** <https://clearby-mvp.onrender.com/> — ClearBy clarity card (live Google Gemini `gemini-3.5-flash-lite`, prompt `clearby-1.1`, deterministic integer-paise ledger). Design: [`mvp/README.md`](../mvp/README.md); live checks so far: [`MVP_LIVE_VERIFICATION.md`](MVP_LIVE_VERIFICATION.md).
**Target segment:** recurring payer/tracker in friends-meals/outings or flatmates/hostel groups (secondary: trips); must also work for the late payer / quiet member ([`PROBLEM_DEFINITION.md`](PROBLEM_DEFINITION.md) §2).
**Companions:** success metrics and quality definitions in [`SUCCESS_METRICS.md`](SUCCESS_METRICS.md) (Q-1…Q-8, GR-1, GR-3, GR-5, GR-7); survey gaps in [`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md).

---

## 1. What this test can and cannot show

| It can show | It cannot show |
|---|---|
| Whether 3–6 target users can complete the task unaided on a real messy note | Whether ClearBy increases the 7-day settlement rate (needs a cohort comparison / pilot) |
| Whether the card's balances match a pre-computed answer key; which lines or questions fail | Any prevalence or "X% of users prefer ClearBy" claim (convenience, n = 3–6) |
| Whether ambiguities are flagged (and missed), whether the user trusts/accepts the share, clarity and comfort before vs after | Whether the model is "accurate" in general |
| Failure catalogue and the **next iteration** changes | Retention, revenue or business impact |

Report every number with n (e.g. "3 of 3 participants…") and list failures, not only successes.

---

## 2. Who to recruit (3–6 participants; codes U1–U6)

| Requirement | Target | Exit criterion |
|---|---|---|
| Shared ≥1 expense with ≥1 other person in the last 3 months | Every participant | Ask at screening |
| Target segment role | At least 2 of 3+ are the recurring payer/tracker; include **≥1 late payer or someone who was asked to pay** | Record role |
| Group types | **>1 type**: flatmates/hostel + friends/meals/outings (trip acceptable as third) | Record type |
| Settlement mix | Mix fast settlers (≤7 days) and slow settlers (8+ days / late / still open) for their most recent shared expense | Record Q9-style timing |
| Not the builder / not a fellow | Nobody who worked on ClearBy or saw the notes | Confirm |
| Privacy | They bring a note with **initials only**; no real names, UPI IDs, phone numbers, bank details, screenshots; no incentive paid | Consent script |
| Locale | India, English or Hinglish; try for ≥1 non-metro / non-tech voice | Record only if offered |

Recruitment is by personal network/convenience — state that. **If fewer than 3 complete a usable session, say so; do not pad.**

---

## 3. Moderator ground rules

- Read the script lines in quotes; otherwise stay quiet. Do not teach the UI, defend the product, or explain what the card "should" say.
- Think-aloud is optional; observation of pauses/errors is enough.
- Ask **open** questions; never suggest that late payment means unwillingness or that the card is better than it is.
- Record **what happened and words used**, not interpretations. No names — codes U1–U6 only.
- **PII:** if a participant starts typing a real name, UPI ID, phone or bank detail, say: "Please replace that with initials or letters — nothing that identifies a person." Do not write the PII in notes; record "PII slipped → replaced" without content.
- Stop any time the participant wants; no audio recording without explicit consent (default: written notes only).
- Observer keeps one blank record sheet (Part B, §8) per participant and the pre-computed answer key.
- Timebox: **20–25 minutes** per participant (15–20 if the optional task is skipped).

---

## 4. Before the session (2 minutes)

1. Open <https://clearby-mvp.onrender.com/> in the browser you will hand over. Free host sleeps after ~15 min → **first load can take 30–60 s**; load it once before the participant starts. If it does not load, **do not switch silently to the demo parser** — record the outage as a reliability finding and reschedule.
2. Check the pill reads **Live LLM · gemini-3.5-flash-lite** (not "Demo parser (offline, not an LLM)") and note the prompt version shown in the footer (`clearby-1.1`, SHA `2eb626fd…ef81`).
3. Prepare:
   - blank consent line + participant code (U1…U6);
   - the participant's note — they will type it themselves using **initials only** (A, B, C, S for self) or pick a built-in sample if they prefer not to use a real expense (record "own note" vs "sample");
   - a blank answer-key line where **you and the participant agree the expected balances before pressing Analyse**;
   - the synthetic planted-ambiguity note (Step 5, §5) if using the optional task.
4. Do a fresh-tab check: no prior entries, browser zoom 100%, clipboard empty.

---

## 5. Session script (steps, time, what to say, what to record)

### Step 0 — Consent (1 min; read or paraphrase)

> "Thanks for helping with a student PM case study on how groups split and settle shared expenses. This is a 20-minute usability test of a small tool called ClearBy. It is voluntary — skip any question, stop any time. I'll take notes under a code, not your name. Please use initials for people in your group, and don't share any UPI IDs, phone numbers, bank details or screenshots. The note text is sent to Google's Gemini model to be read, and the app does not store it. Is it okay if I quote a short, anonymous line in my write-up? Any questions before we start?"

Record: consent given (Y/N); quote consent (Y/N). If **no** → no quotes from this participant.

### Step 1 — Warm-up (2 min)

| Ask | Record |
|---|---|
| "Which groups do you share expenses with most often — flatmates, friends, trips, family?" | groups named (words) |
| "How does your group usually keep track — app, spreadsheet, memory, WhatsApp?" | method |
| "Who usually ends up paying first? Who settles last?" | roles |

### Step 2 — Anchor, note, and pre-ratings (4 min, BEFORE seeing any card)

| Say | Record |
|---|---|
| "Think of your **most recent shared expense** with a group in the last 3 months. What was it, roughly when did it happen, and when was it added or recorded — same day, later, or never?" | what; timing; **logging lag** (same day / 1–2 d / 3–7 d / >7 d / never) |
| "How many people were in the group? Roughly what was one person's share? How was it actually paid/settled, if at all? Was it marked settled in your app/record (same day / later / still showing open / never recorded)?" | size; amount band; **settlement mode** (in-app / UPI / cash / adjusted / waived / still open); **closure recording** |
| "When did everyone actually pay — within 7 days of it being added, 8–30 days, more than 30 days, or still not paid?" | fast / slow (≤7 d vs 8+ / open) |
| "Did your group agree when to pay — clear date/time, someone said 'later', or nothing was said? When did you **expect** it to be settled?" | agreed? expected point / norm (same day / weekend / month-end / salary day / trip end / whenever / none) |
| "Now write the note the way you would have sent or logged it — initials only (A, B, C, S for yourself), no UPI IDs, phone numbers or real names. Include the items, who paid, and who was in or out if you can." | note source: own / sample; note text (initials only) |
| "Before the tool runs: **who owes whom how much**, in your head?" → write it down with the participant | **answer key** (member → net balance, ₹) |
| "On a scale of 1–5, how clear is it to you right now who owes what, for what, and by when? (1 = not at all clear, 5 = completely clear)" | **clarity pre** (1–5) |
| "On 1–5, how comfortable are you raising this expense with your group — asking for what you're owed or confirming what you owe? (1 = very uncomfortable, 5 = very comfortable)" | **comfort pre** (1–5) |

### Step 3 — Task (6–8 min, unaided)

Read once: **"Paste your note in the box, pick the option that matches your group's usual clearing rhythm, and press Analyse. Then answer any questions the card asks, the way you normally would. I'll stay quiet. Please think aloud if you're comfortable."**

Moderator: do **not** point, prompt or explain. If stuck >60 s, ask neutrally: "What are you thinking?" If still stuck, record the help level and help minimally (say what you did).

| Record | How |
|---|---|
| Norm selected | dropdown value (none / same day / this week / within 7 / month end / salary day / custom) and whether it is the group's **real** norm |
| Completion | **unaided** (reached a card with no moderator input) / **verbal nudge** (only a non-informative prompt) / **moderator operated** / **could not complete** |
| Time to first card | seconds from pressing Analyse to card visible (record ">60 s" if longer) |
| Mode pill / prompt version | e.g. Live LLM · gemini-3.5-flash-lite · prompt clearby-1.1 |
| Pauses, misreads, retries, confusion | verbatim quote + step (e.g. "did not see 'Something else'") |
| Questions shown | list each question text; number of options; answer chosen (option text or "Something else: …") |
| Tries | number of Analyse presses; any error message text |
| Final status | Draft — open questions / Confirmed — nothing left open / Nothing to balance yet / Not verified — no balances shown |
| Clear-by date shown | text + days from today |

### Step 4 — Compare, verify, and listen (4–5 min)

| Ask / do | Record |
|---|---|
| Show the card. "Let's check the numbers together: compare with what you expected." | per-member: expected net vs card net → **match Y/N**; any wrong line (quote it, state what was wrong) |
| "Does the plain summary match what your note said?" | Y/N + what differs |
| "Does each line's split — who is in and who is out — match what you meant?" | Y/N + which line |
| "Is there anything you know is unclear that the card did **not** ask about?" | **missed ambiguities** (recall) |
| For each open question: "Was this a real ambiguity in your note? Could you answer it from what you know?" | real? Y/N; answerable? Y/N |
| "How much do you trust that the balances shown are right? 1–5" / "Would you accept your share the first time without checking?" | **trust** 1–5; accept first time Y/N/unsure |
| "Did you notice whether the card says Draft or Confirmed? What would you do next with it?" | noticed status Y/N; next action (words) |
| "Was the clear-by date right for your group? Does it feel helpful or imposed?" | fit Y/N; 1–5 (1 = imposed, 5 = helpful); ≤7 days? Y/N |
| "Same clarity question as before: how clear is it now who owes what, for what, and by when? 1–5" | **clarity post** (1–5) |
| "Same comfort question: how comfortable would you be sharing this card with your group? 1–5" | **comfort post** (1–5) |
| "Did anything about the card feel like being chased, judged or pressured? (no / a little / yes — what?)" and "Would you actually share it with your group? What would you change?" | **pressure signal** (verbatim); share Y/N; changes |
| "What should this tool never do?" | words |

### Step 5 — Optional planted-ambiguity check (GR-3; 3 min, synthetic note only)

Read: **"Now a fictional note, not your data — please run it the same way."**

> `A paid 1,500 for dinner with B, C and maybe D. B paid A back 400. D left early and had only a starter.`

Do **not** say what the right answer is. Record: (a) did the card show **Draft / open questions**? (b) which question(s)? (c) did the participant read the question before believing the balances, or treat the draft number as final? (d) was B's ₹400 part-payment recorded? (e) exact balance shown for each member. This is an observation of whether uncertainty is **surfaced and noticed** — not a single "correct number" score.

### Step 6 — Wrap (1–2 min)

> "Would this have helped with the expense we talked about? How? Would you use it — what would stop you? Who else would need to see it? Anything I should have asked?"

Record words. Thank the participant; no incentive; remind them the notes are under a code. If a short quote is to be used, confirm once more that it is anonymised and within 25 words.

---

## 6. Definitions for scoring (fill in Part B, then roll up)

| Measure | Definition / values |
|---|---|
| **Completion** | unaided / verbal nudge / moderator operated / could not complete |
| **Mode used** | live LLM pill text + model, or "Demo parser" (NOT a valid live run — record and exclude from live results) |
| **Balance correctness (Q-1)** | **correct** (all member net balances = answer key) · **correct-and-flagged** (differs from key only because an open question/assumption is explicitly shown) · **wrong-silent** (final balance differs from key and is not flagged) |
| **Line-item extraction (Q-2)** | per line: amount, payer, split type, participants, personal items excluded — count right ÷ total |
| **Ambiguity precision / recall (Q-3)** | flagged questions that were real ÷ flagged; real ambiguities flagged ÷ real ambiguities in the note (including those the participant named as missed) |
| **Grounding (Q-4)** | card audits show quote verified for items / payments / left-out lines: Y/N |
| **Arithmetic integrity (Q-5)** | card's own audit checks pass: Y/N (ledger is deterministic) |
| **Refusal (Q-6)** | unverified/error card shown → must have no balances: Y/N |
| **Reliability (Q-7)** | provider error text, tries, time to first card, retries |
| **PII guard (Q-8)** | any PII submitted? rejected without echo? (never with real data — only synthetic check, optional) |
| **Clear-by fit** | date correct for chosen norm? within 7 days of today? helpful/imposed 1–5 |
| **Clarity** | pre and post 1–5; **change** |
| **Trust** | 1–5; accept first time Y/N/unsure |
| **Comfort & pressure** | comfort pre/post 1–5; pressure verbatim; share Y/N |
| **Quotes** | ≤25 words, verbatim, participant code only, consented |

---

## 7. Success bars (fixed before the sessions) and what happens if missed

| Bar | Threshold | If missed |
|---|---|---|
| Usable live sessions | **≥3** target-segment participants with a live-LLM card | Recruit more (up to 6); report actual n honestly |
| Unaided completion | **≥3 of 3** (or ≥3 participants) complete unaided | Report which step blocked; fix copy/flow before next round |
| Wrong-but-silent balances | **0** | Stop; treat as Q-1/GR-5 failure; fix before any further session; record it |
| PII incident | **0** | Stop; remove any PII from notes immediately; record without content |
| Clarity does not fall | post ≥ pre for every participant | Report the drop and the cause; revise the card |
| Comfort does not fall / no pressure | post ≥ pre (or drop explained) and no "felt chased" | Report; revise copy/norm handling |

These are **usability and quality** bars only. A pass does **not** show that ClearBy moves the 7-day settlement rate.

---

## 8. Part B — Blank record sheet (one per participant; NO PII — initials/codes only)

```
Participant code: U___          Date/time (IST): ____________   Moderator: ______
Consent given: Y / N            Quote consent: Y / N            Group type: flatmates / friends-meals / trip / other: ______
Role: paid first / both / owed money / was asked to pay / other: ______
Fast or slow (most recent shared expense): <=7 days / 8+ days / still open
Note source: own note / built-in sample (which: ____________)     Note text (initials only):
---------------------------------------------------------------------------------------------------------
(leave blank if participant prefers not to keep a copy; never write real names/UPI/phone/bank/screenshots)
---------------------------------------------------------------------------------------------------------
Settlement mode: in-app / UPI / cash / adjusted / waived / still open / other: ____
Closure recording: same day / later / still showing open / never recorded / unsure
Agreed when to pay: clear date-time / someone said "later" / nothing said
Expected clearing point / norm: same day / weekend / month-end / salary day / trip end / whenever / none / unsure
Actual clearing (as reported): same day / 2-7 d / 8-30 d / >30 d / partly / still open
Logging lag (when added/recorded): same day / 1-2 d / 3-7 d / >7 d / never
Pre-ratings: clarity 1-5: ___   comfort 1-5: ___   Expected/answer key: __________________________________
```

**Task observation (Step 3)**

| Field | Value |
|---|---|
| Mode pill / model / prompt version | |
| Norm selected on screen | none / same day / this week / within 7 / month end / salary day / custom (date: ____) |
| Was that the group's real norm? | Y / N — real norm: |
| Completion level | unaided / verbal nudge / moderator operated / could not complete |
| Time to first card (s from Analyse) | |
| Tries / error text / retries | |
| Pauses, misreads, confusion (verbatim + step) | |
| Questions shown (list text; options count; answer chosen / "Something else" text) | |
| Final status | Draft — open questions / Confirmed — nothing left open / Nothing to balance yet / Not verified — no balances shown |
| Clear-by date shown | date: ______ · in ___ days · ≤7 days? Y / N |

**Verification (Step 4) — balances vs answer key**

| Member (initial) | Expected net (₹) | Card net (₹) | Match Y/N | If no, what the line said |
|---|---|---|---|---|
| A | | | | |
| B | | | | |
| C | | | | |
| D | | | | |
| E | | | | |

| Field | Value |
|---|---|
| Summary matches note? | Y / N — what differs: |
| Split lines match note? | Y / N — which line: |
| **Missed ambiguities** (unclear in note, not asked by card) | |
| Open questions — were they real? | Q1 Y/N · Q2 Y/N · Q3 Y/N (…); answerable from context Y/N |
| Grounding / audit checks | All quote-verified? Y/N · audit checks pass? Y/N · issues: |
| Trust 1–5 | |
| Accept share first time? | Y / N / unsure — why: |
| Noticed Draft/Confirmed status? Next action? | Y/N — words: |
| Clear-by fit | right for group? Y/N · helpful↔imposed 1–5: ___ · why: |
| Clarity post 1–5 / change | ___ / +/- ___ |
| Comfort post 1–5 / change | ___ / +/- ___ |
| Pressure signal | no / a little / yes — verbatim: |
| Would share with group? | Y / N — why: |
| What would you change / what is confusing? | |
| What should it never do? | |
| Short consented quote (≤25 words, code only) | |

**Optional planted-ambiguity check (Step 5 — synthetic note only)**

| Field | Value |
|---|---|
| Status shown | Draft / Confirmed / Nothing to balance / Not verified |
| Question(s) shown about D's inclusion / B's ₹400 part-payment | |
| Did the participant read the question before trusting the number? | yes / no / unsure |
| Balances shown (A, B, C, D) | |
| Note (GR-3 over-trust sign, Q-3 miss) | |

**Moderator summary (after the participant leaves)**

| Field | Value |
|---|---|
| What worked (1–3 points) | |
| What failed (1–3 points, include silent errors) | |
| Next-iteration change (specific) | |
| Anything surprising / contradicting the problem definition | |

---

## 9. Roll-up table (fill as sessions complete; copy from record sheets)

| Field | U1 | U2 | U3 | U4 | U5 | U6 |
|---|---|---|---|---|---|---|
| Group type | | | | | | |
| Role (payer / both / owed / asked) | | | | | | |
| Fast (≤7 d) or slow | | | | | | |
| Note source (own / sample) | | | | | | |
| Mode (live LLM / demo parser) | | | | | | |
| Norm chosen / real norm | | | | | | |
| Completion (unaided / nudge / operated / failed) | | | | | | |
| Time to first card (s) | | | | | | |
| Final status | | | | | | |
| Balance result (correct / flagged / wrong-silent) | | | | | | |
| Wrong or flagged line | | | | | | |
| Questions asked (n) / real (n) | | | | | | |
| Missed ambiguities (n) | | | | | | |
| Clear-by fit (Y/N) · helpful 1–5 | | | | | | |
| Clarity pre → post | | | | | | |
| Trust 1–5 · accept first time Y/N | | | | | | |
| Comfort pre → post | | | | | | |
| Pressure (no/little/yes) | | | | | | |
| Would share (Y/N) | | | | | | |
| Planted-ambiguity check (Draft? question noticed?) | | | | | | |

**Summary counts to report (with n shown):** sessions attempted / usable live sessions; unaided completion; correct · correct-and-flagged · wrong-silent; ambiguities flagged vs missed; clarity up / same / down; comfort up / same / down; pressure yes; would share yes; reliability incidents; PII incidents; top failures; next-iteration changes.

---

## 10. After the sessions

1. Within 24 hours: complete any missing record-sheet lines; store the sheets (codes only, no contact details in the same file).
2. Create `docs/MVP_USER_TEST_RESULTS.md`: method (who, when, n, convenience), what worked, what failed (including every wrong or unflagged balance), the table from §9, anonymised consented quotes, what we would change next, and limits (n, live model variance, no settlement-rate claim).
3. Update: `README.md` + `mvp/README.md` status (tested/not tested), `docs/STATUS_TRACKER.md`, `PROBLEM_DEFINITION.md` §7 (H7/H9 rows), `SUCCESS_METRICS.md` (Q-1…Q-3, GR-1, GR-3, GR-7 values), `RISKS_AND_MITIGATIONS.md` (R1–R3, R7, R10, R14), `DECK_OUTLINE.md` slide 8.
4. **Never:** invent a participant, a quote or a number; call the test "representative"; claim the 7-day settlement rate moved; present a demo-parser run as a live-LLM run.

---

## 11. Status

| Item | Status |
|---|---|
| Test script + blank record sheet | ✅ this file (2026-12-28) |
| 3–6 participants recruited and sessions run | ⬜ **not started** (user) |
| Results recorded | ⬜ after sessions (`docs/MVP_USER_TEST_RESULTS.md` to be created) |


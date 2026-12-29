# Status Tracker — Single Source of Truth

**Last updated:** 2026-12-29 (first interview transcripts reviewed: 2 unique respondents P1–P2 of 5–6; follow-up survey not in yet) · **Rules:** this file is updated after every task. It is the only status table; docs and chat summaries should match it. If something is not true yet, it is not marked ✅.

> **Read first — plain language:** [`PLAIN_LANGUAGE_FLOW.md`](PLAIN_LANGUAGE_FLOW.md) explains the 8 steps, what exists, what is fact vs guess, and the one-page problem statement for the user to confirm.
> **Process flag (2026-12-29):** the ClearBy MVP was built **before** the problem statement was finalised with the user and before the 5–6 interviews. The problem statement is a **draft** (survey-reviewed only, nothing validated; interviews not run). **Freeze new building until the problem statement is confirmed with the user and tested in interviews.**

**Legend**
- ✅ done (artefact exists and, where relevant, is verified)
- 🟨 in progress / draft exists but a real input is still missing
- ⬜ pending — not started
- ⛔ blocked on a real person (the user must do this; assistant cannot)

---

## 0. The 8-step flow at a glance (same order as the brief; details in `PLAIN_LANGUAGE_FLOW.md`)

| # | Step | Status | One-line state |
|---|---|---|---|
| 1 | Understand the business goal | ✅ | 7-day full-settlement metric broken into 6 gates |
| 2 | Build the AI discovery engine | ✅ | Built + live: <https://splitwise-discovery-engine.onrender.com/>; Evidence Log live |
| 3 | Identify opportunity areas | ✅ draft | Ranked problem areas with "can a product fix this?" check — needs user validation |
| 4 | Conduct user research | 🟨 | **Survey 13 responses reviewed**; **2 unique interviews reviewed** (of 5–6; one transcript was a duplicate); **need 3–4 more** incl. ≥1 late payer, with open (non-leading) questions; follow-up survey not in yet |
| 5 | Finalise the problem statement | 🟨 **draft only** | **Not yet agreed with the user; not validated by interviews** |
| 6 | Design the solution | 🟨 | ClearBy concept designed — **ahead of step 5; may need to change** |
| 7 | Build the AI-native MVP | ✅ | ClearBy live — **built ahead of steps 4–5** |
| 8 | Deploy and test | 🟨 | Live ✅; 3-user test script ready; **3-user test NOT run** |

---

## 1. Problem statement parts (1–8)

| Part | What the brief asks | Status | Where / evidence | What is still missing | Who |
|---|---|---|---|---|---|
| **1** | AI-powered Discovery Engine (7 modes), public link, 1-slide explanation in deck, AI Evidence Log | 🟨 | Engine built + 126 tests + 2 `PORT` tests: `web/`, `engine/`, `app.py`; 66-item seed corpus (28 sources) + 2,229-item India corpus (73 sources); golden set 22: timing 19/22, evidence type 15/22, themes 10/22; 3 corrected cards (G18–G20). **Engine live (2026-12-28):** <https://splitwise-discovery-engine.onrender.com/> — health 200 (66 items / 28 sources), 7 modes render logged-out, 0 console errors; deterministic analyzer only (no LLM key on that service); boots fresh from seed corpus; [`ENGINE_LIVE_VERIFICATION.md`](ENGINE_LIVE_VERIFICATION.md). **Evidence Log live:** <https://pranjalijvpatil154-source.github.io/splitwise-ai-discovery-engine/>. Slide copy drafted: [`PART_1_ENGINE_SLIDE.md`](PART_1_ENGINE_SLIDE.md) | **Final slide layout inside the deck** (engine link ✅, slide copy ✅) | Assistant (with deck) |
| **2** | Break down the business metric into product outcomes and user behaviours; use it with the engine to find highest-potential opportunities | ✅ | Draft 2: [`BUSINESS_METRIC_DECOMPOSITION.md`](BUSINESS_METRIC_DECOMPOSITION.md) — metric spec, 6-gate decomposition, product-vs-people, measurement, group differences, opportunity shortlist. **Survey baseline in:** self-reported 7-day full settlement **8/13 (61.5%)** — proxy, convenience, descriptive only | Optional raw-response crosstabs (Q9 × Q7/Q2/Q5/Q8); interviews to explain *why* | ⛔ User (optional sheet) / Assistant |
| **3** | Validate the opportunity with primary research: survey and/or 5–6 interviews; last-3-months respondents; fast + slow settlers; >1 group type; no PII | 🟨 | **Survey received & reviewed (2026-12-26):** 10 questions, 13 responses (12/13 pass screener; Trip 5 / Flat 4 / Food 3 / Other 1; fast 8 vs slow 5; paid first or both 11/12; owed money 1/12). Results + checklist review: [`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md). Plan/guide/record sheet: [`PRIMARY_RESEARCH_PLAN.md`](PRIMARY_RESEARCH_PLAN.md). **Follow-up survey (21 Q) + one-page interview cheat sheet ready (2026-12-29):** [`FOLLOWUP_SURVEY_AND_INTERVIEW_CHEATSHEET.md`](FOLLOWUP_SURVEY_AND_INTERVIEW_CHEATSHEET.md). **First interview transcripts received & analysed (2026-12-29):** **2 unique respondents (P1, P2)** — the third transcript was a duplicate of P1 — in [`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md): P1 has paid outside the app and checked Google Pay history + date to confirm (supports G6 recording gap); P2 weakly supports the awkward ask and "adjust next time in Splitwise"; questions were **leading in places**; no timeline/role/group-type data; **card idea never shown**; **no late payer**. Real names not stored | **Need 3–4 more interviews** with the required mix (≥1 late payer, slow settlers, flatmates, non-metro) and open questions (see the 5 fixes in the cheat sheet); follow-up survey responses not in; optional survey raw-response crosstabs | ⛔ User: run more interviews + follow-up survey → assistant analyses |
| **4** | Define the problem: target segment, scenario, outcome, root cause, workarounds, user & business value; evolution chain; validated/challenged by primary research | 🟨 | Draft 3: [`PROBLEM_DEFINITION.md`](PROBLEM_DEFINITION.md); **§7 interim (2026-12-29):** survey partially supports clearing-point-unstated (G3: 8/13 no clear agreed date) and "knowing ≠ acting" (G4: 8/13 did not pay/ask same day) descriptively; G4 ask anecdotal (2 survey comments + weak P2 interview); **new emerging G6 finding**: paid outside the app / not recorded (P1 direct account); P2 weakly supports "adjust next time in Splitwise"; **still untested:** ambiguity (G1–G2), clearing norm, trust, liquidity, concept/card (never shown), late-payer view (no late payer interviewed); nothing called validated | Final §7 wording after 3–4 more interviews + follow-up survey | ⛔ Interviews → assistant updates |
| **5** | Build & deploy an AI-native MVP (prompted LLM, context engineering, structured output, messy input); no money movement / credentials / contact | ✅ | **Live:** <https://clearby-mvp.onrender.com/> — Gemini `gemini-3.5-flash-lite`, prompt `clearby-1.1` (SHA `2eb626fd…ef81`), 131 tests, live verification log [`MVP_LIVE_VERIFICATION.md`](MVP_LIVE_VERIFICATION.md), design [`mvp/README.md`](../mvp/README.md) | Explanation slide in the deck (outlined only) | Assistant (with deck) |
| **6** | Test the MVP on a real task with ≥3 target-segment users; document learning + next iteration | 🟨 | **Moderator script + blank record sheet ready (2026-12-28):** [`MVP_USER_TEST_SCRIPT.md`](MVP_USER_TEST_SCRIPT.md) — 20–25 min session, consent/privacy rules (no PII), scoring definitions (Q-1…Q-8, GR-1/3/5/7), pre-set success bars, planted-ambiguity check, record sheet U1–U6, roll-up table | **3-user test NOT yet run**; sessions with 3–6 target users (user); results doc `MVP_USER_TEST_RESULTS.md` to be written after | ⛔ User runs sessions → assistant records |
| **7** | Define success: business metric → leading indicators, guardrails, definitions, rationale; structured-output correctness; not creating new problems | ✅ | Draft 2: [`SUCCESS_METRICS.md`](SUCCESS_METRICS.md) — LI-1…LI-7, Q-1…Q-8, GR-1…GR-8, pilot design, claims checklist. **From survey (n = 13, proxy):** business-metric baseline 8/13 (61.5%); LI-7 8/13 (58.3–66.7% range if screener-fail removed); LI-3 proxy: clear agreed date 5/13 (38.5%); LI-5 anecdotal only. LI-1, LI-2, LI-4, LI-6 remain **unknown** (not asked) | 3-user test values (Q-1…Q-3, GR-1/3/7); interviews for LI-1/2/4/6; pilot sample size not set | ⛔ Interviews / 3-user test → assistant fills |
| **8** | Risks & mitigation steps specific to this solution | ✅ | Draft 1: [`RISKS_AND_MITIGATIONS.md`](RISKS_AND_MITIGATIONS.md) — 14 risks R1–R14 with L/I, mitigations, status (incl. observed live misread R1); R13 updated (engine live) | Revisit R1–R3, R7, R10, R14 after the 3-user test | Assistant |

---

## 2. Submission deliverables & deck rules

| Deliverable / rule | Status | Where / evidence | What is still missing |
|---|---|---|---|
| **[Link] AI Discovery Engine** (testable workflow) | ✅ | <https://splitwise-discovery-engine.onrender.com/> — live, logged-out checks 2026-12-28 ([`ENGINE_LIVE_VERIFICATION.md`](ENGINE_LIVE_VERIFICATION.md)); deterministic analyzer only (no LLM key on this service); free plan sleeps ~15 min, first load 30–60 s | — (write-path smoke test on live instance not done; covered by local tests) |
| **1-slide explanation of the engine inside the deck** | 🟨 | Slide copy drafted: [`PART_1_ENGINE_SLIDE.md`](PART_1_ENGINE_SLIDE.md) | Final layout on slide 3 of the deck |
| **[Link] Deployed AI-Native MVP** | ✅ | <https://clearby-mvp.onrender.com/> | — (tested live; 3-user test is Part 6, not the link) |
| **[Link] AI Evidence Log** — one public doc: sources & volume, ~20-item golden set + agreement + failures, 2–3 corrected outputs | ✅ | <https://pranjalijvpatil154-source.github.io/splitwise-ai-discovery-engine/> (GitHub Pages; 174,263 B; 22 item cards, 3 corrected cards, 98 links; byte-identical to local `site/index.html`) | — |
| **[PDF] 10-slide deck** named `NL_Splitwise` | 🟨 | Outline only: [`DECK_OUTLINE.md`](DECK_OUTLINE.md) — survey numbers added to slides 2/4/5/9/10; engine link live on slides 3/10; 3-user script noted on slide 8 | Slides not built; depends on interviews + 3-user test results |
| Deck rules: ≤10 slides · message titles · min font 14 pt · colour-blind-safe · <40 MB · hyperlinks public · no Fellow name | ⬜ | QA checklist in `DECK_OUTLINE.md` | All to be checked after build |
| Survey evidence (public in repo) | 🟨 | [`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md) (tabulated 13 responses; interim) | Interviews + final analysis; raw form link unspecified |
| Interview notes (public in repo, anonymised) | 🟨 | [`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md) (2 unique of 5–6; interim; no real names stored) | 3–4 more interviews with the required mix; raw transcripts with names are **not** in the repo |
| 3-user test script + record sheet | ✅ | [`MVP_USER_TEST_SCRIPT.md`](MVP_USER_TEST_SCRIPT.md) | — (test itself not run) |
| Public repo | ✅ | <https://github.com/pranjalijvpatil154-source/splitwise-ai-discovery-engine> (this commit pushes engine hosting + test script + tracker) | — |
| Deadline: **10 Jan 2027, 3:59 PM IST** | — | — | Submit early |

---

## 3. What is pending — ordered queue

| # | Action | Status | Who | Notes |
|---|---|---|---|---|
| 1 | **Confirm the problem statement in simple words** ([`PLAIN_LANGUAGE_FLOW.md`](PLAIN_LANGUAGE_FLOW.md) §3) — user reads, corrects, or rejects parts | ⛔ | **User** | **Top priority. Freeze new building until this is confirmed.** |
| 2 | **Collect more data — follow-up survey + 3–4 more interviews** using [`FOLLOWUP_SURVEY_AND_INTERVIEW_CHEATSHEET.md`](FOLLOWUP_SURVEY_AND_INTERVIEW_CHEATSHEET.md): **Part A** follow-up survey (21 Q, paste into Google Forms; fills the gaps the first survey missed: ambiguity, trust, the ask, settlement mode, closure recording, norm type); **Part B** one-page 30-min interview cheat sheet — **recruit ≥2 slow settlers incl. ≥1 late payer; flatmates + friends/meals; ≥1 non-metro; ≥1 fast settler**; **use the 5 fixes** (no leading questions, no feature talk before minute 25, show the card idea only at the end) | ⛔ | **User** | Already in: 2 unique interview transcripts (P1, P2) — see [`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md). Send next notes under codes P3–P6 + survey counts/sheet (remove name/e-mail/timestamp columns); confirm whether "Interview 2" was a different person |
| 3 | **Rewrite the problem statement from the interview evidence** — validated / challenged / not tested; update Part 4 §7, Part 2/7 baselines, plain-language doc; agree final wording with user | ⬜ | Assistant, with User | Depends on #1, #2 |
| 4 | **Check the ClearBy design against the final problem statement** — keep, change, or drop parts (was designed ahead of validation) | ⬜ | Assistant, with User | Depends on #3 |
| 5 | **Share the anonymised raw survey response sheet** (first survey and/or the follow-up; remove name/e-mail/timestamp columns) so crosstabs can be computed: Q9 × Q7 (clear date vs ≤7 days), Q9 × Q2 (group type), Q9 × Q5 (role), Q8 × Q9, Q6 × Q9 | ⬜ | **User (optional, high value)** | Aggregates only right now; follow-up questions are built to be crosstabbed |
| 6 | **Run the 3-user MVP test** (3–6 target-segment users) using [`MVP_USER_TEST_SCRIPT.md`](MVP_USER_TEST_SCRIPT.md) — at <https://clearby-mvp.onrender.com/>, own messy note with initials only (or a built-in sample); first load may take 30–60 s (free host sleeps); one record sheet per participant (U1–U6); optional planted-ambiguity check | ⛔ | **User** | Script, consent script, scoring definitions and success bars are ready; no PII; no incentives |
| 7 | **Record the 3-user test results** in `docs/MVP_USER_TEST_RESULTS.md`; update MVP status, Part 7 quality values, Part 8 risks (R1–R3, R7, R10, R14), deck slide 8 | ⬜ | Assistant | Depends on #6 |
| 8 | **Build the 10-slide PDF `NL_Splitwise`** from `DECK_OUTLINE.md`; replace every `[PENDING]` | ⬜ | Assistant | Depends on #3, #4, #7 |
| 9 | **Final QA + submit**: links logged-out, ≤10 slides, 14 pt min, <40 MB, colour-blind-safe, no Fellow name, numbers/quotes verified, submitted before deadline | ⬜ | Assistant + User | Last gate |

---

## 4. Honest-claims guard (carried into every doc, slide and chat reply)

- Public evidence is complaint-skewed and not representative — no prevalence / market-share / settlement-rate claims from it.
- Golden-set labels are **AI-drafted, author-confirmed as drafted** — single labeler, no second annotator, no inter-annotator agreement.
- 22/22 benchmark = development-set upper bound, not independent accuracy; use golden-set numbers (timing 19/22, evidence type 15/22, themes 10/22).
- Discovery Engine hosted link runs the **deterministic analyzer only** (no LLM key on that service); 7 modes and APIs verified live on 2026-12-28; ephemeral DB resets to 66 items / 28 sources on boot; free tier sleeps (first load 30–60 s).
- ClearBy live checks used built-in/synthetic notes only; 1 observed misread fixed via prompt `clearby-1.1` (3/3 re-runs correct, not a guarantee); 1 transient HTTP 502 in 16 rapid calls; live output varies.
- **3-user test not yet run**; no claim that ClearBy moves the 7-day settlement rate.
- **Survey (n = 13, convenience, self-reported, aggregates only):** say "in our survey of 13 respondents…" — never "61.5% of users/Indians"; 1 screener-fail cannot be removed (range 7–8/12); Q9 is a **proxy** (time to pay, not anchored at added); the survey validated **no** root-cause claim — it partially supports G3 and "knowing ≠ acting" descriptively, with 2 anecdotal comments on the ask.
- **Interviews (2 unique of 5–6, interim):** the third transcript was a duplicate of the first; questions were leading in places; no timeline/role/group-type data; the card idea was never shown; no late payer interviewed; P2's "awkward" wording is the interviewer's paraphrase (not a verbatim quote); **nothing is validated**; real names from the raw transcripts are not stored in the repo.
- Delayed payment ≠ unwillingness; recording ≠ payment.

---

## 5. Change log (update every time the tracker changes)

| Date (IST) | Change | Commit |
|---|---|---|
| 2026-12-26 | Tracker created. Reflects state after Part 2 draft, Parts 3/4/7/8 docs, Part 1 slide copy and deck outline. | `57f2df6` |
| 2026-12-26 | **Survey received & reviewed** (10 questions, 13 responses): new [`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md); survey checklist outcome filled; Part 4 §7 updated (partial/not tested, nothing validated); Part 2/7 + deck outline baselines filled as labelled proxy (8/13, 61.5%); risk table renumbered to match R1–R14 sections; R10/R14 status updated; queue reordered. | `b01acf7` |
| 2026-12-29 | **First interview transcripts reviewed** (2 unique of 5–6: P1, P2; one transcript arrived twice) → new [`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md) (anonymised; real names not stored; findings with strength; leading-question and gap log); `PROBLEM_DEFINITION.md` §7/§10/§11 updated (draft 3: still nothing validated; new emerging G6 finding, weak ask/adjust support; card idea untested); `PRIMARY_RESEARCH_RESULTS.md`, `PLAIN_LANGUAGE_FLOW.md`, README updated; cheat sheet Part B adds **5 fixes** from the first transcripts; queue updated — need 3–4 more interviews (incl. ≥1 late payer) + follow-up survey. | this commit |
| 2026-12-29 | **Follow-up survey + one-page interview cheat sheet ready** — [`FOLLOWUP_SURVEY_AND_INTERVIEW_CHEATSHEET.md`](FOLLOWUP_SURVEY_AND_INTERVIEW_CHEATSHEET.md): Part A 21-question follow-up survey (maps each question to the survey gaps), Part B 30-min interview cheat sheet (recruit mix, consent, timed questions, never-say list, no-PII rules, what to send back). User is collecting more survey responses + interviews to gain clarity on the problem statement. Building stays frozen; assistant waits for data. | this commit |
| 2026-12-29 | **Process check (user question):** added [`PLAIN_LANGUAGE_FLOW.md`](PLAIN_LANGUAGE_FLOW.md) — the 8-step flow in simple words, what exists, fact vs guess, and the one-page problem statement for the user to confirm. Recorded honestly: **MVP was built before the problem statement was finalised with the user and before the 5–6 interviews; problem statement is a draft, not validated.** Queue reordered: confirm problem statement → interviews → rewrite problem statement → re-check MVP design → 3-user test → deck. New building frozen until the problem statement is confirmed. | this commit |
| 2026-12-28 | **Discovery Engine hosted & verified live** — <https://splitwise-discovery-engine.onrender.com/> (second Render service in `render.yaml`; `PORT` env support + 2 tests; boots fresh ephemeral DB, 66 items / 28 sources; 7 modes render logged-out, 0 console errors); new [`ENGINE_LIVE_VERIFICATION.md`](ENGINE_LIVE_VERIFICATION.md); Part 1 link/rows updated in README, slide copy, deck outline, risks. **3-user test script + blank record sheet** drafted: [`MVP_USER_TEST_SCRIPT.md`](MVP_USER_TEST_SCRIPT.md); Part 6 status → 🟨 (ready to run, not run); mvp/README links it. Queue reordered — assistant-side prep done; waiting on user for survey raw sheet (optional), interviews, and 3-user sessions. | `cff34ca`, `2dbe1fe`, this commit |

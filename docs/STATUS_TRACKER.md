# Status Tracker — Single Source of Truth

**Last updated:** 2026-12-26 · **Rules:** this file is updated after every task. It is the only status table; docs and chat summaries should match it. If something is not true yet, it is not marked ✅.

**Legend**
- ✅ done (artefact exists and, where relevant, is verified)
- 🟨 in progress / draft exists but a real input is still missing
- ⬜ pending — not started
- ⛔ blocked on a real person (the user must do this; assistant cannot)

---

## 1. Problem statement parts (1–8)

| Part | What the brief asks | Status | Where / evidence | What is still missing | Who |
|---|---|---|---|---|---|
| **1** | AI-powered Discovery Engine (7 modes), public link, 1-slide explanation in deck, AI Evidence Log | 🟨 | Engine built + 126 tests: `web/`, `engine/`, `app.py`; 66-item seed corpus (28 sources) + 2,229-item India corpus (73 sources); golden set 22 items: timing 19/22, evidence type 15/22, themes 10/22; 3 corrected cards (G18–G20). Evidence Log **live**: <https://pranjalijvpatil154-source.github.io/splitwise-ai-discovery-engine/>. Slide copy drafted: [`PART_1_ENGINE_SLIDE.md`](PART_1_ENGINE_SLIDE.md) | **Public link for the engine** (host + verify); final slide layout inside the deck | Assistant (host + slide) |
| **2** | Break down the business metric into product outcomes and user behaviours; use it with the engine to find highest-potential opportunities | ✅ | Draft 1: [`BUSINESS_METRIC_DECOMPOSITION.md`](BUSINESS_METRIC_DECOMPOSITION.md) — metric spec, 6-gate decomposition, product-vs-people, measurement, group differences, opportunity shortlist | Baseline value (self-reported 7-day rate) — comes from the survey | ⛔ Survey → assistant fills baseline |
| **3** | Validate the opportunity with primary research: survey and/or 5–6 interviews; last-3-months respondents; fast + slow settlers; >1 group type; no PII | 🟨 | Plan + consent/privacy rules + survey review checklist + interview guide + record sheet: [`PRIMARY_RESEARCH_PLAN.md`](PRIMARY_RESEARCH_PLAN.md) | Survey **exists with the user — not yet shared/reviewed**; 5–6 interviews not conducted; analysis/result doc not written | ⛔ User: share survey, run interviews → assistant reviews + analyses |
| **4** | Define the problem: target segment, scenario, outcome, root cause, workarounds, user & business value; evolution chain; validated/challenged by primary research | 🟨 | Draft 1: [`PROBLEM_DEFINITION.md`](PROBLEM_DEFINITION.md) (built from engine evidence, labelled hypotheses) | §7 validation table + §10 primary-research row — **pending Part 3** | ⛔ Part 3 → assistant updates |
| **5** | Build & deploy an AI-native MVP (prompted LLM, context engineering, structured output, messy input); no money movement / credentials / contact | ✅ | **Live:** <https://clearby-mvp.onrender.com/> — Gemini `gemini-3.5-flash-lite`, prompt `clearby-1.1` (SHA `2eb626fd…ef81`), 131 tests, live verification log [`MVP_LIVE_VERIFICATION.md`](MVP_LIVE_VERIFICATION.md), design [`mvp/README.md`](../mvp/README.md) | Explanation slide in the deck (outlined only) | Assistant (with deck) |
| **6** | Test the MVP on a real task with ≥3 target-segment users; document learning + next iteration | ⬜ | Plan only: `mvp/README.md` §Prototype test plan | **3-user test not run**; test script + record sheet not yet drafted; results doc not written | Assistant drafts script → ⛔ User recruits/runs 3+ users → assistant records |
| **7** | Define success: business metric → leading indicators, guardrails, definitions, rationale; structured-output correctness; not creating new problems | ✅ | Draft 1: [`SUCCESS_METRICS.md`](SUCCESS_METRICS.md) — LI-1…LI-7, Q-1…Q-8, GR-1…GR-8, pilot design, claims checklist | Baselines + 3-user test values (marked unknown in doc) | ⛔ Survey / 3-user test → assistant fills |
| **8** | Risks & mitigation steps specific to this solution | ✅ | Draft 1: [`RISKS_AND_MITIGATIONS.md`](RISKS_AND_MITIGATIONS.md) — 14 risks with L/I, mitigations, status (incl. observed live misread R1) | — (revisit after 3-user test) | Assistant |

---

## 2. Submission deliverables & deck rules

| Deliverable / rule | Status | Where / evidence | What is still missing |
|---|---|---|---|
| **[Link] AI Discovery Engine** (testable workflow) + 1-slide explanation inside deck | 🟨 | Engine built; slide copy drafted | **Public link** (host), final slide |
| **[Link] Deployed AI-Native MVP** | ✅ | <https://clearby-mvp.onrender.com/> | — (tested live; 3-user test is Part 6, not the link) |
| **[Link] AI Evidence Log** — one public doc: sources & volume, ~20-item golden set + agreement + failures, 2–3 corrected outputs | ✅ | <https://pranjalijvpatil154-source.github.io/splitwise-ai-discovery-engine/> (GitHub Pages; 174,263 B; 22 item cards, 3 corrected cards, 98 links; byte-identical to local `site/index.html`) | — |
| **[PDF] 10-slide deck** named `NL_Splitwise` | 🟨 | Outline only: [`DECK_OUTLINE.md`](DECK_OUTLINE.md) — 10 slides with message titles, placeholders, QA checklist | Slides not built; depends on Parts 3 & 6 results + engine link |
| Deck rules: ≤10 slides · message titles · min font 14 pt · colour-blind-safe · <40 MB · hyperlinks public · no Fellow name | ⬜ | QA checklist in `DECK_OUTLINE.md` | All to be checked after build |
| Public repo | ✅ | <https://github.com/pranjalijvpatil154-source/splitwise-ai-discovery-engine> (HEAD `b5e133e` before this tracker commit) | — |
| Deadline: **10 Jan 2027, 3:59 PM IST** | — | — | Submit early |

---

## 3. What is pending — ordered queue

| # | Action | Status | Who | Notes |
|---|---|---|---|---|
| 1 | **Share / paste the survey** (file or link) and say whether it is questions only or responses too, and how many responses | ⛔ | **User** | Then assistant reviews it against `PRIMARY_RESEARCH_PLAN.md` §4 and fills the survey review row |
| 2 | **Host the Discovery Engine publicly** (second Render service from `render.yaml`; check `PORT` handling, `/api/health`, 7-mode UI) and record the live link | ⬜ | Assistant | Can be done without waiting for survey |
| 3 | **Draft the 3-user test script + blank record sheet** (no PII; fields per `mvp/README.md` plan) | ⬜ | Assistant | Then user runs it |
| 4 | **Run the 3-user MVP test** — 3–6 target-segment users on real notes at <https://clearby-mvp.onrender.com/> | ⛔ | **User** | Needs real participants; first load may take 30–60 s (free host sleeps) |
| 5 | **Run 5–6 interviews** using the guide in `PRIMARY_RESEARCH_PLAN.md` | ⛔ | **User** | Assistant analyses the notes; survey responses collected |
| 6 | **Write primary-research results doc**; update Part 4 §7 validation table + Part 2/7 baselines | ⬜ | Assistant | Depends on #1, #4, #5 |
| 7 | **Record 3-user test results**; update MVP/test status and Part 8 R1–R7 | ⬜ | Assistant | Depends on #4 |
| 8 | **Build the 10-slide PDF `NL_Splitwise`** from `DECK_OUTLINE.md`; replace every `[PENDING]` | ⬜ | Assistant | Depends on #2, #6, #7 |
| 9 | **Final QA + submit**: links logged-out, ≤10 slides, 14 pt min, <40 MB, colour-blind-safe, no Fellow name, numbers/quotes verified, submitted before deadline | ⬜ | Assistant + User | Last gate |

---

## 4. Honest-claims guard (carried into every doc, slide and chat reply)

- Public evidence is complaint-skewed and not representative — no prevalence / market-share / settlement-rate claims from it.
- Golden-set labels are **AI-drafted, author-confirmed as drafted** — single labeler, no second annotator, no inter-annotator agreement.
- 22/22 benchmark = development-set upper bound, not independent accuracy; use golden-set numbers (timing 19/22, evidence type 15/22, themes 10/22).
- ClearBy live checks used built-in/synthetic notes only; 1 observed misread fixed via prompt `clearby-1.1` (3/3 re-runs correct, not a guarantee); 1 transient HTTP 502 in 16 rapid calls; live output varies.
- 3-user test not yet run; no claim that ClearBy moves the 7-day settlement rate.
- Delayed payment ≠ unwillingness; recording ≠ payment.

---

## 5. Change log (update every time the tracker changes)

| Date (IST) | Change | Commit |
|---|---|---|
| 2026-12-26 | Tracker created. Reflects state after Part 2 draft, Parts 3/4/7/8 docs, Part 1 slide copy and deck outline. | this commit |

# The whole project in simple words — 8 steps, where we are, and what is still a guess

**Written:** 2026-12-29 · **For:** checking, in plain language, whether we are building the right thing before doing any more work.
**Read this first, then the detailed docs.**

---

## 1. The 8 steps of the assignment (simple meaning + honest status)

| # | Step | What it means in simple words | Status | What exists | What is missing |
|---|---|---|---|---|---|
| 1 | **Understand the business goal** | Splitwise wants more shared expenses fully settled within 7 days of being added. | ✅ Done | Simple breakdown of the goal into 6 steps an expense passes through: recorded clearly → seen and accepted → a reminder/trigger within 7 days → acted on → paid → marked settled. `docs/BUSINESS_METRIC_DECOMPOSITION.md` | Nothing for the definition; real baseline from users is still small (8/13 from your survey) |
| 2 | **Build the AI discovery engine** | A web tool that reads public complaints/reviews, tags each one (was payment quick or slow? what was the complaint?), and shows patterns **with the original quote and source** so anyone can check. | ✅ Built and live | 7-mode web tool: https://splitwise-discovery-engine.onrender.com/ · list of findings: `docs/RESEARCH_FINDINGS_INITIAL.md` · public evidence page: https://pranjalijvpatil154-source.github.io/splitwise-ai-discovery-engine/ | Nothing to build. (It runs on public data only — not on representative users.) |
| 3 | **Identify opportunity areas** | Pick the problems that are frequent, meaningful and something a product can actually fix — without reminders, rewards or payment changes. | ✅ Drafted | Ranked list of problem areas with a "can a product fix this?" check: `docs/BUSINESS_METRIC_DECOMPOSITION.md` §6; shortlist in `docs/PROBLEM_DEFINITION.md` §4 | Needs to be checked against what real users say (step 4) |
| 4 | **Conduct user research** | Talk to real people who shared an expense in the last 3 months: 5–6 interviews + your survey. | 🟨 **Started** | **Your survey: 13 responses reviewed** — `docs/PRIMARY_RESEARCH_RESULTS.md` (self-reported: 8/13 paid within 7 days; 8/13 had no clear agreed date; 8/13 did not pay/ask the same day; 2 comments about the awkwardness of asking). **First interviews: 2 unique transcripts reviewed** — `docs/INTERVIEW_RESULTS.md` (one transcript was pasted twice; one person has paid outside the app and checked Google Pay history + date to confirm; one weakly mentions asking feels awkward and adjusting next time in Splitwise) | **Need 3–4 more interviews** (incl. ≥1 late payer, slow settlers, flatmates, non-metro) **with open questions** — the first ones were leading in places and did not ask about the card idea; follow-up survey responses not in yet |
| 5 | **Finalise the problem statement** | Agree in one page: who we are solving for, when, what goes wrong, why, and why it matters to Splitwise. | 🟨 **Draft only — not agreed with you, not validated by interviews** | Draft: `docs/PROBLEM_DEFINITION.md` (built from public data + your survey + the metric breakdown) | **Your confirmation of the simple version below; then the 5–6 interviews to test it** |
| 6 | **Design the solution** | Decide what product experience fixes that root cause, inside the assignment rules. | 🟨 Done ahead of time | ClearBy concept: a "clarity card" that turns a messy expense note into: plain summary · who owes what in exact paise · open questions with options · stated assumptions · a clear-by date from the group's own habit · copyable neutral summary. `docs/PROBLEM_DEFINITION.md` §4; `mvp/README.md` | Must be re-checked after step 5 is finalised — may need to change |
| 7 | **Build the AI-native MVP** | A working app using a real LLM that turns messy text into structured output. | ✅ Built and live | ClearBy: https://clearby-mvp.onrender.com/ (Google Gemini `gemini-3.5-flash-lite`, prompt `clearby-1.1`, 131 tests, live checks in `docs/MVP_LIVE_VERIFICATION.md`) | — (built; but **build order was ahead of steps 4–5**) |
| 8 | **Deploy and test** | Get at least 3 real target users to try it; learn what worked and what failed; say what you would change. | 🟨 Ready, not run | Live link ✅ · moderator script + consent + blank record sheet + scoring: `docs/MVP_USER_TEST_SCRIPT.md` (2026-12-28) | **The 3-user test itself has NOT been run yet** |

---

## 2. The honest answer to your question: was the problem defined *together* before the MVP?

**No. We did not define the problem statement together before building the MVP. That is a real gap in how we worked, and it is fair to call it out.**

What actually happened:

1. The **ClearBy MVP was designed and built early**, from the discovery-engine findings (public complaints + reviews) and the metric breakdown.
2. The **formal problem-definition document came later** and is still a **draft**.
3. Your **survey was reviewed after that** (13 responses). It supports parts of the draft only weakly and leaves many things untested.
4. The **5–6 interviews — the step that is supposed to confirm or challenge the problem — have not happened yet.**

So the right label for the MVP today is: **a prototype built on a well-reasoned guess, not on a validated problem statement.**

**What we should do now (before any more building):**

- Put the problem statement in simple words (below).
- You read it, correct it, or say what feels wrong.
- Run the 5–6 interviews to test whether it is true.
- Then finalise the problem statement (step 5) and check whether ClearBy still fits; change or drop parts if the interviews disagree.
- Only then run the 3-user test (step 8) and build the deck.

---

## 3. The problem statement in simple words (draft for you to confirm or correct)

> **Who:** a person in a friends / flatmates / trip group who usually pays first and keeps track of who owes what. It must also work for the person who pays late.
>
> **When:** at the moment a shared expense is written down / added.
>
> **What goes wrong (our guess):** the note or record is messy. It is not clear who is included, what is shared, and what is personal. The group never says a clear date to settle. The only way to close it is to ask for the money, and that feels awkward — so nobody asks and the expense stays open past 7 days.
>
> **Why it matters to Splitwise:** the business goal is the % of shared expenses fully settled within 7 days of being added. If the record is unclear and no date is agreed, that percentage stays low even though paying is easy and the balance is visible.
>
> **What we think would help (the MVP guess):** at the moment of adding, turn the messy note into a clear, fair, time-bound record — what it says, who owes what, what is still unclear, and a clear-by date taken from the group's own habit. No reminders, no rewards, no payment changes.

**What you should check in this paragraph:**
- Is the "who" right? (payer/tracker in friends, flatmates, trips — and late payer)
- Is the "what goes wrong" what you have seen in your own group?
- Would you add something from your survey (e.g. 8/13 had no clear agreed date; 8/13 did not pay on the same day)?
- Is anything here something you do **not** believe?

---

## 4. What we actually know vs what we are still guessing

| Statement | Where it comes from | How strong it is |
|---|---|---|
| Paying is easy; people can see the balance, yet many expenses stay open past 7 days | Assignment brief + public complaints | Starting point (not a measured rate) |
| In your survey (13 people): 8/13 said everyone paid within 7 days; 8/13 had no clear agreed payment date; 8/13 did not pay/ask the same day | Your survey | **Self-reported, 13 people, convenience sample — a weak signal, not proof** |
| Some people find asking a friend for money embarrassing; some had to follow up | 2 comments in your survey + 1 of 2 interviews (P2, interviewer paraphrase) + public posts | **Anecdotal** — tells us the issue exists for some; not how common |
| People pay by UPI/cash outside the app, then are not sure it is recorded | 1 of 2 interviews (P1: "I know I have done it. I would check the Google Pay transaction history and the date.") | **Weak signal** — one direct account; the survey did not ask this |
| Some plan to "adjust it next time in Splitwise" instead of paying directly | 1 of 2 interviews (P2, weakly) + 2 of 13 survey respondents ("waited to adjust") | **Weak signal** |
| "Who is included / what is shared" is often unclear | Public complaints only | **Guess** — not asked in your survey or the first 2 interviews |
| People don't trust the balance | Public complaints only | **Guess** — not asked |
| Late payers would be fine with a clear card | Nothing yet | **Guess** — only 1 of 12 survey respondents was on the owing side |
| Delay is usually cash-flow timing, not unwillingness | Public posts + 1 survey comment | **Mixed guess** — must not assume unwillingness |
| Our card will make people settle faster | Nothing yet | **Not tested — cannot claim** |

**Online data caveat (simple):** the public posts are mostly complaints (mostly Splitwise app reviews). People who settle quietly don't post. So online data is good for *finding ideas and words*, but it cannot tell us *how many people* have a problem.

---

## 5. What exists, in one place (so nothing feels hidden)

| Thing | What it is | Where |
|---|---|---|
| Discovery Engine | Web tool that reads public posts and finds patterns with quotes | https://splitwise-discovery-engine.onrender.com/ (code: `web/`, `engine/`) |
| Evidence Log | One public page with the sources, the 22 test items, how often the engine agreed, and its mistakes | https://pranjalijvpatil154-source.github.io/splitwise-ai-discovery-engine/ |
| ClearBy MVP | The prototype clarity card app (live LLM) | https://clearby-mvp.onrender.com/ (code: `mvp/`) |
| Your survey analysis | Counts, what it covers, what it does not | `docs/PRIMARY_RESEARCH_RESULTS.md` |
| Interview plan | Guide, consent script, record sheet (not run yet) | `docs/PRIMARY_RESEARCH_PLAN.md` |
| Metric breakdown | The 6 steps an expense goes through | `docs/BUSINESS_METRIC_DECOMPOSITION.md` |
| Problem definition (draft) | The long version of §3 | `docs/PROBLEM_DEFINITION.md` |
| Success metrics, risks | How we would measure success; what could go wrong | `docs/SUCCESS_METRICS.md`, `docs/RISKS_AND_MITIGATIONS.md` |
| First interview notes (2 unique, interim) | What the first 2 interviews said, what is weak/leading, what is missing | `docs/INTERVIEW_RESULTS.md` |
| 3-user test script | Step-by-step session + blank record sheet (not run yet) | `docs/MVP_USER_TEST_SCRIPT.md` |
| Deck outline | 10 slides, not built yet | `docs/DECK_OUTLINE.md` |
| Status tracker | One table: done / pending, updated every time | `docs/STATUS_TRACKER.md` |

---

## 6. What we do next — in order (nothing skipped)

| Order | Step | Who |
|---|---|---|
| 1 | **You read §3 and say: right / change this / I don't believe this** | You |
| 2 | More data: follow-up survey + 5–6 interviews using `docs/FOLLOWUP_SURVEY_AND_INTERVIEW_CHEATSHEET.md` (Part A survey, Part B one-page chat script; probes the guesses in §4) | You (assistant analyses) |
| 3 | Rewrite the problem statement with what the interviews actually said — validated vs challenged | Assistant, with you |
| 4 | Check the ClearBy design against the final problem statement — keep, change, or drop parts | Together |
| 5 | Run the 3-user test (`MVP_USER_TEST_SCRIPT.md`) and record what worked / failed | You (assistant records) |
| 6 | Build the 10-slide deck and submit | Assistant (you check) |

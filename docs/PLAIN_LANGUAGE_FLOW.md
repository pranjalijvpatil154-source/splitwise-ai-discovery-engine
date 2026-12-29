# The whole project in simple words — 8 steps, where we are, and what is still a guess

**Written:** 2026-12-29 · **Updated:** 2026-12-29 — survey now **17 responses** (was 13; same survey updated) · **For:** checking, in plain language, whether we are building the right thing before doing any more work.
**Read this first, then the detailed docs.**

---

## 1. The 8 steps of the assignment (simple meaning + honest status)

| # | Step | What it means in simple words | Status | What exists | What is missing |
|---|---|---|---|---|---|
| 1 | **Understand the business goal** | Splitwise wants more shared expenses fully settled within 7 days of being added. | ✅ Done | Simple breakdown of the goal into 6 steps an expense passes through: recorded clearly → seen and accepted → a reminder/trigger within 7 days → acted on → paid → marked settled. `docs/BUSINESS_METRIC_DECOMPOSITION.md` | Nothing for the definition; real baseline from users is still small (11/17 from your survey) |
| 2 | **Build the AI discovery engine** | A web tool that reads public complaints/reviews, tags each one (was payment quick or slow? what was the complaint?), and shows patterns **with the original quote and source** so anyone can check. | ✅ Built and live | 7-mode web tool: https://splitwise-discovery-engine.onrender.com/ · list of findings: `docs/RESEARCH_FINDINGS_INITIAL.md` · public evidence page: https://pranjalijvpatil154-source.github.io/splitwise-ai-discovery-engine/ | Nothing to build. (It runs on public data only — not on representative users.) |
| 3 | **Identify opportunity areas** | Pick the problems that are frequent, meaningful and something a product can actually fix — without reminders, rewards or payment changes. | ✅ Drafted | Ranked list of problem areas with a "can a product fix this?" check: `docs/BUSINESS_METRIC_DECOMPOSITION.md` §6; shortlist in `docs/PROBLEM_DEFINITION.md` §4 | Needs to be checked against what real users say (step 4) |
| 4 | **Conduct user research** | Talk to real people who shared an expense in the last 3 months: 5–6 interviews + your survey. | ✅ **Closed with what we have** | **Your survey: 17 responses reviewed** (updated from 13) — `docs/PRIMARY_RESEARCH_RESULTS.md` (self-reported: 11/17 paid within 7 days; 11/17 had no clear agreed date; 12/17 did not pay/ask the same day; 2 of 8 usable comments about the awkwardness of asking / following up; 2 say an app made it quick). **Interviews: 2 unique transcripts reviewed** — `docs/INTERVIEW_RESULTS.md` (one transcript was pasted twice; one person has paid outside the app and checked Google Pay history + date to confirm; one weakly mentions asking feels awkward and adjusting next time in Splitwise) | **Evidence collection closed at 2 interviews** (of 5–6 planned) — no more people available now; the brief says "survey **and/or** 5–6 interviews", so the survey counts. Limits recorded: good mix of group types but trip-heavy; 2 respondents failed the screener and cannot be removed; questions were leading in places; no late payer; no card probe; no timeline/role data; 1 transcript duplicated |
| 5 | **Finalise the problem statement** | Agree in one page: who we are solving for, when, what goes wrong, why, and why it matters to Splitwise. | ✅ **Final with the evidence we have (2026-12-29) — for your nod** | Final: `docs/PROBLEM_DEFINITION.md` (every claim labelled: survey / interview / public-evidence guess); simple version in §3 below | **Your confirmation (right / change / don't believe)**. Not statistically validated — 17 survey responses + 2 interviews; stated honestly in the deck |
| 6 | **Design the solution** | Decide what product experience fixes that root cause, inside the assignment rules. | 🟨 Designed ahead of time — **now checking against the final statement** | ClearBy concept: a "clarity card" that turns a messy expense note into: plain summary · who owes what in exact paise · open questions with options · stated assumptions · a clear-by date from the group's own habit · copyable neutral summary. `docs/PROBLEM_DEFINITION.md` §4; `mvp/README.md` | Check against final statement: does each card part map to a labelled claim? Keep/change/drop |
| 7 | **Build the AI-native MVP** | A working app using a real LLM that turns messy text into structured output. | ✅ Built and live | ClearBy: https://clearby-mvp.onrender.com/ (Google Gemini `gemini-3.5-flash-lite`, prompt `clearby-1.1`, 131 tests, live checks in `docs/MVP_LIVE_VERIFICATION.md`) | — (built; but **build order was ahead of steps 4–5**) |
| 8 | **Deploy and test** | Get at least 3 real target users to try it; learn what worked and what failed; say what you would change. | 🟨 Ready, not run | Live link ✅ · moderator script + consent + blank record sheet + scoring: `docs/MVP_USER_TEST_SCRIPT.md` (2026-12-28) | **The 3-user test itself has NOT been run yet** |

---

## 2. The honest answer to your question: was the problem defined *together* before the MVP?

**No. We did not define the problem statement together before building the MVP. That is a real gap in how we worked, and it is fair to call it out.**

What actually happened:

1. The **ClearBy MVP was designed and built early**, from the discovery-engine findings (public complaints + reviews) and the metric breakdown.
2. The **formal problem-definition document came later**.
3. Your **survey was reviewed after that** (now 17 responses, updated from 13). It supports parts of the statement descriptively (directions unchanged from the 13-response snapshot) and leaves many things untested.
4. **Only 2 interviews came in** (of 5–6 planned); no more people are available now. The brief asks for "a survey **and/or** 5–6 interviews", so the survey is the main evidence and the 2 interviews are a small add-on.

So the right label for the MVP today is: **a prototype built on a well-reasoned hypothesis, consistent with a small survey and 2 interviews — not on a proven cause.**

**What we do now (with what we have — no more waiting):**

- Finalise the problem statement in simple words (below), with every claim labelled *survey / interview / public-evidence guess*.
- You read it, correct it, or say what feels wrong.
- Check whether ClearBy still fits the final statement; change or drop parts if needed.
- Run the 3-user test (step 8) — this still needs **3 real target users** — then build the deck.
- In the deck, say plainly: 17 survey responses + 2 interviews; how many interviews were planned; what is untested.

---

## 3. The problem statement in simple words (final with the evidence we have — for your nod)

> **Who:** a person in a friends / flatmates / trip group who usually pays first and keeps track of who owes what. It must also work for the person who pays late.
>
> **When:** at the moment a shared expense is written down / added.
>
> **What goes wrong:** the note or record is often messy — not clear who is included, what is shared, what is personal *(from public complaints; not asked in our survey or 2 interviews)*. The group often has no clear date to settle — *in our survey, 11 of 17 said "later" or nothing was agreed*. And even when people know what is owed, they often don't act the same day — *12 of 17 did not pay or ask the same day; one interviewee checks Google Pay history to confirm a payment; another waits to adjust it next time in Splitwise*. Asking for money feels awkward, so nobody asks — *2 of 8 usable survey comments + 1 weak interview* — and the expense stays open past 7 days. *(Two survey comments also say an app made settling quick — a positive signal, not proof.)*
>
> **Why it matters to Splitwise:** the business goal is the % of shared expenses fully settled within 7 days of being added. If the record is unclear, no date is agreed and asking feels awkward, that percentage stays low even though the balance is visible.
>
> **What we think would help:** at the moment of adding, turn the messy note into a clear, fair, time-bound record — what it says, who owes what, what is still unclear, and a clear-by date taken from the group's own habit. No reminders, no rewards, no payment changes. *(This effect is not tested yet — the next test is the 3-user test.)*

**What you should check:**
- Is the "who" right? (payer/tracker in friends, flatmates, trips — and late payer)
- Does the "what goes wrong" match what you saw in your survey and your own group?
- Is anything here something you do **not** believe?
- Do you accept that we go ahead with the evidence we have (17 survey responses + 2 interviews) and say so honestly in the deck?

---

## 4. What we actually know vs what we are still guessing

| Statement | Where it comes from | How strong it is |
|---|---|---|
| Paying is easy; people can see the balance, yet many expenses stay open past 7 days | Assignment brief + public complaints | Starting point (not a measured rate) |
| In your survey (17 people): 11/17 said everyone paid within 7 days; 11/17 had no clear agreed payment date; 12/17 did not pay/ask the same day | Your survey | **Self-reported, 17 people, convenience sample — a weak signal, not proof** |
| Some people find asking a friend for money embarrassing; some had to follow up | 2 of 8 usable comments in your survey + 1 of 2 interviews (P2, interviewer paraphrase) + public posts | **Anecdotal** — tells us the issue exists for some; not how common |
| People pay by UPI/cash outside the app, then are not sure it is recorded | 1 of 2 interviews (P1: "I know I have done it. I would check the Google Pay transaction history and the date.") | **Weak signal** — one direct account; the survey did not ask this |
| Some plan to "adjust it next time in Splitwise" instead of paying directly | 1 of 2 interviews (P2, weakly) + 2 of 17 survey respondents ("waited to adjust") | **Weak signal** |
| App features helped two people settle quickly | 2 self-selected survey comments: "Quick, Cz Gpay split adjust' accordingly"; "Splitwise app made it quick." | **Anecdotal, positive** — suggestive only, not proof that apps cause faster settlement |
| "Who is included / what is shared" is often unclear | Public complaints only | **Guess** — not asked in your survey or the 2 interviews |
| People don't trust the balance | Public complaints only | **Guess** — not asked |
| Late payers would be fine with a clear card | Nothing yet | **Guess** — only 2 of 16 survey respondents were on the owing side; no late payer interviewed |
| Delay is usually cash-flow timing, not unwillingness | Public posts + 1 survey comment + 1 vague interview mention ("time constraints") | **Mixed guess** — must not assume unwillingness |
| No clear date is agreed in most groups | 11/17 in our survey ("later"/nothing) | **Survey signal** (self-reported, 17 people) — link to late payment not tested |
| Even knowing what is owed, people don't act the same day | 12/17 in our survey + 1 weak interview | **Survey signal** |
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
| Interview plan | Guide, consent script, record sheet (evidence collection closed at 2 interviews) | `docs/PRIMARY_RESEARCH_PLAN.md` |
| Metric breakdown | The 6 steps an expense goes through | `docs/BUSINESS_METRIC_DECOMPOSITION.md` |
| Problem statement — one page | Short standalone version of §3, ready to read or reuse in the deck | `docs/PROBLEM_STATEMENT.md` |
| Part 4 brief answer | All Part 4 questions answered in the brief's order, in simple words, with the evolution chain and engine-vs-research validation | `docs/PART_4_ANSWER.md` |
| Problem definition (final with current evidence) | The long version of §3 | `docs/PROBLEM_DEFINITION.md` |
| Success metrics, risks | How we would measure success; what could go wrong | `docs/SUCCESS_METRICS.md`, `docs/RISKS_AND_MITIGATIONS.md` |
| Final interview notes (2 unique) | What the 2 interviews said, what is weak/leading, what is missing | `docs/INTERVIEW_RESULTS.md` |
| 3-user test script | Step-by-step session + blank record sheet (not run yet) | `docs/MVP_USER_TEST_SCRIPT.md` |
| Deck outline | 10 slides, not built yet | `docs/DECK_OUTLINE.md` |
| Status tracker | One table: done / pending, updated every time | `docs/STATUS_TRACKER.md` |

---

## 6. What we do next — in order (nothing skipped)

| Order | Step | Who |
|---|---|---|
| 1 | **You read §3 and say: right / change this / I don't believe this** | You |
| 2 | Check the ClearBy design against the final problem statement — keep, change, or drop parts | Assistant, with you |
| 3 | Run the 3-user test (`MVP_USER_TEST_SCRIPT.md`) — **needs 3 real target users** — and record what worked / failed | You (assistant records) |
| 4 | Build the 10-slide deck and submit (with the honest limits: 17 survey responses + 2 interviews) | Assistant (you check) |
| — | **Optional, only if people become available:** more interviews or follow-up survey responses — `docs/FOLLOWUP_SURVEY_AND_INTERVIEW_CHEATSHEET.md` | You (assistant adds them) |

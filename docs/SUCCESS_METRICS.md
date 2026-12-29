# Part 7 — Define Success (draft 1)

**Status:** draft 2, 2026-12-26; survey values updated 2026-12-29 to **n = 17** (same survey, updated from 13 responses). Built from [`BUSINESS_METRIC_DECOMPOSITION.md`](BUSINESS_METRIC_DECOMPOSITION.md) (Part 2) and the deployed ClearBy prototype ([`mvp/README.md`](../mvp/README.md), [`MVP_LIVE_VERIFICATION.md`](MVP_LIVE_VERIFICATION.md)). **The survey (n = 17, convenience) has been reviewed** — provisional baselines and partial LI-3/LI-5/LI-7 values are filled from [`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md); **primary research closed 2026-12-29 with survey n = 17 + 2 unique interviews (of 5–6 planned;** [`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md)**); the 3-user test is not yet run**, so the "current baseline" column still says unknown where that is the truth.
**Labels:** **[E]** direct evidence, **[I]** interpretation, **[H]** hypothesis. Definitions are proposed for the deck's Success Metrics slide (slide 9 of [`DECK_OUTLINE.md`](DECK_OUTLINE.md)).

---

## 1. Start with the business metric

**Business metric:** `% of shared expenses fully settled within 7 days of being added`.

| Spec | Definition |
|---|---|
| Unit | one shared expense (one added line item in a group) |
| Numerator | added expenses where **every** participant's share is paid within 7 days of the expense being **added** — in the app or recorded as paid outside it |
| Denominator | all shared expenses added in the cohort window (7-day maturity required before counting) |
| Pass rule | all-or-nothing per expense; partial payments do not count |
| Counts as settled | payments, and offsets/netting/turn-taking **if recorded as settled** [H6] |
| Does not count | write-offs/waivers (tracked separately as `closed-not-paid`); deleted/mistaken/personal/single-person lines (tracked as exclusions, not silently dropped) |
| Diagnostic only | "within 7 days of the expense date" — late logging shrinks the real window (KF1) and is not the official anchor |
| Current baseline | **Provisional, from the survey (n = 17, convenience, self-reported; updated from 13 responses on 2026-12-29): 11/17 (64.7%) said everyone paid within 7 days; 6/17 (35.3%) took longer or were unpaid.** Screener-pass range 9–11/15 (60.0–73.3%) because 2 respondents failed the screener and cannot be removed from aggregates. This is a **proxy** — Q9 asked how long everyone took to pay, not "within 7 days of being added" — and is not a population estimate. No baseline can come from public feedback (KF8) |
| Direction of success | **Increase** vs baseline / vs control, without breaching any guardrail in §4 |

**[I]** Why this is the starting point: it is the company goal as written in the brief; everything else in this document exists only to predict and protect it.

---

## 2. From business metric to what ClearBy can influence

From Part 2 — each added expense must pass six gates; the product can touch four strongly, two partly, one not at all:

```
Business metric:  % expenses fully settled <= 7 days of being added
   │
   ├── G1 Logged clearly .......... product: clear first draft from a messy note      [HIGH]
   ├── G2 Seen & accepted .......... product: trusted, auditable restatement          [HIGH]
   ├── G3 Triggered <= 7 days ...... product: visible clearing expectation (group-set) [PARTIAL]
   ├── G4 Acted on ................. product: lower social cost of the ask (no nudges)[PARTIAL]
   ├── G5 Paid (rails, liquidity) .. outside product control (brief constraints)      [NONE]
   └── G6 Recorded as closed ....... product: settled status visible, persistent      [HIGH]
```

ClearBy sits at **G1–G3 (+ clarity half of G4, G6)**: note → structured extraction → deterministic ledger → clarity card (plain restatement, open questions, provisional assumptions, balances, **clear-by date**, neutral copyable summary).

---

## 3. Leading indicators

Each is chosen because it is (a) a gate in Part 2, (b) measurable from what a user tells us or from the card itself, and (c) expected to move *before* the lagging settlement rate **[H]**. None is validated yet.

| ID | Leading indicator | Gate | Definition (formula) | How it is measured | Rationale | Baseline |
|---|---|---|---|---|---|---|
| **LI-1** | **Record clarity rate** | G1 | Expenses where the user could tell who owed what, for whom and under what rule without asking ÷ expenses tested | MVP task: does the card's restatement + line items match the note? Survey: "Could you tell immediately…?" | Ambiguity at recording is the first leak (KF1, KF4, H11) | Unknown (survey / 3-user test) |
| **LI-2** | **First-time share acceptance (trust)** | G2 | Expenses where the user accepts the balance as correct first time ÷ expenses; plus trust rating 1–5 | 3-user test: compare card against own calculation; survey: "Did you accept the share first time / did you check it?" | Doubted balances stall on clarification (KF6, H9) | Unknown |
| **LI-3** | **Clearing-point coverage ≤ 7 days** | G3 | Expenses given an explicit or group-confirmed clearing date within 7 days of being added ÷ expenses | Card shows clear-by date from the group's chosen norm; survey: "When did the group expect this to be settled?" | The calendar gate between added and paid (KF2, KF3, H3, H5) | **Survey proxy (n = 17):** clear agreed date/time 6/17 (35.3%); "later" 4/17 (23.5%); nothing said 7/17 (41.2%); no clear date 11/17 (64.7%). Norm type not asked → ≤7-day share not computable; descriptive only |
| **LI-4** | **Cleared by the group's own expected point** | G3 | Expenses cleared by the expected point ÷ expenses with an expected point | Survey (expected point vs actual clearing date) | Tests whether the norm, once clear, is met — and separates rhythm from slippage | Unknown |
| **LI-5** | **Ask rate and ask comfort** | G4 | Expenses where someone had to ask for the money ÷ expenses; comfort raising the balance 1–5 | Survey: did anyone ask, who, how it felt; concept probe in interviews | The ask is the binding social cost (KF3, H10) | **Unknown** — not asked in the survey; only 2 of 8 usable open-text comments mention follow-up burden / awkwardness of asking (anecdotal) |
| **LI-6** | **Closure recording rate / gap** | G6 | % of paid expenses marked settled the same day; median days paid → marked settled; % "paid but still showing open" | Survey + 3-user test ("what would you do after paying?"); public proxy: buried pending splits [E: RE-01f856ea, RS004] | Paid ≠ recorded as settled; recording matters for the metric (KF1, KF6) | Unknown |
| **LI-7** | **Self-reported 7-day full settlement (lagging, primary outcome)** | All | Expenses fully settled ≤ 7 days of being added ÷ expenses, self-reported for the most recent shared expense | Primary survey (anchor: most recent shared expense) | First honest baseline; not a population estimate | **Survey (n = 17):** 11/17 (64.7%) said everyone paid within 7 days; 6/17 (35.3%) 8+ days, >30 days, or not paid. Screener-pass range 9–11/15 (60.0–73.3%). **Proxy** (payment timing, not anchored at added); convenience sample; descriptive only |

**[I]** LI-7 is the business metric itself, measured by survey at small scale; LI-1 to LI-6 are the levers ClearBy is supposed to move. Report them together; never present a rise in LI-1/LI-3 as proof that LI-7 rose.

---

## 4. Workflow quality — is the structured output correct?

"Correct" is defined at three levels: the **card's structure** (deterministic), the **extraction** (model + validation), and the **user's outcome** (answer key). The AI-native risk is that a wrong extraction is arithmetically consistent — so arithmetic checks alone are not enough (`MVP_LIVE_VERIFICATION.md`: the "all except D" misread passed every audit).

| ID | Quality metric | Definition | Target / bar | Where measured |
|---|---|---|---|---|
| **Q-1** | **Balance correctness** | Cards where every member's net balance equals the hand-computed answer key ÷ cards scored | 100% of **final** cards; any error must be either flagged provisional or raised as an open question | 3-user test with pre-computed answer keys; built-in samples |
| **Q-2** | **Line-item extraction accuracy** | Per line: amount, payer, split type, participants/weights, personal items excluded — exact match to answer key | Report field-level accuracy; no silent wrong splits | 3-user test; built-in samples; future redacted eval set |
| **Q-3** | **Ambiguity detection: precision / recall** | Precision: flagged questions that are real ambiguities ÷ flagged; recall: real ambiguities flagged ÷ real ambiguities | Report both; **missed ambiguities are the dangerous error** (shown as a wrong-but-confident number) | 3-user test, note with known ambiguities + planted ambiguity |
| **Q-4** | **Grounding** | Items/payments/left-out quotes that are verbatim excerpts of the note ÷ all such quotes | 100% (enforced: non-verbatim rejects the card) | Automated validation (`mvp/schema.py`), audit panel "Quote verified" |
| **Q-5** | **Arithmetic integrity** | Shares sum to item amount; balances net to zero; netting clears every balance; exact shares add up; money in integer paise | 100% (enforced by deterministic ledger) | 131 ClearBy tests; card audit checks |
| **Q-6** | **Refusal behaviour** | Invalid/unverifiable model output results in `unverified` card with **no balances** ÷ all such outputs | 100% (two attempts, then stop) | Provider/HTTP tests (fake provider); code path in `mvp/service.py` |
| **Q-7** | **Reliability & cost** | Repair rate; unverified rate; provider error rate; latency; transient failures | Report honestly (live check: 1 transient HTTP 502 in 16 rapid calls; 1 misread before prompt 1.1; 3/3 correct after) | `meta.attempts/repaired/latency_ms`; `MVP_LIVE_VERIFICATION.md` |
| **Q-8** | **PII guard** | Notes flagged as containing PII are stopped before any model call and never echoed ÷ PII-like notes | 100% | Guardrail tests + live check (422 `pii_detected`, not echoed) |

**How we know the system is right in normal operation (if this were a real pilot):** every card carries prompt version + SHA-256 and model name; deterministic tests block releases; a redacted, consented eval set of real notes with hand-computed answer keys runs on each prompt change (the golden-set idea extended to ClearBy); dashboards track repair rate, unverified rate, error rate and latency; **notes are not stored by default** (stateless, no database), so production content review is possible only with fresh, explicit consent.

---

## 5. Guardrail metrics — how we would know it is not creating new problems

| ID | Guardrail | Definition / question | Signal that it is being breached | Where measured |
|---|---|---|---|---|
| **GR-1** | **No added pressure on the other people in the group** | Comfort before vs after using the card; "would you be comfortable sharing this card with your group?"; "did it feel like being chased or judged?" | Comfort drops; words like pressure, chase, shame, demand; a "clear-by" date felt imposed | 3-user test + interviews; copy review |
| **GR-2** | **No new reminders, money movement or incentives** | Count of channels used to contact group members / payments moved / rewards offered by ClearBy | Any non-zero count | By design: stateless, no channel, no payments; static allowlist; CSP; tested (no external requests, no cookies/storage) |
| **GR-3** | **No over-trust in a wrong number** | In the 3-user test: when shown a note with one deliberately ambiguous line, does the user notice or accept the draft balance as final? | User treats a draft/provisional number as confirmed; does not read the assumption | 3-user test (task + observation) |
| **GR-4** | **No privacy exposure** | PII in any response/log; cookies/storage written; external requests; key leakage | Any occurrence | Automated tests + live checks (0 secret-shaped strings; 0 external resources; 0 storage) |
| **GR-5** | **No silent errors** | Wrong balance shown as final without an open question; unverified output showing balances | Any occurrence | Q-1 to Q-3, Q-6; answer-key checks |
| **GR-6** | **No metric gaming / misreading** | Exclusion rate; write-offs (`closed-not-paid`) tracked; late-logging share; groups with deliberate monthly norms reported separately — never as "unwilling" | Denominator shrinking; write-offs hidden; month-end groups reported as failures | Metric spec (Part 2 §1, §5); survey and pilot cohort reports |
| **GR-7** | **No new disagreements** | Disputes / "asked again" / awkwardness incidents after the card vs before (self-reported) | More friction reported with the card than without | 3-user test; pilot interviews |
| **GR-8** | **No automation bias in the evidence itself** | Beliefs treated as validated only with primary research; single labeler, AI-drafted labels disclosed; public data never used for prevalence | Any "most users…" claim from public data | Deck + Evidence Log review |

**What would make us stop or redesign [I]:** any privacy leak; any wrong final balance that was not flagged; users reporting more awkwardness than before; the clear-by date being read as a demand from ClearBy rather than the group's own norm.

---

## 6. What else makes success credible (evidence & process quality)

- **Discovery-engine accuracy is a separate scorecard, never mixed with MVP metrics:** golden set of 22 items — timing 19/22 (86.4%; 13/13 random, 6/9 targeted), evidence type 15/22 (68.2%), theme sets 10/22 (45.5%); single labeler (AI-drafted, author-confirmed as drafted); 22/22 benchmark is a development-set upper bound, not independent accuracy; 3 corrected timing examples (G18–G20) kept public. [Source: `GOLDEN_SET_EVALUATION.md`, `README.md`.]
- **The engine's findings are hypotheses until Part 3 checks them** (H1–H12).
- **Rule compliance is measured, not asserted:** no nudges, no rewards, no payment/UPI changes, no PII, no private sources.

---

## 7. Measurement plan: now → if Splitwise ran it

| Stage | Design | What it can show | What it cannot show |
|---|---|---|---|
| **Now — 3-user test (Part 6)** | 3–6 target-segment users on real messy notes; live LLM; pre/post clarity; balance vs pre-computed answer key; ambiguity flag/miss; comfort; time | Usability; whether extraction and questions are right on real notes; direction of clarity & comfort; failure catalogue | No settlement-rate change; no causal lift; no prevalence |
| **If Splitwise ran it — pilot (to propose)** | Randomise at **group level** (avoids contaminating one group's ledger): treatment = ClearBy card at record time; control = existing record; primary = % expenses settled ≤ 7 days (cohort by added date, 7-day maturity); secondary = LI-1…LI-6; guardrails GR-1, GR-3, GR-5, GR-7 | Whether the card changes settlement rate **for already-cooperative groups** (H12) | Effect on chronic non-payers; whether it works for very large groups/couples |
| **Cohort cuts (pre-registered)** | Group type (friends/meals, flatmates, trip; exclude couples); group size; amount band; whether a clearing point existed; deliberate monthly-norm groups reported separately | Where it works, if anywhere | — |
| **Guardrail review** | Staged rollout; stop rules from §5; weekly review | Safe to continue or not | — |
| **Sample size** | Not set here — needs a power calculation against the baseline (LI-7) | — | Do not quote an invented target |

**Cadence [I]:** weekly by added-date cohort; 7-day maturity; report numerator, denominator, exclusions, write-offs separately; every change to prompt/model is versioned (prompt SHA-256 shown on the card) and evaluated on the redacted eval set before rollout.

---

## 8. Claims checklist (for the deck)

| Claim we may make | Claim we must not make |
|---|---|
| ClearBy is live, uses a live LLM (`gemini-3.5-flash-lite`, prompt `clearby-1.1`), with deterministic ledger and 131 tests | "ClearBy is accurate" / "users settle faster with ClearBy" (not tested) |
| The 3-user test showed n = … completed / balance correctness on those notes | "X% of users prefer ClearBy" or any prevalence |
| Leading indicators L1–L6 moved in direction / did not move in the test (if observed) | "We moved the 7-day settlement rate" (needs cohort comparison) |
| One live misread was found and fixed via prompt 1.1, 3/3 re-runs correct | "The model no longer makes split errors" |
| Public data frames hypotheses (2,229 items, 73 sources) | "Most Indian users…" or any market rate from public posts |
| In our convenience survey (n = 17), 11/17 respondents said everyone paid within 7 days; 6/17 had a clear agreed payment date; 12/17 did not pay or ask the same day | "64.7% of Indian users settle within 7 days" / any population rate, market share or causal claim from 17 self-selected responses; calling the survey baseline the business metric (it is a proxy) |

---

## 9. Open items to finish Part 7

1. ~~Fill the baseline and LI-7 from the primary survey~~ — **done provisionally** from the n = 17 survey (11/17, 64.7%; proxy, descriptive only; updated from 13 responses on 2026-12-29). **Still open:** LI-1, LI-2, LI-4, LI-6 (not asked in the survey → 3-user test); optional survey crosstabs if the anonymised raw response sheet is shared.
2. Add the 3-user test results (Q-1 to Q-3, GR-1, GR-3, GR-7) once that test is run.
3. Lock the pilot sample size after baseline is known — **not yet**: n = 17 convenience is too small and too soft to power a pilot; needs a real baseline (survey/interviews plus, ideally, Splitwise's own data).

*Note: unchanged rows LI-1, LI-2, LI-4, LI-6 remain "Unknown" because the survey did not ask about ambiguity, trust/checking, cleared-by-expected-point, or closure recording.*

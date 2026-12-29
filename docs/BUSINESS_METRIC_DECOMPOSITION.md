# Part 2 — Business Metric Decomposition

**Status:** draft 2, 2026-12-26. This is working analysis for the Splitwise PM case — the `Part 2: Break Down the Business Metric` answer, and the backbone of deck slides 1–2 and Part 7 (success metrics).
**Primary input:** [`RESEARCH_FINDINGS_INITIAL.md`](RESEARCH_FINDINGS_INITIAL.md) (KF1–KF8, H1–H12), [`SAMPLE_REPORT.md`](SAMPLE_REPORT.md) §7 (opportunity hypotheses OPP-…), [`RESEARCH_DATA.md`](RESEARCH_DATA.md); survey (**n = 17**, convenience; updated from 13 responses on 2026-12-29) in [`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md).
**Validation status:** primary research closed 2026-12-29 with what was available: the survey (self-reported 7-day full settlement **11/17, 64.7%** — a proxy, not the added-anchored metric; clear agreed payment date 6/17, 35.3%; 11/17 no clear agreed date; 12/17 did not pay or ask the same day; 2 of 8 usable comments on the awkward ask/chasing; 2 comments say an app made it quick) + **2 unique interviews of 5–6 planned** ([`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md): P1 checked Google Pay history after paying outside the app; P2 weakly on the awkward ask and adjusting next time). Everything about "what moves the metric" below remains a hypothesis; nothing is statistically validated.

**Labels used throughout:** **[E]** direct evidence (verbatim quote + `RE-…`/`RS…` ID), **[I]** AI interpretation, **[H]** unvalidated hypothesis. Rules from the findings doc apply: no prevalence or rates from public data; delay is never read as unwillingness; delayed recording is not payment.

---

## 1. The metric, defined precisely

From the brief:

> Increase the percentage of shared expenses that are **fully settled within 7 days of being added**. An expense counts as settled when **every participant's share has been paid**, whether through the app or recorded as paid outside it.

| Element | Definition used here | Why / caveat |
|---|---|---|
| **Unit** | One shared expense (one added line item in a group) | Not a balance, a group or a user. A trip with 20 lines contributes 20 chances to pass/fail. |
| **Numerator** | Added expenses where **all** participants' shares are paid within 7 days of being added | All-or-nothing per expense (see §2.1, weakest-link). |
| **Denominator** | All shared expenses added in the cohort period | Needs 7 days of maturity before computing. |
| **Anchor event** | The moment the expense is **added** (brief wording) | Not the moment it happened. Track "within 7 days of the expense date" as a diagnostic only — late logging shrinks the real window (KF1). |
| **Window** | 7 days from added | Define whether this is 7×24 h or end of the 7th calendar day; state it in the metric spec. |
| **"Fully settled"** | Every participant's share has been paid through the app **or recorded as paid outside it** | Partial payments do not count. Offsets/netting/turn-taking count **only if recorded as settled/adjusted** [H6; RE-89c47f9c, RS070; RE-1d1d4646, RS066; RE-e553e6f9, RS042]. |
| **Not "settled"** | Write-offs, waivers, abandoned balances | Track separately as `closed-not-paid`; do not count as success and do not hide them. |
| **Excluded from denominator** | Deleted/mistaken entries, single-person lines, personal items never meant to be shared | Record exclusions so the denominator cannot be gamed. |

**Formula:** `7-day settlement rate = settled-within-7 expenses ÷ shared expenses added` (cohort by added date).

**Two things the metric is not:**
- It is not `% of balances paid` — a group with one monthly settle-up can have a high balance-settled rate and a low expense-level 7-day rate.
- It is not a measure of willingness. Under KF2, a month-end/salary cycle [E: RE-022da486, RS069; RE-850cbdfa, RS072] counts as "not settled in 7 days" while working as designed for that group.

---

## 2. The decomposition

### 2.1 The structural fact: it is a weakest-link metric

An expense is "fully settled" only when the **slowest participant** has paid. So at the expense level:

`P(settled ≤ 7 days) ≈ P(record clear) × P(accepted | clear) × P(trigger ≤ 7 days) × P(acts | triggered) × P(paid | acts) × P(recorded closed ≤ 7 days)`

Each factor is a different person's behaviour at a different moment, and the factors are correlated (a group norm lifts several at once). It is a diagnostic tree, not a statistical model **[I]**. The practical consequence: the product's leverage is on the gate that is *both* product-influenceable and most often the bottleneck — not on the slowest chronic non-payer, whom constraints (no reminders, no incentives, no payment changes) cannot touch anyway **[H12]**.

### 2.2 The six gates (user behaviour → product outcome)

Every added expense passes through six gates between "added" and "settled". Each gate is a user behaviour; each product outcome is what Splitwise-style product surface can do about it.

| Gate | User behaviour (what must happen) | Product outcome that moves the gate | Evidence that the gate leaks |
|---|---|---|---|
| **G1 Logged clearly** | Payer records payer, amount, participants and split rule so everyone can understand it | **Clear first draft** — participants, split rule and personal items unambiguous at the moment of adding; ambiguity flagged, not guessed | Messy notes are the norm: per-expense participant tracking and subgroups [E: RE-436321c6, RS069], personal items with no debtor [E: RE-88ef63d9, RS011], pools/advances don't fit expense-only apps [E: RE-3d858d22, RS011]; logging backlog [E: RE-73c140e3, RS055] |
| **G2 Seen & accepted** | Each participant notices the expense, checks the share and accepts it as fair | **Trusted share** — plain-language restatement, auditable calculation trail, assumptions visible | People keep their own paper trail: pen + bill initials [E: RE-87b8207a, RS072], bills attached with "Keep it clear" [E: RE-0c42687b, RS069]; doubt about simplified debt [E: RE-37df56b6, RS006]; "settle up" not understood [E: RE-a6814c1c, RS006] |
| **G3 Triggered** | A clearing point (implicit habit or explicit agreement) arrives **within 7 days of the expense being added** | **Visible clearing expectation** — the group's clearing point is stated; where none exists, the group can pick one inside 7 days | Natural triggers work: end of trip [E: RE-b08c07fc, RS066], weekly in a house [E: RE-71f9d7eb, RS041]. Where none exists, things drift: monthly cycles [E: RE-850cbdfa, RS072], "pushing it off for months" [E: RE-7511f73f, RS050] |
| **G4 Acted on** | Each participant initiates payment/offset — or the payer has to ask | **Low-friction hand-off** — states what is owed and how it will be cleared; neutral language; reduces the need for a personal ask | The ask is costly: "I absolutely hate" chasing [E: RE-429c2385, RS070], "miser" label [E: RE-69fd8996, RS045], awkwardness after asking [E: RE-31e84c27, RS041]; nudges ignored [E: RE-9584df9e, RS049] |
| **G5 Paid** | Money moves (in-app or UPI/cash) or an offset is applied, and the payer has the money at that moment | **Outside product control** — brief forbids changing payments/UPI; liquidity is personal (salary timing [E: RE-022da486, RS069; RE-850cbdfa, RS072]) | Waiting for salary/next month is a stated, non-problematic reason [E: RE-022da486, RS069] — must not be read as unwillingness |
| **G6 Recorded as closed** | Payment is marked/confirmed, so the expense shows as fully settled and stays findable | **Recorded closure** — settled status visible and persistent; no "paid but showing open" limbo | Pending splits vanish or get buried after a week [E: RE-104d47f1, RS001; RE-01f856ea, RS004]; people search for unpaid items [E: RE-d4d4b391, RS004] |

### 2.3 Five analytics insights that fall out of the decomposition

1. **The last participant decides the expense.** Because it is all-or-nothing, the metric is an *expense-level* weakest-link event. A product that helps the fast payers faster moves nothing; one that closes the marginal participant's gate moves the metric **[I]**.
2. **The clock starts at "added", so logging lag eats the real window.** A trip logged two days after returning [E: RE-73c140e3, RS055] leaves 5 days; being "too lazy to actually calculate and add" [E: RE-7511f73f, RS050] can leave none. Also, money repaid before logging is never credited as settlement. (Diagnostic only — the brief's anchor stays "added".) **[E/I]**
3. **"Settled" is a group-recognised closure, not "a payment was sent".** Offsets, turn-taking and cycles clear balances without a transfer [E: RE-89c47f9c, RS070; RE-1d1d4646, RS066; RE-e553e6f9, RS042]; the metric spec must name which of these count (recommended: yes, if recorded as settled). **[H6]**
4. **A deliberate monthly/salary cycle is functional, not delinquency.** KF2: it is a norm, not unwillingness. The product cannot and should not "force" an earlier payment; it can only make the expectation explicit and visible. **[E/I]**
5. **We have no baseline from public data.** 15 of the 22 golden-set gold timing labels are `unclear`, and all 13 random items are `unclear` (see `GOLDEN_SET_EVALUATION.md`); public feedback is complaint-skewed (KF8). The first honest baseline has to come from the primary survey. **[E/I]**

---

## 3. What the product can influence vs what depends on the people

| Gate / part | Mainly controlled by | Can the product influence it under the brief's constraints? | How we would measure that part (user-tellable or public) |
|---|---|---|---|
| **G1** Logged clearly — participants, split rule, personal items | User input + product structure | **Yes — high.** Turn a messy note into a structured, auditable draft; flag ambiguity as a question instead of guessing | Survey: "Could you tell immediately who owed what and for what?" / "Did anyone have to ask what an item was for?" · MVP: extraction correctness, questions flagged vs missed |
| **G2** Seen & accepted — trust in the share | People's reading + product presentation | **Yes — high.** Plain-language restatement, calculation trail, assumptions shown, no shame language | Survey: "Did you accept the share as correct first time?" / "Did you check or doubt the number?" · trust rating 1–5 · disputes per 10 expenses |
| **G3** Trigger — clearing point falls within 7 days | Group norm/habit (people) | **Partial.** Product can make the expectation explicit and visible (group picks or confirms a clear-by date); it cannot impose one on the group | Survey: "When did the group expect this to be settled?" (same day / within a week / month-end or salary day / end of trip / whenever / no expectation) · "% whose expected clearing point is ≤ 7 days" · "cleared by expected point?" |
| **G4** Acted on — initiates payment, or payer asks | Individuals' willingness + social context | **Partial.** Product can reduce the need for an awkward personal ask (neutral record, explicit shared rule, payer-side clarity) but cannot send reminders/nudges to people who owe | Survey: "Did anyone have to ask for the money?" (yes/no, who) · comfort raising it 1–5 · days from trigger to payment · delay reasons (multi-select + open) |
| **G5** Paid — rails, transfer success, liquidity | Payment systems, banks, individuals' cash flow | **No.** Brief forbids changing payments/UPI; MVP must not move money or hold credentials; product cannot change salary dates | Survey: "How was the last share paid?" (in-app settle / UPI / cash / offset / not yet) · "What held it up?" (waiting for salary, cash crunch, forgot, assumed clubbed, awkward, dispute, didn't know how) · public: reviews about vanished splits/pushed payments (proxy only) |
| **G6** Recorded as closed | User action + product visibility | **Yes — medium/high.** Mark-settled flow, persistent pending items, paid ≠ received distinction | Survey: "When the last share was paid, was it marked settled / did it still show open?" · gap in days paid → marked settled · public proxy: pending splits buried [E: RE-01f856ea, RS004] |

**[I]** The boundary is the strategy: the brief's constraints push the product away from G5 and away from automating G4's "pressure", towards **G1–G3 and G6 plus the clarity half of G4** — i.e. making the obligation *clear, fair, agreed, time-bound and visibly closed*.

---

## 4. How each part would be measured (user-tellable or public only)

No Splitwise internal data is available, and none should be assumed. Every measure below comes from what a respondent tells us or from public sources. Candidate leading indicators for Part 7 are marked **LI**.

| Driver | Candidate measure | Definition (numerator / denominator) | Where it comes from | Known bias / limit |
|---|---|---|---|---|
| Baseline | **Self-reported 7-day full settlement rate** | Expenses fully settled within 7 days of being added ÷ shared expenses added, for respondents' most recent shared expense, over a short recall window | Survey (anchor: most recent shared expense; asked paid date → added date → last share paid date → expected clearing point) | Recall error around the 7-day boundary; small non-probability sample; self-report |
| G1 | **Record clarity rate** (LI) | Expenses where the respondent could tell who owed what, for whom, without asking ÷ expenses added | Survey comprehension item + MVP task: user checks a balance against their own note | Social desirability; respondents may not remember |
| G1/G2 | **Ambiguity incidence** (LI) | Expenses with ≥1 ambiguity (unclear participant, personal item in group note, uneven split, partial payment, late joiner/leaver) ÷ expenses | Survey multi-select; interviews (H11) | Self-report; definition is ours |
| G2 | **First-time acceptance / trust** (LI) | Expenses where the respondent accepted the share as correct first time ÷ expenses; plus "trust the number without checking" 1–5 | Survey + interview probe; MVP: errors caught against the original note | Acceptance ≠ correctness; people may not check |
| G3 | **Clearing-point coverage** (LI) | Expenses whose group expected clearing within 7 days ÷ all expenses | Survey: "When did the group expect this to be settled?" | Expected point may be tacit; answers may be given after the fact |
| G3 | **Cleared-by-expected point** | Expenses cleared by the group's own expected point ÷ all expenses | Survey: expected point vs actual clearing date | Tests H3/H5 |
| G4 | **Ask rate & comfort** (LI) | Expenses where someone had to ask for the money ÷ all expenses; comfort raising the balance 1–5 | Survey (did anyone ask, who; how it felt) | The ask may be invisible to the person asked; sensitive |
| G4/G5 | **Delay reason mix** (diagnostic, guardrail against misreading) | Share of delayed expenses attributed to waiting for salary/cash crunch vs forgot vs assumed clubbed with next vs awkwardness vs dispute vs didn't know how | Survey (multi-select + open text) | Self-serving attribution; must not be read as "excuses" |
| G6 | **Closure gap** (LI) | Median days between last share paid and expense marked settled; % "paid but still showing open" | Survey; MVP card after payment | Recall near zero; people may never mark it |
| Guardrail | **Did the product create new problems?** | Comfort/awkwardness after using the card vs before; "felt judged or chased" count; PII echoed count; wrong-split errors | MVP test + interviews (Part 6) | Tiny n; direction only |

**Public proxies and why they are only proxies.** Raw keyword presence in Splitwise app reviews: `settle` 7.9%, `owe` 9.1%, `remind` 0.7%, `upi` 1.8% of 1,795 reviews (KF8; raw substring, not themes). Google Pay reviews describe pending splits getting buried after a week [E: RE-01f856ea, RS004]. Golden-set agreement (timing 19/22: random 13/13, targeted 6/9) measures the *classifier*, not real settlement. None of these can estimate the baseline: they are complaint-skewed, self-selected and silent on the quiet, settled majority (KF8) **[E/I]**.

---

## 5. Does the metric behave differently by group type and expense?

Direct-evidence rows from §4.8 of the findings; the "expected effect on the metric" column is **[H]** (hypothesis, to test in the survey — none is measured).

| Group / expense type | What the evidence says **[E]** | Expected effect on the 7-day metric **[H]** | Product lever |
|---|---|---|---|
| **Trips / travel** | Natural end-of-trip settlement [RE-b08c07fc, RS066; RE-abb407e9, RS003]; per-item subgroups and personal items [RE-436321c6, RS069; RE-88ef63d9, RS011]; logging backlog at the end [RE-73c140e3, RS055]; large balances can linger [RE-7511f73f, RS050] | Clear trigger = end of trip → **within 7 days iff the trip is short and logging is prompt**; main leaks are G1 (backlog, personal items) and possibly big-balance avoidance | Clear first draft from the messy note; explicit clear-by = trip end |
| **Flatmates / hostel / PG** | Month-end / salary day [RE-850cbdfa, RS072] or weekly [RE-71f9d7eb, RS041]; common vs personal, unequal usage, guests, buy-outs [RE-9bda74f4, RS072; RE-702dbb3a, RS067; RE-09aa8340, RS047] | Fixed monthly norm → a **functional slice is deliberately > 7 days**; weekly houses will look much better; unfair-rule disputes hurt G2 | Explicit clearing expectation, fair-rule recording, audit trail |
| **Friends / meals / outings** | Small, frequent, face-to-face; ₹40 auto rides [RE-712d1217, RS070], ₹500–1,000 meals [RE-a0ccd2d9, RS054]; awkwardness, labels, avoiding outings [RE-429c2385, RS070; RE-a5ecaf53, RS070]; some settle within a week [RE-dfcf8992, RS049] | **Likely the largest leakage zone** — no end-point, small amounts make asking feel petty (KF4); G3 (no trigger) and G4 (ask cost) bind | Reduce ambiguity; make the expectation explicit; lower the social cost of the ask |
| **Couples** | Debt frame rejected as transactional [RE-42a291fa, RS048; RE-11ab1a8a, RS062; RE-a38796d2, RS062]; pooling, ratios, alternating, tracking [RE-be903164, RS053; RE-b381c6e2, RS053; RE-efa7ffba, RS052; RE-e11601e6, RS062] | **The 7-day settlement metric is a poor fit** — many shared expenses are not meant to be "settled" at all; excluding them from the denominator may be right | Not a target segment for this metric |
| **Colleagues / office / family** | Thin: one office team outing in a Google Pay group split [RE-8bb6feda, RS004]; family expenses in Splitwise [RE-d2e0d555, RS006] | **Unknown** — do not claim | — |
| **Large groups** (e.g. 20 on a trip) | Needed "group leaders" to manage the split; app literacy varies [RE-a6814c1c, RS006] | Weakest-link effect amplifies: more participants → more chances of one leak | Participant-list clarity; roles |
| **Amount** | No monotonic effect shown: ₹500 chased for a year [RE-0139fd63, RS059], ₹25k written off [RE-38c352a8, RS059]; large trip sums settle fast or linger [RE-abb407e9, RS003; RE-7511f73f, RS050] | **Not supported** that amount alone predicts delay | Do not use amount as a targeting rule without survey evidence |

**Time-period caveat:** the brief asks "within 7 days of being added". A month-end group that adds January's rent on the 1st and clears on the 31st will show ~0% on this metric by design. That is a **metric-fit caveat for the deck**, not a moral judgement about the group.

---

## 6. Where the highest-potential opportunities lie

Method: take the discovery engine's nine opportunity hypotheses (SAMPLE_REPORT §7, computed on the engine's 66-item seed corpus / 28 sources — not the 2,229-item India research corpus; index = 20 × Σ weight × score, support and evidence quality computed from the corpus, impact/relevance/influenceability analyst judgements) and locate each one on the six gates, then filter by what the brief lets the product touch. The India research findings KF1–KF8 (§4 of RESEARCH_FINDINGS_INITIAL) are the cross-check on what is real for Splitwise users in India.

| Engine opportunity (index) | Gate(s) | Evidence support | Influence under constraints | Verdict |
|---|---|---|---|---|
| **OPP-product_friction** (97) — make the hand-off from recorded expense to settled money legible | G4, G6 | 22 units / 13 sources | Medium: in-app hand-off clarity is in scope; rail speed is not | **Keep only the in-scope slice** — "is it recorded as settled?" (G6). Much of the original evidence is about payout/limbo on payment rails, which the brief forbids changing |
| **OPP-convenience_and_fewer_transfers** (85) — make batching a deliberate choice, not hidden delay | G3 | 21 units / 15 sources | Low–medium: netting/batching is a valued choice, not a defect | **Secondary**; do not fight periodic settlement (KF2) |
| **OPP-incorrect_expense_records** (84) — make the shared record verifiable without detective work | G1, G2 | 7 units / 6 sources | **High** (records, receipts, calculation trails are product-controlled) | **Core** |
| **OPP-social_discomfort** (76) — reduce the ambiguity that makes asking feel risky | G4 | 10 units / 7 sources | Medium: payer-side framing and shared expectation are allowed; reminders are not | **Core** |
| **OPP-trust_and_accountability** (75) — transparent settlement state without shame or surveillance | G2, G6 | 10 units / 5 sources | **High** (neutral, non-judgemental presentation) | **Core** |
| **OPP-forgetfulness** (65) — keep open balances visible at the moment people choose to act (without nudges) | G3 | 7 units / 7 sources | **Low**: nudging debtors is banned; self-serve visibility only | Limited |
| **OPP-disagreements** (64) — give both sides the same evidence | G2 | 2 units / 2 sources | Medium (same auditable record) | Keep as supporting; thin evidence |
| **OPP-group_expectations** (61) — make existing group arrangements legible, not prescribed | G3 | 10 units / 7 sources | Medium–high (surface the group's own clearing norm) | **Core** |
| **OPP-cash_flow_constraints** (41) — make timing mismatches visible without changing rails or extending credit | G4, G5 | 1 unit / 1 source | **No** (liquidity, rails, credit are outside product control) | **Not addressable**; must not misread as unwillingness |

**Shortlist.** After removing what depends on payment rails, credit or nudging debtors, the in-scope, product-influenceable, best-evidenced cluster is **G1 + G2 + G3 (+ the clarity half of G4): record clarity → trusted share → visible clearing expectation inside 7 days.** The engine's top-ranked generic opportunity (product friction) overlaps only partly, through G6.

### 6.1 The opportunity hypothesis that comes out of the decomposition

> **If** a group's messy shared-expense record is turned at the moment of adding into a **clear, fair, auditable obligation with an explicit clearing date inside 7 days** and visible open questions, **then** fewer shares stall on confusion or on an unstated clearing norm, and more expenses are fully settled within 7 days — without reminders, incentives or payments. **[H; to be validated in Part 3 and tested in Part 6]**

- **Target segment (to validate):** recurring payer/tracker in friends-meals, flatmates and trip groups; must also test late payers (H7).
- **Gates addressed:** G1, G2, G3 + clarity half of G4, G6.
- **Why non-AI alternatives miss it:** messy real notes (Hinglish shorthand, "all except D", personal items, partial payments, subgroups) break template forms and rule parsers; a prompted LLM with a fixed schema, verbatim-quote grounding and a deterministic ledger can structure them and *flag its own uncertainty* as questions — with balances still computed by deterministic code, never by the model (see `mvp/README.md`).
- **What would falsify it (from H1–H12):** respondents say the share is never ambiguous (H11 false); they want analytics, not a neutral record (H1 false); a fixed 7-day expectation is already universal (H3 false); the card adds no clarity over their current method (H9/H12); the ask is acceptable to them and reminders are irrelevant; late payers find it useless or intrusive (H7).
- **What it cannot claim:** it cannot move chronic free-riders or cash-flow-timed payers, and a 3-user test cannot show causal lift in 7-day settlement (H12).

---

## 7. What primary research must now test (feeds Part 3)

1. **Baseline** — self-reported 7-day full settlement for the most recent shared expense (paid date → added/recorded date → expected clearing point → last share paid date → how it was cleared).
2. **Clearing norm** — what the group expected (same day, within a week, month-end/salary day, end of trip, whenever), whether it cleared by then, and how the respondent knew (H3, H5).
3. **Why it stays open** — delay reasons (multi-select + open text): waiting for salary/cash crunch, forgot, assumed it would be clubbed with the next one, awkward to ask or to be asked, dispute over the amount, didn't know how, other (H4; never collapse these into "unwilling").
4. **Trust** — did they check the balance, did they accept it first time, what made them doubt it (H9).
5. **The ask** — did anyone have to ask; who; wording/channel if they remember; how it felt; has anyone ever asked them (H10).
6. **Ambiguity** — which rules caused friction: common vs personal, fixed vs usage, guests, leavers, partial payments, personal items in trips (H11).
7. **Group type coverage** — more than one group type; mix fast and slow settlers; no PII.

If the existing survey does not cover a row, add it or cover it in the 5–6 interviews where possible — otherwise mark the row **untested** rather than assuming it (the 2 interviews available did not cover most of these rows).

---

## 8. Evidence cited in this document

Rules: **[E]** = direct evidence (ID resolves in `data/research_corpus.json`, indexed in `RESEARCH_FINDINGS_INITIAL.md` Appendix A); **[I]** = AI interpretation; **[H]** = unvalidated hypothesis.

**Direct-evidence IDs used:** RE-022da486 (RS069), RE-01f856ea (RS004), RE-09aa8340 (RS047), RE-0c42687b (RS069), RE-11ab1a8a (RS062), RE-104d47f1 (RS001), RE-1d1d4646 (RS066), RE-2c47a4aa (RS003), RE-31e84c27 (RS041), RE-37df56b6 (RS006), RE-38c352a8 (RS059), RE-3d858d22 (RS011), RE-429c2385 (RS070), RE-436321c6 (RS069), RE-42a291fa (RS048), RE-69fd8996 (RS045), RE-702dbb3a (RS067), RE-71f9d7eb (RS041), RE-73c140e3 (RS055), RE-7511f73f (RS050), RE-850cbdfa (RS072), RE-87b8207a (RS072), RE-88ef63d9 (RS011), RE-89c47f9c (RS070), RE-8bb6feda (RS004), RE-9584df9e (RS049), RE-a0ccd2d9 (RS054), RE-a38796d2 (RS062), RE-a5ecaf53 (RS070), RE-a6814c1c (RS006), RE-abb407e9 (RS003), RE-b08c07fc (RS066), RE-b381c6e2 (RS053), RE-be903164 (RS053), RE-d2e0d555 (RS006), RE-d4d4b391 (RS004), RE-dfcf8992 (RS049), RE-e11601e6 (RS062), RE-e553e6f9 (RS042), RE-efa7ffba (RS052).

**Other sources:** RESEARCH_FINDINGS_INITIAL.md KF1–KF8, §4.3–4.9, H1–H12; SAMPLE_REPORT.md §7 (opportunity hypotheses + index formula); RESEARCH_DATA.md §2 (corpus counts, keyword presence); GOLDEN_SET_EVALUATION.md (timing agreement 19/22; 15/22 gold timing labels unclear); docs/METHODOLOGY.md.

**Known gaps in this draft:**
- Survey reviewed (**n = 17**, convenience, self-reported; updated from 13 responses on 2026-12-29) — see [`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md): provisional proxy baseline **11/17 (64.7%)** paid within 7 days; no clear agreed payment date **11/17 (64.7%)**; did not pay or ask the same day **12/17 (70.6%)**; 2 of 8 usable comments on the awkward ask/chasing; 2 say an app made it quick. The survey did **not** ask ambiguity, trust, settlement mode or closure recording; aggregates only (no crosstabs); 2 screener fails cannot be removed (range 9–11/15 = 60.0–73.3% within 7 days). Primary research closed with **2 unique interviews (of 5–6 planned)** — no more people available; brief allows survey *and/or* interviews. No primary-research validation of "what moves the metric"; direction unchanged from the 13-response snapshot.
- Group-type, size and amount effects in §5 are hypotheses, not measurements.
- The effect sizes of G1–G6 on 7-day settlement are unknown and cannot be estimated from public feedback.

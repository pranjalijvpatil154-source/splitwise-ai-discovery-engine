# 10-slide PDF deck `NL_Splitwise` — outline (draft 0)

**Status:** outline only, updated 2026-12-29. No slide is built yet. **Survey done (n = 17, convenience; updated from 13 responses on 2026-12-29) — results in [`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md)**; **Discovery Engine live at <https://splitwise-discovery-engine.onrender.com/>** ([verification](ENGINE_LIVE_VERIFICATION.md)); **3-user test script + record sheet ready** ([`MVP_USER_TEST_SCRIPT.md`](MVP_USER_TEST_SCRIPT.md), test not yet run). **Primary research is closed with the evidence available (2026-12-29): survey 17 + 2 unique interviews (of 5–6 planned; [`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md)); problem statement final with labels ([`PROBLEM_DEFINITION.md`](PROBLEM_DEFINITION.md)).** Still pending: the 3-user test sessions only. Slides marked **[PENDING]** cannot be finalised until those are done. Nothing in this outline may be presented as a result before it exists.
**Brief rules for the deck:** ≤10 slides (title slide counts); every slide title states the key message; ≤40 MB; file named `NL_Splitwise` (e.g. `NL_Splitwise.pdf`); minimum font 14 pt for PPT/Google Slides; readable background; colour-blind-safe colours; supporting artefacts hyperlinked and publicly accessible; **the Fellow's name must NOT appear anywhere in the deck**; deadline **10 Jan 2027, 3:59 PM IST**.
**Sources:** [`BUSINESS_METRIC_DECOMPOSITION.md`](BUSINESS_METRIC_DECOMPOSITION.md) → slide 2; [`PART_1_ENGINE_SLIDE.md`](PART_1_ENGINE_SLIDE.md) → slide 3; [`PRIMARY_RESEARCH_PLAN.md`](PRIMARY_RESEARCH_PLAN.md) → slide 4; [`PROBLEM_DEFINITION.md`](PROBLEM_DEFINITION.md) → slides 5–7; [`mvp/README.md`](../mvp/README.md) + [`MVP_LIVE_VERIFICATION.md`](MVP_LIVE_VERIFICATION.md) → slide 8; [`SUCCESS_METRICS.md`](SUCCESS_METRICS.md) → slide 9; [`RISKS_AND_MITIGATIONS.md`](RISKS_AND_MITIGATIONS.md) → slide 10.

---

## Slide map vs the brief's required content

| Brief requirement | Slide |
|---|---|
| Title slide (counts in the 10) | 1 |
| Business metric decomposition | 2 |
| Discovery engine findings **+ 1-slide explanation of how the engine works** | 3 |
| User research (survey and/or 5–6 interviews; supported/challenged) | 4 |
| Chosen target segment | 5 |
| Root cause and problem definition | 6 |
| Solution rationale | 7 |
| MVP and user testing | 8 |
| Success metrics | 9 |
| Risks and limitations | 10 |

---

## Slide 1 — Title

- **Message title:** "Splitwise: the 7-day settlement gap is a clarity problem, not a payment problem"
- **On the slide:** "Shared Expense AI Discovery Engine — PM case study" · product chosen: Splitwise · date · one-line scope: "Discover why shared expenses stay open, validate with users, and test a clarity-first MVP — without reminders, rewards or payments."
- **Do NOT put:** the Fellow's name, photo, or contact details anywhere.
- **Links:** none needed (or a tiny "artefacts linked on slide 10").
- **Status:** ready to lay out.

## Slide 2 — Business metric decomposition

- **Message title:** "The metric is weakest-link: one unclear, untriggered or unrecorded share keeps the whole expense open"
- **On the slide:**
  - Metric definition: `% of shared expenses fully settled within 7 days of being added`; settled = every participant's share paid, in-app or recorded outside; pass/fail per expense; clock starts at **added**; offsets count only if recorded; write-offs tracked separately.
  - Six-gate tree: **G1 Logged clearly → G2 Seen & accepted → G3 Triggered ≤7 days → G4 Acted on → G5 Paid → G6 Recorded as closed**; tags: product can move **G1, G2, G6 strongly; G3, G4 partly; G5 not**.
  - Key lines: "slowest participant decides the expense"; "monthly/salary cycles are functional, not unwillingness"; "no baseline from public data — first baseline from our survey (n = 17, convenience): 11/17 (64.7%) self-reported everyone paid within 7 days; a proxy, not a population rate".
- **Visual:** horizontal gate diagram; colour-blind-safe palette with text labels and shapes.
- **Source:** Part 2 §§1–3, 5.
- **Status:** ready; provisional baseline from survey (n = 17, convenience, self-reported; updated from 13 on 2026-12-29) — label as proxy in a footnote; 2 interviews supplement (see slide 4).

## Slide 3 — Discovery Engine: how it works + findings

- **Message title:** "The Discovery Engine turns 2,229 public signals into traceable findings — and shows its own error rate"
- **On the slide (two columns, dense but ≥14 pt):**
  - **Left — how it works (the required 1-slide explanation):** 7-mode strip `Ingest → Classify → Patterns → Opportunities → Validate → Quality eval → Report`; deterministic cue-based labels with verbatim quotes, `unclear` when evidence is weak; optional LLM only as an untrusted proposal; public sources only (2,229 items, 73 sources, 9,080 captured: India app reviews, 33 Reddit threads, YouTube comments, 14 articles/blogs); seed corpus 66 items / 28 sources.
  - **Quality:** golden set n = 22 (13 random + 9 targeted) — timing **19/22 (86.4%, CI 66.7–95.3)**, evidence type **15/22 (68.2%)**, themes **10/22 (45.5%)**; labels AI-drafted + author-confirmed by single labeler; 3 corrected cards **G18–G20**; 22/22 benchmark is a dev-set upper bound.
  - **Right — findings (KF1–KF8 compressed to 4–5 lines):** recording ≠ settling; "not paid yet" is often timing/liquidity, not unwillingness; the social cost of asking is the binding constraint (and nudges are banned); small frequent meals are the awkward core, trips settle at the endpoint; trust needs an audit trail; public data is complaint-skewed.
  - **Limits line:** 15/22 gold timing labels `unclear`; no prevalence or rate claims from public data.
- **Links:** AI Evidence Log <https://pranjalijvpatil154-source.github.io/splitwise-ai-discovery-engine/> (live); Discovery Engine <https://splitwise-discovery-engine.onrender.com/> (live 2026-12-28; deterministic analyzer only on the hosted service — no LLM key there).
- **Source:** `PART_1_ENGINE_SLIDE.md`; full detail in `RESEARCH_FINDINGS_INITIAL.md`; live checks in `ENGINE_LIVE_VERIFICATION.md`.
- **Status:** copy drafted; engine live link verified; final layout must stay legible (split into speaker notes if needed, but the brief wants the explanation *on* the slide).

## Slide 4 — User research

- **Message title (draft):** "In our survey of 17, no clear date, delayed action and an awkward ask stand out — yet much remains unproven"
- **On the slide:** method (survey n = 17 + **2 interviews of 5–6 planned** — no more people available; brief asks for survey *and/or* 5–6 interviews; recruitment convenience; segment mix); top findings anchored to G1–G6 with anonymised quotes (≤25 words, consented — only P1's direct quote qualifies; P2 has no verbatim quote); what the survey supports vs what stays a hypothesis; baseline self-reported 7-day settlement; limits (non-probability, self-report, small n; 2 screener fails cannot be removed; interviews weak/leading in places, no late payer, no card probe). Survey updated from 13 → 17 responses on 2026-12-29; direction of every finding unchanged.
- **Survey (done, n = 17, convenience, self-reported):** online survey, 10 questions, 17 responses, **15/17 pass screener** (2 "No" cannot be removed); mix — Trip 7 / Flat rent or bill 4 / Food or outing 4 / Family 1 / Other 1 (unclear text); group size 3+ in 14/17 (82.4%); role: paid first 4, both 10, owed money 2 (n = 16); per-person share ₹2,000+ in 10/17 (58.8%). **Top findings:** self-reported 7-day full settlement 11/17 (64.7%) vs 6/17 (35.3%) not; no clear agreed payment date 11/17 (64.7%) ("later" 4, nothing said 7), clear date 6/17 (35.3%); did not pay or ask the same day 12/17 (70.6%); 10/17 tracked in a payment app (Google Pay 8, PhonePe 2) vs 5/17 Splitwise (1 NEFT, 1 none). **Open text (12 replies, 5 skipped):** 8 usable — 2 on follow-up burden/awkwardness of asking a friend, 1 wants reminders (brief bans them), 1 fund crunch, 1 forgetting, **2 say an app made it quick** (Google Pay split; Splitwise), 1 says personal commitment made repayment quick; 2 blank, 2 unclear. **Validated/challenged:** survey alone validates no root-cause claim; partially supports "clearing point unstated" (G3) and "knowing ≠ acting" (G4) descriptively; app-made-quick is a positive anecdote only; ambiguity, trust, settlement mode, closure recording, concept probe and late-payer view were **not asked**. **Limits:** convenience, aggregates only (no crosstabs), **2 screener fails cannot be removed (screener-pass range 9–11/15 = 60.0–73.3% within 7 days)**, self-report, proxy timing question (not anchored at added).
- **Interviews (done, 2 unique — P1, P2; of 5–6 planned — evidence closed 2026-12-29):** one transcript arrived twice (duplicate); **P1 (direct):** has paid via UPI/cash outside the app and checks Google Pay transaction history + date to confirm — "I know I have done it. I would check the Google Pay transaction history and the date."; P1 also wants "making payments easier" (out of scope). **P2 (weak — interviewer paraphrase, no verbatim):** mostly doesn't ping because asking is awkward; "I'll add it in Splitwise next time and it will settle up"; suggested rewards/ranking/"civil score" (against the brief — excluded). Reactions to reminders were mixed but the questions were leading → not usable. **Not covered:** ambiguity, clearing norm, trust, late-payer view, card idea (never shown). **Limits to state:** leading questions in places; no timeline/role/group-type data; 2 of 5–6 planned.
- **Source:** [`PRIMARY_RESEARCH_RESULTS.md`](PRIMARY_RESEARCH_RESULTS.md); [`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md); [`PRIMARY_RESEARCH_PLAN.md`](PRIMARY_RESEARCH_PLAN.md).

## Slide 5 — Chosen target segment

- **Message title:** "We target the recurring payer in friends-meal and flatmate groups — and the card must also work for the people who pay late"
- **On the slide:** primary role; primary groups (friends/meals/outings, flatmates/hostel); secondary (trips); must-also-work-for: late payer/quiet member; excluded: couples, chronic free-riders; context: India, urban/Hinglish, evidence skewed → recruit beyond; age/income: unknown (not invented); why this segment (H7, KF3, KF4, §4.8) + the validation status from primary research: **survey (n = 17) partial** — payer/tracker role dominant (paid first or both 14/16; 2 owed money), group types Trip 7 / Flat rent or bill 4 / Food or outing 4 / Family 1 / Other 1, both fast (11/17) and slow (6/17) settlers present; **late-payer view barely covered** (2/16) and no late payer among the 2 interviews → include a late payer in the 3-user test if possible.
- **Source:** Part 4 §2.

## Slide 6 — Root cause and problem definition

- **Message title:** "Expenses stay open because the record is ambiguous and the clearing point is unstated — so only an awkward personal ask closes it"
- **On the slide:** problem statement in one sentence; root cause in three failures (ambiguous obligation G1–G2 — public-evidence hypothesis; no shared trigger G3 — survey partial: 11/17 no clear date; the ask is the only closing mechanism and it is costly G4 — 2 survey comments + 1 weak interview); what it is *not* (not unwillingness — KF2); existing workarounds (pen+bill, spreadsheets, proof attachments, netting, chases, avoidance/write-off, checking Google Pay history, adjust next time); why it creates user value and business value; the evolution chain `Business Metric → Product Outcomes → AI Discovery → Primary Research → Problem Definition`; **what primary research supports vs what stays a hypothesis**: no root-cause claim validated; 1 emerging closure-gap account (P1); ambiguity, trust, clearing norm, concept and late-payer view untested.
- **Source:** `PROBLEM_DEFINITION.md` §§5–10 (final with evidence labels).

## Slide 7 — Solution rationale

- **Message title:** "A clarity card at the moment of adding turns a messy note into a clear, fair, time-bound obligation — without reminders, rewards or payments"
- **On the slide:** the opportunity hypothesis (Part 2 §6.1); journey placement (G1–G3 + clarity half of G4 and G6); what the card does: plain restatement · who owes what (exact paise) · open questions with options + free text · provisional assumptions · **clear-by date from the group's own norm** · neutral copyable summary; why non-AI alternatives miss it (messy Hinglish notes, subgroups, personal items, part-payments; LLM structures, deterministic ledger computes, uncertainty shown); what is deliberately excluded (reminders, nudges, messages, payments, incentives, couples' debt framing, free-riders); why it earns its place at the recording moment.
- **Source:** Part 4 §4; Part 2 §3, §6; `mvp/README.md`.

## Slide 8 — MVP and user testing

- **Message title:** "ClearBy: live LLM + deterministic ledger, tested with _[N]_ users — _[what worked]_ and _[what failed]_"
- **On the slide:**
  - **What it is:** live at <https://clearby-mvp.onrender.com/>; Google Gemini `gemini-3.5-flash-lite`, prompt `clearby-1.1` (SHA-256 `2eb626fd…ef81`), temperature 0, JSON schema, one repair attempt, then `unverified` with **no balances**; deterministic integer-paise ledger (shares sum, balances net to zero); PII screened first; stateless; no external requests; 131 ClearBy tests.
  - **AI-native design (one line each):** system prompt · nonce-tagged context blocks · structured output + strict validation (verbatim quote grounding) · messy input handling · repair attempt.
  - **Live verification (2026-12-26):** simple note + 4 built-in samples expected balances; typed answer flow; PII 422; **1 observed misread ("all except D" → A,B,C) fixed by prompt 1.1, 3/3 re-runs correct**; 1 transient HTTP 502 in 16 rapid calls (retry succeeded); live output varies.
  - **3-user test (Part 6):** **[PENDING — test not yet run; script + record sheet ready in `MVP_USER_TEST_SCRIPT.md`]** — **[PENDING — N, who, group type, fast/slow mix]** — completion without help; balance correctness vs answer key (which line wrong); ambiguities flagged / missed; clear-by fit; clarity pre/post; comfort; time; mode used; every failure listed; what we'd change next iteration.
- **Links:** ClearBy live URL; `MVP_LIVE_VERIFICATION.md` and `MVP_USER_TEST_SCRIPT.md` via repo.
- **Source:** `mvp/README.md`; `MVP_LIVE_VERIFICATION.md`; test results doc **[to create]**.

## Slide 9 — Success metrics

- **Message title:** "Success is the 7-day settlement rate; five leading indicators and guardrails protect the group while we watch it"
- **On the slide:**
  - Business metric (definition + direction; provisional baseline from survey n = 17: **11/17, 64.7%** self-reported within 7 days; 6/17 not; proxy, convenience sample, descriptive only; label it as such).
  - Leading indicators: LI-1 record clarity · LI-2 first-time acceptance/trust · LI-3 clearing-point coverage ≤7 days · LI-4 cleared by expected point · LI-5 ask rate & comfort · LI-6 closure recording (LI-7 baseline via survey).
  - Guardrails: no added pressure (comfort pre/post) · no reminders/money/incentives by design · no over-trust in a draft · no privacy exposure · no silent wrong balances · no metric gaming/misreading (write-offs, exclusions, monthly norms) · no new disagreements.
  - Structured-output correctness: Q-1 balance correctness vs answer key · Q-2 extraction accuracy · Q-3 ambiguity precision/recall · Q-4 verbatim grounding · Q-5 arithmetic integrity · Q-6 refusal (no balances on unverified) · Q-7 reliability/cost · Q-8 PII guard.
  - Path to a real pilot: group-level randomisation, primary = % expenses settled ≤7 days (cohort by added date), guardrail stop rules; 3-user test shows usability only.
- **Source:** `SUCCESS_METRICS.md` §§1–8.

## Slide 10 — Risks and limitations

- **Message title:** "The biggest risks are a plausible-but-wrong split, over-trust, and over-claiming from a 3-user test — here is what we do about each"
- **On the slide:**
  - Top risks + mitigations: R1 LLM misread (observed; prompt 1.1; residual: semantic splits pass arithmetic checks) · R2 over-trust (draft vs confirmed; questions; planted-ambiguity test) · R3 perceived pressure (neutral copy; group's own norm; no channels) · R4 privacy (PII screen first; stateless) · R8 evidence overreach (labels; disclosures; survey n = 17 not generalised) · R10 root cause could be wrong (survey partial + 2 weak interviews; 3-user test as next chance to challenge it) · R6 provider/ops (502 once; retry; health).
  - Limitations: public evidence complaint-skewed (49.4% 1★ Splitwise reviews); golden set single labeler, AI-drafted+author-confirmed, n = 22, 15/22 `unclear`; live LLM varies, 1 misread before prompt 1.1; 3-user convenience test (no causal lift, no settlement-rate claim); survey n = 17 convenience, self-report, aggregates only, 2 screener fails cannot be removed, timing proxy (not anchored at added); 2 interviews of 5–6 planned (leading in places, no late payer, card idea not shown); monthly-norm groups are not failures; no revenue/retention data; hosted engine runs the deterministic analyzer only (optional LLM refinement off on that service).
  - **Artefact links (public, clickable):** AI Evidence Log <https://pranjalijvpatil154-source.github.io/splitwise-ai-discovery-engine/> · Discovery Engine <https://splitwise-discovery-engine.onrender.com/> · ClearBy <https://clearby-mvp.onrender.com/> · repo <https://github.com/pranjalijvpatil154-source/splitwise-ai-discovery-engine> · survey evidence in repo [`docs/PRIMARY_RESEARCH_RESULTS.md`](https://github.com/pranjalijvpatil154-source/splitwise-ai-discovery-engine/blob/main/docs/PRIMARY_RESEARCH_RESULTS.md) (public; raw survey form/response sheet not supplied — aggregates only)
- **Source:** `RISKS_AND_MITIGATIONS.md`; `SUCCESS_METRICS.md` §8 claims checklist.

---

## Non-negotiables carried into every slide (from `SUCCESS_METRICS.md` §8)

- No "most Indian users…" or prevalence/rate from public data.
- No "independent human labels" / "hand-labelled by two annotators" — say AI-drafted + author-confirmed, single labeler.
- No "22/22 accuracy" — that is a development-set upper bound; use golden-set numbers (19/22 timing, 15/22 evidence type, 10/22 themes).
- No "users settle faster with ClearBy" — 3-user test is usability; no causal claim.
- No "the model no longer makes split errors" — say one misread was found, prompt 1.1 fixed that case, 3/3 re-runs correct.
- Never equate delay with unwillingness; never confuse recording with payment.
- Every number, quote and claim on a slide maps to the corpus / Evidence Log / live-verification log; every evidence quote carries its RE/RS ID in a footnote or the Evidence Log.

## Pre-submission QA checklist (after the deck is built)

| Check | Status |
|---|---|
| ≤10 slides; every slide title is a message sentence | ⬜ |
| Min font 14 pt verified in export (check smallest footer, sources, links) | ⬜ |
| Readable contrast; colour-blind-safe; meaning never by colour alone | ⬜ |
| File <40 MB and named `NL_Splitwise` | ⬜ |
| No Fellow name anywhere (text, metadata, author field) | ⬜ |
| All hyperlinks public and tested logged-out: Evidence Log, ClearBy, Discovery Engine, repo, survey | ⬜ |
| Placeholders all replaced with real results (survey, interviews, 3-user test) — survey + interviews done; 3-user test still pending | 🟨 |
| Every number/quote checked against source documents | ⬜ |
| PDF metadata / author field cleaned | ⬜ |
| Submitted before 10 Jan 2027, 3:59 PM IST | ⬜ |

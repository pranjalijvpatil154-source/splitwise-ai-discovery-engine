# 10-slide PDF deck `NL_Splitwise` — outline (draft 0)

**Status:** outline only, 2026-12-26. No slide is built yet. Slides marked **[PENDING]** cannot be finalised until the primary research, the 3-user test and the engine public link are done. Nothing in this outline may be presented as a result before it exists.
**Brief rules for the deck:** ≤10 slides (title slide counts); every slide title states the key message; ≤40 MB; file named `NL_Splitwise` (e.g. `NL_Splitwise.pdf`); minimum font 14 pt for PPT/Google Slides; readable background; colour-blind-safe colours; supporting artefacts hyperlinked and publicly accessible; **the Fellow's name must NOT appear anywhere in the deck**; deadline **10 Jan 2027, 3:59 PM IST**.
**Sources:** [`BUSINESS_METRIC_DECOMPOSITION.md`](BUSINESS_METRIC_DECOMPOSITION.md) → slide 2; [`PART_1_ENGINE_SLIDE.md`](PART_1_ENGINE_SLIDE.md) → slide 3; [`PRIMARY_RESEARCH_PLAN.md`](PRIMARY_RESEARCH_PLAN.md) → slide 4; [`PROBLEM_DEFINITION.md`](PROBLEM_DEFINITION.md) → slides 5–7; [`mvp/README.md`](../mvp/README.md) + [`MVP_LIVE_VERIFICATION.md`](MVP_LIVE_VERIFICATION.md) → slide 8; [`SUCCESS_METRICS.md`](SUCCESS_METRICS.md) → slide 9; [`RISKS_AND_MITIGATIONS.md`](RISKS_AND_MITIGATIONS.md) → slide 10.

---

## Slide map vs the brief's required content

| Brief requirement | Slide |
|---|---|
| Title slide (counts in the 10) | 1 |
| Business metric decomposition | 2 |
| Discovery engine findings **+ 1-slide explanation of how the engine works** | 3 |
| User research (survey + 5–6 interviews; validated/challenged) | 4 |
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
  - Key lines: "slowest participant decides the expense"; "monthly/salary cycles are functional, not unwillingness"; "no baseline from public data — first baseline from survey".
- **Visual:** horizontal gate diagram; colour-blind-safe palette with text labels and shapes.
- **Source:** Part 2 §§1–3, 5.
- **Status:** ready (baseline value **[PENDING]** from survey).

## Slide 3 — Discovery Engine: how it works + findings

- **Message title:** "The Discovery Engine turns 2,229 public signals into traceable findings — and shows its own error rate"
- **On the slide (two columns, dense but ≥14 pt):**
  - **Left — how it works (the required 1-slide explanation):** 7-mode strip `Ingest → Classify → Patterns → Opportunities → Validate → Quality eval → Report`; deterministic cue-based labels with verbatim quotes, `unclear` when evidence is weak; optional LLM only as an untrusted proposal; public sources only (2,229 items, 73 sources, 9,080 captured: India app reviews, 33 Reddit threads, YouTube comments, 14 articles/blogs); seed corpus 66 items / 28 sources.
  - **Quality:** golden set n = 22 (13 random + 9 targeted) — timing **19/22 (86.4%, CI 66.7–95.3)**, evidence type **15/22 (68.2%)**, themes **10/22 (45.5%)**; labels AI-drafted + author-confirmed by single labeler; 3 corrected cards **G18–G20**; 22/22 benchmark is a dev-set upper bound.
  - **Right — findings (KF1–KF8 compressed to 4–5 lines):** recording ≠ settling; "not paid yet" is often timing/liquidity, not unwillingness; the social cost of asking is the binding constraint (and nudges are banned); small frequent meals are the awkward core, trips settle at the endpoint; trust needs an audit trail; public data is complaint-skewed.
  - **Limits line:** 15/22 gold timing labels `unclear`; no prevalence or rate claims from public data.
- **Links:** AI Evidence Log (live), Discovery Engine link **[PENDING — host]**.
- **Source:** `PART_1_ENGINE_SLIDE.md`; full detail in `RESEARCH_FINDINGS_INITIAL.md`.
- **Status:** copy drafted; engine link pending; final layout must stay legible (split into speaker notes if needed, but the brief wants the explanation *on* the slide).

## Slide 4 — User research

- **Message title (draft):** "Primary research confirmed _[X]_ and challenged _[Y]_" — the actual message comes from the data.
- **On the slide:** method (survey n = …, 5–6 interviews; dates; recruitment convenience; segment mix — fast/slow settlers, group types, roles); top 3 findings anchored to G1–G6 with 2–3 anonymised quotes (≤25 words, consented); what validated vs challenged the engine; baseline self-reported 7-day settlement (LI-7); limits (non-probability, self-report, small n).
- **Placeholders:** **[PENDING — survey review]**, **[PENDING — interviews 5–6]**, **[PENDING — analysis]**.
- **Source:** `PRIMARY_RESEARCH_PLAN.md`; results doc to be created.

## Slide 5 — Chosen target segment

- **Message title:** "We target the recurring payer in friends-meal and flatmate groups — and the card must also work for the people who pay late"
- **On the slide:** primary role; primary groups (friends/meals/outings, flatmates/hostel); secondary (trips); must-also-work-for: late payer/quiet member; excluded: couples, chronic free-riders; context: India, urban/Hinglish, evidence skewed → recruit beyond; age/income: unknown (not invented); why this segment (H7, KF3, KF4, §4.8) + the validation status from primary research **[PENDING]**.
- **Source:** Part 4 §2; revise after slide 4 data.

## Slide 6 — Root cause and problem definition

- **Message title:** "Expenses stay open because the record is ambiguous and the clearing point is unstated — so only an awkward personal ask closes it"
- **On the slide:** problem statement in one sentence; root cause in three failures (ambiguous obligation G1–G2; no shared trigger G3; the ask is the only closing mechanism and it is costly G4); what it is *not* (not unwillingness — KF2); existing workarounds (pen+bill, spreadsheets, proof attachments, netting, chases, avoidance/write-off); why it creates user value and business value; the evolution chain `Business Metric → Product Outcomes → AI Discovery → Primary Research → Problem Definition`; which claims primary research validated/challenged **[PENDING]**.
- **Source:** `PROBLEM_DEFINITION.md` §§5–10 (draft; final after primary research).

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
  - **3-user test (Part 6):** **[PENDING — N, who, group type, fast/slow mix]** — completion without help; balance correctness vs answer key (which line wrong); ambiguities flagged / missed; clear-by fit; clarity pre/post; comfort; time; mode used; every failure listed; what we'd change next iteration.
- **Links:** ClearBy live URL; `MVP_LIVE_VERIFICATION.md` via repo.
- **Source:** `mvp/README.md`; `MVP_LIVE_VERIFICATION.md`; test results doc **[to create]**.

## Slide 9 — Success metrics

- **Message title:** "Success is the 7-day settlement rate; five leading indicators and guardrails protect the group while we watch it"
- **On the slide:**
  - Business metric (definition + direction; baseline **[PENDING survey]**).
  - Leading indicators: LI-1 record clarity · LI-2 first-time acceptance/trust · LI-3 clearing-point coverage ≤7 days · LI-4 cleared by expected point · LI-5 ask rate & comfort · LI-6 closure recording (LI-7 baseline via survey).
  - Guardrails: no added pressure (comfort pre/post) · no reminders/money/incentives by design · no over-trust in a draft · no privacy exposure · no silent wrong balances · no metric gaming/misreading (write-offs, exclusions, monthly norms) · no new disagreements.
  - Structured-output correctness: Q-1 balance correctness vs answer key · Q-2 extraction accuracy · Q-3 ambiguity precision/recall · Q-4 verbatim grounding · Q-5 arithmetic integrity · Q-6 refusal (no balances on unverified) · Q-7 reliability/cost · Q-8 PII guard.
  - Path to a real pilot: group-level randomisation, primary = % expenses settled ≤7 days (cohort by added date), guardrail stop rules; 3-user test shows usability only.
- **Source:** `SUCCESS_METRICS.md` §§1–8.

## Slide 10 — Risks and limitations

- **Message title:** "The biggest risks are a plausible-but-wrong split, over-trust, and over-claiming from a 3-user test — here is what we do about each"
- **On the slide:**
  - Top risks + mitigations: R1 LLM misread (observed; prompt 1.1; residual: semantic splits pass arithmetic checks) · R2 over-trust (draft vs confirmed; questions; planted-ambiguity test) · R3 perceived pressure (neutral copy; group's own norm; no channels) · R4 privacy (PII screen first; stateless) · R5 evidence overreach (labels; disclosures) · R6 root cause could be wrong (validation checklist) · R7 provider/ops (502 once; retry; health).
  - Limitations: public evidence complaint-skewed (49.4% 1★ Splitwise reviews); golden set single labeler, AI-drafted+author-confirmed, n = 22, 15/22 `unclear`; live LLM varies, 1 misread before prompt 1.1; 3-user convenience test (no causal lift, no settlement-rate claim); monthly-norm groups are not failures; no revenue/retention data; engine link **[PENDING]**.
  - **Artefact links (public, clickable):** AI Evidence Log <https://pranjalijvpatil154-source.github.io/splitwise-ai-discovery-engine/> · ClearBy <https://clearby-mvp.onrender.com/> · repo <https://github.com/pranjalijvpatil154-source/splitwise-ai-discovery-engine> · Discovery Engine link **[PENDING]** · survey link / evidence doc **[PENDING]**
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
| Placeholders all replaced with real results (survey, interviews, 3-user test, engine link) | ⬜ |
| Every number/quote checked against source documents | ⬜ |
| PDF metadata / author field cleaned | ⬜ |
| Submitted before 10 Jan 2027, 3:59 PM IST | ⬜ |

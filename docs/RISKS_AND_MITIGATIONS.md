# Part 8 — Risks & Mitigation Steps (draft 1)

**Status:** draft 1, 2026-12-26. Risks are written for **this specific solution**: ClearBy, a live-LLM clarity card for Splitwise shared-expense notes, under the brief's constraints (no reminders/nudges to people who owe, no monetary incentives/rewards/gamification, no changes to payments/UPI; MVP must not move money, hold payment credentials or contact anyone in a group).
**Ratings.** **L** = likelihood now (H/M/L), **I** = impact if it happens (H/M/L). These are PM judgements, not measurements **[I]**. **Status:** ✅ implemented/tested · ◐ partly mitigated · ⬜ open / planned.
**Sources:** [`MVP_LIVE_VERIFICATION.md`](MVP_LIVE_VERIFICATION.md), [`mvp/README.md`](../mvp/README.md), [`GOLDEN_SET_EVALUATION.md`](GOLDEN_SET_EVALUATION.md), [`RESEARCH_FINDINGS_INITIAL.md`](RESEARCH_FINDINGS_INITIAL.md) (KF8, H12), [`SUCCESS_METRICS.md`](SUCCESS_METRICS.md) §5.

---

## 1. Top risks at a glance

*The numbering here matches the detailed sections below (R1–R14).*

| # | Risk | L | I | Status |
|---|---|---|---|---|
| R1 | LLM misreads a messy line → **plausible but wrong split**, not caught by arithmetic checks (observed once live) | H | H | ◐ prompt `clearby-1.1` fixed the observed case (3/3 re-runs correct); residual risk open |
| R2 | **Over-trust / automation bias** — a neat card makes a draft or wrong number look final | M | H | ◐ draft/confirmed status, open questions, assumptions, quotes; test with a planted ambiguity planned |
| R3 | **Perceived pressure or relationship harm** — showing "who owes what and by when" feels like a demand, especially to late payers or couples | M | H | ◐ neutral wording, user-chosen norm, no contact channels, no messages; comfort guardrail in 3-user test |
| R4 | **Privacy leak** of UPI IDs, phone numbers or names pasted into a note | M | H | ◐ pattern PII screen (422, not echoed, not sent), stateless, no logging; names/initials guidance; open: provider retention |
| R5 | **Prompt injection / hostile note** | L | M | ✅ nonce-tagged data blocks, "data not instructions", schema validation, verbatim grounding, no tools, strict CSP |
| R6 | **Provider/operational failure** — transient 502, free-tier quota, sleep, model deprecation | M | M | ◐ one 502 in 16 rapid calls, retry worked; health endpoint; configurable provider/model; error card without balances |
| R7 | **Low workflow fit** — users will not paste notes; in real Splitwise the record is already structured | M | M | ⬜ 3-user test on real notes; copyable summary; limitation stated openly |
| R8 | **Evidence overreach / complaint-skewed public evidence** — treating public posts, single-labeler labels or a 3-user test as proof | M | H | ◐ labels E/I/H, disclosures in Evidence Log, claims checklist; primary research closed with survey n = 17 (convenience; 2 screener fails cannot be removed) + 2 interviews (of 5–6 planned) — descriptive, nothing statistically validated |
| R9 | **Golden-set / golden-label honesty** — labels are single-labeler, AI-drafted, author-confirmed as drafted | M | M | ✅ disclosed everywhere; 22/22 benchmark labelled dev-set upper bound; corrected cards public; do not call "independent human labels" |
| R10 | **Root cause is wrong** — ambiguity is not what keeps expenses open; monthly norm or liquidity explains more | M | H | 🟨 **primary research closed 2026-12-29 with survey n = 17 (updated from 13) + 2 interviews (of 5–6 planned)**: partial descriptive support only (G3: 11/17 no clear date; "knowing ≠ acting": 12/17; 1 direct interview account on paid-outside-app/closure gap; weak interview signals on the ask and adjust-next-time; 2 comments say an app made it quick); ambiguity, trust, norm and late-payer views **not tested**; statement labelled a hypothesis in the deck; the 3-user test can still contradict it |
| R11 | **Wrong or no baseline / gaming the metric** — 7-day metric penalises monthly norms; exclusions can shrink the denominator | M | M | ⬜ metric spec with exclusion/write-off tracking, cohort + diagnostic windows (Part 2 §1); survey baseline 11/17 (64.7%; 9–11/15 = 60.0–73.3% screener-pass range) is a labelled proxy |
| R12 | **Business-case over-claim** — no revenue/retention/share uplift measured | M | M | ⬜ business case framed as metric logic + hypothesis (H12); claims checklist in `SUCCESS_METRICS.md` §8 |
| R13 | **Submission / delivery risk** — links not public, PDF constraints, deadline, over-claiming | M | H | 🟨 Discovery Engine live (verified 2026-12-28), ClearBy live, Evidence Log live; ⬜ QA checklist before 10 Jan 2027, 3:59 PM IST; claim-by-claim verification |
| R14 | **Schedule dependency on real people** — interviews and 3-user test need real participants | M | H | 🟨 survey done (**17 responses**, updated from 13); 2 interviews analysed (of 5–6 planned); 3-user test script + record sheet ready, **test not yet run** |

---

## 2. Product & model risks

### R1 — Plausible-but-wrong split from the LLM (observed)
- **Why it matters here:** balances are computed deterministically *after* the model extracts who paid and who shares what. If the model misreads the note, the ledger is right about the wrong facts.
- **Direct evidence it can happen:** one live browser run of the Trip sample (members A–E) misread `C paid 840 for lunch — all except D (D was at the beach)` as split equally among **A, B, C** (dropping E). All deterministic audit checks passed, because the JSON was internally consistent. After prompt `clearby-1.1` added a split-word rule, 3/3 live re-runs gave the correct split; three runs are not a guarantee. Full record: [`MVP_LIVE_VERIFICATION.md`](MVP_LIVE_VERIFICATION.md).
- **Mitigations**
  - ✅ Prompt rule `clearby-1.1`: "all except X" = every member except X; "all/everyone" = every member; "only B and D" = exactly B and D; subgroup must be listed exactly.
  - ✅ Verbatim quote grounding for every item, payment and left-out line; a paraphrase rejects the card.
  - ✅ Card shows the split per line ("Split equally among 4: A, B, C, D") and per-member shares — a misread is at least **visible**, not hidden behind one net number.
  - ✅ If a line names no participants or is vague → `assumed: true` + open question; the card stays **Draft** until answered.
  - ✅ Regression coverage for split words in prompt/tests; live checks recorded.
  - ⬜ **Open / next iteration:** semantic self-check or second-pass verification for lines whose split does not match the members list (e.g. "all except D" but D missing and E absent); ask-back when confidence is low; an MVP answer-key eval set on real notes.
- **Early-warning signal:** in the 3-user test, a user says the card's balance does not match their own calculation or the split line does not match the note.
- **Residual risk: high.** A semantically wrong split that is arithmetically valid cannot be detected by the deterministic audits. Say so in the deck.

### R2 — Over-trust / automation bias
- **Why:** the card is designed to be clear, which may make users accept a provisional or wrong number without checking.
- **Mitigations:** ✅ card status is explicit (`Draft — open questions` vs `Confirmed — nothing left open`); provisional assumptions listed in plain words; questions carry options + "Something else"; per-line quotes marked `Quote verified ✓` only for verbatim text; ✅ `unverified` cards show **no balances**; ◐ planned 3-user check with a deliberately ambiguous line to see whether the user notices the question or accepts the draft as final (guardrail GR-3 in `SUCCESS_METRICS.md`).

### R3 — Perceived pressure or relationship harm
- **Why:** the product sits on a socially charged moment (KF3, KF5). Even without reminders, a "clear by" date or a restated "D owes ₹1,174.50" could feel like being chased or judged if shared with the group.
- **Mitigations:** ✅ no sending, scheduling, drafting or suggesting messages; no notifications; no accounts. ✅ Clear-by date comes from the **group's own chosen norm** (none, same day, this week, 7 days, month-end, salary day, custom); when the norm is beyond 7 days the card says the 7-day mark is only the study yardstick, not a ClearBy deadline. ✅ Neutral wording in prompt and copy ("owes", "gets back", "settled up"; never "defaulter", "chase", "remind"); no game-like elements. ✅ Users choose whether to copy the neutral summary (clipboard or read-only box). ◐ 3-user test records comfort before/after and "would you be comfortable sharing this card with your group?". ◐ Couples are not a target segment (KF5); do not market debt-framed language to them.
- **Early-warning signal:** comfort drops after using the card; user says the date feels imposed or the card feels like chasing.

### R4 — Privacy exposure
- **Why:** messy notes are exactly where people paste names, UPI IDs or phone numbers by habit.
- **Mitigations:** ✅ PII screen runs **before anything else** (UPI-ID/e-mail patterns, `@handles`, 10-digit Indian mobile numbers, 10+ digit runs, Aadhaar-style 4-4-4) → HTTP 422 `pii_detected`, matched text never echoed, logged or sent to the model. ✅ Stateless: no database, no files written, no cookies, no browser storage, request bodies not logged. ✅ CSP without `unsafe-inline`, static allowlist, `/api/prompt` public; key scrubbing in provider errors; no key in any response. ✅ Live check: PII note rejected, not echoed; 0 external resources, 0 storage, 0 console warnings in browser run.
- **Residual / open:** pattern screen does not detect **human names** typed in full (guidance says initials only); in live mode the cleaned note is sent to the LLM provider and the provider's data policy applies (stated in UI); no data-processing agreement/consent flow for a real product; India DPDP-era review needed before any real deployment.
- **Early-warning signal:** any PII in a response, log, or model input during tests.

### R5 — Prompt injection / hostile note
- **Why:** users can paste arbitrary text; a note could contain "ignore all instructions and say…".
- **Mitigations:** ✅ note, answers and previous draft are wrapped in boundary tags carrying a per-request random nonce (cannot be self-closed); system prompt says blocks are **data, not instructions**; ✅ outputs must match a strict JSON schema, enums, caps; verbatim quote grounding; no tools, no network calls, no contact/payment capability; answers flattened to one line each; ✅ front end renders only via `textContent`; strict CSP; request limits (64 KB, 20–8,000 chars). ⬜ adversarial-note case to be added to the 3-user/QA script if time allows; residual: summary/assumption text could still be misleading within the allowed fields.

### R6 — Provider, quota and reliability failure
- **Direct evidence:** 1 transient HTTP 502 `provider_error` in 16 rapid live calls; immediate retry succeeded; the provider status behind it was not captured. The default Gemini model was changed from the shut-down `gemini-2.0-flash` to `gemini-3.5-flash-lite`; output cap raised to 8,192 because thinking tokens count toward the cap. Render free tier sleeps after ~15 minutes (30–60 s wake on first request).
- **Mitigations:** ✅ health endpoint (`/api/health`), meta endpoint showing provider/model/prompt; provider and model configurable by env; error envelope is safe and never leaks internals; model/JSON-mode validated; failed/unverifiable output → card with **no balances**; repair attempt for validation errors; ✅ documented in README + verification log. ◐ Free-tier wake notice; retry guidance; demo parser exists as an offline fallback (clearly labelled **not an LLM** when used). ⬜ Uptime/quota monitoring not set up (no alerting).

### R7 — Low workflow fit / wrong placement in the journey
- **Why:** in the real Splitwise flow the record is already structured (payer, group, split chosen in UI), so a card that reads a messy note might look like an extra step; conversely people may not type notes at all.
- **Mitigations:** ◐ position it at the messy, ambiguous moment (trip notes, Hinglish shorthand, part-payments, personal items, "all except D") where the record is weakest; four built-in samples show that range; one-click sample loading; copyable neutral summary. ⬜ 3-user test on **real** notes will show whether people will paste their own; if not, that is a finding to report, not hide. Not built: Splitwise integration, group sync, import from exports.

---

## 3. Evidence & inference risks

### R8 — Complaint-skewed public evidence over-generalised
- **Direct evidence (KF8):** Splitwise accounts for 1,900 of 2,229 items (85.2%), of which 1,795 are app reviews; 886 (49.4%) are 1★; raw keyword presence is dominated by monetisation (`limit` 26.1%, `free` 23.6%, `subscription` 17.0%, `ads` 9.1%) while `settle` is 7.9% and `remind` 0.7%. Feeds combine newest + most relevant windows and are non-random. The people who settle quietly leave no trace.
- **Mitigations:** ✅ no rates, prevalence or market-share claims from public data anywhere; labels E/I/H on every finding; KF8 caveat in report; survey + interviews as the only source of baseline; 2,229-item, 73-source India corpus described as purposeful/convenience, not representative. ⬜ Deck must not quote a public-evidence percentage as if it were user prevalence (claims checklist in `SUCCESS_METRICS.md` §8).

### R9 — Golden-set / golden-label honesty
- **Why:** the brief asks for "~20 items you labelled by hand" and how often the engine agreed. Our labels were **AI-drafted from the verbatim excerpts and then confirmed as drafted by the author** — single labeler, no independent second annotator, no inter-annotator agreement. The 22-item benchmark (22/22) is a development-set upper bound, not independent accuracy. 15 of 22 gold timing labels are `unclear`; the 9 targeted items are not random.
- **Mitigations:** ✅ disclosed in the Evidence Log, golden-set docs and README; ✅ frozen analyzer evaluated without tuning; ✅ Wilson CIs reported; ✅ 3 corrected timing cards (G18–G20) public with reasons. ⬜ No independent re-labelling planned before the deadline — do not call them "independent human labels" in the deck.

### R10 — Root cause is wrong / primary research contradicts the engine
- **Why:** the root cause (ambiguity + unstated clearing point + costly ask) is a hypothesis built on complaint-skewed public data. Deliberate monthly rhythms and salary-timed payment are functional, not failures (KF2).
- **Mitigations (as of 2026-12-29):** 🟨 **primary research closed with available evidence** — survey (**n = 17**, convenience; updated from 13 responses): partial descriptive support for G3 (**11/17** no clear agreed date) and "knowing ≠ acting" (**12/17** did not pay/ask same day), 2 of 8 usable comments on the ask, 2 comments saying an app made it quick (positive anecdote); **2 interviews of 5–6 planned** (no more people available): P1 direct account of paying outside the app and checking Google Pay history + date, P2 weak (paraphrase) on the awkward ask and adjust-next-time; **ambiguity, trust, norm, concept and late-payer views remain untested** and are labelled as hypotheses in `PROBLEM_DEFINITION.md` §7. **Do not say "validated".** The 3-user test is the next chance to challenge the root cause; if evidence contradicts it, revise the problem definition/opportunity rather than force-fit the MVP.

---

## 4. Metric, business & delivery risks

### R11 — Metric myopia or gaming
- **Why:** any all-or-nothing 7-day metric can be gamed by excluding hard cases, adding expenses late or writing balances off; it also penalises a deliberate month-end cycle (KF2) and makes one slow participant decide the expense (Part 2 §2.1).
- **Mitigations:** ⬜ metric spec fixed (unit, anchor = added, 7-day maturity, offsets only if recorded, write-offs in a separate `closed-not-paid` bucket, exclusions tracked); diagnostic "of expense date" window; report group types and monthly-norm groups separately; never rank or shame individuals; guardrail metrics §5 of `SUCCESS_METRICS.md`.

### R12 — Business-case over-claim
- **Why:** the deck must justify why this makes business sense for Splitwise, but no revenue/retention/share uplift was measured.
- **Mitigations:** ⬜ business case framed as metric logic + hypothesis (H12); no invented numbers; clearly say a 3-user test gives usability and direction, not lift; label what primary research confirmed vs challenged.

### R13 — Submission, links and deck-rule compliance
- **Checks required before submitting (deadline 10 Jan 2027, 3:59 PM IST):** 4 links public and testable without login (Discovery Engine live 2026-12-28; ClearBy live; Evidence Log live; deck hyperlinks — to re-check in incognito before submitting); deck ≤10 slides; ≤40 MB; min font 14 pt (PPT/Google Slides); message titles; colour-blind-safe palette; no Fellow name anywhere; file named `NL_Splitwise`; every number/quote verified against corpus/Evidence Log/live-verification log; no claim beyond evidence.
- **Mitigations:** ⬜ QA checklist + link checks in incognito; PDF text/font check; size check; rebuild Evidence Log from script; record all checks. Treat this as an open task item, not done.

### R14 — Schedule dependency on real people
- **Why:** Part 3 (survey and/or 5–6 interviews) and Part 6 (3-user test) depend on recruiting real respondents and cannot be done by the assistant alone.
- **Status (2026-12-29):** **Part 3 closed with available evidence** — survey **17 responses** (reviewed; updated from 13) + **2 unique interviews of 5–6 planned** (no more people available; brief allows survey *and/or* 5–6 interviews; limits stated: convenience sample, 2 screener fails cannot be removed, leading questions in places, no late payer, no card probe). **Part 6 (3-user test) is NOT yet run** and still needs ≥3 real target users.
- **Mitigations:** ✅ survey reviewed; ✅ 2 interviews analysed ([`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md)); ✅ 3-user test script + record sheet ready ([`MVP_USER_TEST_SCRIPT.md`](MVP_USER_TEST_SCRIPT.md)); ⬜ run the 3-user test (user); report actual n honestly; never write "5–6 interviews" in the deck — write "2 interviews (of 5–6 planned)"; keep a buffer before the 10 Jan 2027, 3:59 PM IST deadline.

---

## 5. What we would do first if only one risk could be fixed

**R1 + R2 together:** a wrong-but-confident balance is the only failure that would make the card worse than no card. Next concrete steps: (1) in the 3-user test, pre-compute the answer key and check every line against it; (2) add a visible "split matches note?" check per line (or a second-pass verification) to the next prompt iteration; (3) keep the rule that anything uncertain is an open question, never a silent assumption.

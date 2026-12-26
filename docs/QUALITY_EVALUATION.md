# Quality Evaluation (Mode 6)

This document reports how the engine's automatic classification is evaluated, what the current numbers mean and — importantly — what they do **not** mean.

## 1. What is evaluated

The engine produces three kinds of per-item labels that can be checked against human judgement:

1. **Settlement timing** — one of `fast`, `within_7`, `after_7`, `periodic`, `unclear`.
2. **Evidence type** — one of `first_hand_experience`, `commenter_experience`, `advice`, `opinion`, `product_documentation`, `secondary_research`, `unknown` (benchmark items use the first four).
3. **Behavioural themes** — a multi-label set drawn from the nine themes, possibly empty.

### Bundled benchmark (`data/benchmark.json`)

- **22 real public texts** held out from the seed corpus: 10 Hacker News comments and 12 App Store reviews (Splitwise US 5, UK 3, India 2; Tricount US 2). None of these texts appear in `data/seed_corpus.json`.
- Each item has human labels for timing, evidence type and themes, plus a written rationale for each label, a difficulty tag and notes.
- Composition: **10 clear, 5 ambiguous, 7 adversarial**.
- Timing labels: `unclear` 9, `periodic` 5, `after_7` 4, `fast` 2, `within_7` 2.
- Evidence-type labels: `first_hand_experience` 16, `opinion` 4, `advice` 1, `commenter_experience` 1.
- **Labeler: one person (the study author).** There is no second annotator and no adjudication. The labels are a single-labeler reference, not a gold standard.

| ID | Difficulty | Platform | Timing | Evidence type | Themes | Text (start) |
|---|---|---|---|---|---|---|
| B01 | clear | Hacker News | fast | first_hand_experience | — | I get people to send me Square Cash right then and there. |
| B02 | clear | Hacker News | fast | first_hand_experience | — | I eat in large groups often and we only split evenly on occasion. It almost always never happens. … |
| B03 | clear | App Store · Splitwise (US) | within_7 | first_hand_experience | product_friction | Was trying to use it for rent and realized that you cannot withdraw more than a certain amount to your bank… |
| B04 | ambiguous | App Store · Splitwise (UK) | within_7 | first_hand_experience | product_friction | A friend transferred money to my account- I don't have bank linked, but info on the site says… |
| B05 | clear | App Store · Splitwise (US) | after_7 | first_hand_experience | product_friction, trust_and_accountability | It took me over 4 weeks to withdraw $2000 from Splitwise because they cap your weekly withdrawal limit. … |
| B06 | clear | App Store · Splitwise (US) | after_7 | first_hand_experience | product_friction, trust_and_accountability | I used to love splitwise, but they seem to have put a limit on how much of your money you can transfer… |
| B07 | clear | Hacker News | after_7 | first_hand_experience | cash_flow_constraints | Probably variable. I've said a few times that I can't afford to go out, and had friends offer to pay… |
| B08 | ambiguous | Hacker News | after_7 | first_hand_experience | product_friction | I used to be a big fan venmo as a cash/check replacement, until a friend needed some emergency cash. … |
| B09 | ambiguous | App Store · Splitwise (UK) | periodic | first_hand_experience | forgetfulness | Splitwise makes tracking bills with my housemate straight forward. The monthly reminder to settle up… |
| B10 | ambiguous | App Store · Tricount (US) | periodic | first_hand_experience | convenience_and_fewer_transfers | Went on a vacation with friends and instead of constantly venmoing we were able to just throw expenses in… |
| B11 | clear | Hacker News | periodic | first_hand_experience | convenience_and_fewer_transfers, product_friction | Does anyone have a suggestion for a finance/budgeting app that's easy to use for splitting costs? … |
| B12 | clear | Hacker News | periodic | first_hand_experience | group_expectations, convenience_and_fewer_transfers | A few friends and I had dinner together every Wednesday at Tied House. I made a website to split the bill… |
| B13 | ambiguous | Hacker News | periodic | advice | convenience_and_fewer_transfers, group_expectations | Splitwise would work, but another way would be to tag everything that needs to be split, and then to compare… |
| B14 | adversarial | App Store · Splitwise (US) | unclear | first_hand_experience | product_friction | I made a payment outside of Splitwise. Splitwise sent me my monthly balance and at the bottom of the email… |
| B15 | adversarial | App Store · Splitwise (UK) | unclear | first_hand_experience | product_friction | I first used Splitwise years ago and mainly for mates holidays. It was great for splitting and working stuff… |
| B16 | adversarial | App Store · Splitwise (US) | unclear | opinion | product_friction | good for figuring out who owes who what in the end but don't pay the person through the app, will take at least 5 days up to weeks to withdraw the funds. |
| B17 | adversarial | App Store · Splitwise (India) | unclear | opinion | product_friction | 4 settlements a day is rubbish, if you don't want to make your app paid - at least don't call yourself Free… |
| B18 | clear | App Store · Splitwise (India) | unclear | opinion | product_friction | Good app to maintain your monthly expenses and group among friends. Few features I feel could be added… |
| B19 | adversarial | Hacker News | unclear | commenter_experience | social_discomfort | Yeah, really. For one, no one in the house carries cash, and no one wants to - that was even more true in college… |
| B20 | adversarial | Hacker News | unclear | first_hand_experience | trust_and_accountability | I live in a transplant city dominated by young professionals. Multiple roommates (paying for utilities, groceries…) |
| B21 | clear | App Store · Tricount (US) | unclear | first_hand_experience | incorrect_expense_records | I loved everything about this app until I realized that it was NOT calculating the final figure correctly. … |
| B22 | adversarial | Hacker News | unclear | opinion | cash_flow_constraints | What's the problem that this is solving? Paying friends with credit cards isn't the way to go. Cash, if you… |

Full texts, verbatim source URLs and rationales are in `data/benchmark.json` and in [`SOURCES.md`](SOURCES.md). (Texts above are shortened for readability only.)

### Labeling conventions

- Timing labels describe what the text **states**, never an assumed cause or unwillingness to pay.
- Payout, refund and withdrawal delays are classified by the stated delay itself, without claiming a debtor was late.
- A duration range that crosses seven days stays `unclear`; the nearer end is never chosen (B16, B22).
- Durations attached to entry limits, reminder cadence, posting schedules or feature requests are decoys and stay `unclear` (B14, B15, B17, B18, B19, B20).
- Themes are multi-label and may be empty when no problem is stated.
- App-store reviews that report the reviewer's own use are `first_hand_experience`; feature requests, warnings and general complaints without a personal experience event are `opinion`. Forum advice with no personal event is `advice` (B13).
- **Revision note:** B16 was first drafted as `advice` and corrected to `opinion` so the app-store convention is applied consistently. This was a label correction made during development; it is disclosed rather than hidden.

## 2. How examples are scored

For each example the engine analyzes the text with the same public-entry context as its source channel (`source_type=app_store_review` for reviews, `forum_thread` for forum comments). The per-example outcome is assigned in this strict order:

| Outcome | Rule |
|---|---|
| `error` | Analysis raised an exception or returned no usable result. |
| `disagreement` | Timing label differs from the human label. |
| `partial` | Timing agrees, but evidence type and/or the theme set differs (including missed or false-positive themes). |
| `agreement` | Timing, evidence type **and** theme set are all exactly equal. |

Errors outrank disagreements, which outrank partials; an example has exactly one outcome.

Reported metrics:

- **Timing accuracy**, **evidence-type accuracy**, **exact theme-set accuracy**, and **all-three-fields exact** (count, n, %). Each single-field accuracy includes a **Wilson 95% interval**; with 22 examples and 22/22 that interval is 85.1%–100.0%, which is wide and does not remove sampling bias.
- **Outcome counts and shares**: agreement / partial / disagreement / error.
- **Theme overlap** (Jaccard buckets: exact, partial, disjoint, none) and **timing macro miss** (number of timing categories with at least one wrong example).
- **`wrong_but_quote_is_in_text`**: timing disagreements whose `timing_evidence` span still appears verbatim in the excerpt — i.e. a real span that is not a settlement duration or was misread.
- **Per-example records**: gold labels + rationales, engine labels + evidence/basis, issues, false-positive and missed themes.
- **Corrected examples**: up to five mismatch/error cards, ordered error → disagreement → partial, each with the text, source, gold labels and rationales, engine output, what went wrong and a suggested instruction.
- **Instruction improvements**: see Section 5.

A single example's fields are scored independently, so partial credit is visible: a run can show 100% timing accuracy with lower all-three agreement if themes or evidence type differ.

## 3. Current bundled result (evaluation id 1, deterministic analyzer)

Saved in the shipped database at 2026-12-24T06:13:06+00:00; the same result is what report Section 8 displays.

| Metric | Result |
|---|---|
| Examples | 22 |
| Timing accuracy | **22 / 22 (100.0%)**, Wilson 95% CI 85.1%–100.0% |
| Evidence-type accuracy | **22 / 22 (100.0%)**, Wilson 95% CI 85.1%–100.0% |
| Exact theme-set accuracy | **22 / 22 (100.0%)**, Wilson 95% CI 85.1%–100.0% |
| All three fields exact | **22 / 22 (100.0%)** |
| Outcomes | **22 agreement / 0 partial / 0 disagreement / 0 errors** |
| Theme overlap | 22 exact, 0 partial, 0 disjoint, 0 none |
| Timing macro miss | 0 |
| `wrong_but_quote_is_in_text` | 0 |
| Corrected examples outstanding | 0 |
| LLM used | No — deterministic analyzer only (`llm_predicted_items: 0`) |

### Disclosure — read this before quoting 22/22

> **The 22/22 result is a development-set, upper-bound result, not a clean test score.**
>
> - **The benchmark was inspected during analyzer rule development.** Rules, cues and guards were revised while looking at these 22 examples. The items are no longer unseen, so the current agreement measures how well the rules fit an inspected development set.
> - **Single labeler, no adjudication.** All gold labels come from one person. There is no inter-annotator agreement statistic and no independent review of debatable labels.
> - **Small convenience sample.** 22 items, concentrated on Hacker News and a few App Store feeds, with 9 of 22 timing labels `unclear` and no `product_documentation` or `secondary_research` items. The Wilson interval alone is 85.1%–100.0%, before accounting for the non-random sample.
> - **No corrected examples are outstanding only because every inspected item now agrees.** The adversarial items (B14, B15, B16, B18, B22) should be read as a regression set, not as evidence of generalisation.
> - **Fresh, unseen, multi-annotator evaluation is required** before any external claim (see Section 8). Any external statement must pair the number with this disclosure.

## 4. Pre/post development log

The pre-fix numbers were recorded before error review, under the original benchmark labels; the post-fix numbers are the current deterministic rules under the corrected labels (B16 changed `advice` → `opinion`). They are reproduced in report Section 8.

| Stage | Timing | Evidence type | Themes (exact set) | Outcomes |
|---|---|---|---|---|
| Initial deterministic rules (before error review; original benchmark labels) | 16/22 (72.7%) | 18/22 (81.8%) | 7/22 (31.8%) | 5 agreement / 11 partial / 6 disagreement / 0 errors |
| Revised deterministic rules (current; corrected labels, B16 changed advice → opinion) | 22/22 (100.0%) | 22/22 (100.0%) | 22/22 (100.0%) | 22 agreement / 0 partial / 0 disagreement / 0 errors |

How to read the log honestly:

- Under the original labels the evidence-type figure was **18/22**; the corrected-label rule gives 22/22 because B16's label was also corrected to match the app-store convention. One of the six historical evidence-type misses was therefore a label convention issue, not an analyzer fix.
- The improvement from 5 to 22 agreements reflects rule changes made **with the benchmark visible** (duration phrasing, payout-delay handling, decoy guards, periodic rules, theme precision, evidence-type channel conventions). It is a development log, not an estimate of out-of-sample gain.
- No errors occurred in either run.

## 5. Instruction improvements

Ten durable rules summarise what the error review changed. They are stored in `engine/evaluation.py` (`INSTRUCTION_LIBRARY`), returned by every evaluation payload, and reported in Section 8. The benchmark-example lists are fixed references to the items that motivated each rule.

| ID | Rule | Why it exists | Motivating examples |
|---|---|---|---|
| II-01 | Only assign settlement timing when the duration refers to money moving between people or out of the product. Entry limits, recording time, reminder/email cadence, subscription allowances, splitting frequency and feature-request cadences ("recurring rent every month") are decoys and must stay unclear. | Adversarial reviews and comments often put a duration next to words like "settlements", "monthly" or "a week" that describe something other than settlement. | B14, B15, B17, B18, B19, B20 |
| II-02 | If a duration range crosses the seven-day boundary, or an open-ended lower bound is seven days or less, label timing unclear. Never pick the nearer end of a range. | "at least 5 days up to weeks" and "wait for a week or x weeks" cannot be placed on one side of seven days. | B16, B22 |
| II-03 | Classify payout, withdrawal, refund and frozen-account delays by the stated delay itself, and describe them as payout or product delays. Never phrase them as a debtor paying late. | Several after-seven-day examples are delays in getting one's own money out of an app, not late repayment by a friend. | B03, B04, B05, B06, B08 |
| II-04 | Treat elapsed-time and expected-duration phrasing as durations: "it's been a week", "it'll take me three weeks", "frozen for over a week". Quote the verbatim span as timing evidence. | These phrasings state a real duration even though they lack "within" or "after". | B04, B06, B08 |
| II-05 | A reconciliation verb (tally, compare, Venmo, settle, square up) tied to "at the end of the month" or "monthly" is periodic timing, not unclear. "Every week/every month" alone is only periodic when it describes a settlement rhythm. | Monthly netting is a deliberate rhythm; the same words in a feature request or an unrelated activity are not. | B10, B11, B12, B13, B18 |
| II-06 | Evidence type depends on the channel and the speaker's stance: a first-person experience event is first_hand_experience; forum suggestions with no personal event are advice; app-store reviews with no experience event (complaints, feature requests, warnings) are opinion; third-person observations are commenter_experience. | App-store reviews and forum comments use different conventions; mixing them makes the evidence type inconsistent. | B01, B13, B16, B18, B19, B22 |
| II-07 | Only assign a behavioural theme when the text explicitly reports that problem. Short tactics or neutral descriptions with no complaint get no theme; do not infer a problem from a payment method or a frequency. | Theme precision matters more than coverage: false positives inflate support counts for opportunities. | B01, B02, B15, B19 |
| II-08 | Do not infer unwillingness, irresponsibility or dishonesty from a delayed or missing payment. Cash-flow statements are timing mismatches; "freeload" or "scam" language is the author's trust framing, quoted as such. | Delayed repayment must not be treated as unwillingness to pay. | B07, B20, B22 |
| II-09 | Every timing phrase, theme cue and behaviour quote must be verbatim text from the submitted excerpt. Never rewrite, paraphrase or supply a quote that is not present. | Validation rejects non-verbatim evidence; silent paraphrasing breaks traceability. | — |
| II-10 | When settlement context is ambiguous or absent, leave timing unclear and record the basis ("no timing signal", "open / unsettled without duration", "vague delay without duration") instead of guessing. | Unclear is an honest label and keeps timing counts from being inflated. | B21, B22 |

These rules are already implemented in the deterministic analyzer where possible; when an LLM provider is configured they are also the minimum instructions for refinement.

## 6. Corrected examples

Correction cards are how a mismatch becomes a learning artifact. When an example is a disagreement, partial or error, the evaluation output includes a card with:

- the example ID, text and source;
- the human (gold) labels and their rationales;
- the engine's labels, timing evidence, basis and theme evidence;
- what went wrong: issues, missed themes, false-positive themes, error message;
- the corrected label (human label is final; the engine output is preserved for comparison);
- a suggested instruction sentence for the rule that should change.

**Current bundled run:** there are no corrected examples because all 22 inspected examples agree on all three fields. That is a consequence of the development-set caveat above, not evidence that no mistakes exist. The correction-card machinery is exercised by the tests and by custom evaluations. For example, a custom item reading "It took about ten days for everyone to pay." labelled `within_7` / `first_hand_experience` / no themes is a `disagreement`: the engine says `after_7` and `commenter_experience`, so a three-example run that also includes the two documented examples reports 2 agreement / 0 partial / 1 disagreement and emits a correction card with a suggested instruction covering both the timing label and the evidence-type choice.

## 7. Known analyzer limitations

These limitations are real and should be assumed to apply to unseen text until measured otherwise:

- **Cue-based, not semantic.** The analyzer matches transparent phrases and cue windows; it is not negation-aware and does not parse syntax. Negated complaints, sarcasm and long-range references can be misread.
- **Arbitrary phrasings can miscode.** Examples observed during testing: "The app crashes when I try to add an expense." is read as advice; "I paid him back the following day." is not recognised as `fast` because "the following day" is not a covered day phrase and falls to `unclear`; a bare duration such as "It took 8 days for the transfer to arrive." stays `unclear` without a recognised settlement cue.
- **Theme precision-first.** Themes require an explicit problem cue; subtle or novel complaints can be missed, while stray cue words can add a theme. Co-occurrence of a theme with an `after_7` label is not causal evidence.
- **Evidence-type heuristics are channel-sensitive.** The App Store branch treats bare personal pronouns as first-hand unless the text reads as feature feedback; unusual review styles can flip between `first_hand_experience`, `opinion` and `advice`.
- **Periodic decoy guards are window-based.** "Every month" next to recurring-bill and feature-request wording is rejected as a decoy, but a feature request phrased unusually far from its cadence can slip through.
- **Role extraction is sparse.** Role is `unknown` for 51 of 66 seed items; the engine defaults to `unknown` rather than guessing.
- **`explicit_reason` is not a validated cause.** It is a verbatim causal clause when present ("because…"), and "Not stated" otherwise.
- **Timing is mostly `unclear` in the seed corpus** (52 of 66 items), and the `fast` bucket is empty. Public feedback rarely states clean durations; unclear is the honest label, not a bug to be optimised away.
- **The benchmark uses channel context.** Running `analyze_text()` on the bare text without `source_type` context gives different evidence types for the App Store items (B04, B09, B16, B17) and yields partials instead of agreements. The app's evaluation and the tests always pass the source context; an external re-implementation that omits it will not reproduce these numbers.
- **Custom evaluation depends on user labels.** The engine cannot detect mislabelled examples; treat the labeler's error rate as part of the measurement.

## 8. Optional LLM layer in evaluation

Evaluation runs accept `use_llm: true`, but the LLM is only called when a provider is configured. No provider was configured in this environment, so **every bundled and sample result is deterministic-only** (`llm_predicted_items: 0`). The LLM validation layer (enum validation, timing change only from deterministic `unclear` with a verified verbatim quote, verbatim theme evidence, fallback on any failure) is exercised by `tests/test_llm.py` with a fake provider; it has not been evaluated against live model outputs.

## 9. Required next evaluation (before any external claim)

1. **Fresh, unseen sample.** Collect a new random public sample (target 100+ items, stratified across Hacker News, app-store reviews from multiple apps/storefronts, Reddit and India/UPI-focused sources) that no rule author has seen while tuning.
2. **Multiple annotators.** At least two independent labelers apply the written definitions in [`METHODOLOGY.md`](METHODOLOGY.md); disagreements are adjudicated by a third person. Report Cohen's κ or Krippendorff's α per field and the adjudicated label set.
3. **Freeze, then run.** Freeze the analyzer and instructions before labeling ends; run the engine once on the unseen set and report timing, evidence-type, theme-set and all-three agreement with confidence intervals, outcome counts and corrected examples, without post-hoc rule edits.
4. **Repeat after any rule change** on a new held-out set, keeping the previous set as a regression suite.
5. **Report the fresh numbers, not 22/22.** Until step 3 is complete, the bundled 22/22 result must always be presented with the development-set disclosure.

## 10. Running an evaluation yourself

**In the app:** open `#/quality` (Mode 6 · AI quality evaluation). The shipped 7-mode screen is a read-only view of the author-confirmed 22-item golden-set evaluation (see §11 and [`GOLDEN_SET_EVALUATION.md`](GOLDEN_SET_EVALUATION.md)), served by `GET /api/golden-set`. The bundled benchmark card, the custom labelled-set form and the run history described in this section belong to the full workbench; they remain available through the API (`POST /api/evaluation/benchmark`, `POST /api/evaluation/custom`, `POST /api/evaluation/custom/spreadsheet`, `GET /api/evaluation`) and the archived UI in `legacy/web-full/` (not served). Each saved run records whether it used the bundled benchmark or a custom set and whether an LLM was requested. The report's Section 8 stays pinned to the latest annotated **bundled** run even after custom runs.

**Excel / CSV labelled examples.** Through `POST /api/evaluation/custom/spreadsheet` (or the archived workbench UI), an upload accepts `.xlsx`, `.xlsm`, `.csv` or `.tsv` files (first worksheet only, 1 MB / 100 rows maximum) with one example per row. Required columns are `text`, `timing_category` and `evidence_type`; optional columns are `id`, `themes` (comma-, semicolon- or newline-separated theme keys), `timing_rationale`, `evidence_type_rationale`, `theme_rationale`, `difficulty` (defaults to `clear`), `notes`, `source_url`/`url`, `platform`, `title`, `source_type`, `source_key`, `published_date` and `external_id`. Header names are matched case-insensitively with common aliases (for example `timing`, `expected_timing`, `gold_timing`); unknown columns are ignored and reported. Download the exact template from `GET /api/evaluation/template?format=xlsx` or `?format=csv`.

Rows are validated individually with the same rules as JSON examples (text 8–12,000 characters, valid timing/evidence-type/theme enums, unique IDs). Valid rows are evaluated together in the throw-away in-memory database and persisted as a single custom run; invalid rows are skipped and listed with their spreadsheet row numbers in the result (`upload.row_errors`) and in the upload-summary note shown above the form. Blank `id` cells are auto-assigned `X01`, `X02`, … skipping any IDs that were written explicitly; a repeated explicit ID is a row error. If no row is valid, or a required column is missing, the request returns `400` and no run is saved. Uploading a file never touches the main evidence corpus, and the report's Section 8 remains pinned to the bundled benchmark.

**Via the API:**

```powershell
# Bundled benchmark (deterministic; use_llm is ignored when no provider is configured)
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/evaluation/benchmark `
  -ContentType 'application/json' -Body '{"use_llm": false}'

# Custom set
$body = @{
  labeler = "Research team, round 1"
  examples = @(
    @{ id = "C01"; text = "I paid him back the same day."; gold = @{ timing_category = "fast"; evidence_type = "first_hand_experience"; themes = @() } }
    @{ id = "C02"; text = "My roommate paid me back within 2 days."; gold = @{ timing_category = "within_7"; evidence_type = "first_hand_experience"; themes = @() } }
  )
} | ConvertTo-Json -Depth 6
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/evaluation/custom `
  -ContentType 'application/json' -Body $body

# Custom set from an Excel / CSV file (JSON envelope with base64 content)
$bytes = [System.IO.File]::ReadAllBytes("C:\path\to\labels.xlsx")
$upload = @{
  filename = "labels.xlsx"
  content_base64 = [Convert]::ToBase64String($bytes)
  labeler = "Research team, round 1"
  use_llm = $false
} | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/evaluation/custom/spreadsheet `
  -ContentType 'application/json' -Body $upload
```

Each example's `gold` (or `human_labels`) needs `timing_category`, `evidence_type` and `themes`. Optional `gold` fields `timing_rationale`, `evidence_type_rationale`, `theme_rationale`, `difficulty` (default `clear`) and `notes` are carried through to records and correction cards. Optional top-level fields: `id` (defaults to `X01`, `X02`, …; must be unique), `source` object or `url`/`platform`/`source_key`/`source_type`/`title`, and `external_id`. Text must be 8–12,000 characters; invalid enum values return `400` with a message naming the example and field. Both documented examples agree with the engine (2 agreement / 0 partial / 0 disagreement / 0 errors).

## 11. Splitwise golden set (separate hold-out check; author-confirmed labels)

Product was locked to **Splitwise** on 2026-12-25. A separate **22-item golden set on real Splitwise-scoped public evidence** was drawn from the research corpus (`data/research_corpus.json`) after the analyzer rules above were frozen. It is not the bundled benchmark: the benchmark was inspected while rules were being developed (the 22/22 figure is a development-set upper bound), whereas the golden set is held out.

- **Design:** 13 stratified-random items (seed `SPLITWISE-GOLDEN-2026-12-25`; strata `review_core` 5, `review_adjacent` 1, `reddit_core` 5, `youtube` 1, `news` 1; the draw is replayed and asserted by `scripts/build_golden_set.py`) + 9 targeted items for timing-class coverage (`fast`, `within_7`, `periodic`, `after_7`) and boundary/adversarial cases (negated "immediately", logging lag, payout legs spanning 7 days). Random and targeted parts are always reported separately.
- **Status — author-confirmed (v1.0):** the 22 gold labels were **AI-drafted** from the verbatim text, then reviewed and **confirmed as drafted by the study author on 2026-12-25** (all 22 items, no label changes; `label_source = author_confirmed_ai_drafts`, `author_verified = true`, `author_verified_at = 2026-12-25T12:29:52+00:00`). Single labeler, no independent second annotator, not blind hand-labelling from scratch — say so whenever the numbers are quoted. Review record: `docs/GOLDEN_SET_REVIEW_SHEET.md`.
- **Result** (frozen deterministic analyzer, `use_llm=False`, `persist=False`, not tuned on the set, not written to `data/engine.db`): timing 19/22 (86.4%; random 13/13, targeted 6/9), evidence type 15/22 (68.2%), theme sets 10/22 (45.5%); outcomes 6 agreement / 13 partial / 3 disagreement / 0 error; macro theme Jaccard 48.5%; theme micro precision 61.5% / recall 34.8% / F1 44.4%. All 13 random items carry timing `unclear` (the public evidence rarely states a settlement duration; the engine never invented one, including on logging/entry-limit/card-cycle decoys). The three timing disagreements are the rejected/corrected AI-output cards for the Evidence Log (G18 `periodically`, G19 `few weeks / months / >1 year`, G20 `next month / salary`).
- **Why it does not replace §9:** n = 22 convenience items, single labeler whose labels were AI-drafted and confirmed as drafted (no independent second annotator), complaint-skewed public corpus, tiny per-class cells; it measures label agreement on public text, not settlement rates. The independent multi-annotator fresh sample in §9 is still required before any external accuracy claim.
- **Full report:** [`GOLDEN_SET_EVALUATION.md`](GOLDEN_SET_EVALUATION.md) · **review record:** [`GOLDEN_SET_REVIEW_SHEET.md`](GOLDEN_SET_REVIEW_SHEET.md) · **data:** `data/research_golden_set.json`, `data/golden_set_results.json`. Re-run with `py -X utf8 scripts\evaluate_golden_set.py`. Any label or rule change after this point must be logged as a before/after revision, like the benchmark's B16 note.

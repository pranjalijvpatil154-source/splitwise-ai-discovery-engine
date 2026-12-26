# Methodology

This document describes how the Shared Expense AI Discovery Engine turns public feedback into traceable findings, pattern statements and opportunity hypotheses, and where its limits are. It matches the behaviour of the code in `engine/` and the clean database shipped in `data/engine.db`.

**Business objective.** Increase the percentage of shared expenses fully settled within seven days.

---

## 1. Research questions and scope

The engine is built to inform seven research questions, which are also the "Next research plan" rows in Section 8 of the report:

| ID | Question | Why it matters | What would change the conclusion |
|---|---|---|---|
| RQ1 | How fast do shared expenses actually settle, and what share is fully settled within seven days? | Public feedback has no denominator, so the engine cannot compute a settlement rate. | If most expenses already settle within seven days, the size of the opportunity shrinks. |
| RQ2 | Which frictions convert into delays beyond seven days rather than mere complaints? | Theme support is not causal; frustration without delay would mislead prioritisation. | If record errors or awkwardness rarely delay payment, deprioritise those opportunities. |
| RQ3 | How do UPI-first groups in India coordinate and settle shared expenses? | The bundled corpus is dominated by US-centric apps and rails; UPI is barely mentioned, yet it is central to the ecosystem. | If instant rails remove payout friction, product-friction hypotheses may not transfer; new India-specific opportunities may appear. |
| RQ4 | How do WhatsApp and informal groups decide who records, who asks and when settlement happens? | Norms are the least product-controllable theme and are poorly captured in public text. | If norms dominate timing independent of tools, product leverage is lower than the index suggests. |
| RQ5 | Does a neutral settlement-status or record-transparency view shorten time-to-settlement without reminders or incentives? | The top opportunity hypotheses (product friction, records) are plausible but untested. | If time-to-closure does not move, the hypothesis is falsified regardless of how intuitive it seems. |
| RQ6 | How reliable are the labels and rules on a fresh unseen sample? | The current benchmark is small, single-labelled and development-inspected. | Fresh agreement may be much lower than 22/22; that number should replace the development result in any external claim. |
| RQ7 | How often do cash-flow timing mismatches delay settlement, and how do groups communicate them? | Cash-flow constraints are almost absent from the corpus and outside product control, yet they separate timing from unwillingness. | If timing mismatches are frequent and openly communicated, a lighter conversation aid may matter more than record features. |

**Ecosystem scope.** Evidence is classified across the wider landscape rather than Splitwise alone:

- **Apps** — Splitwise, Splitwise Pay, Tricount, Settle Up, Splid, Splitkaro, Venmo, Cash App, Square Cash, PayPal, Paytm, Google Pay/GPay, PhonePe, Revolut, Zelle, bunq, Walnut, YNAB, Copilot Money, Facebook Pay.
- **Payment rails and instruments** — UPI, bank transfer / e-transfer, cash, card, cheque, Apple Pay, PayID.
- **Coordination channels** — WhatsApp, email, group chat, phone call, text message.
- **Manual tracking and norms** — Google Sheets, Excel, spreadsheet, Trello, paper/post-it notes, taking turns paying.

**Segments.** Friends, roommates/housemates, couples/partners, families, colleagues/workplace, travel groups, and `unknown` when the relationship is not stated. Segments are assigned from explicit textual cues only.

**Fixed constraints (never treated as solvable by product features):**

1. No automated debtor reminders or nudges.
2. No monetary incentives, rewards or gamification.
3. No changes to UPI or payment mechanisms.
4. No private, logged-in or paywalled sources; no exposure of personal financial information.

---

## 2. Evidence model and source rules

**What counts as evidence.** One evidence item is one verbatim public text unit — a forum comment, an app-store review, a documentation passage or a case-study excerpt — tied to one public source URL. The engine never edits or paraphrases the source text.

**Sources.** Each source has an ID (`S###`), URL, platform, title, published date where known, and source type (`forum_thread`, `app_store_review`, `product_documentation`, `secondary_research`, `news_article`, `blog`, `public_url`, `manual`). The seed corpus contains 28 sources and 66 items (`E001`–`E066`); see [`SOURCES.md`](SOURCES.md) for the full ledger and collection notes.

**Sampling reality.** The corpus is a convenience sample of public feedback. It is not random, not deduplicated to the population level and not representative of any market or segment. Public feedback is self-selected: people who are satisfied rarely write about it. All shares, counts and distributions are therefore **shares of the corpus**, not market estimates. Where a question needs a denominator (RQ1), the honest answer is that public feedback cannot supply one.

**Privacy.** Author handles are irreversibly hashed at build/ingestion time into `author_key` (`a_` + 16 hex characters, platform-scoped). Raw handles are never written to the seed file, benchmark, database or API responses. No private messages, account data, transaction records or bank/UPI credentials are collected.

**Deduplication.** Each item gets a SHA-256 key over source ID, external ID, discussion ID and normalised excerpt. Re-ingesting the same item returns the existing record (`duplicate: true`) instead of creating a second row. Batch results report both created and duplicate counts.

---

## 3. Ingestion

Four paths are available (`engine/ingestion.py`; spreadsheet parsing lives in `engine/spreadsheet.py`):

| Path | Behaviour |
|---|---|
| Comment | One JSON object. Requires `text` (8–12,000 characters) and a public `url`. Optional: `title`, `platform`, `external_id`, `discussion_id`, `author` (hashed), `author_key`, `source_id` (attach to an existing source), `source_type`, `published_date`, `source_notes`, `independent_experience`, `allow_llm`. |
| Spreadsheet upload | An `.xlsx` / `.xlsm` / `.csv` / `.tsv` file (first worksheet only). Each data row is turned into one item with the same fields and validation as a comment, then processed through the same batch path, so duplicates are counted rather than re-created. Invalid rows are reported with their spreadsheet row number and the remaining rows are still processed. |
| Batch | A JSON array or `{"items": [...]}` with 1–100 items. Each item is processed independently: valid items are created, duplicates counted, invalid items returned with their index and error. |
| Public URL | Fetches one public page and stores it as a `public_url` source with one evidence item (`independent_experience=false` by default). Returns a `fetch` summary including the final URL, content type, available text length and a preview. |

**Spreadsheet rules.** The first non-empty row is the header; header matching is case-insensitive and treats spaces, hyphens and punctuation as underscores. Accepted aliases map onto canonical fields: `text` (`excerpt`, `comment`, `review`, `quote`, `content`, `evidence`, `body`), `url` (`source_url`, `public_url`, `link`, `page_url`), `title`, `platform`, `source_type`, `source_id`, `discussion_id` (`discussion`, `thread_id`), `external_id` (`comment_id`, `review_id`), `author` (`author_handle`, `username`, `handle`), `independent_experience` (`independent`), `context_note` (`context`, `curator_note`), `allow_llm` (`use_llm`), `published_date` (`date`) and `source_notes`. Unrecognised columns are ignored and reported in the upload result; two headers that map to the same field are rejected. `text` is required, and either a `url` column or a default URL entered in the form is required. Blank cells fall back to the form defaults (URL, title, platform, source type, source ID, discussion ID, context note, `independent_experience`, `allow_llm`); non-blank cells override them. Boolean cells (`independent_experience`, `allow_llm`) strictly accept `true`/`false`, `yes`/`no` or `1`/`0` (case-insensitive); anything else makes that row an error rather than being guessed. Blank rows are skipped and counted. `author` cells are hashed exactly like comment authors. The template rows shipped in the downloadable `.xlsx`/`.csv` templates are illustrative only and must be replaced with real public excerpts and URLs.

**Upload limits and parser safety.** Decoded files are capped at 1 MB (the JSON envelope `{filename, content_base64}` still travels inside the 2 MB request body cap) and at 100 data rows per upload. As parser safety caps, at most 1,000 non-blank rows and 60 columns are read from one sheet, total uncompressed XML is capped at 12 MB, at most 400 zip parts are accepted, and any workbook part containing a DTD or entity declaration is rejected. Binary or mislabelled files are rejected. Legacy `.xls` is rejected explicitly with a message to save as `.xlsx` or `.csv`. For `.xlsx` cells the parser reads shared strings, inline strings, rich-text runs (ignoring phonetic runs), booleans, numbers (integer `.0` normalised), formula cached values, error literals and date-formatted serial values (rendered ISO); formulas without a cached value are blank. CSV/TSV files are decoded as UTF-8 (with BOM), then CP1252, then Latin-1, and the delimiter is detected from `, ; tab |` (`.tsv` forces tab). The CSV templates are written with a UTF-8 BOM so Excel opens them cleanly.

**Request hardening.** Bodies are capped at 2 MB, must be UTF-8 JSON with `Content-Type: application/json`, and must match the expected object/array shape. Unknown keys on the batch wrapper are rejected. Upload envelopes must contain a filename and non-empty base64 `content_base64` (a `data:` prefix is accepted); invalid base64 is a `400`, decoded content over 1 MB is a `413`.

**Public URL validation and fetching** (`validate_public_url` / `fetch_public_url`):

- Only `http` and `https`; only standard web ports 80 and 443 (a non-standard port is rejected with "Only standard web ports (80 and 443) are allowed.").
- Hostnames that are localhost, loopback, link-local, private, reserved or otherwise non-public are rejected; IP-literal hosts are checked directly. Redirects are re-validated.
- Bounded fetch: 12-second timeout, 1.5 MB maximum body, descriptive user agent. HTML is converted to text and truncated to 6,000 characters for analysis (the returned preview reports what was analysed).
- Only public pages are fetched. No cookies, logins, paywalls or private APIs. If TLS verification fails (for example a missing local certificate chain), the request fails cleanly and nothing is stored.

**Source linkage.** An item can attach to an existing source by `source_id`; otherwise the source is looked up by normalised URL, and only if no source exists is a new one created (next numeric ID, e.g. `S402` after `S401`). A source created implicitly counts as one discussion (`discussion_id = "src-<source_id>"`) unless `discussion_id` is supplied.

**Why the conservative default matters.** When several comments come from the same thread and no one has confirmed that they are distinct first-hand experiences, they share a discussion ID and contribute at most one support unit. This prevents a single lively thread from inflating support.

---

## 4. Classification

The deterministic analyzer (`engine/analyzer.py`) always runs. Each field carries its own evidence and basis fields so a reviewer can see exactly why a label was produced.

### 4.1 Settlement timing

Operational definitions (`engine/config.py`):

| Category | Definition |
|---|---|
| `fast` — Fast settlement | Repayment observed same day, immediately, or the next day (0–1 days). |
| `within_7` — Settlement within seven days | Repayment observed within 2–7 days inclusive. |
| `after_7` — Settlement after seven days | Repayment or non-payment reported at 8 days or later. |
| `periodic` — Intentional periodic settlement | A recurring settlement rhythm (for example monthly or every payday) is described as intentional. |
| `unclear` — Unclear settlement timing | No settlement duration is stated, the statement spans the seven-day boundary, or the timing refers to something else (for example data entry or a reminder). |

Decision rules, in plain terms:

1. **Settlement must be what is timed.** The duration has to refer to money moving between people (repayment, paying back, settling, squaring up, "getting paid back", "everyone paid") or to money leaving the product after payment (withdrawal, payout, refund, frozen funds). Durations attached to things like expense entry, posting recurring expenses, reminder or email cadence, subscription allowances, splitting frequency or feature-request cadences are **decoys** and stay `unclear`.
2. **Durations are converted to days and binned:** an hour counts as a fraction of a day, a day as 1, a week as 7, a month as 30 and a year as 365. The resulting interval is classified as 0–1 day → `fast`; 2–7 days inclusive → `within_7`; wholly above 7 days → `after_7`. So "a month later" tied to repayment is `after_7`, "two weeks" is `after_7`, "the next week" (7 days) is `within_7`, "the next day" is `fast` and "right then and there" / "immediately" is `fast`.
3. **Ranges that cross the seven-day boundary stay `unclear`.** "At least 5 days up to weeks", "a week or two" or "3–10 days" cannot be placed on one side of seven days, so the engine does not pick the nearer end.
4. **Qualifiers change the interval, not the rule:** "within X" → 0 to X days; "up to / less than / almost / at most X" → 0 to X days (so "up to a week" is `within_7`, "up to two weeks" stays `unclear` because its upper bound exceeds 7); "over / more than X" → X+1 days with no upper bound (so "over a week" is `after_7` while "more than a day" stays `unclear`); "at least X" → X days with no upper bound (so "at least 8 days" is `after_7`, "at least 5 days" stays `unclear`); "about / around X" widens the interval by half a day either side. Plural vague durations ("took weeks", "weeks later", "months") start at two units, i.e. 14 or 60 days → `after_7`.
5. **Periodic** applies to a recurring, intentional settlement rhythm — "we settle up every month", "at the end of the month we tally up", "every payday" tied to a reconciliation verb, "close it out after a couple of months". "Every month" attached to something else (posting a recurring expense, a subscription allowance, a feature request for recurring rent) is a decoy and stays `unclear`. Periodic rhythms take precedence over one-off duration phrases when both pass the context check.
6. **Context check.** A duration or cadence only counts if a settlement or access cue appears in the same sentence or close local window (repay, pay back, settle, square up, owe, transfer, withdraw, payout, deposit, get paid, …). A reminder or email being sent "next week" is not a settlement duration.
7. **Payout, withdrawal, refund and frozen-account delays** are classified by the stated delay itself (so a two-week withdrawal delay can be `after_7`), and the basis text always describes it as a payout/product delay. It is never phrased as a debtor paying late.
8. **No duration, open/unsettled balances without a duration, vague delays ("still hasn't paid", "takes forever") and timing about something else** are `unclear`. The engine records a `timing_basis` such as `no_timing_signal`, `unsettled_without_duration` or `vague_delay_without_duration` instead of guessing.
9. **Unclear is a valid, expected answer.** In the seed corpus 52 of 66 items are `unclear`. The engine does not force an experience into a timing category when the evidence is insufficient.

Each item also stores `timing_evidence` (the verbatim span that triggered the label, empty for unclear-without-signal), `timing_days_min` / `timing_days_max` when numeric, `timing_basis`, and `timing_confidence`.

**Nuance flags.** `unsettled` marks "still hasn't paid / owes me" language without a duration; `vague_delay` marks "forever / ages / still waiting" language without a numeric span. Both remain `unclear` and are reported separately in the corpus summary so that "unclear" is not mistaken for "no friction".

### 4.2 Evidence type

| Type | Meaning |
|---|---|
| `first_hand_experience` | The speaker reports their own experience or practice. |
| `commenter_experience` | The speaker reports someone else's experience (third-person observation). |
| `advice` | A suggestion or recommendation with no personal experience event; the convention for forum advice. |
| `opinion` | A stance or complaint with no experience event; includes feature requests, warnings and general complaints. For app-store reviews the no-experience-event convention is `opinion` rather than `advice`. |
| `product_documentation` | Company documentation, help centre or blog describing how a product works. |
| `secondary_research` | A third-party study, article or case study. |
| `unknown` | Insufficient signal. |

The type is inferred from the channel (`source_type`), grammatical person and whether the text reports an event/behaviour rather than a recommendation. The `evidence_type_basis` field states which rule fired. This convention matters: the same sentence can be advice on a forum and opinion in an app-store review, so the benchmark labels and the analyzer must apply the channel convention consistently (instruction `II-06`).

### 4.3 Behavioural themes (multi-label, may be empty)

| Theme | Problem it names |
|---|---|
| `social_discomfort` | Asking for repayment feels awkward, embarrassing or socially risky. |
| `cash_flow_constraints` | Repayment timing collides with someone's cash-flow cycle (payday, tight budget). |
| `forgetfulness` | The debt or the act of settling slips out of view. |
| `disagreements` | People dispute what is owed or how it should be split. |
| `incorrect_expense_records` | The shared record is wrong, incomplete or too thin to verify. |
| `group_expectations` | Unclear or unspoken norms shape who pays, when, and who chases. |
| `trust_and_accountability` | Reliability concerns, avoidance, deadbeat perceptions, public shame. |
| `convenience_and_fewer_transfers` | Batching, netting, skipping small payments or waiting to combine transfers. |
| `product_friction` | The tool or payment path adds steps, delays or confusion between the record and the money. |

A theme is assigned only when the text contains a problem cue for it; each theme stores a verbatim `theme_evidence` span in `theme_evidence`. A short tactic or neutral description with no complaint gets **no theme** (theme precision is preferred over coverage, because false positives inflate support counts). Themes are a keyword/cue-based, negation-unaware first pass: a reviewer can correct them in the validation drawer.

### 4.4 Methods, role, segment and extracted phrases

- **Methods** are detected by 38 regex detectors (20 app, 7 rail, 5 coordination, 6 manual) and stored with the matched surface terms. They describe what the text mentions; they are not endorsements or usage statistics.
- **Role** is `payer` (owed money / paid), `person_who_owes`, `recipient` (for example a payout recipient) or `unknown`. Role is `unknown` for 51 of 66 seed items; the safe default is preferred to a guess.
- **Segment** is inferred from explicit relationship words (roommate, friend, couple/partner, family, colleague/office, trip/travel); otherwise `unknown`.
- **`explicit_reason`** is a verbatim causal clause ("because…", "since…", "so…") when one is present and attached to a settlement statement; "Not stated" otherwise. It is a quote, **not** a validated cause.
- **`workaround`** and **`actual_behaviour`** record verbatim or near-verbatim phrases about what people do instead (spreadsheets, batching, paying on the spot) and are labelled as observed behaviour.

### 4.5 What the analyzer is not

It is a transparent cue-based classifier, not a general language model. It is not sentiment-aware or negation-aware; arbitrary non-obvious phrasings can miscode (for example "The app crashes when I try to add an expense." can be read as advice, "I paid him back the following day." without a recognised day phrase can fall to `unclear`, and a bare duration with no settlement cue stays `unclear`). Those failure modes are documented in [`QUALITY_EVALUATION.md`](QUALITY_EVALUATION.md) and are the reason the human validation drawer and custom evaluation exist.

---

## 5. Support counting and independence

Support is always reported in **support units**, never raw comment counts.

- By default, **one distinct discussion = one unit**, however many comments it contains.
- An item counts individually inside its discussion only when `independent_experience = true` is established for it (the seed curator or a human reviewer confirms it is a distinct first-hand experience). Such items receive a stable `author_key` so the same person cannot be counted twice.
- Unconfirmed comments, duplicates and second-hand retellings in one thread never count as independent users.
- Reported support figures: `support_units`, `evidence_items`, `first_hand_units`, `source_count`. The seed corpus yields 66 evidence items → 65 support units across 44 discussions; 65 of those units are confirmed independent experiences, and 45 of the 66 items are classified as first-hand experience evidence (the `first_hand_units` figure used for evidence strength is counted per theme from the support units).

This rule is stated in the report, the Mode 3 · Pattern discovery screen and every theme card (`support_method` in the API).

---

## 6. Pattern discovery

`engine/patterns.py` produces, deterministically:

- **Theme patterns** (9, ranked by support units): support counts, evidence strength, timing mix, top segments, methods mentioned, a lead quote with source ID, counter-examples or nuance, and unanswered questions. Evidence strength is a descriptive rubric, not a statistical confidence level: `strong` = at least 6 first-hand support units across at least 2 sources; `moderate` = at least 3 first-hand units, or at least 2 across at least 2 sources; `emerging` = anything thinner ("treat as a lead, not a conclusion"). Each pattern has a short `story_name`, a `description` (AI interpretation clearly labelled as such) and an explicit warning that co-occurrence is not causation (for example social discomfort appearing next to delays does not prove discomfort causes every delay).
- **Outcome patterns** (5, one per timing category): which themes, methods and segments co-occur with each outcome, with counts and caveats.
- **Timing distribution** by evidence item and by support unit, always including the `unclear` bucket.
- **Landscape**: evidence-type mix, segment mix, role mix, and method groups with method counts and mention counts (93 mentions in the seed corpus).
- **Contradictions and nuance**: computed statements where evidence pulls in different directions (for example periodic settlement that is intentional versus batching that delays closure).
- **Caveats**: standing methodological limits repeated next to the patterns.

All pattern numbers are direct counts or shares of the corpus. The narrative interpretation is labelled `ai_interpretation`; possible product responses are labelled `unvalidated_hypothesis`.

---

## 7. Opportunity analysis

`engine/opportunities.py` converts each theme pattern into one opportunity **hypothesis** (`OPP-<theme>`), never a recommendation. The weighted index is:

| Dimension | Weight | Source |
|---|---|---|
| Distinct supporting experiences (`support`) | 20% | Computed from support units: ≥12 → 5; 7–11 → 4; 4–6 → 3; 2–3 → 2; 0–1 → 1. |
| User impact (`impact`) | 15% | Analyst hypothesis: how much the theme could affect whether an expense is fully settled within seven days. Not measured. |
| Relevance to seven-day full settlement (`relevance`) | 25% | Analyst hypothesis: how directly the theme concerns the objective. Not measured. |
| Evidence quality (`evidence_quality`) | 20% | Computed from first-hand support units and source diversity: ≥8 across ≥3 sources → 5; ≥5 across ≥2 → 4; ≥3 → 3; ≥1 → 2; none → 1. |
| Product influenceability under constraints (`influenceability`) | 20% | Analyst rubric of what a product can change without reminders, incentives or rail changes. Not a finding. |

`weighted_index = 20 × (0.20·support + 0.15·impact + 0.25·relevance + 0.20·evidence_quality + 0.20·influenceability)`, so the index runs from 20 to 100. Confidence (1–5) is `round(0.6 × evidence_quality + 0.4 × support)`, clamped to 1–5. Each opportunity also carries a constraint check listing what it must **not** rely on, its supporting evidence IDs and source IDs, and a disclaimer. The nine hypotheses are ranked in `docs/SAMPLE_REPORT.md` (Section 7); the top four are shown on the Overview page.

Opportunity statements are always typed `unvalidated_hypothesis` and must be tested with users before being treated as true (see RQ5 in Section 1).

---

## 8. Human validation (Mode 5)

- The automatic analysis is preserved in `auto_json` when an item is created (and seeded).
- A reviewer edits **final labels** in the review drawer: `timing_category`, `evidence_type`, `themes`, `role`, `segment`, `independent_experience`, and `human_notes`. Any edit sets `human_validated = 1` and marks the changed basis as `human_validated`.
- Changing `timing_category` also updates the displayed timing label; changing `themes` updates the displayed theme labels. The excerpt and source URL are immutable.
- `POST /api/evidence/<id>/reset` restores timing (category, label, days, evidence, basis, confidence, flags), themes, evidence type, role, segment, reason, workaround, behaviour and confidence from `auto_json`, clears `human_validated` and `human_notes`. It does not modify `methods`, which remain as originally detected.
- Human edits change the final labels used by Mode 2 · Classification, Mode 3 · Pattern discovery (pattern counts), Mode 4 · Opportunity analysis (support) and the evidence ledger in the report. They do not rewrite the benchmark file, and the bundled benchmark evaluation always runs the analyzer on benchmark texts.

This separation lets a reviewer override the machine without losing what the machine said, and lets a quality audit compare the two.

---

## 9. Quality evaluation (Mode 6)

The full protocol, results, disclosure and pre/post development log are in [`QUALITY_EVALUATION.md`](QUALITY_EVALUATION.md). In summary:

- **Benchmark**: 22 real public texts held out from the seed corpus (`data/benchmark.json`), each with human labels for timing, evidence type and themes, plus rationales and a difficulty tag (10 clear, 5 ambiguous, 7 adversarial).
- **Per-example outcome**: `error` if analysis failed; else `disagreement` if timing differs; else `partial` if timing matches but evidence type or the theme set differs; else `agreement` when all three fields match exactly.
- **Metrics**: timing accuracy, evidence-type accuracy, exact theme-set accuracy, all-three-field exact agreement, Wilson 95% intervals, theme overlap (Jaccard buckets), outcome counts/shares, and a count of timing disagreements whose quoted span is nevertheless verbatim in the text.
- **Corrected examples**: mismatches become correction cards (gold label, engine output, what went wrong, suggested instruction, corrected label). When the engine agrees on every example there are no correction cards.
- **Instruction improvements**: a fixed library of 10 rules (`II-01`…`II-10`), each with its reason and the benchmark examples that motivate it; see QUALITY_EVALUATION.md.
- **Custom evaluations**: users label their own examples (~20 intended; up to 100 accepted), either as JSON (`POST /api/evaluation/custom`) or as an uploaded `.xlsx`/`.csv` file (`POST /api/evaluation/custom/spreadsheet`; required columns `text`, `timing_category`, `evidence_type`; optional `id`, `themes` split on `,`/`;`/newlines, rationales, `difficulty`, `notes` and source fields; templates at `/api/evaluation/template`). File rows are validated one by one: valid rows are evaluated together as one custom run, invalid rows are skipped and listed with their spreadsheet row numbers, and blank IDs are auto-assigned `X01`, `X02`, … skipping explicit IDs; a file with no valid rows is rejected and saves nothing. The same metrics, outcomes and correction cards are produced. Custom runs are stored in history but **never replace** the bundled benchmark score in report Section 8.

**Non-negotiable disclosure.** The bundled benchmark was inspected while the deterministic rules were developed and is labelled by one person. The current 22/22 result (22 agreement) is a development-set, upper-bound result. The pre-fix log (16/22 timing, 18/22 evidence type under original labels, 7/22 exact theme sets; 5 agreement / 11 partial / 6 disagreement / 0 errors) and the B16 relabel (advice → opinion) are part of every report and quality view.

---

## 10. Report generation (Mode 7)

`engine/report.py` builds a structured payload; Markdown is rendered from the same blocks so JSON and Markdown never drift apart.

The eight required sections:

1. Executive Summary
2. Research Objective, Scope & Method
3. Evidence Base & Source Ledger
4. Ecosystem & Method Landscape
5. Behavioural Themes & Pattern Analysis
6. Settlement Timing Findings
7. Opportunity Hypotheses & Prioritisation
8. AI Quality Evaluation, Limitations & Next Research

Appendices: **A. Source ledger** (every source with URL and linked evidence) and **B. Evidence ledger** (every evidence item with verbatim excerpt, source URL, labels, themes, methods, segment and validation state).

**Content types.** Every block is labelled `direct_evidence`, `ai_interpretation`, `unvalidated_hypothesis` or `method`, with a legend at the top: direct evidence is quoted or counted from the corpus; AI interpretation is the engine's reading of that evidence; unvalidated hypotheses are opportunity statements, analyst scores and proposed experiments; method covers scope, definitions, counting rules, constraints and limitations. In Section 7 the callout and scores table carry the `unvalidated_hypothesis` label; the nine opportunity cards are individually typed hypotheses, and the closing methodological caveats are labelled `method`.

**Section 8 pinning.** Section 8 always uses the latest saved **bundled benchmark** evaluation (`latest_benchmark_evaluation`). If none has been saved yet, `build_report` runs the benchmark transiently (not persisted) so the section is populated; if the benchmark cannot be loaded it says "No evaluation is available yet." Custom runs never appear as the report score. Section 8 contains the quality results, the single-labeler / inspected-dev-set disclosure, the pre/post log, corrected-examples status, instruction improvements, known limitations, ethical cautions and the seven-row next research plan (RQ1–RQ7).

Outputs: `GET /api/report` (JSON, `?download=1`), `GET /api/report.md` (Markdown, `?download=1`), `GET /api/export` (full JSON export). `docs/SAMPLE_REPORT.md` is the Markdown output on the shipped clean database.

---

## 11. Optional LLM layer

The deterministic analyzer is always the starting point. If an OpenAI-compatible or Gemini provider is configured (`engine/llm.py`), newly ingested items (when `allow_llm` is not false) and evaluation runs requested with `use_llm: true` may receive an LLM proposal. The proposal is **untrusted**:

1. The response must be a JSON object; malformed output is rejected.
2. Every enum (timing, evidence type, themes, role, segment) is validated against the allowed values; unknown values are rejected and logged. Field-by-field accepted/rejected decisions are stored in the validation log.
3. A timing change is accepted only when the deterministic timing was `unclear` **and** the proposed timing's quoted evidence appears verbatim in the submitted text **and** re-running the deterministic timing verifier on that quote yields the proposed category. A timing label backed by an explicit deterministic phrase is never overridden.
4. Themes are rebuilt from the proposal's list: each proposed theme must be an allowed value; a theme already found by the deterministic pass keeps its deterministic quotes; a new theme needs at least one verbatim supporting span from the text or it is rejected. If the proposal yields no valid themes while the deterministic pass found some, the deterministic themes are kept. The proposal cannot change detected methods.
5. Evidence type, role and segment are accepted when they are valid enum values and differ from the deterministic result (the change is recorded with basis `llm_refined` for evidence type). `explicit_reason` and `workaround` are accepted only when verbatim (at least 8 characters); `ai_summary` is accepted when 10–600 characters. Any accepted change adds 0.03 to confidence (capped at 0.97).
6. Any exception, timeout, HTTP failure or validation failure falls back to the deterministic result and records the reason in `llm_meta`. The item's `engine_mode` says whether an LLM proposal was applied.

API keys are read from environment variables only, are never returned by any endpoint (`provider_status` exposes only `configured`, provider label, model name, reason and mode) and are never logged. In this environment no provider was configured, so all bundled results and the sample report are deterministic-only; the LLM layer is covered by tests with a fake provider.

---

## 12. Threats to validity and ethics

- **Selection bias**: public reviewers and forum commenters are self-selected and skew toward problems; app-store feeds show recent reviews only. Counts describe the corpus, not users or markets.
- **No denominator**: the corpus cannot estimate what percentage of expenses settle within seven days. Fast settlement is rarely written about, so the `fast` bucket is empty in the seed corpus and must not be read as "fast settlement never happens".
- **Single labeler / inspected benchmark**: see Section 9 and QUALITY_EVALUATION.md.
- **Theme co-occurrence is not causation**: support for a theme counts texts that mention a problem; it does not show that the problem delays payment.
- **Analyst scores are hypotheses**: impact, relevance and influenceability are reasoned judgements under constraints, not measurements.
- **Cue-based classifier**: negation, sarcasm, long-range context and unusual phrasing are not reliably handled; misleadingly precise labels are avoided by defaulting to `unclear` / `unknown`, at the cost of coverage.
- **Small sub-samples**: several themes have single-digit support (disagreements 2, cash-flow 1); one new item can move their counts materially.
- **Not legal, financial or tax advice**; no personal financial data is processed or exposed.
- **Ethics**: people in the corpus are not contacted or identified; handles are hashed; quotes are reproduced only as already public. No nudging, shaming, surveillance or incentive mechanics are proposed.

## 13. Reproducibility

```powershell
py app.py --reset                                   # reload seed corpus into data/engine.db, then serve (Ctrl+C to stop)
py app.py --port 8000                               # normal start
py -m unittest discover -s tests -v                 # 125 tests
py scripts/build_seed.py                            # development-time rebuild of the seed (network; uses data/_fetch_cache)
py scripts/build_benchmark.py                       # development-time rebuild of the benchmark (uses HN pool + cache; excludes seed reviews)
```

The runtime never needs network access for the seed corpus, the benchmark or the report. Only public-URL ingestion and optional LLM calls contact the network, and both can be left unused.

# Shared Expense AI Discovery Engine

A local, stdlib-only research workbench for discovering why shared expenses do — or do not — get **fully settled within seven days**.

The submission-facing web app exposes **exactly the seven requested modes and nothing else** — one screen per mode, no overview dashboard, no templates, no spreadsheet/batch/URL ingestion and no custom evaluation in the UI. It talks to the same local engine API described below.

| Mode | What the screen does | Route |
|---|---|---|
| 1. Evidence ingestion | Paste one public comment or review with a required traceability URL; it is classified on save and can be opened in Mode 2 or Mode 5. The 66-item seed corpus is preloaded. | `#/ingest` |
| 2. Evidence classification | Searchable, filterable list of every item (timing, evidence type, theme) and a detail pane with the verbatim quote, timing/type/theme/concept bases, methods, role and segment. | `#/classify` |
| 3. Pattern discovery | Stat tiles, theme cards with support units and example quotes, outcome patterns, timing distribution, contradictions and caveats. | `#/patterns` |
| 4. Opportunity analysis | Nine ranked opportunity **hypotheses** with weighted index, score breakdown, rubric and constraint check. | `#/opportunities` |
| 5. Evidence validation | Queue of items to review: edit final labels and notes, save human review (automatic output kept in `auto_json`), filter queue/validated/all, reset to automatic. | `#/validate` |
| 6. AI quality evaluation | Read-only view of the frozen deterministic analyzer scored against the author-confirmed 22-item Splitwise golden set: metric cards, outcome split, timing confusion matrix, theme capture, corrected AI-output cards and all 22 per-item results. | `#/quality` |
| 7. Research reporting | The full eight-section report with appendices and content-type labels, rendered from the engine. | `#/report` |

> The full workbench API (spreadsheet / batch / public-URL ingestion, custom evaluation sets, export, dashboard, sources) still exists in `engine/` and is covered by tests, but the archived full UI in `legacy/web-full/` is **not served**. The sections further down headed “The seven modes in detail” and “HTTP API” document that full engine API; the only routes the shipped 7-mode UI calls are `/api/health`, `/api/meta`, `/api/evidence` (GET/PATCH), `/api/evidence/<id>/reset`, `/api/patterns`, `/api/opportunities`, `/api/ingest/comment`, `/api/golden-set`, `/api/report` and `/api/report.md`.

**Business objective:** increase the percentage of shared expenses fully settled within seven days.

**Research scope:** the wider ecosystem, not just Splitwise — competing apps, UPI / bank transfers / other payment rails, WhatsApp and informal coordination, cash, spreadsheets and manual tracking, across friends, roommates, couples, families, colleagues and travel groups.

**Submission artefacts in this repo:**

| Artefact | Where | Status |
|---|---|---|
| **Plain-language 8-step flow — read first** | [`docs/PLAIN_LANGUAGE_FLOW.md`](docs/PLAIN_LANGUAGE_FLOW.md) | 2026-12-29: every step in simple words, honest status (survey **17 responses**, updated from 13, + 2 interviews closed as available; problem statement finalised with evidence labels; MVP built early), what exists, fact vs guess, and the final one-page problem statement for the user's nod |
| **Follow-up survey + one-page interview cheat sheet — optional from here** | [`docs/FOLLOWUP_SURVEY_AND_INTERVIEW_CHEATSHEET.md`](docs/FOLLOWUP_SURVEY_AND_INTERVIEW_CHEATSHEET.md) | 2026-12-29: Part A = 21-question follow-up survey (fills gaps the first survey missed: ambiguity, trust, the ask, settlement mode, closure recording, norm type); Part B = one-page 30-min interview cheat sheet. **Optional** — primary research already closed with survey 17 + 2 interviews; no PII; not run |
| Discovery Engine (7 modes) — Part 1 public workflow | `py app.py` → `web/` + `engine/` | **Live:** <https://splitwise-discovery-engine.onrender.com/> (Render, `render.yaml`, free plan; deterministic analyzer only — no LLM key on this service; boots fresh from the 66-item / 28-source seed corpus); 126 local tests + 2 `PORT` tests; live checks in [`docs/ENGINE_LIVE_VERIFICATION.md`](docs/ENGINE_LIVE_VERIFICATION.md) |
| **ClearBy** — AI-native MVP prototype | `py mvp\app.py` → `mvp/` (docs: [`mvp/README.md`](mvp/README.md)) | **Live:** <https://clearby-mvp.onrender.com/> (Render, `render.yaml`); 131 tests; **live Gemini `gemini-3.5-flash-lite` connected and verified** on the built-in samples ([log](docs/MVP_LIVE_VERIFICATION.md)); 3-user test not yet run |
| AI Evidence Log (single static HTML page) | `site/index.html` = `site/evidence-log.html` | **Live:** <https://pranjalijvpatil154-source.github.io/splitwise-ai-discovery-engine/> (GitHub Pages, `.github/workflows/pages.yml`); 22 item cards, 3 corrected cards, 98 source links |
| Part 2 — Business metric decomposition | [`docs/BUSINESS_METRIC_DECOMPOSITION.md`](docs/BUSINESS_METRIC_DECOMPOSITION.md) | Draft 2 (2026-12-26; survey counts updated 2026-12-29 to n = 17): metric definition, 6-gate decomposition, product-vs-people, measurement, group differences, opportunity shortlist; survey baseline as labelled proxy (**11/17 = 64.7%** self-reported within 7 days; updated from 13) |
| Part 3 — Primary research plan (survey checklist + 5–6 interview guide + record sheet) | [`docs/PRIMARY_RESEARCH_PLAN.md`](docs/PRIMARY_RESEARCH_PLAN.md) | Plan (2026-12-26); **survey reviewed — 17 responses** (updated from 13); **interview evidence closed at 2 unique transcripts** (of 5–6 planned) — see [`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md) |
| Part 3 — Interview results (final: 2 unique transcripts of 5–6 planned) | [`docs/INTERVIEW_RESULTS.md`](docs/INTERVIEW_RESULTS.md) | **2026-12-29:** anonymised summary of P1–P2 (one transcript arrived twice), findings + strength labels (weak/direct/leading), validation update, quality fixes; real names not stored |
| Part 3 — Survey results (final survey evidence) | [`docs/PRIMARY_RESEARCH_RESULTS.md`](docs/PRIMARY_RESEARCH_RESULTS.md) | **Updated 2026-12-29 to 17 responses** (was 13; same survey, 4 more responses): 10 questions; 15/17 pass screener; Trip 7 / Flat 4 / Food 4 / Family 1 / Other 1; **11/17 ≤7 days; 11/17 no clear agreed date; 12/17 did not pay/ask same day; 2 of 8 usable comments on follow-up/awkward ask; 2 say an app made it quick**; full Q1–Q10 tables, findings F1–F7, review checklist, limits. Evidence closed 2026-12-29 with 2 interviews ([`INTERVIEW_RESULTS.md`](INTERVIEW_RESULTS.md)) |
| Part 4 — Problem definition | [`docs/PROBLEM_DEFINITION.md`](docs/PROBLEM_DEFINITION.md) · **brief answer in order:** [`docs/PART_4_ANSWER.md`](docs/PART_4_ANSWER.md) · **APM one-pager:** [`docs/PROBLEM_STATEMENT.md`](docs/PROBLEM_STATEMENT.md) | **Final with the evidence available (2026-12-29; survey updated to n = 17):** target segment, scenario, root-cause hypothesis, workarounds, value; **§7 every claim labelled** — survey partial descriptors (**11/17** no clear date; **12/17** did not pay/ask same day; 2 of 8 usable comments on the ask), weak interview signals (paid outside app → checked GPay history; adjust next time), ambiguity = public-evidence hypothesis; **nothing statistically validated; no evidence contradicts it; direction unchanged from 13**. The brief answer adds the evolution chain and the engine-vs-primary-research validation table |
| Part 7 — Success metrics | [`docs/SUCCESS_METRICS.md`](docs/SUCCESS_METRICS.md) | Draft 2 (2026-12-26; survey values updated 2026-12-29 to n = 17): business metric spec, leading indicators LI-1…LI-7, output-quality metrics Q-1…Q-8, guardrails GR-1…GR-8, pilot plan; **survey baselines as labelled proxy (LI-7 11/17 = 64.7%; LI-3 6/17 = 35.3%)**; LI-1/2/4/6 still unknown |
| Part 8 — Risks & mitigations | [`docs/RISKS_AND_MITIGATIONS.md`](docs/RISKS_AND_MITIGATIONS.md) | Draft 1 (2026-12-26): 14 risks R1–R14 with likelihood/impact, mitigations and status; includes the observed live misread and evidence-honesty risks |
| Part 1 — Discovery Engine 1-slide explanation | [`docs/PART_1_ENGINE_SLIDE.md`](docs/PART_1_ENGINE_SLIDE.md) | Draft slide copy + speaker notes + fact-check table; **engine live at <https://splitwise-discovery-engine.onrender.com/>** ([verification log](docs/ENGINE_LIVE_VERIFICATION.md)); final slide layout in deck pending |
| Part 6 — 3-user test: moderator script + blank record sheet | [`docs/MVP_USER_TEST_SCRIPT.md`](docs/MVP_USER_TEST_SCRIPT.md) | **Ready to run (2026-12-28):** 20–25 min session script, consent + privacy rules, scoring definitions, pre-set success bars, one-page record sheet (U1–U6, no PII), roll-up table; **3-user test not yet run** |
| 10-slide deck outline `NL_Splitwise` | [`docs/DECK_OUTLINE.md`](docs/DECK_OUTLINE.md) | Draft 0 (2026-12-26; survey numbers updated 2026-12-29 to n = 17): slide-by-slide message titles, content, placeholders, QA checklist; survey numbers on slides 2/4/5/9/10; slides not yet built (3-user test pending) |
| **Status tracker — single source of truth (done / pending, updated after every task)** | [`docs/STATUS_TRACKER.md`](docs/STATUS_TRACKER.md) | Live document: Parts 1–8 status, deliverables & deck rules, ordered pending queue, honest-claims guard, change log |
| Public repo | <https://github.com/pranjalijvpatil154-source/splitwise-ai-discovery-engine> | Public; raw collector caches excluded via `.gitignore` |
| Primary research (survey and/or 5–6 interviews) | — | **Closed with available evidence (2026-12-29): survey 17 responses (updated from 13) + 2 unique interviews (of 5–6 planned; no more people available; brief allows survey *and/or* interviews)** — limits stated in `PRIMARY_RESEARCH_RESULTS.md` and `INTERVIEW_RESULTS.md` |
| 10-slide PDF deck `NL_Splitwise` | — | Not started |

---

## Quick start

Requirements: **Python 3.10+** (developed and tested on Python 3.12.2). No third-party packages, no build step, no network access needed at runtime.

On Windows the launcher is `py`; elsewhere use `python` or `python3`.

```powershell
cd C:\Users\lenov\OneDrive\Desktop\shared-expense-discovery-engine
py app.py
```

Open <http://127.0.0.1:8000/>.

Options:

```powershell
py app.py --port 8010        # another port
py app.py --host 127.0.0.1   # default; local only
py app.py --db path\to.db    # another SQLite file
py app.py --reset            # wipe the database, reload seed corpus, then start
```

`--reset` deletes the database and reloads the seed corpus **and then starts the server** (stop it with Ctrl+C). The shipped `data/engine.db` starts from a clean reset: the 66-item seed corpus from 28 public sources plus one bundled benchmark evaluation (id 1). Evidence you add through the app (comments, spreadsheets, batches, public URLs) and your review edits are stored in that same local file until you run `--reset`. The optional bundled benchmark is kept on disk as provenance: `data/seed_corpus.json`, `data/benchmark.json`, `data/_fetch_cache/` (raw public API responses) and `data/_bench_comments.json`.

### Tests

```powershell
py -m unittest discover -s tests -v
```

**257 stdlib `unittest` tests, all passing** (~55 s; no network, no live key needed):

| Files | Tests | Covers |
|---|---|---|
| `tests/test_*.py` (engine, excluding `test_mvp*`) | 126 | analyzer, benchmark evaluator, ingestion (with mocked public-page fetches), Excel / CSV parsing and upload ingestion / evaluation, the engine HTTP API against a real threaded server (including the read-only `/api/golden-set` endpoint), the LLM validation layer (monkeypatched provider), pattern discovery and the report |
| `tests/test_mvp.py` | 75 | ClearBy guardrails, money, clearing norms, schema validation, ledger, demo parser, prompts, config and demo service |
| `tests/test_mvp_providers.py` | 16 | ClearBy live-LLM adapters against a local fake OpenAI-compatible / Gemini server (success, one repair retry, rejection, failures, key scrubbing) |
| `tests/test_mvp_http.py` | 40 | ClearBy's real HTTP server: static security headers/CSP, API routes, PII rejection, answer application, malformed requests, live mode over HTTP with the fake LLM |

```powershell
# ClearBy only (131 tests, ~20 s)
py -m unittest tests.test_mvp tests.test_mvp_providers tests.test_mvp_http
```

PowerShell may print a `NativeCommandError` wrapper because `unittest` writes to stderr; `Ran 257 tests ... OK` means every test passed.

---

## What is in the box

- **Seed corpus** — 28 public sources and 66 evidence items: Hacker News threads (10 sources), Reddit excerpts from public search results (10), Apple App Store review feeds for Splitwise (US/India/UK), Tricount and Settle Up (5), Splitwise product documentation (2) and one public UX case study. See [`docs/SOURCES.md`](docs/SOURCES.md).
- **Held-out quality benchmark** — 22 real public comments and reviews with author labels for timing, evidence type and themes (10 clear, 5 ambiguous, 7 adversarial). It is kept out of the seed corpus.
- **Deterministic analyzer** — the always-on, inspectable rule engine. Every label carries the verbatim quote or cue that produced it and a `*_basis` explanation; when nothing supports a timing label it returns `unclear` rather than guessing.
- **Optional LLM refinement** — off by default. When configured, the LLM is treated as an *untrusted proposal*: enums are validated, timing can only change away from a deterministic `unclear`, every quote must be verbatim, and any failure falls back to the deterministic result. Keys never reach the browser.
- **Local SQLite database** — `data/engine.db`, with a snapshot of the automatic analysis in `auto_json` for every item so human validation never destroys the machine output.
- **Single-page web UI (7 modes)** — `web/index.html`, `web/app.js` and `web/styles.css`; no external assets, no CDN, no telemetry; CSP `default-src 'self'`. The earlier full workbench UI is archived in `legacy/web-full/` and is not served.
- **Golden-set artefacts** — `data/research_golden_set.json` (22 author-confirmed items), `data/golden_set_results.json` (frozen-analyzer evaluation, served read-only by `GET /api/golden-set`) and `docs/GOLDEN_SET_EVALUATION.md`.

### Optional LLM configuration

The app runs fully without any provider. To enable validated LLM refinement for newly ingested items and evaluation runs requested with `use_llm`, set environment variables before starting:

| Provider | Variables |
|---|---|
| OpenAI-compatible | `OPENAI_API_KEY` (required), `OPENAI_MODEL` (default `gpt-4o-mini`), `OPENAI_BASE_URL` (default `https://api.openai.com/v1`) |
| Google Gemini | `GEMINI_API_KEY` or `GOOGLE_API_KEY` (required), `GEMINI_MODEL` (default `gemini-3.5-flash-lite`) |
| Selection | `LLM_PROVIDER=openai\|gemini\|auto`; `LLM_ENABLED=0` disables the layer |

The provider status shown in the UI/API never includes the key. **No live LLM calls were exercised in this environment** (no key was configured); the validation/fallback logic is covered by tests with a fake provider.

---

## The seven modes in detail (full engine API)

> This section documents the capabilities of the full engine API and the archived workbench (`legacy/web-full/`). The shipped 7-mode UI exposes only the screens listed in the table at the top; items marked “tab”, “drawer”, “upload” or “custom set” are available through the API and tests but not in the trimmed UI.

### 1. Evidence ingestion
- **Comment** — paste text with a required public source URL plus optional platform, title, external ID, discussion ID, author handle (hashed immediately, never stored raw), `independent_experience` flag and `source_type`. Returns `201` with the new evidence ID, or `200` with `duplicate: true` when an identical item already exists.
- **Excel / CSV upload** — the **Excel / CSV upload** tab on `#/ingest` accepts `.xlsx`, `.xlsm`, `.csv` or `.tsv` files and ingests every valid data row as one evidence item, so several excerpts can be checked in one upload. The first worksheet's first non-empty row is the header; matching is case-insensitive and accepts common aliases (for example `excerpt`/`comment` for `text`, `source_url`/`link` for `url`). Supported columns: `text` (required), `url` (required per row unless a default URL is entered), `title`, `platform`, `source_type`, `source_id`, `discussion_id`, `external_id`, `author`, `independent_experience`, `context_note`, `allow_llm`, `published_date`, `source_notes`. Blank cells fall back to the defaults set in the form; unknown columns are ignored and listed. Boolean cells accept `true`/`false`, `yes`/`no` or `1`/`0`; invalid values make that row an error. Each row is analysed and deduplicated like a batch item, and the result table shows row number, evidence ID, status, timing, evidence type, themes, excerpt and message. Templates: `GET /api/ingest/template?format=xlsx` or `?format=csv` (also linked in the form).
- **Batch** — up to 100 items per request; per-item errors are reported with their index without aborting valid items; duplicates are counted, not re-created.
- **Public URL** — the server fetches a public page (http/https only, standard ports 80/443, public hosts only, bounded size and timeout, text extracted and truncated for analysis) and stores it as a `public_url` source with one evidence item. Private/loopback/link-local hosts and non-standard ports are rejected. If your machine cannot verify the site's TLS certificate, the request fails cleanly with an explanatory error.
- **Validation rules** — text length 8–12,000 characters; 2 MB request body limit; JSON object/array shapes validated; traceability URL required for every item; all public sources only.
- **Upload limits** — decoded file size at most 1 MB, at most 100 data rows per upload (and 1,000 non-blank rows / 60 columns read from a sheet as a parser safety cap); first worksheet only; legacy `.xls` is rejected with a message to save as `.xlsx` or `.csv`; workbooks containing DTD/entity declarations or oversized XML are rejected. Files are sent as a JSON envelope `{ "filename": "...", "content_base64": "..." }`, which is why the request body limit stays 2 MB.

### 2. Evidence classification
Each item is labelled on:
- **Settlement timing** — `fast` (0–1 day), `within_7` (2–7 days inclusive), `after_7` (8+ days), `periodic` (intentional recurring rhythm), `unclear` (no duration, range crossing seven days, or timing about something else).
- **Evidence type** — `first_hand_experience`, `commenter_experience`, `advice`, `opinion`, `product_documentation`, `secondary_research`, `unknown`.
- **Behavioural themes** (multi-label) — social discomfort, cash-flow constraints, forgetfulness, disagreements, incorrect expense records, group expectations, trust and accountability, convenience and fewer transfers, product friction.
- **Ecosystem methods** (38 detectors across 4 groups: 20 app, 7 payment rail, 5 coordination-channel and 6 manual/norm detectors) — apps (Splitwise, Tricount, Settle Up, Venmo, Google Pay, PhonePe, Paytm, …), payment rails (UPI, bank transfer, cash, card, …), coordination channels (WhatsApp, email, group chat, …) and manual tracking (spreadsheets, Excel, paper, turn-taking, …).
- **Role and segment** — who the speaker is (payer, person who owes, recipient, unknown) and the relationship context (friends, roommates, couples, families, colleagues, travel groups, unknown).
- **Cautious flags** — `unsettled`, `vague_delay`, `explicit_reason`, `workaround`, `actual_behaviour`. `explicit_reason` is a verbatim causal clause if present, not a validated cause.

Payout, withdrawal, refund and frozen-account delays are classified by the stated delay itself and are never described as a debtor paying late. Delayed payment is never treated as unwillingness to pay.

### 3. Pattern discovery
`GET /api/patterns` and the Patterns page compute:
- **Theme patterns** — support units, evidence items, first-hand units, source count, evidence strength, timing mix, methods mentioned, example quotes, counter-examples/nuance and unanswered questions for each theme.
- **Outcome patterns** — what is linked to fast, within-seven-day, after-seven-day, periodic and unclear outcomes.
- **Timing distribution** — by evidence item and by support unit, with a visible "unclear" bucket.
- **Landscape** — evidence types, segments, roles and method mentions.
- **Contradictions and nuance, caveats** — computed lists of conflicting or limiting evidence.

**Support counting:** each discussion contributes at most one unit unless an item is confirmed `independent_experience=true`, in which case it counts individually (and never twice for the same author/external ID). Multiple comments from one thread are never silently treated as independent users. Seed corpus: 66 items → 65 support units across 44 discussions.

### 4. Opportunity analysis
Nine opportunity hypotheses (`OPP-<theme>`) are ranked by a weighted index: support 20%, analyst-hypothesised impact 15%, relevance to seven-day full settlement 25%, evidence quality 20%, and product influenceability under the fixed constraints 20%. Only the support count and evidence-quality score are computed from the corpus; impact, relevance and influenceability are explicitly labelled analyst judgements. Every opportunity is tagged `unvalidated_hypothesis` and carries a constraint check (no automated debtor reminders/nudges, no incentives/rewards/gamification, no UPI/payment-mechanism changes).

### 5. Evidence validation
The review drawer on the Evidence page edits the **final** label (timing, evidence type, themes, role, segment, independent-experience flag, reviewer note). The automatic output stays intact in `auto_json`; `POST /api/evidence/<id>/reset` restores automatic labels and clears the human-validation flag. Reset restores the automatic timing, evidence type, themes, role, segment and bases; it does not alter the separately stored `methods` list. The source excerpt itself can never be edited.

### 6. AI quality evaluation
- **Bundled benchmark** — 22 held-out examples; run from the Quality page or `POST /api/evaluation/benchmark`. Each run is persisted with per-example outcomes.
- **Custom sets** — paste a JSON array of examples (or use the Quality page form) with `gold` labels: `[{ "text": "...", "gold": { "timing_category": "...", "evidence_type": "...", "themes": [...] } }]`. Accepts up to 100 examples per run; ~20 is the intended size.
- **Excel / CSV labelled examples** — on `#/quality` → **Custom labelled set** → *Or upload an Excel / CSV file of labelled examples*, upload `.xlsx`/`.xlsm`/`.csv`/`.tsv` with one example per row. Required columns: `text`, `timing_category`, `evidence_type`. Optional: `id` (blank IDs are auto-assigned `X01`, `X02`, … skipping explicit IDs; duplicate explicit IDs are row errors), `themes` (split on `,`, `;` or newlines), `timing_rationale`, `evidence_type_rationale`, `theme_rationale`, `difficulty`, `notes`, `source_url`/`url`, `platform`, `title`, `source_type`, `source_key`, `published_date`, `external_id`. Invalid rows are skipped and listed with their spreadsheet row numbers (`upload.row_errors`); the remaining valid rows are evaluated together as one persisted custom run in the isolated in-memory database. A file with no valid rows returns `400` and saves nothing; missing required columns are rejected up front. Templates: `GET /api/evaluation/template?format=xlsx` or `?format=csv`. Same 1 MB / 100-row limits as ingestion uploads.
- **Outcomes** — per example: `agreement` (timing, evidence type and theme set all exact), `partial` (timing agrees but evidence type and/or theme set differ), `disagreement` (timing differs), `error` (analysis failed). Errors outrank disagreements, which outrank partials.
- **Outputs** — agreements / partials / disagreements / errors, timing accuracy, evidence-type accuracy, exact theme-set accuracy, all-three-field agreement, Wilson 95% intervals, theme overlap, correction cards for mismatches and a library of 10 instruction improvements (`II-01` … `II-10`) with the benchmark examples that motivate each.

> **Disclosure that applies everywhere the 22/22 result appears:** the bundled benchmark was inspected while the deterministic rules were being developed, and labels are from a single labeler. The current 22/22 agreement (22 agreement / 0 partial / 0 disagreement / 0 errors) is therefore a **development-set, upper-bound result**, not a clean unseen test score. See [`docs/QUALITY_EVALUATION.md`](docs/QUALITY_EVALUATION.md).

### 7. Research reporting
`GET /api/report` returns a structured payload of 8 sections and 2 appendices; `GET /api/report.md` returns the rendered Markdown; `GET /api/export` returns a single machine-readable JSON export of sources, evidence, patterns, opportunities, evaluation runs and the report. Every block is labelled as `direct_evidence`, `ai_interpretation`, `unvalidated_hypothesis` or `method`.

The eight sections are: Executive Summary; Research Objective, Scope & Method; Evidence Base & Source Ledger; Ecosystem & Method Landscape; Behavioural Themes & Pattern Analysis; Settlement Timing Findings; Opportunity Hypotheses & Prioritisation; AI Quality Evaluation, Limitations & Next Research. Appendices: A. Source ledger; B. Evidence ledger.

**Section 8 always reports the latest *bundled benchmark* evaluation**, never a custom run; custom runs never overwrite the report score. If no bundled run has been saved yet, the report runs it transiently (without saving) so the section is still populated.

A generated copy of the report on the clean database is in [`docs/SAMPLE_REPORT.md`](docs/SAMPLE_REPORT.md).

---

## ClearBy — the AI-native MVP prototype

**One line:** paste a messy group-expense note, pick your group's own clearing norm, and get a **clarity card** — what the note says, what is still unclear, what ClearBy assumed, exact paise balances, and the date your group would normally clear up by.

ClearBy is the "deployed AI-native MVP" piece of the submission, grounded in the research findings ([`docs/RESEARCH_FINDINGS_INITIAL.md`](docs/RESEARCH_FINDINGS_INITIAL.md): KF1–KF8, §6 constraint tension, §7 Splitwise MVP grounding, H1–H12). It targets the **recurring payer/tracker** in flatmate, friends and trip groups. It exists to make *who owes what* unambiguous before payment — not to move money or chase anyone.

```powershell
py mvp\app.py                  # http://127.0.0.1:8030/
py mvp\app.py --port 8040      # another port
```

The full design, run and deployment notes are in **[`mvp/README.md`](mvp/README.md)**. In brief:

- **AI-native flow:** note → guardrails (20–8,000 chars, PII screen) → one long-lived system prompt (`clearby-1.1`) + a per-request user message with nonce-tagged data blocks and the full JSON schema → prompted LLM (OpenAI-compatible or Gemini, temperature 0, JSON mode) → strict validation (verbatim quote grounding, money as integer paise, exact share sums, PII in output, enum and list limits) → **one** repair attempt with the exact errors → if it still fails, an `unverified` card with **no balances** → deterministic ledger in integer paise (balances, greedy netting, audit checks) → clarity card.
- **The model never does arithmetic or dates:** balances and netting are computed in `mvp/ledger.py` / `mvp/money.py`; calendar dates in `mvp/clearing.py` (IST) from the group's chosen norm (`none`, `same_day`, `this_week`, `within_7`, `month_end`, `salary_day`, `custom`). The 7-day mark is shown as the study's yardstick, never imposed as a deadline.
- **Ambiguity is surfaced, not guessed:** missing participants give a provisional split plus an open question with 2–5 options (and a free-text field); a missing payer is shown but not counted; every provisional assumption, warning, left-out personal line and quote is visible on the card.
- **Constraints honoured by construction:** no reminders/nudges/messages to anyone, no money movement, no UPI links or payment credentials, no incentives/gamification, no accounts, no database, no cookies or browser storage, no request-body logging. The note is sent to an LLM provider only when a live key is configured.
- **Offline demo fallback:** with no LLM key the app runs a clearly-labelled **rule-based demo parser** ("Demo parser (offline, not an LLM)") so the flow can still be tried end to end; it is *not* the AI-native path and only reads one expense per line in fixed patterns.
- **Live LLM configuration:** `MVP_OPENAI_API_KEY` (+ optional `MVP_OPENAI_MODEL`, `MVP_OPENAI_BASE_URL`) or `MVP_GEMINI_API_KEY` / `GEMINI_API_KEY` (+ optional `MVP_GEMINI_MODEL`, default `gemini-3.5-flash-lite` — the earlier default `gemini-2.0-flash` is shut down), `MVP_PROVIDER=auto|openai|gemini|demo`, `MVP_LLM_TIMEOUT`. Output tokens are capped at 8,192. Keys are never logged, returned or embedded in errors (provider errors are scrubbed of any key echo).
- **Status — read this before citing ClearBy:** the code and 131 tests are complete, and the MVP is **publicly deployed** at <https://clearby-mvp.onrender.com/> with a **live Google Gemini key** (`gemini-3.5-flash-lite`, prompt `clearby-1.1`). The live path was verified on 2026-12-26 on the built-in samples, one synthetic note, a typed answer and a PII note ([`docs/MVP_LIVE_VERIFICATION.md`](docs/MVP_LIVE_VERIFICATION.md)): the pill reads "Live LLM · gemini-3.5-flash-lite", simple and sample notes give the expected balances, and no key leaks. One live run misread "all except D" and dropped a member (not caught by the arithmetic checks); the prompt was clarified to `clearby-1.1` and the misread did not recur in 3 re-runs. One transient provider error (HTTP 502) occurred in 16 rapid calls and a retry succeeded. The **3-user target-segment test has not been run** — do not describe ClearBy as user-tested, and do not claim live accuracy beyond these checks.

---

## AI Evidence Log (submission artefact)

[`site/index.html`](site/index.html) (identical to `site/evidence-log.html`) is a single self-contained static HTML page — no JavaScript, no external assets, colour-blind-safe with text badges — generated by `py -X utf8 scripts\build_evidence_log.py`. It contains the source/volume ledger, golden-set design and per-item results (with the AI-drafted-then-author-confirmed disclosure), the three corrected AI-output cards (G18/G19/G20), and links to public sources. **It is publicly hosted at <https://pranjalijvpatil154-source.github.io/splitwise-ai-discovery-engine/>** via GitHub Pages (`.github/workflows/pages.yml`; every push touching `site/**` redeploys it). The live page was verified byte-identical to the local `site/index.html` (174,263 bytes).

---

## HTTP API

All API responses are JSON unless noted. Errors use `{"error": "..."}` with a matching 4xx status; `405` responses include an `Allow` header. The API binds to `127.0.0.1` by default and has no authentication — it is a local research tool.

Routes called by the shipped 7-mode UI: `GET /api/health`, `GET /api/meta`, `GET /api/evidence`, `PATCH /api/evidence/<id>`, `POST /api/evidence/<id>/reset`, `GET /api/patterns`, `GET /api/opportunities`, `POST /api/ingest/comment`, `GET /api/golden-set`, `GET /api/report`, `GET /api/report.md`. Everything else in the table belongs to the full workbench API (kept for tests, scripts and the archived UI).

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | Liveness, counts, provider status (never keys) |
| GET | `/api/meta` | Categories, themes, evidence types, roles, segments, source types, limits, benchmark info, constraints |
| GET | `/api/dashboard` | Overview aggregates and top opportunity cards (archived UI only) |
| GET | `/api/evidence` | Filterable list (`timing`, `theme`, `segment`, `evidence_type`, `source_id`, `q`, `human_only`) |
| GET | `/api/evidence/<id>` | One evidence item, its source and `auto_json` |
| PATCH | `/api/evidence/<id>` | Human validation edit of final labels |
| POST | `/api/evidence/<id>/reset` | Restore automatic labels from `auto_json` |
| GET | `/api/sources` | Source ledger with linked evidence IDs (archived UI only) |
| GET | `/api/patterns` | Theme patterns, outcome patterns, timing, landscape, caveats |
| GET | `/api/opportunities` | Ranked opportunity hypotheses, scoring rubric and disclaimer |
| GET | `/api/golden-set` | Read-only author-confirmed 22-item golden-set evaluation (`data/golden_set_results.json`); 404 if not generated |
| GET | `/api/evaluation` | Latest evaluation (any), latest bundled benchmark, benchmark info, history, provider |
| POST | `/api/evaluation` | Alias for a custom evaluation |
| POST | `/api/evaluation/benchmark` | Run (and persist) the bundled 22-item benchmark; body `{ "use_llm": false }` optional |
| POST | `/api/evaluation/custom` | Evaluate custom human-labelled examples; body `{ "examples": [...], "labeler": "Name" }` |
| POST | `/api/evaluation/custom/spreadsheet` | Evaluate custom labelled examples from an uploaded file; body `{ "filename": "labels.xlsx", "content_base64": "...", "labeler": "Name", "use_llm": false }` |
| GET | `/api/evaluation/template` | Download the labelled-examples template (`?format=xlsx` default, or `csv`) |
| GET | `/api/report` | Report payload (add `?download=1` for attachment) |
| GET | `/api/report.md` | Rendered Markdown report (inline; `?download=1` for attachment) |
| GET | `/api/export` | Full machine-readable JSON export download |
| POST | `/api/ingest/comment` | Ingest one item |
| POST | `/api/ingest/batch` | Ingest up to 100 items (`{"items":[...]}` or a top-level array) |
| POST | `/api/ingest/spreadsheet` | Ingest an uploaded Excel / CSV file; body `{ "filename": "comments.xlsx", "content_base64": "...", "defaults": { "url": "...", "independent_experience": false, "allow_llm": false } }` |
| GET | `/api/ingest/template` | Download the evidence-upload template (`?format=xlsx` default, or `csv`) |
| POST | `/api/ingest/url` | Fetch and ingest one public web page (`{"url": "...", "allow_llm": false}`) |

Example custom evaluation body (about 20 such examples is the intended use):

```json
{
  "labeler": "Research team, round 1",
  "examples": [
    {"id": "C01", "text": "I paid him back the same day.", "gold": {"timing_category": "fast", "evidence_type": "first_hand_experience", "themes": []}},
    {"id": "C02", "text": "It took about ten days for everyone to pay.", "gold": {"timing_category": "after_7", "evidence_type": "first_hand_experience", "themes": []}}
  ]
}
```

---

## Project structure

```
shared-expense-discovery-engine/
├─ app.py                    entry point (py app.py)
├─ engine/
│  ├─ config.py              categories, themes, themes stories, methods, weights, constraints
│  ├─ analyzer.py            deterministic classifier: timing, evidence type, themes, methods, reason
│  ├─ llm.py                 optional OpenAI-compatible / Gemini proposal + strict validation & fallback
│  ├─ ingestion.py           comment / spreadsheet / batch / public-URL ingestion, validation, dedupe
│  ├─ spreadsheet.py         stdlib .xlsx / .csv parser, column mapping, upload templates
│  ├─ db.py                  SQLite schema, CRUD, human validation, reset to auto
│  ├─ seed.py                seed loader
│  ├─ patterns.py            pattern discovery, support counting, landscape, caveats
│  ├─ opportunities.py       weighted opportunity hypotheses, rubric, constraint checks
│  ├─ evaluation.py          benchmark/custom evaluation, spreadsheet examples, metrics, instruction library
│  ├─ report.py              eight-section report payload, block model, Markdown renderer
│  ├─ server.py              stdlib ThreadingHTTPServer, JSON API, static serving, CLI
│  └─ utils.py               normalisation, hashing, time helpers
├─ web/                       submission-facing 7-mode UI (served by app.py)
│  ├─ index.html             shell with the seven-mode navigation
│  ├─ app.js                 hash-routed SPA (#/ingest, #/classify, #/patterns, #/opportunities, #/validate, #/quality, #/report)
│  ├─ styles.css             editorial theme, no external assets
│  └─ favicon.svg
├─ legacy/web-full/          archived full workbench UI (NOT served): index.html, app.js, styles.css
├─ mvp/                       ClearBy AI-native MVP (py mvp/app.py; docs in mvp/README.md)
│  ├─ app.py                 entry point (py mvp/app.py)
│  ├─ server.py              ThreadingHTTPServer, static allowlist, API routes, security headers, CLI
│  ├─ service.py             extract_card(): guardrails → clearing → LLM/demo → validate/repair → ledger → card
│  ├─ config.py              env resolution, limits, public reader mode, disclaimers, privacy notes
│  ├─ guardrails.py          note/answer cleaning, length limits, PII screening (never echoes matches)
│  ├─ prompts.py             SYSTEM_PROMPT (clearby-1.1), nonce-tagged context blocks, repair prompt, SHA-256
│  ├─ schema.py              EXTRACTION_SCHEMA, strict JSON parsing, validate_extraction, link_questions
│  ├─ providers.py           OpenAI-compatible + Gemini adapters, error mapping, API-key scrubbing
│  ├─ demo_parser.py         offline rule-based line parser (clearly labelled, not an LLM)
│  ├─ money.py               integer-paise parsing/formatting, exact equal and weighted allocation
│  ├─ ledger.py              balances, greedy netting, pending items, audit checks
│  ├─ clearing.py            clearing norms → clear-by date in IST
│  ├─ samples.py             four sample notes served in /api/meta
│  ├─ README.md              ClearBy design, run/deploy notes, API, demo-parser limits, test plan
│  └─ static/                index.html, styles.css, app.js, favicon.svg (no inline script/style, no storage)
├─ site/                      AI Evidence Log (static, single file, no JS):
│  ├─ index.html             = evidence-log.html (built by scripts/build_evidence_log.py)
│  └─ evidence-log.html      identical bytes to index.html
├─ data/
│  ├─ engine.db              clean local database (66 evidence, 28 sources, bundled evaluation id 1)
│  ├─ seed_corpus.json       seed sources + evidence (provenance copy)
│  ├─ benchmark.json         22 held-out labelled examples
│  ├─ _fetch_cache/          cached public API responses used by the build scripts
│  ├─ _bench_comments.json   held-out HN comment pool used by scripts/build_benchmark.py
│  ├─ research_corpus.json   real public-evidence corpus: 73 sources / 2,229 items (all three products)
│  ├─ research_manifest.json raw vs included counts by source key, date range
│  ├─ research_corpus.csv    flat 25-column CSV export (kept for compatibility)
│  ├─ research_tables.xlsx   per-family workbook (different columns per source family) + Schema + synthesis sheets
│  ├─ research_tables/       the same tables as separate CSVs (00_sources … 08_part1_questions)
│  ├─ research_cache/        cached raw collector inputs; Reddit captures are sanitised (hashed authors)
│  ├─ research_golden_set.json  Splitwise golden set v1.0: 22 items (13 stratified-random + 9 targeted), AI-drafted labels confirmed as drafted by the author 2026-12-25
│  └─ golden_set_results.json   frozen-analyzer evaluation on the golden set (author-confirmed labels; not persisted)
├─ scripts/
│  ├─ build_seed.py          development-time seed builder (network only when run)
│  ├─ build_benchmark.py     development-time benchmark builder
│  ├─ collect_research.py    public-source collector, screener, sanitiser and corpus builder
│  ├─ research_tables.py     builds the research workbook/CSVs and docs/RESEARCH_TABLES.md (no network)
│  ├─ build_golden_set.py    builds data/research_golden_set.json; replays/asserts the seeded random draw
│  ├─ evaluate_golden_set.py runs the frozen analyzer on the golden set; writes results JSON + evaluation report + review sheet
│  └─ build_evidence_log.py  builds the static AI Evidence Log (site/index.html + site/evidence-log.html)
├─ tests/                    257 stdlib unittest tests:
│  ├─ test_*.py (engine)     126 engine tests
│  ├─ test_mvp.py            75 ClearBy core tests
│  ├─ test_mvp_providers.py  16 ClearBy live-LLM adapter tests (local fake provider)
│  └─ test_mvp_http.py       40 ClearBy HTTP/static-server tests (incl. live mode over HTTP)
└─ docs/
   ├─ METHODOLOGY.md         definitions, counting rules, scoring, ingestion, threats to validity
   ├─ SOURCES.md             source and benchmark ledger with URLs
   ├─ QUALITY_EVALUATION.md  benchmark, results, disclosure, limitations, pre/post log
   ├─ SAMPLE_REPORT.md       report output on the clean database
   ├─ RESEARCH_DATA.md       research corpus method, funnel, screening, privacy, bias register, source appendix
   ├─ RESEARCH_FINDINGS_INITIAL.md  initial findings KF1–KF8, Part 1 answers, constraint tension, hypotheses H1–H12
   ├─ RESEARCH_TABLES.md     schemas, counts, samples and synthesis tables for the tabular datasets
   ├─ GOLDEN_SET_EVALUATION.md  golden-set design, results, rejected/corrected AI-output cards, review flags and resolutions
   └─ GOLDEN_SET_REVIEW_SHEET.md  22-row review record: labels as confirmed by the author on 2026-12-25
```

## Real-data research corpus (kept separate from the demo seed)

`data/seed_corpus.json` / `data/engine.db` remain the small demo seed (66 items / 28 sources) used by the app and its bundled evaluation. The public-evidence research corpus lives in its own files (`data/research_corpus.json`, `data/research_manifest.json`, `data/research_tables.xlsx`, `data/research_tables/*.csv`) and is **not** loaded into `engine.db`.

- **Collection:** public India App Store / Google Play reviews (Splitwise, Google Pay, PhonePe), logged-out Reddit threads in Indian communities, YouTube top-level comments and Indian news/competitor blog paragraphs. No logged-in pages, no app scraping.
- **Scale:** 9,080 raw items fetched/captured → 2,229 evidence items from 73 sources (59 contributing), dated 2017-09-27 → 2026-12-23; convenience sample, not representative.
- **Tabs:** each source family has its own schema because the families share no common columns — `App Reviews` (store, rating, review title, app version…), `Reddit Posts`, `Reddit Comments` (subreddit, depth…), `YouTube Comments` (video id/title, relative date…), `Articles` (platform, paragraph order, secondary tier), plus `Sources`, a union `All Evidence` sheet, `Key Findings` (KF1–KF8) and `Part 1 Questions` (Q1–Q9).
- **Rebuild:** `py scripts\collect_research.py build` (corpus from cache) then `py scripts\research_tables.py` (tables from corpus). Openpyxl is needed only for the XLSX workbook; CSV tables still build without it.
- **Read first:** convenience/self-selected sample; no settlement rates, product shares or causal claims. `adjacent` Splitwise reviews are logging/monetisation friction only; articles are secondary sources; `RS068` and `RS023` are non-India context only and excluded from India-specific claims. See `docs/RESEARCH_DATA.md` §7.

## Splitwise golden set (author-confirmed labels)

Product is locked to **Splitwise** (2026-12-25). The golden set is the hold-out quality check on real Splitwise-scoped public evidence, separate from the seed benchmark.

- **Design:** 22 items = **13 stratified-random** (seed `SPLITWISE-GOLDEN-2026-12-25`; strata `review_core` 5, `review_adjacent` 1, `reddit_core` 5, `youtube` 1, `news` 1) + **9 targeted** items covering timing classes the random draw did not contain (`fast` 1, `within_7` 2, `periodic` 2, `after_7` 2) plus adversarial decoys (negated "immediately", logging lag, payout legs spanning 7 days). Every item carries verbatim text, source URL and provenance (`data/research_golden_set.json`).
- **Status — author-confirmed (v1.0):** the 22 labels were **AI-drafted** from the verbatim text, then reviewed and **confirmed as drafted by the study author on 2026-12-25** (all 22 items, no label changes; `label_source = author_confirmed_ai_drafts`, `author_verified = true`, `author_verified_at = 2026-12-25T12:29:52+00:00`). Single labeler, no independent second annotator, not blind hand-labelling from scratch — state that whenever the numbers are quoted. Review record: [`docs/GOLDEN_SET_REVIEW_SHEET.md`](docs/GOLDEN_SET_REVIEW_SHEET.md).
- **Result (frozen deterministic analyzer, no LLM, not tuned on the set):** timing agreement 19/22 (86.4%: random 13/13, targeted 6/9), evidence type 15/22 (68.2%), theme sets 10/22 (45.5%); outcomes 6 agreement / 13 partial / 3 disagreement / 0 error; macro theme Jaccard 48.5%; theme micro precision 61.5% / recall 34.8% / F1 44.4%. The 13 random items are all `unclear` timing; the three timing disagreements (G18 `periodically`, G19 `few weeks / months / >1 year`, G20 `next month / salary`) are the rejected/corrected AI-output cards for the Evidence Log.
- **Read:** [`docs/GOLDEN_SET_EVALUATION.md`](docs/GOLDEN_SET_EVALUATION.md) (design, per-item results, review flags and how the author resolved them, disclosure); machine-readable: `data/golden_set_results.json`.
- **Rebuild / re-run:** `py scripts\build_golden_set.py` then `py scripts\evaluate_golden_set.py` (no network, no LLM key, no `engine.db` writes). Any later label or analyzer change must be logged as a before/after revision, like the benchmark's B16 note.

## Constraints honored

- No automated debtor reminders or nudges.
- No monetary incentives, rewards or gamification.
- No changes to UPI or payment mechanisms.
- No private, logged-in or paywalled sources; no exposure of personal financial information; raw author handles never stored.
- Every finding carries traceable source IDs/URLs; direct evidence, AI interpretation and unvalidated hypotheses are separated; unsupported fields are `unknown`/`unclear`, never invented.
- No claim that public feedback represents a market or that delayed payment means unwillingness to pay.

## Known limitations (short list)

- Public feedback is self-selected and convenience-sampled; there is no denominator, so no settlement *rate* can be computed. Timing is `unclear` for 52 of 66 seed items.
- The 22/22 benchmark agreement is a development-set upper bound (single labeler, benchmark inspected during rule development). The pre-fix log and the full disclosure are in [`docs/QUALITY_EVALUATION.md`](docs/QUALITY_EVALUATION.md).
- The Splitwise golden-set results (19/22 timing, 15/22 evidence type, 10/22 theme sets, 0 errors on 22 items) use **AI-drafted labels confirmed as drafted by the study author on 2026-12-25** (single labeler, no independent second annotator, no inter-annotator agreement); 13/22 are one random draw (all `unclear` timing) and 9/22 are targeted (not random). Small n — descriptive only, no population-accuracy claim. See [`docs/GOLDEN_SET_EVALUATION.md`](docs/GOLDEN_SET_EVALUATION.md).
- The deterministic analyzer uses transparent cues and is not a general-purpose NLP model: themes are not negation-aware, some arbitrary non-obvious phrasings miscode, role is `unknown` for most items (51 of 66 evidence items), and `explicit_reason` is a verbatim clause rather than a validated cause.
- Live LLM calls were not exercised when the prototype was built (no key configured); the validation and fallback path is tested with a fake provider, and the hosted ClearBy path was verified live on 2026-12-26 on built-in sample notes only (see [`docs/MVP_LIVE_VERIFICATION.md`](docs/MVP_LIVE_VERIFICATION.md)). Live output varies between calls; one run misread a split before prompt `clearby-1.1`, and three re-runs after it were correct. Engine and ClearBy both default to `gemini-3.5-flash-lite` because `gemini-2.0-flash` is shut down.
- The hosted ClearBy service (Render free plan) sleeps after ~15 minutes idle; the first visit then takes ~30–60 seconds.
- Public-URL fetching depends on the target site's availability and the local TLS trust store; a certificate failure is reported to the user and creates nothing.
- Spreadsheet uploads read the **first worksheet only**; legacy `.xls` and `.xlsb` files are not supported (save as `.xlsx` or `.csv`); each file is limited to 1 MB and 100 data rows (parser safety cap 1,000 non-blank rows / 60 columns); formulas are read as their cached values, so a workbook that was never opened in a spreadsheet app may show empty formula cells.
- This is a local, unauthenticated research tool, not a production multi-user service.
- The shipped UI is the trimmed 7-mode build. Spreadsheet / batch / public-URL ingestion and custom labelled-set evaluation are available only through the full engine API and are not exposed in the UI. The `/api/golden-set` evaluation is a frozen, development-time artefact and is not written to `engine.db`.

More detail: [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md) · [`docs/QUALITY_EVALUATION.md`](docs/QUALITY_EVALUATION.md) · [`docs/SOURCES.md`](docs/SOURCES.md) · [`docs/SAMPLE_REPORT.md`](docs/SAMPLE_REPORT.md)

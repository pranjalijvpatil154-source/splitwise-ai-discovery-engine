# Research Data — Public Evidence Corpus (India Shared-Expense Study)

**Status:** built 2026-12-24. This is the real-data research corpus for the PM case, kept **separate** from the engine's demo data (`data/seed_corpus.json`, `data/engine.db`).
**Companion documents:** [`RESEARCH_FINDINGS_INITIAL.md`](RESEARCH_FINDINGS_INITIAL.md) (themes, quotes, interpretation, hypotheses); [`RESEARCH_TABLES.md`](RESEARCH_TABLES.md) (per-family tables, workbook and CSV schemas); [`GOLDEN_SET_EVALUATION.md`](GOLDEN_SET_EVALUATION.md) (Splitwise golden set drawn from this corpus — author-confirmed labels, results, rejected/corrected AI-output cards); [`GOLDEN_SET_REVIEW_SHEET.md`](GOLDEN_SET_REVIEW_SHEET.md) (22-row review record confirming the AI-drafted labels); [`METHODOLOGY.md`](METHODOLOGY.md) (how the engine itself works); [`QUALITY_EVALUATION.md`](QUALITY_EVALUATION.md) (engine evaluation).

> **Read this first.** The corpus is a *purposeful/convenience sample of public posts and secondary articles*. It is not a probability sample, not representative of Indian users, and cannot be used to estimate true settlement rates, product market share, or population-level behaviour. Its job is to generate and discipline hypotheses for primary research and to supply traceable, quotable evidence for the submission.

---

## 1. What was collected and why

The study covers shared expenses across **all three candidate products** (Splitwise, Google Pay, PhonePe) so that the product choice is made on evidence, not on convenience. Collection targeted the Part 1 discovery sources that were publicly accessible without logging in:

| Family | What was collected | Why |
|---|---|---|
| App-store reviews (India) | Apple App Store India RSS (most recent + most helpful) and Google Play India (newest + most relevant) reviews for Splitwise, Google Pay and PhonePe | In-product friction, feature gaps, split-group problems, logging/paywall complaints, long-run usage signals |
| Reddit (Indian communities) | 33 public threads with the rendered comments, across personal-finance, flatmate/roommate, relationship/couple, travel, campus/hostel, city and tech subreddits | First-hand narratives about what happens between logging and settling, social awkwardness, group norms, amounts |
| YouTube comments | Top-level public comments on 20 purposefully selected India-relevant how-to / explainer / review videos for Splitwise, Google Pay and PhonePe | User confusion, feature requests, failure modes around split groups and settlements |
| Indian articles / blogs | 2 Indian news articles (Mint, The Indian Express) and 12 product/competitor blogs (max 10 relevant paragraphs each) | Secondary context, product landscape, competitor claims — **not** first-hand evidence |

No logged-in pages, private communities, app-internal data, payment credentials, UPI IDs, bank details or screenshots were collected. See §7 for handling.

---

## 2. Corpus at a glance (final build)

| Measure | Value |
|---|---:|
| Raw items fetched / captured | **9,080** |
| Included evidence items | **2,229** |
| Sources in ledger | **73** |
| Sources contributing ≥1 included item | **59** |
| First-hand public items | **2,089** |
| Secondary-source items (articles/blogs) | **140** |
| Included date range | **2017-09-27 → 2026-12-23** (articles/reviews carry publication dates; YouTube dates are relative labels only) |
| Build date | 2026-12-24 |

### Included items by source type

| Source type | Items | Share | Notes |
|---|---:|---:|---|
| `app_store_review` | 1,819 | 81.6% | Splitwise 1,795 (536 Apple + 1,259 Play); Google Pay 19 (3 + 16); PhonePe 5 (3 + 2) |
| `forum_comment` | 226 | 10.1% | Reddit comments (rendered public pages) |
| `forum_thread` | 31 | 1.4% | Reddit original posts |
| `product_blog` | 120 | 5.4% | 12 competitor/product blogs, max 10 paragraphs each — `secondary_source` |
| `news_article` | 20 | 0.9% | Mint + Indian Express, 10 paragraphs each — `secondary_source` |
| `youtube_comment` | 13 | 0.6% | Top-level comments on 8 of 20 selected videos |

### Included items by evidence tier, relevance and product scope

| Dimension | Breakdown |
|---|---|
| Evidence tier | `first_hand_public` 2,089 · `secondary_source` 140 |
| Relevance | `core` 1,067 · `adjacent` 1,162 (adjacent = Splitwise app reviews about logging/paywall/feature friction, not necessarily settlement) |
| Product scope (mention-based, all evidence) | `splitwise` 1,900 · `product_agnostic` 278 · `gpay` 30 · `phonepe` 10 · `multi_product` 11 |

`product_scope` is assigned from product mentions, not topic: a Reddit comment saying "use Splitwise" is `splitwise`; a comment about splitting bills that names no product is `product_agnostic`. It is **not** a measure of which product people use.

### Splitwise app reviews: what the 1,795 actually look like

- Store mix: Google Play 1,259; Apple App Store India 536.
- Relevance: `core` 633, `adjacent` 1,162 (the Splitwise name is stripped before screening; see §6).
- Rating distribution (all 1,795): 1★ 886 (49.4%), 2★ 170, 3★ 117, 4★ 150, 5★ 472. The feed combines newest and most-relevant/most-helpful windows, so this is a **complaint-skewed, non-random** distribution, not Splitwise's India rating.
- Keyword presence (raw substring match, **not** hand-coded themes): `limit` 468 (26.1%), `free` 423 (23.6%), `subscription` 306 (17.0%), `group` 398 (22.2%), `trip` 229 (12.8%), `friend` 276 (15.4%), `ads` 164 (9.1%), `owe` 164 (9.1%), `settle` 142 (7.9%), `remind` 13 (0.7%), `roommate` 29 (1.6%), `flatmate` 9 (0.5%), `upi` 33 (1.8%).
- Reading: the Indian Splitwise review stream is dominated by **monetisation and entry-limit complaints** (daily entry cap, ads, Pro price), with a smaller stream of positive "trip/roommates made easy" reviews and specific balance/UI complaints. It says little directly about settlement timing, amounts or reminders — those questions are carried mainly by Reddit.

### Google Pay and PhonePe app reviews (after the stricter UPI screen)

Only **19 Google Pay** and **5 PhonePe** app reviews passed. They are dominated by:
- Google Pay: split groups vanishing from the home screen, having to remember the group name and search, pending splits getting buried, no central list/filter of groups, missing notifications when someone requests a split; one positive review about tracking an office team outing.
- PhonePe: requests for a manual "send reminder" button (notifications exist but are ignored), logging "advance" pool money, letting a member pay the merchant from the group, and consent/privacy before being added to a split group or sent a request.

These are **thin, recent and complaint-heavy** windows. They cannot support product-level prevalence or satisfaction comparisons.

### Reddit: what was captured

- 33 public threads; **31 contributed** items (257 items: 31 posts + 226 comments). RS057 (r/delhi) and RS071 (r/UPI) yielded no included items.
- Subreddits include r/personalfinanceindia, r/india, r/AskIndia, r/AskIndianMen, r/IndiaTech, r/IndiaTax, r/developersIndia, r/Btechtards, r/RelationshipIndia, r/IndianRelationships, r/TwoXIndia, r/indiasocial, r/Frugal_Ind, r/Chennai, r/Kochi, r/bangalore, r/gurgaon, r/vadodara, r/TravelBuddiesIndia, r/Travel_Hack and r/UPI.
- Best available capture per thread was kept (the largest valid download after expanding "more replies" on rendered pages): e.g., 53 comments for RS042 and RS044, 48 for RS051, 43 for RS045 and RS070, 42 for RS048, 39 for RS052, 38 for RS055, 35 for RS043.
- **Coverage is partial.** Each capture holds only the comments the logged-out page rendered; display counts were often higher (e.g., RS042: 53 captured vs 127 displayed; RS044: 53 vs 96; RS070: 43 vs 110). A late re-capture batch returned zero comments (transient blocking), so earlier captures were retained. Treat Reddit counts as *how often a theme appears in the captured threads*, never as prevalence.
- Two threads are **not clearly India-specific** and are flagged for context only: RS068 (r/Travel_Hack, US-dollar amounts, general travel community) and the YouTube video RS023 ("Is Splitting Expenses 50/50 With Your Partner Fair?", comments use US salary figures). They are left in the corpus but excluded from India-specific claims.

### YouTube and articles

- YouTube: 20 videos selected (split tutorials/reviews for Splitwise, Google Pay and PhonePe, plus one couples-budgeting video). 112 raw top-level comments captured; **13 included from 8 videos**. 4 videos returned zero comments (comments disabled or none); 8 more had comments but none passed the screen. Dates are relative labels only ("2 years ago"), so no absolute dates exist for this family. Several included comments are help-seeking about PhonePe split groups, not settlement narratives.
- Articles: 14 sources, 529 raw paragraphs, **140 included** (max 10 paragraphs per source, so the corpus holds a *subset* of each article, biased to early matching paragraphs). Mint and Indian Express are journalism (secondary reporting, with named interviewees but not an independent user study). The other 12 are **competitor/product blogs** (Tricount, Hisaab, TripSynk, Kubear, PennyWise AI, Lekhhaa, Aviary, Coupl, Niptao, Splitify, Qubera, Myfolios): commercially interested, often unsourced claims and calls to action. All 140 are `evidence_tier=secondary_source`. Examples kept for context, not as facts: Mint (India = 13.71% of Splitwise website traffic Dec 2024–Feb 2025, per Similarweb; 10M+ Android downloads globally); TripSynk ("group trip balances still sit unsettled for months"); Hisaab ("A 4-day Goa trip with 8 friends generates 25–40 shared expenses"); Coupl ("More than 18 billion UPI transactions happen every month"). None of these numbers is verified by this study.

---

## 3. How it was collected

All collection was done on **2026-12-24** from a logged-out browser session on an Indian network, through public endpoints and pages. The collector is `scripts/collect_research.py` (stdlib-only, cached under `data/research_cache/`).

| Family | Endpoint / method | Access notes |
|---|---|---|
| Apple App Store | Public customer-review RSS for the India storefront, two sorts (`mostrecent`, `mosthelpful`), up to 10 pages of 50 | Review URLs use the public listing plus Apple's review id; reviewer names are not stored |
| Google Play | Public review pages/`batchexecute` endpoint used by the logged-out page (`hl=en`, `gl=IN`), newest and most relevant, up to 5 pages of 200 | No reviewer handles stored; feeds are recent/helpful windows, not full history |
| Reddit | Public thread pages rendered in a logged-out browser, discovered via Google search (`site:reddit.com ...`), comments expanded with "more replies", page DOM saved, then normalised | Reddit's JSON/API returned 403/login from this network; Google web search hit an "unusual traffic" captcha late in collection, so Reddit's own search was used for some discovery. Partial captures as noted above |
| YouTube | Purposefully selected videos; public innertube `next` endpoint for top-level comments | Top-level only; few comments per video; relative dates; 4 videos had comments disabled/empty |
| Articles | 14 public URLs fetched and parsed to paragraphs | Paragraph HTML/boilerplate remains in some rows (e.g., a Mint paywall line); max 10 included per source |

Every request was a public read; no accounts, cookies, private groups, DMs or app-internal data were used. No reverse-engineering of authenticated APIs, no bypassing paywalls or captchas.

---

## 4. Raw → included flow

| Family | Raw fetched / captured | Included | What happened in between |
|---|---:|---:|---|
| Apple App Store | 2,660 rows (6 feeds) | 542 | Duplicates across the two sorts removed; Splitwise/GPay/PhonePe relevance screen applied |
| Google Play | 4,929 rows (6 feeds) | 1,277 | Same |
| Reddit | 850 items across 33 threads (posts + captured comments) | 257 | Long/empty removed, high-recall shared-expense screen, PII redaction, author hashing |
| YouTube | 112 top-level comments from 20 videos | 13 | Short (<15 chars) dropped, screen applied |
| Articles | 529 paragraphs from 14 URLs | 140 | Body extraction, boilerplate/short paragraphs dropped, screen applied, capped at 10 per source |
| **Total** | **9,080** | **2,229** | |

Raw counts include duplicates across sorts, items dropped by the relevance screen, and short/empty texts. The manifest (`data/research_manifest.json`) records raw counts by source key and included counts overall.

**Why the included rate varies.** App reviews are short and many are generic (e.g., "worst app", "nice"), so the screen drops most of them (Splitwise: 2,934 raw rows → 1,795 included; Google Pay: 2,266 → 19; PhonePe: 2,389 → 5). Reddit and articles are captured after discovery already targeted shared-expense topics, so a larger share is included.

---

## 5. Screening and inclusion rules

The screen is deterministic, keyword-based, and deliberately documented in code (`scripts/collect_research.py`, `CORE_RE`, `SPLITWISE_ADJACENT_RE`, `UPI_SPLIT_RE`, `relevance_for`). It is **not** a classifier and has **not** been hand-verified for every item.

1. **Splitwise app reviews — product name stripped first.** The literal product name ("Splitwise"/"Split Wise") is removed before screening. Otherwise every review of an app called Splitwise would trivially match "Splitwise" and tell us nothing.
   - `core`: explicit shared-expense concepts — split/splitting, settle/settlement, owe/owed, roommate/flatmate/housemate, shared/joint/group expenses or bills, trip expenses, Hinglish terms (udhar, hisaab, kharcha, paise wapas…).
   - `adjacent`: Splitwise reviews that do not pass `core` but mention logging/feature friction — expense, receipt, group, balance, paywall, subscription, free/pro tier, daily limit, ads-adjacent words, notification, simplify, recurring, trip, travel, scan. These are retained as context for the "recording vs settling" distinction and the friction around logging, **not** as settlement evidence.
2. **Google Pay / PhonePe app reviews — separate, stricter screen.** These are general UPI apps, so the broad screen pulled in unrelated complaints ("settle this internally", bill-payment failures, "request money" feature bugs, political reviews). `UPI_SPLIT_RE` requires an explicit group-split phrase: *split bill/expense/group/payment/money*, *split with/among/between*, a split near *group/friends/roommates/trip/members*, *pending/unpaid split*, *Splitwise*. Applying it reduced included non-Splitwise app reviews from 41 to 25, and a further tightening (dropping the generic "request money" phrase, which matched two transaction-failure reviews) left **24**: 19 Google Pay + 5 PhonePe. The screen is high-precision but not perfect.
3. **Reddit, YouTube, articles — high-recall screen.** `CORE_RE` applied to post/comment/paragraph text (and for Reddit posts, to the title too). It keeps anything that mentions a shared-expense concept, even if the item is not about settlement. Known false positives left in:
   - RS051 (r/Btechtards, hostel roommates story: passes on "roommates" but is off-topic);
   - RS073 (r/IndiaTax, whether UPI transfers between friends are taxable: relevant to UPI settlement context, not to timing);
   - RS067 (r/TwoXIndia, electricity bill/guest usage: relevant to unequal-use sharing, but not to app-mediated settlement);
   - individual comments in on-topic threads that only say "use Splitwise" or "get better friends" (kept as opinion/social-norm evidence).
4. **Articles.** `GENERIC_BOILERPLATE_RE` drops subscribe/advert/related-article lines at the start, but not every boilerplate paragraph — e.g., Mint's "This is a Mint Premium article gifted to you. Subscribe to enjoy similar stories." remains as a row (`RE-66508c41`) and must not be quoted as evidence. Many product-blog paragraphs are generic advice or product pitches.
5. **What the screen cannot do.** It cannot tell whether a review is a genuine experience, a paid/competitor post, sarcasm, or a description of someone else's behaviour. It does not classify timing, amounts, group type or stance; those are human/AI readings for the golden set, not corpus labels. Some included items have `independent_experience=true` mechanically (one item = one author) but may describe a third party; the golden-set protocol must not treat that flag as verified independence.

**Rule for use:** cite `core` items as evidence of what someone said; use `adjacent` app reviews only for logging/monetisation/feature friction; label all `secondary_source` items as secondary and commercially interested where relevant; never turn keyword counts into theme prevalence.

---

## 6. Privacy, redaction and ethics

- **No private or sensitive data collected:** no UPI IDs, bank/account details, payment screenshots, phone numbers, email addresses, group-member names, or private messages were sought. No images or screenshots are stored.
- **PII redaction on every retained text:** emails → `[email redacted]`, UPI IDs → `[UPI ID redacted]`, Indian mobile numbers → `[phone redacted]`. Regex-based, so text can still contain self-disclosed details (age, city, salary figures, relationship details). Quotes in deliverables should use only the excerpt needed for the point.
- **Author identity:** author handles are converted to an irreversible key (`author_key`, SHA-256 based via `engine.utils.author_key`) before storage. The corpus and `data/research_cache/reddit/` contain **no raw Reddit usernames**; checks for `"author"` fields and `u/...` mentions in the corpus and cache found none. Review author names are never stored.
- **Important handling note for the working machine:** the browser's own downloads of Reddit pages under `%TEMP%\opencode-browser-client-*\...\reddit_*.json` still contain raw usernames and duplicate versions. They are **not** part of the project and must never be shared, committed or attached. Only the sanitised copies under `data/research_cache/reddit/` are project artefacts. They can be deleted once collection is finished.
- **No contact or engagement:** no author was replied to, messaged, followed or identified; no votes were cast. Public text is quoted verbatim only where needed, with the minimum surrounding context, and usernames are not reproduced.
- **Public but identifiable:** public posts are still personal disclosures; the submission should avoid amplifying sensitive details unrelated to shared expenses (e.g., relationship breakdowns, mental health, specific salaries) and should prefer short functional quotes.
- **Secondary sources:** Mint/Indian Express/blog claims are attributed as secondary; competitor-blog claims are not presented as independent evidence. No claim in the corpus is treated as verified fact solely because it appears there.
- **Platform terms and fragility:** collection relied on public pages and documented public feeds; no attempt was made to evade blocks (the Google captcha ended Google-search discovery; Reddit search was used instead). Reddit UI/DOM changes and rate limiting can make re-capture partial — which is why the capture date and captured counts are recorded.

---

## 7. Limitations and bias register

| Limitation | What it means for reading the evidence | How it was handled |
|---|---|---|
| Convenience/purposeful sample | No sampling frame; cannot estimate prevalence, market share, settlement rates, or compare products statistically | Disclosed in metadata and every findings section; primary research for rates |
| Complaint bias | People post most when annoyed or wronged; app reviews and rants over-represent conflict, paywalls and non-payment; happy/silent settlements are under-represented | Positive/counter examples retained; "silent settlement" explicitly marked unobservable |
| Platform selection | Reddit skews urban, English/Hinglish, tech/finance-literate, mostly young men; app-review feeds are recent/helpful windows; YouTube comments depend on the selected videos | Stated; no population claims; primary research must include non-Reddit and offline voices |
| Splitwise dominance | 1,900 of 2,229 items are `splitwise` by mention; 1,795 are Splitwise app reviews. Google Pay (30 items incl. 19 app reviews) and PhonePe (10 items incl. 5 app reviews) are very thin | Corpus covers all three, but product comparisons are not possible; product choice decision must acknowledge evidence asymmetry |
| App-review topic skew | Splitwise reviews are mostly about monetisation/entry limits (49% 1★); GPay reviews are mostly a 2026 wave about disappearing split groups | Reviews used for friction/feature vocabulary; not for timing/settlement rates |
| Reddit partial capture | Captured comments are not all comments displayed (often ~40–50%); deleted/removed/load-more comments missing; late batch blocked | Captured counts disclosed per thread; no comment-count inferences |
| Discovery bias | Threads found via Google/Reddit search on "splitwise/split expenses/owe"; snowballed by relevance; Google captcha near end | Source ledger lists discovery; gaps acknowledged (e.g., hostel/college, small-town, office, family threads are thin) |
| Relative/approximate dates | YouTube comments only carry relative labels; review feeds omit older/low-signal reviews; Reddit thread dates are post dates | No temporal trend claims are made |
| Screening error | Keyword screen has false positives (off-topic items) and likely false negatives (missed paraphrases) | Spot checks documented; `relevance` not treated as topic label; hand labelling only for the golden set |
| Secondary-source bias | 120 of 140 article items come from app-company blogs with commercial interest; only 2 news sources | Flagged `secondary_source`; claims labelled as claims; not counted as first-hand |
| Geography mismatch | RS068 (r/Travel_Hack) and RS023 (YouTube couples video) are not clearly India-specific | Retained for context only; excluded from India-specific claims |
| No causal identification | Nothing here shows that an app, a reminder, a limit or a norm *causes* faster settlement | Findings phrased as stated reasons/associations; hypotheses flagged for primary testing |
| PII/quoting risk | Public quotes can be re-identified via search; some contain salaries, ages, sensitive details | Minimal quotes; no usernames; short excerpts; PII regex redaction |

---

## 8. Stable IDs, files and fields

- **Evidence IDs are content-derived hashes** (`RE-xxxxxxxx`, e.g., `RE-31e84c27`) and **stable across rebuilds**: adding/removing other items or re-running `build` does not renumber existing items. Source IDs (`RS001`–`RS073`) are fixed in the collector's source ledger order.
- A citation like `[RE-31e84c27]` resolves to one row in `data/research_corpus.json`; it also carries `source_id`, `url`, `published_date`, `source_type`, `evidence_tier`, `relevance`, `product_scope`, `author_key`, `excerpt`.

| File | Contents |
|---|---|
| `data/research_corpus.json` | `metadata` (method, access notes, screening, cautions, raw/included counts, date range), `sources` (73-row ledger with public URLs), `evidence` (2,229 rows) |
| `data/research_corpus.csv` | Flattened evidence for spreadsheet review (UTF-8 BOM): `id, source_id, source_type, evidence_tier, family, product_scope, products_mentioned, published_date, published_relative, rating, helpful_count, url, title, thread_title, article_title, article_platform, excerpt, relevance, author_key, discussion_id, external_id, redacted, store, subreddit, depth, video_id` |
| `data/research_manifest.json` | Built at, raw fetched by source key, included counts, date range, family counts |
| `data/research_cache/{apple,play,youtube,articles,reddit}/` | Normalised cached inputs used by `build`; Reddit cache is sanitised (hashed authors only) |
| `data/research_tables.xlsx` | Tabular workbook with one sheet per source family (different columns per family), a `Schema` column dictionary, the `Sources` ledger, a union `All Evidence` sheet, and the two synthesis tables (`Key Findings`, `Part 1 Questions`); numeric columns stored as real numbers |
| `data/research_tables/*.csv` | The same tables as separate UTF-8-BOM CSVs: `00_sources.csv`, `01_all_evidence.csv`, `02_app_reviews.csv`, `03_reddit_posts.csv`, `04_reddit_comments.csv`, `05_youtube_comments.csv`, `06_articles.csv`, `07_key_findings.csv`, `08_part1_questions.csv` |
| `docs/RESEARCH_TABLES.md` | Schemas, counts, sample rows and the synthesis tables for the tabular datasets (companion to this document) |
| `data/research_golden_set.json` | **Author-confirmed** Splitwise golden set v1.0: 22 items (13 stratified-random + 9 targeted) drawn from this corpus, with verbatim `text`, `source`, full `provenance`, `labels` (timing, evidence type, themes, rationales, difficulty, notes) and sampling metadata. Labels were AI-drafted, then confirmed as drafted by the study author on 2026-12-25 (`label_source = author_confirmed_ai_drafts`, `author_verified = true`; single labeler, no independent second annotator) |
| `data/golden_set_results.json` | Frozen deterministic analyzer's evaluation on the golden set (author-confirmed labels): summary, breakdowns, timing confusion matrix, theme capture, `evidence_log_candidates` (G18–G20), review-flag list, per-item records, SHA-256 of engine files and golden set; not persisted in `data/engine.db` |
| `docs/GOLDEN_SET_EVALUATION.md` | Golden-set design, results, per-item tables, rejected/corrected AI-output cards, review flags and how the author resolved them, disclosure |
| `docs/GOLDEN_SET_REVIEW_SHEET.md` | 22-row review record: labels as confirmed by the author on 2026-12-25, with the flags/alternative readings shown at review |
| `scripts/build_golden_set.py` | Source of truth for the golden set; replays the seeded random draw, asserts it, validates labels, writes `data/research_golden_set.json` |
| `scripts/evaluate_golden_set.py` | Runs the frozen analyzer on the golden set (`persist=False`, `use_llm=False`), writes `data/golden_set_results.json`, `docs/GOLDEN_SET_EVALUATION.md`, `docs/GOLDEN_SET_REVIEW_SHEET.md` |
| `scripts/collect_research.py` | Collector, screener, sanitiser and builder; commands: `reviews`, `youtube`, `articles`, `build`, `all` (`--refresh` ignores cache for a collector) |
| `scripts/research_tables.py` | Builds the workbook, CSVs and `RESEARCH_TABLES.md` from the cached corpus (no network); validates every evidence ID cited in the synthesis tables |

**Field notes.** `family` ∈ {`app_store_review`, `reddit`, `youtube_comment`, `article`}; `source_type` is more granular (`forum_thread`/`forum_comment`, `news_article`/`product_blog`, etc.). `evidence_tier` ∈ {`first_hand_public`, `secondary_source`}. `redacted` is true only where regex redaction changed text (count is small; absence does not mean a text is free of self-identified details). `helpful_count` holds Reddit score / YouTube like count / Apple helpful count where exposed (string, may be empty). `rating` is 1–5 for app reviews only. `published_date` is empty for YouTube; use `published_relative`.

**Rebuild:** from the project root with `py` (3.12):

```powershell
py scripts\collect_research.py build        # rebuild corpus/CSV/manifest from cache, no network
py scripts\collect_research.py reviews      # re-fetch app-review feeds (cache writers)
py scripts\collect_research.py youtube      # re-fetch selected YouTube comments
py scripts\collect_research.py articles     # re-fetch the 14 article URLs
```

Reddit threads are captured manually through the logged-out browser (the script does not fetch Reddit) and copied into `data/research_cache/reddit/` before `build`.

---

## 9. What this corpus can and cannot answer

| Part 1 question | Evidence strength here | Where it is answered |
|---|---|---|
| Why people add shared expenses; what they expect next | Moderate qualitative (Reddit flatmate/trip threads, Mint reported quotes, reviews) | Findings §2 Q1 |
| What happens between adding and settling | Moderate qualitative (trip cadence, monthly cycles, simplify-debt, tracking roles, forgetting) | Findings §2 Q2 |
| Why some settle in days vs months | Qualitative only — stated reasons and anecdotes; **no rates** | Findings §2 Q3 |
| How people settle in practice (app/UPI/cash) and afterwards | Moderate qualitative (UPI, GPay/PhonePe splits, pool/kitty, cash, netting/cycles, rent-deduction, separate groceries) | Findings §2 Q4 |
| Who pays first / settles last, own role | Self-selected narratives from payers/chasers; no population answer | Findings §2 Q5 |
| What people check, trust or doubt in balances | Qualitative (manual verification, bill retention, math/logic complaints, missing-pending-group issues) | Findings §2 Q6 |
| What people say outside the app about money owed | Rich qualitative (WhatsApp/group chat, "I remember your money", mocking, "chindi" label, stigma in couples) | Findings §2 Q7 |
| Differences by group type / size / amounts | Qualitative contrasts across flatmates, friends, trips, couples, office/family; size/amount only anecdotal | Findings §2 Q8 |
| Consistent unmet needs | Qualitative synthesis; must be ranked with primary research | Findings §2 Q9 |
| Complaint bias and silent settlements | Cannot be measured here; biases are documented | Findings §1, §4 |

**Bottom line:** the corpus is strong enough to frame the problem and generate testable hypotheses with real quotes and traceable sources, and is **not** strong enough to claim any settlement rate, population split, product preference, or causal effect. Those require the primary survey/interviews and the MVP test.

---

## Appendix — source ledger

All 73 sources are listed below. Included = retained evidence items; raw = fetched/captured items before screening (for app reviews this counts both sorts before de-duplication). The machine-readable ledger with public URLs is in `data/research_corpus.json` → `sources`.

### App-review sources

| Source | Platform | Raw rows (both sorts, before dedup) | Included | Core / adjacent |
|---|---|---:|---:|---|
| RS001 | Apple App Store — Google Pay (India) | 854 | 3 | 3 / 0 |
| RS002 | Apple App Store — PhonePe (India) | 829 | 3 | 3 / 0 |
| RS003 | Apple App Store — Splitwise (India) | 977 | 536 | 214 / 322 |
| RS004 | Google Play — Google Pay (India) | 1412 | 16 | 16 / 0 |
| RS005 | Google Play — PhonePe (India) | 1560 | 2 | 2 / 0 |
| RS006 | Google Play — Splitwise (India) | 1957 | 1259 | 419 / 840 |

### Reddit thread sources (33; 31 contributing)

| Source | Subreddit | Thread date | Title | Raw captured | Included |
|---|---|---|---|---:|---:|
| RS041 | r/india | 2023-02-19 | [Asked my roommate to repay my money back](https://www.reddit.com/r/india/comments/11685ct/asked_my_roommate_to_repay_my_money_back) | 23 | 13 |
| RS042 | r/Chennai | 2023-08-15 | [Rant post: Why does it hurt for some people to split bills?](https://www.reddit.com/r/Chennai/comments/15rgw8i/rant_post_why_does_it_hurt_for_some_people_to) | 54 | 8 |
| RS043 | r/IndiaTech | 2023-12-18 | [Splitwise is useless now!!!](https://www.reddit.com/r/IndiaTech/comments/18l3wet/splitwise_is_useless_now) | 36 | 11 |
| RS044 | r/AskIndia | 2024-05-04 | [How to deal with roommate who doesn't want to spend?](https://www.reddit.com/r/AskIndia/comments/1cjw34s/how_to_deal_with_roommate_who_doesnt_want_to_spend) | 54 | 12 |
| RS045 | r/Kochi | 2024-06-08 | [how you all deal with splitting expense among your friends?](https://www.reddit.com/r/Kochi/comments/1db7k79/how_you_all_deal_with_splitting_expense_among) | 44 | 20 |
| RS046 | r/personalfinanceindia | 2024-07-02 | [Payment split or request app](https://www.reddit.com/r/personalfinanceindia/comments/1dtnlr9/payment_split_or_request_app) | 7 | 6 |
| RS047 | r/bangalore | 2024-07-28 | [People who share apartments, how do you split big expenses when you don't know how long everyone might st](https://www.reddit.com/r/bangalore/comments/1ee16um/people_who_share_apartments_how_do_you_split_big) | 18 | 9 |
| RS048 | r/personalfinanceindia | 2024-09-27 | [How to split expenses between husband and wife if my job provides housing?](https://www.reddit.com/r/personalfinanceindia/comments/1fqtolp/how_to_split_expenses_between_husband_and_wife_if) | 43 | 13 |
| RS049 | r/AskIndia | 2024-10-21 | [Few friends haven't paid and cleared their Splitwise for a while. How to politely get the money back with](https://www.reddit.com/r/AskIndia/comments/1g8msmf/few_friends_havent_paid_and_cleared_their) | 23 | 6 |
| RS050 | r/personalfinanceindia | 2024-11-10 | [Don’t forget to settle up balances with your homies](https://www.reddit.com/r/personalfinanceindia/comments/1gnwwph/dont_forget_to_settle_up_balances_with_your_homies) | 9 | 5 |
| RS051 | r/Btechtards | 2025-02-27 | [Experience with my roommates in hostel](https://www.reddit.com/r/Btechtards/comments/1iz8b1o/experience_with_my_roommates_in_hostel) | 49 | 3 |
| RS052 | r/personalfinanceindia | 2025-03-30 | [How do you share expenses with girlfriend?](https://www.reddit.com/r/personalfinanceindia/comments/1jnnzxr/how_do_you_share_expenses_with_girlfriend) | 40 | 14 |
| RS053 | r/personalfinanceindia | 2025-11-27 | [How do couples fairly split expenses when incomes are unequal? Looking for practical approaches.](https://www.reddit.com/r/personalfinanceindia/comments/1p7uw1h/how_do_couples_fairly_split_expenses_when_incomes) | 33 | 6 |
| RS054 | r/AskIndianMen | 2026-02-25 | [How do I ask my friends to split the bill without ruining the friendship?](https://www.reddit.com/r/AskIndianMen/comments/1reidkc/how_do_i_ask_my_friends_to_split_the_bill_without) | 26 | 11 |
| RS055 | r/developersIndia | 2026-05-05 | [6 months building an app to compete with Splitwise in India. What I got wrong.](https://www.reddit.com/r/developersIndia/comments/1t4d0pu/6_months_building_an_app_to_compete_with) | 39 | 9 |
| RS056 | r/personalfinanceindia | 2026-05-14 | [Every expense splitting app is built for friends, not couples — what do you actually use?](https://www.reddit.com/r/personalfinanceindia/comments/1td814y/every_expense_splitting_app_is_built_for_friends) | 6 | 4 |
| RS057 | r/delhi | 2026-06-23 | [How to manage bills with roomate?](https://www.reddit.com/r/delhi/comments/1ud3axq/how_to_manage_bills_with_roomate) | 4 | 0 |
| RS058 | r/gurgaon | 2026-08-24 | [People who live with flatmates or friends, how do you split expenses?](https://www.reddit.com/r/gurgaon/comments/1vxa341/people_who_live_with_flatmates_or_friends_how_do) | 12 | 8 |
| RS059 | r/indiasocial | 2026-08-30 | [A friend owes me ₹500 for over a year, and honestly it's not even about the money anymore](https://www.reddit.com/r/indiasocial/comments/1w2ac0b/a_friend_owes_me_500_for_over_a_year_and_honestly) | 30 | 5 |
| RS060 | r/personalfinanceindia | 2026-09-02 | [Married couple splitting expenses?](https://www.reddit.com/r/personalfinanceindia/comments/1w50idq/married_couple_splitting_expenses) | 44 | 7 |
| RS061 | r/TravelBuddiesIndia | 2026-09-24 | [How do you guys split expenses after a group trip?](https://www.reddit.com/r/TravelBuddiesIndia/comments/1wox8hj/how_do_you_guys_split_expenses_after_a_group_trip) | 18 | 9 |
| RS062 | r/RelationshipIndia | 2026-09-30 | [Finances after marriage \| 29F and 28M. Are we still using Splitwise?](https://www.reddit.com/r/RelationshipIndia/comments/1wtylpi/finances_after_marriage_29f_and_28m_are_we_still) | 30 | 10 |
| RS063 | r/AskIndia | 2026-10-02 | [How do couples split expenses after marriage when they earn different amounts?](https://www.reddit.com/r/AskIndia/comments/1wvqpg0/how_do_couples_split_expenses_after_marriage_when) | 25 | 5 |
| RS064 | r/vadodara | 2026-10-30 | [Any decent Indian Splitwise alternatives with ZERO ads? (iOS + Android)](https://www.reddit.com/r/vadodara/comments/1xjaqqn/any_decent_indian_splitwise_alternatives_with) | 16 | 6 |
| RS065 | r/IndianRelationships | 2026-11-18 | [How do couples in India actually split expenses - 50/50, proportional to income, or one partner covers mo](https://www.reddit.com/r/IndianRelationships/comments/1xzjgq6/how_do_couples_in_india_actually_split_expenses) | 8 | 2 |
| RS066 | r/indiasocial | 2026-11-23 | [How do you split miscellaneous costs when on trip with group?](https://www.reddit.com/r/indiasocial/comments/1y3ln8w/how_do_you_split_miscellaneous_costs_when_on_trip) | 16 | 10 |
| RS067 | r/TwoXIndia | 2026-12-05 | [My friend had her boyfriend live with us for a month so how do you think i should split the rent?](https://www.reddit.com/r/TwoXIndia/comments/1ydan25/my_friend_had_her_boyfriend_live_with_us_for_a) | 8 | 2 |
| RS068 | r/Travel_Hack | 2026-12-11 | [Nothing ruins a 10 year friendship faster than trying to split bills on a group trip](https://www.reddit.com/r/Travel_Hack/comments/1yi9gzb/nothing_ruins_a_10_year_friendship_faster_than) | 28 | 8 |
| RS069 | r/personalfinanceindia | 2026-12-13 | [Do you split a shared trip as it happens or settle it at the end?](https://www.reddit.com/r/personalfinanceindia/comments/1yk0t7c/do_you_split_a_shared_trip_as_it_happens_or) | 20 | 14 |
| RS070 | r/Frugal_Ind | 2026-12-18 | [Does anyone else feel this way about splitting bills with friends?](https://www.reddit.com/r/Frugal_Ind/comments/1ynzna4/does_anyone_else_feel_this_way_about_splitting) | 44 | 13 |
| RS071 | r/UPI | 2026-12-23 | [A few days ago..I asked about the best expense manager apps in this sub...but none of the suggestions fel](https://www.reddit.com/r/UPI/comments/1yrwcig/a_few_days_agoi_asked_about_the_best_expense) | 25 | 0 |
| RS072 | r/TwoXIndia | 2022-03-10 | [If you share an apartment with flatmates ---- how do you split expenses?](https://www.reddit.com/r/TwoXIndia/comments/tav8io/if_you_share_an_apartment_with_flatmates_how_do) | 10 | 7 |
| RS073 | r/IndiaTax | 2022-08-28 | [Are usual UPI payments between friends taxable? Like to split bill or pay him for a phone he bought for m](https://www.reddit.com/r/IndiaTax/comments/wzorzk/are_usual_upi_payments_between_friends_taxable) | 8 | 1 |

### YouTube sources (20 selected videos; 8 contributing)

| Source | Video title | Raw comments | Included |
|---|---|---:|---:|
| RS007 | [How to Split Expenses on PhonePe 🔥 \| Easy Bill Split Feature Explained Step-by-Step](https://www.youtube.com/watch?v=-HbZg76ZIPU) | 2 | 0 |
| RS008 | [PhonePe Split Group Kaise Banaye? How to Create Split Group in PhonePe \| Complete Tutorial in Hindi](https://www.youtube.com/watch?v=1AdYCGlsKx8) | 4 | 0 |
| RS009 | [Split Expenses Phonepe Group Delete Kaise Kare \| How to deactivate Split Group In Phonepe](https://www.youtube.com/watch?v=5qfdJfKO558) | 5 | 1 |
| RS010 | [How to Deactivate Split Group in Phonepe \| Phonepe Split Group Kaise Delete Kare](https://www.youtube.com/watch?v=Bm5P2BPkgMI) | 12 | 1 |
| RS011 | [How to Use Splitwise App to Split Travel Expenses with Friends](https://www.youtube.com/watch?v=DKJ4aqhz_Rw) | 8 | 2 |
| RS012 | [Phonepe Split Bills \|How to Use split bill in Phonepe Telugu\|Phonepe Split Bills](https://www.youtube.com/watch?v=IS6wbztZrjA) | 9 | 1 |
| RS013 | [How to Split Expenses with Friends — Splitkaro Tutorial (Splitwise Alternative)](https://www.youtube.com/watch?v=PxtJdu2N_aQ) | 0 | 0 |
| RS014 | [SPILITWISE APP KAISE USE KARE FULL TUTORIAL IN HINDI](https://www.youtube.com/watch?v=SWrJIf7cXYk) | 8 | 0 |
| RS015 | [Roommates Ke Saath Expense Split Karna Hua Aasaan! \| PG FinTrack #Shorts](https://www.youtube.com/watch?v=WE9jI_GF6sc) | 0 | 0 |
| RS016 | [Splitwise App Review 2025 – Best App for Splitting Bills?](https://www.youtube.com/watch?v=WHi__Fjxo1A) | 1 | 0 |
| RS017 | [What is Split Expenses in Phonepe \| Phonepe me split expenses kya hota hai](https://www.youtube.com/watch?v=YcRVbJds9os) | 12 | 2 |
| RS018 | [How to Split Bills with Roommates Without Ruining the Friendship](https://www.youtube.com/watch?v=ZC2sZ1oBtEY) | 0 | 0 |
| RS019 | [How to Create Split Payment Group on Google pay 2025](https://www.youtube.com/watch?v=iSmgpmQvMVw) | 1 | 0 |
| RS020 | [Group shared expense Calculator \| How to split Group Expenses](https://www.youtube.com/watch?v=q199NnPCChk) | 7 | 1 |
| RS021 | [Google Pay Par Group Kaise Banaye? How To Make Payment Group In Gpay?](https://www.youtube.com/watch?v=qfs0coHxm6I) | 3 | 0 |
| RS022 | [Track group expenses, split costs fairly](https://www.youtube.com/watch?v=r6SsFS8OtcM) | 1 | 0 |
| RS023 | [Is Splitting Expenses 50/50 With Your Partner Fair? \| Couples Budgeting and Finances](https://www.youtube.com/watch?v=w7ulGBcJVEw) | 16 | 4 |
| RS024 | [How to Split Expenses With Roommates Smartly (Without Fighting)](https://www.youtube.com/watch?v=wX2gYhY8bVw) | 0 | 0 |
| RS025 | [Google Pay Par Split Payment Kaise Kare? How To Create Split Group in GPay? सिखए हिंदी में](https://www.youtube.com/watch?v=xyIsm_g1_ME) | 1 | 0 |
| RS026 | [Google Pay Split Bills \| How to Use split bill in Google Pay \| Google pay Split An Expense](https://www.youtube.com/watch?v=yOi8euKT8UA) | 22 | 1 |

### Article sources (14; all `secondary_source`)

| Source | Platform | Date | Title | Raw paragraphs | Included | Type |
|---|---|---|---|---:|---:|---|
| RS027 | Mint (Livemint) | 2025-03-19 | [Splitwise dominates its category, but a few Indian founders want to disrupt it](https://www.livemint.com/mint-lounge/business-of-life/splitwise-app-expense-tracking-sharing-india-competitors-11742293866967.html) | 32 | 10 | news_article |
| RS028 | The Indian Express | 2023-11-14 | [Splitting bills made easy: 4 apps to help you do the math](https://indianexpress.com/article/technology/tech-news-technology/best-apps-for-splitting-bills-friends-9026400/) | 13 | 10 | news_article |
| RS029 | Tricount India Blog | 2025-09-25 | [How do you split travel expenses with friends in India? (Goa, Manali, Jaipur)](https://tricount.com/en-in/blog/how-do-you-split-travel-expenses-with-friends-in-india-goa-manali-jaipur) | 56 | 10 | product_blog |
| RS030 | The Hisaab Blog | 2026-05-01 | [How to Split Trip Expenses with Friends (India 2026 Guide)](https://thehisaab.com/blog/how-to-split-trip-expenses-friends) | 39 | 10 | product_blog |
| RS031 | TripSynk Blog | 2026-09-02 | [How to Settle Group Trip Expenses Over UPI](https://tripsynk.in/blog/settle-group-trip-expenses-upi) | 25 | 10 | product_blog |
| RS032 | Kubear Learn | 2026-11-30 | [Splitting Flat Expenses With Flatmates by UPI](https://www.kuberos.in/learn/split-flat-expenses-flatmates) | 32 | 10 | product_blog |
| RS033 | PennyWise AI Blog | 2026-10-26 | [How to Split Bills With Flatmates on UPI (2026 Guide)](https://www.pennywiseai.app/blog/split-bills-flatmates-upi) | 23 | 10 | product_blog |
| RS034 | Lekhhaa Blog | 2026-06-15 | [How to Split Rent and Bills With Roommates in India (2026 Guide)](https://lekhhaa.com/blog/how-to-split-rent-and-bills-with-roommates-india) | 30 | 10 | product_blog |
| RS035 | Aviary Blog | 2026-11-02 | [How to Split Expenses With Flatmates in India (Without the Fights)](https://www.useaviary.com/blog/split-expenses-with-flatmates) | 43 | 10 | product_blog |
| RS036 | Coupl Blog | 2026-05-10 | [UPI Tips for Indian Couples: How to Budget and Track Shared Spending](https://coupl.money/blog/upi-budgeting-couples-india) | 61 | 10 | product_blog |
| RS037 | Niptao Blog | 2026-05-09 | [Couple Expense Split India 2026: 50/50 vs Income-Proportional vs His-Hers-Ours](https://niptao.app/en/blog/couple-expense-split-india-2026) | 56 | 10 | product_blog |
| RS038 | Splitify Blog | 2026-08-26 | [How Couples Should Split Expenses in India](https://getsplitify.com/expense-tracker-for-couples) | 28 | 10 | product_blog |
| RS039 | Qubera Blog | 2026-09-19 | [Best Bill Splitting Apps in India With UPI (2026)](https://qubera.club/blog/best-expense-splitting-app-india-upi) | 55 | 10 | product_blog |
| RS040 | Myfolios Blog | 2026-11-08 | [How to Split Expenses as a Couple Without Fighting](https://www.myfolios.in/blog/how-to-split-expenses-as-a-couple) | 36 | 10 | product_blog |

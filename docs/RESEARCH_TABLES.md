# Research Tables — Tabular Formats for the Shared-Expense Evidence Corpus

**Generated:** 2026-12-25 from `data/research_corpus.json` (built 2026-12-24; **2,229 evidence items / 73 sources / 9,080 raw items fetched**). Source data and methodology: [`RESEARCH_DATA.md`](RESEARCH_DATA.md); findings narrative: [`RESEARCH_FINDINGS_INITIAL.md`](RESEARCH_FINDINGS_INITIAL.md).

The evidence mixes four source families that do **not** share a schema, so each family has its own table with only its meaningful columns, plus a union master table for filtering. The same tables are available as:

| File | Contents |
|---|---|
| `data/research_tables.xlsx` | One workbook: `README`, `Schema` (column dictionary), `Sources`, `All Evidence`, `App Reviews`, `Reddit Posts`, `Reddit Comments`, `YouTube Comments`, `Articles`, `Key Findings`, `Part 1 Questions`. Column headers match the CSV column names; numeric columns (ratings, scores/likes, depths, source counts) are stored as real numbers. |
| `data/research_tables/*.csv` | The same tables as UTF-8-BOM CSVs (open directly in Excel / Sheets) |
| `docs/RESEARCH_TABLES.md` | This document — schemas, counts, samples and the two synthesis tables |

Regenerate with `py scripts/research_tables.py` (reads the cached corpus; no network).

> **Read first.** Convenience sample of public posts, reviews and articles — not representative; no settlement rates, market shares or causal claims. `adjacent` Splitwise reviews are logging/monetisation friction only. Articles/blogs are secondary sources. RS068 and RS023 are not clearly India-specific and are excluded from India-specific claims. See `RESEARCH_DATA.md` §7 for the full bias register.

## 1. Tables at a glance

| Sheet / CSV | Rows | One row = | Distinct columns |
|---|---:|---|---|
| `Sources` (`00_sources.csv`) | 73 | one public source (app feed, Reddit thread, YouTube video, article) | 15 |
| `All Evidence` (`01_all_evidence.csv`) | 2229 | one evidence item, union of all fields | 30 |
| `App Reviews` (`02_app_reviews.csv`) | 1819 | one India app-store review | 12 |
| `Reddit Posts` (`03_reddit_posts.csv`) | 31 | one Reddit original post | 12 |
| `Reddit Comments` (`04_reddit_comments.csv`) | 226 | one captured Reddit comment | 13 |
| `YouTube Comments` (`05_youtube_comments.csv`) | 13 | one top-level YouTube comment | 12 |
| `Articles` (`06_articles.csv`) | 140 | one kept paragraph from a news article or product blog | 13 |
| `Key Findings` (`07_key_findings.csv`) | 8 | one key finding (KF1–KF8) with evidence, interpretation, counter-evidence | 6 |
| `Part 1 Questions` (`08_part1_questions.csv`) | 9 | one Part 1 question (Q1–Q9) with short answer, strength and key IDs | 6 |

## 2. What is different about each table (and why)

- **App Reviews** carry `store`, `rating`, `review_title`, `app_version`, `helpful_count` — none of which exist for Reddit, YouTube or articles.
- **Reddit Posts / Comments** carry `subreddit`, `thread_title`, `depth` (comments only), Reddit `helpful_count` (score) and `author_key`; they have no rating or store.
- **YouTube Comments** carry `video_id`, `video_title`, `published_relative` (e.g. “2 years ago”) and likes in `helpful_count`; there is no absolute date.
- **Articles** carry `article_platform`, `article_title`, `source_type` (`news_article` vs `product_blog`), `evidence_tier=secondary_source` and `para_order` (paragraph order); they have no author hash or rating.
- **Sources** is the ledger: one row per source with raw fetched vs included counts; the two Reddit threads with 0 included items (RS057, RS071) appear here only.
- **All Evidence** is the union in one flat table for pivot/filter; blank cells simply mean “not applicable to this source type”.
- **Key Findings** and **Part 1 Questions** are synthesis tables generated from the findings document; their evidence IDs are checked against the corpus at build time.

## 3. `Sources` — one row per public source (73 rows)

| Column | What it contains |
|---|---|
| `id` | Source ID (RSxxx) |
| `source_key` | Collector key |
| `source_type` | app_store_review / forum_thread / youtube_video_comments / news_article / product_blog |
| `platform` | Platform / publication |
| `title` | Source title (thread / video / article / feed) |
| `published_date` | Publication date (blank where not applicable) |
| `country_scope` | India / other flag from the source ledger |
| `collected_at` | Collection date |
| `raw_items_fetched` | Raw items fetched/captured before screening and de-duplication |
| `included_items` | Evidence items retained in the corpus |
| `core_items` | Retained items screened as core |
| `adjacent_items` | Retained items screened as adjacent (Splitwise logging/monetisation only) |
| `secondary_items` | Retained items with evidence_tier=secondary_source |
| `url` | Public source URL (thread, video, article listing, or review feed) |
| `notes` | Collection / content notes from the source ledger |

**Sample rows**

| id | source_type | platform | title | published_date | raw | included |
|---|---|---|---|---|---:|---:|
| RS001 | app_store_review | Apple App Store — Google Pay (India) | Google Pay — public App Store reviews (India storefront) | — | 854 | 3 |
| RS002 | app_store_review | Apple App Store — PhonePe (India) | PhonePe — public App Store reviews (India storefront) | — | 829 | 3 |
| RS003 | app_store_review | Apple App Store — Splitwise (India) | Splitwise — public App Store reviews (India storefront) | — | 977 | 536 |
| RS004 | app_store_review | Google Play — Google Pay (India) | Google Pay — public Google Play reviews (India) | — | 1412 | 16 |
| RS057 | forum_thread | Reddit — r/delhi | How to manage bills with roomate? | 2026-06-23 | 4 | 0 |
| RS068 | forum_thread | Reddit — r/Travel_Hack | Nothing ruins a 10 year friendship faster than trying to split bills on a group  | 2026-12-11 | 28 | 8 |

## 4. `App Reviews` — one row per India app-store review (1,819 rows)

Splitwise 1,795 (Google Play 1,259, Apple 536); Google Pay 19 (Play 16, Apple 3); PhonePe 5 (Play 2, Apple 3). Rating distribution for Splitwise: 1★ 886, 2★ 170, 3★ 117, 4★ 150, 5★ 472. Relevance: `core` 633 / `adjacent` 1,162 for Splitwise; all 24 Google Pay/PhonePe reviews are `core`.

| Column | What it contains |
|---|---|
| `id` | Evidence ID |
| `source_id` | Source ID |
| `store` | Store |
| `product_scope` | Product |
| `published_date` | Date |
| `rating` | Rating |
| `review_title` | Review title |
| `excerpt` | Review text (verbatim after PII redaction) |
| `relevance` | Relevance: core / adjacent |
| `helpful_count` | Helpful votes (where exposed) |
| `app_version` | App version (where exposed) |
| `url` | Public URL |

**Sample rows**

| id | source_id | store | product | date | rating | excerpt (cut) |
|---|---|---|---|---|---:|---|
| `RE-374b3f3c` | RS003 | Apple App Store (India) | splitwise | 2017-09-27 | 5 | The group sending has never become so easy. The groups, splits, percentage, features are really awesome. An encouragemen… |
| `RE-9cbb1fa2` | RS001 | Apple App Store (India) | gpay | 2024-04-12 | 5 | An option to list Google Pay split groups is much needed, along with a feature to display overall spending and debts acr… |
| `RE-53f2535b` | RS002 | Apple App Store (India) | phonepe | 2025-03-28 | 4 | Hi, PhonePe, your split a bill feature is quite good but please add a send reminder button to remind the people. It’s ve… |

## 5. `Reddit Posts` — one row per original post (31 rows)

31 contributing threads out of 33 captured; 2 threads yielded no included items (RS057, RS071). Text is verbatim after PII redaction; handles are hashed.

| Column | What it contains |
|---|---|
| `id` | Evidence ID |
| `source_id` | Source ID |
| `subreddit` | Subreddit |
| `published_date` | Post date |
| `thread_title` | Thread title |
| `excerpt` | Post body (verbatim after PII redaction) |
| `relevance` | Relevance |
| `product_scope` | Product scope |
| `products_mentioned` | Products mentioned |
| `author_key` | Hashed author |
| `helpful_count` | Reddit score (where exposed) |
| `url` | Public URL |

**Sample rows**

| id | source_id | subreddit | date | thread_title | products_mentioned |
|---|---|---|---|---|---|
| `RE-31e84c27` | RS041 | india | 2023-02-19 | Asked my roommate to repay my money back | — |
| `RE-6f0920b5` | RS042 | Chennai | 2023-08-15 | Rant post: Why does it hurt for some people to split bills? | — |
| `RE-5c42b0f7` | RS043 | IndiaTech | 2023-12-18 | Splitwise is useless now!!! | splitwise |
| `RE-9cc89852` | RS044 | AskIndia | 2024-05-04 | How to deal with roommate who doesn't want to spend? | — |

## 6. `Reddit Comments` — one row per captured comment (226 rows)

Captured comments are partial (logged-out page renders only part of each thread; see `RESEARCH_DATA.md` §2). `depth` 0 = top-level reply to the post.

| Column | What it contains |
|---|---|
| `id` | Evidence ID |
| `source_id` | Source ID |
| `subreddit` | Subreddit |
| `published_date` | Comment date |
| `thread_title` | Thread title |
| `depth` | Nesting depth (0 = top-level) |
| `excerpt` | Comment text (verbatim after PII redaction) |
| `helpful_count` | Reddit score (where exposed) |
| `relevance` | Relevance |
| `product_scope` | Product scope |
| `products_mentioned` | Products mentioned |
| `author_key` | Hashed author |
| `url` | Public URL |

**Sample rows**

| id | source_id | subreddit | date | depth | helpful_count | excerpt (cut) |
|---|---|---|---|---:|---:|---|
| `RE-2945fd36` | RS041 | india | 2023-02-19 | 0 | 88 | You should use splitwise and clear your dues periodically. Avoids awkward conversations like this.… |
| `RE-a5b385c9` | RS041 | india | 2023-02-19 | 0 | 22 | You did right by asking. If he remembers about the money he owes but isn't still paying up then this shows his intention… |
| `RE-8b13ab93` | RS041 | india | 2023-02-19 | 0 | 5 | gpay has split option… |
| `RE-7272fd2b` | RS041 | india | 2023-02-19 | 0 | 1 | Explain how interest works, and that he now owes you more. Problem solved. Also you need better "friends"… |

## 7. `YouTube Comments` — one row per top-level comment (13 rows)

13 included comments from 8 of 20 selected videos (4 videos had comments disabled/empty; 8 had comments but none passed the screen). Dates are relative labels only. Composition: 5 PhonePe help/how-to, 3 Splitwise usage, 1 Google Pay split-group question, 4 on the flagged non-India couples video RS023.

| Column | What it contains |
|---|---|
| `id` | Evidence ID |
| `source_id` | Source ID |
| `video_id` | YouTube video id |
| `video_title` | Video title |
| `published_relative` | Relative date label as shown by YouTube |
| `excerpt` | Comment text (verbatim after PII redaction) |
| `helpful_count` | Likes (where exposed) |
| `relevance` | Relevance |
| `product_scope` | Product scope |
| `products_mentioned` | Products mentioned |
| `author_key` | Hashed author |
| `url` | Public comment URL |

**Sample rows**

| id | source_id | video_id | published_relative | helpful_count | excerpt (cut) |
|---|---|---|---|---:|---|
| `RE-49e05bd6` | RS009 | 5qfdJfKO558 | 11 months ago | 1 | Agar dusre ne hame split add kiya ho to kaise dilet kare… |
| `RE-9553a631` | RS010 | Bm5P2BPkgMI | 1 year ago | 1 | Bhai nhi mere phone pe number pe 1000 ped kiya per wo split me chla gya hai aur bolta hai Main nhi janta hu iska koi upa… |
| `RE-88ef63d9` | RS011 | DKJ4aqhz_Rw | 4 years ago |   | And if on a trip I don't want to split an invoice, but invite this invoice, but I want to register it that is paid by me… |
| `RE-3d858d22` | RS011 | DKJ4aqhz_Rw | 2 years ago |   | Bhai yaar ye App sirf expenses allow karti hai.... But hum log to nikal ane se pehele contri. Collect karte hai uska kya… |

## 8. `Articles` — one row per kept paragraph (140 rows)

14 sources (Mint, The Indian Express + 12 competitor/product blogs), 529 raw paragraphs → 140 kept (max 10 per source). All rows are `secondary_source`; competitor-blog claims are not independent evidence. Boilerplate can remain (e.g. RE-66508c41 from Mint) and must not be quoted as evidence.

| Column | What it contains |
|---|---|
| `id` | Evidence ID |
| `source_id` | Source ID |
| `article_platform` | Platform / publication |
| `article_title` | Article or blog title |
| `published_date` | Publication date |
| `source_type` | news_article or product_blog |
| `evidence_tier` | Always secondary_source |
| `para_order` | Paragraph order in the source (para-01 = first kept) |
| `excerpt` | Paragraph text (verbatim; boilerplate may remain) |
| `relevance` | Relevance |
| `product_scope` | Product scope |
| `products_mentioned` | Products mentioned |
| `url` | Public URL |

**Sample rows**

| id | source_id | article_platform | published_date | source_type | para_order | excerpt (cut) |
|---|---|---|---|---|---|---|
| `RE-66508c41` | RS027 | Mint (Livemint) | 2025-03-19 | news_article | para-01 | This is a Mint Premium article gifted to you.Subscribe to enjoy similar stories.… |
| `RE-11ca50ba` | RS027 | Mint (Livemint) | 2025-03-19 | news_article | para-02 | “My B-school friends went out yesterday, and the CA in our group sent this (Excel) sheet with the split. Kinda love it *… |
| `RE-5210345d` | RS029 | Tricount India Blog | 2025-09-25 | product_blog | para-01 | Traveling with friends is unforgettable from the beaches of Goa to the hills of Manali, or the palaces of Jaipur. But mo… |
| `RE-d0066207` | RS029 | Tricount India Blog | 2025-09-25 | product_blog | para-02 | If you’ve ever tried splitting bills over WhatsApp or with a messy spreadsheet, you know the pain. That’s why more group… |

## 9. `All Evidence` — union master table (2,229 rows)

Every evidence item with all 30 columns; blank cells mean the field does not apply to that source type. Use this sheet for cross-family filtering (e.g. `relevance=core` and `product_scope=gpay`).

| Column | What it contains |
|---|---|
| `id` | Stable content-hash evidence ID (RE-xxxxxxxx) |
| `source_id` | RS source ledger ID |
| `source_type` | app_store_review / forum_thread / forum_comment / youtube_comment / news_article / product_blog |
| `family` | Coarse family: app_store_review / reddit / youtube_comment / article |
| `evidence_tier` | first_hand_public or secondary_source |
| `relevance` | core or adjacent (keyword screen; not a verified topic label) |
| `product_scope` | Product(s) named in the item: splitwise / gpay / phonepe / multi_product / product_agnostic |
| `products_mentioned` | Product names detected in the text (semicolon-separated) |
| `published_date` | Publication date (UTC date for app reviews; post/paragraph date otherwise; blank for YouTube) |
| `published_relative` | YouTube relative date label (e.g. “2 years ago”) |
| `excerpt` | Verbatim text after PII redaction |
| `url` | Public URL of the review / comment / thread / paragraph |
| `author_key` | Irreversible hash of author handle (blank where not applicable) |
| `independent_experience` | Mechanical flag: true when one item = one author (not a verification of independence) |
| `redacted` | true if regex PII redaction changed the text |
| `store` | App review store: Google Play (India) or Apple App Store (India) |
| `rating` | App review star rating 1–5 |
| `review_title` | App review headline (where present) |
| `app_version` | App version (where exposed) |
| `subreddit` | Reddit subreddit name |
| `thread_title` | Reddit thread title (for posts and comments) |
| `is_post` | true for Reddit original post, false for comment |
| `depth` | Reddit comment nesting depth (0 = top-level) |
| `helpful_count` | Reddit score / YouTube likes / Apple helpful votes where exposed (may be blank) |
| `video_id` | YouTube video id |
| `video_title` | YouTube video title |
| `article_platform` | Article/blog platform name |
| `article_title` | Article/blog title |
| `external_id` | Native id: review id, Reddit thing id, YouTube comment id, or paragraph order (para-01…) |
| `discussion_id` | Grouping key: thread / video / article / review container |

## 10. `Key Findings` — tabular summary of KF1–KF8

Finding titles and quoted fragments are taken from §3 of `RESEARCH_FINDINGS_INITIAL.md`; connecting phrases in the evidence column are the analyst's. **Direct evidence** is quoted/observed; **AI interpretation** is analyst synthesis; **Counter-evidence / limit** records exceptions; hypotheses link to §8 of the findings doc.

| ID | Finding | Direct evidence (quotes + IDs) | AI interpretation | Counter-evidence / limit | Hypotheses |
|---|---|---|---|---|---|
| **KF1** | Recording is not settling — the 7-day metric is decided after logging, and logging itself is often delayed | “there's a written record of the money owed. It's not a guarantee tool. But at least it's a nudging tool.” [RE-2d57f8ba]; the app “doesn't pay you money automatically, friends still need to be chased for clearing their dues.” [RE-c70fe6a4]; a trip group “took us 2 days after the trip to just add everything” [RE-73c140e3]; clearing rhythms: monthly “monthly once settle pannuvom” [RE-e553e6f9], “every month end or whenever we get our salaries” [RE-850cbdfa], weekly [RE-71f9d7eb], end of trip [RE-b08c07fc], quarterly leftovers with simplify debt [RE-89c47f9c]. | The gap between adding and settling contains three clocks: logging lag, the group's intended clearing cycle, and follow-up lag. A 7-day metric must pin the anchor event (expense date vs record date) and separate deliberate rhythm (monthly/salary/trip-end) from slippage. | Some groups log as expenses happen [RE-6af76f77; RE-301a8cfd] and clear immediately or weekly [RE-d95bf294; RE-71f9d7eb]. Logging-delay accounts cluster in Splitwise free-tier complaints, so their salience may be inflated. | H2, H3 |
| **KF2** | “Not paid yet” is often a timing/liquidity norm, not unwillingness — the app cannot tell the two apart | Paid for whole trips and “waited till next month for every one to settle (when salary arrives)”; friends “disclose upfront that they cash crunch and they would repay on next or next to next month's salary.” [RE-022da486]. Flatmates settle “every month end or whenever we get our salaries.” [RE-850cbdfa]. Couples: “kabhi vo dede kabhi main” [RE-efa7ffba]. Rent is pooled about ₹5k each [RE-9bda74f4]. | A recorded balance is an open item, not automatically an overdue debt. Counting deliberate salary-day or alternating-payment balances as late overstates the behavioural problem. The brief's rule not to assume delayed payment means unwillingness is directly supported. | Not all delay is benign: avoidance, defensiveness and free-riding also appear [RE-2003955f; RE-8c60e707; RE-0139fd63]. The corpus cannot say what share of late balances falls into each bucket. | H4, H5 |
| **KF3** | The social cost of asking is the binding constraint — and the reminders users ask for are the thing the brief forbids | Roommate offended when asked: “will pay bro i remember your money” [RE-31e84c27]; “the bill just sits on the table until I eventually pick it up” and chasing is hated [RE-429c2385]; labels: “chindhi” [RE-a5ecaf53], “miser” [RE-69fd8996], “I dont want to look cheap” [RE-9584df9e]. Users ask for reminders/request: PhonePe “send reminder button” [RE-53f2535b], Splitwise “lacks a payment request feature” [RE-53163f15]. But “I have tried sending nudges through Spltiwise app and email reminders but no luck.” [RE-9584df9e] and “sometimes people ignore the notifications.” [RE-53f2535b]. | Reminders make sending easier but not receiving less offensive; existing nudges/notifications are ignored in these accounts. Under the brief (no automated reminders/nudges), the in-scope lever is a neutral, shared record and an explicit clearing expectation — not automated pressure on the debtor. | Reminder demand is genuine and repeated; some groups normalise chasing (“Chase them shamelessly.” [RE-3f738ea1]). No evidence on whether a better reminder would work — and it is out of scope regardless. | H5, H10 |
| **KF4** | Low-stakes, frequent expenses (meals, outings) are the awkward core; trips have an end-point and settle better | Trips: “We create one for every trip. And then settle up at the end of the trip.” [RE-b08c07fc]; a boys' trip of 6 over 4 days was “a breeze” [RE-abb407e9]; 20-person trip manageable with group leaders [RE-a6814c1c]. Awkwardness is in recurring meals/outings: M28 avoiding going out [RE-429c2385]; always paying ₹500–1,000 [RE-a0ccd2d9]; “miser” label with new friends [RE-69fd8996]. | The 7-day goal is strained most in recurring social meals/groceries (small, ambiguous, no closing point), not one-off trips, which have a deadline, a defined participant list and a closing moment. | Trips also fail: ~₹40k owed after a trip [RE-7511f73f]; 2-day logging backlog [RE-73c140e3]; $2,600 card bill unpaid 12 days after return (non-India context) [RE-64ab3c11]. Small sums are both chased for a year (₹500 [RE-0139fd63]) and written off (₹25k [RE-38c352a8]). | H11 |
| **KF5** | Couples mostly reject the debt-ledger frame; “shared expenses” for them means pooling, ratios, alternating or tracking — not receivables | Stigma: “Pati patni bc splitwise kar rahe h. Shaadi kyu kare the ??” [RE-42a291fa]; “I would actually call off the marriage if my partner puts up expenses on splitwise” [RE-11ab1a8a]; “Is this your husband or your flatmate?” [RE-0df9add5]; “Putting all shared expenses on Splitwise makes your whole relationship transactional.” [RE-a38796d2]. Alternatives: pooled money [RE-be903164], income ratio [RE-b381c6e2], vacations only / 50-50 [RE-4987ea3e; RE-172fa6a6], alternating payment [RE-efa7ffba], common expenses marked in Splitwise and cleared at the end [RE-e11601e6]. Tools assume all-shared or all-separate; a couple is “stuck on a shared Excel sheet for a year” [RE-df94465c]. | For couples a receivables ledger can create the relational problem it is meant to solve. The job is shared visibility and fair contributions (including non-cash ones), not 7-day settlement of a debt. | Some married couples use Splitwise for years [RE-af71bc12] or build their own tool [RE-9941b0c7]. Stigma quotes are Reddit opinions, not a survey. Non-India couples-video comments [RE-6fccccf5; RE-1ee4947c] are excluded from India claims. | Exploratory (couples interview probe) |
| **KF6** | People check and doubt numbers; trust comes from visibility and an audit trail, and it breaks when records vanish | Manual checks: pen and bill with initials [RE-87b8207a]; bills retained and attached — “Kisi k Mann mein doubt hone ka chance hi mat do. Keep it clear.” [RE-0c42687b]; UPI screenshots and remarks [RE-378a8fce]. Doubt: simplified-debt computation questioned [RE-37df56b6]. Disappearing records: “Split groups keep disappearing!” [RE-104d47f1]; “What if i dont remember the name?” [RE-87ed4253]; pending split buried after a week [RE-01f856ea; RE-3f4150d8; RE-d4d4b391]. PhonePe: money diverted to a split [RE-9553a631], not added to account [RE-1bcb66cc], balance ₹50 less [RE-94bf7a2e]; consent before adding [RE-d32d5814]; delete/exit split [RE-361dcd44]. | Trust = correctness/auditability + persistence/findability. Google Pay's stated problem is retrieval (pending items invisible unless you remember the group name); PhonePe's is control and legibility of money movement. Both erode the shared-record function. | Many users simply call the app easy without discussing verification [RE-5765edb4; RE-71f9d7eb]. No evidence quantifies whether trust failures delay settlement. | H9 |
| **KF7** | UPI-native group splitting is widely mentioned but the public evidence on it is thin; payment rails are not the same as settlement discipline | Redditors recommend GPay split: “gpay has split option” [RE-8b13ab93; RE-c9287196; RE-713ed2e7; RE-09baa0f7]. PhonePe tried and called “spot on” [RE-3fc6357b]; group + UPI settlement [RE-f1301e88]. Mint says Splitwise remains “the top choice” despite GPay's group split (reported claim) [RE-b66b2619]. Direct public evidence is only 19 Google Pay + 5 PhonePe app reviews, dominated by a 2026 GPay wave about vanishing/buried pending splits [RE-104d47f1; RE-01f856ea; RE-3f4150d8]. | UPI apps own money movement and distribution, so group split is a natural first attempt. Their review evidence points to visibility/control failures, not to settlement norms. No comparison of settlement speed across products is possible from this corpus. | Volume is too small; the GPay review wave may reflect a UI change and complaint-biased feeds; nothing measures the share of split users per app. 13 YouTube comments are mostly help/how-to questions, only 1 mentions GPay. | — |
| **KF8** | Public evidence is complaint-skewed and asymmetric across the three products, so it can frame the problem but not rank products or estimate rates | Splitwise accounts for 1,900 of 2,229 items by product scope (85.2%); 1,795 are Splitwise app reviews, of which 886 (49.4%) are 1★. Raw keyword presence in Splitwise reviews: limit 468 (26.1%), free 423 (23.6%), subscription 306 (17.0%), ads 164 (9.1%); settle 142 (7.9%), remind 13 (0.7%), roommate 29 (1.6%), upi 33 (1.8%). Examples: “allow only 3 expenses per day” [RE-0442d737]; “Can't add any more expenses today with free account.” [RE-34c66e3a]; “unskippable ads between every expense” [RE-02b5d55c]; “The paid tier is too expensive for me” [RE-92440a95]. | The Splitwise review stream mostly measures monetisation resentment and logging friction; Reddit/Mint supply most of the behavioural depth. Google Pay and PhonePe evidence is too thin to characterise their users. Product choice is a strategic trade-off, not a ranking. | Self-selected posters, partial Reddit captures, two flagged non-India sources (RS068, RS023), keyword screening not hand-verified per item. No rates, shares, product preference or causal effects can be inferred. | — |

## 11. `Part 1 Questions` — tabular summary of Q1–Q9

Short answers condense §4.1–4.9 of `RESEARCH_FINDINGS_INITIAL.md`; key evidence IDs are the main IDs cited in those sections. Every ID in the two synthesis tables is validated against `data/research_corpus.json` when this script runs.

| ID | Part 1 question | Short answer | Evidence strength | Key evidence IDs | Hypotheses |
|---|---|---|---|---|---|
| **Q1** | Why do people add shared expenses, and what do they expect next? | To make the claim impersonal, fair and remembered: a shared written record instead of mental math and awkward asks. They expect a correct net position, the fair split rule to be applied (common vs personal, participants per item) and a clear next step/moment to clear. | Moderate qualitative | RE-2d57f8ba; RE-c70fe6a4; RE-c8442602; RE-de75a982; RE-5f718f49; RE-301a8cfd; RE-e11601e6; RE-9bda74f4; RE-87b8207a; RE-436321c6; RE-4cfa136c; RE-71f9d7eb; RE-e553e6f9; RE-9baddf34; RE-14ed0501; RE-1d1d4646 | H1 |
| **Q2** | What happens between adding an expense and settling it? | Three overlapping clocks: logging lag (backlogs, “2 days after the trip”), the group's clearing cycle (weekly, month-end/salary, end-of-trip, quarterly leftovers), and follow-up lag. Clearing often happens through netting/simplify-debt, offsets or turn-taking rather than an app payment; the written record is treated as a nudging aid, not a guarantee. | Moderate qualitative | RE-2d57f8ba; RE-c70fe6a4; RE-73c140e3; RE-7511f73f; RE-d2b19234; RE-436321c6; RE-301a8cfd; RE-0c42687b; RE-89c47f9c; RE-850cbdfa; RE-e553e6f9; RE-71f9d7eb; RE-b08c07fc; RE-6af76f77; RE-2566f0d2; RE-378a8fce; RE-14ed0501; RE-df94465c; RE-81cf06d9 | H2, H3, H6 |
| **Q3** | Why do some people settle in days and others in months? | Faster where a shared norm/habit exists, people see each other daily, there is a clear endpoint (trip/house week) or the tool is already open. Slower where payment is timed to salary (liquidity, not refusal), asking is avoided or resented, the record is missing/buried, or someone is free-riding. Stated reasons only; no rates. | Qualitative only — stated reasons and anecdotes, no rates | RE-d95bf294; RE-eaadd636; RE-2945fd36; RE-dfcf8992; RE-850cbdfa; RE-c444f791; RE-713ed2e7; RE-71f9d7eb; RE-b08c07fc; RE-abb407e9; RE-022da486; RE-7511f73f; RE-429c2385; RE-6f0920b5; RE-31e84c27; RE-4002f129; RE-9584df9e; RE-8c60e707; RE-2003955f; RE-2d57f8ba; RE-01f856ea; RE-0139fd63; RE-38c352a8; RE-7ac03bb5 | H3, H4, H5 |
| **Q4** | How do people settle in practice (app / UPI / cash) and what happens afterwards? | UPI routes (GPay/PhonePe group split, direct UPI, UPI screenshots + remarks), cash pools/kitty and one-person pooling, and non-payment clearing: simplify-debt netting, turn-taking, cycles, rent/deposit offsets, repair add-ons and appliance buy-outs with depreciation. Afterwards: group-chat banter/norms, budget tracking, or relationship strain (stop paying first, stop going out, write-off, blocking). | Moderate qualitative; no payment data collected or needed | RE-c9287196; RE-8b13ab93; RE-713ed2e7; RE-09baa0f7; RE-3fc6357b; RE-f1301e88; RE-378a8fce; RE-97866c35; RE-bc2bfea2; RE-9bda74f4; RE-89c47f9c; RE-2566f0d2; RE-1d1d4646; RE-e553e6f9; RE-81cf06d9; RE-b154817e; RE-b4c52bc7; RE-89449a7d; RE-b60e6717; RE-850cbdfa; RE-b365db60; RE-65b34bcb; RE-e11601e6; RE-7ee9491b; RE-a01a9041; RE-38c352a8; RE-0139fd63; RE-2d57f8ba | H6 |
| **Q5** | Who pays first and who settles last — and what is our own role in the evidence? | The narrators are mostly self-identified payers, trackers and chasers; roles can be shared or assigned (friends upload on someone's behalf, group leaders manage a 20-person trip), and the “always behind” person is described by others but rarely posts. No population answer is possible; public posts over-represent the payer role. | Qualitative; strong self-selection / role bias | RE-a0ccd2d9; RE-6f0920b5; RE-429c2385; RE-9584df9e; RE-301a8cfd; RE-87b8207a; RE-0c42687b; RE-e553e6f9; RE-5f718f49; RE-33f2ad4e; RE-69fd8996; RE-a6814c1c; RE-2d57f8ba; RE-0139fd63; RE-11534bc9 | H7, H8 |
| **Q6** | What do people check, trust or doubt in balances? | They verify against source artefacts: pen-and-bill initials, retained/attached bills, UPI screenshots and remarks, spreadsheets. They doubt simplified-debt math and manual utility calculations. Trust breaks when pending items vanish or money moves unexpectedly (GPay groups disappearing; PhonePe split deductions not reaching the account); consent and exit controls matter. | Moderate qualitative | RE-87b8207a; RE-0c42687b; RE-378a8fce; RE-14ed0501; RE-37df56b6; RE-7511f73f; RE-a6814c1c; RE-9baddf34; RE-104d47f1; RE-87ed4253; RE-01f856ea; RE-3f4150d8; RE-d4d4b391; RE-9cbb1fa2; RE-9553a631; RE-1bcb66cc; RE-94bf7a2e; RE-d32d5814; RE-361dcd44; RE-49e05bd6; RE-0d6f29f6; RE-5765edb4; RE-71f9d7eb | H9 |
| **Q7** | What do people say outside the app about money owed? | Group chat (especially WhatsApp) is where balances are raised and norms negotiated. Direct asks can bring offence, delay, mockery, labels (“chindhi”, “miser”, “cheap”) and, for couples, stigma as transactional. Some groups normalise chasing or say “Clear my Splitwise”; Hinglish/Tamil code-mixing is the register. | Rich qualitative; conflict-skewed | RE-378a8fce; RE-b365db60; RE-65b34bcb; RE-850cbdfa; RE-a01a9041; RE-31e84c27; RE-6f0920b5; RE-4002f129; RE-0139fd63; RE-a5ecaf53; RE-69fd8996; RE-9584df9e; RE-5d321efe; RE-42a291fa; RE-11ab1a8a; RE-0df9add5; RE-a38796d2; RE-c8442602; RE-3f738ea1; RE-a6814c1c; RE-11534bc9; RE-33f2ad4e; RE-e553e6f9; RE-5dac2fee | H10 |
| **Q8** | Differences by group type, size and amounts | Group type changes the rule to agree and the clearing trigger: flatmates (common vs personal, fixed vs usage, guests, leavers, appliance buy-outs), friends/meals (small, frequent, awkward), trips (participant tracking, pools, end-of-trip), couples (pooled/ratio/alternating/vacations; debt frame rejected), office/family (thin evidence). Size amplifies coordination (one unwilling member can block a large group); amounts show no monotonic effect — ₹500 is chased for a year, ₹25k is written off. | Moderate for flatmates/friends/trips/couples; thin for office/family; anecdotal for size and amounts | RE-9bda74f4; RE-87b8207a; RE-702dbb3a; RE-09aa8340; RE-89449a7d; RE-b4c52bc7; RE-b60e6717; RE-a01a9041; RE-850cbdfa; RE-71f9d7eb; RE-5765edb4; RE-9baddf34; RE-429c2385; RE-a0ccd2d9; RE-69fd8996; RE-1d1d4646; RE-e553e6f9; RE-436321c6; RE-97866c35; RE-bc2bfea2; RE-b08c07fc; RE-abb407e9; RE-a6814c1c; RE-73c140e3; RE-64ab3c11; RE-0c42687b; RE-14ed0501; RE-42a291fa; RE-11ab1a8a; RE-0df9add5; RE-a38796d2; RE-be903164; RE-b381c6e2; RE-4987ea3e; RE-172fa6a6; RE-efa7ffba; RE-290c1c24; RE-df94465c; RE-8bb6feda; RE-d2e0d555; RE-9584df9e; RE-0139fd63; RE-38c352a8; RE-7ac03bb5; RE-9cee00c8 | H11 |
| **Q9** | Consistent unmet needs | Most consistent across group types: (1) fair, explicit sharing rules; (2) visibility/findability of pending balances; (3) trustworthy, auditable balances; (4) a way to clear without a personal awkward ask; (5) unlimited low-friction logging. Asked for but out of scope: reminder/request buttons and in-app UPI settlement. Also: non-debt couple/household tracking; plain language and code-mixed copy. | Qualitative synthesis — ranking reflects recurrence in a purposeful sample, not frequency | RE-9bda74f4; RE-702dbb3a; RE-09aa8340; RE-436321c6; RE-4cfa136c; RE-88ef63d9; RE-3d858d22; RE-104d47f1; RE-87ed4253; RE-01f856ea; RE-3f4150d8; RE-d4d4b391; RE-87b8207a; RE-0c42687b; RE-37df56b6; RE-429c2385; RE-31e84c27; RE-a5ecaf53; RE-69fd8996; RE-c8442602; RE-de75a982; RE-0442d737; RE-34c66e3a; RE-02b5d55c; RE-92440a95; RE-b5ac1a9b; RE-3ac908ac; RE-53f2535b; RE-53163f15; RE-65b34bcb; RE-df94465c; RE-e11601e6; RE-a6814c1c; RE-9baddf34 | H11, H12 |

## 12. Field conventions and caveats

| Field | Values / notes |
|---|---|
| `id` | Stable content-hash evidence ID (`RE-` + 8 hex chars); resolves in `data/research_corpus.json` and Appendix A of the findings doc. Sequential `RE0001`-style IDs are obsolete. |
| `source_id` | Fixed ledger ID `RS001`–`RS073`; join to the `Sources` sheet. |
| `source_type` | `app_store_review`, `forum_thread`, `forum_comment`, `youtube_comment`, `news_article`, `product_blog`. |
| `family` | `app_store_review`, `reddit`, `youtube_comment`, `article`. |
| `evidence_tier` | `first_hand_public` (2,089) or `secondary_source` (140). |
| `relevance` | `core` (1,067) or `adjacent` (1,162). Keyword screen only; `adjacent` exists only for Splitwise reviews (logging/monetisation friction). |
| `product_scope` | Assigned from product mentions: `splitwise` 1,900; `product_agnostic` 278; `gpay` 30; `multi_product` 11; `phonepe` 10. Not a usage measure. |
| `published_date` | UTC date for app reviews; post/comment date for Reddit; publication date for articles; empty for YouTube (use `published_relative`). |
| `helpful_count` | Reddit score / YouTube like count / Apple helpful count where exposed; stored as a number in the XLSX (text in the CSVs) and blank where the platform does not expose it. |
| `author_key` | Irreversible hash (no raw usernames anywhere in the corpus or tables). |
| `redacted` | `true` only when regex PII redaction changed the text; absence of redaction does not mean the text has no self-identified details. |
| Raw counts | App-review raw counts (Sources sheet) count both sorts before de-duplication; Reddit raw = captured posts + comments; YouTube raw = top-level comments fetched; article raw = parsed paragraphs. |

**Bottom line:** these tables make the evidence auditable and filterable, but they remain a convenience sample. Use them for traceable quotes and hypothesis generation; do not compute settlement rates or product shares from them.

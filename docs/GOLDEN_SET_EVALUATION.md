# Golden Set Evaluation — Splitwise (author-confirmed labels)

**Evaluated:** 2026-12-25T12:32:35+00:00 · **Golden set:** `data/research_golden_set.json` v1.0 (built 2026-12-25; labels confirmed by the author 2026-12-25T12:29:52+00:00) · **Engine:** `deterministic_heuristic`, no LLM (`use_llm=False`, 0 LLM calls), not persisted to `data/engine.db`.

> **Status: FINAL for golden set v1.0 — labels AI-drafted, then author-confirmed as drafted.** The 22 gold labels were drafted by the AI assistant from the verbatim excerpts, then reviewed and **confirmed as drafted by the study author on 2026-12-25** (all 22 items, no label changes; `label_source = author_confirmed_ai_drafts`, `author_verified = true`, `author_verified_at = 2026-12-25T12:29:52+00:00`). Single labeler, no independent second annotator, no inter-annotator agreement; this is not blind hand-labelling from scratch. The 22-row review record is [`GOLDEN_SET_REVIEW_SHEET.md`](GOLDEN_SET_REVIEW_SHEET.md).
>
> **The analyzer was frozen before this set was drawn and was not tuned on it.** Any label change or rule change after this point is logged as a before/after revision, the same way the benchmark's B16 revision is disclosed.

## 1. What this is

This is the **hold-out quality check on real Splitwise-scoped public evidence**, separate from the seed benchmark (`data/benchmark.json`, 22/22 development-set upper bound). The golden set reuses the engine's taxonomy — settlement timing (`fast`, `within_7`, `after_7`, `periodic`, `unclear`), evidence type, and behavioural themes — and the same outcome precedence as Mode 6:

- **`agreement`** — timing, evidence type and theme set all match.
- **`partial`** — timing matches, but evidence type and/or the theme set differ.
- **`disagreement`** — the timing label differs (the primary outcome).
- **`error`** — the engine raised an exception (none in this run).

The 22 items are **13 stratified-random + 9 targeted**. The two parts answer different questions and are always reported separately:

- **Random 13** — one seeded draw from the Splitwise-scoped research corpus, stratified across review / Reddit / YouTube / news source families. It shows what a random slice of this public evidence looks like.
- **Targeted 9** — judgemental selection for timing-class coverage (the random draw produced no fast/within_7/after_7/periodic items) and boundary/adversarial cases. It shows whether the engine handles stated timings, negations and decoys. It is **not** a random sample.

## 2. Sample design and composition

**Frame:** Splitwise-scoped research corpus (product_scope == 'splitwise'), except the youtube stratum which is defined as the top-level comments on RS011/RS020 (3 comments). **Seed:** `SPLITWISE-GOLDEN-2026-12-25`; Python `random.Random(seed)`, frames sorted by evidence ID, one `random.sample(frame, n)` per stratum in the listed order. `scripts/build_golden_set.py` replays the draw and asserts it matches the embedded selection.

| Stratum | Drawn | Frame size | Definition |
| --- | ---: | ---: | --- |
| `review_core` | 5 | 633 | Splitwise app-store reviews (Google Play + Apple, India), relevance=core |
| `review_adjacent` | 1 | 1,162 | Splitwise app-store reviews, relevance=adjacent (logging/monetisation friction only) |
| `reddit_core` | 5 | 95 | Splitwise Reddit posts/comments (forum_thread + forum_comment), relevance=core |
| `youtube` | 1 | 3 | Top-level YouTube comments on the two Splitwise-relevant videos RS011 and RS020 (3 comments; one is product_a… |
| `news` | 1 | 9 | Splitwise news-article paragraphs (secondary source), relevance=core |

**Random draw (seed `SPLITWISE-GOLDEN-2026-12-25`):** `review_core` → `RE-78411cb4`, `RE-18807f92`, `RE-f994332b`, `RE-fcfa91ed`, `RE-b6aeb9df`; `review_adjacent` → `RE-69693265`; `reddit_core` → `RE-0c42687b`, `RE-87b8207a`, `RE-3aa4fd93`, `RE-c2f996a0`, `RE-df94465c`; `youtube` → `RE-3d858d22`; `news` → `RE-de75a982`.

**Why 9 items are targeted.** All 13 random items carry gold timing `unclear`: in the Splitwise-scoped public corpus, reviews are dominated by monetisation and entry-limit friction, and the discussion posts rarely state a settlement duration. A random draw alone therefore cannot test whether timing labels are *correct* when a timing is present, only whether the engine *restrains* itself when none is. The targeted items add class coverage (`fast`, `within_7`, `periodic`, `after_7`) and three kinds of trap: a negated "immediately" (G17), a numeric duration attached to logging rather than settling (G21), and payout legs that cross the seven-day boundary (G22).

| ID | Evidence | Corpus stratum | Targeting goal | Reason |
| --- | --- | --- | --- | --- |
| G14 | `RE-f0d2a70c` | reddit_core | timing class: fast (the only in-corpus example of same-hour group-trip settleme… | Random draw produced no fast item; this is the clearest fast-settlement example in the Splitwise-scoped corpus. Non-India context: RS068 (r/Travel_Ha… |
| G15 | `RE-dfcf8992` | outside_splitwise_random_frame | timing class: within_7; advice-with-duration case | Explicit 'within a week' phrasing in response to the same AskIndia thread as G19; product_agnostic scope (outside the Splitwise-scoped random frame). |
| G16 | `RE-71f9d7eb` | outside_splitwise_random_frame | timing class: within_7 vs periodic boundary (weekly batch settlement) | The clearest 'settle by end of week' phrasing in the corpus; multi_product scope (Splitwise + GPay) so outside the Splitwise-scoped random frame. |
| G17 | `RE-e553e6f9` | reddit_core | timing class: periodic; adversarial negated 'immediately' | Rhetorical 'Do we immediately settle up? Nah... monthly once settle pannuvom' is the clearest negated-immediate trap and a real monthly clearing rhyt… |
| G18 | `RE-2945fd36` | reddit_core | timing class: periodic; advice containing 'periodically' | Short advice comment in the same r/india thread as G16 that names 'periodically' plus the awkward-conversation reason. |
| G19 | `RE-9584df9e` | reddit_core | timing class: after_7; multi-duration post about friends who have not paid | The original post behind G15: 'few weeks, few in months... (>1 year)' plus nudges 'no luck', 'email reminders' and 'look cheap'. |
| G20 | `RE-022da486` | reddit_core | timing class: after_7; salary-timed repayment (liquidity, not unwillingness) | Explicit 'waited till next month... (when salary arrives)' and 'next or next to next month's salary' - the clearest salary-linked after-7 case in the… |
| G21 | `RE-73c140e3` | reddit_core | timing decoy: '2 days after the trip to just add everything' is logging lag, no… | Adversarial numeric-duration decoy ('2 days') attached to recording; shares a thread with G09. |
| G22 | `RE-742d64d6` | review_core | adversarial payout delay: two 3-5 business-day legs spanning the 7-day boundary | The only Splitwise Pay payout-delay review in the corpus; tests payout-delay classification and boundary crossing. |

**Composition of the 22 author-confirmed labels** (AI-drafted, confirmed as drafted by the author on 2026-12-25):

| Dimension | Composition |
| --- | --- |
| Selection | stratified random 13 · targeted 9 |
| Timing | fast 1 · within_7 2 · after_7 2 · periodic 2 · unclear 15 |
| Evidence type | first_hand_experience 13 · advice 4 · opinion 5 |
| Difficulty | clear 6 · ambiguous 12 · adversarial 4 |
| Source type | app_store_review 7 · forum_comment 11 · forum_thread 2 · youtube_comment 1 · news_article 1 |
| Themes (multi-label) | social_discomfort 3 · cash_flow_constraints 1 · forgetfulness 1 · incorrect_expense_records 2 · group_expectations 5 · trust_and_accountability 1 · convenience_and_fewer_transfers 1 · product_friction 9 · empty sets 4 |

## 3. Headline results

| Set | n | Timing match | Evidence-type match | Themes exact set | Agreement / partial / disagreement / error | Macro theme Jaccard |
| --- | ---: | --- | --- | --- | --- | ---: |
| **Random 13** | 13 | 13/13 (100.0%) | 6/13 (46.2%) | 5/13 (38.5%) | 3 / 10 / 0 / 0 | 38.5% |
| **Targeted 9** | 9 | 6/9 (66.7%) | 9/9 (100.0%) | 5/9 (55.6%) | 3 / 3 / 3 / 0 | 63.0% |
| **All 22** | 22 | 19/22 (86.4%) | 15/22 (68.2%) | 10/22 (45.5%) | 6 / 13 / 3 / 0 | 48.5% |

- **Timing agreement, all 22:** 19/22 (86.4%; Wilson 95% CI 66.7–95.3%). Read with care: 15/22 gold labels are `unclear`, and all 13 random items are `unclear`; the overall figure is dominated by correct restraint on absent timing.
- **Timing agreement, random 13:** 13/13 (100.0%; Wilson 95% CI 77.2–100.0%) — the engine did not assign a settlement duration to any of the 13 (including the decoys in this part: reporting window 'months' G01, entry limits '3x entries per day' G05 and '2 expenses in a day' G06, and the card cycle + Excel tenure G11, all left `unclear`).
- **Timing agreement, targeted 9:** 6/9 (66.7%; Wilson 95% CI 35.4–87.9%) — the engine got the three `unclear` traps right (G21 logging lag, G22 payout legs) and correctly ignored the negated 'immediately' (G17, `periodic`), but missed three of the four longest-duration items: G18 (`periodically`), G19 (`few weeks / months / >1 year`), G20 (`next month / salary`).
- **Evidence-type agreement:** 15/22 (68.2%; Wilson 95% CI 47.3–83.6%) (random 6/13; targeted 9/9).
- **Theme exact-set agreement:** 10/22 (45.5%; Wilson 95% CI 26.9–65.3%); macro Jaccard 48.5%. Themes are the weakest field.

## 4. Per-item results — random 13

Gold labels are the author-confirmed labels (AI-drafted, confirmed as drafted on 2026-12-25). Engine = deterministic analyzer output on the same excerpt. Only differences are shown in the Themes column (`gold → engine`).

| ID | Evidence | Stratum | Gold timing | Engine timing | Gold type | Engine type | Themes (gold → engine) | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| G01 | `RE-78411cb4` | review_core | `unclear` | `unclear` | `opinion` | `first_hand_experience` | `product_friction` | **partial** |
| G02 | `RE-18807f92` | review_core | `unclear` | `unclear` | `opinion` | `first_hand_experience` | `product_friction` → — | **partial** |
| G03 | `RE-f994332b` | review_core | `unclear` | `unclear` | `first_hand_experience` | `first_hand_experience` | — | **agreement** |
| G04 | `RE-fcfa91ed` | review_core | `unclear` | `unclear` | `opinion` | `first_hand_experience` | `product_friction` → — | **partial** |
| G05 | `RE-b6aeb9df` | review_core | `unclear` | `unclear` | `first_hand_experience` | `first_hand_experience` | `product_friction` | **agreement** |
| G06 | `RE-69693265` | review_adjacent | `unclear` | `unclear` | `opinion` | `opinion` | `product_friction` | **agreement** |
| G07 | `RE-0c42687b` | reddit_core | `unclear` | `unclear` | `first_hand_experience` | `first_hand_experience` | `incorrect_expense_records`, `group_expectations` → — | **partial** |
| G08 | `RE-87b8207a` | reddit_core | `unclear` | `unclear` | `first_hand_experience` | `first_hand_experience` | `incorrect_expense_records`, `group_expectations` → `trust_and_accountability` | **partial** |
| G09 | `RE-3aa4fd93` | reddit_core | `unclear` | `unclear` | `advice` | `unknown` | — | **partial** |
| G10 | `RE-c2f996a0` | reddit_core | `unclear` | `unclear` | `advice` | `unknown` | `group_expectations` → — | **partial** |
| G11 | `RE-df94465c` | reddit_core | `unclear` | `unclear` | `first_hand_experience` | `first_hand_experience` | `product_friction`, `forgetfulness` → `social_discomfort`, `trust_and_accountability` | **partial** |
| G12 | `RE-3d858d22` | youtube | `unclear` | `unclear` | `first_hand_experience` | `unknown` | `product_friction` → — | **partial** |
| G13 | `RE-de75a982` | news | `unclear` | `unclear` | `first_hand_experience` | `unknown` | `group_expectations` → — | **partial** |

Random-part reading: **timing 13/13, no errors, 3 full agreements** (G03, G05, G06). The 10 partials are all evidence-type and/or theme differences — mainly reviews with a personal pronoun labelled `first_hand_experience` by the engine where the gold label says `opinion` because the review is a feature request or general complaint (G01, G02, G04), and forum/YouTube/news comments the engine could not type (`unknown`: G09, G10, G12, G13) or theme (G07, G08, G11, G12, G13).

## 5. Per-item results — targeted 9

| ID | Evidence | Gold timing | Engine timing | Engine timing evidence | Gold type | Engine type | Themes (gold → engine) | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| G14 | `RE-f0d2a70c` | `fast` | `fast` | “within an hour” | `first_hand_experience` | `first_hand_experience` | — | **agreement** |
| G15 | `RE-dfcf8992` | `within_7` | `within_7` | “within a week” | `advice` | `advice` | `social_discomfort` → `group_expectations` | **partial** |
| G16 | `RE-71f9d7eb` | `within_7` | `within_7` | “for a week” | `first_hand_experience` | `first_hand_experience` | — | **agreement** |
| G17 | `RE-e553e6f9` | `periodic` | `periodic` | “monthly once settle” | `first_hand_experience` | `first_hand_experience` | `group_expectations`, `convenience_and_fewer_transfers` → — | **partial** |
| G18 | `RE-2945fd36` | `periodic` | `unclear` | — | `advice` | `advice` | `social_discomfort` | **disagreement** |
| G19 | `RE-9584df9e` | `after_7` | `unclear` | — | `first_hand_experience` | `first_hand_experience` | `social_discomfort`, `trust_and_accountability` → `social_discomfort`, `trust_and_accountability`, `product_friction` | **disagreement** |
| G20 | `RE-022da486` | `after_7` | `unclear` | — | `first_hand_experience` | `first_hand_experience` | `cash_flow_constraints` | **disagreement** |
| G21 | `RE-73c140e3` | `unclear` | `unclear` | — | `first_hand_experience` | `first_hand_experience` | `product_friction` | **agreement** |
| G22 | `RE-742d64d6` | `unclear` | `unclear` | — | `opinion` | `opinion` | `product_friction` → — | **partial** |

Targeted readings:

- **G14 (`fast`)** — engine quoted `within an hour` and returned `fast` (0.0–0.04 days), `first_hand_experience`, empty themes. It did not misread 'a week' (trip length). Full agreement.
- **G15 (`within_7`)** — engine quoted `within a week` (0.0–7.0 days) and `advice`; theme difference only: engine `group_expectations` vs gold `social_discomfort`.
- **G16 (`within_7`)** — engine quoted `for a week` (7.0–7.0 days), `first_hand_experience`, empty themes. Full agreement with the confirmed label; the `periodic` alternative reading was flagged at review and the author confirmed `within_7` on 2026-12-25 (see §10).
- **G17 (`periodic`)** — adversarial negated 'immediately'. Engine quoted `monthly once settle`, returned `periodic` (did **not** fire on the negated 'immediately'), `first_hand_experience`. Theme set missed (`[]` vs gold `[group_expectations, convenience_and_fewer_transfers]`) → partial.
- **G18 (`periodic`)** — engine returned `unclear` (`no_timing_signal`) for 'clear your dues periodically'. **Timing disagreement.**
- **G19 (`after_7`)** — engine returned `unclear` (`unsettled_without_duration`, `unsettled=True`), i.e. it recognised non-payment but not the stated durations ('few weeks, few in months… >1 year'). **Timing disagreement**; it also added `product_friction` (arguable, see §10).
- **G20 (`after_7`)** — engine returned `unclear` (`no_timing_signal`) for 'waited till next month… (when salary arrives)' and 'next or next to next month's salary'. **Timing disagreement.**
- **G21 (`unclear`)** — adversarial logging-lag decoy ('2 days after the trip to just add everything'). Engine returned `unclear` (`no_timing_signal`) and `product_friction` (`daily limits`). Full agreement.
- **G22 (`unclear`)** — adversarial payout legs ('3-5 business days' pending + '3-5 business days' withdrawal). Engine returned `unclear` (did not mislabel a payout leg as settlement timing) and `opinion`; theme missed (`[]` vs gold `[product_friction]`). Partial.

## 6. Timing in detail

**Gold → engine timing confusion** (rows = gold, columns = engine).

| Gold ↓ / Engine → | `fast` (Fast (0–1 day)) | `within_7` (Within 7 days) | `after_7` (After 7 days) | `periodic` (Periodic by design) | `unclear` (Unclear) | Gold n |
| --- | --- | --- | --- | --- | --- | --- |
| `fast` | 1 | 0 | 0 | 0 | 0 | 1 |
| `within_7` | 0 | 2 | 0 | 0 | 0 | 2 |
| `after_7` | 0 | 0 | 0 | 0 | 2 | 2 |
| `periodic` | 0 | 0 | 0 | 1 | 1 | 2 |
| `unclear` | 0 | 0 | 0 | 0 | 15 | 15 |
| **Column total** | **1** | **2** | **0** | **1** | **18** | **22** |

Correct timing cells: `fast` 1, `within_7` 2, `after_7` 0, `periodic` 1, `unclear` 15 → **19/22**.

**Timing cues the engine quoted on items it got right** (exact spans, for audit):

| ID | Gold timing | Engine timing evidence | Basis | Days min–max |
| --- | --- | --- | --- | --- |
| G14 | `fast` | “within an hour” | duration_0_1_day | 0.0–0.04 |
| G15 | `within_7` | “within a week” | duration_2_7_days | 0.0–7.0 |
| G16 | `within_7` | “for a week” | duration_2_7_days | 7.0–7.0 |
| G17 | `periodic` | “monthly once settle” | periodic_phrase:monthly cadence | — |

**What this does and does not show.** On 19/22 items the engine's timing label matched the gold label, including every 'no timing stated' random item and the three adversarial decoys (G17 negated immediate, G21 logging lag, G22 payout legs). The three misses (G18–G20) are all *stated* durations or rhythms outside the intersection of the analyzer's existing vocabulary: 'periodically', 'few weeks / months / >1 year', 'next month / salary'. That pattern is consistent with a lexicon gap, not a wrong interpretation of the text — but the sample is too small, and the labels are single-labeler AI drafts confirmed as drafted by the author (not independent hand-labels), so this does not support a general timing-accuracy claim.

## 7. Evidence type and themes

**By gold evidence type** (descriptive; tiny n):

| Gold evidence type | n | Timing match | Type match | Themes exact | Items |
| --- | --- | --- | --- | --- | --- |
| `first_hand_experience` | 13 | 11/13 | 11/13 | 6/13 | G03, G05, G07, G08, G11, G12, G13, G14, G16, G17, G19, G20, G21 |
| `advice` | 4 | 3/4 | 2/4 | 2/4 | G09, G10, G15, G18 |
| `opinion` | 5 | 5/5 | 2/5 | 2/5 | G01, G02, G04, G06, G22 |

Evidence-type mismatches (7/22):

| ID | Gold type | Engine type | Engine basis | Gold rationale |
| --- | --- | --- | --- | --- |
| G01 | `opinion` | `first_hand_experience` | `app_store_review_personal_experience` | Feature request ('it should be there, it is very important') about monthly totals; no settlement event is reported, so the app-store convention gives opinion. |
| G02 | `opinion` | `first_hand_experience` | `app_store_review_personal_pronoun` | General complaint about monetisation ('super greedy', 'not paying for Pro') with no specific personal settlement event. |
| G04 | `opinion` | `first_hand_experience` | `app_store_review_personal_pronoun` | General complaint and recommendation about limits and Pro pricing; no personal settlement event. |
| G09 | `advice` | `unknown` | `no_evidence_type_signal` | Offers help to the founder ('may help you launch offers or marketing strategies'); it is not a first-hand settlement account despite 'current user of Splitwise… |
| G10 | `advice` | `unknown` | `no_evidence_type_signal` | Second-person recommendation to the OP ('use Splitwise and keep personal things separate'). |
| G12 | `first_hand_experience` | `unknown` | `no_evidence_type_signal` | Own group's practice ('hum log... collect karte hai' = 'we collect'). |
| G13 | `first_hand_experience` | `unknown` | `no_evidence_type_signal` | Quoted user speaks about her own practice ('I enjoy organising travel, I wouldn't take on the role of the orchestrator of a trip without the app'). |

Two patterns: the engine reads a personal pronoun or personal-use phrase in a review as `first_hand_experience` where the gold convention says a feature request / general complaint is `opinion` (G01, G02, G04); and it has no evidence-type signal for short imperatives without 'you' (G10), meta comments (G09), Roman-script Hindi (G12) or quoted speech in a news paragraph (G13) — all `unknown`.

**Themes.** Exact-set agreement 10/22 (45.5%); macro Jaccard 48.5%. Micro-averaged over (example, theme) pairs: precision 61.5%, recall 34.8%, F1 44.4% (tp 8, fp 5, fn 15; gold labels 23).

| Theme | Gold | Pred | TP | FP | FN | Prec. | Rec. | Gold items missed | False positives |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `social_discomfort` | 3 | 3 | 2 | 1 | 1 | 66.7% | 66.7% | G15 | G11 |
| `cash_flow_constraints` | 1 | 1 | 1 | 0 | 0 | 100.0% | 100.0% | — | — |
| `forgetfulness` | 1 | 0 | 0 | 0 | 1 | — | 0.0% | G11 | — |
| `incorrect_expense_records` | 2 | 0 | 0 | 0 | 2 | — | 0.0% | G07, G08 | — |
| `group_expectations` | 5 | 1 | 0 | 1 | 5 | 0.0% | 0.0% | G07, G08, G10, G13, G17 | G15 |
| `trust_and_accountability` | 1 | 3 | 1 | 2 | 0 | 33.3% | 100.0% | — | G08, G11 |
| `convenience_and_fewer_transfers` | 1 | 0 | 0 | 0 | 1 | — | 0.0% | G17 | — |
| `product_friction` | 9 | 5 | 4 | 1 | 5 | 80.0% | 44.4% | G02, G04, G11, G12, G22 | G19 |

`disagreements` was neither gold nor predicted in any item. Read the table as a map of phrase coverage, not as theme accuracy: `product_friction` is the only high-frequency theme; `convenience_and_fewer_transfers`, `incorrect_expense_records` and `forgetfulness` were never predicted; `group_expectations` was predicted once (G15) and never correctly; and the predicted `trust_and_accountability` labels beyond G19 (G08, G11) both came from the word 'trust' used positively. Some theme differences are genuinely arguable; they were flagged at review and the author confirmed the drafted labels (see §10).

## 8. Breakdowns (descriptive only — tiny cells)

| Group | n | Timing | Type | Themes exact | Agr/Part/Dis/Err | Items |
| --- | --- | --- | --- | --- | --- | --- |
| `clear` | 6 | 5/6 | 3/6 | 4/6 | 2/3/1/0 | G01, G02, G04, G06, G14, G20 |
| `ambiguous` | 12 | 10/12 | 9/12 | 4/12 | 3/7/2/0 | G03, G05, G07, G08, G10, G11, G12, G13, G15, G16, G18, G19 |
| `adversarial` | 4 | 4/4 | 3/4 | 2/4 | 1/3/0/0 | G09, G17, G21, G22 |
| `review_core` | 5 | 5/5 | 2/5 | 3/5 | 2/3/0/0 | G01, G02, G03, G04, G05 |
| `review_adjacent` | 1 | 1/1 | 1/1 | 1/1 | 1/0/0/0 | G06 |
| `reddit_core` | 5 | 5/5 | 3/5 | 1/5 | 0/5/0/0 | G07, G08, G09, G10, G11 |
| `youtube` | 1 | 1/1 | 0/1 | 0/1 | 0/1/0/0 | G12 |
| `news` | 1 | 1/1 | 0/1 | 0/1 | 0/1/0/0 | G13 |
| `targeted` | 9 | 6/9 | 9/9 | 5/9 | 3/3/3/0 | G14, G15, G16, G17, G18, G19, G20, G21, G22 |
| `app_store_review` | 7 | 7/7 | 4/7 | 4/7 | 3/4/0/0 | G01, G02, G03, G04, G05, G06, G22 |
| `forum_comment` | 11 | 9/11 | 9/11 | 6/11 | 3/6/2/0 | G07, G08, G09, G10, G14, G15, G16, G17, G18, G20, G21 |
| `forum_thread` | 2 | 1/2 | 2/2 | 0/2 | 0/1/1/0 | G11, G19 |
| `youtube_comment` | 1 | 1/1 | 0/1 | 0/1 | 0/1/0/0 | G12 |
| `news_article` | 1 | 1/1 | 0/1 | 0/1 | 0/1/0/0 | G13 |

Rows above 9 are gold-label groups (difficulty, sampling stratum, source type); `targeted` is the only stratum that mixes timing classes, because G14–G22 were chosen for class coverage. Difficulty means *the item's difficulty tag* (how hard it is to label; AI-drafted and author-confirmed like the other labels), not a difficulty measure of the engine. Every cell here is tiny (n = 1–12) and descriptive only — do not read differences between rows as a finding.

## 9. Rejected / corrected AI outputs for the Evidence Log (author-confirmed labels)

The brief asks for **2–3 rejected or corrected AI outputs** in the public AI Evidence Log. The cleanest cases are the three timing disagreements: each is a case where the deterministic analyzer's output was **rejected** and the gold label corrects it. The gold labels are author-confirmed (AI-drafted, then confirmed as drafted by the study author on 2026-12-25), so these cards are ready to publish in the Evidence Log. The rejected output is the deterministic analyzer's, not an LLM call — no LLM was used.

### Card 1 — G18 (`RE-2945fd36`, RS041)

**Verbatim excerpt:** “You should use splitwise and clear your dues periodically. Avoids awkward conversations like this.”

- **AI output (deterministic analyzer, frozen):** timing `unclear` (basis `no_timing_signal`, evidence “—”, unsettled `False`); evidence type `advice`; themes `social_discomfort`.
- **Why it was rejected:** 'clear your dues periodically' describes an intentional recurring clearing rhythm.
- **Corrected output (gold, author-confirmed 2026-12-25):** timing `periodic`; evidence type `advice`; themes `social_discomfort`.
- **Verification status:** gold label author-confirmed as drafted on 2026-12-25 (AI-drafted, then confirmed by the study author; single labeler).

### Card 2 — G19 (`RE-9584df9e`, RS049)

**Verbatim excerpt:** “I have a huge friend circle. For any payment splitting, tracking and settlement, we use Spltwise. I am a kind of person who generally gets forward to pay for the group (or atleast I used to do earlier). Most of my friends pay back in few weeks, few in months. But then there are a few who havent paid me back in a while (>1 year). These expenses are from common expenses we incur whenever we went partying, attended a marriage, etc. I have tried sending nudges through Spltiwise app and email reminders but no luck. I dont want to look cheap by asking few of friends who owe me couple of thousand bucks at the same time, i want them to clear this up. I hate the fact that there are people who always gets behind while paying for a group. Worst are those, who doesnt even care for paying back. Any suggestions guys!”

- **AI output (deterministic analyzer, frozen):** timing `unclear` (basis `unsettled_without_duration`, evidence “—”, unsettled `True`); evidence type `first_hand_experience`; themes `social_discomfort`, `trust_and_accountability`, `product_friction`.
- **Why it was rejected:** 'Most of my friends pay back in few weeks, few in months... a few who haven't paid me back in a while (>1 year)' - all stated durations exceed 7 days.
- **Corrected output (gold, author-confirmed 2026-12-25):** timing `after_7`; evidence type `first_hand_experience`; themes `social_discomfort`, `trust_and_accountability`.
- **Verification status:** gold label author-confirmed as drafted on 2026-12-25 (AI-drafted, then confirmed by the study author; single labeler).

### Card 3 — G20 (`RE-022da486`, RS069)

**Verbatim excerpt:** “I prefer anyone paying the bill. If you have paid a lot and have liquidity issue, just back off and ask the group to pay, no looking at splitwise always. Update all in splitwise. Settle at the end of the trip. I have even paid for whole trips and waited till next month for every one to settle (when salary arrives) when I had surplus cash. Trip members would politely ask if its okay to do it before delaying. Some close friends would even disclose upfront that they cash crunch and they would repay on next or next to next month's salary.”

- **AI output (deterministic analyzer, frozen):** timing `unclear` (basis `no_timing_signal`, evidence “—”, unsettled `False`); evidence type `first_hand_experience`; themes `cash_flow_constraints`.
- **Why it was rejected:** 'waited till next month for every one to settle (when salary arrives)' and 'repay on next or next to next month's salary' = well beyond 7 days. 'Settle at the end of the trip' alone gives no duration.
- **Corrected output (gold, author-confirmed 2026-12-25):** timing `after_7`; evidence type `first_hand_experience`; themes `cash_flow_constraints`.
- **Verification status:** gold label author-confirmed as drafted on 2026-12-25 (AI-drafted, then confirmed by the study author; single labeler).

**Theme-only partials** (same timing and evidence type; theme set differs) are also loggable as softer corrections if a fourth card is wanted:

| ID | Evidence | Gold themes | AI/themes | Gold rationale |
| --- | --- | --- | --- | --- |
| G07 | `RE-0c42687b` | `incorrect_expense_records`, `group_expectations` | — | Bill retention / auditing and attaching receipts to expenses (record accuracy) plus an assumed settle-at-end-of-trip routine. |
| G08 | `RE-87b8207a` | `incorrect_expense_records`, `group_expectations` | `trust_and_accountability` | Manual bill attribution (initials next to items) codes record accuracy; common-vs-personal rules and equal-split norms code group expectations. No pr… |
| G11 | `RE-df94465c` | `product_friction`, `forgetfulness` | `social_discomfort`, `trust_and_accountability` | Apps do not fit couples' half-merged money and Excel is the workaround (product friction); 'nobody remembers who owes what' (forgetfulness). |
| G15 | `RE-dfcf8992` | `social_discomfort` | `group_expectations` | Reason given is relational: after longer, people 'only remember you asking them money' - aversion to chasing / appearing petty. 'Forget the fun' is s… |
| G17 | `RE-e553e6f9` | `group_expectations`, `convenience_and_fewer_transfers` | — | Monthly settling routine and friends insisting on the app (group expectations); cycling payments so balances stay low (netting / fewer transfers). |
| G22 | `RE-742d64d6` | `product_friction` | — | Payout / withdrawal delays, app-only access, personal details and bank connection required. |

**Not fixed here.** The analyzer is deliberately left untouched: the golden set is a hold-out, and changing rules now would turn it into a development set. If the author approves a rule revision later (for example adding `periodically` or `next month` / `salary` timing cues), it must be logged as a before/after revision exactly as the benchmark's B16 note was, and the pre-revision numbers in this document stay on the record.

## 10. Review flags and how the author resolved them

The compact 22-row review record is [`GOLDEN_SET_REVIEW_SHEET.md`](GOLDEN_SET_REVIEW_SHEET.md). Items below were flagged at review as judgement calls or places where the engine's differing reading is arguably defensible. **The study author confirmed all 22 draft labels as drafted on 2026-12-25 (no label changes)**, so these flags stand on record as the alternative readings the confirmed labels deliberately do not take.

| ID | Flag at review | Detail and resolution |
| --- | --- | --- |
| G19 | engine extra theme (not adopted) | Engine added product_friction from 'email reminders but no luck'; gold has [social_discomfort, trust_and_accountability]. 'Nudges through the app and email reminders' failing is a defensible product-friction reading (theme definition includes 'notification fatigue'). Flagged at… |
| G15 | theme substitution (not adopted) | Engine predicted group_expectations (from 'settle up within a week'); gold has social_discomfort (the stated reason: 'only remember you asking them money'). The advised weekly norm is arguably a group expectation; the reason given is social discomfort. Flagged at review; the aut… |
| G08 | theme substitution (not adopted) | Engine predicted trust_and_accountability from the word 'trust'. In the text, 'mutual trust and respect between us' is positive (why sharing is easy), not a problem; gold has [incorrect_expense_records, group_expectations]. Flagged at review; the author confirmed the drafted the… |
| G11 | theme substitution (not adopted) | Engine predicted social_discomfort ('it's embarrassing honestly') and trust_and_accountability ('Just vibes and trust?'); gold has [product_friction, forgetfulness]. 'Embarrassing' (about being on Excel for a year) may be a social-discomfort cue; 'trust' there is rhetorical, not… |
| G16 | timing boundary (engine agreed with confirm… | Gold is within_7 for 'do it for a week and settle by end of week'; periodic (a weekly clearing rhythm) is a competing reading. The engine said within_7 (7.0-7.0 days). Flagged at review; the author confirmed within_7 on 2026-12-25 (had it been changed to periodic, this would be… |
| G13 | evidence-type convention edge (confirmed as… | Mint paragraph quoting a named user. Gold is first_hand_experience (quoted speaker's own account); alternative is secondary_research (the item comes from a secondary news article). The engine returned unknown. Author confirmed first_hand_experience on 2026-12-25. |
| G03 | evidence-type edge (confirmed as drafted) | Positive review with no explicit event. Gold is first_hand_experience ('I love how your subscription model works'); a general-praise reading would give opinion. The engine said first_hand_experience. Author confirmed first_hand_experience on 2026-12-25. |
| G09 | evidence-type edge (confirmed as drafted) | Content-free meta comment offering help to a founder. Gold is advice; alternatives are opinion or unknown. Engine said unknown. Author confirmed advice on 2026-12-25. |
| G12 | theme edge (confirmed as drafted) | Hinglish comment about collecting contributions before going out. Gold theme is product_friction (app only logs expenses); group_expectations (pre-collection routine) is a plausible addition. Engine returned unknown / no themes. Author confirmed product_friction on 2026-12-25. |
| G07 / G08 | theme convention (confirmed as drafted) | Both are practice descriptions rather than complaints. Gold codes the practices (bill attribution -> incorrect_expense_records; common-vs-personal rules -> group_expectations). Alternatives ([group_expectations] only or [] for G08) were flagged at review; the author confirmed th… |

Every item was confirmed as drafted on 2026-12-25; the labels, rationales and notes are in the review sheet.

## 11. Disclosure, limits and what would change these numbers

- Labels were AI-drafted from verbatim text and then confirmed as drafted by the study author on 2026-12-25 (single labeler, no label changes). There is no independent second annotator and no inter-annotator agreement; the confirmation is not blind hand-labelling from scratch.
- Small non-probability sample (22): no prevalence or population accuracy claims.
- 13/22 items are one random draw from a complaint-skewed public corpus and all 13 carry timing label unclear; 9/22 are targeted for timing-class coverage / adversarial value and are not random.
- Per-class n is tiny (fast 1, within_7 2, after_7 2, periodic 2, unclear 15): per-class figures are descriptive only.
- The analyzer was frozen before this set was drawn; it was not tuned on the golden set. Any later rule change must be logged as a before/after revision.
- G14 is non-India context (RS068); G15 is product_agnostic scope; G16 is multi_product scope.
- Results measure agreement with the author-confirmed labels, not whether settlement timing causes any outcome.

**Reproduce.** `py -X utf8 scripts\build_golden_set.py` (rebuilds the set and replays the random draw) then `py -X utf8 scripts\evaluate_golden_set.py` (re-runs the frozen analyzer and rewrites this report, the review sheet and `data/golden_set_results.json`). No network access, no LLM key, no database writes.

**File integrity (SHA-256 of the run):**

- `engine/analyzer.py`: `f1563c35655ab38f79bbe4c07638f85b397cb6f4ec4907270e2d7a9e02b6174b`
- `engine/config.py`: `270c13aeca50787ffae9522c546aaa643f9d6b3c451154e037b77c2eef2815c0`
- `engine/evaluation.py`: `e66de8334e12eb6de4691214a3d471315e1a58fd17cb9a1ac4b205457cb67c68`
- `scripts/build_golden_set.py`: `ec70235a5918075b0ce865fb643d0e6f8431eec310665a8083999a196fcba3ee`
- `data/research_golden_set.json`: `ecf41d4ceef771d3172b360218a7ccaac1a1ee961766301026f00bce4d436811`

**What would change the picture:** a change to any author-confirmed label (recorded as a new version with a before/after note; the pre-change numbers stay on record), any logged rule revision (before/after numbers), an independent second labeler (to measure inter-annotator agreement), and the primary research, which is the only route to true settlement rates — this golden set measures label agreement on public text, not how often shared expenses actually settle within seven days.

## 12. Bottom line (for the deck)

- On **22 real Splitwise-scoped public items**, the frozen deterministic analyzer agreed with the author-confirmed labels on **timing 19/22 (86.4%)**, **evidence type 15/22 (68.2%)**, and **theme sets 10/22 (45.5%)**; **6 full agreements, 13 partial, 3 timing disagreements, 0 errors**.
- The random 13 show **timing restraint is robust** (13/13, including entry-limit, reporting-window and card-cycle decoys) but **type/theme extraction on free text is weak** (3/13 full agreements).
- The targeted 9 show the engine handles **negation (G17), logging lag (G21) and payout legs (G22)**, but **misses stated long/periodic durations** (G18, G19, G20) — the three corrections to show in the Evidence Log.
- Labels are **AI-drafted, then confirmed as drafted by the study author on 2026-12-25** (single labeler, no label changes, no independent second annotator). The evidence is a small, complaint-skewed public convenience sample and cannot support prevalence or population accuracy claims beyond this set.

